import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import numpy as np
import dance_metrics as dm
from audit_charts import movement
for folder in sys.argv[1:]:
    for path in sorted(Path(folder).glob('*.synth')):
        try:
            c = dm.load(path)
        except Exception:
            continue
        for n in c['notes']:
            n['x'] = float(n['x']); n['y'] = float(n['y'])
            n['rail'] = [[float(a) for a in p] for p in n['rail']]
        c['notes'] = [n for n in c['notes'] if n['hand'] in ('left', 'right', 'both')]
        c['walls'] = [{'time': w['time'], 'side': ('right', 'left')[w['type']]} for w in c['walls'] if w['type'] in (0, 1) and abs(float(w['x'])) < .15]
        c['crouches'] = []
        w = movement(c)
        kinds = Counter(k.replace('left ', '').replace('right ', '') for k, _, _ in w)
        print(f'{path.name[:34]:35s} {len(c["notes"]):5d} ' + ', '.join(f'{k} {v}' for k, v in kinds.most_common()))
