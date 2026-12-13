import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from waterfall import simulate


class SimulateTests(unittest.TestCase):
    def test_full_waterfall(self):
        result = simulate(
            100_000, fee_percent=20, advance_cents=10_000,
            splits={"Artist": 70, "Label": 30},
        )
        self.assertEqual(result["distributor_fee_cents"], 20_000)
        self.assertEqual(result["recouped_cents"], 10_000)
        self.assertEqual(result["net_distributable_cents"], 70_000)
        self.assertEqual(result["payouts_cents"], {"Artist": 49_000, "Label": 21_000})

    def test_advance_recoupment_is_capped_by_available_money(self):
        result = simulate(
            10_000, fee_percent=50, advance_cents=8_000,
            splits={"Artist": 100},
        )
        self.assertEqual(result["recouped_cents"], 5_000)
        self.assertEqual(result["advance_remaining_cents"], 3_000)
        self.assertEqual(result["payouts_cents"], {"Artist": 0})

    def test_payouts_always_add_up_to_the_cent(self):
        result = simulate(101, splits={"A": 33.33, "B": 33.33, "C": 33.34})
        self.assertEqual(sum(result["payouts_cents"].values()), 101)

    def test_splits_must_total_100(self):
        with self.assertRaises(ValueError):
            simulate(1_000, splits={"Artist": 70})

    def test_negative_gross_is_rejected(self):
        with self.assertRaises(ValueError):
            simulate(-1, splits={"Artist": 100})


if __name__ == "__main__":
    unittest.main()
