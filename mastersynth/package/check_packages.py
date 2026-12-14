"""Check every package in Songs/: python -m mastersynth check-packages

Each .synth must hold, in order, beatmap.meta.bin, track.data.json, the song-named cover and the song-named
Ogg; the cover and Ogg carry the 0x81B60000 file attributes; the mapper is Grumbo; only Master is populated.
The headset showed no art in the song list until the cover was named after the song like the Ogg.
"""
import json
import sys
import zipfile

import pyzipper

from mastersynth.package.pack_synth import MAPPER
from mastersynth.shared.paths import SONGS
from mastersynth.shared.zip_password import ZIP_PASSWORD

FILE_ATTRIBUTES = 0x81B60000


def problems(package):
    with zipfile.ZipFile(package) as archive:
        entries = [(info.filename, info.external_attr) for info in archive.infolist()]
    with pyzipper.AESZipFile(package) as archive:
        archive.setpassword(ZIP_PASSWORD)
        meta = json.loads(archive.read('beatmap.meta.bin'))
    audio, cover = meta['AudioName'], meta['Artwork']
    attributes = dict(entries)
    found = []
    if [name for name, _ in entries] != ['beatmap.meta.bin', 'track.data.json', cover, audio]:
        found.append(f'entries {[name for name, _ in entries]}')
    if cover != audio[:-4] + '.png':
        found.append(f'cover {cover!r}')
    for name in (cover, audio):
        if attributes.get(name) != FILE_ATTRIBUTES:
            found.append(f'{name} attributes {hex(attributes.get(name, 0))}')
    if meta.get('Beatmapper') != MAPPER:
        found.append(f"mapper {meta.get('Beatmapper')!r}")
    populated = [d for d in ('Easy', 'Normal', 'Hard', 'Expert', 'Master') if meta['Track'].get(d)]
    if populated != ['Master']:
        found.append(f'difficulties {populated}')
    return found


def main():
    bad = 0
    for package in sorted(SONGS.glob('*.synth')):
        found = problems(package)
        bad += bool(found)
        print(('BAD ' if found else 'ok  ') + package.name[:58], '; '.join(found))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
