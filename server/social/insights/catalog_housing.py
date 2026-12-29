"""Общие открытые таблицы для разных фильтров. Скачиваем один раз на все запросы."""
import csv
from datetime import date
import io
import re

from catalog_http import read, public, SourceBusy
from catalog_shared import shared, number, count


REPORTS={
    "realty":("https://econdata.s3-us-west-2.amazonaws.com/Reports/Core/RDC_Inventory_Core_Metrics_Metro.csv",
              "https://www.realtor.com/research/data/",b"month_date_yyyymm,cbsa_code,cbsa_title,"),
    "rents":("https://files.zillowstatic.com/research/public_csvs/zori/Metro_zori_uc_sfrcondomfr_sm_month.csv",
             "https://www.zillow.com/research/data/",b"RegionID,SizeRank,RegionName,RegionType,StateName,"),
}


def listings(records,q,source):
    rows=[]
    for rec in records:
        area=rec.get("cbsa_title") or ""
        period=rec.get("month_date_yyyymm") or ""
        if not area or not re.fullmatch(r"\d{4}(0[1-9]|1[0-2])",period):
            continue
        if q!="all" and q not in area.casefold():
            continue
        rows.append(dict(text=area,period=period[:4]+"-"+period[4:],
                         askingUsd=number(rec["median_listing_price"]),
                         changePct=number(rec.get("median_listing_price_yy"),100),
                         listingCount=count(rec.get("active_listing_count")),
                         daysMarket=number(rec.get("median_days_on_market")),
                         newListings=count(rec.get("new_listing_count")),
                         qualityFlag=rec.get("quality_flag") or "",url=source))
    return sorted(rows,key=lambda x:-(x["listingCount"] or 0))[:100]


def rent_history(records,q,source):
    # Дата — месяц наблюдения. Для темпа роста нужна та же календарная точка год назад.
    periods=sorted((date.fromisoformat(k),k) for k in records.fieldnames if re.fullmatch(r"\d{4}-\d\d-\d\d",k))
    if not periods:
        raise SourceBusy
    months={(d.year,d.month):k for d,k in periods}
    rows=[]
    for rec in records:
        area=rec["RegionName"]
        if rec["RegionType"]!="msa" or not area or (q!="all" and q not in area.casefold()):
            continue
        for d,k in reversed(periods[-12:]):
            rent=number(rec.get(k))
            previous=number(rec.get(months.get((d.year-1,d.month))))
            if not rent or rent<0:
                continue
            rows.append(dict(text=area,period=k[:7],rentUsd=rent,priorRentUsd=previous,
                             changePct=round((rent/previous-1)*100,2) if previous and previous>0 else None,url=source))
            if q=="all":
                break
        if len(rows)>=100:
            break
    return rows[:100] if q=="all" else rows


def fetch(tool,q):
    url,source,header=REPORTS[tool]
    def load():
        raw=read(url,timeout=10).removeprefix(b"\xef\xbb\xbf")
        if not raw.startswith(header) or raw.count(b"\n")<100:
            raise SourceBusy
        return raw
    raw=shared(tool,21600,load)
    reader=csv.DictReader(io.StringIO(raw.decode("utf8"),newline=""))
    result=(listings if tool=="realty" else rent_history)(reader,q.casefold().strip(),source)
    return public(result,source)
