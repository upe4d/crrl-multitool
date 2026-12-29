<?php
declare(strict_types=1);
// Дополнения к контроллеру /api/v1/social/. Отдельной точки входа у этого файла нет.
if (!defined('MT_SOCIAL_API')) {
    http_response_code(404);
    exit;
}

const TREND_DEFAULTS = ['xhistory'=>'top', 'xrelated'=>'top', 'redditday'=>'latest'];

// Один справочник для формы, OpenAPI и разрешённых стран и тематик.
function trendCatalog(): array
{
    static $catalog;
    return $catalog ??= json_decode(file_get_contents(__DIR__.'/catalog.json'), true, 12, JSON_THROW_ON_ERROR);
}

function trendPatterns(string $query): array
{
    $pair = '[A-Z]{3}-[A-Z]{3}';
    $patterns = [
        'redditday' => '(?:latest|[0-9]{4}-[0-9]{2}-[0-9]{2})',
        'redditsearch' => '(?:[rR]/[a-zA-Z0-9_]{2,30}|'.$query.')',
        'xhistory' => '(?=.*\S)[^\p{Cc}]{1,110}',
        'flightyear' => $pair,
        'flightoffers' => $pair,
        'flightdays' => $pair.'-(?:now|next|later)',
    ];
    $patterns['xrelated'] = $patterns['xhistory'];
    $catalog = trendCatalog();
    foreach ([
        'googletrends', 'googlestories', 'googlehistory', 'xtrends', 'xday', 'xtags', 'xcompare',
        'ttvideos', 'tttagrank', 'ttengagement', 'igvideos', 'ytvideos', 'videomix',
        'ytshorts', 'ytshorttags', 'ytrising', 'crosscharts', 'redditsubs',
    ] as $key) {
        $allowed = array_map(static fn(string $v): string => preg_quote($v, '~'), $catalog[$key]['choices']);
        $patterns[$key] = '(?:'.implode('|', $allowed).')';
    }
    return $patterns;
}

function checkTrendQuery(string $tool, string $q): void
{
    if ($tool === 'redditday' && $q !== 'latest') {
        [$y, $m, $d] = array_map('intval', explode('-', $q));
        if (!checkdate($m, $d, $y) || $y < 2020 || $q >= gmdate('Y-m-d')) {
            send(400, ['error'=>'Выберите прошедший день с 2020 года. Даты архива указаны по UTC.']);
        }
    }
    if (in_array($tool, ['flightyear', 'flightoffers', 'flightdays'], true)
        && substr($q, 0, 3) === substr($q, 4, 3)) {
        send(400, ['error'=>'Укажите разные пункты отправления и назначения.']);
    }
}

function postMetrics(object $entry, int $number): array
{
    $metrics = [];
    foreach (['views', 'likes', 'comments'] as $name) {
        $value = $entry->$name ?? null;
        if (!is_int($value) || $value < 0 || $value > 1_000_000_000_000) {
            send(422, ['error'=>"В записи $number поле $name должно содержать целое число от 0 до 10¹²."]);
        }
        $metrics[$name] = $value;
    }
    return $metrics;
}
