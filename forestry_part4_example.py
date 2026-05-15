"""
Time Series Analysis for Forestry Management (Part 4 of 4)
Building a pipeline for forestry time series analysis
"""

import logging
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import signalplot
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from statsmodels.tsa.arima.model import ARIMA

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)
signalplot.apply(font_family="serif")


@dataclass
class Config:
    csv_path: str = "forest_data.csv"
    time_col: str = "date"


def load_config(config_path=None) -> "Config":
    """Build Config from config.yaml, falling back to dataclass defaults."""
    if config_path is None:
        config_path = Path(__file__).parent / "config.yaml"
    if not config_path.exists():
        return Config()
    with open(config_path) as _f:
        import yaml as _yaml

        raw = _yaml.safe_load(_f) or {}
    _d = raw.get("data", {})
    _m = raw.get("model", {})
    _o = raw.get("output", {})
    return Config(
        csv_path=_d.get("input_file", "forest_data.csv"),
        time_col=_m.get("time_col", "date"),
    )


def load_data(cfg: Config) -> pd.DataFrame:
    """Load forestry time series data"""
    p = Path(cfg.csv_path)
    if not p.exists():
        logger.info("NOTE: Using synthetic data (forest_data.csv not found)")
        dates = pd.date_range("2020-01-01", "2024-12-31", freq="D")
        df = pd.DataFrame(
            {
                "date": dates,
                "tree_growth": np.cumsum(np.random.randn(len(dates)) * 0.1 + 0.05),
                "biomass": 1000 + np.cumsum(np.random.randn(len(dates)) * 5 + 2),
                "temperature": 20
                + 10 * np.sin(np.arange(len(dates)) / 365 * 2 * np.pi)
                + np.random.randn(len(dates)) * 2,
                "humidity": 60
                + 10 * np.cos(np.arange(len(dates)) / 365 * 2 * np.pi)
                + np.random.randn(len(dates)) * 3,
                "wind_speed": 5 + np.random.randn(len(dates)) * 2,
            }
        )
        df["fire_risk"] = (
            (df["temperature"] > 28) & (df["humidity"] < 50) & (df["wind_speed"] > 6)
        ).astype(int)
        return df

    df = pd.read_csv(p)
    df[cfg.time_col] = pd.to_datetime(df[cfg.time_col])
    return df.sort_values(cfg.time_col).reset_index(drop=True)


def plot_tree_growth(df: pd.DataFrame, plot: bool = False):
    """Visualize tree growth over time"""
    if plot:
        plt.figure(figsize=(12, 6))
        plt.plot(df["date"], df["tree_growth"])
        plt.title("Tree Growth Over Time")
        plt.xlabel("Year")
        plt.ylabel("Growth (cm)")
        signalplot.save("forestry_tree_growth.png")


def forecast_biomass(df: pd.DataFrame, plot: bool = False):
    """ARIMA forecast for forest biomass"""
    train_size = int(len(df) * 0.8)
    train = df["biomass"].iloc[:train_size]
    test = df["biomass"].iloc[train_size:]

    model = ARIMA(train, order=(1, 1, 1)).fit()
    forecast = model.forecast(steps=len(test))

    if plot:
        plt.figure(figsize=(12, 6))
        plt.plot(df["date"].iloc[:train_size], train, label="Train")
        plt.plot(df["date"].iloc[train_size:], test, label="Actual", color="green")
        plt.plot(
            df["date"].iloc[train_size:],
            forecast,
            label="Forecast",
            linestyle="--",
            color="red",
        )
        plt.title("Forest Biomass Forecasting")
        plt.xlabel("Date")
        plt.ylabel("Biomass")
        plt.legend()
        signalplot.save("forestry_biomass_forecast.png")


def predict_fire_risk(df: pd.DataFrame, plot: bool = False):
    """Random Forest classifier for fire risk"""
    X = df[["temperature", "humidity", "wind_speed"]]
    y = df["fire_risk"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    accuracy = accuracy_score(y_test, y_pred)
    logger.info(f"\nFire Risk Prediction Accuracy: {accuracy:.2f}")
    logger.info(classification_report(y_test, y_pred))

    importances = model.feature_importances_
    features = ["temperature", "humidity", "wind_speed"]

    if plot:
        plt.figure(figsize=(8, 6))
        plt.barh(features, importances)
        plt.xlabel("Importance")
        plt.title("Feature Importance for Fire Risk")
        signalplot.save("forestry_fire_risk_features.png")


def main():
    np.random.seed(42)
    cfg = load_config()
    df = load_data(cfg)

    logger.info(f"\nRecords: {len(df)}")
    logger.info(f"Date range: {df['date'].min().date()} to {df['date'].max().date()}")

    plot_tree_growth(df)
    forecast_biomass(df)
    predict_fire_risk(df)

    logger.info(
        "\nOutputs: forestry_tree_growth.png, forestry_biomass_forecast.png, forestry_fire_risk_features.png\n"
    )


if __name__ == "__main__":
    main()
