"""Разовая сборка только локальных геоданных. Сетевая загрузка при запросе города не нужна."""
from pathlib import Path
import sqlite3
import sys
import unicodedata


def key(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().replace("ё", "е").split())


def build(target):
    import geonamescache
    import airportsdata
    # Временные индексы формируем до замены, действующую базу не перезаписываем.
    if target.exists():
        raise FileExistsError(target)
    db = sqlite3.connect(target)
    try:
        db.executescript("""
        CREATE TABLE city (id INTEGER PRIMARY KEY, title TEXT, country TEXT, lat REAL, lon REAL, tz TEXT, population INTEGER);
        CREATE TABLE alias (term TEXT, city_id INTEGER, PRIMARY KEY (term, city_id)) WITHOUT ROWID;
        CREATE TABLE airport (iata TEXT PRIMARY KEY, icao TEXT, title TEXT, city TEXT, country TEXT, lat REAL, lon REAL, tz TEXT, terms TEXT);
        CREATE INDEX by_lat ON airport(lat);
        """)
        data = geonamescache.GeonamesCache(min_city_population=15000).get_cities()
        for row in data.values():
            number = row['geonameid']
            db.execute("INSERT INTO city VALUES (?,?,?,?,?,?,?)", (
                number, row['name'], row['countrycode'], row['latitude'], row['longitude'],
                row['timezone'], row['population']))
            aliases = {key(t) for t in (row['alternatenames']+[row['name']]) if t and len(t) <= 100}
            db.executemany("INSERT INTO alias VALUES (?,?)", ((a, number) for a in sorted(aliases) if a))
        del data
        for code, row in airportsdata.load("IATA").items():
            terms = key(row['name'] + " " + row['city'])
            db.execute("INSERT INTO airport VALUES (?,?,?,?,?,?,?,?,?)", (
                code, row['icao'], row['name'], row['city'], row['country'], row['lat'],
                row['lon'], row['tz'], terms))
        db.commit()
        assert db.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
        print([db.execute("SELECT COUNT(*) FROM " + name).fetchone()[0] for name in ('city','alias','airport')])
    finally:
        db.close()


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('places.sqlite'))
