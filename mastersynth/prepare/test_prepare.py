"""Preparing a recording: the starter timeline builds cleanly and package names are safe file names."""
from contextlib import redirect_stdout
from io import StringIO
import unittest

from mastersynth.build import build_dance
from mastersynth.prepare.new_song import package_name, starter_timeline
from mastersynth.shared.fixtures import TOO_EASY, dance_timeline
from mastersynth.shared.tracks import manifest_track


class PrepareTests(unittest.TestCase):
    def test_the_starter_timeline_builds_without_problems(self):
        track = manifest_track(TOO_EASY)
        grid = dance_timeline(TOO_EASY)  # the measured grid its beat analysis uses
        timeline = starter_timeline(TOO_EASY, grid['bpm'], grid['anchor'], track['durationSeconds'])
        with redirect_stdout(StringIO()):
            source, _, _, problems = build_dance.render_source(TOO_EASY, timeline, track)
        self.assertEqual(problems, [])
        self.assertGreater(len(source['notes']), 200)
        self.assertLess(source['notes'][-1]['time'], track['durationSeconds'] - 1)

    def test_a_package_name_drops_characters_windows_refuses(self):
        self.assertEqual(package_name('AC/DC', 'What?: "Live"'), 'ACDC - What Live (Master).synth')


if __name__ == '__main__':
    unittest.main()
