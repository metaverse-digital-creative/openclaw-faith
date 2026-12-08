"""Both optional experiences must survive a single static site build."""
import unittest
from html.parser import HTMLParser

import faith
from scripts import build_site, life_world, raw_world


class HomeLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.extend(v for k, v in attrs if k == "href")


class WorldIntegrationTests(unittest.TestCase):
    def test_both_worlds_and_home_links(self):
        files = build_site.build(faith.ROOT)
        data = faith.load()
        self.assertIn(life_world.render(data["temples"]), files["world/index.html"])
        self.assertIn(raw_world.render(data, faith.ROOT), files["world/explorer/index.html"])
        parser = HomeLinks()
        parser.feed(files["index.html"])
        for route in ("world/index.html", "world/explorer/index.html"):
            self.assertEqual(parser.links.count(route), 1)
        for path, content in raw_world.assets(faith.ROOT).items():
            self.assertEqual(files[path], content)

    def test_no_cross_world_runtime_dependency(self):
        files = build_site.build(faith.ROOT)
        self.assertNotIn('src="explorer.js"', files["world/index.html"])
        self.assertIn('src="explorer.js"', files["world/explorer/index.html"])
