"""Check every Songs/ package: entry order, Ogg and cover attributes, song-named cover, mapper."""
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import pyzipper  # noqa: E402
import pack_synth  # noqa: E402

bad = 0
for package in sorted(Path(r'C:/Users/jgrum/Documents/Programming/synth/Songs').glob('*.synth')):
    with zipfile.ZipFile(package) as archive:
        entries = [(i.filename, hex(i.external_attr)) for i in archive.infolist()]
    with pyzipper.AESZipFile(package) as archive:
        archive.setpassword(pack_synth.ZIP_PASSWORD)
        meta = json.loads(archive.read('beatmap.meta.bin'))
    audio, cover = meta['AudioName'], meta['Artwork']
    attrs = dict(entries)
    problems = []
    if [name for name, _ in entries] != ['beatmap.meta.bin', 'track.data.json', cover, audio]:
        problems.append(f'entries {entries}')
    if cover != audio[:-4] + '.png':
        problems.append(f'cover {cover!r}')
    for name in (cover, audio):
        if attrs.get(name) != hex(0x81B60000):
            problems.append(f'{name} attr {attrs.get(name)}')
    if meta.get('Beatmapper') != 'Grumbo':
        problems.append(f"mapper {meta.get('Beatmapper')!r}")
    populated = [d for d in ('Easy', 'Normal', 'Hard', 'Expert', 'Master') if meta['Track'].get(d)]
    if populated != ['Master']:
        problems.append(f'difficulties {populated}')
    bad += bool(problems)
    print(('BAD ' if problems else 'ok  ') + package.name[:58], '; '.join(problems))
sys.exit(1 if bad else 0)
