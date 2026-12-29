import {$,el,button,link,clipboard} from './model.js?v=29f';

const labels={
  id:'ID',images:'Изображения',views_count:'Просмотры',activity:'Реакции',comments:'Комментарии',
  followers:'Подписчики',videos:'Видео',text:'Текст',author:'Автор',views:'Просмотры',date:'Дата',
  url:'Источник',likes:'Лайки',replies:'Ответы',reposts:'Репосты',votes:'Оценки',seconds:'Секунды',
  language:'Язык',posts:'Посты',ratings:'Оценки',rank:'Место',traffic:'Объём поиска',news:'Новость',
  publisher:'Издание',growth:'Рост',genre:'Жанр',daily:'Видео за день',avgViews:'Просмотры¹',
  avgLikes:'Лайки¹',avgComments:'Комментарии¹',avgShares:'Репосты¹',countries:'Страны',highlights:'В чартах',
  movement:'Сдвиг',previous:'Ранее',move:'Сдвиг',streams:'За день',streamChange:'Прирост',
  weekStreams:'За неделю',stage:'Стадия',community:'Сообщество',hours:'Часов в топе',project:'Проект',
  stars:'Новые звёзды',appId:'ID',accounts:'Аккаунты',story:'Публикация',depth:'Уровень',rating:'Оценка',
  version:'Версия',helpful:'Полезно',answered:'Есть ответ',advertiser:'Рекламодатель',format:'Формат',
  cta:'Призыв',status:'Статус',selection:'Подборка',started:'Начало',ended:'Конец',tone:'Тон',score:'Балл',question:'Вопрос',
  duplicate:'Повтор',model:'Метод',count:'Записей',share:'Доля, %',occurrences:'Упоминания',
  current:'Сейчас',beforeShare:'Было, %',delta:'Изм., п. п.',new:'Новое',group:'Группа',
  total:'Всего',positive:'Позитив',neutral:'Нейтрально',negative:'Негатив',unknown:'Без оценки',
  questions:'Вопросы',duplicates:'Повторы',high:'4–5 звёзд',low:'1–2 звезды',average:'Средняя оценка',
  tagged:'С тегами',unique:'Уникальных',previousTotal:'Ранее',rising:'Растут',falling:'Снижаются',
  added:'Новые',advertisers:'Рекламодатели',formats:'Форматы',calls:'Призывы'
};
const names={googletrends:'Запрос',tttags:'Хештег',ttsongs:'Песня',ttsounds:'Звук',xtrends:'Тема',
  ytregional:'Видео',ytchart:'Видео',ytcountries:'Видео',spotifychart:'Трек',wikitop:'Статья',bskytrends:'Тема',
  playsearch:'Приложение',applesearch:'Приложение',applereviews:'Отзыв',playreviews:'Отзыв',apprank:'Приложение',podcasts:'Подкаст',googlenews:'Заголовок',
  taghistory:'Тег',hashtags:'Тег',growth:'Слово или тег',adstats:'Значение'};
const enumText={featured:'На странице',recent:'Новые',warming:'Набирает',hot:'В пике',cooling:'Спадает',stable:'Стабильно',unknown:'Неизвестно',
  positive:'Позитивный',negative:'Негативный',neutral:'Нейтральный',active:'Активно',inactive:'Завершено',
  image:'Изображение',video:'Видео',text:'Текст',carousel:'Карусель',advertiser:'Рекламодатель',format:'Формат',
  cta:'Призыв',status:'Статус',NEW:'Новое',RE:'Возврат','ru-rules':'Правила RU',vader:'VADER'};
const fmt=new Intl.NumberFormat('ru-RU',{maximumFractionDigits:3});
const dateFmt=new Intl.DateTimeFormat('ru-RU',{dateStyle:'short',timeStyle:'short'});
const collator=new Intl.Collator('ru',{numeric:true});
const indicatorKeys=['rank','rating','posts','views_count','likes','views','followers','stars','streams','share','delta','count','score','occurrences','daily'];
const columns={
  text:['text','caption','текст','описание','комментарий','отзыв','заголовок','message','description','content','comment','review','title','body'],
  rating:['rating','оценка','балл','звезды','звёзды','stars','score','рейтинг'],
  advertiser:['advertiser','рекламодатель','company','brand','бренд'],
  format:['format','формат'],cta:['cta','призыв'],status:['status','статус']
};

function niceDate(value){
  if(!value)return '';
  if(/^\d{4}-\d\d-\d\d$/.test(value))return value.split('-').reverse().join('.');
  return Number.isNaN(Date.parse(value))?value:dateFmt.format(new Date(value));
}
function addMap(host,field,fields,mapping,onChange){
  const wrap=el('label',host,labels[field]);
  const select=el('select',wrap);
  el('option',select,'Не выбран').value='';
  for(const key of fields)el('option',select,key).value=key;
  select.value=mapping[field]||'';
  select.onchange=()=>{mapping[field]=select.value;onChange()};
}
function save(tool,items,asCSV,data){
  const blob=asCSV?'\ufeff'+Papa.unparse(items,{delimiter:';',escapeFormulae:/^[\s]*[=+\-@\t\r]/}):
    JSON.stringify(data.summary?{...data,items,exportedCount:items.length}:items,null,2);
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([blob],{type:asCSV?'text/csv;charset=utf-8':'application/json'}));
  a.download=tool+(asCSV?'.csv':'.json');a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),10000);
}
function summary(data,tool){
  const panel=$('#metrics'),topics=$('#topics');
  panel.replaceChildren();
  topics.replaceChildren();
  for(const [key,value] of Object.entries(data.summary||{})){
    const metric=el('div',panel);
    metric.dataset.kind=key;
    el('small',metric,tool==='reviewstats'&&key==='neutral'?'3 звезды':labels[key]||key);
    el('strong',metric,fmt.format(value));
  }
  for(const [key,title] of [['topics','Частые слова'],['negativeTopics',tool==='reviewstats'?'В низких оценках':'В негативных комментариях']]){
    if(!data[key]?.length)continue;
    const line=el('div',topics,'','row');
    el('b',line,title);
    for(const entry of data[key].slice(0,7))el('span',line,entry.text+' × '+entry.count);
  }
  if(tool==='applereviews'&&data.items[0]?.selection==='featured')el('small',topics,'Лента новых отзывов пуста. Показаны отзывы со страницы App Store, в том числе за прошлые годы.');
  if(tool==='ttcreators')el('small',topics,'¹ В среднем на ролик.');
  if((tool==='hashtags'||tool==='growth')&&data.summary.unique>data.items.length)
    el('small',topics,tool==='hashtags'?'Показаны 500 самых частых тегов.':'Показаны первые и последние 250 позиций по изменению доли.');
  if(tool==='adstats')el('small',topics,'Поля без данных пропущены. Сумма долей по группе может быть меньше 100%.');
  if(['adsgoogle','adslinkedin'].includes(tool))el('small',topics,'Показана открытая часть библиотеки. Для просмотра креатива откройте объявление.');
}
function player(data){
  const host=$('#player');host.replaceChildren();
  if(data.tool!=='tiktok'||!data.items[0])return;
  const preview=button(host,'Показать плеер TikTok',()=>{
    preview.remove();
    const frame=el('iframe',host);
    frame.src='https://www.tiktok.com/player/v1/'+data.q.split('/').pop()+'?autoplay=0';
    frame.title='TikTok';frame.width=325;frame.height=578;frame.style.maxWidth='100%';
  });
  const copy=button(host,'Копировать HTML',()=>clipboard(copy,data.items[0].text));
}
function cell(td,tool,key,row,review,country){
  const value=row[key];
  if(value==null||value===''){
    el('span',td,'—','muted');
    return;
  }
  if(tool==='file'){
    td.textContent=value;
    if(String(value).length>65)td.className='long';
    return;
  }
  if(key==='images'&&Array.isArray(value)){
    for(const [i,url] of value.entries())link(td,'Фото '+(i+1)+' ',url);
    return;
  }
  if(key==='url'){link(td,'Открыть ↗',value);return}
  if(key==='appId'&&['apprank','playsearch','applesearch'].includes(tool)&&country!=='FR'){
    const b=button(td,'Отзывы ↗',()=>review(value,country));
    b.className='quiet';el('small',td,value);return;
  }
  if(key==='text'||key==='news'||key==='highlights'||key==='story'){
    td.className=String(value).length>70?'long':'medium';
    if(String(value).length>280){
      const block=el('details',td);
      el('summary',block,value.slice(0,220)+'…');
      el('div',block,value.slice(220));
    }else td.textContent=value;
    return;
  }
  if(indicatorKeys.includes(key))td.className='number';
  let display=typeof value==='number'?fmt.format(value):typeof value==='boolean'?(value?'Да':'Нет'):value;
  if(key==='date')display=niceDate(value);
  if(['tone','group','stage','move','status','format','model','selection'].includes(key)&&Object.hasOwn(enumText,value))display=enumText[value];
  if(key==='tone')td.dataset.kind=value;
  if(['delta','movement','streamChange'].includes(key)&&Number.isFinite(value)&&value!==0){
    td.dataset.kind=value>0?'positive':'negative';
    if(value>0)display='+'+display;
  }
  if(key==='share'&&Number.isFinite(value)){
    td.classList.add('share');
    td.style.setProperty('--share',Math.min(100,Math.max(0,value))+'%');
  }
  if(key==='views_count'&&row.views_approximate)display='≈ '+display;
  td.textContent=display;
}

// На телефоне показываем основное значение, остальные поля доступны без горизонтальной прокрутки.
const primaryValues={
  googletrends:'traffic',tttags:'growth',ttsongs:'daily',ttsounds:'daily',ttcreators:'followers',
  xtrends:'posts',ytchart:'views',ytcountries:'countries',ytregional:'move',spotifychart:'streams',
  bskytrends:'posts',wikitop:'views',gittrends:'stars',taghistory:'posts',trends:'posts',telegram:'views_count',
  channel:'views',comments:'votes',ttprofile:'followers',ttfeed:'views',hn:'votes',mastolinks:'posts',
  playreviews:'rating',applereviews:'rating',sentiment:'tone',hashtags:'count',growth:'delta',
  reviewstats:'share',adstats:'count',adsgoogle:'format',adslinkedin:'format'
};
function compactRow(parent,row,tool,keys,review,country,position){
  const primary=tool==='reviewstats'?'rating':tool==='taghistory'?'date':
    ['ttcreators','ttprofile'].includes(tool)?'author':
    ['adsgoogle','adslinkedin'].includes(tool)?'advertiser':
    ['producthunt','gittrends'].includes(tool)?'project':
    row.text?'text':keys[0];
  const value=primaryValues[tool];
  const group=el('details',parent,'','compact-row');
  const head=el('summary',group);
  const title=el('span',head,'','compact-title');
  el('span',title,String(row.rank??position),'rank');
  const content=el('span',title);
  let name=row[primary]||row.text||'Запись '+position;
  if(primary==='date')name=niceDate(name);
  if(primary==='rating')name='Оценка '+name;
  if(tool==='adstats')name=(enumText[row.group]||row.group)+' · '+name;
  el('b',content,name);
  if(primary!=='date'&&row.date)el('small',content,niceDate(row.date));
  if(value&&row[value]!=null){
    const metric=el('span',head,'','compact-value');
    const display=el('b',metric);
    cell(display,tool,value,row,review,country);
    el('small',metric,labels[value]||value);
  }
  const card=el('div',group,'','compact-info');
  for(const key of keys){
    if(['rank',primary,value,'date'].includes(key)||row[key]==null||row[key]===''||
       (Array.isArray(row[key])&&!row[key].length))continue;
    const field=el('div',card);
    if(['text','news','story','highlights','url'].includes(key))field.className='full';
    el('small',field,labels[key]||key);
    const detail=el('div',field);
    if(key==='text')detail.textContent=row[key];
    else cell(detail,tool,key,row,review,country);
  }
  if(!card.children.length){
    group.classList.add('single');
    el('div',card,labels[primary]+' · '+name,'full');
  }
}

// Храним только активную выборку и состояние сортировки в памяти вкладки.
export function show(data,{convert,history,review},restore){
  const tool=data.tool,rows=data.items;
  const host=$('#results'),origin=$('#origin'),table=$('table'),search=$('#search');
  const csv=tool==='file';
  const state=restore||{query:'',sort:null,direction:1,limit:30};
  let filtered=[];
  const fields=Object.keys(rows[0]||{});
  const keys=tool==='telegram'?['id','text','date','views_count','images','url']:fields;
  const mapping=state.mapping||{};
  if(!state.mapping){
    for(const [key,aliases] of Object.entries(columns)){
      mapping[key]=fields.find(s=>aliases.includes(s.trim().toLowerCase()))||'';
    }
    state.mapping=mapping;
  }
  host.hidden=false;
  const compact=$('#compact');
  function syncView(){
    host.classList.toggle('list-mode',!state.table);
    $('#switchView').textContent=state.table?'Список':'Таблица';
  }
  $('#switchView').onclick=()=>{state.table=!state.table;syncView()};
  syncView();
  search.value=state.query;
  origin.replaceChildren();
  if(data.fileName)el('small',origin,data.fileName);
  if(data.source)link(origin,'Источник ↗',data.source);
  if(data.fetchedAt)el('small',origin,'Получено '+niceDate(data.fetchedAt));
  $('#history').hidden=tool!=='telegram'||!data.next_before_id;
  $('#history').onclick=()=>history(data,state);
  $('#csv').onclick=()=>save(tool,filtered,true,data);
  $('#json').onclick=()=>save(tool,filtered,false,data);
  $('#mapping').replaceChildren();
  if(csv)for(const key of Object.keys(columns))addMap($('#mapping'),key,fields,mapping,render);
  summary(data,tool);
  player(data);
  const filters=$('.filters');
  function actions(){
    const node=$('#actions');node.replaceChildren();
    if(data.summary||!filtered.length)return;
    const pass=key=>{
      const items=filtered.map(row=>Object.fromEntries(Object.entries(mapping).filter(([,col])=>col).map(([field,col])=>[field,row[col]])));
      convert(key,items,data,state);
    };
    if(mapping.text&&tool!=='tiktok'){
      button(node,'Тон и вопросы',()=>pass('sentiment'));
      button(node,'Хештеги',()=>pass('hashtags'));
      button(node,'Сравнить',()=>pass('growth'));
    }
    if(mapping.rating)button(node,'Сводка оценок',()=>pass('reviewstats'));
    if(mapping.advertiser||mapping.format||mapping.cta||mapping.status)button(node,'Сводка рекламы',()=>pass('adstats'));
  }
  function render(){
    const q=state.query.trim().toLowerCase();
    filtered=q?rows.filter(row=>Object.entries(row).some(([field,x])=>String(
      !csv&&['tone','stage','group','model','status','format'].includes(field)&&Object.hasOwn(enumText,x)?enumText[x]+' '+x:x
    ).toLowerCase().includes(q))):rows.slice();
    if(state.sort){
      const key=state.sort;
      filtered.sort((a,b)=>{
        const x=a[key],y=b[key];
        if(x==null||y==null)return Number(x==null)-Number(y==null);
        const delta=typeof x==='number'&&typeof y==='number'?x-y:collator.compare(String(x),String(y));
        return state.direction*delta;
      });
    }
    $('#resultHeading').textContent=rows.length?'Результаты':'Нет совпадений';
    $('#stats').textContent=filtered.length===rows.length?fmt.format(rows.length)+' '+({one:'запись',few:'записи',many:'записей'})[new Intl.PluralRules('ru').select(rows.length)]:fmt.format(filtered.length)+' из '+fmt.format(rows.length);
    filters.hidden=!rows.length;
    $('#csv').disabled=$('#json').disabled=!filtered.length;
    actions();
    if(csv){
      $('#topics').replaceChildren();
      const counts=new Map();
      for(const row of filtered)for(const tag of (row[mapping.text]||'').toLowerCase().match(/#[\p{L}\d_]+/gu)||[])counts.set(tag,(counts.get(tag)||0)+1);
      const top=[...counts].sort((a,b)=>b[1]-a[1]).slice(0,5).map(([k,n])=>k+' × '+n).join(' · ');
      if(top)el('small',$('#topics'),'Теги в файле · '+top);
    }
    table.replaceChildren();
    compact.replaceChildren();
    const hasList=!csv&&filtered.length>0&&keys.length>=3;
    host.classList.toggle('has-list',hasList);
    const head=el('tr',el('thead',table)),body=el('tbody',table);
    for(const key of keys){
      const th=el('th',head);th.scope='col';
      const text=csv?key:key==='text'&&names[tool]?names[tool]:(labels[key]||key);
      if(filtered.length<=1||['images','url'].includes(key)){th.textContent=text;continue}
      const sorted=state.sort===key;
      if(sorted)th.setAttribute('aria-sort',state.direction===1?'ascending':'descending');
      const b=button(th,text,()=>{
        state.direction=sorted?-state.direction:1;
        state.sort=key;
        render();
        table.parentElement.scrollTop=0;
        table.querySelector('[aria-sort] button')?.focus({preventScroll:true});
      });
      el('span',b,sorted?(state.direction===1?' ↑':' ↓'):' ↕').setAttribute('aria-hidden','true');
    }
    if(!filtered.length){
      const msg=el('td',el('tr',body),rows.length?'Совпадений нет. Измените запрос в фильтре.':
        tool==='hashtags'?'В тексте не нашлось хештегов. Добавьте тег со знаком #.':
        tool==='growth'?'Нет слов от трёх букв или хештегов для сравнения.':'Источник не вернул записей для этой выборки.');
      msg.colSpan=Math.max(keys.length,1);
    }
    function append(from){
      for(const row of filtered.slice(from,state.limit)){
        if(hasList)compactRow(compact,row,tool,keys,review,data.country||data.q,compact.children.length+1);
        const tr=el('tr',body);
        for(const key of keys)cell(el('td',tr),tool,key,row,review,data.country||data.q);
      }
      $('#more').hidden=filtered.length<=state.limit;
      $('#more').textContent='Показать ещё '+Math.min(50,filtered.length-state.limit);
    }
    append(0);
    $('#more').onclick=()=>{const from=state.limit;state.limit+=50;append(from)};
  }
  search.oninput=()=>{state.query=search.value;state.limit=30;render();table.parentElement.scrollTop=0};
  render();
  return state;
}
