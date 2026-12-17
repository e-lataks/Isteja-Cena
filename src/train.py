import time
from pathlib import Path

import joblib
import pandas as pd

from models import Dataset, Evaluator, best_name, experiments

RESULTS_DIR = Path("results")
MODEL_DIR = Path("models")


def save_examples(model, test):
    examples = test[["postal_code", "area", "rooms", "floor", "building_floors", "build_year",
                     "material_group", "price"]].copy()
    examples["prognoze"] = model.predict(test).round()
    examples["kluda_proc"] = ((examples["prognoze"] - examples["price"]).abs() / examples["price"] * 100).round(1)
    examples.sort_values("kluda_proc").iloc[[*range(5), *range(-5, 0)]].to_csv(
        RESULTS_DIR / "mvp_piemeri.csv", index=False)


def main():
    data = Dataset()
    evaluator = Evaluator(data.test)
    models, rows = experiments(), []
    for m in models:
        start = time.time()
        m.fit(data.train)
        rows.append({**evaluator.score(m), "laiks_s": round(time.time() - start, 1)})
        print(f"{m.name}: gatavs")
    table = pd.DataFrame(rows)

    RESULTS_DIR.mkdir(exist_ok=True)
    table.to_csv(RESULTS_DIR / "eksperimenti.csv", index=False)

    name = best_name(table)
    best = next(m for m in models if m.name == name)
    save_examples(best, data.test)
    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(best.pipeline, MODEL_DIR / "best_model.joblib")
    joblib.dump(models[1].pipeline, MODEL_DIR / "linear_regression.joblib")

    print()
    print(table.to_string(index=False))
    gain = (1 - table.set_index("eksperiments").loc[name, "MAE_eur"] / table["MAE_eur"][0]) * 100
    print(f"\nLabākais modelis: {best.name} — par {gain:.1f} % precīzāks (MAE) nekā bāzes modelis.")
    print(f"Testa kopa: {len(data.test)} darījumi. Saglabāts: models/best_model.joblib")


if __name__ == "__main__":
    main()
