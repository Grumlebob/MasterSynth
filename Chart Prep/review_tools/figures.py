"""Calibrate figure measures on reference charts and ours.

paired%      single-hand targets that land with the other hand (within 30 ms)
railpair%    paired hits whose targets start a rail (or a two-hand rail)
railfig%     two-beat windows where both hands ride rails at least 60% of the time and each changes
             vertical direction twice (pump if together, flap if opposite) or loops
plainpair%   two-beat windows made only of rail-less paired hits (the "pair after pair" flow)
"""
import math
import sys

sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
sys.path.insert(0, r'C:\Users\jgrum\AppData\Local\Temp\claude\s\899236395428\scratchpad')
import numpy as np
import dance_metrics as dm
from railmoves import paths, sample, turns, STEP


def measure(chart):
    beat = 60 / chart['bpm']
    notes = [{**n, 'time': float(n['time']), 'x': float(n['x']), 'y': float(n['y'])} for n in chart['notes']]
    singles = [n for n in notes if n['hand'] in ('left', 'right')]
    both = [n for n in notes if n['hand'] == 'both']
    by = {}
    for n in singles:
        by.setdefault(round(n['time'] / .03), []).append(n)
    paired = [group for group in by.values() if {n['hand'] for n in group} == {'left', 'right'}]
    paired_targets = sum(len(g) for g in paired)
    hits = len(paired) + len(both)
    railpair = (sum(1 for g in paired if any(n['rail'] for n in g)) + sum(1 for n in both if n['rail'])) / max(1, hits)
    p = paths(chart)
    first, last = min(n['time'] for n in notes), max(n['time'] for n in notes)
    grid = np.arange(first, last, STEP)
    L, R = sample(p['left'], grid), sample(p['right'], grid)
    window, hop = int(round(2 * beat / STEP)), int(round(beat / STEP))
    times = sorted(n['time'] for n in notes)
    railfig = plain = total = 0
    paired_times = sorted(min(n['time'] for n in g) for g in paired)
    for start in range(0, len(grid) - window, hop):
        sl = slice(start, start + window)
        (lx, ly, lr), (rx, ry, rr) = (a[sl] for a in L), (a[sl] for a in R)
        total += 1
        lo, hi = grid[start], grid[start] + 2 * beat
        if lr.mean() >= .6 and rr.mean() >= .6:
            length = [np.hypot(np.diff(a), np.diff(b)).sum() for a, b in ((lx, ly), (rx, ry))]
            chord = [math.hypot(a[-1] - a[0], b[-1] - b[0]) for a, b in ((lx, ly), (rx, ry))]
            wiggle = min(turns(list(ly), .15), turns(list(ry), .15)) >= 2 or \
                min(turns(list(lx), .15), turns(list(rx), .15)) >= 2
            loop = min(length) >= .6 and all(c < .5 * l for c, l in zip(chord, length))
            if wiggle or loop:
                railfig += 1
                continue
        inside = [n for n in notes if lo <= n['time'] < hi]
        if len(inside) >= 4 and not lr.any() and not rr.any():
            hits_inside = {round(n['time'] / .03) for n in inside}
            pairs_inside = sum(1 for t in paired_times if lo <= t < hi)
            if pairs_inside >= len(hits_inside) - 0 and pairs_inside >= 3:
                plain += 1
    return {'paired%': paired_targets / max(1, len(singles)), 'railpair%': railpair,
            'railfig%': railfig / total, 'plainpair%': plain / total}


if __name__ == '__main__':
    rows = []
    for path in sys.argv[1:]:
        try:
            chart = dm.load(path)
        except ValueError:
            continue
        m = measure(chart)
        name = path.replace('\\', '/').split('/')[-1][:38]
        rows.append((name, m))
        print(f'{name:38s} ' + '  '.join(f'{k} {v:5.1%}' for k, v in m.items()))
