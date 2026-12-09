"""Rework Beggin' from the backed-up timeline: taller moves, bent rails, a clear target on every peak."""
from collections import Counter
import json
import sys
from pathlib import Path

PREP = Path(r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
sys.path.insert(0, str(PREP))
from dance_moves import MOVES  # noqa: E402
import music_peaks  # noqa: E402
import build_dance as bd  # noqa: E402

VIDEO = 'zrFI2gJSuwA'
SCRATCH = Path(r'C:\Users\jgrum\AppData\Local\Temp\claude\s\899236395428\scratchpad')
timeline = json.loads((SCRATCH / 'zrFI2gJSuwA.timeline.orig.json').read_text(encoding='utf-8'))
timeline['stretch'] = 1.33
timeline['bounce'] = 2.5
track = bd.manifest_track(VIDEO)
bpm, anchor = timeline['bpm'], timeline['anchor']
beat = 60 / bpm
start = bd.beat_index


def length(entry):
    return MOVES[entry['move']]['beats'] * entry.get('repeat', 1)


def at(position, move, mirror=False):
    bar, offset = divmod(position, 4)
    out = {'bar': int(bar), 'beat': round(offset + 1, 6), 'move': move}
    if mirror:
        out['mirror'] = True
    return out


moves = sorted(timeline['moves'], key=start)
timeline['moves'] = moves
source = json.loads((SCRATCH / 'Beggin.orig.json').read_text(encoding='utf-8'))
first, last = music_peaks.chart_span(source['notes'])
peaks = music_peaks.required(music_peaks.candidates(VIDEO, track), first, last)
peak_beats = [round((p['time'] - anchor) / beat * 4) / 4 for p in peaks]


def options(offset, turn):
    """Candidate peak blocks for a hit `offset` beats into a 4-beat slot, preferred first."""
    bursts = [[(0, 'sky_burst', False), (2, 'loop_lead', m)] for m in (False, True)]
    slams = [[(0, 'floor_slam', False), (2, 'shoulder_roll', False)],
             [(0, 'floor_slam', False), (2, 'compact_roll', False)]]
    punches = [[(0, 'punch_rise', m)] for m in (False, True)]
    if offset == 0:
        order = [punches, bursts, slams]
        order = order[turn % 3:] + order[:turn % 3]
        return [block for group in order for block in group]
    if offset == 1:
        burst = [[(0, 'gather', False), (1, 'sky_burst', False), (3, 'side_land', m)] for m in (True, False)]
        slam = [[(0, 'lift_gather', False), (1, 'floor_slam', False), (3, 'side_land', m)] for m in (True, False)]
        landed = [[(0, 'side_land', m), (1, peak, False), (3, 'side_land', n)]
                  for peak in ('sky_burst', 'floor_slam') for m in (False, True) for n in (True, False)]
        return (burst + slam if turn % 2 == 0 else slam + burst) + landed
    if offset == 2:
        burst = [[(0, 'side_land', m), (1, 'gather', False), (2, 'sky_burst', False)] for m in (False, True)]
        slam = [[(0, 'side_land', m), (1, 'lift_gather', False), (2, 'floor_slam', False)] for m in (False, True)]
        return burst + slam if turn % 2 == 0 else slam + burst
    if offset == 1.5:
        return [[(0, 'lift_gather', False), (1.5, 'floor_slam', False)],
                [(0, 'gather', False), (1.5, 'sky_burst', False)]]
    return []


peak_slots = set()
for turn, position in enumerate(peak_beats):
    index = next(i for i, e in enumerate(moves) if start(e) <= position < start(e) + length(e))
    entry = moves[index]
    if length(entry) != 4:
        print('skip: peak inside a', length(entry), 'beat move', entry)
        continue
    begin = start(entry)
    for block in options(position - begin, turn):
        entries = [at(begin + offset, name, mirror) for offset, name, mirror in block]
        window = moves[max(0, index - 2):index] + entries + moves[index + 1:index + 2]
        if not bd.window_problems(timeline, track, window):
            moves[index:index + 1] = entries
            peak_slots.update(start(e) for e in entries)
            break
    else:
        print(f'no peak block fits beat {position} ({entry})')

big = ['spring_step', 'scoop_carry', 'heel_turn', 'bounce_walk', 'side_stride', 'lateral_sweep',
       'cross_step', 'shoulder_step', 'sweep_exchange', 'rail_cross_step', 'pendulum_rails', 'echo_step',
       'offbeat_stride', 'double_cross', 'skate_turn']
used = Counter()
pockets = 0
index = 0
while index < len(moves):
    entry = moves[index]
    begin = start(entry)
    quiet = 84 * 4 <= begin < 87 * 4
    if entry['move'] == 'bass_pocket' and not quiet and begin not in peak_slots:
        pockets += 1
        if pockets % 3:
            fits = bd.fitting_moves(timeline, track, index, names=big)
            if fits:
                size, name, mirror = min(fits, key=lambda fit: (used[fit[1]], -fit[0]))
                used[name] += 1
                moves[index] = at(begin, name, mirror)
            else:
                print('no bigger move fits at', entry)
    index += 1

# Rotations the user asked for: the Dragostea double windmill and the Stronger chop, one per hook.
turns = [((8, 9, 10), 'double_windmill'), ((32, 33, 34), 'chop_rotation'), ((68, 69, 70), 'double_windmill'),
         ((90, 91, 92), 'chop_rotation'), ((97, 98, 99), 'double_windmill')]
for bars, name in turns:
    for bar in bars:
        index = next((i for i, e in enumerate(moves) if e['bar'] == bar and length(e) == 4
                      and start(e) not in peak_slots), None)
        if index is None:
            continue
        entry = moves[index]
        placed = False
        for mirror in (bool(entry.get('mirror')), not entry.get('mirror')):
            candidate = {'bar': entry['bar'], 'beat': entry.get('beat', 1), 'move': name, 'repeat': 2}
            if mirror:
                candidate['mirror'] = True
            window = moves[max(0, index - 2):index] + [candidate] + moves[index + 1:index + 2]
            if not bd.window_problems(timeline, track, window):
                moves[index] = candidate
                placed = True
                print('placed', name, 'at bar', bar, 'mirror' if mirror else '')
                break
        if placed:
            break
    else:
        print('could not place', name, 'in bars', bars)

timeline['moves'] = moves
order = ['videoId', 'bpm', 'anchor', 'feel', 'movementProfile', 'useMoveWalls', 'useCrouchWalls', 'finishSeconds',
         'stretch', 'bounce']
result = {key: timeline[key] for key in order if key in timeline}
result.update({key: value for key, value in timeline.items() if key not in result})
(PREP / 'dance' / f'{VIDEO}.timeline.json').write_text(json.dumps(result, ensure_ascii=False, indent=1) + '\n',
                                                       encoding='utf-8')
print(len(moves), 'entries;', len(peak_slots), 'peak-block entries;', dict(used))
