"""Scan charts for moments that ask more than the reference charts do.

python hardscan.py            reference quantiles and our songs' worst moments per measure
Measures, every 10 ms on the hand paths (straight lines between path points):
  both     mean of the two hands' speeds over 0.30 s (both arms working hard at once)
  cross    left x minus right x while the arms are crossed (wider = harder to read and reach)
  closing  speed at which the two hands approach each other when closer than 0.45 units
Per target head:
  jump     distance from the hand's previous path point / time (a reach)
  turn     speed in + speed out when the direction reverses (> 120 degrees), over the shorter gap
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import dance_metrics as dm

SONGS = Path(r'C:/Users/jgrum/Documents/Programming/synth/Songs')
REFS = Path(r'C:/Users/jgrum/Downloads/Synth Riders Custom Songs')
STEP = .01


def hand_paths(notes):
    out = {}
    for hand in ('left', 'right'):
        own = sorted((n for n in notes if n['hand'] in (hand, 'both', 'either')), key=lambda n: n['time'])
        pts = []
        for n in own:
            pts.append((n['time'], n['x'], n['y'], True))
            pts.extend((t, x, y, False) for t, x, y in n.get('rail') or [] if t > n['time'] + 1e-4)
        clean = []
        for p in pts:
            if clean and p[0] - clean[-1][0] < 1e-3:
                if p[3]:
                    clean[-1] = p
                continue
            clean.append(p)
        out[hand] = clean
    return out


def sample(pts, times):
    t = np.array([p[0] for p in pts]); x = np.array([p[1] for p in pts]); y = np.array([p[2] for p in pts])
    return np.interp(times, t, x), np.interp(times, t, y)


def measure(chart):
    ps = hand_paths(chart['notes'])
    if not ps['left'] or not ps['right']:
        return None
    lo = max(ps['left'][0][0], ps['right'][0][0]); hi = min(ps['left'][-1][0], ps['right'][-1][0])
    times = np.arange(lo, hi, STEP)
    lx, ly = sample(ps['left'], times); rx, ry = sample(ps['right'], times)
    ls = np.hypot(np.gradient(lx, STEP), np.gradient(ly, STEP)); rs = np.hypot(np.gradient(rx, STEP), np.gradient(ry, STEP))
    k = int(.30 / STEP)
    kernel = np.ones(k) / k
    both = np.minimum(np.convolve(ls, kernel, 'same'), np.convolve(rs, kernel, 'same'))
    cross = np.where(lx - rx > 0, lx - rx, 0)
    gap = np.hypot(lx - rx, ly - ry)
    closing = np.where(gap < .45, -np.gradient(gap, STEP), 0)
    events = {'jump': [], 'turn': []}
    for hand, pts in ps.items():
        for i in range(1, len(pts) - 1):
            t, x, y, head = pts[i]
            if not head:
                continue
            t0, x0, y0, _ = pts[i - 1]; t1, x1, y1, _ = pts[i + 1]
            di, do = t - t0, t1 - t
            if di <= 0 or do <= 0:
                continue
            vin = ((x - x0) / di, (y - y0) / di); vout = ((x1 - x) / do, (y1 - y) / do)
            sin, sout = math.hypot(*vin), math.hypot(*vout)
            events['jump'].append((sin, t, hand))
            if sin > .3 and sout > .3:
                cos = (vin[0] * vout[0] + vin[1] * vout[1]) / (sin * sout)
                if cos < -.5:
                    events['turn'].append((min(sin, sout), t, hand))
    series = {'both': both, 'cross': cross, 'closing': closing}
    return times, series, events


def worst(times, values, n=4, apart=1.0):
    order = np.argsort(values)[::-1]
    picked = []
    for i in order:
        if len(picked) >= n:
            break
        if all(abs(times[i] - times[j]) > apart for j in picked):
            picked.append(i)
    return [(float(values[i]), float(times[i])) for i in picked]


def summary(path):
    chart = dm.load(path)
    found = measure(chart)
    if found is None:
        return None
    times, series, events = found
    out = {name: float(np.max(v)) for name, v in series.items()}
    for name, items in events.items():
        out[name] = max((v for v, *_ in items), default=0.0)
    return out, times, series, events


if __name__ == '__main__':
    names = ('both', 'cross', 'closing', 'jump', 'turn')
    refs = {}
    for path in sorted(REFS.glob('*.synth')):
        try:
            found = summary(path)
        except Exception:  # noqa: BLE001
            continue
        if found:
            refs[path.stem[:30]] = found[0]
    print('reference maxima per chart:')
    for name in names:
        values = sorted(r[name] for r in refs.values())
        print(f'  {name:8s} median {np.median(values):5.2f}  p75 {np.percentile(values, 75):5.2f}  p90 {np.percentile(values, 90):5.2f}  max {values[-1]:5.2f}')
    wanted = sys.argv[1:] or [p.name for p in sorted(SONGS.glob('*.synth'))]
    for name in wanted:
        path = SONGS / name if (SONGS / name).exists() else Path(name)
        out, times, series, events = summary(path)
        print(path.stem[:40], ' '.join(f'{n} {out[n]:.2f}' for n in names))
        if sys.argv[1:]:
            for key, values in series.items():
                print('   ', key, ', '.join(f'{v:.2f} at {int(t // 60)}:{t % 60:05.2f}' for v, t in worst(times, values)))
            for key, items in events.items():
                top = sorted(items, reverse=True)[:4]
                print('   ', key, ', '.join(f'{v:.2f} {h} at {int(t // 60)}:{t % 60:05.2f}' for v, t, h in top))
