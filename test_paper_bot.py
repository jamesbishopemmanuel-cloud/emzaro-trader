import unittest

from paper_bot import moving_average, run_backtest


class PaperBotTests(unittest.TestCase):
    def test_moving_average(self):
        self.assertIsNone(moving_average([1.0, 2.0], 3, 1))
        self.assertEqual(moving_average([1.0, 2.0, 3.0], 2, 2), 2.5)

    def test_backtest_keeps_cash_nonnegative(self):
        prices = [(str(i), float(p)) for i, p in enumerate([10, 9, 8, 9, 11, 12, 10, 8, 7])]
        result = run_backtest(prices, starting_cash=1000, fast_window=2, slow_window=3)
        self.assertGreaterEqual(result["final_equity"], 0)
        self.assertTrue(all(t.quantity >= 0 for t in result["trades"]))

    def test_invalid_windows_rejected(self):
        with self.assertRaises(ValueError):
            run_backtest([("1", 1), ("2", 2), ("3", 3)], fast_window=3, slow_window=2)


if __name__ == "__main__":
    unittest.main()
