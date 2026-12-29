"""Дополнительные источники трендов и обсуждений без ключей."""
import json
import re
from email.utils import parsedate_to_datetime
from xml.etree import ElementTree

from bs4 import BeautifulSoup
from sources import document, get, label, num


def plain(html):
    return label(BeautifulSoup(html or "", "html.parser"))[:3000]


def youtube(region):
    key = "uk" if region=="GB" else region.lower()
    url = f"https://kworb.net/youtube/trending/{key}.html"
    doc = document(url)
    stamp = re.search(r"20\d\d-\d{2}-\d{2}", label(doc)[:460])
    rows = []
    for tr in doc.select("tbody tr")[:50]:
        cells = tr.select("td")
        a = tr.find("a", href=re.compile(r"^https://youtu\.be/[\w-]{11}$"))
        if a and len(cells)>=3:
            rows.append(dict(rank=num(label(cells[0])), text=label(a), move=label(cells[1]),
                             date=stamp[0] if stamp else None, url=a["href"]))
    return rows,url


def apple(tool, region):
    path = "apps/top-free/50/apps" if tool=="apprank" else "podcasts/top/50/podcasts"
    url = f"https://rss.marketingtools.apple.com/api/v2/{region.lower()}/{path}.json"
    feed = json.loads(get(url))["feed"]
    return [dict(rank=i,text=r["name"],author=r.get("artistName"),appId=r["id"],
                 date=parsedate_to_datetime(feed["updated"]).isoformat() if feed.get("updated") else None,url=r["url"]) for i,r in enumerate(feed["results"],1)
            if r.get("url","").startswith(("https://apps.apple.com/","https://podcasts.apple.com/"))], url


def products():
    url = "https://www.producthunt.com/feed"
    feed = ElementTree.fromstring(get(url))
    rows = []
    for node in feed.findall("{*}entry")[:40]:
        link = node.find("{*}link").get("href","")
        if not link.startswith("https://www.producthunt.com/"):
            continue
        description = BeautifulSoup(node.findtext("{*}content",""),"html.parser").find("p")
        rows.append(dict(project=node.findtext("{*}title"),text=label(description),
                         date=node.findtext("{*}published"),url=link))
    return rows,url


def news(region):
    lang = {"RU":"ru","US":"en-US","GB":"en-GB","DE":"de","FR":"fr"}[region]
    url = "https://news.google.com/rss?hl="+lang+"&gl="+region+"&ceid="+region+":"+lang.split("-")[0]
    feed = ElementTree.fromstring(get(url))
    rows = []
    for i, node in enumerate(feed.findall("./channel/item")[:40],1):
        link = node.findtext("link","")
        if not link.startswith("https://news.google.com/"):
            continue
        source = node.findtext("source","")
        rows.append(dict(rank=i, text=node.findtext("title","").removesuffix(" - "+source),
                         publisher=source,date=parsedate_to_datetime(node.findtext("pubDate")).isoformat(),
                         url=link))
    return rows,url


def hacker(tool, q):
    home = "https://news.ycombinator.com/item?id="
    url = "https://hn.algolia.com/api/v1/"
    if tool=="hnsearch":
        hits = json.loads(get(url+"search_by_date",query=q,tags="comment",hitsPerPage=50))["hits"]
        return [dict(text=plain(h["comment_text"]),story=h.get("story_title"),author=h.get("author"),
                     date=h["created_at"],url=home+str(h["objectID"])) for h in hits
                if h.get("comment_text")], "https://hn.algolia.com/"
    tree = json.loads(get(url+"items/"+q))
    rows = []
    # Очередь вместо рекурсии. Сначала комментарии первого уровня, затем ответы.
    from collections import deque
    queue = deque((child,1) for child in tree.get("children",[]))
    while queue and len(rows)<100:
        child,depth = queue.popleft()
        if child.get("text") and child.get("author"):
            rows.append(dict(text=plain(child["text"]),author=child["author"],date=child["created_at"],
                             depth=depth,replies=len(child.get("children",[])),url=home+str(child["id"])))
        queue.extend((n,depth+1) for n in child.get("children",[]))
    return rows,home+q


def bsky(q):
    handle,key = q.split("/")
    api = "https://public.api.bsky.app/xrpc/"
    did = json.loads(get(api+"com.atproto.identity.resolveHandle",handle=handle))["did"]
    uri = f"at://{did}/app.bsky.feed.post/{key}"
    thread = json.loads(get(api+"app.bsky.feed.getPostThread",uri=uri,depth=1,parentHeight=0))["thread"]
    rows = []
    for item in thread.get("replies",[]):
        post = item.get("post")
        if not post or not post["record"].get("text"):
            continue
        author = post["author"]["handle"]
        rows.append(dict(text=post["record"]["text"][:3000], author=author,likes=post.get("likeCount"),
                         replies=post.get("replyCount"),date=post["record"]["createdAt"],
                         url="https://bsky.app/profile/"+author+"/post/"+post["uri"].split("/")[-1]))
    return rows[:50],"https://bsky.app/profile/"+handle+"/post/"+key


def mastodon(tool):
    links = tool=="mastolinks"
    url = "https://mastodon.social/api/v1/trends/"+("links" if links else "statuses")
    data = json.loads(get(url,limit=20))
    if links:
        return [dict(text=r["title"],publisher=r.get("provider_name"),
                     posts=sum(int(x["uses"]) for x in r["history"][:7]),
                     date=r.get("published_at"),url=r["url"])
                for r in data if r.get("title") and r["url"].startswith("https://")],url
    return [dict(text=plain(r["content"]),likes=r["favourites_count"],replies=r["replies_count"],
                 reposts=r["reblogs_count"],date=r["created_at"],url=r.get("url")) for r in data
            if r.get("visibility")=="public" and not r.get("sensitive")],url


def collect(tool, q, region):
    if tool in ("applesearch","playsearch"): return app_search(tool,q,region)
    if tool=="ytregional": return youtube(q)
    if tool in ("apprank","podcasts"): return apple(tool,q)
    if tool=="producthunt": return products()
    if tool=="googlenews": return news(q)
    if tool in ("hnsearch","hncomments"): return hacker(tool,q)
    if tool=="bskyreplies": return bsky(q)
    if tool in ("mastolinks","mastoposts"): return mastodon(tool)
    raise ValueError("Метод не поддерживается")


def app_search(tool, q, region):
    from urllib.parse import parse_qs, urlsplit, urlencode
    if tool == "applesearch":
        url = "https://itunes.apple.com/search"
        params = dict(term=q,country=region.lower(),entity="software",limit=15)
        result = json.loads(get(url,**params))["results"]
        return [dict(text=r["trackName"],appId=str(r["trackId"]),author=r.get("sellerName"),
                     url=r["trackViewUrl"]) for r in result
                if r.get("trackViewUrl","").startswith("https://apps.apple.com/")],url+"?"+urlencode(params)
    url = "https://play.google.com/store/search"
    params = dict(q=q,c="apps",hl={"RU":"ru","DE":"de","KZ":"ru"}.get(region,"en"),gl=region)
    page = BeautifulSoup(get(url,**params).decode("utf-8","replace"),"html.parser")
    result,seen = [],set()
    for a in page.select('a[href^="/store/apps/details?id="]'):
        key = parse_qs(urlsplit(a["href"]).query).get("id",[""])[0]
        if key in seen or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]*(\.[a-zA-Z0-9_]+)+",key):
            continue
        seen.add(key)
        # У первой крупной карточки название хранится прямо в aria-label ссылки.
        fields = [label(s) for s in a.select("span") if label(s)]
        name = a.get("aria-label") or (fields[0] if fields else label(a))
        if not name:
            continue
        result.append(dict(text=name,appId=key,author=fields[1] if len(fields)>1 else None,
                           url="https://play.google.com/store/apps/details?id="+key+"&gl="+region))
    return result[:15],url+"?"+urlencode(params)
