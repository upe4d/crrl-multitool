'use strict';
const $=q=>document.querySelector(q);
const tabs=[
 ['Telegram','#82cfff','telegram'],['YouTube','#ff908a','channel','comments','subtitles'],
 ['TikTok','#6de9df','tiktok','ttprofile','ttfeed'],['Bluesky','#9caeff','bluesky'],['Mastodon','#c9a4ff','trends'],['Instagram','#ffafd3','instagram'],['Reddit','#ffac8c','reddit','redditlinks'],
 ['Pinterest','#ff8aa0','pinterest'],['Vimeo','#83dda4','vimeo'],['Dailymotion','#ffda7c','dailymotion'],['Hacker News','#fcb68a','hn'],['Импорт CSV','#c1ccba','file']
];
const methods={
 "instagram":["Публикация и Reels","Подпись и видимые реакции открытой публикации","Ссылка Instagram или код поста","CUbHfhpswxt"],"reddit":["Карточка поста","Заголовок и автор по ссылке Reddit","Ссылка на публикацию","Python/comments/62q2sm"],"redditlinks":["Обсуждения","Ссылки на посты из архива Hacker News по дате размещения на HN","Название сообщества","programming"],"ttprofile":["Профиль","Подписчики, видео и лайки","Имя или ссылка на профиль","tiktok"],"ttfeed":["Рекомендации","Видео из открытой ленты с датой публикации. Возможны старые записи.","","all"],"pinterest":["Пины","Последние пины публичного профиля из RSS","Имя или ссылка на профиль","pinterest"],"vimeo":["Карточка видео","Автор, название и длительность","Ссылка или ID видео","76979871"],"dailymotion":["Карточка видео","Название и автор ролика","Ссылка или ID видео","x84sh87"],"hn":["Популярное","Заголовки, оценки и число комментариев","","all"],

 telegram:['Лента канала','Последние открытые посты, даты и просмотры','Имя канала или ссылка','telegram'],
 channel:['Видео канала','Свежие ролики и просмотры','ID канала YouTube или ссылка /channel/','UC_x5XG1OV2P6uZZ5FSM9Ttw'],
 comments:['Комментарии','До 50 комментариев с оценками и ответами','Ссылка или ID видео','jNQXAC9IVRw'],
 subtitles:['Субтитры','До 5 000 фрагментов с таймкодами. Приоритет у русского языка','Ссылка или ID видео','M7lc1UVf-VE'],
 tiktok:['Плеер для сайта','Предпросмотр и код вставки по ссылке на ролик','Полная ссылка TikTok с /video/','@scout2015/video/6718335390845095173'],
 bluesky:['Публикации','Посты автора, лайки, ответы и репосты','Имя профиля или ссылка','bsky.app'],
 trends:['Популярные теги','Количество публикаций за 7 дней на mastodon.social','','all'],
 file:['Анализ выгрузки','Поиск упоминаний и частые хештеги в ваших CSV']
};
const labels={id:'ID',images:'Изображения',views_count:'Просмотры',activity:'Реакции',comments:'Комментарии',followers:'Подписчики',videos:'Видео',text:'Текст',author:'Автор',views:'Просмотры',date:'Дата',url:'Источник',likes:'Лайки',replies:'Ответы',reposts:'Репосты',votes:'Оценки',seconds:'Секунды',language:'Язык',posts:'Посты'};
const el=(tag,parent,text='')=>{const n=document.createElement(tag);n.textContent=text;parent.append(n);return n};
let tool,rows=[],filtered=[],controller,revision=0;
const endpoint=(t,q)=>location.origin+'/api/v1/social/?'+new URLSearchParams({tool:t,q});
const statusBox=$('#status'),input=$('#q'),search=$('[type=search]');
function select(t){
 revision++;controller?.abort();$('#submit').disabled=false;
 tool=t;const tab=tabs.find(x=>x.includes(t));
 $('main').style.setProperty('--tone',tab[1]);
 $('nav').replaceChildren();$('#tools').replaceChildren();
 for(const x of tabs){
  const button=el('button',$('nav'),x[0]);button.style.setProperty('--tone',x[1]);
  button.setAttribute('aria-pressed',String(tab===x));button.onclick=()=>go(x[2]);
 }
 for(const key of tab.slice(2)){
  const b=el('button',$('#tools'));el('b',b,methods[key][0]);el('small',b,methods[key][1]);
  b.setAttribute('aria-pressed',String(t===key));b.onclick=()=>go(key);
 }
 $('form').hidden=t==='file';$('#importer').hidden=t!=='file';$('#file').value='';
 $('#player').replaceChildren();$('#results').hidden=true;rows=[];filtered=[];statusBox.textContent='';input.value='';search.value='';
 input.disabled=!methods[t][2];input.hidden=input.disabled;
 $('#label').textContent=methods[t][2]||'';input.placeholder=(t==='tiktok'?'https://www.tiktok.com/':'')+(methods[t][3]||'');
}
function go(t){history.replaceState(null,'','#'+t);select(t)}
function load(){const key=location.hash.slice(1);if(key==='api'){$('#api').open=true;if(!tool)select('telegram');$('#api').scrollIntoView()}else select(Object.hasOwn(methods,key)?key:'telegram')}
window.addEventListener('hashchange',load);
// Нормализуем ссылку до идентификатора. Сервер не принимает произвольные адреса.
$('form').onsubmit=async e=>{
 e.preventDefault();let q=input.value.trim();
 if(input.disabled)q='all';
 else if(tool==='instagram')q=q.match(/\/(?:p|reels?|tv)\/([\w-]+)/)?.[1]||q;
 else if(tool==='reddit')q=q.match(/(?:^|\/r\/)(\w+\/comments\/[a-z0-9]+)/i)?.[1]||q;
 else if(tool==='redditlinks')q=q.replace(/^.*?r\//,'').split('/')[0];
 else if(tool==='pinterest')q=q.replace(/^https:\/\/[^/]+\//,'').split('/')[0];
 else if(tool==='vimeo')q=q.match(/\/(\d{5,14})(?:[/?]|$)/)?.[1]||q;
 else if(tool==='dailymotion')q=q.match(/\/video\/([a-z0-9]+)/i)?.[1]||q;
 else if(tool==='ttprofile')q=q.split('@').pop().split(/[/?]/)[0];
 else if(tool==='telegram')q=q.replace(/^(?:https?:\/\/)?t\.me\/(?:s\/)?|^@/i,'').split(/[/?]/)[0];
 else if(tool==='bluesky')q=q.replace(/^https:\/\/bsky\.app\/profile\/|^@/i,'').split(/[/?]/)[0];
 else if(tool==='tiktok')q=q.replace(/^https:\/\/(?:www\.)?tiktok\.com\//,'').split('?')[0];
 else q=q.match(/(?:[?&]v=|youtu\.be\/|\/shorts\/|\/channel\/|\/embed\/)([\w-]+)/)?.[1]||q;
 await request(q);
};
let next=null,channel='';
$('#more').onclick=()=>request(channel,next);
async function request(q,before=null){
 const rev=revision;controller=new AbortController();$('#submit').disabled=true;$('#more').disabled=true;if(!before)$('#results').hidden=true;
 statusBox.textContent='Получаем данные…';
 try{
  const res=await fetch(endpoint(tool,q)+(before?'&before_id='+before:''),{signal:controller.signal});
  const data=await res.json();if(rev!==revision)return;
  if(!res.ok){statusBox.textContent=data.error;return}
  $('#player').replaceChildren();
  if(tool==='tiktok'){
   const preview=el('button',$('#player'),'Показать плеер TikTok');
   preview.onclick=()=>{
    preview.remove();
    const frame=el('iframe',$('#player'));
    frame.src='https://www.tiktok.com/player/v1/'+q.split('/').pop()+'?autoplay=0';
    frame.title='TikTok';frame.width=325;frame.height=578;frame.style.maxWidth='100%';
   };
   const copy=el('button',$('#player'),'Копировать HTML');
   copy.onclick=async()=>{try{await navigator.clipboard.writeText(data.items[0].text);copy.textContent='Готово'}catch{copy.textContent='Выделите код в таблице'}};
  }
  next=data.next_before_id;channel=q;
  if(before){const seen=new Set(rows.map(r=>r.id));rows.push(...data.items.filter(r=>!seen.has(r.id)))}
  else{rows=data.items;search.value=''}
  statusBox.textContent='Получено '+new Date(data.fetchedAt).toLocaleString('ru');render();
 }catch{if(rev===revision)statusBox.textContent='Не удалось связаться с сервисом. Повторите запрос.'}
 finally{if(rev===revision){$('#submit').disabled=false;$('#more').disabled=false}}
};
$('#file').onchange=async e=>{
 const f=e.target.files[0],rev=++revision;$('#results').hidden=true;
 if(!f||f.size>5242880){statusBox.textContent='Выберите CSV до 5 МБ.';return}
 const parsed=Papa.parse(await f.text(),{header:true,skipEmptyLines:'greedy',preview:10001});
 if(rev!==revision)return;
 if(!parsed.data.length||parsed.data.length>10000||parsed.meta.fields.length>60||parsed.errors.some(e=>e.type==='FieldMismatch')){statusBox.textContent='Проверьте CSV. Лимит — 10 000 строк и 60 столбцов.';return}
 rows=parsed.data;statusBox.textContent=f.name;search.value='';render();
};
function render(){
 $('#results').hidden=false;
 const query=search.value.toLowerCase().trim();
 filtered=rows.filter(r=>Object.values(r).some(x=>String(x).toLowerCase().includes(query)));
 const tags=new Map();
 for(const r of filtered)for(const tag of String(r.text||r.caption||r['Текст']||r['Описание']||'').toLowerCase().match(/#[\p{L}\d_]+/gu)||[])tags.set(tag,(tags.get(tag)||0)+1);
 const top=[...tags].sort((a,b)=>b[1]-a[1]).slice(0,5).map(([k,n])=>k+' × '+n).join(' · ');
 $('#stats').textContent='Найдено '+filtered.length+' из '+rows.length+(filtered.length>100&&tool!=='telegram'?' · В таблице первые 100, в файле все найденные':'')+(top?' · '+top:'');
 const table=$('table');table.replaceChildren();const head=el('tr',el('thead',table)),body=el('tbody',table);
 $('#more').hidden=tool!=='telegram'||!next;
 const keys=tool==='telegram'?['id','text','date','views_count','images','url']:Object.keys(rows[0]||{});for(const k of keys)el('th',head,Object.hasOwn(labels,k)?labels[k]:k);
 for(const r of filtered.slice(0,tool==='telegram'?filtered.length:100)){
  const tr=el('tr',body);for(const k of keys){
   const td=el('td',tr);
   if(tool==='telegram'&&k==='images'){
    for(const [i,url] of r.images.entries()){
     const link=el('a',td,'Фото '+(i+1)+' ');link.href=url;link.target='_blank';link.rel='noopener noreferrer';
    }
   }else if(tool==='telegram'&&k==='views_count')td.textContent=(r.views_approximate?'≈ ':'')+(r.views_count??'');
   else if(k==='url'&&/^https:\/\//.test(r[k])){const a=el('a',td,'Открыть ↗');a.href=r[k];a.target='_blank';a.rel='noopener noreferrer'}
   else{td.textContent=r[k]??'';if(k==='text')td.className='long'}
  }
 }
 $('#csv').disabled=$('#json').disabled=!filtered.length;
}
search.oninput=render;
function save(csv){
 const content=csv?'\ufeff'+Papa.unparse(filtered,{delimiter:';',escapeFormulae:true}):JSON.stringify(filtered,null,2);
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([content],{type:csv?'text/csv':'application/json'}));a.download=tool+(csv?'.csv':'.json');a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000);
}
$('#csv').onclick=()=>save(true);$('#json').onclick=()=>save(false);
for(const [key,[title,,hint,q]] of Object.entries(methods)){
 if(!q)continue;
 const row=el('div',$('#methods')),url=endpoint(key,q);el('a',row,key).href=url;el('code',row,url);
 const b=el('button',row,'Копировать');b.onclick=async()=>{try{await navigator.clipboard.writeText(url);b.textContent='Готово'}catch{b.textContent='Выделите ссылку'}};
}
load();