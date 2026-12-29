<?php
declare(strict_types=1);
// Локальная проверка входа для форм и API. Запускается из командной строки без запросов к источникам.
if (PHP_SAPI!=='cli') exit(1);
$api=dirname(__DIR__,3).'/api/v1/social';
if (!is_file($api.'/input.php') && is_file(__DIR__.'/input.php')) $api=__DIR__;
define('MT_SOCIAL_API',true);
require $api.'/input.php';
require $api.'/insights.php';

$checks=0;
function checkInput(string $key,string $value,string $expected): void
{
    global $checks;
    if (socialInput($key,$value)!==$expected) throw new RuntimeException("Неверное значение $key, проверка ".($checks+1));
    $checks++;
}

foreach (trendCatalog() as $key=>$meta) {
    if ($meta['method']==='GET') checkInput($key,$meta['sample'],$meta['sample']);
}
$cases=[
    ['pinterest','@pinterest','pinterest'],
    ['pinboards','https://ru.pinterest.com/etsy/_saved/','etsy'],
    ['pinfeed','https://www.pinterest.com/etsy/%D0%B4%D0%BE%D0%BC/','etsy/дом'],
    ['pinfeed','https://ru.pinterest.com/search/pins/?q=test',''],
    ['pinterest','https://pinterest.com/pin/12345/',''],
    ['tgpost','https://t.me/s/telegram/400?single','telegram/400'],
    ['telegram','https://telegram.me/telegram/400','telegram'],
    ['tgfeed','@telegram, https://t.me/s/durov','telegram,durov'],
    ['tgsearch','@telegram','telegram'],
    ['tiktok','https://www.tiktok.com/@scout2015/video/6718335390845095173','@scout2015/video/6718335390845095173'],
    ['instagram','https://www.instagram.com/reel/CUbHfhpswxt/?src=test','CUbHfhpswxt'],
    ['ytinfo','https://www.youtube.com/watch?x=3&v=jNQXAC9IVRw&y=4','jNQXAC9IVRw'],
    ['ytplaylist','https://www.youtube.com/watch?v=jNQXAC9IVRw&list=PLabcdefghij','PLabcdefghij'],
    ['rucomments','https://rutube.ru/video/FECBF6DAE23B4E9EDF33CD8A1C31B8FD/','fecbf6dae23b4e9edf33cd8a1c31b8fd'],
    ['vkposts','https://vk.ru/wall-22822305_555','22822305'],
    ['okgroup','https://ok.ru/group/50582132228315/topics','group/50582132228315'],
    ['reddit','https://www.reddit.com/r/Python/comments/62q2sm/title/','Python/comments/62q2sm'],
    ['vimeo','https://player.vimeo.com/video/1234567','1234567'],
    ['dailymotion','https://www.dailymotion.com/video/xabcd','xabcd'],
    ['bskyprofile','https://bsky.app/profile/bsky.app','bsky.app'],
    ['bskyreplies','https://bsky.app/profile/bsky.app/post/abcdefghijkl1','bsky.app/abcdefghijkl1'],
    ['mastotags','#тест','тест'],
    ['gitcontributors','https://github.com/owner/project.git','owner/project'],
    ['gitreleases','https://github.com/owner/project/releases','owner/project'],
    ['hncomments','https://news.ycombinator.com/item?id=1234567','1234567'],
    ['playreviews','https://play.google.com/store/apps/details?id=org.telegram.messenger&hl=ru','org.telegram.messenger'],
    ['applereviews','https://apps.apple.com/us/app/telegram-messenger/id686449807','686449807'],
    ['steamreviews','https://store.steampowered.com/app/440/Team_Fortress_2/','440'],
    ['moviedetails','https://www.imdb.com/title/tt0133093/','tt0133093'],
    ['bookeditions','https://openlibrary.org/works/OL123W/title','OL123W'],
    ['ingredients','https://tasty.co/recipe/apple-galette','apple-galette'],
    ['foodprices','https://world.openfoodfacts.org/product/01234567/example','01234567'],
    ['brandlinks','https://www.wikidata.org/wiki/Q23548','Q23548'],
    ['airports','55.7, 37.6','55.7,37.6'],
    ['airdistance','mow → led','MOW-LED'],
    ['rates','usd; eur CNY','USD,EUR,CNY'],
    ['currencycalc','100   eur rub','100 EUR RUB'],
    ['nhlgames','29.12.2026','2026-12-29'],
];
foreach ($cases as $case) checkInput(...$case);
// Не превращаем адрес чужого сайта или его параметр в доверенный идентификатор.
foreach (['telegram','instagram','playreviews','ytinfo','pinterest','gitreleases'] as $name) {
    $foreign='https://invalid.example/watch?v=jNQXAC9IVRw&id=com.example.app';
    if (!str_contains(socialInput($name,$foreign),'invalid.example')) throw new RuntimeException($name);
    $checks++;
}
echo "Проверено значений: $checks\n";
