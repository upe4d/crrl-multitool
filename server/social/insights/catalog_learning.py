"""Открытые каталоги курсов и рецептов, без входа и копирования материалов уроков."""
import json
import re
from urllib.parse import quote, urljoin, urlsplit

from catalog_http import NoPublicData, SourceBusy, images, label, link, numeric, page, payload, plain, public

COURSERA="https://www.coursera.org"
MIT="https://api.learn.mit.edu/api/v1/learning_resources_search/"
TASTY="https://tasty.co"


def coursera(q):
    doc=page(COURSERA+"/courses",query=q)
    rows={}
    for card in doc.select(".cds-ProductCard-base")[:36]:
        anchor=card.select_one('a[href]')
        if not anchor:
            continue
        parsed=urlsplit(urljoin(COURSERA,anchor.get("href","")))
        if parsed.hostname!="www.coursera.org" or not re.fullmatch(r"/[a-z-]+/[\w./%-]+",parsed.path):
            continue
        title=label(card.select_one('h3')) or label(anchor,200)
        if not title:
            continue
        details=card.select_one('p:not(.cds-ProductCard-partnerNames)')
        url=COURSERA+parsed.path
        rows[url]=dict(text=title,provider=label(card.select_one(".cds-ProductCard-partnerNames"),170),
                       courseType=label(details,170),url=url)
    if not rows and not doc.select_one('main'):
        raise SourceBusy
    return public(list(rows.values()),COURSERA+"/courses?query="+quote(q,safe=""))


def mit(q,kind):
    params=dict(q=q,free="true",limit=30)
    if kind!="all":
        params["resource_type"]=kind
    result=payload(MIT,**params)
    rows=[]
    for item in result["results"][:30]:
        uri=link(item.get("learn_url")) or link(item.get("url"))
        if not uri or item.get("free") is not True:
            continue
        if kind!="all" and item.get("resource_type")!=kind:
            continue
        subjects=[plain(v.get("name"),90) for v in (item.get("topics") or [])[:6] if isinstance(v,dict)]
        rows.append(dict(text=plain(item.get("title"),260),courseType=plain(item.get("resource_type"),40),
                         provider=plain((item.get("offered_by") or {}).get("name"),160),
                         subjects=", ".join(subjects),url=uri))
    return public(rows,"https://learn.mit.edu/search?q="+quote(q,safe=""))


def recipes(q):
    doc=page(TASTY+"/search",q=q)
    script=doc.select_one("script#__NEXT_DATA__")
    if not script or not script.string:
        raise SourceBusy
    feed=json.loads(script.string)["props"]["pageProps"]["initialFeed"]
    rows=[]
    for item in feed["items"][:30]:
        slug=item.get("slug") or ""
        if item.get("type")!="recipe" or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,179}",slug):
            continue
        times=item.get('times') or {}
        def mins(name):
            return numeric((times.get(name) or {}).get('minutes'))
        rows.append(dict(text=plain(item.get("name"),210),recipeKey=slug,prepMin=mins('prep_time'),
                         cookMin=mins('cook_time'),totalMin=mins('total_time'),images=images(item.get("thumbnail_url")),
                         url=TASTY+"/recipe/"+slug))
    return public(rows,TASTY+"/search?q="+quote(q,safe=""))


def ingredients(q):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,179}",q):
        raise ValueError("Код рецепта")
    url=TASTY+"/recipe/"+q
    try:
        doc=page(url)
    except ConnectionError as error:
        if error.args in {(404,),(410,)}:
            raise NoPublicData from error
        raise
    for script in doc.select('script[type="application/ld+json"]'):
        if not script.string:
            continue
        try:
            item=json.loads(script.string)
        except ValueError:
            continue
        if not isinstance(item,dict) or item.get("@type")!="Recipe":
            continue
        # Единицы и десятичные дроби сохраняются, автоматического пересчёта порций нет.
        title=plain(item.get("name"),240).removesuffix(" Recipe by Tasty")
        rows=[dict(text=plain(line,350),recipe=title,portions=plain(item.get("recipeYield"),85),url=url)
              for line in (item.get("recipeIngredient") or [])[:150] if isinstance(line,str) and plain(line)]
        return public(rows,url)
    raise NoPublicData


def fetch(tool,q,kind):
    if tool=="coursera":
        return coursera(q)
    if tool=="mitcourses":
        return mit(q,kind)
    if tool=="tasty":
        return recipes(q)
    return ingredients(q)
