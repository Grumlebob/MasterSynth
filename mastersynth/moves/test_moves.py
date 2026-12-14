"""The move library: every move joins cleanly, figures hit each turn, flips stay straight."""

import json
import unittest
from unittest.mock import patch

from mastersynth.gates.dance_metrics import rail_only_windows, same_spot
from mastersynth.moves import dance_moves
from mastersynth.recraft import recraft
from mastersynth.shared.fixtures import REPOSITORY
from mastersynth.shared.paths import DATA


class MoveTests(unittest.TestCase):
    def test_crooked_windmills_and_the_hip_tap_are_gone_from_the_library(self):
        # Headset 2026-12-09: crossed stacks a column or two apart looked crooked (Water), and hip_lift tapped
        # one spot while its rails scooped out (Under Control 0:31).
        for name in ('center_propeller', 'shoulder_roll', 'shoulder_roll_trip', 'compact_roll', 'hip_lift'):
            self.assertNotIn(name, dance_moves.MOVES)
        self.assertEqual(set(dance_moves.REMOVED) & set(dance_moves.MOVES), set())
        for path in (DATA / 'dance').glob('*.timeline.json'):
            used = {entry['move'] for entry in json.loads(path.read_text(encoding='utf-8-sig'))['moves']}
            self.assertTrue(used <= set(dance_moves.MOVES), (path.name, used - set(dance_moves.MOVES)))


    def test_rail_figures_hit_every_turn_and_never_tap_one_spot(self):
        # Yale Yale and GOOBA (2026-12-09): flaps that tapped one spot while only the rail moved felt too easy.
        for name in ('fist_pump', 'seesaw_flap', 'arm_circles', 'butterfly', 'cross_punch', 'disco_point',
                     'window_arm', 'steering_wheel', 'finger_guns', 'b_boy_cross', 'hands_up_wave'):
            with self.subTest(name=name):
                move, placed = dance_moves.MOVES[name], []
                for index in range(4):  # a mirror-follow move alternates sides, as recraft places it
                    placed += dance_moves.place(name, index * move['beats'],
                                                move['follow'] == 'mirror' and index % 2 == 1)[0]
                notes = sorted(dance_moves.to_seconds(placed, [], [], 120, 0)[0], key=lambda note: note['time'])
                self.assertEqual(same_spot(notes, .5), 0)
                self.assertEqual(rail_only_windows(notes, .5), 0)
        rail = dance_moves.chain('L', [(0, 0, 0), (1, 4, 0)])[0][5]
        self.assertEqual(rail[-1], (.75, 2.4, 0))  # a quarter beat early, 60% of the way to the next turn


    def test_car_figures_wave_out_of_the_window_and_repeat_cleanly(self):
        # The Last Ride (2026-12-09): "much harder", "like waving a gun out the window of a car".
        for name in ('window_arm', 'steering_wheel', 'finger_guns', 'b_boy_cross', 'hands_up_wave'):
            move = dance_moves.MOVES[name]
            self.assertTrue(move.get('figure') and move.get('shaped'), name)
            for bpm in (89, 130.128):
                for mirror in (False, True):
                    notes, walls = [], []
                    for index in range(3):
                        flip = mirror ^ (move['follow'] == 'mirror' and index % 2 == 1)
                        placed = dance_moves.place(name, index * move['beats'], flip, stretch=1.33)
                        notes += placed[0]
                        walls += placed[1]
                    rendered, rendered_walls, _ = dance_moves.to_seconds(notes, walls, [], bpm, 0)
                    with self.subTest(name=name, bpm=bpm, mirror=mirror):
                        self.assertEqual(dance_moves.check_sequence(rendered, rendered_walls, bpm, name), [])
        window = dance_moves.MOVES['window_arm']['events']
        self.assertEqual(sorted(event[2] for event in window if event[0] == 'wall'), ['left', 'left'])
        self.assertTrue(all(event[3] >= 4 for event in window if event[0] == 'note' and event[2] == 'R'
                            and event[1] < 3.5))  # the window arm stays far out on its side
        self.assertIn('window_arm', recraft.LEAN_FIGURES)
        heights = [event[4] for event in dance_moves.MOVES['hands_up_wave']['events'] if event[0] == 'note']
        self.assertGreaterEqual(min(heights), 1.5)  # a high chant keeps both hands up


    def test_a_repeated_chain_rails_its_last_target_back_to_the_start(self):
        left = dance_moves.chains([(0, -2, 0), (1, 2, 0)], [(0, 3, 0), (1, 5, 0)], loop=2)
        last = [event for event in left if event[2] == 'L'][-1]
        self.assertIsNotNone(last[5])
        self.assertEqual(last[5][-1][1:], (-.4, 0.0))  # 60% of the way from (2, 0) back to (-2, 0)


    def test_the_move_check_flags_rails_that_pass_too_close(self):
        crossing = dance_moves.flat(
            dance_moves.chain('L', [(0, 1, 2.5), (.5, -2, -.5), (1, .5, 3.5), (1.5, -2, -.5)], .3),
            dance_moves.chain('R', [(0, 2, -.5), (.5, -1, 2.5), (1, 2, -.5), (1.5, -.5, 3.5)], -.3))
        with patch.dict(dance_moves.MOVES, {'old_cross_punch': {**dance_moves.MOVES['cross_punch'], 'events': crossing}}):
            for name, flagged in (('old_cross_punch', True), ('cross_punch', False)):
                notes = dance_moves.place(name, 0)[0] + dance_moves.place(name, 2)[0]
                rendered, walls, _ = dance_moves.to_seconds(notes, [], [], 96, 0)
                self.assertEqual(bool(dance_moves.close_hand_problems(rendered, walls, name)), flagged, name)


    def test_repeated_swoop_rotation_joins_without_a_jump(self):
        # Too Easy 1:13: the hold at row 2 made a repeat jump from the low centre at 4.4 units/s.
        notes = []
        for index in range(2):
            notes += dance_moves.place('swoop_rotation', 2 * index, True, stretch=1.33)[0]
        rendered = dance_moves.to_seconds(notes, [], [], 110, 0)[0]
        self.assertFalse(dance_moves.check_sequence(rendered, [], 110, 'swoop', max_speed=3))


    def test_flipping_stacks_line_up_and_crossed_arms_keep_a_small_crossing(self):
        # Yale Yale: top-bottom swaps one or two columns apart played crooked and harder than straight ones.
        G = dance_moves.G

        def pair(beat, left, right):
            return [{'beat': beat, 'hand': 'left', 'x': left[0] * G, 'y': left[1] * G},
                    {'beat': beat, 'hand': 'right', 'x': right[0] * G, 'y': right[1] * G}]
        notes = pair(0, (-1, 3), (0, -3)) + pair(1, (0, -3), (1, 3)) + pair(2, (1, 3), (-1, -3)) + pair(3.5, (-2, 1), (0, -3))
        self.assertEqual(dance_moves.straighten_flips(notes), 3)
        columns = [round(note['x'] / G, 2) for note in notes]
        self.assertEqual(columns[:4], [0, 0, 0, 0])
        self.assertEqual(columns[4:6], [.5, -.5])  # crossed arms: one column of crossing is left
        self.assertEqual(columns[6:], [-2, 0])  # the same hand stays on top: a tilted pair, not a flip


    def test_widen_moves_outer_columns_and_keeps_the_centre(self):
        self.assertEqual(dance_moves.widened(2, 1.5), 2)
        self.assertEqual(dance_moves.widened(-1, 1.5), -1)
        self.assertEqual(dance_moves.widened(4, 1.5), 5)
        self.assertEqual(dance_moves.widened(-5, 1.5), -5.5)  # capped inside the 0.82 side reach
        self.assertEqual(dance_moves.widened(4, 1), 4)


    def test_bounce_keeps_rail_ends_and_an_overhead_arc_side(self):
        G = dance_moves.G
        way = [(0, -3 * G, G), (.5, -1.5 * G, 2.5 * G), (1, 0, 3 * G), (1.5, 2 * G, G)]
        shaped = dance_moves.bounced(way, 2.5, 1)
        self.assertEqual(shaped[0], way[0])
        self.assertAlmostEqual(shaped[-1][1], way[-1][1])
        self.assertAlmostEqual(shaped[-1][2], way[-1][2])
        self.assertGreater(max(y for _, _, y in shaped), 3 * G)  # the arc grows instead of flipping into a dip
        self.assertGreater(min(y for _, _, y in shaped), 0)
        short = [way[0], (.4, -1.5 * G, 2.5 * G)]
        self.assertIs(dance_moves.bounced(short, 2.5, 1), short)  # shorter than half a beat: unchanged

    def test_the_move_reference_matches_the_library(self):
        reference = (REPOSITORY / 'docs' / 'moves.md').read_text(encoding='utf-8')
        self.assertEqual(reference, dance_moves.markdown(),
                         'Regenerate it: python -m mastersynth moves --markdown > docs/moves.md')


if __name__ == '__main__':
    unittest.main()
