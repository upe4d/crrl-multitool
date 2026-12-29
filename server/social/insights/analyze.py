"""Статистика по присланным строкам. Без внешних сетевых запросов и записи текстов."""
from collections import Counter, defaultdict
from functools import lru_cache
import unicodedata

import regex
import snowballstemmer

_TAG = regex.compile(r"(?<![\p{L}\p{N}_])#(?=[\p{L}\p{N}_]*\p{L})[\p{L}\p{M}\p{N}_]{1,100}(?![\p{L}\p{N}_])")
_WORD = regex.compile(r"[\p{L}\p{M}][\p{L}\p{M}\p{N}’-]{0,60}")
_LINK = regex.compile(r"(?i)\b(?:https?://|www\.)\S+")
_STEM = snowballstemmer.stemmer("russian")
_STOP = set("""это тот она его там тут нее здесь только уже просто чтобы все как очень или еще тоже для
них всегда наш ваш был были было что мне так они раз нет есть после меня при если все этот мой нас вас
потом теперь даже такое надо больше может где почему когда меня все будет каждый мой им это такой
который этого ему для себе мне так кто все уже надо как вообще только ведь без еще мои пока надо
the this that there these they are and for any you your with now have has had really very just was were
but about from not how does what can did would get more its here all then got now like some been when much""".split())


def norm(text):
    return unicodedata.normalize("NFC", text).casefold().replace("ё", "е")


def clean(text):
    return _LINK.sub(" ", norm(text))


@lru_cache(maxsize=6000)
def stem(word):
    return _STEM.stemWord(word) if regex.search(r"[а-я]", word) else word


def vocab(text):
    return set(map(stem, text.split()))


_POS = vocab("""хороший хорошо приятный отлично отличный классный класс прекрасно прекрасный превосходный
супер спасибо благодарю благодарность удобно удобный удобство быстрый быстро четко идеально идеальный
крутой круто красивый красиво шикарно великолепно шикарный нравится люблю полезный здорово интересно
понравилось радует рекомендую доволен довольна лучший качественный молодцы стабильно стабильный обожаю
восторг замечательно замечательный чудесный удачный отлично потрясающе кайф понятно надежно""")
_NEG = vocab("""плохо плохой ужас ужасный ужасно отвратительно отвратительный вылетает вылет краш
долго виснет зависает зависло тормозит лагает баг глючит глюк неудобно неудобный медленно разочарован
разочарование дорого дорогой раздражает реклама бесит ошибка сбой сломали сломался перестал слетает
проблема обман худший кошмар ужасный ненавижу недоволен бесполезный верните тормоза нестабильно
удалил сбрасывает пропали зависание торможение бред мусор сломалось отстой невозможно отказ жалоба""")
_VERBS = vocab("""работает загрузить загружается открывается приходит войти могу запускается сохраняется
входит подключается скачать отправляется грузит проходит исправили отвечает получается открывается""")
_NEGATE = {"не","нет","без","никогда","ни"}


@lru_cache(maxsize=1)
def english_model():
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    return SentimentIntensityAnalyzer()


def tone(text):
    # В русском отмечаем оценочные слова и короткое отрицание в пределах фразы.
    s = clean(text)
    if regex.search(r"[а-я]", s):
        value = 0
        for phrase in regex.split(r"[.!?;,\n]+|\b(?:но|однако|а)\b", s):
            words = _WORD.findall(phrase)
            for i, word in enumerate(words):
                k = stem(word)
                sign = int(k in _POS) - int(k in _NEG)
                if any(w in _NEGATE for w in words[max(0, i-2):i]):
                    sign = -1 if k in _VERBS else -sign
                value += sign
        score = value / (abs(value) + 1)
        model = "ru-rules"
    elif regex.search("[a-z]", s):
        score = english_model().polarity_scores(_LINK.sub(" ", text))["compound"]
        model = "vader"
    else:
        return "unknown", None, "unknown"
    return ("positive" if score >= 0.05 else "negative" if score <= -0.05 else "neutral"), round(score, 3), model


def themes(texts, limit=10):
    counts, forms = Counter(), defaultdict(Counter)
    for text in texts:
        terms = set()
        for word in _WORD.findall(clean(text)):
            if len(word)<3 or word in _STOP:
                continue
            key = stem(word)
            terms.add(key)
            forms[key][word] += 1
        counts.update(sorted(terms))
    return [{"text":forms[w].most_common(1)[0][0], "count":n} for w,n in counts.most_common(limit) if n>1]


def sentiment(items):
    texts = [row["text"] for row in items]
    data, seen, counts, complaints = [], set(), Counter(), []
    for i, text in enumerate(texts,1):
        category, score, model = tone(text)
        normal = " ".join(norm(text).split())
        duplicate = normal in seen
        question = "?" in text
        seen.add(normal)
        data.append(dict(id=i,text=text,tone=category,score=score,question=question,
                         duplicate=duplicate,model=model))
        counts[category] += 1
        if category=="negative":
            complaints.append(text)
    summary = {k:counts[k] for k in ("positive","neutral","negative","unknown")}
    summary.update(total=len(items), questions=sum(x["question"] for x in data),
                   duplicates=len(items)-len(seen))
    return dict(items=data,summary=summary,topics=themes(texts),negativeTopics=themes(complaints))


def reviews(items):
    ratings = Counter(x["rating"] for x in items)
    count = len(items)
    def row(rating):
        return dict(rating=rating,count=ratings[rating],share=round(100*ratings[rating]/count,2))
    low = [r["text"] for r in items if r["rating"]<=2]
    summary = dict(total=count,average=round(sum(x["rating"] for x in items)/count,2),
                   high=ratings[5]+ratings[4],low=len(low),neutral=ratings[3])
    return dict(items=[row(n) for n in range(5,0,-1)],summary=summary,
                topics=themes(x["text"] for x in items),negativeTopics=themes(low))


def hashtags(items):
    frequency, mentions = Counter(), Counter()
    tagged = 0
    for row in items:
        tags = _TAG.findall(_LINK.sub(" ",unicodedata.normalize("NFC",row["text"]).casefold()))
        frequency.update(tags)
        mentions.update(sorted(set(tags)))
        tagged += bool(tags)
    summary = dict(total=len(items),tagged=tagged,unique=len(frequency),occurrences=frequency.total())
    return dict(items=[dict(text=k,count=mentions[k],occurrences=frequency[k],
                            share=round(100*mentions[k]/len(items),2))
                       for k in sorted(frequency,key=lambda k:(-mentions[k],-frequency[k],k))[:500]],
                summary=summary)


def growth(previous, current):
    # За период считаем долю документов с термином. Повторы в одной строке не раздувают рост.
    def terms(records):
        counts = Counter()
        for row in records:
            text = clean(row["text"])
            tags = _TAG.findall(text)
            words = [w for w in _WORD.findall(_TAG.sub(" ",text)) if len(w)>=3 and w not in _STOP]
            counts.update(sorted(set(tags+words)))
        return counts
    before, after = terms(previous), terms(current)
    def row(k):
        a,b = before[k], after[k]
        p,q = 100*a/len(previous), 100*b/len(current)
        return dict(text=k,previous=a,current=b,beforeShare=round(p,2),share=round(q,2),
                    delta=round(q-p,2),new=a==0)
    data = [row(k) for k in before.keys() | after.keys()]
    data.sort(key=lambda i:(-i["delta"],-i["current"],i["text"]))
    summary = dict(previousTotal=len(previous),total=len(current),rising=sum(i["delta"]>0 for i in data),
                   falling=sum(i["delta"]<0 for i in data),added=sum(i["new"] for i in data),unique=len(data))
    # При большом словаре оставляем оба края рейтинга.
    if len(data)>500:
        data = data[:250]+data[-250:]
    return dict(items=data,summary=summary)


def adstats(items):
    counts, names = Counter(), {}
    for item in items:
        for field in ("advertiser","format","cta","status"):
            name = " ".join(item.get(field,"").split())
            if not name or name.casefold()=="unknown":
                continue
            key = field,name.casefold()
            counts[key] += 1
            names.setdefault(key,name)
    data = [dict(group=k[0],text=names[k],count=n,share=round(100*n/len(items),2))
            for k,n in counts.most_common()]
    data.sort(key=lambda row:row["group"])
    return dict(items=data,summary=dict(total=len(items),advertisers=sum(k[0]=="advertiser" for k in counts),
                formats=sum(k[0]=="format" for k in counts),calls=sum(k[0]=="cta" for k in counts)),
                topics=themes(x.get("text","") for x in items))


def analyze(tool, body):
    items = body["items"]
    if tool=="growth":
        return growth(body["previous"],items)
    return {"sentiment":sentiment, "reviewstats":reviews, "hashtags":hashtags, "adstats":adstats}[tool](items)
