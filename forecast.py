"""Independent synthetic weekly demand experiment; Python standard library only."""
from __future__ import annotations
import argparse
import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path

SERIES = ('category_alpha', 'category_beta', 'category_gamma')


def generate(seed=73, weeks=208):
    """Generate fictional weekly observations with trend, seasonality and random noise."""
    rng = random.Random(seed)
    start = date(2019, 1, 7)
    records = []
    for t in range(weeks):
        for i, name in enumerate(SERIES):
            season = 1 + .22 * math.sin(2 * math.pi * (t - 6) / 52) + .08 * math.cos(4 * math.pi * t / 52)
            level = (90 + i * 50) * (1 + .0008 * t) * season
            records.append({'week': (start + timedelta(weeks=t)).isoformat(), 'series': name,
                            'demand': max(0, round(rng.gauss(level, level * .12)))})
    return records


def forecast(history, horizon=13, method='seasonal'):
    """Predict from history available at one origin, without future actuals."""
    if len(history) < 104 or not 1 <= horizon <= 52:
        raise ValueError('Requires at least 104 weeks of history and horizon in 1..52')
    if method == 'seasonal':
        return list(history[-52:-52 + horizon])
    if method == 'seasonal_trend':
        denominator = sum(history[-104:-52])
        ratio = sum(history[-52:]) / denominator if denominator else 1.0
        # A bounded extrapolation is a modelling choice, not a confidence interval.
        ratio = max(.8, min(1.2, ratio))
        return [x * ratio for x in history[-52:-52 + horizon]]
    raise ValueError(f'Unknown method: {method}')


def scores(actual, predicted):
    if len(actual) != len(predicted) or not actual:
        raise ValueError('actual and predicted must be nonempty and equal length')
    errors = [p - y for y, p in zip(actual, predicted)]
    denominator = sum(abs(y) for y in actual)
    return {'mae': sum(abs(e) for e in errors) / len(errors),
            'wape': sum(abs(e) for e in errors) / denominator if denominator else None,
            'bias': sum(errors) / denominator if denominator else None}


def run(seed, output):
    rows = generate(seed=seed)
    grouped = {name: [r['demand'] for r in rows if r['series'] == name] for name in SERIES}
    # Expanding-window origins: every prediction is frozen for all 13 future weeks.
    results = []
    for origin in (130, 156, 182):
        for name, values in grouped.items():
            for method in ('seasonal', 'seasonal_trend'):
                pred = forecast(values[:origin], method=method)
                results.append({'origin_week': origin, 'series': name, 'method': method,
                                **scores(values[origin:origin + 13], pred)})
    output.mkdir(parents=True, exist_ok=True)
    for filename, data in [('synthetic_history.csv', rows), ('backtest.csv', results)]:
        with (output / filename).open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader(); writer.writerows(data)
    # Hypothetical +/- 15% scenarios are deliberately not probabilistic intervals.
    future = []
    for name, values in grouped.items():
        for week, base in enumerate(forecast(values), 1):
            future.append({'series': name, 'week_ahead': week, 'low_scenario': base * .85,
                           'baseline': base, 'high_scenario': base * 1.15})
    with (output / 'scenarios.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=future[0].keys()); writer.writeheader(); writer.writerows(future)
    print('Synthetic data and outputs saved to', output)
    for method in ('seasonal', 'seasonal_trend'):
        selected = [r for r in results if r['method'] == method]
        print(f"{method}: mean fold-series WAPE = {sum(r['wape'] for r in selected)/len(selected):.3f}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=73)
    parser.add_argument('--output', type=Path, default=Path('results'))
    args = parser.parse_args()
    run(args.seed, args.output)
