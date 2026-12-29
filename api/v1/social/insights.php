<?php
declare(strict_types=1);
// Модуль подключается только через общий контроллер с лимитами и CORS.
if (!defined('MT_SOCIAL_API')) {
    http_response_code(404);
    exit;
}

require_once __DIR__.'/trends.php';
require_once __DIR__.'/library.php';

const INPUT_BYTES = 524288;
const ANALYZERS = ['sentiment', 'reviewstats', 'hashtags', 'growth', 'adstats', 'topicmatch', 'tagpairs', 'poststats', 'domains', 'posthours', 'captiontext', 'pricestats'];
const STORES = ['playreviews', 'applereviews', 'playsearch', 'applesearch'];
const AD_LIBRARIES = ['adsgoogle', 'adslinkedin'];
const GLOBAL_FEEDS = [
    'tttags', 'ttsongs', 'ttsounds', 'ytchart', 'ytcountries', 'spotifychart',
    'bskytrends', 'reddittop', 'producthunt', 'mastolinks', 'mastoposts', 'ytdaily', 'yttrailers',
];

function insightQueryPattern(): string
{
    // Фразы могут начинаться с #, @, кавычек, содержать запятые и скобки.
    return '(?=.*[\p{L}\p{N}])[\p{L}\p{N}\p{M} ._+#&@\'’"«»(),:!?%–—-]{1,70}';
}

function insightPatterns(array $library=[]): array
{
    $tag = '(?=[\p{L}\p{N}_]*\p{L})[\p{L}\p{N}_]{1,60}';
    $query = insightQueryPattern();
    $regions = '(?:RU|US|GB|DE|FR|KZ)';
    return array_fill_keys(GLOBAL_FEEDS, 'all') + trendPatterns($query) + $library + [
        'googlenews'=>'(?:RU|US|GB|DE|FR)', 'apprank'=>$regions, 'podcasts'=>$regions,
        'ytregional'=>'(?:RU|US|GB|DE|FR)', 'ttcreators'=>'(?:ALL|RU|US)',
        'gittrends'=>'(?:daily|weekly|monthly)', 'wikitop'=>'(?:ru|en|de|fr|es)',
        'tagfeed'=>$tag, 'taghistory'=>$tag,
        'playsearch'=>$query, 'applesearch'=>$query, 'playreviews'=>'[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)+', 'applereviews'=>'[1-9][0-9]{2,11}',
        'adsgoogle'=>$query, 'adslinkedin'=>$query, 'hnsearch'=>$query, 'hncomments'=>'[1-9][0-9]{0,9}',
        'bskyreplies'=>'[a-zA-Z0-9-]{1,63}(?:\.[a-zA-Z0-9-]{1,63}){1,5}/[a-z0-9]{13}',
    ];
}

function insightCountry(string $tool): string
{
    $allowed = in_array($tool, STORES, true) ? ['RU','US','DE','GB','KZ'] :
        (in_array($tool, AD_LIBRARIES, true) ? ['US','GB','DE','FR'] : []);
    if (in_array($tool,['xhistory','xrelated','xcompare','newssearch','podsearch','episodes','albums','applebooks'],true)) {
        $allowed = trendCatalog()[$tool]['country'];
    }
    $country = $_GET['country'] ?? ($allowed[0] ?? '');
    if ($allowed ? !in_array($country, $allowed, true) : $country !== '') {
        send(400, ['error'=>'Проверьте параметр country для этого метода.']);
    }
    return $country;
}

function analysisRows(mixed $rows, string $tool, string $field): array
{
    if (!is_array($rows) || !array_is_list($rows) || !$rows || count($rows)>500) {
        send(422, ['error'=>"В $field передайте от 1 до 500 записей."]);
    }
    $result = [];
    foreach ($rows as $i=>$entry) {
        $number = $i+1;
        if (is_string($entry)) {
            $entry = (object)['text'=>$entry];
        }
        if (!is_object($entry)) {
            send(422, ['error'=>"Проверьте запись $number в $field."]);
        }
        if ($tool==='pricestats') {
            $result[]=priceMetrics($entry,$number);
            continue;
        }
        if ($tool === 'posthours') {
            $result[] = timeMetrics($entry, $number);
            continue;
        }
        $row = [];
        $fields = $tool==='adstats' ? ['text','advertiser','format','cta','status'] : ['text'];
        foreach ($fields as $key) {
            $value = $entry->$key ?? '';
            // Лимит в символах, включая эмодзи. Тексты и исходные объекты не пишем в журнал.
            if (!is_string($value) || !preg_match($key==='text' ? '/\A.{0,4000}\z/us' : '/\A.{0,256}\z/us', $value)) {
                send(422, ['error'=>"Проверьте поле $key в записи $number. Лимит текста 4000 символов, остальных полей 256."]);
            }
            $row[$key] = trim($value);
        }
        if ($tool==='poststats') {
            $row += postMetrics($entry, $number);
        } elseif ($tool==='reviewstats') {
            $rating = $entry->rating ?? null;
            if (!is_int($rating) || $rating<1 || $rating>5) {
                send(422, ['error'=>"В записи $number нужна целая оценка rating от 1 до 5."]);
            }
            $row['rating'] = $rating;
        } elseif ($tool==='adstats') {
            if (!$row['advertiser'] && !$row['format'] && !$row['cta'] && !$row['status']) {
                send(422, ['error'=>"В записи $number укажите рекламодателя, формат, призыв или статус."]);
            }
        } elseif ($row['text']==='') {
            send(422, ['error'=>"Нет текста в записи $number поля $field."]);
        }
        $result[] = $row;
    }
    return $result;
}

function analysisInput(string $tool): string
{
    if (strtolower(trim(explode(';', $_SERVER['CONTENT_TYPE'] ?? '')[0])) !== 'application/json') {
        send(415,['error'=>'Отправьте JSON с заголовком Content-Type: application/json.']);
    }
    $raw = file_get_contents('php://input', false, null, 0, INPUT_BYTES+1);
    if ($raw===false || strlen($raw)>INPUT_BYTES) {
        send(413,['error'=>'Запрос больше 512 КиБ. Разделите его на части.']);
    }
    $body = json_decode($raw, false, 12);
    if (!is_object($body)) {
        send(400, ['error'=>'Нужен корректный объект JSON.']);
    }
    if ($tool==='captiontext') {
        return captionInput($body);
    }
    $clean = ['items'=>analysisRows($body->items ?? null,$tool,'items')];
    if ($tool==='growth') {
        $clean['previous'] = analysisRows($body->previous ?? null,$tool,'previous');
    }
    return json_encode($clean, JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR);
}

function runInsight(string $tool, string $q, string $region, ?string $input, string $dir, ?array $options = null, ?string $cacheFile = null): array
{
    $home='/opt/mt-insights29/';
    $isAds = in_array($tool, AD_LIBRARIES, true);
    if ($isAds) {
        // Один запрос к библиотеке за раз. Ограничиваем частоту при ответе площадки о паузе.
        $guard = fopen($dir.'guard-'.$tool, 'c+');
        if (!$guard || !flock($guard, LOCK_EX|LOCK_NB)) {
            send(503,['error'=>'Идёт поиск в библиотеке. Повторите через несколько секунд.']);
        }
        $pause = (int)stream_get_contents($guard) - time();
        if ($pause>0) {
            header('Retry-After: '.$pause);
            send(429, ['error'=>"Библиотека принимает следующий запрос через $pause с."]);
        }
        rewind($guard);
        ftruncate($guard,0);
        fwrite($guard,(string)(time()+3));
    }
    $args = $isAds ? ['/usr/bin/node',$home.'adlib/ads.mjs'] : [$home.'bin/python','-I',$home.'adlib/worker.py'];
    // Без shell и переменных приложения. POST передаётся по трубе, без временных файлов.
    $cmd = array_merge(['/usr/bin/timeout','-k','2','18'],$args,[$tool,$q,$region]);
    if ($options !== null) {
        $cmd[] = json_encode((object)$options, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE);
    }
    $proc = proc_open($cmd, [['pipe','r'],['pipe','w'],['file','/dev/null','a']], $pipes,
        $home.'adlib', ['PATH'=>'/usr/bin:/bin','LANG'=>'C.UTF-8','HOME'=>'/nonexistent']);
    if (!$proc) {
        send(503,['error'=>'Обработчик временно недоступен.']);
    }
    $sent = $input===null || @fwrite($pipes[0],$input)===strlen($input);
    fclose($pipes[0]);
    $raw = stream_get_contents($pipes[1],4194304);
    fclose($pipes[1]);
    $code = proc_close($proc);
    // Ключ файла уже включает параметры и язык. Возвращаем исходную дату и не продлеваем срок копии.
    if (in_array($code, [8,124,137], true) && $input===null && $cacheFile!==null
        && in_array($tool,['wikinear','wikisearch','mastotags','ytchannels','ytsearch'],true)
        && is_file($cacheFile) && filemtime($cacheFile)>time()-3600) {
        $previous=json_decode((string)file_get_contents($cacheFile),true);
        if (is_array($previous) && ($previous['tool']??null)===$tool && ($previous['q']??null)===$q
            && !empty($previous['items']) && is_array($previous['items']) && !empty($previous['fetchedAt'])) {
            $previous['stale']=true;
            header('Cache-Control: no-store');
            send(200,$previous);
        }
    }
    if ($code===8) {
        header('Retry-After: 30');
        send(503,['error'=>'Источник занят. Повторите запрос через 30 секунд.']);
    }
    if ($isAds && $code===4) {
        rewind($guard);
        ftruncate($guard,0);
        fwrite($guard,(string)(time()+60));
        header('Retry-After: 60');
        send(429,['error'=>'Рекламная библиотека временно ограничила доступ. Повторите через минуту.']);
    }
    if ($code===4) {
        header("Retry-After: 60");
        send(429, ['error'=>'Площадка ограничила частоту запросов. Попробуйте через минуту.']);
    }
    if ($code===6) {
        send(422, ['error'=>$tool==='captiontext'
            ? 'Проверьте таймкоды субтитров и число реплик. Допустимо от 1 до 5000.'
            : 'Проверьте формат исходных записей.']);
    }
    if ($code===7) {
        // Объясняем, какое значение можно поправить в форме или запросе.
        $message = match ($tool) {
            'pinterest', 'pinboards' => 'Профиль Pinterest не найден или недоступен. Проверьте имя в адресе профиля.',
            'pinfeed' => 'Не удалось открыть доску. Проверьте её адрес или выберите открытую доску профиля.',
            'wikiimages' => 'Статья с таким названием не найдена. Уточните название и язык статьи.',
            'countries' => 'Страна не найдена. Проверьте двух- или трёхбуквенный код, например RU или RUS.',
            'postal' => 'Индекс не найден в справочнике. Проверьте код страны и индекс, например RU 101000.',
            'weather', 'weatherdays' => 'Город не найден. Уточните название или выберите ID через поиск городов.',
            'rates', 'ratehistory', 'currencycalc' => 'Валюта отсутствует в списке Банка России. Проверьте код в rates с параметром q=all.',
            'ruvideo', 'rucomments', 'ruchannel' => 'Нет открытых данных RuTube. Проверьте ID видео или канала.',
            'ingredients' => 'Рецепт не найден. Откройте список ингредиентов из результатов поиска Tasty.',
            default => 'Площадка не показывает эти данные публично. Проверьте адрес или выберите другую страницу.',
        };
        send(422, ['error'=>$message]);
    }
    if ($code===124 || $code===137) {
        send(504, ['error'=>'Время ожидания истекло. Повторите запрос позже.']);
    }
    $answer = json_decode((string)$raw,true);
    if (!$sent || $code!==0 || !isset($answer['items']) || !is_array($answer['items'])) {
        if ($input!==null) {
            send(503,['error'=>'Не удалось обработать выборку. Попробуйте уменьшить объём.']);
        }
        send(502,['error'=>'Источник не ответил или изменил формат данных. Повторите запрос позже.']);
    }
    if (!$answer['items'] && $input===null && $options===null && !$isAds &&
        !in_array($tool,['playreviews','applereviews','playsearch','applesearch','tagfeed','taghistory','hncomments','hnsearch','bskyreplies',
            'redditday','redditsearch','xhistory','xrelated','tttagrank','xtags','googlehistory','flightyear','flightoffers','flightdays'],true)) {
        send(502,['error'=>'Источник не вернул рейтинг. Повторите запрос позже.']);
    }
    return $answer;
}
