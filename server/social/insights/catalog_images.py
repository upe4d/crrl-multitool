"""Открытый поиск фотографий Flickr и растровые иллюстрации статьи Википедии."""
from html import unescape
import json
import re
from urllib.parse import quote, urlencode, urlsplit

from catalog_http import NoPublicData, SourceBusy, images, link, numeric, payload, plain, public, read


FLICKR="https://www.flickr.com/"
LANGUAGES={"ru","en","de","fr","es"}


def hosted(value, hosts):
    if not isinstance(value,str):
        return ""
    address=link("https:"+value if value.startswith("//") else value)
    return address if address and urlsplit(address).hostname in hosts else ""


def photo_rows(source):
    # Берём только данные, которые нужны самой странице для первой выдачи. Скрипты не исполняются.
    decoder=json.JSONDecoder()
    for match in re.finditer(r'\bmodelExport:\s*(?=\{)',source):
        try:
            model,_=decoder.raw_decode(source,match.end())
            listing=model["main"]["search-photos-lite-models"]
            entries=listing[0]["data"]["photos"]["data"]["_data"]
        except (ValueError,TypeError,KeyError,IndexError):
            continue
        if not isinstance(entries,list):
            raise SourceBusy
        results={}
        for entry in entries[:50]:
            row=entry.get("data") or {}
            key=str(row.get("id",""))
            account=row.get("ownerNsid") or row.get("pathAlias")
            if not row.get("isPublic") or not account or not re.fullmatch(r"[0-9]{1,20}",key):
                continue
            sizes=(row.get("sizes") or {}).get("data") or {}
            for size in ("n","m","w","q"):
                image=(sizes.get(size) or {}).get("data") or {}
                thumb=hosted(image.get("displayUrl") or image.get("url"),{"live.staticflickr.com"})
                if thumb:
                    break
            else:
                continue
            results[key]=dict(text=plain(unescape(row.get("title") or ""),300) or "Фото "+key,
                              author=plain(row.get("username"),100),images=images(thumb),
                              url=FLICKR+"photos/"+quote(str(account),safe="@")+"/"+key+"/")
        return list(results.values())
    raise SourceBusy


def photos(q):
    params=dict(text=q,safe_search=1)
    raw=read(FLICKR+"search/",params,limit=3_000_000)
    return public(photo_rows(raw.decode("utf8")),FLICKR+"search/?"+urlencode(params))


def article(q,lang):
    if lang not in LANGUAGES:
        raise ValueError("Язык статьи")
    # Адрес строим сами, даже если на входе была ссылка. Ссылки на файлы приходят из MediaWiki.
    title=quote((q[:1].upper()+q[1:]).replace(" ","_"),safe="")
    base="https://"+lang+".wikipedia.org/"
    try:
        page=payload(base+"w/rest.php/v1/page/"+title+"/links/media")
    except ConnectionError as error:
        if error.args in {(404,),(410,)}:
            raise NoPublicData from error
        raise
    results={}
    for file in page["files"]:
        image=file.get("preferred") or {}
        if image.get("mediatype")!="BITMAP":
            continue
        preview=hosted(image.get("url"),{"upload.wikimedia.org","thumb.wikimedia.org"})
        address=hosted(file.get("file_description_url"),{"commons.wikimedia.org",lang+".wikipedia.org"})
        width,height=numeric(image.get("width")),numeric(image.get("height"))
        if preview and address and min(width or 0,height or 0)>=96:
            results[address]=dict(text=plain(file["title"].replace("_"," "),300),
                                  widthPx=width,heightPx=height,images=images(preview),url=address)
        if len(results)>=40:
            break
    return public(list(results.values()),base+"wiki/"+title)
