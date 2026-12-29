<?php
declare(strict_types=1);
// Публичный каталог не принимает пользовательский текст и не выполняет команды.
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Cache-Control: public, max-age=300');
function reply(int $status, array $data): never {
    http_response_code($status);
    echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR);
    exit;
}
if (!in_array($_SERVER['REQUEST_METHOD'] ?? 'GET', ['GET', 'HEAD'], true)) {
    header('Allow: GET, HEAD');
    reply(405, ['error'=>'method']);
}
// Разрешены только страницы собственного каталога, без перенаправлений от клиента.
$names = [
    'reclip'=>'Reclip', 'currency-converter'=>'Currency converter', 'percentage-calculator'=>'Percentages',
    'qr-generator'=>'QR generator', 'image-converter'=>'Image converter', 'text-counter'=>'Text counter',
    'uuid-generator'=>'UUID generator', 'json-formatter'=>'JSON formatter', 'unix-timestamp'=>'Unix timestamp',
    'password-generator'=>'Password generator', 'base64'=>'Base64', 'unit-converter'=>'Unit converter',
    'color-converter'=>'Colour converter', 'number-base-converter'=>'Number bases', 'notepad'=>'Notepad',
];
$source = @file_get_contents(dirname(__DIR__, 2).'/directions/catalog.json');
$catalog = json_decode($source ?: '', true);
if (!is_array($catalog)) reply(503, ['error'=>'catalog_unavailable']);
$pages = array_column($catalog, null, 'url');
$items = [];
foreach ($names as $id=>$en) {
    $path = $id === 'reclip' ? '/reclip/' : "/browsery/tools/$id/";
    if (!isset($pages[$path]['title'])) continue;
    $row = $pages[$path];
    $items[$id] = ['id'=>$id, 'title'=>$row['title'], 'en'=>$en, 'description'=>$row['description'] ?? '', 'path'=>$path];
}
if (!$items) reply(503, ['error'=>'empty_catalog']);
// Методы соцсетей используют собственный справочник параметров и схемы ответов.
$items['social'] = [
    'id'=>'social', 'title'=>'Соцсети и аналитика', 'en'=>'Social media and analytics',
    'description'=>'Тренды, публикации, комментарии, отзывы, хештеги и реклама.',
    'path'=>'/social/', 'api'=>'/api/v1/social/', 'docs'=>'/social/#api',
    'openapi'=>'/api/v1/social/openapi.json',
    'postman'=>'/api/v1/social/social.postman_collection.json',
    'phpKit'=>'/api/v1/social/multitool-social-php.zip',
];
if (isset($_GET['id'])) {
    $id = $_GET['id'];
    if (!is_string($id) || !isset($items[$id])) reply(404, ['error'=>'unknown_tool']);
    reply(200, ['version'=>1, 'tool'=>$items[$id]]);
}
reply(200, ['version'=>1, 'tools'=>array_values($items)]);
