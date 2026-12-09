"""Compare the structure of two .synth packages (for "file does not open in the game" triage).

    python "Chart Prep/synth_diff.py" "Songs/Sebastian Gampl - Under Control (Master).synth" "<other>.synth"

The first file should be one the game is known to open. Values that always differ between songs
(times, positions, titles) are not compared; key sets, value types and the kinds of objects are.
Exit code 1 when a structural difference is found.
"""

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pyzipper  # noqa: E402
from pack_synth import ZIP_PASSWORD  # noqa: E402


def shape(value):
    if isinstance(value, dict):
        return {k: shape(v) for k, v in sorted(value.items())}
    if isinstance(value, list):
        return f'list[{shape(value[0]) if value else ""}]'
    return kind(value)


def kind(value):
    # JSON has one number type: 96 and 130.128 are both fine for BPM, 0 and 0.0 for a position.
    return 'number' if isinstance(value, (int, float)) and not isinstance(value, bool) else type(value).__name__


def summary(path):
    with pyzipper.AESZipFile(path) as archive:
        archive.setpassword(ZIP_PASSWORD)
        members = [(i.filename.rsplit('.', 1)[-1] if i.filename not in ('beatmap.meta.bin', 'track.data.json', 'cover.png')
                    else i.filename, i.compress_type) for i in archive.infolist()]
        meta = json.loads(archive.read('beatmap.meta.bin'))
        data = json.loads(archive.read('track.data.json'))
        ogg_attr = archive.getinfo(meta['AudioName']).external_attr
    master = meta['Track']['Master']
    notes = [n for group in master.values() for n in group]
    out = {
        'archive members (name or extension, compression)': sorted(members),
        'Ogg ZIP external attributes': f'0x{ogg_attr:08X}',
        'beatmap.meta.bin top-level keys and types': {k: kind(v) for k, v in sorted(meta.items())},
        'beatmap.meta.bin key ORDER (every file known to open uses the editor order)': list(meta),
        'track.data.json keys and types': {k: kind(v) for k, v in sorted(data.items())},
        'track.data.json key ORDER (every file known to open uses the editor order)': list(data),
        'supportedDifficulties': data.get('supportedDifficulties'),
        'difficulties with targets': sorted(d for d, t in meta['Track'].items() if t),
        'Track tick keys are integers': all(k.isdecimal() for k in master),
        'note keys and types (rail note)': shape(next((n for n in notes if n.get('Segments')), notes[0])),
        'note keys and types (plain note)': shape(next((n for n in notes if not n.get('Segments')), notes[0])),
        'note Type values used': sorted({n['Type'] for n in notes}),
        'Segments value for notes without a rail': sorted({repr(n['Segments']) for n in notes if not n.get('Segments')}),
        'slide keys and types': shape((meta['Slides']['Master'] or [{}])[0]),
        'slideType values used': sorted({s['slideType'] for s in meta['Slides']['Master'] or []}),
        'crouch keys and types': shape((meta['Crouchs']['Master'] or [{}])[0]),
        'Lights/Effects/Bookmarks element types': [shape((meta['Lights']['Master'] or [0])[0]),
                                                  shape((meta['Effects']['Master'] or [0])[0]),
                                                  shape((meta['Bookmarks']['BookmarksList'] or [{}])[0])],
        'AudioName is song-specific': meta['AudioName'] != 'song.ogg',
    }
    counts = {'targets': len(notes), 'rails': sum(bool(n.get('Segments')) for n in notes),
              'walls': len(meta['Slides']['Master'] or []), 'crouch walls': len(meta['Crouchs']['Master'] or []),
              'title': meta['Name'], 'mapper': meta.get('Beatmapper'), 'editor version': meta.get('EditorVersion')}
    return out, counts


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    known, other = (summary(Path(p)) for p in sys.argv[1:])
    differences = 0
    for key in known[0]:
        a, b = known[0][key], other[0][key]
        same = a == b
        # An empty list in one file carries no type information; do not count it as a difference.
        if not same and key in ('slide keys and types', 'crouch keys and types', 'slideType values used') and (a in ({}, []) or b in ({}, [])):
            same = True
        differences += not same
        print(f'{"SAME" if same else "DIFF"}  {key}')
        if not same:
            print(f'        known-good: {a}\n        other:      {b}')
    print('\nFor information (not structural):')
    for key in known[1]:
        print(f'  {key:15s} known-good: {known[1][key]!s:40.40s}  other: {other[1][key]}')
    raise SystemExit(1 if differences else 0)


if __name__ == '__main__':
    main()
