# Соцсети и аналитика

[Рабочий интерфейс](https://tools.crrl.ru/social/) · [Тренды](https://tools.crrl.ru/social/#googletrends) · [Документация](https://tools.crrl.ru/social/#api) · [Список методов](https://tools.crrl.ru/api/v1/social/)

В API 202 метода. Из них 190 GET для открытых данных и 12 POST для анализа. Внешние ключи не нужны. В [каталоге параметров](../../api/v1/social/catalog.json) для каждого метода указаны пример, допустимые параметры выбора, регион и поля результата. Скачайте [OpenAPI 3.0](../../api/v1/social/openapi.json) или импортируйте [коллекцию Postman](../../api/v1/social/social.postman_collection.json). В Postman можно поменять переменную `baseUrl`.

## PHP без Composer

[Скачать комплект PHP](../../api/v1/social/multitool-social-php.zip) · [Пример запуска](insights/example.php)

В архиве есть клиент, 42 примера запуска, справочник методов, карта задач, подборка по трендам, описание OpenAPI и коллекция Postman. Для готового сайта достаточно подключить `Client.php` через `require`. Для проверки из консоли распакуйте архив и выполните в его папке одну из команд.

```bash
php example.php trends RU
php example.php telegram telegram
php example.php reviews org.telegram.messenger RU
php example.php growth
php example.php xhistory top RU
php example.php reddit r/pics
php example.php flights MOW-LED
php example.php videos food
php example.php cities RU-moscow RU-saint-petersburg
php example.php related top RU
php example.php rutube python
php example.php rucomments fecbf6dae23b4e9edf33cd8a1c31b8fd
php example.php press wired
php example.php courses python
php example.php recipe apple-galette
php example.php weather Москва
php example.php countries RU,DE,US
php example.php exchange 100 USD RUB
php example.php models Toyota 2024
php example.php hockey 2026-12-29
php example.php photos кальян
php example.php illustrations кальян
php example.php groups vk:22822305,ok:ok
php example.php community vk:22822305,ok:ok
php example.php vk 22822305
php example.php ok ok
php example.php prices 3017620422003
php example.php books Tolstoy
php example.php plugins forms
php example.php patreon video
php example.php rents Austin
php example.php profiles Q23548
php example.php audience Q23548
php example.php pins etsy/home-decor
php example.php conferences 2027 javascript
php example.php tgsearch telegram bot
php example.php tgfeed telegram,trydarkside
php example.php hours
php example.php subtitles
php example.php places Москва museum
php example.php company linear ashby
php example.php video
```

Первая команда вернёт поисковые тренды. Вторая запросит до двух страниц канала `telegram`. Вместо второго `telegram` можно подставить имя другого открытого канала без `@`. Третья команда получит отзывы из Google Play и рассчитает среднюю оценку по выборке. Четвёртая сравнит частоту тем в двух наборах текстов. Команды для трендов покажут историю темы X, найдут посты Reddit, вернут помесячные цены и рассчитают вовлечённость роликов сразу на нескольких площадках. Команда `cities` сравнит Москву и Санкт-Петербург, а `related` покажет соседние темы лидера российского топа. Результат выводится в JSON, ошибки идут в stderr.

Для мониторинга нескольких каналов используйте `tgfeed`. Можно указать до пяти каналов через запятую и добавить слово для поиска после списка, например `php example.php tgfeed telegram,trydarkside bot`. Проверьте массив `unavailable` перед расчётом статистики. Там перечислены каналы, от которых не удалось получить данные. Команда `hours` группирует публикации по часам UTC.

Для запросов из своего проекта скопируйте один файл [Client.php](insights/Client.php). Нужны PHP 8.1+ и расширение cURL. Не размещайте клиент в общедоступном каталоге.

```php
<?php
require __DIR__.'/Client.php';
$client = new Multitool\Social\Client();

$topics = $client->fetch('googletrends', 'RU');
$projects = $client->fetch('gittrends', 'weekly');
$rank = $client->fetch('tttags');
$shorts = $client->fetch('ytshorts', 'ALL');
$top = $client->fetch('xhistory', 'top', 'RU');
$archive = $client->fetch('redditday', 'latest');
$mix = $client->fetch('crosscharts', 'RU');
$ads = $client->fetch('adsgoogle', 'Spotify', 'US');

$reviews = $client->fetch('playreviews', 'org.telegram.messenger', 'RU');
if ($reviews['items']) {
    $report = $client->analyze('reviewstats', $reviews['items']);
    echo $report['summary']['average'];
}

$posts = iterator_to_array($client->telegram('telegram', maxPages: 2), false);
$texts = array_values(array_filter(array_column($posts, 'text'), 'strlen'));
if ($texts) {
    $tags = $client->analyze('hashtags', $texts);
}
```

Метод `telegram()` возвращает генератор. Для мониторинга сохраняйте пару «канал + id» и прекращайте чтение, когда достигли уже известной записи. Параметр `before_id` исключает указанный пост. Передавайте в него `next_before_id` из предыдущего ответа, пока значение не станет `null`. В `images` приходят временные URL. `views_count` может быть пустым или приблизительным, если `views_approximate` равно true. Поле `views` сохраняет исходную строку Telegram.

## Прямые запросы

```bash
curl -sS 'https://tools.crrl.ru/api/v1/social/?tool=telegram&q=trydarkside'
curl -sS 'https://tools.crrl.ru/api/v1/social/?tool=playsearch&q=Telegram&country=RU'
curl -sS 'https://tools.crrl.ru/api/v1/social/?tool=ytregional&q=US'
curl -sS 'https://tools.crrl.ru/api/v1/social/?tool=sentiment' \
  -H 'Content-Type: application/json' --data '{"items":["Нравится!","Почему не работает?"]}'
curl -sS 'https://tools.crrl.ru/api/v1/social/?tool=growth' \
  -H 'Content-Type: application/json' --data '{"previous":["#дизайн","#код"],"items":["#дизайн","#дизайн #код"]}'
```

Успешный ответ содержит `tool`, `q`, время получения `fetchedAt` в UTC и список `items`. Ссылка на источник может приходить в `source`, несколько ссылок в `sources`. Дата в выдаче относится к публикации или срезу. Подборки Reddit и Spotify могут отставать от текущей даты. Ранжирование на разных площадках устроено по-разному. Результаты TikTok «Рекомендации» могут содержать старые видео.

| Задача | Методы |
| --- | --- |
| Публикации и профили | telegram, channel, subtitles, tiktok, ttprofile, ttfeed, instagram, reddit, redditlinks, bluesky, pinterest, vimeo, dailymotion, hn |
| Комментарии | comments, bskyreplies, hncomments, hnsearch |
| Тренды | googletrends, googlenews, tttags, ttsongs, ttsounds, ttcreators, ytregional, ytchart, ytcountries, xtrends, spotifychart, bskytrends, reddittop, wikitop, gittrends, producthunt, apprank, podcasts, mastolinks, mastoposts |
| Хештеги Mastodon | trends, taghistory, tagfeed |
| Приложения и отзывы | playsearch, applesearch, playreviews, applereviews |
| Реклама | adsgoogle, adslinkedin |
| Видео | ttvideos, tttagrank, ttengagement, igvideos, ytvideos, videomix, ytshorts, ytshorttags, ytrising, ytdaily, yttrailers |
| История и подборки | xday, xhistory, xrelated, xcompare, xtags, googlehistory, googlestories, crosscharts, redditday, redditsearch, redditsubs |
| Цены перелётов | flightyear, flightoffers, flightdays |
| Анализ POST | sentiment, reviewstats, hashtags, growth, adstats, topicmatch, tagpairs, poststats |

Укажите страну в `q` для региональных чартов и в `country` для отзывов, поиска приложений, истории темы X и рекламы. Поиск по бренду может включать упоминания в тексте. Для Apple `selection=recent` означает ленту RSS, `selection=featured` означает отзывы со страницы приложения на случай пустого RSS. Во втором случае даты могут быть старыми. Одна выборка не отражает рейтинг приложения за всё время.

### Что есть помимо трендов

В [карте задач](https://tools.crrl.ru/social/#directory) можно найти площадку, увидеть доступные методы и понять, где покрытие частичное. В [проверенной версии README](https://github.com/cporter202/social-media-scraping-apis/blob/247a39d25b37ed6538db142c71416bbafa9dd440/README.md) три таблицы содержат 3 268, 397 и 979 строк. Из 4 644 строк осталось 3 815 разных идентификаторов `автор/сервис`. Из них 81 уже разобран в разделе трендов. В карте осталось 3 734 записи. Один и тот же сервис может относиться к нескольким темам.

В карте можно скачать CSV всех 3 734 записей или только отобранных тем. Во вкладке «Сервисы из каталога» фильтр по разделу работает вместе с поиском идентификатора. Во вкладке «Без API» отобраны строки, у которых нет привязки ни к одному методу. В JSON их индексы лежат в `withoutApi`. Для части задач есть отдельный инструмент на сайте, его адрес находится в `siteTool.url`. Для записей без темы в CSV поле методов остаётся пустым.

[Справочник directory.json](../../api/v1/social/directory.json) содержит массив `actors`. Каждая строка задаёт идентификатор, индекс массива `sections` и номер строки исходного README. В `groups` поле `matches` ссылается на индексы `actors`, `tools` содержит новые методы, `existing` ранее доступные, `gap` описывает ограничения. Записи без совпадений по правилам тем доступны по индексам `other`. Группировка по названиям даёт ориентир, полного функционального совпадения с каждым сервисом она не гарантирует. API Мультитула не вызывает Apify.

| Задача | Новые методы | Что передать |
| --- | --- | --- |
| Telegram | tgsearch, tgfeed, tgchannels, tgpost, tgtop, tglinks | Имя без @. Для tgpost укажите `telegram/400`. Для tgfeed и tgchannels до пяти имён через запятую |
| YouTube | ytsearch, ytchannels, ytinfo, ytplaylist, ytchanneltop | Запрос, ID ролика, ID плейлиста или ID канала UC… по методу |
| Instagram, TikTok, Threads, X | igprofiles, igposts, igpreview, ttinfo, ttcompare, threads, xpost | До четырёх имён в сравнении. Для публикации Instagram нужен короткий код, для TikTok путь `@имя/video/ID`, для X путь `имя/status/ID` |
| Видеоплощадки | dmsearch, dmfeed, vimeofeed, peersearch | Текст поиска, имя пользователя Dailymotion или название канала Vimeo |
| Bluesky | bskyfind, bskyprofile, bskyfeeds, bskytop | Имя для поиска или доменное имя профиля без @ |
| Mastodon | mastofind, mastofeed, mastodiscuss, mastotags | Поисковая фраза, аккаунт, ID записи на mastodon.social или тег без # |
| Публикации | newssearch, suggest, mediumtag, mediumauthor, substack, wikisearch, flickr | Тема, тег или имя автора. Для Substack используйте имя поддомена |
| Проекты и вакансии | gitsearch, gitreleases, gitcontributors, jobs, companyjobs | Запрос, `owner/repo`, фильтр из ленты Jobicy или имя доски вакансий. Для jobs значение all отключает фильтр |
| Steam | steamsearch, steamgame, steamreviews | Название или ID игры. Язык отзывов задаётся в kind, вердикт автора хранится отдельно от оценок |
| Подкасты и альбомы | podsearch, episodes, albums | Запрос или collectionId для episodes. Выберите тот же магазин Apple в country |
| Кино и сериалы | imdbsearch, moviedetails, showsearch, showepisodes | Название, imdbId или showId. До 500 серий за запрос |
| Карта и поездки | citysearch, airports, airdistance, places, wikinear | Название города, ID GeoNames или пара широта,долгота. Для airdistance нужны два кода IATA через дефис |
| Бренды | brandfind, brandlinks, brandaudience | Укажите название, затем код Wikidata, например Q23548. Поиск по имени может вернуть одноимённые статьи |
| Facebook, Snapchat, Twitch | fbpages, snapprofile, snapspotlight, twitch | Имя без @. Для Facebook до трёх страниц через запятую |
| Discord, Linktree | discord, linktree | Код публичного приглашения или имя профиля Linktree |
| Pinterest, Tumblr, Letterboxd | pinboards, pinfeed, tumblr, letterboxd | Имя профиля. Для пинов укажите значение поля board, например etsy/home-decor |
| Bilibili | bilivideo, bilipopular | BV-код ролика или номер страницы 1–50 |
| Urban Dictionary | urban | Английское выражение. Определения и примеры написали посетители словаря |
| Встречи и конференции | wpmeetups, conferences | Город для встреч WordPress. Для конференций год с 2013 до следующего, тема в kind, например javascript |
| Обработка POST | captiontext, domains, posthours | Текст SRT/VTT, публикации со ссылками или даты с часовым поясом |

[Найти организацию](https://tools.crrl.ru/api/v1/social/?tool=brandfind&q=Microsoft) · [Её аккаунты](https://tools.crrl.ru/api/v1/social/?tool=brandlinks&q=Q2283) · [Замеры аудитории](https://tools.crrl.ru/api/v1/social/?tool=brandaudience&q=Q2283)

- `fbpages` показывает число подписчиков и обсуждений из открытой карточки Facebook. Если она недоступна, проверяется точное совпадение свойства [P2013](https://www.wikidata.org/wiki/Property:P2013) в Wikidata. В таком случае `provider=Wikidata`, в `recordUrl` записан источник, а счётчики равны `null`.
- `brandlinks` и `brandaudience` предназначены для организаций и проектов. Ссылки берутся из Wikidata без проверки владения аккаунтами. История содержит только замеры [P8687](https://www.wikidata.org/wiki/Property:P8687) с точной датой и одной указанной площадкой или учётной записью. Пропуски не заполняются.
- `discord` показывает приблизительные значения из открытой карточки приглашения. `twitch` отличает завершённый эфир от текущего. Длительность активного эфира указана в секундах. С учётом кеширования на обеих сторонах статус может запаздывать примерно на 15 минут.
- `wpmeetups` передаёт моменты времени с часовым поясом UTC. В `conferences` начальный и последний дни включены в диапазон. На сайте можно скачать отфильтрованное расписание в ICS. Для этого не нужен доступ к личному календарю.

При запросе `tgsearch` обязательна фраза `term`. Передавайте её и на следующих страницах. Для `tgfeed` этот фильтр необязателен. У методов работы с несколькими аккаунтами проверьте `unavailable`. Если часть источников не ответила, итоговая выдача неполная. Ноль просмотров и отсутствующий счётчик (`null`) различаются.

```php
<?php
require __DIR__.'/Client.php';
$client = new Multitool\Social\Client();

$archive = iterator_to_array($client->telegram('telegram', maxPages: 2, term: 'bot'), false);
$posts = $client->fetch('tgfeed', 'telegram,trydarkside');
$places = $client->fetch('places', 'Москва', kind: 'museum');
$jobs = $client->fetch('companyjobs', 'linear', kind: 'ashby');
$subtitles = $client->captions("WEBVTT\n\n00:00:01.100 --> 00:00:02.500\nПример\n", 'vtt');
$hours = $client->analyze('posthours', [['date'=>'2026-03-05T12:15:00+03:00','views'=>80]]);
$links = $client->analyze('domains', ['https://tools.crrl.ru/social/']);
```

- `captiontext` принимает `{"format":"srt","text":"…"}` или `format=vtt` с полным текстом субтитров в UTF-8. До 5 000 реплик, 512 КиБ вместе с JSON. Время в `startMs` и `endMs` указано в миллисекундах. Стили исходного файла в текст не входят.
- `domains` считает ссылки с http и https. `occurrences` показывает общее число упоминаний домена без www, `posts` число разных строк, `share` процент строк с этим доменом. Выводятся первые 500 доменов.
- `posthours` группирует даты ISO 8601 по часам UTC. В поле `date` обязателен часовой пояс. Просмотры `views` или `views_count` можно пропустить. `sampleSize` учитывает только известные счётчики. При пустой выборке счётчиков среднее и сумма равны `null`.
- Список значений `kind` и `country` в catalog.json зависит от метода. По умолчанию используется первый вариант. Например, для мест доступны museum, art, sights, hotel, hostel, cafe, food, park и theatre. Радиус поиска 2 км, до 35 мест из ответа OpenStreetMap. Если названия совпадают, уточните город по ID из citysearch.
- Методы с открытыми лентами возвращают доступную выборку. IG сравнивает до шести видимых постов профиля, включая закреплённые. Пропущенные реакции и нулевое число подписчиков не подменяются значениями по умолчанию.

Источники и открытые реализации для проверки форматов — [Wikidata SDK](https://github.com/maxlath/wikibase-sdk), [Discord](https://github.com/discord/discord-api-docs/blob/main/developers/resources/invite.mdx), [DecAPI для Twitch](https://github.com/Decicus/DecAPI), [WordPress Community Events](https://github.com/WordPress/wordpress-develop/blob/trunk/src/wp-admin/includes/class-wp-community-events.php), [Confs.tech](https://github.com/tech-conferences/conference-data), [RSSHub](https://github.com/DIYgod/RSSHub), [Letterboxd RSS](https://github.com/janw/letterboxd-rss), [Bilibili API](https://github.com/Nemo2011/bilibili-api) и [Urban Dictionary API](https://github.com/urbandictionary-api/spec). Адаптеры находятся в файлах `catalog_*.py`. Для запуска адаптеров не нужно устанавливать эти проекты отдельно.

Для новых методов используем публичные данные и собственные адаптеры. Справочник городов собран из [GeoNames](https://www.geonames.org/) через [geonamescache](https://github.com/yaph/geonamescache), аэропорты из [AirportsData](https://github.com/mborsetti/airportsdata). Субтитры разбирает [pysubs2](https://github.com/tkarabela/pysubs2). При повторном использовании данных сохраняйте указание источника, в частности [© участники OpenStreetMap](https://www.openstreetmap.org/copyright), [GeoNames, CC BY](https://www.geonames.org/), [TVmaze, CC BY-SA](https://www.tvmaze.com/api) и [Jobicy](https://github.com/Jobicy/remote-jobs-api). На результаты других источников распространяются условия соответствующих площадок.

### Сообщества, подписки и цены

| Задача | Методы | Как читать результат |
|---|---|---|
| ВКонтакте | [vkgroup](https://tools.crrl.ru/social/#vkgroup), [vkposts](https://tools.crrl.ru/social/#vkposts) | Передайте номер сообщества, например `22822305`. [Виджет VK](https://vk.com/widget_community.php?gid=22822305&mode=2&wide=1&width=450&height=500) показывает только доступные записи. Закреплённая запись может оказаться старше остальных. |
| Одноклассники | [okgroup](https://tools.crrl.ru/social/#okgroup), [okposts](https://tools.crrl.ru/social/#okposts) | Короткое имя или путь вида `group/50582132228315`. В `timeLabel` сохраняется текст со страницы. Относительное время не подменяем точной датой. |
| Группы двух площадок | [groupcompare](https://tools.crrl.ru/social/#groupcompare), [communityfeed](https://tools.crrl.ru/social/#communityfeed) | От двух до четырёх разных групп через запятую. В ленте необязательный `term` отбирает строки по фразе. Записи идут по группам. В `unavailable` перечислены недоступные источники. |
| Patreon | `patreontop`, `patreon` | Передайте категорию или имя. Различайте платные и все подписки. При публикации данных сохраните ссылку на [Graphtreon](https://graphtreon.com/terms) из поля `source`. |
| Сайты и дизайн | `behance`, `wpplugins`, `wpthemes`, `wppatterns`, `atlassian` | Подборка редакции [Behance](https://www.behance.net/feeds/projects), [плагины](https://wordpress.org/plugins/), темы и [блоки](https://github.com/WordPress/pattern-directory) WordPress, приложения [Atlassian Marketplace](https://developer.atlassian.com/platform/marketplace/searching-for-apps-using-json/). Поиск Behance идёт внутри текущей подборки. |
| Книги | `books`, `bookeditions`, `applebooks` | Из поиска [Open Library](https://github.com/internetarchive/openlibrary-client) передайте `workId` в запрос изданий. В [Apple Books](https://developer.apple.com/library/archive/documentation/AudioVideo/Conceptual/iTuneSearchAPI/) цена зависит от региона. |
| Товары и цены | `products`, `foodprices`, `pricestats` | [Open Prices](https://github.com/openfoodfacts/open-prices) публикует наблюдения добровольцев. Цены зависят от магазина и даты. Последние 50 наблюдений могут не содержать весь ассортимент. Указывайте источник и лицензию ODbL. |
| Игры | `gamedeals` | Цены в долларах США. Для перехода к продавцу используйте переданный в `url` адрес [CheapShark](https://apidocs.cheapshark.com/). |
| Жильё в США | `realty`, `rents` | [Realtor.com](https://www.realtor.com/research/data/) даёт медианную цену предложения. [Zillow](https://www.zillow.com/research/data/) даёт индекс месячной аренды ZORI. Для конкретной агломерации укажите, например, `Austin, TX`. Изменение в `changePct` рассчитано год к году. |

В сравнении групп поле `observed` показывает число постов с открытым счётчиком лайков. Среднее `avgReactions` учитывает нули и пропускает скрытые значения. Поле `rounded` отмечает округлённый счётчик подписчиков. В `memberLabel` остаётся исходная надпись.

```php
$groups = 'vk:22822305,ok:ok';
$comparison = $client->fetch('groupcompare', $groups);
$posts = $client->fetch('communityfeed', $groups, term: 'видео');
$prices = $client->fetch('foodprices', '3017620422003');
if ($prices['items']) {
    $stats = $client->analyze('pricestats', $prices['items']);
}
```

В собственном запросе `pricestats` передайте до 500 строк в массиве `items`. Каждая строка содержит `barcode` из 4–24 цифр в кавычках, трёхбуквенную `currency`, число `amount` от 0 до 1 000 000 000 и при наличии двухбуквенный `countryCode`. Максимум, минимум и медиана считаются по каждой комбинации штрихкода, страны и валюты. Пересчёта в другую валюту нет.

Для `places` добавлены варианты `kind` для проката авто (`carhire`), велосипедов (`bicycle`), заправок (`fuel`), зарядок (`charge`), железнодорожных станций (`station`), паромов (`ferry`) и супермаркетов (`grocery`). Общие таблицы по жилью обновляются раз в шесть часов, названия магазинов игр раз в сутки. При частых запросах к [Open Library](https://openlibrary.org/developers/api) действует общая пауза не менее секунды между обращениями к источнику.

При перегрузке геопоиска `wikinear` ищет объекты с координатами через [Wikidata](https://www.mediawiki.org/wiki/Wikidata_Query_Service/User_Manual). В выдачу попадают только ссылки на статьи выбранной языковой версии Википедии в радиусе 5 км. При этом `source` содержит `https://query.wikidata.org/`. Координаты и набор статей в двух каталогах могут отличаться.

### Поиск по слову, профилю или ссылке

В открытых лентах Pinterest можно искать **внутри** конкретного профиля или доски. Для списка пинов передайте логин в `pinterest`. Для списка досок передайте его в `pinboards`. Полученное поле `board` передайте в `pinfeed`. Необязательный параметр `term` отбирает совпадения в описании пина или названии доски без учёта регистра. Пустая выборка при HTTP 200 означает, что фразы в доступной части ленты не было. Сайт открывает общий поиск Pinterest на самой площадке.

```php
$pins = $client->fetch('pinfeed', 'etsy/home-decor', term:'home');
$photos = $client->fetch('photosearch', 'японский сад');
$illustrations = $client->fetch('wikiimages', 'Сад камней', kind:'ru');
```

Поиск `photosearch` берёт первую публичную страницу Flickr по фразе, а `flickr` ищет по одной метке. Метод `wikiimages` возвращает до 40 растровых иллюстраций по заголовку статьи. Доступны языки ru, en, de, fr и es. Поле `images` содержит ссылки на изображения, `url` ведёт к источнику. Условия использования смотрите на странице файла. При реализации сверялись с [адаптером SearXNG](https://github.com/searxng/searxng/blob/master/searx/engines/flickr_noapi.py) и [примером MediaWiki](https://www.mediawiki.org/wiki/API:REST_API/Reference/Sample_code:Get_files_on_page).

Если сервер не распознал данные для поля поиска, в ответе HTTP 400 приходят `field`, `hint` и `example`. Для формы подходит подсказка `hint`, в `example` лежит корректный пример. Поле `error` сохранено для старых клиентов. Можно передавать ссылки на профили и доски Pinterest, посты и каналы Telegram, видео RuTube, Shorts и плейлисты YouTube, страницы приложений в App Store, Google Play и Steam. Адрес разбирается локально. Сервер извлекает идентификатор и обращается только к источнику выбранного метода. Для автоматических запросов используйте идентификаторы из [каталога](../../api/v1/social/catalog.json).

### Видео, публикации, образование и события

| Методы | Как использовать |
| --- | --- |
| `rusearch`, `ruchannel` | Найдите ролик по теме или укажите номер канала RuTube. В выдаче есть `videoKey` и `channelId`. |
| `ruvideo`, `rucomments` | Передайте `videoKey` для получения сведений о ролике или первой страницы открытых комментариев. Идентификаторы комментариев передаются строкой. |
| `pressfeed` | Выберите wired, aljazeera, newyorker, vogue или dining. Параметр `term` ищет подстроку в заголовках текущего RSS. |
| `mitcourses`, `coursera` | Поиск по теме. Для MIT задайте `kind=course`, `video` или `all`. В результатах есть ссылки на страницы материалов. |
| `tasty`, `ingredients` | Укажите блюдо на английском. Передайте найденный `recipeKey` для списка ингредиентов в единицах оригинала. |
| `nhlgames`, `nhlstandings` | Дата в формате ГГГГ-ММ-ДД или `now` по времени Нью-Йорка. Календарь на неделю содержит время начала в UTC. С сайта его можно сохранить в ICS. Таблица отражает состояние на указанную дату. |

Ориентиры реализации — [клиент RuTube](https://github.com/rutube/php-api-client), [MIT Learn](https://github.com/mitodl/mit-learn), [Recipe Scrapers](https://github.com/recipe-scrapers/recipe-scrapers) и [SportsDataverse](https://github.com/sportsdataverse/sportsdataverse-py/blob/main/sportsdataverse/nhl/nhl_api_web.py).

### География, погода, транспорт и валюты

- `countries` принимает до 15 кодов стран ISO через запятую или `all`. `postal` принимает страну и индекс, например `RU 101000`. Координаты из [Zippopotam.us](https://github.com/zippopotamus/zippopotamus) приблизительны и не определяют дом.
- Для `weather` и `weatherdays` передайте название города или ID из `citysearch`. При совпадении имён выбирается самый населённый город из справочника. Первый метод возвращает до 24 ближайших точек почасового прогноза. Второй группирует точки по местной дате на срок до семи дней. За сегодня остаются только будущие точки. Поле `forecastPoints` показывает их число. Обновление прогноза происходит не чаще раза в три часа с учётом срока действия данных источника. При повторном использовании сохраняйте подпись `credit` и ссылку `licenseUrl`. Данные [MET Norway](https://api.met.no/weatherapi/locationforecast/2.0/documentation), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), выборка и сводка Мультитула.
- `carmodels` ищет модели по марке и году, например `Toyota 2024`. `cartypes` получает категории по точному названию марки из [справочника vPIC](https://vpic.nhtsa.dot.gov/api/).
- `rates` возвращает курс [Банка России](https://www.cbr.ru/development/SXML/) с датой действия. Для списка валют укажите `USD,EUR,CNY,JPY` или `all`. В `ratehistory` передаётся один код иностранной валюты. Период составляет 30 календарных дней до даты курса включительно. В выходные отдельной записи может не быть. `unitRub` равно `nominalRub`, делённому на `nominal`. `currencycalc` по запросу `100 USD RUB` умножает сумму на отношение двух курсов за единицу и округляет до двух знаков. Банковские комиссии и розничные курсы в расчёт не входят.

### Как работать с трендами

[Карта 81 позиции](https://tools.crrl.ru/social/#reference) объединяет похожие задачи по площадкам. В [машиночитаемой версии](../../api/v1/social/alternatives.json) у каждой группы в `groups` есть список `tasks`. Поле `actors` содержит идентификаторы внешних сервисов, `scope` описывает границы замены. В `examples` указаны метод HTTP, адрес и тело для POST. Для поиска по названию переберите `groups[].tasks[].actors`. Значение `coverage: partial` означает пересечение функций, `unavailable` означает отсутствие рабочего аналога. Платные сервисы Apify не вызываются.

| Задача | Метод и параметры | Что возвращается |
| --- | --- | --- |
| Видео по теме | `ttvideos`, `igvideos`, `ytvideos`. Значения `q` приведены в `choices` | До десяти публикаций из [ContentScout](https://contentscout.co/trending/tiktok/) за неделю. У YouTube лайки и комментарии могут быть неизвестны |
| Сравнение сетей | `videomix&q=food`, также beauty, fitness, music, parenting, travel | Места внутри трёх отдельных топов TikTok, Instagram и YouTube. Сумма просмотров не определяет уникальную аудиторию |
| Теги и авторы TikTok | `tttagrank&q=food`, `ttengagement&q=RU` | Первый метод считает теги в роликах подборки один раз на публикацию. Второй ранжирует авторов по средним показателям роликов. `shareRate` считает репосты отдельно |
| YouTube Shorts | `ytshorts`, `ytshorttags`, `ytrising`. Передайте `q=ALL` или код из списка стран | Ролики, теги и каналы из [ChartsList](https://chartslist.com/youtube/shorts/). `viewsPerHour` означает скорость просмотров в час |
| Видео и трейлеры | `ytdaily`, `yttrailers` | Суточный прирост просмотров по ChartsList и свежие трейлеры одного канала [Rotten Tomatoes Trailers](https://www.youtube.com/channel/UCi8e0iOVk1fEOogdfu4YgfA). Для трейлеров просмотры делятся на возраст ролика в часах, минимум один час |
| Темы X | `xday&q=RU`, `xhistory&q=top&country=RU`, `xtags&q=RU` | Открытые рейтинги [Vlivetricks](https://twitter-trends.vlivetricks.com/russia) за сутки. Число срезов зависит от региона, время приблизительное. Значение `top` выбирает лидера, другое значение ищет тему целиком. Кодируйте # как %23. Пропуски позиций и недоступное число публикаций передаются как null. В `xtags` суммируем 51 минус место тега за каждый срез, `hours` считает разные часы UTC с наблюдениями |
| Регионы X | `xcompare&q=RU-moscow&country=RU-saint-petersburg` | Введите два разных региона из справочника с учётом регистра. В ответе `rankA` и `rankB` относятся к первому и второму регионам. Разница равна `rankB - rankA` и отсутствует, если тема попала только в один топ. Срезы могут быть сделаны в разное время |
| Совпадения в X | `xrelated&q=top&country=RU` | Процент совпадения равен 100 × число срезов с обеими темами / число срезов хотя бы с одной темой. Результат ограничен 100 соседними темами. Совпадение по времени не устанавливает тематическую связь |
| Google | `googlestories&q=RU`, `googlehistory&q=rising` | [Новости по запросам](https://trends.google.com/trending/rss?geo=RU) и архив США за 48 часов из [TrendingTopics](https://github.com/mzaiger/TrendingTopics). Выберите fresh для новых тем, volume для объёма или rising для роста относительно среза 4 часа назад |
| Топы страны | `crosscharts&q=RU` | По 10 позиций Google, X и YouTube. В ответе поле `sources` содержит три ссылки. Место относится к одной сети |
| Reddit | `redditday&q=latest`, `redditsearch&q=r/pics`, `redditsubs&q=week` | [Дневные списки r/all](https://github.com/mgerb/top-of-reddit). Можно передать прошедшую дату YYYY-MM-DD с 2020 года. У архива бывают пропуски. За семь дней поиск находит слова в заголовке и названии сообщества или точное r/имя. Повторные публикации с одним URL считаются один раз по наибольшему баллу. Для сводки за день укажите day |
| Авиабилеты | `flightyear&q=MOW-LED`, `flightoffers&q=MOW-LED`, `flightdays&q=STN-DUB-next` | Два разных кода IATA. [Авиасейлс](https://www.aviasales.ru/routes/mow/led) показывает помесячные цены и примеры билетов. [Ryanair](https://github.com/2BAD/ryanair/blob/master/docs/fares.md) возвращает цены по дням на текущий, следующий или третий месяц (now, next, later). Сверяйте валюту, дату, багаж и цену при бронировании |

Цифры, сокращённые площадкой до тысяч или миллионов, разворачиваются до приближённого значения. Время среза отражает поле `snapshot`, если оно есть. Для нулевого числа просмотров или неизвестных реакций `engagement` равно `null`. Время `fetchedAt` относится к получению данных сервером Мультитула.

### Расчёты

Для анализа выборок отправляйте JSON с массивом `items`. Все методы возвращают `items`. У `domains`, `posthours` и `captiontext` результат приходит без `summary`. Лимит составляет 512 КиБ на весь запрос, от 1 до 500 записей в каждом массиве и до 4 000 символов на текст. При обработке на сервере посторонние поля отбрасываются. Тело запроса не пишется в кеш. Передавать персональные данные для подсчётов не требуется.

- `tagpairs` принимает тексты и находит до 500 пар хештегов. В каждом посте учитываются первые 24 разных тега. `share` показывает долю всех постов с обоими тегами, `overlap` делит число таких постов на число постов хотя бы с одним из двух тегов. Обе величины в процентах.
- `topicmatch` группирует похожие заголовки по первым 20 значимым словам и проверяет совпадение чисел. Используются [RapidFuzz](https://github.com/rapidfuzz/RapidFuzz) и Snowball. Порог сходства с первым заголовком группы равен 87 из 100, для короткой строки требуется точное совпадение. В `rowIds` указаны номера строк с единицы. Проверьте найденные группы перед объединением.
- `poststats` принимает целые `likes`, `comments`, `views` от 0 до 10¹² и необязательный `text`. `engagement` = 100 × (лайки + комментарии) / просмотры. `weightedER` рассчитывается по суммам для публикаций с просмотрами и отсутствует при нулевом знаменателе.
- `sentiment` принимает строки или объекты с полем `text`. Тон оценивается по словарю и правилам на русском, через VADER на английском. Это приблизительная оценка, особенно для сарказма, смешанных языков и профессиональной лексики. Вопросом считается строка со знаком вопроса. Повтором считается совпадение после нормализации регистра и пробелов. Частые слова считаются по числу документов, а не вхождений.
- `reviewstats` принимает объекты с целым `rating` от 1 до 5 и необязательным `text`. В сводке есть средняя оценка, распределение и частые слова в отзывах на 1–2 звезды.
- `hashtags` возвращает до 500 тегов. `count` показывает число публикаций, `occurrences` учитывает повторы внутри одной публикации, `share` показывает процент публикаций с тегом.
- `growth` принимает два массива строк или объектов с `text`. Передайте прошлый период в `previous`, текущий в `items`. Разница `delta` равна 100 × (доля документов с термином сейчас − доля ранее). При числе терминов свыше 500 возвращаются первые и последние 250 строк рейтинга.
- `adstats` принимает объекты из рекламных методов. Нужен хотя бы один из атрибутов `advertiser`, `format`, `cta`, `status` длиной до 256 символов. Процент рассчитывается от всей выборки. Отсутствующие значения не дополняются.

### Ошибки и ограничения

30 запросов в минуту с одного IP, до трёх одновременно на сервисе. Для хештегов Mastodon признак `exactOnly=true` означает, что при временном сбое поиска показана статистика точного тега через [API тегов](https://docs.joinmastodon.org/methods/tags/). Кеш GET до 10 минут. При временном сбое поиска в Википедии, Mastodon или YouTube методы `wikinear`, `wikisearch`, `mastotags`, `ytchannels` и `ytsearch` могут вернуть предыдущую выдачу за последний час с `stale=true` и исходной датой `fetchedAt`. POST без кеша. У дополнительных источников действуют общие ограничения для запросов без кеша. GitHub допускает в этом сервисе 45 обращений за час, каталог Apple 15 за минуту, новые методы Instagram и групповые запросы Telegram по 12 за минуту, поиск мест 2 за 8 секунд. За минуту разрешены 6 запросов к Facebook, 10 к Twitch, 12 к новым методам Pinterest, по 15 к Snapchat и Bilibili и 18 к Wikidata. Лента Jobicy обновляется не чаще раза в час. Между новыми обращениями к каждой рекламной библиотеке выдерживается пауза. При 429 ориентируйтесь на `Retry-After` в секундах. Ошибки API возвращают JSON с полем `error`. Код 400 означает неверные параметры, 422 — неподходящий формат записей или отсутствие публичной карточки, 405 — метод, 413 — размер, 415 — тип содержимого. При 502, 503 и 504 повторите запрос позже. Пустой массив означает, что по запросу нет доступных записей в ответе источника.

## Развёртывание

Перед публикацией запустите `php server/social/insights/test_input.php` из корня проекта. Проверка примеров и адресов не обращается к площадкам.

Инструкции рассчитаны на Ubuntu, PHP 8.3 с DOM и cURL, включённый proc_open, Python 3.12 и Node.js 20. Скопируйте `api/v1/social/` и `social/` в соответствующие папки сайта. Файлы `server/` и окружения остаются вне web-корня. Из каталога `server/social` на сервере выполните следующее.

```bash
python3 -m venv /opt/mt-social29
/opt/mt-social29/bin/pip install -r requirements.txt
install -m 644 feed.py extra.py /opt/mt-social29/
install -d -m 700 -o www-data -g www-data /var/cache/mt-social29

python3 -m venv /opt/mt-insights29
/opt/mt-insights29/bin/pip install -r insights/requirements.txt
install -d -m 755 /opt/mt-insights29/adlib
install -m 644 insights/{worker.py,analyze.py,sources.py,extra_sources.py,trend_*.py,catalog_*.py,build_places.py,ads.mjs,test_insights.py,test_trends.py,test_catalog.py,test_extra.py,test_more.py,package.json,package-lock.json} /opt/mt-insights29/adlib/
cd /opt/mt-insights29/adlib
../bin/python -I build_places.py places.sqlite.new
chmod 644 places.sqlite.new
mv -- places.sqlite.new places.sqlite
npm ci --ignore-scripts --no-audit --no-fund
runuser -u www-data -- ../bin/python -I test_insights.py
runuser -u www-data -- ../bin/python -I test_trends.py
runuser -u www-data -- ../bin/python -I test_catalog.py
runuser -u www-data -- ../bin/python -I test_extra.py
runuser -u www-data -- ../bin/python -I test_more.py
```

Справочник SQLite создаётся один раз при установке или смене версии исходных данных. При обновлении оставьте старую базу доступной до успешной сборки новой. Для пересборки карты задач в корне проекта выполните `python3 server/social/insights/directory.py`. Можно передать путь к локальному README. Скрипт проверяет контрольную сумму и совпадение набора трендов перед записью.

Обработчики X делят обезличенный кеш на регион в файлах `places-*`. Срок действия пять минут. Формулировки поисковых запросов в этот кеш не записываются.

Проверьте пути к PHP-обработчикам, бинарным файлам и права на кеш. Удаляйте файлы `data-*` старше часа в каталоге кеша. Для обновления спецификаций и ZIP после изменения каталога, клиента, примеров или документации запустите в корне проекта `python3 server/social/insights/export_api.py --search`. Параметр `--search` обновляет ссылки методов в общем поиске Мультитула и сохраняет остальные записи. Данные для примеров и пути API не требуют токенов. Компонент рекламы запускается только с провайдером local.

## Источники и библиотеки

[Исходный каталог](https://github.com/cporter202/social-media-scraping-apis) содержит внешние сервисы Apify, включая платные. В разделе трендов сгруппирована 81 позиция с trend в названии на дату проверки 29 декабря 2026 года. Внешние сервисы из этого списка не вызываются автоматически.

[Google Play Scraper](https://github.com/JoMingyu/google-play-scraper) · [Adscope](https://github.com/social-freak-ltd/adscope) · [VADER](https://github.com/cjhutto/vaderSentiment) · [Snowball](https://github.com/snowballstem/snowball) · [TrendingTopics](https://github.com/mzaiger/TrendingTopics) · [Hacker News Search](https://hn.algolia.com/api) · [Mastodon](https://docs.joinmastodon.org/methods/trends/) · [YouTube Transcript API](https://github.com/jdepoix/youtube-transcript-api) · [YouTube Comment Downloader](https://github.com/egbertbouman/youtube-comment-downloader) · [PapaParse](https://github.com/mholt/PapaParse)

В браузере CSV читается через PapaParse. Файл остаётся на устройстве. После выбора действия сервер получает только поля, которые видны в форме анализа. Для YouTube требуется открытый доступ к комментариям или субтитрам. Плеер TikTok зависит от настроек автора.
