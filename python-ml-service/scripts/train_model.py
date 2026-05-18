"""Train salary prediction model from Glassdoor Kaggle dataset.

Expected dataset path:
    ../data/glassdoor_jobs.csv

Output model path:
    ../models/salary_model.pkl
"""

from __future__ import annotations

import re
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "glassdoor_jobs.csv"
MODEL_PATH = BASE_DIR / "models" / "salary_model.pkl"

FEATURES = [
    "Rating",
    "Size",
    "Type of ownership",
    "Industry",
    "Sector",
    "Revenue",
    "Job Title",
    "Location",
]
TARGET = "average_salary"


def clean_salary_estimate(value: object) -> float | None:
    """Convert salary text like '$53K-$91K (Glassdoor est.)' into average yearly salary.

    The Kaggle dataset usually stores salary in thousands per year. This function
    returns a full salary number, for example 72_000 instead of 72.
    """
    if pd.isna(value):
        return None

    text = str(value).strip()
    if not text or text == "-1":
        return None

    text = text.lower()
    text = re.sub(r"\([^)]*\)", "", text)  # remove '(Glassdoor est.)'
    text = text.replace("per hour", "").replace("employer provided salary:", "")
    text = text.replace("$", "").replace("k", "")
    text = text.replace(",", "").strip()

    numbers = re.findall(r"\d+(?:\.\d+)?", text)
    if not numbers:
        return None

    salaries = [float(number) for number in numbers[:2]]
    if len(salaries) == 1:
        average_salary_in_k = salaries[0]
    else:
        average_salary_in_k = sum(salaries) / len(salaries)

    return average_salary_in_k * 1000


def normalize_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize common missing value markers from the dataset."""
    df = df.copy()
    df = df.replace({-1: np.nan, "-1": np.nan, "Unknown": np.nan, "": np.nan})
    return df


def load_and_prepare_dataset() -> tuple[pd.DataFrame, pd.Series]:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}\n"
            "Download it from Kaggle and save it as data/glassdoor_jobs.csv"
        )

    df = pd.read_csv(DATA_PATH)
    df = normalize_missing_values(df)

    if "Salary Estimate" not in df.columns:
        raise ValueError("Column 'Salary Estimate' not found in dataset.")

    missing_features = [column for column in FEATURES if column not in df.columns]
    if missing_features:
        raise ValueError(f"Missing required feature columns: {missing_features}")

    df[TARGET] = df["Salary Estimate"].apply(clean_salary_estimate)
    df = df.dropna(subset=[TARGET])

    X = df[FEATURES].copy()
    y = df[TARGET].copy()

    return X, y


def build_pipeline() -> Pipeline:
    numeric_features = ["Rating"]
    categorical_features = [
        column for column in FEATURES if column not in numeric_features
    ]

    numeric_transformer = Pipeline(
        steps=[("imputer", SimpleImputer(strategy="median"))]
    )

    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", numeric_transformer, numeric_features),
            ("categorical", categorical_transformer, categorical_features),
        ]
    )

    model = RandomForestRegressor(
        n_estimators=200,
        random_state=42,
        n_jobs=-1,
    )

    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model),
        ]
    )


def main() -> None:
    X, y = load_and_prepare_dataset()

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
    )

    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "pipeline": pipeline,
            "features": FEATURES,
            "target": TARGET,
            "metrics": {
                "mae": mae,
                "r2_score": r2,
            },
        },
        MODEL_PATH,
    )

    print("Training complete")
    print(f"Rows used: {len(X)}")
    print(f"MAE: {mae:.2f}")
    print(f"R2 score: {r2:.4f}")
    print(f"Model saved to: {MODEL_PATH}")


if __name__ == "__main__":
    main()
