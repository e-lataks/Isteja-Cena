import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from models import Dataset, best_name, street_key

MODEL_FILE = Path("models/best_model.joblib")
RESULTS_FILE = Path("results/eksperimenti.csv")
OUT_FILE = Path("extension/model.js")

def street_map(train):
    df = train.dropna(subset=["street", "postal_code"]).copy()
    df["key"] = df["street"].map(street_key)
    top = df.groupby(["key", "postal_code"]).size().reset_index(name="n")
    full = top.sort_values("n", ascending=False).drop_duplicates("key")
    top["last"] = top["key"].str.split().str[-1]
    last = top.groupby(["last", "postal_code"])["n"].sum().reset_index()
    last = last.sort_values("n", ascending=False).drop_duplicates("last")
    return dict(zip(full["key"], full["postal_code"])), dict(zip(last["last"], last["postal_code"]))


def street_prices(train):
    table, zip_m2 = Dataset.street_table(train)
    prices = {f"{pc}|{key}": round(float(v), 2) for (pc, key), v in table.items()}
    return prices, {str(k): round(float(v), 2) for k, v in zip_m2.items()}, round(float(train["price_m2"].median()), 2)


def export_trees(reg):
    trees = []
    for (tree,) in reg._predictors:
        n = tree.nodes
        trees.append({
            "f": [int(i) if not leaf else -1 for i, leaf in zip(n["feature_idx"], n["is_leaf"])],
            "t": [float(x) for x in n["num_threshold"]],
            "l": n["left"].astype(int).tolist(),
            "r": n["right"].astype(int).tolist(),
            "v": [round(float(x), 6) for x in n["value"]],
        })
    return trees


def export(model, train):
    prep, reg = model[0], model[-1]
    cat_pipe, num_pipe = prep.named_transformers_["cat"], prep.named_transformers_["num"]
    cat_cols, num_cols = prep.transformers_[0][2], prep.transformers_[1][2]
    categorical = [{"col": c, "fill": str(f), "cats": [str(x) for x in cats]}
                   for c, f, cats in zip(cat_cols, cat_pipe[0].statistics_, cat_pipe[-1].categories_)]
    numeric = [{"col": c, "fill": float(f)} for c, f in zip(num_cols, num_pipe[0].statistics_)]
    streets, streets_last = street_map(train)
    street_m2, zip_m2, overall = street_prices(train)
    quality = pd.read_csv(RESULTS_FILE).set_index("eksperiments").loc[model_name()]
    return {
        "name": model_name(),
        "categorical": categorical,
        "numeric": numeric,
        "baseline": float(np.ravel(reg._baseline_prediction)[0]),
        "trees": export_trees(reg),
        "streets": streets,
        "streets_last_word": streets_last,
        "street_m2": street_m2,
        "zip_m2": zip_m2,
        "overall_m2": overall,
        "quality": {"MAE_eur": int(quality["MAE_eur"]), "MdAPE_proc": float(quality["MdAPE_proc"])},
    }


def model_name():
    return best_name(pd.read_csv(RESULTS_FILE))


def vector(m, row):
    x = []
    for c in m["categorical"]:
        value = str(row[c["col"]]) if pd.notna(row[c["col"]]) else c["fill"]
        x += [1.0 if value == cat else 0.0 for cat in c["cats"]]
    for n in m["numeric"]:
        x.append(row[n["col"]] if pd.notna(row[n["col"]]) else n["fill"])
    return x


def manual_predict(m, row):
    x, total = vector(m, row), m["baseline"]
    for t in m["trees"]:
        i = 0
        while t["f"][i] >= 0:
            i = t["l"][i] if x[t["f"][i]] <= t["t"][i] else t["r"][i]
        total += t["v"][i]
    return total


def lookup_street_m2(m, row):
    key = f"{row['postal_code']}|{row['street_key']}"
    return m["street_m2"].get(key, m["zip_m2"].get(str(row["postal_code"]), m["overall_m2"]))


def main():
    data = Dataset()
    model = joblib.load(MODEL_FILE)
    m = export(model, data.train)

    sample = data.test.sample(min(200, len(data.test)), random_state=42)
    expected = model.predict(sample)
    actual = np.array([manual_predict(m, r) for _, r in sample.iterrows()])
    diff = np.abs(expected - actual).max()
    if diff > 0.01:
        raise SystemExit(f"Eksportētais modelis atšķiras no oriģinālā (maks. starpība {diff})")
    looked = np.array([lookup_street_m2(m, r) for _, r in sample.iterrows()])
    same = np.mean(np.abs(looked - sample["street_m2"].to_numpy()) < 0.01) * 100

    OUT_FILE.parent.mkdir(exist_ok=True)
    OUT_FILE.write_text("const ISTA_MODEL = " + json.dumps(m, ensure_ascii=False, separators=(",", ":")) + ";\n",
                        encoding="utf-8")
    print(f"Modelis eksportēts: {m['name']} → {OUT_FILE} ({OUT_FILE.stat().st_size // 1024} KB, {len(m['trees'])} koki)")
    print(f"Pārbaude: {len(sample)} prognozes sakrīt ar oriģinālo modeli (maks. starpība {diff:.1e} €/m²)")
    print(f"Ielas cena atrasta pareizi: {same:.0f} % gadījumu")
    print(f"Ielas kartē: {len(m['streets'])}, ielu cenas: {len(m['street_m2'])}")


if __name__ == "__main__":
    main()
