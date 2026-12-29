import {$,el,button,link,clipboard,choiceName} from './model.js?v=29r';

import {calendarText} from './calendar.js?v=29r';
import {nextSteps,timecode,subtitleText,downloadText} from './next.js?v=29r';
import {drawTimeline} from './timeline.js?v=29r';

const labels={
  videoKey:'ID ролика',commentId:'ID комментария',pinned:'Закреплён',courseType:'Вид материала',subjects:'Темы',recipeKey:'Код рецепта',
  prepMin:'Подготовка, мин',cookMin:'Готовка, мин',totalMin:'Всего, мин',recipe:'Блюдо',portions:'Порции',
  awayCode:'Гости',homeCode:'Хозяева',awayScore:'Голы гостей',homeScore:'Голы хозяев',arena:'Арена',matchState:'Статус',teamCode:'Клуб',
  conference:'Конференция',games:'Матчи',wins:'Победы',losses:'Поражения',otl:'После основного времени, поражения',points:'Очки',
  capital:'Столица',iso3:'ISO 3',postalCode:'Почтовый индекс',regionName:'Регион',forecastDay:'День',forecastPoints:'Замеров',
  issuedAt:'Прогноз обновлён',credit:'Данные',licenseUrl:'Лицензия',localStamp:'Время в городе',temperature:'Температура, °C',
  windMps:'Ветер, м/с',humidityPct:'Влажность, %',cloudPct:'Облачность, %',rainMm:'Осадки, мм/ч',coldest:'Мин., °C',warmest:'Макс., °C',
  windMax:'Макс. ветер, м/с',nominal:'Номинал',nominalRub:'За номинал, ₽',unitRub:'За единицу, ₽',rate:'Курс',baseAmount:'Сумма',
  baseCurrency:'Из валюты',converted:'Результат',modelId:'ID модели',makeId:'ID марки',vehicleTypeId:'ID типа',
  groupId:'ID группы',memberLabel:'На странице',rounded:'Счётчик округлён',postKey:'ID поста',timeLabel:'Время на странице',
  network:'Сеть',avgReactions:'Лайков на пост',target:'Код группы',paidMembers:'Платные подписки',totalMembers:'Всего подписок',
  blocks:'Блоки',widthPx:'Ширина, px',heightPx:'Высота, px',installs:'Установки',ratingPct:'Рейтинг, %',voteCount:'Число оценок',preview:'Предпросмотр',
  testedVersion:'Проверен до версии',editions:'Издания',workId:'ID книги',releaseLabel:'Дата выпуска',isbn:'ISBN',pages:'Страниц',
  amount:'Цена',brand:'Марка',pack:'Упаковка',barcode:'Штрихкод',observations:'Наблюдения',stores:'Магазинов',shop:'Магазин',
  discount:'По скидке',regularUsd:'Без скидки, $',discountPct:'Скидка, %',period:'Месяц',askingUsd:'Медианная цена, $',
  listingCount:'Активные объявления',newListings:'Новые объявления',daysMarket:'Дней в продаже',qualityFlag:'Флаг качества',
  rentUsd:'Аренда, $',priorRentUsd:'Годом ранее, $',minPrice:'Минимум',medianPrice:'Медиана',maxPrice:'Максимум',
  entityId:'Код Wikidata',observedOn:'Дата замера',provider:'Источник карточки',recordUrl:'Данные',talking:'Обсуждают',members:'Участников, ≈',onlineMembers:'Онлайн, ≈',live:'В эфире',uptimeSec:'В эфире, с',
  board:'Доска',pinsLabel:'Пины',filmRating:'Оценка из 5',watched:'Дата просмотра',meaning:'Значение',usage:'Пример',dislikes:'Голоса против',
  startDay:'Начало',endDay:'Окончание',endDate:'Окончание',languages:'Языки',online:'Онлайн',cfpEnd:'Приём докладов до',cfpUrl:'Подать доклад',
  photos:'Фото',linkCount:'Ссылки',medianViews:'Медиана просмотров',domain:'Домен',postUrl:'Запись',channelId:'ID канала',
  followersLabel:'Подписчики',postsLabel:'Публикации',bio:'Описание',lengthSec:'Длина, с',category:'Категория',
  saves:'Сохранения',tags:'Теги',sampleSize:'В выборке',fanRate:'Реакции, % от подписчиков',place:'Место',posted:'Дата',
  following:'Подписки',interactions:'Реакции',lastPost:'Последний пост',statusId:'ID поста',forks:'Форки',
  files:'Файлы',downloads:'Загрузки',contributions:'Вклад',words:'Слов',company:'Компания',region:'Регион',
  expires:'До',city:'Город',department:'Отдел',metascore:'Metacritic',systems:'Платформы',studio:'Студия',
  released:'Выход',recommendations:'Рекомендации',verdict:'Вердикт',playHours:'В игре, ч',collectionId:'ID подборки',
  tracks:'Записей',show:'Подкаст',imdbId:'ID IMDb',year:'Год',cast:'В ролях',director:'Режиссёр',countryName:'Страна',
  showId:'ID сериала',season:'Сезон',episode:'Серия',minutes:'Минут',cityId:'ID города',countryCode:'Страна',
  lat:'Широта',lon:'Долгота',timezone:'Часовой пояс',iata:'IATA',icao:'ICAO',distanceKm:'Км',center:'Откуда',
  origin:'Вылет',destination:'Прилёт',originZone:'Часовой пояс вылета',destinationZone:'Часовой пояс прилёта',
  firstUrl:'Аэропорт вылета',address:'Адрес',website:'Сайт',startMs:'Начало',endMs:'Конец',views_approximate:'Округлено',
  platform:'Площадка',snapshot:'Дата рейтинга',engagement:'Вовлечённость, %',shareRate:'Репосты, %',
  duration:'Длина',viewsPerHour:'Просм./ч',dailyViews:'За сутки',sourceRank:'В исходном топе',topic:'Запрос',
  rankA:'Место 1',rankB:'Место 2',difference:'Разница',timeA:'Время 1',timeB:'Время 2',together:'Вместе',observed:'Срезы темы',
  trendScore:'Баллы',appearances:'Срезов в топе',peak:'Лучшее место',latestRank:'Сейчас',maxPosts:'Пик постов',
  firstSeen:'Первый срез',lastSeen:'Последний срез',position:'Место',fourHoursAgo:'4 ч назад',queriesMin:'Запросов от',
  month:'Месяц',returnDate:'Обратно',price:'Цена',currency:'Валюта',changePct:'За месяц, %',route:'Маршрут',
  partner:'Второй тег',overlap:'Совпадение, %',other:'Сходный заголовок',similarity:'Сходство, %',rowIds:'Строки',
  rowNumber:'Строка',compared:'Проверено',grouped:'В группах',groups:'Групп',tags:'Разных тегов',pairs:'Разных пар',
  clipped:'Свыше 24 тегов',weightedER:'Общая доля, %',measured:'С просмотрами',totalViews:'Всего просмотров',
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
const names={
  rusearch:'Видео',ruvideo:'Видео',ruchannel:'Видео',rucomments:'Комментарий',pressfeed:'Заголовок',nhlgames:'Гости и хозяева',
  nhlstandings:'Команда',coursera:'Курс',mitcourses:'Название',tasty:'Блюдо',ingredients:'Ингредиент',countries:'Страна',postal:'Место',
  weather:'Город',weatherdays:'Город',rates:'Валюта',ratehistory:'Валюта',currencycalc:'Обмен',carmodels:'Модель',cartypes:'Тип транспорта',
  vkgroup:'Сообщество',okgroup:'Группа',vkposts:'Пост',okposts:'Пост',groupcompare:'Сообщество',communityfeed:'Пост',
  patreon:'Автор',patreontop:'Автор',behance:'Проект',wppatterns:'Шаблон',wpplugins:'Плагин',wpthemes:'Тема',atlassian:'Приложение',
  books:'Книга',bookeditions:'Издание',applebooks:'Книга',products:'Товар',foodprices:'Товар',gamedeals:'Игра',
  realty:'Агломерация',rents:'Агломерация',pricestats:'Штрихкод',
  brandfind:'Название',brandlinks:'Площадка',brandaudience:'Площадка',fbpages:'Страница',snapprofile:'Имя профиля',snapspotlight:'Видео',discord:'Сервер',twitch:'Название эфира',linktree:'Подпись ссылки',
  pinboards:'Название доски',pinfeed:'Описание пина',tumblr:'Публикация',letterboxd:'Фильм или запись',bilipopular:'Видео',bilivideo:'Видео',
  urban:'Слово',wpmeetups:'Встреча',conferences:'Конференция',
  tgsearch:'Пост',tgchannels:'Канал',tgpost:'Пост',tgtop:'Пост',tgfeed:'Пост',tglinks:'Текст ссылки',
  ytsearch:'Видео',ytinfo:'Видео',ytchannels:'Канал',ytplaylist:'Видео',ytchanneltop:'Видео',dmfeed:'Видео',dmsearch:'Видео',
  vimeofeed:'Видео',peersearch:'Видео',ttcompare:'Имя',ttinfo:'Описание',threads:'Имя',igprofiles:'Имя',igposts:'Подпись',
  bskyfind:'Имя',bskyprofile:'Имя',bskyfeeds:'Лента',mastofind:'Имя',mastotags:'Тег',gitsearch:'Проект',
  gitreleases:'Релиз',gitcontributors:'Участник',newssearch:'Заголовок',suggest:'Подсказка',mediumtag:'Статья',
  mediumauthor:'Статья',substack:'Заголовок',wikisearch:'Статья',wikiimages:'Иллюстрация',photosearch:'Фото',pinterest:'Описание пина',flickr:'Фото',jobs:'Вакансия',companyjobs:'Вакансия',
  steamsearch:'Игра',steamgame:'Игра',steamreviews:'Отзыв',podsearch:'Подкаст',episodes:'Эпизод',albums:'Альбом',
  imdbsearch:'Название',moviedetails:'Название',showsearch:'Сериал',showepisodes:'Название',citysearch:'Город',
  airports:'Аэропорт',airdistance:'Маршрут',places:'Название',wikinear:'Статья',captiontext:'Реплика',
  domains:'Домен',posthours:'Час UTC',
  ttvideos:'Ролик',igvideos:'Публикация',ytvideos:'Видео',videomix:'Видео',ytshorts:'Shorts',ytrising:'Канал',yttrailers:'Трейлер',
  tttagrank:'Хештег',ytshorttags:'Хештег',ytdaily:'Видео',xtags:'Хештег',xday:'Тема',xhistory:'Тема',xcompare:'Тема',xrelated:'Тема рядом',
  googlehistory:'Запрос',googlestories:'Заголовок',crosscharts:'Тема или видео',redditday:'Заголовок',redditsearch:'Заголовок',
  redditsubs:'Лидер сообщества',flightyear:'Маршрут',flightdays:'Рейс',flightoffers:'Билет',topicmatch:'Заголовок',
  tagpairs:'Первый тег',poststats:'Публикация',googletrends:'Запрос',tttags:'Хештег',ttsongs:'Песня',ttsounds:'Звук',xtrends:'Тема',
  ytregional:'Видео',ytchart:'Видео',ytcountries:'Видео',spotifychart:'Трек',wikitop:'Статья',bskytrends:'Тема',
  playsearch:'Приложение',applesearch:'Приложение',applereviews:'Отзыв',playreviews:'Отзыв',apprank:'Приложение',podcasts:'Подкаст',googlenews:'Заголовок',
  taghistory:'Тег',hashtags:'Тег',growth:'Слово или тег',adstats:'Значение'};
const enumText={featured:'На странице',recent:'Новые',warming:'Набирает',hot:'В пике',cooling:'Спадает',stable:'Стабильно',unknown:'Неизвестно',
  positive:'Позитивный',negative:'Негативный',neutral:'Нейтральный',active:'Активно',inactive:'Завершено',
  image:'Изображение',video:'Видео',text:'Текст',carousel:'Карусель',advertiser:'Рекламодатель',format:'Формат',
  cta:'Призыв',status:'Статус',NEW:'Новое',RE:'Возврат','ru-rules':'Правила RU',vader:'VADER'};
const units=new Intl.NumberFormat('ru-RU',{maximumFractionDigits:10});
const currencyFields=new Set(['baseAmount','unitRub','nominalRub','rate','converted']);
const gameState={FUT:'Предстоит',PRE:'До начала',LIVE:'Идёт матч',FINAL:'Завершён',OFF:'Завершён',CRIT:'Концовка',OVER:'Завершён'};
const fmt=new Intl.NumberFormat('ru-RU',{maximumFractionDigits:3});
const dateFmt=new Intl.DateTimeFormat('ru-RU',{dateStyle:'short',timeStyle:'short'});
const collator=new Intl.Collator('ru',{numeric:true});
const indicatorKeys=['talking','filmRating','onlineMembers','members','uptimeSec','dislikes','position','price','comments','appearances','peak','dailyViews','viewsPerHour','engagement','changePct','overlap','similarity','shareRate','rank','rating','posts','views_count','likes','views','followers','stars','streams','share','delta','count','score','occurrences','daily'];
const columnLabel=(tool,key)=>{
  if(key==='text')return names[tool]||labels.text;
  if(key==='provider'&&['coursera','mitcourses'].includes(tool))return 'Организатор';
  if(key==='date'&&tool==='nhlgames')return 'Начало матча';
  if(key==='date'&&tool==='weather')return 'Ваше время';
  if(key==='observedOn'&&['rates','ratehistory','currencycalc'].includes(tool))return 'Действует с';
  if(key==='currency'&&['rates','ratehistory'].includes(tool))return 'Код';
  if(key==='currency'&&tool==='currencycalc')return 'В валюту';
  if(key==='publisher'&&tool==='pressfeed')return 'Издание';
  if(key==='members'&&tool!=='discord')return 'Подписчики';
  if(key==='observed'&&tool==='groupcompare')return 'Посты с числом лайков';
  if(key==='author'&&tool==='communityfeed')return 'Сообщество';
  if(key==='author'&&['patreon','patreontop'].includes(tool))return 'Псевдоним';
  if(key==='date'&&tool==='gamedeals')return 'Цена обновлена';
  if(key==='changePct'&&['rents','realty'].includes(tool))return 'За год, %';
  if(key==='score'&&['atlassian','applebooks'].includes(tool))return 'Рейтинг';
  if(key==='blocks'&&tool==='wppatterns')return 'Блоки';
  if(key==='author'&&['brandlinks','brandaudience'].includes(tool))return 'Аккаунт';
  if(key==='date'&&tool==='snapprofile')return 'Обновлено';
  if(key==='date'&&tool==='wpmeetups')return 'Начало';
  if(key==='images'&&tool==='pinboards')return 'Обложки';
  if(key==='likes'&&tool==='urban')return 'Голоса за';
  if(key==='stars'&&tool==='gitsearch')return 'Звёзды';
  if(key==='avgViews'&&tool!=='ttcreators'&&tool!=='ttengagement')return 'Средние просмотры';
  if(key==='avgLikes'&&tool==='ttcompare')return 'Лайков на видео';
  if(key==='tracks')return tool==='albums'?'Треков':'Выпусков';
  if(key==='score'&&['moviedetails','showsearch','showepisodes'].includes(tool))return 'Рейтинг';
  if(key==='url'&&tool==='airdistance')return 'Аэропорт прилёта';
  return labels[key]||key;
};
const columns={
  date:['date','datetime','date_iso','дата','дата публикации','время','timestamp'],
  views:['views','просмотры','views_count','просмотров'],likes:['likes','лайки','лайков'],comments:['comments','комментарии','комментариев'],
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
  // Вне интерфейса названия городов должны оставаться рядом с колонками rankA и rankB.
  if(tool==='xcompare')items=items.map(row=>({regionA:data.q,regionB:data.country,...row}));
  // Сохраняем ссылку на поставщика и в выгрузке с отфильтрованными строками.
  if(data.source&&['patreontop','patreon','foodprices','products','realty','rents','gamedeals'].includes(tool))
    items=items.map(row=>({...row,source:data.source}));
  const blob=asCSV?'\ufeff'+Papa.unparse(items,{delimiter:';',escapeFormulae:/^[\s]*[=+\-@\t\r]/}):
    JSON.stringify(data.summary?{...data,items,exportedCount:items.length}:items,null,2);
  downloadText(tool+(asCSV?'.csv':'.json'),blob,asCSV?'text/csv':'application/json');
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
  if(tool==='tagpairs'&&data.summary.pairs>500)el('small',topics,'Показаны 500 самых частых пар.');
  if(['ttvideos','tttagrank','ttengagement','igvideos','ytvideos','videomix','ytshorts','ytrising'].includes(tool))
    el('small',topics,'Показатели в источнике могут быть округлены. Если значения нет, в таблице стоит прочерк.');
  if(tool==='poststats'&&data.summary.measured<data.summary.total)
    el('small',topics,'Посты без просмотров показаны в конце и исключены из общей доли.');
  if(tool==='ttcreators'||tool==='ttengagement')el('small',topics,'¹ В среднем на ролик.');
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
function cell(td,tool,key,row,review,country,drill){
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
    for(const [i,url] of value.entries()){
      const caption='Фото '+(i+1);
      const anchor=link(td,caption+' ',url);
      if(!anchor||!['photosearch','wikiimages','flickr','pinfeed','pinterest','pinboards'].includes(tool))continue;
      if(!/^(?:live\.staticflickr\.com|(?:thumb|upload)\.wikimedia\.org|i\.pinimg\.com)$/.test(anchor.hostname))continue;
      const image=document.createElement('img');
      image.alt=caption;
      image.className='photo-preview';
      image.loading='lazy';
      image.referrerPolicy='no-referrer';
      image.addEventListener('error',()=>{anchor.textContent=caption+' '},{once:true});
      image.src=url;
      anchor.replaceChildren(image);
    }
    return;
  }
  if(['url','website','firstUrl','postUrl','cfpUrl','recordUrl','preview','licenseUrl'].includes(key)){
    if(!link(td,key==='postUrl'?'К посту ↗':'Открыть ↗',value))td.textContent=String(value);
    return;
  }
  if(key==='startMs'||key==='endMs'){td.textContent=timecode(value);return}
  if(['lat','lon','year','cityId','showId','groupId','id','makeId','modelId','vehicleTypeId'].includes(key)){td.textContent=String(value);return}
  if(key==='countryCode'){td.textContent=tool==='countries'?value:choiceName(value);return}
  if(tool==='countries'&&key==='text'){td.textContent=choiceName(row.countryCode)||value;return}
  if(key==='localStamp'){td.textContent=value.slice(0,10).split('-').reverse().join('.')+' '+value.slice(11,16);return}
  if(key==='matchState'){td.textContent=gameState[value]||value;return}
  if(key==='conference'){td.textContent=({Western:'Запад',Eastern:'Восток'})[value]||value;return}
  if(key==='courseType'&&tool==='mitcourses'){td.textContent=({course:'Курс',video:'Видео',program:'Программа',podcast:'Подкаст',book:'Книга'})[value]||value;return}
  if(currencyFields.has(key)){td.textContent=units.format(value);return}
  if(key==='appId'&&['apprank','playsearch','applesearch'].includes(tool)&&country!=='FR'){
    const b=button(td,'Отзывы ↗',()=>review(value,country));
    b.className='quiet';el('small',td,value);return;
  }
  if(key==='text'&&['xtrends','xday'].includes(tool)){
    const b=button(td,value,()=>drill(value,country));
    b.className='quiet inspect-topic';
    b.title='Открыть историю позиций';
    b.setAttribute('aria-label','История позиций для '+value);
    return;
  }
  if(['startDay','endDay','cfpEnd','watched','observedOn','forecastDay'].includes(key)){
    td.textContent=String(value).split('-').reverse().join('.');
    return;
  }
  if(['bio','cast','tags','address','meaning','usage'].includes(key)||key==='text'||key==='other'||key==='rowIds'||key==='news'||key==='highlights'||key==='story'){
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
  if(['endDate','date','returnDate','snapshot','lastSeen','firstSeen','started','expires','lastPost','issuedAt'].includes(key))display=niceDate(value);
  if(key==='month'||key==='period')display=value.split('-').reverse().join('.');
  if(key==='changePct'&&value>0)display='+'+display;
  if(['tone','group','stage','move','status','format','model','selection'].includes(key)&&Object.hasOwn(enumText,value))display=enumText[value];
  if(key==='tone')td.dataset.kind=value;
  if(['delta','movement','streamChange','difference'].includes(key)&&Number.isFinite(value)&&value!==0){
    td.dataset.kind=value>0?'positive':'negative';
    if(value>0)display='+'+display;
  }
  if(key==='share'&&Number.isFinite(value)){
    td.classList.add('share');
    td.style.setProperty('--share',Math.min(100,Math.max(0,value))+'%');
  }
  if(key==='members'&&row.rounded)display='≈ '+display;
  if(key==='views_count'&&row.views_approximate)display='≈ '+display;
  td.textContent=display;
}

// На телефоне показываем основное значение, остальные поля доступны без горизонтальной прокрутки.
const primaryValues={
  rusearch:'views',ruchannel:'views',ruvideo:'views',rucomments:'likes',tasty:'totalMin',countries:'currency',
  nhlgames:'matchState',nhlstandings:'points',postal:'postalCode',weather:'temperature',weatherdays:'warmest',
  rates:'unitRub',ratehistory:'unitRub',currencycalc:'converted',carmodels:'year',
  vkgroup:'members',okgroup:'members',vkposts:'likes',okposts:'likes',groupcompare:'members',communityfeed:'likes',
  patreontop:'paidMembers',patreon:'paidMembers',wppatterns:'widthPx',wpplugins:'installs',wpthemes:'installs',atlassian:'installs',
  books:'editions',bookeditions:'pages',applebooks:'amount',products:'observations',foodprices:'amount',gamedeals:'amount',
  realty:'askingUsd',rents:'rentUsd',pricestats:'medianPrice',
  brandaudience:'followers',fbpages:'followers',snapprofile:'followers',snapspotlight:'views',discord:'members',twitch:'live',pinboards:'pinsLabel',
  letterboxd:'filmRating',bilivideo:'views',bilipopular:'views',urban:'likes',conferences:'startDay',
  tgsearch:'views_count',tgfeed:'views_count',tgchannels:'followers',tgpost:'views_count',tgtop:'views_count',tglinks:'domain',
  ytsearch:'views',ytchannels:'followersLabel',ytinfo:'views',ytplaylist:'views',ytchanneltop:'views',ttinfo:'views',ttcompare:'followers',
  igprofiles:'followers',igposts:'likes',threads:'followersLabel',dmsearch:'views',peersearch:'views',bskyprofile:'followers',
  bskytop:'interactions',bskyfeeds:'likes',mastofind:'followers',mastofeed:'replies',mastotags:'posts',gitsearch:'stars',
  gitreleases:'downloads',gitcontributors:'contributions',jobs:'company',companyjobs:'city',steamsearch:'metascore',
  steamgame:'metascore',steamreviews:'verdict',podsearch:'tracks',albums:'tracks',imdbsearch:'year',moviedetails:'score',
  showsearch:'score',showepisodes:'episode',citysearch:'countryCode',airports:'iata',airdistance:'distanceKm',
  places:'distanceKm',wikinear:'distanceKm',captiontext:'startMs',domains:'posts',posthours:'posts',
  ttvideos:'views',igvideos:'views',ytvideos:'views',videomix:'views',tttagrank:'videos',ttengagement:'engagement',
  ytshorts:'views',ytshorttags:'videos',ytrising:'viewsPerHour',ytdaily:'dailyViews',yttrailers:'viewsPerHour',
  xday:'appearances',xhistory:'position',xrelated:'overlap',xcompare:'difference',xtags:'trendScore',googlehistory:'queriesMin',googlestories:'traffic',
  crosscharts:'platform',redditday:'score',redditsearch:'score',redditsubs:'posts',flightyear:'price',flightoffers:'price',
  flightdays:'price',topicmatch:'count',tagpairs:'count',poststats:'engagement',
  googletrends:'traffic',tttags:'growth',ttsongs:'daily',ttsounds:'daily',ttcreators:'followers',
  xtrends:'posts',ytchart:'views',ytcountries:'countries',ytregional:'move',spotifychart:'streams',
  bskytrends:'posts',wikitop:'views',gittrends:'stars',taghistory:'posts',trends:'posts',telegram:'views_count',
  channel:'views',comments:'votes',ttprofile:'followers',ttfeed:'views',hn:'votes',mastolinks:'posts',
  playreviews:'rating',applereviews:'rating',sentiment:'tone',hashtags:'count',growth:'delta',
  reviewstats:'share',adstats:'count',adsgoogle:'format',adslinkedin:'format'
};
function compactRow(parent,row,tool,keys,review,country,position,drill,follow){
  const primary=tool==='reviewstats'?'rating':['taghistory','xhistory','flightdays'].includes(tool)?'date':
    tool==='flightyear'?'month':tool==='redditsubs'?'community':
    ['ttcreators','ttprofile','ttengagement'].includes(tool)?'author':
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
  if(tool==='countries')name=choiceName(row.countryCode)||name;
  if(tool==='weather')name=row.localStamp.slice(0,10).split('-').reverse().join('.')+' '+row.localStamp.slice(11,16);
  if(tool==='weatherdays')name=niceDate(row.forecastDay);
  if(tool==='rates')name=row.currency+' · '+row.text;
  if(tool==='ratehistory')name=niceDate(row.observedOn);
  if(tool==='nhlgames'&&row.awayScore!=null&&row.homeScore!=null)name=row.awayCode+' '+row.awayScore+' : '+row.homeScore+' '+row.homeCode;
  if(tool==='tagpairs')name=row.text+' · '+row.partner;
  if(primary==='month')name=name.split('-').reverse().join('.');
  if(tool==='videomix')name=row.platform+' · '+name;
  if(tool==='xhistory'&&row.position==null)el('small',content,'Вне топа');
  if(primary==='rating')name='Оценка '+name;
  if(tool==='adstats')name=(enumText[row.group]||row.group)+' · '+name;
  el('b',content,name);
  if(tool==='tgfeed')el('small',content,'@'+row.author);
  if(tool==='communityfeed')el('small',content,[row.author,row.timeLabel].filter(Boolean).join(' · '));
  if(tool==='foodprices')el('small',content,[row.shop,row.city,row.observedOn].filter(Boolean).join(' · '));
  if(tool==='pricestats')el('small',content,[row.countryCode&&choiceName(row.countryCode),row.currency].filter(Boolean).join(' · '));
  if(row.period)el('small',content,row.period.split('-').reverse().join('.'));
  if(tool==='weather'||tool==='weatherdays')el('small',content,row.text);
  if(tool==='weatherdays'&&row.coldest!=null)el('small',content,'Мин. '+fmt.format(row.coldest)+' °C');
  if(tool==='ratehistory')el('small',content,row.currency);
  if(primary!=='date'&&row.date&&tool!=='weather')el('small',content,niceDate(row.date));
  if(tool==='xcompare')el('small',content,labels.rankA+' '+(row.rankA??'—')+' · '+labels.rankB+' '+(row.rankB??'—'));
  if(value&&row[value]!=null){
    const metric=el('span',head,'','compact-value');
    const display=el('b',metric);
    cell(display,tool,value,row,review,country);
    el('small',metric,['price','amount'].includes(value)?row.currency:columnLabel(tool,value));
  }
  const card=el('div',group,'','compact-info');
  if(['xtrends','xday'].includes(tool))
    button(card,'История позиций',()=>drill(row.text,country)).className='full';
  for(const key of keys){
    if((tool==='xcompare'&&['rankA','rankB'].includes(key))||(key==='partner'&&tool==='tagpairs')||['rank',primary,value,'date'].includes(key)||row[key]==null||row[key]===''||
       (Array.isArray(row[key])&&!row[key].length))continue;
    const field=el('div',card);
    if(['text','news','story','highlights','url','meaning','usage','bio'].includes(key))field.className='full';
    el('small',field,columnLabel(tool,key));
    const detail=el('div',field);
    if(key==='text')detail.textContent=row[key];
    else cell(detail,tool,key,row,review,country);
  }
  follow(card,row);
  if(!card.children.length){
    group.classList.add('single');
    el('div',card,labels[primary]+' · '+name,'full');
  }
}

// Храним только активную выборку и состояние сортировки в памяти вкладки.
// Фильтры работают по исходной паре регионов. При поиске и экспорте используем пересечение.
function compareFilters(rows,state,refresh){
  const host=el('div',$('#topics'),'','row rank-filters');
  host.setAttribute('role','group');
  host.setAttribute('aria-label','Сравнение регионов');
  const tests={
    all:['Все',()=>true],
    both:['В обоих топах',row=>row.difference!=null],
    shifted:['Разные места',row=>row.difference!=null&&row.difference!==0],
    first:['Только '+labels.rankA,row=>row.rankB==null],
    second:['Только '+labels.rankB,row=>row.rankA==null]
  };
  if(!Object.hasOwn(tests,state.regionFilter))state.regionFilter='all';
  const controls=[];
  for(const [key,[title,test]] of Object.entries(tests)){
    const count=rows.filter(test).length;
    const node=button(host,title+' · '+count,()=>{
      state.regionFilter=key;
      state.limit=30;
      for(const entry of controls)entry.setAttribute('aria-pressed',String(entry===node));
      refresh();
    },state.regionFilter===key);
    node.disabled=count===0;
    node.dataset.view=key;
    controls.push(node);
  }
  if(rows.length&&rows.every(row=>row.difference===0))
    el('small',$('#topics'),'В этих двух срезах совпадают все темы и места.');
  return row=>tests[state.regionFilter][1](row);
}

export function show(data,{convert,history,review,drill,jump},restore){
  const tool=data.tool,rows=data.items;
  const host=$('#results'),origin=$('#origin'),table=$('table'),search=$('#search');
  const csv=tool==='file';
  const state=restore||{query:'',sort:null,direction:1,limit:30};
  let filtered=[];
  const fields=[...new Set(rows.flatMap(r=>Object.keys(r)))];
  if(tool==='xcompare'){
    labels.rankA=choiceName(data.q);
    labels.rankB=choiceName(data.country);
  }
  const keys=tool==='telegram'?['id','text','date','views_count','images','url']:csv?fields:
    fields.filter(k=>k!=='views_approximate'&&!(tool==='xcompare'&&['timeA','timeB'].includes(k))&&rows.some(row=>row[k]!=null&&row[k]!=='')&&
      (k!=='platform'||['videomix','crosscharts'].includes(tool))&&
      (k!=='snapshot'||!rows.every(r=>r.snapshot===rows[0].snapshot)));
  const inspect=(title,country)=>drill(title,country,state);
  const reviewFrom=(id,region)=>review(id,region,state);
  const follow=(parent,row)=>nextSteps(parent,tool,row,(key,q)=>jump(key,q,state));
  const mapping=state.mapping||{};
  if(!state.mapping){
    for(const [key,aliases] of Object.entries(columns)){
      mapping[key]=csv?(fields.find(s=>aliases.includes(s.trim().toLowerCase()))||''):(fields.includes(key)?key:'');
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
  for(const [name,url] of Object.entries(data.sources||{})){
    const moment=tool==='xcompare'&&rows[0]?.[name===data.q?'timeA':'timeB'];
    const label=moment?choiceName(name)+' · '+niceDate(moment):name;
    link(origin,label+' ↗',url);
  }
  if(!csv&&rows[0]?.snapshot&&!keys.includes('snapshot'))el('small',origin,'Срез '+niceDate(rows[0].snapshot));
  if(data.fileName)el('small',origin,data.fileName);
  const credits={wikinear:data.source==='https://query.wikidata.org/'?'Wikidata · статьи Википедии':'Википедия',
    countries:'GeoNames · CC BY',postal:'Zippopotam.us',carmodels:'NHTSA vPIC',cartypes:'NHTSA vPIC',
    rates:'Банк России',ratehistory:'Банк России',currencycalc:'Банк России',weather:'MET Norway · выборка Мультитула',
    weatherdays:'MET Norway · сводка Мультитула',rusearch:'RuTube',ruchannel:'RuTube',ruvideo:'RuTube',rucomments:'RuTube',
    coursera:'Coursera',mitcourses:'MIT Learn',tasty:'Tasty',ingredients:'Tasty',nhlgames:'NHL',nhlstandings:'NHL',
    patreontop:'Graphtreon',patreon:'Graphtreon',behance:'Behance',wppatterns:'WordPress.org',wpthemes:'WordPress.org',wpplugins:'WordPress.org',
    atlassian:'Atlassian Marketplace',books:'Open Library',bookeditions:'Open Library',applebooks:'Apple Books',realty:'Realtor.com',rents:'Zillow · ZORI',
    products:'Open Prices · ODbL',foodprices:'Open Prices · ODbL',gamedeals:'CheapShark',wpmeetups:'WordPress.org',conferences:'Confs.tech',jobs:'Вакансии Jobicy',showsearch:'TVmaze · CC BY-SA',showepisodes:'TVmaze · CC BY-SA',
    citysearch:'GeoNames · CC BY',airports:'AirportsData',airdistance:'AirportsData',places:'© Участники OpenStreetMap'};
  if(data.source)link(origin,(credits[tool]||'Источник')+' ↗',data.source);
  if(rows[0]?.licenseUrl&&['weather','weatherdays'].includes(tool)){
    link(origin,'CC BY 4.0 ↗',rows[0].licenseUrl);
    el('small',origin,rows[0].text+' · '+rows[0].timezone+' · Прогноз от '+niceDate(rows[0].issuedAt));
  }
  if(tool==='fbpages'&&rows.some(r=>r.provider==='Wikidata'))el('small',origin,'Часть данных взята из Wikidata. Для этих страниц счётчики Facebook недоступны.');
  if(data.exactOnly)el('small',origin,'Поиск похожих тегов временно недоступен. Показан точный хештег.');
  if(data.fetchedAt)el(data.stale?'strong':'small',origin,
    (data.stale?'Источник занят. Данные на ':'Получено ')+niceDate(data.fetchedAt));
  $('#history').hidden=!['telegram','tgsearch'].includes(tool)||!data.next_before_id;
  $('#history').onclick=()=>history(data,state);
  $('#csv').onclick=()=>save(tool,filtered,true,data);
  $('#json').onclick=()=>save(tool,filtered,false,data);
  $('#mapping').replaceChildren();
  if(csv)for(const key of Object.keys(columns))addMap($('#mapping'),key,fields,mapping,render);
  summary(data,tool);
  const regionFilter=tool==='xcompare'?compareFilters(rows,state,()=>{
    render();
    table.parentElement.scrollTop=0;
  }):null;
  drawTimeline(data);
  player(data);
  const filters=$('.filters');
  function actions(){
    const node=$('#actions');node.replaceChildren();
    if(data.summary||!filtered.length)return;
    if(tool==='foodprices'){
      button(node,'Сводка цен',()=>convert('pricestats',filtered,data,state));
      return;
    }
    if(['coursera','mitcourses','tasty','ingredients','countries','postal','rates','ratehistory','currencycalc','weather','weatherdays',
        'carmodels','cartypes','nhlstandings','vkgroup','okgroup','groupcompare','patreontop','patreon','behance','wppatterns','wpthemes','wpplugins','atlassian',
        'books','bookeditions','applebooks','products','gamedeals','realty','rents','pricestats'].includes(tool))return;
    if(tool==='nhlgames'||tool==='wpmeetups'||tool==='conferences'){
      button(node,'В календарь · ICS',()=>downloadText(tool+'.ics',calendarText(filtered),'text/calendar'));
      return;
    }
    if(tool==='captiontext'){
      for(const type of ['txt','srt','vtt'])button(node,'Скачать '+type.toUpperCase(),()=>
        downloadText('subtitles.'+type,subtitleText(filtered,type),type==='vtt'?'text/vtt':'text/plain'));
      return;
    }
    if(['brandfind','brandlinks','brandaudience','fbpages','snapprofile','discord','twitch','pinboards','urban','domains','posthours','airports','airdistance','places','wikinear','citysearch','steamsearch','steamgame','podsearch',
        'albums','episodes','showsearch','showepisodes','imdbsearch','moviedetails','gitsearch','gitcontributors','gitreleases',
        'tgchannels','ytchannels','bskyfind','bskyprofile','mastofind','ttcompare','igprofiles','threads','jobs','companyjobs'].includes(tool))return;
    if(mapping.date){
      const timed=filtered.filter(row=>/(?:Z|[+-]\d\d:\d\d)$/.test(row[mapping.date])&&Number.isFinite(Date.parse(row[mapping.date])));
      if(timed.length>1)button(node,'По часам',()=>{
        const items=timed.map(row=>({date:row[mapping.date],views:row[mapping.views]??row.views_count??null}));
        convert('posthours',items,data,state,filtered.length-timed.length);
      });
    }
    if(tool==='tglinks'||(mapping.text&&filtered.some(r=>/https?:\/\//i.test(r[mapping.text])))){
      button(node,'Домены',()=>convert('domains',filtered.map(r=>tool==='tglinks'?r.url:r[mapping.text]||'').filter(Boolean),data,state));
      if(tool==='tglinks')return;
    }
    const validMetrics=row=>['views','likes','comments'].every(k=>{
      const value=String(row[mapping[k]]??'').trim();
      return /^\d+$/.test(value)&&Number(value)<=1e12;
    });
    const pass=(key,batch=filtered)=>{
      const items=batch.map(row=>Object.fromEntries(Object.entries(mapping).filter(([,col])=>col).map(([field,col])=>[field,row[col]])));
      if(key==='poststats'&&tool==='videomix'){
        items.forEach((item,i)=>{item.text=batch[i].platform+' · '+(item.text||'')});
      }
      convert(key,items,data,state,filtered.length-batch.length);
    };
    if(mapping.views&&mapping.likes&&mapping.comments){
      const metrics=filtered.filter(validMetrics);
      if(metrics.length)button(node,'Вовлечённость'+(metrics.length===filtered.length?'':' · '+metrics.length),()=>pass('poststats',metrics));
    }
    if(mapping.text&&!['tiktok','flightyear','flightoffers','flightdays','xhistory'].includes(tool)){
      if(tool!=='xcompare')button(node,'Тон и вопросы',()=>pass('sentiment'));
      if(filtered.some(row=>/#[\p{L}\d_]+/u.test(row[mapping.text]))||csv){
        button(node,'Хештеги',()=>pass('hashtags'));
        button(node,'Пары тегов',()=>pass('tagpairs'));
      }
      if(filtered.length>1)button(node,'Похожие',()=>pass('topicmatch'));
      if(tool!=='xcompare')button(node,'Сравнить',()=>pass('growth'));
    }
    if(mapping.rating&&(csv||['applereviews','playreviews'].includes(tool)))button(node,'Сводка оценок',()=>pass('reviewstats'));
    if((csv||['adslinkedin','adsgoogle'].includes(tool))&&(mapping.advertiser||mapping.format||mapping.cta||mapping.status))button(node,'Сводка рекламы',()=>pass('adstats'));
  }
  function render(){
    const q=state.query.trim().toLowerCase();
    filtered=q?rows.filter(row=>Object.entries(row).some(([field,x])=>String(
      !csv&&['tone','stage','group','model','status','format'].includes(field)&&Object.hasOwn(enumText,x)?enumText[x]+' '+x:x
    ).toLowerCase().includes(q))):rows.slice();
    if(regionFilter)filtered=filtered.filter(regionFilter);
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
      const text=csv?key:columnLabel(tool,key);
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
        tool==='topicmatch'?'Нет близких заголовков. Сравните другие тексты или добавьте больше строк.':
        tool==='tagpairs'?'В одной публикации нужно хотя бы два разных хештега.':
        ['xhistory','xrelated'].includes(tool)?'Нет совпадений в последних срезах. Проверьте регион и написание темы.':
        tool.startsWith('flight')?'Нет цен по этому маршруту. Проверьте коды IATA или выберите другой период.':
        tool==='growth'?'Нет слов от трёх букв или хештегов для сравнения.':'Источник не вернул записей для этой выборки.');
      msg.colSpan=Math.max(keys.length,1);
    }
    function append(from){
      for(const row of filtered.slice(from,state.limit)){
        if(hasList)compactRow(compact,row,tool,keys,reviewFrom,data.country||data.q,compact.children.length+1,inspect,follow);
        const tr=el('tr',body);
        for(const key of keys){
          const td=el('td',tr);
          cell(td,tool,key,row,reviewFrom,data.country||data.q,inspect);
          if(key==='text')follow(td,row);
        }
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
