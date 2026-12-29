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
    'telegram tgsearch tgfeed tgchannels tgpost tgtop tglinks vkgroup vkposts okgroup okposts groupcompare communityfeed patreontop patreon rusearch ruchannel ruvideo rucomments channel ytsearch ytchannels ytinfo ytplaylist ytchanneltop comments subtitles ttprofile ttcompare ttfeed tiktok ttinfo instagram igprofiles igposts igpreview threads xpost fbpages brandfind brandlinks brandaudience snapprofile snapspotlight discord twitch linktree reddit redditlinks bluesky bskyfind bskyprofile bskyfeeds bskytop trends mastofind mastofeed mastodiscuss mastotags pinterest pinboards pinfeed tumblr hn'],
  ['video','Видео','#ff9887','M3 5h18v14H3z M10 9l5 3-5 3z',
    'ytsearch ytchannels ytinfo ytplaylist ytchanneltop rusearch ruchannel ruvideo rucomments channel comments subtitles vimeofeed vimeo dmsearch dmfeed dailymotion peersearch bilipopular bilivideo twitch snapspotlight tiktok ttinfo igpreview captiontext'],
  ['charts','Тренды','#64dcbb','M2 18l7-7 4 4 8-10 M14 5h7v7',
    'googletrends googlestories googlehistory googlenews ttvideos tttagrank tttags ttengagement ttcreators ttsongs ttsounds ytshorts ytshorttags ytrising ytvideos ytdaily yttrailers ytregional ytchart ytcountries xtrends xday xhistory xcompare xrelated xtags igvideos redditday redditsearch redditsubs reddittop crosscharts videomix topicmatch poststats growth flightyear flightoffers flightdays bskytrends trends mastoposts mastolinks spotifychart wikitop gittrends producthunt apprank podcasts'],
  ['talk','Комментарии','#94c4ff','M5 4h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2h-9l-5 4v-4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2 M7 9h10 M7 13h6',
    'comments rucomments bskyreplies mastodiscuss hnsearch hncomments sentiment'],
  ['reviews','Отзывы','#ffd07c','M12 2.8l2.8 5.9 6.6.9-4.8 4.7 1.2 6.5-5.8-3.1-5.8 3.1 1.2-6.5-4.8-4.7 6.6-.9Z',
    'playsearch playreviews applesearch applereviews steamsearch steamgame steamreviews reviewstats'],
  ['tags','Хештеги','#c2adff','M10 3 6 21M18 3l-4 18M4 9h17M3 15h17',
    'hashtags tagpairs taghistory tagfeed trends mastotags tttags tttagrank ytshorttags xtags growth'],
  ['ads','Реклама','#ffa4bf','M3 8h6l11-5v17L9 15H3z M9 8v7 M5 15l2 6h4l-2-6',
    'adsgoogle adslinkedin adstats'],
  ['press','Публикации','#96c0fe','M4 3h16v18H4z M8 7h8 M8 11h3v5H8z M14 11h2 M14 15h2',
    'newssearch pressfeed suggest mediumtag mediumauthor substack tumblr linktree urban wikisearch wikiimages photosearch flickr behance hn hnsearch posthours domains'],
  ['media','Медиатека','#f3abdf','M3 17h3V7H3z M10 4h3v16h-3z M16 6l3-1 3 13-3 1z',
    'imdbsearch moviedetails showsearch showepisodes letterboxd nhlgames nhlstandings podsearch episodes albums steamsearch steamgame steamreviews gamedeals'],
  ['work','Проекты и работа','#80deb9','M3 7h18v13H3z M9 7V4h6v3 M3 12h18 M12 11v3',
    'gitsearch gitreleases gitcontributors gittrends jobs companyjobs brandfind brandlinks brandaudience conferences wpmeetups wpplugins wpthemes wppatterns atlassian discord'],
  ['travel','Поездки','#76d7f0','M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0 M15 10a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
    'citysearch weather weatherdays countries postal places wikinear carmodels cartypes rates currencycalc ratehistory wpmeetups conferences airports airdistance flightyear flightoffers flightdays realty rents'],
  ['market','Цены','#f5bc76','M3 3h8l10 10-8 8L3 11z M7 7h1v1H7z',
    'products foodprices pricestats rates currencycalc ratehistory gamedeals applebooks realty rents'],
  ['design','Дизайн и сайты','#c6a9ff','M3 4h18v16H3z M3 9h18 M10 9v11 M6 6.5h1',
    'behance pinterest pinboards pinfeed photosearch flickr wikiimages wppatterns wpthemes wpplugins atlassian'],
  ['learning','Курсы и книги','#8cccf7','M2 5l10-3 10 3v14l-10 3-10-3z M12 2v20',
    'mitcourses coursera books bookeditions applebooks'],
  ['directoryTools','Справочники','#e5b3fc','M4 3h16v18H4z M8 3v18 M11 7h6 M11 11h6',
    'countries postal carmodels cartypes tasty ingredients nhlgames nhlstandings'],
  ['files','Импорт и анализ','#9fcac3','M5 3h10l4 4v14H5z M14 3v6h5 M12 11v7 M9 15l3 3 3-3','file captiontext domains posthours pricestats poststats reviewstats adstats sentiment growth topicmatch']
].map(([key,title,color,icon,keys])=>({key,title,color,icon,keys:keys.split(' ')}));

export const tones={'RuTube':'#ff9b9b','Пресса':'#ffca91','НХЛ':'#91d5ec','Coursera':'#84bdff','MIT Learn':'#fea6aa',
  'Tasty':'#78e6c6','Страны':'#c6dab2','Индексы':'#d6b7ff','Погода':'#9ddaff','Банк России':'#ffd691','NHTSA':'#f8b395',
  'VK':'#89bfff','Одноклассники':'#ffb370','VK и ОК':'#9ed0ff','Patreon':'#ffa28f','Behance':'#9eb4ff',
  'Atlassian':'#86ceff','Open Library':'#f6cf84','Apple Books':'#ffb274','Open Prices':'#a9de7a','CheapShark':'#58dec6',
  'Realtor.com':'#ff9999','Zillow':'#83c3fa','Анализ цен':'#fcce93',
  'Wikidata':'#86ddd4','Facebook':'#8cb9ff','Snapchat':'#ffe66e','Twitch':'#cbabff','Discord':'#a9b5ff','Linktree':'#8beaa2',
  'Tumblr':'#9cc8ff','Letterboxd':'#7de69e','WordPress':'#80d4f5','Confs.tech':'#ffb48c','Urban Dictionary':'#ffdf84','Bilibili':'#ffa9cb','Threads':'#ecd6f7','PeerTube':'#ffb991','Flickr':'#f9a4c6','Substack':'#ffb992',
  'Medium':'#aed9c3','Steam':'#87cafa','Apple Podcasts':'#d7a1fc','Apple Music':'#ff94a0','Кино':'#ffcd61',
  'TVmaze':'#6addbe','Jobicy':'#75dafa','Компании':'#ffc487','Города':'#9aeac4','Аэропорты':'#8abaee',
  'OpenStreetMap':'#ceeb8f','Субтитры':'#fcce93','Публикации':'#b8c2f9','Ссылки':'#ffbfa2','Telegram':'#89caff','Google':'#8bc2ff','Google Ads':'#ffce87','Google Play':'#63ddbf',
  'YouTube':'#ff968d','TikTok':'#6de9df','Bluesky':'#94baff','Mastodon':'#bfa7ff','Instagram':'#ffa6d3',
  'Reddit':'#ffad86','Pinterest':'#ff94a0','Vimeo':'#8ae2ff','Dailymotion':'#97beff','Hacker News':'#ffb380',
  'X / Twitter':'#d6dbe1','GitHub':'#bdc9ff','Spotify':'#86e39a','Википедия':'#cbd7d1','Product Hunt':'#ffa284',
  'Apple':'#e0c3ff','App Store':'#86caff','LinkedIn':'#97bfff','Сравнение':'#c3a9ff','Авиабилеты':'#75dafa','Частота тегов':'#c2adff'};
export const choiceNames={course:'Курсы',wired:'WIRED',newyorker:'The New Yorker',vogue:'Vogue',aljazeera:'Al Jazeera',dining:'NYT Food',
  carhire:'Прокат автомобилей',bicycle:'Прокат велосипедов',fuel:'Заправки',
  charge:'Зарядки для электромобилей',station:'Железнодорожные станции',ferry:'Паромные терминалы',grocery:'Супермаркеты',
  video:'Видео',podcasts:'Подкасты',games:'Игры','3d-printing':'3D-печать',comics:'Комиксы',
  javascript:'JavaScript',python:'Python',php:'PHP',general:'Разработка',data:'Данные',devops:'DevOps',
  java:'Java',ios:'iOS',android:'Android',kotlin:'Kotlin',leadership:'Управление',accessibility:'Доступность',security:'Безопасность',
  opensource:'Открытый код',dotnet:'.NET',api:'API',product:'Продукт',greenhouse:'Greenhouse',ashby:'Ashby',museum:'Музеи',sights:'Достопримечательности',
  hotel:'Гостиницы',hostel:'Хостелы',cafe:'Кафе',park:'Парки',theatre:'Театры',russian:'Русский',english:'Английский',
  german:'Немецкий',french:'Французский',spanish:'Испанский',RU:'Россия',US:'США',GB:'Великобритания',KZ:'Казахстан',DE:'Германия',FR:'Франция',ALL:'Весь мир',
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
    case 'ruchannel':return q.match(/\/(?:channel|video\/person)\/(\d+)(?:[/?#]|$)/i)?.[1]||q;
    case 'ruvideo':case 'rucomments':return (q.match(/\/(?:video|shorts|play\/embed)\/([a-f0-9]{32})(?:[/?#]|$)/i)?.[1]||q).toLowerCase();
    case 'countries':case 'rates':return q.toLowerCase()==='all'?'all':q.toUpperCase().split(/[,;\s]+/).filter(Boolean).join(',');
    case 'postal':case 'currencycalc':case 'ratehistory':return q.toUpperCase().replace(/\s+/g,' ');
    case 'carmodels':case 'cartypes':return q.replace(/\s+/g,' ');
    case 'nhlgames':case 'nhlstandings':return q.toLowerCase().replace(/^(\d\d)\.(\d\d)\.(\d{4})$/,'$3-$2-$1');
    case 'ingredients':return q.match(/\/recipe\/([a-z0-9-]+)(?:[/?#]|$)/i)?.[1]||q;
    case 'vkgroup':case 'vkposts':{
      const path=q.replace(/^vk:/i,'').replace(/^(?:https?:\/\/)?(?:(?:www|m)\.)?vk\.(?:com|ru)\//i,'');
      return path.match(/^(?:club|public|event|wall-)?(\d+)(?:_\d+)?\/?(?:[?#].*)?$/i)?.[1]||path;
    }
    case 'okgroup':case 'okposts':return q.replace(/^ok:/i,'').replace(/^(?:https?:\/\/)?(?:(?:www|m)\.)?ok\.ru\//i,'')
      .split(/[?#]/)[0].replace(/\/(?:topic|topics)\/?.*$/i,'').replace(/\/$/,'').replace(/^(\d+)$/,'group/$1');
    case 'groupcompare':case 'communityfeed':return [...new Set(q.split(/[\s,;]+/).filter(Boolean).map(part=>{
      if(/^(?:vk:|(?:https?:\/\/)?(?:(?:www|m)\.)?vk\.(?:com|ru)\/)/i.test(part))return 'vk:'+normalize('vkgroup',part);
      if(/^(?:ok:|(?:https?:\/\/)?(?:(?:www|m)\.)?ok\.ru\/)/i.test(part))return 'ok:'+normalize('okgroup',part);
      return part;
    }))].join(',');
    case 'patreon':return q.replace(/^(?:https?:\/\/)?(?:www\.)?(?:patreon\.com\/(?:c\/)?|graphtreon\.com\/creator\/)/i,'').split(/[/?#]/)[0];
    case 'bookeditions':return (q.match(/(?:^|\/works\/)(OL\d+W)(?:$|[/?#])/i)?.[1]||q).toUpperCase();
    case 'foodprices':return q.match(/\/products?\/(\d+)(?:$|[/?#])/i)?.[1]||q;
    case 'brandlinks':case 'brandaudience':return q.match(/(?:^|\/wiki\/)(Q\d+)(?:[?#/]|$)/i)?.[1]?.toUpperCase()||q;
    case 'fbpages':return [...new Set(q.split(/[\s,;]+/).filter(Boolean).map(part=>part.replace(/^(?:https?:\/\/)?(?:(?:www|m)\.)?facebook\.com\/|^@/i,'').replace(/\/?(?:[?#].*)?$/,'')))].join(',');
    case 'discord':return q.match(/^(?:https?:\/\/)?(?:www\.)?(?:discord(?:app)?\.com\/invite|discord\.gg)\/([\w-]+)/i)?.[1]||q;
    case 'snapprofile':case 'snapspotlight':return q.replace(/^(?:https?:\/\/)?(?:www\.)?snapchat\.com\/(?:add\/)?/i,'').replace(/^@/,'').split(/[/?#]/)[0];
    case 'twitch':return q.replace(/^(?:https?:\/\/)?(?:www\.)?twitch\.tv\/|^@/i,'').split(/[/?#]/)[0];
    case 'linktree':return q.replace(/^(?:https?:\/\/)?linktr\.ee\/|^@/i,'').split(/[/?#]/)[0];
    case 'tumblr':return q.match(/^(?:https?:\/\/)?([a-z0-9-]+)\.tumblr\.com(?:\/|$)/i)?.[1]?.replace(/^www$/,'')||q.replace(/^(?:https?:\/\/)?(?:www\.)?tumblr\.com\/|^@/i,'').split(/[/?#]/)[0];
    case 'letterboxd':return q.replace(/^(?:https?:\/\/)?(?:www\.)?letterboxd\.com\/|^@/i,'').split(/[/?#]/)[0];
    case 'pinterest':case 'pinfeed':case 'pinboards':{
      const path=q.replace(/^(?:https?:\/\/)?(?:[a-z]{2,3}\.)?pinterest\.(?:com\.au|co\.uk|com|ru|fr|de|ca|it|es)\/|^@/i,'')
        .split(/[?#]/)[0].replace(/\/$|\.rss$/i,'');
      if(/^(?:ideas|pin|search|explore|today|settings|login|business)(?:\/|$)/i.test(path))return '';
      try{
        const id=decodeURIComponent(path);
        return tool==='pinfeed'?id:id.replace(/\/(?:_created|_saved|feed)$/i,'');
      }catch{return ''}
    }
    case 'wikiimages':{
      const title=q.match(/^https?:\/\/(?:ru|en|de|fr|es)\.(?:m\.)?wikipedia\.org\/wiki\/([^?#]+)/i)?.[1];
      try{return title?decodeURIComponent(title).replaceAll('_',' '):q}catch{return q}
    }
    case 'bilivideo':return q.match(/(?:^|\/video\/)(BV[\da-zA-Z]{10})(?:[/?#]|$)/)?.[1]||q;
    case 'tgfeed':case 'tgchannels':case 'igprofiles':case 'ttcompare':{
      const single={tgfeed:'telegram',tgchannels:'telegram',igprofiles:'igposts',ttcompare:'ttprofile'}[tool];
      return [...new Set(q.split(/[\s,;]+/).filter(Boolean).map(part=>normalize(single,part)))].join(',');
    }
    case 'tgpost':return q.replace(/^(?:https?:\/\/)?(?:www\.)?(?:t\.me|telegram\.me)\/(?:s\/)?|^@/i,'').split(/[?#]/)[0].replace(/\/$/,'');
    case 'threads':case 'igposts':return q.replace(/^(?:https?:\/\/)?(?:(?:www|m)\.)?(?:instagram\.com|threads\.(?:net|com))\//i,'').replace(/^@/,'').split(/[/?#]/)[0];
    case 'xpost':return q.replace(/^(?:https?:\/\/)?(?:(?:www|mobile)\.)?(?:x|twitter)\.com\/|^@/i,'').match(/^[\w]+\/status\/\d+/)?.[0]||q;
    case 'ytplaylist':return q.match(/[?&]list=([\w-]+)/)?.[1]||q;
    case 'mastofeed':return q.match(/^https:\/\/mastodon\.social\/@([^/?#]+)/i)?.[1]||q.replace(/^@/,'');
    case 'mastodiscuss':return q.match(/^https:\/\/mastodon\.social\/@[^/?#]+\/(\d+)/i)?.[1]||q;
    case 'gitreleases':case 'gitcontributors':return q.replace(/^https:\/\/github\.com\//i,'').split(/[?#]/)[0].split('/').slice(0,2).join('/').replace(/\.git$/,'');
    case 'mediumtag':return q.replace(/^https:\/\/medium\.com\/tag\/|^#/i,'').split(/[/?#]/)[0];
    case 'mediumauthor':return q.replace(/^https:\/\/medium\.com\/@?|^@/i,'').split(/[/?#]/)[0];
    case 'substack':return q.match(/^(?:https:\/\/)?([a-z0-9-]+)\.substack\.com/i)?.[1]||q;
    case 'vimeofeed':return q.replace(/^https:\/\/(?:www\.)?vimeo\.com\/channels\//i,'').split(/[/?#]/)[0];
    case 'dmfeed':return q.replace(/^https:\/\/(?:www\.)?dailymotion\.com\//i,'').split(/[/?#]/)[0];
    case 'companyjobs':return q.match(/^https:\/\/(?:jobs\.ashbyhq\.com|(?:job-)?boards(?:\.eu)?\.greenhouse\.io)\/([\w-]+)/i)?.[1]||q;
    case 'steamgame':case 'steamreviews':return q.match(/\/app\/(\d+)/)?.[1]||q;
    case 'episodes':return q.match(/\/id(\d+)/)?.[1]||q;
    case 'moviedetails':return q.match(/\/title\/(tt\d+)/i)?.[1]||q;
    case 'showepisodes':return q.match(/\/shows\/(\d+)/i)?.[1]||q;
    case 'places':case 'wikinear':case 'airports':return q.replace(/\s*,\s*/,',');
    case 'redditday':return q||'latest';
    case 'xhistory':case 'xrelated':return q||'top';
    case 'airdistance':case 'flightyear':case 'flightoffers':case 'flightdays':
      return q.toUpperCase().replace(/^([A-Z]{3})[\s→–—-]+([A-Z]{3})$/,'$1-$2');
    case 'igpreview':case 'instagram':return q.match(/\/(?:p|reels?|tv)\/([\w-]+)/)?.[1]||q;
    case 'reddit':return q.match(/(?:^|\/r\/)(\w+\/comments\/[a-z0-9]+)/i)?.[1]||q;
    case 'redditlinks':return q.replace(/^(?:(?:https?:\/\/)?(?:(?:www|old)\.)?reddit\.com)?\/?r\//i,'').split(/[/?#]/)[0];
    case 'vimeo':return q.match(/\/(\d{5,14})(?:[/?]|$)/)?.[1]||q;
    case 'dailymotion':return q.match(/(?:\/video\/|^https?:\/\/dai\.ly\/)([a-z0-9]+)/i)?.[1]||q;
    case 'ttprofile':return q.replace(/^(?:https?:\/\/)?(?:(?:www|m)\.)?tiktok\.com\/@|^@/i,'').replace(/^(?:([\w.]+))(?:[/?#].*)?$/,'$1');
    case 'tgsearch':case 'tgtop':case 'tglinks':case 'telegram':return q.replace(/^(?:https?:\/\/)?(?:www\.)?(?:t\.me|telegram\.me)\/(?:s\/)?|^@/i,'').split(/[/?#]/)[0];
    case 'bskyprofile':case 'bskyfeeds':case 'bskytop':case 'bluesky':return q.replace(/^https:\/\/bsky\.app\/profile\/|^@/i,'').split(/[/?]/)[0];
    case 'bskyreplies':return q.replace(/^https:\/\/bsky\.app\/profile\//i,'').replace('/post/','/').split(/[?#]/)[0];
    case 'ttinfo':case 'tiktok':return q.replace(/^(?:https?:\/\/)?(?:(?:www|m)\.)?tiktok\.com\//i,'').split(/[?#]/)[0].replace(/\/$/,'');
    case 'ytchanneltop':case 'channel':return q.match(/\/channel\/(UC[\w-]{22})(?:[/?#]|$)/)?.[1]||q;
    case 'ytinfo':case 'comments':case 'subtitles':return q.match(/(?:[?&]v=|youtu\.be\/|\/(?:shorts|embed|live)\/)([\w-]{11})(?:[/?&#]|$)/)?.[1]||q;
    case 'mastotags':case 'flickr':case 'taghistory':case 'tagfeed':return q.replace(/^#/,'');
    case 'playreviews':return q.match(/[?&]id=([\w.]+)/)?.[1]||q;
    case 'applereviews':return q.match(/(?:^|\/)id(\d+)/)?.[1]||q;
    case 'hncomments':return q.match(/[?&]id=(\d+)/)?.[1]||q;
    default:return q;
  }
}
export const toLines=(tool,items)=>items.map(row=>{
  if(typeof row==='string')return row;
  const text=(row.text||'').replace(/[\n\r]+/g,' ');
  if(tool==='pricestats')return [row.barcode,row.currency,row.amount,...(row.countryCode?[row.countryCode]:[])].join(' | ');
  if(tool==='posthours')return [row.date,row.views??row.views_count??''].join(' | ');
  if(tool==='poststats')return [row.views,row.likes,row.comments,text].join(' | ');
  if(tool==='reviewstats')return String(row.rating??'')+' | '+text;
  if(tool==='adstats')return [row.advertiser,row.format,row.cta,row.status,text].map(v=>String(v||'').replace(/[\r\n|]/g,' ')).join(' | ');
  return text;
}).join('\n');

function readRows(tool,value){
  const lines=value.split(/\r?\n/).map(x=>x.trim()).filter(Boolean);
  return lines.map(line=>{
    if(tool==='pricestats'){
      const [barcode,currency='',price='',code='',...rest]=line.split(/[|\t]/).map(s=>s.trim());
      const amount=!rest.length&&/^\d+(?:[.,]\d+)?$/.test(price)?Number(price.replace(',','.')):NaN;
      return {barcode,currency:currency.toUpperCase(),amount,countryCode:code.toUpperCase()};
    }
    if(tool==='posthours'){
      const [date,views='',...rest]=line.split(/[|\t]/).map(s=>s.trim());
      return {date,views:rest.length||views&&!/^\d+$/.test(views)?NaN:views?Number(views):null};
    }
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
  if(tool==='captiontext'){
    const text=value.replace(/^\uFEFF/,'').trimStart();
    return {format:/^WEBVTT(?:\s|$)/.test(text)?'vtt':'srt',text};
  }
  const body={items:readRows(tool,value)};
  if(tool==='growth')body.previous=readRows(tool,before);
  return body;
}
export function validate(body){
  if(new Blob([JSON.stringify(body)]).size>524288)throw Error('Размер запроса больше 512 КиБ. Уменьшите выборку.');
  if(body.format){
    if(!body.text.includes('-->'))throw Error('Вставьте текст SRT или WebVTT с таймкодами.');
    return;
  }
  for(const rows of Object.values(body)){
    if(!rows.length)throw Error(body.previous?'Заполните обе выборки.':'Добавьте хотя бы одну запись.');
    if(rows.length>500)throw Error('В выборке больше 500 записей. Сузьте выборку или разделите её на части.');
    for(const [i,row] of rows.entries()){
      if(typeof row==='object'&&'barcode' in row){
        if(!/^\d{4,24}$/.test(row.barcode)||!/^[A-Z]{3}$/.test(row.currency)||!Number.isFinite(row.amount)||row.amount<0||row.amount>1e9||
           (row.countryCode&&!/^[A-Z]{2}$/.test(row.countryCode)))
          throw Error('Строка '+(i+1)+'. Проверьте штрихкод, валюту и цену. Пример 0123456789012 | EUR | 3,50 | FR. Страну можно пропустить.');
        continue;
      }
      if(typeof row==='object'&&'date' in row){
        if(!/T\d{2}:\d\d(?::\d\d(?:\.\d+)?)?(?:Z|[+-]\d\d:\d\d)$/.test(row.date)||!Number.isFinite(Date.parse(row.date))||
          (row.views!==null&&(!Number.isSafeInteger(row.views)||row.views<0||row.views>1e12)))
          throw Error('Строка '+(i+1)+'. Укажите дату с часовым поясом и целое число просмотров через |. Просмотры можно пропустить.');
        continue;
      }
      if(typeof row==='object'&&'views' in row&&[row.views,row.likes,row.comments].some(v=>!Number.isSafeInteger(v)||v<0||v>1e12))
        throw Error('Строка '+(i+1)+'. Введите три целых числа от 0 до 10¹² через |, затем подпись.');
      if(typeof row==='object'&&'rating' in row&&(!Number.isInteger(row.rating)||row.rating<1||row.rating>5))throw Error('В строке '+(i+1)+' нужна оценка от 1 до 5 перед символом |.');
      if([...(row.text??row)].length>4000)throw Error('Строка '+(i+1)+' длиннее 4 000 символов. Сократите текст.');
    }
  }
}
