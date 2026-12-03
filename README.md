<div align="center">

# Demand Forecasting Lab

**A data story about forecasting, uncertainty, and better planning.**

Explore a reproducible forecasting workflow through an interactive report,<br>
transparent baselines, and a fully synthetic dataset.

`Python 3.9+` &nbsp; · &nbsp; `No third-party dependencies` &nbsp; · &nbsp; `100% synthetic data`

[Explore the report](#explore-the-report) &nbsp; · &nbsp; [Methodology](#methodology) &nbsp; · &nbsp; [Get started](#get-started)

</div>

---

![Synthetic weekly demand history and a 13-week forecast for Category Alpha](readme-demand.svg)

<p align="center"><sub>Fictional weekly demand · Seasonal-naive baseline · Generated from the project code</sub></p>

## The idea

A forecast is more useful when its assumptions, errors, and limitations are visible. This project builds a small end-to-end demand planning example: generate weekly history, compare forecasts at multiple points in time, and explore how a change in assumptions affects a future plan.

> **An independent, fictional case study.** All observations, categories, parameters, and results are generated for this project. They do not represent a real company or business.

## Explore the report

The interactive HTML report presents the analysis as a narrative, with:

- **Demand explorer** — switch between three categories and compare historical demand with a 13-week forecast.
- **Scenario lab** — adjust an assumption and see its effect on the forecast total and chart.
- **Backtest dashboard** — inspect MAE, WAPE, and signed bias across forecast origins and models.
- **Event timing** — explore why incomplete outcome windows must be excluded from training.

To view it, download or clone the repository and open **`index.html`** in a browser. The report runs locally and does not need a server. The GitHub file view displays the HTML source; it is not a hosted live page.

## Methodology

```text
Synthetic history → Forecast at each origin → Compare future outcomes → Explore scenarios
                                                ↓
                                   MAE · WAPE · signed bias
```

### 01 / Generate the history

Create four years of weekly observations for three fictional categories. A fixed random seed makes the example reproducible; the generator combines arbitrary trend, annual seasonality, and noise.

### 02 / Forecast and backtest

Compare two interpretable baselines: **seasonal naive**, which repeats the corresponding weeks from the previous year, and a **trend-adjusted** variant with a bounded adjustment. At each of three expanding-window origins, a 13-week forecast is frozen using only history available at that point.

| Metric | What it shows |
| --- | --- |
| MAE | Average absolute error, in demand units |
| WAPE | Total absolute error relative to total actual demand |
| Signed bias | Direction and size of systematic over- or underprediction |

Report cards average the per-origin WAPE values equally for the selected category. WAPE and bias are undefined when total absolute actual demand is zero. The model does not discard zero-demand observations.

![WAPE across three forecast origins for two synthetic forecasting baselines](readme-backtest.svg)

<p align="center"><sub>Category Alpha · Three time-based holdouts · Results describe synthetic data only</sub></p>

### 03 / Explore scenarios

The report scales the seasonal baseline using a user-selected adjustment; the Python experiment also writes illustrative ±15% cases. These are **planning assumptions**, not calibrated probabilities or prediction intervals.

### 04 / Respect outcome maturity

A separate synthetic cohort example estimates the probability of an event within 120 days. Training includes only cases whose entire outcome window had elapsed by the forecast origin. Later cohorts are evaluated with Brier score after their windows have matured. This is a simple baseline that assumes event histories are observed without revision.

## Get started

Requires **Python 3.9 or newer**. No packages need to be installed.

```bash
# Clone the repository
git clone https://github.com/AnnieYangQY/demand-forecasting-lab.git
cd demand-forecasting-lab

# Generate the fictional data and evaluation outputs
python forecast.py
python cohort.py

# Rebuild the data used by the HTML report and README figures
python build_dashboard.py
python build_readme_figures.py

# Run the tests
python -m unittest -v
```

Open `index.html` in your browser to explore the report. Generated CSV files are written to `results/` and ignored by Git. To try a different demand dataset, run `python forecast.py --seed 19 --output results_alt`; the dashboard builder uses its own default seeds.

## Project guide

| File | Purpose |
| --- | --- |
| `index.html`, `style.css`, `dashboard.js` | Interactive report and presentation |
| `dashboard-data.js` | Reproducible synthetic data consumed by the report |
| `build_dashboard.py` | Rebuilds the report data from the experiments |
| `build_readme_figures.py` | Recreates the synthetic figures shown above |
| `forecast.py` | Synthetic demand generator, forecasts, backtests, and scenarios |
| `cohort.py` | Event-horizon and label-maturity example |
| `test_forecast.py` | Tests for reproducibility, forecast boundaries, scoring, and label maturity |

## Interpretation and limits

The results describe performance on the artificial data-generating process only; they are not evidence of real-world accuracy. Real deployment requires timestamped data, clearly defined forecast origins and horizons, availability checks for every feature, independent future evaluation, and assessment at both aggregate and category levels. Annual seasonality may change, and structural breaks, missing weeks, new categories, and negative demand need additional treatment.

---

<div align="center"><sub>Built to make forecasting assumptions visible, testable, and reproducible.</sub></div>
