import sys
from pathlib import Path
sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import numpy as np
import dance_metrics as dm
print(f'{"chart":35s}  x p2  x p98   y p2  y p50  y p98  ymax  ymin  |x|max')
for folder in sys.argv[1:]:
    for path in sorted(Path(folder).glob('*.synth')):
        try:
            c = dm.load(path)
        except Exception:
            continue
        try:
            pass
        except Exception:
            continue
        xs = np.array([float(n["x"]) for n in c["notes"]]); ys = np.array([float(n["y"]) for n in c["notes"]])
        print(f'{path.name[:34]:35s} {np.percentile(xs,2):5.2f} {np.percentile(xs,98):5.2f}  {np.percentile(ys,2):5.2f} {np.percentile(ys,50):5.2f} {np.percentile(ys,98):5.2f} {ys.max():5.2f} {ys.min():5.2f} {np.abs(xs).max():5.2f}')
    print()
