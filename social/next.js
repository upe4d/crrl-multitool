// Связанные запросы. Значения из строк идут в обычную форму и проходят ту же серверную проверку.
import {button,el,normalize} from './model.js?v=29r';

const connections={
  rusearch:[['О видео','ruvideo','videoKey'],['Канал','ruchannel','channelId'],['Комментарии','rucomments','videoKey']],
  ruvideo:[['Канал','ruchannel','channelId'],['Комментарии','rucomments','videoKey']],
  ruchannel:[['О видео','ruvideo','videoKey'],['Комментарии','rucomments','videoKey']],
  rates:[['История курса','ratehistory','currency']],
  tasty:[['Ингредиенты','ingredients','recipeKey']],
  weather:[['Прогноз по дням','weatherdays','cityId']],
  weatherdays:[['Почасовой прогноз','weather','cityId']],
  carmodels:[['Типы транспорта','cartypes','brand']],
  vkgroup:[['Посты группы','vkposts','groupId']],
  okgroup:[['Посты группы','okposts','url']],
  patreontop:[['Об авторе','patreon','author']],
  books:[['Издания','bookeditions','workId']],
  products:[['История цен','foodprices','barcode']],
  pinboards:[['Пины доски','pinfeed','board']],
  snapprofile:[['Открыть Spotlight','snapspotlight','author']],
  snapspotlight:[['Об авторе','snapprofile','author']],
  brandfind:[['Соцсети','brandlinks','entityId'],['Замеры аудитории','brandaudience','entityId']],
  tgchannels:[['Посты','telegram','author'],['Популярные','tgtop','author'],['Ссылки','tglinks','author']],
  tgfeed:[['Канал','telegram','author']],
  ytsearch:[['О видео','ytinfo','url'],['Комментарии','comments','url']],
  ytplaylist:[['О видео','ytinfo','url'],['Комментарии','comments','url']],
  ytchanneltop:[['О видео','ytinfo','url'],['Комментарии','comments','url']],
  ytinfo:[['Комментарии','comments','url'],['Субтитры','subtitles','url']],
  ytchannels:[['Популярные','ytchanneltop','channelId'],['Последние','channel','channelId']],
  channel:[['О видео','ytinfo','url'],['Комментарии','comments','url']],
  ttcompare:[['Профиль','ttprofile','author']],
  igprofiles:[['Публикации','igposts','author']],
  igposts:[['Фото и теги','igpreview','url']],
  bskyfind:[['Профиль','bskyprofile','author'],['Посты','bluesky','author']],
  bskyprofile:[['Популярные','bskytop','author'],['Ленты','bskyfeeds','author']],
  mastofind:[['Посты','mastofeed','author']],
  mastofeed:[['Обсуждение','mastodiscuss','statusId']],
  gitsearch:[['Релизы','gitreleases','text'],['Участники','gitcontributors','text']],
  steamsearch:[['Об игре','steamgame','appId'],['Отзывы','steamreviews','appId']],
  steamgame:[['Отзывы','steamreviews','appId']],
  podsearch:[['Выпуски','episodes','collectionId']],
  imdbsearch:[['О фильме','moviedetails','imdbId']],
  showsearch:[['Список серий','showepisodes','showId']],
  citysearch:[['Места','places','cityId'],['Аэропорты','airports','cityId'],['Статьи','wikinear','cityId'],['Погода','weather','cityId']]
};

// Для каналов из справочника открываем существующие инструменты по тому же идентификатору.
const profileTools=new Map([
  ['Telegram',[['Посты','telegram','author']]],
  ['YouTube',[['Популярные видео','ytchanneltop','author']]],
  ['TikTok',[['Профиль','ttprofile','author']]],
  ['Instagram',[['Записи','igposts','author']]],
  ['Facebook',[['О странице','fbpages','author']]],
  ['Pinterest',[['Доски','pinboards','author']]],
  ['Snapchat',[['Об авторе','snapprofile','author']]],
  ['Tumblr',[['Блог','tumblr','author']]]
]);

export function nextSteps(parent,tool,row,jump){
  const targets=['groupcompare','communityfeed'].includes(tool)&&row.target?
    [[tool==='groupcompare'?'Посты группы':'О группе',row.target.split(':')[0]+(tool==='groupcompare'?'posts':'group'),'target']]:
    tool==='brandlinks'?profileTools.get(row.text):connections[tool];
  if(!targets)return;
  const controls=el('div',parent,'','row follow-up full');
  for(const [text,key,field] of targets){
    if(!row[field]||(key==='ratehistory'&&row[field]==='RUB'))continue;
    const value=normalize(key,String(row[field]));
    if(!value)continue;
    const btn=button(controls,text,()=>jump(key,value));
    btn.dataset.next=key;
    btn.setAttribute('aria-label',text+' · '+String(row.text||row.author||value).slice(0,100));
  }
  if(!controls.children.length)controls.remove();
}

export function timecode(millis,separator='.'){
  const pad=n=>String(Math.floor(n)).padStart(2,'0');
  return pad(millis/3600000)+':'+pad(millis/60000%60)+':'+pad(millis/1000%60)+separator+String(millis%1000).padStart(3,'0');
}

// При экспорте таймкодов соблюдаем хронологию даже после сортировки выдачи по тексту.
export function subtitleText(rows,type){
  const sorted=rows.slice().sort((a,b)=>a.startMs-b.startMs||a.rank-b.rank);
  if(type==='txt')return sorted.map(r=>r.text).join('\n')+'\n';
  const sep=type==='srt'?',':'.';
  return (type==='vtt'?'WEBVTT\n\n':'')+sorted.map((r,i)=>{
    const text=r.text.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replace(/\n{2,}/g,'\n');
    return [String(i+1),timecode(r.startMs,sep)+' --> '+timecode(r.endMs,sep),text].join('\n');
  }).join('\n\n')+'\n';
}

export function downloadText(name,body,type){
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([body],{type:type+';charset=utf-8'}));
  a.download=name;
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),10000);
}
