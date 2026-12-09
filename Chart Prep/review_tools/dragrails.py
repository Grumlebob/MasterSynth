import sys, math
sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
sys.path.insert(0, r'C:\Users\jgrum\AppData\Local\Temp\claude\s\899236395428\scratchpad')
import numpy as np
import dance_metrics as dm
from rails import reversals
c = dm.load(sys.argv[1])
beat = 60 / c['bpm']
print('bpm', c['bpm'], 'beat', round(beat, 3))
G = .1367
rails = [n for n in c['notes'] if n.get('rail') and n['rail'][-1][0] - n['time'] > .2]
amps, phases, spans = [], [], []
for n in rails:
    pts = np.array([[n['time'], n['x'], n['y']], *n['rail']], dtype=float)
    t = np.arange(pts[0, 0], pts[-1, 0], .01)
    y = np.interp(t, pts[:, 0], pts[:, 2]); x = np.interp(t, pts[:, 0], pts[:, 1])
    ty, sy = reversals(list(y), .03)
    amps += sy
    for i in ty:
        ph = ((t[i] - n['time']) / beat) % 1
        phases.append(ph)
    spans.append((y.max() - y.min(), x.max() - x.min()))
print('rails', len(rails))
print('y swing amplitude percentiles 25/50/75/90:', np.round(np.percentile(amps, [25, 50, 75, 90]), 3))
h, _ = np.histogram(phases, bins=8, range=(0, 1))
print('turn phase within a beat (from rail head), 8 bins:', h)
sp = np.array(spans)
print('rail y-span median', np.median(sp[:, 0]).round(3), 'x-span median', np.median(sp[:, 1]).round(3))
# print 6 example rails, coarse
for n in rails[20:200:30]:
    pts = [(round((p[0] - n['time']) / beat, 2), round(p[1] / G, 1), round(p[2] / G, 1)) for p in [[n['time'], n['x'], n['y']], *n['rail']]]
    step = max(1, len(pts) // 14)
    print(n['hand'], round(n['time'], 2), pts[::step])
