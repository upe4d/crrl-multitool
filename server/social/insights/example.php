<?php
declare(strict_types=1);

// Запускайте из командной строки. Пример не принимает запросы с сайта.
if (PHP_SAPI !== 'cli') {
    http_response_code(404);
    exit;
}
if (PHP_VERSION_ID < 80100 || !extension_loaded('curl')) {
    fwrite(STDERR, "Понадобятся PHP 8.1 или новее и расширение cURL.\n");
    exit(1);
}
require __DIR__.'/Client.php';

$client = new Multitool\Social\Client();
// Регистр кода страны нормализуем отдельно от названия города.
$place = static fn(string $id): string => str_contains($id, '-') ? strtoupper(substr($id, 0, 2)).strtolower(substr($id, 2)) : strtoupper($id);
$mode = $argv[1] ?? '';
try {
    switch ($mode) {
        case 'rutube':
            $data = $client->fetch('rusearch', $argv[2] ?? 'python');
            break;
        case 'rucomments':
            $data = $client->fetch('rucomments', $argv[2] ?? 'fecbf6dae23b4e9edf33cd8a1c31b8fd');
            break;
        case 'press':
            $data = $client->fetch('pressfeed', $argv[2] ?? 'wired', term:$argv[3] ?? null);
            break;
        case 'courses':
            $data = $client->fetch('mitcourses', $argv[2] ?? 'python', kind:$argv[3] ?? 'course');
            break;
        case 'recipe':
            $data = $client->fetch('ingredients', $argv[2] ?? 'apple-galette');
            break;
        case 'weather':
            $data = $client->fetch('weatherdays', $argv[2] ?? 'Москва');
            break;
        case 'countries':
            $data = $client->fetch('countries', $argv[2] ?? 'RU,DE,US');
            break;
        case 'exchange':
            // Сумма и коды передаются одним параметром. Номинал уже учтён в курсе.
            $data = $client->fetch('currencycalc', ($argv[2] ?? '100').' '.($argv[3] ?? 'USD').' '.($argv[4] ?? 'RUB'));
            break;
        case 'models':
            $data = $client->fetch('carmodels', ($argv[2] ?? 'Toyota').' '.($argv[3] ?? '2024'));
            break;
        case 'hockey':
            $data = $client->fetch('nhlgames', $argv[2] ?? 'now');
            break;
        case 'photos':
            $data = $client->fetch('photosearch', $argv[2] ?? 'кальян');
            break;
        case 'illustrations':
            $data = $client->fetch('wikiimages', $argv[2] ?? 'кальян', kind:$argv[3] ?? 'ru');
            break;
        case 'groups':
            $data = $client->fetch('groupcompare', $argv[2] ?? 'vk:22822305,ok:ok');
            break;
        case 'community':
            $data = $client->fetch('communityfeed', $argv[2] ?? 'vk:22822305,ok:ok', term:$argv[3] ?? null);
            break;
        case 'vk':
            $data = $client->fetch('vkposts', $argv[2] ?? '22822305');
            break;
        case 'ok':
            $data = $client->fetch('okposts', $argv[2] ?? 'ok');
            break;
        case 'prices':
            // Нули в начале штрихкода значимы. Каждая страна и валюта считаются отдельно.
            $observations = $client->fetch('foodprices', $argv[2] ?? '3017620422003');
            $data = empty($observations['items'])
                ? $observations
                : $client->analyze('pricestats', $observations['items']);
            if (isset($observations['source'])) $data['source'] = $observations['source'];
            break;
        case 'books':
            $data = $client->fetch('books', $argv[2] ?? 'Tolstoy');
            break;
        case 'plugins':
            $data = $client->fetch('wpplugins', $argv[2] ?? 'forms');
            break;
        case 'patreon':
            $data = $client->fetch('patreontop', $argv[2] ?? 'video');
            break;
        case 'rents':
            $data = $client->fetch('rents', $argv[2] ?? 'Austin');
            break;
        case 'profiles':
            // Сначала найдите код через brandfind. Он отличает компанию от её одноимённых продуктов.
            $data = $client->fetch('brandlinks', $argv[2] ?? 'Q23548');
            break;
        case 'audience':
            $data = $client->fetch('brandaudience', $argv[2] ?? 'Q23548');
            break;
        case 'pins':
            $data = $client->fetch('pinfeed', $argv[2] ?? 'etsy/home-decor');
            break;
        case 'conferences':
            $data = $client->fetch('conferences', $argv[2] ?? '2027', kind:$argv[3] ?? 'javascript');
            break;
        case 'tgsearch':
            $data = iterator_to_array($client->telegram($argv[2] ?? 'telegram', maxPages:2, term:$argv[3] ?? 'bot'), false);
            break;
        case 'tgfeed':
            $data = $client->fetch('tgfeed', $argv[2] ?? 'telegram,trydarkside', term:$argv[3] ?? null);
            break;
        case 'hours':
            // Считаем только записи, у которых есть отметка времени с часовым поясом.
            $page = $client->fetch('tgfeed', $argv[2] ?? 'telegram,trydarkside');
            $rows = [];
            foreach ($page['items'] as $row) {
                if (!empty($row['date'])) $rows[]=['date'=>$row['date'], 'views'=>$row['views_count']];
            }
            if (!$rows) throw new RuntimeException('Нет постов с датой.');
            $data = $client->analyze('posthours', $rows);
            break;
        case 'subtitles':
            $data = $client->captions("WEBVTT\n\n00:00:00.500 --> 00:00:03.200\nПервая реплика\n", 'vtt');
            break;
        case 'places':
            $data = $client->fetch('places', $argv[2] ?? 'Москва', kind:$argv[3] ?? 'museum');
            break;
        case 'company':
            $data = $client->fetch('companyjobs', $argv[2] ?? 'linear', kind:$argv[3] ?? 'ashby');
            break;
        case 'video':
            $data = $client->fetch('ytsearch', $argv[2] ?? 'python tutorial');
            break;
        case 'trends':
            // Список актуальных запросов по коду страны.
            $data = $client->fetch('googletrends', strtoupper($argv[2] ?? 'RU'));
            break;
        case 'xhistory':
            // Тема с пробелами или # передаётся параметром. top выбирает лидера последнего среза.
            $data = $client->fetch('xhistory', $argv[2] ?? 'top', $place($argv[3] ?? 'ALL'));
            break;
        case 'cities':
            // При одинаковых параметрах API вернёт ошибку 400.
            $data = $client->fetch('xcompare', $place($argv[2] ?? 'RU-moscow'), $place($argv[3] ?? 'RU-saint-petersburg'));
            break;
        case 'related':
            $data = $client->fetch('xrelated', $argv[2] ?? 'top', $place($argv[3] ?? 'RU'));
            break;
        case 'reddit':
            $data = $client->fetch('redditsearch', $argv[2] ?? 'r/pics');
            break;
        case 'flights':
            $data = $client->fetch('flightyear', strtoupper($argv[2] ?? 'MOW-LED'));
            break;
        case 'videos':
            // У части источников нет лайков или комментариев. Не подменяем пропуски нулями.
            $videos = $client->fetch('videomix', $argv[2] ?? 'food');
            $rows = [];
            foreach ($videos['items'] as $video) {
                if (!isset($video['views'], $video['likes'], $video['comments'])) continue;
                $rows[] = [
                    'text'=>$video['platform'].' · '.$video['text'], 'views'=>$video['views'],
                    'likes'=>$video['likes'], 'comments'=>$video['comments'],
                ];
            }
            if (!$rows) throw new RuntimeException('Для этого списка нет полных показателей.');
            $data = $client->analyze('poststats', $rows);
            break;
        case 'telegram':
            // Две страницы публичного канала. Сохраняйте связку канала и id для дедупликации.
            $data = iterator_to_array($client->telegram($argv[2] ?? 'telegram', maxPages: 2), false);
            break;
        case 'reviews':
            // Пример GET + POST. Сводка рассчитана по полученной выборке отзывов.
            $reviews = $client->fetch('playreviews', $argv[2] ?? 'org.telegram.messenger', $argv[3] ?? 'RU');
            if (!$reviews['items']) {
                fwrite(STDERR, "У приложения нет доступных отзывов для выбранной страны.\n");
                exit(2);
            }
            $data = $client->analyze('reviewstats', $reviews['items']);
            break;
        case 'growth':
            // Изменение доли публикаций с каждым термином в процентных пунктах.
            $data = $client->analyze('growth',
                ['#дизайн #код', '#дизайн', '#интерфейсы'],
                ['#дизайн', '#код', '#код']
            );
            break;
        default:
            fwrite(STDERR, "php example.php rutube python\nphp example.php rucomments fecbf6dae23b4e9edf33cd8a1c31b8fd\nphp example.php press wired\nphp example.php courses python\nphp example.php recipe apple-galette\nphp example.php weather Москва\nphp example.php countries RU,DE,US\nphp example.php exchange 100 USD RUB\nphp example.php models Toyota 2024\nphp example.php hockey 2026-12-29\nphp example.php photos кальян\nphp example.php illustrations кальян\nphp example.php groups vk:22822305,ok:ok\nphp example.php community vk:22822305,ok:ok\nphp example.php vk 22822305\nphp example.php ok ok\nphp example.php prices 3017620422003\nphp example.php books Tolstoy\nphp example.php plugins forms\nphp example.php patreon video\nphp example.php rents Austin\nphp example.php profiles Q23548\nphp example.php audience Q23548\nphp example.php pins etsy/home-decor\nphp example.php conferences 2027 javascript\nphp example.php tgsearch telegram bot\nphp example.php tgfeed telegram,trydarkside\nphp example.php hours\nphp example.php subtitles\nphp example.php places Москва museum\nphp example.php company linear ashby\nphp example.php video\nphp example.php trends RU\nphp example.php telegram telegram\nphp example.php reviews org.telegram.messenger RU\nphp example.php growth\nphp example.php xhistory top RU\nphp example.php cities RU-moscow RU-saint-petersburg\nphp example.php related top RU\nphp example.php reddit r/pics\nphp example.php flights MOW-LED\nphp example.php videos food\n");
            exit($mode === '' ? 0 : 1);
    }
    echo json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR), PHP_EOL;
} catch (Throwable $e) {
    $message = $e->getCode() === 429 ? 'Достигнут лимит. Повторите запрос позже.' : $e->getMessage();
    fwrite(STDERR, $message.PHP_EOL);
    exit(1);
}
