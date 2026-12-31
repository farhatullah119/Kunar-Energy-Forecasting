# Stage 2: data checks and exploration (Kunar, 2015-2025, monthly)

Code: `src/stage2_explore.py`. Figures: `results/figures/`. Tables: `data/processed/stage2_*.csv`.

## Cleaning
- 132 months, no missing values or duplicate dates.
- Values flagged as unusual in Stage 1 were kept: there is no independent evidence they are
  errors, and daily rainfall is naturally skewed.

## Findings
- The calendar month explains about 96% of monthly solar radiation variation (in-sample).
  Standard deviation falls from 1.68 to 0.34 kWh/m2/day once the season is removed.
- Departures from the normal month have weak memory (lag-1 autocorrelation 0.18).
- No clear trend in any annual series (11 points, so only large trends could be detected).
- In the same month, solar departures are related to precipitation (r = -0.66) and
  humidity (r = -0.60).

## What this means for the models
- The benchmark to beat is the monthly average (climatology). Report skill relative to it;
  a high R2 on raw values mostly reflects the season.
- Same-month weather must NOT be used as a predictor: it is unknown when forecasting.
  Use only past values.
- Gains from complex models are likely to be small. A careful comparison showing this,
  with honest prediction intervals, is a valid result.
