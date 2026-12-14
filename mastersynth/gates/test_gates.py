"""The dance metrics and the movement audit: what counts as a figure, a run, a plain pair or a flag."""

import unittest
from unittest.mock import patch

from mastersynth.gates import dance_metrics
from mastersynth.gates.audit_charts import movement
from mastersynth.gates.dance_metrics import challenge_report, figure_windows, rail_only_windows, same_spot, swing_runs, turn_runs
from mastersynth.shared.fixtures import REPOSITORY, rendered


class GateTests(unittest.TestCase):
    def test_audit_checks_opposing_hands_during_a_hold(self):
        for rail_hand, tap_hand, mirror in (('left', 'right', 1), ('right', 'left', -1)):
            with self.subTest(rail_hand=rail_hand):
                rail = {'time': 0, 'hand': rail_hand, 'x': .42 * mirror, 'y': -.3,
                        'rail': [[1, .42 * mirror, -.3]]}
                taps = [{'time': seconds, 'hand': tap_hand, 'x': -.42 * mirror, 'y': .3}
                        for seconds in (.1, .3, .5)]
                warnings = movement({'notes': [rail, *taps]})
                self.assertIn('opposing rail and repeated hits', {warning[0] for warning in warnings})
                self.assertEqual(sum(reason == 'wide crossed hands' for reason, _, _ in warnings), 3)
                rail['x'] *= -1
                rail['rail'][0][1] *= -1
                for tap in taps:
                    tap['x'] *= -1
                self.assertFalse(movement({'notes': [rail, *taps]}))


    def test_crouch_clearance_checks_the_middle_of_a_rail(self):
        rail = {'time': 0, 'hand': 'left', 'x': -.3, 'y': -.25,
                'rail': [[.5, -.3, .25], [1, -.3, -.25]]}
        warnings = movement({'notes': [rail], 'crouches': [.5]})
        self.assertIn(('left above crouch wall', .5, .25), warnings)
        rail['rail'][0][2] = -.25
        self.assertFalse(movement({'notes': [rail], 'crouches': [{'time': .5}]}))


    def test_many_stationary_targets_fail_the_dance_challenge(self):
        notes = [{'time': tick / 8, 'hand': hand, 'x': x, 'y': 0}
                 for tick in range(321) for hand, x in (('left', -.25), ('right', .25))]
        with patch('builtins.print'):
            failures = challenge_report({'notes': notes})
        self.assertIn('opening movement', failures)
        self.assertIn('dance passage in the second half', failures)
        self.assertIn('crossover with left above right', failures)
        self.assertIn('crossover with right above left', failures)


    def test_full_size_windmill_counts_and_a_side_step_does_not(self):
        rotations, windmills = turn_runs(rendered('double_windmill'), .5)
        self.assertGreaterEqual(rotations, 1)
        self.assertGreaterEqual(windmills, 1)
        self.assertGreaterEqual(turn_runs(rendered('chop_rotation'), .5)[0], 1)
        self.assertEqual(turn_runs(rendered('cross_step'), .5), (0, 0))


    def test_pendulum_swings_count_and_a_side_step_does_not(self):
        self.assertGreaterEqual(swing_runs(rendered('pendulum'), .5), 1)
        self.assertGreaterEqual(swing_runs(rendered('scoop_pendulum'), .5), 1)
        self.assertEqual(swing_runs(rendered('cross_step'), .5), 0)


    def test_rail_figures_count_and_pair_after_pair_flow_does_not(self):
        for name in ('fist_pump', 'seesaw_flap', 'arm_circles', 'twin_loop', 'double_windmill', 'butterfly',
                     'cross_punch'):
            with self.subTest(name=name):
                figure, plain, _ = figure_windows(rendered(name, repeat=4), .5)
                self.assertGreaterEqual(figure, 90)
                self.assertEqual(plain, 0)
        figure, plain, paired = figure_windows(rendered('spring_step', repeat=3), .5)
        self.assertEqual(figure, 0)
        self.assertGreaterEqual(plain, 90)
        self.assertGreater(paired, 90)


    def test_same_spot_taps_and_rail_only_stretches_are_measured(self):
        def note(time, hand, x, y, rail=()):
            return {'time': time, 'hand': hand, 'x': x, 'y': y, 'rail': list(rail)}
        flaps = [note(t, 'left', -.1, 0, [(t + .2, -.5, -.3), (t + .38, -.2, -.05)]) for t in (0, .5, 1, 1.5)]
        self.assertEqual(same_spot(flaps, .5), 100)
        loop = [note(0, 'both', 0, 0, [(t / 10, 0, 0) for t in range(1, 40)]), note(4, 'both', .5, 0)]
        self.assertGreater(rail_only_windows(loop, .5), 50)


    def test_yellow_swing_and_windmill_sway_count_as_figures(self):
        # yellow_swing: bottom centre, top right, bottom centre, top left (Tonight); two in a row make a swing run.
        self.assertEqual(swing_runs(rendered('yellow_swing', repeat=1), .5), 0)
        self.assertGreaterEqual(swing_runs(rendered('yellow_swing', repeat=2), .5), 1)
        self.assertGreaterEqual(figure_windows(rendered('yellow_swing', repeat=2), .5)[0], 90)
        self.assertGreaterEqual(turn_runs(rendered('windmill_sway', repeat=2), .5)[1], 1)

    def test_the_metric_reference_matches_the_gates(self):
        reference = (REPOSITORY / 'docs' / 'metrics.md').read_text(encoding='utf-8')
        self.assertEqual(reference, dance_metrics.markdown(),
                         'Regenerate it: python -m mastersynth metrics --markdown > docs/metrics.md')


if __name__ == '__main__':
    unittest.main()
