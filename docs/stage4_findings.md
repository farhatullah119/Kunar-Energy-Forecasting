# Stage 4: machine learning comparison

Code: `src/stage4_ml.py`. Test: 2016-2025 (120 months), one month ahead.
Inputs are only from earlier months. Settings tuned on data before 2010.

| Model | Inputs | RMSE | DM p against climatology |
|---|---|---|---|
| Climatology | monthly average | 0.379 | - |
| Ridge | solar + weather | 0.386 | 0.28 |
| Ridge | solar | 0.387 | 0.25 |
| XGBoost | solar + weather | 0.387 | 0.19 |
| XGBoost | solar | 0.390 | 0.10 |
| Random forest | solar | 0.396 | 0.03 (worse) |
| Random forest | solar + weather | 0.412 | 0.001 (worse) |

**Result:** no machine learning model improved on the monthly average. Adding past weather
did not give a model that beat it. Pooled intervals covered 78-82% (nominal 80%) and
88-91% (nominal 90%).

**Notes**
- Several models are compared, so treat single p-values with caution.
- Permutation importance values are small or negative: the inputs carry little usable signal.
- R2 is about 0.95 for climatology alone, so R2 must not be presented as model skill.
- LSTM was not used: about 300 monthly values is very little for it, and simpler models
  found almost no signal. State this in the paper as a choice, not as a tested result.
- Conclusions apply to NASA estimates for this area, one month ahead.
