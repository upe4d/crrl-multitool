"""Часовые срезы открытых рейтингов X. Кеш на регион общий для всех методов."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import time
import unicodedata
from urllib.parse import quote

from sources import get

BASE = "https://twitter-trends.vlivetricks.com/"
CACHE = Path("/var/cache/mt-social29")
TTL = 300
# Регион из запроса только выбирает готовый путь. Внешние URL не принимаем.
PLACES = {
    "ALL": "",
    "RU": "russia",
    "US": "united-states",
    "GB": "united-kingdom",
    "DE": "germany",
    "FR": "france",
    "TR": "turkey",
    "IN": "india",
    "JP": "japan",
    "BR": "brazil",
    "ES": "spain",
    "PL": "poland",
    "CA": "canada",
    "RU-vladivostok": "russia/vladivostok",
    "RU-volgograd": "russia/volgograd",
    "RU-voronezh": "russia/voronezh",
    "RU-yekaterinburg": "russia/yekaterinburg",
    "RU-irkutsk": "russia/irkutsk",
    "RU-kazan": "russia/kazan",
    "RU-krasnodar": "russia/krasnodar",
    "RU-krasnoyarsk": "russia/krasnoyarsk",
    "RU-moscow": "russia/moscow",
    "RU-nizhny-novgorod": "russia/nizhny-novgorod",
    "RU-novosibirsk": "russia/novosibirsk",
    "RU-omsk": "russia/omsk",
    "RU-perm": "russia/perm",
    "RU-samara": "russia/samara",
    "RU-saint-petersburg": "russia/saint-petersburg",
    "RU-ufa": "russia/ufa",
    "RU-khabarovsk": "russia/khabarovsk",
    "RU-chelyabinsk": "russia/chelyabinsk",
    "US-albuquerque": "united-states/albuquerque",
    "US-atlanta": "united-states/atlanta",
    "US-baltimore": "united-states/baltimore",
    "US-baton-rouge": "united-states/baton-rouge",
    "US-birmingham": "united-states/birmingham",
    "US-boston": "united-states/boston",
    "US-washington": "united-states/washington",
    "US-virginia-beach": "united-states/virginia-beach",
    "US-harrisburg": "united-states/harrisburg",
    "US-honolulu": "united-states/honolulu",
    "US-greensboro": "united-states/greensboro",
    "US-denver": "united-states/denver",
    "US-detroit": "united-states/detroit",
    "US-jackson": "united-states/jackson",
    "US-jacksonville": "united-states/jacksonville",
    "US-indianapolis": "united-states/indianapolis",
    "US-kansas-city": "united-states/kansas-city",
    "US-cleveland": "united-states/cleveland",
    "US-colorado-springs": "united-states/colorado-springs",
    "US-columbus": "united-states/columbus",
    "US-las-vegas": "united-states/las-vegas",
    "US-long-beach": "united-states/long-beach",
    "US-los-angeles": "united-states/los-angeles",
    "US-louisville": "united-states/louisville",
    "US-miami": "united-states/miami",
    "US-memphis": "united-states/memphis",
    "US-mesa": "united-states/mesa",
    "US-milwaukee": "united-states/milwaukee",
    "US-minneapolis": "united-states/minneapolis",
    "US-nashville": "united-states/nashville",
    "US-new-orleans": "united-states/new-orleans",
    "US-norfolk": "united-states/norfolk",
    "US-new-york": "united-states/new-york",
    "US-new-haven": "united-states/new-haven",
    "US-oklahoma-city": "united-states/oklahoma-city",
    "US-omaha": "united-states/omaha",
    "US-orlando": "united-states/orlando",
    "US-austin": "united-states/austin",
    "US-pittsburgh": "united-states/pittsburgh",
    "US-portland": "united-states/portland",
    "US-providence": "united-states/providence",
    "US-richmond": "united-states/richmond",
    "US-raleigh": "united-states/raleigh",
    "US-sacramento": "united-states/sacramento",
    "US-san-antonio": "united-states/san-antonio",
    "US-san-diego": "united-states/san-diego",
    "US-san-francisco": "united-states/san-francisco",
    "US-san-jose": "united-states/san-jose",
    "US-seattle": "united-states/seattle",
    "US-salt-lake-city": "united-states/salt-lake-city",
    "US-tallahassee": "united-states/tallahassee",
    "US-tampa": "united-states/tampa",
    "US-tucson": "united-states/tucson",
    "US-philadelphia": "united-states/philadelphia",
    "US-phoenix": "united-states/phoenix",
    "US-fresno": "united-states/fresno",
    "US-houston": "united-states/houston",
    "US-cincinnati": "united-states/cincinnati",
    "US-chicago": "united-states/chicago",
    "US-charlotte": "united-states/charlotte",
    "US-el-paso": "united-states/el-paso"
}


def normalized(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def search_url(name):
    return "https://x.com/search?q=" + quote(name, safe="")


def relative_time(text, now):
    # Источник округляет возраст списка. Даты прежних дней и неясные подписи пропускаем.
    age = re.fullmatch(r"(\d{1,2})\s+(second|minute|hour)s?\s+ago", text.strip(), re.I)
    if not age:
        return None
    scale = {"second": 1, "minute": 60, "hour": 3600}[age[2].lower()]
    seconds = int(age[1])*scale
    if seconds >= 86400:
        return None
    return (now-timedelta(seconds=seconds)).replace(microsecond=0).isoformat()


class HistoryParser(HTMLParser):
    """Читаем только заголовки времени и списки тем, без рекламы, навигации и старого архива."""

    def __init__(self, now):
        super().__init__()
        self.now = now
        self.title = self.name = self.points = self.moment = None
        self.history = {}
        self.rank = 0

    def handle_starttag(self, tag, attrs):
        if tag not in {"h3", "ol", "a"}:
            return
        classes = (dict(attrs).get("class") or "").split()
        if tag == "h3" and "title" in classes:
            self.title = ""
        elif tag == "ol" and "trend-card__list" in classes and self.moment:
            self.points, self.rank = {}, 0
        elif tag == "a" and self.points is not None and "trend-link" in classes:
            self.name = ""

    def handle_data(self, data):
        if self.title is not None:
            self.title += data
        elif self.name is not None:
            self.name += data

    def handle_endtag(self, tag):
        if tag == "h3" and self.title is not None:
            self.moment, self.title = relative_time(self.title, self.now), None
        elif tag == "a" and self.name is not None:
            name, self.name = " ".join(self.name.split()), None
            self.rank += 1
            if name and len(name) <= 110 and self.rank <= 50 and self.points is not None:
                self.points.setdefault(normalized(name), (name, self.rank, None))
        elif tag == "ol" and self.points is not None:
            if self.points and self.moment:
                self.history.setdefault(self.moment, self.points)
            self.points = self.name = self.moment = None


def parse(raw, now):
    parser = HistoryParser(now)
    for start in range(0, len(raw), 65536):
        parser.feed(raw[start:start+65536])
        if len(parser.history) >= 24:
            break
    parser.close()
    if not parser.history:
        raise ValueError("Источник не передал списки за последние сутки")
    return sorted(parser.history.items())[-24:]


def history(place):
    import fcntl
    url = BASE+PLACES[place]
    # Храним один обезличенный набор на регион. Поисковые строки в этот кеш не попадают.
    with (CACHE/("places-"+place)).open("a+", encoding="utf-8") as file:
        fcntl.flock(file, fcntl.LOCK_EX)
        file.seek(0)
        try:
            item = json.load(file)
            if item["v"] == 1 and 0 <= time.time()-item["at"] < TTL and item["points"]:
                return item["points"], url
        except (ValueError, KeyError, TypeError):
            pass
        points = parse(get(url).decode("utf-8", "replace"), datetime.now(timezone.utc))
        file.seek(0)
        file.truncate()
        json.dump({"v": 1, "at": time.time(), "points": points}, file, ensure_ascii=False)
        return points, url


def current(place):
    points, url = history(place)
    date, last = points[-1]
    prev = points[-2][1] if len(points) > 1 else {}
    rows = []
    for key, (title, pos, posts) in last.items():
        rank = prev[key][1] if key in prev else None
        rows.append(dict(rank=pos, text=title, previous=rank, movement=rank-pos if rank else None,
                         posts=posts, date=date, url=search_url(title)))
    return rows, url


def tags(points):
    # Высокая позиция весит больше. Число публикаций и непрерывность пребывания неизвестны.
    scores, hours, names = defaultdict(int), defaultdict(set), {}
    for moment, row in points:
        for k, (title, pos, _) in row.items():
            if title.startswith("#"):
                scores[k] += 51-pos
                names[k] = title
                hours[k].add(moment[:13])
    return [dict(text=names[k], trendScore=scores[k], hours=len(hours[k]), url=search_url(names[k]))
            for k in sorted(scores, key=lambda x: (-scores[x], x))]


def compare_rows(left, right):
    # Положительная разница означает, что тема выше в первом из выбранных регионов.
    a, b = left[-1][1], right[-1][1]
    rows = []
    for key in a.keys() | b.keys():
        title = (a.get(key) or b[key])[0]
        first, second = a[key][1] if key in a else None, b[key][1] if key in b else None
        rows.append(dict(text=title, rankA=first, rankB=second, difference=second-first if first and second else None,
                         timeA=left[-1][0], timeB=right[-1][0], url=search_url(title)))
    return sorted(rows, key=lambda r: (r["difference"] is None, (r["rankA"] or 51)+(r["rankB"] or 51),
                                        r["rankA"] or 51, r["text"]))


def compare(place, other):
    if place == other:
        raise ValueError("Совпадают регионы")
    with ThreadPoolExecutor(max_workers=2) as pool:
        (a, a_url), (b, b_url) = pool.map(history, [place, other])
    return compare_rows(a, b), {place: a_url, other: b_url}


def target_key(points, q):
    if q == "top":
        last = points[-1][1]
        return min(last, key=lambda k: last[k][1])
    return normalized(q)


def related(points, q):
    # Сходство по времени появления в топе, а не по содержанию постов.
    key = target_key(points, q)
    intervals, titles = defaultdict(set), {}
    for moment, row in points:
        for k, (name, _, _) in row.items():
            intervals[k].add(moment)
            titles[k] = name
    if key not in intervals:
        return []
    main = intervals[key]
    result = []
    for k, times in intervals.items():
        common = len(main & times)
        if k != key and common:
            result.append(dict(text=titles[k], topic=titles[key], together=common, observed=len(main),
                               appearances=len(times), overlap=round(100*common/len(main | times), 2),
                               url=search_url(titles[k])))
    return sorted(result, key=lambda r: (-r["overlap"], -r["together"], r["text"]))[:100]
