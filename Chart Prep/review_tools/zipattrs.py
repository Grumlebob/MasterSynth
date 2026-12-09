"""Compare zip entry names, order, compression and external attributes of each new Songs/ package with its backup."""
import sys
import zipfile
from pathlib import Path

SONGS = Path(r'C:/Users/jgrum/Documents/Programming/synth/Songs')
BACKUP = Path(r'C:/Users/jgrum/AppData/Local/Temp/claude/s/899236395428/scratchpad/pre-recraft/Songs')


def layout(path):
    with zipfile.ZipFile(path) as archive:
        return [(i.filename, i.compress_type, hex(i.external_attr), i.create_system) for i in archive.infolist()]


bad = 0
for old in sorted(BACKUP.glob('*.synth')):
    new = SONGS / old.name
    if not new.exists():
        print(f'MISSING {old.name}')
        bad += 1
        continue
    a, b = layout(old), layout(new)
    ogg = [entry for entry in b if entry[0].endswith('.ogg')]
    same = a == b
    print(f'{"same " if same else "DIFF "} {old.name[:60]:60s} ogg {ogg[0][2] if ogg else "none"}'
          f'{"" if new.read_bytes() != old.read_bytes() else "  (bytes unchanged)"}')
    if not same:
        bad += 1
        print('   before', a)
        print('   after ', b)
sys.exit(1 if bad else 0)
