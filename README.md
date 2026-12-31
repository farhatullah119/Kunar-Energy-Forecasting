# Kunar Energy Forecasting

Electricity demand and solar energy in Kunar Province, Afghanistan (2015-2025).

## Get the data (works from a phone browser)
1. Open the **Actions** tab, choose **Stage 1 - collect data**.
2. Press **Run workflow**.
3. When it turns green, the CSV files are in `data/processed/`.

Or use Google Colab: open `notebooks/01_data_collection.ipynb`.

## Columns
| Column | Daily | Monthly / annual |
|---|---|---|
| T2M (deg C), RH2M (%), WS10M (m/s) | daily mean | mean |
| PRECTOTCORR (mm) | per day | total |
| ALLSKY_SFC_SW_DWN (kWh/m2/day) | per day | mean per day |
| SOLAR_TOTAL (kWh/m2) | - | total |

Solar radiation is sunlight reaching the ground, **not** electricity generated.

## Progress
- [x] Stage 1 code, survey draft, source list
- [x] Stage 1 dataset downloaded; completeness and range checks passed (not yet compared with ground stations or ERA5)
- [x] Stage 2 data cleaning and exploration (docs/stage2_findings.md)
- [x] Stage 3 baseline and statistical models (docs/stage3_findings.md)
- [x] Stage 4 machine learning models and uncertainty (docs/stage4_findings.md)
- [ ] Stage 5 paper
