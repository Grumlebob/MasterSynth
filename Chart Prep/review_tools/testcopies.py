"""Re-encode only track.data.json in a copy of a known headset package."""

import argparse
import copy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import pyzipper

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pack_synth


def utf16_copy(control, output):
    if control.resolve() == output.resolve():
        raise ValueError('Choose a separate path for the UTF-16 test package.')
    if output.resolve().is_relative_to(Path(__file__).resolve().parents[2] / 'Songs'):
        raise ValueError('Write the test package outside Songs/.')
    with TemporaryDirectory(dir=output.parent) as scratch:
        candidate = Path(scratch) / output.name
        with pyzipper.AESZipFile(control) as source:
            source.setpassword(pack_synth.ZIP_PASSWORD)
            metadata = source.read('track.data.json')
            fields = json.loads(metadata)
            if metadata.startswith((b'\xff\xfe', b'\xfe\xff')) or fields.get('mapper') != pack_synth.MAPPER:
                raise ValueError('Use the UTF-8 control package with Grumbo in track.data.json.')
            with pyzipper.AESZipFile(candidate, 'w', encryption=pyzipper.WZ_AES) as archive:
                archive.setpassword(pack_synth.ZIP_PASSWORD)
                for entry in source.infolist():
                    payload = source.read(entry)
                    if entry.filename == 'track.data.json':
                        payload = json.dumps(fields, ensure_ascii=False, indent=4).encode('utf-16')
                    archive.writestr(copy.copy(entry), payload)
            pack_synth.verify(candidate, compatible=True)
            with pyzipper.AESZipFile(candidate) as trial:
                trial.setpassword(pack_synth.ZIP_PASSWORD)
                if json.loads(trial.read('track.data.json')) != fields or any(
                        trial.read(name) != source.read(name) for name in source.namelist()
                        if name != 'track.data.json'):
                    raise ValueError('The test package changed more than the track metadata encoding.')
        candidate.replace(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('control', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    utf16_copy(args.control, args.output)


if __name__ == '__main__':
    main()
