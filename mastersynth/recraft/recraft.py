"""Rework a dance timeline toward the reference-calibrated gates while keeping its musical plan.

    python -m mastersynth recraft <id>              rewrite dance/<id>.timeline.json
    python -m mastersynth recraft <id> --dry-run    show the plan and the gates, write nothing

Each step renders the changed passage locally (moves, accents, walls and ducks) and keeps a change only
when it adds no flow problem and no audit flag there:

1. Size: stretch 1.33 (heights) and bounce 2.5 (rail scoops) unless the timeline sets them; widen
   (outer columns) grows when travel still falls short.
2. Peaks: each standout peak (music_peaks.py) without a distinct target gets a peak accent. The move
   targets within a quarter beat (then a half, then three quarters) are skipped and the hit gets a high
   V, a joined slam or crown, a low pair or a wide burst, leaning away from any wall, whichever joins its
   neighbours.
3. Runs: double_windmill, chop_rotation or swoop_rotation in the loudest bars until the chart has
   two full-size rotation runs, and a pendulum (or scoop_pendulum) swing, ideally just before one.
4. Enlarge: the smallest moves outside quiet bars, cues and accents become larger moves of the same
   kind (rail moves for rail moves, steps for steps), least used first, until travel and reach pass.

The previous timeline is kept in history.zip as dance/<id>.pre-recraft-<date>.timeline.json.
Review the result with python -m mastersynth build <id> --check-only and at song speed before --publish.
"""

import argparse
import contextlib
import copy
import datetime
import functools
import io
import json
import math
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np

from mastersynth.build import build_dance as bd
from mastersynth.gates import dance_metrics as dm
from mastersynth.music import music_peaks
from mastersynth.gates.audit_charts import movement
from mastersynth.moves.dance_moves import G, MOVES, place, to_seconds
from mastersynth.shared.paths import DATA

KEY_ORDER = ['videoId', 'final', 'bpm', 'anchor', 'feel', 'movementProfile', 'useMoveWalls', 'useCrouchWalls',
             'finishSeconds', 'stretch', 'widen', 'bounce', 'figureGoal', 'figurePool']
TURNS = {'straight': ['double_windmill', 'chop_rotation'], 'triplet': ['chop_rotation']}  # counted by turn_runs
SWINGS = {'straight': ['pendulum', 'scoop_pendulum'], 'triplet': ['scoop_pendulum']}
# Rail figures and runs by energy: loud bars pump, flap and windmill; softer bars circle, loop and swing.
# side_throw stays for hand-made charts: its short rails are nearly straight and do not count as a figure.
# twin_loop (one yellow rail) and long two-hand rails are easy breaks: place them by hand, sparingly (GOOBA, 2026-12-09)
FIGURES = {3: ['fist_pump', 'cross_punch', 'finger_guns', 'seesaw_flap', 'b_boy_cross', 'butterfly',
               'double_windmill', 'window_arm', 'hands_up_wave', 'chop_rotation'],
           2: ['arm_circles', 'steering_wheel', 'hands_up_wave', 'disco_point', 'butterfly', 'scoop_pendulum',
               'seesaw_flap', 'pendulum']}
LEAN_FIGURES = {'window_arm'}  # the wall is part of the figure: the body leans out of the car window
YELLOW_GOAL = 5  # yellow_pct at least (gate 4, with room)
FIGURE_GOALS = (8, 16.5)  # plain_pair_pct at most, figure_pct at least (gates 9 and 15, with room)
SHORT_SONG = (150, 25)  # a song this many seconds or shorter aims for this figure_pct: short songs feel more intense
RAIL_ONLY_GOAL = 9  # rail_only_pct at most (gate 10)
SPECIAL = (set(TURNS['straight']) | {'swoop_rotation', 'pendulum', 'scoop_pendulum', 'pendulum_roll', 'propeller'}
           | {name for name, move in MOVES.items() if move.get('figure')})
SIZE_GATES = {'travel_per_s', 'reach_pct', 'big_moves_per_min'}  # what larger moves and wider columns can fix
HEIGHT_GATES = {'height_span', 'high_pct', 'low_pct'}  # what stretch fixes
HIGHLIGHT_Y = .54  # units: a target this high or low already marks something in the music
WINDOW = .5  # beats cleared on each side of a peak accent after a quarter-beat try (.75 last)
REACH_MARGIN = 4.5  # units/s between targets; the audit allows 4.6 on packaged ticks
OPENING_SECONDS = 16.0  # 2026-12-09: "many songs start the same way, slow and a bit boring"
OPENING_SHARE = .75  # a loud opening aims for this share of the chart's figure goal
NO_COVER = {'twin_loop'}  # easy breaks are placed by hand
CUE_MATCH = .025  # build_dance.review_music_cues: a hit cue needs a target within 25 ms
SPLIT_LEAD = .22  # beats a split rail stops before its new target, as dance_moves.chain leads
TAP_ROOM = .13  # seconds a strong-hit tap keeps from the hand's previous rail end and next target
RAIL_MARGIN = 5.3  # units/s: rails sit on packaged ticks (dance_moves.on_ticks); keep a little room
RAIL_GATES = {'rail_bulge', 'rail_reach', 'rail_height'}
TRAVEL_GOAL = 1.5  # units/s aimed for; the gate is 1.45 (phrase-led floor 1.30)


def quiet():
    return contextlib.redirect_stdout(io.StringIO())


def start(entry):
    return bd.beat_index(entry)


def length(entry):
    return MOVES[entry['move']]['beats'] * entry.get('repeat', 1)


def at(position, **fields):
    bar, offset = divmod(position, 4)
    return {'bar': int(bar), 'beat': round(offset + 1, 6), **fields}


def tail(note):
    return note['rail'][-1][0] if note.get('rail') else note['beat']


class Recraft:
    def __init__(self, video_id, timeline):
        self.video_id = video_id
        self.timeline = timeline
        self.track = bd.manifest_track(video_id)
        self.beat = 60 / timeline['bpm']
        self.feel = timeline.get('feel', '').split(':')[0].strip() or 'straight'
        self.onsets = bd.OnsetLookup(video_id, timeline)
        levels = {}
        for entry in self.onsets.by_beat.values():
            levels.setdefault(entry['bar'], []).append(entry['rms'])
        self.loudness = {bar: float(np.mean(values)) for bar, values in levels.items()}
        self.median_loudness = float(np.median(list(self.loudness.values())))
        # a timeline figureGoal asks for a harder chart (The Last Ride, 2026-12-09: "muuuuch harder")
        self.figure_goal = timeline.get('figureGoal', SHORT_SONG[1] if self.track['durationSeconds'] <= SHORT_SONG[0]
                                        else FIGURE_GOALS[1])
        self.notes_log = []

    # ---- rendering -------------------------------------------------------------------------------
    def seconds(self, position):
        return self.timeline['anchor'] + position * self.beat

    def position(self, seconds):
        return (seconds - self.timeline['anchor']) / self.beat

    def render(self, timeline=None):
        with quiet():
            source, _, _, problems = bd.render_source(self.video_id, timeline or self.timeline, self.track)
        return source, problems

    def flags(self, timeline, lo, hi, margin=6):
        """(problems, audit flags, source) for beats lo..hi rendered with what surrounds them, or None."""
        sub = {key: value for key, value in timeline.items()
               if key not in ('moves', 'accents', 'walls', 'crouches', 'sections', 'lights', 'effects', 'musicalCues')}
        sub['moves'] = [e for e in timeline['moves'] if start(e) < hi + margin and start(e) + length(e) > lo - margin]
        for key in ('accents', 'walls', 'crouches'):
            sub[key] = [e for e in timeline.get(key, []) if lo - margin <= start(e) < hi + margin]
        try:
            with quiet():
                source, _, _, problems = bd.render_source(self.video_id, sub,
                                                          {**self.track, 'durationSeconds': math.inf})
        except (SystemExit, ValueError):
            return None
        first, last = self.seconds(lo) - .05, self.seconds(hi) + .05
        chart = {'notes': source['notes'], 'walls': source['walls'], 'crouches': source.get('crouches', [])}
        warnings = [w for w in movement(chart) if first <= w[1] <= last]
        for hand in ('left', 'right'):
            own = sorted((n for n in source['notes'] if n['hand'] in (hand, 'both')), key=lambda n: n['time'])
            for previous, note in zip(own, own[1:]):
                end = previous['rail'][-1] if previous.get('rail') else (previous['time'], previous['x'], previous['y'])
                gap = note['time'] - end[0]
                if first <= note['time'] <= last and gap > 0 and                         math.dist(end[1:], (note['x'], note['y'])) / gap > REACH_MARGIN:
                    warnings.append(('reach margin', note['time'], REACH_MARGIN))
        for note in source['notes']:
            path = [(note['time'], note['x'], note['y']), *note.get('rail', [])]
            if len(path) > 1 and first <= note['time'] <= last and any(
                    math.dist(a[1:], b[1:]) / max(b[0] - a[0], .001) > RAIL_MARGIN for a, b in zip(path, path[1:])):
                warnings.append(('rail speed margin', note['time'], RAIL_MARGIN))
        return problems, warnings, source

    def clean(self, candidate, lo, hi):
        """True when the candidate adds no problem or audit flag between beats lo and hi."""
        before = self.flags(self.timeline, lo, hi)
        after = self.flags(candidate, lo, hi)
        if after is None:
            return False
        if before is None:
            return not after[0] and not after[1]
        return len(after[0]) <= len(before[0]) and len(after[1]) <= len(before[1])

    # ---- what to leave alone --------------------------------------------------------------------
    def protected(self, entry):
        """Entries carrying a checked cue, an accent or a skip list keep their choreography."""
        lo, hi = start(entry), start(entry) + length(entry)
        cues = [self.position(cue['time']) for cue in self.timeline.get('musicalCues', [])]
        accents = [start(a) for a in self.timeline.get('accents', [])]
        peaks = [start(a) for a in self.timeline.get('accents', []) if a.get('peak')]
        return (entry.get('skip') or any(lo - .5 <= c < hi + .5 for c in cues)
                or any(lo <= a < hi for a in accents) or any(lo - 1.5 <= a < hi + 1.5 for a in peaks)
                or entry['move'] in SPECIAL or 'peak' in MOVES[entry['move']])

    def quiet_bar(self, entry):
        bars = range(math.floor(start(entry) / 4), math.ceil((start(entry) + length(entry)) / 4))
        return any(self.loudness.get(bar, self.median_loudness) < .6 * self.median_loudness for bar in bars)

    def allowed(self, name):
        feel = MOVES[name]['feel']
        return self.feel not in ('straight', 'triplet') or feel in (self.feel, 'any')

    # ---- 2. peaks -------------------------------------------------------------------------------
    def split(self, timeline, index):
        """Replace a repeated entry by one entry per repetition, keeping each repetition's mirror."""
        entry = timeline['moves'][index]
        repeat = entry.get('repeat', 1)
        if repeat == 1:
            return
        move = MOVES[entry['move']]
        alternate = entry.get('alternate', move['follow'] == 'mirror')
        pieces = []
        for k in range(repeat):
            piece = {key: value for key, value in entry.items()
                     if key not in ('repeat', 'alternate', 'bar', 'beat', 'mirror')}
            mirror = bool(entry.get('mirror', False)) ^ (alternate and k % 2 == 1)
            piece = at(start(entry) + k * move['beats'], **piece)
            if mirror:
                piece['mirror'] = True
            pieces.append(piece)
        timeline['moves'][index:index + 1] = pieces

    def cleared(self, timeline, position, window=WINDOW, notes=None):
        """Copy of the timeline with every target and rail within `window` beats of position removed.

        With the rendered `notes`, a target before the window whose rail runs into it keeps its head as a
        plain accent where it rendered: only the rail goes.
        """
        out = copy.deepcopy(timeline)
        lo, hi = position - window, position + window
        heads = []
        index = 0
        while index < len(out['moves']):
            entry = out['moves'][index]
            if start(entry) >= hi or start(entry) + length(entry) <= lo:
                index += 1
                continue
            if entry.get('repeat', 1) > 1:
                self.split(out, index)
                continue
            targets = place(entry['move'], start(entry))[0]
            skips = {round(n['beat'] - start(entry), 6) for n in targets if n['beat'] < hi and tail(n) > lo}
            for n in targets if notes is not None else ():
                if n['beat'] <= lo < tail(n):
                    head = self.rendered_head(notes, n, entry)
                    if head is not None:
                        heads.append(at(n['beat'], hand=head['hand'], gx=round(head['x'] / G, 3),
                                        gy=round(head['y'] / G, 3)))
            if skips:
                entry['skip'] = sorted(set(entry.get('skip', [])) | skips)
                if len(entry['skip']) >= len({round(n['beat'] - start(entry), 6) for n in targets}):
                    out['moves'].pop(index)
                    continue
            index += 1

        def overlaps(accent):
            first = start(accent)
            last = max([first] + [start(point) for point in accent.get('rail', [])])
            return first < hi and last > lo or lo < first < hi

        # a joined target answering a shaped cue stays (Beggin's "BEG"s lost theirs to later peak answers)
        joined = [self.position(cue['time']) for cue in timeline.get('musicalCues', []) if cue.get('shape') == 'joined']
        keep = lambda accent: accent['hand'] == 'both' and any(abs(start(accent) - p) * self.beat <= .03 for p in joined)
        out['accents'] = [a for a in out.get('accents', []) if keep(a) or not overlaps(a)] + heads
        return out

    def rendered_head(self, notes, placed, entry):
        """The rendered rail target for a placed (unmirrored) note, or None if it cannot be told apart."""
        seconds = self.seconds(placed['beat'])
        found = [n for n in notes if abs(n['time'] - seconds) < .003 and n.get('rail')]
        if len(found) > 1:
            swap = {'left': 'right', 'right': 'left'}
            hand = swap.get(placed['hand'], placed['hand']) if entry.get('mirror') else placed['hand']
            found = [n for n in found if n['hand'] == hand]
        return found[0] if len(found) == 1 else None

    def lost_highlights(self, before, after, seconds, window):
        """Targets at a height extreme, outside the cleared window but within three beats, that are gone."""
        reach = window * self.beat + .01
        kept = {(n['hand'], round(n['time'], 2)) for n in after}
        return [n for n in before if reach < abs(n['time'] - seconds) <= 3 * self.beat
                and abs(n['y']) >= HIGHLIGHT_Y and (n['hand'], round(n['time'], 2)) not in kept]

    def neighbours(self, notes, seconds):
        """Mean grid x of the hands just outside the cleared window: where the shape should sit."""
        xs = []
        for hand in ('left', 'right'):
            own = sorted((n for n in notes if n['hand'] in (hand, 'both')), key=lambda n: n['time'])
            before = [n for n in own if n['time'] < seconds - WINDOW * self.beat]
            after = [n for n in own if n['time'] > seconds + WINDOW * self.beat]
            if before:
                xs.append((before[-1]['rail'][-1][1] if before[-1].get('rail') else before[-1]['x']) / G)
            if after:
                xs.append(after[0]['x'] / G)
        return max(-2, min(2, round(float(np.mean(xs))))) if xs else 0

    @staticmethod
    def lean(shape, blocked):
        """Shift a shape onto the open side of a wall (every hand at least one column clear), or None."""
        if not blocked:
            return shape
        if len(blocked) > 1:
            return None
        xs = [gx for _, gx, _ in shape]
        offset = min(0, -1 - max(xs)) if 'right' in blocked else max(0, 1 - min(xs))
        if min(xs) + offset < -6 or max(xs) + offset > 6:
            return None
        return [(hand, gx + offset, gy) for hand, gx, gy in shape]

    @staticmethod
    def shapes(middle, turn):
        options = {
            'sky': [('left', middle - 2, 5), ('right', middle + 2, 5)],
            'slam': [('both', middle, -4)],
            'burst': [('left', -5, 2), ('right', 5, 2)],
            'crown': [('both', middle, 4)],
            'floor': [('left', middle - 2, -4), ('right', middle + 2, -4)],
            'open': [('left', -5, -1), ('right', 5, -1)],
        }
        order = ['sky', 'slam', 'crown', 'floor', 'burst', 'open']  # wide shapes last: they open the hand gap
        shift = turn % 3
        order = order[shift:3] + order[:shift] + order[3:]
        return [(name, options[name]) for name in order]

    def answer_peaks(self):
        """Answer peaks until a pass adds nothing: an answer can move the mapped span, and with it the quota."""
        answered = missed = 0
        for _ in range(4):
            done, missed = self.answer_pass()
            answered += done
            if not done:
                break
        return answered, missed

    def answer_pass(self):
        source, _ = self.render()
        notes = source['notes']
        first, last = music_peaks.chart_span(notes)
        peaks = music_peaks.required(music_peaks.candidates(self.video_id, self.track), first, last)
        waivers = self.timeline.get('peakWaivers', [])
        answered = missed = 0
        for turn, peak in enumerate(peaks):
            matched, _ = music_peaks.assess(notes, peak['time'], self.beat)
            if matched or any(abs(w['time'] - peak['time']) <= .1 for w in waivers):
                continue
            near = [n for n in notes if abs(n['time'] - peak['time']) <= music_peaks.MATCH]
            exact = self.position(min(near, key=lambda n: abs(n['time'] - peak['time']))['time'] if near else peak['time'])
            grid = round(exact * 4) / 4
            if abs(grid - exact) * self.beat <= .02:
                position = grid
            else:  # off the beat grid: sit on a packaged tick so rounding cannot shorten the reach into it
                ticks_per_second = self.timeline['bpm'] * 64 / 60
                position = round(self.position(round(self.seconds(exact) * ticks_per_second) / ticks_per_second), 6)
            middle = self.neighbours(notes, self.seconds(position))
            blocked = {wall['side'] for wall in source['walls']
                       if abs(wall['time'] - self.seconds(position)) <= .15 and wall['side'] in ('left', 'right')}
            # Clear as little as possible first: a quarter beat keeps nearby accents the music leads with.
            # The first sweep also keeps every high or low target outside the window (a rail that runs into
            # the window would otherwise take its target with it, as Under Control's 126.4 s synth did).
            options = [(strict, w, option) for strict in (True, False) for w in (.25, WINDOW, .75)
                       for option in self.shapes(middle, turn)]
            for strict, window, (name, shape) in options:
                shape = self.lean(shape, blocked)
                if shape is None:
                    continue
                candidate = self.cleared(self.timeline, position, window, notes)
                for hand, gx, gy in shape:
                    candidate['accents'].append(at(position, hand=hand, gx=gx, gy=gy, peak=True))
                if not self.clean(candidate, position - 3, position + 3):
                    continue
                local = self.flags(candidate, position - 3, position + 3)
                if strict and self.lost_highlights(notes, local[2]['notes'], self.seconds(position), window):
                    continue
                if music_peaks.assess(local[2]['notes'], peak['time'], self.beat)[0]:
                    self.timeline = candidate
                    answered += 1
                    self.notes_log.append(f'peak {peak["time"]:.3f}s: {name} accent at beat {position:.3f}')
                    break
            else:
                missed += 1
                self.notes_log.append(f'peak {peak["time"]:.3f}s: no shape fits; recraft by hand')
        return answered, missed

    # ---- 3. rotation and swing runs ---------------------------------------------------------------
    def slots(self):
        """Unprotected four-beat entries in loud bars, loudest first."""
        out = []
        for index, entry in enumerate(self.timeline['moves']):
            if length(entry) == 4 and entry.get('repeat', 1) == 1 and not self.protected(entry) \
                    and not self.quiet_bar(entry):
                out.append((-self.loudness.get(math.floor(start(entry) / 4), 0), start(entry), index))
        return sorted(out)

    def place_run(self, names, avoid, spacing=24, rails=False):
        """Put the first fitting run move over a loud step move (rail moves carry held sounds; keep them)."""
        for _, position, index in self.slots():
            if any(abs(position - other) < spacing for other in avoid):
                continue
            entry = self.timeline['moves'][index]
            if self.profile(entry['move'])[1] == 'rail' and not rails:
                continue
            for name in names:
                if not self.allowed(name):
                    continue
                repeat = 4 // MOVES[name]['beats']
                for mirror in (bool(entry.get('mirror')), not entry.get('mirror')):
                    replacement = at(position, move=name, **({'repeat': repeat} if repeat > 1 else {}))
                    if mirror:
                        replacement['mirror'] = True
                    if repeat > 1 and MOVES[name]['follow'] == 'mirror':
                        replacement['alternate'] = True
                    candidate = copy.deepcopy(self.timeline)
                    candidate['moves'][index] = replacement
                    if self.clean(candidate, position - 2, position + 6):
                        self.timeline = candidate
                        return position, name
        return None

    def counts(self):
        source, _ = self.render()
        return dm.turn_runs(source['notes'], self.beat)[0], dm.swing_runs(source['notes'], self.beat)

    def add_runs(self):
        turns, swings = self.counts()
        placed = []
        cycle = TURNS[self.feel if self.feel in TURNS else 'straight']
        attempts = 0
        while turns < 3 and attempts < 6:
            attempts += 1
            names = cycle[len(placed) % len(cycle):] + cycle[:len(placed) % len(cycle)]
            spot = self.place_run(names, [p for p, _ in placed])
            if not spot:
                break
            placed.append(spot)
            turns, swings = self.counts()
        if not any(e['move'] == 'swoop_rotation' for e in self.timeline['moves']):
            spot = self.place_run(['swoop_rotation'], [p for p, _ in placed])  # the left-right version, for variety
            if spot:
                placed.append(spot)
        attempts = 0
        while swings < 1 and attempts < 3:
            attempts += 1
            names = SWINGS[self.feel if self.feel in SWINGS else 'straight']
            spot = (self.place_run(names, [p for p, _ in placed], spacing=8)
                    or self.place_run(names, [p for p, _ in placed], spacing=8, rails=True))
            if not spot:
                break
            placed.append(spot)
            turns, swings = self.counts()
        for position, name in placed:
            self.notes_log.append(f'{name} at bar {math.floor(position / 4)}')
        return turns, swings

    # ---- 4. figures ----------------------------------------------------------------------------
    @staticmethod
    @functools.lru_cache(maxsize=None)
    def plain(name):
        """A move whose rendered windows are mostly rail-less pair after pair (lateral_sweep's second half counts).

        Judged on the move played twice at 120 BPM, so a move with a rail up front and plain pairs after it
        is still offered for a figure.
        """
        move = MOVES[name]
        if name in SPECIAL or not any(e[0] == 'note' for e in move['events']):
            return False
        notes = []
        for index in range(2):
            notes += place(name, index * move['beats'])[0]
        rendered = sorted(to_seconds(notes, [], [], 120, 0)[0], key=lambda note: note['time'])
        return dm.figure_windows(rendered, .5)[1] >= 25

    def figure_shares(self, plain_at=None):
        source, _ = self.render()
        figure, plain, _ = dm.figure_windows(sorted(source['notes'], key=lambda n: n['time']), self.beat, plain_at)
        return figure, plain

    def held(self, entry):
        """Like protected(), but a neighbour of a peak may change if the peak still stands out, and a skip
        list only holds where it clears space for a peak: elsewhere it thinned a busy move, and a figure has
        far fewer targets than the move it replaces."""
        lo, hi = start(entry), start(entry) + length(entry)
        cues = [self.position(cue['time']) for cue in self.timeline.get('musicalCues', [])]
        peaks = [start(a) for a in self.timeline.get('accents', []) if a.get('peak')]
        return (entry.get('skip') and any(lo - 1 <= p < hi + 1 for p in peaks)
                or any(lo - .5 <= c < hi + .5 for c in cues)
                or any(lo <= start(a) < hi for a in self.timeline.get('accents', []) if not a.get('tap'))
                or entry['move'] in SPECIAL or 'peak' in MOVES[entry['move']])

    def pinned(self, entry):
        """held() for the strong-hit pass: a figure or run may change into another figure or run."""
        lo, hi = start(entry), start(entry) + length(entry)
        cues = [self.position(cue['time']) for cue in self.timeline.get('musicalCues', [])]
        peaks = [start(a) for a in self.timeline.get('accents', []) if a.get('peak')]
        return bool(entry.get('skip') and any(lo - 1 <= p < hi + 1 for p in peaks)
                    or any(lo - .5 <= c < hi + .5 for c in cues)
                    or any(lo <= start(a) < hi for a in self.timeline.get('accents', []) if not a.get('tap'))
                    or 'peak' in MOVES[entry['move']])

    def body_action(self, entry):
        """A duck or wall lean that this chart renders: the figure and yellow passes keep these moves
        (the first yellow pass swapped Under Control's overhead ducks and BLKKK's stomp walls away)."""
        events = {event[0] for event in MOVES[entry['move']]['events']}
        walls = entry.get('walls', self.timeline.get('useMoveWalls', True))
        return 'crouch' in events and self.timeline.get('useCrouchWalls', False) or 'wall' in events and walls

    def peaks_hold(self, candidate, lo, hi):
        local = self.flags(candidate, lo - 2, hi + 2)
        if local is None:
            return False
        notes = local[2]['notes']
        for peak in self.peaks:
            if self.seconds(lo - 2) <= peak['time'] <= self.seconds(hi + 2):
                if any(abs(w['time'] - peak['time']) <= .1 for w in self.timeline.get('peakWaivers', [])):
                    continue
                if not music_peaks.assess(notes, peak['time'], self.beat)[0]:
                    return False
        return True

    def add_figures(self):
        """Turn plain pair-after-pair moves and rail-only stretches in the louder bars into figures and runs.

        Each original move maps to one figure per energy level, so a passage that comes back with the same
        move gets the same figure back; a figure never runs for more than two entries in a row.
        """
        if {'plain_pair_pct', 'figure_pct'} & set(bd.gate_waivers(self.timeline)):
            return 0
        self.load_peaks()
        for index in reversed(range(len(self.timeline['moves']))):
            entry = self.timeline['moves'][index]
            if entry.get('repeat', 1) > 1 and self.plain(entry['move']) and length(entry) > 4:
                self.split(self.timeline, index)
        self.timeline['moves'].sort(key=start)
        mapping, tried, placed = {}, set(), 0
        gates = set(self.gates())

        def guarded(change, *args):  # a figure that makes another gate fail is undone (BLKKK's rail bend)
            saved = self.timeline
            if not change(*args):
                return False
            if set(self.gates()) - gates:
                self.timeline = saved
                return False
            return True

        while True:
            windows = []
            figure, plain = self.figure_shares(windows)
            rail_windows = []
            rail_only = self.rail_only_share(rail_windows)
            if plain <= FIGURE_GOALS[0] and figure >= self.figure_goal and rail_only <= RAIL_ONLY_GOAL:
                break
            windows = [self.position(time) for time in windows if plain > FIGURE_GOALS[0]]
            windows += [self.position(time) for time in rail_windows if rail_only > RAIL_ONLY_GOAL]

            def flat(entry):  # the entry holds pair-after-pair windows (lateral_sweep's second half) or rail-only ones
                lo, hi = start(entry), start(entry) + length(entry)
                return any(lo <= w + 1 < hi for w in windows)
            # plain pair moves first, then moves that hold plain windows; other ordinary moves only while
            # the chart still lacks figures
            slots = sorted((not self.plain(e['move']), not flat(e), -self.loudness.get(math.floor(start(e) / 4), 0),
                            start(e), i)
                           for i, e in enumerate(self.timeline['moves'])
                           if (self.plain(e['move']) or (flat(e) or figure < self.figure_goal) and e['move'] not in SPECIAL)
                           and length(e) in (2, 4) and start(e) not in tried
                           and not self.held(e) and not self.quiet_bar(e) and not self.body_action(e))
            if not slots:
                break
            for *_, position, index in slots[:4]:
                tried.add(position)
                entry = self.timeline['moves'][index]
                loud = self.loudness.get(math.floor(position / 4), 0) >= self.median_loudness
                tier = 3 if loud else 2
                used = Counter(e['move'] for e in self.timeline['moves'])
                pool = self.timeline.get('figurePool') or FIGURES[tier]  # a song's own style, e.g. car moves
                names = [n for n in pool if self.allowed(n) and length(entry) % MOVES[n]['beats'] == 0]
                names.sort(key=lambda n: (n != mapping.get((entry['move'], tier)), used[n]))
                before = [e['move'] for e in self.timeline['moves'] if start(e) < position][-2:]
                for name in names:
                    if before == [name, name]:
                        continue  # three entries of one figure read as one long repeat
                    if guarded(self.try_figure, index, name):
                        mapping.setdefault((entry['move'], tier), name)
                        placed += 1
                        self.notes_log.append(f'{name} at bar {math.floor(position / 4)} (was {entry["move"]})')
                        break
        # Then the entries held only by a standout peak: the figure goes in and the peak is answered inside it.
        for entry in sorted(self.timeline['moves'], key=lambda e: -self.loudness.get(math.floor(start(e) / 4), 0)):
            figure, plain = self.figure_shares()
            if plain <= FIGURE_GOALS[0] and figure >= self.figure_goal:
                break
            # a song with its own figureGoal (a harder chart) also turns ordinary moves around a peak into figures
            harder = 'figureGoal' in self.timeline and not MOVES[entry['move']].get('figure')
            if not ((self.plain(entry['move']) or harder) and length(entry) in (2, 4) and self.peak_held(entry)
                    and not self.quiet_bar(entry) and not self.body_action(entry)):
                continue
            index = self.timeline['moves'].index(entry)
            pool = self.timeline.get('figurePool') or FIGURES[3] + FIGURES[2]
            two_beat = sorted(pool, key=lambda n: MOVES[n]['beats'])
            for name in dict.fromkeys(two_beat):
                if self.allowed(name) and length(entry) % MOVES[name]['beats'] == 0 and                         guarded(self.figure_around_peak, index, name, plain, figure if harder else None):
                    placed += 1
                    self.notes_log.append(f'{name} at bar {math.floor(start(entry) / 4)} around its peak '
                                          f'(was {entry["move"]})')
                    break
        return placed

    # ---- opening ---------------------------------------------------------------------------------
    def opening_moves_elsewhere(self):
        """How often each move opens the other current timelines (their first OPENING_SECONDS of moves)."""
        counts = Counter()
        for path in (DATA / 'dance').glob('*.timeline.json'):
            if '.pre-' in path.name or path.name.startswith(self.video_id + '.'):
                continue
            other = json.loads(path.read_text(encoding='utf-8-sig'))
            moves = sorted(other['moves'], key=start)
            if moves:
                first = start(moves[0])
                counts.update(e['move'] for e in moves if start(e) < first + OPENING_SECONDS * other['bpm'] / 60)
        return counts

    def opening_share(self):
        notes = sorted(self.render()[0]['notes'], key=lambda n: n['time'])
        first = notes[0]['time']
        inside = [n for n in notes if n['time'] < first + OPENING_SECONDS]
        return dm.figure_windows(inside, self.beat)[0] if len(inside) > 4 else 0.0, first

    def open_up(self):
        """Give a loud opening figures like the rest of the chart, in moves the other songs do not open with.

        A quiet intro keeps its calm moves (quiet_bar); a loud one no longer starts every song with the
        same sweep and side steps (sweep_exchange opened 10 of 13 charts on 2026-12-09)."""
        if {'plain_pair_pct', 'figure_pct'} & set(bd.gate_waivers(self.timeline)):
            return 0
        self.load_peaks()
        gates = set(self.gates())
        goal = OPENING_SHARE * self.figure_goal
        elsewhere = self.opening_moves_elsewhere()
        share, first = self.opening_share()
        lo, hi = self.position(first), self.position(first + OPENING_SECONDS)
        placed = 0
        entries = sorted(range(len(self.timeline['moves'])),
                         key=lambda i: start(self.timeline['moves'][i]))
        for index in entries:
            if share >= goal:
                break
            entry = self.timeline['moves'][index]
            if not (lo - .01 <= start(entry) < hi) or length(entry) not in (2, 4) or entry['move'] in SPECIAL \
                    or self.held(entry) or self.quiet_bar(entry) or self.body_action(entry):
                continue
            loud = self.loudness.get(math.floor(start(entry) / 4), 0) >= self.median_loudness
            pool = self.timeline.get('figurePool') or FIGURES[3 if loud else 2]
            used = Counter(e['move'] for e in self.timeline['moves'])
            names = sorted((n for n in pool if self.allowed(n) and length(entry) % MOVES[n]['beats'] == 0),
                           key=lambda n: (elsewhere[n], used[n]))
            for name in names:
                saved = self.timeline
                if not self.try_figure(index, name):
                    continue
                if set(self.gates()) - gates:
                    self.timeline = saved
                    continue
                placed += 1
                self.notes_log.append(f'{name} opens bar {math.floor(start(entry) / 4)} (was {entry["move"]})')
                break
            share, _ = self.opening_share()
        return placed

    # ---- strong beats ------------------------------------------------------------------------------
    def strong_hits(self):
        if not hasattr(self, '_hits'):
            self._hits = music_peaks.strong_hits(self.video_id, self.track)
        return self._hits

    def hit_share(self, missed=None):
        return music_peaks.hit_coverage(self.render()[0]['notes'], self.strong_hits(), missed)

    def heads_cover(self, name, position, slot, inside):
        """How many of the hit positions (beats) a move's targets land on, repeated to fill the slot."""
        move = MOVES[name]
        tolerance = music_peaks.HIT_MATCH / self.beat
        heads = [position + k * move['beats'] + event[1] for k in range(slot // move['beats'])
                 for event in move['events'] if event[0] == 'note']
        return sum(any(abs(head - hit) <= tolerance for head in heads) for hit in inside)

    def cover_hits(self):
        """Swap moves for ones whose targets land on the recording's strong kick and snare hits.

        The entries holding the most uncovered hits go first. A figure or run is replaced only by another
        figure, so the chart keeps its dance; a swap that adds a failing gate is undone."""
        if 'strong_hit_pct' in bd.gate_waivers(self.timeline):
            return 0
        self.load_peaks()
        gates = set(self.gates())
        buffer_target = bd.strong_hit_floor(self.track, self.timeline) + 2
        placed, tried = 0, set()
        while True:
            missed = []
            share = self.hit_share(missed)
            if share >= buffer_target:
                break
            positions = [self.position(seconds) for seconds in missed]
            # a repeated entry that holds missed hits is split, so each repetition can change on its own
            for index in reversed(range(len(self.timeline['moves']))):
                entry = self.timeline['moves'][index]
                lo, hi = start(entry), start(entry) + length(entry)
                if entry.get('repeat', 1) > 1 and sum(lo <= p < hi for p in positions) >= 2 \
                        and not self.pinned(entry) and not self.body_action(entry):
                    self.split(self.timeline, index)
            self.timeline['moves'].sort(key=start)
            slots = []
            for index, entry in enumerate(self.timeline['moves']):
                lo, hi = start(entry), start(entry) + length(entry)
                count = sum(lo <= p < hi for p in positions)
                if count >= 2 and length(entry) in (2, 4) and lo not in tried and not self.pinned(entry) \
                        and not self.body_action(entry):
                    slots.append((-count, lo, index))
            if not slots:
                break
            for _, position, index in sorted(slots)[:4]:
                tried.add(position)
                entry = self.timeline['moves'][index]
                slot = length(entry)
                inside = [p for p in positions if position <= p < position + slot]
                dance = entry['move'] in SPECIAL
                used = Counter(e['move'] for e in self.timeline['moves'])
                pool = [n for n in MOVES if n not in NO_COVER and self.allowed(n) and slot % MOVES[n]['beats'] == 0
                        and 'peak' not in MOVES[n] and (not dance or n in SPECIAL)]
                scored = sorted(((self.heads_cover(n, position, slot, inside), n) for n in pool),
                                key=lambda item: (-item[0], used[item[1]]))
                before = [e['move'] for e in self.timeline['moves'] if start(e) < position][-2:]
                for covered, name in scored[:8]:
                    if covered < 2 or name == entry['move'] or before == [name, name]:
                        continue
                    saved = self.timeline
                    if not self.try_figure(index, name):
                        continue
                    new = self.hit_share()
                    if new <= share or set(self.gates()) - gates:
                        self.timeline = saved
                        continue
                    placed, share = placed + 1, new
                    self.notes_log.append(f'{name} at bar {math.floor(position / 4)} lands on {covered} strong hits '
                                          f'(was {entry["move"]})')
                    break
        return placed

    @staticmethod
    def hand_at(notes, hand, seconds):
        """(x, y) of a hand at a time: on its rail, or on the straight line between its targets."""
        from mastersynth.gates.audit_charts import interpolate, points
        own = sorted((n for n in notes if n['hand'] in (hand, 'both')), key=lambda n: n['time'])
        before = [n for n in own if n['time'] <= seconds]
        after = [n for n in own if n['time'] > seconds]
        if not before:
            return (after[0]['x'], after[0]['y']) if after else None
        last = before[-1]
        if last.get('rail') and seconds <= last['rail'][-1][0]:
            return tuple(interpolate(points(last), seconds))
        end = last['rail'][-1] if last.get('rail') else (last['time'], last['x'], last['y'])
        if not after:
            return end[1], end[2]
        share = (seconds - end[0]) / max(1e-6, after[0]['time'] - end[0])
        return end[1] + share * (after[0]['x'] - end[1]), end[2] + share * (after[0]['y'] - end[2])

    def tap_for(self, notes, seconds):
        """(room, hand, x, y) for a tap on a strong hit where a free hand already passes, or None."""
        options = []
        for hand, other in (('left', 'right'), ('right', 'left')):
            own = sorted((n for n in notes if n['hand'] in (hand, 'both')), key=lambda n: n['time'])
            before = [n for n in own if n['time'] < seconds]
            after = [n for n in own if n['time'] > seconds]
            if not before or not after or before[-1]['hand'] == 'both' or after[0]['hand'] == 'both':
                continue  # yellow targets stay two-handed
            last, following = before[-1], after[0]
            end = last['rail'][-1] if last.get('rail') else (last['time'], last['x'], last['y'])
            if end[0] > seconds - TAP_ROOM or following['time'] < seconds + TAP_ROOM:
                continue
            share = (seconds - end[0]) / (following['time'] - end[0])
            x, y = end[1] + share * (following['x'] - end[1]), end[2] + share * (following['y'] - end[2])
            if any(abs(x - n['x']) <= .16 and abs(y - n['y']) <= .16 for n in (last, following)):
                continue  # tapping a neighbour's spot is the easy back-and-forth the user asked to remove
            elsewhere = self.hand_at(notes, other, seconds)
            if elsewhere is None or math.dist((x, y), elsewhere) < .25:
                continue
            options.append((min(seconds - end[0], following['time'] - seconds), hand, x, y))
        return max(options) if options else None

    def tap_hits(self):
        """Put a target on each uncovered strong hit where a free hand already travels.

        The tap sits on the straight line between the hand's last target (or rail end) and its next
        target at the hit's time, so the path and its speed stay as they were. Taps go in four bars at a
        time; if a group adds a failing gate or a flow problem, each half is tried on its own."""
        if 'strong_hit_pct' in bd.gate_waivers(self.timeline):
            return 0
        self.load_peaks()
        gates = set(self.gates())
        missed = []
        self.hit_share(missed)
        ticks_per_second = self.timeline['bpm'] * 64 / 60
        groups = {}
        for seconds in missed:
            groups.setdefault(math.floor(self.position(seconds) / 16), []).append(seconds)
        placed = 0

        def attempt(taps):
            if not taps:
                return 0
            candidate = copy.deepcopy(self.timeline)
            candidate['accents'] = candidate.get('accents', []) + [accent for accent, _ in taps]
            lo, hi = min(p for _, p in taps), max(p for _, p in taps)
            if not self.clean(candidate, lo - 2, hi + 2):
                return 0
            saved, self.timeline = self.timeline, candidate
            if set(self.gates()) - gates:
                self.timeline = saved
                return 0
            return len(taps)

        for key in sorted(groups):
            notes = list(self.render()[0]['notes'])
            taps = []
            for seconds in groups[key]:
                tick = round(seconds * ticks_per_second) / ticks_per_second
                found = self.tap_for(notes, tick)
                if found is None:
                    continue
                _, hand, x, y = found
                position = round(self.position(tick), 6)
                taps.append((at(position, hand=hand, gx=round(x / G, 3), gy=round(y / G, 3), tap=True), position))
                notes.append({'time': tick, 'hand': hand, 'x': x, 'y': y})
            def halves(group):
                done = attempt(group)
                if done or len(group) < 2:
                    return done
                return halves(group[:len(group) // 2]) + halves(group[len(group) // 2:])

            placed += halves(taps)
        if placed:
            self.notes_log.append(f'{placed} taps on strong hits')
        splits = self.split_rails(gates)
        if splits:
            self.notes_log.append(f'{splits} rails split onto strong hits')
        return placed + splits

    def as_accent(self, note, rail=None):
        """A rendered note (seconds, game units) as a timeline accent that renders where it did."""
        points, last = [], None
        for point in note.get('rail', []) if rail is None else rail:
            if last is None or point[0] - last >= self.beat / 16:
                points.append(point)
                last = point[0]
        if note.get('rail') if rail is None else rail:
            final = (note['rail'] if rail is None else rail)[-1]
            if points[-1] is not final:
                points.append(final)
        accent = at(round(self.position(note['time']), 6), hand=note['hand'], gx=round(note['x'] / G, 3),
                    gy=round(note['y'] / G, 3), tap=True)
        if points:
            accent['rail'] = [at(round(self.position(t), 6), gx=round(x / G, 3), gy=round(y / G, 3))
                              for t, x, y in points]
        return accent

    def split_rail(self, timeline, notes, note, tick):
        """Copy of the timeline whose `note` rail stops SPLIT_LEAD before tick, with a new target on the
        rail's path at tick that carries the rest of it (Dragostea: a target on each peak of a rail), or None."""
        from mastersynth.gates.audit_charts import interpolate, points
        rail = note['rail']
        cut, lead = tick - SPLIT_LEAD * self.beat, self.beat / 16
        if cut < note['time'] + lead or rail[-1][0] <= tick:
            return None
        x, y = interpolate(points(note), tick)
        cx, cy = interpolate(points(note), cut)
        first = [point for point in rail if point[0] < cut - 1e-6] + [[cut, cx, cy]]
        rest = [point for point in rail if point[0] > tick + 1e-6]
        if rest and rest[-1][0] - tick < lead:
            rest = []
        head = {'time': tick, 'hand': note['hand'], 'x': x, 'y': y}
        if rest:
            head['rail'] = rest
        if math.dist((x, y), (note['x'], note['y'])) <= .16:
            return None  # a target back on the rail's own start is the tap-in-place the user removed
        if cut < note['time'] + self.beat / 8:
            first = []  # a stub of rail before the new target reads as a glitch (BLKKK, 2026-12-09)
        out = self.detach(timeline, notes, note)
        if out is None:
            return None
        out['accents'].append(self.as_accent(note, first))
        out['accents'].append(self.as_accent(head))
        return out

    def detach(self, timeline, notes, note):
        """Copy of the timeline without one rendered note; every other target renders as before, or None.

        An accent is removed. A move's target is skipped: skip takes every hand's target on that beat, so
        the others come back as accents where they rendered."""
        out = copy.deepcopy(timeline)
        position = self.position(note['time'])
        accents = out.setdefault('accents', [])
        own = next((a for a in accents if abs(start(a) - position) < .01 and a['hand'] == note['hand']), None)
        if own is not None:
            accents.remove(own)
            return out
        index = 0
        while index < len(out['moves']):
            entry = out['moves'][index]
            if start(entry) <= position < start(entry) + length(entry) and entry.get('repeat', 1) > 1:
                self.split(out, index)
                continue
            index += 1
        index = next((i for i, e in enumerate(out['moves'])
                      if start(e) - .01 <= position < start(e) + length(e)), None)
        if index is None:
            return None
        entry = out['moves'][index]
        offset = round(position - start(entry), 6)
        entry['skip'] = sorted(set(entry.get('skip', [])) | {offset})
        for other in notes:
            same = other['hand'] == note['hand'] and abs(other['time'] - note['time']) < .003
            if not same and abs(other['time'] - note['time']) < .003 and not any(
                    abs(start(a) - position) < .01 and a['hand'] == other['hand'] for a in accents):
                accents.append(self.as_accent(other))
        targets = {round(n['beat'] - start(entry), 6) for n in place(entry['move'], start(entry))[0]}
        if len(entry['skip']) >= len(targets):
            out['moves'].pop(index)
        return out

    def drop_stubs(self):
        """Remove tap rails shorter than eight ticks after the build rounds their endpoints."""
        ticks_per_second = 64 / self.beat
        dropped = 0
        for accent in self.timeline.get('accents', []):
            rail = accent.get('rail')
            if not accent.get('tap') or not rail:
                continue
            first = round(self.seconds(start(accent)) * ticks_per_second)
            last = math.floor(self.seconds(start(rail[-1])) * ticks_per_second + 1e-6)
            if last - first < 8:
                del accent['rail']
                dropped += 1
        return dropped

    def amplify_peak(self, seconds):
        """Answer a peak inside a running figure with the figure's own targets pushed to the extremes.

        The high hand reaches overhead and the low hand drops toward the floor at the same spot in the
        pattern, so the figure keeps its alternation. A burst of both hands out wide broke Yale Yale's
        seesaw flap at 1:42 (2026-12-09: 'a single weird spot that felt kinda impossible')."""
        notes = list(self.render()[0]['notes'])
        at_peak = [n for n in notes if n['hand'] in ('left', 'right') and abs(n['time'] - seconds) <= music_peaks.MATCH
                   and abs(n['y']) >= .2]
        if not at_peak:
            return False
        tick = at_peak[0]['time']
        around = [abs(n['y']) for n in notes if .01 < abs(n['time'] - tick) <= self.beat]
        need = max(.47, max(around, default=0) + .11)
        rows = min(5, math.ceil(need / G))
        for keep_rails in (True, False):
            found = self.amplified(at_peak, rows, keep_rails)
            if found is None:
                continue
            position = self.position(tick)
            if not self.clean(found, position - 2, position + 2):
                continue
            if not music_peaks.assess(self.render(found)[0]['notes'], seconds, self.beat)[0]:
                continue
            self.timeline = found
            return True
        return False

    def amplified(self, at_peak, rows, keep_rails):
        """The timeline with the targets at a peak lifted or dropped to `rows` from center, or None."""
        candidate = self.timeline
        for note in at_peak:
            rendered = [n for n in self.render(candidate)[0]['notes']
                        if n['hand'] == note['hand'] and abs(n['time'] - note['time']) < .003]
            if not rendered:
                return None
            target = rendered[0]
            out = self.detach(candidate, self.render(candidate)[0]['notes'], target)
            if out is None:
                return None
            lift = math.copysign(rows * G, target['y']) - target['y']
            lifted = {**target, 'y': target['y'] + lift}
            if not keep_rails:
                lifted.pop('rail', None)  # a short rail cannot take the lift: the hand reaches straight on
            elif target.get('rail'):  # the lift fades along the rail, so the hand rejoins it by the rail's end
                begin, end = target['time'], target['rail'][-1][0]
                lifted['rail'] = [[t, x, y + lift * (1 - (t - begin) / max(1e-6, end - begin))]
                                  for t, x, y in target['rail']]
            accent = self.as_accent(lifted)
            accent['peak'] = True
            accent.pop('tap', None)
            out['accents'].append(accent)
            candidate = out
        return candidate

    def split_rails(self, gates):
        """Split a rail at each uncovered strong hit its hand is riding through, one at a time."""
        missed = []
        self.hit_share(missed)
        ticks_per_second = self.timeline['bpm'] * 64 / 60
        placed = 0
        for seconds in missed:
            tick = round(seconds * ticks_per_second) / ticks_per_second
            notes = list(self.render()[0]['notes'])
            options = []
            for hand, other in (('left', 'right'), ('right', 'left')):
                own = [n for n in notes if n['hand'] == hand and n['time'] < tick and n.get('rail')
                       and n['rail'][-1][0] > tick]
                if not own:
                    continue
                riding = max(own, key=lambda n: n['time'])
                later = [n for n in notes if n['hand'] in (hand, 'both') and riding['time'] < n['time'] <= tick + .09]
                elsewhere = self.hand_at(notes, other, tick)
                if later or elsewhere is None:
                    continue
                candidate = self.split_rail(self.timeline, notes, riding, tick)
                if candidate is None:
                    continue
                from mastersynth.gates.audit_charts import interpolate, points
                if math.dist(interpolate(points(riding), tick), elsewhere) < .25:
                    continue
                options.append(candidate)
            position = self.position(tick)
            for candidate in options:
                if not self.clean(candidate, position - 2, position + 2):
                    continue
                saved, self.timeline = self.timeline, candidate
                if set(self.gates()) - gates:
                    self.timeline = saved
                    continue
                placed += 1
                break
        return placed

    # ---- shaped cues -------------------------------------------------------------------------------
    def answer_cues(self):
        """Give each musicalCues hit with shape 'joined' a yellow two-hand target on its exact time.

        Beggin, 2026-12-09: 'it should be more clear some nodes on the B of Beggin when they sing that'."""
        answered = missed = 0
        ticks_per_second = self.timeline['bpm'] * 64 / 60
        self.load_peaks()
        for cue in self.timeline.get('musicalCues', []):
            if cue['kind'] != 'hit' or cue.get('shape') != 'joined':
                continue
            source, _ = self.render()
            notes = source['notes']
            # a standout peak on the cue needs the same target to stand out (Beggin's last choruses)
            peak = next((p['time'] for p in self.peaks if abs(p['time'] - cue['time']) <= CUE_MATCH + music_peaks.MATCH), None)
            if peak is not None and music_peaks.assess(notes, peak, self.beat)[0]                     or peak is None and any(n['hand'] == 'both' and abs(n['time'] - cue['time']) <= .02 for n in notes):
                continue
            seconds = cue['time']
            if peak is not None:  # the tick nearest the peak that still answers the cue
                seconds = min(max(peak, cue['time'] - CUE_MATCH + .002), cue['time'] + CUE_MATCH - .002)
            tick = round(seconds * ticks_per_second) / ticks_per_second
            if abs(tick - cue['time']) > CUE_MATCH:
                tick += (1 if cue['time'] > tick else -1) / ticks_per_second
            position = round(self.position(tick), 6)
            middle = self.neighbours(notes, cue['time'])
            height = cue.get('gy', -1)
            if peak is not None:  # an extreme height: clear every head within a beat by 0.10 units
                around = [abs(n['y']) for n in notes if .01 < abs(n['time'] - tick) <= self.beat
                          and not (n['hand'] == 'both' and abs(n['time'] - cue['time']) <= .03)]
                height = max(4, math.ceil((max(around, default=0) + .11) / G))
            blocked = {wall['side'] for wall in source['walls']
                       if abs(wall['time'] - cue['time']) <= .15 and wall['side'] in ('left', 'right')}
            spots = [(middle, height), (middle - 1.5, height), (middle + 1.5, height), (middle, height - 1),
                     (middle, height + 1.5), (0, height), (2, height), (-2, height)]
            if peak is not None:  # hands up in a plea first, then down on the knees
                spots = [(gx, gy) for depth in (height, -height) for gx, gy in
                         ((middle, depth), (0, depth), (middle - 1.5, depth), (middle + 1.5, depth))]
            # a wall on one side keeps the joined hands on the open side (Beggin's hook stomps)
            spots = [(gx, gy) for gx, gy in spots
                     if not ('left' in blocked and gx < .5 or 'right' in blocked and gx > -.5)]
            for window in (.25, WINDOW, .75):
                for gx, gy in spots:
                    candidate = self.cleared(self.timeline, position, window, notes)
                    candidate['accents'] = [a for a in candidate['accents'] if not (
                        a['hand'] == 'both' and abs(start(a) - position) * self.beat <= .03)]
                    candidate['accents'].append(at(position, hand='both', gx=gx, gy=gy, peak=True) if peak is not None
                                                else at(position, hand='both', gx=gx, gy=gy))
                    if self.clean(candidate, position - 3, position + 3) and (peak is None or music_peaks.assess(
                            self.render(candidate)[0]['notes'], peak, self.beat)[0]):
                        self.timeline = candidate
                        answered += 1
                        self.notes_log.append(f'cue {cue["name"]} {cue["time"]:.3f}s: joined target at {gx}, {gy}')
                        break
                else:
                    continue
                break
            else:
                missed += 1
                self.notes_log.append(f'cue {cue["name"]} {cue["time"]:.3f}s: no joined target fits; recraft by hand')
        return answered, missed

    def load_peaks(self):
        source, _ = self.render()
        first, last = music_peaks.chart_span(source['notes'])
        self.peaks = music_peaks.required(music_peaks.candidates(self.video_id, self.track), first, last)

    def rail_only_share(self, at=None):
        notes = self.render()[0]['notes']
        return dm.rail_only_windows(sorted(notes, key=lambda n: n['time']), self.beat, at)

    def yellow_share(self):
        notes = self.render()[0]['notes']
        return 100 * sum(note['hand'] == 'both' for note in notes) / max(1, len(notes))

    def add_yellow(self):
        """Swing yellow two-hand targets (yellow_swing) through ordinary moves until yellow_pct reaches its goal.

        Plain pair moves go first, louder bars first. After a swing goes in, the next entry gets one too, so
        two in a row make a swing run; never more than two. A swing that makes another gate fail is undone.
        """
        if 'yellow_pct' in bd.gate_waivers(self.timeline) or not self.allowed('yellow_swing'):
            return 0
        self.load_peaks()
        gates = set(self.gates())
        placed, tried = 0, set()

        def candidate(entry):
            return (entry['move'] not in SPECIAL and length(entry) in (4, 8) and start(entry) not in tried
                    and not self.held(entry) and not self.quiet_bar(entry) and not self.body_action(entry))

        def place_at(index):
            saved = self.timeline
            tried.add(start(self.timeline['moves'][index]))
            if not self.try_figure(index, 'yellow_swing'):
                return False
            if set(self.gates()) - gates:  # e.g. BLKKK's scoops held its rail bend up
                self.timeline = saved
                return False
            return True

        while self.yellow_share() < YELLOW_GOAL:
            slots = sorted((not self.plain(e['move']), -self.loudness.get(math.floor(start(e) / 4), 0), start(e), i)
                           for i, e in enumerate(self.timeline['moves']) if candidate(e))
            if not slots:
                break
            index = slots[0][3]
            entry = self.timeline['moves'][index]
            position, slot = start(entry), length(entry)
            if not place_at(index):
                continue
            placed += 1
            self.notes_log.append(f'yellow_swing at bar {math.floor(position / 4)} (was {entry["move"]})')
            if slot == 4:  # a second swing makes the run
                follower = next((i for i, e in enumerate(self.timeline['moves'])
                                 if abs(start(e) - position - 4) < 1e-6 and candidate(e)), None)
                if follower is not None and self.yellow_share() < YELLOW_GOAL + 2:
                    was = self.timeline['moves'][follower]['move']
                    if place_at(follower):
                        placed += 1
                        self.notes_log.append(f'yellow_swing at bar {math.floor(position / 4) + 1} (was {was})')
        return placed

    def peak_held(self, entry):
        """Held by a standout peak alone: no cue, no other accent, not a run or special move."""
        lo, hi = start(entry), start(entry) + length(entry)
        cues = [self.position(cue['time']) for cue in self.timeline.get('musicalCues', [])]
        accents = [a for a in self.timeline.get('accents', []) if lo <= start(a) < hi]
        return (self.held(entry) and not any(lo - .5 <= c < hi + .5 for c in cues)
                and all(a.get('peak') for a in accents)
                and entry['move'] not in SPECIAL and 'peak' not in MOVES[entry['move']])

    def figure_around_peak(self, index, name, plain_before, figure_before=None):
        entry = self.timeline['moves'][index]
        lo, hi = start(entry), start(entry) + length(entry)
        snapshot = copy.deepcopy(self.timeline)
        repeat = length(entry) // MOVES[name]['beats']
        replacement = at(lo, move=name, **({'repeat': repeat} if repeat > 1 else {}))
        if entry.get('mirror'):
            replacement['mirror'] = True
        if name in LEAN_FIGURES:
            replacement['walls'] = True
        if repeat > 1 and MOVES[name]['follow'] == 'mirror':
            replacement['alternate'] = True
        self.timeline['moves'][index] = replacement
        self.timeline['accents'] = [a for a in self.timeline.get('accents', [])
                                    if not (a.get('peak') and lo - .75 <= start(a) < hi + .75)]
        with quiet():
            self.answer_peaks()
        candidate, self.timeline = self.timeline, snapshot
        if not (self.clean(candidate, lo - 2, hi + 2) and self.peaks_hold(candidate, lo, hi)):
            return False
        self.timeline = candidate
        figure, plain = self.figure_shares()
        if plain < plain_before and figure >= FIGURE_GOALS[1] - 2:
            return True
        if figure_before is not None and figure > figure_before and plain <= FIGURE_GOALS[0]:
            return True  # a harder chart: more figures, plain pairs still in bounds
        self.timeline = snapshot
        return False

    def try_figure(self, index, name):
        entry = self.timeline['moves'][index]
        position, slot = start(entry), length(entry)
        repeat = slot // MOVES[name]['beats']
        for mirror in (bool(entry.get('mirror')), not entry.get('mirror')):
            replacement = at(position, move=name, **({'repeat': repeat} if repeat > 1 else {}))
            if mirror:
                replacement['mirror'] = True
            if name in LEAN_FIGURES:
                replacement['walls'] = True
            if repeat > 1 and MOVES[name]['follow'] == 'mirror':
                replacement['alternate'] = True
            candidate = copy.deepcopy(self.timeline)
            candidate['moves'][index] = replacement
            candidate['accents'] = [a for a in candidate.get('accents', [])
                                    if not (a.get('tap') and position <= start(a) < position + slot)]
            if self.clean(candidate, position - 2, position + slot + 2) and \
                    self.peaks_hold(candidate, position, position + slot):
                self.timeline = candidate
                return True
        return False

    # ---- 5. enlarge -----------------------------------------------------------------------------
    def profile(self, name):
        """(travel units per beat, kind) for two back-to-back copies with this song's settings."""
        move = MOVES[name]
        notes = []
        for k in range(2):
            mirror = move['follow'] == 'mirror' and k % 2 == 1
            notes += place(name, k * move['beats'], mirror, stretch=self.timeline.get('stretch', 1),
                           widen=self.timeline.get('widen', 1),
                           bounce=0 if move.get('shaped') else self.timeline.get('bounce', 0))[0]
        rendered = to_seconds(notes, [], [], self.timeline['bpm'], 0)[0]
        total = 0.0
        for hand in ('left', 'right'):
            points = sorted(point for n in rendered if n['hand'] in (hand, 'both')
                            for point in [(n['time'], n['x'], n['y']), *map(tuple, n.get('rail', []))])
            total += sum(math.dist(a[1:], b[1:]) for a, b in zip(points, points[1:]))
        rails = sum(bool(n.get('rail')) for n in notes) / max(1, len(notes))
        return total / 2 / (2 * move['beats']), 'rail' if rails >= .5 else 'step'

    def enlarge(self, threshold, rails=False, limit=math.inf):
        """Swap moves whose travel per beat is below threshold for larger ones of the same kind.

        rails=True instead turns up to `limit` step moves into rail moves at least as large, for a chart
        whose peak windows took out too many rails.
        """
        profiles = {name: self.profile(name) for name in MOVES}
        goal = TRAVEL_GOAL * self.beat
        pool = [name for name, move in MOVES.items()
                if self.allowed(name) and name not in SPECIAL and 'peak' not in move and move['beats'] in (2, 4)
                and move['energy'] >= 2 and (rails or profiles[name][0] >= goal)
                and not any(e[0] in ('wall', 'crouch') for e in move['events'])]
        used = Counter(e['move'] for e in self.timeline['moves'])
        swaps = 0
        for index in range(len(self.timeline['moves'])):
            entry = self.timeline['moves'][index]
            size, kind = profiles[entry['move']]
            if swaps >= limit or self.protected(entry) or self.quiet_bar(entry):
                continue
            if (kind != 'step' or size > threshold) if rails else size >= threshold:
                continue
            want = 'rail' if rails else kind
            slot = length(entry)
            choices = sorted((used[name], -profiles[name][0], name) for name in pool
                             if profiles[name][1] == want and slot % MOVES[name]['beats'] == 0
                             and slot // MOVES[name]['beats'] <= 2 and name != entry['move']
                             and (not rails or profiles[name][0] >= size))
            for _, _, name in choices[:8]:
                repeat = slot // MOVES[name]['beats']
                done = False
                for mirror in (bool(entry.get('mirror')), not entry.get('mirror')):
                    replacement = at(start(entry), move=name, **({'repeat': repeat} if repeat > 1 else {}))
                    if mirror:
                        replacement['mirror'] = True
                    if repeat > 1 and MOVES[name]['follow'] == 'mirror':
                        replacement['alternate'] = True
                    candidate = copy.deepcopy(self.timeline)
                    candidate['moves'][index] = replacement
                    if self.clean(candidate, start(entry) - 2, start(entry) + slot + 2):
                        self.timeline = candidate
                        used[name] += 1
                        used[entry['move']] -= 1
                        swaps += 1
                        done = True
                        break
                if done:
                    break
        return swaps

    def hand_gap(self, name):
        """Mean distance between the hands over two back-to-back copies with this song's settings."""
        from mastersynth.gates.audit_charts import interpolate

        move = MOVES[name]
        notes = []
        for k in range(2):
            mirror = move['follow'] == 'mirror' and k % 2 == 1
            notes += place(name, k * move['beats'], mirror, stretch=self.timeline.get('stretch', 1),
                           widen=self.timeline.get('widen', 1),
                           bounce=0 if move.get('shaped') else self.timeline.get('bounce', 0))[0]
        rendered = to_seconds(notes, [], [], self.timeline['bpm'], 0)[0]
        paths = {hand: sorted(tuple(point) for n in rendered if n['hand'] in (hand, 'both')
                              for point in [(n['time'], n['x'], n['y']), *n.get('rail', [])])
                 for hand in ('left', 'right')}
        if not paths['left'] or not paths['right']:
            return 0.0
        times = np.linspace(0, 2 * move['beats'] * self.beat, 48)
        return float(np.mean([math.dist(interpolate(paths['left'], t), interpolate(paths['right'], t))
                              for t in times]))

    def tighten(self, limit):
        """Swap up to `limit` of the widest-gap moves for same-kind moves of similar energy that keep the
        hands closer (mean gap 0.45 or less) without losing travel."""
        gaps = {name: self.hand_gap(name) for name in MOVES if self.allowed(name)}
        profiles = {name: self.profile(name) for name in gaps}
        pool = [name for name in gaps if name not in SPECIAL and 'peak' not in MOVES[name]
                and MOVES[name]['beats'] in (2, 4) and gaps[name] <= .45
                and not any(e[0] in ('wall', 'crouch') for e in MOVES[name]['events'])]
        used = Counter(e['move'] for e in self.timeline['moves'])
        order = sorted(range(len(self.timeline['moves'])),
                       key=lambda i: -gaps.get(self.timeline['moves'][i]['move'], 0))
        swaps = 0
        for index in order:
            entry = self.timeline['moves'][index]
            name = entry['move']
            if swaps >= limit or gaps.get(name, 0) <= .55 or self.protected(entry):
                continue
            slot, (size, kind) = length(entry), profiles[name]
            choices = sorted((used[other], gaps[other], other) for other in pool
                             if profiles[other][1] == kind and profiles[other][0] >= size
                             and abs(MOVES[other]['energy'] - MOVES[name]['energy']) <= 1
                             and slot % MOVES[other]['beats'] == 0 and slot // MOVES[other]['beats'] <= 2)
            for _, _, other in choices[:8]:
                repeat = slot // MOVES[other]['beats']
                replacement = at(start(entry), move=other, **({'repeat': repeat} if repeat > 1 else {}))
                if entry.get('mirror'):
                    replacement['mirror'] = True
                if repeat > 1 and MOVES[other]['follow'] == 'mirror':
                    replacement['alternate'] = True
                candidate = copy.deepcopy(self.timeline)
                candidate['moves'][index] = replacement
                if self.clean(candidate, start(entry) - 2, start(entry) + slot + 2):
                    self.timeline = candidate
                    used[other] += 1
                    used[name] -= 1
                    swaps += 1
                    break
        return swaps

    # ---- gates ----------------------------------------------------------------------------------
    def gates(self):
        with TemporaryDirectory() as scratch, quiet():
            try:
                failed = bd.build(self.video_id, self.timeline, self.track, Path(scratch) / 'check.synth',
                                  source_path=Path(scratch) / 'check.json')
            except SystemExit as error:
                return [f'render: {error}']
            failed += bd.review_package(Path(scratch) / 'check.synth', self.timeline.get('musicalCues', ()))
        return failed


def attempt(job, failed, change, label):
    """Apply change(job); keep it only if it renders and adds no failure that was not there before."""
    snapshot = copy.deepcopy(job.timeline)
    detail = change(job)
    result = job.gates()
    added = [gate for gate in result if gate not in failed]
    if 'standout peaks' in added:  # a swapped move may have carried a peak's answer: answer it again
        job.answer_peaks()
        result = job.gates()
        added = [gate for gate in result if gate not in failed]
    print(f'  {label}{f" ({detail})" if detail is not None else ""} -> {result}'
          + (f'; reverted for {added}' if added else ''))
    if added:
        job.timeline = snapshot
        return failed, False
    return result, True


def set_widen(value):
    def change(job):
        if value == 1:
            job.timeline.pop('widen', None)
        else:
            job.timeline['widen'] = value
    return change


def grow(job, failed):
    """Enlarge small moves, then widen the outer columns, until travel, reach and big moves pass."""
    for widen in (1, 1.25, 1.5):
        if widen < job.timeline.get('widen', 1):
            continue
        if widen != job.timeline.get('widen', 1):
            failed, kept = attempt(job, failed, set_widen(widen), f'widen {widen}')
            if not kept:
                return failed
        for factor in (.75, .9, 1.05, 1.2):
            if not SIZE_GATES & set(failed):
                return failed
            threshold = factor * TRAVEL_GOAL * job.beat
            failed, kept = attempt(job, failed, lambda j: f'{j.enlarge(threshold)} swaps',
                                   f'enlarge below {factor:.2f} x goal')
            if not kept:
                break
    return failed


def run(video_id, dry_run=False):
    path = DATA / 'dance' / f'{video_id}.timeline.json'
    raw = path.read_text(encoding='utf-8-sig')
    stamp = path.stat().st_mtime
    original = json.loads(raw)
    if original.get('final'):  # played and finalized by the user: never reworked again
        final = original['final']
        print(f'{video_id}: final since {final.get("date")} ({final.get("reason", "")}); nothing changed')
        return []
    job = Recraft(video_id, copy.deepcopy(original))
    timeline = job.timeline
    timeline['moves'] = sorted(timeline['moves'], key=start)
    timeline.setdefault('stretch', 1.33)
    timeline.setdefault('bounce', 2.5)
    print(f'{video_id}: start {job.gates()}')
    answered, missed = job.answer_cues()
    if answered or missed:
        print(f'  shaped cues: {answered} answered, {missed} left for a hand recraft')
    answered, missed = job.answer_peaks()
    print(f'  peaks: {answered} answered, {missed} left for a hand recraft')
    turns, swings = job.add_runs()
    print(f'  runs: {turns} rotation, {swings} swing')
    placed = job.add_figures()
    figure, plain = job.figure_shares()
    print(f'  figures: {placed} placed; figure {figure:.1f}% (goal {job.figure_goal}), plain pairs {plain:.1f}%, '
          f'rail-only {job.rail_only_share():.1f}%')
    placed = job.open_up()
    share, _ = job.opening_share()
    print(f'  opening: {placed} figures placed; first {OPENING_SECONDS:.0f} s {share:.1f}% figures')
    placed = job.add_yellow()
    print(f'  yellow: {placed} swings placed; yellow {job.yellow_share():.1f}% of targets')
    placed = job.cover_hits()
    taps = job.tap_hits()
    floor = bd.strong_hit_floor(job.track, job.timeline)
    print(f'  strong hits: {placed} swaps, {taps} taps; source {job.hit_share():.1f}% (packaged minimum {floor}%)')
    failed = job.gates()
    print(f'  after peaks and runs: {failed or "all gates pass"}')
    for round_ in range(4):
        before = list(failed)
        if SIZE_GATES & set(failed):
            failed = grow(job, failed)
        if 'rail_pct' in failed:
            failed, _ = attempt(job, failed, lambda j: f'{j.enlarge(math.inf, rails=True, limit=6)} swaps',
                                'step moves to rail moves')
        for limit in (8, 16, 32):  # first swap the moves that hold the hands far apart
            if 'handgap_mean' not in failed:
                break
            failed, _ = attempt(job, failed, lambda j, n=limit: f'{j.tighten(n)} swaps', f'tighten up to {limit}')
        if 'handgap_mean' in failed:  # taller stacks spread the hands; trade a little height for it
            for stretch in (1.27, 1.2):
                if stretch < job.timeline.get('stretch', 1):
                    failed, kept = attempt(job, failed, lambda j, v=stretch: j.timeline.update(stretch=v),
                                           f'stretch {stretch}')
                    if kept and 'handgap_mean' not in failed:
                        break
        if RAIL_GATES & set(failed) and job.timeline.get('bounce', 0) < 3.5:
            failed, _ = attempt(job, failed, lambda j: j.timeline.update(bounce=j.timeline.get('bounce', 0) + .5),
                                f'bounce {job.timeline.get("bounce", 0) + .5}')
        if {'turn_runs', 'swing_runs'} & set(failed):
            job.add_runs()
            failed = job.gates()
        if {'plain_pair_pct', 'figure_pct', 'rail_only_pct'} & set(failed):
            failed, _ = attempt(job, failed, lambda j: f'{j.add_figures()} placed', 'figures')
        if 'yellow_pct' in failed:
            failed, _ = attempt(job, failed, lambda j: f'{j.add_yellow()} placed', 'yellow swings')
        if 'strong hits' in failed:
            failed, _ = attempt(job, failed, lambda j: f'{j.cover_hits()} swaps, {j.tap_hits()} taps', 'strong hits')
        cue_names = {cue['name'] for cue in job.timeline.get('musicalCues', ())}
        if any(gate.split(' at ')[0] in cue_names for gate in failed):
            answered, missed = job.answer_cues()
            failed = job.gates()
            print(f'  cue pass: {answered} answered, {missed} left -> {failed}')
        if 'standout peaks' in failed:
            answered, missed = job.answer_peaks()
            failed = job.gates()
            print(f'  peak pass: {answered} answered, {missed} left -> {failed}')
        if not failed or failed == before:
            break
    for line in job.notes_log:
        print('   ', line)
    print(f'  result: {failed or "all gates pass"}')
    if dry_run:
        return failed
    if any(gate.startswith('render') for gate in failed):
        raise SystemExit(f'{video_id}: the reworked timeline does not render; nothing written')
    if path.stat().st_mtime != stamp:
        raise SystemExit(f'{path.name} changed on disk during the recraft; nothing written')
    with ZipFile(DATA / 'history.zip', 'a', ZIP_DEFLATED) as archive:
        names, stem, number = set(archive.namelist()), f'dance/{video_id}.pre-recraft-{datetime.date.today()}', 1
        member = f'{stem}.timeline.json'
        while member in names and archive.read(member).decode('utf-8') != raw:  # a later pass the same day
            number += 1
            member = f'{stem}-{number}.timeline.json'
        if member not in names:
            archive.writestr(member, raw)
    result = {key: job.timeline[key] for key in KEY_ORDER if key in job.timeline}
    result.update({key: value for key, value in job.timeline.items() if key not in result})
    path.write_text(json.dumps(result, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'  wrote {path.name}; previous version in history.zip as {member}')
    return failed


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('ids', nargs='+')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    for video_id in args.ids:
        run(video_id, args.dry_run)


if __name__ == '__main__':
    main()
