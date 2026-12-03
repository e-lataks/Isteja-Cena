from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

DATA_DIR = Path("data/processed")
RESULTS_DIR = Path("results")
MODEL_FILE = Path("models/linear_regression.joblib")

CATEGORICAL = ["postal_code", "material_group"]
NUMERIC = ["area", "rooms", "floor", "building_floors", "is_first_floor", "is_last_floor",
           "build_year", "renovated", "months"]


def load(name):
    df = pd.read_csv(DATA_DIR / name, dtype={"postal_code": str})
    df["months"] = (df["deal_year"] - 2021) * 12 + df["deal_month"] - 1
    return df


def metrics(name, test, pred_m2):
    pred = pred_m2 * test["area"]
    error = (pred - test["price"]).abs()
    return {
        "eksperiments": name,
        "MAE_eur": round(error.mean()),
        "MdAPE_proc": round((error / test["price"]).median() * 100, 1),
        "lidz_20proc": round((error / test["price"] <= 0.20).mean() * 100, 1),
    }


def baseline(train, test):
    medians = train.groupby("postal_code")["price_m2"].median()
    return test["postal_code"].map(medians).fillna(train["price_m2"].median())


def linear_model():
    prep = ColumnTransformer([
        ("cat", make_pipeline(SimpleImputer(strategy="most_frequent"),
                              OneHotEncoder(handle_unknown="ignore")), CATEGORICAL),
        ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), NUMERIC),
    ])
    return make_pipeline(prep, LinearRegression())


def main():
    train, test = load("train.csv"), load("test.csv")
    features = CATEGORICAL + NUMERIC

    results = [metrics("E0 Bāzes modelis", test, baseline(train, test))]

    model = linear_model()
    model.fit(train[features], train["price_m2"])
    linear_pred = model.predict(test[features])
    results.append(metrics("E1 Lineārā regresija", test, linear_pred))

    RESULTS_DIR.mkdir(exist_ok=True)
    table = pd.DataFrame(results)
    table.to_csv(RESULTS_DIR / "eksperimenti.csv", index=False)

    examples = test[["postal_code", "area", "rooms", "floor", "building_floors", "build_year",
                     "material_group", "price"]].copy()
    examples["prognoze"] = (linear_pred * test["area"]).round()
    examples["kluda_proc"] = ((examples["prognoze"] - examples["price"]).abs() / examples["price"] * 100).round(1)
    examples.sort_values("kluda_proc").iloc[[*range(5), *range(-5, 0)]].to_csv(
        RESULTS_DIR / "mvp_piemeri.csv", index=False)

    MODEL_FILE.parent.mkdir(exist_ok=True)
    joblib.dump(model, MODEL_FILE)

    print(table.to_string(index=False))
    gain = (1 - results[1]["MAE_eur"] / results[0]["MAE_eur"]) * 100
    print(f"\nLineārā regresija ir par {gain:.1f} % precīzāka (MAE) nekā bāzes modelis.")
    print(f"Testa kopa: {len(test)} darījumi. Modelis saglabāts: {MODEL_FILE}")


if __name__ == "__main__":
    main()
