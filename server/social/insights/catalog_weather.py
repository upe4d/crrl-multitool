"""Почасовой прогноз по городу и сводка тех же измерений, с атрибуцией MET Norway."""
from collections import defaultdict
from contextlib import closing
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import fcntl
import json
import sqlite3
import time
from zoneinfo import ZoneInfo
import zlib

import requests

from catalog_http import NoPublicData, RemoteLimit, SourceBusy, public
from catalog_shared import CACHE
from catalog_places import cities, DB


ROOT="https://api.met.no/weatherapi/locationforecast/2.0/compact"
LICENSE="https://creativecommons.org/licenses/by/4.0/"
SOURCE="https://api.met.no/weatherapi/locationforecast/2.0/documentation"
MAX_BYTES=400_000


def download(lat,lon,modified):
    headers={"User-Agent":"MultitoolSocial/1.6 (https://tools.crrl.ru/social/)"}
    if modified:
        headers["If-Modified-Since"]=modified
    with requests.get(ROOT,params={"lat":lat,"lon":lon},headers=headers,stream=True,
                      timeout=(3,7),allow_redirects=False) as response:
        if response.status_code==429:
            raise RemoteLimit
        if response.status_code not in (200,304):
            raise SourceBusy
        # Общая нижняя граница для всех регионов. При более позднем Expires ждём до него.
        expiry=int(time.time())+10801
        if response.headers.get("Expires"):
            expiry=max(expiry,int(parsedate_to_datetime(response.headers["Expires"]).timestamp())+1)
        if response.status_code==304:
            return expiry,modified,None
        raw=bytearray()
        for block in response.iter_content(32_768):
            if len(raw)+len(block)>MAX_BYTES:
                raise SourceBusy
            raw.extend(block)
        if not json.loads(raw)["properties"]["timeseries"]:
            raise SourceBusy
        return expiry,response.headers.get("Last-Modified",""),zlib.compress(raw)


def forecast(lat,lon):
    # Несколько городов с одинаковыми координатами делят кеш и не повторяют запрос.
    key=f"{lat:.4f},{lon:.4f}"
    slot=zlib.crc32(key.encode("ascii"))%32
    with (CACHE/f"met-zone-{slot}.lock").open("a+b") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        with closing(sqlite3.connect(CACHE/"met-city.sqlite",timeout=3)) as db:
            db.execute("CREATE TABLE IF NOT EXISTS forecasts "
                       "(k TEXT PRIMARY KEY, expires INTEGER NOT NULL, modified TEXT, body BLOB NOT NULL)")
            now=int(time.time())
            stored=db.execute("SELECT expires,modified,body FROM forecasts WHERE k=?",(key,)).fetchone()
            if stored and stored[0]>now:
                return json.loads(zlib.decompress(stored[2]))["properties"]
            expiry,modified,blob=download(*key.split(","),stored[1] if stored else "")
            if blob is None:
                if not stored:
                    raise SourceBusy
                blob=stored[2]
            with db:
                db.execute("DELETE FROM forecasts WHERE expires<?",(now-86_400,))
                db.execute("INSERT OR REPLACE INTO forecasts VALUES (?,?,?,?)",(key,expiry,modified,blob))
            return json.loads(zlib.decompress(blob))["properties"]


def rows_for(data,city,zone,by_day,now):
    rows=[]
    days=defaultdict(list)
    for entry in data["timeseries"]:
        stamp=datetime.fromisoformat(entry["time"].replace("Z","+00:00"))
        if stamp<now:
            continue
        local=stamp.astimezone(zone)
        record=entry["data"]
        info=record["instant"]["details"]
        temp=info.get("air_temperature")
        if temp is None:
            continue
        if by_day:
            days[local.date().isoformat()].append((temp,info.get("wind_speed")))
            continue
        if not record.get("next_1_hours"):
            continue
        rows.append(dict(text=city,date=stamp.isoformat(),localStamp=local.isoformat(),
                         temperature=temp,windMps=info.get("wind_speed"),
                         humidityPct=info.get("relative_humidity"),cloudPct=info.get("cloud_area_fraction"),
                         rainMm=record["next_1_hours"]["details"].get("precipitation_amount")))
        if len(rows)==24:
            break
    if by_day:
        for day,entries in list(days.items())[:7]:
            temps=[t for t,_ in entries]
            speeds=[w for _,w in entries if w is not None]
            rows.append(dict(text=city,forecastDay=day,coldest=min(temps),warmest=max(temps),
                             windMax=max(speeds,default=None),forecastPoints=len(temps)))
    return rows


def fetch(tool,q):
    with closing(sqlite3.connect(DB.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        db.row_factory=sqlite3.Row
        matches=cities(db,q,False)
        if not matches:
            raise NoPublicData
        city=matches[0]
    zone=ZoneInfo(city["tz"])
    data=forecast(city["lat"],city["lon"])
    rows=rows_for(data,city["title"]+", "+city["country"],zone,tool=="weatherdays",datetime.now(timezone.utc))
    for row in rows:
        row.update(cityId=city["id"],timezone=city["tz"],issuedAt=data["meta"]["updated_at"],
                   credit="MET Norway · CC BY 4.0 · выборка и сводка Мультитула",licenseUrl=LICENSE,url=SOURCE)
    return public(rows,SOURCE)
