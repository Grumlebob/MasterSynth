"""Verify exported audio and chart data, then inspect active hand paths."""

import argparse
from bisect import bisect_right
from collections import Counter
import json
import math
from pathlib import Path
import subprocess

import pyzipper

from audio_grid import PREP, ROOT, checked_audio, ffmpeg, tracks
from pack_synth import ZIP_PASSWORD, editor_offset, make_chart, verify


def points(note):
    return [(note['time'], note['x'], note['y']), *note.get('rail', [])]


def interpolate(path, seconds):
    if seconds <= path[0][0]:
        return path[0][1:]
    if seconds >= path[-1][0]:
        return path[-1][1:]
    index = bisect_right(path, seconds, key=lambda point: point[0])
    start, end = path[index-1], path[index]
    ratio = (seconds-start[0]) / (end[0]-start[0])
    return [a + (b-a)*ratio for a, b in zip(start[1:], end[1:])]


def crouch_clearance(notes, crouches, window=.15):
    """Find contacts above centre during an overhead wall, including the middle of a rail."""
    paths = [(note['hand'], points(note)) for note in notes]
    for wall in crouches:
        seconds = wall['time'] if isinstance(wall, dict) else wall
        for hand, path in paths:
            start = max(path[0][0], seconds - window)
            end = min(path[-1][0], seconds + window)
            if end < start:
                continue
            samples = [interpolate(path, start)[1], interpolate(path, end)[1]]
            samples.extend(y for time, _, y in path if start < time < end)
            height = max(samples)
            if height > .01:
                yield hand, seconds, height


def closest(left, right, start, end):
    times = sorted({start, end, *(point[0] for path in (left, right) for point in path
                                 if start < point[0] < end)})
    offsets = []
    for seconds in times:
        lx, ly = interpolate(left, seconds)
        rx, ry = interpolate(right, seconds)
        offsets.append((lx-rx, ly-ry))
    minimum = min(math.hypot(*offset) for offset in offsets)
    for (x, y), (next_x, next_y) in zip(offsets, offsets[1:]):
        dx, dy = next_x-x, next_y-y
        if dx or dy:
            part = max(0, min(1, -(x*dx+y*dy)/(dx*dx+dy*dy)))
            minimum = min(minimum, math.hypot(x+dx*part, y+dy*part))
    return minimum


def active_pairs(left_paths, right_paths, tolerance):
    """Yield paths with overlapping contact times, optionally allowing a short near miss."""
    cursor = 0
    for left in left_paths:
        while cursor < len(right_paths) and right_paths[cursor][-1][0] < left[0][0] - tolerance:
            cursor += 1
        for index in range(cursor, len(right_paths)):
            right = right_paths[index]
            if right[0][0] > left[-1][0] + tolerance:
                break
            if left is not right:
                yield left, right, max(left[0][0], right[0][0]), min(left[-1][0], right[-1][0])


def opposing_rail_flags(rails, opposite_taps, direction):
    """Highlight repeated hits made with the arms held across one another."""
    tap_times = [path[0][0] for path in opposite_taps]
    for rail in rails:
        first = bisect_right(tap_times, rail[0][0] - .000001)
        stop = bisect_right(tap_times, rail[-1][0] + .000001)
        crossed = []
        for tap in opposite_taps[first:stop]:
            time, tap_x, _ = tap[0]
            rail_x, _ = interpolate(rail, time)
            separation = direction * (rail_x - tap_x)
            if direction * rail_x >= .15 and separation >= .34:
                crossed.append(separation)
        if len(crossed) >= 2 and stop - first >= 3:
            yield 'opposing rail and repeated hits', rail[0][0], max(crossed)


# Calibrated on 26 reference charts (2026-12-09). The earlier 2.9 and 3.2 units/s limits flagged 18% of
# their steps and most of their rails, so they pushed every chart toward small, slow moves. Dragostea's
# steps stay under 5.0 units/s and the favourites' rails reach 6.2 at the 99th percentile.
REACH_SPEED = 4.6   # same-hand step, units/s; matches dance_moves.check_sequence
RAIL_SPEED = 5.5    # between consecutive rail points, units/s
TOP = .69           # grid row 5 (0.68) is the overhead accent row; Dragostea uses it


def movement(chart):
    """Return heuristic movement flags with a timestamp and measurable reason."""
    warnings = []
    hand_paths = {hand: [] for hand in ('left', 'right')}
    for note in chart['notes']:
        path = points(note)
        if note['hand'] in hand_paths:
            hand_paths[note['hand']].append(path)
        elif note['hand'] == 'both':
            for path_list in hand_paths.values():
                path_list.append(path)
        for seconds, x, y in path:
            if not -.82 <= x <= .82 or not -.58 <= y <= TOP:
                warnings.append(('reach envelope', seconds, max(abs(x), abs(y))))
                break
        for first, second in zip(path, path[1:]):
            gap = second[0]-first[0]
            speed = math.dist(first[1:], second[1:])/max(gap, .001)
            if gap <= 0 or speed > RAIL_SPEED:
                warnings.append((f"{note['hand']} rail speed", note['time'], speed))
                break

    for hand, paths in hand_paths.items():
        paths.sort(key=lambda path: path[0][0])
        for first, second in zip(paths, paths[1:]):
            seconds, x, y = second[0]
            tail, previous_x, previous_y = first[-1]
            gap = seconds-tail
            distance = math.hypot(x-previous_x, y-previous_y)
            if gap < .095:
                warnings.append((f'{hand} retrigger', seconds, gap))
            if gap <= 0 or distance > max(.33, gap*REACH_SPEED):
                warnings.append((f'{hand} fast reach', seconds, distance/max(gap, .001)))

    left_paths, right_paths = hand_paths.values()
    for left, right, start, end in active_pairs(left_paths, right_paths, .04):
        if start <= end:
            times = {start, end, *(time for path in (left, right) for time, *_ in path if start < time < end)}
            width, time = max((interpolate(left, t)[0] - interpolate(right, t)[0], t) for t in times)
            if width > .42:
                warnings.append(('wide crossed hands', time, width))
        else:
            start = end = (end + start) / 2
        distance = closest(left, right, start, end)
        if distance < .215:
            warnings.append(('close active hands', start, distance))

    warnings.extend(opposing_rail_flags([p for p in left_paths if len(p) > 1],
                                        [p for p in right_paths if len(p) == 1], 1))
    warnings.extend(opposing_rail_flags([p for p in right_paths if len(p) > 1],
                                        [p for p in left_paths if len(p) == 1], -1))
    warnings.extend((f'{hand} above crouch wall', time, height)
                    for hand, time, height in crouch_clearance(chart['notes'], chart.get('crouches', [])))

    for wall in chart.get('walls', []):
        seconds = wall['time']
        direction = 1 if wall['side'] == 'left' else -1
        for paths in hand_paths.values():
            for path in paths:
                start = max(path[0][0], seconds-.10)
                end = min(path[-1][0], seconds+.10)
                if end < start:
                    continue
                x_positions = [interpolate(path, start)[0], interpolate(path, end)[0]]
                x_positions.extend(x for time, x, _ in path if start < time < end)
                clearance = min(direction*x for x in x_positions)
                if clearance < .06:
                    warnings.append(('wall clearance', seconds, clearance))
    return warnings


def dance_counts(notes):
    pairs = {}
    cross = 0
    colored = 0
    for note in notes:
        hand = note['hand']
        if hand not in ('left', 'right'):
            continue
        colored += 1
        cross += note['x'] > .12 if hand == 'left' else note['x'] < -.12
        pairs.setdefault(note['time'], {})[hand] = note['x']
    swaps = sum(pair['left'] - pair['right'] > .10 for pair in pairs.values() if len(pair) == 2)
    return cross / max(colored, 1), swaps


def check_package(track, chart):
    audio = checked_audio(track)
    path = ROOT / track['output']
    verify(path, track['sha256'], production=True)
    with pyzipper.AESZipFile(path) as archive:
        archive.setpassword(ZIP_PASSWORD)
        packed_chart = json.loads(archive.read('beatmap.meta.bin'))
        if not all(member.flag_bits & 1 and member.wz_aes_strength == 3 for member in archive.infolist()):
            raise ValueError(f'Unexpected member encryption in {path.name}.')
        expected, _ = make_chart(chart, audio.read_bytes(), archive.read(packed_chart['Artwork']))
    expected.pop('ModifiedTime')
    packed_chart.pop('ModifiedTime')
    packed_chart['Offset'] = editor_offset(packed_chart['Offset'], packed_chart['BPM'])
    if packed_chart != expected:
        raise ValueError(f'Packaged chart differs from editable chart: {path.name}')
    subprocess.run([ffmpeg(), '-hide_banner', '-loglevel', 'error', '-xerror', '-i', str(audio),
                    '-map', '0:a:0', '-f', 'null', '-'], check=True)


def report_movement(chart, label, details):
    warnings = sorted(movement(chart), key=lambda flag: flag[1])
    start = min(note['time'] for note in chart['notes'])
    finish = max(points(note)[-1][0] for note in chart['notes'])
    density = len(chart['notes']) / max(finish - start, .001)
    cross, swaps = dance_counts(chart['notes'])
    print(f'{label} {start:.3f}–{finish:.3f}s | {density:.2f} targets/s | '
          f'{cross:.0%} across body, {swaps} reversed pairs | '
          f'{dict(Counter(flag[0] for flag in warnings)) or "clear"}')
    if details:
        for reason, seconds, value in warnings:
            print(f'  {seconds:8.3f}s {reason:<30} {value:7.3f}')
    return len(warnings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ids', nargs='*')
    parser.add_argument('--source-only', action='store_true')
    parser.add_argument('--details', action='store_true', help='Print each movement flag.')
    parser.add_argument('--package', type=Path, help='Audit movement on the exported ticks of one .synth file.')
    args = parser.parse_args()
    if args.package:
        if args.ids or args.source_only:
            parser.error('--package is a separate input mode')
        from dance_metrics import load_synth

        chart = load_synth(args.package)
        chart['walls'] = [{'time': wall['time'], 'side': ('right', 'left')[wall['type']]}
                          for wall in chart['walls'] if wall['type'] in (0, 1)]
        count = report_movement(chart, args.package.name, args.details)
        if count:
            parser.exit(1, f'{count} movement flags.\n')
        return
    count = 0
    for track in tracks(args.ids):
        video_id = track['videoId']
        if not args.ids and not args.source_only and not (ROOT / track['output']).is_file():
            continue
        source = PREP / 'dance' / f'{video_id}.json'
        if not source.is_file():
            source = PREP / 'charts' / f'{video_id}.json'
        chart = json.loads(source.read_text(encoding='utf-8-sig'))
        if not args.source_only:
            check_package(track, chart)
        count += report_movement(chart, video_id, args.details)
    if count:
        parser.exit(1, f'{count} movement flags.\n')


if __name__ == '__main__':
    main()
