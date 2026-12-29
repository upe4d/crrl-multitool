"""Публичные дневные подборки r/all из GitHub. Логины пользователей не включаем."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from functools import partial
from html import unescape
import os
from pathlib import Path
import re
import tempfile
import time

from sources import get

REPOSITORY = "https://github.com/mgerb/top-of-reddit"
RAW = "https://raw.githubusercontent.com/mgerb/top-of-reddit/master/"
STORAGE = Path("/var/cache/mt-social29")
HEADER = re.compile(
    r"^## (\d{1,5})\. \[(.+)\]\(https?://(?:www\.)?reddit\.com/r/([A-Za-z0-9_]{2,30})/"
    r"comments/([a-z0-9]{4,16})(?:/[^\n]*)?\) - ([\d,]+)\s*$"
)
DETAILS = re.compile(r" - ([\d,]+) Comments? - Top position achieved: (\d+)")


def parse_day(raw, day):
    lines = raw.decode("utf-8", "replace").splitlines()
    rows = []
    for i, line in enumerate(lines[:-1]):
        match = HEADER.match(line)
        if not match:
            continue
        meta = DETAILS.search(lines[i+1])
        community = match[3]
        rows.append(dict(rank=int(match[1]), text=unescape(match[2])[:500], community=community,
                         score=int(match[5].replace(",", "")),
                         comments=int(meta[1].replace(",", "")) if meta else None,
                         peak=int(meta[2]) if meta else None, date=day.isoformat(),
                         url=f"https://www.reddit.com/r/{community}/comments/{match[4]}/"))
    return rows


def path(day):
    return day.strftime("%Y/%m/%m-%d-%Y.md")


def daily(day, today):
    # Не более десяти файлов с открытыми сводками. Произвольные даты и запросы не сохраняем.
    recent = 0 < (today-day).days <= 9
    cache = STORAGE/("archive-"+str(day.toordinal() % 10))
    prefix = (day.isoformat()+"\n").encode()
    if recent:
        try:
            if time.time()-cache.stat().st_mtime < 14400:
                raw = cache.read_bytes()
                if raw.startswith(prefix):
                    return parse_day(raw[len(prefix):], day)
        except OSError:
            pass
    try:
        raw = get(RAW+path(day))
    except ConnectionError as error:
        if error.args[0] == 404:
            return []
        raise
    rows = parse_day(raw, day)
    if not rows:
        raise ValueError("Разметка архива изменилась")
    if recent and len(raw) < 750000:
        temp = None
        try:
            with tempfile.NamedTemporaryFile(dir=STORAGE, delete=False, prefix="part-") as fp:
                temp = Path(fp.name)
                fp.write(prefix+raw)
            os.replace(temp, cache)
        except OSError:
            if temp:
                temp.unlink(missing_ok=True)
    return rows


def merged_window(today, days):
    dates = [today-timedelta(days=i) for i in range(1, days+1)]
    with ThreadPoolExecutor(max_workers=3) as pool:
        groups = list(pool.map(partial(daily, today=today), dates))
    if not any(groups):
        raise ValueError("Нет снимков в архиве")
    # Для записи, попавшей в несколько дневных топов, оставляем срез с наивысшим баллом.
    merged = {}
    for group in groups:
        for row in group:
            link = row["url"]
            if link not in merged or merged[link]["score"] < row["score"]:
                merged[link] = row
    return sorted(merged.values(), key=lambda row: -row["score"])


def search(records, query):
    exact = query.casefold().startswith("r/")
    words = query.casefold().split()
    found = []
    for row in records:
        if exact:
            if row["community"].casefold() != query[2:].casefold():
                continue
        elif not all(w in (row["text"]+" "+row["community"]).casefold() for w in words):
            continue
        found.append(dict(row, rank=len(found)+1))
        if len(found) == 200:
            break
    return found


def communities(records):
    total, points, replies, best = Counter(), Counter(), Counter(), {}
    for row in records:
        key = row["community"]
        total[key] += 1
        points[key] += row["score"]
        if row["comments"] is not None:
            replies[key] += row["comments"]
        if key not in best or best[key]["score"] < row["score"]:
            best[key] = row
    names = sorted(total, key=lambda x: (-total[x], -points[x], x.casefold()))
    return [dict(rank=i, community=name, posts=total[name], score=points[name], comments=replies.get(name),
                 text=best[name]["text"], url=best[name]["url"]) for i, name in enumerate(names[:100], 1)]


def fetch(tool, q):
    today = datetime.now(timezone.utc).date()
    if tool == "redditday":
        day = today-timedelta(days=1) if q == "latest" else date.fromisoformat(q)
        rows = daily(day, today)
        if q == "latest" and not rows:
            day -= timedelta(days=1)
            rows = daily(day, today)
        if not rows:
            return [], REPOSITORY
        return rows, REPOSITORY+"/blob/master/"+path(day)
    if tool == "redditsearch":
        return search(merged_window(today, 7), q), REPOSITORY
    if tool == "redditsubs":
        if q == "day":
            records, source = fetch("redditday", "latest")
            return communities(records), source
        return communities(merged_window(today, 7)), REPOSITORY
    raise ValueError("Неизвестный метод архива")
