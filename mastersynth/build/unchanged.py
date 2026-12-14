"""Prove a code change leaves the charts alone: python -m mastersynth unchanged [ids...]

Rebuilds each song (all of them by default) into a temporary folder and compares the result with what is published:
the preview chart with data/dance/<id>.json, and the package with the one in Songs/, entry by entry (name, zip
attributes and contents). Only the save time in beatmap.meta.bin may differ. A variant timeline,
data/dance/<id>-<name>.timeline.json, is compared with the song's package named "(<NAME> Master)", such as Too Easy's
"(V2 Master)". Exits with 1 when anything differs or fails to build.
"""
import argparse
import contextlib
import hashlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pyzipper

from mastersynth.build import build_dance
from mastersynth.shared.paths import DATA, ROOT
from mastersynth.shared.tracks import manifest_track, tracks
from mastersynth.shared.zip_password import ZIP_PASSWORD


def contents(package):
    """Each entry's name, zip attributes and SHA-256, leaving out the save time in beatmap.meta.bin."""
    entries = []
    with pyzipper.AESZipFile(package) as archive:
        archive.setpassword(ZIP_PASSWORD)
        for info in archive.infolist():
            data = archive.read(info.filename)
            if info.filename == 'beatmap.meta.bin':
                meta = json.loads(data)
                meta.pop('ModifiedTime', None)
                data = json.dumps(meta, sort_keys=True).encode()
            entries.append((info.filename, info.external_attr, hashlib.sha256(data).hexdigest()))
    return entries


def charts(track):
    """(timeline stem, variant, published package) for the song and each of its variants."""
    video_id = track['videoId']
    yield video_id, None, ROOT / track['output']
    for path in sorted((DATA / 'dance').glob(f'{video_id}-*.timeline.json')):
        stem = path.name.removesuffix('.timeline.json')
        variant = stem.removeprefix(f'{video_id}-')
        yield stem, variant, ROOT / track['output'].replace(' (Master).synth', f' ({variant.upper()} Master).synth')


def same_text(path):
    return path.read_bytes().replace(b'\r\n', b'\n')  # a checkout may turn LF into CRLF


def differences(track, stem, variant, published, scratch):
    """What differs between a fresh build of one timeline and its published preview chart and package."""
    timeline = json.loads((DATA / 'dance' / f'{stem}.timeline.json').read_text(encoding='utf-8-sig'))
    title = timeline.get('title', f"{track['title']} ({variant})") if variant else None  # as build --variant names it
    folder = Path(scratch) / stem
    folder.mkdir()
    package, preview = folder / published.name, folder / 'chart.json'
    with contextlib.redirect_stdout(io.StringIO()):
        build_dance.build(track['videoId'], timeline, track, package, title=title, source_path=preview)
    found = []
    current = DATA / 'dance' / f'{stem}.json'
    if not current.exists() or same_text(preview) != same_text(current):
        found.append('preview chart')
    if not published.exists():
        found.append('no published package')
    elif contents(package) != contents(published):
        found.append('package')
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('ids', nargs='*', help='video ids (default: every song in data/timing.json)')
    args = parser.parse_args()
    songs = [manifest_track(video_id) for video_id in args.ids] if args.ids else tracks()
    checked = changed = 0
    with TemporaryDirectory(prefix='mastersynth-unchanged-') as scratch:
        for track in songs:
            for stem, variant, published in charts(track):
                try:
                    found = differences(track, stem, variant, published, scratch)
                except (SystemExit, OSError, KeyError, TypeError, ValueError, RuntimeError) as error:
                    found = [f'build failed: {error}']
                checked += 1
                changed += bool(found)
                print(f'{"differs" if found else "same   "}  {stem:<15} {published.name}'
                      + (f'  ({", ".join(found)})' if found else ''))
    print(f'{checked - changed} of {checked} unchanged')
    raise SystemExit(1 if changed else 0)


if __name__ == '__main__':
    main()
