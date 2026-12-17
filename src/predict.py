import argparse
import sys
from datetime import date

import joblib
import pandas as pd

MODEL_FILE = "models/linear_regression.joblib"

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

parser = argparse.ArgumentParser(description="Dzīvokļa cenas prognoze")
parser.add_argument("--indekss", required=True, help="Pasta indekss bez LV-, piem. 1021")
parser.add_argument("--platiba", type=float, required=True)
parser.add_argument("--istabas", type=int, required=True)
parser.add_argument("--stavs", type=int, required=True)
parser.add_argument("--stavi", type=int, required=True, help="Mājas stāvu skaits")
parser.add_argument("--gads", type=int, required=True, help="Mājas būvniecības gads")
parser.add_argument("--materials", default="betons", choices=["betons", "kiegelis", "vieglbetons", "koks", "cits"])
parser.add_argument("--cena", type=float, help="Sludinājuma cena salīdzināšanai")
a = parser.parse_args()

errors = []
if not (a.indekss.isdigit() and len(a.indekss) == 4):
    errors.append("pasta indeksam jābūt 4 cipariem, piem. 1021")
if not 15 <= a.platiba <= 250:
    errors.append("platībai jābūt 15–250 m²")
if a.istabas < 1:
    errors.append("istabu skaitam jābūt vismaz 1")
if a.stavs < 1:
    errors.append("pagraba stāvus modelis nevērtē (stāvam jābūt vismaz 1)")
if a.stavs > a.stavi:
    errors.append("stāvs nevar būt lielāks par mājas stāvu skaitu")
if not 1800 <= a.gads <= date.today().year + 2:
    errors.append("neticams būvniecības gads")
if errors:
    parser.exit(1, "Kļūda ievadē:\n  - " + "\n  - ".join(errors) + "\n")

today = date.today()
flat = pd.DataFrame([{
    "postal_code": a.indekss, "material_group": a.materials, "area": a.platiba, "rooms": a.istabas,
    "floor": a.stavs, "building_floors": a.stavi, "is_first_floor": int(a.stavs == 1),
    "is_last_floor": int(a.stavs == a.stavi), "build_year": a.gads, "renovated": 0,
    "months": (today.year - 2021) * 12 + today.month - 1,
}])

model = joblib.load(MODEL_FILE)
known = model[0].named_transformers_["cat"][-1].categories_[0]
if a.indekss not in known:
    print(f"Brīdinājums: indekss {a.indekss} nav apmācības datos, prognoze būs mazāk precīza.")
price = model.predict(flat)[0] * a.platiba
print(f"Prognozētā darījuma cena: {price:,.0f} € ({price / a.platiba:,.0f} €/m²)".replace(",", " "))
if a.cena:
    diff = (a.cena - price) / price * 100
    verdict = "dārgāk par tirgu" if diff > 10 else "lētāk par tirgu" if diff < -10 else "atbilst tirgum"
    print(f"Sludinājuma cena {a.cena:,.0f} € ir par {diff:+.0f} % — {verdict}".replace(",", " "))
