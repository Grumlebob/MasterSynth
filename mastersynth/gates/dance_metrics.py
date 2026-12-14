"""Score how much a Synth Riders chart makes the player dance, against reference charts.

The numbers model each hand as moving in a straight line from one object (or the end
of its rail) to the next, sampled every 10 ms. They do not replace a headset run; they
catch the failure modes the first batch had: hands parked near the middle, scissoring
instead of travelling together, no weight shifts, a relentless 8th-note stream, no
walls, and coordinates that do not line up into readable shapes.

Usage (from the workspace root):
    python -m mastersynth metrics "Songs/Kanye West - BLKKK SKKKN HEAD (Master).synth"
    python -m mastersynth metrics "data/dance/q604eed4ad0.json" --sections
    python -m mastersynth metrics --references "<folder of reference .synth files>"

Accepts a .synth package (Master, else Expert) or an editable chart JSON in the
pack_synth.py source format. Exit code 1 if any metric fails, so it can gate a build.
"""

import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np

from mastersynth.shared.zip_password import ZIP_PASSWORD

GRID = 0.1367  # Synth Riders editor snap step; references place most targets on multiples of it.
STEP = 0.01

# Target ranges measured on the reference Master/Expert charts in
# "Synth Riders Custom Songs" (Dragostea Din Tei, Grace Kelly, Stronger, We Didn't
# Start the Fire, Don't Stop Me Now, Love Today, Levitating, Howl, Say So and others).
# (low, high, why). None means unbounded on that side.
TARGETS = {
    'nps': (2.8, 6.0, 'targets per second over the mapped span'),
    'travel_per_s': (1.45, 2.6, 'mean hand speed (game units/s); first batch 0.63-1.12, Dragostea 2.16'),
    'speed_p99': (None, 6.5, 'fastest 1% of hand motion; above this reads as a teleport'),
    'centroid_sd_x': (0.18, 0.34, 'how far the two-hand midpoint (your weight) travels sideways'),
    'weight_swaps_per_min': (40, 100, 'midpoint crossing from one side (|x|>0.18) to the other; Dragostea 69'),
    'parallel_pct': (55, 85, 'share of motion where both hands move the same horizontal direction'),
    'crossed_pct': (6, 32, 'time the left hand is right of the right hand'),
    'crossed_ygap': (0.20, None, 'vertical gap while crossed: one hand clearly over the other'),
    'handgap_mean': (0.34, 0.55, 'mean distance between hands; first batch 0.57-0.64 = arms parked wide'),
    'rail_pct': (10, 45, 'objects that carry a rail'),
    'gap_half_pct': (None, 72, 'share of inter-onset gaps that are a 1/2 beat; first batch 57-84'),
    'gap_beat_pct': (12, None, 'share of 1-beat gaps: breathing room and weight on the beat'),
    'snap_pct': (60, None, 'house rule, not a reference range: coordinates on the 0.1367 editor grid (+-0.012)'),
    'rotations': (12, None, 'single-hand loops of >= 270 degrees within 2 beats'),
    'side_walls': (24, None, 'house rule from Dragostea: side-wall events (segments within 80 ms merged)'),
    'sway_runs': (3, None, 'house rule from Dragostea: runs of >= 4 side walls alternating sides at <= 1.25 beats'),
    'wall_conflicts': (None, 0, 'targets on the blocked side within 0.08 s of a side wall'),
    'reach_violations': (None, 0, 'targets outside x +-0.90, y -0.60..+0.76'),
    # Size and shape, measured on 26 reference charts on 2026-12-09. Each floor passes at least 23 of them;
    # the 13 dance-batch exports of that date missed most of them.
    'reach_pct': (28, None, 'same-hand steps of at least 0.60 units; references 29-66, dance batch 11-31'),
    'height_span': (.90, None, 'vertical spread of target heads, 2nd-98th percentile; references 0.92-1.22'),
    'high_pct': (3, None, 'heads at y >= 0.45 (grid row 4); references 2-16, dance batch 0-3'),
    'low_pct': (8, None, 'heads at y <= -0.35 (grid row -3 and lower); references 4-34'),
    'big_moves_per_min': (28, None, 'one-beat hand displacements of 0.90+ units; references 21-107, Dragostea 107'),
    'rail_reach': (.85, None, 'median rail path per beat in units; references 0.73-1.86, dance batch 0.51-0.70'),
    'rail_bulge': (.25, None, 'median rail bend away from its straight line; references 0.27-0.60, batch 0.06-0.22'),
    'rail_height': (.40, None, 'median climb or drop inside a rail; references 0.38-0.82, dance batch 0.20-0.29'),
    'turn_runs': (2, None, 'house rule: full-size runs where the top hand swaps twice (Stronger 2, Dragostea 5, batch 0)'),
    'windmills': (0, None, 'turn runs that also swing the pair side to side, as Dragostea 0:24 (3); see double_windmill'),
    'swing_runs': (1, None, 'house rule: the pair swings side, bottom, other side, bottom (Dragostea 0:22.6, Lights 2, '
                            '5 of 26 references, batch 0); see pendulum and scoop_pendulum'),
    # Figures, measured on 27 reference charts on 2026-12-09 (figure_windows): the dance batch was built from
    # rail-less pair after pair. GOOBA felt like flow rather than dance moves.
    'plain_pair_pct': (None, 9, 'two-beat stretches of only rail-less two-hand hits; references 0-8.5 '
                                '(Take On Me 16), batch 5-33, GOOBA 31'),
    'figure_pct': (15, None, 'house rule: two-beat stretches inside a rotation or swing run or riding pumping, '
                             'flapping or looping rails on both hands; Dragostea 26, references 3-28 (median 9), '
                             'batch 8-16; see fist_pump, seesaw_flap, arm_circles, twin_loop'),
    'yellow_pct': (4, None, 'house rule: yellow two-hand targets as a share of all targets; references 0-12.4 '
                            '(median 5.8, Dragostea 2.9, Stronger 7.2), batch 0.2-2.5; see yellow_swing'),
    'same_spot_pct': (None, 3, 'house rule: a rail target followed within a beat by one on its own spot; '
                                'references 0-5.3 (median 1, Stronger 5.3, Dragostea 4.5), batch 1.6-13.7; '
                                'see dance_moves.chain'),
    'rail_only_pct': (None, 10, 'house rule: two-beat stretches riding a rail with no new target, an easy '
                                'break; references 0-18 (median 8, Dragostea 3.5, Take On Me 35), batch 6-17'),
    'paired_pct': (None, 80, 'review: one-hand targets that land with the other hand; references 22-79, batch 71-97'),
}
REVIEW_METRICS = {'paired_pct'}  # shown for review; they never fail a build
WAIVABLE = {'plain_pair_pct', 'figure_pct', 'yellow_pct', 'same_spot_pct', 'rail_only_pct', 'strong_hit_pct'}  # a timeline may keep a played, liked style with a reason (gateWaivers)

WALL_STYLE_METRICS = {'side_walls', 'sway_runs'}
MOVEMENT_PROFILES = {
    'balanced': set(),
    'phrase-led': {'crossed_pct', 'weight_swaps_per_min', 'rotations'},
}
# A phrase-led chart may sit below the balanced travel target, but not below this floor.
# The slowest reference (Stayin' Alive, 2.2 targets/s) travels 1.11 units/s; the next is 1.40.
PROFILE_FLOORS = {'phrase-led': {'travel_per_s': 1.30}}


def load_synth(path):
    import pyzipper
    with pyzipper.AESZipFile(path) as archive:
        archive.setpassword(ZIP_PASSWORD)
        meta = json.loads(archive.read('beatmap.meta.bin'))
    difficulty = next((d for d in ('Master', 'Expert') if meta['Track'].get(d)), None)
    if difficulty is None:
        raise ValueError(f'{path} has no Master or Expert targets')
    notes = []
    for items in meta['Track'][difficulty].values():
        for item in items:
            x, y, z = item['Position']
            hand = ('right', 'left', 'either', 'both')[item['Type']]
            rail = [[s[2] / 20, s[0], s[1]] for s in (item['Segments'] or [])]
            notes.append({'time': z / 20, 'hand': hand, 'x': x, 'y': y, 'rail': rail})
    walls = [{'time': s['position'][2] / 20, 'type': s['slideType'], 'x': s['position'][0]}
             for s in meta['Slides'][difficulty]]
    crouches = [c['position'][2] / 20 for c in (meta.get('Crouchs') or {}).get(difficulty, [])]
    bookmarks = [{'time': b['time'] * 60 / meta['BPM'] / 64, 'name': b['name']}
                 for b in (meta.get('Bookmarks') or {}).get('BookmarksList', [])]
    return {'bpm': meta['BPM'], 'notes': notes, 'walls': walls, 'crouches': crouches,
            'bookmarks': bookmarks, 'difficulty': difficulty}


def load_source(path):
    source = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    side_type = {'right': 0, 'left': 1, 'center': 2, 'diag-right': 3, 'diag-left': 4}
    walls = [{'time': w['time'], 'type': w.get('type', side_type[w['side']]), 'x': w.get('x', 0)}
             for w in source.get('walls', [])]
    notes = [{**n, 'rail': n.get('rail', [])} for n in source['notes']]
    return {'bpm': source['bpm'], 'notes': notes, 'walls': walls,
            'crouches': [c['time'] for c in source.get('crouches', [])],
            'bookmarks': source.get('bookmarks', []), 'difficulty': 'Master'}


def load(path):
    return load_synth(path) if str(path).lower().endswith('.synth') else load_source(path)


def hand_points(notes, hand):
    points = []
    for note in notes:
        if note['hand'] == hand or note['hand'] == 'both':
            dx = 0 if note['hand'] != 'both' else (-.08 if hand == 'left' else .08)
            points.append((note['time'], note['x'] + dx, note['y']))
            points.extend((t, x + dx, y) for t, x, y in note.get('rail', ()))
    points.sort()
    return points


def challenge_report(chart):
    """Require early travel, sustained weight changes and both stacked crossovers."""
    window = 8
    traces = [np.array(hand_points(chart['notes'], hand)) for hand in ('left', 'right')]
    if any(len(path) < 2 for path in traces):
        print('  FAIL  dance challenge needs a playable path for each hand.')
        return ['hand paths']

    start = min(note['time'] for note in chart['notes'])
    end = max(path[-1, 0] for path in traces)

    def movement_window(seconds):
        first = round((seconds - start) / STEP)
        positions = [path[first:first + round(window / STEP) + 1] for path in sampled]
        travel = sum(np.linalg.norm(np.diff(hand, axis=0), axis=1).sum() for hand in positions) / (2 * window)
        midpoint = (positions[0][:, 0] + positions[1][:, 0]) / 2
        sides = np.sign(midpoint[np.abs(midpoint) > .18])
        return travel, int(np.count_nonzero(sides[1:] != sides[:-1]))

    times = np.arange(start, max(end, start + window) + STEP, STEP)
    sampled = [np.column_stack([np.interp(times, path[:, 0], path[:, axis]) for axis in (1, 2)])
               for path in traces]
    failures = []
    travel, shifts = movement_window(start)
    if travel < 1.15 or shifts < 3:
        failures.append('opening movement')
    print(f'  {"FAIL" if failures else "ok"} opening {start:.2f}–{start + window:.2f}s | '
          f'{travel:.2f} units/s, {shifts} side changes (minimum 1.15 and 3)')

    midpoint = (start + end) / 2
    for label, region_start, region_end in (
            ('first half after the opening', start + window, midpoint),
            ('second half', max(start + window, midpoint), end)):
        for seconds in np.arange(region_start, region_end - window + STEP, 1):
            travel, shifts = movement_window(seconds)
            if travel >= 1.30 and shifts >= 4:
                print(f'  ok {label} {seconds:.2f}–{seconds + window:.2f}s | '
                      f'{travel:.2f} units/s, {shifts} side changes')
                break
        else:
            failures.append(f'dance passage in the {label}')
            print(f'  FAIL {label} needs an 8s passage with at least 1.30 units/s and 4 side changes.')

    left, right = sampled
    both_active = (times >= max(path[0, 0] for path in traces)) & (times <= min(path[-1, 0] for path in traces))
    stacked = both_active & (left[:, 0] - right[:, 0] >= .08) & (np.abs((left[:, 0] + right[:, 0]) / 2) <= .32)
    minimum_crossing = round(.08 / STEP) + 1
    for label, height in (('left above right', left[:, 1] - right[:, 1]),
                          ('right above left', right[:, 1] - left[:, 1])):
        crossings = stacked & (height >= .22)
        consecutive = np.convolve(crossings.astype(int), np.ones(minimum_crossing, dtype=int), mode='valid')
        if not np.any(consecutive == minimum_crossing):
            failures.append(f'crossover with {label}')
            print(f'  FAIL chart needs a readable crossover with {label}.')
    return failures


def rotations(notes, beat):
    count = 0
    for hand in ('left', 'right'):
        pts = sorted((n['time'], n['x'], n['y']) for n in notes if n['hand'] == hand)
        i = 0
        while i < len(pts) - 2:
            total, j = 0.0, i
            while j + 1 < len(pts) and pts[j + 1][0] - pts[i][0] <= 2 * beat:
                a0, a1 = math.atan2(pts[j][2], pts[j][1]), math.atan2(pts[j + 1][2], pts[j + 1][1])
                turn = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
                if abs(turn) < .05 or (total and math.copysign(1, turn) != math.copysign(1, total)):
                    break
                total += turn
                j += 1
            if abs(total) >= 1.5 * math.pi:
                count += 1
                i = j
            else:
                i += 1
    return count


def wall_events(walls):
    events = []
    for wall in sorted(walls, key=lambda w: w['time']):
        # Only gameplay side walls count. References also draw decorative walls far off the
        # playfield (|x| up to ~8); those neither block a side nor cue a sway.
        if wall['type'] not in (0, 1) or abs(wall.get('x', 0)) > .15:
            continue
        if events and events[-1]['type'] == wall['type'] and wall['time'] - events[-1]['end'] <= .08:
            events[-1]['end'] = wall['time']
        else:
            events.append({'time': wall['time'], 'end': wall['time'], 'type': wall['type'], 'x': wall.get('x', 0)})
    return events


def sway_runs(events, beat):
    runs, length = 0, 1
    for prev, cur in zip(events, events[1:]):
        if cur['type'] != prev['type'] and cur['time'] - prev['time'] <= 1.25 * beat:
            length += 1
        else:
            runs += length >= 4
            length = 1
    return runs + (length >= 4)


def same_hand_steps(notes):
    """Distances from each contact (or its rail tail) to the same hand's next target."""
    steps = []
    for hand in ('left', 'right'):
        objects = sorted((n for n in notes if n['hand'] in (hand, 'both')), key=lambda n: n['time'])
        for first, second in zip(objects, objects[1:]):
            end = first['rail'][-1] if first.get('rail') else (first['time'], first['x'], first['y'])
            if second['time'] - end[0] > .05:
                steps.append(math.dist(end[1:], (second['x'], second['y'])))
    return np.array(steps)


def rail_shapes(notes, beat):
    """(path per beat, largest bend away from the chord, vertical span) for rails of at least 0.2 s."""
    rows = []
    for note in notes:
        rail = note.get('rail') or []
        if not rail or rail[-1][0] - note['time'] < .2:
            continue
        path = np.array([[note['time'], note['x'], note['y']], *rail], dtype=float)
        beats = (path[-1, 0] - path[0, 0]) / beat
        times = np.linspace(path[0, 0], path[-1, 0], max(3, round(beats * 8) + 1))
        x, y = (np.interp(times, path[:, 0], path[:, axis]) for axis in (1, 2))
        length = float(np.hypot(np.diff(x), np.diff(y)).sum())
        chord = math.hypot(x[-1] - x[0], y[-1] - y[0])
        if chord > 1e-6:
            bulge = float(np.max(np.abs((x - x[0]) * (y[-1] - y[0]) - (y - y[0]) * (x[-1] - x[0]))) / chord)
        else:
            bulge = float(np.max(np.hypot(x - x[0], y - y[0])))
        rows.append((length / beats, bulge, float(y.max() - y.min())))
    return np.array(rows).reshape(-1, 3)


def big_moves(notes, beat):
    """Count one-beat windows in which a hand ends at least 0.90 units from where it started."""
    count, step = 0, round(beat / STEP)
    for hand in ('left', 'right'):
        points = hand_points(notes, hand)
        if len(points) < 2:
            continue
        path = np.array(points)
        times = np.arange(path[0, 0], path[-1, 0], STEP)
        x, y = (np.interp(times, path[:, 0], path[:, axis]) for axis in (1, 2))
        moved = np.hypot(x[step:] - x[:-step], y[step:] - y[:-step]) >= .9
        index = 0
        while index < len(moved):
            if moved[index]:
                count += 1
                index += step
            else:
                index += 1
    return count


def paired_contacts(notes):
    """[(time, (lx, ly), (rx, ry))] for every moment both hands have a target head, in time order."""
    by_time = {}
    for note in notes:
        if note['hand'] in ('left', 'right'):
            hands = by_time.setdefault(round(note['time'], 2), {'time': note['time']})
            hands[note['hand']] = (note['x'], note['y'])
    return [(hands['time'], hands['left'], hands['right'])
            for hands in sorted(by_time.values(), key=lambda entry: entry['time'])
            if 'left' in hands and 'right' in hands]


def chains(poses, beat):
    """Split [(time, kind or None)] into runs of classified poses at most one beat apart: [(time, kind)]."""
    index = 0
    while index < len(poses):
        last = index
        while (last + 1 < len(poses) and poses[last][1] is not None and poses[last + 1][1] is not None
               and poses[last + 1][0] - poses[last][0] <= beat * 1.05):
            last += 1
        yield [(time, kind) for time, kind in poses[index:last + 1] if kind]
        index = last + 1


def swing_runs(notes, beat, spans=None):
    """Count runs where the pair swings side, low centre, other side, low centre, back again.

    The low pose has both hands at or below -0.20 with their midpoint within 0.30 of centre; the side
    pose has both hands on one side and their midpoint at least 0.40 out. A run alternates low and side
    poses at most one beat apart and changes sides at least twice. A yellow two-hand target is a pair at one
    point, so yellow_swing's upside-down pendulum counts too.
    """
    poses = []
    yellow = [(n['time'], (n['x'], n['y']), (n['x'], n['y'])) for n in notes if n['hand'] == 'both']
    for time, (lx, ly), (rx, ry) in sorted(paired_contacts(notes) + yellow, key=lambda contact: contact[0]):
        middle = (lx + rx) / 2
        if abs(middle) <= .3 and max(ly, ry) <= -.2:
            poses.append((time, 'v'))
        elif abs(middle) >= .4 and (min(lx, rx) > .1 or max(lx, rx) < -.1):
            poses.append((time, '<' if middle < 0 else '>'))
        else:
            poses.append((time, None))
    count = 0
    for chain in chains(poses, beat):
        # split the chain wherever two low or two side poses meet; count each alternating stretch
        stretch = chain[:1]
        for item in chain[1:] + [(None, None)]:
            if item[1] is not None and (item[1] == 'v') != (stretch[-1][1] == 'v'):
                stretch.append(item)
                continue
            kinds = [kind for _, kind in stretch]
            sides = [kind for kind in kinds if kind != 'v']
            if kinds.count('v') >= 2 and sum(a != b for a, b in zip(sides, sides[1:])) >= 2:
                count += 1
                if spans is not None:
                    spans.append((stretch[0][0], stretch[-1][0]))
            stretch = [item]
    return count


def turn_runs(notes, beat, spans=None):
    """Count full-size rotation runs and windmills among simultaneous two-hand contacts.

    A stack has the hands within 0.30 units sideways, at least 0.55 apart vertically and near the centre;
    a side pose has the pair level and its midpoint at least 0.45 off centre. A run is a chain of these
    poses at most one beat apart in which the top hand swaps at least twice; it is a windmill when its
    side poses also change sides. Compact rotations stay below these sizes.
    """
    poses = []
    yellow = [(n['time'], (n['x'], n['y']), (n['x'], n['y'])) for n in notes if n['hand'] == 'both']
    for time, (lx, ly), (rx, ry) in sorted(paired_contacts(notes) + yellow, key=lambda contact: contact[0]):
        middle = (lx + rx) / 2
        if abs(rx - lx) <= .3 and abs(ry - ly) >= .55 and abs(middle) <= .35:
            poses.append((time, 'L' if ly > ry else 'R'))
        elif rx - lx >= .2 and abs(ry - ly) < .25 and abs(middle) >= .45:
            poses.append((time, '<' if middle < 0 else '>'))
        else:
            poses.append((time, None))
    rotations = windmills = 0
    for chain in chains(poses, beat):
        kinds = [kind for _, kind in chain]
        stacks = [kind for kind in kinds if kind in 'LR']
        sides = [kind for kind in kinds if kind in '<>']
        if sum(a != b for a, b in zip(stacks, stacks[1:])) >= 2:
            rotations += 1
            windmills += len(set(sides)) == 2
            if spans is not None:
                spans.append((chain[0][0], chain[-1][0]))
    return rotations, windmills


def direction_turns(values, minimum):
    """Turning points in a sampled path whose swing on both sides is at least `minimum` units."""
    count, direction, extreme = 0, 0, values[0]
    for value in values[1:]:
        if direction >= 0 and value > extreme:
            extreme = value
            direction = 1 if direction or value - values[0] >= minimum else 0
        elif direction <= 0 and value < extreme:
            extreme = value
            direction = -1 if direction or values[0] - value >= minimum else 0
        if direction == 1 and extreme - value >= minimum:
            count, direction, extreme = count + 1, -1, value
        elif direction == -1 and value - extreme >= minimum:
            count, direction, extreme = count + 1, 1, value
    return count


def figure_windows(notes, beat, plain_at=None):
    """(figure_pct, plain_pair_pct, paired_pct) over two-beat windows that hop by one beat.

    A figure window lies inside a rotation or swing run, or has both hands on rails at least 60% of the
    time while each turns twice (0.15 units, up-down or sideways: a pump or a flap) or loops (a path of
    0.6 units or more that ends less than half of it from where it began). A plain-pair window has at
    least four targets, three or more left+right pairs, every hit a pair and no rail on either hand: the
    pair-after-pair flow GOOBA was built from (2026-12-09). paired_pct is the share of one-hand targets
    that land together with the other hand. Pass a list as plain_at to collect each plain window's start (s).
    """
    singles = sorted((n for n in notes if n['hand'] in ('left', 'right')), key=lambda n: n['time'])
    hits, index = [], 0
    while index < len(singles):  # group targets landing within 30 ms
        group = [singles[index]]
        while index + len(group) < len(singles) and singles[index + len(group)]['time'] - group[0]['time'] <= .03:
            group.append(singles[index + len(group)])
        hits.append(group)
        index += len(group)
    pairs = [g for g in hits if {n['hand'] for n in g} == {'left', 'right'}]
    paired_pct = 100 * sum(len(g) for g in pairs) / max(1, len(singles))
    pair_times = np.array(sorted(min(n['time'] for n in g) for g in pairs))
    hit_times = np.array(sorted([min(n['time'] for n in g) for g in hits]
                                + [n['time'] for n in notes if n['hand'] == 'both']))
    runs = []
    turn_runs(notes, beat, runs)
    swing_runs(notes, beat, runs)
    t0 = min(n['time'] for n in notes)
    t1 = max([n['time'] for n in notes] + [n['rail'][-1][0] for n in notes if n.get('rail')])
    grid = np.arange(t0, t1, STEP)
    tracks = {}
    for hand in ('left', 'right'):
        points = []
        for note in notes:
            if note['hand'] in (hand, 'both'):
                dx = 0 if note['hand'] != 'both' else (-.08 if hand == 'left' else .08)
                points.append((note['time'], note['x'] + dx, note['y'], 0.0))
                points.extend((t, x + dx, y, 1.0) for t, x, y in note.get('rail', ()))
        if len(points) < 2:
            return 0.0, 0.0, paired_pct
        arr = np.array(sorted(points, key=lambda point: point[0]))
        # the short reach from a rail's end into the next target still rides the rail chain (dance_moves.chain)
        reach = np.zeros(len(arr), dtype=bool)
        reach[1:] = (arr[1:, 3] == 0) & (arr[:-1, 3] == 1) & (np.diff(arr[:, 0]) <= .3 * beat)
        arr[reach, 3] = 1.0
        after = np.searchsorted(arr[:, 0], grid, side='right')
        on_rail = np.where(after < len(arr), arr[np.minimum(after, len(arr) - 1), 3], 0) > 0
        tracks[hand] = (np.interp(grid, arr[:, 0], arr[:, 1]), np.interp(grid, arr[:, 0], arr[:, 2]), on_rail)
    hop = max(1, int(round(beat / STEP)))
    figure = plain = total = 0
    for first in range(0, len(grid) - 2 * hop, hop):
        window = slice(first, first + 2 * hop)
        lo, hi = grid[first], grid[first] + 2 * beat
        total += 1
        middle = (lo + hi) / 2
        if any(a - .5 * beat <= middle <= b + .5 * beat for a, b in runs):
            figure += 1
            continue
        (lx, ly, lr), (rx, ry, rr) = (tuple(part[window] for part in tracks[hand]) for hand in ('left', 'right'))
        if lr.mean() >= .6 and rr.mean() >= .6:
            paths = ((lx, ly), (rx, ry))
            turned = (min(direction_turns(list(y), .15) for _, y in paths) >= 2
                      or min(direction_turns(list(x), .15) for x, _ in paths) >= 2)
            lengths = [float(np.hypot(np.diff(x), np.diff(y)).sum()) for x, y in paths]
            looped = all(length >= .6 and math.hypot(x[-1] - x[0], y[-1] - y[0]) < .5 * length
                         for length, (x, y) in zip(lengths, paths))
            # Long travelling rails alone do not count: bounced rails travel far without a nameable figure,
            # and GOOBA scored as high as Dragostea that way.
            if turned or looped:
                figure += 1
                continue
        inside = np.sum((hit_times >= lo) & (hit_times < hi))
        paired = np.sum((pair_times >= lo) & (pair_times < hi))
        if inside >= 3 and paired == inside and not lr.any() and not rr.any():
            plain += 1
            if plain_at is not None:
                plain_at.append(float(lo))
    if not total:
        return 0.0, 0.0, paired_pct
    return 100 * figure / total, 100 * plain / total, paired_pct


def same_spot(notes, beat, at=None):
    """Share of same-hand target pairs at most a beat apart where a rail target is followed by one on its own
    spot (within 0.15 units): the hand taps one place while only the rail moves (Yale Yale's 2026-12-09
    flaps). Pass a list as at to collect the times."""
    repeats = total = 0
    for hand in ('left', 'right'):
        heads = sorted((float(n['time']), float(n['x']), float(n['y']), bool(n.get('rail')))
                       for n in notes if n['hand'] in (hand, 'both'))
        for (t0, x0, y0, rail), (t1, x1, y1, _) in zip(heads, heads[1:]):
            if t1 - t0 > 1.05 * beat:
                continue
            total += 1
            if rail and abs(x1 - x0) <= .15 and abs(y1 - y0) <= .15:
                repeats += 1
                if at is not None:
                    at.append(t1)
    return 100 * repeats / max(1, total)


def rail_only_windows(notes, beat, at=None):
    """Share of two-beat windows (hopping one beat) with no new target while a rail is ridden: a single
    yellow rail or two long simple rails held for a while, an easy break (GOOBA, 2026-12-09). Pass a list
    as at to collect each window's start."""
    heads = np.array(sorted(float(n['time']) for n in notes))
    spans = [(float(n['time']), float(n['rail'][-1][0])) for n in notes if n.get('rail')]
    end = max([heads[-1]] + [b for _, b in spans])
    count = total = 0
    lo = heads[0]
    while lo + 2 * beat <= end:
        total += 1
        quiet = not np.any((heads > lo + 1e-3) & (heads < lo + 2 * beat - 1e-3))
        if quiet and any(a <= lo + beat <= b for a, b in spans):
            count += 1
            if at is not None:
                at.append(float(lo))
        lo += beat
    return 100 * count / max(1, total)


def measure(chart, start=None, stop=None):
    notes = [n for n in chart['notes'] if (start is None or n['time'] >= start) and (stop is None or n['time'] < stop)]
    if len(notes) < 8:
        return None
    beat = 60 / chart['bpm']
    notes.sort(key=lambda n: n['time'])
    t0 = notes[0]['time']
    t1 = max([notes[-1]['time']] + [n['rail'][-1][0] for n in notes if n['rail']])
    span = max(t1 - t0, 1e-3)
    out = {'nps': len(notes) / span, 'span_s': span, 'objects': len(notes)}
    grid = np.arange(t0, t1, STEP)
    tracks = {}
    for hand in ('left', 'right'):
        pts = hand_points(notes, hand)
        if len(pts) >= 2:
            arr = np.array(pts)
            tracks[hand] = (np.interp(grid, arr[:, 0], arr[:, 1]), np.interp(grid, arr[:, 0], arr[:, 2]))
    if len(tracks) == 2 and len(grid) > 10:
        (lx, ly), (rx, ry) = tracks['left'], tracks['right']
        speed = np.concatenate([np.hypot(np.diff(lx), np.diff(ly)), np.hypot(np.diff(rx), np.diff(ry))]) / STEP
        out['travel_per_s'] = float(speed.mean())
        out['speed_p99'] = float(np.percentile(speed, 99))
        mid = (lx + rx) / 2
        out['centroid_sd_x'] = float(mid.std())
        side = np.where(mid > .18, 1, np.where(mid < -.18, -1, 0))
        side = side[side != 0]
        out['weight_swaps_per_min'] = float(np.sum(side[1:] != side[:-1]) / (span / 60)) if len(side) else 0.0
        dl, dr = np.diff(lx), np.diff(rx)
        moving = (np.abs(dl) > 1e-4) & (np.abs(dr) > 1e-4)
        out['parallel_pct'] = 100 * float(np.mean(np.sign(dl[moving]) == np.sign(dr[moving]))) if moving.any() else 0.0
        crossed = lx > rx + .02
        out['crossed_pct'] = 100 * float(crossed.mean())
        out['crossed_ygap'] = float(np.abs(ly - ry)[crossed].mean()) if crossed.any() else 1.0
        out['handgap_mean'] = float(np.hypot(lx - rx, ly - ry).mean())
    out['rail_pct'] = 100 * sum(bool(n['rail']) for n in notes) / len(notes)
    times = np.array(sorted({round(n['time'], 3) for n in notes}))
    gaps = np.diff(times) / beat
    out['gap_half_pct'] = 100 * float(np.mean((gaps > .4) & (gaps <= .55))) if len(gaps) else 0.0
    out['gap_beat_pct'] = 100 * float(np.mean((gaps > .9) & (gaps <= 1.1))) if len(gaps) else 0.0
    coords = np.array([[n['x'], n['y']] for n in notes]).ravel()
    out['snap_pct'] = 100 * float(np.mean(np.abs(coords / GRID - np.round(coords / GRID)) * GRID <= .012))
    out['rotations'] = rotations(notes, beat)
    steps = same_hand_steps(notes)
    out['reach_pct'] = 100 * float(np.mean(steps >= .6)) if len(steps) else 0.0
    heights = np.array([n['y'] for n in notes], dtype=float)
    out['height_span'] = float(np.percentile(heights, 98) - np.percentile(heights, 2))
    out['high_pct'] = 100 * float(np.mean(heights >= .45))
    out['low_pct'] = 100 * float(np.mean(heights <= -.35))
    out['big_moves_per_min'] = big_moves(notes, beat) / (span / 60)
    out['turn_runs'], out['windmills'] = turn_runs(notes, beat)
    out['swing_runs'] = swing_runs(notes, beat)
    out['figure_pct'], out['plain_pair_pct'], out['paired_pct'] = figure_windows(notes, beat)
    out['yellow_pct'] = 100 * sum(n['hand'] == 'both' for n in notes) / len(notes)
    out['same_spot_pct'] = same_spot(notes, beat)
    out['rail_only_pct'] = rail_only_windows(notes, beat)
    shapes = rail_shapes(notes, beat)
    for column, name in enumerate(('rail_reach', 'rail_bulge', 'rail_height')):
        out[name] = float(np.median(shapes[:, column])) if len(shapes) else 0.0
    walls =[w for w in chart['walls'] if (start is None or w['time'] >= start) and (stop is None or w['time'] < stop)]
    events = wall_events(walls)
    out['side_walls'] = len(events)
    out['sway_runs'] = sway_runs(events, beat)
    conflicts = 0
    for event in events:
        blocked = 1 if event['type'] == 0 else -1  # type 0 blocks the right side, type 1 the left
        for note in notes:
            if event['time'] - .08 <= note['time'] <= event['end'] + .08 and blocked * note['x'] > .05:
                conflicts += 1
    out['wall_conflicts'] = conflicts
    out['reach_violations'] = sum(1 for n in notes if abs(n['x']) > .9 or not -.6 <= n['y'] <= .76)
    out['crouches'] = len(chart['crouches'])
    return out


def verdict(name, value):
    low, high, _ = TARGETS[name]
    if value is None:
        return 'n/a'
    if (low is not None and value < low) or (high is not None and value > high):
        return 'FAIL'
    return 'ok'


def report(path, sections=False, profile='balanced', waivers=None):
    chart = load(path)
    whole = measure(chart)
    print(f'\n{Path(path).name} ({chart["difficulty"]}, {chart["bpm"]} BPM, {whole["objects"]} objects, '
          f'{whole["span_s"]:.0f}s mapped, {whole["crouches"]} crouch walls)')
    failed = []  # names of the gates that failed
    advisory_minimums = MOVEMENT_PROFILES[profile]
    floors = PROFILE_FLOORS.get(profile, {})
    if advisory_minimums:
        print(f'  movement profile: {profile}')
    for name, (low, high, why) in TARGETS.items():
        value = whole.get(name)
        state = verdict(name, value)
        if state == 'FAIL' and name in (waivers or {}):
            state, why = 'waived', f'{why} -- waived: {waivers[name]}'
        if state == 'FAIL' and (name in WALL_STYLE_METRICS or name in REVIEW_METRICS
                                or name in advisory_minimums and value < low
                                or name in floors and floors[name] <= value < low
                                or profile == 'phrase-led' and name == 'parallel_pct' and value > high):
            state = 'review'
        if name in floors:
            why += f' ({profile} floor {floors[name]})'
        if state == 'FAIL':
            failed.append(name)
        bounds = f"{'' if low is None else low}..{'' if high is None else high}"
        shown = f'{value:8.2f}' if isinstance(value, float) else f'{value!s:>8}'
        print(f'  {state:4s} {name:22s} {shown}   target {bounds:12s} {why}')
    if sections and chart['bookmarks']:
        marks = sorted(chart['bookmarks'], key=lambda b: b['time'])
        print('  per section: travel/s  swaps/min  parallel%  nps  walls  name')
        for mark, nxt in zip(marks, marks[1:] + [{'time': None}]):
            part = measure(chart, mark['time'], nxt['time'])
            if part and 'travel_per_s' in part:
                print(f"    {mark['time']:7.2f}s  {part['travel_per_s']:5.2f}  {part['weight_swaps_per_min']:6.1f}"
                      f"  {part['parallel_pct']:6.1f}  {part['nps']:4.1f}  {part['side_walls']:4d}  {mark['name']}")
    return failed


def references(folder):
    rows = []
    for path in sorted(Path(folder).glob('*.synth')):
        try:
            rows.append((path.name[:34], measure(load(path))))
        except Exception as error:  # a reference with an unusual format should not stop the table
            print(f'skip {path.name}: {error}', file=sys.stderr)
    keys = [k for k in TARGETS if k not in ('wall_conflicts', 'reach_violations')]
    print('chart'.ljust(35) + ' '.join(k[:9].rjust(9) for k in keys))
    for name, row in rows:
        print(name.ljust(35) + ' '.join(f'{row.get(k, float("nan")):9.2f}' for k in keys))


def markdown():
    """The metric gates as a Markdown table; docs/metrics.md is this output."""
    def on_failure(name):
        if name in REVIEW_METRICS or name in WALL_STYLE_METRICS:
            return 'review only'
        notes = ['fails publish']
        if name in WAIVABLE:
            notes.append('waivable')
        relaxed = [profile for profile, names in MOVEMENT_PROFILES.items() if name in names]
        relaxed += [f'{profile} floor {floors[name]}' for profile, floors in PROFILE_FLOORS.items() if name in floors]
        if name == 'parallel_pct':
            relaxed.append('phrase-led may exceed the maximum')
        if relaxed:
            notes.append('relaxed: ' + ', '.join(relaxed))
        return '; '.join(notes)

    lines = ['# Metric gates', '',
             '<!-- Generated by `python -m mastersynth metrics --markdown`; a test fails when it is out of date. -->', '',
             'Measured on the exported package by `build --publish` (and `build --output`). A value outside its range '
             'fails the build unless the table says otherwise. Units are game units, where the playfield spans about '
             '1.8 across; one editor grid step is 0.1367. A `phrase-led` timeline (`movementProfile`) turns the '
             'listed minimums into review notes. [gates.md](gates.md) explains the other publish checks and where '
             'each rule came from.', '',
             '| Metric | Minimum | Maximum | On failure | What it measures |', '|---|---:|---:|---|---|']
    for name, (low, high, why) in TARGETS.items():
        cells = ['' if value is None else f'{value:g}' for value in (low, high)]
        lines.append(f"| `{name}` | {cells[0]} | {cells[1]} | {on_failure(name)} | {why.replace('|', chr(92) + '|')} |")
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('charts', nargs='*', type=Path)
    parser.add_argument('--markdown', action='store_true', help='Print the gate table as Markdown.')
    parser.add_argument('--sections', action='store_true', help='Also print per-bookmark section numbers.')
    parser.add_argument('--profile', choices=MOVEMENT_PROFILES, default='balanced')
    parser.add_argument('--references', type=Path, help='Print the metric table for a folder of .synth files.')
    args = parser.parse_args()
    if args.markdown:
        print(markdown(), end='')
        return
    if args.references:
        references(args.references)
    failed = False
    for chart in args.charts:
        failed = bool(report(chart, args.sections, profile=args.profile)) or failed
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
