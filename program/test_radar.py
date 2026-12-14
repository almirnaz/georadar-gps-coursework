import math
import random
import unittest
from bisect import bisect_left

from radar_core import (accuracy_case, interpolate, lower_bound,
                        make_gps, nearest_trace, validate_gps)
from moisture_demo import fit_linear, training_samples


class RadarTests(unittest.TestCase):
    def test_search_against_library(self):
        rng = random.Random(211)
        for size in (0, 1, 2, 10, 100):
            times = sorted(rng.randrange(-50, 51) for _ in range(size))
            for target in range(-55, 56):
                self.assertEqual(lower_bound(times, target),
                                 bisect_left(times, target))

    def test_nearest_against_full_scan(self):
        times = [0, 4, 12, 24]
        for target in range(-2, 27):
            expected = min(range(len(times)),
                           key=lambda i: abs(times[i]-target))
            self.assertEqual(nearest_trace(times, target), expected)
        self.assertIsNone(nearest_trace([], 0))

    def test_tie_chooses_earlier(self):
        self.assertEqual(nearest_trace([282, 284], 283), 0)

    def test_interpolation_control(self):
        self.assertEqual(interpolate([20, 50], [(4, 2), (10, 8)], 30),
                         (6.0, 4.0))

    def test_interpolation_straight_line(self):
        times = [0, 2, 20]
        points = [(3*t+1, 1-2*t) for t in times]
        for target in range(21):
            x, y = interpolate(times, points, target)
            self.assertAlmostEqual(x, 3*target+1)
            self.assertAlmostEqual(y, 1-2*target)

    def test_empty_and_boundaries(self):
        self.assertIsNone(interpolate([], [], 4))
        self.assertIsNone(interpolate([4], [(1, 2)], 3))
        self.assertIsNone(interpolate([4], [(1, 2)], 5))
        self.assertEqual(interpolate([4], [(1, 2)], 4), (1, 2))

    def test_invalid_gps(self):
        for times, points in [([1], []), ([2, 1], [(0, 0)]*2),
                              ([1, 1], [(0, 0)]*2),
                              ([0], [(math.nan, 0)])]:
            with self.assertRaises(ValueError):
                validate_gps(times, points)

    def test_library_path_same_coordinates(self):
        times, points = make_gps("wave", "random_36")
        for tick in range(-2, 1203):
            self.assertEqual(interpolate(times, points, tick),
                             interpolate(times, points, tick, bisect_left))

    def test_gap_counts_and_repeatability(self):
        for scenario, expected in (("baseline", 121), ("gap_12", 109),
                                   ("gap_36", 85), ("random_36", 85)):
            times, points = make_gps("wave", scenario)
            self.assertEqual(len(times), expected)
            self.assertEqual((times[0], times[-1]), (0, 1200))
            self.assertEqual((times, points), make_gps("wave", scenario))

    def test_line_error_near_zero(self):
        summary, _ = accuracy_case("line", "gap_36")
        self.assertLess(summary["max_m"], 1e-10)

    def test_linear_training(self):
        slope, intercept = fit_linear([(0, 1), (1, 3), (2, 5)])
        self.assertAlmostEqual(slope, 2)
        self.assertAlmostEqual(intercept, 1)

    def test_training_invalid_and_independent(self):
        for pairs in ([], [(1, 2)], [(1, 2), (1, 4)]):
            with self.assertRaises(ValueError):
                fit_linear(pairs)
        self.assertNotEqual(training_samples(40, 2100),
                            training_samples(40, 2101))


if __name__ == "__main__":
    unittest.main(verbosity=2)
