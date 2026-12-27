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
if (isset($_SERVER['NOTES_CHECK'])) {
    // Без связки сохраняем обычный вход администратора Memos.
    $cookie = $_COOKIE['__Host-MemosLink'] ?? null;
    http_response_code($cookie === null || ($binding !== '' && hash_equals($binding, $cookie)) ? 204 : 401);
    exit;
}
$dir = '/var/lib/multitool-accounts';
$csrf = $_SESSION['csrf'] ??= bin2hex(random_bytes(32));
$nonce = bin2hex(random_bytes(16));
header("Content-Security-Policy: default-src 'self'; script-src 'nonce-$nonce'; style-src 'nonce-$nonce'; frame-ancestors 'none'; form-action 'self'");
function screen(string $message, bool $old=false): never {
    global $nonce,$csrf;
    ?>
<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Memos · Мультитул</title>
<style nonce="<?=$nonce?>">
.break{flex-basis:100%}*{box-sizing:border-box}body{background:#101411;color:#eff4ed;font:16px/1.5 system-ui;margin:0;padding:6vh 18px}main{max-width:540px;margin:auto}a{color:#cbe991}form{display:flex;flex-wrap:wrap;gap:14px}label{flex:1 1 200px;min-width:0}input,button{display:block;width:100%;margin-top:5px;border:1px solid #596659;background:#1a231c;color:inherit;padding:12px;border-radius:8px;font:inherit}button{width:auto;cursor:pointer}button:first-of-type{background:#cbe991;color:#132010}:focus-visible{outline:3px solid #93c9ff}p{color:#c6d1c5}
</style><main><a href="https://tools.crrl.ru/">Мультитул</a><h1>Личные заметки</h1><p role="status"><?=htmlspecialchars($message)?></p>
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
if ($user === '') screen('Войдите в Мультитул, чтобы открыть свою ленту.');
$lock=fopen($dir.'/accounts.lock','c+');
if (!$lock || !flock($lock,LOCK_EX)) screen('Попробуйте позже.');
$file=$dir.'/accounts.json';
$all=json_decode(file_get_contents($file),true);
if (!isset($all[$user])) screen('Аккаунт не найден.');
if (($_SESSION['notesVerified']??null)!==$user) {
    if (isset($all[$user]['passwordHash'])) screen('Подтвердите вход паролем Мультитула.');
    if (str_starts_with($user,'telegram:')) screen('Повторите вход через CaC.');
    if (($_POST['action']??'')!=='protect' || $_SERVER['REQUEST_METHOD']!=='POST') screen('Задайте пароль для доступа к заметкам этого логина.',true);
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
// У каждого пользователя отдельный случайный секрет, пароль сайта в Memos не передаётся.
function api(string $path,array $body,string $token=''):array {
    $ch=curl_init('http://127.0.0.1:19308/'.$path);
    $headers=['Content-Type: application/json'];
    if ($token!=='') $headers[]='Authorization: Bearer '.$token;
    curl_setopt_array($ch,[CURLOPT_TIMEOUT=>10,CURLOPT_RETURNTRANSFER=>true,CURLOPT_POSTFIELDS=>json_encode($body),CURLOPT_HTTPHEADER=>$headers,
      CURLOPT_HEADERFUNCTION=>function($c,$line)use($path){
        if ($path==='memos.api.AuthService/SignIn' && preg_match('/^Set-Cookie: memos_refresh=([^;]+)/i',$line,$m))
            setrawcookie('memos_refresh',$m[1],['secure'=>true,'httponly'=>true,'path'=>'/','samesite'=>'Lax']);
        return strlen($line);
      }]);
    return json_decode((string)curl_exec($ch),true)?:[];
}
$key=trim(file_get_contents($dir.'/memos.key'));
if(strlen($key)<60) screen('Сервис недоступен.');
$name='mt'.substr(hash_hmac('sha256','name:'.$user,$key),0,24);
$credentials=['username'=>$name,'password'=>hash_hmac('sha256','secret:'.$user,$key)];
function signin(array $credentials): array {
    return api('memos.api.AuthService/SignIn',['passwordCredentials'=>$credentials]);
}
$login=signin($credentials);
if(empty($login['accessToken'])){
    $owner=trim(file_get_contents($dir.'/memos.owner'));
    $admin=api('api/auth/signin',['passwordCredentials'=>['username'=>'owner','password'=>$owner]]);
    if(empty($admin['accessToken'])) screen('Не удалось создать профиль.');
    api('api/users',$credentials+['role'=>'USER','displayName'=>'Мои заметки'],$admin['accessToken']);
    $login=signin($credentials);
}
if(empty($login['accessToken'])||($login['user']['role']??'')!=='USER'||$login['user']['username']!==$name) screen('Не удалось открыть заметки. Повторите вход позже.');
$link=$_SESSION['notesBinding']??=bin2hex(random_bytes(24));
setcookie('__Host-MemosLink',$link,['expires'=>time()+31536000,'secure'=>true,'httponly'=>true,'path'=>'/','samesite'=>'Lax']);
?>
<!doctype html><html lang="ru"><meta charset="utf-8"><title>Открываем заметки</title>
<script nonce="<?=$nonce?>">
localStorage.setItem('memos_access_token',<?=json_encode($login['accessToken'],JSON_HEX_TAG)?>);
localStorage.setItem('memos_token_expires_at',<?=json_encode($login['accessTokenExpireTime'],JSON_HEX_TAG)?>);
localStorage.setItem('multitool-profile',<?=json_encode($name)?>);
location.replace('/');
</script></html>
