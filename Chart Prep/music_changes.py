"""Where the music changes, and whether the chart changes with it.

The user on Under Control (2026-12-09): "kinda repetitive and sometimes lacks some of the more
significant changes in voice, beats and feeling". A change is a bar boundary where the next bars
sound different from the last ones: a voice comes in or drops out, the beat stops or returns, the
mix gets louder or quieter, or the sound gets brighter or darker. Each bar is described by its
energy in 24 log-spaced bands, its onset strength in the kick, snare, voice and hat bands, and its
loudness. The novelty at a boundary compares the 2 and 4 bars before it with the 2 and 4 bars after.

The chart answers a change when a move it has not used in the previous four bars starts within a
bar of it, when its target density moves with the loudness, or when a wall, duck or peak accent
marks it. A repeat is a four-bar block whose moves, start beats and mirrors match an earlier block.

Usage (from the workspace root):
    python "Chart Prep/music_changes.py" E2oArmXzPfo        changes, answers and repeated blocks
"""
import argparse
import json
import math
import subprocess
from pathlib import Path

import numpy as np
from scipy import signal

PREP = Path(__file__).resolve().parent
CHANGE_VERSION = 1
RATE, WINDOW, HOP = 22050, 2048, 512
TOP_SHARE = .12  # boundaries kept as changes: the strongest eighth of them, at least 4 bars apart
MIN_APART = 4


def bar_features(audio_path, anchor, bar_seconds, first_bar, last_bar):
    from song_analysis import ffmpeg
    raw = subprocess.check_output([ffmpeg(), '-hide_banner', '-loglevel', 'error', '-i', str(audio_path),
                                   '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'])
    pcm = np.frombuffer(raw, dtype='<f4')
    freqs, times, spec = signal.stft(pcm, RATE, nperseg=WINDOW, noverlap=WINDOW - HOP)
    mag = np.abs(spec)
    edges = np.geomspace(60, 10000, 25)
    bands = np.array([np.log1p(100 * mag[(freqs >= lo) & (freqs < hi)].mean(axis=0)) for lo, hi in zip(edges, edges[1:])])
    rise = np.maximum(0, np.diff(np.log1p(100 * mag), axis=1, prepend=0))
    onset_bands = {'kick': (35, 120), 'snare': (1500, 5000), 'voice': (300, 1500), 'hat': (7000, 11000)}
    onsets = {name: rise[(freqs >= lo) & (freqs < hi)].mean(axis=0) for name, (lo, hi) in onset_bands.items()}
    level = np.log1p(100 * np.sqrt((mag ** 2).mean(axis=0)))
    rows = []
    for bar in range(first_bar, last_bar + 1):
        lo, hi = np.searchsorted(times, (anchor + bar * bar_seconds, anchor + (bar + 1) * bar_seconds))
        if hi <= lo:
            rows.append(None)
            continue
        rows.append({'bar': bar, 'bands': bands[:, lo:hi].mean(axis=1).tolist(),
                     'onsets': {name: float(np.percentile(curve[lo:hi], 90)) for name, curve in onsets.items()},
                     'level': float(level[lo:hi].mean()),
                     'voice': float(bands[(edges[:-1] >= 250) & (edges[1:] <= 3200)][:, lo:hi].mean())})
    return [row for row in rows if row is not None]


def novelty(rows):
    """[(boundary bar, score, description)] for every boundary with bars on both sides."""
    matrix = np.array([row['bands'] + [row['onsets'][k] * 8 for k in ('kick', 'snare', 'voice', 'hat')]
                       + [row['level'] * 2] for row in rows])
    spread = matrix.std(axis=0)
    spread[spread < 1e-6] = 1
    z = (matrix - matrix.mean(axis=0)) / spread
    out = []
    for i in range(2, len(rows) - 1):
        score = 0.0
        for width in (2, 4):
            if i - width < 0 or i + width > len(rows):
                continue
            before, after = z[i - width:i].mean(axis=0), z[i:i + width].mean(axis=0)
            score = max(score, float(np.linalg.norm(after - before) / math.sqrt(z.shape[1])))
        out.append((rows[i]['bar'], score, describe(rows[max(0, i - 2):i], rows[i:i + 2])))
    return out


def describe(before, after):
    def mean(rows, key, sub=None):
        return float(np.mean([row[key][sub] if sub else row[key] for row in rows]))
    words = []
    voice = mean(after, 'voice') - mean(before, 'voice')
    kick = mean(after, 'onsets', 'kick') - mean(before, 'onsets', 'kick')
    snare = mean(after, 'onsets', 'snare') - mean(before, 'onsets', 'snare')
    level = mean(after, 'level') - mean(before, 'level')
    bright = np.mean([np.mean(r['bands'][16:]) for r in after]) - np.mean([np.mean(r['bands'][16:]) for r in before])
    if abs(voice) > .25:
        words.append('voice in' if voice > 0 else 'voice out')
    if abs(kick) + abs(snare) > .12:
        words.append('beat in' if kick + snare > 0 else 'beat out')
    if abs(level) > .3:
        words.append('louder' if level > 0 else 'quieter')
    if abs(bright) > .3:
        words.append('brighter' if bright > 0 else 'darker')
    return ', '.join(words) or 'new texture'


def changes(video_id, track, timeline, save=True):
    """The song's strongest music changes on the timeline's bars, cached against audio and grid."""
    bar_seconds = 4 * 60 / timeline['bpm']
    key = {'version': CHANGE_VERSION, 'audioSha256': track['sha256'], 'bpm': timeline['bpm'], 'anchor': timeline['anchor']}
    path = PREP / 'analysis' / f'{video_id}-changes.json'
    if path.exists():
        data = json.loads(path.read_text(encoding='utf-8'))
        if all(data.get(k) == v for k, v in key.items()):
            return data['changes']
    first = math.floor(-timeline['anchor'] / bar_seconds)
    last = math.floor((track['durationSeconds'] - timeline['anchor']) / bar_seconds) - 1
    rows = bar_features(PREP / track['audio'], timeline['anchor'], bar_seconds, first, last)
    scored = novelty(rows)
    values = np.array([score for _, score, _ in scored])
    cut = np.quantile(values, 1 - TOP_SHARE)
    picked = []
    for bar, score, words in sorted(scored, key=lambda item: -item[1]):
        if score >= cut and all(abs(bar - other['bar']) >= MIN_APART for other in picked):
            picked.append({'bar': bar, 'time': round(timeline['anchor'] + bar * bar_seconds, 3),
                           'score': round(score, 2), 'kind': words})
    picked.sort(key=lambda change: change['bar'])
    if save:
        path.write_text(json.dumps({**key, 'videoId': video_id, 'changes': picked}, indent=1), encoding='utf-8')
    return picked


def move_bars(timeline):
    """{bar: [(beat, move, mirror)]} for every repetition the build renders."""
    from dance_moves import move as definition
    bars = {}
    for entry in timeline['moves']:
        beats = definition(entry['move'])['beats']
        start = entry['bar'] * 4 + entry.get('beat', 1) - 1
        for k in range(entry.get('repeat', 1)):
            mirror = bool(entry.get('mirror')) ^ (bool(entry.get('alternate')) and k % 2 == 1)
            at = start + k * beats
            bars.setdefault(math.floor(at / 4), []).append((round(at % 4, 3), entry['move'], mirror))
    return bars


def answered(change, timeline, notes):
    """How the chart marks a change at its bar, or '' when it carries on unchanged."""
    bar = change['bar']
    bars = move_bars(timeline)
    recent = {move for b in range(bar - 4, bar) for _, move, _ in bars.get(b, [])}
    fresh = [move for b in (bar - 1, bar) for beat, move, _ in bars.get(b, [])
             if move not in recent and (b == bar or beat >= 2)]
    if fresh:
        return 'new move ' + fresh[0]
    seconds = change['time']
    bar_seconds = 4 * 60 / timeline['bpm']
    before = sum(seconds - 2 * bar_seconds <= n['time'] < seconds for n in notes)
    after = sum(seconds <= n['time'] < seconds + 2 * bar_seconds for n in notes)
    if before and abs(after - before) / before >= .35:
        return f'density {before} -> {after} targets'
    if any(abs(w['time'] - seconds) < .3 for w in timeline.get('_walls', ())):
        return 'wall'
    beat = 60 / timeline['bpm']
    if any(a.get('peak') and abs(timeline['anchor'] + (a['bar'] * 4 + a.get('beat', 1) - 1) * beat - seconds) < .5 * bar_seconds
           for a in timeline.get('accents', ())):
        return 'peak accent'
    return ''


def repeats(timeline, block=4):
    """[(later first bar, earlier first bar)] for four-bar blocks whose moves match an earlier block."""
    bars = move_bars(timeline)
    signatures = {}
    found = []
    for first in sorted(bars):
        signature = tuple(tuple(sorted(bars.get(b, []))) for b in range(first, first + block))
        if any(not part for part in signature):
            continue
        if signature in signatures and first - signatures[signature] >= block:
            found.append((first, signatures[signature]))
        signatures.setdefault(signature, first)
    return found


def review(video_id, track, timeline, notes, walls=(), save=True):
    """Print every change with its answer and the repeated blocks; return (unanswered, repeated bars)."""
    found = changes(video_id, track, timeline, save=save)
    timeline = {**timeline, '_walls': list(walls)}
    first, last = min(n['time'] for n in notes), max(n['time'] for n in notes)
    missed = []
    for change in found:
        if not first <= change['time'] <= last:
            continue
        how = answered(change, timeline, notes)
        mmss = f"{int(change['time'] // 60)}:{change['time'] % 60:05.2f}"
        print(f"  {'ok  ' if how else 'MISS'} change bar {change['bar']:4d} {mmss} ({change['score']:.2f}, {change['kind']})"
              f" | {how or 'the chart carries on unchanged'}")
        if not how:
            missed.append(change)
    blocks = repeats(timeline)
    for later, earlier in blocks:
        print(f'  repeat bars {later}-{later + 3} copy bars {earlier}-{earlier + 3} move for move')
    return missed, blocks


def main():
    import build_dance as bd
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('id')
    args = parser.parse_args()
    track = bd.manifest_track(args.id)
    timeline = json.loads((PREP / 'dance' / f'{args.id}.timeline.json').read_text(encoding='utf-8-sig'))
    with bd.contextlib.redirect_stdout(bd.io.StringIO()) if hasattr(bd, 'contextlib') else _quiet():
        source = bd.render_source(args.id, timeline, track)[0]
    missed, blocks = review(args.id, track, timeline, source['notes'], source['walls'])
    print(f'{len(missed)} changes the chart does not mark; {len(blocks)} repeated four-bar blocks')


class _quiet:
    def __enter__(self):
        import contextlib, io  # noqa: E401
        self._ctx = contextlib.redirect_stdout(io.StringIO())
        return self._ctx.__enter__()

    def __exit__(self, *exc):
        return self._ctx.__exit__(*exc)


if __name__ == '__main__':
    main()
