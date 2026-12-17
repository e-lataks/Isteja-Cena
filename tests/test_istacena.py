import os
import subprocess
import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from models import Dataset, Evaluator, MedianBaseline, best_name, street_key  # noqa: E402

PREDICT = [sys.executable, str(ROOT / "src" / "predict.py")]
GOOD = ["--indekss", "1084", "--platiba", "48", "--istabas", "2", "--stavs", "5", "--stavi", "9",
        "--gads", "1985", "--materials", "betons"]


def run_predict(args):
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    return subprocess.run(PREDICT + args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", env=env)


def replace(args, key, value):
    out = list(args)
    out[out.index(key) + 1] = value
    return out


class StreetKeyTest(unittest.TestCase):
    def test_suffix_and_diacritics_removed(self):
        self.assertEqual(street_key("Ilūkstes iela"), "ilukstes")
        self.assertEqual(street_key("Brīvības gatve"), "brivibas")
        self.assertEqual(street_key("  KRIŠJĀŅA VALDEMĀRA iela "), "krisjana valdemara")

    def test_same_key_for_ss_lv_spelling(self):
        self.assertEqual(street_key("Ilūkstes iela"), street_key("Ilūkstes"))


class MetricsTest(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame({"postal_code": ["1001", "1001", "1002"], "area": [50.0, 50.0, 100.0],
                                "price_m2": [1000.0, 2000.0, 1500.0], "price": [50000.0, 100000.0, 150000.0]})

    def test_baseline_uses_postal_median(self):
        model = MedianBaseline().fit(self.df)
        self.assertEqual(list(model.predict_m2(self.df)), [1500.0, 1500.0, 1500.0])

    def test_unknown_postal_code_gets_overall_median(self):
        model = MedianBaseline().fit(self.df)
        other = pd.DataFrame({"postal_code": ["9999"], "area": [10.0]})
        self.assertEqual(model.predict_m2(other)[0], 1500.0)

    def test_evaluator_metrics(self):
        score = Evaluator(self.df).score(MedianBaseline().fit(self.df))
        self.assertEqual(score["MAE_eur"], round((25000 + 25000 + 0) / 3))
        self.assertEqual(score["MdAPE_proc"], 25.0)

    def test_best_name_tie_uses_mae(self):
        table = pd.DataFrame({"eksperiments": ["E0 Bāzes modelis", "E3", "E4"],
                              "MAE_eur": [1, 15034, 14787], "MdAPE_proc": [10.0, 15.7, 15.7]})
        self.assertEqual(best_name(table), "E4")


class PredictInputTest(unittest.TestCase):
    def test_normal_input(self):
        result = run_predict(GOOD)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Prognozētā darījuma cena", result.stdout)

    def test_rejects_bad_input(self):
        cases = [
            replace(GOOD, "--platiba", "-5"),
            replace(GOOD, "--platiba", "1000"),
            replace(GOOD, "--stavs", "0"),
            replace(GOOD, "--stavs", "12"),
            replace(GOOD, "--indekss", "abc"),
            replace(GOOD, "--gads", "1500"),
        ]
        for args in cases:
            with self.subTest(args=args):
                result = run_predict(args)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Kļūda ievadē", result.stdout + result.stderr)


@unittest.skipUnless((ROOT / "data" / "processed" / "train.csv").exists(), "nav datu (data/processed)")
class DataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)
        cls.data = Dataset()

    def test_test_set_is_later_than_train(self):
        train_last = (self.data.train["deal_year"] * 12 + self.data.train["deal_month"]).max()
        test_first = (self.data.test["deal_year"] * 12 + self.data.test["deal_month"]).min()
        self.assertLessEqual(train_last, test_first)

    def test_no_basements_and_valid_area(self):
        for df in (self.data.train, self.data.test):
            self.assertTrue((df["floor"] >= 1).all())
            self.assertTrue(df["area"].between(15, 250).all())

    def test_street_price_has_no_gaps(self):
        self.assertFalse(self.data.test["street_m2"].isna().any())


class ExtensionSecurityTest(unittest.TestCase):
    def setUp(self):
        self.manifest = (ROOT / "extension" / "manifest.json").read_text(encoding="utf-8")
        self.code = (ROOT / "extension" / "content.js").read_text(encoding="utf-8")

    def test_no_extra_permissions(self):
        self.assertNotIn('"permissions"', self.manifest)
        self.assertNotIn('"host_permissions"', self.manifest)

    def test_runs_only_on_ss_flats(self):
        import json
        matches = json.loads(self.manifest)["content_scripts"][0]["matches"]
        self.assertTrue(all("ss.lv/" in m or "ss.com/" in m for m in matches))

    def test_no_network_requests(self):
        for word in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket"):
            self.assertNotIn(word, self.code)

    def test_page_text_is_escaped(self):
        self.assertIn("escapeHtml(ad.street)", self.code)


if __name__ == "__main__":
    unittest.main(verbosity=2)
