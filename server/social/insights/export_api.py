"""Формирует OpenAPI и коллекцию Postman из того же каталога, который читает интерфейс."""
from pathlib import Path
import alternatives
import argparse
import json
from urllib.parse import urlencode
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[3] / "api/v1/social"
BASE = "https://tools.crrl.ru"
PATH = "/api/v1/social/"
CATALOG = json.loads((ROOT / "catalog.json").read_text("utf-8"))
GET = {k:v for k,v in CATALOG.items() if v["method"]=="GET"}
POST = {k:v for k,v in CATALOG.items() if v["method"]=="POST"}


def write(name, data):
    (ROOT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n",encoding="utf-8",newline="\n")


def ref(name):
    return {"$ref":"#/components/schemas/"+name}


def obj(fields, *required):
    result = {"type":"object","properties":fields}
    if required:
        result["required"] = list(required)
    return result


def array(spec):
    return {"type":"array","items":spec}


def field(name, tool):
    if name=="images":
        return array({"type":"string","format":"uri"})
    kind = "string"
    if name in "rank views_count posts accounts likes replies reposts videos followers avgViews avgLikes avgComments avgShares daily streams streamChange weekStreams countries stars movement previous current depth rating helpful count occurrences id".split():
        kind = "integer"
    if name in "dailyViews viewsPerHour sourceRank appearances peak latestRank maxPosts trendScore queriesMin fourHoursAgo position rowNumber rankA rankB difference together observed".split():
        kind = "integer"
    if name in "photos linkCount medianViews lengthSec saves sampleSize following interactions forks files downloads contributions words metascore recommendations tracks year showId season episode minutes cityId startMs endMs totalViews".split():
        kind = "integer"
    if name in {"members","onlineMembers","talking","uptimeSec","dislikes"}:
        kind = "integer"
    if name in ("installs voteCount widthPx heightPx editions pages observations stores listingCount newListings "
                "paidMembers totalMembers").split() or (name=="comments" and tool in {"okposts","communityfeed"}):
        kind = "integer"
    if name in ("avgReactions ratingPct amount regularUsd discountPct askingUsd daysMarket rentUsd priorRentUsd "
                "minPrice medianPrice maxPrice").split():
        kind = "number"
    if name in ("awayScore homeScore games wins losses otl points prepMin cookMin totalMin nominal "
                "forecastPoints vehicleTypeId makeId modelId").split():
        kind = "integer"
    if name in ("baseAmount rate converted nominalRub unitRub temperature windMps humidityPct cloudPct "
                "rainMm coldest warmest windMax").split():
        kind = "number"
    if name in {"live","online","rounded","discount","pinned"}:
        kind = "boolean"
    if name in {"filmRating","fanRate","distanceKm","playHours","lat","lon"}:
        kind = "number"
    if name=="ratings" and tool in {"ytplaylist","ytchanneltop"}:
        kind = "integer"
    if name=="comments" and tool in {"bilivideo","bilipopular","snapspotlight","ttinfo","igposts","ttvideos","tttagrank","igvideos","ytvideos","videomix","redditday","redditsearch","redditsubs","poststats"}:
        kind = "integer"
    if name in "engagement shareRate price changePct similarity overlap score share beforeShare delta hours seconds".split():
        kind = "number"
    if name in "answered views_approximate question duplicate new".split():
        kind = "boolean"
    if name=="views" and tool!="telegram":
        kind = "integer"
    if name=="votes" and tool=="hn":
        kind = "integer"
    if name=="seconds" and tool!="subtitles":
        return {"description":"Длительность в секундах, пустая строка при отсутствии данных."}
    if (name=="replies" and tool=="comments") or (name=="views" and tool=="channel"):
        return {"description":"Значение от источника. Возможна числовая строка."}
    if tool=="ttcreators" and (name.startswith("avg") or name=="followers") or tool=="ttsounds" and name=="videos":
        kind = "string"
    if tool=="redditlinks" and name=="date":
        kind = "string"
    return {"type":kind,"nullable":True}


def envelope(tool, meta):
    fields = {k:field(k,tool) for k in meta["fields"]}
    props = {"tool":{"type":"string","enum":[tool]},"q":{"type":"string","nullable":True},
             "fetchedAt":{"type":"string","format":"date-time"},"items":array(obj(fields)),
             "source":{"type":"string","format":"uri"}}
    if tool=="mastotags":
        props["exactOnly"]={"type":"boolean","description":"Доступен точный тег без похожих вариантов."}
    if tool in {"wikinear","wikisearch","mastotags","ytchannels","ytsearch"}:
        props["stale"]={"type":"boolean","description":"При временном сбое выдана копия за последний час. Исходное время в fetchedAt."}
    if tool in {"groupcompare","communityfeed","fbpages","tgfeed","tgchannels","igprofiles","ttcompare"}:
        props["unavailable"] = array({"type":"string"})
    if "kind" in meta:
        props["kind"]={"type":"string","enum":meta["kind"]}
    if "term" in meta:
        props["term"]={"type":"string","maxLength":90}
    if tool in {"groupcompare","communityfeed","crosscharts","xcompare","fbpages","tgfeed","tgchannels","igprofiles","ttcompare"}:
        props["sources"] = {"type":"object","additionalProperties":{"type":"string","format":"uri"}}
    if tool in POST and tool not in {"posthours","domains","captiontext","pricestats"}:
        props["summary"]={"type":"object","additionalProperties":{"type":"number"}}
        for name in ("topics","negativeTopics"):
            props[name]=array(obj({"text":{"type":"string"},"count":{"type":"integer"}}))
    if "country" in meta:
        props["country"]={"type":"string","enum":meta["country"]}
    if tool in {"telegram","tgsearch"}:
        props.update({k:{"type":"integer","nullable":True} for k in ("before_id","next_before_id")})
    return {"description":meta["description"],**obj(props,"tool","q","fetchedAt","items")}


def request_schema(tool):
    text = {"type":"string","maxLength":4000}
    row = {"oneOf":[text,obj({"text":text},"text")]}
    if tool=="captiontext":
        return {"title":tool,**obj({"format":{"type":"string","enum":["srt","vtt"]},
                "text":{"type":"string","minLength":1,"description":"Субтитры с таймкодами, до 5000 реплик."}},"format","text")}
    if tool=="pricestats":
        row=obj({"barcode":{"type":"string","pattern":"^[0-9]{4,24}$"},
                 "currency":{"type":"string","pattern":"^[A-Z]{3}$"},
                 "amount":{"type":"number","minimum":0,"maximum":1000000000},
                 "countryCode":{"type":"string","pattern":"^(?:[A-Z]{2})?$","nullable":True}},
                "barcode","currency","amount")
    if tool=="posthours":
        views={"type":"integer","minimum":0,"maximum":10**12,"nullable":True}
        row=obj({"date":{"type":"string","description":"ISO 8601 с часовым поясом, например 2026-03-05T07:21:00Z"},
                 "views":views,"views_count":views},"date")
    if tool=="poststats":
        fields = {k:{"type":"integer","minimum":0,"maximum":10**12} for k in ("views","likes","comments")}
        row = obj({**fields,"text":text}, *fields)
    if tool=="reviewstats":
        row = obj({"rating":{"type":"integer","minimum":1,"maximum":5},"text":text},"rating")
    if tool=="adstats":
        row = obj({"text":text,**{k:{"type":"string","maxLength":256} for k in ("advertiser","cta","status","format")}})
        row["anyOf"] = [{"required":[k]} for k in ("advertiser","cta","status","format")]
    rows = {**array(row),"minItems":1,"maxItems":500}
    fields = {"items":rows}
    if tool=="growth":
        fields["previous"] = rows
    return {"title":tool,**obj(fields,*fields)}


def parameter(name, desc, schema, required=False, **kw):
    return {"in":"query","name":name,"required":required,"description":desc,"schema":schema,**kw}


def operation(post):
    group = POST if post else GET
    params = [parameter("tool","Метод. Без параметров GET возвращает список методов.",
                        {"type":"string","enum":list(group)},post)]
    if not post:
        params += [
            parameter("q","Идентификатор, ключевые слова, страна, период или all. Формат зависит от tool, см. catalog.json.",
                      {"type":"string"},examples={k:{"summary":k,"value":m["sample"]} for k,m in group.items()}),
            parameter("country","Регион поиска, магазина или рейтинга. Для xcompare это второй регион. Допустимые значения по методам и первый регион по умолчанию указаны в catalog.json.",
                      {"type":"string","enum":sorted({v for m in GET.values() for v in m.get("country",[])})}),
            parameter("kind","Тема конференции, категория места, система вакансий или язык. Допустимые значения зависят от метода.",
                      {"type":"string","enum":sorted({v for m in GET.values() for v in m.get("kind",[])})},
                      examples={k:{"summary":k,"value":m["kind"][0]} for k,m in GET.items() if "kind" in m}),
            parameter("term","Поисковая фраза. Обязательна для tgsearch, необязательна для tgfeed, communityfeed, pressfeed, pinterest, pinboards и pinfeed.",
                      {"type":"string","maxLength":90},example="bot"),
            parameter("before_id","telegram и tgsearch. Только посты старше заданного ID.",
                      {"type":"integer","minimum":1,"maximum":2147483647})]
    result = [ref("Result_"+k) for k in group]
    if not post:
        result.append(ref("Directory"))
    responses={"200":{"description":"Результат или справочник методов.",
                      "content":{"application/json":{"schema":{"oneOf":result}}}}}
    for code,desc in {400:"Параметры или JSON",405:"HTTP-метод",413:"Запрос больше 512 КиБ",
                      415:"Ожидается application/json",422:"Неверные записи или нет публичных данных для выбранного объекта",429:"Лимит, см. Retry-After",
                      502:"Ошибка источника",503:"Обработчики или источник заняты",504:"Таймаут"}.items():
        responses[str(code)]={"description":desc,"content":{"application/json":{"schema":ref("Error")}}}
    responses["429"]["headers"]={"Retry-After":{"schema":{"type":"integer"},"description":"Секунды до повторного запроса."}}
    op={"summary":"Анализ записей" if post else "Открытые данные",
        "operationId":"analyzeSocial" if post else "fetchSocial","parameters":params,"responses":responses,
        "description":"\n\n".join("**"+k+"** · "+v["platform"]+" · "+v["title"]+
                                  (". q = "+", ".join(v["choices"]) if "choices" in v else "")+
                                  (". kind = "+", ".join(v["kind"]) if "kind" in v else "")+
                                  (". term "+("необязателен" if v.get("optionalTerm") else "обязателен") if "term" in v else "")
                                  for k,v in group.items())}
    if post:
        op["requestBody"]={"required":True,"content":{"application/json":{
            "schema":{"anyOf":[request_schema(k) for k in group]},
            "examples":{k:{"summary":k,"value":m["sample"]} for k,m in group.items()}}}}
    return op


def spec():
    schemas = {"Error":obj({"error":{"type":"string"},"field":{"type":"string"},
                            "hint":{"type":"string"},"example":{"type":"string"}},"error"),
               "Directory":obj({"tools":array({"type":"string"}),"postTools":array({"type":"string"}),
                                "total":{"type":"integer"},
                                **{key:{"type":"string","format":"uri"} for key in ("docs","catalog","openapi","postman","phpKit","alternatives","directory")}}, "tools","postTools")}
    schemas.update({"Result_"+k:envelope(k,m) for k,m in CATALOG.items()})
    return {"openapi":"3.0.3","info":{"title":"Мультитул · Соцсети","version":"1.6.0",
            "description":"Без ключа. 30 запросов в минуту с одного IP. Кеш GET до 10 минут. POST без кеша, до 500 строк на массив и 512 КиБ на запрос. Для growth нужны items и previous, для captiontext передайте format и text. Отдельные источники имеют собственный лимит. Параметры каждого метода в catalog.json."},
            "servers":[{"url":BASE}],"externalDocs":{"url":BASE+"/social/#api"},
            "paths":{PATH:{"get":operation(False),"post":operation(True)}},"components":{"schemas":schemas}}


def collection():
    folders = {}
    for key,m in CATALOG.items():
        params = {"tool":key}
        if key in GET:
            params["q"] = m["sample"]
            if "country" in m:
                params["country"] = m["country"][0]
            if m.get("term"):
                params["term"] = m["term"]
            if m.get("kind"):
                params["kind"] = m["kind"][0]
        request = {"method":m["method"],"description":m["description"],"header":[],
                   "url":{"raw":"{{baseUrl}}"+PATH+"?"+urlencode(params),"host":["{{baseUrl}}"],
                          "path":["api","v1","social",""],"query":[{"key":k,"value":v} for k,v in params.items()]}}
        if key in POST:
            request["header"].append({"key":"Content-Type","value":"application/json"})
            request["body"]={"mode":"raw","raw":json.dumps(m["sample"],ensure_ascii=False,indent=2),
                             "options":{"raw":{"language":"json"}}}
        folders.setdefault(m["platform"] if key in GET else "Анализ",[]).append(
            {"name":m["title"]+" · "+key,"request":request})
    return {"info":{"name":"Мультитул · Соцсети",
                    "schema":"https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
                    "description":"Выберите запрос в папке. Лимит сервиса 30 запросов в минуту."},
            "variable":[{"key":"baseUrl","value":BASE,"type":"string"}],
            "item":[{"name":k,"item":v} for k,v in folders.items()]}


def write_php_kit():
    # Только публичный клиент, документация и примеры. Код обработчиков и окружение сервера не копируются.
    source = Path(__file__).resolve().parent
    intro = (source.parent / "README.md").read_text(encoding="utf-8").split("## Развёртывание", 1)[0]
    intro = intro.replace("../../api/v1/social/", "").replace("](insights/", "](")
    intro = intro.replace("[Скачать комплект PHP](multitool-social-php.zip)", "[Обновить комплект PHP]("+BASE+PATH+"multitool-social-php.zip)")
    files = {"README.md": intro.rstrip()+"\n"}
    for path in (source/"Client.php", source/"example.php", ROOT/"catalog.json", ROOT/"alternatives.json",
                 ROOT/"directory.json", ROOT/"openapi.json", ROOT/"social.postman_collection.json"):
        files[path.name] = path.read_text(encoding="utf-8")
    # Фиксированная дата версии и порядок записей позволяют повторить сборку архива.
    with ZipFile(ROOT/"multitool-social-php.zip", "w") as archive:
        for name, content in files.items():
            entry = ZipInfo(name, date_time=(2026, 12, 29, 0, 0, 0))
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, content.encode("utf-8"), compress_type=ZIP_DEFLATED, compresslevel=9)


def update_search():
    """В индексе заменяем только созданные здесь записи. Карточки других разделов сохраняем."""
    search = ROOT.parents[2] / "pwa/search-tools.json"
    previous = search.read_bytes()
    entries = json.loads(previous)
    if not isinstance(entries, list):
        raise ValueError("Ожидался список инструментов")
    entries = [e for e in entries if e.get("source") != "multitool-social"]
    existing = {row["url"] for row in entries}
    for key, meta in CATALOG.items():
        url = "/social/#"+key
        if url in existing:
            continue
        platform = meta["platform"]
        title = meta["title"]
        if platform.casefold() not in title.casefold():
            title = platform+" · "+title
        words = ["соцсети", "api", "апи", key, meta.get("aliases", "")]
        if key=="xcompare":
            words += ["город города сравнить города Москва Петербург Нью-Йорк регионы"]
        if key=="xrelated":
            words += ["совпадения темы рядом топ"]
        if key in {"ytshorts","ytshorttags","ytrising"}:
            words += ["шортс", "shorts"]
        if key in {"ttvideos","igvideos","ytvideos","videomix","tttagrank"}:
            words += ["ролики", "видео"]
        entries.append(dict(title=title, description=meta["description"], url=url,
                            keywords=" ".join(words).strip(), source="multitool-social"))
    if "/social/#directory" not in existing:
        entries.append(dict(title="Соцсети · Карта задач", url="/social/#directory",
                            description="Сопоставление каталога с инструментами Мультитула и примерами API.",
                            keywords="соцсети каталог аналоги apify github social api",source="multitool-social"))
    content = json.dumps(entries, ensure_ascii=False, indent=2)+"\n"
    if b"\r\n" in previous:
        content = content.replace("\n", "\r\n")
    search.write_bytes(content.encode("utf-8"))


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search", action="store_true", help="Обновить общий поиск сайта")
    args = parser.parse_args()
    write("alternatives.json", alternatives.build(ROOT.parents[2]/"social/references.json", CATALOG, BASE+PATH))
    write("openapi.json",spec())
    write("social.postman_collection.json",collection())
    write_php_kit()
    if args.search:
        update_search()
