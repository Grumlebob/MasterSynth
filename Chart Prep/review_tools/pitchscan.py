import subprocess, sys
import numpy as np
from scipy import signal
sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import song_analysis as sa
vid, anchor, bpm, first, last = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
RATE = 22050
raw = subprocess.check_output([sa.ffmpeg(), '-hide_banner', '-loglevel', 'error', '-i',
                               rf'C:/Users/jgrum/Documents/Programming/synth/Chart Prep/audio/{vid}.ogg',
                               '-f', 'f32le', '-ac', '1', '-ar', str(RATE), '-'])
pcm = np.frombuffer(raw, dtype='<f4')
f, t, spec = signal.stft(pcm, RATE, nperseg=4096, noverlap=4096 - 256)
mag = np.abs(spec)
sel = (f >= 150) & (f <= 1500)
beat = 60 / bpm
print('bar beat  time   pitch(Hz)  voice-level  high(1.5-4k)')
for bar in range(first, last):
    for b in range(4):
        t0 = anchor + (bar * 4 + b) * beat
        a, z = np.searchsorted(t, (t0, t0 + beat))
        if z <= a: continue
        seg = mag[sel, a:z].mean(1)
        pitch = f[sel][np.argmax(seg)]
        level = 20 * np.log10(seg.mean() + 1e-9)
        high = 20 * np.log10(mag[(f >= 1500) & (f <= 4000), a:z].mean() + 1e-9)
        print(f'{bar:4d} {b + 1}  {t0:6.2f}  {pitch:6.0f}  {level:6.1f} {"#" * max(0, int(level + 40) // 2):20s} {high:6.1f}')
