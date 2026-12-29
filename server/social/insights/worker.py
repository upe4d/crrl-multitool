"""Вход для команд с фиксированным набором аргументов. Текст анализа читаем через stdin."""
import json
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))

def main():
    tool, q, region = sys.argv[1:]
    if tool in {"sentiment","reviewstats","hashtags","growth","adstats"}:
        from analyze import analyze
        return analyze(tool,json.load(sys.stdin))
    from sources import fetch
    rows, source = fetch(tool,q,region)
    return {"items":rows,"source":source}

if __name__=="__main__":
    try:
        print(json.dumps(main(), ensure_ascii=False, allow_nan=False))
    except Exception as error:
        # Не журналируем тексты, поисковые запросы и ответы площадок.
        print(type(error).__name__,file=sys.stderr)
        sys.exit(3)
