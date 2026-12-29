"""Публичные сообщения и статистика Telegram. Закрытые каналы и списки участников не запрашиваем."""
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import parse_qs, urlencode, urlsplit
from statistics import median
import re
import requests

from catalog_http import label, link, images, page, public, RemoteLimit

CHANNEL = re.compile(r"[A-Za-z][A-Za-z0-9_]{3,31}")
COUNTERS = {"subscribers": "followers", "videos": "videos", "photos": "photos", "links": "linkCount"}


def count(raw):
    match = re.fullmatch(r"(\d+(?:[.,]\d+)?)([KMB]?)", re.sub(r"\s+", "", raw).upper())
    if not match:
        return None
    return round(float(match[1].replace(",", ".")) * {"": 1, "K": 1000, "M": 10**6, "B": 10**9}[match[2]])


def message(node, name):
    channel, _, number = node.get("data-post", "").partition("/")
    if channel.lower() != name.lower() or not re.fullmatch(r"\d{1,10}", number):
        return None
    dt = node.select_one("time[datetime]")
    views = label(node.select_one(".tgme_widget_message_views"))
    urls = []
    for element in node.select(".tgme_widget_message_photo_wrap[style],.tgme_widget_message_video_thumb[style],.link_preview_image[style]"):
        match = re.search(r"url\(['\"]?(https://[^\s)'\"]+)", element["style"])
        if match:
            urls.append(match[1])
    message_text = node.select_one(".tgme_widget_message_text")
    if message_text:
        for br in message_text.select("br"):
            br.replace_with("\n")
        text = message_text.get_text("", strip=False).strip()[:4096]
    else:
        text = label(node.select_one(".link_preview_title"))
    return dict(author=channel, id=int(number), text=text, date=dt["datetime"] if dt else "",
                views_count=count(views), views_approximate=bool(re.search("[KMB]", views, re.I)),
                images=images(*urls), url=f"https://t.me/{channel}/{number}")


def feed(name, term="", before=0):
    if not CHANNEL.fullmatch(name):
        raise ValueError("Канал")
    params = {}
    if term:
        params["q"] = term
    if before:
        params["before"] = before
    src = "https://t.me/s/" + name
    doc = page(src, **params)
    header = doc.select_one(".tgme_channel_info_header_title")
    if not header:
        raise ValueError("Нет открытой ленты")
    parsed = {}
    for node in doc.select(".tgme_widget_message[data-post]"):
        row = message(node, name)
        if row and (not before or row["id"] < before):
            parsed[row["id"]] = (row, node)
    entries = [parsed[key] for key in sorted(parsed, reverse=True)]
    older = None
    for nav in doc.select("a[href*='before=']"):
        href = urlsplit(nav["href"])
        if href.path.lower() != "/s/" + name.lower():
            continue
        query = parse_qs(href.query)
        key = query.get("before", [""])[0]
        if entries and re.fullmatch(r"[1-9]\d{0,9}", key) and (not before or int(key) < before):
            older = min(int(key), min(parsed))
            break
    return doc, entries, src + ("?" + urlencode(params) if params else ""), older


def summary(name, doc, rows):
    info = dict.fromkeys(COUNTERS.values())
    for counter in doc.select(".tgme_channel_info_counter"):
        title = label(counter.select_one(".counter_type")).lower().rstrip("s")
        field = COUNTERS.get(title+"s")
        if field:
            info[field] = count(label(counter.select_one(".counter_value")))
    numbers = [r["views_count"] for r in rows if r["views_count"] is not None]
    return dict(author=name, text=label(doc.select_one(".tgme_channel_info_header_title")), **info,
                posts=len(rows), avgViews=round(sum(numbers)/len(numbers)) if numbers else None,
                medianViews=round(median(numbers)) if numbers else None,
                date=rows[0]["date"] if rows else "", url="https://t.me/s/"+name)


def linked(entries):
    data = []
    for post, node in entries:
        found = set()
        for a in node.select(".tgme_widget_message_text a[href], a.tgme_widget_message_link_preview[href]"):
            href = link(a["href"])
            if not href or href in found:
                continue
            host = urlsplit(href).hostname.lower()
            if host in {"t.me", "telegram.me", "www.t.me"}:
                continue
            found.add(href)
            data.append(dict(text=label(a, 130) or host, domain=host, date=post["date"],
                             views_count=post["views_count"], postUrl=post["url"], url=href))
            if len(data) >= 150:
                return data
    return data


def many(tool, names, term):
    # Не смешиваем отсутствующий канал с нулевой статистикой.
    channels = list(dict.fromkeys(names.lower().split(",")))
    if not 1 <= len(channels) <= 5 or not all(CHANNEL.fullmatch(n) for n in channels):
        raise ValueError("Проверьте каналы")
    rows, skipped, sources = [], [], {}
    with ThreadPoolExecutor(max_workers=3) as pool:
        tasks = {n: pool.submit(feed, n, term) for n in channels}
        for name, result in tasks.items():
            try:
                doc, entries, sources[name], _ = result.result()
            except (ValueError, ConnectionError, requests.RequestException, RemoteLimit):
                skipped.append(name)
                continue
            posts = [r for r, _ in entries]
            if tool == "tgchannels":
                rows.append(summary(name, doc, posts))
            else:
                rows.extend(posts)
    if not sources:
        raise ValueError("Каналы не ответили")
    if tool == "tgfeed":
        rows.sort(key=lambda r:r["date"], reverse=True)
    return dict(items=rows, sources=sources, unavailable=skipped)


def fetch(tool, q, term="", before=0):
    if tool == "tgpost":
        name, num = q.split("/")
        if not CHANNEL.fullmatch(name) or not re.fullmatch(r"[1-9]\d{0,9}", num):
            raise ValueError("Адрес поста")
        src = "https://t.me/" + q
        doc = page(src, embed=1, mode="tme")
        node = doc.select_one(".tgme_widget_message[data-post]")
        row = message(node, name) if node else None
        return public([row] if row and row["id"] == int(num) else [], src)
    if tool in {"tgchannels", "tgfeed"}:
        return many(tool, q, term)
    doc, entries, src, older = feed(q, term, before)
    if tool == "tglinks":
        return public(linked(entries), src)
    rows = [r for r, _ in entries]
    if tool == "tgtop":
        rows.sort(key=lambda r:r["views_count"] if r["views_count"] is not None else -1, reverse=True)
        return public([dict(rank=i, **r) for i, r in enumerate(rows,1)], src)
    return public(rows, src, before_id=before or None, next_before_id=older)
