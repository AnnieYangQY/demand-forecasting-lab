"""Fictional event-horizon forecasting with a label-maturity boundary."""
import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path


def generate_events(seed=105, count=800):
    rng = random.Random(seed)
    start = date(2018, 1, 1)
    rows = []
    for i in range(count):
        arrival = start + timedelta(days=rng.randrange(1400))
        segment = ('segment_a', 'segment_b')[i % 2]
        probability = .5 if segment == 'segment_a' else .7
        duration = rng.randrange(25, 220) if rng.random() < probability else None
        event = arrival + timedelta(days=duration) if duration is not None else None
        rows.append({'arrival': arrival, 'segment': segment, 'event': event})
    return rows


def mature_rate(rows, origin, horizon, segment):
    """Only use cohorts whose complete horizon ended by origin."""
    eligible = [r for r in rows if r['segment'] == segment and r['arrival'] + timedelta(days=horizon) <= origin]
    if not eligible:
        raise ValueError('No mature training labels for segment')
    return sum(r['event'] is not None and r['event'] <= r['arrival'] + timedelta(days=horizon)
               for r in eligible) / len(eligible)


def brier(pairs):
    return sum((p-y)**2 for p, y in pairs) / len(pairs)


def example(output=Path('results')):
    rows = generate_events()
    records = []
    horizon = 120
    # Validation events are scored only after their full horizon has elapsed.
    for origin in (date(2020,1,1),date(2020,7,1),date(2021,1,1)):
        end = origin + timedelta(days=90)
        for segment in ('segment_a','segment_b'):
            p = mature_rate(rows, origin, horizon, segment)
            validation = [r for r in rows if r['segment'] == segment and origin <= r['arrival'] < end]
            if not validation: continue
            pairs = [(p, int(r['event'] is not None and r['event'] <= r['arrival'] + timedelta(days=horizon))) for r in validation]
            records.append({'origin': origin.isoformat(), 'segment': segment, 'n': len(pairs),
                            'probability': p, 'observed_rate': sum(y for _,y in pairs)/len(pairs),
                            'brier': brier(pairs)})
    output.mkdir(parents=True, exist_ok=True)
    with (output/'cohort_backtest.csv').open('w', newline='', encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=records[0].keys()); writer.writeheader(); writer.writerows(records)
    print('Saved synthetic cohort evaluation to', output/'cohort_backtest.csv')

if __name__ == '__main__':
    example()
