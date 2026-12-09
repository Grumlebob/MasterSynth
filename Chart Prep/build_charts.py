"""Expand the earlier batch scores into editable charts. Package only when given an output folder."""

import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
from tempfile import NamedTemporaryFile

from audio_grid import AudioGrid, PREP, checked_audio, tracks
from pack_synth import pack


def beat_number(value):
    return float(Fraction(value))


def phrase(text):
    """Parse one gesture per line: beat, hands, positions, optional rail duration and end."""
    for line in text.strip().splitlines():
        beat, hands, *values = line.split()
        beat = beat_number(beat)
        hands = {'L': ('left',), 'R': ('right',), 'P': ('left', 'right'), 'B': ('both',)}[hands]
        count = len(hands) * 2
        positions = [float(value) for value in values[:count]]
        tail = values[count:]
        if len(positions) != count or tail and len(tail) not in (count + 1, count + 2):
            raise ValueError(f'Invalid gesture: {line}')
        end = [float(value) for value in tail[1:count+1]]
        yield beat, hands, positions, beat_number(tail[0]) if tail else 0, end, (
            float(tail[-1]) if len(tail) == count + 2 else 0
        )


def rail_points(start, end, stop, position, target, bend):
    count = max(3, math.ceil((stop-start) / .0375))
    for index in range(1, count+1):
        seconds = start + (stop-start)*index/count
        part = (seconds-start)/(end-start)
        ease = part * part * (3 - 2*part)
        x = position[0] + (target[0] - position[0]) * ease
        y = position[1] + (target[1] - position[1]) * ease + bend * math.sin(math.pi * part) ** 2
        yield [round(seconds, 6), round(x, 4), round(y, 4)]


def expand(track, score, grid):
    bpm = score.get('bpm', track['bpm'])
    anchor = score['anchor']
    beat = 60 / bpm
    phrase_book = {name: list(phrase(rows)) for name, rows in score['phrases'].items()}
    sections = score['sections']
    finish = score['finish']
    notes, bookmarks, briefs = [], [], []

    def add(gestures, start, stop, mirrored=False, width=1, height=0, layer=None):
        def place(x, y):
            return round(x * width * (-1 if mirrored else 1), 4), round(y + height, 4)

        for offset, hands, starts, length, ends, bend in gestures:
            time = start + offset * beat
            if not 0 <= time < stop-.082:
                continue
            natural_end = time + length * beat
            rail_end = min(stop-.055, natural_end)
            if layer and (onset := grid.attack(time, layer, .022)):
                attack = min(stop-.075, max(start-.012, onset[0]))
                time = min(attack, rail_end-.105) if length and rail_end-time >= .12 else attack
            for index, hand in enumerate(hands):
                position = place(*starts[index*2:index*2+2])
                if mirrored and hand != 'both':
                    hand = 'right' if hand == 'left' else 'left'
                note = {'time': round(time, 6), 'hand': hand, 'x': position[0], 'y': position[1]}
                if length and rail_end-time >= .113:
                    target = place(*ends[index*2:index*2+2])
                    note['rail'] = list(rail_points(time, natural_end, rail_end, position, target, bend))
                notes.append(note)

    for index, section in enumerate(sections):
        start, label, pattern_size, sequence, width, height, layer, brief = section
        stop = sections[index+1][0] if index+1 < len(sections) else finish-.18
        bookmarks.append({'time': start, 'name': label})
        briefs.append({'time': start, 'name': label, 'follow': brief})
        if not sequence:
            continue
        variants = sequence.split()
        for block in range(math.ceil((stop-start) / (pattern_size*beat))):
            variant = variants[block % len(variants)]
            mirrored = variant.startswith('~')
            block_start = start + block * pattern_size*beat
            add(phrase_book[variant.lstrip('~')], block_start, min(stop, block_start + pattern_size*beat),
                mirrored, width, height, layer)

    for start, rows in score.get('accents', []):
        add(list(phrase(rows)), start, finish+.085)

    for time, hand in score.get('omissions', []):
        matching = [note for note in notes if note['hand'] == hand and abs(note['time']-time) < .045]
        if len(matching) != 1:
            raise ValueError(f'Expected one {hand} target to omit near {time:.3f}s.')
        notes.remove(matching[0])

    notes.sort(key=lambda note: (note['time'], note['hand']))
    for side in ('left', 'right'):
        hand = [note for note in notes if note['hand'] in (side, 'both')]
        for current, following in zip(hand, hand[1:]):
            if 'rail' not in current:
                continue
            usable = [point for point in current['rail'] if point[0] <= following['time'] - .115]
            if usable and usable[-1][0] - current['time'] >= .113:
                current['rail'] = usable
            else:
                del current['rail']

    bookmarks.extend({'time': seconds, 'name': name} for seconds, name in score.get('marks', []))
    bookmarks.append({'time': finish, 'name': 'Last playable sound'})
    grid_checks = []
    for center, layer, subdivision in score['checks']:
        residual, concentration = grid.phase(center, bpm, anchor, layer, subdivision)
        grid_checks.append({'center': center, 'layer': layer, 'subdivision': subdivision,
                            'phaseMs': round(residual*1000), 'concentration': round(concentration, 2)})

    walls = [{'time': round(time + step*beat/8, 6), 'side': side, 'x': -.067 if side == 'left' else .067}
             for time, side in score.get('walls', []) for step in (0, 1, 2)]
    chart = {
        'title': track['title'], 'artist': track['artist'], 'bpm': bpm, 'offsetMs': round(anchor*1000),
        'explicit': bool(track['explicit']), 'videoId': track['videoId'], 'audioSha256': track['sha256'],
        'bookmarks': sorted(bookmarks, key=lambda mark: mark['time']),
        'sections': briefs, 'gridChecks': grid_checks, 'firstHook': score['replay'],
        'headsetCheck': score['headset'], 'walls': walls, 'lights': score['lights'],
        'effects': score.get('effects', []), 'notes': notes,
    }
    if 'audioName' in track:
        chart['audioName'] = track['audioName']
    return chart


def source_text(chart):
    header = json.dumps({key: value for key, value in chart.items() if key != 'notes'},
                        indent=2, ensure_ascii=False, allow_nan=False)
    rows = ',\n'.join('    ' + json.dumps(note, separators=(',', ':'), allow_nan=False)
                      for note in chart['notes'])
    return header[:-2] + ',\n  "notes": [\n' + rows + '\n  ]\n}\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ids', nargs='*')
    parser.add_argument('--regenerate', action='store_true', help='Replace expanded charts from the scores.')
    destination = parser.add_mutually_exclusive_group()
    destination.add_argument('--source-only', action='store_true', help='Write editable charts (default).')
    destination.add_argument('--output-dir', type=Path, help='Also export packages to this folder.')
    args = parser.parse_args()
    from choreography import SCORES
    from dance_phrases import COMPARISON, revise

    for track in tracks(args.ids):
        video_id = track['videoId']
        if not args.ids and (PREP / 'dance' / f'{video_id}.timeline.json').is_file():
            continue
        audio = checked_audio(track)
        source = PREP / 'charts' / f'{video_id}.json'
        if args.regenerate or not source.exists():
            score = COMPARISON if video_id == 'E2oArmXzPfo' else revise(SCORES[video_id], video_id)
            chart = expand(track, score, AudioGrid(track))
            content = source_text(chart)
            source.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile('w', encoding='utf-8', dir=source.parent, delete=False) as handle:
                temp = Path(handle.name)
                handle.write(content)
            try:
                temp.replace(source)
            finally:
                temp.unlink(missing_ok=True)
        if args.output_dir is not None:
            cover = PREP / 'covers' / f'{video_id}.png'
            output = args.output_dir / Path(track['output']).name
            output.parent.mkdir(parents=True, exist_ok=True)
            pack(source, audio, output, cover if cover.exists() else None)


if __name__ == '__main__':
    main()
