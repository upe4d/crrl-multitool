"""История позиций X, подборки по хештегам и открытые срезы Google Trends."""
from concurrent.futures import ThreadPoolExecutor
from email.utils import parsedate_to_datetime
from urllib.parse import quote, urlsplit
from xml.etree import ElementTree
import json
import re
import unicodedata

from sources import document, get, label, num, stamp


def normalized(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def safe_url(url, fallback):
    if isinstance(url, str) and url.startswith("https://"):
        try:
            if urlsplit(url).hostname:
                return url
        except ValueError:
            pass
    return fallback


def region_path(region):
    from sources import X_REGIONS
    return X_REGIONS[region]


def snapshots(doc):
    """Снимки могут идти не каждый час. Считаем попадания, а не часы подряд."""
    result = {}
    for card in doc.select("ol.trend-card__list")[:24]:
        header = card.find_previous_sibling("h3")
        if not header or not header.get("data-timestamp"):
            continue
        moment = stamp(header["data-timestamp"])
        points = {}
        for pos, entry in enumerate(card.select("li")[:50], 1):
            name = label(entry.select_one("a.trend-link"))
            if not name:
                continue
            count = entry.select_one(".tweet-count[data-count]")
            points[normalized(name)] = (name, pos, num(count["data-count"]) if count else None)
        if points:
            result[moment] = points
    if not result:
        raise ValueError("Нет срезов позиций")
    return sorted(result.items())


def trends_day(history):
    peak, hits, started, seen, max_posts, names = {}, {}, {}, {}, {}, {}
    for moment, points in history:
        for key, (title, rank, posts) in points.items():
            names[key] = title
            peak[key] = min(rank, peak.get(key, rank))
            hits[key] = hits.get(key, 0) + 1
            started.setdefault(key, moment)
            seen[key] = moment
            if posts is not None:
                max_posts[key] = max(posts, max_posts.get(key, posts))
    last = history[-1][1]
    ordered = sorted(hits, key=lambda k: (-hits[k], peak[k], last.get(k, (None, 51))[1], k))
    rows = []
    for i, key in enumerate(ordered, 1):
        title = names[key]
        rows.append(dict(rank=i, text=title, appearances=hits[key], peak=peak[key],
                         latestRank=last[key][1] if key in last else None, maxPosts=max_posts.get(key),
                         firstSeen=started[key], lastSeen=seen[key],
                         url="https://x.com/search?q="+quote(title, safe="")))
    return rows


def trends_item(history, q):
    key = normalized(q)
    if q == "top":
        key = min(history[-1][1], key=lambda k: history[-1][1][k][1])
    matches = [items[key][0] for _, items in history if key in items]
    if not matches:
        return []
    name = matches[-1]
    rows = []
    for moment, points in history:
        _, position, posts = points.get(key, ("", None, None))
        rows.append(dict(date=moment, text=name, position=position, posts=posts,
                         url="https://x.com/search?q="+quote(name, safe="")))
    return rows


def x_tags(region):
    url = "https://getdaytrends.com/"+region_path(region)
    doc = document(url)
    found = {}
    for table in doc.select("table.ranking.top"):
        for tr in table.select("tr"):
            name = label(tr.select_one("td.main a"))
            if not name.startswith("#"):
                continue
            metric = label(tr.select_one("td.details"))
            match = re.fullmatch(r"([\d,]+)\s+(score|hours?|hrs?)", metric, re.I)
            if not match:
                continue
            item = found.setdefault(normalized(name), dict(text=name, trendScore=None, hours=None,
                                    url="https://x.com/search?q="+quote(name, safe="")))
            field = "trendScore" if match[2].lower() == "score" else "hours"
            item[field] = num(match[1])
    return list(found.values()), url


def google_stories(country):
    url = "https://trends.google.com/trending/rss"
    feed = ElementTree.fromstring(get(url, geo=country))
    stories = []
    for item in feed.findall("./channel/item"):
        name = item.findtext("title", "")
        for news in item.findall("{*}news_item"):
            headline = news.findtext("{*}news_item_title", "")
            link = safe_url(news.findtext("{*}news_item_url", ""), None)
            if not headline or not link:
                continue
            stories.append(dict(topic=name, text=headline, publisher=news.findtext("{*}news_item_source", ""),
                                traffic=item.findtext("{*}approx_traffic", ""),
                                started=parsedate_to_datetime(item.findtext("pubDate")).isoformat(), url=link))
    return stories, url+"?geo="+country


def google_window(order):
    url = "https://raw.githubusercontent.com/mzaiger/TrendingTopics/main/google_trends.json"
    info = json.loads(get(url))
    if info.get("region") != "US":
        raise ValueError("Регион архива изменился")
    items = info["items"]
    rows = []
    for row in items:
        title = row["topic"].strip()
        rank = row.get("rank")
        prior = row.get("rank_4h_ago")
        if not title or not isinstance(rank, int):
            continue
        shift = prior-rank if isinstance(prior, int) else None
        if order == "rising" and (shift is None or shift <= 0):
            continue
        value = row.get("volume_value")
        rows.append(dict(rank=rank, text=title, queriesMin=int(value) if isinstance(value, (float, int)) else None,
                         fourHoursAgo=prior, movement=shift, started=row.get("first_seen"),
                         lastSeen=row.get("last_seen"), snapshot=info["updated"],
                         url="https://trends.google.com/trends/explore?geo=US&q="+quote(title, safe="")))
    if order == "fresh":
        rows.sort(key=lambda item: item["started"] or "", reverse=True)
    elif order == "rising":
        rows.sort(key=lambda item: (-item["movement"], item["rank"]))
    else:
        rows.sort(key=lambda item: (-(item["queriesMin"] or 0), item["rank"]))
    return rows[:150], "https://github.com/mzaiger/TrendingTopics"


def cross_charts(region):
    # Сохраняем номер внутри каждого источника. Метрики площадок несопоставимы.
    from sources import google, xtrends
    from extra_sources import youtube
    providers = {"Google": google, "X": xtrends, "YouTube": youtube}
    rows, links = [], {}
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {p: pool.submit(fn, region) for p, fn in providers.items()}
        for name, result in jobs.items():
            batch, links[name] = result.result()
            if not batch:
                raise ValueError("Нет данных по одной из площадок")
            for r in batch[:10]:
                rows.append(dict(rank=r["rank"], platform=name, text=r["text"], date=r.get("date"),
                                 url=r["url"]))
    return sorted(rows, key=lambda item: item["rank"]), links


def fetch(tool, q, region):
    if tool == "xtags":
        return x_tags(q)
    if tool in {"xday", "xhistory"}:
        url = "https://trends24.in/"+region_path(region if tool == "xhistory" else q)
        history = snapshots(document(url))
        return (trends_day(history) if tool == "xday" else trends_item(history, q)), url
    if tool == "googlehistory":
        return google_window(q)
    if tool == "googlestories":
        return google_stories(q)
    if tool == "crosscharts":
        return cross_charts(q)
    raise ValueError("Неизвестный метод")
