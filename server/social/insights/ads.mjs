// Только открытые объявления. Нет облачного провайдера, ключей и сохранения поисковой истории.
import {searchAds} from 'adscope';
const [, , method, query, country] = process.argv;
const platform = {adsgoogle:'google', adslinkedin:'linkedin'}[method];
if(!['google','linkedin'].includes(platform) || !query) process.exit(2);

try {
  const result = await searchAds({
    platforms:[platform], query, country, provider:'local', active:'all',
    limit:12, signal:AbortSignal.timeout(14000)
  });
  const state=result.platforms[0];
  if(result.creditsUsed || state?.status==='paused') process.exit(4);
  if(state?.status!=='done') process.exit(3);
  const items = result.ads.map(ad=>{
    const creative=ad.creatives?.[0] ?? {};
    const row={
      advertiser:ad.advertiser?.name ?? '',
      format:creative.type ?? 'unknown',
      text:[creative.headline,creative.body].filter(Boolean).join('\n').slice(0,2000),
      cta:creative.cta ?? '',
      status:ad.status ?? 'unknown',
      started:ad.startedAt ?? null,
      ended:ad.endedAt ?? null,
      url:ad.libraryUrl
    };
    return row;
  }).filter(row => row.url?.startsWith(platform==='google'?
    'https://adstransparency.google.com/':'https://www.linkedin.com/ad-library/'));
  const source=platform==='google'?'https://adstransparency.google.com/':'https://www.linkedin.com/ad-library/';
  console.log(JSON.stringify({items,source}));
} catch {
  process.exit(3);
}
