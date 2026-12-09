"""Where a chart asks the most of a hand: sharp changes of speed or direction at a target.

python effort.py [package.synth ...]   (default: our Songs and the reference charts)
For each target head: a = |v_out - v_in| / mean(dt_in, dt_out) in units/s^2, where v_in arrives from the
hand's previous path point (rail end or head) and v_out leaves toward its next path point.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import dance_metrics as dm

SONGS = Path(r'C:/Users/jgrum/Documents/Programming/synth/Songs')
REFS = Path(r'C:/Users/jgrum/Downloads/Synth Riders Custom Songs')


def paths(notes):
    out = {}
    for hand in ('left', 'right'):
        own = sorted((n for n in notes if n['hand'] in (hand, 'both', 'either')), key=lambda n: n['time'])
        pts = []
        for n in own:
            pts.append((n['time'], n['x'], n['y'], True))
            pts.extend((t, x, y, False) for t, x, y in n.get('rail') or [] if t > n['time'] + 1e-4)
        # collapse duplicates in time
        clean = []
        for p in pts:
            if clean and p[0] - clean[-1][0] < 1e-3:
                if p[3]:
                    clean[-1] = p
                continue
            clean.append(p)
        out[hand] = clean
    return out


def spots(chart):
    found = []
    ps = paths(chart['notes'])
    for hand, pts in ps.items():
        for i in range(1, len(pts) - 1):
            t, x, y, head = pts[i]
            if not head:
                continue
            t0, x0, y0, _ = pts[i - 1]
            t1, x1, y1, _ = pts[i + 1]
            di, do = t - t0, t1 - t
            if di <= 0 or do <= 0:
                continue
            vin = np.array([(x - x0) / di, (y - y0) / di])
            vout = np.array([(x1 - x) / do, (y1 - y) / do])
            a = float(np.linalg.norm(vout - vin) / ((min(di, 1) + min(do, 1)) / 2))
            found.append((a, t, hand, float(np.linalg.norm(vin)), float(np.linalg.norm(vout)), di, do))
    return found


def report(path, top=6):
    chart = dm.load(path)
    found = spots(chart)
    values = np.array([f[0] for f in found]) if found else np.zeros(1)
    name = Path(path).stem[:44]
    print(f'{name:44s} n {len(found):5d}  p99 {np.percentile(values, 99):6.0f}  p99.9 {np.percentile(values, 99.9):6.0f}  max {values.max():6.0f}')
    return name, values, sorted(found, reverse=True)[:top]


if __name__ == '__main__':
    targets = [Path(a) for a in sys.argv[1:]] or sorted(SONGS.glob('*.synth')) + sorted(REFS.glob('*.synth'))
    rows = []
    for path in targets:
        try:
            rows.append(report(path))
        except Exception as error:  # noqa: BLE001
            print('skip', path.name, type(error).__name__, error)
    if len(sys.argv) > 1:
        for name, _, top in rows:
            print(name)
            for a, t, hand, vin, vout, di, do in top:
                print(f'   {t:8.3f}s {int(t // 60)}:{t % 60:05.2f} {hand:5s} a {a:6.0f}  in {vin:4.2f} u/s over {di:.3f}s  out {vout:4.2f} u/s over {do:.3f}s')
