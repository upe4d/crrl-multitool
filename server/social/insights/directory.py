"""Сверка публичных идентификаторов с возможностями Мультитула. Только на этапе сборки."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from urllib.request import urlopen


SITE = Path(__file__).resolve().parents[3] / "api/v1/social"
REPO = "cporter202/social-media-scraping-apis"
REVISION = "247a39d25b37ed6538db142c71416bbafa9dd440"
DIGEST = "6d420697eace14077f7756ff83d874d44c3bdf528b2550bbfd1effb3c8ce985e"
URL = re.compile(r"^\|\s*\[(.+?)\]\(https?://apify\.com/([a-z0-9._~-]+/[a-z0-9._~-]+)[^)]*\)\s*\|",re.I)
SECTIONS = ["Social Media","Travel","Videos"]

# Темы могут пересекаться. Из каталога используем идентификаторы и номера строк.
# Название, фильтр, возможности, пробелы, новые методы, ранее подключённые методы.
GROUPS = [
    ("Telegram", "telegram|tgstat|\\btg\\b",
     "Поиск по архиву, лента и сравнение до пяти каналов, просмотры и ссылки в постах.",
     "Нет глобального поиска по всем каналам и полной истории подписчиков.",
     "tgsearch tgfeed tgchannels tgpost tgtop tglinks posthours domains", "telegram"),
    ("ВКонтакте", "\\bvk\\b|vkontakte|вконтакте",
     "Публичная стена и число участников по ID группы. Можно сопоставить четыре сообщества и отобрать посты по фразе.",
     "Нет поиска по всем записям VK, списка подписчиков или выгрузки старше виджета.",
     "vkgroup vkposts groupcompare communityfeed", ""),
    ("Одноклассники", "\\bok[.]?ru\\b|odnoklassniki|одноклассники",
     "Группы и видимые посты с реакциями, комментариями и репостами. Сравнение с другими группами ОК и VK.",
     "Доступен только открытый фрагмент ленты. Время некоторых записей указано без года.",
     "okgroup okposts groupcompare communityfeed", ""),
    ("YouTube", "youtube|\\byt\\b",
     "Поиск роликов и каналов, состав плейлиста и популярные видео автора.",
     "Нет истории просмотров за произвольные даты и выгрузки всех страниц выдачи.",
     "ytsearch ytchannels ytinfo ytplaylist ytchanneltop", "channel comments subtitles"),
    ("RuTube", "\\brutube\\b",
     "Поиск видео, новые ролики канала, просмотры и комментарии. Перейдите из строки результата к обсуждению.",
     "Доступны открытые записи на первой странице. Закрытые и платные ролики исключены.",
     "rusearch ruchannel ruvideo rucomments", "sentiment"),
    ("Instagram", "instagram|\\binsta\\b|instgram",
     "Сравнение до четырёх открытых профилей, последние доступные посты и теги.",
     "Нет полного архива публикаций, Stories и общей выдачи по геометке.",
     "igprofiles igposts igpreview", "instagram igvideos"),
    ("TikTok", "tiktok",
     "Сравнение авторов и показатели конкретного ролика, если площадка их отдаёт.",
     "Не собираем все комментарии и историю изменения показателей каждого ролика.",
     "ttcompare ttinfo", "ttprofile tiktok ttvideos ttcreators"),
    ("Комментарии", "comments?|replies",
     "Комментарии YouTube, Hacker News, ответы в Bluesky и Mastodon. Для своих выгрузок есть анализ текста.",
     "Нет полного обхода комментариев Instagram, TikTok, Facebook и всех уровней ответов YouTube.",
     "mastodiscuss", "comments bskyreplies hncomments sentiment"),
    ("Пресса", "\\bwired\\b|al ?jazeera|new ?yorker|\\bvogue\\b|nyt cooking",
     "Ленты WIRED, The New Yorker, Al Jazeera, Vogue и NYT Food. Можно найти слово в заголовках.",
     "Только текущие RSS-ленты. Для чтения статьи откройте издание.",
     "pressfeed newssearch", "googlenews"),
    ("Курсы и лекции", "coursera|\\bedx\\b|online course|open courseware",
     "Поиск по каталогу Coursera и бесплатным курсам и видеолекциям MIT Learn.",
     "Условия доступа указывает организатор. Прямого поиска по всей базе edX и загрузки платных уроков нет.",
     "coursera mitcourses", ""),
    ("Курсы валют", "currenc(y|ies)|exchange[- ]rate|forex",
     "Официальные курсы ЦБ РФ, конвертация из одной валюты в другую и история за 30 дней.",
     "Курс относится к дате в ответе. Комиссии и котировки коммерческих банков не включены.",
     "rates currencycalc ratehistory", ""),
    ("Погода", "weather|weather forecast|river discharge",
     "Прогноз по городу на 24 часа и сводка на семь дней с местным временем.",
     "Текущий день показан с ближайшего часа. Сведений об уровне воды в реках нет.",
     "weather weatherdays citysearch", ""),
    ("Рецепты", "allrecipes|\\btasty\\b|nyt cooking|bonappetit|epicurious|\\brecipes?\\b",
     "Поиск блюд в Tasty, время приготовления и ингредиенты с количеством порций.",
     "Используйте запросы по-английски. Выдача Allrecipes и отзывы о блюдах не подключены.",
     "tasty ingredients", ""),
    ("Страны и индексы", "countries info|zip code|post(al)? code|country info",
     "Столицы, национальные валюты, домены стран и поиск населённого пункта по почтовому индексу.",
     "Покрытие индексов зависит от страны. Координаты приблизительны.",
     "countries postal citysearch", ""),
    ("Хоккей", "\\bnhl\\b|ice hockey",
     "Недельное расписание НХЛ, результаты матчей и таблица команд на выбранный день.",
     "Нет прямых трансляций и данных о других лигах.",
     "nhlgames nhlstandings", ""),
    ("Марки автомобилей", "\\bvpic\\b|autotrader|bid cars|pistonheads|car model",
     "Модели по марке и году и категории транспорта в американском справочнике vPIC.",
     "Здесь нет объявлений о продаже или истории конкретной машины.",
     "carmodels cartypes", ""),
    ("Threads", "threads",
     "Карточка открытого профиля и опубликованные в ней данные.",
     "Нет общей ленты автора и дерева ответов по ссылке.",
     "threads", ""),
    ("X / Twitter", "twitter|\\btweets?\\b|\\bx\\.com\\b|\\bx\\s+(?:profile|post|search|comment|follower|scraper|video|user)|\\bx (?:account|scrappy|by keywords|business intelligence)",
     "Текст и данные отдельного публичного поста, динамика тем.",
     "Не выгружаем весь архив автора и ветки ответов.",
     "xpost", "xhistory xrelated xtrends"),
    ("Facebook", "facebook|\\bfb\\b",
     "Сравнение подписчиков и обсуждений для открытых страниц, если Facebook вернул их карточки.",
     "Нет поиска по постам, группам, событиям и Marketplace. Страницы, требующие входа, пропускаются.",
     "fbpages", ""),
    ("Бренды и аудитория", "\\bbrands?\\b|\\bcompanies\\b|\\bcompany\\b|\\bfollowers?\\b|social blade|influencers?|audience|social media profile|\\bsocial profiles?\\b|crunchbase|pitchbook|dealroom|y combinator|zoominfo company|the org\\b",
     "Поиск организации, ссылки на соцсети и доступные замеры подписчиков из Wikidata. Для Facebook есть отдельные карточки.",
     "Нет непрерывной динамики аудитории на каждый день и списков людей, подписанных на бренд.",
     "brandfind brandlinks brandaudience fbpages", ""),
    ("LinkedIn", "linkedin|sales navigator",
     "Рекламная библиотека и ссылки на организации из Wikidata. Вакансии можно искать в соседнем разделе.",
     "Нет выгрузки публикаций и вакансий с LinkedIn. В поиске работы используются другие площадки.",
     "brandlinks", "adslinkedin"),
    ("Вакансии", "\\bjobs?\\b|careers?|hiring|51jobs|indeed|glassdoor|vacanc(?:ies|y)|jobsdb|boss zhipin|liepin|\\bseek jobs?\\b",
     "Удалённая работа на Jobicy и открытые позиции компаний в Greenhouse и Ashby.",
     "Нет единого архива закрытых вакансий и истории зарплат.",
     "jobs companyjobs", ""),
    ("Reddit", "reddit",
     "Доступные обсуждения, ссылки, поиск и подборки по сообществам.",
     "Нет сплошной истории всех комментариев и постов пользователя.",
     "", "reddit redditlinks redditsearch redditsubs reddittop"),
    ("Pinterest", "pinterest",
     "Пины профиля, открытые доски и RSS доски. Можно отобрать записи по слову в описании или названии.",
     "Нет сквозного поиска по всем пинам и закрытых досок.",
     "pinboards pinfeed", "pinterest"),
    ("Bluesky", "bluesky",
     "Поиск авторов, ленты, публикации профиля и ответы.",
     "Нет общего поиска по тексту всех постов.",
     "bskyfind bskyprofile bskyfeeds bskytop", "bluesky bskyreplies"),
    ("Mastodon", "mastodon",
     "Поиск авторов и тегов, лента и обсуждение через mastodon.social.",
     "Посты других серверов видны только после появления на mastodon.social.",
     "mastofind mastofeed mastodiscuss mastotags", "mastoposts mastolinks"),
    ("Видео и каналы", "dailymotion|vimeo|peertube|video search|video channel|\\brumble\\b|\\bloom\\b",
     "Ленты Vimeo и Dailymotion, поиск Dailymotion и PeerTube.",
     "Нет выгрузки Rumble и Loom, общего поиска по содержанию видеодорожки и полного архива каналов.",
     "dmsearch dmfeed vimeofeed peersearch", "dailymotion vimeo"),
    ("Тексты и субтитры", "transcript|subtitle|caption|transcrib|speech to text|video to text|audio to text",
     "Разбор загруженных SRT и VTT, выгрузка текста и таймкодов. Отдельно доступны субтитры YouTube.",
     "Сама загрузка SRT или VTT не распознаёт речь из видео.",
     "captiontext", "subtitles"),
    ("Отзывы", "\\breviews?\\b|\\bratings?\\b|sentiment|trustpilot|trustradius|hellopeter|judge[.]me|better business bureau",
     "Отзывы на игры Steam и мобильные приложения. Группировка своих оценок по звёздам.",
     "Нет общей выгрузки отзывов из Google Maps, Airbnb и TripAdvisor.",
     "steamreviews", "playreviews applereviews reviewstats"),
    ("Хештеги", "hashtag",
     "Частота, пары, изменения по периодам и поиск тегов Mastodon.",
     "Нет единого архива постов по хештегу для всех соцсетей.",
     "mastotags", "hashtags tagpairs growth tttags"),
    ("Рекламные библиотеки", "ad[s]? librar|advertising|\\bads\\b|\\bad creatives?\\b|\\badvertiser",
     "Открытая часть Google Ads и LinkedIn, сводка по собственной таблице объявлений.",
     "Нет прямой выдачи Meta Ads Library и расходов конкурентов.",
     "", "adsgoogle adslinkedin adstats"),
    ("Блоги и рассылки", "\\bmedium\\b|substack|\\bblog[s]?\\b|tumblr|newsletter",
     "Свежие публикации Medium по автору и теме, ленты Substack и Tumblr.",
     "Нет полной истории издания и платных постов.",
     "mediumtag mediumauthor substack tumblr", ""),
    ("Новости и поиск", "\\bnews\\b|autocomplete|wikipedia|google search|urban ?dictionary|google serp|google results?",
     "Публикации по запросу, подсказки Google, статьи Википедии и значения сленга из Urban Dictionary.",
     "Нет полной истории выдачи Google и платных новостных архивов.",
     "newssearch suggest wikisearch urban", "googlenews hnsearch"),
    ("GitHub", "github",
     "Поиск репозиториев, последние релизы и участники проектов.",
     "Нет выгрузки всех задач и обсуждений из репозитория в этом разделе.",
     "gitsearch gitreleases gitcontributors", "gittrends"),
    ("Фото", "flickr|unsplash|pexels|image search|\\bimages? scraper",
     "Поиск фотографий Flickr по фразе или тегу, иллюстрации статьи Википедии на выбранном языке.",
     "Нет поиска по всем фотобанкам и проверки прав использования каждой фотографии.",
     "flickr photosearch wikiimages", ""),
    ("Steam", "\\bsteam\\b",
     "Поиск игр и отзывы в Steam. В CheapShark можно сравнить предложения магазинов для ПК.",
     "Есть текущие предложения в долларах США. Нет полной истории цен по магазинам и странам.",
     "steamsearch steamgame steamreviews gamedeals", ""),
    ("Кино и сериалы", "imdb|letterboxd|tvmaze|\\bmovies?\\b|netflix|rottentomatoes|rotten tomatoes|tv shows?",
     "Поиск по IMDb, данные фильма, эпизоды из TVmaze и открытый кинодневник Letterboxd.",
     "Нет единого каталога стриминговых платформ и их региональной доступности.",
     "imdbsearch moviedetails showsearch showepisodes letterboxd", ""),
    ("Музыка и подкасты", "spotify|soundcloud|apple\\b.{0,6}music|podcast|bandcamp|shazam|\\bsongs?\\b|apple episodes",
     "Поиск подкастов и альбомов в каталоге Apple, список эпизодов, чарт Spotify.",
     "Нет полного поиска по Spotify и SoundCloud. Методы возвращают метаданные.",
     "podsearch episodes albums", "spotifychart podcasts"),
    ("Города и места", "google maps?|\\bmaps\\b|places|tripadvisor|attraction|tourism|gourmet|yelp|opentable|restaurants?|geocode arcgis|google direction|google earth|ubereats|deliveroo|komoot",
     "Поиск города, мест и статей поблизости по координатам или названию.",
     "Результаты из открытых карт и Википедии не содержат рейтинги и отзывы Google Maps.",
     "citysearch places wikinear", ""),
    ("Авиаперелёты", "flights?|airport|airline|ryanair|skyscanner|airfares?|aviasales|easyjet|flight search|aviation intel|planefinder",
     "Ближайшие аэропорты, прямое расстояние, динамика цен Авиасейлс и доступные тарифы Ryanair.",
     "Нет расписания рейсов всех авиакомпаний и проверки остатка билетов.",
     "airports airdistance", "flightyear flightoffers flightdays"),
    ("Жильё и бронирования", "airbnb|booking(?!\\s+(?:cruises?|rental cars?))|hotels?|hostel|vrbo|agoda|expedia|trip\\.com|homestay|trivago|hotel search|hometogo|makemytrip|klook|get ?your ?guide|viator|staycation",
     "На карте можно найти гостиницы и хостелы в выбранной точке.",
     "Нет цен за ночь, доступности по датам и карточек жилья из Airbnb и Booking.",
     "places", ""),
    ("Snapchat", "snapchat",
     "Поиск профиля по имени и показатели доступных роликов Spotlight.",
     "Нет общего поиска по Spotlight и выгрузки Stories.",
     "snapprofile snapspotlight", ""),
    ("Twitch", "twitch",
     "Статус канала, длительность трансляции, название и категория.",
     "Нет поиска по всем эфирам, истории чата и базы клипов.",
     "twitch", ""),
    ("Мессенджеры и сообщества", "discord|whatsapp|skool|wechat|\\bslack\\b|\\bquora\\b",
     "По коду приглашения Discord можно узнать размер сообщества и сколько участников онлайн.",
     "Нет выгрузки личных сообщений, списков участников и данных групп WhatsApp и Skool.",
     "discord", ""),
    ("Китайские площадки", "xiaohongshu|rednote|douyin|weibo|bilibili",
     "Статистика видео и список популярных роликов Bilibili.",
     "Нет общего поиска по роликам Douyin, публикациям Xiaohongshu и Weibo.",
     "bilipopular bilivideo", ""),
    ("Мероприятия", "\\bevents?\\b|eventbrite|meetup|\\bconferences?\\b|ticketmaster|tickets? (?:sales|prices|scraper)",
     "Встречи сообщества WordPress по городу и календарь технических конференций по теме. Расписание можно сохранить в формате ICS.",
     "Нет общего поиска по всем встречам Meetup, Eventbrite и Facebook.",
     "wpmeetups conferences", ""),
    ("Приложения", "google play|app ?store|\\bapps? (?:rank|review)|atlassian|wordpress",
     "Поиск приложений и отзывов, темы и плагины WordPress, дополнения Jira и Confluence.",
     "Нет истории установок за каждую дату.",
     "wpplugins wpthemes atlassian", "playsearch applesearch playreviews applereviews apprank"),
    ("Страницы и ссылки", "\\burls?\\b|\\blinks?\\b|domain|\\bwebsites?\\b|linktree",
     "Ссылки из Telegram и открытых профилей Linktree, разбор доменов из своей выборки.",
     "Нет универсального обхода сайтов по произвольному адресу.",
     "linktree tglinks domains", ""),
    ("Дизайн и фотостоки", "behance|adobe stock|500px|dribbble|shutterstock|unsplash|pexels|designspiration|canva templates|freepik|social card maker",
     "Редакционная лента Behance, темы и шаблоны блоков WordPress, поиск фотографий Flickr по тегу.",
     "На Behance ищем по названиям в подборке редакции. Нет общей выдачи Dribbble и Adobe Stock.",
     "behance wppatterns wpthemes", "flickr"),
    ("Маркетплейсы и цены", "amazon|ebay|\\bproducts?\\b|\\bmarketplaces?\\b|ecommerce|shopify|etsy|alibaba|aliexpress|best buy|groupon|gumroad|mydealz|playstation store|\\bprice tracker\\b|atlassian|costco|1stdibs|ankorstore|vinted|wallapop|zalando|offerup|idealo|ozbargain|dubizzle|kijiji|sephora",
     "Поиск товаров, история цен по штрихкоду и сводка по стране и валюте. Отдельно есть игровые магазины и каталог Atlassian.",
     "В Open Prices цены публикуют покупатели. Нет остатков и прямого поиска по Amazon, eBay или Facebook Marketplace.",
     "products foodprices pricestats gamedeals atlassian", ""),
    ("Страницы с подпиской", "patreon|fansly|onlyfans|paywall|fanfix|graphtreon|ko[ -]?fi\\b|loyal ?fans|fanvue|onlyfan\\b",
     "Рейтинги авторов Patreon и открытая статистика подписок с указанием источника Graphtreon.",
     "Нет доступа к закрытым записям, платежам и закрытой статистике авторов.",
     "patreontop patreon", ""),
    ("Адреса и контакты", "\\be-?mails?\\b|\\bphones?\\b|\\bcontacts?\\b|\\bleads?\\b",
     "",
     "Контакты людей и базы подписчиков не собираем. Доступны ссылки, которые автор разместил в открытом профиле Linktree.",
     "", "linktree"),
    ("Автопрокат и транспорт", "\\bturo\\b|rental cars?|car (?:hire|rental)|\\bcruises?\\b|cruisemapper|flixbus|carsharing|transit|trains? tickets?|cruise|transit|ferries|fuel ?price|gasbuddy|gas stations|regiojet|irctc|rentacar",
     "На карте можно найти пункты проката машин и велосипедов, железнодорожные станции, заправки, зарядки и паромные терминалы.",
     "Нет проверки доступности машин, расписания круизов и цен на прокат.",
     "places", ""),
    ("Книги", "\\bbooks?\\b|goodreads|audible|kindle|open ?library",
     "Книги Open Library, список изданий с ISBN и данные региональных магазинов Apple Books.",
     "Нет пользовательских списков и полного архива отзывов Goodreads.",
     "books bookeditions applebooks", ""),
    ("Недвижимость", "zillow|realtor|real[- ]estate|apartments[.]com|trulia|redfin|rental (?:house|housing|property)|property listings?|flatio|flatmates|idealista|apartment list|propertyguru|property24|propertyfinder|streeteasy|movoto|furnishedfinder",
     "Медианная цена предложения по данным Realtor.com и история индекса аренды Zillow для агломераций США.",
     "Нет отдельных объявлений, данных владельцев и цены конкретного дома.",
     "realty rents", ""),
    ("Блоки и код сайтов", "website (?:data|content)|\\bhtml\\b|\\bwebsites?\\b|\\bweb pages?\\b|landing page|meta tags|seo site checkup|woorank|similarweb",
     "Шаблоны для страниц WordPress, подбор тем и расширений.",
     "Выгрузки кода произвольной страницы здесь нет.",
     "wppatterns wpplugins wpthemes", ""),
    ("Загрузка медиа", "(?:media|video|audio|4k|9gag|terabox) downloader|audio video converter",
     "Для поддерживаемых публичных ссылок используйте ReClip на сайте Мультитула.",
     "Доступность зависит от площадки и конкретного ролика. В этом API загрузки файлов нет.",
     "", ""),
    ("QR-коды", "\\bqr[ -]?codes?\\b",
     "Сократите адрес в Мультитуле, чтобы получить QR-код ссылки.",
     "Пакетная обработка и логотипы через API соцсетей не поддерживаются.",
     "", ""),
    ("Временная почта", "temp(orary)? mail|snapinbox|disposable email",
     "Создайте адрес и проверьте входящие в разделе временной почты.",
     "Почтовый ящик доступен в отдельном инструменте. Здесь нет API чтения писем.",
     "", ""),
    ("Truth Social", "truth ?social|\\btruth(?: |$)",
     "Каталог содержит поиск по профилям и публикациям Truth Social.",
     "На проверке источник вернул HTTP 403. Рабочего адаптера пока нет.",
     "", ""),
    ("Другие социальные сети", "pixelfed|\\bgab\\b|farcaster|\\bnostr\\b|nextdoor|lemon8|\\bkwai\\b|sharechat|peerlist",
     "В подборке есть Pixelfed, Gab, Farcaster и другие сети.",
     "Прямые ленты этих площадок в API пока недоступны.",
     "", ""),
    ("Создание контента", "\\bgenerator\\b|video (?:maker|creator)|\\bsora\\b|sora2|veo3|ai (?:content|posts?|images?|summariz)|content (?:factory|blueprint)|copythat|text.to.speech|ai ugc",
     "В каталоге есть генераторы публикаций, графики, голоса и видео.",
     "Методы аналитики не создают медиаконтент и не вызывают платные генераторы.",
     "", ""),
    ("Финансовые площадки", "google finance|finviz|stock market|etoro|tipranks|polymarket|kalshi|xueqiu|binance",
     "Подборка включает биржевые данные и рынки прогнозов.",
     "Биржевые котировки, торговые сигналы и история сделок не подключены.",
     "", ""),
    ("Самолёты и суда", "marine traffic|myshiptracking|planefinder|vessel|apolloduck|yangming|flight track",
     "Часть сервисов отслеживает движение судов и самолётов.",
     "Онлайн-координаты транспорта и история рейсов недоступны.",
     "", ""),
    ("Проверка имён", "username availability|social handle|social media finder|social media accounts|sherlock",
     "Сервисы для проверки имени на разных площадках.",
     "Массовой проверки занятости имён и поиска личных аккаунтов по одному нику нет.",
     "", ""),
]


# Приложения сайта не входят в число методов API. Фиксированные адреса проверяются при выпуске.
SITE_TOOLS={
    "QR-коды": ("Получить QR-код ссылки","/shortener/"),
    "Тексты и субтитры": ("Распознать запись","/giga-transcribe/"),
    "Загрузка медиа": ("Открыть ReClip","/reclip/"),
    "Временная почта": ("Создать почтовый ящик","/pro/#mailtm"),
}


def index(raw):
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Исходный README изменился. Уточните версию и проверьте соответствия.")
    entries = {}
    counts = Counter()
    section = None
    for line_no, line in enumerate(raw.decode("utf-8").splitlines(),1):
        if line.startswith("## "):
            section = line[3:].strip()
        match = URL.match(line) if section in SECTIONS else None
        if match:
            title, slug = match.groups()
            counts[section] += 1
            entries.setdefault(slug,(title,section,line_no))
    trends = {slug for slug,(title,_,_) in entries.items() if "trend" in title.lower()}
    linked = json.loads((SITE/"alternatives.json").read_text("utf-8"))
    mapped = {slug for group in linked["groups"] for task in group["tasks"] for slug in task["actors"]}
    if trends != mapped:
        raise ValueError("Набор трендов расходится с alternatives.json.")
    return counts, entries, trends


def generate(raw):
    counts, entries, trends = index(raw)
    methods=json.loads((SITE/"catalog.json").read_text("utf-8"))
    rows = sum(counts.values())
    actors = [[slug,SECTIONS.index(section),line] for slug,(_,section,line) in entries.items() if slug not in trends]
    grouped = set()
    added = set()
    groups = []
    for name,pattern,scope,gap,new,old in GROUPS:
        regex = re.compile(pattern, re.I)
        matching = [i for i,(slug,_,_) in enumerate(actors) if regex.search(entries[slug][0])]
        if not matching or not set((new+" "+old).split()) <= methods.keys():
            raise ValueError(name)
        added.update(new.split())
        grouped.update(matching)
        group=dict(name=name,count=len(matching),scope=scope,gap=gap,tools=new.split(),
                   existing=old.split(),matches=matching)
        if name in SITE_TOOLS:
            label,path=SITE_TOOLS[name]
            group["siteTool"]=dict(title=label,url="https://tools.crrl.ru"+path)
        groups.append(group)
    others=sorted(set(range(len(actors))) - grouped)
    linked={idx for group in groups if group["tools"] or group["existing"] for idx in group["matches"]}
    without_api=sorted(set(range(len(actors)))-linked)
    return dict(asOf="2026-12-29",source=f"https://github.com/{REPO}/blob/{REVISION}/README.md",
                rows=rows,unique=len(entries),duplicates=rows-len(entries),trends=len(trends),remaining=len(actors),
                sections=SECTIONS,sectionRows=counts,added=len(added),groups=groups,
                actorFields=["slug","sectionIndex","sourceLine"],actors=actors,other=others,withoutApi=without_api)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("readme",nargs="?",type=Path)
    args=parser.parse_args()
    if args.readme:
        raw=args.readme.read_bytes()
    else:
        with urlopen(f"https://raw.githubusercontent.com/{REPO}/{REVISION}/README.md",timeout=30) as reply:
            raw=reply.read(4_000_000)
    data=generate(raw)
    (SITE/"directory.json").write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n",
                                       encoding="utf-8",newline="\n")
    print("Сервисов",data["remaining"],"· Тем",len(data["groups"]),"· Новых методов",data["added"])


if __name__ == "__main__":
    main()
