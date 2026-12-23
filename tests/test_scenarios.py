import json
import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path

from waterfall import simulate

ROOT = Path(__file__).resolve().parents[1]


class ScenarioTests(unittest.TestCase):
    def test_shared_examples(self):
        cases = json.loads((ROOT / "examples/scenarios.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(cases), 7)
        for case in cases:
            with self.subTest(case=case["case"]):
                gross, fee, advance, artist = map(Decimal, case["input"])
                result = simulate(
                    int(gross * 100), fee_percent=fee, advance_cents=int(advance * 100),
                    splits={"Artist": artist, "Label": 100 - artist},
                )
                actual = [
                    result["gross_cents"], result["distributor_fee_cents"],
                    result["recouped_cents"], result["net_distributable_cents"],
                    result["payouts_cents"]["Artist"], result["payouts_cents"]["Label"],
                    result["advance_remaining_cents"],
                ]
                self.assertEqual(list(map(str, actual)), case["expected_cents"])
                self.assertEqual(actual[0], actual[1] + actual[2] + actual[4] + actual[5])
                self.assertEqual(int(advance * 100), actual[2] + actual[6])

    def cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "waterfall.py"), *args],
                              text=True, capture_output=True)

    def test_usage_errors(self):
        for gross, fee, split in (
            ("0.009", "0", "100"), ("1e2", "0", "100"), ("-0.001", "0", "100"),
            ("1", "bad", "100"), ("1", "NaN", "100"), ("1", "0", "99"),
            ("1", "0", "Infinity"),
        ):
            with self.subTest(gross=gross, fee=fee, split=split):
                r = self.cli("--gross", gross, "--fee", fee, "--split", "A:" + split)
                self.assertEqual(r.returncode, 2)
                self.assertEqual(r.stdout, "")
                self.assertIn("error:", r.stderr)
                self.assertNotIn("Traceback", r.stderr)

    def test_exact_large_amount(self):
        r = self.cli("--gross", "1" + "0" * 30 + ".01", "--split", "A:100")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("A: 1" + ",000" * 10 + ".01", r.stdout)
