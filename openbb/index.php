<?php
// Данные обновляет сервер по расписанию. Страница не обращается к провайдеру.
$prices=json_decode((string)@file_get_contents('/var/lib/mt-quotes/prices.json'),true) ?: [];
?>
<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>OpenBB · Котировки акций</title>
<style>
body{background:#101411;color:#eef3ed;font:16px/1.5 system-ui;margin:clamp(16px,5vw,72px) auto;padding:0 16px;max-width:1080px}
a{color:#cef190}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr));gap:14px}
article{background:#19201b;border:1px solid #39483e;border-radius:14px;padding:18px}
h1{font-size:clamp(28px,5vw,52px);line-height:1.1;text-wrap:balance;margin-bottom:12px}
h2{font-size:18px;margin:0}small,p{color:#bcc8bd}strong{font-size:30px;font-variant-numeric:tabular-nums}
b{color:#bcf590;margin-left:10px}.down{color:#ffa392}a:focus-visible{outline:3px solid #a3d8ff}
</style><main><a href="/resources/#openbb">← Мультитул</a>
<h1>OpenBB · Акции США</h1>
<p>Цена закрытия в долларах и изменение к предыдущей торговой сессии. Дата указана для каждой акции.</p>
<section>
<?php foreach(['AAPL'=>'Apple','MSFT'=>'Microsoft','NVDA'=>'NVIDIA','GOOGL'=>'Alphabet','AMZN'=>'Amazon','META'=>'Meta'] as $ticker=>$company):?>
<article><h2><?=$ticker?> · <?=$company?></h2>
<?php if(isset($prices[$ticker])): [$day,$price,$delta]=$prices[$ticker];?>
<strong><?=number_format($price,2,',',' ')?> $</strong>
<b class="<?=$delta<0?'down':''?>"><?=sprintf('%+.2f',$delta)?>%</b><br>
<small><?=date('d.m.Y',strtotime($day))?></small>
<?php else:?><small>Пока нет данных</small><?php endif?></article>
<?php endforeach?></section>
<p>Источник данных — Yahoo Finance через <a href="https://github.com/openbq-org/OpenBB">OpenBB</a>. Проверяем цены каждые четыре часа.</p></main></html>