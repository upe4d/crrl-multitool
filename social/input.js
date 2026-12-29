import {$,el,button,link,normalize} from './model.js?v=29r';

// Если вместо идентификатора пришло слово, предлагаем подходящий поиск с тем же текстом.
// Сами не перенаправляем запрос на другую площадку.
const targets={
  channel:['ytchannels','Найти канал'],ytchanneltop:['ytchannels','Найти канал'],
  comments:['ytsearch','Найти видео'],subtitles:['ytsearch','Найти видео'],ytinfo:['ytsearch','Найти видео'],
  ruchannel:['rusearch','Найти видео'],ruvideo:['rusearch','Найти видео'],rucomments:['rusearch','Найти видео'],
  dailymotion:['dmsearch','Найти видео'],dmfeed:['dmsearch','Найти видео'],
  redditlinks:['redditsearch','Поиск по Reddit'],reddit:['redditsearch','Поиск по Reddit'],
  bskyprofile:['bskyfind','Найти профиль'],bluesky:['bskyfind','Найти профиль'],
  bskyfeeds:['bskyfind','Найти профиль'],bskytop:['bskyfind','Найти профиль'],
  mastofeed:['mastofind','Найти профиль'],flickr:['photosearch','Искать по фразе'],
  wikiimages:['wikisearch','Найти статью'],brandlinks:['brandfind','Найти бренд'],
  brandaudience:['brandfind','Найти бренд'],fbpages:['brandfind','Найти бренд'],
  playreviews:['playsearch','Найти приложение'],applereviews:['applesearch','Найти приложение'],
  steamreviews:['steamsearch','Найти игру'],steamgame:['steamsearch','Найти игру'],
  episodes:['podsearch','Найти подкаст'],moviedetails:['imdbsearch','Найти фильм'],
  showepisodes:['showsearch','Найти сериал'],bookeditions:['books','Найти книгу'],
  ingredients:['tasty','Найти рецепт'],foodprices:['products','Найти товар'],
  gitreleases:['gitsearch','Найти репозиторий'],gitcontributors:['gitsearch','Найти репозиторий'],
  weather:['citysearch','Уточнить город'],weatherdays:['citysearch','Уточнить город'],
};
const profiles=['pinterest','pinboards','pinfeed'];
const account=/^[a-z0-9_]{1,40}$/i;
const board=/^[a-z0-9_]{1,40}\/[\p{L}\d][\p{L}\p{N}_-]{0,119}$/iu;
const plainSearch=value=>value&&!/[:/\\]|\.com\b|\.ru\b|\p{Cc}/iu.test(value)&&Array.from(value).length<=70;
const phrase=value=>value.replace(/^[@#]/,'').replace(/\s+/g,' ').trim();
const topicMessage='Похоже на тему. Выберите поиск или укажите логин профиля, например etsy.';

// На страницах отдельного поста и профиля нужны разные идентификаторы.
// Предлагаем перейти в нужную вкладку, не подменяя адрес в запросе.
function relatedInput(key,text){
  if(['telegram','tgfeed','tgsearch','tgchannels','tgtop','tglinks','tgpost'].includes(key)){
    if(key==='tgpost'&&/^[a-z][a-z0-9_]{3,31}$/i.test(normalize('telegram',text))&&!/\/\d+/.test(text)){
      return {hint:'Это адрес канала. Для одного поста нужен ещё номер публикации.',
        options:[['telegram','Показать посты канала',normalize('telegram',text)]]};
    }
    if(!/^[@+]/.test(text)&&plainSearch(text)&&/[^a-z0-9_]/i.test(text)&&
       !(/[,;\s]/.test(text)&&['tgfeed','tgchannels'].includes(key)&&/^[a-z0-9_@,;\s]+$/i.test(text))){
      return {hint:'Похоже на поисковую фразу. Для поиска укажите открытый канал, например @telegram.',
        term:text};
    }
  }
  if(['channel','ytchanneltop'].includes(key)){
    const handle=text.match(/^(?:(?:https?:\/\/)?(?:(?:www|m)\.)?youtube\.com\/)?@([\p{L}\d._-]{1,60})(?:\/(?:videos|shorts|featured))?\/?(?:[?#].*)?$/iu);
    if(handle)return {hint:'У канала указан адрес с @. Найдите его по имени и выберите нужный канал в результатах.',
      options:[['ytchannels','Найти канал','@'+handle[1]]]};
  }
  if(['instagram','igpreview'].includes(key)){
    const user=text.match(/^(?:(?:https?:\/\/)?(?:(?:www|m)\.)?instagram\.com\/|@)([a-z0-9_.]{1,30})\/?(?:[?#].*)?$/i);
    if(user&&!/^(p|reels?|tv|stories|explore|accounts)$/i.test(user[1]))
      return {hint:'Это профиль Instagram. Для отдельной публикации нужна ссылка на пост или Reels.',
        options:[['igposts','Публикации профиля',user[1]]]};
  }
  if(key==='igposts'&&/^(?:https?:\/\/)?(?:(?:www|m)\.)?instagram\.com\/(?:p|reels?|tv)\/[\w-]{5,32}\/?(?:[?#].*)?$/i.test(text)){
    return {hint:'Это ссылка на публикацию Instagram. Для ленты нужен профиль.',
      options:[['instagram','Открыть публикацию',normalize('instagram',text)]]};
  }
  if(['tiktok','ttinfo'].includes(key)){
    const user=text.match(/^(?:(?:https?:\/\/)?(?:(?:www|m)\.)?tiktok\.com\/)?@([\w.]{1,32})\/?(?:[?#].*)?$/i);
    if(user)return {hint:'Это профиль TikTok. Для видео нужна полная ссылка с /video/ и номером ролика.',
      options:[['ttprofile','Открыть профиль',user[1]]]};
  }
  return null;
}

export function inputHelp(key,raw,manual=false){
  const text=raw.trim();
  if(!profiles.includes(key))return text?relatedInput(key,text):null;
  if(!text)return manual?{hint:'Введите тему в первое поле, затем нажмите «Поиск по теме».'}:null;
  const id=normalize(key,text);
  if(/^(?:https?:\/\/)?(?:[a-z]{2,3}\.)?pinterest\.(?:com\.au|co\.uk|com|ru|fr|de|ca|it|es)\/search\//i.test(text)){
    let topic='';
    try{topic=new URL(text,location.origin).searchParams.get('q')?.trim()||''}catch{}
    return {hint:'Это адрес поиска Pinterest. Выберите, где искать по теме, или вставьте адрес профиля.',topic};
  }
  if(board.test(id)){
    if(key==='pinfeed')return null;
    return {hint:'Это ссылка на доску. Можно открыть её пины или все доски профиля.',
      options:[['pinfeed','Пины этой доски',id],...(key==='pinboards'?[]:[['pinboards','Доски профиля',id.split('/')[0]]])]};
  }
  if(key==='pinfeed'&&account.test(id)&&!manual){
    return {hint:'Для пинов доски нужен адрес вида etsy/home-decor. Сначала можно выбрать доску профиля.',
      options:[['pinboards','Выбрать доску',id],['pinterest','Пины профиля',id]]};
  }
  if(key!=='pinfeed'&&account.test(id)&&!manual)return null;
  if(!plainSearch(text))return {hint:key==='pinfeed'?'Скопируйте полную ссылку на доску, например pinterest.com/etsy/home-decor/.':'Скопируйте ссылку на профиль, например pinterest.com/etsy/. Ссылки на отдельные пины здесь не подходят.'};
  return {hint:manual?'Выберите, где искать по теме.':key==='pinfeed'?
    'Здесь нужен адрес доски, например etsy/home-decor. Если это тема, выберите, где искать.':topicMessage,topic:phrase(text)};
}

export function clearHelp(){
  $('#queryHelp').hidden=true;
  $('#queryHelp').replaceChildren();
  $('#q').removeAttribute('aria-invalid');
}

export function explain(key,issue,open,invalid=true){
  clearHelp();
  const panel=$('#queryHelp'),input=$('#q'),text=input.value.trim();
  const options=issue.options||[];
  const topic=issue.topic;
  const message=issue.hint||issue.error;
  el('p',panel,message+(issue.example?' Например, '+issue.example+'.':''));
  const actions=el('div',panel,'','row');
  if(topic)actions.classList.add('topic-actions');
  if(invalid)input.setAttribute('aria-invalid','true');
  panel.hidden=false;
  if(topic){
    const encoded=encodeURIComponent(topic);
    link(actions,'Искать в Pinterest ↗','https://www.pinterest.com/search/pins/?q='+encoded);
    if(plainSearch(topic)){
      button(actions,'Фото на Flickr',()=>open('photosearch',topic));
      button(actions,'Иллюстрации Википедии',()=>open('wikiimages',topic));
    }
    link(actions,'Openverse ↗','https://openverse.org/search/image?q='+encoded);
  }
  for(const [target,label,value] of options)button(actions,label,()=>open(target,value));
  if(issue.term&&!$('#term').value.trim()){
    button(actions,'Искать в канале',()=>open('tgsearch','',issue.term));
  }
  if(!topic&&!options.length&&targets[key]&&plainSearch(phrase(text))){
    const [target,label]=targets[key];
    button(actions,label,()=>open(target,phrase(text)));
  }
  if(invalid)input.focus({preventScroll:true});
  panel.scrollIntoView({block:'nearest'});
}
