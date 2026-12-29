"""Дизайн и расширения. Ссылки ведут на проекты и официальные карточки."""
from calendar import timegm
import re
from urllib.parse import quote

from bs4 import BeautifulSoup
import feedparser

from catalog_http import read, link, iso, images, numeric, payload, plain, public, SourceBusy
from catalog_shared import number, shared


def behance(q):
    source="https://www.behance.net/feeds/projects"
    def prepare():
        raw=read(source)
        if b"<!DOCTYPE" in raw.upper() or b"<item>" not in raw:
            raise SourceBusy
        return raw
    # В ленте только подборка редакции. Поисковый запрос не отправляем автору.
    feed=feedparser.parse(shared("behance",600,prepare))
    if not feed.entries:
        raise SourceBusy
    rows=[]
    for entry in feed.entries[:60]:
        url=link(entry.get("link"))
        name=plain(entry.get("title"),300)
        if not url.startswith("https://www.behance.net/gallery/") or (q.lower()!="all" and q.casefold() not in name.casefold()):
            continue
        img=BeautifulSoup(entry.get("summary",""),"html.parser").select_one("img[src]")
        stamp=entry.get("published_parsed")
        rows.append(dict(text=name,date=iso(timegm(stamp)) if stamp else "",
                         images=images(img["src"] if img else None),url=url))
    return public(rows,"https://www.behance.net/")


def wp_search(tool,q):
    kind="plugins" if tool=="wpplugins" else "themes"
    params={"action":"query_"+kind,"request[search]":q,"request[per_page]":24,
            "request[fields][description]":0,"request[fields][active_installs]":1}
    data=payload("https://api.wordpress.org/"+kind+"/info/1.2/",**params)
    rows=[]
    for item in data[kind][:24]:
        slug=item.get("slug","")
        if not re.fullmatch(r"[a-z0-9._-]{1,140}",slug) or slug in {".",".."}:
            continue
        author=item.get("author") or ""
        if isinstance(author,dict):
            author=author.get("display_name") or author.get("user_nicename")
        votes=numeric(item.get("num_ratings"))
        row=dict(text=plain(item.get("name"),240),version=plain(item.get("version"),60),
                 author=plain(author,130),installs=numeric(item.get("active_installs")),
                 ratingPct=number(item.get("rating")) if votes else None,voteCount=votes,
                 url="https://wordpress.org/"+kind+"/"+slug+"/")
        if kind=="themes":
            shot=item.get("screenshot_url") or ""
            row.update(preview=link(item.get("preview_url")),images=images("https:"+shot if shot.startswith("//") else shot))
        else:
            row.update(bio=plain(item.get("short_description"),270),testedVersion=plain(item.get("tested"),35))
        rows.append(row)
    return public(rows,"https://wordpress.org/"+kind+"/search/"+quote(q,safe="")+"/")


def patterns(q):
    params=dict(search=q,per_page=24,_fields="id,title,link,meta")
    data=payload("https://wordpress.org/patterns/wp-json/wp/v2/wporg-pattern",**params)
    rows=[]
    for item in data[:24]:
        meta=item.get("meta") or {}
        if not isinstance(meta,dict):
            meta={}
        components=(meta.get("wpop_contains_block_types") or "").replace("core/","").split(",")
        rows.append(dict(text=plain(item["title"]["rendered"],160),bio=plain(meta.get("wpop_description"),320),
                         blocks=", ".join(dict.fromkeys(components))[:420],widthPx=numeric(meta.get("wpop_viewport_width")),
                         url=link(item.get("link"))))
    return public(rows,"https://wordpress.org/patterns/?s="+quote(q,safe=""))


def apps(q):
    domain="https://marketplace.atlassian.com"
    data=payload(domain+"/rest/2/addons",text=q,limit=25)
    rows=[]
    for entry in data["_embedded"].get("addons",[])[:25]:
        endpoint=entry.get("_links",{}).get("alternate",{}).get("href","")
        if not endpoint.startswith("/apps/"):
            continue
        info=entry.get("_embedded",{})
        dist=info.get("distribution",{})
        reviews=info.get("reviews",{})
        votes=numeric(reviews.get("count"))
        rows.append(dict(text=plain(entry["name"],180),author=plain(info.get("vendor",{}).get("name"),130),
                         bio=plain(entry.get("tagLine") or entry.get("summary"),320),
                         installs=numeric(dist.get("totalInstalls")),downloads=numeric(dist.get("downloads")),
                         score=number(reviews.get("averageStars")) if votes else None,voteCount=votes,
                         url=link(domain+endpoint)))
    return public(rows,domain+"/search?query="+quote(q,safe=""))


def fetch(tool,q):
    if tool=="behance":
        return behance(q)
    if tool=="wppatterns":
        return patterns(q)
    if tool=="atlassian":
        return apps(q)
    return wp_search(tool,q)
