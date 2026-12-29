"""Проверки адаптеров сообществ, цен и справочников без доступа к сети."""
import csv
from io import StringIO
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import catalog_analysis as analysis
import catalog_books as books
import catalog_groups as groups
import catalog_housing as housing
import catalog_market as market
import catalog_shared as shared
from catalog_http import NoPublicData, SourceBusy


def sample(network,value):
    if value=="absent":
        raise NoPublicData
    group=dict(text="Группа",url="https://example.org/"+value,groupId=value)
    posts=[dict(text=text,likes=count,url=group["url"]+"/"+str(i))
           for i,(text,count) in enumerate([("Поход",None),("Новый пост",0),("Новый поход",9)])]
    return group,posts


class Groups(unittest.TestCase):
    def test_exact_and_rounded(self):
        for label,result in [("1 203",(1203,False)),("1,203 followers",(1203,False)),
                             ("1,2 млн",(1200000,True)),("1.2K",(1200,True)),("—",(None,False))]:
            self.assertEqual(groups.count_label(label),result)

    @patch.object(groups,"load_group",sample)
    def test_missing_likes(self):
        data=groups.comparison("vk:12,ok:test")
        self.assertEqual(data["unavailable"],[])
        self.assertEqual([x["avgReactions"] for x in data["items"]],[4.5,4.5])
        self.assertEqual([x["observed"] for x in data["items"]],[2,2])

    @patch.object(groups,"load_group",sample)
    def test_partial(self):
        data=groups.comparison("vk:12,ok:absent",feed=True,term="ПОХОД")
        self.assertEqual(data["unavailable"],["ok:absent"])
        self.assertEqual([x["text"] for x in data["items"]],["Поход","Новый поход"])

    def test_invalid_lists(self):
        for raw in ["vk:17","vk:17,vk:17","vk:1,vk:2,vk:3,vk:4,ok:a"]:
            with self.assertRaises(ValueError):
                groups.comparison(raw)


class Prices(unittest.TestCase):
    def test_grouping(self):
        row={"currency":"EUR","barcode":"001223","countryCode":"FR","amount":3.3}
        data=analysis.price_summary([row,dict(row,amount=3.4),dict(row,countryCode="ES",amount=0),
            dict(row,currency="USD"),dict(row,barcode="1223")])
        self.assertEqual(len(data),4)
        self.assertEqual(data[0]["minPrice"],0)
        self.assertEqual(data[1]["medianPrice"],3.35)
        self.assertEqual(data[1]["observations"],2)
        self.assertEqual(data[1]["text"],"001223")

    def test_ignore_unrelated_duplicate_prices(self):
        row=dict(product_code="01234",id=4,price=4.2,currency="EUR",date="2026-02-25")
        with patch.object(market,"payload",return_value=dict(items=[
                dict(row,product_code="00999"),dict(row,duplicate_of=5),dict(row,price=-3),row])):
            data=market.observations("01234")
        self.assertEqual(len(data["items"]),1)
        self.assertEqual(data["items"][0]["barcode"],"01234")

    def test_year_to_year(self):
        data=StringIO("RegionType,RegionName,2024-02-29,2025-01-31,2025-02-28\nmsa,Test,1000,1300,1200\n")
        rows=housing.rent_history(csv.DictReader(data),"test","sample")
        self.assertEqual(rows[0]["changePct"],20)
        self.assertEqual(rows[0]["period"],"2025-02")
        self.assertIsNone(rows[1]["changePct"])

    def test_bad_values(self):
        for value in ["NaN","inf","null","",None]:
            self.assertIsNone(shared.number(value))
        self.assertEqual(shared.count("0"),0)
        self.assertIsNone(shared.count("1.4"))

    def test_reference_cache(self):
        with tempfile.TemporaryDirectory() as td, patch.object(shared,"CACHE",Path(td)):
            self.assertEqual(shared.shared("test",100,lambda:b"first"),b"first")
            self.assertEqual(shared.shared("test",100,lambda:b"second"),b"first")
            with self.assertRaises(SourceBusy):
                shared.shared("test",0,lambda:b"")
            self.assertEqual(shared.shared("test",100,lambda:b"third"),b"first")
            with self.assertRaises(ValueError):
                shared.shared("../bad",90,lambda:b"bad")

    def test_book_links(self):
        book=dict(title="Пример",key="/works/OL123W",edition_count=3,author_name=["А","Б"])
        with patch.object(books,"payload",return_value=dict(docs=[book,dict(book,key="../bad")])):
            data=books.works("Пример")
        self.assertEqual(len(data["items"]),1)
        self.assertEqual(data["items"][0]["workId"],"OL123W")


if __name__=="__main__":
    unittest.main()
