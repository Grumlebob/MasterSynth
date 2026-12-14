"""Strong hits, standout peaks and music changes."""

import unittest
from unittest.mock import patch

from mastersynth.build import build_dance
from mastersynth.music import music_changes
from mastersynth.music import music_peaks
from mastersynth.recraft import recraft


class MusicTests(unittest.TestCase):
    def test_strong_hits_need_a_target_within_50_ms(self):
        notes = [{'time': 1.0, 'hand': 'left', 'x': 0, 'y': 0}, {'time': 2.04, 'hand': 'right', 'x': 0, 'y': 0},
                 {'time': 4.0, 'hand': 'left', 'x': 0, 'y': 0}]
        hits = [{'time': 1.01}, {'time': 2.0}, {'time': 3.0}, {'time': 3.9}, {'time': 9.0}]
        missed = []
        self.assertEqual(music_peaks.hit_coverage(notes, hits, missed), 50.0)  # 9.0 s lies past the last target
        self.assertEqual(missed, [3.0, 3.9])
        self.assertIn('strong_hit_pct', build_dance.dance_metrics.WAIVABLE)


    def test_music_change_needs_a_new_family_or_a_rendered_change(self):
        timeline = {'bpm': 120, 'anchor': 0, 'moves': [
            recraft.at(0, move='pendulum', repeat=2),
            recraft.at(4, move='pendulum_sway', repeat=2),
        ]}
        boundary = {'bar': 1, 'time': 2}
        notes = [{'time': time, 'y': 0} for time in (0, .5, 1, 1.5, 2, 2.5, 3, 3.5)]
        self.assertEqual(music_changes.answered(boundary, timeline, notes), '')
        self.assertEqual(music_changes.answered(boundary, timeline, notes, crouches=[{'time': 2}]),
                         'obstacle enters')
        for note in notes[4:]:
            note['y'] = .3
        self.assertTrue(music_changes.answered(boundary, timeline, notes).startswith('height '))


    def test_a_new_move_on_the_pickup_after_a_change_answers_it(self):
        notes = [{'time': time, 'y': 0} for time in (0, .5, 1, 1.5, 2, 2.5, 3, 3.5)]
        boundary = {'bar': 1, 'time': 2}
        for offset, expected in ((1.5, 'new move family cross_punch'), (2.5, '')):
            timeline = {'bpm': 120, 'anchor': 0, 'moves': [
                recraft.at(0, move='pendulum', repeat=2), recraft.at(4 + offset, move='cross_punch')]}
            with self.subTest(offset=offset):
                self.assertEqual(music_changes.answered(boundary, timeline, notes), expected)


    def test_standout_peak_needs_a_distinct_shape(self):
        neighbours = [{'time': t / 4, 'hand': hand, 'x': x + (.1 if t % 2 else 0), 'y': 0}
                      for t in range(16) for hand, x in (('left', -.25), ('right', .14))]
        with patch('builtins.print'):
            self.assertFalse(music_peaks.assess(neighbours, 2, .5)[0])
            high = [note if note['time'] != 2 or note['hand'] != 'right' else {**note, 'y': .55}
                    for note in neighbours]
            self.assertTrue(music_peaks.assess(high, 2, .5)[0])
            self.assertFalse(music_peaks.assess(neighbours, 2.2, .5)[0])  # no target within 40 ms


if __name__ == '__main__':
    unittest.main()
