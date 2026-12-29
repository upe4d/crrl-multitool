"""Регрессии по ссылкам, фильтрам и единицам измерения без интернета."""
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib

from bs4 import BeautifulSoup
sys.path.insert(0,str(Path(__file__).resolve().parent))
import catalog_currency as currency
import catalog_feeds as feeds
import catalog_images as photos
import catalog_learning as learning
import catalog_lookup as lookup
import catalog_press as press
import catalog_rutube as rutube
import catalog_weather as weather
import catalog_video as video
import catalog_places as places
from catalog_http import NoPublicData, SourceBusy


class Nearby(unittest.TestCase):
    def test_primary_search(self):
        item={"title":"Москва","pageid":123,"lat":55.76,"lon":37.61,"dist":80}
        with patch.object(places,"wiki_search",return_value={"query":{"geosearch":[item]}}), patch.object(places,"read") as wd:
            result=places.nearby(55.76,37.61,"Москва","ru")
            self.assertEqual(result["items"][0]["distanceKm"],0.08)
            self.assertEqual(result["source"],"https://ru.wikipedia.org/")
            wd.assert_not_called()

    def test_only_same_language_and_nearby(self):
        def row(lang="ru",coords="37.6100 55.7600"):
            return dict(point=dict(value="Point("+coords+")"),distance=dict(value="0.05"),
                        article=dict(value=f"https://{lang}.wikipedia.org/wiki/Red_Square"))
        data=json.dumps(dict(results=dict(bindings=[row("en"),row("ru","43.0 21.3"),row(),row()])))
        with patch.object(places,"wiki_search",side_effect=SourceBusy),patch.object(places,"read",return_value=data) as wd:
            answer=places.nearby(55.76,37.61,"Москва","ru")
            self.assertEqual(answer["source"],"https://query.wikidata.org/")
            self.assertEqual(len(answer["items"]),1)
            item=answer["items"][0]
            self.assertEqual((item["text"],item["lat"],item["lon"]),("Red Square",55.76,37.61))
            self.assertIn("https://ru.wikipedia.org/",wd.call_args.args[1]["query"])
            self.assertNotIn("Москва",wd.call_args.args[1]["query"])

    def test_secondary_failure_preserves_cache_path(self):
        with patch.object(places,"wiki_search",side_effect=SourceBusy),patch.object(places,"read",return_value=b"{}"):
            with self.assertRaises(SourceBusy):
                places.nearby(51.5,0,"London","en")


class VideoSearch(unittest.TestCase):
    @staticmethod
    def page(contents):
        section={"sectionListRenderer":{"contents":contents}}
        page={"contents":{"twoColumnSearchResultsRenderer":{"primaryContents":section}}}
        return b'var ytInitialData = '+json.dumps(page).encode()

    def test_temporary_incomplete_search(self):
        channel={"channelId":"UC"+"x"*22,"title":{"simpleText":"Test"},
                 "subscriberCountText":{"simpleText":"@test"},"videoCountText":{"simpleText":"2K subscribers"}}
        part={"itemSectionRenderer":{"contents":[{"channelRenderer":channel}]}}
        for broken in [b"var ytInitialData = {",b"var ytInitialData = {}"]:
            with patch.object(video,"read",side_effect=[broken,self.page([part])]) as fetch, patch.object(video.time,"sleep"):
                rows=video.yt_channels("test")["items"]
                self.assertEqual(fetch.call_count,2)
                self.assertEqual((rows[0]["text"],rows[0]["author"],rows[0]["followersLabel"]),("Test","@test","2K subscribers"))

    def test_empty_and_unavailable_are_different(self):
        with patch.object(video,"read",return_value=self.page([])) as fetch:
            self.assertEqual(video.yt_search("test")["items"],[])
            self.assertEqual(fetch.call_count,1)
        with patch.object(video,"read",return_value=b"<html></html>") as fetch:
            with self.assertRaises(SourceBusy):
                video.yt_channels("test")
            self.assertEqual(fetch.call_count,1)
        with patch.object(video,"read",side_effect=ConnectionError(503)) as fetch:
            with self.assertRaises(SourceBusy):
                video.yt_search("test")
            self.assertEqual(fetch.call_count,1)


class Images(unittest.TestCase):
    def test_pinterest_filters_text_only(self):
        sample={"items":[{"text":"Дизайн КАФЕ"},{"text":"Шрифт","author":"кафе"}]}
        with patch.object(feeds,"feed",return_value=sample):
            result=feeds.pinterest("pinterest","test","кафе")
        self.assertEqual(result["items"],[{"text":"Дизайн КАФЕ"}])

    def test_pinterest_board_empty(self):
        with patch.object(feeds,"boards",return_value={"items":[dict(text="Без темы")]}):
            self.assertEqual(feeds.pinterest("pinboards","test","coffee")["items"],[])

    def test_pinterest_paths(self):
        self.assertEqual(feeds.rss_address("pinterest","Demo"),"https://www.pinterest.com/demo/feed.rss")
        for value in ["../other","example.com/name","a/extra/board"]:
            with self.assertRaises(ValueError):
                feeds.rss_address("pinfeed",value)

    def test_pinterest_missing(self):
        with patch.object(feeds,"boards",side_effect=ConnectionError(404)):
            with self.assertRaises(NoPublicData):
                feeds.pinterest("pinboards","test","")

    def test_flickr_assets(self):
        preview={"n":{"data":{"url":"//live.staticflickr.com/photos/demo.jpg"}}}
        row=dict(isPublic=True,id="123",ownerNsid="demo",sizes={"data":preview},title="<b>Тест</b>")
        photos_in=[row,dict(row,id="321",isPublic=False),dict(row,id="123"),dict(row,id="../")]
        batch={"data":{"photos":{"data":{"_data":[{"data":entry} for entry in photos_in]}}}}
        text="modelExport: "+json.dumps({"main":{"search-photos-lite-models":[batch]}})+","
        rows=photos.photo_rows(text)
        self.assertEqual([x["text"] for x in rows],["Тест"])
        self.assertEqual(rows[0]["images"],["https://live.staticflickr.com/photos/demo.jpg"])
        with self.assertRaises(SourceBusy):
            photos.photo_rows("Результат недоступен")

    def test_illustrations(self):
        img=dict(width=240,height=195,mediatype="BITMAP",url="//thumb.wikimedia.org/demo.jpg")
        first=dict(title="Сад.jpg",preferred=img,file_description_url="https://commons.wikimedia.org/wiki/File:Demo.jpg")
        files=[first,dict(first,preferred=dict(img,url="https://wrong.test/img")),dict(first,preferred=None)]
        with patch.object(photos,"payload",return_value={"files":files}) as load:
            result=photos.article("Японский сад","ru")
        self.assertIn("https://ru.wikipedia.org/w/rest.php/v1/page/",load.call_args[0][0])
        self.assertEqual(result["items"][0]["widthPx"],240)
        self.assertEqual(photos.hosted("//untrusted.test/img",{"thumb.wikimedia.org"}),"")
        with self.assertRaises(ValueError):
            photos.article("Сад","unsupported")


class Video(unittest.TestCase):
    def test_rutube_excludes_hidden_and_paid(self):
        row={"id":"a"*32,"title":"тест","publication_ts":"2025-01-01T10:20:30","hits":0}
        self.assertEqual(rutube.video(row)["date"],"2025-01-01T10:20:30+03:00")
        self.assertEqual(rutube.video(row)["views"],0)
        for key in ["is_deleted","is_paid","is_adult","is_hidden","is_private"]:
            self.assertIsNone(rutube.video(dict(row,**{key:True})))

    def test_comments_id_as_text(self):
        key="a"*32
        row=dict(id=2**60+1,video_id=key,state=1,text="Проверка",likes_number=0)
        with patch.object(rutube,"payload",return_value={"results":[row,dict(row,state=0),dict(row,is_deleted=True),dict(row,video_id="b"*32)]}):
            comments=rutube.fetch("rucomments",key)["items"]
        self.assertEqual([x["commentId"] for x in comments],[str(row["id"])])
        self.assertEqual(comments[0]["likes"],0)

    def test_not_found_and_outage_differ(self):
        for status,exc in [(404,NoPublicData),(503,ConnectionError)]:
            with patch.object(rutube,"payload",side_effect=ConnectionError(status)):
                with self.assertRaises(exc):
                    rutube.fetch("ruvideo","a"*32)

    def test_nhl_week(self):
        item=dict(id=777,homeTeam=dict(score=0,abbrev="A"),awayTeam=dict(abbrev="B"),startTimeUTC="2026-01-01T10:00:00Z")
        games=press.games({"gameWeek":[{"games":[item]}]*8})
        self.assertEqual(len(games),7)
        self.assertIsNone(games[0]["awayScore"])
        self.assertEqual(games[0]["homeScore"],0)

    def test_ingredients(self):
        doc=BeautifulSoup('<script type="application/ld+json">{"@type":"Recipe","recipeIngredient":["1 ½ cups milk","",null],"recipeYield":"2 portions"}</script>',"html.parser")
        with patch.object(learning,"page",return_value=doc):
            rows=learning.ingredients("milk")["items"]
        self.assertEqual([x["text"] for x in rows],["1 ½ cups milk"])
        self.assertEqual(rows[0]["portions"],"2 portions")


class Reference(unittest.TestCase):
    def test_currency_nominal(self):
        xml=b"<ValCurs><Record><Nominal>100</Nominal><Value>50,1250</Value></Record></ValCurs>"
        self.assertEqual(currency.value(currency.root(xml)[0]),(100,Decimal("50.125"),Decimal("0.50125")))
        with self.assertRaises(SourceBusy):
            currency.root(b"<!DOCTYPE ValCurs><ValCurs/>")

    def test_conversion(self):
        rates={"AAX":("Example",100,5,Decimal("0.05"),"R00001"),"RUB":("R",1,1,Decimal(1),"")}
        item=currency.convert("2,2 AAX RUB",rates,date(2025,1,1))["items"][0]
        self.assertEqual(item["converted"],0.11)
        with self.assertRaises(NoPublicData):
            currency.convert("1 ZZZ RUB",rates,date(2025,1,1))

    def test_countries(self):
        self.assertEqual([r["countryCode"] for r in lookup.countries("RU,RUS,DE")["items"]],["RU","DE"])
        with self.assertRaises(NoPublicData):
            lookup.countries("ZZZ")

    def test_postcode(self):
        place={"place name":"Город","latitude":"51.5","longitude":"0"}
        data={"country abbreviation":"GB","post code":"AA1","places":[place,dict(place,latitude=120)]}
        with patch.object(lookup,"payload",return_value=data):
            self.assertEqual([x["lon"] for x in lookup.postal("GB AA1")["items"]],[0])

    def test_models_use_exact_brand(self):
        record={"Make_Name":"AB","Make_ID":1,"Model_Name":"Car","Model_ID":47}
        rows=[record,dict(record,Make_Name="ABC",Model_ID=48)]
        with patch.object(lookup,"payload",return_value={"Results":rows}):
            result=lookup.vehicles("carmodels","ab 2020")["items"]
        self.assertEqual([x["modelId"] for x in result],[47])

    def test_forecast_local_dates(self):
        now=datetime(2026,1,1,20,tzinfo=timezone.utc)
        zone=timezone(timedelta(hours=3))
        samples=[]
        for i in range(-1,180):
            details={"air_temperature":i,"wind_speed":None}
            data={"instant":{"details":details},"next_1_hours":{"details":{"precipitation_amount":0}}}
            samples.append({"time":(now+timedelta(hours=i)).isoformat(),"data":data})
        daily=weather.rows_for({"timeseries":samples},"City",zone,True,now)
        hourly=weather.rows_for({"timeseries":samples},"City",zone,False,now)
        self.assertEqual(len(daily),7)
        self.assertEqual((daily[0]["forecastPoints"],daily[1]["coldest"],daily[1]["warmest"]),(1,1,24))
        self.assertIsNone(daily[0]["windMax"])
        self.assertEqual((len(hourly),hourly[0]["rainMm"]),(24,0))

    def test_forecast_revalidation(self):
        body=zlib.compress(b'{"properties":{"sample":1}}')
        with tempfile.TemporaryDirectory() as tmp, patch.object(weather,"CACHE",Path(tmp)), \
                patch.object(weather,"download",side_effect=[(0,"test-date",body),(2**32,"test-date",None)]) as fetch:
            for _ in range(3):
                self.assertEqual(weather.forecast(55.700001,37.600001),{"sample":1})
            self.assertEqual(fetch.call_count,2)
            self.assertEqual(fetch.call_args[0],("55.7000","37.6000","test-date"))


if __name__=="__main__":
    unittest.main()
