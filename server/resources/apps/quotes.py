# Кэшируем только завершённые ответы провайдера.
import asyncio, json, os
from datetime import date, timedelta
from pathlib import Path
from openbb_yfinance.models.equity_historical import YFinanceEquityHistoricalFetcher as Feed

async def refresh():
    dest = Path('/var/lib/mt-quotes/prices.json')
    prices = json.loads(dest.read_text()) if dest.exists() else {}
    for symbol in ['AAPL','MSFT','NVDA','GOOGL','AMZN','META']:
        try:
            rows = await Feed.fetch_data(dict(symbol=symbol,start_date=str(date.today()-timedelta(days=14))),{})
            prev,last = sorted(rows,key=lambda x:x.date)[-2:]
            prices[symbol]=[str(last.date),last.close,100*(last.close/prev.close-1)]
            tmp = dest.with_suffix('.tmp')
            tmp.write_text(json.dumps(prices,allow_nan=False))
            os.replace(tmp,dest)
        except Exception as error:
            print(symbol,type(error).__name__,flush=True)
asyncio.run(refresh())
