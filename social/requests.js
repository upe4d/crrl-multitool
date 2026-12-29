import {$,el,button,link,clipboard,tones} from './model.js?v=29g';

const base=location.origin+'/api/v1/social/';
export function build(tool,meta,fields={}){
  const params=new URLSearchParams({tool});
  if(meta.method==='POST')return {url:base+'?'+params,body:fields.body||meta.sample};
  params.set('q',fields.q||meta.sample);
  if(meta.country)params.set('country',fields.country||meta.country[0]);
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
    const tokens=[id,m.title,m.platform,m.description,m.label,m.method].join(' ').toLowerCase().replaceAll('ё','е');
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

// В каталоге множество однотипных предложений. Показываем доступные задачи по каждой группе.
const equivalents={
  'TikTok':'ttvideos tttagrank tttags ttengagement ttcreators ttsongs ttsounds',
  'X / Twitter':'xtrends xday xhistory xtags',
  'YouTube':'ytshorts ytshorttags ytrising ytvideos yttrailers ytdaily ytregional ytchart ytcountries',
  'Google':'googletrends googlestories googlehistory googlenews',
  'Reddit':'redditday redditsearch redditsubs reddittop',
  'Несколько площадок':'crosscharts videomix topicmatch poststats growth tagpairs',
  'Авиабилеты':'flightyear flightoffers flightdays'
};
function alternatives(group,catalog,go){
  const host=$('#localTools');
  host.replaceChildren();
  const keys=equivalents[group]?.split(' ')||[];
  if(!keys.length){
    el('p',host,'Общий рейтинг Truth Social с нашего сервера недоступен. Ссылки ниже ведут на внешние сервисы.');
    return;
  }
  el('h3',host,'В Мультитуле');
  const board=el('div',host,'','equivalents');
  for(const key of keys){
    const meta=catalog[key];
    const action=button(board,'',()=>{
      $('#reference').open=false;
      go(key,key==='tagpairs'?'tags':'charts',true);
      $('.work').scrollIntoView({block:'start'});
      $('#submit').focus({preventScroll:true});
    });
    action.style.setProperty('--tone',tones[meta.platform]||'#bcef85');
    el('b',action,meta.title);
    el('small',action,key);
  }
}

export function reference(catalog,go){
  const fold=$('#reference');
  let ready=false;
  fold.addEventListener('toggle',async()=>{
    if(!fold.open||ready)return;
    const host=$('#actors');
    try{
      const data=await fetch('./references.json?v=29g');
      if(!data.ok)throw Error();
      const names=await data.json();
      ready=true;
      const draw=group=>{
        for(const node of $('#breakdown').children)node.setAttribute('aria-pressed',String(node.dataset.group===group));
        host.replaceChildren();
        alternatives(group,catalog,go);
        $('#outside').textContent='На Apify · '+group+' ('+names[group].length+')';
        for(const slug of names[group]){
          const [owner,app]=slug.split('/');
          const a=link(host,'','https://apify.com/'+slug);
          el('b',a,app);
          el('small',a,owner+' ↗');
        }
        host.scrollTop=0;
      };
      for(const [group,slugs] of Object.entries(names)){
        const chip=button($('#breakdown'),group+' · '+slugs.length,()=>draw(group));
        chip.dataset.group=group;
        chip.style.setProperty('--tone',tones[group]||'#bcef85');
      }
      draw(Object.keys(names)[0]);
    }catch{host.textContent='Не удалось получить список. Откройте каталог на GitHub.'}
  });
}
