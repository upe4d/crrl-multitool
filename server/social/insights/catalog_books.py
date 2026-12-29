"""Книжные каталоги. Различаем произведение, его конкретные издания и карточку магазина."""
import re
from urllib.parse import quote

from catalog_http import payload, numeric, plain, public, link
from catalog_shared import number, pace_books


OL="https://openlibrary.org"
CODE=r"OL[1-9][0-9]{0,11}W"


def joined(values,limit=6):
    return ", ".join(plain(x,100) for x in (values or [])[:limit] if isinstance(x,str))


def works(q):
    fields="key,title,author_name,first_publish_year,edition_count"
    data=payload(OL+"/search.json",q=q,fields=fields,limit=30)
    rows=[]
    for work in data["docs"][:30]:
        key=work.get("key","").removeprefix("/works/")
        if re.fullmatch(CODE,key):
            rows.append(dict(text=plain(work.get("title"),260),workId=key,author=joined(work.get("author_name")),
                             year=numeric(work.get("first_publish_year")),editions=numeric(work.get("edition_count")),
                             url=OL+"/works/"+key))
    return public(rows,OL+"/search?q="+quote(q,safe=""))


def editions(q):
    if not re.fullmatch(CODE,q):
        raise ValueError("ID произведения")
    url=OL+"/works/"+q
    data=payload(url+"/editions.json",limit=40)
    rows=[]
    for book in data["entries"][:40]:
        key=book.get("key","")
        if not re.fullmatch(r"/books/OL[1-9][0-9]{0,11}M",key):
            continue
        languages=[e.get("key","").removeprefix("/languages/") for e in book.get("languages") or [] if isinstance(e,dict)]
        rows.append(dict(text=plain(book.get("title"),240),releaseLabel=plain(book.get("publish_date"),80),
                         publisher=joined(book.get("publishers")),languages=joined(languages),
                         isbn=joined(book.get("isbn_13") or book.get("isbn_10"),3),
                         pages=numeric(book.get("number_of_pages")),url=OL+key))
    return public(rows,url)


def apple_books(q,country):
    data=payload("https://itunes.apple.com/search",term=q,country=country,entity="ebook",media="ebook",limit=30)
    rows=[]
    for item in data["results"]:
        url=link(item.get("trackViewUrl"))
        if item.get("kind")!="ebook" or not url:
            continue
        rows.append(dict(text=plain(item.get("trackName"),220),author=plain(item.get("artistName"),180),
                         amount=number(item.get("price")),currency=plain(item.get("currency"),5),
                         score=number(item.get("averageUserRating")),voteCount=numeric(item.get("userRatingCount")),
                         date=plain(item.get("releaseDate"),32),url=url))
    return public(rows[:30],"https://books.apple.com/"+country.lower()+"/search?term="+quote(q,safe=""))


def fetch(tool,q,country):
    if tool=="applebooks":
        return apple_books(q,country)
    pace_books()
    return (works if tool=="books" else editions)(q)
