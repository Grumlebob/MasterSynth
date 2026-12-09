"""Measure onset timing on the prepared audio. Requires NumPy, SciPy and FFmpeg."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np
from scipy import ndimage, signal


PREP = Path(__file__).resolve().parent
ROOT = PREP.parent
RATE = 16000
HOP = 80
BANDS = ('kick', 'bass', 'mid', 'voice', 'top')


def tracks(ids=()):
    manifest = json.loads((PREP / 'timing.json').read_text(encoding='utf-8-sig'))
    available = [*manifest['tracks'], manifest['comparison']]
    by_id = {track['videoId']: track for track in available}
    return [by_id[video_id] for video_id in ids] if ids else available


def checked_audio(track):
    path = PREP / track['audio']
    if sha256(path.read_bytes()).hexdigest() != track['sha256']:
        raise ValueError(f'Prepared Ogg SHA-256 mismatch: {path}')
    return path


def ffmpeg():
    executable = shutil.which('ffmpeg')
    if executable:
        return executable
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
    except ImportError as error:
        raise RuntimeError('Install FFmpeg or imageio-ffmpeg.') from error
    return get_ffmpeg_exe()


class AudioGrid:
    def __init__(self, track):
        path = checked_audio(track)
        raw = subprocess.check_output([
            ffmpeg(), '-hide_banner', '-loglevel', 'error', '-xerror', '-i', str(path),
            '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-',
        ])
        pcm = np.frombuffer(raw, dtype='<f4')
        self.duration = len(pcm) / RATE
        if abs(self.duration - track['durationSeconds']) > .04 or not np.isfinite(pcm).all():
            raise ValueError(f'Decoded audio disagrees with manifest: {path}')
        frequencies, self.times, spectrum = signal.stft(
            pcm, RATE, nperseg=640, noverlap=640-HOP, nfft=1024
        )
        log_mag = np.log1p(150 * np.abs(spectrum))
        rise = np.maximum(0, log_mag[:, 2:] - log_mag[:, :-2])
        rise = np.pad(rise, ((0, 0), (1, 1)))
        self.layers = {}
        for name, low, high in zip(BANDS, (28, 110, 320, 1300, 4500), (110, 320, 1300, 4500, 8000)):
            layer = rise[(frequencies >= low) & (frequencies < high)].mean(axis=0)
            self.layers[name] = layer / max(np.quantile(layer, .96), .001)
        energy = ndimage.uniform_filter1d(pcm ** 2, size=RATE // 20)[::HOP]
        self.level = np.sqrt(np.maximum(0, energy))

    def attack(self, seconds, layer, radius=.055):
        times = self.times
        values = self.layers[layer]
        start, stop = np.searchsorted(times, (seconds - radius, seconds + radius))
        peaks = signal.find_peaks(values[max(0, start-1):stop+1])[0] + max(0, start-1)
        if not len(peaks):
            return None
        distance = np.abs(times[peaks] - seconds) / radius
        score = values[peaks] - distance * .65
        best = peaks[np.argmax(score)]
        if values[best] < .65:
            return None
        return float(times[best]), float(values[best])

    def phase(self, center, bpm, anchor, layer, subdivision=1, window=8):
        """Circular mean of the same layer against the grid in one window."""
        selected = np.abs(self.times - center) <= window / 2
        values = self.layers[layer][selected]
        values = np.minimum(values, 5) ** 2
        times = self.times[selected]
        period = 60 / bpm / subdivision
        vector = np.sum(values * np.exp(2j * np.pi * (times - anchor) / period))
        return float(np.angle(vector) * period / (2 * np.pi)), float(abs(vector) / max(values.sum(), 1e-8))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ids', nargs='*')
    args = parser.parse_args()
    for track in tracks(args.ids):
        grid = AudioGrid(track)
        print(f"\n{track['videoId']} {track['title']}")
        bpm, anchor = track['bpm'], track['beatAnchorSeconds']
        for cue in track['landmarks']:
            seconds = cue['seconds']
            kick, strength = grid.phase(seconds, bpm, anchor, 'kick')
            bass, bass_strength = grid.phase(seconds, bpm, anchor, 'bass', 2)
            candidates = ' '.join(
                f'{layer}={hit[0]:.3f}/{hit[1]:.1f}'
                for layer in ('kick', 'bass', 'voice')
                if (hit := grid.attack(seconds, layer, .19))
            )
            sample = min(int(seconds * RATE / HOP), len(grid.level)-1)
            print(f"{seconds:7.3f} {cue['cue']:<28} k {kick*1000:+4.0f}/{strength:.2f}"
                  f" b2 {bass*1000:+4.0f}/{bass_strength:.2f} rms {grid.level[sample]:.3f} {candidates}")
        tail = grid.level > .017
        rms_end = np.flatnonzero(tail)[-1] * HOP / RATE
        print(f'Last measurable sound at {rms_end:.3f}s of {grid.duration:.3f}s')


if __name__ == '__main__':
    main()
