<?php
declare(strict_types=1);

namespace Multitool\Social;

use InvalidArgumentException;
use RuntimeException;

/**
 * PHP 8.1+ с cURL. Не требует Composer.
 * Код ошибок HTTP доступен в $error->getCode().
 */
final class Client
{
    private const API = 'https://tools.crrl.ru/api/v1/social/';

    /** Публичный GET. У разных методов q задаёт ID, страну, период или слово. */
    public function fetch(
        string $tool, string $q='all', ?string $country=null, ?int $beforeId=null,
        ?string $term=null, ?string $kind=null
    ): array {
        $params = ['tool'=>$tool, 'q'=>$q];
        if ($country!==null) $params['country']=$country;
        if ($beforeId!==null) $params['before_id']=$beforeId;
        if ($term!==null) $params['term']=$term;
        if ($kind!==null) $params['kind']=$kind;
        return $this->request($params);
    }

    /** Для разбора передайте содержимое файла в UTF-8. Чтение файлов остаётся у вызывающей стороны. */
    public function captions(string $text, string $format='srt'): array
    {
        if (!in_array($format, ['srt', 'vtt'], true)) {
            throw new InvalidArgumentException('Допустимы srt и vtt.');
        }
        return $this->request(['tool'=>'captiontext'], ['format'=>$format, 'text'=>$text]);
    }

    /** POST. В growth items относится к текущему периоду, previous — к предыдущему. */
    public function analyze(string $tool, array $items, ?array $previous=null): array
    {
        $body = ['items'=>array_values($items)];
        if ($previous!==null) $body['previous']=array_values($previous);
        return $this->request(['tool'=>$tool], $body);
    }

    /** От новых публикаций к старым. Для следующего запуска сохраните последний ID отдельно для каждого канала. */
    public function telegram(string $channel, int $maxPages=1, ?int $beforeId=null, ?string $term=null): \Generator
    {
        if ($maxPages<1 || $maxPages>25) {
            throw new InvalidArgumentException('За один вызов можно запросить от 1 до 25 страниц.');
        }
        $tool = $term===null ? 'telegram' : 'tgsearch';
        $seen = [];
        for ($i=0; $i<$maxPages; $i++) {
            $page = $this->fetch($tool, $channel, beforeId:$beforeId, term:$term);
            foreach ($page['items'] as $post) {
                if (isset($seen[$post['id']])) continue;
                $seen[$post['id']]=true;
                yield $post;
            }
            $next=$page['next_before_id'] ?? null;
            if (!is_int($next) || $next<=0 || ($beforeId!==null && $next>=$beforeId)) break;
            $beforeId=$next;
        }
    }

    private function request(array $params, ?array $body=null): array
    {
        $url = self::API.'?'.http_build_query($params, '', '&', PHP_QUERY_RFC3986);
        $ch = curl_init($url);
        $headers = ['Accept: application/json'];
        $options = [
            CURLOPT_RETURNTRANSFER=>true, CURLOPT_CONNECTTIMEOUT=>5, CURLOPT_TIMEOUT=>26,
            CURLOPT_FOLLOWLOCATION=>false, CURLOPT_ENCODING=>'',
        ];
        if ($body!==null) {
            $headers[]='Content-Type: application/json';
            $options[CURLOPT_POSTFIELDS]=json_encode($body,JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR);
        }
        $options[CURLOPT_HTTPHEADER]=$headers;
        curl_setopt_array($ch,$options);
        $raw=curl_exec($ch);
        if ($raw===false) throw new RuntimeException('Сетевая ошибка: '.curl_error($ch));
        $status=(int)curl_getinfo($ch,CURLINFO_RESPONSE_CODE);
        $response=json_decode($raw,true);
        if ($status!==200 || !is_array($response['items']??null)) {
            throw new RuntimeException((string)($response['error']??'Некорректный ответ API'),$status);
        }
        return $response;
    }
}
