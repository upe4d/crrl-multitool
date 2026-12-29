"""Открытые карточки страниц и сообществ. Не запрашиваем участников, сообщения и закрытые разделы."""
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
import json
import re

import requests

from catalog_http import NoPublicData, RemoteLimit, images, link, numeric, page, payload, plain, public, read


def facebook_page(name):
    url="https://www.facebook.com/"+name
    soup=page(url+"/")
    meta={el["property"]:el["content"].strip() for el in soup.select('meta[property^="og:"][content]')}
    title=meta.get("og:title","")
    canonical=meta.get("og:url","").rstrip("/")
    if not title or canonical.casefold()!=url.casefold():
        raise NoPublicData
    description=meta.get("og:description","").removeprefix(title+". ").strip()
    # Неполную или округлённую метрику не превращаем в точный ноль.
    stats=re.match(r"^([\d,]+) followers?\s*·\s*([\d,]+) talking about this(?:\.\s*|$)",description)
    followers=talking=None
    if stats:
        followers,talking=(numeric(v.replace(",","")) for v in stats.groups())
        description=description[stats.end():]
    return dict(text=title[:250],author=canonical.split("/")[-1],followers=followers,talking=talking,
                bio=plain(description),images=images(meta.get("og:image")),url=canonical,
                website="",provider="Facebook",recordUrl=canonical)


def facebook(q):
    names=list({entry.casefold():entry for entry in q.split(",")}.values())
    if not 1<=len(names)<=3 or any(not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.]{0,62}",n) for n in names):
        raise ValueError("Название страницы")
    rows,skipped=[],[]
    failures=[]
    with ThreadPoolExecutor(2) as pool:
        for name,task in [(n,pool.submit(facebook_page,n)) for n in names]:
            try:
                rows.append(task.result())
            except (NoPublicData,RemoteLimit,requests.RequestException,ConnectionError) as ex:
                skipped.append(name)
                failures.append(ex)
    if skipped:
        from catalog_brands import facebook_records
        try:
            fallback=facebook_records(skipped)
        except (ValueError,RemoteLimit,requests.RequestException,ConnectionError,KeyError):
            if not rows:
                raise
            fallback={}
        rows.extend(fallback.values())
        skipped=[n for n in skipped if n not in fallback]
    if not rows:
        if any(isinstance(ex,RemoteLimit) for ex in failures):
            raise RemoteLimit
        if all(isinstance(ex,NoPublicData) or isinstance(ex,ConnectionError) and
               ex.args[0] in {301,302,404} for ex in failures):
            raise NoPublicData
        raise failures[0]
    rows.sort(key=lambda i:i["followers"] if i["followers"] is not None else -1,reverse=True)
    return dict(items=rows,sources={r["author"]:r["recordUrl"] for r in rows},unavailable=skipped)


def counters(item):
    result={}
    for counter in item.get("interactionStatistic") or []:
        if isinstance(counter,dict):
            action=counter.get("interactionType")
            if isinstance(action,dict):
                result[action.get("@type")]=numeric(counter.get("userInteractionCount"))
    return result


def snapchat(tool,q):
    name=q.lower()
    src="https://www.snapchat.com/@"+name
    soup=page(src)
    profile=None
    clips={}
    for tag in soup.select('script[type="application/ld+json"]')[:60]:
        try:
            item=json.loads(tag.string or "")
        except ValueError:
            continue
        if not isinstance(item,dict):
            continue
        if item.get("@type")=="ProfilePage":
            data=item.get("mainEntity") or {}
            if str(data.get("alternateName","")).lstrip("@").lower()==name:
                profile=dict(text=plain(data.get("name")) or name,author=name,bio=plain(data.get("description")),
                             followers=counters(data).get("FollowAction"),date=item.get("dateModified"),
                             images=images(data.get("image")),url=src)
        elif item.get("@type")=="VideoObject":
            href=link(item.get("url"))
            if not href.lower().startswith(src+"/spotlight/"):
                continue
            stats=counters(item)
            clips[href]=dict(text=plain(item.get("name"),240),author=name,date=item.get("uploadDate"),
                views=stats.get("WatchAction"),likes=stats.get("LikeAction"),comments=stats.get("CommentAction"),
                reposts=stats.get("ShareAction"),images=images(item.get("thumbnailUrl")),url=href)
    if not profile:
        raise NoPublicData
    return public([profile] if tool=="snapprofile" else list(clips.values())[:40],src)


def discord(code):
    # Берём лишь данные сообщества, доступные в предпросмотре приглашения.
    info=payload("https://discord.com/api/v10/invites/"+code,with_counts="true")
    group=info.get("guild")
    if not group or info.get("type")!=0 or not group.get("name"):
        raise NoPublicData
    url="https://discord.gg/"+code
    return public([dict(text=plain(group["name"],150),bio=plain(group.get("description")),
                        members=numeric(info.get("approximate_member_count")),
                        onlineMembers=numeric(info.get("approximate_presence_count")),url=url)],url)


def twitch(q):
    name=q.lower()
    def request(method):
        value=read("https://decapi.me/twitch/"+method+"/"+name,limit=5000,timeout=5).decode("utf8").strip()
        if value.lower().startswith('user not found:'):
            raise NoPublicData
        if not value or re.search(r"^(\s*<|error:|failed to|api error|unauthorized|too many requests)",value,re.I):
            raise ValueError("Некорректный ответ Twitch")
        return value
    with ThreadPoolExecutor(3) as pool:
        title,category,uptime=pool.map(request,["title","game","uptime"])
    if uptime.casefold()==name+" is offline":
        live=False
        seconds=None
    elif re.fullmatch(r"(?:\d+\s+(?:day|hour|minute|second)s?(?:,\s*|\s+)?)+",uptime):
        live=True
        units={"day":86400,"hour":3600,"minute":60,"second":1}
        seconds=sum(int(n)*units[k] for n,k in re.findall(r"(\d+) (day|hour|minute|second)",uptime))
    else:
        raise ValueError("Неизвестный статус эфира")
    url="https://www.twitch.tv/"+name
    return public([dict(text=title[:300],author=name,category=category[:150],live=live,
                        uptimeSec=seconds,url=url)],url)


def linktree(q):
    src="https://linktr.ee/"+q
    soup=page(src)
    rows={}
    # Видимые ссылки профиля. Исключаем навигацию сайта и не переходим по адресам.
    for el in soup.select('a[href][data-testid="LinkClickTriggerLink"], a[href][data-testid="SocialIcon"]')[:180]:
        href=link(el["href"])
        if not href or href in rows:
            continue
        root=urlsplit(href)
        if not root.hostname or "." not in root.hostname or root.hostname in {"linktr.ee","www.linktr.ee"}:
            continue
        title=plain(el.get_text(" ",strip=True),280)
        if el.get("data-testid")=="SocialIcon":
            title=el.get("aria-label") or root.hostname
        rows[href]=dict(text=title or root.hostname,domain=root.hostname,url=href)
    if not rows and not soup.select_one("#__NEXT_DATA__"):
        raise NoPublicData
    return public(list(rows.values())[:100],src)
