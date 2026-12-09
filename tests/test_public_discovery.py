import pathlib
import unittest
import xml.etree.ElementTree as ET

PUBLIC = pathlib.Path(__file__).resolve().parents[1] / "public"
ORIGIN = "https://maxwell-operations-toolkit.vercel.app"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9",
      "h": "http://www.w3.org/1999/xhtml"}


class PublicDiscoveryTests(unittest.TestCase):
    def test_sitemap_lists_only_existing_public_pages(self):
        urls = ET.parse(PUBLIC / "sitemap.xml").findall("s:url", NS)
        expected = {ORIGIN + "/": "index.html", ORIGIN + "/workload.html": "workload.html",
                    ORIGIN + "/workload-zh.html": "workload-zh.html"}
        locations = [u.findtext("s:loc", namespaces=NS) for u in urls]
        self.assertEqual(len(locations), len(expected))
        self.assertEqual(set(locations), set(expected))
        for file in expected.values():
            self.assertTrue((PUBLIC / file).is_file())
        for u in urls[1:]:
            self.assertEqual({a.get("hreflang"): a.get("href") for a in u.findall("h:link", NS)},
                             {"en": ORIGIN + "/workload.html", "zh-CN": ORIGIN + "/workload-zh.html"})

    def test_robots_and_ai_navigation_preserve_scope(self):
        robots = (PUBLIC / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("Sitemap: " + ORIGIN + "/sitemap.xml", robots)
        guide = (PUBLIC / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("not live commercial quotations", guide)
        self.assertIn("not evidence of search indexing", guide)
        self.assertIn("separate commercial enquiry pathway", guide)
