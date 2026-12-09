import contextlib, io, json, sys
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.signal import find_peaks
sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import song_analysis as sa, build_dance as bd
PREP = Path(r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
for vid in sys.argv[1:]:
    tl = json.loads((PREP / 'dance' / f'{vid}.timeline.json').read_text(encoding='utf-8-sig'))
    with contextlib.redirect_stdout(io.StringIO()):
        src = bd.render_source(vid, tl, bd.manifest_track(vid))[0]
    notes = src['notes']
    on = sa.Onsets(PREP / 'audio' / f'{vid}.ogg')
    curve = np.maximum(on.band['kick'], on.band['snare'])
    step = on.times[1] - on.times[0]
    pk, _ = find_peaks(curve, height=1.5, distance=int(.15 / step))
    heads = np.array(sorted(n['time'] for n in notes))
    hits = on.times[pk]; hits = hits[(hits >= heads[0]) & (hits <= heads[-1])]
    beat = 60 / tl['bpm']
    def on_rail(t):
        return {n['hand'] for n in notes if n.get('rail') and n['time'] < t < n['rail'][-1][0]}
    frac, state, nearest = Counter(), Counter(), []
    for t in hits:
        d = np.min(np.abs(heads - t))
        if d <= .05:
            continue
        pos = (t - tl['anchor']) / beat
        f = round((pos % 1) * 4) / 4 % 1
        frac[f] += 1
        r = on_rail(t)
        state['both rails' if len(r) >= 2 or 'both' in r else 'one rail' if r else 'no rail'] += 1
        nearest.append(d)
    n_unc = sum(frac.values())
    print(f'{vid}: {len(hits)} strong hits, {n_unc} uncovered ({100 * n_unc / len(hits):.0f}%); beat fraction {dict(sorted(frac.items()))}; '
          f'hands {dict(state)}; nearest target median {1000 * np.median(nearest):.0f} ms')
