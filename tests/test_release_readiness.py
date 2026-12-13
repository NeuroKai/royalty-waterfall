import unittest
from waterfall import simulate

class RegressionTests(unittest.TestCase):
    def test_invalid_splits(self):
        for splits in ({"A": -1, "B": 101}, {"A": float("nan")}, {"A": float("inf")}, {"": 100}):
            with self.subTest(splits=splits), self.assertRaises(ValueError):
                simulate(100, splits=splits)

    def test_invalid_fee(self):
        for fee in (float("nan"), float("inf"), -1, 101):
            with self.subTest(fee=fee), self.assertRaises(ValueError):
                simulate(100, fee_percent=fee, splits={"A": 100})

    def test_exact_large_total(self):
        total = 10**40 + 1
        result = simulate(total, fee_percent=20, splits={"A": 33.33, "B": 66.67})
        self.assertEqual(result["distributor_fee_cents"] + sum(result["payouts_cents"].values()), total)
        self.assertTrue(all(x >= 0 for x in result["payouts_cents"].values()))

    def test_invalid_amounts(self):
        for amount in (True, 1.5, -1):
            with self.assertRaises(ValueError):
                simulate(amount, splits={"A": 100})
