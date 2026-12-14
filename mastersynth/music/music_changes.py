"""Where the music changes, and whether the chart changes with it.

The user on Under Control (2026-12-09): "kinda repetitive and sometimes lacks some of the more
significant changes in voice, beats and feeling". A change is a bar boundary where the next bars
sound different from the last ones: a voice comes in or drops out, the beat stops or returns, the
mix gets louder or quieter, or the sound gets brighter or darker. Each bar is described by its
energy in 24 log-spaced bands, its onset strength in the kick, snare, voice and hat bands, and its
loudness. The novelty at a boundary compares the 2 and 4 bars before it with the 2 and 4 bars after.

Within bars, spectral and percussion contrasts flag possible vocal entries, fills and stops.
The chart answers a change through a new move family, a shift in target height or density, or an
obstacle. Repeated blocks compare move families and timing across mirrors.

Usage (from the workspace root):
    python -m mastersynth changes E2oArmXzPfo        changes, answers and repeated blocks
"""
import argparse
import contextlib
import io
import json
import math
import subprocess

import numpy as np
from scipy import signal

from mastersynth.shared.paths import DATA
from mastersynth.shared.tracks import ffmpeg, manifest_track

CHANGE_VERSION = 2
RATE, WINDOW, HOP = 22050, 2048, 512
TOP_SHARE = .12  # boundaries kept as changes: the strongest eighth of them, at least 4 bars apart
MIN_APART = 4


def bar_features(audio_path, anchor, bar_seconds, first_bar, last_bar):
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
    mids = ((freqs >= 300) & (freqs <= 2500))
    voice = np.log1p(100 * mag[mids]).mean(axis=0)
    events = phrase_events(times, voice, level, onsets, bar_seconds / 4)
    return [row for row in rows if row is not None], events


def phrase_events(times, voice, level, onsets, beat):
    """Local audio candidates. Midrange changes can include lead instruments."""
    hop = times[1] - times[0]
    frame = np.arange(len(times))

    def average(curve, start, stop):
        prefix = np.r_[0, np.cumsum(curve)]
        lo = np.clip(frame + round(start * beat / hop), 0, len(curve))
        hi = np.clip(frame + round(stop * beat / hop), 0, len(curve))
        return (prefix[hi] - prefix[lo]) / np.maximum(1, hi - lo)

    percussion = sum(curve / max(np.quantile(curve, .97), 1e-6)
                     for curve in (onsets['kick'], onsets['snare']))
    lead = voice - level
    before = average(level, -1.5, 0)
    after = average(level, 0, .75)
    scores = {
        'midrange entry': (average(lead, 0, .75) - average(lead, -.75, 0)) * after,
        'drum fill': (average(percussion, 0, 1) - average(percussion, -3, 0)) * after,
        'stop': (before - after) / np.maximum(before, .35) * before,
    }
    active = (times >= 3 * beat) & (times < times[-1] - 3 * beat)
    found = []
    for kind, score in scores.items():
        if not active.any():
            continue
        typical = np.median(score[active])
        spread = max(np.quantile(score[active], .90) - typical, .025)
        peaks, _ = signal.find_peaks(np.where(active, score, 0), height=typical + 2.5 * spread,
                                     distance=max(1, int(8 * beat / hop)))
        for i in peaks:
            found.append((float(times[i]), float((score[i] - typical) / spread), kind))
    return sorted(found)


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
        words.append('midrange in' if voice > 0 else 'midrange out')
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
    path = DATA / 'analysis' / f'{video_id}-changes.json'
    if path.exists():
        data = json.loads(path.read_text(encoding='utf-8'))
        if all(data.get(k) == v for k, v in key.items()):
            return data['changes']
    first = math.floor(-timeline['anchor'] / bar_seconds)
    last = math.floor((track['durationSeconds'] - timeline['anchor']) / bar_seconds) - 1
    rows, events = bar_features(DATA / track['audio'], timeline['anchor'], bar_seconds, first, last)
    scored = novelty(rows) if len(rows) >= 4 else []
    values = np.array([score for _, score, _ in scored])
    cut = np.quantile(values, 1 - TOP_SHARE) if scored else math.inf
    picked = []
    for bar, score, words in sorted(scored, key=lambda item: -item[1]):
        if score >= cut and all(abs(bar - other['bar']) >= MIN_APART for other in picked):
            picked.append({'bar': bar, 'time': round(timeline['anchor'] + bar * bar_seconds, 3),
                           'score': round(score, 2), 'kind': words})
    picked.extend({'bar': math.floor((seconds - timeline['anchor']) / bar_seconds),
                   'time': round(seconds, 3), 'score': round(score, 2), 'kind': kind, 'phrase': True}
                  for seconds, score, kind in events)
    picked.sort(key=lambda change: change['time'])
    if save:
        path.write_text(json.dumps({**key, 'videoId': video_id, 'changes': picked}, indent=1), encoding='utf-8')
    return picked


def move_bars(timeline):
    """{bar: [(beat, move, mirror)]} for every repetition the build renders."""
    from mastersynth.moves.dance_moves import move as definition
    bars = {}
    for entry in timeline['moves']:
        move = definition(entry['move'])
        beats = move['beats']
        alternate = entry.get('alternate', move['follow'] == 'mirror')
        start = entry['bar'] * 4 + entry.get('beat', 1) - 1
        for k in range(entry.get('repeat', 1)):
            mirror = bool(entry.get('mirror')) ^ (alternate and k % 2 == 1)
            at = start + k * beats
            bars.setdefault(math.floor(at / 4), []).append((round(at % 4, 3), entry['move'], mirror))
    return bars


def answered(change, timeline, notes, walls=(), crouches=(), bars=None):
    """How the rendered choreography changes near an audio change."""
    from mastersynth.moves.dance_moves import MOVE_FAMILIES

    seconds = change['time']
    beat = 60 / timeline['bpm']
    phrase = change.get('phrase')
    width = beat * (1 if phrase else 8)
    before = [n for n in notes if seconds - width <= n['time'] < seconds]
    after = [n for n in notes if seconds <= n['time'] < seconds + width]
    if max(len(before), len(after)) >= (2 if phrase else 4) and abs(len(after) - len(before)) >= .35 * max(len(before), len(after)):
        return f'density {len(before)} → {len(after)} targets'
    if before and after:
        heights = [float(np.median([n['y'] for n in part])) for part in (before, after)]
        if abs(heights[0] - heights[1]) >= .24:
            return f'height {heights[0]:+.2f} → {heights[1]:+.2f}'
    obstacle_times = [w['time'] for w in walls] + [c['time'] for c in crouches]
    if any(abs(t - seconds) <= .55 * beat for t in obstacle_times):
        if not any(seconds - 4 * beat <= t < seconds - .55 * beat for t in obstacle_times):
            return 'obstacle enters'
    bars = move_bars(timeline) if bars is None else bars
    boundary = (seconds - timeline['anchor']) / beat
    starts = [(4 * b + offset, MOVE_FAMILIES.get(move, move))
              for b in range(change['bar'] - 4, change['bar'] + 2)
              for offset, move, _ in bars.get(b, ())]
    radius = .5 if phrase else 1
    # a beat more after the change: charts whose moves start on a pickup (Save Me at beat 2.56) change figure
    # a beat and a half into the bar, and the player still meets the new move with the change
    recent = {family for pos, family in starts if -16 <= pos - boundary < -radius}
    for pos, family in starts:
        if -radius <= pos - boundary <= radius + 1 and family not in recent:
            return 'new move family ' + family
    return ''


def repeats(timeline, block=4):
    """[(later first bar, earlier first bar)] for blocks matching an earlier set of gestures."""
    from mastersynth.moves.dance_moves import MOVE_FAMILIES

    bars = move_bars(timeline)
    signatures = {}
    found = []
    for first in sorted(bars):
        signature = tuple(tuple(sorted((beat, MOVE_FAMILIES.get(name, name)) for beat, name, _ in bars.get(b, ())))
                          for b in range(first, first + block))
        if any(not part for part in signature):
            continue
        if signature in signatures and first - signatures[signature] >= block:
            found.append((first, signatures[signature]))
        signatures.setdefault(signature, first)
    return found


def review(video_id, track, timeline, notes, walls=(), save=True, *, crouches=()):
    """Print every change with its answer and the repeated blocks; return (unanswered, repeated bars)."""
    found = changes(video_id, track, timeline, save=save)
    bars = move_bars(timeline)
    first, last = min(n['time'] for n in notes), max(n['time'] for n in notes)
    missed = []
    for change in found:
        if not first <= change['time'] <= last:
            continue
        how = answered(change, timeline, notes, walls, crouches, bars)
        mmss = f"{int(change['time'] // 60)}:{change['time'] % 60:05.2f}"
        print(f"  {'ok  ' if how else 'MISS'} change bar {change['bar']:4d} {mmss} ({change['score']:.2f}, {change['kind']})"
              f" | {how or 'the chart carries on unchanged'}")
        if not how:
            missed.append(change)
    blocks = repeats(timeline)
    for later, earlier in blocks:
        print(f'  repeat bars {later}-{later + 3} and {earlier}-{earlier + 3} use the same move families and rhythm')
    return missed, blocks


def main():
    from mastersynth.build import build_dance as bd
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('id')
    args = parser.parse_args()
    track = manifest_track(args.id)
    timeline = json.loads((DATA / 'dance' / f'{args.id}.timeline.json').read_text(encoding='utf-8-sig'))
    with contextlib.redirect_stdout(io.StringIO()):
        source = bd.render_source(args.id, timeline, track)[0]
    missed, blocks = review(args.id, track, timeline, source['notes'], source['walls'], crouches=source['crouches'])
    print(f'{len(missed)} changes the chart does not mark; {len(blocks)} repeated four-bar blocks')


if __name__ == '__main__':
    main()
