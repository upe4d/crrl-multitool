"""Общие операции для адаптеров. URL создают обработчики, посетитель передаёт только параметры."""
import html
import json
import re
import time
from urllib.parse import urlsplit
from datetime import datetime, timezone

import requests
from bs4 import BeautifulSoup


class SourceBusy(Exception):
    """Публичный поиск временно недоступен. Допустимо показать недавнюю копию с датой."""


class NoPublicData(Exception):
    """Площадка не показывает эту страницу без входа или запись отсутствует."""


class RemoteLimit(Exception):
    """Площадка просит сделать паузу."""


def _request(url, params, limit, timeout, language):
    headers = {"User-Agent": "MultitoolSocial/1.6 (https://tools.crrl.ru/social/)",
               "Accept-Language": language}
    with requests.get(url, params=params, headers=headers, allow_redirects=False,
                      timeout=(3, timeout), stream=True) as response:
        if response.status_code == 429 or (response.status_code == 403 and response.headers.get("X-RateLimit-Remaining")=="0"):
            raise RemoteLimit
        if response.status_code != 200:
            raise ConnectionError(response.status_code)
        data = bytearray()
        for part in response.iter_content(65536):
            if len(data) + len(part) > limit:
                raise ValueError("Слишком большой ответ")
            data.extend(part)
        return bytes(data)


def read(url, params=None, *, limit=4_000_000, timeout=7, language="en-US,en;q=0.8"):
    # Единственный повтор короткого сбоя GET. Нельзя повторять блокировку или исчерпанную квоту.
    start=time.monotonic()
    try:
        return _request(url, params, limit, timeout, language)
    except (requests.Timeout,requests.ConnectionError,requests.exceptions.ChunkedEncodingError):
        if time.monotonic()-start>4:
            raise
    except ConnectionError as error:
        if error.args[0] not in {500,502,503,504} or time.monotonic()-start>4:
            raise
    time.sleep(0.35)
    return _request(url,params,limit,min(timeout,6),language)


def payload(url, *, _timeout=7, **params):
    return json.loads(read(url, params, timeout=_timeout))


def wiki_search(url, **params):
    # MediaWiki иногда возвращает HTTP 200 с признаком перегрузки внутри JSON.
    started=time.monotonic()
    for attempt in range(2):
        data=payload(url, **params)
        error=data.get("error",{})
        if not error:
            return data
        code=error.get("code")
        if code in {"ratelimited","readonly-lagged"}:
            raise RemoteLimit
        if code not in {"cirrussearch-too-busy-error","cirrussearch-backend-error","maxlag","timeout"}:
            raise ValueError("Ошибка поиска MediaWiki")
        if attempt or code=="maxlag" or time.monotonic()-started>3:
            break
        time.sleep(2)
    raise SourceBusy


def page(url, **params):
    return BeautifulSoup(read(url, params).decode("utf8", "replace"), "html.parser")


def label(node, size=3600):
    return node.get_text(" ", strip=True)[:size] if node else ""


def plain(value, size=900):
    text = html.unescape(re.sub(r"<[^>]{0,800}>", " ", str(value or "")[:16000]))
    return " ".join(text.split())[:size]


def link(value):
    """Ссылки из ответа показываем как данные, по ним сервер не переходит."""
    if not isinstance(value, str) or len(value) > 2048 or re.search(r"[\s\\\x00-\x1f]", value):
        return ""
    try:
        root = urlsplit(value)
        if root.scheme == 'https' and root.hostname and not root.username and not root.password:
            return value
    except ValueError:
        pass
    return ""


def images(*urls):
    return list(dict.fromkeys(u for u in urls if link(u)))[:10]


def numeric(value):
    return int(value) if re.fullmatch(r"[0-9]{1,15}", str(value)) else None


def iso(stamp):
    return datetime.fromtimestamp(int(stamp), timezone.utc).isoformat() if numeric(stamp) else ""


def public(items, source, **other):
    return {"items": items, "source": source, **other}
