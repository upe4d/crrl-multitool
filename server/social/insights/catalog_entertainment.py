"""Каталоги Steam, подкастов и кино. Передаём метаданные и ссылки на первоисточник."""
import re
from urllib.parse import quote, urlencode

from catalog_http import payload, page, public, plain, label, numeric, link

STEAM="https://store.steampowered.com/"
TV="https://www.tvmaze.com/"


def steam(tool,q,lang):
    src=STEAM+"app/"
    if tool=="steamsearch":
        result=payload(STEAM+"api/storesearch/",term=q,l="russian",cc="us")
        rows=[dict(text=r["name"],appId=str(r["id"]),metascore=numeric(r.get("metascore")),
                   systems=", ".join(k for k,v in (r.get("platforms") or {}).items() if v),
                   url=src+str(r["id"])+"/") for r in result["items"] if r.get("type")=="app"]
        return public(rows,STEAM+"search/?"+urlencode({"term":q}))
    if tool=="steamgame":
        game=payload(STEAM+"api/appdetails/",appids=q,l="russian",cc="us")[q]
        if not game.get("success"):
            return public([],src+q+"/")
        d=game["data"]
        row=dict(text=d["name"],appId=q,studio=", ".join(d.get("developers") or []),
                 genre=", ".join(t["description"] for t in d.get("genres") or []),
                 released=d.get("release_date",{}).get("date"),
                 recommendations=d.get("recommendations",{}).get("total"),
                 metascore=d.get("metacritic",{}).get('score'),bio=plain(d.get("short_description")),
                 url=src+q+"/")
        return public([row],src+q+"/")
    base="https://steamcommunity.com/app/"+q+"/reviews/"
    args=dict(browsefilter="mostrecent",filterLanguage=lang)
    html=page(base,**args)
    if not html.select_one("#AppHubCards") and not html.select_one(".apphub_Card") and not html.select_one(".apphub_NoMoreContent"):
        raise ValueError("Нет страницы отзывов")
    rows=[]
    for node in html.select(".apphub_Card")[:25]:
        content=node.select_one(".apphub_CardTextContent")
        if not content:
            continue
        posted=content.select_one(".date_posted")
        day=label(posted).removeprefix('Posted: ')
        if posted:
            posted.decompose()
        status=label(node.select_one('.reviewInfo .title')).lower()
        hours=re.search(r"([\d.,]+) hrs? on record",label(node.select_one(".hours")))
        # Steam показывает рекомендацию, не приравниваем её к оценке в звёздах.
        vote={"recommended":"Рекомендует","not recommended":"Не рекомендует"}.get(status,"")
        rows.append(dict(text=label(content),verdict=vote,posted=day,
                         playHours=float(hours[1].replace(",","")) if hours else None,
                         url=link(node.get("data-modal-content-url")) or base))
    return public(rows,base+"?"+urlencode(args))


def apple(tool,q,country):
    if tool=="episodes":
        data=payload("https://itunes.apple.com/lookup",id=q,entity="podcastEpisode",limit=35,country=country)
        rows=[dict(text=r["trackName"],show=r.get("collectionName"),date=r.get("releaseDate"),
                   lengthSec=round(r["trackTimeMillis"]/1000) if r.get("trackTimeMillis") else None,
                   bio=plain(r.get('shortDescription') or r.get('description'),420),
                   url=link(r.get("trackViewUrl"))) for r in data["results"] if r.get('kind')=="podcast-episode"]
        return public(rows,f"https://podcasts.apple.com/{country.lower()}/podcast/id{q}")
    podcast=tool=="podsearch"
    domain="podcasts" if podcast else "music"
    media,entity=("podcast","podcast") if podcast else ("music","album")
    data=payload("https://itunes.apple.com/search",term=q,media=media,entity=entity,country=country,limit=25)
    rows=[]
    for r in data["results"]:
        url=link(r.get('collectionViewUrl') or r.get('trackViewUrl'))
        if not url:
            continue
        rows.append(dict(text=r["collectionName"],author=r.get("artistName"),genre=r.get("primaryGenreName"),
                         collectionId=str(r["collectionId"]),tracks=r.get("trackCount"),
                         date=r.get("releaseDate"),url=url))
    src=f"https://{domain}.apple.com/{country.lower()}/search?"+urlencode({"term":q})
    return public(rows,src)


def imdb(tool,q):
    base="https://www.imdb.com/"
    if tool=="imdbsearch":
        result=payload("https://v3.sg.media-imdb.com/suggestion/x/"+quote(q,safe='')+".json")
        rows=[dict(text=r["l"],imdbId=r["id"],year=numeric(r.get("y")),cast=r.get('s'),category=r.get('q'),
                   url=base+"title/"+r['id']+"/") for r in result["d"] if re.fullmatch("tt[0-9]+",r["id"])]
        return public(rows,base+"find/?"+urlencode({"q":q}))
    # Первым пробуем фильм, тип «сериал» проверяем только при отсутствии карточки.
    for kind in ("movie","series"):
        try:
            data=payload(f"https://v3-cinemeta.strem.io/meta/{kind}/{q}.json")
        except ConnectionError as error:
            if error.args[0] in (404, 301, 302, 307, 308):
                continue
            raise
        d=data.get('meta') or {}
        if d.get("imdb_id")!=q:
            continue
        def combine(name):
            value=d.get(name)
            return ", ".join(value[:12]) if isinstance(value,list) else str(value or "")[:380]
        rating=d.get("imdbRating")
        rows=[dict(text=d["name"],imdbId=q,year=numeric(d.get("year")),cast=combine("cast"),
                   director=combine("director"),countryName=combine("country"),genre=combine("genres"),
                   score=float(rating) if re.fullmatch(r"\d+(?:\.\d+)?",str(rating)) else None,
                   url=base+"title/"+q+"/")]
        return public(rows,"https://www.stremio.com/")
    return public([],"https://www.stremio.com/")


def shows(tool,q):
    if tool=="showsearch":
        result=payload("https://api.tvmaze.com/search/shows",q=q)
        rows=[]
        for entry in result:
            d=entry["show"]
            rows.append(dict(text=d["name"],showId=d["id"],genre=", ".join(d["genres"]),
                             language=d.get("language"),date=d.get("premiered"),score=d.get("rating",{}).get("average"),
                             url=link(d.get("url"))))
        return public(rows,TV+"search?"+urlencode({"q":q}))
    data=payload("https://api.tvmaze.com/shows/"+q+"/episodes")
    rows=[dict(season=r.get('season'),episode=r.get('number'),text=r["name"],date=r.get("airdate"),
               minutes=r.get("runtime"),score=r.get('rating',{}).get('average'),url=link(r.get('url'))) for r in data[:500]]
    return public(rows,TV+"shows/"+q)
