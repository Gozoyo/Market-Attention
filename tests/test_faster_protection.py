import unittest
import numpy as np

from qc.f1_loss_mitigation.protection_rules import drawdown_state, ewma_annual_volatility


class FasterProtectionTests(unittest.TestCase):
    def test_drawdown_entry_and_five_close_recovery(self):
        state = drawdown_state(False, 0, 0.03, 0.03)
        self.assertEqual(state, (True, 0, True, False))
        for count in range(1, 5):
            state = drawdown_state(state[0], state[1], 0.014, 0.03)
            self.assertEqual(state, (True, count, False, False))
        self.assertEqual(drawdown_state(state[0], state[1], 0.014, 0.03),
                         (False, 0, False, True))

    def test_recovery_resets_when_drawdown_is_not_below_half_threshold(self):
        self.assertEqual(drawdown_state(True, 3, 0.015, 0.03), (True, 0, False, False))
        self.assertEqual(drawdown_state(True, 3, 0.014, 0.03), (True, 4, False, False))

    def test_feedback_recovery_uses_three_strict_seventy_five_percent_closes(self):
        state = (True, 0, False, False)
        for count in range(2):
            state = drawdown_state(state[0], state[1], 0.037, 0.05, 0.75, 3)
            self.assertEqual(state, (True, count + 1, False, False))
        self.assertEqual(drawdown_state(state[0], state[1], 0.037, 0.05, 0.75, 3),
                         (False, 0, False, True))
        self.assertEqual(drawdown_state(True, 0, 0.0375, 0.05, 0.75, 3),
                         (True, 0, False, False))

    def test_ewma_uses_252_returns_and_prior_price_pairs(self):
        prices = np.ones((253, 1))
        prices[1:, 0] = np.cumprod(np.full(252, 1.01))
        vol = ewma_annual_volatility(prices, [1.0], 0.94)
        expected = np.sqrt(252) * 0.01
        self.assertAlmostEqual(vol, expected, places=10)

    def test_ewma_rejects_incomplete_or_invalid_history(self):
        self.assertIsNone(ewma_annual_volatility(np.ones((252, 1)), [1.0], 0.94))
        invalid = np.ones((253, 1))
        invalid[10, 0] = np.nan
        self.assertIsNone(ewma_annual_volatility(invalid, [1.0], 0.94))


if __name__ == "__main__":
    unittest.main()
