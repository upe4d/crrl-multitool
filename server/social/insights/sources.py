"""Открытые чарты и рейтинги. Пользователь выбирает только значения из справочника."""
import json
import re
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from urllib.parse import quote, urlsplit
from xml.etree import ElementTree

import requests
from bs4 import BeautifulSoup


def get(url, **params):
    # Один повтор только при обрыве связи или временной ошибке сервера, без ретраев на 403/429.
    import time
    try:
        return read_url(url, params)
    except (requests.Timeout, requests.ConnectionError, requests.exceptions.ChunkedEncodingError):
        pass
    except ConnectionError as error:
        if error.args[0] not in (500,502,503,504):
            raise
    time.sleep(0.35)
    return read_url(url, params)


def read_url(url, params):
    # Не переходим по редиректам и не получаем файлы по ссылкам из выдачи.
    with requests.get(url, params=params, timeout=(3, 8), allow_redirects=False, stream=True,
                      headers={"User-Agent": "MultitoolSocial/1.0 (https://tools.crrl.ru/social/)"}) as r:
        if r.status_code != 200:
            raise ConnectionError(r.status_code)
        data = bytearray()
        for part in r.iter_content(65536):
            if len(data) + len(part) > 5_000_000:
                raise ValueError("Размер ответа выше лимита")
            data.extend(part)
        return bytes(data)


def document(url):
    return BeautifulSoup(get(url).decode("utf-8", "replace"), "html.parser")


def label(node):
    return node.get_text(" ", strip=True) if node else ""


def num(value):
    clean = value.replace(",", "").strip()
    if re.fullmatch(r"[+\-]?\d+", clean):
        return int(clean)
    return None


def stamp(value):
    return datetime.fromtimestamp(float(value), timezone.utc).isoformat()


def google(region):
    url = "https://trends.google.com/trending/rss"
    feed = ElementTree.fromstring(get(url, geo=region))
    data = []
    for i, item in enumerate(feed.findall("./channel/item"), 1):
        name = item.findtext("title", "")
        news = item.find("{*}news_item")
        link = news.findtext("{*}news_item_url", "") if news is not None else ""
        data.append(dict(rank=i, text=name, traffic=item.findtext("{*}approx_traffic", ""),
                         date=parsedate_to_datetime(item.findtext("pubDate")).isoformat(),
                         news=news.findtext("{*}news_item_title", "") if news is not None else "",
                         url=link if link.startswith("https://") else
                         "https://trends.google.com/trends/explore?geo=" + region + "&q=" + quote(name)))
    return data, url + "?geo=" + region


def tokchart(tool):
    suffix = {"tttags": "hashtags", "ttsongs": "songs", "ttsounds": "sounds"}[tool]
    url = "https://tokchart.com/tiktok-trending-" + suffix
    soup = document(url)
    date = re.search(r"\((\d{1,2} \w+ 20\d\d)\)", label(soup.title))
    day = datetime.strptime(date[1], "%d %B %Y").date().isoformat() if date else None
    data = []
    for tr in soup.select("tbody tr")[:10]:
        cells = tr.select("td")
        if len(cells) < (5 if tool == "ttsongs" else 4):
            continue
        name = label(cells[1].select_one(".ui-t")) or label(cells[1])
        title = name.lstrip("#")
        rank = re.match(r"\d+", label(cells[0]))
        if not title or not rank:
            continue
        row = dict(rank=int(rank[0]), text=name)
        if tool == "tttags":
            row.update(growth=label(cells[2]), url="https://www.tiktok.com/tag/" + quote(title))
        elif tool == "ttsongs":
            row.update(author=label(cells[1].select_one(".ui-a")), genre=label(cells[2]),
                       daily=num(label(cells[3])), growth=label(cells[4]), url=url)
        else:
            anchor = cells[1].find("a", href=True)
            href = anchor["href"] if anchor else ""
            row.update(daily=num(label(cells[2])), videos=label(cells[3]),
                       url=href if href.startswith("https://tokchart.com/sounds/") else url)
        row["date"] = day
        data.append(row)
    return data, url


def creators(region):
    segment = {"RU": "-russia", "US": "-united-states", "ALL": ""}[region]
    url = "https://influencers.hypeauditor.com/top-tiktok" + segment + "/"
    data = []
    for tr in document(url).select(".tiktok-row"):
        account = tr.select_one('a[href^="/tiktok/"]')
        if not account:
            continue
        handle = account["href"].strip("/").split("/")[-1]
        cells = tr.select(".row-cell")
        if len(cells) < 7 or not re.fullmatch(r"[\w.]{1,48}", handle):
            continue
        rank = re.match(r"\d+", label(cells[0]))
        if not rank:
            continue
        data.append(dict(rank=int(rank[0]), author=handle, followers=label(cells[2]), avgViews=label(cells[3]),
                         avgLikes=label(cells[4]), avgComments=label(cells[5]), avgShares=label(cells[6]),
                         url="https://www.tiktok.com/@" + handle))
    return data[:50], url


X_REGIONS = {
    "ALL": "",
    "RU": "russia/",
    "US": "united-states/",
    "GB": "united-kingdom/",
    "DE": "germany/",
    "FR": "france/",
    "TR": "turkey/",
    "IN": "india/",
    "JP": "japan/",
    "BR": "brazil/",
    "ES": "spain/",
    "PL": "poland/",
    "CA": "canada/"
}


def xtrends(region):
    url = "https://trends24.in/" + X_REGIONS[region]
    lists = document(url).select("ol.trend-card__list")
    if not lists:
        return [], url
    current = lists[0]
    prev = {label(x): i for i, x in enumerate(lists[1].select("a.trend-link"), 1)} if len(lists) > 1 else {}
    title = current.find_previous_sibling("h3")
    timestamp = stamp(title["data-timestamp"]) if title and title.has_attr("data-timestamp") else None
    data = []
    for i, li in enumerate(current.select("li")[:50], 1):
        name = label(li.select_one("a.trend-link"))
        if not name:
            continue
        count = li.select_one(".tweet-count[data-count]")
        data.append(dict(rank=i, text=name, previous=prev.get(name), movement=prev[name]-i if name in prev else None,
                         posts=num(count["data-count"]) if count else None, date=timestamp,
                         url="https://x.com/search?q=" + quote(name)))
    return data, url


def music(tool):
    spotify = tool == "spotifychart"
    url = "https://kworb.net/" + {"spotifychart": "spotify/country/global_daily.html",
                                  "ytchart": "youtube/", "ytcountries": "youtube/trending.html"}[tool]
    soup = document(url)
    d = re.search(r"20\d\d[/-]\d{2}[/-]\d{2}", label(soup)[:480])
    data = []
    for tr in soup.select("tbody tr")[:50]:
        cells = tr.select("td")
        if len(cells) < (9 if spotify else 5):
            continue
        a = cells[2].select_one('a[href*="track/"]' if spotify else 'a[href*="video/"]')
        if not a:
            continue
        key = urlsplit(a["href"]).path.split("/")[-1].split(".")[0]
        if not re.fullmatch(r"[\w-]{10,30}", key):
            continue
        item = dict(rank=num(label(cells[0])), text=label(cells[2]), move=label(cells[1]))
        if spotify:
            item.update(streams=num(label(cells[6])), streamChange=num(label(cells[7])),
                        weekStreams=num(label(cells[8])), url="https://open.spotify.com/track/" + key)
        else:
            if tool=="ytchart":
                item.update(views=num(label(cells[3])), likes=num(label(cells[4])))
            else:
                item.update(countries=num(label(cells[3])), highlights=label(cells[4]))
            item["url"] = "https://www.youtube.com/watch?v=" + key
        if d:
            item["date"] = d[0].replace("/", "-")
        data.append(item)
    return data, url

def wiki(language):
    # За текущие сутки у Wikimedia ещё нет итогов.
    for days in (1, 2):
        date = datetime.now(timezone.utc).date()-timedelta(days=days)
        url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/top/{language}.wikipedia/all-access/{date:%Y/%m/%d}"
        try:
            pages = json.loads(get(url))["items"][0]["articles"]
        except (ConnectionError, IndexError):
            continue
        data = []
        for article in pages:
            name = article["article"]
            if ":" in name or name in {"Main_Page", "Заглавная_страница", "-"}:
                continue
            data.append(dict(rank=article["rank"], text=name.replace("_", " "), views=article["views"],
                             date=str(date), url=f"https://{language}.wikipedia.org/wiki/{quote(name)}"))
        return data[:50], url
    return [], ""


def bluesky():
    url = "https://public.api.bsky.app/xrpc/app.bsky.unspecced.getTrends"
    items = json.loads(get(url, limit=20))["trends"]
    return [dict(rank=i, text=item.get("displayName"), posts=item.get("postCount"), stage=item.get("status"),
                 date=item.get("startedAt"), url="https://bsky.app/"+item.get("link", "").lstrip("/"))
            for i, item in enumerate(items, 1)], url


def reddit():
    url = "https://raw.githubusercontent.com/mzaiger/TrendingTopics/main/reddit_trends.json"
    data = json.loads(get(url))
    return [dict(rank=item["rank"], text=item["topic"], community=item.get("extra", {}).get("subreddit"),
                 hours=item.get("hours_trending"), date=data["updated"], url=item["url"])
            for item in data["items"][:50] if item.get("url","").startswith("https://www.reddit.com/r/")], \
        "https://github.com/mzaiger/TrendingTopics"


def github(period):
    url = "https://github.com/trending?since="+period
    data = []
    for row in document(url).select("article.Box-row"):
        anchor = row.select_one("h2 a")
        if not anchor:
            continue
        name = anchor["href"].strip("/")
        recent = label(row.select_one("span.float-sm-right")).split()
        data.append(dict(rank=len(data)+1, project=name, text=label(row.select_one("p")),
                         language=label(row.select_one('[itemprop="programmingLanguage"]')),
                         stars=num(recent[0]) if recent else None, url="https://github.com/"+name))
    return data, url


def tags(tool, tag):
    if tool == "taghistory":
        url = "https://mastodon.social/api/v1/tags/" + quote(tag)
        records = json.loads(get(url))
        return [dict(date=stamp(item["day"])[:10], text="#"+records["name"], posts=int(item["uses"]),
                     accounts=int(item["accounts"]), url=records["url"]) for item in records["history"]], url
    url = "https://mastodon.social/api/v1/timelines/tag/" + quote(tag)
    return [dict(date=item["created_at"], text=label(BeautifulSoup(item["content"],"html.parser"))[:3000],
                 likes=item["favourites_count"], replies=item["replies_count"], reposts=item["reblogs_count"],
                 url=item.get("url")) for item in json.loads(get(url, limit=30))
            if item.get("visibility")=="public" and not item.get("sensitive")], url


def apple_page(app,region,link):
    # Если RSS пуст, берём только отзывы, видимые на публичной странице того же приложения и региона.
    url = link
    with requests.get(url, allow_redirects=False, stream=True, timeout=(3,5),
                      headers={"User-Agent":"MultitoolSocial/1.0 (https://tools.crrl.ru/social/)"}) as r:
        if r.status_code in (301,302,307,308):
            dest = urlsplit(r.headers.get("Location",""))
            prefix = "/"+region.lower()+"/app/"
            if dest.scheme!="https" or dest.netloc!="apps.apple.com" or not re.fullmatch(
                    re.escape(prefix)+r"[\w%.-]+/id"+re.escape(app),dest.path):
                return [],link
            url = "https://apps.apple.com"+dest.path+"?see-all=reviews"
        elif r.status_code!=200:
            return [],link
    script = document(url).select_one("#serialized-server-data")
    if not script:
        return [],url
    rows = []
    for element in json.loads(script.get_text()).get("data",[]):
        shelves = element.get("data",{}).get("shelfMapping",{})
        for item in shelves.get("allProductReviews",{}).get("items",[]):
            entry = item.get("review",{})
            if not entry.get("contents") or entry.get("rating") not in range(1,6):
                continue
            text = " — ".join(x for x in (entry.get("title"),entry["contents"]) if x)
            rows.append(dict(rating=entry["rating"],text=text[:3000],date=entry.get("date"),
                             version=None,selection="featured",url=url))
    return rows[:50],url


def store_reviews(tool, app, region):
    if tool == "playreviews":
        from google_play_scraper import reviews, Sort
        lang = {"RU":"ru", "US":"en", "DE":"de", "GB":"en", "KZ":"ru"}[region]
        items, _ = reviews(app, lang=lang, country=region.lower(), sort=Sort.NEWEST, count=50)
        link = "https://play.google.com/store/apps/details?id=" + app + "&gl=" + region + "&hl=" + lang
        return [dict(rating=r["score"], text=(r["content"] or "")[:3000], date=r["at"].date().isoformat(),
                     version=r.get("reviewCreatedVersion"), helpful=r.get("thumbsUpCount"),
                     answered=bool(r.get("replyContent")), url=link+"&reviewId="+quote(r["reviewId"]))
                for r in items if r.get("content")], link
    url = f"https://itunes.apple.com/{region.lower()}/rss/customerreviews/page=1/id={app}/sortby=mostrecent/json"
    items = json.loads(get(url))["feed"].get("entry", [])
    link = f"https://apps.apple.com/{region.lower()}/app/id{app}?see-all=reviews"
    rows = [dict(rating=int(r["im:rating"]["label"]), text=(r["title"]["label"]+" — "+r["content"]["label"])[:3000],
                 date=r["updated"]["label"], version=r.get("im:version",{}).get("label"), selection="recent", url=link)
            for r in items if "im:rating" in r]
    return (rows,link) if rows else apple_page(app,region,link)


def fetch(tool, q, region):
    if tool=="googletrends": return google(q)
    if tool in ("tttags","ttsongs","ttsounds"): return tokchart(tool)
    if tool=="ttcreators": return creators(q)
    if tool=="xtrends": return xtrends(q)
    if tool in ("ytchart","ytcountries","spotifychart"): return music(tool)
    if tool=="wikitop": return wiki(q)
    if tool=="bskytrends": return bluesky()
    if tool=="reddittop": return reddit()
    if tool=="gittrends": return github(q)
    if tool in ("tagfeed","taghistory"): return tags(tool,q)
    if tool in ("playreviews","applereviews"): return store_reviews(tool,q,region)
    from extra_sources import collect
    return collect(tool,q,region)
