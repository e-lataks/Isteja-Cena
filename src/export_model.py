import json
import re
import unicodedata
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

MODEL_FILE = Path("models/linear_regression.joblib")
TRAIN_FILE = Path("data/processed/train.csv")
RESULTS_FILE = Path("results/eksperimenti.csv")
OUT_FILE = Path("extension/model.js")

STREET_SUFFIX = r"\s+(iela|gatve|prospekts|bulvaris|soseja|laukums|krastmala|aleja|dambis|linija|cels|skerslinija)$"


def street_key(name):
    name = unicodedata.normalize("NFD", str(name).strip().lower())
    name = "".join(ch for ch in name if not unicodedata.combining(ch))
    return re.sub(STREET_SUFFIX, "", name).strip()


def street_map(train):
    df = train.dropna(subset=["street", "postal_code"]).copy()
    df["key"] = df["street"].map(street_key)
    top = df.groupby(["key", "postal_code"]).size().reset_index(name="n")
    full = top.sort_values("n", ascending=False).drop_duplicates("key")
    top["last"] = top["key"].str.split().str[-1]
    last = top.groupby(["last", "postal_code"])["n"].sum().reset_index()
    last = last.sort_values("n", ascending=False).drop_duplicates("last")
    return dict(zip(full["key"], full["postal_code"])), dict(zip(last["last"], last["postal_code"]))


def export(model, train):
    prep, reg = model[0], model[-1]
    cat_pipe, num_pipe = prep.named_transformers_["cat"], prep.named_transformers_["num"]
    cat_cols, num_cols = prep.transformers_[0][2], prep.transformers_[1][2]
    cat_imp, onehot = cat_pipe[0], cat_pipe[-1]
    num_imp, scaler = num_pipe[0], num_pipe[-1]

    coef = list(reg.coef_)
    categorical = {}
    for col, fill, cats in zip(cat_cols, cat_imp.statistics_, onehot.categories_):
        categorical[col] = {"fill": str(fill), "weights": {str(c): coef.pop(0) for c in cats}}
    numeric = {col: {"fill": float(f), "mean": float(m), "scale": float(s), "weight": coef.pop(0)}
               for col, f, m, s in zip(num_cols, num_imp.statistics_, scaler.mean_, scaler.scale_)}

    streets, streets_last = street_map(train)
    results = pd.read_csv(RESULTS_FILE).set_index("eksperiments").iloc[-1]
    return {
        "intercept": float(reg.intercept_),
        "categorical": categorical,
        "numeric": numeric,
        "streets": streets,
        "streets_last_word": streets_last,
        "quality": {"MAE_eur": int(results["MAE_eur"]), "MdAPE_proc": float(results["MdAPE_proc"])},
    }


def manual_predict(m, row):
    total = m["intercept"]
    for col, c in m["categorical"].items():
        value = row[col] if pd.notna(row[col]) else c["fill"]
        total += c["weights"].get(str(value), 0)
    for col, n in m["numeric"].items():
        value = row[col] if pd.notna(row[col]) else n["fill"]
        total += (value - n["mean"]) / n["scale"] * n["weight"]
    return total


def main():
    model = joblib.load(MODEL_FILE)
    train = pd.read_csv(TRAIN_FILE, dtype={"postal_code": str})
    train["months"] = (train["deal_year"] - 2021) * 12 + train["deal_month"] - 1
    m = export(model, train)

    sample = train.sample(200, random_state=42)
    features = list(m["categorical"]) + list(m["numeric"])
    expected = model.predict(sample[features])
    actual = np.array([manual_predict(m, r) for _, r in sample.iterrows()])
    diff = np.abs(expected - actual).max()
    if diff > 1e-6:
        raise SystemExit(f"Eksportētais modelis atšķiras no oriģinālā (maks. starpība {diff})")

    OUT_FILE.parent.mkdir(exist_ok=True)
    OUT_FILE.write_text("const ISTA_MODEL = " + json.dumps(m, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"Modelis eksportēts: {OUT_FILE} ({OUT_FILE.stat().st_size // 1024} KB)")
    print(f"Pārbaude: 200 prognozes sakrīt ar oriģinālo modeli (maks. starpība {diff:.1e} €/m²)")
    print(f"Ielas kartē: {len(m['streets'])}")


if __name__ == "__main__":
    main()
