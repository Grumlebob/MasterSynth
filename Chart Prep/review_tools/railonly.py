"""Share of two-beat windows (hop one beat) with no target head while a rail is being ridden: rail-only stretches."""
import sys
from pathlib import Path
sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import numpy as np
import dance_metrics as dm

def rail_only(notes, beat):
    heads = np.array(sorted(float(n['time']) for n in notes))
    spans = [(float(n['time']), float(n['rail'][-1][0])) for n in notes if n.get('rail')]
    t0, t1 = heads[0], max([heads[-1]] + [b for _, b in spans])
    count = total = 0
    w = t0
    while w + 2 * beat <= t1:
        total += 1
        inside = np.sum((heads > w + 1e-3) & (heads < w + 2 * beat - 1e-3))
        riding = any(a <= w + beat <= b for a, b in spans)
        if inside == 0 and riding:
            count += 1
        w += beat
    return 100 * count / max(1, total)

for path in sys.argv[1:]:
    try:
        c = dm.load(path)
    except ValueError:
        continue
    print(f'{Path(path).name[:40]:40s} {rail_only(c["notes"], 60 / c["bpm"]):5.1f}%')
