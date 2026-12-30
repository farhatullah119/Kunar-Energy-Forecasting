# Data sources and status

| Data | Source | Type | Status |
|---|---|---|---|
| Daily weather, solar radiation | NASA POWER | Modelled / satellite estimate | Code ready |
| Boundaries | HDX COD-AB (cod-ab-afg) | Official reference | Code ready |
| Cross-check weather | Copernicus ERA5-Land | Reanalysis estimate | Needs your CDS account |
| Solar resource | globalsolaratlas.info (manual download) | Long-term modelled average, not a time series | Not started |
| Electricity consumption and supply | DABS | Officially reported | MISSING - request monthly records for Kunar, 2015-2025 |
| Population | NSIA / HDX cod-ps-afg | Official estimate | Not started |
| Household use | Own survey | Survey | Draft instrument |

## Spatial limitation
NASA meteorology uses a 0.5 x 0.625 degree grid and solar radiation a 1 x 1 degree
grid. Only a few cells cover Kunar, so district-level differences and mountain-valley
effects cannot be resolved. Province values are area-weighted cell values, not station
observations.
