"""Проверки на искусственных данных без отправки текста наружу."""
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import analyze
import sources


class Analysis(unittest.TestCase):
    def run_sample(self, key, texts):
        return analyze.analyze(key,{"items":[{"text":t} for t in texts]})

    def test_tones(self):
        texts = ["Отлично", "Не работает", "Проблема с оплатой?", "не рекомендую", "good", "bad", "123", "  ОТЛИЧНО "]
        result = self.run_sample("sentiment", texts)
        self.assertEqual([x["tone"] for x in result["items"]],
                         ["positive","negative","negative","negative","positive","negative","unknown","positive"])
        self.assertEqual(result["summary"]["duplicates"],1)
        self.assertEqual(result["summary"]["questions"],1)

    def test_repeated_hashtag_is_a_single_document(self):
        result = self.run_sample("hashtags",["#Тест #тест #Интерфейс #123","https://example.test/a#тест #ТЕСТ"])
        self.assertEqual(result["items"][0],dict(text="#тест",count=2,occurrences=3,share=100))
        self.assertEqual(result["summary"]["unique"],2)

    def test_no_tags(self):
        self.assertEqual(self.run_sample("hashtags",["Обычный текст"])["items"],[])

    def test_rating(self):
        rows = [dict(text="Ошибка оплаты",rating=1),dict(text="Ошибка запуска",rating=2),dict(text="Хорошо",rating=5)]
        r = analyze.reviews(rows)
        self.assertEqual(r["summary"]["average"],2.67)
        self.assertEqual(r["summary"]["low"],2)
        self.assertEqual(sum(row["count"] for row in r["items"]),3)
        self.assertEqual(r["negativeTopics"][0]["count"],2)

    def test_terms_are_normalized_by_sample_size(self):
        r = analyze.growth([dict(text="#тест"),dict(text="#новое")],[dict(text="#Тест #тест")])
        self.assertEqual([(i["text"],i["delta"]) for i in r["items"]],[("#тест",50),("#новое",-50)])

    def test_missing_ctas_are_not_counted(self):
        r = analyze.adstats([dict(advertiser="Brand",format="image",status="unknown"),
                             dict(advertiser="brand",cta="Получить")])
        self.assertEqual(r["summary"]["advertisers"],1)
        self.assertEqual(next(i["share"] for i in r["items"] if i["group"]=="cta"),50)
        self.assertFalse(any(i["group"]=="status" for i in r["items"]))


class Sources(unittest.TestCase):
    @patch("sources.read_url",side_effect=[ConnectionError(502),b"OK"])
    def test_transient_error(self,read):
        self.assertEqual(sources.get("https://example.test"),b"OK")
        self.assertEqual(read.call_count,2)

    @patch("sources.read_url",side_effect=ConnectionError(429))
    def test_no_retries_on_rate_limit(self,read):
        with self.assertRaises(ConnectionError):
            sources.get("https://example.test")
        self.assertEqual(read.call_count,1)

    @patch("sources.get")
    def test_tag_dates_are_utc(self,get):
        get.return_value=json.dumps({"name":"test","url":"https://example.test/",
                        "history":[{"uses":"2","accounts":"1","day":"0"}]}).encode()
        data,_=sources.tags("taghistory","test")
        self.assertEqual(data[0]["date"],"1970-01-01")
        self.assertEqual(data[0]["posts"],2)

    @patch("sources.get")
    def test_rss(self,get):
        get.return_value=b'<rss xmlns:ht="https://example.test/rss"><channel><item><title>demo</title><ht:approx_traffic>100+</ht:approx_traffic><pubDate>Thu, 01 Jan 1970 00:00:00 +0000</pubDate></item></channel></rss>'
        data,_=sources.google("US")
        self.assertEqual(data[0]["traffic"],"100+")
        self.assertTrue(data[0]["url"].startswith("https://trends.google.com/"))


if __name__=="__main__":
    unittest.main()
