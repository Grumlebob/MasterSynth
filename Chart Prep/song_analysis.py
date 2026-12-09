"""Measure a prepared Ogg on its beat grid and write authoring data.

Writes two files to Chart Prep/analysis/:

* <video-id>-beats.json: one entry per beat with time, bar, beat-in-bar, RMS and
  normalized onset strength (0 = nothing, 1 = a strong hit for that band, values
  above 1 are allowed) for each band at the subdivisions 0, 1/4, 1/3, 1/2, 2/3, 3/4.
* <video-id>-bars.txt: a readable 16th-note tab per bar plus a triplet tab, the
  grid-drift check and a loudness bar.

For a recording with a variable timing guide, prints the measured sections
and free-time ranges from its guide.

Usage (from the workspace root):
    python "Chart Prep/song_analysis.py" q604eed4ad0 E2oArmXzPfo
    python "Chart Prep/song_analysis.py" q604eed4ad0 --anchor 55.286 --bpm 130.128   # corrected anchor

Tab letters, strongest first: K kick, S snare/clap, k soft kick, s soft snare,
v vocal/mid onset, h hi-hat, '.' nothing measurable.
"""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np
from scipy import ndimage, signal

PREP = Path(__file__).resolve().parent
OUT = PREP / 'analysis'
RATE, HOP, WINDOW = 22050, 110, 1024
BANDS = {'kick': (35, 120), 'bass': (120, 300), 'voice': (300, 1500),
         'snare': (1500, 5000), 'hat': (7000, 11000)}
SUBDIVISIONS = (Fraction(0), Fraction(1, 4), Fraction(1, 3), Fraction(1, 2), Fraction(2, 3), Fraction(3, 4))


def ffmpeg():
    found = shutil.which('ffmpeg')
    if found:
        return found
    from imageio_ffmpeg import get_ffmpeg_exe
    return get_ffmpeg_exe()


def track_info(video_id):
    manifest = json.loads((PREP / 'timing.json').read_text(encoding='utf-8-sig'))
    for track in [*manifest['tracks'], manifest['comparison']]:
        if track['videoId'] == video_id:
            return track
    upcoming = PREP / 'upcoming.json'
    if upcoming.is_file():
        for track in json.loads(upcoming.read_text(encoding='utf-8'))['tracks']:
            if track['videoId'] == video_id:
                return track
    raise SystemExit(f'Unknown video id {video_id}')


class Onsets:
    def __init__(self, path):
        raw = subprocess.check_output([ffmpeg(), '-hide_banner', '-loglevel', 'error', '-i', str(path),
                                       '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'])
        pcm = np.frombuffer(raw, dtype='<f4')
        self.duration = len(pcm) / RATE
        freqs, self.times, spec = signal.stft(pcm, RATE, nperseg=WINDOW, noverlap=WINDOW - HOP)
        log_mag = np.log1p(100 * np.abs(spec))
        rise = np.pad(np.maximum(0, log_mag[:, 2:] - log_mag[:, :-2]), ((0, 0), (1, 1)))
        self.band = {}
        for name, (low, high) in BANDS.items():
            curve = rise[(freqs >= low) & (freqs < high)].mean(axis=0)
            self.band[name] = curve / max(np.quantile(curve, .97), 1e-6)
        power = ndimage.uniform_filter1d(pcm.astype(np.float64) ** 2, size=RATE // 20)
        self.rms = np.sqrt(np.maximum(power, 0))[::HOP][:len(self.times)]

    def strength(self, name, seconds, radius=.028):
        lo, hi = np.searchsorted(self.times, (seconds - radius, seconds + radius))
        return float(self.band[name][lo:hi].max()) if hi > lo else 0.0

    def level(self, start, stop):
        lo, hi = np.searchsorted(self.times[:len(self.rms)], (start, stop))
        return float(self.rms[lo:hi].mean()) if hi > lo else 0.0

    def drift(self, bpm, anchor, start, stop, band='kick'):
        """Median offset (ms) of strong band peaks to the nearest beat in [start, stop)."""
        beat = 60 / bpm
        sel = (self.times >= start) & (self.times < stop)
        curve = np.where(sel, self.band[band], 0)
        peaks, _ = signal.find_peaks(curve, height=.9, distance=int(.12 * RATE / HOP))
        if len(peaks) < 6:
            return None
        phase = (self.times[peaks] - anchor) / beat
        offset = (phase - np.round(phase)) * beat * 1000
        near = offset[np.abs(offset) < beat * 1000 / 6]
        if len(near) < 6:
            return None
        return float(np.median(near)), float(np.subtract(*np.percentile(near, (75, 25)))), len(near)


def symbol(onsets, seconds):
    k, s = onsets.strength('kick', seconds), onsets.strength('snare', seconds)
    v, h = onsets.strength('voice', seconds), onsets.strength('hat', seconds)
    if k > .75:
        return 'K'
    if s > .75:
        return 'S'
    if k > .45:
        return 'k'
    if s > .45:
        return 's'
    if v > .6:
        return 'v'
    if h > .6:
        return 'h'
    return '.'


def analyse(video_id, bpm=None, anchor=None):
    track = track_info(video_id)
    # A dance timeline carries the measured grid; timing.json's anchors were off for both focus songs.
    timeline_path = PREP / 'dance' / f'{video_id}.timeline.json'
    source = 'command line'
    if timeline_path.exists() and (bpm is None or anchor is None):
        timeline = json.loads(timeline_path.read_text(encoding='utf-8'))
        bpm = timeline['bpm'] if bpm is None else bpm
        anchor = timeline['anchor'] if anchor is None else anchor
        source = timeline_path.name
    elif bpm is None or anchor is None:
        source = 'the provisional timing manifest'
    if (bpm is None and track.get('bpm') is None
            or anchor is None and track.get('beatAnchorSeconds') is None):
        if timing := track['analysis'].get('timing'):
            guide = json.loads((PREP / timing).read_text(encoding='utf-8'))
            print(f"{track['artist']} - {track['title']} | {timing}")
            print(guide['beatUnit'])
            for segment in guide['segments']:
                print(f"  {segment['startSeconds']:7.3f}–{segment['endSeconds']:.3f}s  "
                      f"{segment['medianBpm']:6.2f} BPM median  "
                      f"{len(segment['beats']):3d} beats  {segment['label']}")
            for span in guide['freeTiming']:
                print(f"  {span['startSeconds']:7.3f}–{span['endSeconds']:.3f}s  "
                      f"free timing  {span['label']}")
            return
        onsets = track['analysis']['onsets']
        raise SystemExit(f'{video_id} needs a timing pass. Review {onsets}, or supply --bpm and --anchor '
                         'to generate a fixed four-beat report.')
    bpm = float(bpm or track['bpm'])
    anchor = float(track['beatAnchorSeconds'] if anchor is None else anchor)
    print(f'{video_id}: {bpm} BPM, anchor {anchor:.3f}s from {source}')
    onsets = Onsets(PREP / track['audio'])
    beat = 60 / bpm
    first_beat = -int(np.floor(anchor / beat))
    while anchor + first_beat * beat < 0:
        first_beat += 1
    first_beat -= first_beat % 4  # start on a bar line, possibly before 0 s
    last_beat = int((onsets.duration - anchor) / beat)
    beats, lines = [], []
    lines.append(f"{track['artist']} - {track['title']} | {bpm} BPM | anchor {anchor:.3f}s | "
                 f"beat {beat:.5f}s | bar {4 * beat:.4f}s | audio {onsets.duration:.3f}s")
    lines.append('Bar numbers count from the anchor bar (bar 0). Negative bars are pickups/intro.')
    lines.append('16th tab: |beat1|beat2|beat3|beat4|   triplet-8th tab after the slash   loudness')
    lines.append('')
    lines.append('Grid drift (median kick-peak offset to the beat, ms; IQR; count) per 16-bar window:')
    for start_bar in range(first_beat // 4, last_beat // 4 + 1, 16):
        start = max(0, anchor + start_bar * 4 * beat)
        stop = anchor + (start_bar + 16) * 4 * beat
        result = onsets.drift(bpm, anchor, start, stop)
        text = 'not enough kick peaks' if result is None else f'{result[0]:+6.1f} ms  IQR {result[1]:5.1f}  n={result[2]}'
        lines.append(f'  bars {start_bar:4d}-{start_bar + 15:4d} ({start:7.2f}s): {text}')
    lines.append('')
    peak_rms = max(onsets.level(anchor + b * beat, anchor + (b + 1) * beat) for b in range(first_beat, last_beat))
    for bar_start in range(first_beat, last_beat + 1, 4):
        cells, triplets = [], []
        for b in range(bar_start, bar_start + 4):
            t0 = anchor + b * beat
            cells.append(''.join(symbol(onsets, t0 + q * beat / 4) if 0 <= t0 + q * beat / 4 < onsets.duration else ' '
                                 for q in range(4)))
            triplets.append(''.join(symbol(onsets, t0 + q * beat / 3) if 0 <= t0 + q * beat / 3 < onsets.duration else ' '
                                    for q in range(3)))
            if 0 <= t0 < onsets.duration:
                entry = {'beat': b, 'bar': b // 4, 'beatInBar': b % 4 + 1, 'time': round(t0, 4),
                         'rms': round(onsets.level(t0, t0 + beat) / max(peak_rms, 1e-6), 3), 'onsets': {}}
                for sub in SUBDIVISIONS:
                    seconds = t0 + float(sub) * beat
                    if seconds < onsets.duration:
                        entry['onsets'][str(sub)] = {name: round(onsets.strength(name, seconds), 2) for name in BANDS}
                beats.append(entry)
        t_bar = anchor + bar_start * beat
        level = onsets.level(max(0, t_bar), t_bar + 4 * beat) / max(peak_rms, 1e-6)
        lines.append(f'bar {bar_start // 4:4d} {max(0, t_bar):8.3f}s |' + '|'.join(cells) + '| / '
                     + ' '.join(triplets) + f'  {level:4.2f} ' + '#' * int(level * 30))
    OUT.mkdir(exist_ok=True)
    data = {'videoId': video_id, 'title': track['title'], 'artist': track['artist'], 'bpm': bpm,
            'anchorSeconds': anchor, 'beatSeconds': beat, 'durationSeconds': onsets.duration,
            'bands': {name: list(edges) for name, edges in BANDS.items()},
            'note': 'Onset strengths are band-normalized (1.0 = the 97th percentile onset of that band). '
                    'Treat >= 0.75 as a clear hit, 0.45-0.75 as a soft hit, < 0.45 as nothing to map.',
            'beats': beats}
    (OUT / f'{video_id}-beats.json').write_text(json.dumps(data, separators=(',', ':'), allow_nan=False),
                                                encoding='utf-8')
    (OUT / f'{video_id}-bars.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'Wrote {OUT / (video_id + "-beats.json")} and {video_id}-bars.txt')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('ids', nargs='+')
    parser.add_argument('--bpm', type=float)
    parser.add_argument('--anchor', type=float)
    args = parser.parse_args()
    for video_id in args.ids:
        analyse(video_id, args.bpm, args.anchor)


if __name__ == '__main__':
    main()
