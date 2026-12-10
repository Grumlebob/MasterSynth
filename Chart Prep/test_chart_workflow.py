"""Regression checks for the chart editor and exporter."""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import build_dance
from audit_charts import movement
from dance_metrics import (challenge_report, figure_windows, load_synth, rail_only_windows, same_spot,
                           swing_runs, turn_runs)
import dance_moves
import music_changes
import music_peaks
import pack_synth
import recraft


PREP = Path(__file__).resolve().parent
UNDER_CONTROL = 'E2oArmXzPfo'
BLKKK = 'q604eed4ad0'
WHINE_DAT = 'vLim2Uxn5DM'
BEGGIN = 'zrFI2gJSuwA'  # the first chart rebuilt against the reference-calibrated size, rail and peak gates
GOOBA = 'pPw_izFr5PA'  # rebuilt with rail figures after "pair after pair is flow, not dance moves" (2026-12-09)
TOO_EASY = 'zOVkU-P3SyA'  # played and liked as it is: keeps its pair steps through gateWaivers
WATER = '6IePXKswTmU'  # played and liked as it is


def dance_timeline(video_id):
    return json.loads((PREP / 'dance' / f'{video_id}.timeline.json').read_text(encoding='utf-8-sig'))


def historical_file(member):
    with ZipFile(PREP / 'history.zip') as archive:
        return archive.read(member)


class ChartWorkflowTests(unittest.TestCase):
    def test_editor_offset_keeps_phase(self):
        for offset, bpm, expected in ((482, 96, 482), (55286, 130.128, 417),
                                      (7726, 126, 107), (1951, 123, 0)):
            with self.subTest(offset=offset, bpm=bpm):
                self.assertEqual(pack_synth.editor_offset(offset, bpm), expected)

    def test_legacy_repack_preserves_chart_events(self):
        with TemporaryDirectory() as scratch:
            for video_id, expected_offset in ((BLKKK, 417), (WHINE_DAT, 107)):
                with self.subTest(video_id=video_id):
                    track = build_dance.manifest_track(video_id)
                    name = Path(track['output']).name
                    archived = Path(scratch) / 'archived.synth'
                    archived.write_bytes(historical_file(f'archived-exports/2026-12-08/{name}'))
                    old = pack_synth.verify(archived, track['sha256'])
                    source = Path(scratch) / 'legacy.json'
                    source.write_bytes(historical_file(f'charts/{video_id}.json'))
                    target = Path(scratch) / name
                    pack_synth.pack(source, PREP / track['audio'], target, PREP / 'covers' / f'{video_id}.png')
                    new = pack_synth.verify(target, track['sha256'], compatible=True)
                    self.assertEqual(new['Offset'], expected_offset)
                    for field in ('Track', 'Slides', 'Bookmarks', 'Lights', 'Effects', 'Crouchs', 'ArtworkBytes'):
                        self.assertEqual(old[field], new[field], field)

    def test_dance_repack_preserves_crouches(self):
        track = build_dance.manifest_track(UNDER_CONTROL)
        name = Path(track['output']).name
        timeline = json.loads(historical_file(f'dance/{UNDER_CONTROL}.v1.timeline.json'))
        timeline['straightenFlips'] = False  # the headset build predates straight top-bottom flips (2026-12-09)
        source, _, _, problems = build_dance.render_source(UNDER_CONTROL, timeline, track, crouch_walls=True)
        self.assertFalse(problems)
        with TemporaryDirectory() as scratch:
            baseline_path = Path(scratch) / 'baseline.synth'
            baseline_path.write_bytes(historical_file(f'dance/headset/{name}'))
            baseline = pack_synth.verify(baseline_path, track['sha256'])
            source_path = Path(scratch) / 'source.json'
            target = Path(scratch) / name
            build_dance.write_json(source_path, source)
            build_dance.pack_dance(source_path, PREP / track['audio'], target, PREP / 'covers' / f'{UNDER_CONTROL}.png')
            packed = pack_synth.verify(target, track['sha256'], compatible=True)
        self.assertEqual(len(packed['Crouchs']['Master']), 3)
        for field in ('Slides', 'Bookmarks', 'Lights', 'Effects', 'ArtworkBytes', 'Offset'):
            self.assertEqual(baseline[field], packed[field], field)

        # Rails are resampled on packaged ticks since 2026-12-09 (dance_moves.on_ticks): targets, hand
        # types and rail ends stay; the points in between now sit on ticks, at most a tick before the old end.
        def outline(chart):
            return {tick: [(note['Id'], note['Position'], len(note['Segments'] or []) > 0) for note in notes]
                    for tick, notes in chart['Track']['Master'].items()}
        self.assertEqual(outline(baseline), outline(packed))
        ticks_per_z = packed['BPM'] * 64 / 60 / 20
        for notes in packed['Track']['Master'].values():
            for note in notes:
                for _, _, z in note['Segments'] or []:
                    self.assertAlmostEqual(z * ticks_per_z, round(z * ticks_per_z), places=4)

    def test_failed_verification_preserves_destination(self):
        track = build_dance.manifest_track(UNDER_CONTROL)
        with TemporaryDirectory() as scratch:
            target = Path(scratch) / 'existing.synth'
            target.write_bytes(b'prior output')
            with patch.object(pack_synth, 'verify', side_effect=ValueError('forced rejection')):
                with self.assertRaisesRegex(ValueError, 'forced rejection'):
                    pack_synth.pack(PREP / 'dance' / f'{UNDER_CONTROL}.json', PREP / track['audio'],
                                    target, PREP / 'covers' / f'{UNDER_CONTROL}.png')
            self.assertEqual(list(Path(scratch).iterdir()), [target])
            self.assertEqual(target.read_bytes(), b'prior output')

    def test_check_only_is_read_only(self):
        with TemporaryDirectory() as scratch:
            isolated = Path(scratch) / 'Chart Prep'
            inputs = ('build_dance.py', 'pack_synth.py', 'zip_key.py', 'dance_moves.py', 'dance_metrics.py',
                      'audit_charts.py', 'audio_grid.py', 'music_peaks.py', 'song_analysis.py', 'timing.json',
                      f'dance/{BLKKK}.timeline.json',
                      f'analysis/{BLKKK}-beats.json', f'analysis/{BLKKK}-peaks.json')
            for name in inputs:
                target = isolated / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(PREP / name, target)
            comparison = Path(scratch) / 'baseline.json'
            comparison.write_bytes(historical_file(f'dance/{BLKKK}.comfort-pilot.timeline.json'))
            before = {path: path.read_bytes() for path in isolated.rglob('*') if path.is_file()}
            cmd = [sys.executable, '-B', '-X', 'utf8', str(isolated / 'build_dance.py'), BLKKK, '--check-only']
            result = subprocess.run([*cmd, '--bars', '-28', '-26'], check=True, capture_output=True,
                                    text=True, encoding='utf-8')
            self.assertIn('Bars [-28, -26)', result.stdout)
            self.assertIn('Source flow checks passed', result.stdout)
            cue_result = subprocess.run([*cmd, '--bars', '71', '72', '--cues', '--compare', str(comparison)],
                                        check=True, capture_output=True, text=True, encoding='utf-8')
            self.assertIn('baseline: 2 targets', cue_result.stdout)
            self.assertIn('kick   bass  voice  snare    hat', cue_result.stdout)
            cue_rows = [line for line in cue_result.stdout.splitlines() if '71  1.333' in line]
            self.assertEqual(len(cue_rows), 1)
            self.assertIn('left', cue_rows[0])
            self.assertIn('right', cue_rows[0])
            bad = subprocess.run([*cmd, '--publish'], capture_output=True, text=True, encoding='utf-8')
            self.assertNotEqual(bad.returncode, 0)
            after = {path: path.read_bytes() for path in isolated.rglob('*') if path.is_file()}
            self.assertEqual(before, after)
            subprocess.run(cmd[:-1], check=True, capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(set(path for path in isolated.rglob('*') if path.is_file()) - set(before),
                             {isolated / 'dance' / f'{BLKKK}.json'})
            self.assertFalse((isolated.parent / 'Songs').exists())

    def test_overlap_and_bad_move_are_reported(self):
        track = build_dance.manifest_track(UNDER_CONTROL)
        timeline = dance_timeline(UNDER_CONTROL)
        timeline['moves'].append(timeline['moves'][0].copy())
        with self.assertRaisesRegex(SystemExit, 'overlaps the previous move'):
            build_dance.render_source(UNDER_CONTROL, timeline, track)
        timeline['moves'].pop()
        timeline['moves'][0]['move'] = 'unrecognized'
        with self.assertRaisesRegex(SystemExit, 'Unknown move'):
            build_dance.render_source(UNDER_CONTROL, timeline, track)

    def test_cutoff_applies_to_rail_tail(self):
        timeline = {'bpm': 96, 'anchor': 0, 'finishSeconds': .6, 'moves': [{'bar': 0, 'move': 'arc_open'}]}
        track = {'title': 'Fixture', 'artist': 'Fixture', 'sha256': '', 'durationSeconds': 4}
        _, _, _, problems = build_dance.render_source('fixture', timeline, track)
        self.assertTrue(any('ends at 0.938s after finishSeconds' in problem for problem in problems), problems)

    def test_variety_counts_variants_and_resets_at_a_break(self):
        timeline = {'moves': [
            {'bar': -2, 'move': 'pendulum', 'repeat': 4},
            {'bar': 0, 'move': 'pendulum_sway', 'repeat': 2, 'mirror': True},
            {'bar': 2, 'move': 'pendulum_sway', 'repeat': 4},
            {'bar': 4, 'move': 'pendulum_roll', 'repeat': 2},
        ]}
        self.assertEqual(list(build_dance.repeated_gestures(timeline)), [(-8, 4, 'pendulum', 6)])

    def test_audit_checks_opposing_hands_during_a_hold(self):
        for rail_hand, tap_hand, mirror in (('left', 'right', 1), ('right', 'left', -1)):
            with self.subTest(rail_hand=rail_hand):
                rail = {'time': 0, 'hand': rail_hand, 'x': .42 * mirror, 'y': -.3,
                        'rail': [[1, .42 * mirror, -.3]]}
                taps = [{'time': seconds, 'hand': tap_hand, 'x': -.42 * mirror, 'y': .3}
                        for seconds in (.1, .3, .5)]
                warnings = movement({'notes': [rail, *taps]})
                self.assertIn('opposing rail and repeated hits', {warning[0] for warning in warnings})
                self.assertEqual(sum(reason == 'wide crossed hands' for reason, _, _ in warnings), 3)
                rail['x'] *= -1
                rail['rail'][0][1] *= -1
                for tap in taps:
                    tap['x'] *= -1
                self.assertFalse(movement({'notes': [rail, *taps]}))

    def test_crouch_clearance_checks_the_middle_of_a_rail(self):
        rail = {'time': 0, 'hand': 'left', 'x': -.3, 'y': -.25,
                'rail': [[.5, -.3, .25], [1, -.3, -.25]]}
        warnings = movement({'notes': [rail], 'crouches': [.5]})
        self.assertIn(('left above crouch wall', .5, .25), warnings)
        rail['rail'][0][2] = -.25
        self.assertFalse(movement({'notes': [rail], 'crouches': [{'time': .5}]}))

    def test_many_stationary_targets_fail_the_dance_challenge(self):
        notes = [{'time': tick / 8, 'hand': hand, 'x': x, 'y': 0}
                 for tick in range(321) for hand, x in (('left', -.25), ('right', .25))]
        with patch('builtins.print'):
            failures = challenge_report({'notes': notes})
        self.assertIn('opening movement', failures)
        self.assertIn('dance passage in the second half', failures)
        self.assertIn('crossover with left above right', failures)
        self.assertIn('crossover with right above left', failures)

    def test_musical_cues_check_attack_timing_and_rail_direction(self):
        chart = {'notes': [
            {'time': 1.01, 'hand': 'left', 'x': -.25, 'y': .40},
            {'time': 2, 'hand': 'right', 'x': .25, 'y': -.20, 'rail': [[2.55, .4, .45]]},
        ]}
        cues = [
            {'time': 1, 'hand': 'left', 'kind': 'hit', 'name': 'Vocal accent', 'minY': .35},
            {'time': 2.5, 'hand': 'right', 'kind': 'rise', 'name': 'Synth climb', 'minY': .30},
        ]
        with patch('builtins.print'):
            self.assertFalse(build_dance.review_music_cues(chart, cues))
            chart['notes'][0]['time'] = 1.04
            chart['notes'][1]['y'] = .40
            self.assertEqual(build_dance.review_music_cues(chart, cues),
                             ['Vocal accent at 1.000s', 'Synth climb at 2.500s'])

    def test_current_charts_clear_audit_on_exported_ticks(self):
        # Reworked against the 2026-12-09 size, rail, run, peak and figure gates (recraft.py); Too Easy and
        # Water pass with their figure gates waived.
        with TemporaryDirectory() as scratch:
            for video_id in (BEGGIN, UNDER_CONTROL, BLKKK, GOOBA, TOO_EASY, WATER):
                with self.subTest(video_id=video_id):
                    track = build_dance.manifest_track(video_id)
                    timeline = dance_timeline(video_id)
                    package = Path(scratch) / f'{video_id}.synth'
                    source = Path(scratch) / f'{video_id}.json'
                    with patch('builtins.print'):
                        self.assertFalse(build_dance.build(video_id, timeline, track, package, source_path=source))
                        self.assertFalse(build_dance.review_package(package, timeline.get('musicalCues', ())))
                    cmd = [sys.executable, '-B', '-X', 'utf8', str(PREP / 'audit_charts.py'), '--package', str(package)]
                    result = subprocess.run(cmd, check=True, capture_output=True, text=True, encoding='utf-8')
                    self.assertIn('| clear', result.stdout)

    def test_under_control_melody_highlights_crosses_and_walls(self):
        track = build_dance.manifest_track(UNDER_CONTROL)
        timeline = dance_timeline(UNDER_CONTROL)
        with TemporaryDirectory() as scratch:
            target = Path(scratch) / 'melody.synth'
            source = Path(scratch) / 'chart.json'
            with patch('builtins.print'):
                self.assertFalse(build_dance.build(UNDER_CONTROL, timeline, track, target, source_path=source))
            chart = load_synth(target)
            self.assertEqual(len(chart['walls']), len(timeline['walls']))
            self.assertEqual(len(chart['crouches']), 9)
            for time, hand in ((59.388, 'right'), (86.732, 'right'), (126.419, 'left'), (239.388, 'right')):
                self.assertTrue(any(note['hand'] == hand and abs(note['time'] - time) < .006 and note['y'] > .54
                                    for note in chart['notes']), (time, hand))
            for bar in (25, 49, 97):
                start = timeline['anchor'] + bar * 240 / timeline['bpm']
                crossed = []
                heights = []
                for beat in (1, 1.5, 2.5, 3):
                    time = start + beat * 60 / timeline['bpm']
                    pair = {note['hand']: note for note in chart['notes'] if abs(note['time'] - time) < .006}
                    left, right = pair['left'], pair['right']
                    crossed.append(left['x'] > right['x'])
                    heights.append(left['y'] - right['y'])
                self.assertEqual(crossed, [True, False, True, False])
                self.assertLess(heights[0] * heights[2], 0)
            chart['walls'] = [{'time': wall['time'], 'side': ('right', 'left')[wall['type']]}
                              for wall in chart['walls']]
            self.assertFalse(movement(chart))


    @staticmethod
    def rendered(name, repeat=2, bpm=120):
        notes, walls, crouches = [], [], []
        for index in range(repeat):
            placed = dance_moves.place(name, index * dance_moves.MOVES[name]['beats'])
            for out, extra in zip((notes, walls, crouches), placed):
                out.extend(extra)
        return dance_moves.to_seconds(notes, walls, crouches, bpm, 0)[0]

    def test_full_size_windmill_counts_and_a_side_step_does_not(self):
        rotations, windmills = turn_runs(self.rendered('double_windmill'), .5)
        self.assertGreaterEqual(rotations, 1)
        self.assertGreaterEqual(windmills, 1)
        self.assertGreaterEqual(turn_runs(self.rendered('chop_rotation'), .5)[0], 1)
        self.assertEqual(turn_runs(self.rendered('cross_step'), .5), (0, 0))

    def test_pendulum_swings_count_and_a_side_step_does_not(self):
        self.assertGreaterEqual(swing_runs(self.rendered('pendulum'), .5), 1)
        self.assertGreaterEqual(swing_runs(self.rendered('scoop_pendulum'), .5), 1)
        self.assertEqual(swing_runs(self.rendered('cross_step'), .5), 0)

    def test_rail_figures_count_and_pair_after_pair_flow_does_not(self):
        for name in ('fist_pump', 'seesaw_flap', 'arm_circles', 'twin_loop', 'double_windmill', 'butterfly',
                     'cross_punch'):
            with self.subTest(name=name):
                figure, plain, _ = figure_windows(self.rendered(name, repeat=4), .5)
                self.assertGreaterEqual(figure, 90)
                self.assertEqual(plain, 0)
        figure, plain, paired = figure_windows(self.rendered('spring_step', repeat=3), .5)
        self.assertEqual(figure, 0)
        self.assertGreaterEqual(plain, 90)
        self.assertGreater(paired, 90)

    def test_crooked_windmills_and_the_hip_tap_are_gone_from_the_library(self):
        # Headset 2026-12-09: crossed stacks a column or two apart looked crooked (Water), and hip_lift tapped
        # one spot while its rails scooped out (Under Control 0:31).
        for name in ('center_propeller', 'shoulder_roll', 'shoulder_roll_trip', 'compact_roll', 'hip_lift'):
            self.assertNotIn(name, dance_moves.MOVES)
            self.assertTrue(dance_moves.place(name, 0)[0])  # earlier sources in history.zip still render
        self.assertEqual(set(dance_moves.RETIRED) & set(dance_moves.MOVES), set())
        for path in (PREP / 'dance').glob('*.timeline.json'):
            used = {entry['move'] for entry in json.loads(path.read_text(encoding='utf-8-sig'))['moves']}
            self.assertTrue(used <= set(dance_moves.MOVES), (path.name, used - set(dance_moves.MOVES)))

    def test_rail_figures_hit_every_turn_and_never_tap_one_spot(self):
        # Yale Yale and GOOBA (2026-12-09): flaps that tapped one spot while only the rail moved felt too easy.
        for name in ('fist_pump', 'seesaw_flap', 'arm_circles', 'butterfly', 'cross_punch', 'disco_point',
                     'window_arm', 'steering_wheel', 'finger_guns', 'b_boy_cross', 'hands_up_wave'):
            with self.subTest(name=name):
                move, placed = dance_moves.MOVES[name], []
                for index in range(4):  # a mirror-follow move alternates sides, as recraft places it
                    placed += dance_moves.place(name, index * move['beats'],
                                                move['follow'] == 'mirror' and index % 2 == 1)[0]
                notes = sorted(dance_moves.to_seconds(placed, [], [], 120, 0)[0], key=lambda note: note['time'])
                self.assertEqual(same_spot(notes, .5), 0)
                self.assertEqual(rail_only_windows(notes, .5), 0)
        rail = dance_moves.chain('L', [(0, 0, 0), (1, 4, 0)])[0][5]
        self.assertEqual(rail[-1], (.75, 2.4, 0))  # a quarter beat early, 60% of the way to the next turn

    def test_car_figures_wave_out_of_the_window_and_repeat_cleanly(self):
        # The Last Ride (2026-12-09): "much harder", "like waving a gun out the window of a car".
        for name in ('window_arm', 'steering_wheel', 'finger_guns', 'b_boy_cross', 'hands_up_wave'):
            move = dance_moves.MOVES[name]
            self.assertTrue(move.get('figure') and move.get('shaped'), name)
            for bpm in (89, 130.128):
                for mirror in (False, True):
                    notes, walls = [], []
                    for index in range(3):
                        flip = mirror ^ (move['follow'] == 'mirror' and index % 2 == 1)
                        placed = dance_moves.place(name, index * move['beats'], flip, stretch=1.33)
                        notes += placed[0]
                        walls += placed[1]
                    rendered, rendered_walls, _ = dance_moves.to_seconds(notes, walls, [], bpm, 0)
                    with self.subTest(name=name, bpm=bpm, mirror=mirror):
                        self.assertEqual(dance_moves.check_sequence(rendered, rendered_walls, bpm, name), [])
        window = dance_moves.MOVES['window_arm']['events']
        self.assertEqual(sorted(event[2] for event in window if event[0] == 'wall'), ['left', 'left'])
        self.assertTrue(all(event[3] >= 4 for event in window if event[0] == 'note' and event[2] == 'R'
                            and event[1] < 3.5))  # the window arm stays far out on its side
        self.assertIn('window_arm', recraft.LEAN_FIGURES)
        heights = [event[4] for event in dance_moves.MOVES['hands_up_wave']['events'] if event[0] == 'note']
        self.assertGreaterEqual(min(heights), 1.5)  # a high chant keeps both hands up

    def test_a_repeated_chain_rails_its_last_target_back_to_the_start(self):
        left = dance_moves.chains([(0, -2, 0), (1, 2, 0)], [(0, 3, 0), (1, 5, 0)], loop=2)
        last = [event for event in left if event[2] == 'L'][-1]
        self.assertIsNotNone(last[5])
        self.assertEqual(last[5][-1][1:], (-.4, 0.0))  # 60% of the way from (2, 0) back to (-2, 0)

    def test_strong_hits_need_a_target_within_50_ms(self):
        notes = [{'time': 1.0, 'hand': 'left', 'x': 0, 'y': 0}, {'time': 2.04, 'hand': 'right', 'x': 0, 'y': 0},
                 {'time': 4.0, 'hand': 'left', 'x': 0, 'y': 0}]
        hits = [{'time': 1.01}, {'time': 2.0}, {'time': 3.0}, {'time': 3.9}, {'time': 9.0}]
        missed = []
        self.assertEqual(music_peaks.hit_coverage(notes, hits, missed), 50.0)  # 9.0 s lies past the last target
        self.assertEqual(missed, [3.0, 3.9])
        self.assertIn('strong_hit_pct', build_dance.dance_metrics.WAIVABLE)

    def test_strong_hit_floor_uses_the_fraction_before_display_rounding(self):
        hits = [{'time': t} for t in range(1, 20002)]
        notes = [{'time': t} for t in range(1, 16001)] + [{'time': 20002}]
        track = {'audio': 'song.ogg'}
        with patch.object(music_peaks, 'strong_hits', return_value=hits), redirect_stdout(StringIO()) as output:
            self.assertEqual(build_dance.strong_hit_review('song', track, {}, notes, packaged=True), ['strong hits'])
            self.assertIn('16000/20001 (80.00%)', output.getvalue())
        with patch.object(music_peaks, 'strong_hits', return_value=hits[:-1]), redirect_stdout(StringIO()):
            self.assertEqual(build_dance.strong_hit_review('song', track, {}, notes, packaged=True), [])

    def test_strong_hit_release_requires_hits_in_the_mapped_span(self):
        track = {'audio': 'song.ogg'}
        notes = [{'time': 1}, {'time': 2}]
        for hits in ([], [{'time': 3}], FileNotFoundError('missing recording')):
            with self.subTest(hits=hits), redirect_stdout(StringIO()) as output:
                options = {'side_effect': hits} if isinstance(hits, Exception) else {'return_value': hits}
                with patch.object(music_peaks, 'strong_hits', **options):
                    self.assertEqual(build_dance.strong_hit_review('song', track, {}, notes), [])
                    self.assertEqual(build_dance.strong_hit_review('song', track, {}, notes, packaged=True),
                                     ['strong hits'])
                self.assertIn('no detected hits in the mapped span', output.getvalue())

    def test_strong_hit_release_honors_acoustic_and_legacy_final_floors(self):
        acoustic = build_dance.manifest_track('DhjtT3ojvFU')
        legacy = build_dance.manifest_track(TOO_EASY)
        finalized = dance_timeline(TOO_EASY)
        hits = [{'time': t} for t in (1, 2, 3, 4)]
        notes = [{'time': t} for t in (1, 2, 3, 5)]
        with patch.object(music_peaks, 'strong_hits', return_value=hits), redirect_stdout(StringIO()) as output:
            self.assertEqual(build_dance.strong_hit_review('song', acoustic, {}, notes, packaged=True), [])
            self.assertEqual(build_dance.strong_hit_review('song', legacy, finalized, notes, packaged=True), [])
            self.assertEqual(build_dance.strong_hit_review('song', legacy, {}, notes, packaged=True), ['strong hits'])
            self.assertIn('minimum 75%', output.getvalue())
            self.assertIn('minimum 80%', output.getvalue())

    def test_packaged_ticks_fail_coverage_before_replacing_a_chart_or_preview(self):
        track = build_dance.manifest_track(TOO_EASY).copy()
        track.pop('strongHitFloorException')
        track['output'] = 'Songs/Published.synth'
        notes = [{'time': time, 'hand': 'left', 'x': -.3, 'y': .2}
                 for time in (10.053, 10.5, 11.0, 11.5)]
        hits = [{'time': time} for time in (10.101, 10.5, 10.7, 11.0, 11.5)]
        self.assertEqual(music_peaks.hit_counts(notes, hits), (4, 5))
        source = {'title': track['title'], 'artist': track['artist'], 'bpm': 60,
                  'audioSha256': track['sha256'], 'notes': notes}
        with TemporaryDirectory() as scratch:
            root = Path(scratch)
            prep = root / 'Chart Prep'
            audio = prep / track['audio']
            audio.parent.mkdir(parents=True)
            shutil.copyfile(PREP / track['audio'], audio)
            (prep / 'dance').mkdir()
            build_dance.write_json(prep / 'dance' / f'{TOO_EASY}.timeline.json', {})
            preview = prep / 'dance' / f'{TOO_EASY}.json'
            preview.write_bytes(b'prior preview')
            published = root / track['output']
            published.parent.mkdir()
            staged = root / 'Staged.synth'
            for package, args in ((published, ['--publish']), (staged, ['--output', str(staged)])):
                package.write_bytes(b'prior package')
                with self.subTest(args=args), patch.object(build_dance, 'ROOT', root), \
                        patch.object(build_dance, 'PREP', prep), \
                        patch.object(build_dance, 'manifest_track', return_value=track), \
                        patch.object(build_dance, 'render_source', return_value=(source, [], [], [])), \
                        patch.object(build_dance, 'standout_peaks', return_value=[]), \
                        patch.object(build_dance.dance_metrics, 'report', return_value=[]), \
                        patch.object(build_dance, 'review_package', return_value=[]), \
                        patch.object(music_peaks, 'strong_hits', return_value=hits), \
                        patch.object(sys, 'argv', ['build_dance.py', TOO_EASY, *args]), \
                        redirect_stdout(StringIO()) as output:
                    with self.assertRaisesRegex(SystemExit, 'strong hits'):
                        build_dance.main()
                self.assertIn('packaged strong hits: 3/5', output.getvalue())
                self.assertEqual(package.read_bytes(), b'prior package')
                self.assertEqual(preview.read_bytes(), b'prior preview')

    def test_a_strong_hit_tap_sits_on_the_free_hands_path(self):
        job = object.__new__(recraft.Recraft)
        def note(time, hand, x, y, rail=()):
            return {'time': time, 'hand': hand, 'x': x, 'y': y, 'rail': list(rail)}
        far = [note(0, 'right', 1.2, 0), note(3, 'right', 1.2, 0)]
        travel = [note(1, 'left', -1, 0), note(2, 'left', 0, .5)] + far
        room, hand, x, y = job.tap_for(travel, 1.5)
        self.assertEqual(hand, 'left')
        self.assertAlmostEqual(x, -.5)
        self.assertAlmostEqual(y, .25)  # halfway along the straight line, so the speed stays the same
        rail_end = [note(1, 'left', -1, 0, [(1.45, -.6, .2)]), note(2, 'left', 0, .5)] + far
        self.assertIsNone(job.tap_for(rail_end, 1.5))  # 50 ms after the rail ends is too soon
        on_the_spot = [note(1, 'left', -1, 0), note(2, 'left', -.95, .05)] + far
        self.assertIsNone(job.tap_for(on_the_spot, 1.5))  # tapping the same place is the move the user removed
        yellow = [note(1, 'both', -1, 0), note(2, 'left', 0, .5)] + far
        self.assertIsNone(job.tap_for(yellow, 1.5))
        crowded = [note(1, 'left', -1, 0), note(2, 'left', 0, .5), note(1, 'right', -.3, .2), note(2, 'right', -.6, .3)]
        self.assertIsNone(job.tap_for(crowded, 1.5))  # the other hand passes within 0.25 units

    def test_a_rail_splits_onto_a_strong_hit_without_leaving_its_path(self):
        job = object.__new__(recraft.Recraft)
        job.beat = .5
        accent = {'bar': 0, 'beat': 1, 'hand': 'left', 'gx': -4, 'gy': 0,
                  'rail': [{'bar': 0, 'beat': 2, 'gx': 0, 'gy': 2}, {'bar': 0, 'beat': 3, 'gx': 4, 'gy': 0}]}
        job.timeline = {'bpm': 120, 'anchor': 0, 'moves': [], 'accents': [accent]}
        G = dance_moves.G
        rendered = {'time': 0, 'hand': 'left', 'x': -4 * G, 'y': 0, 'rail': [[.5, 0, 2 * G], [1, 4 * G, 0]]}
        out = job.split_rail(job.timeline, [rendered], rendered, .5)
        first, head = out['accents']
        self.assertEqual((first['beat'], head['beat']), (1, 2))
        self.assertAlmostEqual(first['rail'][-1]['beat'], 2 - recraft.SPLIT_LEAD)  # stops like a chain lead
        self.assertEqual((head['gx'], head['gy']), (0, 2))  # the new target sits on the rail at the hit
        self.assertEqual([(point['gx'], point['gy']) for point in head['rail']], [(4, 0)])
        self.assertTrue(first['tap'] and head['tap'])  # taps never hold a move against later swaps
        self.assertIsNone(job.split_rail(job.timeline, [rendered], rendered, .05))  # too soon after the head

    def test_stub_length_uses_the_exported_ticks_and_keeps_each_head(self):
        job = object.__new__(recraft.Recraft)
        job.beat = .5
        job.timeline = {'anchor': .005, 'accents': [
            recraft.at(0, hand='left', gx=-2, gy=0, tap=True, rail=[recraft.at(.126, gx=-3, gy=1)]),
            recraft.at(1, hand='right', gx=2, gy=0, tap=True, rail=[recraft.at(1.14, gx=3, gy=1)]),
            recraft.at(2, hand='left', gx=-2, gy=0, rail=[recraft.at(2.10, gx=-3, gy=1)]),
        ]}
        self.assertEqual(job.drop_stubs(), 1)
        short, long, authored = job.timeline['accents']
        self.assertEqual(short['hand'], 'left')
        self.assertNotIn('rail', short)
        self.assertIn('rail', long)
        self.assertIn('rail', authored)
        self.assertEqual(job.drop_stubs(), 0)

    def test_detach_keeps_the_other_hand_at_a_paired_move_contact(self):
        job = object.__new__(recraft.Recraft)
        job.beat = .5
        job.timeline = {'anchor': 0, 'moves': [recraft.at(0, move='double_windmill', repeat=2)]}
        left = {'time': 1, 'hand': 'left', 'x': -.41, 'y': 0}
        right = {'time': 1, 'hand': 'right', 'x': -.14, 'y': 0}
        detached = job.detach(job.timeline, [left, right], left)
        self.assertEqual(len(job.timeline['moves']), 1)
        self.assertEqual(detached['moves'][1]['skip'], [0])
        self.assertEqual([a['hand'] for a in detached['accents']], ['right'])

    def test_amplify_peak_preserves_contact_timing_and_the_rail_tail(self):
        job = object.__new__(recraft.Recraft)
        job.beat = .5
        original = {'time': 1, 'hand': 'left', 'x': -.41, 'y': .25, 'rail': [[1.25, -.27, .14]]}
        job.timeline = {'anchor': 0, 'moves': [], 'accents': []}
        job.timeline['accents'].append(job.as_accent(original))
        with patch.object(job, 'render', return_value=({'notes': [original]}, [])):
            raised = job.amplified([original], 5, True)['accents'][0]
        self.assertEqual(recraft.start(raised), 2)
        self.assertAlmostEqual(raised['gy'], 5)
        self.assertTrue(raised['peak'])
        self.assertEqual(raised['rail'][-1], job.timeline['accents'][0]['rail'][-1])

    def test_music_change_needs_a_new_family_or_a_rendered_change(self):
        timeline = {'bpm': 120, 'anchor': 0, 'moves': [
            recraft.at(0, move='pendulum', repeat=2),
            recraft.at(4, move='pendulum_sway', repeat=2),
        ]}
        boundary = {'bar': 1, 'time': 2}
        notes = [{'time': time, 'y': 0} for time in (0, .5, 1, 1.5, 2, 2.5, 3, 3.5)]
        self.assertEqual(music_changes.answered(boundary, timeline, notes), '')
        self.assertEqual(music_changes.answered(boundary, timeline, notes, crouches=[{'time': 2}]),
                         'obstacle enters')
        for note in notes[4:]:
            note['y'] = .3
        self.assertTrue(music_changes.answered(boundary, timeline, notes).startswith('height '))

    def test_the_move_check_flags_rails_that_pass_too_close(self):
        crossing = dance_moves.flat(
            dance_moves.chain('L', [(0, 1, 2.5), (.5, -2, -.5), (1, .5, 3.5), (1.5, -2, -.5)], .3),
            dance_moves.chain('R', [(0, 2, -.5), (.5, -1, 2.5), (1, 2, -.5), (1.5, -.5, 3.5)], -.3))
        with patch.dict(dance_moves.MOVES, {'old_cross_punch': {**dance_moves.MOVES['cross_punch'], 'events': crossing}}):
            for name, flagged in (('old_cross_punch', True), ('cross_punch', False)):
                notes = dance_moves.place(name, 0)[0] + dance_moves.place(name, 2)[0]
                rendered, walls, _ = dance_moves.to_seconds(notes, [], [], 96, 0)
                self.assertEqual(bool(dance_moves.close_hand_problems(rendered, walls, name)), flagged, name)

    def test_a_joined_cue_needs_a_yellow_target(self):
        cue = [{'name': 'Beggin’: first B', 'time': 1.0, 'hand': 'left', 'kind': 'hit', 'shape': 'joined'}]
        one_hand = {'notes': [{'time': 1.0, 'hand': 'left', 'x': 0, 'y': 0}]}
        joined = {'notes': [{'time': 1.01, 'hand': 'both', 'x': 0, 'y': 0}]}
        with patch('builtins.print'):
            self.assertEqual(build_dance.review_music_cues(one_hand, cue), ['Beggin’: first B at 1.000s'])
            self.assertEqual(build_dance.review_music_cues(joined, cue), [])
            with self.assertRaises(ValueError):
                build_dance.review_music_cues(joined, [{**cue[0], 'shape': 'square'}])

    def test_beggin_marks_every_beg_with_joined_hands_and_yale_yale_raises_the_chant(self):
        cues = [cue for cue in dance_timeline(BEGGIN)['musicalCues'] if cue.get('shape') == 'joined']
        self.assertEqual(len(cues), 40)  # two "beg"s in each of the 20 chorus lines
        yale = dance_timeline('mHodVJy4eXQ')
        chant = [entry for entry in yale['moves'] if entry['move'] == 'hands_up_wave']
        self.assertEqual([(entry['bar'], entry.get('repeat')) for entry in chant][:1], [(-16, 3)])
        self.assertEqual({cue['hand'] for cue in yale['musicalCues'] if 'High chant' in cue['name']}, {'left', 'right'})

    def test_same_spot_taps_and_rail_only_stretches_are_measured(self):
        def note(time, hand, x, y, rail=()):
            return {'time': time, 'hand': hand, 'x': x, 'y': y, 'rail': list(rail)}
        flaps = [note(t, 'left', -.1, 0, [(t + .2, -.5, -.3), (t + .38, -.2, -.05)]) for t in (0, .5, 1, 1.5)]
        self.assertEqual(same_spot(flaps, .5), 100)
        loop = [note(0, 'both', 0, 0, [(t / 10, 0, 0) for t in range(1, 40)]), note(4, 'both', .5, 0)]
        self.assertGreater(rail_only_windows(loop, .5), 50)

    def test_yellow_swing_and_windmill_sway_count_as_figures(self):
        # yellow_swing: bottom centre, top right, bottom centre, top left (Tonight); two in a row make a swing run.
        self.assertEqual(swing_runs(self.rendered('yellow_swing', repeat=1), .5), 0)
        self.assertGreaterEqual(swing_runs(self.rendered('yellow_swing', repeat=2), .5), 1)
        self.assertGreaterEqual(figure_windows(self.rendered('yellow_swing', repeat=2), .5)[0], 90)
        self.assertGreaterEqual(turn_runs(self.rendered('windmill_sway', repeat=2), .5)[1], 1)

    def test_an_entry_can_switch_on_its_move_walls(self):
        # Hustlin' Pirates turns move walls off but sways its chant windmill between walls.
        timeline = {'bpm': 120, 'anchor': 0, 'useMoveWalls': False,
                    'moves': [{'bar': 0, 'beat': 1, 'move': 'windmill_sway', 'repeat': 2},
                              {'bar': 1, 'beat': 1, 'move': 'windmill_sway', 'repeat': 2, 'walls': True}]}
        walls = build_dance.expand(timeline, None)[1]
        self.assertEqual([(wall['beat'], wall['side']) for wall in walls],
                         [(4, 'right'), (5, 'left'), (6, 'right'), (7, 'left')])

    def test_figure_and_yellow_passes_keep_ducks_and_wall_leans(self):
        job = recraft.Recraft.__new__(recraft.Recraft)
        job.timeline = {'useMoveWalls': False, 'useCrouchWalls': True}
        self.assertTrue(job.body_action({'move': 'duck_step'}))
        self.assertFalse(job.body_action({'move': 'stomp_stride'}))  # its walls are off in this timeline
        self.assertTrue(job.body_action({'move': 'stomp_stride', 'walls': True}))
        job.timeline = {'useMoveWalls': True}
        self.assertTrue(job.body_action({'move': 'triplet_scoop'}))
        self.assertFalse(job.body_action({'move': 'duck_step'}))  # crouch walls are off by default

    def test_gate_waivers_need_a_figure_gate_and_a_reason(self):
        waiver = {'gateWaivers': [{'gate': 'figure_pct', 'reason': 'played and liked'},
                                  {'gate': 'yellow_pct', 'reason': 'played and liked'}]}
        self.assertEqual(build_dance.gate_waivers(waiver), {'figure_pct': 'played and liked',
                                                            'yellow_pct': 'played and liked'})
        for bad in ({'gate': 'travel_per_s', 'reason': 'easier'}, {'gate': 'plain_pair_pct', 'reason': ' '}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                build_dance.gate_waivers({'gateWaivers': [bad]})

    def test_repeated_swoop_rotation_joins_without_a_jump(self):
        # Too Easy 1:13: the hold at row 2 made a repeat jump from the low centre at 4.4 units/s.
        notes = []
        for index in range(2):
            notes += dance_moves.place('swoop_rotation', 2 * index, True, stretch=1.33)[0]
        rendered = dance_moves.to_seconds(notes, [], [], 110, 0)[0]
        self.assertFalse(dance_moves.check_sequence(rendered, [], 110, 'swoop', max_speed=3))

    def test_package_carries_a_song_specific_cover_with_file_attributes_and_the_mapper(self):
        track = build_dance.manifest_track(TOO_EASY)
        with TemporaryDirectory() as scratch:
            package, source = Path(scratch) / 'too-easy.synth', Path(scratch) / 'too-easy.json'
            with patch('builtins.print'):
                build_dance.build(TOO_EASY, dance_timeline(TOO_EASY), track, package, source_path=source)
                chart = pack_synth.verify(package, track['sha256'], compatible=True)
            with ZipFile(package) as archive:
                entries = {info.filename: info for info in archive.infolist()}
        cover = 'Connor Price Nic D - Too Easy.png'
        self.assertEqual(list(entries), ['beatmap.meta.bin', 'track.data.json', cover, 'Connor Price Nic D - Too Easy.ogg'])
        self.assertEqual(chart['Artwork'], cover)
        self.assertEqual(entries[cover].external_attr, pack_synth.COVER_EXTERNAL_ATTR)
        self.assertEqual(chart['Beatmapper'], 'Grumbo')

    def test_flipping_stacks_line_up_and_crossed_arms_keep_a_small_crossing(self):
        # Yale Yale: top-bottom swaps one or two columns apart played crooked and harder than straight ones.
        G = dance_moves.G

        def pair(beat, left, right):
            return [{'beat': beat, 'hand': 'left', 'x': left[0] * G, 'y': left[1] * G},
                    {'beat': beat, 'hand': 'right', 'x': right[0] * G, 'y': right[1] * G}]
        notes = pair(0, (-1, 3), (0, -3)) + pair(1, (0, -3), (1, 3)) + pair(2, (1, 3), (-1, -3)) + pair(3.5, (-2, 1), (0, -3))
        self.assertEqual(dance_moves.straighten_flips(notes), 3)
        columns = [round(note['x'] / G, 2) for note in notes]
        self.assertEqual(columns[:4], [0, 0, 0, 0])
        self.assertEqual(columns[4:6], [.5, -.5])  # crossed arms: one column of crossing is left
        self.assertEqual(columns[6:], [-2, 0])  # the same hand stays on top: a tilted pair, not a flip

    def test_track_data_can_be_written_as_utf16_like_the_references(self):
        import pyzipper
        track = build_dance.manifest_track(TOO_EASY)
        with TemporaryDirectory() as scratch, patch.object(pack_synth, 'TRACK_DATA_ENCODING', 'utf-16'):
            package, source = Path(scratch) / 'too-easy.synth', Path(scratch) / 'too-easy.json'
            with patch('builtins.print'):
                self.assertFalse(build_dance.build(TOO_EASY, dance_timeline(TOO_EASY), track, package, source_path=source))
                pack_synth.verify(package, track['sha256'], compatible=True)
            with pyzipper.AESZipFile(package) as archive:
                archive.setpassword(pack_synth.ZIP_PASSWORD)
                data = archive.read('track.data.json')
        self.assertTrue(data.startswith(bytes([0xff, 0xfe])))
        self.assertEqual(json.loads(data.decode('utf-16'))['mapper'], 'Grumbo')

    def test_widen_moves_outer_columns_and_keeps_the_centre(self):
        self.assertEqual(dance_moves.widened(2, 1.5), 2)
        self.assertEqual(dance_moves.widened(-1, 1.5), -1)
        self.assertEqual(dance_moves.widened(4, 1.5), 5)
        self.assertEqual(dance_moves.widened(-5, 1.5), -5.5)  # capped inside the 0.82 side reach
        self.assertEqual(dance_moves.widened(4, 1), 4)

    def test_recraft_peak_window_splits_repeats_and_drops_nearby_accents(self):
        timeline = {'bpm': 120, 'anchor': 0,
                    'moves': [{'bar': 0, 'beat': 1, 'move': 'bass_pocket', 'repeat': 2}],
                    'accents': [{'bar': 1, 'beat': 1.25, 'hand': 'left', 'gx': 0, 'gy': 0},
                                {'bar': 1, 'beat': 3, 'hand': 'left', 'gx': 0, 'gy': 0}]}
        job = recraft.Recraft.__new__(recraft.Recraft)
        out = job.cleared(timeline, 4)
        self.assertEqual(len(timeline['moves']), 1)  # the input is left alone
        self.assertEqual([recraft.start(entry) for entry in out['moves']], [0, 4])
        self.assertIn(0, out['moves'][1]['skip'])
        self.assertNotIn('repeat', out['moves'][1])
        self.assertEqual([accent['beat'] for accent in out['accents']], [3])

    def test_bounce_keeps_rail_ends_and_an_overhead_arc_side(self):
        G = dance_moves.G
        way = [(0, -3 * G, G), (.5, -1.5 * G, 2.5 * G), (1, 0, 3 * G), (1.5, 2 * G, G)]
        shaped = dance_moves.bounced(way, 2.5, 1)
        self.assertEqual(shaped[0], way[0])
        self.assertAlmostEqual(shaped[-1][1], way[-1][1])
        self.assertAlmostEqual(shaped[-1][2], way[-1][2])
        self.assertGreater(max(y for _, _, y in shaped), 3 * G)  # the arc grows instead of flipping into a dip
        self.assertGreater(min(y for _, _, y in shaped), 0)
        short = [way[0], (.4, -1.5 * G, 2.5 * G)]
        self.assertIs(dance_moves.bounced(short, 2.5, 1), short)  # shorter than half a beat: unchanged

    def test_standout_peak_needs_a_distinct_shape(self):
        neighbours = [{'time': t / 4, 'hand': hand, 'x': x + (.1 if t % 2 else 0), 'y': 0}
                      for t in range(16) for hand, x in (('left', -.25), ('right', .14))]
        with patch('builtins.print'):
            self.assertFalse(music_peaks.assess(neighbours, 2, .5)[0])
            high = [note if note['time'] != 2 or note['hand'] != 'right' else {**note, 'y': .55}
                    for note in neighbours]
            self.assertTrue(music_peaks.assess(high, 2, .5)[0])
            self.assertFalse(music_peaks.assess(neighbours, 2.2, .5)[0])  # no target within 40 ms

    def test_dodge_cue_needs_a_wall_and_an_open_side_lean(self):
        cue = [{'time': 3, 'hand': 'left', 'kind': 'dodge', 'name': 'Easy chant'}]
        chart = {'notes': [{'time': 3.05, 'hand': 'left', 'x': -.35, 'y': 0}],
                 'walls': [{'time': 3.02, 'side': 'right'}]}
        with patch('builtins.print'):
            self.assertFalse(build_dance.review_music_cues(chart, cue))
            chart['walls'][0]['side'] = 'left'
            self.assertEqual(build_dance.review_music_cues(chart, cue), ['Easy chant at 3.000s'])
            chart['walls'][0]['side'] = 'right'
            chart['notes'][0]['x'] = -.1
            self.assertEqual(build_dance.review_music_cues(chart, cue), ['Easy chant at 3.000s'])

    def test_fitting_moves_lists_larger_options_that_join_their_neighbours(self):
        track = build_dance.manifest_track(BEGGIN)
        timeline = dance_timeline(BEGGIN)
        moves = sorted(timeline['moves'], key=build_dance.beat_index)
        index = next(i for i, entry in enumerate(moves) if entry['move'] == 'double_windmill')
        options = build_dance.fitting_moves(timeline, track, index, names=['double_windmill', 'propeller',
                                                                         'chop_rotation'])
        self.assertTrue(options)
        sizes = [size for size, *_ in options]
        self.assertEqual(sizes, sorted(sizes, reverse=True))
        self.assertIn('double_windmill', [name for _, name, _ in options])


if __name__ == '__main__':
    unittest.main()
