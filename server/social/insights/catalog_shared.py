"""Общий кеш справочников и преобразование чисел из внешних таблиц."""
import fcntl
import math
from pathlib import Path
import re
import time

from catalog_http import SourceBusy, RemoteLimit


CACHE=Path("/var/cache/mt-social29")


def shared(key,ttl,load):
    """Имя задаётся кодом. Под блокировкой сохраняем только проверенную общую таблицу."""
    if not re.fullmatch(r"[a-z0-9-]{1,28}",key):
        raise ValueError("Раздел кеша")
    path=CACHE/("directory-v2-"+key)
    # Отдельная блокировка остаётся общей после атомарной замены файла данных.
    with path.with_suffix(".lock").open("a+b") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if path.is_file() and path.stat().st_mtime>time.time()-ttl:
            with path.open('rb') as current:
                data=current.read(4_000_001)
            if data and len(data)<=4_000_000:
                return data
        data=load()
        if not data or len(data)>4_000_000:
            raise SourceBusy
        temp=path.with_suffix(".tmp")
        try:
            temp.write_bytes(data)
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)
        return data


def pace_books():
    """Пауза между обращениями к Open Library, в том числе при переходе из поиска к изданиям."""
    with (CACHE/"openlibrary-clock").open("a+b") as lock:
        # Не копим очередь процессов при всплеске запросов.
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            raise RemoteLimit
        lock.seek(0)
        try:
            last=float(lock.read(32))
        except ValueError:
            last=0
        delay=last+1.05-time.monotonic()
        if 0<delay<=1.05:
            time.sleep(delay)
        lock.seek(0)
        lock.truncate()
        lock.write(str(time.monotonic()).encode("ascii"))


def number(v,scale=1):
    try:
        x=float(v)*scale
    except (ValueError,TypeError):
        return None
    return round(x,2) if math.isfinite(x) else None


def count(v):
    x=number(v)
    return int(x) if x is not None and x>=0 and x.is_integer() else None
