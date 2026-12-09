import sys
from pathlib import Path
sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import dance_metrics as dm

def poses(notes):
    by = {}
    for n in notes:
        if n['hand'] in ('left', 'right'):
            by.setdefault(round(float(n['time']), 2), {})[n['hand']] = (float(n['x']), float(n['y']))
    out = []
    for t, p in sorted(by.items()):
        if len(p) < 2: continue
        (lx, ly), (rx, ry) = p['left'], p['right']
        mid = (lx + rx) / 2
        if abs(rx - lx) <= .3 and abs(ry - ly) >= .55 and abs(mid) <= .35:
            out.append((t, 'L' if ly > ry else 'R'))      # stacked, top hand
        elif rx - lx >= .2 and abs(ry - ly) < .25 and abs(mid) >= .45:
            out.append((t, '<' if mid < 0 else '>'))       # side pair
        else:
            out.append((t, '.'))
    return out

def runs(notes, beat):
    seq = poses(notes)
    rotations = windmills = 0
    i = 0
    while i < len(seq):
        j = i
        while j + 1 < len(seq) and seq[j + 1][0] - seq[j][0] <= beat * 1.01 and seq[j + 1][1] != '.':
            j += 1
        kinds = [k for _, k in seq[i:j + 1] if k != '.']
        stacks = [k for k in kinds if k in 'LR']
        swaps = sum(a != b for a, b in zip(stacks, stacks[1:]))
        sides = [k for k in kinds if k in '<>']
        if swaps >= 2:
            rotations += 1
            if sum(a != b for a, b in zip(sides, sides[1:])) >= 1 and len(sides) >= 2:
                windmills += 1
        i = j + 1
    return rotations, windmills

for folder in sys.argv[1:]:
    for path in sorted(Path(folder).glob('*.synth')):
        try:
            c = dm.load(path)
        except Exception:
            continue
        span = (max(float(n['time']) for n in c['notes']) - min(float(n['time']) for n in c['notes'])) / 60
        r, w = runs(c['notes'], 60 / c['bpm'])
        print(f'{path.name[:34]:35s} rotations {r:3d} ({r/span:4.1f}/min)  windmills {w:3d}')
    print()
