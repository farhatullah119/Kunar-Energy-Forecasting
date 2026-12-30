"""Offline checks with SYNTHETIC numbers (not research data)."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import stage1_weather as s1


def fake(params):
    days = pd.date_range(s1.START, s1.END)
    return pd.DataFrame({p: 1.0 for p in params}, index=days)


def test_monthly_and_annual():
    daily = fake(["T2M", "PRECTOTCORR", "ALLSKY_SFC_SW_DWN"])
    daily.loc["2016-02-10", "T2M"] = np.nan
    monthly = s1.to_monthly(daily)
    assert np.isnan(monthly.loc["2016-02-01", "T2M"])
    assert monthly.loc["2016-02-01", "PRECTOTCORR"] == 29
    annual = s1.to_annual(monthly)
    assert np.isnan(annual.loc[2016, "T2M"])
    assert annual.loc[2016, "SOLAR_TOTAL"] == 366
    assert annual.loc[2015, "T2M"] == 1


def test_quality_report():
    report = s1.quality_report(fake(["T2M"]))
    assert report.loc[0, "expected_days"] == 4018
    assert report.loc[0, "missing_days"] == 0


def test_grid_weights():
    area = gpd.GeoDataFrame(geometry=[box(70.8, 34.7, 71.6, 35.4)], crs=4326)
    for grid in s1.GRIDS.values():
        cells = s1.grid_cells(area, grid)
        assert abs(cells["weight"].sum() - 1) < 1e-9
        assert not cells.duplicated(["lat", "lon"]).any()


if __name__ == "__main__":
    test_monthly_and_annual(); test_quality_report(); test_grid_weights()
    print("All tests passed")
