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
$rules+=$extra;
if($_SERVER['REQUEST_METHOD']!=='GET') send(405,['error'=>'Используйте GET.']);
$tool=$_GET['tool']??'';
if($tool==='') send(200,['tools'=>array_keys($rules),'docs'=>'https://tools.crrl.ru/social/#api']);
$q=$_GET['q']??(in_array($tool,['trends','ttfeed','hn'],true)?'all':'');
if(!is_string($tool)||!isset($rules[$tool])||!is_string($q)||strlen($q)>240||!preg_match('~^'.$rules[$tool].'$~D',$q)) send(400,['error'=>'Проверьте площадку и формат идентификатора.']);
$before=$_GET['before_id']??null;
if($before!==null && ($tool!=='telegram'||!is_string($before)||!preg_match('/^[1-9][0-9]{0,9}$/D',$before)||(int)$before>2147483647))send(400,['error'=>'before_id должен быть положительным ID поста Telegram.']);
$before=(int)$before;
$dir='/var/cache/mt-social29/';
if(!is_writable($dir)) send(503,['error'=>'Сервис временно недоступен.']);
// Ограничиваем число запросов с одного адреса в минуту.
$ip=hash('sha256',$_SERVER['REMOTE_ADDR']);
$rate=fopen($dir.'rate-'.substr($ip,0,3),'c+');
if(!$rate||!flock($rate,LOCK_EX)) send(503,['error'=>'Повторите позже.']);
$minute=intdiv(time(),60);
[$last,$count]=array_pad(explode(':',stream_get_contents($rate)),2,0);
$count=(int)$last===$minute?(int)$count+1:1;
rewind($rate); ftruncate($rate,0); fwrite($rate,"$minute:$count"); fclose($rate);
if($count>30) send(429,['error'=>'Лимит запросов. Повторите через минуту.']);
$key=hash('sha256','v2:'.$tool.':'.$q.':'.$before);
$file=$dir.'data-'.$key;
if(is_file($file)&&filemtime($file)>time()-600){readfile($file);exit;}
// Не запускаем больше трёх обработчиков одновременно.
for($i=0;$i<3;$i++){
    $slot=fopen($dir.'slot'.$i,'c+');
    if($slot && flock($slot,LOCK_EX|LOCK_NB))break;
}
if($i===3)send(503,['error'=>'Все обработчики заняты. Повторите через несколько секунд.']);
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
$tmp=tempnam($dir,'part-');
if($tmp && file_put_contents($tmp,json_encode($result,JSON_INVALID_UTF8_SUBSTITUTE)))rename($tmp,$file);
send(200,$result);
