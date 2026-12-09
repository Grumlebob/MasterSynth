import sys, math
from pathlib import Path
import numpy as np
sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import dance_metrics as dm
SONGS = Path(r'C:/Users/jgrum/Documents/Programming/synth/Songs'); REFS = Path(r'C:/Users/jgrum/Downloads/Synth Riders Custom Songs')
def stats(path):
    c = dm.load(path); notes = sorted(c['notes'], key=lambda n: n['time'])
    t = np.array([n['time'] for n in notes])
    dens = max(np.searchsorted(t, x + 1.0) - i for i, x in enumerate(t))
    hand = {}
    for h in ('left', 'right'):
        th = np.array([n['time'] for n in notes if n['hand'] in (h, 'both')])
        hand[h] = max((np.searchsorted(th, x + 1.0) - i for i, x in enumerate(th)), default=0)
        k = int(np.argmax([np.searchsorted(th, x + 1.0) - i for i, x in enumerate(th)])) if len(th) else 0
        hand[h + '_at'] = th[k] if len(th) else 0
    xs = [abs(n['x']) for n in notes]; ys = [n['y'] for n in notes]
    rp = [p for n in notes for p in (n['rail'] or [])]
    return dict(dens=dens, hand=max(hand['left'], hand['right']), at=hand['left_at'] if hand['left'] >= hand['right'] else hand['right_at'],
                xmax=max(xs + [abs(p[1]) for p in rp]), ymax=max(ys + [p[2] for p in rp]), ymin=min(ys + [p[2] for p in rp]))
refs = []
for p in sorted(REFS.glob('*.synth')):
    try: refs.append(stats(p))
    except Exception: pass
for k in ('dens', 'hand', 'xmax', 'ymax', 'ymin'):
    v = sorted(r[k] for r in refs)
    print(f'ref {k:5s} min {v[0]:5.2f} median {np.median(v):5.2f} p90 {np.percentile(v, 90):5.2f} max {v[-1]:5.2f}')
for p in sorted(SONGS.glob('*.synth')):
    s = stats(p)
    print(f"{p.stem[:38]:38s} targets/1s {s['dens']:3d}  one hand/1s {s['hand']:3d} (at {int(s['at'] // 60)}:{s['at'] % 60:05.2f})  |x| {s['xmax']:.2f}  y {s['ymin']:+.2f}..{s['ymax']:+.2f}")
