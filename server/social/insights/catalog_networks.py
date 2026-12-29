"""Открытые каталоги и ленты. Из профилей не собираем контактные данные и списки подписчиков."""
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
import re
import json
import requests

from catalog_http import payload, page, public, plain, numeric, images, link, RemoteLimit

BSKY="https://public.api.bsky.app/xrpc/app.bsky."
MASTO="https://mastodon.social/"
GIT="https://api.github.com/"
GH="https://github.com/"


def blue(tool, q):
    src="https://bsky.app/profile/"
    if tool == "bskyfind":
        data=payload(BSKY+"actor.searchActors",q=q,limit=25)
        rows=[dict(author=r["handle"],text=r.get("displayName",""),bio=(r.get("description") or "")[:500],
                   url=src+r["handle"]) for r in data["actors"]]
        return public(rows,"https://bsky.app/search?"+urlencode({"q":q,"type":"users"}))
    if tool=="bskyprofile":
        p=payload(BSKY+"actor.getProfile",actor=q)
        return public([dict(text=p.get("displayName",""),author=p["handle"],bio=p.get("description",""),
                            followers=p.get("followersCount"),following=p.get("followsCount"),
                            posts=p.get("postsCount"),date=p.get("createdAt"),url=src+p["handle"])],src+q)
    if tool=="bskyfeeds":
        feeds=payload(BSKY+"feed.getActorFeeds",actor=q,limit=40)["feeds"]
        rows=[dict(text=f["displayName"],author=f["creator"]["handle"],likes=f.get("likeCount"),
                   bio=(f.get("description") or "")[:500],url=src+q+"/feed/"+f["uri"].rsplit("/",1)[1]) for f in feeds]
        return public(rows,src+q+"/feeds")
    data=payload(BSKY+"feed.getAuthorFeed",actor=q,limit=75,filter="posts_no_replies")
    rows=[]
    for record in data["feed"]:
        p=record["post"]
        if p['author']['handle'].lower()!=q.lower() or p["record"].get("reply"):
            continue
        likes,shares,replies=(p.get(k) or 0 for k in ("likeCount","repostCount","replyCount"))
        pics=(p.get("embed") or {}).get("images") or []
        rows.append(dict(text=p["record"].get("text",""),interactions=likes+shares+replies,
                         likes=likes,reposts=shares,replies=replies,date=p["record"]["createdAt"],
                         images=images(*(v.get("thumb") for v in pics)),url=src+q+'/post/'+p["uri"].split('/')[-1]))
    rows.sort(key=lambda r:r["interactions"],reverse=True)
    return public(rows[:25],src+q)


def masto_row(p):
    return dict(author=p["account"]["acct"],text=plain(p["content"],3500),date=p["created_at"],
                likes=p.get("favourites_count"),reposts=p.get("reblogs_count"),replies=p.get("replies_count"),
                statusId=p['id'],images=images(*(m.get('preview_url') for m in p.get('media_attachments',[]))),
                url=link(p.get("url")) or MASTO+"web/statuses/"+p["id"])


def mastodon(tool, q):
    if tool=="mastodiscuss":
        tree=payload(MASTO+"api/v1/statuses/"+q+"/context")
        return public([masto_row(p) for p in tree["descendants"][:80] if p.get("visibility")=="public"],
                      MASTO+"web/statuses/"+q)
    if tool=="mastofeed":
        user=payload(MASTO+'api/v1/accounts/lookup',acct=q)
        if not re.fullmatch(r"[0-9]{1,24}",user['id']):
            raise ValueError("Аккаунт")
        feed=payload(MASTO+'api/v1/accounts/'+user['id']+'/statuses',limit=30,exclude_reblogs='true',
                     exclude_replies='true')
        return public([masto_row(p) for p in feed if p.get("visibility")=="public"],MASTO+"@"+q)
    field="hashtags" if tool=="mastotags" else "accounts"
    exact=False
    try:
        result=payload(MASTO+"api/v2/search",type=field,q=q,limit=25,_timeout=9 if field=="hashtags" else 11)[field]
    except (requests.Timeout,requests.ConnectionError,ConnectionError) as error:
        # При сбое общего поиска доступна отдельная статистика тега. Лимиты и запреты не повторяем.
        if field!="hashtags" or isinstance(error,ConnectionError) and error.args[0] not in {500,502,503,504}:
            raise
        if not re.fullmatch(r"[\w]{1,60}",q):
            raise ValueError("Хештег")
        try:
            tag=payload(MASTO+"api/v1/tags/"+q,_timeout=4)
        except ConnectionError as lookup_error:
            if lookup_error.args[0]==404:
                from catalog_http import SourceBusy
                raise SourceBusy from lookup_error
            raise
        if tag.get("name","").casefold()!=q.casefold():
            raise ValueError("Другой хештег")
        result=[tag]
        exact=True
    if field=="hashtags":
        rows=[]
        for tag in result:
            counts=[numeric(x.get("uses")) for x in (tag.get("history") or [])[:7]]
            total=sum(counts) if counts and None not in counts else None
            rows.append(dict(text="#"+tag["name"],posts=total,url=link(tag.get("url"))))
    else:
        rows=[dict(text=r.get("display_name",""),author=r["acct"],followers=r.get('followers_count'),
                   posts=r.get('statuses_count'),lastPost=r.get("last_status_at"),url=link(r.get("url"))) for r in result]
    return public(rows,MASTO+"search?"+urlencode({"q":q,"type":field}),**({"exactOnly":True} if exact else {}))


def threads(q):
    url="https://www.threads.com/@"+q
    soup=page(url)
    def meta(name):
        tag=soup.select_one(f'meta[property="og:{name}"]')
        return tag.get('content','') if tag else ''
    title=meta('title')
    if '@'+q.lower() not in title.lower():
        raise ValueError("Нет профиля")
    # Threads публикует округлённые числа. Возвращаем именно их, не создавая ложной точности.
    parts=meta('description').split(' • ',2)
    counts=len(parts)==3 and 'ollower' in parts[0]
    bio=parts[-1].split('. See the latest')[0] if counts else meta('description')
    return public([dict(text=title.split(' (@')[0],author=q,followersLabel=parts[0] if counts else "",
                        postsLabel=parts[1] if counts else "",bio=bio[:440],url=url)],url)


def profile(q):
    url='https://www.tiktok.com/@'+q
    soup=page(url)
    tag=soup.select_one("#__UNIVERSAL_DATA_FOR_REHYDRATION__")
    if not tag:
        raise ValueError("Нет открытого профиля")
    info=json.loads(tag.string)['__DEFAULT_SCOPE__']['webapp.user-detail'].get("userInfo") or {}
    author=info.get("user") or {}
    if str(author.get('uniqueId','')).lower()!=q.lower() or author.get('privateAccount'):
        raise ValueError("Нет открытого профиля")
    stats=info.get("statsV2") or info.get("stats") or {}
    likes=numeric(stats.get('heartCount',stats.get('heart')))
    videos=numeric(stats.get("videoCount"))
    return dict(author=q,text=author.get("nickname",""),followers=numeric(stats.get("followerCount")),
                videos=videos,likes=likes,avgLikes=round(likes/videos) if videos and likes is not None else None,url=url)


def tiktok(q):
    names=list(dict.fromkeys(q.lower().split(',')))
    rows,skipped=[],[]
    with ThreadPoolExecutor(2) as pool:
        tasks={name:pool.submit(profile,name) for name in names}
        for name,f in tasks.items():
            try:
                rows.append(f.result())
            except (ValueError, KeyError, RemoteLimit, requests.RequestException,ConnectionError):
                skipped.append(name)
    if not rows:
        raise ValueError("Нет открытых профилей")
    return dict(items=sorted(rows,key=lambda r:r["followers"] or 0,reverse=True),
                sources={r["author"]:r["url"] for r in rows},unavailable=skipped)


def github(tool,q):
    if tool=="gitsearch":
        data=payload(GIT+"search/repositories",q=q,sort="stars",per_page=25)
        rows=[dict(text=r["full_name"],stars=r["stargazers_count"],forks=r["forks_count"],
                  language=r["language"],bio=(r.get("description") or "")[:400],date=r["pushed_at"],
                  url=link(r["html_url"])) for r in data["items"]]
        return public(rows,GH+"search?"+urlencode({"type":"repositories","q":q}))
    if tool=="gitreleases":
        data=payload(GIT+"repos/"+q+"/releases",per_page=25)
        return public([dict(text=r.get('name') or r['tag_name'],version=r["tag_name"],
                            date=r.get('published_at'),files=len(r["assets"]),
                            downloads=sum(v["download_count"] for v in r['assets']),
                            url=link(r['html_url'])) for r in data if not r.get("draft")],GH+q+"/releases")
    data=payload(GIT+"repos/"+q+"/contributors",per_page=50)
    return public([dict(text=r["login"],contributions=r["contributions"],url=link(r["html_url"]))
                   for r in data if r.get('type')=='User'],GH+q+"/graphs/contributors")
