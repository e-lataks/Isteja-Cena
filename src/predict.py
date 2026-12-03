import argparse
from datetime import date

import joblib
import pandas as pd

MODEL_FILE = "models/linear_regression.joblib"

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

today = date.today()
flat = pd.DataFrame([{
    "postal_code": a.indekss, "material_group": a.materials, "area": a.platiba, "rooms": a.istabas,
    "floor": a.stavs, "building_floors": a.stavi, "is_first_floor": int(a.stavs == 1),
    "is_last_floor": int(a.stavs == a.stavi), "build_year": a.gads, "renovated": 0,
    "months": (today.year - 2021) * 12 + today.month - 1,
}])

price = joblib.load(MODEL_FILE).predict(flat)[0] * a.platiba
print(f"Prognozētā darījuma cena: {price:,.0f} € ({price / a.platiba:,.0f} €/m²)".replace(",", " "))
if a.cena:
    diff = (a.cena - price) / price * 100
    verdict = "dārgāk par tirgu" if diff > 10 else "lētāk par tirgu" if diff < -10 else "atbilst tirgum"
    print(f"Sludinājuma cena {a.cena:,.0f} € ir par {diff:+.0f} % — {verdict}".replace(",", " "))
