"""Stage 3: one-month-ahead forecasts of solar radiation with prediction intervals.

2001-2009  choose the SARIMA order (never changed afterwards)
2010-2015  collect past forecast errors to calibrate the first intervals
2016-2025  test (120 months). Every forecast uses only earlier months.
"""
import itertools, warnings
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

warnings.filterwarnings("ignore")     # optimiser messages; convergence is not checked
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
CAL_START, TEST_START = "2010-01-01", "2016-01-01"


def choose_sarima(train):
    best = None
    for p, d, q, P, Q in itertools.product((0, 1, 2), (0,), (0, 1), (0, 1), (1,)):
        fit = SARIMAX(train, order=(p, d, q), seasonal_order=(P, 1, Q, 12),
                      trend="n").fit(disp=False)
        if best is None or fit.aic < best[0]:
            best = (fit.aic, (p, d, q), (P, 1, Q, 12))
    return best[1], best[2]


def forecasts(y, order, seasonal):
    rows = []
    for date in y[CAL_START:].index:
        past = y[y.index < date]
        same_month = past[past.index.month == date.month]
        hw = ExponentialSmoothing(past, seasonal="add", seasonal_periods=12,
                                  initialization_method="estimated").fit()
        sar = SARIMAX(past, order=order, seasonal_order=seasonal).fit(disp=False)
        rows.append({"Date": date, "actual": y[date],
                     "scale": same_month.std(),      # typical spread of this month
                     "Climatology": same_month.mean(),
                     "Seasonal naive": same_month.iloc[-1],
                     "Holt-Winters": hw.forecast(1).iloc[0],
                     "SARIMA": sar.forecast(1).iloc[0]})
    return pd.DataFrame(rows).set_index("Date")


def intervals(f, model, level, scaled):
    """Split-conformal style: quantile of the absolute errors made so far."""
    scale = f["scale"] if scaled else pd.Series(1.0, index=f.index)
    errors = (f["actual"] - f[model]).abs() / scale
    half = []
    for date in f[TEST_START:].index:
        past = errors[errors.index < date].to_numpy()
        k = min(int(np.ceil((len(past) + 1) * level)), len(past))
        half.append(np.sort(past)[k - 1] * scale[date])
    test = f[TEST_START:]
    half = np.array(half)
    return test[model] - half, test[model] + half


def dm_pvalue(e_model, e_ref):
    """Diebold-Mariano test for one-step forecasts, squared-error loss."""
    d = e_model**2 - e_ref**2
    stat = d.mean() / np.sqrt(d.var(ddof=1) / len(d))
    return 2 * stats.t.sf(abs(stat), len(d) - 1)


def main():
    y = pd.read_csv(DATA / "kunar_solar_long_monthly.csv", parse_dates=["Date"],
                    index_col="Date")["ALLSKY_SFC_SW_DWN"].asfreq("MS")
    assert not y.isna().any()
    order, seasonal = choose_sarima(y[:"2009-12-31"])
    f = forecasts(y, order, seasonal)
    f.to_csv(DATA / "stage3_forecasts.csv")
    test = f[TEST_START:]
    ref = test["actual"] - test["Climatology"]
    points, cover = [], []
    for model in ["Climatology", "Seasonal naive", "Holt-Winters", "SARIMA"]:
        e = test["actual"] - test[model]
        rmse = np.sqrt((e**2).mean())
        points.append({"model": model, "MAE": e.abs().mean(), "RMSE": rmse,
                       "skill_vs_climatology": 1 - rmse / np.sqrt((ref**2).mean()),
                       "DM_p_vs_climatology": None if model == "Climatology" else dm_pvalue(e, ref)})
        for level, scaled in itertools.product((0.8, 0.9), (False, True)):
            low, high = intervals(f, model, level, scaled)
            y_t, width = test["actual"], high - low
            inside = (y_t >= low) & (y_t <= high)
            a = 1 - level
            score = width + 2/a * ((low - y_t).clip(lower=0) + (y_t - high).clip(lower=0))
            cover.append({"model": model, "nominal": level,
                          "method": "month-scaled" if scaled else "pooled",
                          "coverage": inside.mean(), "mean_width": width.mean(),
                          "interval_score": score.mean(),
                          "lowest_month_coverage": inside.groupby(inside.index.month).mean().min()})
    points = pd.DataFrame(points).round(4); cover = pd.DataFrame(cover).round(4)
    points.to_csv(DATA / "stage3_point_accuracy.csv", index=False)
    cover.to_csv(DATA / "stage3_intervals.csv", index=False)
    print("SARIMA order", order, seasonal, "| test months:", len(test))
    print(points.to_string(index=False)); print(cover.to_string(index=False))


if __name__ == "__main__":
    main()
