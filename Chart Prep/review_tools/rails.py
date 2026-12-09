"""Rail shape stats: straightness, bounces (direction reversals), bounce size and period."""
import math
import sys
from pathlib import Path

sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import numpy as np
import dance_metrics as dm


def reversals(values, minimum):
    """Count turning points whose swing on both sides is at least `minimum` (hysteresis)."""
    turns, swings = [], []
    direction, extreme_value, extreme_index = 0, values[0], 0
    for i, v in enumerate(values[1:], 1):
        if direction >= 0 and v > extreme_value:
            extreme_value, extreme_index = v, i
            if direction == 0 and v - values[0] >= minimum:
                direction = 1
        elif direction <= 0 and v < extreme_value:
            extreme_value, extreme_index = v, i
            if direction == 0 and values[0] - v >= minimum:
                direction = -1
        if direction == 1 and extreme_value - v >= minimum:
            turns.append(extreme_index); swings.append(extreme_value - v)
            direction, extreme_value, extreme_index = -1, v, i
        elif direction == -1 and v - extreme_value >= minimum:
            turns.append(extreme_index); swings.append(v - extreme_value)
            direction, extreme_value, extreme_index = 1, v, i
    return turns, swings


def rail_stats(chart):
    beat = 60 / chart['bpm']
    rows = []
    for n in chart['notes']:
        rail = n.get('rail') or []
        if len(rail) < 2:
            continue
        pts = np.array([[n['time'], n['x'], n['y']], *rail], dtype=float)
        dur = pts[-1, 0] - pts[0, 0]
        if dur < .2:
            continue
        t = np.arange(pts[0, 0], pts[-1, 0], .01)
        x = np.interp(t, pts[:, 0], pts[:, 1]); y = np.interp(t, pts[:, 0], pts[:, 2])
        length = np.hypot(np.diff(x), np.diff(y)).sum()
        chord = math.hypot(x[-1] - x[0], y[-1] - y[0])
        ty, sy = reversals(list(y), .06)
        tx, sx = reversals(list(x), .06)
        turns = len(ty) + len(tx)
        rows.append((dur / beat, length, chord, length / max(chord, .05), len(ty), len(tx),
                     turns / (dur / beat), np.mean(sy + sx) if turns else 0))
    return np.array(rows)


print(f'{"chart":35s} rails  beats  len/s  straight%  wiggly%  turns/beat  yturn/rail  amp')
for folder in sys.argv[1:]:
    for path in sorted(Path(folder).glob('*.synth')):
        try:
            c = dm.load(path)
            r = rail_stats(c)
        except Exception as e:
            continue
        if not len(r):
            continue
        beatlen = r[:, 0]
        straight = 100 * np.mean((r[:, 4] + r[:, 5]) == 0)
        wiggly = 100 * np.mean((r[:, 4] + r[:, 5]) >= 2)
        amp = r[:, 7][r[:, 7] > 0]
        print(f'{path.name[:34]:35s} {len(r):5d} {np.median(beatlen):5.2f} {np.median(r[:, 1] / (beatlen)):6.2f} '
              f'{straight:9.1f} {wiggly:8.1f} {np.mean(r[:, 6]):10.2f} {np.mean(r[:, 4]):10.2f} '
              f'{(np.median(amp) if len(amp) else 0):5.2f}')
    print()
