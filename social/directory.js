// Загружаем сверку только при открытии карты. Фильтры и переходы по списку работают локально.
import {$,el,button,link,tones} from './model.js?v=29r';
import {exampleRow,build} from './requests.js?v=29r';
import {downloadText} from './next.js?v=29r';

const lower=s=>s.toLocaleLowerCase('ru').replaceAll('ё','е');
const count=n=>n.toLocaleString('ru');
const pageSize=9;
const modes=[['all','Все темы'],['added','Новые методы'],['gap','Чего пока нет'],['services','Сервисы из каталога'],['unlinked','Без привязки к API']];

// Список исходных сервисов и набор методов по теме связаны через индексы, без копий кода адаптеров.
const sectionNames=['Соцсети','Поездки','Видео'];
function saveIndex(data,indices,byActor){
  const rows=indices.map(i=>{
    const [slug,section,n]=data.actors[i],topics=byActor[i];
    const methods=[...new Set(topics.flatMap(g=>g.ids))];
    return [slug,sectionNames[section],topics.map(g=>g.name).join(' · ')||'Без темы',methods.join(', '),
      topics.map(g=>g.gap).join(' ')||'Запись пока не сопоставлена с темой.',
      [...new Set([...methods.map(k=>'https://tools.crrl.ru/social/#'+k),...topics.map(g=>g.siteTool?.url).filter(Boolean)])].join(' '),
      data.source+'?plain=1#L'+n];
  });
  const fields=['Сервис','Раздел','Темы','Связанные методы по теме','Ограничения','Примеры в Мультитуле','Строка на GitHub'];
  const body=Papa.unparse({fields,data:rows},{delimiter:';',escapeFormulae:/^[\s]*[=+\-@\t\r]/});
  downloadText('multitool-social-'+rows.length+'.csv','\ufeff'+body,'text/csv');
}

function originals(host,data,indices,initial=12){
  let limit=0;
  const list=el('div',host,'','task-originals');
  const more=button(host,'Ещё сервисы',next);
  function next(){
    const part=indices.slice(limit,limit+initial);
    for(const i of part){
      const [name,section,line]=data.actors[i];
      const a=link(list,'',data.source+'?plain=1#L'+line);
      if(!a)continue;
      el('b',a,name+' ↗');
      el('small',a,sectionNames[section]+' · строка '+line);
    }
    limit+=part.length;
    more.hidden=limit===indices.length;
    if(limit>initial)list.children[limit-part.length]?.focus();
  }
  next();
}

function mount(data,catalog,go){
  const grid=$('#taskGrid'),input=$('#taskFilter'),stats=$('#directoryCount'),modesBar=$('#directoryModes');
  let mode='all',limit=pageSize;
  const index=data.actors.map(([slug])=>lower(slug));
  const groups=data.groups.map((g,i)=>{
    const ids=g.tools.concat(g.existing);
    const keywords=ids.map(k=>[k,catalog[k].platform,catalog[k].title,catalog[k].aliases].join(' '));
    const content=lower([g.name,g.scope,g.gap,...keywords].join(' '));
    const accent=tones[g.name]||tones[catalog[ids[0]]?.platform]||['#f5ba88','#9dc6ff','#c6abff','#90e0bf'][i%4];
    return {...g,content,ids,accent};
  });
  const source=$('#directorySection'),csv=$('#directoryCsv'),byActor=index.map(()=>[]);
  for(const g of groups)for(const id of g.matches)byActor[id].push(g);
  const other=new Set(data.other);
  const unlinked=new Set(data.withoutApi||byActor.flatMap((groups,i)=>groups.some(g=>g.ids.length)?[]:[i]));
  function sections(){
   source.replaceChildren();
   el('option',source,'Все разделы').value='';
   for(const [key,name] of [...sectionNames.entries(),['other','Без темы']]){
    const size=key==='other'?other.size:data.actors.filter((a,i)=>a[1]===key&&(mode!=='unlinked'||unlinked.has(i))).length;
    el('option',source,name+' · '+count(size)).value=String(key);
   }
  }
  let exportIds=[];
  csv.onclick=()=>saveIndex(data,exportIds,byActor);
  source.onchange=draw;
  $('#snapshot').href=data.source;
  $('#directoryNote').textContent='В каталоге '+count(data.rows)+' строки. Убрали повторы ('+count(data.duplicates)+') и сервисы из подборки трендов ('+data.trends+'). '+
    'Осталось '+count(data.remaining)+' записи. Новых методов API — '+count(data.added)+'.';
  function card(g,words){
    const box=el('article',grid,'','task-card directory-card');
    box.style.setProperty('--tone',g.accent);
    const head=el('div',box,'','row');
    el('h3',head,g.name);
    el('span',head,count(g.count));
    if(g.scope&&mode!=='gap')el('p',box,g.scope);
    if(mode!=='added')el('p',box,g.gap,'gap');
    if(g.siteTool&&mode!=='added'){
      const site=link(box,g.siteTool.title+' ↗',g.siteTool.url);
      if(site)site.className='directory-tool';
    }
    const ids=mode==='added'?g.tools:g.ids;
    if(ids.length){
      const tools=el('details',box);
      const heading=el('summary',tools);
      heading.textContent='Открыть инструменты · '+ids.length;
      const examples=el('div',tools,'','task-examples');
      for(const tool of ids){
        exampleRow(examples,{tool,url:build(tool,catalog[tool]).url},catalog,go,'directory');
      }
      tools.open=words.length>0&&mode!=='gap';
    }
    const ext=el('details',box);
    el('summary',ext,'Исходные сервисы · '+g.matches.length);
    ext.ontoggle=()=>{
      if(ext.open&&ext.children.length===1)originals(ext,data,g.matches);
    };
  }
  function draw(){
    const words=lower(input.value.trim()).split(/\s+/).filter(Boolean);
    grid.replaceChildren();
    for(const b of modesBar.children)b.setAttribute('aria-pressed',String(b.dataset.mode===mode));
    const list=mode==='services'||mode==='unlinked';
    grid.classList.toggle('actors',list);
    input.placeholder=list?'Идентификатор или автор':'Например, Telegram или отзывы';
    source.hidden=!list;
    if(list){
      const matches=index.flatMap((slug,i)=>{
        if(mode==='unlinked'&&!unlinked.has(i))return [];
        const right=source.value===''||(source.value==='other'?other.has(i):String(data.actors[i][1])===source.value);
        return right&&words.every(w=>slug.includes(w))?[i]:[];
      });
      exportIds=matches;
      csv.disabled=!matches.length;
      csv.textContent='CSV · '+count(matches.length);
      stats.textContent=mode==='unlinked'?'Без метода по теме · '+count(matches.length)+' из '+count(unlinked.size)+'. Часть записей ещё не разобрана.':
        'Сервисов по идентификатору · '+count(matches.length)+' из '+count(data.remaining);
      if(matches.length)originals(grid,data,matches,36);
      else el('p',grid,'Совпадений нет. Попробуйте часть названия на английском.');
      return;
    }
    const selected=groups.filter(g=>mode!=='added'||g.tools.length)
      .filter(g=>words.every(w=>g.content.includes(w)||g.matches.some(i=>index[i].includes(w))));
    if(words.length){
      const weight=g=>words.every(w=>lower(g.name).includes(w))?2:words.every(w=>g.content.includes(w))?1:0;
      selected.sort((a,b)=>weight(b)-weight(a));
    }
    if(mode==='gap'&&!words.length)selected.sort((a,b)=>Number(Boolean(a.ids.length))-Number(Boolean(b.ids.length)));
    exportIds=mode==='all'&&!words.length?index.map((_,i)=>i):[...new Set(selected.flatMap(g=>g.matches))].sort((a,b)=>a-b);
    csv.disabled=!exportIds.length;
    csv.textContent='CSV · '+count(exportIds.length);
    stats.textContent='Темы · '+Math.min(limit,selected.length)+' из '+selected.length;
    if(!selected.length)el('p',grid,'Нет подходящих тем. Попробуйте поиск по идентификатору во вкладке «Сервисы из каталога».');
    for(const g of selected.slice(0,limit))card(g,words);
    if(limit<selected.length){
      const more=button(grid,'Показать ещё '+Math.min(pageSize,selected.length-limit),()=>{
        const first=limit;
        limit+=pageSize;
        draw();
        const head=grid.children[first]?.querySelector('h3');
        if(head){head.tabIndex=-1;head.focus()}
      });
      more.className='directory-more';
    }
  }
  for(const [key,label] of modes){
    const b=button(modesBar,key==='unlinked'?label+' · '+count(unlinked.size):label,()=>{
      if(mode!==key){
        const lists=['services','unlinked'];
        if(lists.includes(mode)!==lists.includes(key))input.value='';
        mode=key;
        sections();
        limit=pageSize;
        draw();
      }
    });
    b.dataset.mode=key;
  }
  sections();
  input.oninput=()=>{limit=pageSize;draw()};
  draw();
}

export function directory(catalog,go){
  const panel=$('#directory');
  let loading=false,ready=false;
  async function load(){
    if(!panel.open||loading||ready)return;
    const state=$('#directoryCount');
    loading=true;
    state.textContent='Загружаем карту задач…';
    try{
      const response=await fetch('/api/v1/social/directory.json?v=29r');
      if(!response.ok)throw Error('directory');
      const data=await response.json();
      $('#directoryModes').replaceChildren();
      mount(data,catalog,go);
      ready=true;
    }catch{
      state.textContent='Не удалось загрузить карту задач. ';
      button(state,'Повторить',load);
    }finally{loading=false}
  }
  panel.addEventListener('toggle',load);
  load();
}
