import unittest

from economy import UtilityScoringEngine


class TestUtilityEngine(unittest.TestCase):
    def setUp(self):
        self.engine = UtilityScoringEngine()

    def test_calculate_utility_success(self):
        # Case: User accepts + fast execution + tests pass
        score = self.engine.calculate_utility("accept", 1.2, True)
        self.assertEqual(score, 1.0) # (0.7 * 1.0) + (0.3 * 1.0) = 1.0

    def test_calculate_utility_failure(self):
        # Case: User rejects + slow execution + tests fail
        score = self.engine.calculate_utility("reject", 5.0, False)
        self.assertEqual(score, -0.85) # (0.7 * -1.0) + (0.3 * -0.5) = -0.85

    def test_calculate_utility_neutral(self):
        # Case: No feedback + normal execution + tests pass
        score = self.engine.calculate_utility("none", 1.5, True)
        self.assertEqual(score, 0.3) # (0.7 * 0.0) + (0.3 * 1.0) = 0.3

if __name__ == "__main__":
    unittest.main()
