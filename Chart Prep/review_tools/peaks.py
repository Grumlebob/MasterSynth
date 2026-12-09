"""Find standout musical peaks (shouts, stabs, hits after a stop) in a prepared Ogg."""
import json
import sys
from pathlib import Path

sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import numpy as np
from scipy import signal
import song_analysis as sa

video_id = sys.argv[1]
track = sa.track_info(video_id)
on = sa.Onsets(sa.PREP / track['audio'])
times = on.times[:len(on.rms)]
rms = on.rms[:len(times)]
hop = times[1] - times[0]
combined = sum(on.band[name][:len(times)] for name in ('kick', 'bass', 'voice', 'snare'))
loud = np.quantile(rms, .95)


def level(a, b):
    lo, hi = np.searchsorted(times, (a, b))
    return float(rms[lo:hi].mean()) if hi > lo else 0.0


peaks, _ = signal.find_peaks(combined, distance=int(.15 / hop))
rows = []
for p in peaks:
    t = times[p]
    if t < .3 or t > on.duration - .5:
        continue
    before = level(t - .45, t - .03)
    hit = level(t, t + .12)
    after = level(t + .18, t + .55)
    neighbours = combined[(times > t - .6) & (times < t + .6) & (np.abs(times - t) > .07)]
    contrast = combined[p] / max(np.quantile(neighbours, .9), 1e-6) if len(neighbours) else 9
    score = combined[p] * min(3, hit / max(before, .02 * loud)) ** .5 * min(3, contrast) ** .5
    rows.append((score, t, combined[p], hit / loud, before / max(hit, 1e-6), after / max(hit, 1e-6), contrast))
rows.sort(reverse=True)
tl = json.loads((sa.PREP / 'dance' / f'{video_id}.timeline.json').read_text(encoding='utf-8'))
beat = 60 / tl['bpm']
print(' score    time   bar.beat  onset  hit  before/hit after/hit contrast')
for score, t, c, hit, b, a, con in rows[:int(sys.argv[2]) if len(sys.argv) > 2 else 25]:
    pos = (t - tl['anchor']) / beat
    print(f'{score:6.2f} {t:8.3f} {int(pos // 4):4d}.{pos % 4 + 1:5.2f} {c:6.2f} {hit:5.2f} {b:7.2f} {a:8.2f} {con:7.2f}')
