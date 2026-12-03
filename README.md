# Demand Forecasting Lab

A self-contained portfolio example of time-aware demand forecasting. It generates an entirely fictional weekly dataset and compares two transparent forecasting baselines using expanding-window backtests. It is a standalone educational exercise; the data, names, parameters and results are invented and do not represent any company or real business.

## Interactive report

Open [`index.html`](index.html) in a browser for an interactive case study with a demand chart, category selector, scenario slider, temporal backtest and event-cohort illustration. The report runs locally without a server or third-party libraries. All figures are generated from the fictional experiments; the scenarios are assumptions rather than prediction intervals.

To regenerate the report data after changing the generators, run `python build_dashboard.py`.

## Approach

1. Generate four years of weekly demand for three fictional categories, with arbitrary seasonality, trend and noise. The generator uses a fixed random seed for reproducibility.
2. Compare a 52-week seasonal-naive baseline with a bounded recent-trend adjustment. At each origin, all 13 weeks are forecast at once using only past observations.
3. Evaluate three expanding-window origins separately for each category using MAE, WAPE and signed bias. WAPE is undefined when total absolute actual demand is zero; no zero-demand rows are dropped.
4. Produce an illustrative baseline with ±15% planning scenarios. These are user-chosen sensitivity cases, **not** statistical prediction intervals or calibrated probabilities.

## Run

Requires Python 3.9 or newer; no third-party dependencies.

```bash
python forecast.py
python cohort.py
python -m unittest -v
```

The first command writes `results/synthetic_history.csv`, `results/backtest.csv` and `results/scenarios.csv`. To change the random example, run `python forecast.py --seed 19 --output results_alt`. Generated outputs are ignored by Git.

## Event timing example

`cohort.py` generates fictional event histories and evaluates a simple segment-level probability of an event within a fixed horizon. Training includes only cases whose entire label window had elapsed at the forecast origin; evaluation uses later arrival cohorts and Brier score. This baseline illustrates maturity and censoring discipline, not an estimate of final conversion, and it assumes event histories are observed without revision.

## Interpreting the results

Backtest numbers measure performance only on the artificial data-generating process. They are not evidence of real-world accuracy. A real deployment would need genuine timestamped history, a clearly defined forecast origin and horizon, checks that every feature was available at prediction time, independent future evaluation, and validation of aggregate as well as category-level error. WAPE weights larger observations more heavily, so inspect individual categories and signed bias too. The simple models assume stable annual seasonality; structural breaks, new categories, missing weeks and negative demand require additional treatment.

The code intentionally contains no original assessment materials, production data, derived statistics, or confidential project outputs.
