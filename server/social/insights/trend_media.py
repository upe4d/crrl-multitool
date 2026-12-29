"""Открытые подборки видео. Загружаем только показатели и ссылки на страницы."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from decimal import Decimal
import re
from xml.etree import ElementTree

from sources import get, document, label, num

NETWORKS = {"ttvideos": "tiktok", "igvideos": "instagram", "ytvideos": "youtube"}
NET_NAMES = {"tiktok": "TikTok", "instagram": "Instagram", "youtube": "YouTube"}
URLS = {
    "tiktok": re.compile(r"https://(?:www\.)?tiktok\.com/@[\w.-]+/(?:video|photo)/[0-9]{12,23}/?"),
    "instagram": re.compile(r"https://(?:www\.)?instagram\.com/(?:p|reels?)/[\w-]+/?"),
    "youtube": re.compile(r"https://(?:www\.)?youtube\.com/(?:watch\?v=|shorts/)[\w-]{11}/?"),
}
VIDEO_HOME = "https://contentscout.co/trending/"


def short_number(value):
    """Преобразуем сокращённые числа в оценку. При отсутствии числа сохраняем null."""
    m = re.fullmatch(r"([\d]+(?:\.[0-9]+)?)\s*([KMB]?)", value.replace(",", "").strip(), re.I)
    if not m:
        return None
    scale = {"": 1, "K": 1000, "M": 1000000, "B": 1000000000}[m[2].upper()]
    return int(Decimal(m[1]) * scale)


def parse_videos(doc, network):
    updated = doc.select_one("time[datetime]")
    snapshot = updated["datetime"] if updated else None
    rows = []
    for a in doc.select("ol li a[href]"):
        url = a.get("href", "")
        if not URLS[network].fullmatch(url):
            continue
        captions = [label(p) for p in a.select("p")]
        author = None
        if captions and captions[0].startswith("@"):
            author = captions.pop(0).lstrip("@ ").strip()[:100]
        text = " ".join(captions).strip()[:1800]
        if not text:
            image = a.find("img", alt=True)
            text = (image["alt"].strip()[:1800] if image else "") or author or NET_NAMES[network]
        stats = {label(dt).lower(): short_number(label(dt.find_next_sibling("dd"))) for dt in a.select("dt")}
        views = stats.get("views")
        likes, comments = stats.get("likes"), stats.get("comments")
        # Нули у YouTube в этой подборке являются заглушками источника.
        if network == "youtube" and not likes and not comments:
            likes = comments = None
        engagement = None
        if views and likes is not None and comments is not None:
            engagement = round(100 * (likes + comments) / views, 3)
        rows.append(dict(rank=len(rows)+1, platform=NET_NAMES[network], text=text, author=author,
                         views=views, likes=likes, comments=comments, engagement=engagement,
                         snapshot=snapshot, url=url))
    return rows[:10]


def videos(network, topic):
    if not re.fullmatch(r"[a-z][a-z-]{1,20}", topic) or network not in URLS:
        raise ValueError("Раздел недоступен")
    url = VIDEO_HOME + network + "/" + ("" if topic == "all" else topic+"/")
    return parse_videos(document(url), network), url


def compare_videos(topic):
    # Рейтинги независимы. Не выдаём сумму просмотров со всех площадок за общую аудиторию.
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = [pool.submit(videos, network, topic) for network in NET_NAMES]
        groups = [job.result()[0] for job in jobs]
    if not all(groups):
        raise ValueError("Неполная подборка")
    rows = [item for group in groups for item in group]
    return sorted(rows, key=lambda x: (x["rank"], x["platform"])), VIDEO_HOME


def chart_time(doc):
    stamp = re.search(r"Updated\s+(\d{4}-\d{2}-\d{2})\s+(\d\d:\d\d)\s+UTC", label(doc)[:1800])
    return f"{stamp[1]}T{stamp[2]}:00Z" if stamp else None


def youtube_id(node):
    match = re.match(r"^/youtube/video/([a-zA-Z0-9_-]{11})/", node.get("href", "")) if node else None
    return match[1] if match else None


def shorts(tool, region):
    path = "" if region == "ALL" else region.lower()+"/"
    url = "https://chartslist.com/youtube/shorts/" + path
    doc = document(url)
    snapshot = chart_time(doc)
    rows = []
    if tool == "ytrising":
        for rate in doc.select("ul.clist a .rate"):
            a = rate.find_parent("a")
            key = youtube_id(a)
            count = re.match(r"(\d+) Shorts?", label(a.select_one("small"))) if a else None
            if not key or not count:
                continue
            rows.append(dict(rank=len(rows)+1, text=label(a.select_one("b")), videos=int(count[1]),
                             viewsPerHour=short_number(label(rate).split("/")[0]), snapshot=snapshot,
                             url="https://www.youtube.com/shorts/"+key))
    elif tool == "ytshorttags":
        for tag in doc.select(".chips .chip[title]"):
            count = re.match(r"([\d,]+)\s+Shorts?\b", tag["title"], re.I)
            text = label(tag)
            if count and text.startswith("#"):
                from urllib.parse import quote
                rows.append(dict(rank=len(rows)+1, text=text, videos=num(count[1]), snapshot=snapshot,
                                 url="https://www.youtube.com/hashtag/"+quote(text[1:])))
    else:
        for node in doc.select(".sgrid a.sc"):
            key = youtube_id(node)
            if not key:
                continue
            rank = num(label(node.select_one(".sr")).lstrip("#"))
            view = label(node.select_one(".sv")).split()
            rows.append(dict(rank=rank or len(rows)+1, text=label(node.select_one("b")),
                             author=label(node.select_one("small")), views=short_number(view[0]) if view else None,
                             duration=label(node.select_one(".sd")), snapshot=snapshot,
                             url="https://www.youtube.com/shorts/"+key))
    return rows, url


def youtube_daily():
    url = "https://chartslist.com/youtube/"
    doc = document(url)
    rows = []
    snapshot = chart_time(doc)
    for tr in doc.select("tbody tr")[:100]:
        td = tr.select("td")
        key = youtube_id(tr.select_one('a[href^="/youtube/video/"]'))
        if not key or len(td) < 6:
            continue
        rows.append(dict(rank=num(label(td[0])), text=label(td[2].select_one("b")),
                         author=label(td[2].select_one(".ch")), dailyViews=num(label(td[3])),
                         views=num(label(td[4])), likes=num(label(td[5])), move=label(td[1]),
                         snapshot=snapshot, url="https://www.youtube.com/watch?v="+key))
    return rows, url


def trailers():
    channel = "UCi8e0iOVk1fEOogdfu4YgfA"
    feed = ElementTree.fromstring(get("https://www.youtube.com/feeds/videos.xml", channel_id=channel))
    now = datetime.now(timezone.utc)
    rows = []
    for node in feed.findall("{*}entry"):
        text = node.findtext("{*}title", "")
        code = node.findtext("{*}videoId", "")
        stat = node.find(".//{*}statistics")
        if not re.search(r"\b(?:trailer|teaser)s?\b", text, re.I) or not re.fullmatch(r"[\w-]{11}", code):
            continue
        if stat is None or not stat.get("views", "").isdigit():
            continue
        date = node.findtext("{*}published")
        views = int(stat.get("views"))
        # Для совсем новых роликов не экстраполируем первые минуты на полный час.
        hours = (now-datetime.fromisoformat(date)).total_seconds()/3600
        if hours < 0:
            continue
        rows.append(dict(rank=0, text=text, viewsPerHour=round(views/max(1.0, hours)), views=views,
                         date=date, url="https://www.youtube.com/watch?v="+code))
    rows.sort(key=lambda i: -i["viewsPerHour"])
    for rank, row in enumerate(rows, 1):
        row["rank"] = rank
    return rows, "https://www.youtube.com/channel/"+channel



def tiktok_authors(region):
    from sources import creators
    listing, source = creators(region)
    data = []
    for row in listing:
        views, likes, comments, shares, followers = [
            short_number(row[field]) for field in ("avgViews","avgLikes","avgComments","avgShares","followers")
        ]
        if not views or likes is None or comments is None:
            continue
        data.append(dict(rank=0, author=row["author"], engagement=round(100*(likes+comments)/views, 3),
                         shareRate=round(100*shares/views, 3) if shares is not None else None,
                         avgViews=views, followers=followers, sourceRank=row["rank"], url=row["url"]))
    data.sort(key=lambda i: -i["engagement"])
    for rank, row in enumerate(data, 1):
        row["rank"] = rank
    return data, source


def topic_tags(topic):
    from urllib.parse import quote
    from analyze import clean, _TAG
    videos_list, url = videos("tiktok", topic)
    if not videos_list:
        raise ValueError("Нет видео для подсчёта")
    totals = {}
    for row in videos_list:
        for tag in dict.fromkeys(_TAG.findall(clean(row["text"]))):
            item = totals.setdefault(tag, dict(text=tag, videos=0, views=None, likes=None, comments=None,
                                               url="https://www.tiktok.com/tag/"+quote(tag[1:])))
            item["videos"] += 1
            for field in ("views", "likes", "comments"):
                if row[field] is not None:
                    item[field] = (item[field] or 0) + row[field]
    return sorted(totals.values(), key=lambda i: (-i["videos"], -(i["views"] or 0), i["text"]))[:100], url


def fetch(tool, q):
    if tool == "ttengagement":
        return tiktok_authors(q)
    if tool == "tttagrank":
        return topic_tags(q)
    if tool in NETWORKS:
        return videos(NETWORKS[tool], q)
    if tool == "videomix":
        return compare_videos(q)
    if tool == "yttrailers":
        return trailers()
    if tool == "ytdaily":
        return youtube_daily()
    if tool in ("ytshorts", "ytshorttags", "ytrising"):
        return shorts(tool, q)
    raise ValueError("Неизвестный рейтинг видео")
