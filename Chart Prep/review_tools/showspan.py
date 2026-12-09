"""Print targets and coarse rails (grid units, beats from the window start) for a time window.

usage: showspan.py chart START_S STOP_S [START_S STOP_S ...]
"""
import sys

sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import dance_metrics as dm

G = .1367
chart = dm.load(sys.argv[1])
beat = 60 / chart['bpm']
args = [float(a) for a in sys.argv[2:]]
for lo, hi in zip(args[::2], args[1::2]):
    print(f'--- {lo:.2f}-{hi:.2f}s (beat {beat:.3f}s)')
    for n in sorted((n for n in chart['notes'] if lo <= float(n['time']) < hi), key=lambda n: float(n['time'])):
        t = float(n['time'])
        line = f'  {(t - lo) / beat:5.2f}b {n["hand"]:5s} ({float(n["x"]) / G:+5.1f},{float(n["y"]) / G:+5.1f})'
        if n['rail']:
            pts = n['rail']
            step = max(1, len(pts) // 8)
            sample = pts[step - 1::step]
            if sample[-1] is not pts[-1]:
                sample.append(pts[-1])
            line += ' rail ' + ' '.join(f'{(float(p[0]) - lo) / beat:.2f}:({float(p[1]) / G:+.1f},{float(p[2]) / G:+.1f})' for p in sample)
        print(line)
