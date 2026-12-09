"""Share of same-hand target heads that land on (nearly) the spot of that hand's previous head within a beat."""
import sys
from pathlib import Path
sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import dance_metrics as dm

def same_spot(notes, beat, radius=.15, gap=1.05):
    repeats, total, times = 0, 0, []
    for hand in ('left', 'right'):
        heads = sorted((float(n['time']), float(n['x']), float(n['y']), bool(n.get('rail'))) for n in notes if n['hand'] in (hand, 'both'))
        for (t0, x0, y0, r0), (t1, x1, y1, r1) in zip(heads, heads[1:]):
            if t1 - t0 > gap * beat:
                continue
            total += 1
            if abs(x1 - x0) <= radius and abs(y1 - y0) <= radius and r0:
                repeats += 1
                times.append(t1)
    return 100 * repeats / max(1, total), times

if __name__ == '__main__':
    paths = sys.argv[1:]
    for path in paths:
        try:
            c = dm.load(path)
        except ValueError:
            continue
        pct, times = same_spot(c['notes'], 60 / c['bpm'])
        print(f'{Path(path).name[:40]:40s} {pct:5.1f}%  ({len(times)})')
        if len(paths) == 1:
            print('   ', [round(t, 1) for t in times])
