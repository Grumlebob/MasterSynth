"""Find a recording's standout hits and check that the chart gives each one a clear target.

A peak is an onset that is strong across the kick, bass, voice and snare bands and louder than
the half second before it: a shout after a stop ("dumb, stupid, HUH" in GOOBA at 1:44.59), a horn
stab, or the drop after a break. The chart matches a peak when a target head lands within 40 ms
and looks different from the targets around it:

* extreme: a head at |y| >= 0.47 (grid row 4 or the floor) that is higher or lower than every head
  within a beat by at least 0.10;
* joined: a two-hand ('both') target with no other joined target within a beat;
* burst: a pair at least 0.95 units apart and 1.4x wider than the pairs within 1.5 beats.

A big sideways reach is not enough on its own: in a run of side steps every landing is a big reach,
and the GOOBA HUH passed that test while reading as one more step. The report also says whether the
hit has space before or after it.

Usage (from the workspace root):
    python -m mastersynth peaks pPw_izFr5PA            list the peaks the chart must answer
    python -m mastersynth peaks pPw_izFr5PA --all      every candidate, strongest first

Results are cached in analysis/<id>-peaks.json against the audio SHA-256.
"""

import argparse
from bisect import bisect_left
import json
import math

import numpy as np

from mastersynth.shared.paths import DATA
from mastersynth.shared.tracks import manifest_track

VERSION = 1
SPACING = 3.0            # seconds between peaks the chart must answer
SECONDS_PER_PEAK = 12.0  # about one required peak per 12 s of the recording
EXPOSED_SECONDS = 8.0    # hits after a much quieter stretch, up to one per 8 s
MATCH = .040


def detect(audio_path):
    from scipy import signal
    from mastersynth.prepare.song_analysis import Onsets

    onsets = Onsets(audio_path)
    times = onsets.times[:len(onsets.rms)]
    rms = onsets.rms[:len(times)]
    hop = times[1] - times[0]
    combined = sum(onsets.band[name][:len(times)] for name in ('kick', 'bass', 'voice', 'snare'))
    loud = float(np.quantile(rms, .95))

    def level(start, stop):
        lo, hi = np.searchsorted(times, (start, stop))
        return float(rms[lo:hi].mean()) if hi > lo else 0.0

    found = []
    for index in signal.find_peaks(combined, distance=int(.15 / hop))[0]:
        seconds = float(times[index])
        if seconds < .3 or seconds > onsets.duration - .5:
            continue
        before, hit = level(seconds - .45, seconds - .03), level(seconds, seconds + .12)
        around = combined[(times > seconds - .6) & (times < seconds + .6) & (np.abs(times - seconds) > .07)]
        contrast = combined[index] / max(float(np.quantile(around, .9)), 1e-6) if len(around) else 3.0
        rise = hit / max(before, .02 * loud)
        score = combined[index] * min(3, rise) ** .5 * min(3, contrast) ** .5
        found.append({'time': round(seconds, 3), 'score': round(float(score), 2),
                      'level': round(hit / loud, 2), 'before': round(before / max(hit, 1e-6), 2),
                      'contrast': round(float(contrast), 2)})
    return sorted(found, key=lambda peak: -peak['score'])


def candidates(video_id, track, save=True):
    """Return the cached peaks for this exact audio, detecting them if needed; save=False never writes."""
    path = DATA / 'analysis' / f'{video_id}-peaks.json'
    if path.exists():
        data = json.loads(path.read_text(encoding='utf-8'))
        if data.get('version') == VERSION and data.get('audioSha256') == track['sha256']:
            return data['peaks']
    if not (DATA / track['audio']).exists():
        raise FileNotFoundError(DATA / track['audio'])
    peaks = detect(DATA / track['audio'])
    if not save:
        return peaks
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({'videoId': video_id, 'version': VERSION, 'audioSha256': track['sha256'],
                                'peaks': peaks}, separators=(',', ':')), encoding='utf-8')
    return peaks


def required(peaks, start, stop):
    """The recording's standout peaks that fall inside the mapped span.

    Peaks are chosen over the whole recording, strongest first and at least SPACING apart: about one
    per SECONDS_PER_PEAK, plus hits after a much quieter stretch up to one per EXPOSED_SECONDS. Choosing
    over the recording keeps the list stable when the chart's first or last target moves; a hit that
    returns every bar is the groove, and the cap keeps it from turning every bar into a peak.
    """
    if not peaks:
        return []
    times = [peak['time'] for peak in peaks]
    length = max(times) - min(times)
    quota, cap = math.ceil(length / SECONDS_PER_PEAK), math.ceil(length / EXPOSED_SECONDS)
    chosen = []
    for peak in peaks:  # strongest first
        exposed = peak['before'] <= .35 and peak['level'] >= .45
        if len(chosen) >= cap or len(chosen) >= quota and not exposed:
            continue
        if all(abs(peak['time'] - other['time']) >= SPACING for other in chosen):
            chosen.append(peak)
    return sorted((peak for peak in chosen if start + .2 <= peak['time'] <= stop - .1),
                  key=lambda peak: peak['time'])


# ---- strong beats ------------------------------------------------------------------------------------------
# "For every song where there are significant beats there should be nodes" (2026-12-09). A strong hit is a kick
# or snare onset at 1.5x its band's 97th-percentile frame, 0.15 s apart. On the references a target lands
# within 50 ms of 70-90% of them (Dragostea 87, Stronger 86, Transcendence 90; median about 74).
HIT_LEVEL = 1.5
HIT_MATCH = .050
STRONG_HIT_GOAL = 80
LEGACY_STRONG_HIT_GOAL = 75
HIT_VERSION = 1


def detect_hits(audio_path):
    from scipy import signal
    from mastersynth.prepare.song_analysis import Onsets

    onsets = Onsets(audio_path)
    curve = np.maximum(onsets.band['kick'], onsets.band['snare'])
    hop = onsets.times[1] - onsets.times[0]
    index, _ = signal.find_peaks(curve, height=HIT_LEVEL, distance=max(1, int(.15 / hop)))
    return [{'time': round(float(onsets.times[i]), 3), 'strength': round(float(curve[i]), 2)} for i in index]


def strong_hits(video_id, track, save=True):
    """The recording's strong kick and snare hits, cached in analysis/<id>-hits.json against the audio SHA-256."""
    path = DATA / 'analysis' / f'{video_id}-hits.json'
    if path.exists():
        data = json.loads(path.read_text(encoding='utf-8'))
        if data.get('version') == HIT_VERSION and data.get('audioSha256') == track['sha256']:
            return data['hits']
    if not (DATA / track['audio']).exists():
        raise FileNotFoundError(DATA / track['audio'])
    hits = detect_hits(DATA / track['audio'])
    if save:
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps({'videoId': video_id, 'version': HIT_VERSION, 'audioSha256': track['sha256'],
                                    'hits': hits}, separators=(',', ':')), encoding='utf-8')
    return hits


def hit_counts(notes, hits, missed=None):
    """Return covered and total strong hits in the mapped span.

    Pass a list as missed to collect the uncovered hit times."""
    heads = sorted(float(note['time']) for note in notes)
    if not heads:
        return 0, 0
    first, last = chart_span(notes)
    inside = [hit['time'] for hit in hits if first - HIT_MATCH <= hit['time'] <= last + HIT_MATCH]
    covered = 0
    for seconds in inside:
        lo = bisect_left(heads, seconds - HIT_MATCH)
        if lo < len(heads) and heads[lo] <= seconds + HIT_MATCH:
            covered += 1
        elif missed is not None:
            missed.append(seconds)
    return covered, len(inside)


def hit_coverage(notes, hits, missed=None):
    """Percentage of strong hits covered by a target head within HIT_MATCH."""
    covered, total = hit_counts(notes, hits, missed)
    return 100 * covered / max(1, total)


def hand_objects(notes):
    paths = {'left': [], 'right': []}
    for note in notes:
        for hand in (('left', 'right') if note['hand'] == 'both' else (note['hand'],)):
            if hand in paths:
                paths[hand].append(note)
    for objects in paths.values():
        objects.sort(key=lambda note: note['time'])
    return paths


def approach(objects, index):
    """Distance a hand travels from its previous contact's tail into object `index`."""
    if index == 0:
        return 0.0
    previous, note = objects[index - 1], objects[index]
    _, x, y = previous['rail'][-1] if previous.get('rail') else (previous['time'], previous['x'], previous['y'])
    return math.dist((x, y), (note['x'], note['y']))


def assess(notes, seconds, beat):
    """Return (matched, explanation) for one peak against rendered notes in seconds."""
    paths = hand_objects(notes)
    times = {hand: [note['time'] for note in objects] for hand, objects in paths.items()}
    heads = sorted(notes, key=lambda note: note['time'])
    pairs = {}
    for note in heads:
        if note['hand'] in ('left', 'right'):
            pairs.setdefault(round(note['time'], 2), {})[note['hand']] = note
    spreads = {time: math.dist((pair['left']['x'], pair['left']['y']), (pair['right']['x'], pair['right']['y']))
               for time, pair in pairs.items() if len(pair) == 2}
    hits = [note for note in heads if abs(note['time'] - seconds) <= MATCH]
    if not hits:
        return False, f'no target within {MATCH * 1000:.0f} ms'
    time = hits[0]['time']
    others = [note for note in heads if .01 < abs(note['time'] - time) <= beat]
    reasons = []
    for note in hits:
        if abs(note['y']) >= .47 and abs(note['y']) >= max((abs(o['y']) for o in others), default=0) + .10:
            reasons.append(f'{"high" if note["y"] > 0 else "low"} extreme {note["hand"]} y {note["y"]:+.2f}')
        if note['hand'] == 'both' and not any(o['hand'] == 'both' for o in others):
            reasons.append('joined two-hand target')
    spread = spreads.get(round(time, 2))
    around = [value for other, value in spreads.items() if .01 < abs(other - time) <= 1.5 * beat]
    typical = float(np.median(around)) if around else 0.0
    if spread is not None and spread >= .95 and spread >= 1.4 * typical:
        reasons.append(f'{spread:.2f}-unit burst (pairs around it {typical:.2f})')
    before = not any(time - .5 * beat <= o['time'] < time - .01 for o in heads)
    after = not any(time + .01 < o['time'] <= time + .5 * beat for o in heads)
    reach = max(approach(paths[hand], times[hand].index(note['time']))
                for note in hits for hand in (('left', 'right') if note['hand'] == 'both' else (note['hand'],))
                if hand in paths and note['time'] in times[hand])
    room = ', '.join(label for label, open_ in (('space before', before), ('space after', after)) if open_)
    shape = '; '.join(reasons) if reasons else (
        f'reads like its neighbours: |y| {max(abs(n["y"]) for n in hits):.2f}, '
        f'spread {spread if spread is not None else 0:.2f} vs {typical:.2f}')
    where = ', '.join(f'{n["hand"]} ({n["x"]:+.2f}, {n["y"]:+.2f})' for n in hits)
    return bool(reasons), f'{where} at {time:.3f}s: {shape}; reach {reach:.2f}' + (f'; {room}' if room else '')


def review(notes, peaks, beat, waivers=(), start=0.0, stop=math.inf, label='peak'):
    """Print one line per required peak. Return the unmatched, unwaived peak times."""
    failures = []
    for peak in peaks:
        if not start <= peak['time'] < stop:
            continue
        waiver = next((w for w in waivers if abs(w['time'] - peak['time']) <= .1), None)
        matched, why = assess(notes, peak['time'], beat)
        state = 'ok' if matched else 'waived' if waiver else 'FAIL'
        if waiver and not str(waiver.get('reason', '')).strip():
            raise ValueError(f'peakWaivers entry at {waiver["time"]} needs a reason')
        detail = f'{why}' + (f' | waived: {waiver["reason"]}' if waiver and not matched else '')
        print(f'  {state:6s} {label} {peak["time"]:8.3f}s (score {peak["score"]:5.2f}, '
              f'{peak["before"]:.2f} of its level before) | {detail}')
        if state == 'FAIL':
            failures.append(peak['time'])
    return failures


def chart_span(notes):
    start = min(note['time'] for note in notes)
    stop = max(note['rail'][-1][0] if note.get('rail') else note['time'] for note in notes)
    return start, stop


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('id')
    parser.add_argument('--all', action='store_true', help='List every candidate, strongest first.')
    args = parser.parse_args()
    track = manifest_track(args.id)
    peaks = candidates(args.id, track)
    if args.all:
        shown = peaks
    else:
        source = DATA / 'dance' / f'{args.id}.json'
        notes = json.loads(source.read_text(encoding='utf-8'))['notes'] if source.exists() else []
        start, stop = chart_span(notes) if notes else (0, track['durationSeconds'])
        shown = required(peaks, start, stop)
    for peak in shown:
        print(f'{peak["time"]:8.3f}s  score {peak["score"]:5.2f}  level {peak["level"]:.2f}  '
              f'before {peak["before"]:.2f}  contrast {peak["contrast"]:.2f}')


if __name__ == '__main__':
    main()
