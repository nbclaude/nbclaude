# Manhattan 2BR/2BA Rent Analysis (1980-2025, Inflation-Adjusted)

Reproducible time-series analysis of median monthly asking rent for a
2-bedroom apartment in Manhattan, in both nominal and CPI-adjusted dollars.

## Run

```
pip install matplotlib numpy
python analysis.py
```

Outputs (regenerated on each run):

- `output/summary.md` — written narrative + full annual table
- `output/summary.csv` — same data as CSV
- `charts/nominal_vs_real.png` — headline chart (nominal vs. 2025-dollar real)
- `charts/decade_growth.png` — annualized real growth by decade
- `charts/yoy_real_growth.png` — year-over-year real change
- `charts/rent_vs_cpi_index.png` — rent index vs CPI index (1980=100)
- `charts/rent_vs_income_real.png` — real annual rent vs real median income
- `charts/income_vs_rent_index.png` — both real series indexed to 1980=100
- `charts/rent_burden.png` — rent as % of Manhattan median household income

## Data sources

| Period | Primary source |
|---|---|
| CPI-U 1980-2025 (annual avg) | BLS Historical CPI-U tables |
| Manhattan median gross rent, 1980 / 1990 / 2000 | US Decennial Census (NY County) |
| Manhattan 2BR rentals, 2008-2010 | MNS Manhattan Year-End Reports |
| Manhattan 2BR rentals, 2011-2025 | Douglas Elliman / Miller Samuel monthly Elliman Reports |
| Cross-checks 2010-2024 | StreetEasy Data Dashboard, NYC HVS |
| Manhattan median HH income, 1989-2024 | FRED MHINY36061A052NCEN (Census SAIPE) |
| Manhattan median HH income, 1980 anchor | US Decennial Census 1980 SF3 (1979 income) |
| Manhattan median HH income, 1990 & 2000 cross-check | NYC Dept. of City Planning Socioeconomic Profile |

For 1981-1989 and 1991-1999 — where no single source publishes a
Manhattan-specific 2BR median annually — values are reconstructed by
interpolating between adjacent Census/Elliman anchors using contemporaneous
NYC HVS rent-growth rates. Each interpolated year is flagged as `est` in
`data.py`.

## "2BR/2BA" caveat

Nearly all major Manhattan rental reports publish medians by **bedroom count**
only, without splitting by bath count. This analysis reports the all-2BR
median directly, and additionally shows a 2BR/2BA series that applies a +15%
premium calibrated from MNS doorman vs non-doorman spreads (2BA units are
heavily concentrated in newer doorman buildings).

## Headline finding

From 1980 to 2025, Manhattan 2BR median rent rose **~13.7x nominal** but
**~3.5x in real (2025-dollar) terms** — i.e. after stripping out general
inflation, rent more than tripled. The 1990s and 2020-2025 are the two
fastest real-growth periods; the 2010s were the only decade of real-rent
decline, driven entirely by the 2020 pandemic shock.
