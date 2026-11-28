import {number,integer} from './data.js';
const d3=window.d3;
export const COLORS={ink:'#172e38',orange:'#c45d1a',teal:'#307b79',pale:'#fcdfb9',muted:'#52636a'};
const tooltip=document.querySelector('#tooltip');
export function hideTip(){tooltip.hidden=true;}
function showTip(event,label){
  tooltip.textContent=label;tooltip.hidden=false;
  const box=event.currentTarget.getBoundingClientRect();
  const x=event.clientX||box.x+box.width/2,y=event.clientY||box.y+box.height/2;
  tooltip.style.left=`${Math.max(8,Math.min(x+15,innerWidth-tooltip.offsetWidth-10))}px`;
  tooltip.style.top=`${Math.max(8,Math.min(y+15,innerHeight-tooltip.offsetHeight-10))}px`;
}
function interactive(selection,describe,onClick){
  selection.attr('tabindex',0).attr('data-point','').attr('role',onClick?'button':'img').attr('aria-label',describe)
    .on('pointerenter',function(e,d){showTip(e,describe(d));}).on('pointermove',function(e,d){showTip(e,describe(d));})
    .on('pointerleave',hideTip).on('focus',function(e,d){showTip(e,describe(d));}).on('blur',hideTip)
    .on('click',function(e,d){showTip(e,describe(d));if(onClick)onClick(d);})
    .on('keydown',function(e,d){if(['Enter',' '].includes(e.key)){e.preventDefault();if(onClick)onClick(d);else showTip(e,describe(d));}if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){e.preventDefault();const points=[...this.closest('svg').querySelectorAll('[data-point]')],i=points.indexOf(this);points[(i+(['ArrowRight','ArrowDown'].includes(e.key)?1:points.length-1))%points.length].focus();}if(e.key==='Escape')hideTip();});
  selection.append('title').text(describe);
}
function frame(id,height,title){
  const host=document.getElementById(id);host.replaceChildren();
  const width=Math.max(250,host.getBoundingClientRect().width);
  const svg=d3.select(host).append('svg').attr('viewBox',`0 0 ${width} ${height}`).attr('role','img').attr('aria-label',title);
  svg.append('title').text(title);return {svg,width,height};
}
export function empty(id,title,message,action){
  const node=document.getElementById(id);node.replaceChildren();const box=document.createElement('div');box.className='empty';
  const strong=document.createElement('strong');strong.textContent=title;const p=document.createElement('p');p.textContent=message;box.append(strong,p);
  if(action){const button=document.createElement('button');button.textContent=action.label;button.onclick=action.run;box.append(button);}node.append(box);
}
function grid(svg,y,width,left,right){svg.append('g').attr('class','grid').attr('transform',`translate(${left},0)`).call(d3.axisLeft(y).ticks(4).tickSize(-(width-left-right)).tickFormat('')).selectAll('text').remove();}
export function columns(id,series,{title,unit,label=x=>x.key,describe,highlight=()=>false,shade=()=>false,small=false,yearMarker=false}={}){
  const {svg,width,height}=frame(id,small?200:300,title),mobile=width<500;
  const m={top:small?39:30,right:mobile?12:22,bottom:small?36:42,left:small?43:52};
  const x=d3.scaleBand().domain(series.map(d=>d.key)).range([m.left,width-m.right]).padding(series.length>100?.12:.25);
  const y=d3.scaleLinear().domain([0,d3.max(series,d=>d.value)||1]).nice().range([height-m.bottom,m.top]);
  for(const d of series.filter(shade)){svg.append('rect').attr('x',x(d.key)-x.step()*.13).attr('y',m.top-5).attr('width',x.step()).attr('height',height-m.top-m.bottom+5).attr('fill',COLORS.pale).attr('opacity',.55);}
  grid(svg,y,width,m.left,m.right);
  svg.append('g').attr('class','axis').attr('transform',`translate(${m.left},0)`).call(d3.axisLeft(y).ticks(4).tickSize(0).tickPadding(8));
  const ticks=series.length>100?series.filter(d=>d.key.endsWith('-01')&&(!mobile||[1,3,5,7,9,11].includes(+d.key.slice(0,2)))).map(d=>d.key):series.filter((d,i)=>!mobile||series.length<=4||
    (series.length===16?['06-25','06-29','07-04','07-10'].includes(d.key):i%2===0)).map(d=>d.key);
  svg.append('g').attr('class','axis').attr('transform',`translate(0,${height-m.bottom})`).call(d3.axisBottom(x).tickValues(ticks).tickFormat(k=>label({key:k})).tickSize(0).tickPadding(12));
  const axisUnit=mobile&&unit?.startsWith('Reported fires per calendar day')?'Reported fires / day / year':unit;
  svg.append('text').attr('class','axis-label').attr('x',m.left).attr('y',13).text(axisUnit);
  svg.selectAll('.bar').data(series.filter(d=>d.value!==null)).join('rect').attr('class','bar').attr('x',d=>x(d.key)).attr('y',d=>y(d.value)).attr('width',x.bandwidth()).attr('height',d=>height-m.bottom-y(d.value)).attr('rx',series.length>100?0:2).attr('fill',d=>highlight(d)?COLORS.orange:COLORS.ink);
  const hits=svg.selectAll('.hit').data(series).join('rect').attr('class','hit').attr('x',d=>x(d.key)-x.step()*.1).attr('y',m.top).attr('width',Math.max(1,x.step())).attr('height',height-m.top-m.bottom).attr('fill','transparent');
  interactive(hits,describe||((d)=>`${d.key}: ${number(d.value)}`));
  if(small){svg.selectAll('.value-label').data(series).join('text').attr('x',d=>x(d.key)+x.bandwidth()/2).attr('y',d=>y(d.value)-6).attr('text-anchor','middle').attr('font-size',12).attr('font-weight',700).attr('fill',COLORS.ink).text(d=>number(d.value));}
  if(yearMarker&&series.some(d=>d.key==='2021')&&series.some(d=>d.key==='2020')){
    const xx=(x('2020')+x('2021')+x.bandwidth())/2;
    svg.append('line').attr('x1',xx).attr('x2',xx).attr('y1',m.top).attr('y2',height-m.bottom).attr('stroke',COLORS.orange).attr('stroke-dasharray','4 3');
    svg.append('text').attr('x',xx+5).attr('y',m.top+12).attr('font-size',10).attr('fill',COLORS.orange).text('InFORM →');
  }
}
export function horizontal(id,series,{title,unit,selected,onClick,describe,county=false}={}){
  const small=document.getElementById(id).getBoundingClientRect().width<550,row=small?57:48;
  const {svg,width,height}=frame(id,series.length*row+70,title),m={left:small?8:county?215:155,right:small?55:90,top:28,bottom:40};
  const x=d3.scaleLinear().domain([0,d3.max(series,d=>d.value)||1]).nice().range([m.left,width-m.right]);
  const baseline=m.top+series.length*row;
  svg.append('g').attr('class','grid').attr('transform',`translate(0,${baseline})`).call(d3.axisBottom(x).ticks(small?3:5).tickSize(-series.length*row).tickFormat('')).selectAll('text').remove();
  svg.append('g').attr('class','axis').attr('transform',`translate(0,${baseline})`).call(d3.axisBottom(x).ticks(small?3:5).tickSize(0).tickPadding(9));
  svg.append('text').attr('class','axis-label').attr('x',m.left).attr('y',height-2).text(unit);
  const groups=svg.selectAll('.bar-click').data(series).join('g').attr('class','bar-click').attr('transform',(d,i)=>`translate(0,${m.top+i*row})`);
  groups.append('rect').attr('x',0).attr('y',-3).attr('width',width).attr('height',row-2).attr('rx',4).attr('fill',d=>d.key===selected?'#edf3ee':'transparent');
  groups.append('rect').attr('x',m.left).attr('y',small?25:5).attr('height',small?15:23).attr('width',d=>Math.max(d.value?1:0,x(d.value)-m.left)).attr('rx',2).attr('fill',d=>d.key===selected?COLORS.orange:COLORS.ink);
  if(county){groups.filter(d=>d.placed>0&&d.n>0).append('rect').attr('x',d=>m.left+(x(d.value)-m.left)*(1-d.placed/d.n)).attr('y',small?25:5).attr('height',small?15:23).attr('width',d=>(x(d.value)-m.left)*d.placed/d.n).attr('fill',COLORS.teal).attr('opacity',.9);}
  groups.append('text').attr('x',small?m.left:m.left-12).attr('y',small?15:16).attr('text-anchor',small?'start':'end').attr('fill',COLORS.ink).attr('font-size',small?11:12).attr('font-weight',d=>d.key===selected?700:500).text(d=>d.label.replace(/ County| Parish| Borough| \(historic\)/g,''));
  if(county){groups.append('text').attr('x',small?width-m.right:m.left-12).attr('y',small?15:32).attr('text-anchor','end').attr('fill',COLORS.muted).attr('font-size',10).text(d=>d.agency?`${d.agency[0]} ${Math.round(d.agency[1]/d.n*100)}%${d.n<10?' · n<10':''}`:'No records');}
  groups.append('text').attr('x',d=>x(d.value)+8).attr('y',small?37:21).attr('fill',COLORS.ink).attr('font-size',12).attr('font-weight',600).text(d=>number(d.value));
  interactive(groups,describe,onClick);
}
export function droughtBars(id,groups,title){
  const {svg,width,height}=frame(id,355,title),compact=width<550;
  const m={left:48,right:18,top:64,bottom:86},bottom=height-m.bottom;
  const x=d3.scaleBand().domain(groups.map(g=>g.key)).range([m.left,width-m.right]).padding(.45);
  const maximum=d3.max(groups,g=>g.value)??0;
  const y=d3.scaleLinear().domain([0,maximum||1]).nice().range([bottom,m.top]);
  grid(svg,y,width,m.left,m.right);
  svg.append('g').attr('class','axis').attr('transform',`translate(${m.left},0)`).call(d3.axisLeft(y).ticks(4).tickSize(0).tickPadding(8));
  const unit=svg.append('text').attr('class','axis-label').attr('x',m.left).attr('y',16);
  if(compact){unit.append('tspan').text('Average reported fires');unit.append('tspan').attr('x',m.left).attr('dy',16).text('per July 1–7 week');}
  else unit.text('Average reported fires per July 1–7 week');
  svg.append('g').attr('class','axis').attr('transform',`translate(0,${bottom})`).call(d3.axisBottom(x).tickFormat(k=>`${k} years`).tickSize(0).tickPadding(16));
  const valid=groups.filter(g=>g.value!==null),missing=groups.filter(g=>g.value===null);
  svg.selectAll('.drought-bar').data(valid).join('rect').attr('class','drought-bar').attr('data-group',g=>g.key).attr('data-value',g=>g.value)
    .attr('x',g=>x(g.key)).attr('y',g=>y(g.value)).attr('width',x.bandwidth()).attr('height',g=>bottom-y(g.value)).attr('rx',3).attr('fill',g=>g.key==='Dry'?COLORS.orange:COLORS.ink);
  svg.selectAll('.drought-value').data(valid).join('text').attr('class','drought-value').attr('x',g=>x(g.key)+x.bandwidth()/2).attr('y',g=>y(g.value)-12).attr('text-anchor','middle').attr('font-size',23).attr('font-weight',750).attr('fill',COLORS.ink).text(g=>number(g.value));
  // An observed zero has a labelled baseline marker; an absent group has neither.
  svg.selectAll('.drought-zero').data(valid.filter(g=>g.value===0)).join('line').attr('class','drought-zero').attr('x1',g=>x(g.key)).attr('x2',g=>x(g.key)+x.bandwidth()).attr('y1',bottom).attr('y2',bottom).attr('stroke',g=>g.key==='Dry'?COLORS.orange:COLORS.ink).attr('stroke-width',3);
  const unavailable=svg.selectAll('.drought-missing').data(missing).join('text').attr('class','drought-missing').attr('x',g=>x(g.key)+x.bandwidth()/2).attr('y',bottom-65).attr('text-anchor','middle').attr('font-size',compact?11:14).attr('fill',COLORS.muted);
  unavailable.append('tspan').text('No comparison');unavailable.append('tspan').attr('x',g=>x(g.key)+x.bandwidth()/2).attr('dy',18).text('years');
  for(const g of groups){
    const center=x(g.key)+x.bandwidth()/2;
    svg.append('text').attr('x',center).attr('y',bottom+46).attr('text-anchor','middle').attr('font-size',12).attr('fill',COLORS.muted).text(`${g.years.length} year${g.years.length===1?'':'s'}`);
    svg.append('text').attr('x',center).attr('y',bottom+65).attr('text-anchor','middle').attr('font-size',compact?10:12).attr('fill',COLORS.muted).text(g.value===null?'Average unavailable':`${integer(g.n)} reported fires`);
  }
  const hits=svg.selectAll('.drought-hit').data(groups).join('rect').attr('class','drought-hit').attr('x',g=>x(g.key)-8).attr('y',m.top-15).attr('width',x.bandwidth()+16).attr('height',bottom-m.top+28).attr('fill','transparent');
  interactive(hits,g=>`${g.label}: ${g.value===null?'No comparison years':`${number(g.value)} average reported fires per July 1–7 week\n${g.years.length} years · ${integer(g.n)} reported fires\nYears: ${g.years.join(', ')}`}`);
}
