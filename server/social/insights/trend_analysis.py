"""Расчёты на присланной выборке. Данные не отправляются внешним сервисам."""
from collections import Counter
from itertools import combinations

import regex

from analyze import clean, stem, _TAG, _STOP


def tag_pairs(items):
    counts, pairs = Counter(), Counter()
    clipped = 0
    for row in items:
        # Каждый документ вносит не более одного голоса за пару. Лимит защищает от огромных списков.
        tags = list(dict.fromkeys(_TAG.findall(clean(row["text"]))))
        if len(tags) > 24:
            clipped += 1
        tags = sorted(tags[:24])
        counts.update(tags)
        pairs.update(combinations(tags, 2))
    total = len(items)
    rows = []
    for (a, b), n in pairs.most_common(500):
        union = counts[a]+counts[b]-n
        rows.append(dict(text=a, partner=b, count=n, share=round(100*n/total, 2), overlap=round(100*n/union, 2)))
    return dict(items=rows, summary=dict(total=total, tags=len(counts), pairs=len(pairs), clipped=clipped))


def fingerprint(text):
    # Сравниваем названия по первым 20 словам, независимо от регистра, порядка и русских окончаний.
    clean_text = clean(text)
    tokens = regex.findall(r"[\p{L}\p{N}]+", clean_text)
    important = [t for t in tokens if t not in _STOP] or tokens
    return " ".join(sorted(stem(w[:64]) for w in important[:20]))[:300]


def topics(items):
    from rapidfuzz import fuzz, process
    anchors, groups = [], []
    covered = 0
    for index, row in enumerate(items, 1):
        key = fingerprint(row["text"])
        if not key:
            continue
        covered += 1
        # Один и тот же порог и проверка чисел не дают объединять разные выпуски и годы.
        hit = process.extractOne(key, anchors, scorer=fuzz.ratio,
                                 score_cutoff=87 if len(key) >= 9 else 100)
        if hit and regex.findall(r"\d+", hit[0]) == regex.findall(r"\d+", key):
            group = groups[hit[2]]
            group["indexes"].append(index)
            group["similarity"] = min(group["similarity"], hit[1])
            if not group["other"]:
                group["other"] = row["text"][:300]
        else:
            anchors.append(key)
            groups.append(dict(text=row["text"][:300], other="", similarity=100.0, indexes=[index]))
    matches = sorted((g for g in groups if len(g["indexes"]) > 1), key=lambda g: -len(g["indexes"]))
    result = [dict(text=g["text"], other=g["other"], count=len(g["indexes"]),
                   similarity=round(g["similarity"], 1), rowIds=", ".join(map(str, g["indexes"]))) for g in matches]
    return dict(items=result, summary=dict(total=len(items), compared=covered,
                groups=len(matches), grouped=sum(r["count"] for r in result)))


def engagement(items):
    total_views = total_actions = measured = 0
    rows = []
    for n, item in enumerate(items, 1):
        v, likes, comments = item["views"], item["likes"], item["comments"]
        rate = None
        if v:
            total_views += v
            total_actions += likes+comments
            measured += 1
            rate = round(100*(likes+comments)/v, 3)
        rows.append(dict(rank=0, text=item.get("text") or str(n), views=v, likes=likes, comments=comments,
                         engagement=rate, rowNumber=n))
    rows.sort(key=lambda i: (i["engagement"] is None, -(i["engagement"] or 0), -i["views"]))
    for n, row in enumerate(rows, 1):
        row["rank"] = n
    summary = dict(total=len(rows), measured=measured, totalViews=total_views)
    if total_views:
        summary["weightedER"] = round(100*total_actions/total_views, 3)
    return dict(items=rows, summary=summary)


def analyze(tool, body):
    return {"topicmatch": topics, "tagpairs": tag_pairs, "poststats": engagement}[tool](body["items"])
