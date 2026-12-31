"""Stage 4: machine learning with past information only, compared with Stage 3.

Target: departure of next month's solar radiation from its past monthly average.
2003-2009 tunes settings, 2010-2015 calibrates intervals, 2016-2025 tests.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import RidgeCV
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor

from stage3_baselines import CAL_START, TEST_START, dm_pvalue, intervals

ROOT = Path(__file__).resolve().parents[1]
DATA, FIG = ROOT / "data" / "processed", ROOT / "results" / "figures"
SEED = 42


def read(name):
    return pd.read_csv(DATA / name, parse_dates=["Date"], index_col="Date").asfreq("MS")


def anomaly(series):
    """Value minus the average of the SAME month in EARLIER years only."""
    past_mean = series.groupby(series.index.month).transform(
        lambda x: x.expanding().mean().shift(1))
    return series - past_mean, past_mean


def build():
    y = read("kunar_solar_long_monthly.csv")["ALLSKY_SFC_SW_DWN"]
    weather = read("kunar_weather_long_monthly.csv")
    a, clim = anomaly(y)
    X = pd.DataFrame(index=y.index)
    for lag in (1, 2, 3, 12):                     # shift() = only earlier months
        X[f"solar_anom_lag{lag}"] = a.shift(lag)
    X["solar_anom_mean12"] = a.shift(1).rolling(12, min_periods=6).mean()
    X["month_sin"] = np.sin(2 * np.pi * y.index.month / 12)
    X["month_cos"] = np.cos(2 * np.pi * y.index.month / 12)
    solar_only = list(X.columns)
    for col in ["T2M", "RH2M", "WS10M", "PRECTOTCORR"]:
        X[f"{col}_anom_lag1"] = anomaly(weather[col])[0].shift(1)
    keep = X.notna().all(axis=1) & a.notna()
    scale = y.groupby(y.index.month).transform(lambda x: x.expanding().std().shift(1))
    return y[keep], a[keep], clim[keep], scale[keep], X[keep], solar_only


def models():
    return {
        "Ridge": (make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-2, 4, 25))), {}),
        "Random forest": (RandomForestRegressor(n_estimators=150, random_state=SEED, n_jobs=-1),
                          {"min_samples_leaf": [5, 10, 20], "max_depth": [2, 4]}),
        "XGBoost": (XGBRegressor(random_state=SEED, n_jobs=1, subsample=0.8),
                    {"n_estimators": [25, 75, 150], "max_depth": [1, 2],
                     "learning_rate": [0.01, 0.05]}),
    }


def main():
    y, a, clim, scale, X, solar_only = build()
    tune = X.index < CAL_START
    out = pd.DataFrame({"actual": y, "scale": scale, "Climatology": clim})[CAL_START:]
    chosen = []
    for features, cols in (("solar", solar_only), ("solar+weather", list(X.columns))):
        for name, (model, grid) in models().items():
            label = f"{name} ({features})"
            if grid:
                search = GridSearchCV(model, grid, cv=TimeSeriesSplit(4),
                                      scoring="neg_mean_squared_error").fit(X[cols][tune], a[tune])
                model = search.best_estimator_
                chosen.append({"model": label, **search.best_params_})
            preds = []
            for date in out.index:               # refit on all earlier months
                past = X.index < date
                model.fit(X.loc[past, cols], a[past])
                preds.append(clim[date] + model.predict(X.loc[[date], cols])[0])
            out[label] = preds
            print("done", label, flush=True)
    out.to_csv(DATA / "stage4_forecasts.csv")
    pd.DataFrame(chosen).to_csv(DATA / "stage4_settings.csv", index=False)

    test = out[TEST_START:]
    ref = test["actual"] - test["Climatology"]
    points, cover = [], []
    for name in out.columns[2:]:
        e = test["actual"] - test[name]
        rmse = np.sqrt((e**2).mean())
        points.append({"model": name, "MAE": e.abs().mean(), "RMSE": rmse,
                       "R2": 1 - (e**2).sum() / ((test.actual - test.actual.mean())**2).sum(),
                       "skill_vs_climatology": 1 - rmse / np.sqrt((ref**2).mean()),
                       "DM_p_vs_climatology": np.nan if name == "Climatology" else dm_pvalue(e, ref)})
        for level in (0.8, 0.9):
            low, high = intervals(out, name, level, False)
            inside = (test.actual >= low) & (test.actual <= high)
            cover.append({"model": name, "nominal": level, "coverage": inside.mean(),
                          "mean_width": (high - low).mean()})
    points = pd.DataFrame(points).round(4); cover = pd.DataFrame(cover).round(4)
    points.to_csv(DATA / "stage4_point_accuracy.csv", index=False)
    cover.to_csv(DATA / "stage4_intervals.csv", index=False)
    print(points.to_string(index=False)); print(cover.to_string(index=False))

    # Which inputs matter (random forest, fitted on data before the test years)
    train = X.index < TEST_START
    rf = RandomForestRegressor(n_estimators=500, min_samples_leaf=10, max_depth=4,
                               random_state=SEED).fit(X[train], a[train])
    from sklearn.inspection import permutation_importance
    imp = permutation_importance(rf, X[~train], a[~train], n_repeats=30, random_state=SEED,
                                 scoring="neg_mean_squared_error")
    pd.DataFrame({"feature": X.columns, "increase_in_mse": imp.importances_mean,
                  "std": imp.importances_std}).sort_values(
        "increase_in_mse", ascending=False).round(5).to_csv(
        DATA / "stage4_importance.csv", index=False)

    best = points[points.model != "Climatology"].sort_values("RMSE").model.iloc[0]
    low, high = intervals(out, "Climatology", 0.9, False)
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
    top.fill_between(test.index, low, high, alpha=0.25, label="90% interval (climatology)")
    top.plot(test.index, test.actual, color="black", label="NASA estimate")
    top.plot(test.index, test[best], label=best)
    top.set_ylabel("kWh/m2/day"); top.legend(fontsize=8)
    bottom.bar(test.index, test.actual - test[best], width=25)
    bottom.set_ylabel(f"Error of {best}")
    fig.tight_layout(); fig.savefig(FIG / "stage4_forecast_and_residuals.png", dpi=200)


if __name__ == "__main__":
    main()
