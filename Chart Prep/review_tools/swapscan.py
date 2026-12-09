"""Moments where the hands are sent to each other's places: the assigned paths are much longer than swapped ones."""
import sys, math
from pathlib import Path
import numpy as np
sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import dance_metrics as dm
SONGS = Path(r'C:/Users/jgrum/Documents/Programming/synth/Songs'); REFS = Path(r'C:/Users/jgrum/Downloads/Synth Riders Custom Songs')
def last_point(n):
    return (n['rail'][-1][1], n['rail'][-1][2]) if n['rail'] else (n['x'], n['y'])
def scan(path):
    c = dm.load(path)
    notes = sorted((n for n in c['notes'] if n['hand'] in ('left', 'right', 'both')), key=lambda n: n['time'])
    prev = {'left': None, 'right': None}
    out = []
    singles = [n for n in notes if n['hand'] != 'both']
    for i, n in enumerate(notes):
        if n['hand'] == 'both':
            prev['left'] = prev['right'] = n; continue
        h, o = n['hand'], ('right' if n['hand'] == 'left' else 'left')
        # the other hand's next target within 0.35 s
        nxt = next((m for m in notes[i + 1:] if m['time'] - n['time'] < .35 and m['hand'] == o), None)
        if prev[h] is not None and prev[o] is not None and nxt is not None:
            a, b = last_point(prev[h]), last_point(prev[o])
            assigned = math.dist(a, (n['x'], n['y'])) + math.dist(b, (nxt['x'], nxt['y']))
            swapped = math.dist(b, (n['x'], n['y'])) + math.dist(a, (nxt['x'], nxt['y']))
            span = max(nxt['time'] - min(prev[h]['time'], prev[o]['time']), .05)
            if assigned > .6 and swapped < .45 * assigned:
                out.append((assigned / span, n['time'], assigned, swapped))
        prev[h] = n
    return out
refs = []
for p in sorted(REFS.glob('*.synth')):
    try:
        s = scan(p); refs.append((p.stem[:30], len(s), max((x[0] for x in s), default=0)))
    except Exception: pass
counts = [r[1] for r in refs]
print('refs: swap moments per chart median', np.median(counts), 'p90', np.percentile(counts, 90), 'max', max(counts), [r for r in refs if r[1] >= np.percentile(counts, 90)][:4])
for p in sorted(SONGS.glob('*.synth')):
    s = sorted(scan(p), reverse=True)
    print(f'{p.stem[:38]:38s} {len(s):3d}', ', '.join(f'{int(t // 60)}:{t % 60:05.2f} ({a:.2f} vs {w:.2f})' for _, t, a, w in s[:5]))
