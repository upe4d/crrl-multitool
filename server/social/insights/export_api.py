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
    if name=="comments" and tool in {"ttvideos","tttagrank","igvideos","ytvideos","videomix","redditday","redditsearch","redditsubs","poststats"}:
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
    if tool in {"crosscharts","xcompare"}:
        props["sources"] = {"type":"object","additionalProperties":{"type":"string","format":"uri"}}
    if tool in POST:
        props["summary"]={"type":"object","additionalProperties":{"type":"number"}}
        for name in ("topics","negativeTopics"):
            props[name]=array(obj({"text":{"type":"string"},"count":{"type":"integer"}}))
    if "country" in meta:
        props["country"]={"type":"string","enum":meta["country"]}
    if tool=="telegram":
        props.update({k:{"type":"integer","nullable":True} for k in ("before_id","next_before_id")})
    return {"description":meta["description"],**obj(props,"tool","q","fetchedAt","items")}


def request_schema(tool):
    text = {"type":"string","maxLength":4000}
    row = {"oneOf":[text,obj({"text":text},"text")]}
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
            parameter("country","Поиск приложений и отзывы (RU, US, DE, GB, KZ, по умолчанию RU), реклама (US, GB, DE, FR, по умолчанию US), xhistory и xrelated (регион, по умолчанию ALL), xcompare (второй регион). Коды городов чувствительны к регистру, см. catalog.json.",
                      {"type":"string","enum":sorted({v for m in GET.values() for v in m.get("country",[])})}),
            parameter("before_id","Telegram. Только посты старше заданного ID.",
                      {"type":"integer","minimum":1,"maximum":2147483647})]
    result = [ref("Result_"+k) for k in group]
    if not post:
        result.append(ref("Directory"))
    responses={"200":{"description":"Результат или справочник методов.",
                      "content":{"application/json":{"schema":{"oneOf":result}}}}}
    for code,desc in {400:"Параметры или JSON",405:"HTTP-метод",413:"Запрос больше 512 КиБ",
                      415:"Ожидается application/json",422:"Формат записей",429:"Лимит, см. Retry-After",
                      502:"Ошибка источника",503:"Обработчики заняты",504:"Таймаут"}.items():
        responses[str(code)]={"description":desc,"content":{"application/json":{"schema":ref("Error")}}}
    responses["429"]["headers"]={"Retry-After":{"schema":{"type":"integer"},"description":"Секунды до повторного запроса."}}
    op={"summary":"Анализ записей" if post else "Открытые данные",
        "operationId":"analyzeSocial" if post else "fetchSocial","parameters":params,"responses":responses,
        "description":"\n\n".join("**"+k+"** · "+v["platform"]+" · "+v["title"]+
                                  (". q = "+", ".join(v["choices"]) if "choices" in v else "") for k,v in group.items())}
    if post:
        op["requestBody"]={"required":True,"content":{"application/json":{
            "schema":{"anyOf":[request_schema(k) for k in group]},
            "examples":{k:{"summary":k,"value":m["sample"]} for k,m in group.items()}}}}
    return op


def spec():
    schemas = {"Error":obj({"error":{"type":"string"}},"error"),
               "Directory":obj({"tools":array({"type":"string"}),"postTools":array({"type":"string"}),
                                "total":{"type":"integer"},
                                **{key:{"type":"string","format":"uri"} for key in ("docs","catalog","openapi","postman","phpKit","alternatives")}}, "tools","postTools")}
    schemas.update({"Result_"+k:envelope(k,m) for k,m in CATALOG.items()})
    return {"openapi":"3.0.3","info":{"title":"Мультитул · Соцсети","version":"1.3.0",
            "description":"Без ключа. 30 запросов в минуту с одного IP. Кеш GET до 10 минут. POST без кеша, до 500 строк на массив и 512 КиБ на запрос. Для growth нужны items и previous. Подробные примеры в catalog.json."},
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
                 ROOT/"openapi.json", ROOT/"social.postman_collection.json"):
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
    aliases = {
        "X / Twitter": "твиттер икс", "YouTube": "ютуб ютюб", "TikTok": "тикток тик ток",
        "Telegram": "телеграм телега тг", "Instagram": "инстаграм инста", "Reddit": "реддит",
        "Авиабилеты": "билеты перелет рейсы iata", "Google": "гугл", "Сравнение": "аналитика",
    }
    for key, meta in CATALOG.items():
        url = "/social/#"+key
        if url in existing:
            continue
        platform = meta["platform"]
        title = meta["title"]
        if platform.casefold() not in title.casefold():
            title = platform+" · "+title
        words = ["соцсети", "api", "апи", key, aliases.get(platform, "")]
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
