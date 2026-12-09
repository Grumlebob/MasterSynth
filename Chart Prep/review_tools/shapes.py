"""Classify two-hand poses and find windmill / rotation runs in a chart."""
import sys
from pathlib import Path

sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import dance_metrics as dm

G = .1367


def pose(left, right):
    dx, dy = right[0] - left[0], right[1] - left[1]
    mid = (left[0] + right[0]) / 2
    if abs(dy) >= .27 and abs(dx) <= .2:
        return 'stackL' if dy < 0 else 'stackR'  # stackL: left hand on top
    if abs(dy) < .2 and dx >= .2:
        return 'sideL' if mid < -.18 else 'sideR' if mid > .18 else 'open'
    if dx < -.05:
        return 'crossed'
    return 'other'


def pairs(chart):
    by = {}
    for n in chart['notes']:
        if n['hand'] in ('left', 'right'):
            by.setdefault(round(float(n['time']), 2), {})[n['hand']] = (float(n['x']), float(n['y']))
    return [(t, pose(p['left'], p['right']), p['left'], p['right']) for t, p in sorted(by.items()) if len(p) == 2]


chart = dm.load(sys.argv[1])
beat = 60 / chart['bpm']
seq = pairs(chart)
start, stop = (float(a) for a in sys.argv[2:4]) if len(sys.argv) > 3 else (0, 1e9)
for t, kind, l, r in seq:
    if start <= t <= stop:
        print(f'{t:8.3f} {(t - seq[0][0]) / beat:7.2f}b {kind:8s} L({l[0]/G:+.1f},{l[1]/G:+.1f}) R({r[0]/G:+.1f},{r[1]/G:+.1f})')
