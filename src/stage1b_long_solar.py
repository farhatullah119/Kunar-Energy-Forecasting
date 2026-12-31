"""Longer solar-radiation record (2001-2025) for the forecasting experiments.

Kept separate from the 2015-2025 study files. Run: python src/stage1b_long_solar.py
"""
import pandas as pd
import stage1_weather as s1

s1.START = "20010101"          # start of NASA's primary solar product


def main():
    polygon = s1.load_boundary()
    grid = s1.GRIDS["solar"]
    total = 0
    for _, cell in s1.grid_cells(polygon, grid).iterrows():
        label = f"solarlong_{cell.lat:.3f}_{cell.lon:.3f}"   # own cache files
        total = total + s1.fetch_power(cell.lat, cell.lon, grid["params"], label) * cell.weight
    s1.save_products(total, "kunar_solar_long")


if __name__ == "__main__":
    main()
