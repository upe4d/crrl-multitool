# Соцсети и аналитика

[Рабочий интерфейс](https://tools.crrl.ru/social/) · [Тренды](https://tools.crrl.ru/social/#googletrends) · [Документация](https://tools.crrl.ru/social/#api) · [Список методов](https://tools.crrl.ru/api/v1/social/)

В API 72 метода GET для открытых данных и 8 методов POST для анализа. Внешние ключи не нужны. В [каталоге параметров](../../api/v1/social/catalog.json) для каждого метода указаны пример, допустимые параметры выбора, регион и поля результата. Скачайте [OpenAPI 3.0](../../api/v1/social/openapi.json) или импортируйте [коллекцию Postman](../../api/v1/social/social.postman_collection.json). В Postman можно поменять переменную `baseUrl`.

## PHP без Composer

[Скачать комплект PHP](../../api/v1/social/multitool-social-php.zip) · [Пример запуска](insights/example.php)

В архиве есть клиент, десять примеров в одном файле, справочник, карта аналогов, OpenAPI и коллекция Postman. Для готового сайта достаточно подключить `Client.php` через `require`. Для проверки из консоли распакуйте архив и выполните в его папке одну из команд.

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
```

Первая команда вернёт поисковые тренды. Вторая запросит до двух страниц канала `telegram`. Вместо второго `telegram` можно подставить имя другого открытого канала без `@`. Третья команда получит отзывы из Google Play и рассчитает среднюю оценку по выборке. Четвёртая сравнит частоту тем в двух наборах текстов. Остальные команды покажут историю темы X, найдут посты Reddit, вернут помесячные цены и рассчитают вовлечённость роликов сразу на нескольких площадках. Команда `cities` сравнит Москву и Санкт-Петербург, а `related` покажет соседние темы лидера российского топа. Результат выводится в JSON, ошибки идут в stderr.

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

Отправляйте JSON с массивом `items`. Ответ содержит `summary` и `items`. Лимит составляет 512 КиБ на весь запрос, от 1 до 500 записей в каждом массиве и до 4 000 символов на текст. При обработке на сервере посторонние поля отбрасываются. Тело запроса не пишется в кеш. Передавать персональные данные для подсчётов не требуется.

- `tagpairs` принимает тексты и находит до 500 пар хештегов. В каждом посте учитываются первые 24 разных тега. `share` показывает долю всех постов с обоими тегами, `overlap` делит число таких постов на число постов хотя бы с одним из двух тегов. Обе величины в процентах.
- `topicmatch` группирует похожие заголовки по первым 20 значимым словам и проверяет совпадение чисел. Используются [RapidFuzz](https://github.com/rapidfuzz/RapidFuzz) и Snowball. Порог сходства с первым заголовком группы равен 87 из 100, для короткой строки требуется точное совпадение. В `rowIds` указаны номера строк с единицы. Проверьте найденные группы перед объединением.
- `poststats` принимает целые `likes`, `comments`, `views` от 0 до 10¹² и необязательный `text`. `engagement` = 100 × (лайки + комментарии) / просмотры. `weightedER` рассчитывается по суммам для публикаций с просмотрами и отсутствует при нулевом знаменателе.
- `sentiment` принимает строки или объекты с полем `text`. Тон оценивается по словарю и правилам на русском, через VADER на английском. Это приблизительная оценка, особенно для сарказма, смешанных языков и профессиональной лексики. Вопросом считается строка со знаком вопроса. Повтором считается совпадение после нормализации регистра и пробелов. Частые слова считаются по числу документов, а не вхождений.
- `reviewstats` принимает объекты с целым `rating` от 1 до 5 и необязательным `text`. В сводке есть средняя оценка, распределение и частые слова в отзывах на 1–2 звезды.
- `hashtags` возвращает до 500 тегов. `count` показывает число публикаций, `occurrences` учитывает повторы внутри одной публикации, `share` показывает процент публикаций с тегом.
- `growth` принимает два массива строк или объектов с `text`. Передайте прошлый период в `previous`, текущий в `items`. Разница `delta` равна 100 × (доля документов с термином сейчас − доля ранее). При числе терминов свыше 500 возвращаются первые и последние 250 строк рейтинга.
- `adstats` принимает объекты из рекламных методов. Нужен хотя бы один из атрибутов `advertiser`, `format`, `cta`, `status` длиной до 256 символов. Процент рассчитывается от всей выборки. Отсутствующие значения не дополняются.

### Ошибки и ограничения

30 запросов в минуту с одного IP, до трёх одновременно на сервисе. Кеш GET до 10 минут. POST без кеша. Между новыми обращениями к каждой рекламной библиотеке выдерживается пауза. При 429 ориентируйтесь на `Retry-After` в секундах. Ошибки API возвращают JSON с полем `error`. Коды 400 и 422 означают неверные параметры или записи, 405 — метод, 413 — размер, 415 — тип содержимого. При 502, 503 и 504 повторите запрос позже. Пустой массив означает, что по запросу нет доступных записей в ответе источника.

## Развёртывание

Инструкции рассчитаны на Ubuntu, PHP 8.3 с DOM и cURL, включённый proc_open, Python 3.12 и Node.js 20. Скопируйте `api/v1/social/` и `social/` в соответствующие папки сайта. Файлы `server/` и окружения остаются вне web-корня. Из каталога `server/social` на сервере выполните следующее.

```bash
python3 -m venv /opt/mt-social29
/opt/mt-social29/bin/pip install -r requirements.txt
install -m 644 feed.py extra.py /opt/mt-social29/
install -d -m 700 -o www-data -g www-data /var/cache/mt-social29

python3 -m venv /opt/mt-insights29
/opt/mt-insights29/bin/pip install -r insights/requirements.txt
install -d -m 755 /opt/mt-insights29/adlib
install -m 644 insights/{worker.py,analyze.py,sources.py,extra_sources.py,trend_*.py,ads.mjs,test_insights.py,test_trends.py,package.json,package-lock.json} /opt/mt-insights29/adlib/
cd /opt/mt-insights29/adlib
npm ci --ignore-scripts --no-audit --no-fund
runuser -u www-data -- ../bin/python -I test_insights.py
runuser -u www-data -- ../bin/python -I test_trends.py
```

Обработчики X делят обезличенный кеш на регион в файлах `places-*`. Срок действия пять минут. Формулировки поисковых запросов в этот кеш не записываются.

Проверьте пути к PHP-обработчикам, бинарным файлам и права на кеш. Удаляйте файлы `data-*` старше часа в каталоге кеша. Для обновления спецификаций и ZIP после изменения каталога, клиента, примеров или документации запустите в корне проекта `python3 server/social/insights/export_api.py --search`. Параметр `--search` обновляет ссылки методов в общем поиске Мультитула и сохраняет остальные записи. Данные для примеров и пути API не требуют токенов. Компонент рекламы запускается только с провайдером local.

## Источники и библиотеки

[Исходный каталог](https://github.com/cporter202/social-media-scraping-apis) содержит внешние сервисы Apify, включая платные. В разделе трендов сгруппирована 81 позиция с trend в названии на дату проверки 29 декабря 2026 года. Внешние сервисы из этого списка не вызываются автоматически.

[Google Play Scraper](https://github.com/JoMingyu/google-play-scraper) · [Adscope](https://github.com/social-freak-ltd/adscope) · [VADER](https://github.com/cjhutto/vaderSentiment) · [Snowball](https://github.com/snowballstem/snowball) · [TrendingTopics](https://github.com/mzaiger/TrendingTopics) · [Hacker News Search](https://hn.algolia.com/api) · [Mastodon](https://docs.joinmastodon.org/methods/trends/) · [YouTube Transcript API](https://github.com/jdepoix/youtube-transcript-api) · [YouTube Comment Downloader](https://github.com/egbertbouman/youtube-comment-downloader) · [PapaParse](https://github.com/mholt/PapaParse)

В браузере CSV читается через PapaParse. Файл остаётся на устройстве. После выбора действия сервер получает только поля, которые видны в форме анализа. Для YouTube требуется открытый доступ к комментариям или субтитрам. Плеер TikTok зависит от настроек автора.
