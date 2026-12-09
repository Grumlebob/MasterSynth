import sys, math
from pathlib import Path
sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import numpy as np
import dance_metrics as dm
from audit_charts import points
favorites = ('5785', '6325', '3728', '4863', '1657', '1009', '368')
allsteps, favsteps, railseg, favrail, retrig = [], [], [], [], []
for path in sorted(Path(sys.argv[1]).glob('*.synth')):
    try:
        c = dm.load(path)
    except Exception:
        continue
    fav = path.name.split('-')[0] in favorites
    for n in c['notes']:
        n['x'] = float(n['x']); n['y'] = float(n['y']); n['rail'] = [[float(a) for a in p] for p in n['rail']]
    hp = {'left': [], 'right': []}
    for n in c['notes']:
        p = points(n)
        for h in (('left', 'right') if n['hand'] == 'both' else (n['hand'],)):
            if h in hp: hp[h].append(p)
        # rail speed over >= 40 ms windows
        if len(p) > 1:
            arr = np.array(p)
            t = np.arange(arr[0,0], arr[-1,0], .04)
            if len(t) > 1:
                x = np.interp(t, arr[:,0], arr[:,1]); y = np.interp(t, arr[:,0], arr[:,2])
                sp = np.hypot(np.diff(x), np.diff(y)) / .04
                railseg.extend(sp); (favrail.extend(sp) if fav else None)
    for h, paths in hp.items():
        paths.sort(key=lambda p: p[0][0])
        for a, b in zip(paths, paths[1:]):
            gap = b[0][0] - a[-1][0]
            d = math.dist(a[-1][1:], b[0][1:])
            if gap < .095:
                retrig.append((gap, d, len(a) > 1))
                continue
            allsteps.append((gap, d)); (favsteps.append((gap, d)) if fav else None)
for label, steps in (('all', allsteps), ('favorites', favsteps)):
    s = np.array(steps)
    for cap in (2.9, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0):
        flagged = np.mean(s[:, 1] > np.maximum(.33, s[:, 0] * cap)) * 100
        print(f'{label:9s} fast-reach cap {cap}: {flagged:5.2f}% of steps flagged')
    sp = s[:, 1] / s[:, 0]
    big = s[:, 1] > .33
    print(label, 'speed percentiles (steps > .33 units) 90/95/99/99.5:', np.round(np.percentile(sp[big], [90, 95, 99, 99.5]), 2))
for label, r in (('all', railseg), ('favorites', favrail)):
    r = np.array(r)
    print(label, 'rail speed (40ms) p90/95/99/99.5/99.9:', np.round(np.percentile(r, [90, 95, 99, 99.5, 99.9]), 2))
r = np.array(retrig)
print('retriggers', len(r), 'from rail tail %.0f%%' % (100 * r[:, 2].mean()), 'distance p50/p90:', np.round(np.percentile(r[:, 1], [50, 90]), 3),
      'share distance<.1: %.0f%%' % (100*np.mean(r[:,1] < .1)))
