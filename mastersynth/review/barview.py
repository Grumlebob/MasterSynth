"""Moves, accents, walls and rendered targets bar by bar: python -m mastersynth barview <id> <first bar> <last bar>

Each target prints as <beat><hand>(x,y), with hand L, R or Y (a yellow two-hand target) and r for a rail.
"""
import argparse
import contextlib
import io
import json

from mastersynth.build import build_dance
from mastersynth.recraft.recraft import start
from mastersynth.shared.paths import DATA
from mastersynth.shared.tracks import manifest_track


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('id')
    parser.add_argument('first', type=int)
    parser.add_argument('last', type=int)
    args = parser.parse_args()
    first, last = args.first, args.last
    timeline = json.loads((DATA / 'dance' / f'{args.id}.timeline.json').read_text(encoding='utf-8-sig'))
    beat = 60 / timeline['bpm']
    for entry in timeline['moves']:
        if first - 1 <= start(entry) / 4 < last + 1:
            print('  move', entry['bar'], entry.get('beat', 1), entry['move'], 'x%d' % entry.get('repeat', 1),
                  'mirror' if entry.get('mirror') else '', 'walls' if entry.get('walls') else '', entry.get('skip', ''))
    for accent in timeline.get('accents', []):
        if first <= accent['bar'] <= last:
            print('  accent', accent['bar'], accent.get('beat'), accent['hand'], accent['gx'], accent['gy'],
                  'peak' if accent.get('peak') else '', 'tap' if accent.get('tap') else '',
                  'rail' if accent.get('rail') else '')
    with contextlib.redirect_stdout(io.StringIO()):
        source = build_dance.render_source(args.id, timeline, manifest_track(args.id))[0]
    low = timeline['anchor'] + first * 4 * beat
    high = timeline['anchor'] + (last + 1) * 4 * beat
    walls = [(round((wall['time'] - timeline['anchor']) / beat / 4, 2), wall['side'])
             for wall in source['walls'] if low <= wall['time'] < high]
    crouches = [round(crouch['time'], 2) for crouch in source.get('crouches', []) if low <= crouch['time'] < high]
    print('  walls', walls, 'crouches', crouches)
    rows = {}
    for note in source['notes']:
        position = (note['time'] - timeline['anchor']) / beat
        if first * 4 <= position < (last + 1) * 4:
            hand = 'Y' if note['hand'] == 'both' else note['hand'][0].upper()
            rows.setdefault(int(position // 4), []).append(
                (round(position % 4 + 1, 2), hand, round(note['x'], 2), round(note['y'], 2), 'r' if note.get('rail') else ''))
    for bar in sorted(rows):
        print(f'  bar {bar}:', ' '.join(f'{b}{h}({x:+.1f},{y:+.1f}){r}' for b, h, x, y, r in sorted(rows[bar])))


if __name__ == '__main__':
    main()
