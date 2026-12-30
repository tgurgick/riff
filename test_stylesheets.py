from html.parser import HTMLParser
from pathlib import Path
import unittest
from urllib.parse import unquote, urlsplit


class StylesheetLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "link" and "stylesheet" in (attrs.get("rel") or "").lower().split():
            self.hrefs.append(attrs.get("href"))


class StylesheetTests(unittest.TestCase):
    def test_each_page_links_to_an_existing_local_stylesheet(self):
        root = Path(__file__).resolve().parent
        pages = sorted(root.glob("*.html"))
        self.assertTrue(pages, "No HTML pages found")
        for page in pages:
            with self.subTest(page=page.name):
                links = StylesheetLinks()
                links.feed(page.read_text(encoding="utf-8"))
                links.close()
                self.assertTrue(links.hrefs, "No stylesheet links found")
                for href in links.hrefs:
                    self.assertTrue(href, "Stylesheet link is missing its href")
                    url = urlsplit(href)
                    self.assertTrue(url.path and not (url.scheme or url.netloc), href)
                    path = unquote(url.path)
                    target = root / path.lstrip("/") if path.startswith("/") else page.parent / path
                    self.assertTrue(target.is_file(), f"Missing stylesheet: {href}")
