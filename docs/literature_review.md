# Literature review: solar radiation forecasting and energy in Afghanistan

**Status: first draft.** 200 papers chosen from 499 search results (SciSpace and Consensus,
1 January 2027). They were screened and grouped by keywords in titles and abstracts.
**No full text has been read.** Check each paper before citing it. This is not a systematic review.

Full list: [`data/literature/literature_200.csv`](../data/literature/literature_200.csv).
Numbers in brackets are the `no` column.

## Scope of the set
| Theme | Papers |
|---|---|
| Machine learning and statistical forecasting | 40 |
| Uncertainty and prediction intervals | 40 |
| Energy demand, access and solar in Afghanistan and region | 40 |
| Accuracy of NASA POWER and reanalysis data | 40 |
| Monthly and mountain-region estimation | 40 |

124 of 200 are from 2021 or later. Abstracts of 49 mention intervals or uncertainty,
33 mention monthly data and 23 mention Afghanistan.

## 1. Forecasting models
Machine learning is widely used for solar radiation [[1]](https://consensus.app/papers/details/w:4b6cdb09-f786-4cfb-91cc-64eb43b155ed/?utm_source=claude_desktop), but no model wins everywhere. A
comparison of statistical and machine learning methods found that machine learning was not
superior at all horizons and that physics-based hybrids did better [[3]](https://consensus.app/papers/details/w:31c24eed-71e8-4eae-ae7f-302ec9761c2f/?utm_source=claude_desktop). In southern Brazil,
Holt-Winters had a lower error than LSTM, SARIMAX, SVM and XGBoost on NASA data [[4]](https://consensus.app/papers/details/w:95d9da96-454a-4b42-b300-5dd90c83e240/?utm_source=claude_desktop).

**For this study:** include seasonal-naive, Holt-Winters and SARIMA baselines.

## 2. Uncertainty and prediction intervals
Conformal prediction is already applied to solar and PV forecasting [[43]](https://consensus.app/papers/details/w:1f5bf0b0-47db-41e9-b683-732944fe3ad6/?utm_source=claude_desktop) [[44]](https://consensus.app/papers/details/w:e95181e9-28ff-4774-b33e-ff5a3941c6d0/?utm_source=claude_desktop) [[50]](https://consensus.app/papers/details/w:ab446ace-c432-4b3f-aef1-0e3c0e5e7e40/?utm_source=claude_desktop), and
probabilistic benchmarking exists for short horizons [[67]](https://consensus.app/papers/details/w:ef0d7f8d-8604-4322-9105-c8c0d1662756/?utm_source=claude_desktop). Using intervals is therefore
not new by itself.

## 3. Accuracy of NASA POWER and reanalysis data
Accuracy varies by place and time scale. In Uzbekistan, monthly NASA POWER radiation was
within 8% of ground stations in most regions from April to September [[121]](https://scispace.com/papers/resource-indicators-of-solar-photovoltaic-plants-in-the-4ez6fty5k6). That figure does
not cover winter. Reanalysis products have also been tested in Balochistan, Pakistan [[125]](https://scispace.com/papers/evaluation-of-the-reanalysis-surface-solar-radiation-from-2oythdr3x8).
An Indonesian study ranked CAMS and JAXA above NASA POWER in hourly agreement [[129]](https://scispace.com/papers/validation-of-satellite-derived-and-reanalysis-solar-7oxah6al58ff).

**For this study:** state that NASA values are estimates, and do not transfer another
country's error figure to Kunar.

## 4. Monthly and mountain-region estimation
Many of these studies estimate radiation from weather or terrain variables, which is different
from forecasting future values. Keep the two apart when writing.

## 5. Energy demand and solar in Afghanistan and the region
Afghan work in the set includes a household survey and PV design in Ghazni [[84]](https://consensus.app/papers/details/w:8eb720be-76ba-41bf-96c7-0e10a1b8ca41/?utm_source=claude_desktop), a
feasibility study in Herat [[100]](https://consensus.app/papers/details/w:8727b982-4aff-49ee-abc5-8e65bc3a6d56/?utm_source=claude_desktop) and a sector-based hybrid study there [[86]](https://consensus.app/papers/details/w:09117c9a-a560-4f18-b65e-e51d54e492c0/?utm_source=claude_desktop). Domestic
demand has been modelled in Punjab, Pakistan from household characteristics [[116]](https://consensus.app/papers/details/w:c323e144-9b70-44c4-9d27-f24159c3af92/?utm_source=claude_desktop).

## Candidate research gap (not yet confirmed)
Within these abstracts, we did not identify a study that evaluates prediction intervals for
**monthly** solar radiation forecasts, or one that forecasts solar radiation for **Kunar**.
This rests on a keyword screen of a limited search, so confirm it by reading the closest papers.

Proposed question: *How accurate and well calibrated are statistical and machine learning
forecasts of monthly solar radiation in data-scarce mountain terrain?*

**Main risk:** 2015-2025 gives only 132 months. A test period of 36 months is too small to
separate interval coverage of, for example, 85% from 95% reliably, and it limits LSTM.
NASA solar data begins well before 2015, so consider downloading a longer series (about 2001
onwards) and pooling nearby grid cells, noting that they are not independent.
