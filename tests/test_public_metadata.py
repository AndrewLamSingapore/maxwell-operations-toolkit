import json
from html.parser import HTMLParser
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1] / "public"
ORIGIN = "https://maxwell-operations-toolkit.vercel.app"

class Head(HTMLParser):
    def __init__(self):
        super().__init__(); self.meta = {}; self.links = []; self.structured = []; self.ld = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta": self.meta[a.get("property", a.get("name"))] = a.get("content")
        if tag == "link": self.links.append(a)
        if tag == "script" and a.get("type") == "application/ld+json": self.ld = True
    def handle_endtag(self, tag):
        if tag == "script": self.ld = False
    def handle_data(self, data):
        if self.ld: self.structured.append(json.loads(data))

class PublicMetadataTests(unittest.TestCase):
    def test_canonical_social_schema_and_language_parity(self):
        for file, path, lang in [("index.html", "/", "en"), ("workload.html", "/workload.html", "en"), ("workload-zh.html", "/workload-zh.html", "zh-CN")]:
            with self.subTest(file=file):
                head = Head(); head.feed((ROOT / file).read_text(encoding="utf-8"))
                canonical = [a["href"] for a in head.links if a.get("rel") == "canonical"]
                self.assertEqual(canonical, [ORIGIN + path])
                self.assertEqual(head.meta["og:url"], canonical[0])
                self.assertEqual(head.meta["twitter:image"], head.meta["og:image"])
                self.assertTrue((ROOT / head.meta["og:image"].rsplit("/", 1)[-1]).is_file())
                self.assertEqual(head.structured[0]["url"], canonical[0])
                self.assertEqual(head.structured[0]["inLanguage"], lang)
                if file != "index.html":
                    self.assertEqual({a["hreflang"]: a["href"] for a in head.links if a.get("rel") == "alternate"}, {"en": ORIGIN + "/workload.html", "zh-CN": ORIGIN + "/workload-zh.html"})
