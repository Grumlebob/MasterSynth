"""Packing and verifying .synth files in the layout the headset opens."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from mastersynth.build import build_dance
from mastersynth.package import pack_synth
from mastersynth.shared.fixtures import BLKKK, TOO_EASY, UNDER_CONTROL, WHINE_DAT, dance_timeline, historical_file
from mastersynth.shared.paths import DATA


class PackageTests(unittest.TestCase):
    def test_editor_offset_keeps_phase(self):
        for offset, bpm, expected in ((482, 96, 482), (55286, 130.128, 417),
                                      (7726, 126, 107), (1951, 123, 0)):
            with self.subTest(offset=offset, bpm=bpm):
                self.assertEqual(pack_synth.editor_offset(offset, bpm), expected)


    def test_repack_matches_exports_the_game_opened(self):
        with TemporaryDirectory() as scratch:
            for video_id, expected_offset in ((BLKKK, 417), (WHINE_DAT, 107)):
                with self.subTest(video_id=video_id):
                    track = build_dance.manifest_track(video_id)
                    name = Path(track['output']).name
                    archived = Path(scratch) / 'archived.synth'
                    archived.write_bytes(historical_file(f'archived-exports/2026-12-08/{name}'))
                    old = pack_synth.verify(archived, track['sha256'])
                    source = Path(scratch) / 'legacy.json'
                    source.write_bytes(historical_file(f'charts/{video_id}.json'))
                    target = Path(scratch) / name
                    pack_synth.pack(source, DATA / track['audio'], target, DATA / 'covers' / f'{video_id}.png')
                    new = pack_synth.verify(target, track['sha256'], compatible=True)
                    self.assertEqual(new['Offset'], expected_offset)
                    for field in ('Track', 'Slides', 'Bookmarks', 'Lights', 'Effects', 'Crouchs', 'ArtworkBytes'):
                        self.assertEqual(old[field], new[field], field)


    def test_dance_repack_preserves_crouches(self):
        track = build_dance.manifest_track(UNDER_CONTROL)
        name = Path(track['output']).name
        timeline = json.loads(historical_file(f'dance/{UNDER_CONTROL}.v1.timeline.json'))
        timeline['straightenFlips'] = False  # the headset build predates straight top-bottom flips (2026-12-09)
        source, _, _, problems = build_dance.render_source(UNDER_CONTROL, timeline, track, crouch_walls=True)
        self.assertFalse(problems)
        with TemporaryDirectory() as scratch:
            baseline_path = Path(scratch) / 'baseline.synth'
            baseline_path.write_bytes(historical_file(f'dance/headset/{name}'))
            baseline = pack_synth.verify(baseline_path, track['sha256'])
            source_path = Path(scratch) / 'source.json'
            target = Path(scratch) / name
            build_dance.write_json(source_path, source)
            build_dance.pack_dance(source_path, DATA / track['audio'], target, DATA / 'covers' / f'{UNDER_CONTROL}.png')
            packed = pack_synth.verify(target, track['sha256'], compatible=True)
        self.assertEqual(len(packed['Crouchs']['Master']), 3)
        for field in ('Slides', 'Bookmarks', 'Lights', 'Effects', 'ArtworkBytes', 'Offset'):
            self.assertEqual(baseline[field], packed[field], field)

        # Rails are resampled on packaged ticks since 2026-12-09 (dance_moves.on_ticks): targets, hand
        # types and rail ends stay; the points in between now sit on ticks, at most a tick before the old end.
        def outline(chart):
            return {tick: [(note['Id'], note['Position'], len(note['Segments'] or []) > 0) for note in notes]
                    for tick, notes in chart['Track']['Master'].items()}
        self.assertEqual(outline(baseline), outline(packed))
        ticks_per_z = packed['BPM'] * 64 / 60 / 20
        for notes in packed['Track']['Master'].values():
            for note in notes:
                for _, _, z in note['Segments'] or []:
                    self.assertAlmostEqual(z * ticks_per_z, round(z * ticks_per_z), places=4)


    def test_failed_verification_preserves_destination(self):
        track = build_dance.manifest_track(UNDER_CONTROL)
        with TemporaryDirectory() as scratch:
            target = Path(scratch) / 'existing.synth'
            target.write_bytes(b'prior output')
            with patch.object(pack_synth, 'verify', side_effect=ValueError('forced rejection')):
                with self.assertRaisesRegex(ValueError, 'forced rejection'):
                    pack_synth.pack(DATA / 'dance' / f'{UNDER_CONTROL}.json', DATA / track['audio'],
                                    target, DATA / 'covers' / f'{UNDER_CONTROL}.png')
            self.assertEqual(list(Path(scratch).iterdir()), [target])
            self.assertEqual(target.read_bytes(), b'prior output')


    def test_package_carries_a_song_specific_cover_with_file_attributes_and_the_mapper(self):
        track = build_dance.manifest_track(TOO_EASY)
        with TemporaryDirectory() as scratch:
            package, source = Path(scratch) / 'too-easy.synth', Path(scratch) / 'too-easy.json'
            with patch('builtins.print'):
                build_dance.build(TOO_EASY, dance_timeline(TOO_EASY), track, package, source_path=source)
                chart = pack_synth.verify(package, track['sha256'], compatible=True)
            with ZipFile(package) as archive:
                entries = {info.filename: info for info in archive.infolist()}
        cover = 'Connor Price Nic D - Too Easy.png'
        self.assertEqual(list(entries), ['beatmap.meta.bin', 'track.data.json', cover, 'Connor Price Nic D - Too Easy.ogg'])
        self.assertEqual(chart['Artwork'], cover)
        self.assertEqual(entries[cover].external_attr, pack_synth.COVER_EXTERNAL_ATTR)
        self.assertEqual(chart['Beatmapper'], 'Grumbo')


    def test_track_data_can_be_written_as_utf16_like_the_references(self):
        import pyzipper
        track = build_dance.manifest_track(TOO_EASY)
        with TemporaryDirectory() as scratch, patch.object(pack_synth, 'TRACK_DATA_ENCODING', 'utf-16'):
            package, source = Path(scratch) / 'too-easy.synth', Path(scratch) / 'too-easy.json'
            with patch('builtins.print'):
                self.assertFalse(build_dance.build(TOO_EASY, dance_timeline(TOO_EASY), track, package, source_path=source))
                pack_synth.verify(package, track['sha256'], compatible=True)
            with pyzipper.AESZipFile(package) as archive:
                archive.setpassword(pack_synth.ZIP_PASSWORD)
                data = archive.read('track.data.json')
        self.assertTrue(data.startswith(bytes([0xff, 0xfe])))
        self.assertEqual(json.loads(data.decode('utf-16'))['mapper'], 'Grumbo')


if __name__ == '__main__':
    unittest.main()
