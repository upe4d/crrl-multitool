<?php
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Access-Control-Allow-Origin: *');
function send(int $code,array $body): never {
    http_response_code($code);
    echo json_encode($body,JSON_UNESCAPED_UNICODE|JSON_UNESCAPED_SLASHES|JSON_INVALID_UTF8_SUBSTITUTE);
    exit;
}
$rules=['telegram'=>'[A-Za-z][A-Za-z0-9_]{3,31}','comments'=>'[\w-]{11}','subtitles'=>'[\w-]{11}',
'channel'=>'UC[\w-]{22}','bluesky'=>'[a-zA-Z0-9-]{1,63}(?:\.[a-zA-Z0-9-]{1,63}){1,5}',
'trends'=>'all','tiktok'=>'@[\w.]{1,32}/video/[0-9]{15,22}'];
$extra=['instagram'=>'[A-Za-z0-9_-]{5,32}','reddit'=>'[A-Za-z0-9_]{2,30}/comments/[a-z0-9]{3,12}',
'redditlinks'=>'[A-Za-z0-9_]{2,30}','ttprofile'=>'[A-Za-z0-9_][A-Za-z0-9_.]{0,31}','ttfeed'=>'all',
'pinterest'=>'[A-Za-z0-9_]{1,40}','vimeo'=>'[0-9]{5,14}','dailymotion'=>'[A-Za-z0-9]{4,16}','hn'=>'all'];
// Сохраняем только публичные GET-ответы. Атомарная замена исключает чтение неполной выдачи.
function cacheResult(string $file, array $response): void {
    $tmp=tempnam(dirname($file),'part-');
    if ($tmp===false) return;
    $json=json_encode($response,JSON_INVALID_UTF8_SUBSTITUTE|JSON_UNESCAPED_UNICODE|JSON_UNESCAPED_SLASHES);
    if ($json===false || file_put_contents($tmp,$json)!==strlen($json) || !rename($tmp,$file)) {
        @unlink($tmp);
    }
}
define('MT_SOCIAL_API', true);
require_once __DIR__.'/insights.php';
$library = libraryPatterns(insightQueryPattern());
$insights = insightPatterns($library);
$rules += $extra + $insights;
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');
header('Access-Control-Expose-Headers: Retry-After');
$verb = $_SERVER['REQUEST_METHOD'];
if ($verb==='OPTIONS') {
    http_response_code(204);
    exit;
}
$tool = $_GET['tool'] ?? '';
if (!is_string($tool)) send(400,['error'=>'Укажите один метод tool.']);
if ($tool==='' && $verb==='GET') {
    send(200,[
        'tools'=>array_keys($rules),'postTools'=>ANALYZERS,
        'total'=>count($rules)+count(ANALYZERS),
        'docs'=>'https://tools.crrl.ru/social/#api',
        'openapi'=>'https://tools.crrl.ru/api/v1/social/openapi.json',
        'postman'=>'https://tools.crrl.ru/api/v1/social/social.postman_collection.json',
        'phpKit'=>'https://tools.crrl.ru/api/v1/social/multitool-social-php.zip',
        'catalog'=>'https://tools.crrl.ru/api/v1/social/catalog.json',
        'alternatives'=>'https://tools.crrl.ru/api/v1/social/alternatives.json',
        'directory'=>'https://tools.crrl.ru/api/v1/social/directory.json',
    ]);
}
$post = in_array($tool,ANALYZERS,true);
if (!$post && !isset($rules[$tool])) send(400,['error'=>'Неизвестный метод. Проверьте параметр tool.']);
if ($post) header('Cache-Control: no-store');
if ($verb!==($post?'POST':'GET')) {
    $expected=$post?'POST':'GET';
    header('Allow: '.$expected.', OPTIONS');
    send(405,['error'=>'Для этого метода используйте '.$expected.'.']);
}
$q = $_GET['q'] ?? TREND_DEFAULTS[$tool] ?? (in_array($tool,array_merge(['trends','ttfeed','hn'],GLOBAL_FEEDS),true)?'all':'');
if (!is_string($q) || strlen($q)>(in_array($tool,['xhistory','xrelated'],true)?440:280) || ($post ? $q!=='' : !preg_match('~^(?:'.$rules[$tool].')$~'.(isset($insights[$tool])?'uD':'D'),$q))) {
    send(400,['error'=>'Проверьте площадку и формат q. Пример запроса есть в документации API.']);
}
checkTrendQuery($tool, $q);
$country=insightCountry($tool);
if ($tool==='xcompare' && $q===$country) send(400,['error'=>'Выберите два разных региона.']);
$before=$_GET['before_id']??null;
if($before!==null && (!in_array($tool,['telegram','tgsearch'],true)||!is_string($before)||!preg_match('/^[1-9][0-9]{0,9}$/D',$before)||(int)$before>2147483647))send(400,['error'=>'before_id должен быть положительным ID поста Telegram.']);
$before=(int)$before;
$options = isset($library[$tool]) ? libraryOptions($tool,$q,$before) : null;
$dir='/var/cache/mt-social29/';
if(!is_writable($dir)) send(503,['error'=>'Сервис временно недоступен.']);
// 256 файлов блокировок. Счётчик отдельный для каждого адреса, данные только за текущую минуту.
$ip=hash('sha256',$_SERVER['REMOTE_ADDR']);
$rate=fopen($dir.'lim2-'.substr($ip,0,2),'c+');
if (!$rate || !flock($rate,LOCK_EX)) send(503,['error'=>'Повторите позже.']);
$minute=intdiv(time(),60);
$state=json_decode(stream_get_contents($rate),true);
if (($state['minute']??null)!==$minute) $state=['minute'=>$minute,'hits'=>[]];
$token=substr($ip,2,20);
$count=($state['hits'][$token]??0)+1;
if ($count>30 || ($count===1 && count($state['hits'])>=1024)) {
    fclose($rate);
    header("Retry-After: ".(60-time()%60));
    send(429,['error'=>'Лимит запросов. Повторите через минуту.']);
}
$state['hits'][$token]=$count;
rewind($rate);
ftruncate($rate,0);
fwrite($rate,json_encode($state,JSON_THROW_ON_ERROR));
fclose($rate);
// Для X используем один кеш срезов на регион внутри обработчика, без копий по каждой теме.
$regional=in_array($tool,['xtrends','xday','xtags','xhistory','xrelated','xcompare'],true);
$key=hash('sha256',json_encode([$tool==='crosscharts'?'v4':'v3',$tool,$q,$country,$before],JSON_THROW_ON_ERROR));
if ($options!==null) {
    $key=hash('sha256',$key.json_encode($options,JSON_THROW_ON_ERROR));
}
$file=$dir.'data-'.$key;
if(!$post && !$regional && is_file($file)&&filemtime($file)>time()-600){readfile($file);exit;}
// Не запускаем больше трёх обработчиков одновременно.
for($i=0;$i<3;$i++){
    $slot=fopen($dir.'slot'.$i,'c+');
    if($slot && flock($slot,LOCK_EX|LOCK_NB))break;
}
if($i===3)send(503,['error'=>'Все обработчики заняты. Повторите через несколько секунд.']);
if ($post || isset($insights[$tool])) {
    // Защищаем общие квоты площадок. Чтение из кеша не занимает лимит.
    if ($options!==null) libraryGuard($dir,$tool);
    $answer = runInsight($tool, $q, $country, $post ? analysisInput($tool) : null, $dir, $options, $post ? null : $file);
    $response = ['tool'=>$tool,'q'=>$post?null:$q,'fetchedAt'=>gmdate('c')] + $answer;
    if ($country!=='') $response['country']=$country;
    if ($options!==null) {
        foreach (['kind','term'] as $name) {
            if (isset($options[$name])) $response[$name]=$options[$name];
        }
    }
    if (!$post && !$regional && $answer['items'] && empty($answer['unavailable'])) cacheResult($file, $response);
    send(200,$response);
}
if($tool==='tiktok'){
    $url='https://www.tiktok.com/'.$q;
    $curl=curl_init('https://www.tiktok.com/oembed?url='.rawurlencode($url));
    curl_setopt_array($curl,[CURLOPT_TIMEOUT=>10,CURLOPT_RETURNTRANSFER=>true]);
    $data=json_decode((string)curl_exec($curl),true);
    $id=basename($q);
    // Собираем код сами, HTML поставщика не исполняется.
    $player='https://www.tiktok.com/player/v1/'.$id.'?autoplay=0';
    $rows=($data['type']??'')==='video'?[['author'=>explode('/',$q)[0],'url'=>$url,
        'text'=>'<iframe src="'.$player.'" width="325" height="578" title="TikTok" allowfullscreen></iframe>']]:[];
}elseif($tool==='telegram'){
    $curl=curl_init('https://t.me/s/'.$q.($before?'?before='.$before:''));
    curl_setopt_array($curl,[CURLOPT_TIMEOUT=>10,CURLOPT_RETURNTRANSFER=>true]);
    $html=curl_exec($curl);
    $rows=[];
    if($html && curl_getinfo($curl,CURLINFO_RESPONSE_CODE)===200){
        $doc=new DOMDocument();
        @$doc->loadHTML('<?xml encoding="UTF-8">'.$html,LIBXML_NONET);
        $xp=new DOMXPath($doc);
        foreach($xp->query('//*[@data-post]') as $post){
            $id=$post->getAttribute('data-post');
            if(!preg_match('~^'.preg_quote($q,'~').'/\d+$~iD',$id))continue;
            $postId=(int)basename($id);
            if($before && $postId >= $before)continue;
            $views=trim($xp->evaluate('string(.//*[contains(@class,"tgme_widget_message_views")])',$post));
            $count=null;$approx=false;
            // Telegram округляет значения с суффиксами. Сохраняем исходную строку.
            if(preg_match('/^(\d+(?:[.,]\d+)?)([KMB]?)$/i',preg_replace('/\s+/u','',$views),$parts)){
                $approx=$parts[2]!=='';
                $count=(int)round((float)str_replace(',','.',$parts[1])*[''=>1,'K'=>1000,'M'=>1000000,'B'=>1000000000][strtoupper($parts[2])]);
            }
            $images=[];
            foreach($xp->query('.//*[@style and (contains(@class,"message_photo_wrap") or contains(@class,"video_thumb") or contains(@class,"link_preview_image"))]',$post) as $node){
                if(preg_match("~url\\(['\"]?(https://[^'\"\\s)]+)~i",$node->getAttribute('style'),$matches))$images[]=$matches[1];
            }
            $rows[]=['id'=>$postId,'images'=>array_values(array_unique($images)),'views_count'=>$count,'views_approximate'=>$approx,'text'=>trim($xp->evaluate('string(.//*[contains(@class,"tgme_widget_message_text")])',$post)),
                'date'=>$xp->evaluate('string(.//time/@datetime)',$post),
                'views'=>$views,
                'url'=>'https://t.me/'.$id];
        }
        $rows=array_reverse($rows);
        $next=null;
        foreach($xp->query('//a[contains(@href,"?before=")]') as $a){
            if($rows && preg_match('/[?&]before=([0-9]+)/',$a->getAttribute('href'),$m)){
                $next=min((int)$m[1],min(array_column($rows,'id')));break;
            }
        }
    }
}else{
    $root='/opt/mt-social29/';
    $proc=proc_open(['/usr/bin/timeout','-k','2','18',$root.'bin/python','-I',$root.(isset($extra[$tool])?'extra.py':'feed.py'),$tool,$q],
        [['file','/dev/null','r'],['pipe','w'],['file','/dev/null','a']],$pipes);
    if(!$proc)send(503,['error'=>'Обработчик временно недоступен.']);
    $rows=json_decode(stream_get_contents($pipes[1],4194304),true);
    fclose($pipes[1]);proc_close($proc);
}
if(!$rows && !($tool==='telegram' && $before && isset($xp) && $xp->query('//*[@data-post]')->length))send(502,['error'=>'Источник не вернул открытые данные. Проверьте адрес и доступность публикаций.']);
$result=['tool'=>$tool,'q'=>$q,'fetchedAt'=>gmdate('c'),'items'=>$rows];
if($tool==='telegram')$result+=['before_id'=>$before?:null,'next_before_id'=>$next??null];
cacheResult($file,$result);
send(200,$result);
