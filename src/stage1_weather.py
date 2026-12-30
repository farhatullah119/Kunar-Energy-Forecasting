"""Stage 1: collect NASA POWER weather and solar data for Kunar, 2015-2025.

Usage:  python src/stage1_weather.py --pilot   (one point near Asadabad)
        python src/stage1_weather.py           (pilot + whole province)
"""
import argparse, io, json, math, re, time, zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT, BOUND = (ROOT / "data" / d for d in ("raw", "processed", "boundaries"))
START, END = "20150101", "20251231"
NASA_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"

# NASA publishes meteorology and solar radiation on DIFFERENT grids.
# Each entry: cell height, cell width (degrees), a known cell centre, variables.
GRIDS = {
    "met": dict(dlat=0.5, dlon=0.625, lat0=0.0, lon0=0.0,
                params=["T2M", "RH2M", "WS10M", "PRECTOTCORR"]),
    "solar": dict(dlat=1.0, dlon=1.0, lat0=0.5, lon0=0.5,
                  params=["ALLSKY_SFC_SW_DWN"]),
}
# Physically plausible limits, used only to flag suspicious values.
LIMITS = {"T2M": (-45, 50), "RH2M": (0, 100), "WS10M": (0, 40),
          "PRECTOTCORR": (0, 300), "ALLSKY_SFC_SW_DWN": (0, 12)}


def fetch_power(lat, lon, params, label):
    """Download daily values for one point and keep the untouched reply."""
    cache = RAW / f"nasa_{label}.json"
    if cache.exists():                       # never ask NASA twice
        payload = json.loads(cache.read_text())
    else:
        query = {"parameters": ",".join(params), "community": "RE",
                 "latitude": lat, "longitude": lon, "start": START,
                 "end": END, "format": "JSON", "time-standard": "LST"}
        for attempt in range(3):
            try:
                reply = requests.get(NASA_URL, params=query, timeout=120)
                reply.raise_for_status()
                break
            except requests.RequestException:
                if attempt == 2:
                    raise
                time.sleep(10)
        payload = reply.json()
        cache.write_text(json.dumps(payload))
    df = pd.DataFrame(payload["properties"]["parameter"])[params]
    df.index = pd.to_datetime(df.index, format="%Y%m%d")
    df.index.name = "Date"
    fill = payload.get("header", {}).get("fill_value", -999)
    return df.replace(fill, np.nan).sort_index()


def quality_report(df):
    """One row per variable: missing days, range errors, unusual values."""
    expected = pd.date_range(START, END, freq="D")
    rows = []
    for col in df.columns:
        s = df[col]
        low, high = LIMITS[col]
        # Compare each value with the same calendar month (seasonality).
        by_month = s.groupby(s.index.month)
        q1 = by_month.transform(lambda x: x.quantile(0.25))
        q3 = by_month.transform(lambda x: x.quantile(0.75))
        unusual = (s < q1 - 3 * (q3 - q1)) | (s > q3 + 3 * (q3 - q1))
        rows.append({"variable": col, "expected_days": len(expected),
                     "missing_days": int(s.reindex(expected).isna().sum()),
                     "duplicate_dates": int(s.index.duplicated().sum()),
                     "out_of_range": int(((s < low) | (s > high)).sum()),
                     "unusual_values_flagged": int(unusual.sum())})
    return pd.DataFrame(rows)


def to_monthly(daily):
    """Monthly values. A month with any missing day is left blank."""
    how = {"T2M": "mean", "RH2M": "mean", "WS10M": "mean",
           "PRECTOTCORR": "sum", "ALLSKY_SFC_SW_DWN": "mean"}
    how = {k: v for k, v in how.items() if k in daily}
    monthly = daily.resample("MS").agg(how)
    complete = daily[list(how)].resample("MS").count().eq(
        monthly.index.days_in_month.to_numpy(), axis=0)
    monthly = monthly.where(complete)
    if "ALLSKY_SFC_SW_DWN" in monthly:
        monthly["SOLAR_TOTAL"] = (monthly["ALLSKY_SFC_SW_DWN"]
                                  * monthly.index.days_in_month)
    return monthly


def to_annual(monthly):
    """Annual values. A year with any missing month is left blank."""
    days = pd.Series(monthly.index.days_in_month, index=monthly.index)
    totals = [c for c in ("PRECTOTCORR", "SOLAR_TOTAL") if c in monthly]
    out = {}
    for col in monthly.columns:
        by_year = monthly[col].groupby(monthly.index.year)
        if col in totals:
            out[col] = by_year.sum(min_count=12)
        else:   # weight each month by its number of days
            weighted = (monthly[col] * days).groupby(monthly.index.year)
            out[col] = (weighted.sum(min_count=12)
                        / days.groupby(monthly.index.year).sum())
    annual = pd.DataFrame(out)
    annual.index.name = "Year"
    return annual


def save_products(daily, name):
    daily.to_csv(OUT / f"{name}_daily.csv")
    monthly = to_monthly(daily)
    monthly.to_csv(OUT / f"{name}_monthly.csv")
    to_annual(monthly).to_csv(OUT / f"{name}_annual.csv")
    report = quality_report(daily)
    report.to_csv(OUT / f"{name}_quality.csv", index=False)
    print(f"\n{name}\n{report.to_string(index=False)}")


def grid_cells(polygon, grid):
    """Grid cells touching the province, weighted by the area inside it."""
    import geopandas as gpd
    from shapely.geometry import box
    west, south, east, north = polygon.total_bounds
    dlat, dlon = grid["dlat"], grid["dlon"]
    rows = range(math.floor((south - grid["lat0"]) / dlat),
                 math.ceil((north - grid["lat0"]) / dlat) + 1)
    cols = range(math.floor((west - grid["lon0"]) / dlon),
                 math.ceil((east - grid["lon0"]) / dlon) + 1)
    cells = []
    for i in rows:
        for j in cols:
            lat, lon = grid["lat0"] + i * dlat, grid["lon0"] + j * dlon
            cells.append({"lat": lat, "lon": lon, "geometry": box(
                lon - dlon / 2, lat - dlat / 2, lon + dlon / 2, lat + dlat / 2)})
    cells = gpd.GeoDataFrame(cells, crs=4326)
    equal_area = 6933                      # projection that preserves area
    province = polygon.to_crs(equal_area).union_all()
    inside = cells.to_crs(equal_area).intersection(province).area
    cells["weight"] = inside / inside.sum()
    return cells[cells["weight"] > 1e-6].reset_index(drop=True)


def find_kunar(layer, level=1):
    """Rows of a boundary layer that belong to Kunar province."""
    names = {c.lower(): c for c in layer.columns}
    for key in ("adm1_name", "adm1_en", "shapename"):
        if key in names:
            match = layer[names[key]].astype(str).str.contains(
                r"k[uo]nar", flags=re.I, regex=True)
            if match.any():
                return layer[match].to_crs(4326)
    raise ValueError(f"Kunar not found in admin{level} layer: {list(layer.columns)}")


def load_boundary():
    """Official COD-AB boundary from the Humanitarian Data Exchange."""
    import geopandas as gpd
    province_file = BOUND / "kunar_province.geojson"
    if province_file.exists():
        return gpd.read_file(province_file)
    meta = requests.get("https://data.humdata.org/api/3/action/package_show",
                        params={"id": "cod-ab-afg"}, timeout=120)
    meta.raise_for_status()
    meta = meta.json()["result"]
    resource = next(r for r in meta["resources"]
                    if "geojson" in (r["name"] + r.get("format", "")).lower())
    blob = requests.get(resource["url"], timeout=300)
    blob.raise_for_status()
    folder = BOUND / "download"
    zipfile.ZipFile(io.BytesIO(blob.content)).extractall(folder)

    def layer(level):
        files = [p for p in sorted(folder.rglob("*.geojson"))
                 if re.search(rf"adm(in)?_?{level}(?!\d)", p.name.lower())
                 and not re.search("line|point", p.name.lower())]
        if not files:
            raise FileNotFoundError(f"No admin{level} polygon file in download")
        return gpd.read_file(files[0])

    province = find_kunar(layer(1))
    province.to_file(province_file, driver="GeoJSON")
    find_kunar(layer(2), 2).to_file(BOUND / "kunar_districts.geojson",
                                    driver="GeoJSON")
    (BOUND / "SOURCE.txt").write_text(
        f"{meta.get('title')}\nhttps://data.humdata.org/dataset/cod-ab-afg\n"
        f"Licence: {meta.get('license_title')}\nRetrieved: {date.today()}\n")
    return province


def province_data(polygon):
    """Area-weighted daily series for the whole province."""
    parts, used = [], []
    for name, grid in GRIDS.items():
        cells = grid_cells(polygon, grid)
        total = 0
        for n, cell in cells.iterrows():
            label = f"{name}_{cell.lat:.3f}_{cell.lon:.3f}"
            df = fetch_power(cell.lat, cell.lon, grid["params"], label)
            total = total + df * cell.weight   # a gap in any cell stays a gap
            used.append({"grid": name, "lat": cell.lat, "lon": cell.lon,
                         "area_weight": round(cell.weight, 4)})
        parts.append(total)
    pd.DataFrame(used).to_csv(OUT / "kunar_grid_cells.csv", index=False)
    print("\nGrid cells used:\n" + pd.DataFrame(used).to_string(index=False))
    return pd.concat(parts, axis=1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    for folder in (RAW, OUT, BOUND):
        folder.mkdir(parents=True, exist_ok=True)

    params = GRIDS["met"]["params"] + GRIDS["solar"]["params"]
    pilot = fetch_power(34.87, 71.15, params, "pilot_asadabad")
    save_products(pilot, "asadabad")
    if not args.pilot:
        save_products(province_data(load_boundary()), "kunar")


if __name__ == "__main__":
    main()
