from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

BASE = Path(__file__).resolve().parent
FEATURES = ["City", "Sqm", "Bedrooms", "Bathrooms"]


def train():
    data = pd.read_csv(BASE / "data" / "housing_az_sqm_azn.csv")
    x_train, x_test, y_train, y_test = train_test_split(
        data[FEATURES], data["PriceAZN"], test_size=0.2, random_state=42,
    )
    preprocess = ColumnTransformer(
        [("city", OneHotEncoder(drop="first", handle_unknown="ignore"), ["City"])],
        remainder="passthrough",
    )
    model = Pipeline([("preprocess", preprocess), ("regression", LinearRegression())])
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    print(f"Təlim: {len(x_train)}, test: {len(x_test)}")
    print(f"MAE: {mean_absolute_error(y_test, predictions):.2f} AZN")
    print(f"R²: {r2_score(y_test, predictions):.4f}")

    model.fit(data[FEATURES], data["PriceAZN"])
    joblib.dump({"model": model, "cities": sorted(data["City"].unique().tolist())},
                BASE / "model.pkl")


if __name__ == "__main__":
    train()
