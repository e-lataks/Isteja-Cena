from pathlib import Path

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


class Dataset:
    def __init__(self, data_dir=DATA_DIR):
        self.train = self.load(data_dir / "train.csv")
        self.test = self.load(data_dir / "test.csv")

    @staticmethod
    def load(path):
        df = pd.read_csv(path, dtype={"postal_code": str})
        df["months"] = (df["deal_year"] - 2021) * 12 + df["deal_month"] - 1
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
    def __init__(self, name, estimator, scale=True):
        self.name = name
        num = [SimpleImputer(strategy="median")] + ([StandardScaler()] if scale else [])
        prep = ColumnTransformer([
            ("cat", make_pipeline(SimpleImputer(strategy="most_frequent"),
                                  OneHotEncoder(handle_unknown="ignore", sparse_output=False)), CATEGORICAL),
            ("num", make_pipeline(*num), NUMERIC),
        ])
        self.pipeline = make_pipeline(prep, estimator)

    def fit(self, train):
        self.pipeline.fit(train[FEATURES], train["price_m2"])
        return self

    def predict_m2(self, df):
        return self.pipeline.predict(df[FEATURES])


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


def experiments():
    return [
        MedianBaseline(),
        SklearnModel("E1 Lineārā regresija", LinearRegression()),
        SklearnModel("E2 Gadījuma mežs", RandomForestRegressor(
            n_estimators=200, min_samples_leaf=3, n_jobs=-1, random_state=42), scale=False),
        SklearnModel("E3 Gradientu boostings", HistGradientBoostingRegressor(
            max_iter=500, learning_rate=0.05, random_state=42), scale=False),
    ]
