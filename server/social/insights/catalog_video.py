"""Видео по запросу и открытые данные страниц. Никаких запросов к файлам или встроенным плеерам."""
from urllib.parse import urlencode, quote
from xml.etree import ElementTree
import json
import re
import time

from catalog_http import SourceBusy, read, page, public, images, numeric, payload, link, label, iso

YT="https://www.youtube.com/"


def initial(html, marker):
    # Берём только буквальный JSON. Скрипты страницы не выполняем.
    start=html.find(marker)
    if start==-1:
        raise ValueError("Разметка изменилась")
    return json.JSONDecoder().raw_decode(html[start+len(marker):].lstrip())[0]


def title(item):
    return item.get('simpleText') or ''.join(t.get('text','') for t in item.get('runs',[]))


def video_url(key):
    return YT+"watch?v="+key


def thumbnail(key):
    return ["https://i.ytimg.com/vi/"+key+"/hqdefault.jpg"]


def yt_details(key):
    src=video_url(key)
    html=read(src,{"hl":"en"}).decode("utf8","replace")
    obj=initial(html,"var ytInitialPlayerResponse =")
    info=obj.get('videoDetails',{})
    more=obj.get("microformat",{}).get("playerMicroformatRenderer",{})
    if info.get('videoId')!=key or info.get("isPrivate"):
        raise ValueError("Нет открытых данных о ролике")
    return public([dict(text=info['title'],author=info.get('author'),channelId=info['channelId'],
                        views=numeric(info.get('viewCount')),lengthSec=numeric(info.get("lengthSeconds")),
                        date=more.get('publishDate'),category=more.get('category'),
                        tags=', '.join(info.get('keywords',[])[:60])[:1800],images=thumbnail(key),url=src)],src)


def search_sections(params):
    """Отличаем пустой результат от неполной страницы YouTube."""
    start=time.monotonic()
    for attempt in range(2):
        try:
            raw=read(YT+"results",params).decode('utf8','replace')
        except ConnectionError as error:
            if error.args and error.args[0] in {500,502,503,504}:
                raise SourceBusy from error
            raise
        # При сетевой ошибке повтор уже выполняется в read(). Здесь обрабатываем
        # только незавершённый JSON или неполный ответ с HTTP 200.
        try:
            data=initial(raw,"var ytInitialData =")
            sections=data['contents']['twoColumnSearchResultsRenderer']['primaryContents']['sectionListRenderer']['contents']
            if isinstance(sections,list):
                return sections,raw
        except (ValueError,TypeError,KeyError):
            pass
        if attempt or "var ytInitialData =" not in raw or time.monotonic()-start>4:
            break
        time.sleep(0.45)
    raise SourceBusy


def yt_search(q):
    params=dict(search_query=q,hl='en',gl='US')
    results,html=search_sections(params)
    rows, seen=[], set()
    for block in results:
        for item in block.get("itemSectionRenderer",{}).get('contents',[]):
            r=item.get("videoRenderer",{})
            key=r.get('videoId','')
            if not re.fullmatch(r"[a-zA-Z0-9_-]{11}",key) or key in seen:
                continue
            seen.add(key)
            by=r.get("ownerText") or r.get('longBylineText') or {}
            channel=next((n.get('navigationEndpoint',{}).get('browseEndpoint',{}).get('browseId') for n in by.get('runs',[])),None)
            count=re.fullmatch(r"([\d,]+) views?",title(r.get('viewCountText',{})))
            rows.append(dict(text=title(r.get('title',{})),author=title(by),channelId=channel,
                         views=numeric(count[1].replace(',','')) if count else None,
                         duration=title(r.get('lengthText',{})),images=thumbnail(key),url=video_url(key)))
    if not rows and '"videoRenderer"' in html:
        raise SourceBusy
    return public(rows[:25],YT+"results?"+urlencode(params))


def yt_rss(tool,q):
    playlist=tool=="ytplaylist"
    feed=read(YT+"feeds/videos.xml",{"playlist_id" if playlist else "channel_id":q})
    if b'<!DOCTYPE' in feed.upper():
        raise ValueError("Неподдерживаемый тип XML")
    root=ElementTree.fromstring(feed)
    rows=[]
    for node in root.findall('{*}entry'):
        key=node.findtext('{*}videoId','')
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}",key):
            continue
        opts=node.find('.//{*}statistics')
        votes=node.find('.//{*}starRating')
        rows.append(dict(text=node.findtext('{*}title'),author=node.findtext('{*}author/{*}name'),
                date=node.findtext('{*}published'),views=numeric(opts.get('views')) if opts is not None else None,
                ratings=numeric(votes.get("count")) if votes is not None else None,
                images=thumbnail(key),url=video_url(key)))
    if not playlist:
        rows.sort(key=lambda r:r["views"] if r["views"] is not None else -1,reverse=True)
    src=YT+("playlist?list=" if playlist else "channel/")+q
    return public([dict(rank=i,**row) for i,row in enumerate(rows,1)],src)


def daily(q):
    data=payload('https://api.dailymotion.com/videos',search=q,limit=25,
        fields='id,title,created_time,views_total,duration,owner.screenname,thumbnail_url,url')
    rows=[dict(text=v["title"],author=v.get("owner.screenname"),views=v.get("views_total"),
               date=iso(v["created_time"]),lengthSec=v.get("duration"),
               images=images(v.get('thumbnail_url')),url=link(v.get('url'))) for v in data['list']]
    return public(rows,"https://www.dailymotion.com/search/"+quote(q,safe='')+"/videos")


def tiktok(q):
    url="https://www.tiktok.com/"+q
    soup=page(url)
    tag=soup.select_one("#__UNIVERSAL_DATA_FOR_REHYDRATION__")
    if not tag:
        raise ValueError("Нет открытого описания ролика")
    payload=json.loads(tag.string)['__DEFAULT_SCOPE__']['webapp.video-detail']
    item=payload.get("itemInfo",{}).get('itemStruct') or {}
    if str(item.get('id'))!=q.split('/')[-1] or item.get("privateItem"):
        raise ValueError("Нет открытых данных")
    stats=item.get('statsV2') or item.get('stats') or {}
    author=item.get('author') or {}
    url='https://www.tiktok.com/@'+author['uniqueId']+'/video/'+item['id']
    return public([dict(text=item.get('desc','')[:3600],author=author['uniqueId'],date=iso(item.get('createTime')),
                        views=numeric(stats.get('playCount')),likes=numeric(stats.get('diggCount')),
                        comments=numeric(stats.get('commentCount')),reposts=numeric(stats.get('shareCount')),
                        saves=numeric(stats.get('collectCount')),lengthSec=numeric(item.get("video",{}).get("duration")),
                        url=url)],url)


def insta(q):
    url="https://www.instagram.com/p/"+q+"/"
    soup=page(url+"embed/captioned/")
    name=label(soup.select_one('.CaptionUsername')) or label(soup.select_one('.Username'))
    if not name:
        raise ValueError("Нет открытой карточки")
    for item in soup.select('.CaptionUsername,.CaptionComments'):
        item.decompose()
    text=label(soup.select_one('.Caption'))
    tags=list(dict.fromkeys(re.findall(r"(?<!\w)#[\w]+",text)))
    pics=images(*(v.get('src') for v in soup.select('.EmbeddedMediaImage')))
    return public([dict(text=text,author=name,place=label(soup.select_one('.Location')),
                        tags=' '.join(tags),images=pics,url=url)],url)


def fetch(tool,q):
    if tool in {"ytplaylist","ytchanneltop"}:
        return yt_rss(tool,q)
    if tool=="igposts":
        account,rows=instagram_account(q)
        return public(rows,account["url"])
    return {"ytsearch":yt_search,"ytinfo":yt_details,"dmsearch":daily,"ttinfo":tiktok,
            "igpreview":insta,"ytchannels":yt_channels,"peersearch":peer,"xpost":x_post,"igprofiles":ig_profiles}[tool](q)


def yt_channels(q):
    params=dict(search_query=q,hl='en',gl='US',sp="EgIQAg%3D%3D")
    sections,raw=search_sections(params)
    rows=[]
    for part in sections:
        for block in part.get('itemSectionRenderer',{}).get('contents',[]):
            node=block.get('channelRenderer') or {}
            key=node.get('channelId','')
            if not re.fullmatch(r"UC[\w-]{22}",key):
                continue
            # Округление подписчиков и подписи полей зависят от локали страницы.
            values=[title(node.get(field,{})) for field in ('subscriberCountText','videoCountText')]
            handle=next((v for v in values if v.startswith('@')),'')
            followers=next((v for v in values if re.search('subscribers?',v,re.I)),'')
            rows.append(dict(text=title(node["title"]),author=handle,channelId=key,followersLabel=followers,
                             bio=title(node.get("descriptionSnippet",{}))[:450],url=YT+'channel/'+key))
    if not rows and '"channelRenderer"' in raw:
        raise SourceBusy
    return public(rows,YT+'results?'+urlencode(params))


def peer(q):
    result=payload('https://sepiasearch.org/api/v1/search/videos',search=q,count=25,nsfw="false")
    rows=[dict(text=r['name'],author=(r.get("channel") or {}).get('displayName'),
               date=r.get('publishedAt'),views=r.get('views'),lengthSec=r.get('duration'),
               url=link(r.get("url"))) for r in result['data'] if not r.get('nsfw') and link(r.get('url'))]
    return public(rows,'https://sepiasearch.org/search?'+urlencode({'search':q}))


def x_post(q):
    from bs4 import BeautifulSoup
    url="https://x.com/"+q
    obj=json.loads(read("https://publish.x.com/oembed",dict(url=url,omit_script="true",dnt="true")))
    quote_node=BeautifulSoup(obj['html'],"html.parser").select_one('blockquote')
    if not quote_node:
        raise ValueError("Нет открытой публикации")
    p=quote_node.find('p')
    return public([dict(text=label(p),author=obj.get('author_name'),language=p.get('lang') if p else "",
                        posted=label(quote_node.find('a',recursive=False)),url=link(obj.get('url')) or url)],url)


def instagram_account(name):
    """В публичной вставке Instagram есть карточка и выборка закреплённых и свежих записей."""
    url=f"https://www.instagram.com/{name}/"
    raw=read(url+"embed/").decode("utf8","replace")
    encoded=initial(raw,'"contextJSON":')
    if not isinstance(encoded,str):
        raise ValueError("Нет открытой карточки")
    obj=json.loads(encoded)['context']
    if (obj.get('username') or '').lower()!=name.lower() or obj.get("is_private"):
        raise ValueError("Нет открытой карточки")
    followers=numeric(obj.get("followers_count"))
    posts=[]
    for entry in obj.get("graphql_media") or []:
        node=entry.get("shortcode_media") or {}
        owner=node.get("owner") or {}
        code=node.get("shortcode","")
        if owner.get('is_private') or owner.get('is_unpublished') or not re.fullmatch(r"[A-Za-z0-9_-]{5,32}",code):
            continue
        likes=None if node.get("like_and_view_counts_disabled") else numeric((node.get("edge_liked_by") or {}).get("count"))
        comments=numeric((node.get("edge_media_to_comment") or {}).get("count"))
        edges=(node.get("edge_media_to_caption") or {}).get("edges") or []
        text=edges[0].get('node',{}).get('text','') if edges else ""
        media='Карусель' if 'Sidecar' in node.get('__typename','') else ('Видео' if node.get("is_video") else 'Фото')
        rate=round(100*(likes+comments)/followers,3) if followers and likes is not None and comments is not None else None
        posts.append(dict(author=owner.get('username') or name,text=text[:2500],date=iso(node.get("taken_at_timestamp")),
                          category=media,likes=likes,comments=comments,fanRate=rate,
                          images=images(node.get("display_url")),url="https://www.instagram.com/p/"+code+"/"))
    measured=[r for r in posts if r['fanRate'] is not None]
    summary=dict(author=name,text=obj.get('full_name',''),followers=followers,posts=numeric(obj.get('posts_count')),
                 sampleSize=len(measured),fanRate=round(100*sum(r["likes"]+r["comments"] for r in measured)/
                 (followers*len(measured)),3) if measured else None,url=url)
    return summary,posts


def ig_profiles(q):
    from concurrent.futures import ThreadPoolExecutor
    from catalog_http import RemoteLimit
    import requests
    names=list(dict.fromkeys(q.lower().split(',')))
    rows,skipped=[],[]
    with ThreadPoolExecutor(2) as pool:
        tasks={name:pool.submit(instagram_account,name) for name in names}
        for name,f in tasks.items():
            try:
                rows.append(f.result()[0])
            except (ValueError, KeyError, RemoteLimit, requests.RequestException,ConnectionError):
                skipped.append(name)
    if not rows:
        raise ValueError("Нет открытых профилей")
    return dict(items=sorted(rows,key=lambda r:r["followers"] or 0,reverse=True),
                sources={r["author"]:r["url"] for r in rows},unavailable=skipped)
