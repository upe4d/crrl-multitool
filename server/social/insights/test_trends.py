"""Регрессии на синтетических источниках. Тесты не требуют доступа к площадкам."""
import json
import sys
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest.mock import patch

from bs4 import BeautifulSoup
sys.path.insert(0, str(Path(__file__).resolve().parent))
import trend_analysis as analysis
import trend_flights as flights
import trend_media as media
import trend_public as public
import trend_x as x
import trend_reddit as reddit


class Analysis(unittest.TestCase):
    def test_pairs_one_vote_per_post(self):
        result = analysis.tag_pairs([{"text": "#Код #код #проект"}, {"text": "#КОД"},
                                     {"text": "https://example.test/#проект"}])
        self.assertEqual(len(result["items"]), 1)
        pair = result["items"][0]
        self.assertEqual((pair["count"], pair["share"], pair["overlap"]), (1, 33.33, 50.0))

    def test_pair_limit(self):
        result = analysis.tag_pairs([{"text": " ".join("#t"+str(i) for i in range(50))}])
        self.assertEqual(result["summary"], dict(total=1, tags=24, clipped=1, pairs=276))

    def test_similar_titles(self):
        rows = [{"text": x} for x in ["Завершён обзор проекта 2025", "Проекта обзор завершен 2025",
                                     "Завершён обзор проекта 2026", "!!!", "Новый набор"]]
        result = analysis.topics(rows)
        self.assertEqual(result["items"][0]["rowIds"], "1, 2")
        self.assertEqual(result["summary"]["grouped"], 2)
        self.assertEqual(result["summary"]["compared"], 4)

    def test_rates(self):
        rows = [dict(views=0, likes=3, comments=2), dict(views=100, likes=10, comments=5),
                dict(views=300, likes=4, comments=1)]
        report = analysis.engagement(rows)
        self.assertEqual(report["summary"]["weightedER"], 5)
        self.assertEqual([x["engagement"] for x in report["items"]], [15, 1.667, None])
        self.assertNotIn("weightedER", analysis.engagement(rows[:1])["summary"])


class Video(unittest.TestCase):
    def test_abbreviated_metric(self):
        self.assertEqual([media.short_number(v) for v in ("1.12K", "2.5M", "2,100", "0", "—")],
                         [1120, 2500000, 2100, 0, None])

    def test_source_links_and_unknown_values(self):
        doc = BeautifulSoup("""
          <ol><li><a href="https://invalid.test/watch?v=0123456789A"><p>Ignore</p></a></li>
          <li><a href="https://www.youtube.com/watch?v=0123456789A"><p>OK</p>
          <dl><dt>Views</dt><dd>2K</dd><dt>Likes</dt><dd>0</dd><dt>Comments</dt><dd>0</dd></dl>
          </a></li></ol>""", "html.parser")
        rows = media.parse_videos(doc, "youtube")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["views"], 2000)
        self.assertIsNone(rows[0]["engagement"])

    @patch("trend_media.videos")
    def test_count_tag_once(self, videos):
        videos.return_value = ([dict(text="#Код #код", views=7, likes=None, comments=1),
                                dict(text="#код", views=10, likes=None, comments=0)], "test")
        rows, _ = media.topic_tags("all")
        self.assertEqual((rows[0]["views"], rows[0]["videos"], rows[0]["likes"]), (17, 2, None))

    @patch("trend_media.videos")
    def test_compare_independent_ranks(self, videos):
        videos.side_effect = lambda network, topic: ([dict(platform=network, rank=rank) for rank in [1, 2]], "")
        rows, _ = media.compare_videos("travel")
        self.assertEqual([r["rank"] for r in rows], [1, 1, 1, 2, 2, 2])


class LocalCharts(unittest.TestCase):
    def setUp(self):
        self.rows = [("2026-03-02T03:21:00+00:00", {"c": ("C", 1, None), "#b": ("#B", 2, None)}),
                     ("2026-03-02T05:30:00+00:00", {"a": ("A", 1, None), "#b": ("#b", 2, None)}),
                     ("2026-03-02T05:52:00+00:00", {"#b": ("#B", 1, None), "a": ("a", 2, None)})]

    def test_only_recent_snapshots(self):
        def card(when, name):
            return ('<h3 class="title">'+when+'</h3><ol class="trend-card__list"><li>'
                    '<a class="trend-link">'+name+'</a></li></ol>')
        html = (card("40 minutes ago", "A &amp; B")+card("40 minutes ago", "D")+
                card("2 hours ago", "C")+card("1 hours ago", "#b")+
                card("24 hours ago", "ignored")+card("01-01-2024", "ignored"))
        rows = x.parse(html, datetime.fromisoformat("2026-03-04T11:40:00+00:00"))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[-1][0], "2026-03-04T11:00:00+00:00")
        self.assertEqual(rows[-1][1]["a & b"], ("A & B", 1, None))
        self.assertRaises(ValueError, x.parse, "<html></html>", datetime.now())

    def test_pair_delta_and_missing(self):
        result = x.compare_rows(self.rows[:1], self.rows)
        self.assertEqual((result[0]["text"], result[0]["difference"]), ("#B", -1))
        self.assertEqual(len(result), 3)
        self.assertIsNone(result[1]["rankB"])
        self.assertIsNone(result[2]["rankA"])
        self.assertRaises(ValueError, x.compare, "RU", "RU")

    def test_overlap_counts_and_default(self):
        result = x.related(self.rows, "top")
        self.assertEqual(result[0]["together"], 2)
        self.assertEqual(result[0]["overlap"], 66.67)
        self.assertEqual(result, x.related(self.rows, " #B "))
        self.assertEqual(x.related(self.rows, "absent"), [])

    def test_hashtags_rank_points(self):
        tags = x.tags(self.rows)
        self.assertEqual(tags[0]["trendScore"], 49+49+50)
        self.assertEqual(tags[0]["hours"], 2)
        self.assertEqual(len(tags), 1)
        self.assertTrue(tags[0]["url"].endswith("%23B"))

    @patch("trend_x.history")
    def test_latest_rank(self, mocked):
        mocked.return_value = (self.rows, "url")
        result, _ = x.current("RU")
        self.assertEqual([r["movement"] for r in result], [1, -1])
        self.assertIsNone(result[0]["posts"])

    @patch("trend_x.get")
    def test_region_cache_and_unknown_path(self, get):
        from tempfile import TemporaryDirectory
        get.return_value = b'<h3 class="title">0 seconds ago</h3><ol class="trend-card__list"><a class="trend-link">A</a></ol>'
        with TemporaryDirectory() as temp, patch("trend_x.CACHE", Path(temp)):
            self.assertRaises(KeyError, x.history, "../out")
            self.assertEqual(x.current("RU"), x.current("RU"))
            get.assert_called_once_with(x.BASE+"russia")
            (Path(temp)/"places-RU").write_text("unfinished", encoding="utf-8")
            self.assertTrue(x.current("RU")[0])
            self.assertEqual(get.call_count, 2)


class PublicCharts(unittest.TestCase):
    def test_positions_keep_gaps(self):
        history = [("1", {"#a": ("#A", 4, 8)}), ("2", {"b": ("b", 1, 6)}),
                   ("3", {"#a": ("#a", 1, None)})]
        self.assertEqual([r["position"] for r in public.trends_item(history, "top")], [4, None, 1])
        self.assertEqual(public.trends_item(history, "C"), [])
        top = public.trends_day(history)[0]
        self.assertEqual((top["peak"], top["appearances"], top["maxPosts"]), (1, 2, 8))
        self.assertTrue(top["url"].endswith("%23a"))

    @patch("trend_public.get")
    def test_archive_growth_and_order(self, get):
        get.return_value = json.dumps(dict(region="US", updated="2026-01-01", items=[
            dict(topic="A", rank=2, rank_4h_ago=6, volume_value=100),
            dict(topic="B", rank=1, rank_4h_ago=None, volume_value=20)]))
        gain, _ = public.google_window("rising")
        self.assertEqual(len(gain), 1)
        self.assertEqual(gain[0]["movement"], 4)
        volume, _ = public.google_window("volume")
        self.assertEqual(volume[0]["text"], "A")

    @patch("trend_public.get")
    def test_story_link(self, get):
        get.return_value = b"""<rss xmlns:ht="test"><channel><item><title>X</title>
          <pubDate>Sat, 31 Jan 2026 01:00:00 +0000</pubDate>
          <ht:news_item><ht:news_item_title>News</ht:news_item_title>
          <ht:news_item_url>https://example.test/a</ht:news_item_url></ht:news_item>
          <ht:news_item><ht:news_item_title>Invalid</ht:news_item_title>
          <ht:news_item_url>file:///tmp</ht:news_item_url></ht:news_item></item></channel></rss>"""
        rows, _ = public.google_stories("RU")
        self.assertEqual([r["text"] for r in rows], ["News"])


class Reddit(unittest.TestCase):
    def test_day(self):
        raw = b"## 1. [Title](https://www.reddit.com/r/demo/comments/abcd12/slug) - 1,310\nby example - 10 Comments - Top position achieved: 5\n"
        rows = reddit.parse_day(raw, date(2026, 1, 1))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["score"], 1310)
        self.assertEqual(rows[0]["peak"], 5)
        self.assertNotIn("author", rows[0])

    @patch("trend_reddit.daily")
    def test_week_deduplicates_before_count(self, daily):
        daily.side_effect = lambda day, today: [dict(text="Open tools", community="Demo", url="post", score=day.day, comments=0)]
        rows = reddit.merged_window(date(2026, 2, 10), 7)
        self.assertEqual(len(rows), 1)
        self.assertEqual(reddit.search(rows, "r/demo")[0]["score"], 9)
        self.assertFalse(reddit.search(rows, "r/dem"))
        self.assertEqual(reddit.communities(rows)[0]["posts"], 1)


class Flights(unittest.TestCase):
    def test_route(self):
        self.assertEqual(flights.route("AAA-BBB"), ("AAA", "BBB"))
        for q in ["AAA-AAA", "AA-BBB", "../-BBB", "AAA-BBB\n", "ААА-BBB"]:
            self.assertRaises(ValueError, flights.route, q)

    def test_months(self):
        data = {"origin":[0,{"code":[0,"AAA"],"name":[0,"A"]}],
                "destination":[0,{"code":[0,"BBB"],"name":[0,"B"]}],
                "data":[1,[[0,{"date":[0,day],"price":[0,n]}] for day,n in
                           [("2025-12",200), ("2026-01",180), ("2026-03",300)]]]}
        doc = BeautifulSoup('<astro-island component-export="PricesDynamicContainer"></astro-island>', "html.parser")
        doc.find("astro-island")["props"] = json.dumps(data)
        rows = flights.year(doc, ("AAA", "BBB"), "")
        self.assertEqual([r["changePct"] for r in rows], [None, -10.0, None])
        self.assertEqual(flights.year(doc, ("AAA", "CCC"), ""), [])

    @patch("trend_flights.get")
    def test_fares_errors(self, get):
        get.side_effect = ConnectionError(404)
        self.assertEqual(flights.calendar(("STN", "DUB"), "next")[0], [])
        get.side_effect = ConnectionError(429)
        self.assertRaises(ConnectionError, flights.calendar, ("STN", "DUB"), "next")


if __name__ == "__main__":
    unittest.main()
