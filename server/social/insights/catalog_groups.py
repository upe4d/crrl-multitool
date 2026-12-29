"""Публичные сообщества ВКонтакте и Одноклассников. Доступны только видимые записи и счётчики."""
from concurrent.futures import ThreadPoolExecutor
import re
from urllib.parse import urlsplit

from bs4 import BeautifulSoup
import requests

from catalog_http import NoPublicData, RemoteLimit, label, link, numeric, iso, public, read


VK_ID = r"[1-9][0-9]{0,9}"
OK_ID = r"(?:group/[1-9][0-9]{1,18}|[a-zA-Z0-9][a-zA-Z0-9._-]{0,69})"


def count_label(raw):
    """Для сравнения расшифровываем 1.2K и 7,9 млн, сохраняя исходную строку в карточке."""
    value = raw.lower().replace("\xa0"," ").strip()
    exact = re.fullmatch(r"([0-9]{1,3}(?:[, ]\d{3})+|[0-9]+)(?:\s+(?:followers?|подписчик\w*|участник\w*))?",value)
    if exact:
        return numeric(re.sub("[, ]", "", exact[1])), False
    short = re.fullmatch(r"(\d{1,6}(?:[.,]\d{1,3})?)\s*(k|m|тыс|млн)\.?",value)
    if short:
        return round(float(short[1].replace(",","."))*(1000 if short[2] in {"k","тыс"} else 1000000)), True
    return None, False


def vk_group(doc, gid):
    name = doc.select_one("a.wcommunity_name_link")
    if not name or not label(name):
        raise NoPublicData
    url = link(name.get("href"))
    if urlsplit(url).hostname not in {"vk.com","vk.ru"}:
        url = "https://vk.com/club"+gid
    total=label(doc.select_one(".wcommunity_subscribers"),75)
    followers,approx=count_label(total)
    rows=[]
    for node in doc.select(".post[data-post-id]")[:20]:
        key=node["data-post-id"]
        if not re.fullmatch("-"+gid+r"_\d+",key) or any(row["postKey"]==key for row in rows):
            continue
        stamp=node.select_one(".post_date [data-date]")
        like=node.select_one(".like_btn.like[data-count]")
        body=node.select_one(".wall_post_text")
        if body:
            for icon in body.select("img.emoji[alt]"):
                icon.replace_with(icon["alt"][:16])
            for br in body.select("br"):
                br.replace_with("\n")
        rows.append(dict(text=body.get_text("",strip=False).strip()[:4000] if body else "",
                         postKey=key,date=iso(stamp.get("data-date")) if stamp else "",
                         likes=numeric(like.get("data-count")) if like else None,
                         url="https://vk.com/wall"+key))
    return dict(text=label(name,160),groupId=gid,members=followers,memberLabel=total,
                rounded=approx,posts=len(rows),url=url),rows


def ok_counter(node,icon):
    symbol=node.select_one('svg[class*="'+icon+'"]')
    container=symbol.find_parent("li") if symbol else None
    if not container:
        return None
    value=label(container.select_one(".widget_count"))
    return numeric(re.sub(r"\s","",value))


def ok_group(doc):
    canonical = doc.select_one('meta[property="og:url"]')
    match = re.fullmatch(r"https://(?:www\.)?ok\.ru/group/([1-9]\d{1,18})/?",
                         canonical.get("content","") if canonical else "")
    if not match:
        raise NoPublicData
    name=label(doc.select_one("h1"),160)
    if not name:
        title=doc.select_one('meta[property="og:title"]')
        name=title.get("content","").split(" | ")[0][:160] if title else ""
    if not name:
        raise NoPublicData
    total=label(doc.select_one('a[href$="/members"] .nav_menu_tab-counter'),48)
    count,approx=count_label(total)
    rows=[]
    for node in doc.select(".feed-w")[:20]:
        anchor=node.select_one('a[href*="/topic/"]')
        if not anchor:
            continue
        path=urlsplit(anchor.get("href","")).path
        if not re.fullmatch(r"/"+OK_ID+r"/topic/\d{1,20}",path) or any(row["url"]=="https://ok.ru"+path for row in rows):
            continue
        feedback=label(node.select_one(".js-reactions"),70)
        likes=re.fullmatch(r"([0-9][0-9\s]*)(?:[A-Za-zА-Яа-яЁё]+)?",feedback)
        body=label(node.select_one(".media-text_cnt_tx"),4000) or label(node.select_one(".video-card_n"),350)
        # В выдаче время бывает относительным или без года. Не подставляем вымышленную точную дату.
        rows.append(dict(text=body,postKey=path.split("/")[-1],timeLabel=label(node.select_one(".feed-info-date time"),64),
                         likes=numeric(re.sub(r"\s","",likes[1])) if likes and not feedback.endswith(("K","M","тыс","млн")) else None,
                         comments=ok_counter(node,"comment"),reposts=ok_counter(node,"reshare"),
                         url="https://ok.ru"+path))
    return dict(text=name,groupId=match[1],members=count,memberLabel=total,rounded=approx,posts=len(rows),
                url="https://ok.ru/group/"+match[1]),rows


def load_group(network,key):
    if network=="vk" and re.fullmatch(VK_ID,key):
        raw=read("https://vk.com/widget_community.php",dict(gid=key,mode=2,wide=1,width=450,height=500))
        return vk_group(BeautifulSoup(raw,"html.parser"),key)
    if network=="ok" and re.fullmatch(OK_ID,key):
        raw=read("https://ok.ru/"+key,language="ru-RU,ru;q=0.9")
        return ok_group(BeautifulSoup(raw,"html.parser"))
    raise ValueError("Проверьте адрес группы")


def comparison(q,*,feed=False,term=''):
    keys=list(dict.fromkeys(q.split(",")))
    if not 2 <= len(keys) <= 4 or len(keys)!=len(q.split(",")):
        raise ValueError("Укажите от двух до четырёх разных групп")
    rows,sources,unavailable=[],{},[]
    with ThreadPoolExecutor(max_workers=2) as pool:
        tasks={key:pool.submit(load_group,*key.split(":",1)) for key in keys}
        for key,future in tasks.items():
            try:
                profile,posts=future.result()
            except (NoPublicData,ValueError,RemoteLimit,ConnectionError,requests.RequestException):
                unavailable.append(key)
                continue
            sources[key]=profile["url"]
            if feed:
                for entry in posts:
                    if term and term.casefold() not in entry['text'].casefold():
                        continue
                    rows.append(dict(text=entry["text"],author=profile["text"],target=key,
                                     date=entry.get("date",""),timeLabel=entry.get("timeLabel",""),
                                     likes=entry["likes"],comments=entry.get("comments"),
                                     reposts=entry.get("reposts"),url=entry["url"]))
                continue
            # Среднее на записи с видимым счётчиком. Скрытые реакции не заменяем нулями.
            likes=[post["likes"] for post in posts if post["likes"] is not None]
            rows.append(dict(network="VK" if key.startswith("vk:") else "ОК",target=key,
                             observed=len(likes),avgReactions=round(sum(likes)/len(likes),2) if likes else None,
                             **profile))
    if not sources:
        raise NoPublicData
    return dict(items=rows,sources=sources,unavailable=unavailable)


def fetch(tool,q,term=""):
    if tool in {"groupcompare","communityfeed"}:
        return comparison(q,feed=tool=="communityfeed",term=term)
    profile,posts=load_group(tool[:2],q)
    return public(posts if tool.endswith("posts") else [profile],profile["url"])
