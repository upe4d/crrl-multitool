import {$,el} from './model.js?v=29n';

const n=new Intl.NumberFormat('ru-RU',{maximumFractionDigits:2});
const time=new Intl.DateTimeFormat('ru-RU',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'});
const day=new Intl.DateTimeFormat('ru-RU',{day:'numeric',month:'short',timeZone:'UTC'});
const month=new Intl.DateTimeFormat('ru-RU',{month:'short',year:'2-digit',timeZone:'UTC'});

// График всегда относится к исходному периоду. Фильтр и сортировка меняют только таблицу.
export function drawTimeline({tool,items}){
  const host=$('#timeline');
  host.replaceChildren();
  const ranking=tool==='xhistory',monthly=tool==='flightyear',tags=tool==='taghistory';
  if(!ranking&&!monthly&&!tags&&tool!=='flightdays')return;
  const field=ranking?'position':tags?'posts':'price';
  const unit=ranking?'место':tags?'публикаций':items[0]?.currency;
  const series=items.map(row=>{
    const stamp=Date.parse(monthly?row.month+'-01':row.date);
    const date=new Date(stamp);
    const x=monthly?date.getUTCFullYear()*12+date.getUTCMonth():stamp;
    return {stamp,x,v:row[field]};
  }).filter(p=>Number.isFinite(p.stamp)).sort((a,b)=>a.x-b.x);
  const known=series.filter(p=>Number.isFinite(p.v));
  if(series.length<2||!known.length||series[0].x===series.at(-1).x)return;
  const values=known.map(p=>p.v);
  const low=Math.min(...values),high=Math.max(...values);
  const label=p=>(monthly?month:ranking?time:day).format(new Date(p.stamp));
  const top=ranking?1:high+Number(high===low);
  const bottom=ranking?50:Math.max(0,low-Number(high===low));
  const best=tags?high:low;
  const chosen=series.findIndex(p=>p.v===best);
  const human=p=>p.v==null?'Вне топ-50':n.format(p.v)+' '+unit;
  const header=el('div',host,'','row');
  el('strong',header,items[0].text);
  const caption=el('output',header);
  const box=el('div',host,'','trace');
  const scale=el('div',box,'','trace-scale');
  el('small',scale,n.format(top));
  el('small',scale,n.format(bottom));
  const plane=el('div',box,'','trace-plane');
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('viewBox','0 0 1000 100');
  svg.setAttribute('preserveAspectRatio','none');
  svg.setAttribute('aria-hidden','true');
  plane.append(svg);
  let move=true,line='';
  const gap=monthly?1:ranking?95*60*1000:86400000;
  for(const [i,p] of series.entries()){
    p.left=100*(p.x-series[0].x)/(series.at(-1).x-series[0].x);
    if(p.v==null){move=true;continue}
    p.top=100*(top-p.v)/(top-bottom);
    // Не соединяем точки через дни без предложений или через пропуски в истории.
    line+=(move||p.x-series[i-1].x>gap?'M':'L')+(p.left*10)+' '+p.top+' ';
    move=false;
    const point=el('i',plane);
    point.style.left=p.left+'%';point.style.top=p.top+'%';
    point.setAttribute('aria-hidden','true');
  }
  const path=document.createElementNS(svg.namespaceURI,'path');
  path.setAttribute('d',line);
  path.setAttribute('vector-effect','non-scaling-stroke');
  svg.append(path);
  const rule=el('div',plane,'','guide');
  const input=el('input',plane);
  input.type='range';input.min=0;input.max=series.length-1;input.step=1;
  input.setAttribute('aria-label',(ranking?'Позиция в X':tags?'Публикации по дням':'Цена')+'. Перемещение по датам стрелками');
  const focus=index=>{
    const p=series[index];
    const desc=label(p)+' · '+human(p);
    caption.textContent=desc;
    input.value=index;
    input.setAttribute('aria-valuetext',desc);
    rule.style.left=p.left+'%';
  };
  input.oninput=()=>focus(Number(input.value));
  // Реальные временные интервалы бывают неравными. Выбираем ближайшую точку.
  const point=event=>{
    const bounds=plane.getBoundingClientRect();
    const x=(event.clientX-bounds.left)*100/bounds.width;
    const nearest=series.reduce((a,b)=>Math.abs(a.left-x)<=Math.abs(b.left-x)?a:b);
    focus(series.indexOf(nearest));
  };
  input.onpointerdown=e=>{e.preventDefault();input.focus({preventScroll:true});point(e)};
  input.onpointermove=e=>{if(e.pointerType==='mouse'||e.buttons)point(e)};
  focus(chosen);
  const footer=el('div',host,'','trace-dates');
  el('small',footer,label(series[0]));
  el('small',footer,(ranking?'Лучшее место':tags?'Максимум':'Минимум')+' · '+n.format(best)+(ranking||tags?'':' '+unit));
  el('small',footer,label(series.at(-1)));
}
