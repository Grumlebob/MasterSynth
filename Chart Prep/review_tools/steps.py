"""Per-hand step distance stats: references vs local Songs."""
import math
import sys
from pathlib import Path

sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import numpy as np
import dance_metrics as dm


def steps(chart):
    out = []
    for hand in ('left', 'right'):
        objs = sorted((n for n in chart['notes'] if n['hand'] in (hand, 'both')), key=lambda n: n['time'])
        for a, b in zip(objs, objs[1:]):
            end = a['rail'][-1] if a.get('rail') else [a['time'], a['x'], a['y']]
            gap = b['time'] - end[0]
            if gap <= 0.05:
                continue
            d = math.dist(end[1:], (b['x'], b['y']))
            out.append((gap, d, d / gap))
    return np.array(out)


def big_moves(chart, beat):
    """Count one-beat windows where a hand covers >= 0.9 units of path (a clear big gesture)."""
    count = 0
    for hand in ('left', 'right'):
        pts = dm.hand_points(chart['notes'], hand)
        if len(pts) < 2:
            continue
        arr = np.array(pts)
        t = np.arange(arr[0, 0], arr[-1, 0], .01)
        x = np.interp(t, arr[:, 0], arr[:, 1]); y = np.interp(t, arr[:, 0], arr[:, 2])
        w = int(beat / .01)
        # displacement over one beat (net, not path)
        disp = np.hypot(x[w:] - x[:-w], y[w:] - y[:-w])
        i = 0
        while i < len(disp):
            if disp[i] >= .9:
                count += 1
                i += w
            else:
                i += 1
    return count


def row(name, chart):
    s = steps(chart)
    beat = 60 / chart['bpm']
    notes = chart['notes']
    span = max(n['time'] for n in notes) - min(n['time'] for n in notes)
    d = s[:, 1]
    ys = np.array([n['y'] for n in notes]); xs = np.array([n['x'] for n in notes])
    return (f'{name[:34]:35s} {np.median(d):5.2f} {np.percentile(d, 90):5.2f} {100*np.mean(d >= .6):5.1f} '
            f'{100*np.mean(d >= .9):5.1f} {np.percentile(s[:, 2], 95):5.2f} {big_moves(chart, beat)/(span/60):6.1f} '
            f'{100*np.mean(np.abs(xs) >= .55):5.1f} {100*np.mean(ys >= .45):5.1f} {100*np.mean(ys <= -.35):5.1f}')


print(f'{"chart":35s} {"med":>5s} {"p90":>5s} {">=.6":>5s} {">=.9":>5s} {"v95":>5s} {"big/m":>6s} {"wide%":>5s} {"high%":>5s} {"low%":>5s}')
for folder in sys.argv[1:]:
    for path in sorted(Path(folder).glob('*.synth')):
        try:
            print(row(path.name, dm.load(path)))
        except Exception as e:
            print('skip', path.name, e)
    print()
