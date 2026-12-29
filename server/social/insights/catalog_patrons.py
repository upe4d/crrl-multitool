"""Открытые сведения Graphtreon. Скрытые и старые счётчики не подменяют текущие."""
import re
from catalog_http import label, numeric, page, public, NoPublicData, SourceBusy


ROOT="https://graphtreon.com"
SECTIONS={"all","podcasts","games","video","3d-printing","comics","music"}
HANDLE=r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,80}"


def integer(text):
    return numeric(re.sub(r"(st|nd|rd|th)$","",text.replace(",","")))


def ranking(doc):
    rows=[]
    for node in doc.select(".creator-card")[:50]:
        name=node.select_one('.creator-name')
        a=node.select_one('a[href^="/creator/"]')
        if not name or not a:
            continue
        handle=a["href"].removeprefix("/creator/").strip("/")
        if not re.fullmatch(HANDLE,handle):
            continue
        paid=integer(label(node.select_one(".paid-members-value")))
        if paid is not None:
            rows.append(dict(text=label(name,180),author=handle,paidMembers=paid,
                             rank=integer(label(node.select_one(".category-rank-value, .patron-rank-value"))),
                             bio=label(node.select_one(".creator-text-container p"),220),url=ROOT+"/creator/"+handle))
    if not rows:
        raise SourceBusy
    return rows


def creator(doc,q):
    name=label(doc.select_one("h1"),180)
    stats=doc.select(".creator-header-stats .stat-card-body")
    if not stats or not name or re.search(r"stats set to private|stats are private",doc.get_text(" ",strip=True),re.I):
        raise NoPublicData
    row=dict(text=name,author=q,rank=None,paidMembers=None,totalMembers=None,url=ROOT+"/creator/"+q)
    for node in stats:
        key=label(node,160)
        if re.search(r"\bwas\b",key):
            raise NoPublicData
        metric=integer(label(node.select_one(".stat")))
        if key.startswith("Patreon Rank"):
            row["rank"]=metric
        elif key.startswith("Paid Members"):
            row["paidMembers"]=metric
        elif key.startswith("All Members"):
            row["totalMembers"]=metric
    for field in doc.select("h4"):
        match=re.search(r"has ([\d,]+) free and paid members on Patreon"," ".join(field.get_text(" ",strip=True).split()))
        if match:
            row["totalMembers"]=integer(match[1])
            break
    if row["paidMembers"] is None:
        raise NoPublicData
    return row


def fetch(tool,q):
    if tool=="patreontop":
        if q not in SECTIONS:
            raise ValueError("Категория")
        url=ROOT+"/top-patreon-creators"+("/"+q if q!="all" else "")
        return public(ranking(page(url)),url)
    if not re.fullmatch(HANDLE,q):
        raise ValueError("Имя страницы")
    source=ROOT+"/creator/"+q
    return public([creator(page(source),q)],source)
