"""Longer solar and weather records (2001-2025) for the forecasting experiments.

Kept separate from the 2015-2025 study files. Run: python src/stage1b_long_solar.py
"""
import pandas as pd
import stage1_weather as s1

s1.START = "20010101"          # start of NASA's primary solar product


def long_series(polygon, name, prefix, out):
    grid = s1.GRIDS[name]
    total = 0
    for _, cell in s1.grid_cells(polygon, grid).iterrows():
        label = f"{prefix}_{cell.lat:.3f}_{cell.lon:.3f}"    # own cache files
        total = total + s1.fetch_power(cell.lat, cell.lon, grid["params"], label) * cell.weight
    s1.save_products(total, out)


def main():
    polygon = s1.load_boundary()
    long_series(polygon, "solar", "solarlong", "kunar_solar_long")
    long_series(polygon, "met", "metlong", "kunar_weather_long")


if __name__ == "__main__":
    main()
