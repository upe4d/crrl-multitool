"""Курсы Банка России. Номинал может отличаться от единицы, дату берём из XML."""
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation, localcontext
import re
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

from catalog_http import NoPublicData, SourceBusy, public, read
from catalog_shared import shared


BASE="https://www.cbr.ru/scripts/"
SOURCE="https://www.cbr.ru/currency_base/daily/"


def root(data):
    if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():
        raise SourceBusy
    try:
        doc=ET.fromstring(data.decode("cp1251"))
    except (UnicodeError,ET.ParseError):
        raise SourceBusy
    if doc.tag!="ValCurs":
        raise SourceBusy
    return doc


def value(row):
    nominal=int(row.findtext("Nominal") or 0)
    try:
        total=Decimal((row.findtext("Value") or "").replace(",","."))
    except InvalidOperation:
        raise SourceBusy
    if nominal<1 or not total.is_finite() or total<=0:
        raise SourceBusy
    return nominal,total,total/nominal


def moment(day):
    return datetime.strptime(day,"%d.%m.%Y").date()


def daily():
    # XML без date_req может содержать уже опубликованный курс завтрашнего дня.
    today=datetime.now(ZoneInfo("Europe/Moscow")).date()
    def load():
        raw=read(BASE+"XML_daily.asp",{"date_req":today.strftime("%d/%m/%Y")},limit=180_000)
        data=root(raw)
        if not data.findall("Valute") or moment(data.get("Date"))>today:
            raise SourceBusy
        return raw
    doc=root(shared("cb-rates-"+today.strftime("%w"),3600,load))
    day=moment(doc.attrib["Date"])
    rates={"RUB":("Российский рубль",1,Decimal(1),Decimal(1),"")}
    for row in doc.findall("Valute"):
        code=row.findtext("CharCode") or ""
        ident=row.get("ID","")
        if re.fullmatch(r"[A-Z]{3}",code) and re.fullmatch(r"R[0-9]{5}[A-Z]?",ident):
            rates[code]=(row.findtext("Name"),*value(row),ident)
    return day,rates


def quote_row(name,code,day,nominal,total,unit):
    return dict(text=name,currency=code,observedOn=day.isoformat(),nominal=nominal,
                nominalRub=float(total),unitRub=float(unit),url=SOURCE)


def history(code,rates,day):
    if code not in rates or code=="RUB":
        raise NoPublicData
    name,_,_,_,ident=rates[code]
    params=dict(date_req1=(day-timedelta(days=29)).strftime("%d/%m/%Y"),
                date_req2=day.strftime("%d/%m/%Y"),VAL_NM_RQ=ident)
    def load():
        raw=read(BASE+"XML_dynamic.asp",params,limit=180_000)
        if root(raw).get("ID")!=ident:
            raise SourceBusy
        return raw
    # Семь слотов на валюту. Не оставляем на диске по паре файлов за каждый день.
    doc=root(shared("cb-"+code.lower()+"-"+day.strftime("%w"),43_200,load))
    rows=[quote_row(name,code,moment(x.attrib["Date"]),*value(x)) for x in doc.findall("Record")]
    rows.sort(key=lambda row:row["observedOn"],reverse=True)
    return public(rows,"https://www.cbr.ru/currency_base/dynamics/")


def convert(q,rates,day):
    amount,start,end=q.split()
    if start not in rates or end not in rates:
        raise NoPublicData
    with localcontext() as ctx:
        ctx.prec=32
        amount=Decimal(amount.replace(",","."))
        ratio=rates[start][3]/rates[end][3]
        result=(amount*ratio).quantize(Decimal("0.01"))
        data=dict(text=start+" → "+end,observedOn=day.isoformat(),baseAmount=float(amount),
                  baseCurrency=start,rate=float(round(ratio,10)),converted=float(result),currency=end,url=SOURCE)
    return public([data],SOURCE)


def fetch(tool,q):
    day,rates=daily()
    if tool=="currencycalc":
        return convert(q,rates,day)
    if tool=="ratehistory":
        return history(q,rates,day)
    selected=[key for key in rates if key!="RUB"] if q=="all" else q.split(",")
    if any(key not in rates for key in selected):
        raise NoPublicData
    return public([quote_row(rates[code][0],code,day,*rates[code][1:4]) for code in dict.fromkeys(selected)],SOURCE)
