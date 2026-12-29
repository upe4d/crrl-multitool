// Список задач и раскладка интерфейса. Названия методов и примеры приходят из общего каталога API.
export const $=s=>document.querySelector(s);
export function el(tag,parent,text='',cls=''){
  const node=document.createElement(tag);
  node.textContent=text;
  if(cls) node.className=cls;
  parent.append(node);
  return node;
}
export function button(parent,text,handler,active){
  const node=el('button',parent,text);
  node.type='button';
  if(active!==undefined) node.setAttribute('aria-pressed',String(active));
  node.onclick=handler;
  return node;
}
export function link(parent,text,url){
  if(typeof url!=='string'||!/^https:\/\/[^/?#\s]+/i.test(url)) return;
  try { new URL(url) } catch { return }
  const node=el('a',parent,text);
  node.href=url;
  node.rel='noopener noreferrer';
  node.target='_blank';
  return node;
}
const timers=new WeakMap();
export async function clipboard(btn,value){
  const label=btn.dataset.original||btn.textContent;
  btn.dataset.original=label;
  clearTimeout(timers.get(btn));
  try {
    await navigator.clipboard.writeText(value);
    btn.textContent='Готово';
    btn.classList.add('copied');
  }catch{
    window.prompt('Скопируйте текст',value);
  }
  timers.set(btn,setTimeout(()=>{btn.textContent=label;btn.classList.remove('copied')},1800));
}
export const sections=[
  ['feeds','Площадки','#bcef85','M3 4h7v7H3z M14 4h7v7h-7z M3 15h7v5H3z M14 15h7v5h-7z',
    'telegram channel comments subtitles ttprofile ttfeed tiktok instagram reddit redditlinks bluesky trends pinterest vimeo dailymotion hn'],
  ['charts','Тренды','#64dcbb','M2 18l7-7 4 4 8-10 M14 5h7v7',
    'googletrends googlestories googlehistory googlenews ttvideos tttagrank tttags ttengagement ttcreators ttsongs ttsounds ytshorts ytshorttags ytrising ytvideos ytdaily yttrailers ytregional ytchart ytcountries xtrends xday xhistory xcompare xrelated xtags igvideos redditday redditsearch redditsubs reddittop crosscharts videomix topicmatch poststats growth flightyear flightoffers flightdays bskytrends trends mastoposts mastolinks spotifychart wikitop gittrends producthunt apprank podcasts'],
  ['talk','Комментарии','#94c4ff','M5 4h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2h-9l-5 4v-4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2 M7 9h10 M7 13h6',
    'comments bskyreplies hnsearch hncomments sentiment'],
  ['reviews','Отзывы','#ffd07c','M12 2.8l2.8 5.9 6.6.9-4.8 4.7 1.2 6.5-5.8-3.1-5.8 3.1 1.2-6.5-4.8-4.7 6.6-.9Z',
    'playsearch playreviews applesearch applereviews reviewstats'],
  ['tags','Хештеги','#c2adff','M10 3 6 21M18 3l-4 18M4 9h17M3 15h17',
    'hashtags tagpairs taghistory tagfeed trends tttags tttagrank ytshorttags xtags growth'],
  ['ads','Реклама','#ffa4bf','M3 8h6l11-5v17L9 15H3z M9 8v7 M5 15l2 6h4l-2-6',
    'adsgoogle adslinkedin adstats'],
  ['files','Импорт CSV','#9fcac3','M5 3h10l4 4v14H5z M14 3v6h5 M12 11v7 M9 15l3 3 3-3','file']
].map(([key,title,color,icon,keys])=>({key,title,color,icon,keys:keys.split(' ')}));

export const tones={'Telegram':'#89caff','Google':'#8bc2ff','Google Ads':'#ffce87','Google Play':'#63ddbf',
  'YouTube':'#ff968d','TikTok':'#6de9df','Bluesky':'#94baff','Mastodon':'#bfa7ff','Instagram':'#ffa6d3',
  'Reddit':'#ffad86','Pinterest':'#ff94a0','Vimeo':'#8ae2ff','Dailymotion':'#97beff','Hacker News':'#ffb380',
  'X / Twitter':'#d6dbe1','GitHub':'#bdc9ff','Spotify':'#86e39a','Википедия':'#cbd7d1','Product Hunt':'#ffa284',
  'Apple':'#e0c3ff','App Store':'#86caff','LinkedIn':'#97bfff','Сравнение':'#c3a9ff','Авиабилеты':'#75dafa','Частота тегов':'#c2adff'};
export const choiceNames={RU:'Россия',US:'США',GB:'Великобритания',KZ:'Казахстан',DE:'Германия',FR:'Франция',ALL:'Весь мир',
  all:'Все темы',art:'Искусство',beauty:'Красота',business:'Бизнес',cars:'Автомобили',comedy:'Юмор',diy:'Своими руками',
  education:'Образование',fashion:'Мода',finance:'Финансы',fitness:'Фитнес',food:'Еда',gaming:'Игры',health:'Здоровье',
  'home-decor':'Интерьер',music:'Музыка',parenting:'Родительство',pets:'Питомцы',photography:'Фотография',
  'real-estate':'Недвижимость','small-business':'Малый бизнес','tech-ai':'Технологии и ИИ',travel:'Путешествия',
  weddings:'Свадьбы',wellness:'Самочувствие',fresh:'Сначала новые',volume:'По объёму',rising:'По росту позиций',
  day:'Последний день',week:'За семь дней',now:'Этот месяц',next:'Следующий месяц',later:'Через два месяца',
  daily:'Сегодня',weekly:'Неделя',monthly:'Месяц',ru:'Русский',en:'Английский',de:'Немецкий',fr:'Французский',es:'Испанский'};
const countryNames=Intl.DisplayNames?new Intl.DisplayNames(['ru'],{type:'region'}):null;
const cityNames = {
  "RU-vladivostok": "Владивосток",
  "RU-volgograd": "Волгоград",
  "RU-voronezh": "Воронеж",
  "RU-yekaterinburg": "Екатеринбург",
  "RU-irkutsk": "Иркутск",
  "RU-kazan": "Казань",
  "RU-krasnodar": "Краснодар",
  "RU-krasnoyarsk": "Красноярск",
  "RU-moscow": "Москва",
  "RU-nizhny-novgorod": "Нижний Новгород",
  "RU-novosibirsk": "Новосибирск",
  "RU-omsk": "Омск",
  "RU-perm": "Пермь",
  "RU-samara": "Самара",
  "RU-saint-petersburg": "Санкт-Петербург",
  "RU-ufa": "Уфа",
  "RU-khabarovsk": "Хабаровск",
  "RU-chelyabinsk": "Челябинск",
  "US-albuquerque": "Альбукерке",
  "US-atlanta": "Атланта",
  "US-baltimore": "Балтимор",
  "US-baton-rouge": "Батон-Руж",
  "US-birmingham": "Бирмингем",
  "US-boston": "Бостон",
  "US-washington": "Вашингтон",
  "US-virginia-beach": "Вирджиния-Бич",
  "US-harrisburg": "Гаррисберг",
  "US-honolulu": "Гонолулу",
  "US-greensboro": "Гринсборо",
  "US-denver": "Денвер",
  "US-detroit": "Детройт",
  "US-jackson": "Джексон",
  "US-jacksonville": "Джэксонвилл",
  "US-indianapolis": "Индианаполис",
  "US-kansas-city": "Канзас-Сити",
  "US-cleveland": "Кливленд",
  "US-colorado-springs": "Колорадо-Спрингс",
  "US-columbus": "Колумбус",
  "US-las-vegas": "Лас-Вегас",
  "US-long-beach": "Лонг-Бич",
  "US-los-angeles": "Лос-Анджелес",
  "US-louisville": "Луисвилл",
  "US-miami": "Майами",
  "US-memphis": "Мемфис",
  "US-mesa": "Меса",
  "US-milwaukee": "Милуоки",
  "US-minneapolis": "Миннеаполис",
  "US-nashville": "Нашвилл",
  "US-new-orleans": "Новый Орлеан",
  "US-norfolk": "Норфолк",
  "US-new-york": "Нью-Йорк",
  "US-new-haven": "Нью-Хейвен",
  "US-oklahoma-city": "Оклахома-Сити",
  "US-omaha": "Омаха",
  "US-orlando": "Орландо",
  "US-austin": "Остин",
  "US-pittsburgh": "Питтсбург",
  "US-portland": "Портленд",
  "US-providence": "Провиденс",
  "US-richmond": "Ричмонд",
  "US-raleigh": "Роли",
  "US-sacramento": "Сакраменто",
  "US-san-antonio": "Сан-Антонио",
  "US-san-diego": "Сан-Диего",
  "US-san-francisco": "Сан-Франциско",
  "US-san-jose": "Сан-Хосе",
  "US-seattle": "Сиэтл",
  "US-salt-lake-city": "Солт-Лейк-Сити",
  "US-tallahassee": "Таллахасси",
  "US-tampa": "Тампа",
  "US-tucson": "Тусон",
  "US-philadelphia": "Филадельфия",
  "US-phoenix": "Финикс",
  "US-fresno": "Фресно",
  "US-houston": "Хьюстон",
  "US-cincinnati": "Цинциннати",
  "US-chicago": "Чикаго",
  "US-charlotte": "Шарлотт",
  "US-el-paso": "Эль-Пасо"
};
export function choiceName(key){
  return cityNames[key]||choiceNames[key]||(/^[A-Z]{2}$/.test(key)&&countryNames?.of(key))||key;
}
export function options(node,choices=[]){
  node.replaceChildren();
  // На мобильном остаётся нативный выбор с группами по странам.
  if(!choices.some(k=>Object.hasOwn(cityNames,k))){
    for(const key of choices)el('option',node,choiceName(key)).value=key;
    return;
  }
  for(const [code,label] of [['','Страны и мир'],['RU','Города России'],['US','Города США']]){
    const group=el('optgroup',node);
    group.label=label;
    const keys=choices.filter(k=>code?k.startsWith(code+'-'):!k.includes('-'));
    if(code)keys.sort((a,b)=>choiceName(a).localeCompare(choiceName(b),'ru'));
    for(const key of keys)el('option',group,choiceName(key)).value=key;
  }
  node.value=choices[0];
}
export function normalize(tool,value){
  const q=value.trim();
  switch(tool){
    case 'redditday':return q||'latest';
    case 'xhistory':case 'xrelated':return q||'top';
    case 'flightyear':case 'flightoffers':case 'flightdays':
      return q.toUpperCase().replace(/^([A-Z]{3})[\s→–—-]+([A-Z]{3})$/,'$1-$2');
    case 'instagram':return q.match(/\/(?:p|reels?|tv)\/([\w-]+)/)?.[1]||q;
    case 'reddit':return q.match(/(?:^|\/r\/)(\w+\/comments\/[a-z0-9]+)/i)?.[1]||q;
    case 'redditlinks':return q.replace(/^.*?r\//,'').split('/')[0];
    case 'pinterest':return q.replace(/^https:\/\/[^/]+\//,'').split('/')[0];
    case 'vimeo':return q.match(/\/(\d{5,14})(?:[/?]|$)/)?.[1]||q;
    case 'dailymotion':return q.match(/\/video\/([a-z0-9]+)/i)?.[1]||q;
    case 'ttprofile':return q.split('@').pop().split(/[/?]/)[0];
    case 'telegram':return q.replace(/^(?:https?:\/\/)?t\.me\/(?:s\/)?|^@/i,'').split(/[/?]/)[0];
    case 'bluesky':return q.replace(/^https:\/\/bsky\.app\/profile\/|^@/i,'').split(/[/?]/)[0];
    case 'bskyreplies':return q.replace(/^https:\/\/bsky\.app\/profile\//i,'').replace('/post/','/').split(/[?#]/)[0];
    case 'tiktok':return q.replace(/^https:\/\/(?:www\.)?tiktok\.com\//,'').split('?')[0];
    case 'channel':case 'comments':case 'subtitles':return q.match(/(?:[?&]v=|youtu\.be\/|\/shorts\/|\/channel\/|\/embed\/)([\w-]+)/)?.[1]||q;
    case 'taghistory':case 'tagfeed':return q.replace(/^#/,'');
    case 'playreviews':return q.match(/[?&]id=([\w.]+)/)?.[1]||q;
    case 'applereviews':return q.match(/(?:^|\/)id(\d+)/)?.[1]||q;
    case 'hncomments':return q.match(/[?&]id=(\d+)/)?.[1]||q;
    default:return q;
  }
}
export const toLines=(tool,items)=>items.map(row=>{
  if(typeof row==='string')return row;
  const text=(row.text||'').replace(/[\n\r]+/g,' ');
  if(tool==='poststats')return [row.views,row.likes,row.comments,text].join(' | ');
  if(tool==='reviewstats')return String(row.rating??'')+' | '+text;
  if(tool==='adstats')return [row.advertiser,row.format,row.cta,row.status,text].map(v=>String(v||'').replace(/[\r\n|]/g,' ')).join(' | ');
  return text;
}).join('\n');

function readRows(tool,value){
  const lines=value.split(/\r?\n/).map(x=>x.trim()).filter(Boolean);
  return lines.map(line=>{
    if(tool==='poststats'){
      const [v,l,c,...rest]=line.split('|');
      const metric=x=>/^\d+$/.test(x?.trim()||'')?Number(x.trim()):null;
      return {views:metric(v),likes:metric(l),comments:metric(c),text:rest.join('|').trim()};
    }
    if(tool==='reviewstats'){
      const [rating,...rest]=line.split('|');
      return {rating:Number(rating.trim()),text:rest.join('|').trim()};
    }
    if(tool==='adstats'){
      const [advertiser,format='',cta='',status='',...rest]=line.split('|').map(x=>x.trim());
      return {advertiser,format,cta,status,text:rest.join('|')};
    }
    return line;
  });
}
export function payload(tool,value,before){
  const body={items:readRows(tool,value)};
  if(tool==='growth')body.previous=readRows(tool,before);
  return body;
}
export function validate(body){
  for(const rows of Object.values(body)){
    if(!rows.length)throw Error(body.previous?'Заполните обе выборки.':'Добавьте хотя бы одну запись.');
    if(rows.length>500)throw Error('В выборке больше 500 записей. Сузьте выборку или разделите её на части.');
    for(const [i,row] of rows.entries()){
      if(typeof row==='object'&&'views' in row&&[row.views,row.likes,row.comments].some(v=>!Number.isSafeInteger(v)||v<0||v>1e12))
        throw Error('Строка '+(i+1)+'. Введите три целых числа от 0 до 10¹² через |, затем подпись.');
      if(typeof row==='object'&&'rating' in row&&(!Number.isInteger(row.rating)||row.rating<1||row.rating>5))throw Error('В строке '+(i+1)+' нужна оценка от 1 до 5 перед символом |.');
      if([...(row.text??row)].length>4000)throw Error('Строка '+(i+1)+' длиннее 4 000 символов. Сократите текст.');
    }
  }
  if(new Blob([JSON.stringify(body)]).size>524288)throw Error('Размер запроса больше 512 КиБ. Уменьшите выборку.');
}
