"""A final song may be repackaged but never rechoreographed (build_dance.final_guard)."""
import copy
import unittest

from mastersynth.build import build_dance

CHART = {'notes': [{'time': 1.0, 'hand': 'left', 'x': -.3, 'y': .2, 'rail': [[1.25, -.2, .3]]},
                   {'time': 1.5, 'hand': 'right', 'x': .3, 'y': -.2}],
         'walls': [{'time': 2.0, 'type': 'side', 'x': .5}], 'crouches': [3.0]}
TIMELINE = {'final': {'date': '2026-12-09', 'reason': 'played and liked'}}


class FinalGuardTests(unittest.TestCase):
    def test_an_identical_chart_passes(self):
        build_dance.final_guard('song', TIMELINE, copy.deepcopy(CHART), copy.deepcopy(CHART))

    def test_rounding_noise_passes(self):
        built = copy.deepcopy(CHART)
        built['notes'][0]['x'] += .0001
        build_dance.final_guard('song', TIMELINE, built, CHART)

    def test_every_change_the_player_meets_is_refused(self):
        changes = [lambda c: c['notes'][1].update(y=.4),
                   lambda c: c['notes'][0]['rail'][0].__setitem__(2, .5),
                   lambda c: c['notes'].pop(),
                   lambda c: c['walls'][0].update(time=2.5),
                   lambda c: c['crouches'].append(4.0)]
        for change in changes:
            built = copy.deepcopy(CHART)
            change(built)
            with self.assertRaises(SystemExit):
                build_dance.final_guard('song', TIMELINE, built, CHART)


if __name__ == '__main__':
    unittest.main()
