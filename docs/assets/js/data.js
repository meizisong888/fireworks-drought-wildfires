export const defaults = {state:'SD', period:'recent', size:0, anomalies:false, time:'july', geo:'counties', window:'july', metric:'count', placed:true, county:''};
export const periods = value => value === 'full' ? Array.from({length:10},(_,i)=>2015+i) : value === 'recent' ? [2021,2022,2023,2024] : [+value];
export const periodLabel = value => value === 'full' ? '2015–2024' : value === 'recent' ? '2021–2024' : value;
export const sizeLabels = ['All reported sizes','≥0.25 acre','≥1 acre','≥10 acres'];
export const number = new Intl.NumberFormat('en-US',{maximumFractionDigits:2}).format;
export const integer = new Intl.NumberFormat('en-US',{maximumFractionDigits:0}).format;
export const pct = (n,d) => d ? `${(n/d*100).toFixed(1)}%` : '—';
export const signed = n => `${n>0?'+':''}${number(n)}`;
export const sum = (items,key) => items.reduce((n,r)=>n+(key?r[key]:r),0);
export function parseState(search, meta){
  const p=new URLSearchParams(search), s={...defaults};
  if(p.has('state') && (p.get('state')==='ALL'||meta.states.some(x=>x.code===p.get('state')))) s.state=p.get('state');
  if(['full','recent',...meta.years.map(String)].includes(p.get('period'))) s.period=p.get('period');
  if(['0','1','2','3'].includes(p.get('size'))) s.size=+p.get('size');
  for(const k of ['anomalies','placed']) if(p.has(k)) s[k]=p.get(k)==='1';
  for(const [k,allowed] of Object.entries({time:['july','year','newyear'],geo:['counties','states'],window:['july','all'],metric:['count','acres','population','area']})) if(allowed.includes(p.get(k))) s[k]=p.get(k);
  if(/^\d{5}$/.test(p.get('county')||'')) s.county=p.get('county');
  if(['WV','NY'].includes(s.state)) s.anomalies=true;
  if(s.state==='ALL') s.geo='states';
  if(s.geo==='counties' && !['count','acres'].includes(s.metric)) s.metric='count';
  return s;
}
export function stateSearch(s){return new URLSearchParams(Object.entries(s).map(([k,v])=>[k,typeof v==='boolean'?(v?'1':'0'):v])).toString();}
export async function getJSON(path){
  const response=await fetch(new URL(`../data/${path}`,import.meta.url));
  if(!response.ok) throw new Error(`Could not load ${path} (HTTP ${response.status})`);
  return response.json();
}
export async function loadData(){
  const [meta,dailyRows,geoRows,allRows,drought]=await Promise.all(['metadata.json','daily.json','geography.json','all-cause.json','drought.json'].map(getJSON));
  const daily=dailyRows.map(([state,year,md,bin,n,acres])=>({state,year,md,bin,n,acres}));
  const geo=geoRows.map(([state,year,county,bin,july,place,agency,n,acres])=>({state,year,county,bin,july,place,agency,n,acres}));
  const all=allRows.map(([state,year,n,july,before,after])=>({state,year,n,july,before,after}));
  return {meta,daily,geo,all,drought};
}
export function accepts(row,s,ignoreState=false){return periods(s.period).includes(row.year) && row.bin>=s.size && (ignoreState||s.state==='ALL'||row.state===s.state) && (s.anomalies||!['WV','NY'].includes(row.state));}
export function dailySelection(data,s){return data.daily.filter(r=>accepts(r,s));}
export function timeSummary(items){
  const between=(lo,hi)=>sum(items.filter(r=>r.md>=lo&&r.md<=hi),'n');
  return {n:sum(items,'n'),acres:sum(items,'acres'),july:between('07-01','07-07'),july4:between('07-04','07-04'),before:between('06-24','06-30'),after:between('07-08','07-14')};
}
export function calendarSeries(items,s){
  let days=Array.from({length:366},(_,i)=>new Date(Date.UTC(2000,0,i+1)).toISOString().slice(5,10));
  if(s.time==='july') days=days.filter(d=>d>='06-25'&&d<='07-10');
  if(s.time==='newyear') days=[...days.filter(d=>d>='12-28'),...days.filter(d=>d<='01-03')];
  const years=periods(s.period), groups=new Map();
  for(const r of items) groups.set(r.md,(groups.get(r.md)||0)+r.n);
  return days.map(md=>{const yearsObserved=md==='02-29'?years.filter(y=>y%4===0).length:years.length;
    return {key:md,n:groups.get(md)||0,years:yearsObserved,value:yearsObserved?(groups.get(md)||0)/yearsObserved:null};});
}
export function geoSelection(data,s,ignoreState=false){return data.geo.filter(r=>accepts(r,s,ignoreState) && (s.window==='all'||r.july));}
export function countySummary(data,s){
  const input=geoSelection(data,s), available=input.filter(r=>r.county&&(s.placed||r.place==='R'));
  const counties=data.meta.counties.filter(c=>c[0]===s.state).map(([state,key,label])=>({key,label,n:0,acres:0,placed:0,agencies:{},year:{}}));
  const lookup=new Map(counties.map(c=>[c.key,c]));
  for(const r of available){const c=lookup.get(r.county);if(!c)continue;c.n+=r.n;c.acres+=r.acres;c.placed+=r.place==='P'?r.n:0;c.agencies[r.agency]=(c.agencies[r.agency]||0)+r.n;const yr=c.year[r.year]||(c.year[r.year]={n:0,acres:0});yr.n+=r.n;yr.acres+=r.acres;}
  for(const c of counties){c.value=s.metric==='acres'?c.acres:c.n;c.agency=Object.entries(c.agencies).sort((a,b)=>b[1]-a[1])[0];}
  counties.sort((a,b)=>b.value-a.value||a.label.localeCompare(b.label));
  return {counties,input,available,missing:sum(input.filter(r=>r.place!=='R'),'n'),unplaced:sum(input.filter(r=>!r.county),'n'),excluded:sum(input,'n')-sum(available,'n')};
}
export function stateSummary(data,s){
  const rows=geoSelection(data,s,true), years=periods(s.period).length;
  const states=data.meta.states.filter(x=>s.anomalies||!['WV','NY'].includes(x.code)).map(x=>({...x,key:x.code,label:x.name,n:0,acres:0}));
  const lookup=new Map(states.map(x=>[x.code,x]));
  for(const r of rows){const x=lookup.get(r.state);x.n+=r.n;x.acres+=r.acres;}
  for(const x of states){x.value=s.metric==='acres'?x.acres:s.metric==='population'?x.n/years/x.population*1e5:s.metric==='area'?x.n/years/x.area*1000:x.n;}
  return states.sort((a,b)=>b.value-a.value||a.label.localeCompare(b.label));
}
