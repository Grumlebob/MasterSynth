"""Find pump (both fists move up/down together), drum (hands alternate up/down) and small-flow passages.

usage: railmoves.py chart.synth|source.json [--list]
"""
import math
import sys

sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import numpy as np
import dance_metrics as dm

STEP = .01


def paths(chart):
    """Per hand: dense time grid, x, y and a flag that the hand is on a rail."""
    out = {}
    for hand in ('left', 'right'):
        pts, on = [], []
        for n in sorted((n for n in chart['notes'] if n['hand'] in (hand, 'both', 'either')), key=lambda n: n['time']):
            pts.append((float(n['time']), float(n['x']), float(n['y']))); on.append(bool(n['rail']))
            for p in n['rail']:
                pts.append(tuple(float(v) for v in p)); on.append(True)
        pts = sorted(zip(pts, on))
        t = np.array([p[0][0] for p in pts]); x = np.array([p[0][1] for p in pts]); y = np.array([p[0][2] for p in pts])
        out[hand] = (t, x, y, np.array([p[1] for p in pts]))
    return out


def sample(path, grid):
    t, x, y, on = path
    xs, ys = np.interp(grid, t, x), np.interp(grid, t, y)
    index = np.clip(np.searchsorted(t, grid, side='right') - 1, 0, len(t) - 1)
    rail = on[index] & (grid <= t[-1])
    return xs, ys, rail


def turns(values, minimum):
    count, direction, extreme = 0, 0, values[0]
    for v in values[1:]:
        if direction >= 0 and v > extreme:
            extreme = v
            if direction == 0 and v - values[0] >= minimum: direction = 1
        elif direction <= 0 and v < extreme:
            extreme = v
            if direction == 0 and values[0] - v >= minimum: direction = -1
        if direction == 1 and extreme - v >= minimum:
            count += 1; direction, extreme = -1, v
        elif direction == -1 and v - extreme >= minimum:
            count += 1; direction, extreme = 1, v
    return count


def analyse(chart, show=False):
    beat = 60 / chart['bpm']
    p = paths(chart)
    first = min(float(n['time']) for n in chart['notes']); last = max(float(n['time']) for n in chart['notes'])
    grid = np.arange(first, last, STEP)
    L, R = sample(p['left'], grid), sample(p['right'], grid)
    window = int(round(2 * beat / STEP)); hop = int(round(beat / STEP))
    kinds = []
    for start in range(0, len(grid) - window, hop):
        sl = slice(start, start + window)
        (lx, ly, lr), (rx, ry, rr) = (a[sl] for a in L), (a[sl] for a in R)
        travel = [np.hypot(np.diff(a), np.diff(b)).sum() / 2 for a, b in ((lx, ly), (rx, ry))]  # per beat
        rail = (lr.mean() + rr.mean()) / 2
        lt, rt = turns(list(ly), .15), turns(list(ry), .15)
        dl, dr = np.diff(ly), np.diff(ry)
        corr = float(np.corrcoef(dl, dr)[0, 1]) if dl.std() > 1e-6 and dr.std() > 1e-6 else 0
        gap = float(np.mean(np.hypot(lx - rx, ly - ry)))
        kind = '.'
        if rail >= .6 and lt >= 2 and rt >= 2 and corr > .5:
            kind = 'pump'
        elif lt >= 2 and rt >= 2 and corr < -.4 and min(travel) >= .5:
            kind = 'drum'
        elif rail >= .6 and min(travel) >= .5 and (lt + rt) >= 2:
            kind = 'railwork'
        elif rail < .3 and max(travel) < .45:
            kind = 'small'
        kinds.append((grid[start], kind, round(min(travel), 2), round(rail, 2), lt, rt, round(corr, 2), round(gap, 2)))
    total = len(kinds)
    share = {k: sum(1 for w in kinds if w[1] == k) / total for k in ('pump', 'drum', 'railwork', 'small')}
    if show:
        prev = None
        for w in kinds:
            if w[1] != '.' and w[1] != 'small' and w[1] != prev:
                print('   ', f'{int(w[0] // 60)}:{w[0] % 60:04.1f}', *w[1:])
            prev = w[1]
    return share, kinds


if __name__ == '__main__':
    show = '--list' in sys.argv
    for path in [a for a in sys.argv[1:] if not a.startswith('--')]:
        try:
            chart = dm.load(path)
        except ValueError:
            continue
        share, _ = analyse(chart, show)
        print(f'{path.split(chr(92))[-1].split("/")[-1][:40]:40s} ' + '  '.join(f'{k} {v:5.1%}' for k, v in share.items()))
