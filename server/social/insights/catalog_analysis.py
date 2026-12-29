"""Разбор присланных данных в памяти, без сетевых обращений, хранения файлов и текста."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from urllib.parse import urlsplit
import html
import re


def domains(rows):
    # Один домен может встречаться несколько раз внутри одной публикации.
    occurrences=Counter()
    posts=Counter()
    for r in rows:
        names=[]
        for value in re.findall(r"(?i)\bhttps?://[^\s<>\"']+",r['text']):
            try:
                host=(urlsplit(value.rstrip(".,;:!?)]}»")).hostname or "").lower().rstrip('.')
                host=host.removeprefix('www.')
                if "." in host and re.fullmatch(r"[\w.-]{3,253}",host):
                    names.append(host)
            except ValueError:
                continue
        occurrences.update(names)
        posts.update(sorted(set(names)))
    return [dict(text=host,occurrences=count,posts=posts[host],share=round(100*posts[host]/len(rows),2))
            for host,count in occurrences.most_common(500)]


def hours(rows):
    groups=defaultdict(list)
    for row in rows:
        stamp=datetime.fromisoformat(row['date'])
        if stamp.tzinfo is None:
            raise ValueError("Нужен часовой пояс")
        utc=stamp.astimezone(timezone.utc)
        groups[utc.hour].append(row.get('views'))
    data=[]
    for h,group in sorted(groups.items()):
        views=[v for v in group if v is not None]
        data.append(dict(text=f"{h:02d}:00",posts=len(group),sampleSize=len(views),
                         avgViews=round(sum(views)/len(views)) if views else None,
                         totalViews=sum(views) if views else None))
    return data


def captions(body):
    import pysubs2
    text=body["text"].lstrip("\ufeff")
    # Передаём формат явно, разрешены только SRT/VTT, без внешних путей и автоопределения.
    track=pysubs2.SSAFile.from_string(text,format_=body["format"])
    if not track or len(track)>5000:
        raise ValueError("Число фрагментов")
    data=[]
    for line in track:
        if not (0<=line.start<line.end<360_000_000):
            raise ValueError("Время")
        visible=html.unescape(re.sub(r"<[^>]{1,140}>","",line.plaintext)).strip()
        if visible:
            data.append(dict(rank=len(data)+1,startMs=line.start,endMs=line.end,text=visible))
    if not data:
        raise ValueError("Нет фрагментов")
    return data


def price_summary(rows):
    # Денежные единицы и страны не смешиваем. Один и тот же товар задаётся кодом, включая начальные нули.
    from decimal import Decimal
    from statistics import median
    groups={}
    for row in rows:
        key=(row["barcode"],row["currency"],row.get("countryCode",""))
        groups.setdefault(key,[]).append(Decimal(str(row["amount"])))
    return [dict(text=code,currency=currency,countryCode=country,observations=len(values),
                 minPrice=float(min(values)),medianPrice=float(median(values)),maxPrice=float(max(values)))
            for (code,currency,country),values in sorted(groups.items())]


def analyze(tool,body):
    if tool=='captiontext':
        rows=captions(body)
    elif tool=='pricestats':
        rows=price_summary(body['items'])
    elif tool=='posthours':
        rows=hours(body['items'])
    else:
        rows=domains(body['items'])
    return {"items":rows}
