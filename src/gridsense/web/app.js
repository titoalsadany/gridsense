'use strict';
const $=s=>document.querySelector(s), main=$('main'), fmt=(x,n=1)=>x==null?'—':Number(x).toFixed(n),
 pct=x=>fmt(100*x)+'%', end=a=>a.at(-1), btn=(id,t,c='')=>'<button id="'+id+'" class="'+c+'">'+t+'</button>',
 card=(l,v,u,t,w=false)=>`<div class="card ${w?'warn':''}"><label>${l}</label><b>${v} <span>${u}</span></b><small>${t}</small></div>`,
 opts=(items,val)=>Object.entries(items).map(([k,v])=>`<option value="${k}" ${k==val?'selected':''}>${v}</option>`).join(''),
 table=(heads,rows)=>`<div class="scroll"><table><thead><tr>${heads.map(x=>'<th>'+x+'</th>').join('')}</tr></thead><tbody>${rows.map(r=>'<tr>'+r.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')}</tbody></table></div>`,
 legend=items=>'<div class="legend">'+items.map(([name,color])=>`<span><i style="color:${color}"></i>${name}</span>`).join('')+'</div>',
 bar=(l,v,x,color='#008b76')=>`<article><div class="row"><span>${l}</span><b>${v}</b></div><div class="track"><div style="background:${color};width:${Math.min(100,Math.abs(x))}%"></div></div></article>`,
 ink='#162a2d',green='#008877',gold='#c48317';
let p,grid='wpuq',positions={},page,timer,seq=0,net='rural3',year='_2034',adoption=50,stress=false,selected,blind=false,labels={};
const info=()=>p.info[grid],pos=()=>positions[grid],iso=i=>new Date(Date.parse(info().start)+i*900000).toISOString(),
 date=i=>iso(i).slice(0,10),time=i=>iso(i).slice(11,16),query=()=>'?grid='+grid+'&i='+pos(),
 names={wpuq:'WPuQ district · measured',rural3:'Rural · base',rural3_2024:'Rural · 2024',rural3_2034:'Rural · 2034',urban6:'Urban · base',urban6_2024:'Urban · 2024',urban6_2034:'Urban · 2034'};
async function api(url,body){
 const res=await fetch('/api/'+url,body?{method:'POST',headers:{'X-GridSense-Token':p.token},body:JSON.stringify(body)}:{});
 if(!res.ok)throw Error('Request failed ('+res.status+'). Reload the dashboard and try again.');
 return res.json()
}
function stop(){clearInterval(timer);timer=null}
window.onunhandledrejection=e=>{stop();$('#error').textContent=e.reason.message};
function chart(lines,count,label,limit=null,now=null,mini=false){
 const W=mini?340:900,H=mini?168:340,x=i=>45+i*(W-68)/(count-1);
 const vs=lines.flatMap(a=>a[0]).concat([limit,0]).filter(Number.isFinite),min=Math.floor(Math.min(...vs)),max=Math.max(...vs,1)*1.1,y=v=>H-32-(v-min)/(max-min)*(H-54);
 let svg=`<svg role="img" aria-label="Power in kilowatts over time" class="chart" viewBox="0 0 ${W} ${H}">`;
 for(let j=0;j<=4;j++){
  const v=min+j*(max-min)/4,t=y(v),i=Math.round(j*(count-1)/4);
  svg+=`<path d="M45 ${t}H${W-20}" stroke="#e1e9e7"/><text x="37" y="${t+4}" text-anchor="end">${fmt(v,mini?1:0)}</text><text x="${x(i)}" y="${H-6}" text-anchor="middle">${label(i)}</text>`
 }
 if(limit!==null){
  svg+=`<path d="M45 ${y(limit)}H${W-20}" stroke="${gold}" stroke-dasharray="6 5"/><path d="M${x(now)} 20V${H-32}" stroke="#607878" stroke-dasharray="4 4"/><text x="${x(now)-6}" y="14" text-anchor="end">Now</text>`;
  const [a,b]=[lines[1][0],lines[2][0]];
  for(let i=1;i<count;i++)if([a[i-1],a[i],b[i-1],b[i]].every(Number.isFinite))
   svg+=`<path d="M${x(i-1)} ${y(a[i-1])}L${x(i)} ${y(a[i])} ${x(i)} ${y(b[i])} ${x(i-1)} ${y(b[i-1])}Z" fill="#dbf2ed"/>`
 }
 for(const [a,c,l] of lines){
  let path='',dots='';
  a.forEach((v,i)=>{if(v!=null){
    path+=(a[i-1]==null?'M':'L')+x(i)+' '+y(v);
    dots+=`<circle cx="${x(i)}" cy="${y(v)}" r="${i===a.length-1||a[i+1]==null?3.5:2}" fill="${c}"><title>${label(i)} · ${l} ${fmt(v,2)} kW</title></circle>`
  }});
  svg+=`<path d="${path}" fill="none" stroke="${c}" stroke-width="2" stroke-linejoin="round"/>${dots}`
 }
 return svg+'</svg>'
}
function controls(){
 let i=pos()+1;
 return `<div class="controls"><input aria-label="Replay date" type="date" id="date" min="${date(info().first+1)}" max="${date(info().last+1)}" value="${date(i)}"><select id="time" aria-label="Replay time">${Array.from({length:96},(_,k)=>`<option ${time(k)==time(i)?'selected':''}>${time(k)}</option>`).join('')}</select>${btn('prev','−15 min')+btn('play',timer?'Pause':'▶ Play','primary')+btn('next','+15 min')+btn('peak','Peak example')}</div>`
}
function step(i){
 positions[grid]=Math.max(info().first,Math.min(info().last,i));
 if(pos()===info().last)stop();
 selected=null;render()
}
function wire(){
 $('#prev').disabled=pos()===info().first;
 $('#next').disabled=$('#play').disabled=pos()===info().last;
 $('#prev').onclick=()=>step(pos()-1);$('#next').onclick=()=>step(pos()+1);
 $('#play').onclick=()=>{if(timer){stop();render()}else{timer=setInterval(()=>step(pos()+1),1500);step(pos()+1)}};
 $('#peak').onclick=()=>{stop();step(info().peak)};
 $('#time').onchange=$('#date').onchange=()=>{
 const t=Date.parse($('#date').value+'T'+$('#time').value+'Z');
 if(Number.isFinite(t))step((t-Date.parse(info().start))/900000-1)
 }
}
function monitor({data:d,cells}){
 const m=grid==='wpuq',i=pos(),v=k=>end(d[k]),l=info().limit,u=v('upper'),warn=u!=null&&u>l,open=cells.filter(c=>'monitor' in c.reason&&c.decision==='reset').length;
 const shift=a=>[null,null,null,null,...a],cat=m?{household:'Household meters',heat_pump:'Heat pump meters',other:'Net balance'}:{household:'Households',heat_pump:'Heat pumps',charger:'Charging',commercial:'Commercial'};
 const scale=Math.max(1,...Object.keys(cat).map(k=>Math.abs(v(k))));
 main.innerHTML=`<div class="layout"><div class="stack"><div class="cards">
 ${card('Transformer import',fmt(v('power')),'kW','Last completed interval')}
 ${card('Upper forecast',fmt(u),'kW','Target starts at '+time(i+4),warn)}
 ${card('Lowest voltage',fmt(v('voltage'),m?1:3),m?'V':'pu',m?v('coverage')+' of 25 homes reporting':'Across simulated buses')}
 ${m?card('Open anomalies',open,'','Home-days · up to 28 days'):card('Transformer load',fmt(v('trafo')),'%','Rated '+p.cases[grid].rating_kva+' kVA')}
 </div><section><div class="row"><h2>Transformer power</h2><span class="pill">24 h replay · ${m?'UTC':'simulation clock'}</span></div>
 ${legend([['Actual',ink],['Forecast',green],['Upper estimate','#78bcaf'],['Warning at '+fmt(l)+' kW',gold]])}
 <div class="scroll"><div class="plot">${chart([[d.power,ink,'Actual'],[shift(d.point),green,'Forecast'],[shift(d.upper),'#78bcaf','Upper']],100,k=>time(i-95+k),l,96)}</div></div>
 <p class="note">Each forecast appears at its target interval. The last estimate uses data through ${time(i+1)}. Gaps indicate unavailable values.</p>${controls()}</section></div>
 <div class="stack"><section><span class="pill ${warn?'warn':''}">${warn?'Early warning':u==null?'No estimate':'Below threshold'} · 45 min ahead</span>
 <h2 style="margin-top:14px">${warn?'High demand possible at ': 'Demand outlook for '}${time(i+4)}</h2>
 <p>The point forecast is <b>${fmt(v('point'))} kW</b>. The upper estimate is <b>${fmt(u)} kW</b> against a ${fmt(l)} kW threshold.</p>
 <small>${m?'Measured district · transformer rating unknown':'SimBench · saved AC power flow'}</small>
 ${btn('reveal',m?'Reveal measured outcome':'Check with power flow','primary wide')}<div id="result" aria-live="polite"></div>
 ${btn('why','Why this warning rule?','wide')}<p hidden id="reason">The calibrated upper estimate triggers a warning above the ${m?'99th':'95th'} percentile of reference demand. This flags a possible peak. Electrical overload requires separate evidence. The peak example was selected retrospectively.</p></section>
 <section><h2>Current contributors</h2><p class="note">${m?'Selected homes only. The balance includes unmetered demand, gaps and the effect of local generation.':'Gross loads before generation and network losses.'}</p>
 ${Object.entries(cat).map(([k,t],j)=>bar(t,fmt(v(k))+' kW',v(k)*100/scale,['#008977','#4ea698','#95b8b2',ink][j])).join('')}
 <a href="${m?'#anomalies':'#scenarios'}">${m?'Review anomalies':'Explore scenarios'} →</a></section></div></div>`;
 wire();
 $('#why').onclick=()=>$('#reason').hidden=!$('#reason').hidden;
 $('#reveal').onclick=async()=>{
 stop();$('#play').textContent='▶ Play';const el=$('#result'),r=await api('reveal'+query());
 el.innerHTML=`<div class="result"><b>${date(i+4)} · ${time(i+4)} · ${fmt(r.power)} kW</b><br>${r.power==null?'No reading to compare with':r.power>l?'Above':'At or below'} the statistical threshold.<br>${m?'Lowest reading '+fmt(r.voltage)+' V':'Transformer '+fmt(r.trafo)+'% · Line '+fmt(r.line)+'%<br>Voltage '+fmt(r.voltage,3)+'–'+fmt(r.high,3)+' pu'}</div>`
 }
}
const decisions={confirmed:'Confirmed',normal:'Not an anomaly',uncertain:'Uncertain',reset:'Unreviewed'};
function anomalies({cells}){
 const count=Math.min(28,Math.floor(pos()/96)+1),flag=c=>'monitor' in c.reason,open=cells.filter(c=>flag(c)&&c.decision==='reset').reverse();
 const items=blind?p.queue:open.map(c=>c.index);
 if(!cells.some(c=>c.index===selected)&&!blind||blind&&!items.includes(selected))selected=items.find(k=>!labels[k]||labels[k]==='reset')??items[0]??end(cells).index;
 const title=k=>p.homes[Math.floor(k/p.days)]+' · '+date(k%p.days*96);
 main.innerHTML=`<div class="layout"><div class="stack"><section><div class="row"><h2>${blind?'Blind review · full archive':'Household anomalies'}</h2>${btn('mode',blind?'Back to heatmap':'Blind review')}</div>
 ${blind?'<p>100 sampled days from the full study. Home IDs and detector flags are hidden. Decisions share the same local ledger.</p>':`<p>WPuQ · ${count} days ending ${date(pos())} UTC · last day through ${time(pos()+1)}</p>
 ${legend([['No flag','#c6ded4'],['Missing readings','#a3afb1'],['Flagged',gold],['Reviewed',green]])}
 <div class="scroll"><div class="matrix" style="grid-template-columns:52px repeat(${count},1fr)"><span>Day</span>${cells.slice(0,count).map(c=>'<span>'+date(c.index*96).slice(-2)+'</span>').join('')}
 ${cells.map((c,j)=>{let k=c.index,t=title(k)+' · '+c.missing+' missing · '+(flag(c)?'flagged · ':'')+decisions[c.decision];
 return (j%count?'':'<b>'+p.homes[Math.floor(k/p.days)]+'</b>')+`<button data-k="${k}" title="${t}" aria-label="${t}" class="${c.decision!='reset'?'done':flag(c)?'flag':c.missing?'missing':''} ${selected===k?'chosen':''}"></button>`}).join('')}</div></div><p class="note">Select a day to inspect it. Reviewed status takes priority over flags, then missing readings.</p>${controls()}`}</section></div>
 <div class="stack"><section><div class="row"><h2>${blind?'Sample':'To review'} · ${items.length}</h2>${btn('export','Export CSV')}</div>
 <div class="list">${items.map((k,j)=>`<button data-k="${k}" class="${k===selected?'selected':''}">${blind?'Sample '+(j+1)+' · '+decisions[labels[k]||'reset']:title(k)}</button>`).join('')||'No open flags in this window.'}</div></section><section id="detail">Loading trace…</section></div></div>`;
 if(!blind)wire();
 $('#mode').onclick=()=>{stop();blind=!blind;selected=null;render()};
 $('#export').onclick=()=>{
 const link=document.createElement('a');link.download='reviews.csv';link.href=URL.createObjectURL(new Blob([['run,index,decision',...Object.entries(labels).map(([k,v])=>[p.detection.run,k,v].join(','))].join('\n')]));
 link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000)
 };
 document.querySelectorAll('[data-k]').forEach(b=>b.onclick=()=>{stop();selected=+b.dataset.k;
 document.querySelectorAll('[data-k]').forEach(x=>x.classList.toggle('chosen',+x.dataset.k===selected));
 document.querySelectorAll('.list button').forEach(x=>x.classList.toggle('selected',+x.dataset.k===selected));
 if($('#play'))$('#play').textContent='▶ Play';detail(selected)});
 detail(selected)
}
async function detail(k){
 const box=$('#detail');box.textContent='Loading trace…';
 const r=await api('day'+query()+'&k='+k+'&blind='+(blind?1:0));
 if(k!==selected||!box.isConnected)return;
 box.innerHTML=`<h3>${r.home||'Sample '+(1+p.queue.indexOf(k))} · ${r.date}</h3>
 ${legend([['Actual kW',ink],['Prior 28-day median',green]])}
 ${chart([[r.expected,green,'Median'],[r.actual,ink,'Meter']],96,time,null,null,true)}
 <p>${blind?'':Object.keys(r.reason).join(' · ')||'No detector flags'}</p><p>Decision · <b>${decisions[r.decision]}</b></p>
 <div class="controls">${Object.entries(decisions).map(([v,t])=>btn(v,v==='reset'?'Reset':t,v==='confirmed'?'primary':'')).join('')}</div><small>Each choice saves locally as ${p.reviewer}.</small>`;
 for(const v of Object.keys(decisions))$('#'+v).onclick=async()=>{
 stop();box.querySelectorAll('button').forEach(b=>b.disabled=true);
 await api('review',{index:k,decision:v});await render()
 }
}
const versions={'':'Base',_2024:'2024',_2034:'2034'},models={persistence:'Last reading',weekly:'Last week',frozen:'Unchanged',recalibrated:'Recalibrated',adapted:'After four weeks'};
function scenarios(){
 const id=net+year,f=p.forecasts[id],c=p.cases[id+(stress?'_double':'')],a=c.annual;
 const policies={evening:'Evening delay',persistence:'Last reading',adapted:'Point forecast',upper:'Upper forecast',telemetry_gaps:'Telemetry gaps'};
 main.innerHTML=`<div class="stack"><div class="row"><h1>Future grid scenarios</h1><div class="controls"><select id="net" aria-label="Grid">${opts({rural3:'Rural',urban6:'Urban'},net)}</select><select id="year" aria-label="Scenario">${opts(versions,year)}</select>${btn('watch','Replay standard grid →','primary')}</div></div>
 <div class="layout"><div class="stack"><section><h2>Forecast error across scenarios</h2><p>Mean absolute error in kW · lower is better</p>${legend([['Unchanged WPuQ model',ink],['After four weeks',green]])}
 ${Object.entries(versions).map(([y,t])=>{let m=p.forecasts[net+y].models;return `<div style="display:grid;grid-template-columns:65px 1fr;align-items:center;margin:15px 0"><b>${t}</b><div>${['frozen','adapted'].map((key,j)=>`<div style="display:flex;align-items:center;gap:8px;font-size:12px"><div style="height:14px;border-radius:3px;background:${j?green:ink};width:${m[key].mae_kw*2.5}%"></div>${fmt(m[key].mae_kw,2)}</div>`).join('')}</div></div>`}).join('')}
 <p>The last reading gave the smallest average error in all six standard cases.</p></section>
 <section><h2>${versions[year]} · forecast comparison</h2><p>${f.n.toLocaleString()} forecasts · warning threshold ${fmt(f.threshold_kw)} kW</p>
 ${table(['Method','Error (kW)','High slots warned','Unmatched alerts'],Object.entries(models).map(([k,l])=>{let m=f.models[k];return [l,fmt(m.mae_kw,2),m.high_warned+' / '+m.high_steps,m.events.unmatched_alerts]}))}
 <p class="note">High slots count individual quarter-hours. Alerts group consecutive warnings.</p></section></div>
 <div class="stack"><section><h2>Device adoption</h2><p>Keep the 2024 grid fixed. Add a share of the extra devices from 2034.</p><label for="adoption">Share added · <b id="share"></b></label><input id="adoption" type="range" min="0" max="100" step="10" value="${adoption}"><div id="spread"></div></section>
 <section><h2>Monitoring · ${versions[year]}</h2>${bar('Injected faults detected',pct(p.monitoring[id].scores.all.recall),100*p.monitoring[id].scores.all.recall)}<p>${pct(p.monitoring[id].control_rate)} of unchanged home-days flagged in this simulation.</p></section></div></div>
 <section><div class="row"><h2>Charging flexibility · ${versions[year]}</h2>${year==='_2034'?btn('stress',stress?'Restore standard case':'Explore 2× stress case'):''}</div>
 <p>${stress?'Synthetic 2× stress test · applies only to this panel. ':''}${c.heat_pumps} heat pumps · ${c.hls} chargers · annual transformer maximum ${fmt(a.trafo_pct)}% · ${a.breach_steps} intervals outside limits</p>
 ${table(['Schedule','Peak import (kW)','Transformer','Line','Voltage (pu)','Moved (kWh)','Breaches'],Object.entries({baseline:c.baseline,...c.policies}).map(([k,v])=>{let r=v.ac||v;return [policies[k]||'Original',fmt(r.max_import_kw),fmt(r.trafo_pct)+'%',fmt(r.line_pct)+'%',fmt(r.min_pu,3)+' – '+fmt(r.max_pu,3),fmt(v.shift_kwh||0),r.breach_steps]}))}
 <p class="note">Same evaluation period after four weeks for all schedules. Saved simulations only. No vehicles are controlled.</p></section></div>`;
 $('#net').onchange=e=>{net=e.target.value;scenarios()};
 $('#year').onchange=e=>{year=e.target.value;stress=false;scenarios()};
 $('#watch').onclick=()=>{grid=id;location.hash='monitor'};
 if($('#stress'))$('#stress').onclick=()=>{stress=!stress;scenarios()};
 $('#adoption').oninput=()=>{
 adoption=+$('#adoption').value;$('#share').textContent=adoption+'%';
 const rows=p.ladder[net].rows.filter(r=>r.percent===adoption),values=rows.map(r=>r.ac.trafo_pct);
 $('#spread').innerHTML=`<p>+${rows[0].hp} heat pumps · +${rows[0].charging} chargers</p>${bar('Peak transformer load',fmt(Math.min(...values),2)+'–'+fmt(Math.max(...values),2)+'%',Math.max(...values))}<small>Range across ${rows.length} saved device selections. Counts are rounded.</small>`
 };$('#adoption').oninput()
}
async function research(id){
 const study=window.researchStudy||'independent',independent=study==='independent';
 const data=await api('research?study='+study);
 if(id!==seq)return;
 const feeds=[...new Set(data.map(r=>r.site))],labels={tree:'Tree',hybrid:'PWCF + tree',PWCF:'PWCF'},budgets=independent?[90,365]:[7,14,30,45,90,180,365];
 const dates=independent?['2024-04-01','2024-07-01','2024-10-01','2025-01-01']:['2024-07-01','2025-01-01'];
 const dateNames={'2024-04-01':'April 2024','2024-07-01':'July 2024','2024-10-01':'October 2024','2025-01-01':'January 2025'};
 main.innerHTML=`<div class="stack"><div class="row"><h1>German feeder study</h1><span class="pill">FeederBW · measured demand</span></div>
 <div class="row"><div class="controls"><select id="research-study" aria-label="Research study"><option value="independent" ${independent?'selected':''}>Independent validation · 19 feeders</option><option value="exploratory" ${independent?'':'selected'}>Earlier exploratory study · 20 feeders</option></select>
 <select id="feeder" aria-label="Feeder"><option value="">All ${feeds.length} feeders</option>${feeds.map(f=>'<option value="'+f+'">Feeder '+String(f).padStart(3,'0')+'</option>').join('')}</select>
 <select id="period" aria-label="Test window"><option value="">All ${dates.length} windows</option>${dates.map(d=>'<option value="'+d+'">'+dateNames[d]+'</option>').join('')}</select>
 <select id="budget" aria-label="History in days">${budgets.map(d=>'<option '+(d===90?'selected':'')+' value="'+d+'">'+d+' days</option>').join('')}</select></div>
 <a class="btn" href="/reports/${independent?'independent_scores':'feeders'}">All scores · CSV</a></div>
 ${independent?'<section><h2>Coverage needs improvement</h2><p>The 90-day hybrid averaged 97.01% coverage against a 98% target. Its worst period was 84.78%, and 21 of 68 eligible periods fell below 97%. These are study-wide findings. A lower average loss does not establish reliable upper forecasts on every feeder.</p><p>Eight of 76 planned periods failed the saved data requirements. Sixteen feeders have all four seasons. <a href="/reports/eligibility">Inspect eligibility and exclusions</a>.</p></section>':''}
 <div id="metrics" class="cards"></div><div class="pair"><section><h2>Upper forecast loss</h2><p>Shorter bars mean lower loss. I average eligible windows within each feeder, then give feeders equal weight.</p><div id="bars"></div><p class="result" id="comparison"></p></section>
 <section><h2>History comparison</h2><div id="history"></div><small>Days include the calibration period. Models are compared at matched target times.</small></section></div>
 <section><h2>${independent?'What the independent study found':'Earlier exploratory findings'}</h2>
 <p>${independent?'At 90 days the hybrid reduced average loss by 4.73% against the tree and won on 15 of 19 feeders after averaging their eligible seasons. The paired difference was −0.1107, with a 95% feeder bootstrap interval of [−0.1789, −0.0403]. This supports an average loss improvement under the saved rule. The full-year tree still had lower average loss than the 90-day hybrid. These are study-wide comparisons.':'The earlier 90-day hybrid scored 1.6884 against 1.8170 for the 90-day tree. Removing feeder 016 reversed that average advantage. These exploratory results informed the later independent protocol.'}</p>
 <button id="exception">${independent?'Inspect worst hybrid coverage · feeder 035 in January':'Inspect feeder 016 in July'}</button> <button id="reset">Reset filters</button>
 <details><summary>Method and limits</summary><p>Each window spans 14 days. The target is the upper 98th percentile of signed active power, one hour between interval starts or 45 minutes after the latest input interval ends. Coverage counts readings at or below the bound. Scaled loss divides quantile loss by mean absolute power and multiplies by 100. It cannot establish equipment overload.</p><p>${independent?'Settings were fixed before this comparison. The retained 68 periods contain 90,518 matched targets. Missing seasons affect representativeness. Feeders share one operator and may share weather. The results do not establish national generalization or a minimum history requirement.':'The earlier study uses two seasonal windows and 53,590 matched targets.'}</p></details>
 <div class="controls"><a class="btn" href="/reports/${independent?'independent':'history'}">Study report</a><a class="btn" href="/reports/validation">German transformer validation</a></div></section></div>`;
 function update(){
 const rows=data.filter(r=>(!$('#feeder').value||r.site==$('#feeder').value)&&(!$('#period').value||r.start==$('#period').value)),d=+$('#budget').value;
 const selected=(k,n=d)=>rows.filter(r=>r.days===n&&r.model===k);
 const mean=(k,n,fn)=>{const a=selected(k,n),groups=new Map();for(const r of a){if(!groups.has(r.site))groups.set(r.site,[]);groups.get(r.site).push(fn(r))}const v=[...groups.values()].map(g=>g.reduce((s,x)=>s+x,0)/g.length);return v.length?v.reduce((s,x)=>s+x,0)/v.length:NaN};
 const show=(v,n=4)=>Number.isFinite(v)?fmt(v,n):'—',score=(k,n=d)=>mean(k,n,r=>100*r.loss_kw/r.scale_kw),cov=k=>mean(k,d,r=>r.coverage),h=score('hybrid'),t=score('tree'),mx=Math.max(...Object.keys(labels).map(k=>score(k)).filter(Number.isFinite));
 const hy=selected('hybrid'),worst=hy.length?Math.min(...hy.map(r=>r.coverage)):NaN,below=hy.filter(r=>r.coverage<.97).length;
 $('#metrics').innerHTML=card('Forecast intervals',selected('tree').reduce((s,r)=>s+r.test,0).toLocaleString('en-US'),'','Matched across methods')+card('Tree coverage',show(100*cov('tree'),2),'%','Target 98%')+card('Hybrid coverage',show(100*cov('hybrid'),2),'%','Target 98%')+card('Worst hybrid period',show(100*worst,2),'%','Among selected eligible periods')+card('Hybrid periods below 97%',below+' / '+hy.length,'','Descriptive reporting threshold');
 $('#bars').innerHTML=Number.isFinite(mx)?Object.keys(labels).filter(k=>Number.isFinite(score(k))).map((k,j)=>bar(labels[k],show(score(k)),100*score(k)/mx,[ink,green,gold][j])).join(''):'<p>No eligible results for these filters. See the eligibility report.</p>';
 $('#comparison').textContent=Number.isFinite(h)&&Number.isFinite(t)?'Hybrid loss is '+fmt(100*Math.abs(h/t-1),2)+'% '+(h<t?'lower':'higher')+' than tree loss with '+d+' days of history.':'This selection has no eligible hybrid/tree comparison.';
 $('#history').innerHTML=table(['Days','Tree','PWCF + tree'],budgets.map(n=>[n,show(score('tree',n)),show(score('hybrid',n))]));
 }
 $('#research-study').onchange=e=>{window.researchStudy=e.target.value;render()};
 for(const s of ['#feeder','#period','#budget'])$(s).onchange=update;
 $('#exception').onclick=()=>{$('#feeder').value=independent?35:16;$('#period').value=independent?'2025-01-01':'2024-07-01';$('#budget').value=90;update()};
 $('#reset').onclick=()=>research(id);
 update()
}



function evidence(){
 const q=p.quality.main,a=p.audit,r=p.detection.injected.monitor.all;
 main.innerHTML=`<div class="stack"><div class="row"><h1>Evidence</h1><span class="pill">Local study · saved results</span></div>
 <div class="cards">${card('Measured homes',q.selected,'','WPuQ · April–December 2020')+card('Forecasts checked',a.verified_forecasts.toLocaleString(),'','Six SimBench scenarios')+card('Annual simulations',a.unique_annual_runs,'','Distinct AC power flows')+card('Cross-checks',a.checked_snapshots,'','Snapshots vs pandapower')}</div>
 <div class="pair"><section><h2>Measured data · WPuQ</h2><p>The district transformer covers more than the selected homes. ${pct(q.missing_home_intervals/q.possible_home_intervals)} of selected home intervals were incomplete under the quality check.</p>
 <p>Only ${q.test_above_p99} test intervals exceeded ${fmt(q.threshold_kw,2)} kW. Too few to establish reliable peak detection. No verified transformer rating is available.</p>
 <p>Monitor uses the saved gradient boosting forecast and calibrated upper bound. The 60-minute interval-start difference gives 45 minutes of advance notice.</p>
 <small>Schlemminger et al. · WPuQ v2.0 · DOI 10.5281/zenodo.5642902 · CC BY 4.0 · aggregated and aligned to 15 minutes</small></section>
 <section><h2>Does simulation help training?</h2><p>Upper forecast loss at 60 minutes · lower is better</p>
 ${table(['Training','Scratch','Tuned','PWCF'],p.transfer.filter(v=>v.minutes===60).map(v=>[v.group.replace('main_','').replace('precovid_all','Earlier split'),fmt(v.scratch,3),fmt(v.tuned,3),fmt(v.pwcf,3)]))}
 <small>1, 3 and 6 indicate fitting months. With one month, tuning helped. The full-history effect was uncertain.</small></section>
 <section><h2>Meter fault detection</h2><p>Detected ${r.tp.toLocaleString()} of ${r.n.toLocaleString()} injected cases. Real flags need human review.</p>
 ${table(['Test','Precision','Recall'],Object.entries(p.detection.injected.monitor).map(([k,v])=>[k,pct(v.precision),pct(v.recall)]))}</section>
 <section><h2>Grid checks · SimBench</h2><p>Peak annual loading by standard scenario. Simulated years describe grid configurations.</p>
 ${table(['Grid','Transformer','Line','Breaches'],Object.keys(p.forecasts).map(k=>{let v=p.cases[k].annual;return [names[k],fmt(v.trafo_pct)+'%',fmt(v.line_pct)+'%',v.breach_steps]}))}
 <p>Largest overnight charging energy mismatch was ${a.max_error_kwh.toExponential(2)} kWh.</p></section></div>
 <section><h2>Download study files</h2><p>Reports in Markdown and machine-readable JSON results</p><div class="controls">${Object.entries({quality:'Data quality',forecast:'Training review',anomalies:'Anomalies',scenarios:'Scenarios',verification:'Verification JSON',metrics:'Forecast JSON'}).map(([k,t])=>`<a class="btn" href="/reports/${k}" download>${t} ↓</a>`).join('')}</div></section></div>`
}
async function render(){
 const id=++seq;$('#error').textContent='';
 page=location.hash.slice(1);if(!['monitor','anomalies','scenarios','research','evidence'].includes(page))page='monitor';
 document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('active',a.hash==='#'+page));
 if(page==='anomalies')grid='wpuq';
 $('#source').innerHTML=page==='monitor'||page==='anomalies'?`${page==='monitor'?'<select id="grid" aria-label="Data source">'+opts(names,grid)+'</select>':'WPuQ · measured'}<span>${page==='anomalies'&&blind?'Archive':'Replay · '+date(pos()+1)+' '+time(pos()+1)}</span>`:page==='scenarios'?'SimBench · simulated':'Research archive';
 if($('#grid'))$('#grid').onchange=e=>{stop();grid=e.target.value;render()};
 if(page==='scenarios')return scenarios();
 if(page==='research')return research(id);
 if(page==='evidence')return evidence();
 const data=await api('window'+query());
 if(id!==seq)return;
 if(page==='monitor')return monitor(data);
 labels=await api('labels');if(id===seq)anomalies(data)
}
async function init(){
 p=await api('start');for(let [k,v] of Object.entries(p.info))positions[k]=v.peak;
 window.onhashchange=()=>{stop();blind=false;selected=null;window.scrollTo(0,0);render()};render()
}
init()
