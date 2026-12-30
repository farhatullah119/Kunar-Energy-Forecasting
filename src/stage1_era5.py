"""Optional cross-check: monthly ERA5-Land data from Copernicus.

Needs a free account at https://cds.climate.copernicus.eu, the dataset licence
accepted on its web page, and a ~/.cdsapirc file holding YOUR token.
Never commit that token to GitHub.   pip install cdsapi xarray netcdf4
"""
from pathlib import Path
import cdsapi

out = Path(__file__).resolve().parents[1] / "data" / "raw" / "era5_land_monthly.nc"
out.parent.mkdir(parents=True, exist_ok=True)

cdsapi.Client().retrieve(
    "reanalysis-era5-land-monthly-means",
    {
        "product_type": ["monthly_averaged_reanalysis"],
        "variable": ["2m_temperature", "2m_dewpoint_temperature",
                     "10m_u_component_of_wind", "10m_v_component_of_wind",
                     "total_precipitation", "surface_solar_radiation_downwards"],
        "year": [str(y) for y in range(2015, 2026)],
        "month": [f"{m:02d}" for m in range(1, 13)],
        "time": ["00:00"],
        "area": [35.7, 70.5, 34.5, 71.8],  # North, West, South, East
        "data_format": "netcdf",
        "download_format": "unarchived",
    },
    str(out),
)
print("Saved", out)
# Unit conversions for monthly means:
#   temperature: K - 273.15 = degrees C
#   solar:       J/m2 per day / 3,600,000 = kWh/m2/day
#   rainfall:    m per day * 1000 * days in month = mm per month
