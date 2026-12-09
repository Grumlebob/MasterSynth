"""Compare cover-related fields and zip entries of .synth packages.

usage: coverinfo.py package.synth [...]
"""
import json
import struct
import sys
import zipfile

import pyzipper

PASSWORD = __import__('zip_key').ZIP_PASSWORD


def image_size(data):
    if data[:8] == b'\x89PNG\r\n\x1a\n':
        width, height = struct.unpack('>II', data[16:24])
        return f'PNG {width}x{height}'
    if data[:2] == b'\xff\xd8':
        return 'JPEG'
    return f'unknown {data[:8]!r}'


for path in sys.argv[1:]:
    print('==', path.replace('\\', '/').split('/')[-1])
    with zipfile.ZipFile(path) as plain:
        for info in plain.infolist():
            print(f'   entry {info.filename:40s} size {info.file_size:9d} compress {info.compress_type} '
                  f'attr {info.external_attr:#x} flags {info.flag_bits:#x}')
    with pyzipper.AESZipFile(path) as archive:
        archive.setpassword(PASSWORD)
        names = archive.namelist()
        meta = json.loads(archive.read('beatmap.meta.bin'))
        art = meta.get('Artwork')
        print('   meta keys', [k for k in meta if 'rt' in k.lower() or 'cover' in k.lower() or k in ('Name', 'Author', 'Beatmapper', 'EditorVersion')])
        print('   Artwork', repr(art), 'ArtworkBytes', len(meta.get('ArtworkBytes') or '') , 'chars')
        if art and art in names:
            data = archive.read(art)
            print('   art entry', image_size(data), len(data), 'bytes')
        for name in names:
            if name.endswith('.json') and name != 'beatmap.meta.bin':
                try:
                    data = json.loads(archive.read(name))
                    print('  ', name, {k: v for k, v in data.items() if k in ('coverImage', 'audioFile', 'name', 'artist', 'mapper')})
                except Exception as error:
                    print('  ', name, 'unreadable', error)
        print('   EditorVersion', meta.get('EditorVersion'), 'Beatmapper', meta.get('Beatmapper'))
