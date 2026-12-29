"""Публичные цены по IATA. Не сохраняем параметры поиска билетов и ссылки бронирования."""
from datetime import datetime, date, timezone
from decimal import Decimal
import json
import re

from sources import document, get


def route(q):
    # Никаких внешних URL. Код пункта отправления и назначения состоит ровно из трёх букв.
    if not re.fullmatch(r"[A-Z]{3}-[A-Z]{3}", q) or q[:3] == q[-3:]:
        raise ValueError("Нужны разные коды IATA")
    return q[:3], q[-3:]


def year(doc, pair, url):
    node = doc.select_one('astro-island[component-export="PricesDynamicContainer"][props]')
    if not node:
        return []
    info = json.loads(node["props"])
    cities = [info[field][1] for field in ("origin", "destination")]
    if tuple(city["code"][1] for city in cities) != pair:
        return []
    name = " → ".join(city["name"][1] for city in cities)
    months = {}
    for _, entry in info.get("data", [1, []])[1]:
        month = entry["date"][1][:7]
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            continue
        price = entry.get("price", [0, None])[1]
        if isinstance(price, (int, float)) and price > 0:
            months[month] = price
    rows = []
    for month, price in sorted(months.items()):
        y, m = map(int, month.split("-"))
        key = f"{y if m>1 else y-1:04d}-{m-1 if m>1 else 12:02d}"
        prev = months.get(key)
        change = round(100*(price-prev)/prev, 2) if prev else None
        rows.append(dict(month=month, price=price, currency="RUB", changePct=change,
                         text=name, url=url))
    return rows


def offers(doc, pair, url):
    data = []
    for node in doc.select("a.ticket[data-analytics-click-data]"):
        ticket = json.loads(node["data-analytics-click-data"])
        codes = (ticket.get("origin_airport_iata"), ticket.get("destination_airport_iata"))
        if codes != pair or not isinstance(ticket.get("price"), (int, float)) or ticket["price"] <= 0:
            continue
        day = date.fromisoformat(ticket["depart_date"])
        back = ticket.get("return_date") or None
        if back:
            date.fromisoformat(back)
        data.append(dict(text=ticket.get("badge") or "Билет", date=day.isoformat(), returnDate=back,
                         price=ticket["price"], currency="RUB", route="-".join(pair), url=url))
    return sorted(data, key=lambda x: (bool(x["returnDate"]), x["price"]))


def calendar(pair, when):
    dep, dest = pair
    now = datetime.now(timezone.utc)
    year, slot = divmod(now.year*12 + now.month - 1 + {"now": 0, "next": 1, "later": 2}[when], 12)
    month = f"{year:04d}-{slot+1:02d}"
    url = f"https://www.ryanair.com/api/farfnd/v4/oneWayFares/{dep}/{dest}/cheapestPerDay"
    try:
        payload = json.loads(get(url, outboundMonthOfDate=month+"-01", currency="EUR", market="en-gb"))
    except ConnectionError as error:
        if error.args[0] in (400, 404):
            return [], "https://www.ryanair.com/gb/en"
        raise
    rows = []
    for fare in payload["outbound"]["fares"]:
        price = fare.get("price")
        if not price or fare.get("soldOut") or fare.get("unavailable"):
            continue
        day = date.fromisoformat(fare["day"])
        if day.strftime("%Y-%m") != month or day < now.date():
            continue
        amount = Decimal(str(price["value"]))
        if amount <= 0 or not amount.is_finite() or not re.fullmatch("[A-Z]{3}",price["currencyCode"]):
            continue
        rows.append(dict(date=day.isoformat(), price=float(amount), currency=price["currencyCode"],
                         text=dep+" → "+dest, url="https://www.ryanair.com/gb/en"))
    source = url+"?outboundMonthOfDate="+month+"-01&currency=EUR&market=en-gb"
    return sorted(rows, key=lambda x: x["date"]), source


def fetch(tool, q):
    if tool == "flightdays":
        key, when = q.rsplit("-", 1)
        return calendar(route(key), when)
    pair = route(q)
    url = "https://www.aviasales.ru/routes/"+"/".join(pair).lower()
    try:
        doc = document(url)
    except ConnectionError as error:
        if error.args[0] == 404:
            return [], "https://www.aviasales.ru/routes"
        raise
    return (offers if tool == "flightoffers" else year)(doc, pair, url), url
