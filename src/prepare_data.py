import re
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
OUT_DIR = Path("data/processed")
REPORT_FILE = Path("results/datu_atskaite.md")
TEST_SHARE = 0.20
MIN_DATE = "2021-01-01"

COLUMNS = {
    "deal_id": ["Darījuma ID"],
    "object_type": ["Darījuma objekta sastāva apzīmējums", "Objekts"],
    "address": ["Adreses standartpieraksts", "Adreses pieraksts"],
    "city": ["Pilsēta"],
    "date": ["Darījuma datums"],
    "price": ["Darījuma summa", "Darījuma summa, EUR"],
    "building_use_code": ["(B) Būves galvenā lietošanas veida kods", "Būves lietošanas veida kods"],
    "building_floors": ["(B) Virszemes stāvu skaits", "Būves virszemes stāvu skaits"],
    "material": ["(B) Ārsienu un karkasu materiāls(saraksts)", "Būves ārsienu materiāla nosaukums"],
    "build_years": ["(B) Ekspluatācijas uzsākšanas gads(saraksts)", "Būves ekspluatācijas uzsākšanas gads"],
    "floor": ["Zemākais stāvs", "Telpu grupas zemākais stāvs"],
    "area": ["Dzīvokļa platība", "Dzīvokļa kopplatība, m2"],
    "flats_in_deal": ["Dzīvokļu skaits darījumā", "Dzīvokļu skaits (viena darījuma ietvaros)"],
    "share_num": ["Daļas(skaitītājs)", "Telpu grupas daļas(skaitītājs)"],
    "share_den": ["Daļas(saucējs)", "Telpu grupas daļas(saucējs)"],
    "rooms": ["Dzīvojamo telpu skaits", "Istabu skaits dzīvoklī"],
}
NUMERIC = ["price", "area", "floor", "building_floors", "rooms", "flats_in_deal", "share_num", "share_den"]

MATERIAL_GROUPS = [
    ("kiegelis", "ķieģeļ"),
    ("vieglbetons", "vieglbeton|gāzbeton|arbolīt|keramzīt|bloki"),
    ("betons", "dzelzsbeton|betons|monolīt|panel"),
    ("koks", "kok|baļķ|brus"),
]

KEEP = ["deal_id", "date", "deal_year", "deal_month", "postal_code", "street",
        "area", "rooms", "floor", "building_floors", "is_first_floor", "is_last_floor",
        "build_year", "renovated", "material_group", "price", "price_m2"]


def read_file(f):
    problems = []
    for enc in ["utf-8-sig", "utf-16", "cp1257"]:
        for sep in [",", ";", "\t"]:
            try:
                df = pd.read_csv(f, dtype=str, sep=sep, encoding=enc, encoding_errors="replace",
                                 na_values=["NULL"], on_bad_lines="skip")
            except Exception as e:
                problems.append(f"{enc} '{sep}': {str(e)[:150]}")
                continue
            df.columns = [c.replace("_DTG_Z_E", "").replace("_DTG", "").strip().strip('"') for c in df.columns]
            rename = {next(o for o in olds if o in df.columns): new
                      for new, olds in COLUMNS.items() if any(o in df.columns for o in olds)}
            if len(rename) == len(COLUMNS):
                return df[list(rename)].rename(columns=rename)
            missing = [n for n in COLUMNS if n not in rename.values()]
            problems.append(f"{enc} '{sep}': nav kolonnu {missing}")
    raise ValueError(f"Neizdevās nolasīt {f.name}:\n  " + "\n  ".join(problems))


def load_raw():
    files = sorted(RAW_DIR.glob("TG*.csv"))
    if not files:
        raise FileNotFoundError(f"Mapē {RAW_DIR} nav atrasts neviens TG*.csv fails.")
    tables = []
    for f in files:
        print(f"Lasa {f.name}...")
        tables.append(read_file(f))
        print(f"  {len(tables[-1])} rindas")
    return pd.concat(tables, ignore_index=True)


def clean(df, log):
    log.append(("Sākumā", 0, len(df)))

    def step(name, mask):
        log.append((name, int((~mask).sum()), int(mask.sum())))
        return df[mask].copy()

    df = step("Dublikāti", ~df["deal_id"].str.strip().duplicated())
    for col in NUMERIC:
        df[col] = pd.to_numeric(df[col].str.replace(" ", "").str.replace(",", "."), errors="coerce")
    df["date"] = pd.to_datetime(df["date"].str.strip(), format="%d.%m.%Y", errors="coerce")
    for col in ["object_type", "building_use_code", "city"]:
        df[col] = df[col].str.strip()

    df = step("Nav dzīvoklis (garāžas, telpas)", df["object_type"] == "Dz")
    df = step("Nav daudzdzīvokļu māja", df["building_use_code"] == "1122")
    df = step("Nav Rīga", df["city"] == "Rīga")
    df = step("Vairāki dzīvokļi vienā darījumā", df["flats_in_deal"] == 1)
    df = step("Pārdota tikai daļa", df["share_num"] == df["share_den"])
    df = step("Trūkst cenas, platības vai datuma", df[["price", "area", "date"]].notna().all(axis=1))
    df = step(f"Darījums pirms {MIN_DATE}", df["date"] >= MIN_DATE)
    df = step("Pagrabs vai cokolstāvs (stāvs < 1)", df["floor"].isna() | (df["floor"] >= 1))
    df = step("Neticama platība (ārpus 15–250 m²)", df["area"].between(15, 250))
    df["price_m2"] = df["price"] / df["area"]
    df = step("Neticama cena par m² (ārpus 200–8000 €)", df["price_m2"].between(200, 8000))
    low, high = df["price_m2"].quantile([0.01, 0.99])
    return step("Ārkārtīgi lēti vai dārgi (1 % katrā galā)", df["price_m2"].between(low, high))


def material_group(text):
    text = re.split(r",\s*(?=\d)", str(text).lower())[0]
    return next((g for g, pattern in MATERIAL_GROUPS if re.search(pattern, text)), "cits")


def add_features(df):
    years = df["build_years"].fillna("").str.findall(r"\d{4}")
    df["build_year"] = years.apply(lambda y: int(min(y)) if y else None)
    df["renovated"] = (years.str.len() > 1).astype(int)
    df["material_group"] = df["material"].apply(material_group)
    df["is_first_floor"] = (df["floor"] == 1).astype(int)
    df["is_last_floor"] = (df["floor"] == df["building_floors"]).astype(int)
    df["postal_code"] = df["address"].str.extract(r"LV-(\d{4})")[0]
    df["street"] = df["address"].str.extract(r"^(\D+?)\s+\d")[0]
    df["deal_year"] = df["date"].dt.year
    df["deal_month"] = df["date"].dt.month
    return df[KEEP]


def write_report(log, train, test):
    period = lambda d: f"{d['date'].min():%d.%m.%Y}–{d['date'].max():%d.%m.%Y}"
    lines = ["# Datu sagatavošanas atskaite", "", "| Solis | Izdzēstas rindas | Palika |", "|---|---|---|"]
    lines += [f"| {n} | {r} | {k} |" for n, r, k in log]
    lines += ["",
              f"Apmācības kopa: {len(train)} darījumi ({period(train)})",
              f"Testa kopa: {len(test)} darījumi ({period(test)})",
              "",
              f"Mediānā cena par m² (apmācības kopa): {train['price_m2'].median():.0f} €"]
    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text("\n".join(lines), encoding="utf-8")


def main():
    log = []
    df = add_features(clean(load_raw(), log))
    df = df.sort_values(["date", "deal_id"]).reset_index(drop=True)
    cut = int(len(df) * (1 - TEST_SHARE))
    train, test = df.iloc[:cut], df.iloc[cut:]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    train.to_csv(OUT_DIR / "train.csv", index=False)
    test.to_csv(OUT_DIR / "test.csv", index=False)
    write_report(log, train, test)

    for n, r, k in log:
        print(f"{n:45s} -{r:6d}  palika {k}")
    print(f"\nApmācības kopa: {len(train)}, testa kopa: {len(test)}\nAtskaite saglabāta: {REPORT_FILE}")


if __name__ == "__main__":
    main()