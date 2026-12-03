import unittest
from forecast import generate, forecast, scores

class ForecastTests(unittest.TestCase):
    def test_reproducibility(self):
        self.assertEqual(generate(17), generate(17))
        self.assertNotEqual(generate(17), generate(18))

    def test_future_changes_cannot_change_frozen_forecast(self):
        history = list(range(130))
        predicted = forecast(history)
        self.assertEqual(predicted, history[-52:-39])
        self.assertEqual(predicted, forecast((history + [999] * 13)[:130]))

    def test_scores_and_zero_denominator(self):
        self.assertAlmostEqual(scores([10, 0], [8, 2])['wape'], .4)
        self.assertIsNone(scores([0, 0], [1, 2])['wape'])

    def test_requires_history(self):
        with self.assertRaises(ValueError):
            forecast([1] * 103)


class CohortTests(unittest.TestCase):
    def test_maturity_excludes_immature_labels(self):
        from cohort import mature_rate
        from datetime import date
        rows = [{'arrival': date(2020, 1, 1), 'segment': 'a', 'event': date(2020, 1, 10)},
                {'arrival': date(2020, 3, 1), 'segment': 'a', 'event': None}]
        self.assertEqual(mature_rate(rows, date(2020, 3, 31), 60, 'a'), 1.0)

if __name__ == '__main__':
    unittest.main()
