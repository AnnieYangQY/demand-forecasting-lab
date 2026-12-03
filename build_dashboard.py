"""Build dashboard data directly from the reproducible fictional experiments."""
import json
from datetime import date, timedelta
from pathlib import Path
from forecast import SERIES, generate, forecast, scores
from cohort import generate_events, mature_rate, brier

rows = generate()
series = {}
for name in SERIES:
    selected = [r for r in rows if r['series'] == name]
    values = [r['demand'] for r in selected]
    tests = []
    for origin in (130, 156, 182):
        for method in ('seasonal', 'seasonal_trend'):
            tests.append({'origin': origin, 'method': method, **scores(values[origin:origin+13], forecast(values[:origin], method=method))})
    series[name] = {'history': selected[-52:], 'future': forecast(values), 'tests': tests}
cohorts=[]
events=generate_events()
for origin in (date(2020,1,1),date(2020,7,1),date(2021,1,1)):
    for segment in ('segment_a','segment_b'):
        probability=mature_rate(events,origin,120,segment)
        selected=[r for r in events if r['segment']==segment and origin<=r['arrival']<origin+timedelta(days=90)]
        pairs=[(probability,int(r['event'] is not None and r['event']<=r['arrival']+timedelta(days=120))) for r in selected]
        cohorts.append({'origin':origin.isoformat(),'segment':segment,'predicted':probability,'observed':sum(y for _,y in pairs)/len(pairs),'brier':brier(pairs),'n':len(pairs)})
Path('dashboard-data.js').write_text('window.LAB_DATA = '+json.dumps({'series':series,'cohorts':cohorts},separators=(',',':'))+';\n',encoding='utf-8')
print('Wrote dashboard-data.js from synthetic generators')
