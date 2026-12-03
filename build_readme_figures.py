"""Create self-contained SVG figures from the same synthetic experiments as the report."""
from pathlib import Path
from forecast import generate, forecast, scores

values = [r['demand'] for r in generate() if r['series'] == 'category_alpha']
history = values[-52:]
future = forecast(values)
tests = [(origin, method, scores(values[origin:origin+13], forecast(values[:origin], method=method))['wape']) for origin in (130,156,182) for method in ('seasonal','seasonal_trend')]
font = 'Arial, Helvetica, sans-serif'
def text(x,y,s,size=14,color='#777d8b',weight=400,extra=''):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{color}" font-weight="{weight}" {extra}>{s}</text>'
def svg(content):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="520" viewBox="0 0 1100 520"><rect width="1100" height="520" rx="24" fill="#f5f6f9"/>{content}</svg>'
def path(vals,start):
    return ' '.join(('M' if i==0 else 'L')+f'{80+(start+i)*940/64:.1f},{405-v*280/200:.1f}' for i,v in enumerate(vals))
body=text(60,65,'DEMAND EXPLORER  /  SYNTHETIC DATA',13,'#6d7584',700, 'letter-spacing="2"')
body+=text(60,110,'History meets a possible future.',32,'#20242d',700)
body+=text(60,144,'Category Alpha  ·  weekly units  ·  13-week seasonal-naive forecast',15)
for v in (0,50,100,150,200):
    y=405-v*280/200
    body+=f'<line x1="80" y1="{y}" x2="1020" y2="{y}" stroke="#dfe3e9"/>' + text(67,y+4,str(v),12,'#8a91a0',400,'text-anchor="end"')
origin=80+51*940/64
body+=f'<rect x="{origin:.1f}" y="125" width="{1020-origin:.1f}" height="280" fill="#e8f1ff" opacity=".45"/><line x1="{origin:.1f}" y1="125" x2="{origin:.1f}" y2="405" stroke="#aab4c4" stroke-dasharray="5 5"/>'
body+=f'<path d="{path(history,0)}" fill="none" stroke="#29313d" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/><path d="{path([history[-1]]+future,51)}" fill="none" stroke="#0874df" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>'
body+=text(80,438,'52 weeks of history',13)+text(origin,438,'Forecast origin',13,'#68707e',400,'text-anchor="middle"')+text(1020,438,'+13 weeks',13,'#68707e',400,'text-anchor="end"')
body+='<circle cx="83" cy="475" r="5" fill="#29313d"/>'+text(96,480,'Historical demand',13)+'<circle cx="280" cy="475" r="5" fill="#0874df"/>'+text(293,480,'Seasonal baseline',13)+text(1020,480,'Fictional data · not a prediction interval',12,'#89909c',400,'text-anchor="end"')
Path('readme-demand.svg').write_text(svg(body),encoding='utf-8')
body=text(60,65,'MODEL EVALUATION  /  SYNTHETIC DATA',13,'#6d7584',700,'letter-spacing="2"')+text(60,110,'Test the forecast over time.',32,'#20242d',700)+text(60,144,'Category Alpha  ·  13-week holdouts  ·  lower WAPE is better',15)
maxv=max(t[2] for t in tests)*1.28
for i,origin in enumerate((130,156,182)):
    y=225+i*85
    body+=text(65,y+19,f'Week {origin}',16,'#414956',700)
    for j,method in enumerate(('seasonal','seasonal_trend')):
        v=next(t[2] for t in tests if t[0]==origin and t[1]==method)
        color=('#0874df','#9fbfe7')[j]; yy=y+j*27
        body+=f'<rect x="215" y="{yy}" width="{v/maxv*690:.1f}" height="17" rx="8" fill="{color}"/>'+text(225+v/maxv*690,yy+14,f'{100*v:.1f}%',13,'#424b59',700)
body+='<circle cx="75" cy="475" r="5" fill="#0874df"/>'+text(88,480,'Seasonal naive',13)+'<circle cx="250" cy="475" r="5" fill="#9fbfe7"/>'+text(263,480,'Trend adjusted',13)+text(1020,480,'Results apply only to generated data',12,'#89909c',400,'text-anchor="end"')
Path('readme-backtest.svg').write_text(svg(body),encoding='utf-8')
print('Created readme-demand.svg and readme-backtest.svg')
