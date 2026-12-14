"""Building a timeline: flow checks, cues, waivers, strong-hit release and the publish safeguards."""

from contextlib import redirect_stdout
from io import StringIO
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from mastersynth.build import build_dance
from mastersynth.gates.audit_charts import movement
from mastersynth.gates.dance_metrics import load_synth
from mastersynth.music import music_peaks
from mastersynth.shared.fixtures import (BEGGIN, BLKKK, GOOBA, REPOSITORY, TOO_EASY, UNDER_CONTROL, WATER,
                                         dance_timeline)
from mastersynth.shared.paths import DATA


class BuildTests(unittest.TestCase):
    def test_check_only_is_read_only(self):
        with TemporaryDirectory() as scratch:
            isolated = Path(scratch)
            inputs = ('timing.json', f'dance/{BLKKK}.timeline.json',
                      f'analysis/{BLKKK}-beats.json', f'analysis/{BLKKK}-peaks.json')
            for name in inputs:
                target = isolated / 'data' / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(DATA / name, target)
            comparison = isolated / 'baseline.json'
            shutil.copyfile(DATA / 'dance' / f'{BLKKK}.timeline.json', comparison)
            before = {path: path.read_bytes() for path in isolated.rglob('*') if path.is_file()}
            cmd = [sys.executable, '-B', '-X', 'utf8', '-m', 'mastersynth', 'build', BLKKK, '--check-only']
            run = dict(cwd=REPOSITORY, env={**os.environ, 'MASTERSYNTH_ROOT': str(isolated)},
                       capture_output=True, text=True, encoding='utf-8')
            result = subprocess.run([*cmd, '--bars', '-28', '-26'], check=True, **run)
            self.assertIn('Bars [-28, -26)', result.stdout)
            self.assertIn('Source flow checks passed', result.stdout)
            cue_result = subprocess.run([*cmd, '--bars', '71', '72', '--cues', '--compare', str(comparison)],
                                        check=True, **run)
            counts = re.findall(r'^  (candidate|baseline): (\d+) targets', cue_result.stdout, re.MULTILINE)
            self.assertEqual([label for label, _ in counts], ['candidate', 'baseline'])
            self.assertEqual(counts[0][1], counts[1][1])  # the timeline compared with itself
            self.assertIn('kick   bass  voice  snare    hat', cue_result.stdout)
            cue_rows = [line for line in cue_result.stdout.splitlines() if '71  1.333' in line]
            self.assertEqual(len(cue_rows), 1)
            self.assertIn('left', cue_rows[0])
            self.assertIn('right', cue_rows[0])
            bad = subprocess.run([*cmd, '--publish'], **run)
            self.assertNotEqual(bad.returncode, 0)
            after = {path: path.read_bytes() for path in isolated.rglob('*') if path.is_file()}
            self.assertEqual(before, after)
            subprocess.run(cmd[:-1], check=True, **run)
            self.assertEqual(set(path for path in isolated.rglob('*') if path.is_file()) - set(before),
                             {isolated / 'data' / 'dance' / f'{BLKKK}.json'})
            self.assertFalse((isolated / 'Songs').exists())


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
                    cmd = [sys.executable, '-B', '-X', 'utf8', '-m', 'mastersynth', 'audit', '--package', str(package)]
                    result = subprocess.run(cmd, check=True, cwd=REPOSITORY, capture_output=True, text=True,
                                            encoding='utf-8')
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
            prep = root / 'data'
            audio = prep / track['audio']
            audio.parent.mkdir(parents=True)
            shutil.copyfile(DATA / track['audio'], audio)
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
                        patch.object(build_dance, 'DATA', prep), \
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


    def test_an_entry_can_switch_on_its_move_walls(self):
        # Hustlin' Pirates turns move walls off but sways its chant windmill between walls.
        timeline = {'bpm': 120, 'anchor': 0, 'useMoveWalls': False,
                    'moves': [{'bar': 0, 'beat': 1, 'move': 'windmill_sway', 'repeat': 2},
                              {'bar': 1, 'beat': 1, 'move': 'windmill_sway', 'repeat': 2, 'walls': True}]}
        walls = build_dance.expand(timeline, None)[1]
        self.assertEqual([(wall['beat'], wall['side']) for wall in walls],
                         [(4, 'right'), (5, 'left'), (6, 'right'), (7, 'left')])


    def test_gate_waivers_need_a_figure_gate_and_a_reason(self):
        waiver = {'gateWaivers': [{'gate': 'figure_pct', 'reason': 'played and liked'},
                                  {'gate': 'yellow_pct', 'reason': 'played and liked'}]}
        self.assertEqual(build_dance.gate_waivers(waiver), {'figure_pct': 'played and liked',
                                                            'yellow_pct': 'played and liked'})
        for bad in ({'gate': 'travel_per_s', 'reason': 'easier'}, {'gate': 'plain_pair_pct', 'reason': ' '}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                build_dance.gate_waivers({'gateWaivers': [bad]})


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


    def test_unchanged_finds_a_changed_preview_chart(self):
        bojack = 'DhjtT3ojvFU'  # the shortest song, so the two builds stay quick
        track = build_dance.manifest_track(bojack)
        with TemporaryDirectory() as scratch:
            isolated = Path(scratch)
            inputs = ['timing.json', f'dance/{bojack}.timeline.json', f'dance/{bojack}.json', track['audio'],
                      f'covers/{bojack}.png', *(f'analysis/{path.name}' for path in (DATA / 'analysis').glob(f'{bojack}-*'))]
            for name in inputs:
                target = isolated / 'data' / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(DATA / name, target)
            (isolated / 'Songs').mkdir()
            shutil.copyfile(REPOSITORY / track['output'], isolated / track['output'])
            cmd = [sys.executable, '-B', '-X', 'utf8', '-m', 'mastersynth', 'unchanged', bojack]
            run = dict(cwd=REPOSITORY, env={**os.environ, 'MASTERSYNTH_ROOT': str(isolated)},
                       capture_output=True, text=True, encoding='utf-8')
            result = subprocess.run(cmd, **run)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('1 of 1 unchanged', result.stdout)
            preview = isolated / 'data' / 'dance' / f'{bojack}.json'
            preview.write_bytes(preview.read_bytes().replace(b'"notes"', b'"notes" ', 1))
            result = subprocess.run(cmd, **run)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn('(preview chart)', result.stdout)


if __name__ == '__main__':
    unittest.main()
