# Stage 3: baseline and statistical models

Code: `src/stage3_baselines.py`. Target: monthly solar radiation, Kunar area average,
one month ahead. Data 2001-2025; test 2016-2025 (120 months).

## Point accuracy (kWh/m2/day)
| Model | MAE | RMSE | DM p against climatology |
|---|---|---|---|
| Climatology (monthly average) | 0.285 | 0.379 | - |
| Seasonal naive | 0.391 | 0.528 | 0.001 (worse) |
| Holt-Winters | 0.290 | 0.383 | 0.21 |
| SARIMA (0,0,0)(1,1,1)12 | 0.283 | 0.378 | 0.82 |

Neither statistical model is measurably better than the monthly average.

## Intervals (pooled errors)
Overall coverage is close to the target: about 79-80% for nominal 80% and 89-90% for 90%
(climatology, Holt-Winters, SARIMA). Coverage is uneven between calendar months. Scaling by
each month's spread usually raised the lowest month's coverage but widened 90% intervals.

## Limits
- Each calendar month has only 10 test values, so month-by-month coverage is very noisy.
- Conformal-style intervals assume exchangeable errors, which is not guaranteed for time series.
- The target is a NASA satellite-based estimate, not a ground measurement.
- SARIMA order chosen by AIC on 2001-2009; optimiser convergence not inspected.
