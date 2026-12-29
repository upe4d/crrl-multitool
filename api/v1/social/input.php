<?php
declare(strict_types=1);
// Разбор популярных ссылок. Сетевых обращений по введённым адресам здесь нет.
if (!defined('MT_SOCIAL_API')) {
    http_response_code(404);
    exit;
}

function socialInput(string $tool, string $value): string
{
    if (strlen($value)>4096) return $value;
    if (!preg_match('//u',$value)) return '';
    $value=trim($value, " \t\r\n");
    if (in_array($tool,['tgfeed','tgchannels','igprofiles','ttcompare'],true)) {
        $single=match ($tool) {
            'ttcompare'=>'ttprofile', 'igprofiles'=>'igposts', default=>'telegram',
        };
        $terms=preg_split('/\s*[,;]\s*/u',$value);
        return implode(',',array_map(static fn(string $part):string=>socialInput($single,$part),$terms));
    }
    if (in_array($tool,['pinterest','pinboards','pinfeed'],true)) {
        $path=preg_replace('~^(?:https?://)?(?:[a-z]{2,3}\.)?pinterest\.(?:com|ru|co\.uk|fr|de|ca|it|es|com\.au)/~i','',$value);
        $path=rawurldecode(preg_split('~[?#]~',$path,2)[0]);
        $path=preg_replace('~(?:/|\.rss)$~i','',preg_replace('~^@~','',$path));
        if (preg_match('~^(?:ideas|pin|search|explore|today|settings|login|business)(?:/|$)~i',$path)) return '';
        if ($tool!=='pinfeed' && preg_match('~^(\w+)/(?:_created|_saved|feed)$~iD',$path,$m)) return $m[1];
        return $path;
    }
    // До валидации извлекаем только идентификатор. Чужой домен или другой тип ссылки не принимаем за профиль.
    $rule=match ($tool) {
        'telegram','tgsearch','tglinks','tgtop'=>'(?:t\.me|telegram\.me)/(?:s/)?([a-z0-9_]+)(?:/[0-9]+)?',
        'tgpost'=>'(?:t\.me|telegram\.me)/(?:s/)?([a-z0-9_]+/[0-9]+)',
        'igposts'=>'instagram\.com/([a-z0-9._]+)',
        'instagram','igpreview'=>'instagram\.com/(?:p|reels?|tv)/([a-z0-9_-]+)',
        'ttprofile'=>'tiktok\.com/@([a-z0-9._]+)(?:/video/[0-9]+)?',
        'ttinfo','tiktok'=>'tiktok\.com/(@[a-z0-9._]+/video/[0-9]+)',
        'threads'=>'threads\.(?:com|net)/@?([a-z0-9._]+)',
        'channel','ytchanneltop'=>'youtube\.com/channel/(UC[a-z0-9_-]{22})(?:/videos)?',
        'comments','subtitles','ytinfo'=>'(?:youtu\.be/|youtube(?:-nocookie)?\.com/(?:(?:shorts|embed|live)/|watch\?(?:[^#\s]*&)?v=))([a-z0-9_-]{11})',
        'ruvideo','rucomments'=>'rutube\.ru/(?:video|shorts|play/embed)/([a-f0-9]{32})',
        'ruchannel'=>'rutube\.ru/(?:channel|video/person)/([0-9]+)(?:/videos)?',
        'vkposts','vkgroup'=>'vk\.(?:com|ru)/(?:club|public|event|wall-)?(\d+)(?:_\d+)?',
        'redditlinks'=>'(?:old\.)?reddit\.com/r/([a-z0-9_]+)',
        'xpost'=>'(?:x|twitter)\.com/([a-z0-9_]+/status/[0-9]+)',
        'okgroup','okposts'=>'ok\.ru/((?:group/[0-9]+|[a-z0-9._-]+))(?:/topics?(?:/[0-9]+)?)?',
        'reddit'=>'(?:old\.)?reddit\.com/r/(\w+/comments/[a-z0-9]+)(?:/[^?#]*)?',
        'vimeo'=>'(?:player\.)?vimeo\.com/(?:video/)?([0-9]+)',
        'vimeofeed'=>'vimeo\.com/channels/([a-z0-9_-]+)',
        'dailymotion'=>'(?:dailymotion\.com/video/|dai\.ly/)([a-z0-9]+)(?:_[^/?#]*)?',
        'dmfeed'=>'dailymotion\.com/([a-z0-9_-]+)',
        'bilivideo'=>'bilibili\.com/video/(BV[a-z0-9]{10})',
        'ytplaylist'=>'youtube\.com/(?:watch|playlist)\?(?:[^#\s]*&)?list=([\w-]+)',
        'bskyprofile','bskyfeeds','bskytop','bluesky'=>'bsky\.app/profile/([a-z0-9.-]+)(?:/post/[a-z0-9]+)?',
        'mastofeed'=>'mastodon\.social/@([a-z0-9_]+)',
        'mastodiscuss'=>'mastodon\.social/@[a-z0-9_]+/([0-9]+)',
        'twitch'=>'twitch\.tv/(\w+)',
        'linktree'=>'linktr\.ee/([a-z0-9_.-]+)',
        'snapprofile','snapspotlight'=>'snapchat\.com/(?:add/)?@?([a-z0-9_.-]+)',
        'letterboxd'=>'letterboxd\.com/(\w+)',
        'discord'=>'(?:discord(?:app)?\.com/invite|discord\.gg)/([\w-]+)',
        'mediumtag'=>'medium\.com/tag/([a-z0-9-]+)',
        'mediumauthor'=>'medium\.com/@([\w.-]+)',
        'substack'=>'([a-z0-9-]+)\.substack\.com(?:/p/[^/?#]+)?',
        'patreon'=>'(?:patreon\.com/(?:c/)?|graphtreon\.com/creator/)([\w.-]+)',
        'gitreleases','gitcontributors'=>'github\.com/([a-z0-9-]+/[\w.-]+?)(?:\.git)?(?:/[^?#]*)?',
        'hncomments'=>'news\.ycombinator\.com/item\?(?:[^#\s]*&)?id=([0-9]+)',
        'playreviews'=>'play\.google\.com/store/apps/details\?(?:[^#\s]*&)?id=([\w.]+)',
        'applereviews'=>'apps\.apple\.com/(?:[a-z]{2}/)?app/(?:[^/?#]+/)?id([0-9]+)',
        'episodes'=>'podcasts\.apple\.com/(?:[a-z]{2}/)?podcast/(?:[^/?#]+/)?id([0-9]+)',
        'steamgame','steamreviews'=>'store\.steampowered\.com/app/([0-9]+)(?:/[^?#]*)?',
        'moviedetails'=>'imdb\.com/title/(tt[0-9]+)',
        'showepisodes'=>'tvmaze\.com/shows/([0-9]+)(?:/[^?#]*)?',
        'bookeditions'=>'openlibrary\.org/works/(OL[0-9]+W)(?:/[^?#]*)?',
        'ingredients'=>'tasty\.co/recipe/([a-z0-9-]+)',
        'foodprices'=>'(?:[a-z]{2,5}\.)?(?:openfoodfacts\.org|openprices\.org)/products?/([0-9]+)(?:/[^?#]*)?',
        'brandlinks','brandaudience'=>'wikidata\.org/wiki/(Q[0-9]+)',
        default=>null,
    };
    if ($rule && preg_match('~^(?:https?://)?(?:(?:www|m)\.)?'.$rule.'/?(?:[?&#].*)?$~iD',$value,$m)) {
        return match ($tool) {
            'ruvideo','rucomments','moviedetails','ingredients'=>strtolower($m[1]),
            'bookeditions','brandlinks','brandaudience'=>strtoupper($m[1]),
            'okgroup','okposts'=>ctype_digit($m[1])?'group/'.$m[1]:$m[1],
            default=>$m[1],
        };
    }
    if (in_array($tool,['telegram','tgsearch','tglinks','tgtop','tgpost','igposts','threads','ttprofile','twitch','snapprofile','snapspotlight','linktree','mediumauthor','bluesky','bskyprofile','bskyfeeds','bskytop','mastofeed'],true)) {
        return preg_replace('/^@/','',$value);
    }
    if (in_array($tool,['taghistory','tagfeed','mastotags','flickr','mediumtag'],true)) return preg_replace('/^#/','',$value);
    if ($tool==='bskyreplies' && preg_match('~^(?:https?://)?bsky\.app/profile/([a-z0-9.-]+)/post/([a-z0-9]+)/?(?:[?#].*)?$~iD',$value,$m)) {
        return $m[1].'/'.$m[2];
    }
    if (in_array($tool,['vkgroup','vkposts'],true) && preg_match('~^(?:vk:)?(?:club|public|event|wall-)?(\d+)(?:_\d+)?$~iD',$value,$m)) return $m[1];
    if (in_array($tool,['okgroup','okposts'],true) && ctype_digit($value)) return 'group/'.$value;
    if (in_array($tool,['airdistance','flightyear','flightoffers','flightdays'],true)) {
        return preg_replace_callback('/^([a-z]{3})[\s→–—-]+([a-z]{3})(?=-|$)/iu',static fn(array $m):string=>strtoupper($m[1].'-'.$m[2]),$value);
    }
    if (in_array($tool,['wikinear','places','airports'],true)) return preg_replace('/\s*,\s*/',',',$value);
    if (in_array($tool,['countries','rates'],true)) {
        return strtolower($value)==='all'?'all':strtoupper(preg_replace('/[,;\s]+/',',',$value));
    }
    if (in_array($tool,['nhlgames','nhlstandings'],true)) return preg_replace('/^(\d\d)\.(\d\d)\.(\d{4})$/','$3-$2-$1',strtolower($value));
    if (in_array($tool,['bookeditions','brandlinks','brandaudience'],true)) return strtoupper($value);
    if (in_array($tool,['postal','currencycalc','ratehistory'],true)) return strtoupper(preg_replace('/\s+/',' ',$value));
    return $value;
}

/** Подсказка строится из того же каталога, из которого создаются примеры и формы. */
function socialInputError(string $tool, bool $post): never
{
    if ($post) send(400,['error'=>'Отправьте данные в теле POST без строки поиска.','field'=>'body']);
    $meta=trendCatalog()[$tool];
    $sample=(string)$meta['sample'];
    $label=trim((string)($meta['label']??$meta['title']));
    $help=match ($tool) {
        'pinterest','pinboards'=>'Введите имя профиля Pinterest латиницей или ссылку на профиль.',
        'pinfeed'=>'Укажите ссылку на доску Pinterest или пару «профиль/доска».',
        'telegram','tglinks','tgtop','tgsearch'=>'Нужно имя открытого канала Telegram латиницей или ссылка на него. Для поиска слова в канале используйте «Поиск по тексту».',
        'tgfeed','tgchannels'=>'Укажите до пяти открытых каналов Telegram через запятую.',
        'tgpost'=>'Вставьте ссылку на конкретную публикацию Telegram.',
        'channel','ytchanneltop'=>'Укажите ID канала YouTube, начинающийся с UC. Найти ID можно по названию канала.',
        'comments','subtitles','ytinfo'=>'Вставьте ссылку на видео YouTube или его ID из 11 символов.',
        'rucomments','ruvideo'=>'Нужна ссылка на ролик RuTube или его ID из 32 символов.',
        'ruchannel'=>'Вставьте ссылку на канал RuTube или его числовой ID.',
        'tiktok','ttinfo'=>'Откройте ролик и скопируйте полный адрес TikTok с /video/ и номером.',
        'ttprofile','igposts','threads','snapprofile','snapspotlight','twitch'=>'Укажите имя профиля латиницей или ссылку на профиль.',
        'igprofiles','ttcompare'=>'Укажите до четырёх имён профилей латиницей через запятую.',
        'instagram','igpreview'=>'Вставьте ссылку на публикацию Instagram, Reels или код записи.',
        'vkgroup','vkposts'=>'Укажите числовой ID сообщества VK или ссылку вида vk.com/club123. Короткое имя группы здесь не подходит.',
        'okgroup','okposts'=>'Вставьте адрес группы ОК, её короткое имя или путь вида group/номер.',
        'playreviews'=>'Укажите ID приложения или ссылку на его страницу в Google Play.',
        'applereviews'=>'Вставьте ссылку на приложение в App Store или числовой ID.',
        'flightyear','flightoffers','airdistance'=>'Укажите два трёхбуквенных кода IATA через дефис.',
        'flightdays'=>'Укажите маршрут из двух кодов IATA и месяц вылета.',
        'redditlinks'=>'Введите короткое имя сообщества Reddit латиницей.',
        'reddit'=>'Вставьте ссылку на отдельную публикацию Reddit с /comments/ и номером поста.',
        'ytplaylist'=>'Скопируйте ссылку с параметром list или введите ID плейлиста.',
        'hncomments'=>'Нужна ссылка на обсуждение Hacker News или его числовой ID.',
        'xpost'=>'Вставьте ссылку на пост X с именем автора и номером после /status/.',
        'bskyreplies'=>'Скопируйте ссылку на конкретную запись Bluesky с /post/.',
        'mastodiscuss'=>'Нужна ссылка на обсуждение mastodon.social или его числовой ID.',
        'steamgame','steamreviews'=>'Откройте страницу игры в Steam и вставьте ссылку или номер после /app/.',
        'moviedetails'=>'Вставьте ссылку на фильм IMDb или код с префиксом tt.',
        'showepisodes'=>'Вставьте ссылку на сериал TVmaze или номер после /shows/.',
        'episodes'=>'Нужна ссылка на подкаст в Apple Podcasts или его числовой ID.',
        'bookeditions'=>'Вставьте ссылку на произведение Open Library или его код вида OL…W.',
        'ingredients'=>'Выберите блюдо в поиске Tasty или вставьте ссылку на рецепт.',
        'postal'=>'Напишите код страны и почтовый индекс через пробел.',
        'rates'=>'Укажите коды валют из трёх букв через запятую или введите all.',
        'ratehistory'=>'Укажите трёхбуквенный код иностранной валюты.',
        'carmodels'=>'Напишите марку автомобиля латиницей и модельный год через пробел.',
        'cartypes'=>'Напишите марку автомобиля латиницей.',
        'airports','wikinear','places'=>'Введите город, числовой ID GeoNames или широту и долготу через запятую.',
        'conferences'=>'Укажите год четырьмя цифрами.',
        'rents','realty'=>'Введите название города в США латиницей.',
        'brandlinks','brandaudience'=>'Укажите идентификатор Wikidata. Найти его можно по названию бренда.',
        'foodprices'=>'Нужен штрихкод товара из 4–24 цифр.',
        'taghistory','tagfeed','mastotags','flickr'=>'Введите один тег без пробелов.',
        'countries'=>'Укажите двух- или трёхбуквенные коды стран через запятую.',
        'currencycalc'=>'Введите сумму, код исходной валюты и код валюты результата через пробел.',
        'weather','weatherdays','citysearch'=>'Напишите название города или его числовой код GeoNames.',
        'gitreleases','gitcontributors'=>'Укажите владельца и имя проекта GitHub через косую черту.',
        'wikiimages'=>'Укажите точное название статьи на выбранном языке.',
        'groupcompare','communityfeed'=>'Введите от двух до четырёх групп, указывая перед каждой vk: или ok:.',
        'bskyprofile','bluesky','bskyfeeds','bskytop'=>'Нужно имя с доменом Bluesky или ссылка на профиль.',
        'vimeo','dailymotion','bilivideo'=>'Вставьте адрес ролика или его идентификатор.',
        'applesearch','playsearch','photosearch','ytsearch','ytchannels','rusearch','newssearch','wikisearch','dmsearch',
        'suggest','books','applebooks','products','tasty','coursera','mitcourses','adslinkedin','adsgoogle','gitsearch',
        'peersearch','bskyfind','mastofind','brandfind','urban','jobs','steamsearch','podsearch','albums','imdbsearch','showsearch',
        'gamedeals','behance','wpplugins','wpthemes','wppatterns','atlassian','hnsearch','redditsearch'
            =>'Введите слово или фразу до 70 символов. Ссылку целиком вставлять не нужно.',
        'nhlgames','nhlstandings'=>'Укажите дату в формате ГГГГ-ММ-ДД или введите now.',
        default=>isset($meta['choices'])?'Выберите значение из списка «'.$label.'».':
            (empty($meta['label'])?'У этого метода нет поля поиска.':'Проверьте поле «'.$label.'».'),
    };
    send(400,['error'=>$help.' Например, '.$sample.'.','field'=>'q','example'=>$sample,'hint'=>$help]);
}
