"""Проверка новых адаптеров без запросов к внешним источникам и без реальных пользовательских данных."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup
sys.path.insert(0,str(Path(__file__).resolve().parent))
import catalog_analysis as analysis
import catalog_http as http
import catalog_telegram as tg
import catalog_video as video
import catalog_places as travel
import catalog_reading as reading
import catalog_networks as social
import catalog_work as work
import catalog_community as community
import catalog_brands as brands
import catalog_feeds as feeds
import catalog_events as events


def document(markup):
    return BeautifulSoup(markup,"html.parser")


class Imported(unittest.TestCase):
    def test_domains_count_documents_and_links_separately(self):
        rows = analysis.domains([{"text":"https://www.example.net/a https://EXAMPLE.net/b."},
                                 {"text":"Вторая строка https://b.example.org/q?a=1 и https://[ошибка"}])
        self.assertEqual(rows[0],dict(text="example.net",occurrences=2,posts=1,share=50))
        self.assertEqual(len(rows),2)
        self.assertEqual(analysis.domains([{"text":"Просто заметка"}]),[])

    def test_timezones_and_absent_counters(self):
        rows=analysis.hours([{"date":"2026-03-05T00:10:00+03:00","views":0},
                             {"date":"2026-03-04T21:40:00Z","views":30},
                             {"date":"2026-03-04T21:45:00Z"},{"date":"2026-03-04T19:00:00Z"}])
        self.assertEqual(rows[-1],dict(text="21:00",posts=3,sampleSize=2,avgViews=15,totalViews=30))
        self.assertIsNone(rows[0]["totalViews"])
        with self.assertRaises(ValueError):
            analysis.hours([{"date":"2026-01-01T10:00"}])

    def test_captions(self):
        sub = "1\n00:00:00,500 --> 00:00:02,990\n<i>раз</i>\nдва\n"
        for fmt,txt in (("srt",sub),("vtt","\ufeffWEBVTT\n\n"+sub.replace(",","."))):
            self.assertEqual(analysis.captions({"format":fmt,"text":txt}),
                             [dict(rank=1,startMs=500,endMs=2990,text="раз\nдва")])

    def test_bad_timings(self):
        for text in ("ошибка -->", "1\n00:00:09,000 --> 00:00:09,000\nОдин\n",
                     "1\n00:00:09,000 --> 00:00:02,000\nОдин\n"):
            with self.assertRaises(ValueError):
                analysis.captions(dict(format="srt",text=text))


class Channels(unittest.TestCase):
    def test_archive(self):
        html='<div class="tgme_channel_info_header_title">Тест</div>'
        for n in (33,32,31,32):
            html+=f"""<div class="tgme_widget_message" data-post="sample/{n}">
             <div class="tgme_widget_message_text">Раз<br>два</div>
             <span class="tgme_widget_message_views">1.2K</span>
             <a class="tgme_widget_message_photo_wrap" style="background-image:url('https://example.net/{n}.jpg')"></a>
             </div>"""
        html+='<a href="/s/sample?before=31&amp;q=test">Дальше</a>'
        with patch.object(tg,'page',return_value=document(html)) as request:
            data=tg.fetch('tgsearch','sample','test',33)
        request.assert_called_once_with("https://t.me/s/sample",q="test",before=33)
        self.assertEqual([x['id'] for x in data['items']],[32,31])
        self.assertEqual(data['next_before_id'],31)
        first=data['items'][0]
        self.assertEqual(first["text"],"Раз\nдва")
        self.assertEqual(first["views_count"],1200)
        self.assertTrue(first["views_approximate"])
        self.assertEqual(first["images"],["https://example.net/32.jpg"])

    def test_unique_links(self):
        html='<div class="tgme_widget_message_text">' + ''.join(
            f'<a href="{href}">Тест</a>' for href in ["https://t.me/example","https://example.org/a",
                                                     "https://example.org/a","javascript:void(0)"])+'</div>'
        result=tg.linked([({"date":"","views_count":0,"url":"https://t.me/sample/1"},document(html))])
        self.assertEqual([r["domain"] for r in result],["example.org"])

    def test_partial(self):
        def feed(name,term):
            if name=="gone":
                raise ValueError("Нет канала")
            return None,[({"author":name,"id":2,"date":"2026-01-01"},None)],'https://t.me/s/'+name,None
        with patch.object(tg,'feed',side_effect=feed):
            data=tg.many('tgfeed','first,SECOND,first,gone','')
        self.assertEqual(len(data['items']),2)
        self.assertEqual(data['unavailable'],["gone"])
        self.assertEqual(set(data['sources']),{'first','second'})

    def test_unknown_counts(self):
        data=tg.summary('sample',document('<p>Нет данных</p>'),[])
        self.assertIsNone(data['followers'])
        self.assertIsNone(data['avgViews'])
        self.assertEqual(data['posts'],0)


class Sources(unittest.TestCase):
    def test_public_links(self):
        self.assertEqual(http.link("https://example.net/post"),"https://example.net/post")
        for value in (None,False,"javascript:alert(1)","ftp://example.org/","https://name:pass@example.org",
                      "https://example.org\\@test.net/","https://example.net/\nx","https://["):
            self.assertEqual(http.link(value),"")

    @patch.object(http.time,"sleep")
    @patch.object(http,"_request")
    def test_retry(self,request,_):
        request.side_effect=[ConnectionError(503),b"OK"]
        self.assertEqual(http.read("https://example.org/"),b"OK")
        self.assertEqual(request.call_count,2)
        for error in (http.RemoteLimit(),ConnectionError(403),ConnectionError(404)):
            request.reset_mock()
            request.side_effect=error
            with self.assertRaises(type(error)):
                http.read("https://example.org/")
            self.assertEqual(request.call_count,1)

    @patch.object(reading,"read")
    def test_feed_bytes_only(self,read):
        read.return_value=b'<rss version="2.0"><channel><title>Channel</title><item><title>A</title><link>https://example.net/item</link></item><item><link>http://example.org/no</link></item></channel></rss>'
        items=reading.rss("substack","sample","")["items"]
        self.assertEqual(len(items),1)
        self.assertEqual(items[0]["text"],"A")
        read.assert_called_once_with("https://sample.substack.com/feed",{})
        with self.assertRaises(ValueError):
            reading.rss("substack","example.org","")
        read.return_value=b'<!DOCTYPE test><rss/>'
        with self.assertRaises(ValueError):
            reading.rss("mediumauthor","x","")

    def test_video_identity(self):
        obj={"videoDetails":{"videoId":"AAAAAAAAAAA","title":"A","channelId":"sample","viewCount":"0"}}
        with patch.object(video,"read",return_value=("var ytInitialPlayerResponse = "+json.dumps(obj)+";").encode()):
            self.assertEqual(video.yt_details("AAAAAAAAAAA")["items"][0]["views"],0)
            with self.assertRaises(ValueError):
                video.yt_details("BBBBBBBBBBB")

    def test_instagram_counts(self):
        entry={"shortcode":"abc123","edge_liked_by":{"count":10},"edge_media_to_comment":{"count":0}}
        profile={"username":"sample","followers_count":200,
                 "graphql_media":[{"shortcode_media":entry},
                                  {"shortcode_media":dict(entry,like_and_view_counts_disabled=True)},
                                  {"shortcode_media":dict(entry,owner={"is_private":True})}]}
        with patch.object(video,"read",return_value=b""),patch.object(video,"initial",return_value=json.dumps({"context":profile})):
            card,rows=video.instagram_account("sample")
        self.assertEqual(len(rows),2)
        self.assertIsNone(rows[1]["fanRate"])
        self.assertEqual(card["sampleSize"],1)
        self.assertEqual(card["fanRate"],5.0)

    @patch.object(work,'payload')
    def test_jobs_visibility(self,payload):
        job=dict(title="A",jobUrl="https://jobs.ashbyhq.com/example/open")
        payload.return_value={}
        with patch.object(work,'read',return_value=json.dumps({"jobs":[job,dict(job,isListed=False)]}).encode()):
            result=work.board("example","ashby")
        self.assertEqual(len(result["items"]),1)
        with self.assertRaises(ValueError):
            work.board("../example","greenhouse")
        payload.assert_not_called()

    @patch.object(social,'payload')
    def test_mastodon_tags(self,fetch):
        fetch.return_value={"hashtags":[dict(name="example",history=[{"uses":"2"}]*8,url="https://mastodon.social/tags/example")]}
        self.assertEqual(social.mastodon("mastotags","example")["items"][0]["posts"],14)


    @patch.object(http.time,"sleep")
    @patch.object(http,"payload")
    def test_wiki_busy(self,fetch,delay):
        busy={"error":{"code":"cirrussearch-too-busy-error"}}
        result={"query":{"geosearch":[]}}
        fetch.side_effect=[busy,result]
        self.assertEqual(http.wiki_search("https://example.org/"),result)
        self.assertEqual(delay.call_count,1)
        fetch.side_effect=[busy,busy]
        with self.assertRaises(http.SourceBusy):
            http.wiki_search("https://example.org/")
        fetch.side_effect=[{"error":{"code":"ratelimited"}}]
        with self.assertRaises(http.RemoteLimit):
            http.wiki_search("https://example.org/")

    @patch.object(social,"payload")
    def test_exact_hashtag(self,fetch):
        tag={"name":"example","url":"https://mastodon.social/tags/example","history":[{"uses":"2"}]*7}
        fetch.side_effect=[http.requests.Timeout(),tag]
        data=social.mastodon("mastotags","example")
        self.assertTrue(data["exactOnly"])
        self.assertEqual(data["items"][0]["posts"],14)
        fetch.side_effect=[http.RemoteLimit()]
        with self.assertRaises(http.RemoteLimit):
            social.mastodon("mastotags","example")


class Places(unittest.TestCase):
    def test_distance(self):
        self.assertEqual(travel.distance(0,0,0,0),0)
        self.assertAlmostEqual(travel.distance(0,179.5,0,-179.5),111.2,delta=0.1)
        self.assertEqual(travel.location(None,"55.7,37.63"),(55.7,37.63,"55.7,37.63"))
        with self.assertRaises(ValueError):
            travel.location(None,"91,20")

    def test_local_data(self):
        direct=travel.fetch("airdistance","SVO-LED","")['items'][0]
        self.assertAlmostEqual(direct["distanceKm"],599.29,delta=1)
        city=travel.fetch("citysearch","Москва","")['items'][0]
        self.assertEqual(city['countryCode'],'RU')
        found=travel.fetch("airports",str(city["cityId"]),"")["items"]
        self.assertIn("SVO",[r['iata'] for r in found])
        self.assertEqual(travel.fetch("airdistance","SVO-QQQ","")['items'],[])


class CommunityTest(unittest.TestCase):
    def test_exact_or_unavailable(self):
        with patch.object(community,'page',return_value=document(
            '<meta property="og:url" content="https://www.facebook.com/Other">'
            '<meta property="og:title" content="Other">')):
            with self.assertRaises(http.NoPublicData):
                community.facebook_page("Company")

    def test_unknown_counts(self):
        meta='<meta property="og:url" content="https://www.facebook.com/Page"><meta property="og:title" content="Page">'
        desc='<meta property="og:description" content="Page. 2,013 followers · 0 talking about this. A site">'
        with patch.object(community,'page',side_effect=[document(meta),document(meta+desc)]):
            first=community.facebook_page("Page")
            second=community.facebook_page("Page")
        self.assertIsNone(first["followers"])
        self.assertEqual((second["followers"],second["talking"],second["bio"]),(2013,0,"A site"))

    def test_fallback_is_not_a_name_guess(self):
        stub={"claims":{"P2013":[{"mainsnak":{"datavalue":{"value":"Exact"}}}]}}
        with patch.object(brands,'entries',return_value=[("Q22",stub)]),patch.object(
                brands,'query',return_value={"query":{"search":[{"title":"Q22"}]}}):
            rows=brands.facebook_records(["EXACT","Similar"])
        self.assertEqual(list(rows),["EXACT"])
        self.assertIsNone(rows["EXACT"]["talking"])
        self.assertEqual(rows["EXACT"]["provider"],"Wikidata")

    def test_no_contact_fields(self):
        item={"claims":{"P31":[{"mainsnak":{"datavalue":{"value":{"id":"Q5"}}}}]}}
        with patch.object(brands,'query',return_value={"entities":{"Q123":item}}):
            self.assertEqual(list(brands.entries(["Q123"])),[])
        def statement(v,**attrs):
            return dict(mainsnak={"datavalue":{"value":v}},**attrs)
        claims={"P2397":[statement("alias"),statement("Alias"),statement("disabled",rank="deprecated"),
                          statement("old",qualifiers={"P582":[]})],
                "P2002":[statement("a/?b=c")],"P6634":[statement("person")]}
        self.assertEqual([x["author"] for x in brands.profiles(dict(claims=claims))],["alias"])

    def test_measured_history(self):
        def qual(v):
            return [{"datavalue":{"value":v}}]
        def obs(when,precision,identity):
            return {"mainsnak":qual({"amount":"+108"})[0],
                    "qualifiers":{"P585":qual({"time":when,"precision":precision}),**identity}}
        tag={"P2003":qual("public")}
        measurements=[obs("+2024-12-01T00:00:00Z",11,tag),obs("+2025-01-01",10,tag),
                       obs("+2024-02-31",11,tag),obs("+2023-02-01",11,{}),
                       obs("+2023-02-01",11,{**tag,"P2002":qual("public")})]
        rows=brands.history({"claims":{"P8687":measurements}})
        self.assertEqual([(r["observedOn"],r["followers"]) for r in rows],[("2024-12-01",108)])

    def test_spotlight(self):
        profile={"@type":"ProfilePage","mainEntity":{"alternateName":"example","name":"Example"}}
        clip={"@type":"VideoObject","name":"Sample","url":"https://www.snapchat.com/@example/spotlight/a",
              "interactionStatistic":[{"interactionType":{"@type":"WatchAction"},"userInteractionCount":0}]}
        parts=[profile,clip,{**clip,"url":"https://example.net/@example/spotlight/b"}]
        html="".join('<script type="application/ld+json">'+json.dumps(x)+'</script>' for x in parts)
        with patch.object(community,"page",return_value=document(html)):
            rows=community.snapchat("snapspotlight","Example")["items"]
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["views"],0)
        self.assertIsNone(rows[0]["likes"])

    def test_twitch_clock(self):
        for state,seconds in [("tester is offline",None),("1 hour, 2 minutes, 5 seconds",3725)]:
            responses={"title":"Test","game":"Game","uptime":state}
            with patch.object(community,"read",side_effect=lambda u,**kw:responses[u.split("/")[-2]].encode()):
                row=community.twitch("Tester")["items"][0]
            self.assertEqual(row["uptimeSec"],seconds)
            self.assertEqual(row["live"],seconds is not None)

    def test_discord_and_navigation(self):
        data={"guild":{"name":"Sample","secret":"data"},"type":0,"inviter":{"id":1},"approximate_member_count":15}
        with patch.object(community,"payload",return_value=data):
            r=community.discord("example")["items"][0]
        self.assertEqual(set(r),{"text","url","bio","members","onlineMembers"})
        self.assertEqual((r["members"],r["onlineMembers"]),(15,None))
        html='<a href="https://linktr.ee/pages">Footer</a><a href="https://example.org/" data-testid="LinkClickTriggerLink">Link</a>'
        with patch.object(community,"page",return_value=document(html)):
            self.assertEqual(community.linktree("test")["items"],[dict(text="Link",domain="example.org",url="https://example.org/")])

    def test_pinterest(self):
        html='<a href="/acme/_saved/">No</a><a href="/acme/board/"><div title="Board">Board</div>1.3k Pins</a>'
        with patch.object(feeds,"page",return_value=document(html)):
            row=feeds.boards("acme")["items"][0]
        self.assertEqual((row["board"],row["pinsLabel"]),("acme/board","1.3k"))
        self.assertEqual(feeds.rss_address("pinfeed",row["board"]),"https://www.pinterest.com/acme/board.rss")
        for method,s in [("pinfeed","a/.."),("tumblr","test.com"),("letterboxd","hi?d=2")]:
            with self.assertRaises(ValueError):
                feeds.rss_address(method,s)

    def test_events(self):
        event=dict(start_unix_timestamp=1700000000,title="Demo",url="https://example.org/")
        with patch.object(events,"payload",return_value={"events":[event,{**event,"url":"file:///test"}]}):
            self.assertEqual(events.meetups("Test")["items"][0]['date'],"2023-11-14T22:13:20+00:00")
        with patch.object(events,"payload",side_effect=ConnectionError(404)):
            self.assertEqual(events.conferences("2025","php")["items"],[])
        with patch.object(events,"payload",side_effect=ConnectionError(500)):
            with self.assertRaises(ConnectionError):
                events.conferences("2025","php")
        with self.assertRaises(ValueError):
            events.conferences("2025","../../data")


if __name__=="__main__":
    unittest.main()
