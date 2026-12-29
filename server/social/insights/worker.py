"""Вход для команд с фиксированным набором аргументов. Текст анализа читаем через stdin."""
import json
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))

def main():
    tool, q, region = sys.argv[1:4]
    if tool in {"captiontext", "posthours", "domains", "pricestats"}:
        from catalog_analysis import analyze
        try:
            return analyze(tool, json.load(sys.stdin))
        except (ValueError,TypeError,OverflowError):
            sys.exit(6)
    if len(sys.argv)==5:
        from requests.exceptions import Timeout
        from catalog_tools import fetch
        from catalog_http import RemoteLimit, NoPublicData, SourceBusy
        try:
            return fetch(tool,q,region,json.loads(sys.argv[4]))
        except RemoteLimit:
            sys.exit(4)
        except NoPublicData:
            sys.exit(7)
        except (SourceBusy,Timeout):
            sys.exit(8)
    if tool in {"sentiment","reviewstats","hashtags","growth","adstats"}:
        from analyze import analyze
        return analyze(tool,json.load(sys.stdin))
    if tool in {"tagpairs", "topicmatch", "poststats"}:
        from trend_analysis import analyze
        return analyze(tool, json.load(sys.stdin))
    # Разрешаем только известные адаптеры. Значения из запроса не используются как пути.
    if tool in {"ttvideos", "tttagrank", "ttengagement", "igvideos", "ytvideos", "videomix",
                "ytshorts", "ytshorttags", "ytrising", "ytdaily", "yttrailers"}:
        from trend_media import fetch
        rows, source = fetch(tool, q)
    elif tool in {"redditday", "redditsearch", "redditsubs"}:
        from trend_reddit import fetch
        rows, source = fetch(tool, q)
    elif tool in {"flightyear", "flightdays", "flightoffers"}:
        from trend_flights import fetch
        rows, source = fetch(tool, q)
    else:
        if tool in {"xday", "xhistory", "xtags", "xcompare", "xrelated", "googlehistory", "googlestories", "crosscharts"}:
            from trend_public import fetch
        else:
            from sources import fetch
        rows, source = fetch(tool, q, region)
    if isinstance(source, dict):
        return {"items": rows, "sources": source}
    return {"items": rows, "source": source}

if __name__=="__main__":
    try:
        print(json.dumps(main(), ensure_ascii=False, allow_nan=False))
    except Exception as error:
        # Не журналируем тексты, поисковые запросы и ответы площадок.
        print(type(error).__name__,file=sys.stderr)
        sys.exit(3)
