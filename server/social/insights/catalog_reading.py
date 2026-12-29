"""RSS и поиск. Открываем только известные источники, адреса статей из ответов не запрашиваем."""
from calendar import timegm
from urllib.parse import quote, urlencode
import json
import re
import feedparser

from catalog_http import read, link, iso, plain, public, images, payload, wiki_search

NEWS={"RU": ("ru","RU:ru"), "US": ("en","US:en"), "GB": ("en-GB","GB:en"),
      "DE": ("de","DE:de"), "FR": ("fr","FR:fr"), "KZ": ("ru","KZ:ru")}


def rss(tool,q,country):
    params={}
    if tool=="newssearch":
        lang,region=NEWS[country]
        uri="https://news.google.com/rss/search"
        params=dict(q=q,hl=lang,gl=country,ceid=region)
    elif tool=="substack":
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,48}",q,re.I):
            raise ValueError("Название издания")
        uri="https://"+q.lower()+".substack.com/feed"
    elif tool=="vimeofeed":
        uri="https://vimeo.com/channels/"+q+"/videos/rss"
    elif tool=="dmfeed":
        uri="https://www.dailymotion.com/rss/user/"+q
    else:
        uri="https://medium.com/feed/"+("@" if tool=="mediumauthor" else "tag/")+quote(q.lower(),safe="-._")
    raw=read(uri,params)
    if b'<!DOCTYPE' in raw.upper():
        raise ValueError("Неподдерживаемый тип XML")
    # Передаём байты, не URL, исключая любые автоматические переходы библиотекой.
    feed=feedparser.parse(raw)
    if not feed.version or (feed.bozo and not feed.entries):
        raise ValueError("Ответ не содержит ленту")
    rows=[]
    for entry in feed.entries[:50]:
        href=link(entry.get("link"))
        if not href:
            continue
        stamp=entry.get('published_parsed') or entry.get('updated_parsed')
        author=entry.get('author') or entry.get('credit') or feed.feed.get('title','')
        name=plain(entry.get("title",""),340)
        if tool=="newssearch":
            author=(entry.get('source') or {}).get('title') or ""
            if author:
                name=name.removesuffix(' - '+author)
        row=dict(text=name,author=plain(author,130),date=iso(timegm(stamp)) if stamp else None,url=href)
        if tool not in {'vimeofeed','dmfeed','newssearch'}:
            row["tags"]=", ".join(str(item.get("term","")) for item in entry.get('tags',[])[:12])[:360]
        rows.append(row)
    return public(rows,uri+("?"+urlencode(params) if params else ""))


def wiki(q,lang):
    base=f"https://{lang}.wikipedia.org/"
    data=wiki_search(base+"w/api.php",action='query',format="json",list="search",srsearch=q,srlimit=25)
    rows=[dict(text=r['title'],bio=plain(r.get('snippet','')),words=r.get('wordcount'),date=r.get("timestamp"),
               url=base+"?curid="+str(r["pageid"])) for r in data["query"]["search"]]
    return public(rows,base+"w/index.php?"+urlencode(dict(search=q)))


def suggestions(q,lang):
    # Возвращаем подсказки, не выдаём их за оценку частоты запросов.
    params={"client":"firefox","hl":lang,"q":q}
    data=read("https://suggestqueries.google.com/complete/search",params)
    try:
        result=json.loads(data)
    except UnicodeDecodeError:
        result=json.loads(data.decode('latin1'))
    rows=[dict(rank=i,text=value,url="https://www.google.com/search?"+urlencode({"q":value}))
          for i,value in enumerate(result[1][:20],1) if isinstance(value,str)]
    return public(rows,"https://www.google.com/")


def flickr(q):
    uri="https://www.flickr.com/services/feeds/photos_public.gne"
    feed=payload(uri,tags=q,format="json",nojsoncallback=1)
    rows=[]
    for p in feed["items"]:
        url=link(p.get("link"))
        if url:
            rows.append(dict(text=plain(p.get("title",""),250),date=p.get("published"),
                             tags=p.get("tags","")[:350],images=images(p.get("media",{}).get("m")),url=url))
    return public(rows,"https://www.flickr.com/photos/tags/"+quote(q,safe='')+"/")
