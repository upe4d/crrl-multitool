"""Календари. Встречи с часовым поясом приходят в UTC, даты конференций остаются календарными."""
from datetime import date
import re
from urllib.parse import quote

from catalog_http import iso, link, payload, plain, public

TOPICS={"javascript","python","php","general","data","devops","java","ios","android",
        "kotlin","leadership","accessibility","security","opensource","dotnet","api","product"}


def meetups(city):
    base="https://api.wordpress.org/events/1.0/"
    data=payload(base,location=city,number=30)
    if data.get("error")=="no_location_available":
        return public([],base+"?location="+quote(city))
    if data.get("error") or not isinstance(data.get("events"),list):
        raise ValueError("Нет расписания")
    rows=[]
    for event in data['events'][:30]:
        url=link(event.get("url"))
        start=iso(event.get("start_unix_timestamp"))
        if not url or not start:
            continue
        rows.append(dict(text=plain(event.get("title"),300),category=plain(event.get("type")),
                         place=plain((event.get('location') or {}).get('location'),140),
                         date=start,endDate=iso(event.get("end_unix_timestamp")),url=url))
    rows.sort(key=lambda i:i["date"])
    return public(rows,base+"?location="+quote(city)+"&number=30")


def conferences(year,topic):
    if not re.fullmatch(r"20[1-9][0-9]",year) or topic not in TOPICS:
        raise ValueError("Раздел конференций")
    route="tech-conferences/conference-data/"
    path="main/conferences/"+year+"/"+topic+".json"
    source="https://github.com/"+route+"tree/main/conferences"
    if int(year)>date.today().year+1 or int(year)<2013:
        return public([],source)
    try:
        records=payload("https://raw.githubusercontent.com/"+route+path)
    except ConnectionError as error:
        # Не у всех тем есть подборка за каждый год.
        if error.args[0]==404:
            return public([],source)
        raise
    if not isinstance(records,list):
        raise ValueError("Неизвестный формат расписания")
    rows=[]
    for event in records:
        url=link(event.get("url"))
        if not url or not event.get("startDate"):
            continue
        start=date.fromisoformat(event["startDate"])
        end=date.fromisoformat(event.get("endDate") or event['startDate'])
        if end<start:
            continue
        place=", ".join(plain(event.get(key),96) for key in ("city","country") if event.get(key))
        rows.append(dict(text=plain(event.get("name"),240),place=place,online=event.get("online"),
                         startDay=start.isoformat(),endDay=end.isoformat(),languages=plain(event.get("locales"),80),
                         cfpEnd=plain(event.get("cfpEndDate"),10),cfpUrl=link(event.get("cfpUrl")),url=url))
    rows.sort(key=lambda row:(row['startDay'],row['text']))
    return public(rows[:300],"https://github.com/"+route+"blob/"+path)
