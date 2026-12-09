import sys
from pathlib import Path
sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import dance_metrics as dm
G = .1367

def poses(notes):
    by = {}
    for n in notes:
        if n['hand'] in ('left', 'right'):
            e = by.setdefault(round(float(n['time']), 2), {'time': float(n['time'])})
            e[n['hand']] = (float(n['x']), float(n['y']))
    out = []
    for e in sorted(by.values(), key=lambda e: e['time']):
        if 'left' not in e or 'right' not in e:
            continue
        (lx, ly), (rx, ry) = e['left'], e['right']
        mx, my = (lx + rx) / 2, (ly + ry) / 2
        if abs(mx) <= .3 and max(ly, ry) <= -.2:
            k = 'v'
        elif abs(mx) >= .4 and (lx > .1 and rx > .1 or lx < -.1 and rx < -.1):
            k = '<' if mx < 0 else '>'
        else:
            k = '.'
        out.append((e['time'], k, my, e))
    return out

def swings(notes, beat):
    seq = poses(notes)
    found, i = [], 0
    while i < len(seq):
        j = i
        while j + 1 < len(seq) and seq[j + 1][1] != '.' and seq[j][1] != '.' and seq[j + 1][0] - seq[j][0] <= beat * 1.05:
            j += 1
        run = seq[i:j + 1]
        kinds = ''.join(k for _, k, _, _ in run)
        sides = [k for k in kinds if k in '<>']
        changes = sum(a != b for a, b in zip(sides, sides[1:]))
        alternating = all((a == 'v') != (b == 'v') for a, b in zip(kinds, kinds[1:]))
        if changes >= 2 and kinds.count('v') >= 2 and alternating:
            found.append(run)
        i = j + 1
    return found

if __name__ == '__main__':
    detail = '--detail' in sys.argv
    for folder in [a for a in sys.argv[1:] if not a.startswith('--')]:
        for path in sorted(Path(folder).glob('*.synth')):
            try:
                c = dm.load(path)
            except Exception:
                continue
            beat = 60 / c['bpm']
            runs = swings(c['notes'], beat)
            if not runs:
                continue
            print(f'{path.name[:40]:41s} swing runs {len(runs)}: ' + ', '.join(f"{r[0][0]:.1f}s {''.join(k for _, k, _, _ in r)} step {(r[1][0]-r[0][0])/beat:.2f}b" for r in runs[:6]))
            if detail:
                for t, k, my, e in runs[0][:6]:
                    print(f"     {t:7.2f} {k} L({e['left'][0]/G:+.1f},{e['left'][1]/G:+.1f}) R({e['right'][0]/G:+.1f},{e['right'][1]/G:+.1f})")
