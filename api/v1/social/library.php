<?php
declare(strict_types=1);
// Дополнения к общему API. Не запускаем этот файл как самостоятельную точку входа.
if (!defined('MT_SOCIAL_API')) {
    http_response_code(404);
    exit;
}

function libraryPatterns(string $query): array
{
    $channel = '[A-Za-z][A-Za-z0-9_]{3,31}';
    $handle = '[A-Za-z0-9_][A-Za-z0-9_.]{0,30}[A-Za-z0-9_]|[A-Za-z0-9_]';
    $domain = '[a-zA-Z0-9-]{1,63}(?:\.[a-zA-Z0-9-]{1,63}){1,5}';
    $repo = '[A-Za-z0-9][A-Za-z0-9-]{0,38}/(?!\.\.?(?:$|/))[A-Za-z0-9_.-]{1,100}';
    $id = '[1-9][0-9]{0,11}';
    $name = '[\p{L}\p{N}][\p{L}\p{N}\p{M} .\'-]{0,79}';
    $point = '(?:'.$name.'|-?[0-9]{1,2}(?:\.[0-9]{1,7})?,-?[0-9]{1,3}(?:\.[0-9]{1,7})?)';
    $facebook = '[a-zA-Z0-9][a-zA-Z0-9.]{0,62}';
    $ok='(?:group/[1-9][0-9]{1,18}|[a-zA-Z0-9][a-zA-Z0-9._-]{0,69})';
    $vk='[1-9][0-9]{0,9}';
    $group='(?:vk:'.$vk.'|ok:'.$ok.')';
    $several=$group.'(?:,'.$group.'){1,3}';
    $metro="[a-zA-Z][a-zA-Z 0-9.,'-]{0,78}";
    return array_fill_keys([
        'rusearch','coursera','mitcourses','tasty','photosearch','wikiimages',
        'products','gamedeals','behance','wpplugins','wpthemes','wppatterns','atlassian','books','applebooks',
        'ytsearch','ytchannels','dmsearch','peersearch','bskyfind','mastofind','gitsearch','newssearch',
        'suggest','wikisearch','brandfind','urban','jobs','steamsearch','podsearch','albums','imdbsearch','showsearch',
    ], $query) + [
        'ruchannel'=>$id,'ruvideo'=>'[a-f0-9]{32}','rucomments'=>'[a-f0-9]{32}',
        'pressfeed'=>'wired|aljazeera|newyorker|vogue|dining',
        'nhlgames'=>'now|20[0-9]{2}-[0-9]{2}-[0-9]{2}','nhlstandings'=>'now|20[0-9]{2}-[0-9]{2}-[0-9]{2}',
        'ingredients'=>'[a-z0-9][a-z0-9-]{0,179}',
        'countries'=>'all|[A-Z]{2,3}(?:,[A-Z]{2,3}){0,14}',
        'postal'=>'[A-Z]{2} [A-Z0-9][A-Z0-9 -]{1,11}',
        'carmodels'=>'[A-Za-z0-9][A-Za-z0-9 -]{0,40} (?:19[89][0-9]|20[0-9]{2})',
        'cartypes'=>'[A-Za-z0-9][A-Za-z0-9 -]{0,40}',
        'weather'=>$name,'weatherdays'=>$name,
        'rates'=>'all|[A-Z]{3}(?:,[A-Z]{3}){0,14}','ratehistory'=>'(?!RUB)[A-Z]{3}',
        'currencycalc'=>'[0-9]{1,10}(?:[.,][0-9]{1,6})? [A-Z]{3} [A-Z]{3}',
        'vkgroup'=>$vk,'vkposts'=>$vk,'okgroup'=>$ok,'okposts'=>$ok,
        'groupcompare'=>$several,'communityfeed'=>$several,
        'patreon'=>'[A-Za-z0-9_][A-Za-z0-9_.-]{0,80}',
        'patreontop'=>'all|podcasts|games|video|3d-printing|comics|music',
        'bookeditions'=>'OL[1-9][0-9]{0,11}W','foodprices'=>'[0-9]{4,24}',
        'realty'=>$metro,'rents'=>$metro,
        'brandlinks'=>'[Qq][1-9][0-9]{0,9}','brandaudience'=>'[Qq][1-9][0-9]{0,9}',
        'fbpages'=>$facebook.'(?:,'.$facebook.'){0,2}',
        'snapprofile'=>'[a-zA-Z][a-zA-Z0-9._-]{1,28}[a-zA-Z0-9]',
        'snapspotlight'=>'[a-zA-Z][a-zA-Z0-9._-]{1,28}[a-zA-Z0-9]',
        'discord'=>'[A-Za-z0-9_-]{2,64}', 'twitch'=>'[A-Za-z0-9_]{2,25}',
        'linktree'=>'[A-Za-z0-9_][A-Za-z0-9_.-]{0,49}', 'pinterest'=>'[A-Za-z0-9_]{1,40}', 'pinboards'=>'[A-Za-z0-9_]{1,40}',
        'pinfeed'=>'[A-Za-z0-9_]{1,40}/[\p{L}\p{N}][\p{L}\p{N}_-]{0,119}',
        'letterboxd'=>'[A-Za-z0-9_]{1,40}', 'tumblr'=>'[a-zA-Z0-9][a-zA-Z0-9-]{0,62}',
        'bilivideo'=>'BV[A-Za-z0-9]{10}', 'bilipopular'=>'[1-9]|[1-4][0-9]|50',
        'wpmeetups'=>$name, 'conferences'=>'20[1-9][0-9]',
        'tgsearch'=>$channel, 'tgtop'=>$channel, 'tglinks'=>$channel, 'tgpost'=>$channel.'/[1-9][0-9]{0,9}',
        'tgchannels'=>$channel.'(?:,'.$channel.'){0,4}', 'tgfeed'=>$channel.'(?:,'.$channel.'){0,4}',
        'ytplaylist'=>'[a-zA-Z0-9_-]{10,72}', 'ytchanneltop'=>'UC[\w-]{22}', 'ytinfo'=>'[a-zA-Z0-9_-]{11}',
        'ttinfo'=>'@[A-Za-z0-9_.]{1,32}/video/[0-9]{15,22}',
        'ttcompare'=>'(?:'.$handle.')(?:,(?:'.$handle.')){0,3}',
        'igprofiles'=>'(?:'.$handle.')(?:,(?:'.$handle.')){0,3}',
        'igposts'=>$handle, 'threads'=>$handle, 'igpreview'=>'[A-Za-z0-9_-]{5,32}',
        'xpost'=>'[A-Za-z0-9_]{1,15}/status/[1-9][0-9]{0,19}',
        'bskyprofile'=>$domain, 'bskyfeeds'=>$domain, 'bskytop'=>$domain,
        'mastofeed'=>'[A-Za-z0-9_]{1,50}(?:@'.$domain.')?', 'mastotags'=>'[\p{L}\p{N}_]{1,60}',
        'mastodiscuss'=>'[1-9][0-9]{0,23}', 'gitreleases'=>$repo, 'gitcontributors'=>$repo,
        'mediumtag'=>'[a-zA-Z0-9][a-zA-Z0-9-]{0,63}', 'mediumauthor'=>'[a-zA-Z0-9_-][a-zA-Z0-9_.-]{0,63}',
        'substack'=>'[A-Za-z0-9][A-Za-z0-9-]{0,48}',
        'vimeofeed'=>'[a-zA-Z0-9_-]{1,64}', 'dmfeed'=>'[a-zA-Z0-9_-]{1,64}',
        'flickr'=>'[\p{L}\p{N}_-]{1,60}', 'companyjobs'=>'[a-zA-Z0-9][a-zA-Z0-9-]{0,62}',
        'steamgame'=>$id, 'steamreviews'=>$id,'episodes'=>$id, 'showepisodes'=>$id,
        'moviedetails'=>'tt[0-9]{7,10}', 'citysearch'=>$name, 'airports'=>$point,
        'airdistance'=>'[A-Z]{3}-[A-Z]{3}', 'wikinear'=>$point,'places'=>$point,
    ];
}

/** У любого параметра конечная область значений. Адреса и заголовки внешних запросов не настраиваются. */
function libraryOptions(string $tool, string $q, int $before): array
{
    $meta = trendCatalog()[$tool];
    $result = [];
    if (isset($meta['kind'])) {
        $kind = $_GET['kind'] ?? $meta['kind'][0];
        if (!in_array($kind, $meta['kind'], true)) {
            send(400, ['error'=>'Проверьте значение kind в каталоге API.']);
        }
        $result['kind'] = $kind;
    } elseif (isset($_GET['kind'])) {
        send(400, ['error'=>'Параметр kind не используется в этом методе.']);
    }
    if (in_array($tool,['nhlgames','nhlstandings'],true) && $q!=='now') {
        $day=DateTimeImmutable::createFromFormat('!Y-m-d',$q);
        if (!$day || $day->format('Y-m-d')!==$q) send(400,['error'=>'Укажите существующую дату в формате ГГГГ-ММ-ДД.']);
    }
    if ($tool==='carmodels' && (int)substr($q,-4)>(int)gmdate('Y')+1) {
        send(400,['error'=>'Проверьте модельный год автомобиля.']);
    }
    if (in_array($tool,['groupcompare','communityfeed'],true)) {
        $keys=explode(',',$q);
        if (count($keys)!==count(array_unique($keys))) {
            send(400,['error'=>'Укажите разные группы VK или ОК.']);
        }
    }
    if (in_array($tool,['tgsearch','tgfeed','communityfeed','pressfeed','pinboards','pinterest','pinfeed'],true)) {
        $term = $_GET['term'] ?? '';
        if (!is_string($term) || !preg_match('/\A[^\p{Cc}]{0,90}\z/u', $term)
            || ($tool === 'tgsearch' && !preg_match('/\S/u', $term))) {
            send(400, ['error'=>'Укажите поисковую фразу term до 90 символов.']);
        }
        $result['term'] = trim($term);
        $result['before'] = $before;
    } elseif (isset($_GET['term'])) {
        send(400, ['error'=>'Поисковая фраза term доступна в tgsearch, tgfeed, communityfeed, pressfeed, pinterest, pinboards и pinfeed.']);
    }
    if ($tool==='conferences' && ((int)$q<2013 || (int)$q>(int)gmdate('Y')+1)) {
        send(400, ['error'=>'Укажите год с 2013 по '.((int)gmdate('Y')+1).'.']);
    }
    if ($tool === 'airdistance' && substr($q, 0, 3) === substr($q, 4)) {
        send(400, ['error'=>'Укажите два разных аэропорта.']);
    }
    if (in_array($tool,['airports','places','wikinear'],true) && str_contains($q,',')) {
        [$lat, $lon] = explode(',', $q);
        if (abs((float)$lat)>90 || abs((float)$lon)>180) {
            send(400, ['error'=>'Широта должна быть от −90 до 90, долгота от −180 до 180.']);
        }
    }
    if (in_array($tool,['airports','places','wikinear','citysearch','weather','weatherdays'],true) && preg_match('/^\d{11,}$/D',$q)) {
        send(400, ['error'=>'Проверьте ID города.']);
    }
    return $result;
}

/** Штрихкод передаётся строкой, иначе при чтении JSON можно потерять ведущие нули. */
function priceMetrics(object $entry, int $number): array
{
    $code=$entry->barcode ?? '';
    $amount=$entry->amount ?? null;
    $currency=$entry->currency ?? '';
    $country=$entry->countryCode ?? '';
    if (!is_string($code) || !preg_match('/^[0-9]{4,24}$/D',$code) ||
        !is_string($currency) || !preg_match('/^[A-Z]{3}$/D',$currency) ||
        !is_string($country) || ($country!=='' && !preg_match('/^[A-Z]{2}$/D',$country)) ||
        (!is_int($amount) && !is_float($amount)) || !is_finite($amount) || $amount<0 || $amount>1000000000) {
        send(422, ['error'=>"В строке $number проверьте штрихкод, валюту, цену и двухбуквенный код страны."]);
    }
    return ['barcode'=>$code,'amount'=>$amount,'currency'=>$currency,'countryCode'=>$country];
}

function timeMetrics(object $entry, int $number): array
{
    $date = $entry->date ?? null;
    $views = $entry->views ?? $entry->views_count ?? null;
    if (!is_string($date) || !preg_match('/^\d{4}-\d\d-\d\dT\d\d:\d\d(?::\d\d(?:\.\d{1,9})?)?(?:Z|[+-](?:0\d|1[0-4]):[0-5]\d)$/D',$date)) {
        send(422, ['error'=>"В записи $number нужна дата ISO 8601 с часовым поясом."]);
    }
    $parsed = date_parse($date);
    if ($parsed['warning_count'] || $parsed['error_count'] || $parsed['hour']>23
        || ($views!==null && (!is_int($views) || $views<0 || $views>1_000_000_000_000))) {
        send(422, ['error'=>"Проверьте дату и число просмотров в записи $number."]);
    }
    return ['date'=>$date,'views'=>$views];
}

function captionInput(object $body): string
{
    $format=$body->format ?? '';
    $text=$body->text ?? '';
    if (!in_array($format, ['srt','vtt'], true) || !is_string($text)
        || trim($text)==='' || str_contains($text,"\0") || !str_contains($text,'-->')) {
        send(422, ['error'=>'Укажите format (srt или vtt) и текст субтитров с таймкодами в поле text.']);
    }
    return json_encode(['format'=>$format,'text'=>$text], JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR);
}

/** Скользящее окно по источнику для всех посетителей. В файле храним только метки времени. */
function libraryGuard(string $dir, string $tool): void
{
    $rule = match ($tool) {
        'places'=>['places', 2, 8],
        'fbpages'=>['fb-pages', 6, 60],
        'brandfind','brandlinks','brandaudience'=>['wikidata', 18, 60],
        'twitch'=>['twitch', 10, 60],
        'pinterest','pinboards','pinfeed'=>['pin-feed', 12, 60],
        'photosearch','flickr'=>['flickr', 12, 60],
        'wikiimages'=>['wiki-images', 16, 60],
        'snapprofile','snapspotlight'=>['snap', 15, 60],
        'bilivideo','bilipopular'=>['bili', 15, 60],
        'gitsearch','gitreleases','gitcontributors'=>['github', 45, 3600],
        'rusearch','ruvideo','ruchannel','rucomments'=>['rutube', 16, 60],
        'mitcourses'=>['mit-learn', 15, 60],
        'coursera'=>['coursera', 8, 60],
        'tasty','ingredients'=>['tasty', 10, 60],
        'nhlgames','nhlstandings'=>['nhl', 12, 60],
        'weather','weatherdays'=>['weather', 10, 60],
        'carmodels','cartypes'=>['nhtsa', 10, 60],
        'postal'=>['postal', 12, 60],
        'ratehistory'=>['cbr-history', 10, 60],
        'vkposts','vkgroup','okposts','okgroup','groupcompare','communityfeed'=>['groups', 12, 60],
        'patreon','patreontop'=>['patron-pages', 8, 60],
        'books','bookeditions'=>['book-api', 24, 60],
        'products','foodprices'=>['openprices', 20, 60],
        'gamedeals'=>['game-stores', 10, 60],
        'atlassian'=>['app-market', 8, 60],
        'wpplugins','wpthemes','wppatterns'=>['wp-catalog', 15, 60],
        'podsearch','episodes','albums','applebooks'=>['itunes', 15, 60],
        'igprofiles','igposts','igpreview'=>['instagram', 12, 60],
        'tgfeed','tgchannels'=>['tg-group', 12, 60],
        default=>null,
    };
    if ($rule===null) return;
    [$group,$limit,$window] = $rule;
    $fp=fopen($dir.'window-'.$group,'c+');
    if (!$fp || !flock($fp,LOCK_EX)) {
        send(503,['error'=>'Источник занят. Повторите запрос позже.']);
    }
    $now=time();
    $state=json_decode(stream_get_contents($fp),true);
    $active=array_values(array_filter(is_array($state)?$state:[],
        static fn(mixed $v): bool => is_int($v) && $v>$now-$window && $v<=$now));
    if (count($active)>=$limit) {
        $wait=$active[0]+$window-$now;
        fclose($fp);
        header('Retry-After: '.$wait);
        send(429, ['error'=>"Лимит источника. Следующий запрос через $wait с."]);
    }
    $active[]=$now;
    rewind($fp);
    ftruncate($fp,0);
    fwrite($fp,json_encode($active,JSON_THROW_ON_ERROR));
    fclose($fp);
}
