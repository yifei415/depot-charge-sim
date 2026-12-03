import unittest

from depot import Visit, simulate


class DispatchTests(unittest.TestCase):
    def test_deadline_policy_serves_urgent_arrival(self):
        visits = [Visit("A", 0, 90, 40, 60), Visit("B", 10, 40, 25, 60)]
        fifo, _ = simulate(visits, 60, "fifo")
        deadline, _ = simulate(visits, 60, "deadline")
        self.assertEqual(fifo["B"], 25)
        self.assertEqual(deadline, {"A": 0, "B": 0})

    def test_fractional_final_minute_releases_capacity(self):
        visits = [Visit("A", 0, 1, 0.25, 60), Visit("B", 0, 1, 1, 60)]
        remaining, trace = simulate(visits, 60, "fifo")
        self.assertEqual(trace, [60])
        self.assertEqual(remaining, {"A": 0, "B": 0.25})

    def test_charger_limit_and_departure_boundary(self):
        remaining, trace = simulate([Visit("A", 2, 4, 3, 30)], 100, "fifo")
        self.assertEqual(trace, [0, 0, 30, 30])
        self.assertEqual(remaining["A"], 2)

    def test_empty_shift(self):
        self.assertEqual(simulate([], 60, "deadline"), ({}, []))

    def test_invalid_inputs(self):
        invalid = [Visit("A", 2, 2, 1, 20), Visit("A", 0, 2, -1, 20),
                   Visit("A", 0, 2, 1, float("nan"))]
        for visit in invalid:
            with self.subTest(visit=visit), self.assertRaises(ValueError):
                simulate([visit], 50, "fifo")
        with self.assertRaises(ValueError):
            simulate([], 0, "fifo")
