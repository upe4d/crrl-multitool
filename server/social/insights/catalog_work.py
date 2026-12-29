"""Вакансии без личных данных соискателей. Переход на оригинал объявления для отклика."""
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
import fcntl
import json
import re
import time

from catalog_http import payload, read, public, plain, link, RemoteLimit

CACHE=Path("/var/cache/mt-social29/jobicy-v1")


def board(q, kind):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9-]{0,62}",q):
        raise ValueError("Компания")
    if kind=="ashby":
        src="https://jobs.ashbyhq.com/"+q
        data=json.loads(read("https://api.ashbyhq.com/posting-api/job-board/"+q,limit=8_000_000))
        rows=[dict(text=r["title"],company=q,city=r.get("location"),department=r.get("department"),
                   date=r.get("publishedAt"),url=link(r.get("jobUrl"))) for r in data["jobs"] if r.get("isListed",True)]
    else:
        src="https://job-boards.greenhouse.io/"+q
        data=payload("https://boards-api.greenhouse.io/v1/boards/"+q+"/jobs")
        rows=[dict(text=r["title"],company=r.get('company_name') or q,city=(r.get("location") or {}).get('name'),
                   department=None,date=r.get("first_published") or r.get('updated_at'),
                   url=link(r.get("absolute_url"))) for r in data["jobs"]]
    return public(sorted((r for r in rows if r["url"]),key=lambda r:r["date"] or "",reverse=True)[:150],src)


def jobicy(now):
    # Один общий срез на час независимо от поисковых слов. Контент вакансий в кеше не нужен.
    with CACHE.open("a+",encoding="utf-8") as file:
        fcntl.flock(file,fcntl.LOCK_EX)
        file.seek(0)
        try:
            stored=json.load(file)
        except (ValueError,TypeError):
            stored={}
        if stored.get('after',0)>now:
            if "items" in stored:
                return stored['items']
            raise RemoteLimit
        def put(value):
            file.seek(0)
            file.truncate(0)
            json.dump(value,file,ensure_ascii=False)
            file.flush()
        # Не начинаем повторную синхронизацию, даже если исходный запрос прерван.
        after=now+3601
        put({"after":after})
        result=payload("https://jobicy.com/api/jobs",count=100)
        rows=[]
        for r in result['jobs']:
            url=link(r.get("url"))
            if not url or urlsplit(url).hostname!="jobicy.com":
                continue
            rows.append(dict(text=plain(r['jobTitle'],220),company=plain(r['companyName'],160),
                             region=plain(r.get('jobGeo'),160),category=", ".join(r.get('jobIndustry') or []),
                             date=r.get('pubDate'),expires=r.get('expiryDate'),publisher="Jobicy",url=url))
        if not rows:
            raise ValueError("Нет вакансий")
        put({"after":after,"items":rows})
        return rows


def jobs(q):
    now=time.time()
    rows=[]
    for r in jobicy(now):
        if r.get("expires") and datetime.fromisoformat(r['expires']).timestamp()<=now:
            continue
        if q.lower()=='all' or q.casefold() in " ".join(r[k] for k in ("text","company","region","category")).casefold():
            rows.append(r)
    return public(rows,"https://jobicy.com/jobs")
