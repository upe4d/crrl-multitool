"""Цены из открытых источников. У каждого наблюдения есть валюта и ссылка на источник."""
import json
import re
from urllib.parse import quote, unquote, urlencode

from catalog_http import iso, numeric, payload, plain, public, read, SourceBusy
from catalog_shared import number, shared

PRICES="https://prices.openfoodfacts.org"
SHARK="https://www.cheapshark.com"


def products(q):
    params=dict(product_name__like=q,price_count__gte=1,order_by="-price_count",size=30)
    data=payload(PRICES+"/api/v1/products",**params)
    rows=[]
    for item in data["items"][:30]:
        code=str(item.get("code") or "")
        if not re.fullmatch(r"[0-9]{4,24}",code):
            continue
        rows.append(dict(text=plain(item.get("product_name")) or code,barcode=code,
                         brand=plain(item.get("brands"),150),pack=plain(item.get("quantity"),80),
                         observations=numeric(item.get("price_count")),stores=numeric(item.get("location_count")),
                         url=PRICES+"/products/"+code))
    return public(rows,PRICES+"/api/v1/products?"+urlencode(params))


def observations(q):
    data=payload(PRICES+"/api/v1/prices",product_code=q,order_by="-date",size=50,duplicate_of__isnull="true")
    rows=[]
    for item in data["items"][:50]:
        product=item.get("product") or {}
        place=item.get("location") or {}
        row_id=numeric(item.get("id"))
        price=number(item.get("price"))
        if str(item.get("product_code"))!=q or not row_id or price is None or price<0 or item.get("duplicate_of"):
            continue
        rows.append(dict(text=plain(product.get("product_name") or item.get("product_name")) or q,
                         barcode=q,shop=plain(place.get("osm_name") or place.get("osm_brand"),120),
                         city=plain(place.get("osm_address_city"),120),
                         countryCode=plain(place.get("osm_address_country_code"),6).upper(),
                         observedOn=plain(item.get("date"),10),amount=price,currency=plain(item.get("currency"),5),
                         discount=item.get("price_is_discounted"),url=PRICES+"/prices/"+str(row_id)))
    return public(rows,PRICES+"/products/"+q)


def store_names():
    def load():
        data=payload(SHARK+"/api/1.0/stores")
        stores={str(row["storeID"]):plain(row["storeName"],80) for row in data if row.get("storeName")}
        if not stores:
            raise SourceBusy
        return json.dumps(stores).encode()
    return json.loads(shared("shark",86400,load))


def games(q):
    stores=store_names()
    params=dict(pageSize=40,sortBy="Savings")
    if q.casefold()!="all":
        params["title"]=q
    else:
        params["onSale"]=1
    deals=payload(SHARK+"/api/1.0/deals",**params)
    rows=[]
    for deal in deals[:40]:
        key=unquote(str(deal.get("dealID") or ""))
        if not re.fullmatch(r"[A-Za-z0-9+/=_-]{5,256}",key):
            continue
        amount=number(deal.get("salePrice"))
        original=number(deal.get("normalPrice"))
        if amount is None or amount<0 or original is None:
            continue
        # Используем официальный переход CheapShark. Процент рассчитываем из текущей и обычной цены.
        store_id=str(deal.get("storeID") or "")
        rows.append(dict(text=plain(deal["title"],180),shop=stores.get(store_id,"#"+store_id),
                         amount=amount,regularUsd=original,currency="USD",
                         discountPct=round((original-amount)/original*100,2) if original>0 else None,
                         date=iso(deal.get("lastChange")),url=SHARK+"/redirect?dealID="+quote(key,safe="")))
    return public(rows,SHARK+"/browser")


def fetch(tool,q):
    return {"products":products,"foodprices":observations,"gamedeals":games}[tool](q)
