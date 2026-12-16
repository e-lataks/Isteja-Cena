from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from models import FEATURES, Dataset

RESULTS = Path("results")
CHARTS = RESULTS / "grafiki"

GROUPS = {
    "Cenas grupa": ("price", [0, 50_000, 100_000, 150_000, 250_000, 10**9],
                    ["< 50k €", "50–100k €", "100–150k €", "150–250k €", "> 250k €"]),
    "Būvniecības gads": ("build_year", [0, 1945, 1960, 1993, 2015, 3000],
                         ["līdz 1945", "1945–1959", "1960–1992", "1993–2014", "2015+"]),
    "Platība": ("area", [0, 40, 60, 80, 120, 1000],
                ["< 40 m²", "40–60 m²", "60–80 m²", "80–120 m²", "> 120 m²"]),
}


def markdown(df, index=True):
    if index:
        df = df.reset_index()
    rows = [list(map(str, df.columns)), ["---"] * len(df.columns)] + df.astype(str).values.tolist()
    return "\n".join("| " + " | ".join(r) + " |" for r in rows)


def errors(model, df):
    pred = model.predict(df[FEATURES]) * df["area"]
    return (pred - df["price"]) / df["price"]


def summary(df, col):
    g = df.groupby(col, observed=True)
    return pd.DataFrame({
        "darījumi": g.size(),
        "E1 MdAPE %": (g["err_e1"].apply(lambda e: e.abs().median()) * 100).round(1),
        "E3 MdAPE %": (g["err_e3"].apply(lambda e: e.abs().median()) * 100).round(1),
        "E3 nobīde %": (g["err_e3"].median() * 100).round(1),
    })


def chart(table, title, name):
    ax = table[["E1 MdAPE %", "E3 MdAPE %"]].plot.bar(figsize=(9, 4.5), color=["#A8B8CC", "#265BDD"], rot=0)
    ax.axhline(20, color="#EF4444", linestyle="--", linewidth=1.2, label="Mērķis 20 %")
    ax.set_title(f"Mediānā kļūda pēc: {title.lower()}")
    ax.set_ylabel("MdAPE, %")
    ax.set_xlabel("")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(CHARTS / name, dpi=150)
    plt.close()


def main():
    test = Dataset().test
    test["err_e1"] = errors(joblib.load("models/linear_regression.joblib"), test)
    test["err_e3"] = errors(joblib.load("models/best_model.joblib"), test)
    CHARTS.mkdir(parents=True, exist_ok=True)

    lines = ["# Kļūdu analīze (testa kopa)", "",
             f"Darījumi: {len(test)}. MdAPE — mediānā kļūda. "
             "Nobīde: + modelis prognozē par augstu, − par zemu.", ""]
    for i, (title, (col, bins, labels)) in enumerate(GROUPS.items(), 1):
        test[title] = pd.cut(test[col], bins=bins, labels=labels, right=False)
        table = summary(test, title)
        name = f"kluda_{i}.png"
        chart(table, title, name)
        lines += [f"## {title}", "", markdown(table), "", f"![{title}](grafiki/{name})", ""]
        print(f"\n{title}\n{table.to_string()}")

    by_zip = summary(test, "postal_code")
    by_zip = by_zip[by_zip["darījumi"] >= 30].sort_values("E3 MdAPE %", ascending=False).head(5)
    lines += ["## 5 pasta indeksi ar lielāko kļūdu (≥ 30 darījumi)", "", markdown(by_zip), ""]
    print(f"\nSliktākie pasta indeksi\n{by_zip.to_string()}")

    worst = test.assign(kluda=(test["err_e3"] * 100).round(1)).sort_values("kluda", key=abs, ascending=False)
    worst = worst[["postal_code", "area", "rooms", "build_year", "price", "kluda"]].head(10)
    lines += ["## 10 lielākās E3 kļūdas", "", markdown(worst, index=False), ""]

    (RESULTS / "kludu_analize.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"\nAtskaite: {RESULTS / 'kludu_analize.md'}, grafiki: {CHARTS}")


if __name__ == "__main__":
    main()
