import sys, math
from pathlib import Path
sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import numpy as np
import dance_metrics as dm

def shape(n, beat):
    pts = np.array([[n['time'], n['x'], n['y']], *n['rail']], dtype=float)
    dur = pts[-1, 0] - pts[0, 0]
    t = np.linspace(pts[0, 0], pts[-1, 0], max(3, int(round(dur / (beat / 8))) + 1))
    x = np.interp(t, pts[:, 0], pts[:, 1]); y = np.interp(t, pts[:, 0], pts[:, 2])
    seg = np.column_stack([np.diff(x), np.diff(y)])
    lens = np.hypot(seg[:, 0], seg[:, 1])
    length = lens.sum()
    a, b = np.array([x[0], y[0]]), np.array([x[-1], y[-1]])
    chord = np.linalg.norm(b - a)
    if chord > 1e-6:
        u = (b - a) / chord
        bulge = np.max(np.abs((x - a[0]) * u[1] - (y - a[1]) * u[0]))
    else:
        bulge = np.max(np.hypot(x - a[0], y - a[1]))
    keep = seg[lens > .02]
    ang = np.arctan2(keep[:, 1], keep[:, 0]) if len(keep) > 1 else np.array([0.0])
    turn = np.abs((np.diff(ang) + np.pi) % (2 * np.pi) - np.pi).sum() if len(ang) > 1 else 0
    return dur / beat, length / (dur / beat), bulge, math.degrees(turn), y.max() - y.min()

print(f'{"chart":35s} n  beats  len/beat  bulge  curved%  turn°  yspan')
for folder in sys.argv[1:]:
    for path in sorted(Path(folder).glob('*.synth')):
        try:
            c = dm.load(path)
        except Exception:
            continue
        beat = 60 / c['bpm']
        rows = np.array([shape(n, beat) for n in c['notes'] if n.get('rail') and n['rail'][-1][0] - n['time'] > .2])
        if not len(rows):
            continue
        print(f'{path.name[:34]:35s} {len(rows):3d} {np.median(rows[:,0]):5.2f} {np.median(rows[:,1]):8.2f} {np.median(rows[:,2]):6.3f} {100*np.mean(rows[:,2]>=.12):7.1f} {np.median(rows[:,3]):6.0f} {np.median(rows[:,4]):5.2f}')
    print()
