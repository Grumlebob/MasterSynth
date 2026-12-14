"""Recraft: each pass keeps the music, the timing and the paths it does not mean to change."""

from contextlib import redirect_stdout
from io import StringIO
import unittest
from unittest.mock import patch

from mastersynth.moves import dance_moves
from mastersynth.recraft import recraft
from mastersynth.shared.paths import DATA


class RecraftTests(unittest.TestCase):
    def test_a_strong_hit_tap_sits_on_the_free_hands_path(self):
        job = object.__new__(recraft.Recraft)
        def note(time, hand, x, y, rail=()):
            return {'time': time, 'hand': hand, 'x': x, 'y': y, 'rail': list(rail)}
        far = [note(0, 'right', 1.2, 0), note(3, 'right', 1.2, 0)]
        travel = [note(1, 'left', -1, 0), note(2, 'left', 0, .5)] + far
        room, hand, x, y = job.tap_for(travel, 1.5)
        self.assertEqual(hand, 'left')
        self.assertAlmostEqual(x, -.5)
        self.assertAlmostEqual(y, .25)  # halfway along the straight line, so the speed stays the same
        rail_end = [note(1, 'left', -1, 0, [(1.45, -.6, .2)]), note(2, 'left', 0, .5)] + far
        self.assertIsNone(job.tap_for(rail_end, 1.5))  # 50 ms after the rail ends is too soon
        on_the_spot = [note(1, 'left', -1, 0), note(2, 'left', -.95, .05)] + far
        self.assertIsNone(job.tap_for(on_the_spot, 1.5))  # tapping the same place is the move the user removed
        yellow = [note(1, 'both', -1, 0), note(2, 'left', 0, .5)] + far
        self.assertIsNone(job.tap_for(yellow, 1.5))
        crowded = [note(1, 'left', -1, 0), note(2, 'left', 0, .5), note(1, 'right', -.3, .2), note(2, 'right', -.6, .3)]
        self.assertIsNone(job.tap_for(crowded, 1.5))  # the other hand passes within 0.25 units


    def test_a_rail_splits_onto_a_strong_hit_without_leaving_its_path(self):
        job = object.__new__(recraft.Recraft)
        job.beat = .5
        accent = {'bar': 0, 'beat': 1, 'hand': 'left', 'gx': -4, 'gy': 0,
                  'rail': [{'bar': 0, 'beat': 2, 'gx': 0, 'gy': 2}, {'bar': 0, 'beat': 3, 'gx': 4, 'gy': 0}]}
        job.timeline = {'bpm': 120, 'anchor': 0, 'moves': [], 'accents': [accent]}
        G = dance_moves.G
        rendered = {'time': 0, 'hand': 'left', 'x': -4 * G, 'y': 0, 'rail': [[.5, 0, 2 * G], [1, 4 * G, 0]]}
        out = job.split_rail(job.timeline, [rendered], rendered, .5)
        first, head = out['accents']
        self.assertEqual((first['beat'], head['beat']), (1, 2))
        self.assertAlmostEqual(first['rail'][-1]['beat'], 2 - recraft.SPLIT_LEAD)  # stops like a chain lead
        self.assertEqual((head['gx'], head['gy']), (0, 2))  # the new target sits on the rail at the hit
        self.assertEqual([(point['gx'], point['gy']) for point in head['rail']], [(4, 0)])
        self.assertTrue(first['tap'] and head['tap'])  # taps never hold a move against later swaps
        self.assertIsNone(job.split_rail(job.timeline, [rendered], rendered, .05))  # too soon after the head


    def test_stub_length_uses_the_exported_ticks_and_keeps_each_head(self):
        job = object.__new__(recraft.Recraft)
        job.beat = .5
        job.timeline = {'anchor': .005, 'accents': [
            recraft.at(0, hand='left', gx=-2, gy=0, tap=True, rail=[recraft.at(.126, gx=-3, gy=1)]),
            recraft.at(1, hand='right', gx=2, gy=0, tap=True, rail=[recraft.at(1.14, gx=3, gy=1)]),
            recraft.at(2, hand='left', gx=-2, gy=0, rail=[recraft.at(2.10, gx=-3, gy=1)]),
        ]}
        self.assertEqual(job.drop_stubs(), 1)
        short, long, authored = job.timeline['accents']
        self.assertEqual(short['hand'], 'left')
        self.assertNotIn('rail', short)
        self.assertIn('rail', long)
        self.assertIn('rail', authored)
        self.assertEqual(job.drop_stubs(), 0)


    def test_detach_keeps_the_other_hand_at_a_paired_move_contact(self):
        job = object.__new__(recraft.Recraft)
        job.beat = .5
        job.timeline = {'anchor': 0, 'moves': [recraft.at(0, move='double_windmill', repeat=2)]}
        left = {'time': 1, 'hand': 'left', 'x': -.41, 'y': 0}
        right = {'time': 1, 'hand': 'right', 'x': -.14, 'y': 0}
        detached = job.detach(job.timeline, [left, right], left)
        self.assertEqual(len(job.timeline['moves']), 1)
        self.assertEqual(detached['moves'][1]['skip'], [0])
        self.assertEqual([a['hand'] for a in detached['accents']], ['right'])


    def test_amplify_peak_preserves_contact_timing_and_the_rail_tail(self):
        job = object.__new__(recraft.Recraft)
        job.beat = .5
        original = {'time': 1, 'hand': 'left', 'x': -.41, 'y': .25, 'rail': [[1.25, -.27, .14]]}
        job.timeline = {'anchor': 0, 'moves': [], 'accents': []}
        job.timeline['accents'].append(job.as_accent(original))
        with patch.object(job, 'render', return_value=({'notes': [original]}, [])):
            raised = job.amplified([original], 5, True)['accents'][0]
        self.assertEqual(recraft.start(raised), 2)
        self.assertAlmostEqual(raised['gy'], 5)
        self.assertTrue(raised['peak'])
        self.assertEqual(raised['rail'][-1], job.timeline['accents'][0]['rail'][-1])


    def test_figure_and_yellow_passes_keep_ducks_and_wall_leans(self):
        job = recraft.Recraft.__new__(recraft.Recraft)
        job.timeline = {'useMoveWalls': False, 'useCrouchWalls': True}
        self.assertTrue(job.body_action({'move': 'duck_step'}))
        self.assertFalse(job.body_action({'move': 'stomp_stride'}))  # its walls are off in this timeline
        self.assertTrue(job.body_action({'move': 'stomp_stride', 'walls': True}))
        job.timeline = {'useMoveWalls': True}
        self.assertTrue(job.body_action({'move': 'triplet_scoop'}))
        self.assertFalse(job.body_action({'move': 'duck_step'}))  # crouch walls are off by default


    def test_recraft_peak_window_splits_repeats_and_drops_nearby_accents(self):
        timeline = {'bpm': 120, 'anchor': 0,
                    'moves': [{'bar': 0, 'beat': 1, 'move': 'bass_pocket', 'repeat': 2}],
                    'accents': [{'bar': 1, 'beat': 1.25, 'hand': 'left', 'gx': 0, 'gy': 0},
                                {'bar': 1, 'beat': 3, 'hand': 'left', 'gx': 0, 'gy': 0}]}
        job = recraft.Recraft.__new__(recraft.Recraft)
        out = job.cleared(timeline, 4)
        self.assertEqual(len(timeline['moves']), 1)  # the input is left alone
        self.assertEqual([recraft.start(entry) for entry in out['moves']], [0, 4])
        self.assertIn(0, out['moves'][1]['skip'])
        self.assertNotIn('repeat', out['moves'][1])
        self.assertEqual([accent['beat'] for accent in out['accents']], [3])

    def test_recraft_leaves_a_final_timeline_untouched(self):
        path = DATA / 'dance' / 'zOVkU-P3SyA.timeline.json'  # Too Easy, final
        before = path.read_bytes()
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(recraft.run('zOVkU-P3SyA'), [])
        self.assertEqual(path.read_bytes(), before)
        self.assertIn('nothing changed', out.getvalue())


if __name__ == '__main__':
    unittest.main()
