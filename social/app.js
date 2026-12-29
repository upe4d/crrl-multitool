import {$,el,button,sections,tones,options,normalize,payload,validate,toLines} from './model.js?v=29r';
import {build,preview,lookup,docs,reference} from './requests.js?v=29r';
import {directory} from './directory.js?v=29r';
import {show} from './results.js?v=29s';
import {clearHelp,explain,inputHelp} from './input.js?v=29r';

const form=$('#request'),info=$('#status'),search=$('#find'),choices=$('#matches');
const inputs=['q','option','cursor','country','month','lines','past','term','kind'];
let catalog,tools,tool,section,source,meta,abort,backup;
let lastRetry=null;
const remember=new Map();

function setStatus(message='',fail=false,action=null){
  info.textContent=message;
  info.className=fail?'error':'';
  $('#retry').hidden=!action;
  lastRetry=action;
}
function busy(value){
  $('#submit').disabled=$('#byTopic').disabled=value;
  $('#cancel').hidden=!value;
  $('#history').disabled=value;
  form.setAttribute('aria-busy',String(value));
  for(const id of inputs)$('#'+id).disabled=value||$('#'+id).parentElement.hidden;
  $('#restore').disabled=value;
  $('#captionFile').disabled=value;
}
function stop(){
  abort?.abort();
  abort=null;
  busy(false);
}
function getSection(key,preferred){
  const valid=sections.filter(s=>s.keys.includes(key));
  return valid.find(s=>s.key===preferred)||valid[0];
}
// На телефоне выбранная вкладка остаётся видна даже после сворачивания.
function compactNav(host,limit){
  const entries=[...host.children];
  if(entries.length<=limit+1)return;
  const active=entries.find(x=>x.getAttribute('aria-pressed')==='true');
  const visible=new Set([active,...entries.filter(b=>b!==active).slice(0,limit-1)]);
  const extra=entries.filter(b=>!visible.has(b));
  for(const node of extra)node.classList.add('optional');
  host.classList.remove('unfold');
  const label='Ещё '+extra.length;
  const toggle=button(host,label,()=>{
    const open=host.classList.toggle('unfold');
    toggle.textContent=open?'Свернуть':label;
    toggle.setAttribute('aria-expanded',String(open));
    if(open)extra[0].focus({preventScroll:true});
  });
  toggle.className='expand-list';
  toggle.setAttribute('aria-label',host.id==='sections'?'Другие разделы':host.id==='tools'?'Другие инструменты':'Другие площадки');
  toggle.setAttribute('aria-expanded','false');
}
function nav(){
  const color=tones[source]||section.color;
  $('main').style.setProperty('--tone',color);
  $('#sections').replaceChildren();
  for(const part of sections){
    const btn=button($('#sections'),'',()=>{
      go(remember.get(part.key)||part.keys[0],part.key);
      $('#sections [aria-pressed=true]').focus({preventScroll:true});
    },part===section);
    btn.style.setProperty('--accent',part.color);
    const icon=document.createElementNS('http://www.w3.org/2000/svg','svg');
    icon.setAttribute('viewBox','0 0 24 24');icon.setAttribute('aria-hidden','true');
    const path=document.createElementNS(icon.namespaceURI,'path');path.setAttribute('d',part.icon);
    icon.append(path);btn.append(icon);
    el('span',btn,part.title);
  }
  compactNav($('#sections'),7);
  $('#sources').replaceChildren();
  const platforms=new Set(section.keys.map(k=>tools[k].platform));
  $('#sources').hidden=platforms.size===1;
  for(const label of platforms){
    const btn=button($('#sources'),label,()=>{
      go(section.keys.find(k=>tools[k].platform===label),section.key);
      $('#sources [aria-pressed=true]').focus({preventScroll:true});
    },label===source);
    btn.style.setProperty('--accent',tones[label]||section.color);
  }
  compactNav($('#sources'),5);
  $('#tools').replaceChildren();
  const group=section.keys.filter(k=>tools[k].platform===source);
  if(group.length>1){
    for(const k of group)button($('#tools'),tools[k].title,()=>{
      go(k,section.key);
      $('#tools [aria-pressed=true]').focus({preventScroll:true});
    },k===tool);
  }
  compactNav($('#tools'),3);
  $('#selected').textContent=group.length>1?source:meta.title;
  $('#description').textContent=meta.description;
  $('#reference').hidden=section.key!=='charts';
  if($('#reference').hidden)$('#reference').open=false;
}
function select(key,preferred){
  stop();
  tool=key;meta=tools[tool];source=meta.platform;section=getSection(key,preferred);
  remember.set(section.key,tool);
  document.title=meta.title+' · Соцсети · Мультитул';
  setStatus();
  clearHelp();
  nav();
  const local=tool==='file',post=meta.method==='POST';
  $('#importer').hidden=!local;
  $('#file').value='';
  form.hidden=$('#sample').hidden=local;
  $('.work').classList.toggle('local',local);
  $('#results').hidden=true;
  $('#restore').hidden=true;
  $('#results table').replaceChildren();
  $('#timeline').replaceChildren();
  $('#player').replaceChildren();
  $('#description').hidden=local;
  $('#qWrap').hidden=local||!meta.label||post||Boolean(meta.choices);
  $('#label').textContent=meta.label||'';
  const route=tool.startsWith('flight');
  const q=$('#q');
  q.value='';
  q.type=key==='redditday'?'date':'text';
  q.min=key==='redditday'?'2020-01-01':'';
  q.max=key==='redditday'?new Date(Date.now()-86400000).toISOString().slice(0,10):'';
  q.required=!['xhistory','xrelated','redditday'].includes(key);
  q.maxLength=['xhistory','xrelated'].includes(key)?110:500;
  q.placeholder=local||post?'':key==='tiktok'?'https://www.tiktok.com/'+meta.sample:
    ['xhistory','xrelated'].includes(key)?'Лидер рейтинга':route?meta.sample.slice(0,7):meta.sample;
  $('#monthWrap').hidden=key!=='flightdays';
  $('#month').value='next';
  if(route)$('#label').textContent='Откуда — куда, IATA';
  if(key==='redditday')$('#label').textContent='День в UTC (необязательно)';
  form.classList.toggle('route',route);
  $('#optionWrap').hidden=!meta.choices;
  $('#optionName').textContent=meta.label||'';
  options($('#option'),meta.choices);
  $('#countryWrap').hidden=!meta.country;
  options($('#country'),meta.country);
  $('#countryLabel').textContent=key==='xcompare'?'Второй регион':
    ['xhistory','xrelated'].includes(key)?'Страна или город':'Страна';
  form.classList.toggle('compare',key==='xcompare');
  $('#termWrap').hidden=meta.term===undefined;
  $('#term').required=meta.term!==undefined&&!meta.optionalTerm;
  $('#term').value='';
  const pins=source==='Pinterest';
  $('#byTopic').hidden=!pins;
  $('#termLabel').textContent=pins?(key==='pinboards'?'Слово в названии':'Слово в описании'):'Поиск по тексту';
  $('#term').placeholder=pins?'Необязательно':meta.optionalTerm?'Все публикации':meta.term||'';
  $('#kindWrap').hidden=!meta.kind;
  $('#kindLabel').textContent=meta.kindLabel||'Тип';
  options($('#kind'),meta.kind);
  if(tool==='mitcourses')for(const opt of $('#kind').options)if(opt.value==='all')opt.textContent='Все материалы';
  if(tool==='places'){
    const labels={art:'Галереи',food:'Рестораны'};
    for(const opt of $('#kind').options)if(labels[opt.value])opt.textContent=labels[opt.value];
  }
  $('#cursorWrap').hidden=!['telegram','tgsearch'].includes(tool);
  $('#captionImport').hidden=tool!=='captiontext';
  $('#captionFile').value='';
  $('#privacy').textContent=tool==='captiontext'
    ?'До 5 000 реплик и 512 КиБ на запрос. Текст отправится на сервер только после запуска анализа. Результат не кешируется.'
    :'До 500 строк на выборку. Текст отправится на сервер только после запуска анализа. Результат не кешируется.';
  $('#cursor').value='';
  $('#texts').hidden=$('#privacy').hidden=!post;
  $('#beforeWrap').hidden=tool!=='growth';
  $('#linesLabel').textContent=meta.label||'';
  $('#lines').value=$('#past').value='';
  $('#lines').required=post;
  $('#past').required=tool==='growth';
  $('#lines').placeholder=post?meta.sample.text??toLines(tool,meta.sample.items):'';
  $('#example').hidden=$('#qWrap').hidden&&!post;
  $('#submit').textContent=post?'Анализировать':section.key==='charts'?'Показать':section.key==='ads'?'Найти':'Получить';
  busy(false);
  if(!local)sample(true);
}
function go(key,preferred,fill=false){
  if(tool===key&&section?.key===preferred&&!fill)return;
  history.pushState({section:preferred},'','#'+key);
  backup=null;
  select(key,preferred);
  if(fill)example();
}
function load(){
  const key=location.hash.slice(1);
  if(key==='reference'){
    if(section?.key!=='charts')select('googletrends','charts');
    $('#reference').open=true;
    $('#reference').scrollIntoView();
    return;
  }
  if(key==='directory'){
    if(!tool)select('telegram');
    $('#directory').open=true;
    $('#directory').scrollIntoView();
    return;
  }
  if(key==='api'){
    if(!tool)select('telegram');
    $('#api').open=true;$('#api').scrollIntoView();
    return;
  }
  backup=null;
  select(Object.hasOwn(tools,key)?key:'telegram',history.state?.section);
}
function example(){
  clearHelp();
  setStatus();
  if(meta.method==='POST'){
    $('#lines').value=meta.sample.text??toLines(tool,meta.sample.items);
    $('#past').value=tool==='growth'?toLines(tool,meta.sample.previous):'';
  }else if(meta.choices)$('#option').value=meta.sample;
  else if(tool==='flightdays'){
    $('#q').value=meta.sample.slice(0,7);
    $('#month').value=meta.sample.slice(8);
  }else if(tool==='redditday')$('#q').value=$('#q').max;
  else if(['xhistory','xrelated'].includes(tool))$('#q').value='';
  else if(meta.label)$('#q').value=meta.sample;
  if(meta.country)$('#country').value=meta.country[0];
  if(meta.kind)$('#kind').value=meta.kind[0];
  $('#term').value=meta.term||'';
  $('#cursor').value='';
  sample();
}
function current(){
  if(meta.method==='POST')return {body:payload(tool,$('#lines').value,$('#past').value)};
  const value=meta.choices?$('#option').value:meta.label?normalize(tool,$('#q').value):'all';
  return {q:tool==='flightdays'&&value?value+'-'+$('#month').value:value,
    kind:$('#kind').value,term:$('#term').value.trim(),country:$('#country').value,before:$('#cursor').value};
}
// Переход по подсказке сохраняет введённую фразу. Смену сервиса подтверждает сам посетитель.
function searchWith(key,value,term=''){
  go(key,section?.key);
  clearHelp();
  $('#q').value=value;
  if(term){
    $('#term').value=term;
    $('#cursor').value='';
    sample();
    setStatus('Поисковая фраза сохранена. Укажите канал или вставьте ссылку на него.');
    $('#q').focus();
    return;
  }
  sample();
  form.requestSubmit();
}
function sample(reset=false){
  if(tool==='file')return;
  const fields=current();
  const useExample=fields.body?!fields.body.text&&!fields.body.items?.length&&!fields.body.previous?.length:
    !fields.q||Boolean(meta.term&&!fields.term);
  const wrongKind=Boolean(inputHelp(tool,$('#q').value));
  preview(tool,meta,build(tool,meta,wrongKind||(useExample&&fields.body)?{}:fields),useExample||wrongKind,reset);
}
function display(data,state){
  // При переходе в связанный инструмент сохраняем исходную выдачу вместе с фильтром и сортировкой.
  function jump(key,value,view,region=data.country,preferred=null){
    if(abort)return;
    const origin={tool,section:section.key,data,state:view,
      fields:Object.fromEntries(inputs.map(id=>[id,$('#'+id).value]))};
    go(key,preferred);
    backup=origin;
    $('#restore').hidden=false;
    $('#q').value=String(value);
    if(meta.country?.includes(region))$('#country').value=region;
    sample();
    form.requestSubmit();
    $('.work').scrollIntoView({block:'start'});
  }
  show(data,{convert,jump,history:earlier,
    drill:(title,region,view)=>jump('xhistory',title,view,region,'charts'),
    review:(id,region,view)=>jump(tool==='playsearch'?'playreviews':'applereviews',id,view,region)
  },state);
}
function convert(key,items,data,state,skipped=0){
  const text=toLines(key,items);
  const fields=Object.fromEntries(inputs.map(id=>[id,$('#'+id).value]));
  const origin={tool,section:section.key,data,state,fields};
  go(key);
  backup=origin;
  $('#restore').hidden=false;
  if(key==='growth')$('#past').value=text;
  else $('#lines').value=text;
  sample();
  if(items.length>500)setStatus('В выборке '+items.length+' строк. Для одного запроса оставьте до 500 или вернитесь к фильтру.',true);
  else if(skipped)setStatus('Пропущено строк без полных числовых данных: '+skipped+'.');
  else if(key==='growth')setStatus('Выдача подставлена в предыдущую выборку. Добавьте тексты для сравнения.');
  $('.work').scrollIntoView({block:'start'});
  $('#lines').focus({preventScroll:true});
}
function restore(){
  if(!backup)return;
  const prev=backup;
  go(prev.tool,prev.section);
  for(const id of inputs)$('#'+id).value=prev.fields[id];
  sample();
  display(prev.data,prev.state);
  $('#results').scrollIntoView({block:'start'});
  $('#resultHeading').focus({preventScroll:true});
}
function earlier(data,state){
  if(!data.next_before_id)return;
  request({q:data.q,term:data.term,before:data.next_before_id},data,state);
}
async function request(fields,data=null,state=null){
  if(abort)return;
  clearHelp();
  const issue=inputHelp(tool,$('#q').value);
  if(issue){
    $('#results').hidden=true;
    setStatus();
    explain(tool,issue,searchWith);
    return;
  }
  if(fields.body){
    try{validate(fields.body)}catch(error){setStatus(error.message,true);return}
  }else if(!fields.q){
    setStatus(tool.startsWith('flight')?'Введите два кода IATA, например MOW-LED.':'Проверьте ссылку или идентификатор.',true);return;
  }
  if(tool==='xcompare'&&fields.q===fields.country){
    setStatus('Выберите два разных региона.',true);
    $('#country').focus();
    return;
  }
  const task=new AbortController();
  abort=task;
  const timeout=setTimeout(()=>task.abort(),26000);
  const {url,body}=build(tool,meta,fields);
  busy(true);
  if(!data)$('#results').hidden=true;
  setStatus(body?'Анализируем выборку…':'Получаем данные…');
  const retry=()=>data?earlier(data,state):form.requestSubmit();
  try{
    const response=await fetch(url,{signal:task.signal,
      ...(body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),cache:'no-store'}:{})});
    const result=await response.json();
    if(abort!==task)return;
    if(!response.ok){
      if(!$('#qWrap').hidden&&(result.field==='q'||(response.status===422&&!body))){
        busy(false);
        setStatus();
        explain(tool,result,searchWith);
        return;
      }
      const seconds=response.headers.get('Retry-After');
      const message=response.status===429&&seconds?'Лимит запросов. Повторите через '+seconds+' с.':result.error;
      setStatus(message||'Источник временно недоступен.',true,response.status>=500||response.status===429?retry:null);
      return;
    }
    if(!Array.isArray(result.items))throw Error('response');
    if(data){
      const ids=new Set(data.items.map(r=>r.id));
      result.items=[...data.items,...result.items.filter(r=>!ids.has(r.id))];
      state.limit=Math.max(state.limit,result.items.length);
    }
    info.textContent='';
    display(result,state);
    if(!data&&matchMedia('(max-width: 820px)').matches&&$('#results').getBoundingClientRect().top>innerHeight*.45){
      $('#results').scrollIntoView({block:'start'});
      $('#resultHeading').focus({preventScroll:true});
    }
    setStatus(result.unavailable?.length?'Нет ответа от части источников. Пропущены '+result.unavailable.join(', ')+'.':
      result.items.length?'':'Для этого запроса нет записей.');
  }catch(error){
    if(abort===task)setStatus(task.signal.aborted?'Сервис не ответил за 26 секунд.':'Не удалось получить ответ сервиса.',true,retry);
  }finally{
    clearTimeout(timeout);
    if(abort===task){abort=null;busy(false)}
  }
}

// Поиск находит метод по задаче, площадке, описанию или его короткому имени.
function finder(){
  function draw(){
    choices.replaceChildren();
    choices.hidden=!search.value.trim();
    if(choices.hidden)return;
    const matches=lookup(tools,search.value);
    for(const [key,item] of matches){
      const b=button(choices,'',()=>{
        choices.hidden=true;
        search.value='';
        go(key);
        const focus=$('#qWrap').hidden?(meta.method==='POST'?$('#lines'):tool==='file'?$('#file'):$('#submit')):$('#q');
        focus.focus({preventScroll:true});
      });
      el('strong',b,item.title);
      el('small',b,item.platform+' · '+key);
    }
    if(!matches.length)el('p',choices,'Инструмент не найден. Попробуйте название площадки.');
  }
  search.oninput=search.onfocus=draw;
  $('.finder').onfocusout=e=>{if(!e.currentTarget.contains(e.relatedTarget))choices.hidden=true};
  document.addEventListener('keydown',e=>{
    if(e.key==='/'&&!e.ctrlKey&&!e.altKey&&!e.metaKey&&!e.target.matches('input,textarea,select')){
      e.preventDefault();search.focus();
    }else if(!choices.hidden){
      if(e.key==='Escape'){search.value='';search.focus();choices.hidden=true}
      if(e.key==='Enter'&&e.target===search){e.preventDefault();choices.querySelector('button')?.click()}
      if(e.key==='ArrowDown'||e.key==='ArrowUp'){
        e.preventDefault();
        const all=[search,...choices.querySelectorAll('button')];
        all[(all.indexOf(e.target)+(e.key==='ArrowDown'?1:-1)+all.length)%all.length]?.focus();
      }
    }
  });
}
async function importCaptions(){
  const input=$('#captionFile'),file=input.files[0];
  if(!file)return;
  if(file.size>524288||!/[.](?:vtt|srt)$/i.test(file.name)){setStatus('Выберите SRT или VTT до 512 КиБ.',true);return}
  try{
    const text=new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer());
    if(tool!=='captiontext'||file!==input.files[0]||abort)return;
    validate(payload('captiontext',text));
    $('#lines').value=text;
    $('#results').hidden=true;
    sample();
    setStatus('Текст прочитан. Нажмите «Анализировать», чтобы разобрать реплики.');
  }catch(e){if(tool==='captiontext')setStatus(e instanceof TypeError?'Нужен файл в кодировке UTF-8.':e.message,true)}
}
async function importFile(){
  const file=$('#file').files[0];
  $('#results').hidden=true;
  if(!file||file.size>5242880){setStatus('Выберите CSV до 5 МБ.',true);return}
  try{
    const text=await file.text();
    if(tool!=='file'||file!==$('#file').files[0])return;
    const parsed=Papa.parse(text,{header:true,skipEmptyLines:'greedy',preview:10001});
    if(!parsed.data.length||parsed.data.length>10000||parsed.meta.fields.length>60||
       parsed.errors.some(e=>['FieldMismatch','Quotes'].includes(e.type))){
      setStatus('Проверьте CSV. Максимум 10 000 строк и 60 столбцов с заголовками.',true);
      return;
    }
    setStatus();
    display({tool:'file',fileName:file.name,items:parsed.data});
  }catch{setStatus('Не удалось прочитать CSV. Проверьте кодировку и разделители.',true)}
}

async function start(){
  const response=await fetch('/api/v1/social/catalog.json?v=29r');
  if(!response.ok)throw Error('catalog');
  catalog=await response.json();
  tools={...catalog,file:{platform:'CSV',title:'Импорт CSV',description:''}};
  if(sections.some(part=>part.keys.some(k=>!tools[k])))throw Error('config');
  finder();
  $('#toggleCode').onclick=e=>{
    const expanded=$('#sample').classList.toggle('expanded');
    e.currentTarget.setAttribute('aria-expanded',String(expanded));
    e.currentTarget.textContent=expanded?'Свернуть':'Код API';
  };
  docs(catalog,go);
  reference(catalog,go);
  directory(catalog,go);
  form.addEventListener('input',event=>{
    if(event.target!==form){
      clearHelp();
      if(!abort)setStatus();
    }
    sample();
  });
  $('#byTopic').onclick=()=>{
    setStatus();
    const text=$('#term').value.trim()||$('#q').value.trim();
    const issue=inputHelp(tool,text,true);
    if(issue)explain(tool,issue,searchWith,false);
    if(!text)$('#q').focus();
  };
  // При пустой фразе браузер может остановить отправку до события submit.
  $('#term').addEventListener('invalid',event=>{
    if(tool!=='tgsearch')return;
    const issue=inputHelp(tool,$('#q').value);
    if(!issue?.term)return;
    event.preventDefault();
    explain(tool,issue,searchWith);
  });
  form.onsubmit=e=>{e.preventDefault();request(current())};
  $('#file').onchange=importFile;
  $('#captionFile').onchange=importCaptions;
  $('#q').addEventListener('input',()=>{
    if(tool==='wikiimages'){
      const lang=$('#q').value.trim().match(/^https?:\/\/(ru|en|de|fr|es)\.(?:m\.)?wikipedia\.org\/wiki\//i)?.[1];
      if(lang)$('#kind').value=lang.toLowerCase();
    }
    if(tool!=='companyjobs')return;
    if($('#q').value.includes('jobs.ashbyhq.com/'))$('#kind').value='ashby';
    if($('#q').value.includes('greenhouse.io/'))$('#kind').value='greenhouse';
  });
  $('#example').onclick=example;
  $('#retry').onclick=()=>lastRetry?.();
  $('#cancel').onclick=()=>{stop();setStatus('Запрос отменён.')};
  $('#restore').onclick=restore;
  $('#workspace').hidden=false;
  // Один метод может быть доступен из нескольких задач с одним и тем же хешем.
  window.addEventListener('popstate',e=>{
    if(e.state?.section&&location.hash==='#'+tool&&section?.key!==e.state.section)load();
  });
  window.addEventListener('hashchange',load);
  $('.api-link').onclick=()=>{$('#api').open=true};
  $('.directory-link').onclick=()=>{if(location.hash==='#directory')load()};
  $('.source-link').onclick=()=>{if(location.hash==='#reference')load()};
  load();
}
start().catch(()=>{
  $('#fatal').textContent='Не удалось открыть список инструментов. ';
  button($('#fatal'),'Обновить',()=>location.reload());
});
