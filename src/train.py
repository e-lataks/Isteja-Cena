from pathlib import Path

import joblib
import pandas as pd

from models import Dataset, Evaluator, SklearnModel, experiments

RESULTS_DIR = Path("results")
MODEL_FILE = Path("models/linear_regression.joblib")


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
    models = [m.fit(data.train) for m in experiments()]
    table = pd.DataFrame([evaluator.score(m) for m in models])

    RESULTS_DIR.mkdir(exist_ok=True)
    table.to_csv(RESULTS_DIR / "eksperimenti.csv", index=False)

    ml = table[[isinstance(m, SklearnModel) for m in models]]
    best = models[ml["MdAPE_proc"].idxmin()]
    save_examples(best, data.test)
    MODEL_FILE.parent.mkdir(exist_ok=True)
    joblib.dump(best.pipeline, MODEL_FILE)

    print(table.to_string(index=False))
    gain = (1 - ml["MAE_eur"].min() / table["MAE_eur"][0]) * 100
    print(f"\nLabākais modelis: {best.name} — par {gain:.1f} % precīzāks (MAE) nekā bāzes modelis.")
    print(f"Testa kopa: {len(data.test)} darījumi. Modelis saglabāts: {MODEL_FILE}")


if __name__ == "__main__":
    main()
