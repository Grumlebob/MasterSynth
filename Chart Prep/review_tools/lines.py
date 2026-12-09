"""Find runs of same-hand target heads that lie on one straight line (Yale Yale's 'straight up same path')."""
import math, sys
sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import numpy as np
import dance_metrics as dm

def line_runs(notes, beat, tol=.08, minimum=4, gap=1.05):
    runs = []
    for hand in ('left', 'right'):
        heads = sorted(((n['time'], n['x'], n['y'], n.get('rail') or []) for n in notes if n['hand'] in (hand, 'both')), key=lambda h: h[0])
        i = 0
        while i < len(heads):
            j = i + 1
            while j < len(heads) and heads[j][0] - heads[j - 1][0] <= gap * beat:
                pts = np.array([(h[1], h[2]) for h in heads[i:j + 1]])
                a, b = pts[0], pts[-1]
                d = b - a
                length = float(np.hypot(*d))
                if length < .25:
                    break
                rel = pts - a
                dist = np.abs(d[0] * rel[:, 1] - d[1] * rel[:, 0]) / length
                proj = (pts - a) @ d / length
                if dist.max() > tol or np.any(np.diff(proj) < -.02):
                    break
                j += 1
            if j - i >= minimum:
                runs.append((heads[i][0], heads[j - 1][0], hand, j - i))
                i = j - 1
            else:
                i += 1
    return runs

if __name__ == '__main__':
    for path in sys.argv[1:]:
        chart = dm.load(path)
        beat = 60 / chart['bpm']
        notes = chart['notes']
        span = max(n['time'] for n in notes) - min(n['time'] for n in notes)
        runs = line_runs(notes, beat)
        covered = sum(b - a for a, b, *_ in runs)
        heads = sum(r[3] for r in runs)
        print(f'{path.split("/")[-1][:40]:40s} runs {len(runs):3d}  heads in runs {100 * heads / len(notes):5.1f}%  per min {60 * len(runs) / span:4.1f}')
        if len(sys.argv) == 2:
            for r in runs: print('   ', round(r[0], 2), round(r[1], 2), r[2], r[3])
