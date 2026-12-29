# Соцсети и аналитика

[Рабочий интерфейс](https://tools.crrl.ru/social/) · [Тренды](https://tools.crrl.ru/social/#googletrends) · [Документация](https://tools.crrl.ru/social/#api) · [Список методов](https://tools.crrl.ru/api/v1/social/)

В API 47 методов GET для открытых данных и 5 методов POST для анализа. Внешние ключи не нужны. В [каталоге параметров](../../api/v1/social/catalog.json) для каждого метода указаны пример, допустимые параметры выбора, регион и поля результата. Скачайте [OpenAPI 3.0](../../api/v1/social/openapi.json) или импортируйте [коллекцию Postman](../../api/v1/social/social.postman_collection.json). В Postman можно поменять переменную `baseUrl`.

## PHP без Composer

[Скачать комплект PHP](../../api/v1/social/multitool-social-php.zip) · [Пример запуска](insights/example.php)

В архиве есть клиент, четыре примера в одном файле, справочник, OpenAPI и коллекция Postman. Для готового сайта достаточно подключить `Client.php` через `require`. Для проверки из консоли распакуйте архив и выполните в его папке одну из команд.

```bash
php example.php trends RU
php example.php telegram telegram
php example.php reviews org.telegram.messenger RU
php example.php growth
```

Первая команда вернёт поисковые тренды. Вторая запросит до двух страниц канала `telegram`. Вместо второго `telegram` можно подставить имя другого открытого канала без `@`. Третья команда получит отзывы из Google Play и рассчитает среднюю оценку по выборке. Четвёртая сравнит частоту тем в двух наборах текстов. Результат выводится в JSON, ошибки идут в stderr.

Для запросов из своего проекта скопируйте один файл [Client.php](insights/Client.php). Нужны PHP 8.1+ и расширение cURL. Не размещайте клиент в общедоступном каталоге.

```php
<?php
require __DIR__.'/Client.php';
$client = new Multitool\Social\Client();

$topics = $client->fetch('googletrends', 'RU');
$projects = $client->fetch('gittrends', 'weekly');
$rank = $client->fetch('tttags');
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

Успешный ответ содержит `tool`, `q`, время получения `fetchedAt` в UTC и список `items`. У новых внешних источников есть `source`. Дата в выдаче относится к публикации или срезу. Подборки Reddit и Spotify могут отставать от текущей даты. Ранжирование на разных площадках устроено по-разному. Результаты TikTok «Рекомендации» могут содержать старые видео.

| Задача | Методы |
| --- | --- |
| Публикации и профили | telegram, channel, subtitles, tiktok, ttprofile, ttfeed, instagram, reddit, redditlinks, bluesky, pinterest, vimeo, dailymotion, hn |
| Комментарии | comments, bskyreplies, hncomments, hnsearch |
| Тренды | googletrends, googlenews, tttags, ttsongs, ttsounds, ttcreators, ytregional, ytchart, ytcountries, xtrends, spotifychart, bskytrends, reddittop, wikitop, gittrends, producthunt, apprank, podcasts, mastolinks, mastoposts |
| Хештеги Mastodon | trends, taghistory, tagfeed |
| Приложения и отзывы | playsearch, applesearch, playreviews, applereviews |
| Реклама | adsgoogle, adslinkedin |
| Анализ POST | sentiment, reviewstats, hashtags, growth, adstats |

Укажите страну в `q` для региональных чартов и в `country` для отзывов, поиска приложений и рекламы. Поиск по бренду может включать упоминания в тексте. Для Apple `selection=recent` означает ленту RSS, `selection=featured` означает отзывы со страницы приложения на случай пустого RSS. Во втором случае даты могут быть старыми. Одна выборка не отражает рейтинг приложения за всё время.

### Расчёты

Отправляйте JSON с массивом `items`. Ответ содержит `summary` и `items`. Лимит составляет 512 КиБ на весь запрос, от 1 до 500 записей в каждом массиве и до 4 000 символов на текст. При обработке на сервере посторонние поля отбрасываются. Тело запроса не пишется в кеш. Передавать персональные данные для подсчётов не требуется.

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
install -m 644 insights/{worker.py,analyze.py,sources.py,extra_sources.py,ads.mjs,test_insights.py,package.json,package-lock.json} /opt/mt-insights29/adlib/
cd /opt/mt-insights29/adlib
npm ci --ignore-scripts --no-audit --no-fund
runuser -u www-data -- ../bin/python -I test_insights.py
```

Проверьте пути к PHP-обработчикам, бинарным файлам и права на кеш. Удаляйте файлы `data-*` старше часа в каталоге кеша. Для обновления спецификаций и ZIP после изменения каталога, клиента, примеров или документации запустите в корне проекта `python3 server/social/insights/export_api.py`. Данные для примеров и пути API не требуют токенов. Компонент рекламы запускается только с провайдером local.

## Источники и библиотеки

[Исходный каталог](https://github.com/cporter202/social-media-scraping-apis) содержит внешние сервисы Apify, включая платные. В разделе трендов сгруппирована 81 позиция с trend в названии на дату проверки 29 декабря 2026 года. Внешние сервисы из этого списка не вызываются автоматически.

[Google Play Scraper](https://github.com/JoMingyu/google-play-scraper) · [Adscope](https://github.com/social-freak-ltd/adscope) · [VADER](https://github.com/cjhutto/vaderSentiment) · [Snowball](https://github.com/snowballstem/snowball) · [TrendingTopics](https://github.com/mzaiger/TrendingTopics) · [Hacker News Search](https://hn.algolia.com/api) · [Mastodon](https://docs.joinmastodon.org/methods/trends/) · [YouTube Transcript API](https://github.com/jdepoix/youtube-transcript-api) · [YouTube Comment Downloader](https://github.com/egbertbouman/youtube-comment-downloader) · [PapaParse](https://github.com/mholt/PapaParse)

В браузере CSV читается через PapaParse. Файл остаётся на устройстве. После выбора действия сервер получает только поля, которые видны в форме анализа. Для YouTube требуется открытый доступ к комментариям или субтитрам. Плеер TikTok зависит от настроек автора.
