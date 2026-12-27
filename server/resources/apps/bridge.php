<?php
declare(strict_types=1);
// Сеанс Мультитула общий для HTTPS-портов одного домена.
header('Cache-Control: private, no-store');
header('X-Frame-Options: DENY');
header('Referrer-Policy: no-referrer');
session_name('multitool_favorites');
session_set_cookie_params(['path'=>'/', 'secure'=>true, 'httponly'=>true, 'samesite'=>'Lax']);
session_start();
$user = $_SESSION['user'] ?? '';
$binding = $_SESSION['notesBinding'] ?? '';
$job = $_SERVER['SERVER_PORT']==='19445';
$app = $job?'JobOps':'TREK';
$tag = '__Host-'.$app.'Link';
// Проверка сеанса и токена текущего приложения.
if (isset($_SERVER['NOTES_CHECK'])) {
    $ok = $binding!=='' && $user!=='' && ($_SESSION['notesVerified']??null)===$user
        && hash_equals($binding,$_COOKIE[$tag]??'');
    $token = $job ? preg_replace('/^Bearer /i','',$_SERVER['HTTP_AUTHORIZATION']??'') : ($_COOKIE['trek_session']??'');
    if ($token!=='') $ok = $ok && hash_equals($_SESSION[$app.'Digest']??'',hash('sha256',$token));
    http_response_code($ok ? 204 : 401);
    exit;
}
$dir = '/var/lib/multitool-accounts';
$csrf = $_SESSION['csrf'] ??= bin2hex(random_bytes(32));
$nonce = bin2hex(random_bytes(16));
header("Content-Security-Policy: default-src 'self'; script-src 'nonce-$nonce'; style-src 'nonce-$nonce'; frame-ancestors 'none'; form-action 'self'");
function screen(string $message, bool $old=false): never {
    global $app,$nonce,$csrf;
    ?>
<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title><?=$app?> · Мультитул</title>
<style nonce="<?=$nonce?>">
.break{flex-basis:100%}*{box-sizing:border-box}body{background:#101411;color:#eff4ed;font:16px/1.5 system-ui;margin:0;padding:6vh 18px}main{max-width:540px;margin:auto}a{color:#cbe991}form{display:flex;flex-wrap:wrap;gap:14px}label{flex:1 1 200px;min-width:0}input,button{display:block;width:100%;margin-top:5px;border:1px solid #596659;background:#1a231c;color:inherit;padding:12px;border-radius:8px;font:inherit}button{width:auto;cursor:pointer}button:first-of-type{background:#cbe991;color:#132010}:focus-visible{outline:3px solid #93c9ff}p{color:#c6d1c5}
</style><main><a href="https://tools.crrl.ru/">Мультитул</a><h1><?=$app?></h1><p role="status"><?=htmlspecialchars($message)?></p>
<form method="post" action="/sso">
<input type="hidden" name="csrf" value="<?=$csrf?>">
<?php if (!$old): ?><label>Логин<input name="username" required autocomplete="username" maxlength="32"></label><?php endif ?>
<label>Пароль<input type="password" name="password" required minlength="10" maxlength="256" autocomplete="<?=$old?'new-password':'current-password'?>"></label>
<div class="break"></div>
<?php if ($old): ?><button name="action" value="protect">Задать пароль</button><?php else: ?><button name="action" value="login">Войти</button><button name="action" value="register">Создать аккаунт</button><?php endif ?>
</form><p>Используйте аккаунт Мультитула. Минимум 10 символов в пароле. Если раньше входили без пароля, сначала войдите в «Избранное» на сайте.</p></main></html>
<?php exit;
}
// Вход и регистрация используют тот же обработчик, что и избранное.
if ($_SERVER['REQUEST_METHOD']==='POST') {
    if (!hash_equals($csrf, (string)($_POST['csrf']??''))) screen('Обновите страницу.');
    if (in_array($_POST['action']??'', ['register','login'], true)) {
        define('MEMOS_FORM',true);
        require '/var/www/tools.crrl.ru/public/api/favorites/index.php';
        exit;
    }
}
if ($user === '') screen('Войдите в Мультитул, чтобы открыть личный кабинет.');
$lock=fopen($dir.'/accounts.lock','c+');
if (!$lock || !flock($lock,LOCK_EX)) screen('Попробуйте позже.');
$file=$dir.'/accounts.json';
$all=json_decode(file_get_contents($file),true);
if (!isset($all[$user])) screen('Аккаунт не найден.');
if (($_SESSION['notesVerified']??null)!==$user) {
    if (isset($all[$user]['passwordHash'])) screen('Подтвердите вход паролем Мультитула.');
    if (str_starts_with($user,'telegram:')) screen('Повторите вход через CaC.');
    if (($_POST['action']??'')!=='protect' || $_SERVER['REQUEST_METHOD']!=='POST') screen('Задайте пароль для доступа к данным этого логина.',true);
    $pass=$_POST['password']??'';
    if (!is_string($pass)||strlen($pass)>256||!preg_match('/^.{10,}$/us',$pass)) screen('Введите пароль от 10 символов.',true);
    $all[$user]['passwordHash']=password_hash($pass,PASSWORD_ARGON2ID);
    $all[$user]['legacy']=true;
    $tmp=tempnam($dir,'protected-');
    $data=json_encode($all,JSON_THROW_ON_ERROR);
    if (!$tmp||file_put_contents($tmp,$data)!==strlen($data)||!rename($tmp,$file)) screen('Не удалось сохранить пароль.');
    session_regenerate_id(true);
    $_SESSION['notesVerified']=$user;
}
flock($lock,LOCK_UN);fclose($lock);
// Производные имена и пароли раздельны для двух сервисов.
$key=file_get_contents($dir.'/apps.key');
if (!$key || strlen($key)<32) screen('Вход временно недоступен.');
$name='mt'.substr(hash_hmac('sha256',$app.'/'.$user,$key),0,24);
$password='Aa1!'.substr(hash_hmac('sha256','pass/'.$app.'/'.$user,$key),0,48);
function callApp(string $path,array $data,string $auth=''):array {
    global $job;
    $ch=curl_init('http://127.0.0.1:'.($job?19305:19306).'/api/'.$path);
    $cookie='';
    curl_setopt_array($ch,[CURLOPT_TIMEOUT=>12,CURLOPT_RETURNTRANSFER=>true,CURLOPT_POSTFIELDS=>json_encode($data),
        CURLOPT_HTTPHEADER=>['Content-Type: application/json','Authorization: Bearer '.$auth],
        CURLOPT_HEADERFUNCTION=>function($c,$line)use(&$cookie){
            if(preg_match('/^Set-Cookie: trek_session=([^;]+)/i',$line,$a)) $cookie=$a[1];
            return strlen($line);
        }]);
    $res=json_decode((string)curl_exec($ch),true);
    return [curl_getinfo($ch,CURLINFO_RESPONSE_CODE),$job?($res['data']['token']??''):$cookie];
}
if ($job) {
    $login=['username'=>$name,'password'=>$password];
    [$status,$token]=callApp('auth/login',$login);
    if ($status===401) {
        $admin=json_decode(file_get_contents($dir.'/job.json'),true);
        [, $access]=callApp('auth/login',$admin);
        if (!$access) screen('Не удалось создать рабочее пространство.');
        [$created]=callApp('workspaces/users',$login,$access);
        if(in_array($created,[201,409],true)) [, $token]=callApp('auth/login',$login);
    }
} else {
    $sock=stream_socket_client('unix:///run/mt-trek.sock',$errno,$error,3);
    if (!$sock) screen('Сервис поездок временно недоступен.');
    stream_set_timeout($sock,8);
    fwrite($sock,json_encode([$name,password_hash($password,PASSWORD_BCRYPT)])."\n");
    if (trim((string)fgets($sock))!=='ok') screen('Профиль пока недоступен.');
    fclose($sock);
    [, $token]=callApp('auth/login',['email'=>$name.'@mt.invalid','password'=>$password]);
}
if (!$token) screen('Не удалось войти. Повторите попытку через минуту.');
$_SESSION[$app.'Digest']=hash('sha256',$token);
$link=$_SESSION['notesBinding']??=bin2hex(random_bytes(24));
$opts=['path'=>'/','secure'=>true,'httponly'=>true,'samesite'=>'Lax'];
setcookie($tag,$link,$opts);
if (!$job) setrawcookie('trek_session',$token,$opts);
session_write_close();
?>
<!doctype html><meta charset="utf-8"><title><?=$app?></title>
<script nonce="<?=$nonce?>">
(async()=>{
 const profile=<?=json_encode($name)?>;
 if(localStorage.getItem('multitool-profile')!==profile){
   localStorage.clear();
   sessionStorage.clear();
   if('caches' in window) await Promise.all((await caches.keys()).map(k=>caches.delete(k)));
   localStorage.setItem('multitool-profile',profile);
 }
 <?php if($job):?>sessionStorage.setItem('jobops.authToken',<?=json_encode($token,JSON_HEX_TAG)?>);<?php endif?>
 location.replace('/');
})();
</script>
