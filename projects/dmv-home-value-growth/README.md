# Predicting DMV Home-Value Growth with Public Data

**CDS 492 Senior Capstone | Summer 2026**  
Muhib Khan and Ahmed Hassan, George Mason University

The goal of our capstone was to understand what drives changes in home values across the DMV and determine whether recent housing trends and economic indicators can be used to predict year-over-year growth. We combined data from Zillow, FRED and the U.S. Census Bureau, prepared the data for monthly analysis, and compared Linear Regression and Random Forest models.

[Final presentation (PDF)](final-presentation.pdf) | [Original team model](original_team_model.py) | [Model and follow-up validation](housing_model.py)

## Data and methods

- Combined county-level Zillow Home Value Index (ZHVI) observations with mortgage rates, unemployment and CPI from FRED.
- Standardized dates and geography, converted weekly mortgage rates to monthly averages, and created lagged and year-over-year housing features.
- Used ACS data for regional context and checked that the ten-jurisdiction geographic audit had 108 months per jurisdiction from 2016 to 2024 (1,080 observations).
- Compared both models with a chronological 80/20 train-test split, fitting the scaler on training data only.

**Tools:** Python, pandas, NumPy, scikit-learn, Matplotlib.

## Capstone results

| Model | MAE (percentage points) | RMSE (percentage points) | R² |
|---|---:|---:|---:|
| Linear Regression | 0.6248 | 0.7179 | 0.8646 |
| Random Forest | 1.0715 | 1.3007 | 0.5555 |

Linear Regression had approximately 42% lower MAE and 45% lower RMSE than Random Forest. Previous-month year-over-year growth was the strongest predictor.

![Actual and predicted growth](actual-vs-predicted-growth.png)

![Model comparison from the final presentation](model-comparison.png)

## Additional validation

A later review of the archived input found that the original model averaged 25 jurisdictions, while the presentation described ten. The ten-jurisdiction geographic audit was separate. Rerunning the original model reproduced the reported results to four decimal places. The following comparison separates those results from a filtered ten-jurisdiction rerun and adds a baseline that carries forward the previous month's growth.

| Scope and economic lag | Model | MAE | RMSE | R² |
|---|---|---:|---:|---:|
| Original 25, same month | Linear Regression | 0.6248 | 0.7179 | 0.8646 |
| Original 25, same month | Random Forest | 1.0715 | 1.3007 | 0.5555 |
| Original 25, same month | Persistence | 0.4777 | 0.6344 | 0.8943 |
| Intended 10, same month | Linear Regression | 0.5520 | 0.7193 | 0.8869 |
| Intended 10, same month | Random Forest | 1.1271 | 1.4804 | 0.5210 |
| Intended 10, same month | Persistence | 0.5122 | 0.6573 | 0.9056 |
| Intended 10, 1-month lag | Linear Regression | 0.6103 | 0.7847 | 0.8681 |
| Intended 10, 1-month lag | Random Forest | 1.1409 | 1.5072 | 0.5136 |
| Intended 10, 1-month lag | Persistence | 0.5017 | 0.6472 | 0.9103 |

![Holdout comparison including previous-month baseline](validation-comparison.png)

The baseline had the lowest error in all three runs. The original and ten-jurisdiction same-month runs were tested from January 2023 to May 2026; the lagged run starts in February 2023. The analysis uses archived snapshots. Same-month economic data may not have been available at prediction time, and lagging alone does not account for data revisions. The next step would be to validate with rolling time splits and release-date information.

[Validation results (CSV)](validation-metrics.csv)

## Other visualizations

[Geographic representation](geographic-coverage.png) | [Economic correlations](economic-correlations.png) | [Linear Regression feature importance](linear-regression-feature-importance.png) | [Random Forest feature importance](random-forest-feature-importance.png)

## Running the model

The original script uses the team project folder layout. The portable version takes explicit input paths. It supports a demo with synthetic data and also works with the original cleaned Zillow and FRED snapshots. The snapshots are not included.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s . -p "test_*.py" -v
python housing_model.py --demo
python plot_validation.py
```

For the actual data, supply the files in an ignored `data/private/` directory:

```bash
python housing_model.py --zillow data/private/zillow_data_cleaned.csv --fred data/private/FRED_Combined_cleaned.csv --scope archived --economic-lag 0
python housing_model.py --zillow data/private/zillow_data_cleaned.csv --fred data/private/FRED_Combined_cleaned.csv --scope ten --economic-lag 1
```

Sources: [Zillow](https://www.zillow.com/research/data/), [FRED mortgage rates](https://fred.stlouisfed.org/series/MORTGAGE30US), [unemployment](https://fred.stlouisfed.org/series/UNRATE), [CPI](https://fred.stlouisfed.org/series/CPIAUCSL), [U.S. Census ACS](https://data.census.gov/).

The presentation, archived model and original six visualizations are the work of Team 2B. The additional validation is a separate review of that capstone. The study focuses on regional market trends, and its findings should not be interpreted as causal effects or individual property valuations.
