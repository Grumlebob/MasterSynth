"""Build a Master chart from a bar-by-bar dance timeline, check it, and package it.

Usage (from the workspace root):
    python "Chart Prep/build_dance.py" q604eed4ad0
    python "Chart Prep/build_dance.py" q604eed4ad0 --check-only --bars 2 4 --cues
    python "Chart Prep/build_dance.py" q604eed4ad0 --publish
    python "Chart Prep/build_dance.py" q604eed4ad0 --output "C:/Temp/BLKKK test.synth"
    python "Chart Prep/build_dance.py" q604eed4ad0 --fit 12      moves that fit bar 12, largest first

The default build resolves dance/<id>.timeline.json into dance/<id>.json for the preview.
Use --publish to update the verified Songs/ export. Use --output to write a package at
an explicit path. Use --variant NAME to build dance/<id>-<name>.timeline.json with
its own preview and a local export outside Songs/. Both use the song's timing analysis.
"""

import argparse
from bisect import bisect_left
from collections import defaultdict
import json
import math
from pathlib import Path
import re
import shutil
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory

import numpy as np

PREP = Path(__file__).resolve().parent
ROOT = PREP.parent
sys.path.insert(0, str(PREP))

import dance_metrics  # noqa: E402
from dance_moves import (G, MOVES, MOVE_FAMILIES, PREFERRED_VARIANTS, check_sequence, place,  # noqa: E402
                         straighten_flips, to_seconds)
import dance_moves  # noqa: E402
import pack_synth  # noqa: E402


SILENT = .45  # an optional target is dropped when no band reaches this onset strength
SUBS = {0: '0', .25: '1/4', 1 / 3: '1/3', .5: '1/2', 2 / 3: '2/3', .75: '3/4'}


def manifest_track(video_id):
    manifest = json.loads((PREP / 'timing.json').read_text(encoding='utf-8-sig'))
    for track in [*manifest['tracks'], manifest['comparison']]:
        if track['videoId'] == video_id:
            return track
    raise SystemExit(f'{video_id} is not in timing.json')


def beat_index(entry):
    """Timeline positions use musical counting: bar N, beat 1..4 (fractions allowed, e.g. 2.5)."""
    return entry['bar'] * 4 + (entry.get('beat', 1) - 1)


class OnsetLookup:
    def __init__(self, video_id, timeline=None):
        path = PREP / 'analysis' / f'{video_id}-beats.json'
        data = json.loads(path.read_text(encoding='utf-8'))
        if timeline and (not math.isclose(data['bpm'], timeline['bpm'], abs_tol=.000001)
                         or not math.isclose(data['anchorSeconds'], timeline['anchor'], abs_tol=.000001)):
            raise ValueError(f'{path.name} uses a different grid. Regenerate it with song_analysis.py '
                             f'{video_id} --bpm {timeline["bpm"]} --anchor {timeline["anchor"]}.')
        self.by_beat = {b['beat']: b for b in data['beats']}

    def bands_at(self, beat_position):
        whole = math.floor(beat_position + 1e-8)
        frac = beat_position - whole
        sub = min(SUBS, key=lambda s: abs(s - frac))
        if abs(sub - frac) > .02 or whole not in self.by_beat:
            return None
        return self.by_beat[whole]['onsets'].get(SUBS[sub])

    def strength(self, beat_position):
        values = self.bands_at(beat_position)
        return max(values.values()) if values else None


def expand(timeline, onsets):
    notes, walls, crouches, log = [], [], [], []
    previous = None
    song_feel = timeline.get('feel', '').split(':')[0].strip()  # 'straight' or 'triplet' (text after ':' is a note)
    for entry in sorted(timeline['moves'], key=beat_index):
        name = entry['move']
        if name not in MOVES and name not in dance_moves.RETIRED:
            raise SystemExit(f'Unknown move {name!r} at bar {entry["bar"]}')
        move = dance_moves.move(name)
        if song_feel in ('straight', 'triplet') and move['feel'] not in (song_feel, 'any'):
            raise SystemExit(f'{name} at bar {entry["bar"]} is a {move["feel"]} move; this song is {song_feel}')
        start = beat_index(entry)
        repeat = entry.get('repeat', 1)
        if type(repeat) is not int or repeat < 1:
            raise SystemExit(f'{name} at bar {entry["bar"]}: repeat must be a positive integer')
        alternate = entry.get('alternate', move['follow'] == 'mirror')
        if repeat > 1 and alternate and move['follow'] == 'same':
            raise SystemExit(f'{name} at bar {entry["bar"]}: follow is "same", do not alternate it')
        if repeat > 1 and not alternate and move['follow'] == 'mirror':
            raise SystemExit(f'{name} at bar {entry["bar"]}: follow is "mirror", set "alternate": true')
        if previous is not None and start < previous:
            raise SystemExit(f'{name} at bar {entry["bar"]} overlaps the previous move (ends at beat {previous})')
        skip = entry.get('skip', [])  # beats (relative to each repetition's start) whose targets are removed
        for k in range(repeat):
            mirror = bool(entry.get('mirror', False)) ^ (alternate and k % 2 == 1)
            rep_start = start + k * move['beats']
            n, w, c = place(name, rep_start, mirror, entry.get('vflip', False),
                            entry.get('lift', 0), entry.get('shift', 0),
                            stretch=entry.get('stretch', timeline.get('stretch', 1)),
                            widen=entry.get('widen', timeline.get('widen', 1)),
                            beat_seconds=60 / timeline['bpm'],
                            bounce=entry.get('bounce', 0 if move.get('shaped') else timeline.get('bounce', 0)),
                            bounce_period=entry.get('bouncePeriod', timeline.get('bouncePeriod', 1)))
            for note in n:
                if note.get('rail') and note['rail'][-1][0] > rep_start + move['beats'] + 1e-8:
                    raise SystemExit(f'{name} at bar {entry["bar"]}: {note["hand"]} rail ends outside the move')
                if any(abs(note['beat'] - rep_start - s) < .01 for s in skip):
                    log.append(f'skipped {note["hand"]} target at beat {note["beat"]:.2f} ({name}, bar {entry["bar"]})')
                    continue
                if note.pop('optional', False):
                    strength = onsets.strength(note['beat']) if onsets else None
                    if strength is not None and strength < SILENT:
                        log.append(f'dropped silent optional {note["hand"]} target at beat {note["beat"]:.2f}')
                        continue
                notes.append(note)
            if entry.get('walls', timeline.get('useMoveWalls', True)):  # an entry may switch its move's walls on
                walls.extend(w)
            crouches.extend(c)
        previous = start + repeat * move['beats']
    for accent in timeline.get('accents', []):
        b = beat_index(accent)
        note = {'beat': b, 'hand': accent['hand'], 'x': round(accent['gx'] * G, 4),
                'y': round(accent['gy'] * G, 4), 'move': 'accent'}
        if accent.get('rail'):
            note['rail'] = [[beat_index(p), round(p['gx'] * G, 4), round(p['gy'] * G, 4)] for p in accent['rail']]
        notes.append(note)
    walls.extend({'beat': beat_index(w), 'side': w['side']} for w in timeline.get('walls', []))
    crouches.extend({'beat': beat_index(c)} for c in timeline.get('crouches', []))
    return notes, walls, crouches, log


def required_on_silence(notes, onsets):
    quiet = []
    for note in notes:
        strength = onsets.strength(note['beat']) if onsets else None
        if strength is not None and strength < .3:
            quiet.append(f'{note["hand"]} {note["move"]} target at beat {note["beat"]:.2f} has no audible onset ({strength:.2f})')
    return quiet


def pack_dance(source_path, audio_path, target, artwork):
    """Keep the original dance entry point using the shared source and archive format."""
    pack_synth.pack(source_path, audio_path, target, artwork)


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with NamedTemporaryFile('w', encoding='utf-8', dir=path.parent, delete=False, suffix='.tmp') as handle:
            temp = Path(handle.name)
            json.dump(data, handle, ensure_ascii=False, allow_nan=False, indent=1)
        temp.replace(path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def chart_signature(chart):
    """What the player meets in a loaded chart: targets with their rails, walls and ducks, rounded."""
    def r(values):
        return tuple(round(value, 3) for value in values)
    notes = sorted((round(n['time'], 3), n['hand'], round(n['x'], 3), round(n['y'], 3),
                    tuple(r(point) for point in n.get('rail') or ())) for n in chart['notes'])
    walls = sorted((round(w['time'], 3), w.get('type'), round(w.get('x', 0), 3)) for w in chart.get('walls', ()))
    return notes, walls, sorted(round(c, 3) for c in chart.get('crouches', ()))


def final_guard(video_id, timeline, built, published):
    """A final song (timeline 'final') may be repackaged, never rechoreographed."""
    if chart_signature(built) != chart_signature(published):
        final = timeline['final']
        raise SystemExit(f'{video_id} is final since {final.get("date")} ({final.get("reason", "")}), and this build '
                         'changes its targets, rails, walls or ducks. Remove "final" from the timeline to change it on purpose.')


def gate_waivers(timeline):
    """{gate: reason} from the timeline's gateWaivers: a style the user played and liked keeps its gate."""
    waivers = {}
    for waiver in timeline.get('gateWaivers', ()):
        gate, reason = waiver.get('gate'), str(waiver.get('reason', '')).strip()
        if gate not in dance_metrics.WAIVABLE or not reason:
            raise ValueError(f'gateWaivers needs a gate from {sorted(dance_metrics.WAIVABLE)} and a reason')
        waivers[gate] = reason
    return waivers


def render_source(video_id, timeline, track, *, title=None, crouch_walls=None):
    bpm, anchor = timeline['bpm'], timeline['anchor']
    if timeline.get('movementProfile', 'balanced') not in dance_metrics.MOVEMENT_PROFILES:
        raise ValueError('movementProfile must be balanced or phrase-led.')
    gate_waivers(timeline)
    if not math.isfinite(bpm) or bpm <= 0 or not math.isfinite(anchor) or anchor < 0:
        raise ValueError('Timeline needs a positive BPM and a nonnegative, finite anchor.')
    onsets = OnsetLookup(video_id, timeline) if (PREP / 'analysis' / f'{video_id}-beats.json').exists() else None
    beat_notes, beat_walls, beat_crouches, log = expand(timeline, onsets)
    if onsets is None:
        log.append('warning: onset analysis is missing; optional targets were kept')
    beat_notes.sort(key=lambda note: (note['beat'], note['hand']))
    straightened = straighten_flips(beat_notes) if timeline.get('straightenFlips', True) else 0
    if straightened:
        log.append(f'straightened {straightened} stacked targets that flip top and bottom into one column')
    notes, walls, crouches = to_seconds(beat_notes, beat_walls, beat_crouches, bpm, anchor)
    if crouch_walls is None:
        crouch_walls = timeline.get('useCrouchWalls', False)
    if not crouch_walls and crouches:
        log.append(f'leaving out {len(crouches)} crouch walls (pass --crouches to include them)')
        crouches = []
    problems = check_sequence(notes, walls, bpm, 'chart')
    if crouches:
        from audit_charts import crouch_clearance

        problems.extend(f'{hand} target or rail is above centre ({height:.2f}) at the crouch wall at {time:.3f}s'
                        for hand, time, height in crouch_clearance(notes, crouches))
    finish = timeline.get('finishSeconds')
    duration = track['durationSeconds']
    if not notes:
        problems.append('chart has no targets')
    for note in notes:
        end = note['rail'][-1][0] if note.get('rail') else note['time']
        if not 0 <= note['time'] <= end < duration:
            problems.append(f'{note["hand"]} target at {note["time"]:.3f}s ends at {end:.3f}s outside the audio')
        elif finish is not None and end > finish:
            problems.append(f'{note["hand"]} target at {note["time"]:.3f}s ends at {end:.3f}s after finishSeconds {finish}')
    log.extend(f'note: {line}' for line in required_on_silence(beat_notes, onsets))
    unsupported = [w for w in walls if w['side'] not in ('left', 'right')]
    if unsupported:
        log.append(f'warning: {len(unsupported)} centre walls are not packaged')
    beat = 60 / bpm
    def seconds(entry):  # markers before the audio starts (e.g. a pickup bar) are pinned to 0 s
        return round(max(0.0, anchor + beat_index(entry) * beat), 6)

    bookmarks = [{'time': seconds(s), 'name': s['name']} for s in timeline.get('sections', [])]
    source = {
        'title': title or track['title'], 'artist': track['artist'], 'bpm': bpm,
        # Targets are stored in absolute time; Offset only places the editor's beat grid. Keep it under one beat
        # (working charts use 0-3678 ms; BLKKK's raw 55286 ms anchor is far outside that).
        'offsetMs': pack_synth.editor_offset(anchor * 1000, bpm), 'explicit': bool(track.get('explicit')),
        'videoId': video_id, 'audioSha256': track['sha256'],
        'bookmarks': sorted(bookmarks, key=lambda b: b['time']),
        'walls': [{'time': w['time'], 'side': w['side'], 'x': 0.0, 'y': 0.0} for w in walls if w['side'] in ('left', 'right')],
        'centerWalls': [w for w in walls if w['side'] not in ('left', 'right')],
        'crouches': crouches,
        'lights': [seconds(x) for x in timeline.get('lights', [])],
        'effects': [seconds(x) for x in timeline.get('effects', [])],
        'notes': notes,
    }
    if 'audioName' in track and not title:  # drafts get an Ogg name derived from their own title
        source['audioName'] = track['audioName']
    return source, beat_notes, log, problems


def print_checks(log, problems):
    for line in log:
        print('  ' + line)
    for problem in problems:
        print('  PROBLEM ' + problem)


def repeated_gestures(timeline):
    """Find three-bar runs of the same movement, including mirrors and adjacent aliases."""
    run_start = run_end = repetitions = 0
    family = None
    for entry in sorted(timeline['moves'], key=beat_index):
        start = beat_index(entry)
        name = entry['move']
        next_family = MOVE_FAMILIES.get(name, name)
        repeat = entry.get('repeat', 1)
        if next_family != family or not math.isclose(start, run_end, abs_tol=1e-8):
            if run_end - run_start >= 12 and repetitions > 1:
                yield run_start, run_end, family, repetitions
            run_start, family, repetitions = start, next_family, 0
        run_end = start + dance_moves.move(name)['beats'] * repeat
        repetitions += repeat
    if run_end - run_start >= 12 and repetitions > 1:
        yield run_start, run_end, family, repetitions


def window_problems(timeline, track, entries):
    """Flow problems for a few consecutive move entries rendered on their own."""
    local = {key: timeline[key] for key in ('bpm', 'anchor', 'feel', 'stretch', 'widen', 'bounce', 'bouncePeriod')
             if key in timeline}
    local['moves'] = entries
    try:
        _, _, _, problems = render_source(timeline.get('videoId', 'window'), local,
                                          {**track, 'durationSeconds': math.inf}, crouch_walls=False)
    except SystemExit as error:
        return [str(error)]
    return problems


def move_size(name, stretch=1):
    """Mean same-hand step (grid units) inside one copy of a move: a quick size ranking."""
    notes, _, _ = place(name, 0, stretch=stretch)
    steps = []
    for hand in ('left', 'right'):
        objects = sorted((n for n in notes if n['hand'] in (hand, 'both')), key=lambda n: n['beat'])
        for first, second in zip(objects, objects[1:]):
            x, y = (first['rail'][-1][1:] if first.get('rail') else (first['x'], first['y']))
            steps.append(math.dist((x, y), (second['x'], second['y'])) / G)
    return sum(steps) / len(steps) if steps else 0


def fitting_moves(timeline, track, index, names=None, beats=None):
    """Moves (and mirrors) that can replace timeline['moves'][index] without a jump or overlap.

    Each candidate is rendered between the two entries before it and the entry after it, with the
    song's stretch and bounce. A shorter move that divides the slot is repeated to fill it, so a
    two-beat double_windmill can take a four-beat slot. Returns [(size, name, mirror)], largest first.
    """
    moves = sorted(timeline['moves'], key=beat_index)
    entry = moves[index]
    length = beats or dance_moves.move(entry['move'])['beats'] * entry.get('repeat', 1)
    feel = timeline.get('feel', '').split(':')[0].strip()
    found = []
    for name in names or MOVES:
        move = MOVES[name]
        repeat = length / move['beats']
        if (repeat < 1 or repeat != int(repeat)
                or feel in ('straight', 'triplet') and move['feel'] not in (feel, 'any')):
            continue
        for mirror in (False, True):
            candidate = {'bar': entry['bar'], 'beat': entry.get('beat', 1), 'move': name, 'mirror': mirror}
            if repeat > 1:
                candidate['repeat'] = int(repeat)
            window = moves[max(0, index - 2):index] + [candidate] + moves[index + 1:index + 2]
            if not window_problems(timeline, track, window):
                found.append((move_size(name, timeline.get('stretch', 1)), name, mirror))
    return sorted(found, reverse=True)


def print_window_summary(label, source, start, stop):
    notes = [note for note in source['notes'] if start <= note['time'] < stop]
    rails = sum(bool(note.get('rail')) for note in notes)
    walls = sum(start <= wall['time'] < stop for wall in source['walls'])
    ducks = sum(start <= wall['time'] < stop for wall in source['crouches'])
    print(f'  {label}: {len(notes)} targets ({len(notes) / (stop - start):.2f}/s), {rails} rails, '
          f'{walls} side walls, {ducks} overhead')


def wall_side(wall):
    """Blocked side of a source wall ('side') or a packaged one (type 0 blocks right, 1 left)."""
    if 'side' in wall:
        return wall['side']
    return {0: 'right', 1: 'left'}.get(wall.get('type'))


def review_music_cues(chart, cues, start=0, stop=math.inf):
    """Check recording-specific attacks, rising rails and wall dodges on the supplied hand paths.

    A 'dodge' cue marks a chanted or stop-time syllable that should move the body sideways: a side
    wall within 60 ms blocks the side opposite `hand`, and that hand has a target on its open side
    within 120 ms.
    """
    from audit_charts import interpolate, points

    failures = []
    tolerance = .025
    for cue in cues:
        seconds, hand = cue['time'], cue['hand']
        kind, name = cue['kind'], cue['name']
        height = cue.get('minY', -math.inf)
        if not (math.isfinite(seconds) and seconds >= 0 and hand in ('left', 'right')
                and kind in ('hit', 'rise', 'dodge') and name.strip()):
            raise ValueError(f'Invalid musical cue {cue!r}')
        if 'minY' in cue and not math.isfinite(height):
            raise ValueError(f'Invalid cue height for {name}')
        if cue.get('shape', 'any') not in ('any', 'joined'):
            raise ValueError(f'Invalid cue shape for {name}: any or joined (a yellow two-hand target)')
        joined = cue.get('shape') == 'joined'
        if not start <= seconds < stop:
            continue
        matched = False
        if kind == 'dodge':
            blocked = 'right' if hand == 'left' else 'left'
            side = -1 if hand == 'left' else 1
            walled = any(abs(wall['time'] - seconds) <= .06 and wall_side(wall) == blocked
                         for wall in chart.get('walls', ()))
            leaning = any(note['hand'] in (hand, 'both') and abs(note['time'] - seconds) <= .12
                          and side * note['x'] >= .27 for note in chart['notes'])
            matched = walled and leaning
        for note in chart['notes'] if kind != 'dodge' else ():
            if note['hand'] not in (hand, 'both') or joined and note['hand'] != 'both':
                continue
            if kind == 'hit':
                matched = abs(note['time'] - seconds) <= tolerance and note['y'] >= height
            elif note.get('rail') and note['time'] + .10 <= seconds <= note['rail'][-1][0] + tolerance:
                _, y = interpolate(points(note), seconds)
                matched = y >= height and y - note['y'] >= .20
            if matched:
                break
        print(f'  {"ok" if matched else "FAIL"} cue {seconds:.3f}s | {name} | {hand} {kind}')
        if not matched:
            failures.append(f'{name} at {seconds:.3f}s')
    return failures


def print_cue_grid(onsets, pairing, start, stop, anchor, beat_seconds, feel):
    subdivisions = (0, 1 / 3, 2 / 3) if feel == 'triplet' else (0, .25, .5, .75)
    bands = ('kick', 'bass', 'voice', 'snare', 'hat')
    heads = defaultdict(list)
    for beat_note, note in pairing:
        beat = beat_note['beat']
        whole = math.floor(beat + 1e-8)
        if not start <= whole < stop:
            continue
        offset = beat - whole
        sub = min(SUBS, key=lambda candidate: abs(candidate - offset))
        if abs(sub - offset) > 1e-5:
            sub = offset
        target = f'{note["hand"]} ({note["x"]/G:.2f}, {note["y"]/G:.2f})'
        if note.get('rail'):
            target += f' to {note["rail"][-1][0]:.3f}s'
        heads[whole, sub].append(target)
    print('  Mixed-audio onset strengths by band (1.00 = band’s 97th percentile).')
    print('  bar   beat     Ogg s   kick   bass  voice  snare    hat  targets (grid steps) and rail ends')
    by_beat = defaultdict(set)
    for whole, sub in heads:
        by_beat[whole].add(sub)
    for whole in range(start, stop):
        for sub in sorted(by_beat[whole].union(subdivisions)):
            seconds = anchor + (whole + sub) * beat_seconds
            if seconds < 0:
                continue
            values = onsets.bands_at(whole + sub) or {}
            strengths = ' '.join(f'{values[band]:6.2f}' if band in values else '      –' for band in bands)
            targets = ', '.join(heads.get((whole, sub), ()))
            print(f'  {whole // 4:3d}  {whole % 4 + 1 + sub:5.3f}  {seconds:8.3f} {strengths}  {targets}')


def standout_peaks(video_id, track, timeline, notes, start=0, stop=math.inf, save=True):
    """Print the recording's standout hits and whether each gets a clear target. Return failures."""
    import music_peaks

    if not notes or 'audio' not in track:
        return []
    try:
        found = music_peaks.candidates(video_id, track, save)
    except FileNotFoundError:
        print('  standout peaks skipped: no cached peaks and no prepared audio')
        return []
    first, last = music_peaks.chart_span(notes)
    peaks = music_peaks.required(found, first, last)
    return music_peaks.review(notes, peaks, 60 / timeline['bpm'], timeline.get('peakWaivers', ()),
                              start, stop)


def strong_hit_floor(track, timeline):
    """Return the release threshold for this recording and chart."""
    import music_peaks

    exception = track.get('strongHitFloorException')
    if exception is not None:
        if not isinstance(exception, dict):
            raise ValueError('strongHitFloorException needs an acoustic or legacy-final kind and a reason.')
        kind = exception.get('kind')
        reason = exception.get('reason')
        if kind not in ('acoustic', 'legacy-final') or not isinstance(reason, str) or not reason.strip():
            raise ValueError('strongHitFloorException needs an acoustic or legacy-final kind and a reason.')
        if kind == 'acoustic' or timeline.get('final'):
            return music_peaks.LEGACY_STRONG_HIT_GOAL
    return music_peaks.STRONG_HIT_GOAL


def strong_hit_review(video_id, track, timeline, notes, save=True, *, packaged=False):
    """Report source coverage for editing and require evidence for packaged releases."""
    import music_peaks

    floor = strong_hit_floor(track, timeline)
    waived = gate_waivers(timeline).get('strong_hit_pct')
    scope = 'packaged' if packaged else 'source'
    try:
        hits = music_peaks.strong_hits(video_id, track, save) if 'audio' in track else []
    except FileNotFoundError:
        hits = []
    covered, total = music_peaks.hit_counts(notes, hits)
    meets_floor = total > 0 and 100 * covered >= floor * total
    failed = packaged and not meets_floor and not waived
    state = 'ok' if meets_floor else 'waived' if waived else 'FAIL' if failed else 'review'
    result = (f'{covered}/{total} ({100 * covered / total:.2f}%) within {music_peaks.HIT_MATCH * 1000:.0f} ms'
              if total else 'no detected hits in the mapped span')
    print(f'  {state} {scope} strong hits: {result} (minimum {floor}%)'
          + (f'; waived: {waived}' if not meets_floor and waived else ''))
    return ['strong hits'] if failed else []


def quiet_bars(timeline, onsets, notes):
    """Bars much quieter than the song that still carry at least its typical number of targets."""
    anchor, beat = timeline['anchor'], 60 / timeline['bpm']
    levels = defaultdict(list)
    for entry in onsets.by_beat.values():
        levels[entry['bar']].append(entry['rms'])
    counts = defaultdict(int)
    for note in notes:
        counts[math.floor((note['time'] - anchor) / (4 * beat))] += 1
    charted = sorted(bar for bar in levels if counts[bar])
    if not charted:
        return []
    loud = float(np.median([np.mean(levels[bar]) for bar in charted]))
    typical = float(np.median([counts[bar] for bar in charted]))
    return [(bar, float(np.mean(levels[bar])) / loud, counts[bar]) for bar in charted
            if np.mean(levels[bar]) < .6 * loud and counts[bar] >= typical]


def review_flow(video_id, timeline, track, bars, crouch_walls, *, comparison=None, cues=False):
    """Audit the rendered source and show the entry and exit paths for a selected range."""
    from audit_charts import movement

    source, beat_notes, log, problems = render_source(video_id, timeline, track, crouch_walls=crouch_walls)
    print_checks(log, problems)
    warnings = movement(source) if not problems else []
    anchor, beat_seconds = timeline['anchor'], 60 / timeline['bpm']
    if bars:
        start, stop = (bar * 4 for bar in bars)
        start_time, stop_time = (round(anchor + bound * beat_seconds, 6) for bound in (start, stop))
        print(f'Bars [{bars[0]}, {bars[1]}) | {start_time:.3f}–{stop_time:.3f}s Ogg')
        pairing = list(zip(beat_notes, source['notes']))
        print_window_summary('candidate', source, start_time, stop_time)
        if comparison is not None:
            label, baseline = comparison
            if any(not math.isclose(timeline[key], baseline[key], rel_tol=0, abs_tol=1e-8)
                   for key in ('anchor', 'bpm')):
                raise ValueError(f'{label} uses a different grid. Compare variants with the same BPM and anchor.')
            baseline_source, _, _, baseline_problems = render_source(video_id, baseline, track,
                                                                      crouch_walls=crouch_walls)
            print_window_summary(label, baseline_source, start_time, stop_time)
            if baseline_problems:
                print(f'  {label} has {len(baseline_problems)} source flow problem(s).')
        for hand in ('left', 'right'):
            path = [(b, n) for b, n in pairing if n['hand'] in (hand, 'both')]
            begin = bisect_left(path, start, key=lambda pair: pair[0]['beat'])
            end = bisect_left(path, stop, key=lambda pair: pair[0]['beat'])
            if begin == end:
                print(f'  {hand}: no target heads in the selected window')
            for index in sorted({begin - 1, begin, end - 1, end}):
                if not 0 <= index < len(path):
                    continue
                b, note = path[index]
                bar, offset = divmod(b['beat'], 4)
                tail = note['rail'][-1][0] if note.get('rail') else note['time']
                transition = ''
                if index:
                    prior = path[index - 1][1]
                    end_time, x, y = prior['rail'][-1] if prior.get('rail') else (prior['time'], prior['x'], prior['y'])
                    gap = note['time'] - end_time
                    speed = math.dist((x, y), (note['x'], note['y'])) / gap if gap > 0 else math.inf
                    transition = f', gap {gap * 1000:.0f} ms from {end_time:.3f}s, {speed:.2f} units/s'
                print(f'  {hand} bar {int(bar)} beat {offset + 1:.3f} {b["move"]}: '
                      f'{note["time"]:.3f}s, tail {tail:.3f}s{transition}')
        local = [(name, time, value) for name, time, value in warnings if start_time <= time < stop_time]
        for name, time, value in sorted(local, key=lambda flag: flag[1]):
            print(f'  review {time:.3f}s | {name} | {value:.3f}')
        if cues:
            onsets = OnsetLookup(video_id, timeline)
            feel = timeline.get('feel', '').split(':')[0].strip()
            print_cue_grid(onsets, pairing, start, stop, anchor, beat_seconds, feel)
    if problems:
        raise SystemExit(f'{len(problems)} source flow problem(s)')
    for first, last, family, repetitions in repeated_gestures(timeline):
        if not bars or first < stop and last > start:
            print(f'  variety {anchor + first * beat_seconds:.3f}–{anchor + last * beat_seconds:.3f}s | '
                  f'{family}, {repetitions} repetitions over {(last - first) / 4:g} bars')
    print(f'Source flow checks passed. {len(warnings)} advisory audit flags across the full song.')
    dance_metrics.challenge_report(source)
    review_music_cues(source, timeline.get('musicalCues', ()),
                      start_time if bars else 0, stop_time if bars else math.inf)
    standout_peaks(video_id, track, timeline, source['notes'],
                   start_time if bars else 0, stop_time if bars else math.inf, save=False)
    strong_hit_review(video_id, track, timeline, source['notes'], save=False)
    if (PREP / 'analysis' / f'{video_id}-beats.json').exists():
        for bar, level, count in quiet_bars(timeline, OnsetLookup(video_id, timeline), source['notes']):
            if not bars or bars[0] <= bar < bars[1]:
                print(f'  review bar {bar} | {level:.0%} of the song\'s loudness with {count} targets: '
                      'give the drop in energy space, a hold or a single accent')
    print('Run a build to validate packaged ticks, archive layout and dance metrics.')


def build(video_id, timeline, track, output=None, title=None, crouch_walls=None,
          *, source_path=None):
    source, _, log, problems = render_source(video_id, timeline, track, title=title, crouch_walls=crouch_walls)
    print_checks(log, problems)
    if problems:
        raise SystemExit(f'{len(problems)} flow problem(s); fix the timeline')
    editable_source = source_path or PREP / 'dance' / f'{video_id}.json'
    write_json(editable_source, source)
    if output is None:
        print(f'  preview source: {editable_source}')
        return []
    cover = PREP / 'covers' / f'{video_id}.png'
    output.parent.mkdir(parents=True, exist_ok=True)
    pack_dance(editable_source, PREP / track['audio'], output, cover if cover.exists() else None)
    if source_path is None:
        print(f'  editable source: {editable_source}')
    failed = dance_metrics.report(output, sections=True, profile=timeline.get('movementProfile', 'balanced'),
                                  waivers=gate_waivers(timeline))
    print('  standout peaks (music_peaks.py): each needs a clear target or a peakWaivers reason')
    if standout_peaks(video_id, track, timeline, source['notes']):
        failed.append('standout peaks')
    packed_notes = dance_metrics.load_synth(output)['notes']
    failed.extend(strong_hit_review(video_id, track, timeline, packed_notes, packaged=True))
    return failed


def review_package(path, cues=()):
    from audit_charts import movement

    chart = dance_metrics.load_synth(path)
    failed = dance_metrics.challenge_report(chart)
    failed.extend(review_music_cues(chart, cues))
    chart['walls'] = [{'time': wall['time'], 'side': ('right', 'left')[wall['type']]}
                      for wall in chart['walls'] if wall['type'] in (0, 1)]
    warnings = movement(chart)
    for kind, seconds, value in warnings:
        print(f'  PROBLEM {seconds:.3f}s | {kind} | {value:.3f}')
    if warnings:
        failed.append('packaged movement audit')
    return failed


def sampler(video_id, output):
    """Preferred moves for this feel, with space to reset between them."""
    track = manifest_track(video_id)
    analysis = json.loads((PREP / 'analysis' / f'{video_id}-beats.json').read_text(encoding='utf-8'))
    bpm, anchor = analysis['bpm'], analysis['anchorSeconds']
    straight = bpm < 120  # the 96 BPM song samples straight moves, the 130 BPM song samples the rest
    feel = 'straight' if straight else 'triplet'
    bar_seconds = 4 * 60 / bpm
    start_bar = math.ceil((4 - anchor) / bar_seconds)
    preferred = []
    for name, move in MOVES.items():
        replacement = PREFERRED_VARIANTS.get(name)
        if move['feel'] not in (feel, 'any') or replacement and MOVES[replacement]['feel'] in (feel, 'any'):
            continue
        preferred.append((name, move))
    for gap_bars in (2, 1):
        bar = start_bar
        moves, sections = [], []
        for name, move in preferred:
            repeat = max(2, 8 // move['beats'])
            sections.append({'bar': bar, 'beat': 1, 'name': f'{name}: {move["technique"][:60]}'})
            moves.append({'bar': bar, 'beat': 1, 'move': name, 'repeat': repeat,
                          'alternate': move['follow'] == 'mirror'})
            bar += math.ceil(repeat * move['beats'] / 4) + gap_bars
        if anchor + bar * bar_seconds <= analysis['durationSeconds'] - 2:
            break
    else:
        raise SystemExit('The sampler does not fit in this song; use a longer song.')
    timeline = {'bpm': bpm, 'anchor': anchor, 'moves': moves, 'sections': sections}
    with TemporaryDirectory(prefix='synth-sampler-') as scratch:
        # Whole-song metrics are informational for the sampler.
        build(video_id, timeline, track, output, title=f'Move Sampler ({feel})',
              source_path=Path(scratch) / 'source.json')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('id', nargs='?')
    parser.add_argument('--sampler', metavar='VIDEO_ID')
    destination = parser.add_mutually_exclusive_group()
    destination.add_argument('--publish', action='store_true', help='Replace the matching Songs/ export after verification.')
    destination.add_argument('--output', type=Path, metavar='FILE', help='Write a package at an explicit path.')
    destination.add_argument('--check-only', action='store_true',
                             help='Check source flow without writing or packaging.')
    parser.add_argument('--bars', nargs=2, type=int, metavar=('START', 'STOP'),
                        help='Show the half-open bar range in --check-only output.')
    parser.add_argument('--compare', type=Path, metavar='TIMELINE',
                        help='Compare the selected window against another timeline file.')
    parser.add_argument('--cues', action='store_true', help='Show the band onsets and chart targets in the selected window.')
    parser.add_argument('--crouches', action=argparse.BooleanOptionalAction, default=None,
                        help='Override the timeline setting for crouch walls.')
    parser.add_argument('--variant', metavar='NAME',
                        help='Use dance/<id>-<name>.timeline.json and a separate preview and export.')
    parser.add_argument('--fit', type=int, metavar='BAR',
                        help='List moves that can replace the first move starting in BAR without a jump, largest first.')
    args = parser.parse_args()
    if args.bars is not None and (not args.check_only or args.bars[0] >= args.bars[1]):
        parser.error('--bars requires --check-only and START must precede STOP')
    if (args.compare or args.cues) and args.bars is None:
        parser.error('--compare and --cues require --check-only with --bars')
    if args.output is not None and args.output.suffix.lower() != '.synth':
        parser.error('--output must end in .synth')
    if args.output is not None and args.output.resolve().is_relative_to((ROOT / 'Songs').resolve()):
        parser.error('use --publish to update Songs/')
    if args.variant is not None and (not re.fullmatch(r'[a-z0-9][a-z0-9-]*', args.variant)
                                     or args.publish or args.sampler):
        parser.error('--variant requires a lowercase name and a song ID, and cannot use --publish or --sampler')
    if args.sampler:
        if args.id or args.output is None:
            parser.error('--sampler requires --output and takes the place of the song ID')
        sampler(args.sampler, args.output)
        return
    if not args.id:
        parser.error('give a video id or --sampler')
    track = manifest_track(args.id)
    stem = f'{args.id}-{args.variant}' if args.variant else args.id
    timeline = json.loads((PREP / 'dance' / f'{stem}.timeline.json').read_text(encoding='utf-8-sig'))
    title = timeline.get('title', f"{track['title']} ({args.variant})") if args.variant else None
    preview = PREP / 'dance' / f'{stem}.json'
    if args.fit is not None:
        moves = sorted(timeline['moves'], key=beat_index)
        index = next((i for i, entry in enumerate(moves) if entry['bar'] == args.fit), None)
        if index is None:
            parser.error(f'no move starts in bar {args.fit}')
        print(f'Bar {args.fit}: replacing {moves[index]["move"]} (mean step in grid units, name, mirror)')
        for size, name, mirror in fitting_moves(timeline, track, index)[:15]:
            print(f'  {size:4.1f}  {name}{"  mirror" if mirror else ""}')
        return
    if args.check_only:
        comparison = None
        if args.compare:
            comparison = args.compare.stem, json.loads(args.compare.read_text(encoding='utf-8-sig'))
        review_flow(args.id, timeline, track, args.bars, args.crouches, comparison=comparison, cues=args.cues)
        return
    target = ROOT / track['output'] if args.publish else args.output
    if target is None:
        build(args.id, timeline, track, title=title, crouch_walls=args.crouches, source_path=preview)
        return
    scratch_parent = ROOT if args.publish else target.parent
    scratch_parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=scratch_parent, prefix='.chart-build-') as scratch:
        output = Path(scratch) / target.name
        source = Path(scratch) / 'chart.json'
        failed = build(args.id, timeline, track, output, title=title, crouch_walls=args.crouches, source_path=source)
        if args.publish or args.variant:
            failed.extend(review_package(output, timeline.get('musicalCues', ())))
            if timeline.get('final') and target.exists():
                final_guard(args.id, timeline, dance_metrics.load_synth(output), dance_metrics.load_synth(target))
        if failed:
            raise SystemExit(f'{len(failed)} gate(s) failed: {", ".join(failed)}. Fix the timeline and rebuild.')
        target.parent.mkdir(parents=True, exist_ok=True)
        output.replace(target)
        if args.publish:
            source.replace(preview)
        elif args.variant:
            shutil.move(source, preview)
        print(f'  {"published" if args.publish else "wrote"} {target}')


if __name__ == '__main__':
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError, RuntimeError) as error:
        raise SystemExit(str(error)) from error
