(() => {
  const data = window.LAB_DATA;
  const select = document.getElementById('category');
  const range = document.getElementById('adjustment');
  const pct = n => `${(n * 100).toFixed(1)}%`;
  const fmt = n => Math.round(n).toLocaleString('en-US');
  const mean = values => values.reduce((a,b) => a+b,0)/values.length;
  function render() {
    const item = data.series[select.value], adjust = Number(range.value)/100;
    const history=item.history.map(d=>d.demand), future=item.future, scenario=future.map(v=>v*(1+adjust));
    const total=future.reduce((a,b)=>a+b,0);
    document.getElementById('adjustment-value').textContent=`${adjust>=0?'+':''}${range.value}%`;
    document.getElementById('scenario-total').textContent=fmt(total*(1+adjust));
    document.getElementById('baseline-total').textContent=`${fmt(total)} baseline units`;
    const max=Math.max(...history,...future,...scenario)*1.12, min=0, width=1000, height=230, left=44, right=20, top=12, bottom=25;
    const x=i=>left+i*(width-left-right)/64, y=v=>top+(max-v)/(max-min)*(height-top-bottom);
    const path=(values,start)=>values.map((v,i)=>`${i?'L':'M'}${x(start+i).toFixed(1)},${y(v).toFixed(1)}`).join(' ');
    const grid=[0,.25,.5,.75,1].map(t=>`<line x1="${left}" y1="${y(max*t)}" x2="${width-right}" y2="${y(max*t)}" stroke="#e4e4e9"/><text x="${left-9}" y="${y(max*t)+4}" text-anchor="end" fill="#9999a2" font-size="11">${Math.round(max*t)}</text>`).join('');
    document.getElementById('chart').innerHTML=`<svg viewBox="0 0 ${width} ${height}" preserveAspectRatio="none" aria-hidden="true">${grid}<line x1="${x(51)}" y1="${top}" x2="${x(51)}" y2="${height-bottom}" stroke="#b6b6bf" stroke-dasharray="4 5"/><path d="${path(history,0)}" fill="none" stroke="#363740" stroke-width="2.5" vector-effect="non-scaling-stroke"/><path d="${path([history[51],...future],51)}" fill="none" stroke="#0871db" stroke-width="2.5" vector-effect="non-scaling-stroke"/><path d="${path([history[51],...scenario],51)}" fill="none" stroke="#c17a20" stroke-width="2" stroke-dasharray="5 4" vector-effect="non-scaling-stroke"/><text x="${left}" y="${height-2}" fill="#9999a2" font-size="11">52 weeks ago</text><text x="${x(51)}" y="${height-2}" text-anchor="middle" fill="#9999a2" font-size="11">Forecast origin</text><text x="${width-right}" y="${height-2}" text-anchor="end" fill="#9999a2" font-size="11">+13 weeks</text></svg>`;
    const seasonal=item.tests.filter(t=>t.method==='seasonal'), trend=item.tests.filter(t=>t.method==='seasonal_trend');
    document.getElementById('metrics').innerHTML=`<article><small>SEASONAL NAIVE · MEAN WAPE</small><strong>${pct(mean(seasonal.map(t=>t.wape)))}</strong><p>Average across three origins</p></article><article><small>TREND ADJUSTED · MEAN WAPE</small><strong>${pct(mean(trend.map(t=>t.wape)))}</strong><p>Average across three origins</p></article><article><small>FORECAST HORIZON</small><strong>13 weeks</strong><p>Predictions frozen at each origin</p></article>`;
    document.getElementById('backtest').innerHTML=item.tests.map(t=>`<tr><td>${t.origin}</td><td>${t.method==='seasonal'?'Seasonal naive':'Trend adjusted'}</td><td>${t.mae.toFixed(1)}</td><td>${pct(t.wape)}</td><td>${t.bias>=0?'+':''}${pct(t.bias)}</td></tr>`).join('');
  }
  select.addEventListener('change',render); range.addEventListener('input',render); render();
  document.getElementById('cohorts').innerHTML=data.cohorts.map(c=>`<div class="cohort-row"><div>${c.origin} · ${c.segment==='segment_a'?'Segment A':'Segment B'} <small>(n=${c.n})</small></div><div>${pct(c.predicted)} predicted / ${pct(c.observed)} observed</div><div class="bar"><span style="width:${100*c.predicted}%"></span></div></div>`).join('');
})();
