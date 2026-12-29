"""Доски, записи и дневники фильмов. Обрабатываем только официальные страницы и RSS."""
from calendar import timegm
from urllib.parse import quote, urlsplit, unquote
import re

from bs4 import BeautifulSoup
import feedparser

from catalog_http import NoPublicData, images, iso, link, numeric, page, payload, plain, public, read

PINS="https://www.pinterest.com/"


def boards(q):
    user=q.lower()
    src=PINS+user+"/"
    soup=page(src)
    records={}
    for anchor in soup.select('a[href]'):
        parts=unquote(anchor['href']).strip('/').split('/')
        if len(parts)!=2 or parts[0].lower()!=user or not re.fullmatch(r"[^\W_][\w-]{0,119}",parts[1]):
            continue
        path=user+"/"+parts[1]
        title=anchor.select_one('[title]')
        fragments=[t for t in anchor.stripped_strings if t!=',']
        name=title.get("title","") if title else next(iter(fragments),"")
        if not name or path in records:
            continue
        count=re.search(r"(?<![\d.])(\d+(?:[.,]\d+)?[kmb]?)\s+Pins?\b"," ".join(fragments),re.I)
        # Pinterest округляет число пинов. Сохраняем исходную подпись, например 1.2k.
        records[path]=dict(text=plain(name,200),board=path,pinsLabel=count[1] if count else "",
                           images=images(*(i["src"] for i in anchor.select("img[src]")[:3])),
                           url=PINS+quote(path)+"/")
    if not records and not soup.select_one("#__PWS_DATA__"):
        raise NoPublicData
    return public(list(records.values())[:40],src)


def rss_address(tool,q):
    if tool=="tumblr" and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}",q,re.I):
        return "https://"+q.lower()+".tumblr.com/rss"
    if tool=="letterboxd" and re.fullmatch(r"[A-Za-z0-9_]{1,40}",q):
        return "https://letterboxd.com/"+q+"/rss/"
    if tool=="pinterest" and re.fullmatch(r"[a-zA-Z0-9_]{1,40}",q):
        return PINS+q.lower()+"/feed.rss"
    if tool=="pinfeed" and re.fullmatch(r"[a-zA-Z0-9_]{1,40}/[^\W_][\w-]{0,119}",q):
        return PINS+quote(q)+".rss"
    raise ValueError("Формат адреса ленты")


def pinterest(tool,q,term):
    """Фильтр ограничен публичными записями конкретной страницы или RSS."""
    try:
        data=boards(q) if tool=="pinboards" else feed(tool,q)
    except ConnectionError as error:
        if error.args in {(404,),(410,)}:
            raise NoPublicData from error
        raise
    if term:
        query=term.casefold()
        data["items"]=[row for row in data["items"] if query in row["text"].casefold()]
    return data


def feed(tool,q):
    uri=rss_address(tool,q)
    raw=read(uri)
    if b'<!DOCTYPE' in raw.upper():
        raise ValueError("Неподдерживаемый тип XML")
    data=feedparser.parse(raw)
    if not data.version or (data.bozo and not data.entries):
        raise ValueError("Источник не передал RSS")
    result=[]
    for e in data.entries[:40 if tool=="pinterest" else 50]:
        href=link(e.get("link"))
        if not href:
            continue
        date=e.get("published_parsed") or e.get("updated_parsed")
        title=plain(e.get("title"),300)
        row=dict(text=title,date=iso(timegm(date)) if date else None,url=href)
        if tool in {"pinterest","pinfeed"}:
            body=BeautifulSoup(e.get("description","")[:14000],"html.parser")
            thumbs=images(*(img["src"] for img in body.select('img[src]')[:2]))
            if not urlsplit(href).path.startswith("/pin/"):
                continue
            row.update(text=plain(body.get_text(" ",strip=True),500) or title or "Пин",images=thumbs)
            if tool=="pinfeed":
                row["board"]=q
        elif tool=="letterboxd":
            rating=e.get("letterboxd_memberrating","")
            row.update(text=plain(e.get("letterboxd_filmtitle")) or title,year=numeric(e.get("letterboxd_filmyear")),
                       watched=e.get("letterboxd_watcheddate",""),
                       filmRating=float(rating) if re.fullmatch(r"[0-5](?:\.[05])?",rating) and float(rating)<=5 else None)
        else:
            tags=[v.get("term","") for v in e.get("tags",[])[:15]]
            row.update(text=title or plain(e.get("summary",""),400) or "Запись",
                       author=q,tags=", ".join(tags)[:360])
        result.append(row)
    return public(result,uri)


def bilibili(tool,q):
    base="https://api.bilibili.com/x/web-interface/"
    if tool=="bilivideo":
        source="https://www.bilibili.com/video/"+q+"/"
        info=payload(base+"view",bvid=q)
        records=[info.get("data")]
    else:
        source="https://www.bilibili.com/v/popular/all/"
        info=payload(base+"popular",pn=int(q),ps=20)
        records=(info.get("data") or {}).get("list",[])
    if info.get("code") in {-404,62002,62012}:
        raise NoPublicData
    if info.get("code")!=0 or not isinstance(records,list):
        raise ValueError("Нет данных Bilibili")
    rows=[]
    for record in records:
        if not isinstance(record,dict) or not re.fullmatch(r"BV[0-9A-Za-z]{10}",record.get("bvid","")):
            continue
        stats=record.get("stat") or {}
        rows.append(dict(text=plain(record.get("title"),300),author=plain((record.get("owner") or {}).get("name")),
                         category=plain(record.get("tname")),date=iso(record.get("pubdate")),
                         views=numeric(stats.get("view")),likes=numeric(stats.get("like")),comments=numeric(stats.get("reply")),
                         saves=numeric(stats.get("favorite")),reposts=numeric(stats.get("share")),
                         lengthSec=numeric(record.get("duration")),url="https://www.bilibili.com/video/"+record['bvid']+"/"))
    if tool=="bilivideo" and not rows:
        raise NoPublicData
    return public(rows,source)


def dictionary(q):
    data=payload("https://api.urbandictionary.com/v0/define",term=q)
    entries=[]
    for r in data["list"][:20]:
        url=link(r.get("permalink"))
        if not url:
            continue
        entries.append(dict(text=plain(r.get('word'),140),meaning=plain(r.get('definition'),1600),
                            usage=plain(r.get('example'),700),likes=numeric(r.get('thumbs_up')),
                            dislikes=numeric(r.get('thumbs_down')),date=r.get("written_on"),url=url))
    return public(entries,"https://www.urbandictionary.com/define.php?term="+quote(q,safe=""))
