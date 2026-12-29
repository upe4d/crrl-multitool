"""Публичные профили организаций из Wikidata. Проверяем свойства, не склеиваем совпадения по названию."""
from urllib.parse import quote, urlencode
from datetime import date
import re

from catalog_http import NoPublicData, link, numeric, payload, plain, public

WIKI="https://www.wikidata.org/"
SITES={
    "P2013":("Facebook","https://www.facebook.com/"),
    "P2002":("X / Twitter","https://x.com/"),
    "P2003":("Instagram","https://www.instagram.com/"),
    "P2397":("YouTube","https://www.youtube.com/channel/"),
    "P3789":("Telegram","https://t.me/"),
    "P4264":("LinkedIn","https://www.linkedin.com/company/"),
    "P7085":("TikTok","https://www.tiktok.com/@"),
    "P3836":("Pinterest","https://www.pinterest.com/"),
    "P2984":("Snapchat","https://www.snapchat.com/@"),
    "P2037":("GitHub","https://github.com/"),
    "P3943":("Tumblr","https://www.tumblr.com/"),
    "P4015":("Vimeo","https://vimeo.com/"),
    "P4175":("Patreon","https://www.patreon.com/"),
    "P3984":("Reddit","https://www.reddit.com/r/"),
}
WIKI_ID=re.compile(r"Q[1-9][0-9]{0,9}")


def query(**params):
    result=payload(WIKI+"w/api.php",format="json",**params)
    if result.get("error"):
        raise ValueError("Ошибка запроса к Wikidata")
    return result


def entries(ids):
    if not ids or len(ids)>3 or any(not WIKI_ID.fullmatch(key) for key in ids):
        raise ValueError("Идентификатор записи")
    data=query(action="wbgetentities",ids="|".join(ids),props="labels|descriptions|claims",languages="ru|en")
    for key in ids:
        item=data["entities"].get(key,{})
        if "missing" in item or not item.get("claims"):
            continue
        if any(isinstance(v,dict) and v.get("id")=="Q5" for v in values(item,"P31")):
            continue
        yield key,item


def values(item,prop):
    for stmt in item.get('claims',{}).get(prop,[]):
        if stmt.get("rank")=="deprecated" or "P582" in stmt.get("qualifiers",{}):
            continue
        data=stmt.get("mainsnak",{}).get("datavalue",{})
        if "value" in data:
            yield data["value"]


def localized(item,prop):
    d=item.get(prop,{})
    return plain((d.get("ru") or d.get("en") or {}).get("value",""),400)


def facebook_records(names):
    # Один запрос на всю группу. Поиск только точного свойства P2013, без подстановок по похожему имени.
    s="haswbstatement:"+"|".join("P2013="+n for n in names)
    data=query(action="query",list="search",srsearch=s,srprop="",srlimit=3)
    ids=[it["title"] for it in data["query"]["search"]]
    result={}
    if not ids:
        return result
    for key,item in entries(ids):
        for handle in values(item,"P2013"):
            name=next((n for n in names if n.casefold()==str(handle).casefold()),None)
            if name is None or name in result:
                continue
            url=SITES["P2013"][1]+handle
            result[name]=dict(text=localized(item,"labels") or handle,author=handle,followers=None,talking=None,
                              bio=localized(item,"descriptions"),images=[],url=url,provider="Wikidata",
                              website=next((link(v) for v in values(item,"P856") if link(v)),""),recordUrl=WIKI+"wiki/"+key)
    return result


def find(q):
    language="ru" if re.search("[А-Яа-яЁё]",q) else "en"
    data=query(action="wbsearchentities",language=language,uselang=language,search=q,limit=15,type="item")
    rows=[dict(text=plain(entity.get("label")),entityId=entity["id"],bio=plain(entity.get("description")),
               url=WIKI+"wiki/"+entity["id"]) for entity in data["search"] if WIKI_ID.fullmatch(entity['id'])]
    return public(rows,WIKI+"w/index.php?"+urlencode({"search":q}))


def profiles(item):
    seen=set()
    accounts=[]
    for prop,(name,base) in SITES.items():
        for code in values(item,prop):
            if not isinstance(code,str) or not re.fullmatch(r"[\w.-]{1,120}",code) or code in {".",".."}:
                continue
            key=(prop,code.casefold())
            if key not in seen:
                accounts.append(dict(text=name,author=code,url=base+quote(code,safe="")))
                seen.add(key)
    return accounts[:100]


def history(item):
    rows=[]
    # Показатели исторические. Не дополняем отсутствующие даты и не переносим данные между аккаунтами.
    for stmt in item.get("claims",{}).get("P8687",[]):
        if stmt.get("rank")=="deprecated":
            continue
        count=stmt.get("mainsnak",{}).get("datavalue",{}).get("value",{})
        amount=numeric(str(count.get("amount","")).removeprefix("+"))
        quals=stmt.get("qualifiers",{})
        dates=quals.get("P585") or []
        if amount is None or len(dates)!=1:
            continue
        value=dates[0].get("datavalue",{}).get("value",{})
        if value.get("precision")!=11:
            continue
        try:
            when=date.fromisoformat(value["time"].lstrip("+").split("T")[0]).isoformat()
        except (ValueError,KeyError):
            continue
        ids=[p for p in [*SITES,"P6552"] if p in quals and len(quals[p])==1]
        if len(ids)!=1:
            continue
        prop=ids[0]
        handle=quals[prop][0].get("datavalue",{}).get("value","")
        if not isinstance(handle,str) or not re.fullmatch(r"[\w.-]{1,120}",handle):
            continue
        site,base=SITES.get(prop,("X / Twitter","https://x.com/i/user/"))
        rows.append(dict(text=site,author=handle,observedOn=when,followers=amount,url=base+quote(handle)))
    rows.sort(key=lambda i:i["observedOn"],reverse=True)
    return rows[:300]


def fetch(tool,q):
    if tool=="brandfind":
        return find(q)
    key=q.upper()
    record=next(entries([key]),None)
    if not record:
        raise NoPublicData
    item=record[1]
    result=profiles(item) if tool=="brandlinks" else history(item)
    return public(result,WIKI+"wiki/"+key)
