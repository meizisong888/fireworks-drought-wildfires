import {defaults,periods,periodLabel,sizeLabels,number,integer,pct,signed,sum,parseState,stateSearch,getJSON,loadData,dailySelection,timeSummary,calendarSeries,geoSelection,countySummary,stateSummary,droughtComparison} from './data.js';
import {columns,horizontal,droughtBars,empty,hideTip} from './charts.js';
const $=id=>document.getElementById(id), d3=window.d3;
let data,state,recordRows=[],recordCache=new Map(),recordVersion=0,toastTimer,resizeTimer;
const month=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const dateLabel=md=>`${month[+md.slice(0,2)-1]} ${+md.slice(3)}`;
const stateName=()=>state.state==='ALL'?'Study area':data.meta.states.find(x=>x.code===state.state).name;
const activeScope=()=>`${stateName()} · ${periodLabel(state.period)} · ${sizeLabels[state.size]}`;
const windowLabel=()=>state.window==='july'?'July 1–7':'Full calendar year';
function text(id,value){$(id).textContent=value;}
function notify(message){text('toast',message);$('toast').hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').hidden=true,4500);}
function option(value,label){const el=document.createElement('option');el.value=value;el.textContent=label;return el;}
function table(id,headers,rows,rowClass){
  const node=$(id);node.replaceChildren();const t=document.createElement('table'),head=t.createTHead().insertRow();
  for(const label of headers){const th=document.createElement('th');th.scope='col';th.textContent=label;head.append(th);}
  const body=t.createTBody();rows.forEach((r,i)=>{const tr=body.insertRow();if(rowClass)tr.className=rowClass(r,i);r.forEach(v=>{const td=tr.insertCell();td.textContent=v??'—';});});node.append(t);
}
function setPressed(attr,value){document.querySelectorAll(`[data-${attr}]`).forEach(b=>b.setAttribute('aria-pressed',b.dataset[attr]===value));}
function updateURL(){history.replaceState(null,'',`${location.pathname}?${stateSearch(state)}${location.hash}`);}
function change(patch){state={...state,...patch};hideTip();render();}
function renderControls(){
  if(state.state==='ALL')state.geo='states';
  if(state.geo==='counties'&&!['count','acres'].includes(state.metric))state.metric='count';
  $('state').value=state.state;$('period').value=state.period;$('size').value=String(state.size);
  $('include-anomalies').checked=state.anomalies;$('include-placed').checked=state.placed;
  for(const o of $('state').options)o.disabled=!state.anomalies&&['WV','NY'].includes(o.value);
  $('geo-window').value=state.window;
  const metrics=state.geo==='counties'?[['count','Reported fire count'],['acres','Reported acres']]:[['population','Fires / 100k residents / year'],['area','Fires / 1,000 sq mi / year'],['count','Reported fire count'],['acres','Reported acres']];
  $('geo-metric').replaceChildren(...metrics.map(([v,t])=>option(v,t)));$('geo-metric').value=state.metric;
  setPressed('time',state.time);setPressed('geo',state.geo);
  text('filter-status',`${activeScope()} · WV/NY ${state.anomalies?'included':'excluded'}`);
  $('anomaly-warning').hidden=!state.anomalies;
  text('anomaly-warning','WV and NY are included. Their cause-timing patterns were flagged in the project; miscoding is unconfirmed. The first-screen 52% finding remains the fixed WV/NY-excluded full-study result.');
}
function renderHero(){
  const h=data.meta.headline;
  columns('hero-chart',[{key:'Jun 24–30',value:h.before/70,n:h.before},{key:'Jul 1–7',value:h.july/70,n:h.july},{key:'Jul 8–14',value:h.after/70,n:h.after}],{
    title:'Full study: July 1–7 concentrates reported fireworks fires',unit:'Reported fires / day / year',small:true,highlight:d=>d.key==='Jul 1–7',
    describe:d=>`${d.key}: ${integer(d.n)} reported fires in 2015–2024\n${number(d.value)} fires per calendar day per year\nSeven days × ten years; WV/NY excluded`});
}
function renderTiming(){
  const items=dailySelection(data,state),t=timeSummary(items),years=periods(state.period),baseline=t.before+t.after;
  text('time-scope',`${activeScope()} · reported fires, through 2024`);
  $('time-stats').replaceChildren();
  for(const [value,label,sub] of [[integer(t.n),'All-year reported fires',`${years.length} selected year${years.length>1?'s':''}`],[integer(t.july),'July 1–7 discoveries',`${pct(t.july,t.n)} of selected fires`],[integer(t.july4),'July 4 discoveries','One date, not the whole week'],[baseline?`${number(t.july*2/baseline)}×`:'—','July-week daily count ratio',baseline<10?`Small baseline: n=${baseline}`:`Neighbouring weeks: n=${integer(baseline)}`]]){
    const box=document.createElement('div');box.className='stat';for(const [cls,str]of[['value',value],['label',label],['sub',sub]]){const span=document.createElement('span');span.className=cls;span.textContent=str;box.append(span);}$('time-stats').append(box);
  }
  if(!t.n)empty('timing-chart','No reported fires in this selection','The study covers this state and year selection, but contains no matching fireworks records. This is a recorded zero, not proof that no fires happened.');
  else columns('timing-chart',calendarSeries(items,state),{
    title:`${activeScope()}: reported fires by calendar discovery date`,unit:'Reported fires per calendar day, averaged over selected years',
    label:d=>state.time==='year'?month[+d.key.slice(0,2)-1]:dateLabel(d.key),highlight:d=>d.key==='07-04',shade:d=>d.key>='07-01'&&d.key<='07-07',
    describe:d=>d.value===null?`${dateLabel(d.key)}: no calendar exposure\nNone of the selected years is a leap year.`:`${dateLabel(d.key)} · ${stateName()}\n${integer(d.n)} reported fires across ${d.years} year${d.years>1?'s':''}\n${number(d.value)} per calendar day per year\n${sizeLabels[state.size]}`});
  const profile=calendarSeries(items,state),windowN=sum(profile,'n');
  let takeaway=t.n?`${integer(t.july)} of ${integer(t.n)} selected reported fires (${pct(t.july,t.n)}) were discovered July 1–7; ${integer(t.july4)} were discovered on July 4.`:'No matching records. A share or comparison ratio is undefined when its denominator is zero.';
  if(state.time==='newyear')takeaway=`${integer(windowN)} reported fires fall on December 28–31 or January 1–3 within the selected calendar years. This is not a set of consecutive cross-year holiday seasons.`;
  text('timing-takeaway',takeaway);
  const all=data.all.filter(r=>years.includes(r.year)&&(state.state==='ALL'||r.state===state.state)&&(state.anomalies||!['WV','NY'].includes(r.state))),den=sum(all,'n');
  text('timing-note',`Calendar dates are aligned by month and day, not day-of-year. February 29 uses only selected leap years (${years.filter(y=>y%4===0).join(', ')||'none'}); it is unavailable otherwise. ${state.time==='july'?'Displayed profile: June 25–July 10. ':''}For context, ${integer(t.n)} selected fireworks records are ${pct(t.n,den)} of ${integer(den)} all-cause fires in the same state/year coverage; the all-cause denominator includes every fire size. Discovery dates and reporting do not establish ignition timing.`);
  const rows=years.map(y=>{const q=timeSummary(items.filter(r=>r.year===y)),n=q.before+q.after;return [String(y)+(y===2021?' · InFORM begins':''),integer(q.before),integer(q.july),integer(q.after),n?`${number(q.july*2/n)}×${n<10?' · n<10':''}`:'Unavailable',integer(q.n),number(q.acres)];});
  table('year-table',['Year','Jun 24–30 fires','Jul 1–7 fires','Jul 8–14 fires','Daily count ratio','All-year fires','All-year acres'],rows,r=>r[0].startsWith('2021')?'era-start':'');
}
function renderGeography(){
  const countyMode=state.geo==='counties',years=periods(state.period);
  $('county-controls').hidden=!countyMode;
  text('geo-scope',`${countyMode?stateName():'All included study states'} · ${periodLabel(state.period)} · ${windowLabel()} · ${sizeLabels[state.size]} · reported fires, through 2024`);
  if(countyMode){
    const result=countySummary(data,state),{counties,input,available}=result;
    if(!counties.some(c=>c.key===state.county))state.county='';
    $('county').replaceChildren(option('','All counties & unplaced records'),...counties.slice().sort((a,b)=>a.label.localeCompare(b.label)).map(c=>option(c.key,`${c.label} · n=${integer(c.n)}`)));
    $('county').value=state.county;
    text('geo-coverage',`${integer(sum(input,'n'))} state records in this window. ${integer(result.missing)} lack an original county code; ${integer(result.unplaced)} remain unplaced after coordinate matching. This view includes ${integer(sum(available,'n'))} records and excludes ${integer(result.excluded)}. ${state.placed?'Coordinate placements are included.':'Only reported county codes are included.'}${state.state==='CT'?' Historic Connecticut counties are shown; a 2024-boundary county median is not comparable.':''}`);
    const top=counties.slice(0,10),chosen=counties.find(c=>c.key===state.county);
    if(chosen&&!top.some(c=>c.key===chosen.key))top.push(chosen);
    const units=state.metric==='acres'?'Total reported acres in selected window':'Total reported fires in selected window';
    if(sum(available,'n')===0)empty('geo-chart','No matching county records',result.excluded?`${result.excluded} state records cannot enter this county view under the selected placement rule.`:'No matching fireworks fires were recorded in this covered state and period. County zeros mean no records, not no fires.');
    else horizontal('geo-chart',top,{title:`${stateName()}: counties by ${units.toLowerCase()}`,unit:units,county:state.metric==='count',selected:state.county,onClick:c=>change({county:c.key}),
      describe:c=>`${c.label} · FIPS ${c.key}\n${integer(c.n)} reported fires · ${number(c.acres)} acres\n${integer(c.placed)} coordinate-placed records\nAgencies: ${Object.entries(c.agencies).map(([k,n])=>`${k} ${n}`).join(', ')||'no records'}\nClick or press Enter to inspect this county.`});
    text('geo-takeaway',`${top.length>10?'Top 10 plus the selected county':'Up to 10 counties'}, sorted by ${state.metric==='acres'?'reported acres':'reported count'}. ${state.metric==='count'?'Teal bar segments identify coordinate-placed records; labels identify the leading reporting agency.':'Acres can be dominated by one large record. Inspect the records before interpreting the ordering.'} Click a county to see its yearly history.`);
    text('geo-note',`Counts describe reporting, not risk or jurisdiction. Small samples (n<10) are unstable. ${state.state==='SD'?'BIA is the dominant reporting agency here; these are not instructions to patrol tribal land. ':''}State totals retain records without a usable county. ${state.metric==='acres'?'Source-coded Sawmill (AZ, 2017; 46,991 acres) is retained in acre totals; the project identifies it as an exploding-target event. ':''}County rates are not shown because small populations and small samples make them unstable.`);
    renderCountyDetail(chosen,counties);
  } else {
    $('county-detail').hidden=true;
    const states=stateSummary(data,state),top=states.slice(0,12),chosen=states.find(c=>c.code===state.state);
    if(chosen&&!top.some(c=>c.key===chosen.key))top.push(chosen);
    const units={count:'Total reported fires',acres:'Total reported acres',population:'Reported fires / 100,000 residents / year',area:'Reported fires / 1,000 land sq mi / year'}[state.metric];
    horizontal('geo-chart',top,{title:`State comparison: ${units}`,unit:units,selected:state.state,onClick:c=>change({state:c.code,geo:'counties',metric:'count',county:''}),describe:c=>`${c.name}\n${units}: ${number(c.value)}\nRaw n=${integer(c.n)} · ${number(c.acres)} acres\nPopulation: ${integer(c.population)} (2020–2024 average)\nLand area: ${number(c.area)} sq mi (2024)\nClick to explore this state's counties.`});
    text('geo-coverage',`Showing ${top.length>12?'top 12 plus the selected state':'the 12 highest values'} among ${states.length} included states/DC. State totals include records with unknown counties. WV/NY ${state.anomalies?'included and flagged':'excluded'}. County placement controls do not change state totals.`);
    text('geo-takeaway','Change the yardstick, then inspect the reporting context. Population and land-area rates provide scale; they are not the chance that a firework starts a fire. Click a state to open its county view.');
    text('geo-note',`Rates use the selected ${years.length} year${years.length>1?'s':''} and ${windowLabel().toLowerCase()}: fires ÷ years ÷ denominator. Population: Census Vintage 2024, fixed 2020–2024 average. Land area: 2024 Gazetteer, square miles. Small counts remain visible in tooltips. Minimum size can substantially change the ordering. ${state.metric==='acres'?'Acre totals retain Sawmill, AZ (2017), 46,991 acres, identified in the project as an exploding-target event coded as fireworks.':''}`);
  }
  renderRecords();
}
function renderCountyDetail(chosen,counties){
  $('county-detail').hidden=!chosen;if(!chosen)return;
  text('county-title',`${chosen.label} · ${windowLabel()}`);
  const median=state.state==='CT'?null:d3.median(counties,c=>c.value),years=periods(state.period),agency=Object.entries(chosen.agencies).sort((a,b)=>b[1]-a[1]).map(([k,v])=>`${k}: ${integer(v)}`).join(' · ');
  text('county-summary',`${integer(chosen.n)} reported fires · ${number(chosen.acres)} acres · ${integer(chosen.placed)} coordinate-placed. ${median===null?'State county median unavailable: boundary definitions differ.':`Median across all ${counties.length} counties, including no-record counties: ${number(median)} ${state.metric==='acres'?'acres':'fires'} over the same selected years.`} Agencies: ${agency||'no matching records'}.`);
  const rows=years.map(y=>{const yr=chosen.year[y]||{n:0,acres:0};return {key:String(y),value:state.metric==='acres'?yr.acres:yr.n,...yr};});
  columns('county-year-chart',rows,{title:`${chosen.label}: yearly reported ${state.metric==='acres'?'acres':'fires'}`,unit:state.metric==='acres'?'Reported acres per year':'Reported fires per year',yearMarker:true,describe:r=>`${chosen.label} · ${r.key}\n${integer(r.n)} fires · ${number(r.acres)} acres\n${windowLabel()} · ${sizeLabels[state.size]}`});
  table('county-history',['Year','Reported fires','Reported acres','Reporting era'],rows.map(r=>[r.key,integer(r.n),number(r.acres),+r.key>=2021?'InFORM':'Legacy / transition']),r=>r[0]==='2021'?'era-start':'');
}
function renderDrought(){
  const {counties,selected,unplaced}=droughtComparison(data,state);
  const control=$('drought-county');control.disabled=!selected;
  control.replaceChildren(...(selected?counties.map(c=>option(c.key,c.label)):[option('',state.state==='ALL'?'Choose one covered state':'No counties in drought coverage')]));
  $('drought-annual').hidden=!selected;$('drought-status').hidden=true;
  text('drought-groups','');text('drought-coverage','');$('drought-year-table').replaceChildren();
  if(!selected){
    text('drought-scope',`${activeScope()} · July 1–7 only`);
    empty('drought-chart',state.state==='ALL'?'Choose a state to compare one county':'No drought data for this state',
      'Downloaded county assessments cover CA, CO, FL, MT, ND, SD, TX, WA and WY in 2015–2024. Use the shared State control to choose one of these states.');
    text('drought-takeaway','No county comparison is available for this selection. Missing coverage is not a zero count or a zero drought percentage.');
    return;
  }
  state.droughtCounty=selected.key;control.value=selected.key;
  text('drought-scope',`${selected.label}, ${stateName()} · ${periodLabel(state.period)} · July 1–7 only · ${sizeLabels[state.size]} · reported + coordinate-placed counties`);
  const {annual,groups}=selected,[dry,other]=groups;
  droughtBars('drought-chart',groups,`${selected.label}: average reported July 1–7 fires in dry and other years`);
  text('drought-groups',groups.map(g=>`${g.label}: ${g.years.length?`${g.years.length} year${g.years.length===1?'':'s'} · ${integer(g.n)} reported fires · years ${g.years.join(', ')}`:'No comparison years'}.`).join(' '));
  table('drought-year-table',['Year','County area in D1+ drought (%)','Group','Reported July 1–7 fires'],annual.map(r=>[
    String(r.year),r.d1===null?'Unavailable':number(r.d1),r.group,r.n===null?'Unavailable':integer(r.n)]));
  const missingAssessment=annual.filter(r=>r.d1===null).map(r=>r.year),missingFire=annual.filter(r=>r.n===null).map(r=>r.year);
  const issues=[];
  if(annual.length===1)issues.push('Only one year is selected. A cross-year comparison needs both Dry and Other years.');
  if(!dry.years.length||!other.years.length){
    for(const g of groups.filter(g=>!g.years.length))issues.push(`${g.label}: No comparison years with valid drought and fire-data coverage.`);
    issues.push('Expand Discovery year(s) or choose another county.');
  }
  if(missingAssessment.length)issues.push(`Unavailable drought assessments: ${missingAssessment.join(', ')}. These years do not enter either group average.`);
  if(missingFire.length)issues.push(`Unavailable fire-data coverage: ${missingFire.join(', ')}. These counts are not assumed to be zero.`);
  if(issues.length){$('drought-status').hidden=false;text('drought-status',issues.join(' '));}
  if(dry.value!==null&&other.value!==null){
    text('drought-takeaway',dry.n===0&&other.n===0?
      `${annual.every(r=>r.d1!==null&&r.n!==null)?'No matching reported fires in the selected county-years.':'No matching reported fires in the county-years used for these averages. Years with unavailable data are excluded; see the annual table.'} Both groups average 0; this does not establish that no fires occurred or that there was no risk.`:
      `In ${selected.label}, the selected dry years averaged ${number(dry.value)} reported fireworks fires during July 1–7, compared with ${number(other.value)} in other years. Difference (Dry − Other): ${signed(dry.value-other.value)} reported fires per week.`);
  }else{
    const available=groups.find(g=>g.value!==null);
    text('drought-takeaway',available?`In ${selected.label}, ${available.label.toLowerCase()} averaged ${number(available.value)} reported fireworks fires during July 1–7. The other group has no comparison years; no difference is calculated.`:'There are no years with both a valid drought assessment and known fire-data coverage in this selection. The annual table shows what is unavailable.');
  }
  text('drought-coverage',`Matching rule: reported county codes take priority; coordinate-placed records are included. ${integer(selected.placed)} of ${integer(selected.n)} matching county records were coordinate-placed. Across ${stateName()} in the same years, July window and size filter, ${integer(unplaced)} reported fires have no usable county and are excluded from county comparisons. Missing reporting is not corrected by the recorded-zero counts.`);
}
async function renderRecords(){
  const version=++recordVersion;$('download-records').disabled=true;recordRows=[];
  const countyMode=state.geo==='counties',county=countyMode?state.county:'',name=data.meta.counties.find(c=>c[1]===county)?.[2];
  text('record-scope',`${activeScope()} · ${windowLabel()} · ${name||'all counties, including unplaced where eligible'} · ${countyMode&&!state.placed?'reported counties only':'reported and coordinate-placed counties; unplaced retained at state level'}`);
  if(!$('records-details').open)return;
  if(state.state==='ALL'){text('record-table','Choose one state to load its compact record file.');return;}
  text('record-table','Loading records…');
  try{
    if(!recordCache.has(state.state))recordCache.set(state.state,await getJSON(`records/${state.state}.json`));
    if(version!==recordVersion)return;
    const file=recordCache.get(state.state),rows=file.rows.map(row=>Object.fromEntries(file.columns.map((c,i)=>[c,row[i]])));
    const thresholds=[0,.25,1,10];
    recordRows=rows.filter(r=>periods(state.period).includes(+r.date.slice(0,4))&&r.fire_size>=thresholds[state.size]&&(state.window==='all'||r.date.slice(5)>='07-01'&&r.date.slice(5)<='07-07')&&(!county||r.county===county)&&(!countyMode||state.placed||r.fips_source==='reported')).sort((a,b)=>b.fire_size-a.fire_size||a.date.localeCompare(b.date));
    text('record-scope',`${activeScope()} · ${windowLabel()} · ${name||'all counties'} · ${integer(recordRows.length)} matching records. Showing the largest 50; CSV contains all matches.`);
    $('download-records').disabled=recordRows.length===0;
    if(!recordRows.length){text('record-table','No records match this selection.');return;}
    table('record-table',['FOD ID','Fire name','Discovery date','Acres','County','County source','Agency'],recordRows.slice(0,50).map(r=>[String(r.fod_id),r.fire_name+(r.state==='AZ'&&r.date==='2017-04-23'?' · exploding target':''),r.date,number(r.fire_size),r.county_name,r.fips_source,r.agency]));
  }catch(error){if(version!==recordVersion)return;text('record-table',`Records could not load: ${error.message}. Close and reopen this panel to retry.`);}
}
function render(){renderControls();renderTiming();renderGeography();renderDrought();updateURL();}
function saveBlob(blob,name){const a=document.createElement('a'),url=URL.createObjectURL(blob);a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function csvCell(value){let s=String(value??'');if(/^[=+@\-\t\r]/.test(s))s=`'${s}`;return `"${s.replaceAll('"','""')}"`;}
function downloadRecords(){if(!recordRows.length)return;const columns=Object.keys(recordRows[0]),lines=[columns.map(csvCell).join(','),...recordRows.map(r=>columns.map(c=>csvCell(r[c])).join(','))];saveBlob(new Blob(['\uFEFF'+lines.join('\r\n')],{type:'text/csv;charset=utf-8'}),`fireworks-${state.state}-${state.period}-${state.window}.csv`);notify(`${integer(recordRows.length)} records exported with county provenance and agency.`);}
async function exportPNG(id){
  const svg=$(id).querySelector('svg');if(!svg){notify('This selection has no chart to export.');return;}
  const panel=$(id).closest('.panel'),heading=panel.querySelector('h2').textContent,scope=panel.querySelector('.chart-scope').textContent,takeaway=panel.querySelector('.takeaway').textContent;
  const notes=[...panel.querySelectorAll(':scope > .chart-note, :scope > .boundary')].map(n=>n.textContent).join(' ');
  const clone=svg.cloneNode(true),nodes=[svg,...svg.querySelectorAll('*')],copies=[clone,...clone.querySelectorAll('*')];
  nodes.forEach((node,i)=>{const style=getComputedStyle(node);for(const key of ['font-family','font-size','font-weight','fill','stroke','stroke-width','opacity','text-anchor'])copies[i].style.setProperty(key,style.getPropertyValue(key));});
  const vb=svg.viewBox.baseVal;clone.setAttribute('width',vb.width);clone.setAttribute('height',vb.height);clone.setAttribute('xmlns','http://www.w3.org/2000/svg');
  const chartURL=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(clone)],{type:'image/svg+xml;charset=utf-8'}));
  try{
    const image=new Image();image.src=chartURL;await image.decode();
    const canvas=document.createElement('canvas'),width=Math.max(900,vb.width+60),factor=(width-60)/vb.width;
    const ctx=canvas.getContext('2d');
    const wrap=(str,max,font)=>{ctx.font=font;let lines=[],line='';for(const word of str.split(/\s+/)){if(ctx.measureText(line+word).width>max&&line){lines.push(line.trim());line='';}line+=word+' ';}if(line)lines.push(line.trim());return lines;};
    const captions=wrap(`${takeaway} ${notes} Source: FPA-FOD 7th edition; project snapshot through 2024. Reported fires are not a measure of risk.`,width-60,'16px Arial');
    const scopes=wrap(scope,width-60,'16px Arial');
    canvas.width=width*2;canvas.height=(125+scopes.length*22+vb.height*factor+captions.length*23)*2;ctx.scale(2,2);ctx.fillStyle='white';ctx.fillRect(0,0,canvas.width/2,canvas.height/2);
    ctx.fillStyle='#172e38';ctx.font='bold 26px Arial';ctx.fillText(heading,30,42);ctx.font='16px Arial';scopes.forEach((line,i)=>ctx.fillText(line,30,72+i*22));
    const chartY=85+scopes.length*22;ctx.drawImage(image,30,chartY,width-60,vb.height*factor);ctx.font='16px Arial';ctx.fillStyle='#52636a';captions.forEach((line,i)=>ctx.fillText(line,30,chartY+vb.height*factor+30+i*23));
    const blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/png'));if(!blob)throw new Error('PNG generation failed');saveBlob(blob,`fireworks-${id}-${state.state}-${state.period}${id==='drought-chart'?'-'+state.droughtCounty:''}.png`);notify('Chart exported with its filter scope and caveats.');
  }finally{URL.revokeObjectURL(chartURL);}
}
function wire(){
  $('state').addEventListener('change',e=>change({state:e.target.value,county:'',...(e.target.value==='ALL'?{geo:'states',metric:'population'}:{})}));
  $('period').addEventListener('change',e=>change({period:e.target.value}));$('size').addEventListener('change',e=>change({size:+e.target.value}));
  $('include-anomalies').addEventListener('change',e=>change({anomalies:e.target.checked,...(!e.target.checked&&['WV','NY'].includes(state.state)?{state:'SD',county:''}:{})}));
  $('include-placed').addEventListener('change',e=>change({placed:e.target.checked}));$('county').addEventListener('change',e=>change({county:e.target.value}));
  $('drought-county').addEventListener('change',e=>change({droughtCounty:e.target.value}));
  $('geo-window').addEventListener('change',e=>change({window:e.target.value}));$('geo-metric').addEventListener('change',e=>change({metric:e.target.value}));
  document.querySelectorAll('[data-time]').forEach(b=>b.addEventListener('click',()=>change({time:b.dataset.time})));
  document.querySelectorAll('[data-geo]').forEach(b=>b.addEventListener('click',()=>change({geo:b.dataset.geo,metric:b.dataset.geo==='states'?'population':'count',...(b.dataset.geo==='counties'&&state.state==='ALL'?{state:'SD',county:''}:{})})));
  $('reset').addEventListener('click',()=>{state={...defaults};render();notify('Reset to South Dakota, 2021–2024, all sizes.');});
  $('share').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(location.href);notify('Link copied. Filters are saved in the URL.');}catch{notify('Copy the address bar URL; all filters are already saved there.');}});
  $('records-details').addEventListener('toggle',renderRecords);$('download-records').addEventListener('click',downloadRecords);
  document.querySelectorAll('[data-chart]').forEach(b=>b.addEventListener('click',()=>exportPNG(b.dataset.chart).catch(e=>notify(`Export failed: ${e.message}`))));
  window.addEventListener('resize',()=>{clearTimeout(resizeTimer);resizeTimer=setTimeout(()=>{renderHero();render();},160);});
  document.addEventListener('keydown',e=>{if(e.key==='Escape')hideTip();});
  window.addEventListener('scroll',hideTip,{passive:true});
  window.addEventListener('popstate',()=>{state=parseState(location.search,data.meta);render();});
}
async function init(){
  try{data=await loadData();state=parseState(location.search,data.meta);
    $('state').replaceChildren(option('ALL','Study area · 48 states + DC'),...data.meta.states.slice().sort((a,b)=>a.name.localeCompare(b.name)).map(s=>option(s.code,`${s.name}${['WV','NY'].includes(s.code)?' · flagged':''}`)));
    $('period').append(...data.meta.years.map(y=>option(String(y),String(y))));
    renderHero();render();wire();$('filters').disabled=false;$('load-status').hidden=true;document.documentElement.dataset.ready='true';
  }catch(error){$('load-status').className='status error';$('load-status').setAttribute('role','alert');text('load-status',`The dashboard could not load: ${error.message}. Serve the docs folder over HTTP, then refresh. All data files must be deployed with index.html.`);console.error(error);}
}
init();
