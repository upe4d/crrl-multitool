import {$,el,button,link,clipboard,tones} from './model.js?v=29r';

const base=location.origin+'/api/v1/social/';
export function build(tool,meta,fields={}){
  const params=new URLSearchParams({tool});
  if(meta.method==='POST')return {url:base+'?'+params,body:fields.body||meta.sample};
  params.set('q',fields.q||meta.sample);
  if(meta.country)params.set('country',fields.country||meta.country[0]);
  if(meta.kind)params.set('kind',fields.kind||meta.kind[0]);
  if(meta.term!==undefined&&(fields.term||meta.term))params.set('term',fields.term||meta.term);
  if(fields.before)params.set('before_id',fields.before);
  return {url:base+'?'+params};
}
// Экранируем даже вставленные пользователем строки в примерах для терминала и PHP.
const shellQuote=text=>"'"+text.replaceAll("'","'\\''")+"'";
const phpQuote=text=>"'"+text.replace(/['\\]/g,"\\$&")+"'";
export function codeFor(request,language){
  const {url,body}=request;
  if(language==='URL')return url;
  if(language==='JSON')return JSON.stringify(body,null,2);
  if(language==='PHP')return '<?php\n$ch = curl_init('+phpQuote(url)+');\n'+
    'curl_setopt_array($ch, [\n    CURLOPT_RETURNTRANSFER => true,\n    CURLOPT_TIMEOUT => 25,\n'+
    (body?"    CURLOPT_HTTPHEADER => ['Content-Type: application/json'],\n    CURLOPT_POSTFIELDS => "+phpQuote(JSON.stringify(body))+",\n":'')+
    ']);\n$json = curl_exec($ch);\nif ($json === false) throw new RuntimeException(curl_error($ch));\n'+
    '$data = json_decode($json, true, 512, JSON_THROW_ON_ERROR);\nif (isset($data["error"])) throw new RuntimeException($data["error"]);\n$items = $data["items"];';
  return 'curl -sS '+shellQuote(url)+(body?" \\\n  -H 'Content-Type: application/json' \\\n  --data-binary "+shellQuote(JSON.stringify(body)):'');
}

let language='URL', raw='';
export function preview(tool,meta,request,example,reset=false){
  const post=meta.method==='POST';
  const formats=post?['cURL','JSON','PHP']:['URL','cURL','PHP'];
  if(reset||!formats.includes(language))language=formats[0];
  $('#verb').textContent=meta.method;
  $('#sampleName').textContent=tool;
  if(reset||!$('#formats').children.length){
    $('#formats').replaceChildren();
    for(const fmt of formats){
      button($('#formats'),fmt,()=>{language=fmt;$('#request').dispatchEvent(new Event('input'))});
    }
  }
  for(const node of $('#formats').children)node.setAttribute('aria-pressed',String(node.textContent===language));
  raw=codeFor(request,language);
  const clipped=raw.length>1400;
  $('#snippet').textContent=clipped?raw.slice(0,1400)+'…':raw;
  $('#snippetNote').textContent=[example?'Пример запроса':post?'Запрос с вашим текстом':'Текущий запрос',clipped?'копируется целиком':''].filter(Boolean).join(' · ');
  $('#copy').onclick=()=>clipboard($('#copy'),raw);
}
function weight([id,m],q){
  const title=m.title.toLowerCase(),platform=m.platform.toLowerCase();
  if(id===q)return 6;
  if(platform===q||title===q)return 5;
  if(platform.startsWith(q)||title.startsWith(q))return 4;
  if(title.includes(q)||platform.includes(q))return 3;
  return id.includes(q)?2:0;
}
export function lookup(catalog,key){
  const q=key.trim().toLocaleLowerCase('ru').replaceAll('ё','е');
  return Object.entries(catalog).filter(([id,m])=>{
    const tokens=[id,m.title,m.platform,m.aliases,m.description,m.label,m.method].join(' ').toLowerCase().replaceAll('ё','е');
    return q.split(/\s+/).every(word=>tokens.includes(word));
  }).sort((a,b)=>weight(b,q)-weight(a,q));
}
export function docs(catalog,go){
  const api=$('#api');
  const n=Object.keys(catalog).length;
  $('#total').textContent=n+' '+({one:'метод',few:'метода',many:'методов'})[new Intl.PluralRules('ru').select(n)];
  function render(){
    const host=$('#methods');
    host.replaceChildren();
    for(const [key,meta] of lookup(catalog,$('#apiFilter').value)){
      const sample=build(key,meta);
      const group=el('div',host,'','method');
      const info=el('div',group);
      const tag=el('code',info,meta.method,'verb');
      tag.dataset.type=meta.method;
      el('b',info,key);
      el('small',info,meta.platform+' · '+meta.title);
      const controls=el('div',group,'','row');
      const open=button(controls,'Открыть',()=>{
        api.open=false;
        go(key,null,true);
        $('#sections').scrollIntoView({block:'start'});
        $('#submit').focus({preventScroll:true});
      });
      open.setAttribute('aria-label','Открыть '+key+' с примером');
      const cmd=button(controls,meta.method==='GET'?'URL':'cURL',()=>clipboard(cmd,codeFor(sample,meta.method==='GET'?'URL':'cURL')));
      cmd.setAttribute('aria-label','Скопировать запрос '+key);
      if(meta.method==='GET')link(controls,'JSON ↗',sample.url);
    }
    if(!host.children.length)el('p',host,'Такого метода нет. Проверьте название площадки или задачи.');
  }
  $('#apiFilter').oninput=render;
  api.addEventListener('toggle',()=>{if(api.open)render()});
  if(api.open)render();
}

// Каждый внешний сервис относится к одной задаче. Для своих методов используем тот же
// генератор параметров, что в справочнике API. Поиск выполняется локально.
function matches(group,words){
  const tasks=[];
  for(const item of group.tasks){
    const labels=[group.name,item.title,item.scope,...item.examples.flatMap(ex=>[ex.title,ex.tool])];
    const part=labels.join(' ').toLowerCase().replaceAll('ё','е');
    const actors=item.actors.filter(slug=>words.every(w=>part.includes(w)||slug.toLowerCase().includes(w)));
    if(actors.length)tasks.push({...item,actors});
  }
  return {...group,tasks,count:tasks.reduce((n,t)=>n+t.actors.length,0)};
}
export function exampleRow(host,ex,catalog,go,panel='reference'){
  const key=ex.tool, meta=catalog[key], params=new URL(ex.url).searchParams;
  const fields={q:params.get('q'),country:params.get('country')};
  const request=build(key,meta,fields);
  const row=el('div',host,'','task-method');
  const open=button(row,'',()=>{
    $('#'+panel).open=false;
    const group=panel==='reference'?(key==='tagpairs'?'tags':'charts'):null;
    go(key,group,true);
    if(key==='redditday'&&fields.q==='latest')$('#q').value='';
    if(meta.choices&&meta.choices.includes(fields.q))$('#option').value=fields.q;
    if(meta.country&&meta.country.includes(fields.country))$('#country').value=fields.country;
    $('#request').dispatchEvent(new Event('input'));
    $('.work').scrollIntoView({block:'start'});
    $('#submit').focus({preventScroll:true});
  });
  open.className='task-open';
  open.dataset.tool=key;
  open.setAttribute('aria-label','Открыть '+meta.title+' с примером');
  el('span',open,meta.title);
  el('code',open,key);
  const lang=meta.method==='GET'?'URL':'cURL';
  const copy=button(row,lang,()=>clipboard(copy,codeFor(request,lang)));
  copy.className='task-copy';
  copy.title='Скопировать '+lang+' для '+key;
  copy.setAttribute('aria-label',copy.title);
}
function displayTask(host,item,catalog,go){
  const card=el('section',host,'','task-card');
  el('h3',card,item.title);
  el('p',card,item.scope);
  const examples=el('div',card,'','task-examples');
  for(const ex of item.examples)exampleRow(examples,ex,catalog,go);
  const details=el('details',card);
  el('summary',details,'На Apify · '+item.actors.length);
  const list=el('div',details,'','task-originals');
  for(const slug of item.actors){
    const [owner,name]=slug.split('/');
    const a=link(list,'','https://apify.com/'+slug);
    el('b',a,name);
    el('small',a,owner+' ↗');
  }
}

export function reference(catalog,go){
  const fold=$('#reference'),host=$('#localTools'),tabs=$('#breakdown'),search=$('#lookupActor');
  let ready=false,busy=false;
  async function load(){
    if(!fold.open||ready||busy)return;
    busy=true;
    host.textContent='Загружаем справочник…';
    try{
      const data=await fetch('/api/v1/social/alternatives.json?v=29r');
      if(!data.ok)throw Error();
      const {groups}=await data.json();
      let active=groups[0].name,filtered=groups;
      const draw=group=>{
        active=group.name;
        for(const node of tabs.children)node.setAttribute('aria-pressed',String(node.dataset.group===active));
        host.replaceChildren();
        host.style.setProperty('--tone',tones[active]||'#bcef85');
        for(const item of group.tasks)displayTask(host,item,catalog,go);
      };
      const filter=()=>{
        const words=search.value.toLowerCase().replaceAll('ё','е').trim().split(/\s+/).filter(Boolean);
        filtered=words.length?groups.map(g=>matches(g,words)).filter(g=>g.count>0):groups;
        tabs.replaceChildren();
        if(!filtered.length){
          host.textContent='Совпадений нет. Введите название площадки, задачи или метода.';
          return;
        }
        for(const group of filtered){
          const chip=button(tabs,group.name+' · '+group.count,()=>draw(group));
          chip.dataset.group=group.name;
          chip.style.setProperty('--tone',tones[group.name]||'#bcef85');
        }
        draw(filtered.find(g=>g.name===active)||filtered[0]);
      };
      search.oninput=filter;
      filter();
      ready=true;
    }catch{
      host.textContent='Не удалось загрузить список. ';
      button(host,'Повторить',load);
    }finally{busy=false}
  }
  fold.addEventListener('toggle',load);
  if(fold.open)load();
}
