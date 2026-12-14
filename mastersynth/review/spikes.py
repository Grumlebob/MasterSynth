"""The seconds of a song that ask the most above its own usual level: python -m mastersynth spikes <id>

Samples both hand paths every 10 ms and scores each second by hand travel, direction reversals, peak hand
speed and how far the arms cross, each against the song's own median. Prints the six highest spots, at least
2 s apart, with the moves and accents around them. Use it to find the hardest passages before a headset round.
"""
import argparse
import contextlib
import io
import json

import numpy as np

from mastersynth.build import build_dance
from mastersynth.recraft.recraft import length, start
from mastersynth.shared.paths import DATA
from mastersynth.shared.tracks import manifest_track

STEP = .01  # seconds between samples


def hand_paths(notes):
    """Per hand, the (time, x, y, is_head) points of its targets and rails in time order."""
    paths = {}
    for hand in ('left', 'right'):
        own = sorted((n for n in notes if n['hand'] in (hand, 'both', 'either')), key=lambda n: n['time'])
        points = []
        for note in own:
            points.append((note['time'], note['x'], note['y'], True))
            points.extend((t, x, y, False) for t, x, y in note.get('rail') or [] if t > note['time'] + 1e-4)
        clean = []
        for point in points:
            if clean and point[0] - clean[-1][0] < 1e-3:
                if point[3]:
                    clean[-1] = point
                continue
            clean.append(point)
        paths[hand] = clean
    return paths


def sample(points, times):
    t = np.array([p[0] for p in points])
    return np.interp(times, t, [p[1] for p in points]), np.interp(times, t, [p[2] for p in points])


def reversals(x, y):
    """1 where either coordinate's velocity changes sign while the hand moves faster than 1 unit/s."""
    marks = np.zeros_like(x)
    for velocity in (np.gradient(x, STEP), np.gradient(y, STEP)):
        signs = np.sign(np.where(np.abs(velocity) > 1.0, velocity, 0))
        moving = np.nonzero(signs)[0]
        marks[moving[1:][signs[moving[1:]] != signs[moving[:-1]]]] = 1
    return marks


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('id')
    args = parser.parse_args()
    timeline = json.loads((DATA / 'dance' / f'{args.id}.timeline.json').read_text(encoding='utf-8-sig'))
    with contextlib.redirect_stdout(io.StringIO()):
        source = build_dance.render_source(args.id, timeline, manifest_track(args.id))[0]
    paths = hand_paths([{**note, 'rail': note.get('rail') or []} for note in source['notes']])
    low = max(paths['left'][0][0], paths['right'][0][0])
    high = min(paths['left'][-1][0], paths['right'][-1][0])
    times = np.arange(low, high, STEP)
    lx, ly = sample(paths['left'], times)
    rx, ry = sample(paths['right'], times)
    left_speed = np.hypot(np.gradient(lx, STEP), np.gradient(ly, STEP))
    right_speed = np.hypot(np.gradient(rx, STEP), np.gradient(ry, STEP))
    window = int(1.0 / STEP)
    kernel = np.ones(window)
    travel = np.convolve((left_speed + right_speed) * STEP, kernel, 'same')
    turns = np.convolve(reversals(lx, ly) + reversals(rx, ry), kernel, 'same')
    peak = np.maximum.reduce([np.convolve(left_speed, np.ones(10) / 10, 'same'),
                              np.convolve(right_speed, np.ones(10) / 10, 'same')])
    peak_window = np.array([peak[max(0, i - window // 2): i + window // 2].max() for i in range(len(peak))])
    cross = np.convolve(np.where(lx - rx > 0, lx - rx, 0), kernel / window, 'same')

    def scaled(values):
        return (values - np.median(values)) / (np.percentile(values, 90) - np.median(values) + 1e-6)

    score = np.maximum.reduce([scaled(travel), scaled(turns), scaled(peak_window), cross / .25])
    beat = 60 / timeline['bpm']
    picked = []
    for i in np.argsort(score)[::-1]:
        if len(picked) >= 6:
            break
        if all(abs(times[i] - times[j]) > 2 for j in picked):
            picked.append(i)
    print(f'{args.id}: medians travel {np.median(travel):.2f} u/s, reversals {np.median(turns):.1f}/s, '
          f'peak speed {np.median(peak_window):.2f}')
    for i in picked:
        seconds = times[i]
        position = (seconds - timeline['anchor']) / beat
        moves = [entry['move'] + (' x%d' % entry['repeat'] if entry.get('repeat', 1) > 1 else '')
                 + (' mirror' if entry.get('mirror') else '')
                 for entry in timeline['moves']
                 if start(entry) - .01 <= position + 2 and start(entry) + length(entry) > position - 2]
        accents = sum(1 for accent in timeline.get('accents', []) if abs(start(accent) - position) < 2)
        print(f"  {int(seconds // 60)}:{seconds % 60:05.2f} bar {position / 4:6.2f}  score {score[i]:4.1f}  "
              f"travel {travel[i]:.2f} reversals {turns[i]:.0f} peak {peak_window[i]:.2f} cross {cross[i]:.2f} | "
              f"{', '.join(moves)} | accents {accents}")


if __name__ == '__main__':
    main()
