"""Поиск городов, аэропортов и мест. Район поиска и теги OpenStreetMap ограничены на сервере."""
from contextlib import closing
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
import json
import re
import sqlite3

from build_places import key
from catalog_http import wiki_search, read, public, link

DB = Path(__file__).with_name("places.sqlite")
GEO = "https://www.geonames.org/"
AIR = "https://github.com/mborsetti/airportsdata"
OSM = "https://www.openstreetmap.org/"
CATEGORIES = {
    "carhire": ("amenity","car_rental"),
    "bicycle": ("amenity","bicycle_rental"),
    "fuel": ("amenity","fuel"),
    "charge": ("amenity","charging_station"),
    "station": ("railway","station"),
    "ferry": ("amenity","ferry_terminal"),
    "grocery": ("shop","supermarket"),
    "museum": ("tourism", "museum"), "art": ("tourism","gallery"), "sights": ("tourism","attraction"),
    "hotel": ("tourism","hotel"), "hostel": ("tourism","hostel"), "cafe": ("amenity","cafe"),
    "food": ("amenity","restaurant"), "park": ("leisure","park"), "theatre": ("amenity","theatre"),
}


def distance(a, b, x, y):
    dlat = sin(radians(x-a)/2)
    dlon = sin(radians(y-b)/2)
    h = dlat**2 + cos(radians(a))*cos(radians(x))*dlon**2
    return round(12742.0176*asin(sqrt(min(1,h))), 2)


def cities(db, q, partial=True):
    # По ID выбор однозначный. У тёзок с одинаковым названием первым идёт самый большой город.
    if q.isascii() and q.isdecimal():
        return db.execute("SELECT * FROM city WHERE id = ?", (int(q),)).fetchall()
    term = key(q)
    records = db.execute("""SELECT c.* FROM alias a JOIN city c ON a.city_id=c.id
                            WHERE a.term=? ORDER BY c.population DESC,c.id LIMIT 30""",(term,)).fetchall()
    if not records and partial and len(term)>=3:
        records = db.execute("""SELECT DISTINCT c.* FROM alias a JOIN city c ON a.city_id=c.id
                            WHERE a.term>=? AND a.term<? ORDER BY c.population DESC,c.id LIMIT 30""",
                            (term,term+chr(0x10ffff))).fetchall()
    return records


def location(db,q):
    if re.fullmatch(r"-?\d{1,2}(?:\.\d{1,7})?,-?\d{1,3}(?:\.\d{1,7})?",q):
        lat,lon=map(float,q.split(','))
        if -90 <= lat <= 90 and -180 <= lon <= 180:
            return lat,lon,q
        raise ValueError("Координаты")
    points=cities(db,q,False)
    if points:
        r=points[0]
        return r["lat"],r["lon"],r["title"]+", "+r["country"]
    return None


def pin(lat,lon):
    return f"{OSM}?mlat={lat}&mlon={lon}#map=14/{lat}/{lon}"


def airport(row):
    return dict(iata=row["iata"], text=row["title"], city=row["city"], countryCode=row["country"],
                icao=row['icao'], lat=row['lat'], lon=row['lon'], timezone=row["tz"], url=pin(row["lat"],row["lon"]))


def find_airports(db,q):
    matches=db.execute("SELECT * FROM airport WHERE iata=? OR icao=?",(q.upper(),q.upper())).fetchall()
    if matches:
        return [airport(row) for row in matches]
    target=location(db,q)
    if target:
        lat, lon, name=target
        nearby=[]
        for row in db.execute("SELECT * FROM airport WHERE lat BETWEEN ? AND ?",(lat-1.36,lat+1.36)):
            km=distance(lat,lon,row["lat"],row["lon"])
            if km<=150:
                nearby.append(dict(**airport(row), distanceKm=km, center=name))
        return sorted(nearby,key=lambda r:r["distanceKm"])[:30]
    matches=db.execute("SELECT * FROM airport WHERE instr(terms,?)>0 ORDER BY city,iata LIMIT 30",(key(q),))
    return [airport(row) for row in matches]


def flight(db,q):
    pair=[db.execute("SELECT * FROM airport WHERE iata=?", (i,)).fetchone() for i in q.split('-')]
    if len(pair)!=2 or not all(pair):
        return []
    a,b=pair
    return [dict(text=q, origin=a['title'], destination=b['title'],
                 distanceKm=distance(a["lat"],a["lon"],b["lat"],b["lon"]),
                 originZone=a["tz"], destinationZone=b["tz"],
                 firstUrl=pin(a['lat'],a['lon']), url=pin(b['lat'],b['lon']))]


def places(lat,lon,center,kind):
    tag,value=CATEGORIES[kind]
    query=f'[out:json][timeout:7];nwr(around:2000,{lat},{lon})["{tag}"="{value}"]["name"];out center 140;'
    raw=read("https://overpass-api.de/api/interpreter",{"data":query},timeout=10)
    data=json.loads(raw)
    if "remark" in data:
        raise ValueError("Незавершённый запрос")
    rows=[]
    for item in data["elements"]:
        tags=item.get('tags',{})
        point=item.get('center',item)
        if 'lat' not in point or 'lon' not in point or item['type'] not in {'node','way','relation'}:
            continue
        x,y=point['lat'],point['lon']
        addr=" ".join(tags.get("addr:"+k,"") for k in ("street","housenumber")).strip()
        rows.append(dict(text=tags.get("name:ru") or tags["name"],center=center,
                         distanceKm=distance(lat,lon,x,y),address=addr,lat=x,lon=y,
                         website=link(tags.get("website") or tags.get('contact:website')),
                         url=OSM+item["type"]+"/"+str(item['id'])))
    return sorted(rows,key=lambda row:row["distanceKm"])[:35]


def articles(lat,lon,center,lang):
    base=f"https://{lang}.wikipedia.org/"
    data=wiki_search(base+"w/api.php",action="query",list="geosearch",gscoord=f"{lat}|{lon}",
                 gsradius=5000,gslimit=30,format="json")
    return [dict(text=r["title"],center=center,distanceKm=round(r["dist"]/1000,3),
                 lat=r['lat'],lon=r['lon'],url=base+"?curid="+str(r["pageid"]))
            for r in data["query"]["geosearch"]]


def fetch(tool,q,kind):
    with closing(sqlite3.connect(DB.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        db.row_factory=sqlite3.Row
        if tool=="citysearch":
            return public([dict(text=r["title"],cityId=r["id"],countryCode=r["country"],lat=r['lat'],
                        lon=r['lon'],timezone=r["tz"],url=GEO+str(r["id"])+"/") for r in cities(db,q)], GEO)
        if tool=="airports":
            return public(find_airports(db,q),AIR)
        if tool=="airdistance":
            return public(flight(db,q),AIR)
        point=location(db,q)
    if tool=="wikinear" and kind in {"ru","en","fr","de","es"}:
        return public(articles(*point,kind) if point else [],f"https://{kind}.wikipedia.org/")
    if tool!="places" or kind not in CATEGORIES:
        raise ValueError("Категория")
    return public(places(*point,kind) if point else [],OSM+"copyright")
