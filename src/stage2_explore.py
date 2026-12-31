"""Stage 2: check and explore the monthly Kunar data (2015-2025)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.stattools import acf

ROOT = Path(__file__).resolve().parents[1]
DATA, FIG = ROOT / "data" / "processed", ROOT / "results" / "figures"
NAMES = {"ALLSKY_SFC_SW_DWN": "Solar radiation (kWh/m2/day)", "T2M": "Temperature (C)",
         "RH2M": "Relative humidity (%)", "WS10M": "Wind speed (m/s)",
         "PRECTOTCORR": "Precipitation (mm/month)"}


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    m = pd.read_csv(DATA / "kunar_monthly.csv", parse_dates=["Date"], index_col="Date")
    assert len(m) == 132 and not m.isna().any().any() and m.index.is_unique

    # 1. Typical year: mean and spread for each calendar month
    by_month = m[list(NAMES)].groupby(m.index.month)
    clim = by_month.agg(["mean", "std", "min", "max"]).round(3)
    clim.columns = ["_".join(c) for c in clim.columns]
    clim.rename_axis("month").to_csv(DATA / "stage2_climatology.csv")

    # 2. Trend in annual values (Theil-Sen slope, Kendall test)
    rows = []
    for col in NAMES:
        how = "sum" if col == "PRECTOTCORR" else "mean"
        y = m[col].groupby(m.index.year).agg(how)
        slope, _, low, high = stats.theilslopes(y.values, y.index)
        rows.append({"variable": col, "slope_per_year": slope, "low95": low,
                     "high95": high, "kendall_p": stats.kendalltau(y.index, y.values).pvalue})
    trend = pd.DataFrame(rows).round(4)
    trend.to_csv(DATA / "stage2_trends.csv", index=False)

    # 3. How much of solar radiation is just the season?
    solar = m["ALLSKY_SFC_SW_DWN"]
    anomaly = solar - solar.groupby(solar.index.month).transform("mean")
    share = 1 - anomaly.var() / solar.var()
    memory = pd.DataFrame({"lag_months": range(1, 13),
                           "autocorr_raw": acf(solar, nlags=12)[1:],
                           "autocorr_anomaly": acf(anomaly, nlags=12)[1:]}).round(3)
    memory.to_csv(DATA / "stage2_autocorrelation.csv", index=False)

    # 4. Relations between variables after removing the season
    anomalies = m[list(NAMES)] - by_month.transform("mean")
    anomalies.corr().round(3).to_csv(DATA / "stage2_anomaly_correlation.csv")

    fig, axes = plt.subplots(len(NAMES), 1, figsize=(10, 12), sharex=True)
    for ax, (col, label) in zip(axes, NAMES.items()):
        ax.plot(m.index, m[col])
        ax.set_title(label, fontsize=10)
    fig.tight_layout(); fig.savefig(FIG / "monthly_series.png", dpi=200); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.boxplot([solar[solar.index.month == k] for k in range(1, 13)])
    ax.set(xlabel="Month", ylabel=NAMES["ALLSKY_SFC_SW_DWN"], title="Kunar, 2015-2025")
    fig.tight_layout(); fig.savefig(FIG / "solar_by_month.png", dpi=200); plt.close(fig)

    STL(solar, period=12, robust=True).fit().plot().savefig(FIG / "solar_decomposition.png", dpi=200)

    print(f"Season explains {share:.1%} of monthly solar variation")
    print(f"Std of solar: raw {solar.std():.3f}, season removed {anomaly.std():.3f}")
    print(trend.to_string(index=False)); print(memory.head(3).to_string(index=False))
    print(anomalies.corr()["ALLSKY_SFC_SW_DWN"].round(2).to_string())


if __name__ == "__main__":
    main()
