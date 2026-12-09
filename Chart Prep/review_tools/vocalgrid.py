"""Hook-minus-verse onset rise at 1/32-beat resolution across repeated two-bar cycles (Beggin)."""
import json, subprocess, sys
import numpy as np
from scipy import signal
sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import song_analysis as sa
RATE, WINDOW, HOP = 22050, 1024, 110
raw = subprocess.check_output([sa.ffmpeg(), '-hide_banner', '-loglevel', 'error', '-i',
                               r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep/audio/zrFI2gJSuwA.ogg',
                               '-f', 'f32le', '-ac', '2', '-ar', str(RATE), '-'])
pcm = np.frombuffer(raw, dtype='<f4').reshape(-1, 2)
mid, side = pcm.mean(1), (pcm[:, 0] - pcm[:, 1]) / 2
def rises(x):
    f, t, spec = signal.stft(x, RATE, nperseg=WINDOW, noverlap=WINDOW - HOP)
    lm = np.log1p(100 * np.abs(spec))
    rise = np.pad(np.maximum(0, lm[:, 2:] - lm[:, :-2]), ((0, 0), (1, 1)))
    return f, t, rise
f, times, rmid = rises(mid)
_, _, rside = rises(side)
BANDS = {'200-500': (200, 500), '500-1200': (500, 1200), '1200-3000': (1200, 3000), '4k-8k': (4000, 8000)}
curves = {}
for name, (lo, hi) in BANDS.items():
    sel = (f >= lo) & (f < hi)
    c = rmid[sel].mean(0) - .8 * rside[sel].mean(0)  # centre-panned part
    curves[name] = c / np.quantile(c, .97)
anchor, beat = 22.777, 60 / 129.0
def value(name, t, radius=.014):
    a, b = np.searchsorted(times, (t - radius, t + radius))
    return curves[name][a:b].max() if b > a else 0
def cycle(bar0, name):
    return np.array([value(name, anchor + (bar0 * 4 + k / 8) * beat) for k in range(64)])
hooks = {s: list(range(s, s + 8, 2)) for s in (5, 29, 65, 87, 95)}
verse = list(range(13, 28, 2)) + list(range(45, 64, 2))
np.save(r'C:/Users/jgrum/AppData/Local/Temp/claude/s/899236395428/beggin-curves.npy', np.array([curves[n] for n in BANDS]))
np.save(r'C:/Users/jgrum/AppData/Local/Temp/claude/s/899236395428/beggin-times.npy', times)
for name in BANDS:
    v = np.mean([cycle(b, name) for b in verse], 0)
    per = {s: np.mean([cycle(b, name) for b in bars], 0) - v for s, bars in hooks.items()}
    allh = np.mean(list(per.values()), 0)
    agree = np.mean([p > .15 for p in per.values()], 0)
    print(f'--- {name}: positions where hooks beat verses (diff, share of hook passes agreeing)')
    for k in np.argsort(-allh)[:10]:
        b, r = divmod(k, 8)
        print(f'   bar {b // 4 + 1} beat {b % 4 + 1} + {r}/8   diff {allh[k]:+.2f}  agree {agree[k]:.0%}  per hook ' +
              ' '.join(f'{per[s][k]:+.2f}' for s in hooks))
