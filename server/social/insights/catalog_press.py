"""Ленты изданий и расписание NHL. У записей сохраняем исходный адрес и время."""
from calendar import timegm
from datetime import date, datetime
from zoneinfo import ZoneInfo
import feedparser

from catalog_http import iso, link, numeric, payload, plain, public, read, SourceBusy
from catalog_shared import shared


FEEDS={
    "wired":("WIRED","https://www.wired.com/feed/rss"),
    "newyorker":("The New Yorker","https://www.newyorker.com/feed/everything"),
    "aljazeera":("Al Jazeera","https://www.aljazeera.com/xml/rss/all.xml"),
    "vogue":("Vogue","https://www.vogue.com/feed/rss"),
    "dining":("The New York Times · Food","https://rss.nytimes.com/services/xml/rss/nyt/DiningandWine.xml"),
}
NHL="https://api-web.nhle.com/v1/"


def press(q,term):
    publisher,source=FEEDS[q]
    def obtain():
        data=read(source,limit=1_000_000)
        if b'<!DOCTYPE' in data.upper() or b'<rss' not in data[:2000]:
            raise SourceBusy
        return data
    feed=feedparser.parse(shared("journal-"+q,600,obtain))
    rows={}
    for entry in feed.entries[:80]:
        url=link(entry.get("link"))
        title=plain(entry.get("title"),330)
        if not url or not title or term.casefold() not in title.casefold():
            continue
        stamp=entry.get("published_parsed") or entry.get("updated_parsed")
        rows.setdefault(url,dict(text=title,date=iso(timegm(stamp)) if stamp else "",
                                publisher=publisher,url=url))
    return public(list(rows.values()),source)


def team(value):
    return plain((value or {}).get("default"),100)


def games(data):
    rows=[]
    for day in data.get("gameWeek",[])[:7]:
        for game in day.get("games",[])[:32]:
            gid=numeric(game.get("id"))
            if not gid:
                continue
            home,away=game["homeTeam"],game["awayTeam"]
            name=lambda item:(team(item.get("placeName"))+" "+team(item.get("commonName"))).strip()
            rows.append(dict(text=name(away)+" — "+name(home),awayCode=plain(away.get("abbrev"),5),
                             homeCode=plain(home.get("abbrev"),5),awayScore=numeric(away.get("score")),
                             homeScore=numeric(home.get("score")),date=plain(game.get("startTimeUTC"),40),
                             arena=team(game.get("venue")),matchState=plain(game.get("gameState"),12),
                             url="https://www.nhl.com/gamecenter/"+str(gid)))
    return sorted(rows,key=lambda x:x["date"])


def standings(data):
    rows=[]
    for club in data.get("standings",[])[:64]:
        rows.append(dict(text=team(club["teamName"]),teamCode=team(club.get("teamAbbrev")),
                         rank=numeric(club.get("leagueSequence")),conference=plain(club.get("conferenceName"),45),
                         games=numeric(club.get("gamesPlayed")),wins=numeric(club.get("wins")),
                         losses=numeric(club.get("losses")),otl=numeric(club.get("otLosses")),
                         points=numeric(club.get("points")),observedOn=plain(club.get("date"),10),
                         url="https://www.nhl.com/standings/"+club["date"]+"/league"))
    return sorted(rows,key=lambda r:r["rank"] or 999)


def fetch(tool,q,term):
    if tool=="pressfeed":
        return press(q,term)
    # Спортивный день соответствует дате расписания лиги, старт матча передаём в UTC.
    key=(datetime.now(ZoneInfo("America/New_York")).date() if q=="now" else date.fromisoformat(q)).isoformat()
    schedule=tool=="nhlgames"
    endpoint="schedule" if schedule else "standings"
    source=NHL+endpoint+"/"+key
    data=payload(source)
    return public(games(data) if schedule else standings(data),source)
