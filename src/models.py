import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

DATA_DIR = Path("data/processed")
CATEGORICAL = ["postal_code", "material_group"]
NUMERIC = ["area", "rooms", "floor", "building_floors", "is_first_floor", "is_last_floor",
           "build_year", "renovated", "months"]
FEATURES = CATEGORICAL + NUMERIC
STREET_SUFFIX = r"\s+(iela|gatve|prospekts|bulvaris|soseja|laukums|krastmala|aleja|dambis|linija|cels|skerslinija)$"


def street_key(name):
    name = unicodedata.normalize("NFD", str(name).strip().lower())
    name = "".join(ch for ch in name if not unicodedata.combining(ch))
    return re.sub(STREET_SUFFIX, "", name).strip()


class Dataset:
    def __init__(self, data_dir=DATA_DIR):
        self.train = self.load(data_dir / "train.csv")
        self.test = self.load(data_dir / "test.csv")
        self.add_street_price()

    @staticmethod
    def street_table(df, k=5):
        zip_m2 = df.groupby("postal_code")["price_m2"].median()
        g = df.groupby(["postal_code", "street_key"])["price_m2"].agg(["median", "size"]).reset_index()
        prior = g["postal_code"].map(zip_m2)
        g["street_m2"] = (g["median"] * g["size"] + prior * k) / (g["size"] + k)
        return g.set_index(["postal_code", "street_key"])["street_m2"], zip_m2

    @staticmethod
    def lookup(df, table, zip_m2, overall):
        keys = pd.MultiIndex.from_frame(df[["postal_code", "street_key"]])
        return (pd.Series(table.reindex(keys).to_numpy(), index=df.index)
                .fillna(df["postal_code"].map(zip_m2)).fillna(overall))

    def add_street_price(self, folds=5):
        overall = self.train["price_m2"].median()
        fold = np.arange(len(self.train)) % folds
        self.train["street_m2"] = 0.0
        for f in range(folds):
            part = self.train[fold != f]
            table, zip_m2 = self.street_table(part)
            idx = self.train.index[fold == f]
            self.train.loc[idx, "street_m2"] = self.lookup(self.train.loc[idx], table, zip_m2, overall)
        table, zip_m2 = self.street_table(self.train)
        self.test["street_m2"] = self.lookup(self.test, table, zip_m2, overall)

    @staticmethod
    def load(path):
        df = pd.read_csv(path, dtype={"postal_code": str})
        df["months"] = (df["deal_year"] - 2021) * 12 + df["deal_month"] - 1
        df["street_key"] = df["street"].map(street_key, na_action="ignore")
        return df


class PriceModel:
    name = "Modelis"

    def fit(self, train):
        raise NotImplementedError

    def predict_m2(self, df):
        raise NotImplementedError

    def predict(self, df):
        return self.predict_m2(df) * df["area"]


class MedianBaseline(PriceModel):
    name = "E0 Bāzes modelis"

    def fit(self, train):
        self.medians = train.groupby("postal_code")["price_m2"].median()
        self.overall = train["price_m2"].median()
        return self

    def predict_m2(self, df):
        return df["postal_code"].map(self.medians).fillna(self.overall).to_numpy()


class SklearnModel(PriceModel):
    def __init__(self, name, estimator, scale=True, extra=()):
        self.name = name
        self.features = FEATURES + list(extra)
        num = [SimpleImputer(strategy="median")] + ([StandardScaler()] if scale else [])
        prep = ColumnTransformer([
            ("cat", make_pipeline(SimpleImputer(strategy="most_frequent"),
                                  OneHotEncoder(handle_unknown="ignore", sparse_output=False)), CATEGORICAL),
            ("num", make_pipeline(*num), NUMERIC + list(extra)),
        ])
        self.pipeline = make_pipeline(prep, estimator)

    def fit(self, train):
        self.pipeline.fit(train[self.features], train["price_m2"])
        return self

    def predict_m2(self, df):
        return self.pipeline.predict(df[self.features])


class Evaluator:
    def __init__(self, test):
        self.test = test

    def score(self, model):
        pred = model.predict(self.test)
        error = (pred - self.test["price"]).abs() / self.test["price"]
        return {
            "eksperiments": model.name,
            "MAE_eur": round((pred - self.test["price"]).abs().mean()),
            "MdAPE_proc": round(error.median() * 100, 1),
            "lidz_20proc": round((error <= 0.20).mean() * 100, 1),
        }


def best_name(table):
    ml = table[table["eksperiments"] != "E0 Bāzes modelis"]
    return ml.sort_values(["MdAPE_proc", "MAE_eur"]).iloc[0]["eksperiments"]


def experiments():
    return [
        MedianBaseline(),
        SklearnModel("E1 Lineārā regresija", LinearRegression()),
        SklearnModel("E2 Gadījuma mežs", RandomForestRegressor(
            n_estimators=200, min_samples_leaf=3, n_jobs=-1, random_state=42), scale=False),
        SklearnModel("E3 Gradientu boostings", HistGradientBoostingRegressor(
            max_iter=500, learning_rate=0.05, random_state=42), scale=False),
        SklearnModel("E4 Boostings + ielas cena", HistGradientBoostingRegressor(
            max_iter=500, learning_rate=0.05, random_state=42), scale=False, extra=["street_m2"]),
    ]
