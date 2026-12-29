"""Страны, почтовые индексы и классификатор транспорта. Справочные данные без профилей людей."""
import re
from urllib.parse import quote

from catalog_http import NoPublicData, numeric, payload, plain, public
from catalog_shared import number


NHTSA="https://vpic.nhtsa.dot.gov/api/vehicles/"
ZIP="https://api.zippopotam.us/"


def countries(q):
    import geonamescache
    entries=geonamescache.GeonamesCache().get_countries()
    by_code={item["iso3"]:key for key,item in entries.items() if item.get("iso3")}
    keys=list(sorted(entries)) if q=="all" else q.upper().split(",")
    rows={}
    for code in keys:
        key=by_code.get(code,code)
        item=entries.get(key)
        if not item:
            raise NoPublicData
        # Население из архивного справочника не выдаём за текущую оценку.
        rows[key]=dict(text=item["name"],countryCode=key,iso3=item.get("iso3") or "",
                       capital=item.get("capital") or "",domain=item.get("tld") or "",
                       currency=item.get("currencycode") or "",languages=item.get("languages") or "",
                       url="https://www.geonames.org/"+str(item["geonameid"])+"/")
    return public(list(rows.values()),"https://www.geonames.org/countries/")


def postal(q):
    # Это центр населённого пункта по данным внешнего справочника, а не адрес здания.
    cc,code=q.upper().split(" ",1)
    if not re.fullmatch(r"[A-Z]{2}",cc) or not re.fullmatch(r"[A-Z0-9][A-Z0-9 -]{1,11}",code):
        raise ValueError("Страна или индекс")
    url=ZIP+cc.lower()+"/"+quote(code,safe="")
    try:
        data=payload(url)
    except ConnectionError as e:
        if e.args==(404,):
            raise NoPublicData
        raise
    if data["country abbreviation"].upper()!=cc:
        raise NoPublicData
    rows=[]
    for p in data["places"][:100]:
        lat,lon=number(p.get("latitude")),number(p.get("longitude"))
        if lat is None or lon is None or abs(lat)>90 or abs(lon)>180:
            continue
        rows.append(dict(text=plain(p.get("place name"),150),postalCode=plain(data["post code"],20),
                         countryCode=cc,regionName=plain(p.get("state"),130),lat=lat,lon=lon,
                         url="https://www.openstreetmap.org/?mlat="+str(lat)+"&mlon="+str(lon)+"#map=10/"+str(lat)+"/"+str(lon)))
    return public(rows,url)


def vehicles(tool,q):
    models=tool=="carmodels"
    make,year=q.rsplit(" ",1) if models else (q,None)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 -]{0,40}",make):
        raise ValueError("Марка")
    slug=quote(make,safe="")
    url=NHTSA+("GetModelsForMakeYear/make/"+slug+"/modelyear/"+str(int(year)) if models
               else "GetVehicleTypesForMake/"+slug)
    data=payload(url,format="json")
    rows={}
    for rec in data["Results"]:
        brand=plain(rec.get("Make_Name" if models else "MakeName"),80)
        # vPIC может вернуть несколько марок для одного фрагмента имени.
        if make.casefold()!=brand.casefold():
            continue
        if models:
            code=numeric(rec.get("Model_ID"))
            if code:
                rows[code]=dict(text=plain(rec.get("Model_Name"),150),modelId=code,brand=brand,
                                makeId=numeric(rec.get("Make_ID")),year=int(year),url=url+"?format=json")
        else:
            code=numeric(rec.get("VehicleTypeId"))
            if code:
                rows[code]=dict(text=plain(rec.get("VehicleTypeName"),100),vehicleTypeId=code,brand=brand,
                                makeId=numeric(rec.get("MakeId")),url=url+"?format=json")
    return public(sorted(rows.values(),key=lambda row:row["text"].lower()),"https://vpic.nhtsa.dot.gov/api/")


def fetch(tool,q):
    if tool=="countries":
        return countries(q)
    if tool=="postal":
        return postal(q)
    return vehicles(tool,q)
