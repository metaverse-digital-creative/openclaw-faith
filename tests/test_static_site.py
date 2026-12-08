import copy
import json
import posixpath
import unittest
from html.parser import HTMLParser
from pathlib import Path

import faith
from scripts import build_site as site


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
    def handle_starttag(self, tag, attrs):
        for k,v in attrs:
            if k in ("href","src"):
                self.links.append(v)


class SiteTests(unittest.TestCase):
    def setUp(self):
        self.files=site.build(faith.ROOT)
    def test_deterministic_and_required_pages(self):
        self.assertEqual(self.files,site.build(faith.ROOT))
        for path in ("index.html","temples/index.html","contributors/index.html","contributors/CHAOWEICHIU/index.html","style.css",".nojekyll"):
            self.assertIn(path,self.files)
        for t in faith.load()["temples"]:
            if t["status"] != "rejected":
                for lang in site.FILENAMES.values():
                    self.assertIn(f'temples/{t["id"]}/{lang}',self.files)
    def test_all_relative_links_resolve(self):
        for path,content in self.files.items():
            if not path.endswith(".html"):
                continue
            parser=Links()
            parser.feed(content)
            for href in parser.links:
                if href.startswith("https://github.com/"):
                    continue
                self.assertFalse(href.startswith(("/", "http", "javascript:")))
                self.assertIn(posixpath.normpath(posixpath.join(posixpath.dirname(path),href)), self.files)
    def test_no_raw_evidence_or_drive_urls(self):
        self.assertTrue(all(p.endswith((".html",".css")) or p in {"widgets/overview-light.svg", "widgets/overview-dark.svg", "widgets/rankings-light.svg", "widgets/rankings-dark.svg"} or p in {"world/explorer/explorer.js", "world/explorer/vendor/three.module.min.js", "world/explorer/vendor/three.core.min.js", "world/explorer/vendor/OrbitControls.js", "world/explorer/vendor/LICENSE.txt"} or p==".nojekyll" for p in self.files))
        self.assertNotIn("drive.google.com", "".join(self.files.values()))
        self.assertNotIn("docs.google.com", "".join(self.files.values()))
    def test_community_widgets(self):
        for name in ("overview-light", "overview-dark", "rankings-light", "rankings-dark"):
            self.assertIn(f"widgets/{name}.svg", self.files)
        self.assertIn("widgets/overview-light.svg", self.files["index.html"])

    def test_unknown_dates_remain_unknown(self):
        content=self.files["contributors/CHAOWEICHIU/index.html"]
        self.assertIn("到訪日期：待確認",content)
        self.assertIn("此日期不是實際旅行日期",content)
    def test_reject_unsafe_profile_manifest(self):
        p=json.loads((faith.ROOT/"site/contributors.json").read_text())
        for key,value in (("handle","../escape"),("places",[{"id":"../../private"}]),("private_gps","secret")):
            bad=copy.deepcopy(p)
            bad[0][key]=value
            with self.assertRaises(ValueError):
                site.validate_profiles(bad,faith.ROOT)
    def test_escape_html(self):
        self.assertNotIn("<script>",site.card("<script>","&","index.html"))
