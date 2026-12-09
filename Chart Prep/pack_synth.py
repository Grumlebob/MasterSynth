"""Package a Master chart authored in absolute audio seconds (requires pyzipper)."""

import argparse
import base64
from collections import Counter, defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import struct
from tempfile import NamedTemporaryFile
import time
import unicodedata
import zlib

import pyzipper


DIFFICULTIES = ('Easy', 'Normal', 'Hard', 'Expert', 'Master', 'Custom')
HAND_TYPES = ('right', 'left', 'either', 'both')
TYPE_NAMES = ('RightHanded', 'LeftHanded', 'OneHandSpecial', 'BothHandsSpecial')
# The standard custom-song ZIP password used by the Synth Riders editor.
from zip_key import ZIP_PASSWORD  # noqa: E402  untracked local file: the editor's custom-song zip password
PNG_SIGNATURE = b'\x89PNG\r\n\x1a\n'
OGG_EXTERNAL_ATTR = 0x81B60000
# The song list loads the cover from its archive member, as the game plays the Ogg from its member. Reference
# charts carry Unix file attributes and a song-specific name on both; ours had them only on the Ogg, and their
# covers showed only after a song was selected (2026-12-09). The cover now matches the confirmed Ogg member.
COVER_EXTERNAL_ATTR = OGG_EXTERNAL_ATTR
MAPPER = 'Grumbo'
# Every reference package stores track.data.json as UTF-16 with a byte-order mark and indentation; ours has
# been compact UTF-8. Under test since 2026-12-09, when the song list still showed no cover: 'utf-16' or 'utf-8'.
TRACK_DATA_ENCODING = 'utf-8'
META_ORDER = (
    'Name', 'Author', 'Artwork', 'ArtworkBytes', 'AudioName', 'AudioData', 'AudioFrecuency', 'AudioChannels',
    'BPM', 'Offset', 'Track', 'Effects', 'Bookmarks', 'Slides', 'Lights', 'Jumps', 'Crouchs', 'Squares',
    'Triangles', 'DrumSamples', 'FilePath', 'IsAdminOnly', 'EditorVersion', 'Beatmapper', 'CustomDifficultyName',
    'CustomDifficultySpeed', 'UsingBeatMeasure', 'UpdatedWithMovementPositions', 'ProductionMode', 'Tags',
    'BeatConverted', 'BeatModified', 'ModifiedTime', 'Explicit',
)
TRACK_DATA_ORDER = ('name', 'artist', 'duration', 'coverImage', 'audioFile', 'supportedDifficulties', 'bpm', 'mapper')


def editor_order(data, order):
    if data.keys() != set(order):
        raise ValueError(f'Unexpected editor fields: {sorted(data.keys() ^ set(order))}')
    return {key: data[key] for key in order}


def editor_offset(offset_ms, bpm):
    """Keep the editor grid phase within one beat, independently of event times."""
    period_ms = 60000 / bpm
    phase = round(offset_ms % period_ms)
    return 0 if phase >= period_ms else phase


def vorbis_info(data):
    cursor, samples = 0, 0
    while cursor < len(data):
        if data[cursor:cursor + 5] != b'OggS\0' or cursor + 27 > len(data):
            raise ValueError('Expected Ogg Vorbis audio.')
        end_of_table = cursor + 27 + data[cursor + 26]
        if end_of_table > len(data):
            raise ValueError('Truncated Ogg segment table.')
        end_of_page = end_of_table + sum(data[cursor + 27:end_of_table])
        if end_of_page > len(data):
            raise ValueError('Truncated Ogg page.')
        if cursor == 0:
            header = data[end_of_table:end_of_page]
            if header[:7] != b'\x01vorbis' or len(header) < 30:
                raise ValueError('Expected Vorbis audio inside the Ogg container.')
            channels, rate = header[11], int.from_bytes(header[12:16], 'little')
            serial = data[14:18]
        elif data[cursor + 14:cursor + 18] != serial:
            raise ValueError('Expected one audio stream.')
        granule = int.from_bytes(data[cursor + 6:cursor + 14], 'little', signed=True)
        samples = max(samples, granule)
        cursor = end_of_page
    if not samples or not rate or channels not in (1, 2):
        raise ValueError('The Vorbis stream has invalid duration or channels.')
    return samples / rate, rate, channels


def cover_png(title):
    """Produce a small, original fallback cover with a color derived from the title."""
    def chunk(name, payload):
        return struct.pack('>I', len(payload)) + name + payload + struct.pack('>I', zlib.crc32(name + payload))

    color = tuple(110 + value // 2 for value in sha256(title.encode()).digest()[:3])
    size = 300
    rows = bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size):
            radius = math.hypot(x - 149.5, (y - 149.5) * 1.15)
            if 49 < radius < 54 or 82 < radius < 87 or 115 < radius < 118:
                rows.extend(color)
            else:
                rows.extend((16, 20, 32))
    return (PNG_SIGNATURE + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(bytes(rows))) + chunk(b'IEND', b''))


def make_chart(source, audio, cover):
    duration, rate, channels = vorbis_info(audio)
    title, artist = source['title'].strip(), source['artist'].strip()
    bpm = float(source['bpm'])
    offset = int(source.get('offsetMs', 0))
    if not title or not artist or not math.isfinite(bpm) or bpm <= 0 or not 0 <= offset < duration * 1000:
        raise ValueError('Invalid title, artist, BPM, or offset.')
    if bpm.is_integer():
        bpm = int(bpm)
    offset = editor_offset(offset, bpm)
    stem = unicodedata.normalize('NFKD', f'{artist} - {title}').encode('ascii', 'ignore').decode()
    stem = re.sub(r'[^A-Za-z0-9 -]+', ' ', stem)
    audio_name = source.get('audioName', f"{' '.join(stem.split()) or sha256(audio).hexdigest()[:16]}.ogg")
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 _-]*\.ogg', audio_name) or audio_name == 'song.ogg':
        raise ValueError('Use a song-specific Ogg basename for archive audio.')
    cover_name = f'{audio_name[:-4]}.png'
    ticks_per_second = bpm * 64 / 60
    last_tick = math.ceil(duration * ticks_per_second) - 1

    def tick(seconds):
        if not 0 <= seconds < duration:
            raise ValueError(f'Invalid timeline time at {seconds} seconds.')
        return min(round(seconds * ticks_per_second), last_tick)

    def position(seconds, x, y):
        if not (0 <= seconds < duration and math.isfinite(x) and math.isfinite(y)):
            raise ValueError(f'Invalid target position at {seconds} seconds.')
        return [round(x, 6), round(y, 6), round(tick(seconds) * 20 / ticks_per_second, 8)]

    buckets = defaultdict(list)
    for note in sorted(source['notes'], key=lambda item: (item['time'], HAND_TYPES.index(item['hand']))):
        seconds = note['time']
        key = str(tick(seconds))
        kind = HAND_TYPES.index(note['hand'])
        segments = [position(*point) for point in note.get('rail', [])]
        bucket = buckets[key]
        bucket.append({'Id': f'Note_{key}{TYPE_NAMES[kind]}{len(bucket)}', 'ComboId': -1,
                       'Position': position(seconds, note['x'], note['y']),
                       'Segments': segments or None, 'Type': kind, 'Direction': 0})

    slides = []
    for wall in sorted(source.get('walls', []), key=lambda item: item['time']):
        seconds = wall['time']
        side = ('right', 'left').index(wall['side'])
        slides.append({'time': tick(seconds), 'slideType': side,
                       'position': position(seconds, wall.get('x', 0), wall.get('y', 0)),
                       'zRotation': 0, 'initialized': True})

    def difficulty_map(value, empty):
        return {key: value if key == 'Master' else empty() for key in DIFFICULTIES}

    crouches = [
        {'time': tick(crouch['time']), 'position': position(crouch['time'], 0, 0), 'initialized': True}
        for crouch in sorted(source.get('crouches', []), key=lambda item: item['time'])
    ]
    mapper = source.get('mapper', MAPPER)
    chart = {
        'Name': title, 'Author': artist, 'Beatmapper': mapper, 'BPM': bpm, 'Offset': offset,
        'Artwork': cover_name, 'ArtworkBytes': base64.b64encode(cover).decode(),
        'AudioName': audio_name, 'AudioData': None, 'AudioFrecuency': rate, 'AudioChannels': channels,
        'Track': difficulty_map(buckets, dict), 'Slides': difficulty_map(slides, list),
        'Lights': difficulty_map(sorted(tick(s) for s in source.get('lights', [])), list),
        'Effects': difficulty_map(sorted(tick(s) for s in source.get('effects', [])), list),
        'Bookmarks': {'BookmarksList': [{'time': tick(mark['time']), 'name': mark['name']}
                                       for mark in sorted(source.get('bookmarks', []), key=lambda mark: mark['time'])]},
        **{key: difficulty_map([], list) for key in ('Jumps', 'Squares', 'Triangles')},
        'Crouchs': difficulty_map(crouches, list),
        'DrumSamples': None, 'FilePath': '', 'IsAdminOnly': False, 'EditorVersion': '2.0.1 beta',
        'CustomDifficultyName': 'Custom', 'CustomDifficultySpeed': 1.5, 'UsingBeatMeasure': True,
        'UpdatedWithMovementPositions': True, 'ProductionMode': True, 'Tags': [],
        'BeatConverted': False, 'BeatModified': False, 'ModifiedTime': int(time.time()),
        'Explicit': bool(source.get('explicit', False)),
    }
    metadata = {'name': title, 'artist': artist, 'mapper': mapper, 'bpm': bpm,
                'coverImage': cover_name, 'audioFile': audio_name,
                'duration': f'{int(duration) // 60:02}:{int(duration) % 60:02}',
                'supportedDifficulties': ['', '', '', '', 'Master', '']}
    return chart, metadata


def check_chart(chart, metadata, audio):
    duration, rate, channels = vorbis_info(audio)
    if metadata['supportedDifficulties'] != ['', '', '', '', 'Master', '']:
        raise ValueError('Expected Master-only metadata.')
    if chart['AudioFrecuency'] != rate or chart['AudioChannels'] != channels:
        raise ValueError('Audio metadata disagrees with the Vorbis stream.')
    bpm = chart['BPM']
    if not math.isfinite(bpm) or bpm <= 0 or not 0 <= chart['Offset'] < duration * 1000:
        raise ValueError('Invalid BPM or editor offset.')
    for metadata_key, chart_key in (('name', 'Name'), ('artist', 'Author'), ('bpm', 'BPM'),
                                    ('audioFile', 'AudioName'), ('coverImage', 'Artwork')):
        if metadata[metadata_key] != chart[chart_key]:
            raise ValueError(f'Inconsistent {metadata_key} metadata.')

    def timeline_seconds(tick):
        seconds = float(tick) * 60 / bpm / 64
        if not 0 <= seconds < duration:
            raise ValueError(f'Out-of-bounds timeline tick {tick}.')
        return seconds

    def check_position(position, tick):
        x, y, z = position
        seconds = z / 20
        if (not all(math.isfinite(value) for value in position)
                or not 0 <= seconds < duration or abs(timeline_seconds(tick) - seconds) > .00003):
            raise ValueError(f'Invalid timeline position at {seconds:.3f}s.')
        return seconds

    for key in ('Track', 'Slides', 'Lights', 'Effects', 'Jumps', 'Crouchs', 'Squares', 'Triangles'):
        if any(value for name, value in chart[key].items() if name != 'Master'):
            raise ValueError(f'Unexpected non-Master data in {key}.')
    track = chart['Track']['Master']
    if not track:
        raise ValueError('Master has no targets.')
    occupied = [[], []]
    ids = set()
    counts = Counter()
    for tick, notes in track.items():
        types = set()
        for note in notes:
            kind = note['Type']
            start = check_position(note['Position'], tick)
            previous = start
            if kind not in range(4) or kind in types or note['Id'] in ids:
                raise ValueError(f'Invalid or duplicate target at {start:.3f}s.')
            types.add(kind)
            ids.add(note['Id'])
            for x, y, z in note['Segments'] or []:
                seconds = z / 20
                if not previous < seconds < duration or not (math.isfinite(x) and math.isfinite(y)):
                    raise ValueError(f'Invalid rail segment on target at {start:.3f}s.')
                previous = seconds
            for hand in (0, 1) if kind == 3 else (kind,) if kind < 2 else ():
                occupied[hand].append((start, previous))
            counts['targets'] += 1
            counts['rails'] += bool(note['Segments'])

    for hand, intervals in enumerate(occupied):
        intervals.sort()
        for (_, end), (start, _) in zip(intervals, intervals[1:]):
            if end >= start:
                raise ValueError(f'Overlapping {HAND_TYPES[hand]} targets at {start:.3f}s.')
    walls = chart['Slides']['Master']
    for wall in walls:
        check_position(wall['position'], wall['time'])
        if wall['slideType'] not in (0, 1):
            raise ValueError('Invalid side-wall type.')
    for name in ('Lights', 'Effects'):
        for tick in chart[name]['Master']:
            timeline_seconds(tick)
    for bookmark in chart['Bookmarks']['BookmarksList']:
        timeline_seconds(bookmark['time'])
        if not bookmark['name'].strip():
            raise ValueError('Empty bookmark name.')
    counts['wall segments'] = len(walls)
    return duration, counts


def check_layout(archive, chart, metadata, duration):
    expected_members = ['beatmap.meta.bin', 'track.data.json', chart['Artwork'], chart['AudioName']]
    if archive.namelist() != expected_members:
        raise ValueError('Unexpected archive member names or order.')
    if chart['Artwork'] != f"{chart['AudioName'][:-4]}.png":
        raise ValueError('Use a song-specific cover name that matches the Ogg basename.')
    cover = archive.getinfo(chart['Artwork'])
    if cover.external_attr != COVER_EXTERNAL_ATTR:
        raise ValueError(f'Unexpected cover entry attributes (external_attr=0x{cover.external_attr:08X}).')
    if tuple(chart) != META_ORDER or tuple(metadata) != TRACK_DATA_ORDER:
        raise ValueError('Unexpected editor metadata field order.')
    if any(not entry.flag_bits & 1 or entry.wz_aes_strength != 3 for entry in archive.infolist()):
        raise ValueError('Archive members must use AES-256.')
    ogg = archive.getinfo(chart['AudioName'])
    if ogg.external_attr != OGG_EXTERNAL_ATTR or ogg.compress_type != pyzipper.ZIP_DEFLATED:
        raise ValueError(f'Unexpected Ogg entry attributes (external_attr=0x{ogg.external_attr:08X}).')
    if type(chart['Offset']) is not int or not 0 <= chart['Offset'] < 60000 / chart['BPM']:
        raise ValueError('Editor offset must be an integer within one beat.')
    ticks_per_second = chart['BPM'] * 64 / 60
    event_ticks = [
        *chart['Lights']['Master'], *chart['Effects']['Master'],
        *(bookmark['time'] for bookmark in chart['Bookmarks']['BookmarksList']),
        *(wall['time'] for wall in chart['Slides']['Master']),
        *(crouch['time'] for crouch in chart['Crouchs']['Master']),
    ]
    if any(type(tick) is not int or not 0 <= tick / ticks_per_second < duration for tick in event_ticks):
        raise ValueError('Events must use integer timeline ticks inside the audio.')
    for crouch in chart['Crouchs']['Master']:
        x, y, z = crouch['position']
        if (x != 0 or y != 0 or not math.isfinite(z)
                or abs(z / 20 - crouch['time'] / ticks_per_second) > .00003):
            raise ValueError('Invalid crouch position.')


def verify(path, expected_audio_hash=None, label=None, *, production=False, compatible=False):
    with pyzipper.AESZipFile(path) as archive:
        archive.setpassword(ZIP_PASSWORD)
        failed = archive.testzip()
        if failed:
            raise ValueError(f'Archive integrity check failed for {failed}.')
        chart = json.loads(archive.read('beatmap.meta.bin'))
        metadata = json.loads(archive.read('track.data.json'))
        cover = archive.read(chart['Artwork'])
        if not cover.startswith(PNG_SIGNATURE) or cover != base64.b64decode(chart['ArtworkBytes']):
            raise ValueError('Cover data is inconsistent.')
        if production or compatible:
            if chart['AudioName'] == 'song.ogg':
                raise ValueError('Use a song-specific audio filename inside the package.')
            if any(not key.isdecimal() for key in chart['Track']['Master']):
                raise ValueError('Master target keys must be integer ticks.')
        audio = archive.read(chart['AudioName'])
        if expected_audio_hash and sha256(audio).hexdigest() != expected_audio_hash.lower():
            raise ValueError('Packaged audio SHA-256 disagrees with expected audio.')
        duration, counts = check_chart(chart, metadata, audio)
        if compatible:
            check_layout(archive, chart, metadata, duration)
        print(f"{label or path.name} — Master, {duration:.3f}s, {counts['targets']} targets, "
              f"{counts['rails']} rails, {counts['wall segments']} side-wall segments")
    return chart


def pack(chart_path, audio_path, target, artwork):
    songs = Path(__file__).resolve().parents[1] / 'Songs'
    if target.resolve().is_relative_to(songs.resolve()):
        raise ValueError('Use build_dance.py <id> --publish to update Songs/.')
    source = json.loads(chart_path.read_text(encoding='utf-8-sig'))
    audio = audio_path.read_bytes()
    if source.get('audioSha256') and sha256(audio).hexdigest() != source['audioSha256'].lower():
        raise ValueError('Input audio SHA-256 disagrees with the editable chart.')
    cover = artwork.read_bytes() if artwork else cover_png(source['title'])
    if not cover.startswith(PNG_SIGNATURE):
        raise ValueError('Cover artwork must be a PNG.')
    chart, metadata = make_chart(source, audio, cover)
    check_chart(chart, metadata, audio)
    chart = editor_order(chart, META_ORDER)
    metadata = editor_order(metadata, TRACK_DATA_ORDER)
    with NamedTemporaryFile(dir=target.parent, suffix='.tmp', delete=False) as handle:
        temp = Path(handle.name)
    try:
        with pyzipper.AESZipFile(temp, 'w', compression=pyzipper.ZIP_DEFLATED,
                                 encryption=pyzipper.WZ_AES, compresslevel=5) as archive:
            archive.setpassword(ZIP_PASSWORD)
            archive.writestr('beatmap.meta.bin', json.dumps(chart, ensure_ascii=False, allow_nan=False,
                                                           separators=(',', ':')))
            if TRACK_DATA_ENCODING == 'utf-16':
                track_data = json.dumps(metadata, ensure_ascii=False, allow_nan=False, indent=4).encode('utf-16')
            else:
                track_data = json.dumps(metadata, ensure_ascii=False, allow_nan=False)
            archive.writestr('track.data.json', track_data)
            entry = archive.zipinfo_cls(chart['Artwork'], date_time=time.localtime()[:6])
            entry.compress_type = pyzipper.ZIP_DEFLATED
            entry.external_attr = COVER_EXTERNAL_ATTR
            archive.writestr(entry, cover, compresslevel=5)
            # Match the Ogg member in the game-confirmed Under Control v2.
            entry = archive.zipinfo_cls(chart['AudioName'], date_time=time.localtime(audio_path.stat().st_mtime)[:6])
            entry.compress_type = pyzipper.ZIP_DEFLATED
            entry.external_attr = OGG_EXTERNAL_ATTR
            archive.writestr(entry, audio, compresslevel=5)
        stored = verify(temp, source.get('audioSha256'), target.name, compatible=True)
        if stored['Crouchs'] != chart['Crouchs']:
            raise ValueError('Crouch walls were not stored correctly.')
        temp.replace(target)
    finally:
        temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest='command', required=True)
    pack_parser = subparsers.add_parser('pack', help='Build and verify a Master-only .synth.')
    for field in ('chart', 'audio', 'output'):
        pack_parser.add_argument(field, type=Path)
    pack_parser.add_argument('--cover', type=Path)
    verify_parser = subparsers.add_parser('verify', help='Check a package made by this helper.')
    verify_parser.add_argument('map', type=Path)
    verify_parser.add_argument('--audio-sha256')
    verify_parser.add_argument('--compatible', action='store_true', help='Require the current headset export layout.')
    args = parser.parse_args()
    try:
        if args.command == 'pack':
            pack(args.chart, args.audio, args.output, args.cover)
        else:
            verify(args.map, args.audio_sha256, compatible=args.compatible)
    except (OSError, KeyError, TypeError, ValueError, RuntimeError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
