"""RuTube. Возвращаем сведения о публичных роликах и только открытые комментарии."""
from datetime import datetime
import re
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

from catalog_http import NoPublicData, images, iso, numeric, payload, plain, public

ROOT="https://rutube.ru"
MOSCOW=ZoneInfo("Europe/Moscow")


def published(value):
    # В ответах без пояса RuTube время соответствует московскому на странице видео.
    try:
        stamp=datetime.fromisoformat(str(value))
    except ValueError:
        return ""
    return (stamp if stamp.tzinfo else stamp.replace(tzinfo=MOSCOW)).isoformat()


def video(item):
    code=str(item.get("id",""))
    if not re.fullmatch(r"[a-f0-9]{32}",code) or any(
        item.get(flag) for flag in ("is_deleted","is_paid","is_adult","is_hidden","is_private")):
        return None
    author=item.get("author") or {}
    return dict(text=plain(item.get("title"),420),author=plain(author.get("name"),160),
                channelId=str(numeric(author.get("id")) or ""),videoKey=code,
                category=plain((item.get("category") or {}).get("name"),90),
                views=numeric(item.get("hits")),lengthSec=numeric(item.get("duration")),
                date=published(item.get("publication_ts")),images=images(item.get("thumbnail_url")),
                url=ROOT+"/video/"+code+"/")


def comments(q):
    page=payload(ROOT+"/api/comments/video/"+q+"/",format="json")
    url=ROOT+"/video/"+q+"/"
    rows=[]
    for item in page["results"][:40]:
        if item.get("is_deleted") or item.get("state")!=1 or item.get("video_id")!=q:
            continue
        text=plain(item.get("text"),3200)
        if not text:
            continue
        # 64-битные идентификаторы не должны терять точность при открытии JSON в браузере.
        rows.append(dict(text=text,commentId=str(item.get("id") or ""),
                         date=iso(item.get("created_ts_real")) or published(item.get("created_ts")),
                         likes=numeric(item.get("likes_number")),replies=numeric(item.get("replies_number")),
                         pinned=bool(item.get("is_pinned")),url=url))
    return public(rows,url)


def fetch(tool,q):
    try:
        return listing(tool,q)
    except ConnectionError as error:
        if tool!="rusearch" and error.args in {(404,),(410,)}:
            raise NoPublicData from error
        raise


def listing(tool,q):
    if tool=="rusearch":
        data=payload(ROOT+"/api/search/video/",query=q,format="json")
        source=ROOT+"/search/?"+urlencode({"query":q})
    elif tool=="ruchannel":
        if not re.fullmatch(r"[1-9][0-9]{0,11}",q):
            raise ValueError("ID канала")
        data=payload(ROOT+"/api/video/person/"+q+"/",format="json")
        source=ROOT+"/channel/"+q+"/"
    else:
        if not re.fullmatch(r"[a-f0-9]{32}",q):
            raise ValueError("ID видео")
        if tool=="rucomments":
            return comments(q)
        row=video(payload(ROOT+"/api/video/"+q+"/",format="json"))
        if not row or row["videoKey"]!=q:
            raise NoPublicData
        return public([row],row["url"])
    rows={}
    for entry in data["results"][:100]:
        record=video(entry)
        if record and (tool!="ruchannel" or q==record["channelId"]):
            rows.setdefault(record["videoKey"],record)
    return public(list(rows.values()),source)
