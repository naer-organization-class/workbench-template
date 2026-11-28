"""文獻雷達的測試。在這個資料夾裡跑：macOS `python3 -m unittest -v`，Windows `py -m unittest -v`。

不用網路：每個測試都把連網的函式換成會失敗的假函式，所以真的沒有任何請求送出去。
"""
import datetime as dt
import shutil
import tempfile
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

import radar

HERE = Path(__file__).resolve().parent
TODAY = "2026-11-28"


def no_network(*args, **kwargs):
    raise urllib.error.URLError("network is off in tests")


class FieldTest(unittest.TestCase):
    def test_field_file_loads(self):
        field = radar.load_field(HERE / "field.ini")
        self.assertTrue(field["name"])
        self.assertGreaterEqual(len(field["keywords"]), 1)
        self.assertIsInstance(field["since"], dt.date)
        self.assertGreater(field["max_papers"], 0)


class AbstractTest(unittest.TestCase):
    def test_words_go_back_in_order(self):
        index = {"agents": [1], "Language": [0], "read": [2, 5], "and": [4], "papers": [3], "notes": [6]}
        self.assertEqual(radar.rebuild_abstract(index), "Language agents read papers and read notes")

    def test_no_abstract_is_an_empty_string(self):
        self.assertEqual(radar.rebuild_abstract(None), "")
        self.assertEqual(radar.rebuild_abstract({}), "")


class SelectTest(unittest.TestCase):
    def work(self, title, date, cited=0):
        return {"title": title, "publication_date": date, "cited_by_count": cited, "abstract_inverted_index": None}

    def test_keeps_recent_matching_papers_newest_first(self):
        field = {"name": "x", "keywords": ["agent"], "since": dt.date(2026, 9, 1), "max_papers": 2}
        works = [
            self.work("An agent for labs", "2026-10-01"),
            self.work("Old agent paper", "2026-01-01"),
            self.work("Unrelated", "2026-11-01"),
            self.work("Agent surveys", "2026-11-20", cited=5),
            self.work("Agent notes", "2026-11-20", cited=1),
            self.work("Future agent", "2027-01-01"),
        ]
        picked = radar.select_papers(works, field, dt.date(2026, 11, 28))
        self.assertEqual([w["title"] for w in picked], ["Agent surveys", "Agent notes"])

    def test_every_keyword_must_appear_from_the_start_of_a_word(self):
        self.assertTrue(radar.matches(self.work("Agentic language models", "2026-10-01"), ["agent", "language model"]))
        self.assertFalse(radar.matches(self.work("A new reagent for language models", "2026-10-01"), ["agent", "language model"]))
        self.assertFalse(radar.matches(self.work("Agents in labs", "2026-10-01"), ["agent", "language model"]))


class BriefTest(unittest.TestCase):
    def setUp(self):
        self.out = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.out, ignore_errors=True)

    def run_radar(self, *extra):
        with mock.patch.object(urllib.request, "urlopen", no_network):
            code = radar.main(["--out", str(self.out), "--today", TODAY, *extra])
        self.assertEqual(code, 0)
        path = self.out / f"brief-{TODAY}.md"
        self.assertTrue(path.exists(), "沒有寫出簡報")
        return path.read_text(encoding="utf-8")

    def test_writes_a_brief_from_the_sample_with_no_network(self):
        text = self.run_radar()
        self.assertIn("# 文獻雷達：", text)
        self.assertIn("存好的 OpenAlex 資料", text)
        self.assertGreaterEqual(text.count("\n### "), 1)

    def test_brief_shows_each_papers_abstract(self):
        # 摘要也拿來比對關鍵字，所以摘要拼回來以後，存好的資料裡有 10 篇符合（field.ini 的 max_papers）。
        text = self.run_radar()
        self.assertNotIn("（這篇沒有摘要）", text, "簡報裡有論文沒有摘要：rebuild_abstract 還沒寫好")
        self.assertEqual(text.count("\n### "), 10)

    def test_live_falls_back_to_the_sample_when_openalex_is_unreachable(self):
        text = self.run_radar("--live")
        self.assertIn("存好的 OpenAlex 資料", text)


class NoSecretsTest(unittest.TestCase):
    def test_live_query_sends_no_key_and_no_email(self):
        field = radar.load_field(HERE / "field.ini")
        url = radar.build_live_url(field, dt.date(2026, 11, 28))
        self.assertTrue(url.startswith("https://api.openalex.org/works?"))
        for bad in ("api_key", "mailto", "%40", "@"):
            self.assertNotIn(bad, url)


if __name__ == "__main__":
    unittest.main()
