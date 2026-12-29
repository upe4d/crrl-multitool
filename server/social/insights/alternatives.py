"""Карта задач исходного каталога. Никаких запросов к платным сервисам при сборке."""
import json
import re
from urllib.parse import urlencode


# Выражение относится к названию после имени автора. Последнее правило забирает остаток.
TASKS = {
    "TikTok": [
        ("video|data-scarper", "Видео недели",
         "Ролики по темам с просмотрами, лайками и комментариями. В подборку входят десять видео.",
         "ttvideos tttagrank"),
        ("hashtag", "Хештеги",
         "Недельный чарт и частота тегов в популярных роликах. Пары тегов можно посчитать на своих текстах.",
         "tttags tttagrank tagpairs"),
        ("creator", "Авторы",
         "Рейтинги авторов и реакции на 100 просмотров. Доступны Россия, США и мировой топ.",
         "ttcreators ttengagement"),
        ("song|sound|music", "Музыка и звуки",
         "Какие треки выбирают для роликов и как меняется их популярность. В выдаче только статистика.",
         "ttsongs ttsounds"),
        (".*", "Общий обзор",
         "Лента рекомендаций, недельная подборка и сводка по авторам. Лента может содержать старые публикации.",
         "ttfeed ttvideos ttengagement"),
    ],
    "X / Twitter": [
        ("getdaytrends", "Хештеги и динамика",
         "Считаем баллы по месту тега в каждом срезе. Методика отличается от GetDayTrends.",
         "xtags xhistory xrelated"),
        ("united-states", "Города США",
         "Сравните город со страной или с другим городом. Выбор зависит от наличия городских рейтингов.",
         "xcompare:US-new-york:US xtrends:US xday:US"),
        (".*", "Темы по регионам",
         "Топ-50, перемещения за сутки и темы, которые появлялись вместе. Время срезов приблизительное.",
         "xtrends xday xhistory xcompare xrelated"),
    ],
    "YouTube": [
        ("gaming", "Игры",
         "Недельная подборка ContentScout по теме игр. В форме уже выбрана нужная категория.",
         "ytvideos:gaming"),
        ("movies", "Трейлеры",
         "Сравниваем скорость роста просмотров у недавних публикаций канала Rotten Tomatoes Trailers.",
         "yttrailers"),
        ("music", "Музыкальные клипы",
         "Рейтинг Kworb по числу просмотров за сутки. Можно сравнить страны, где популярен клип.",
         "ytchart ytcountries"),
        ("shorts", "Shorts",
         "Короткие ролики, их теги и рост каналов по данным ChartsList. Выберите страну или весь мир.",
         "ytshorts ytshorttags ytrising"),
        ("video-scrapper", "Видео канала",
         "Свежие публикации канала из RSS. Метод выдаёт ссылки и просмотры, без скачивания файлов.",
         "channel"),
        (".*", "Популярные видео",
         "Сравните региональный рейтинг, суточный прирост и подборки по темам. Списки составляют разные источники.",
         "ytregional ytdaily ytvideos"),
    ],
    "Google": [
        ("realtime", "Растущие запросы",
         "Открытая лента Google Trends по странам и новости к каждой теме. Объём запросов примерный.",
         "googletrends googlestories"),
        (".*", "Изменение интереса",
         "Архив за 48 часов по США. Можно найти растущие темы в топе. Истории по произвольной фразе нет.",
         "googlehistory:rising googletrends"),
    ],
    "Reddit": [
        ("searcher", "Поиск постов",
         "Ищем в заголовках и названиях сообществ за семь дней. Выборка ограничена дневными топами r/all.",
         "redditsearch"),
        (".*", "Посты и сообщества",
         "Архив по дням с 2020 года, активные сообщества и недавние обсуждения. Глубина зависит от источника.",
         "redditday redditsubs reddittop"),
    ],
    "Несколько площадок": [
        ("6-in-1", "Обзор площадок",
         "Отдельные подборки по трём видеоплощадкам и по стране. Для каждой сохраняем её собственный рейтинг.",
         "videomix crosscharts"),
        ("analyzer", "Вовлечённость публикаций",
         "Сравните ролики или вставьте свои показатели. Для расчёта нужны просмотры, лайки и комментарии.",
         "videomix poststats tagpairs"),
        ("soctrend", "Рост тем",
         "Изучите обсуждения в X и ролики TikTok. Для сравнения периодов передайте два набора текстов.",
         "xday ttvideos growth topicmatch"),
    ],
    "Truth Social": [
        (".*", "Теги и публикации",
         "Источник не возвращает публичный рейтинг с нашего сервера. Для этой группы внутреннего метода пока нет.",
         ""),
    ],
    "Авиабилеты": [
        ("flight-price-trends", "Цены по датам",
         "Календарь на маршрутах Ryanair и помесячная динамика Авиасейлс. Итоговую цену проверьте у продавца.",
         "flightdays flightyear flightoffers"),
    ],
}


def example(preset, catalog, base):
    key, *overrides = preset.split(":")
    meta = catalog[key]
    params = {"tool": key}
    data = {"tool": key, "method": meta["method"], "title": meta["title"]}
    if meta["method"] == "POST":
        data["body"] = meta["sample"]
    else:
        params["q"] = overrides[0] if overrides else meta["sample"]
        if "choices" in meta and params["q"] not in meta["choices"]:
            raise ValueError("Недопустимый пример "+preset)
        if "country" in meta:
            params["country"] = overrides[1] if len(overrides) > 1 else meta["country"][0]
            if params["country"] not in meta["country"]:
                raise ValueError("Неизвестный регион "+preset)
    return {**data, "url": base+"?"+urlencode(params)}


def build(references, catalog, base):
    slugs = json.loads(references.read_text("utf-8"))
    seen = set()
    groups = []
    if set(slugs) != set(TASKS):
        raise ValueError("Изменился набор площадок в references.json")
    for group, actors in slugs.items():
        pending = list(actors)
        tasks = []
        for pattern, title, scope, keys in TASKS[group]:
            matched = [slug for slug in pending if re.search(pattern, slug.split("/", 1)[1])]
            if not matched or len(set(matched)) != len(matched) or seen.intersection(matched):
                raise ValueError("Пустая задача или повтор позиции в группе "+group)
            seen.update(matched)
            pending = [s for s in pending if s not in seen]
            tasks.append(dict(title=title, scope=scope, actors=matched, coverage="partial" if keys else "unavailable",
                              examples=[example(k, catalog, base) for k in keys.split()]))
        if pending:
            raise ValueError("Не разобраны позиции "+str(pending))
        groups.append(dict(name=group, count=len(actors), tasks=tasks))
    return dict(source="https://github.com/cporter202/social-media-scraping-apis",
                actorBase="https://apify.com/", asOf="2026-12-29", count=len(seen), groups=groups)
