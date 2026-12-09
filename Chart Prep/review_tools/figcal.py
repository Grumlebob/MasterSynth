import sys, glob, os
sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import numpy as np
import dance_metrics as dm
rows = []
for path in sys.argv[1:]:
    try:
        c = dm.load(path)
    except ValueError:
        continue
    notes = [{'time': float(n['time']), 'hand': n['hand'], 'x': float(n['x']), 'y': float(n['y']),
              'rail': [[float(v) for v in p] for p in n['rail']]} for n in c['notes'] if n['hand'] != 'either']
    notes.sort(key=lambda n: n['time'])
    f, p, q = dm.figure_windows(notes, 60 / c['bpm'])
    name = os.path.basename(path)[:40]
    rows.append((name, f, p, q))
    print(f'{name:40s} figure {f:5.1f}%  plain pair {p:5.1f}%  paired {q:5.1f}%')
