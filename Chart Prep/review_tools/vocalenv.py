import subprocess, sys
import numpy as np
from scipy import signal
sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import song_analysis as sa
RATE, WINDOW, HOP = 22050, 1024, 110
raw = subprocess.check_output([sa.ffmpeg(), '-hide_banner', '-loglevel', 'error', '-i',
                               r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep/audio/zrFI2gJSuwA.ogg',
                               '-f', 'f32le', '-ac', '1', '-ar', str(RATE), '-'])
pcm = np.frombuffer(raw, dtype='<f4')
f, times, spec = signal.stft(pcm, RATE, nperseg=WINDOW, noverlap=WINDOW - HOP)
lm = np.log1p(100 * np.abs(spec))
band = lm[(f >= 300) & (f < 3000)].mean(0)
anchor, beat = 22.777, 60 / 129.0
step = beat / 8
def profile(bar0):
    t = anchor + bar0 * 4 * beat + np.arange(64) * step
    idx = np.searchsorted(times, t)
    return np.array([band[max(0, i - 2):i + 3].mean() for i in idx])
verse = np.mean([profile(b) for b in list(range(13, 28, 2)) + list(range(45, 64, 2))], 0)
cycles = {}
for c in range(4):
    cycles[c] = np.mean([profile(s + 2 * c) for s in (5, 29, 65, 87, 95)], 0) - verse
print('hook-minus-verse level in 300-3000 Hz, per 1/8 beat; one row per beat; columns = chorus line 1..4')
for k in range(64):
    b, r = divmod(k, 8)
    if r % 2: continue
    label = f'bar{b // 4 + 1} b{b % 4 + 1}+{r}/8'
    print(f'{label:13s}' + ''.join(f'  {cycles[c][k]:+.2f} {"#" * int(max(0, cycles[c][k]) * 12):10s}' for c in range(4)))
