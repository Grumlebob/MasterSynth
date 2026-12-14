"""Swap: a replacement fills the old move's slot, and the accents that answer the music stay."""

import unittest

from mastersynth.moves.dance_moves import MOVES
from mastersynth.recraft import swap


class SwapTests(unittest.TestCase):
    def test_a_replacement_repeats_to_fill_the_slot_and_tries_both_mirrors(self):
        four = next(name for name, move in MOVES.items() if move['beats'] == 4)
        two = next(name for name, move in MOVES.items() if move['beats'] == 2 and move['follow'] == 'mirror')
        entry = {'bar': 3, 'beat': 1, 'move': four, 'mirror': True}
        first, second = swap.candidates(entry, two, 'why')
        self.assertEqual((first['bar'], first['beat'], first['repeat'], first['mirror']), (3, 1, 2, True))
        self.assertTrue(first['alternate'])
        self.assertNotIn('mirror', second)
        self.assertEqual(first['why'], 'why')
        self.assertEqual(swap.candidates({'bar': 3, 'beat': 1, 'move': two}, four, None), [])

    def test_peak_and_joined_cue_answers_stay(self):
        job = type('Job', (), {'beat': .5, 'timeline': {'musicalCues': [{'time': 2.0, 'shape': 'joined'}]},
                               'position': staticmethod(lambda seconds: seconds / .5)})()
        self.assertTrue(swap.kept_accent(job, {'bar': 0, 'beat': 1, 'hand': 'left', 'peak': True}))
        self.assertTrue(swap.kept_accent(job, {'bar': 1, 'beat': 1, 'hand': 'both'}))  # beat 4 = 2.0 s
        self.assertFalse(swap.kept_accent(job, {'bar': 1, 'beat': 1, 'hand': 'left', 'tap': True}))

    def test_a_whole_beat_finds_a_move_on_a_pickup_offset(self):
        moves = {'moves': [{'bar': 1, 'beat': 1.20827, 'move': 'pendulum'}, {'bar': 1, 'beat': 3.20827, 'move': 'pendulum'}]}
        self.assertEqual(swap.find(moves, 1, 3.0), 1)
        self.assertEqual(swap.find(moves, 1, None), 0)

    def test_a_missing_move_is_refused(self):
        with self.assertRaises(SystemExit):
            swap.find({'moves': [{'bar': 1, 'beat': 1, 'move': 'pendulum'}]}, 2, None)


if __name__ == '__main__':
    unittest.main()
