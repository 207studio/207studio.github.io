import json
import unittest
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = json.loads((ROOT / "_products/constellation-download.json").read_text())
ITEMS = {item["os"]: item for item in DATA["downloads"]}
PAGES = {"en": ROOT / "constellation-app/index.html", "ko": ROOT / "ko/constellation/index.html"}
BASE = "https://github.com/207studio/constellation-releases/releases/latest/download"


class ConstellationDownloadTest(unittest.TestCase):
    def test_each_system_links_its_steady_file(self):
        files = {"mac": "Constellation-mac-arm64.zip", "windows": "Constellation-windows-x64-setup.exe"}
        self.assertEqual({os: item["href"] for os, item in ITEMS.items()}, {os: f"{BASE}/{name}" for os, name in files.items()})
        self.assertEqual(DATA["checksums"]["href"], f"{BASE}/SHA256SUMS")
        for lang, page in PAGES.items():
            html = unescape(page.read_text())
            self.assertIn(f'data-tt-main href="{ITEMS["mac"]["href"]}"', html)
            self.assertIn(DATA["checksums"]["href"], html)
            for item in ITEMS.values():
                self.assertIn(f'href="{item["href"]}" data-tt-os="{item["os"]}"', html)
                self.assertIn(item["button"][lang], html)
                self.assertIn(item["detail"][lang], html)
            self.assertIn(ITEMS["windows"]["note"][lang], html)
            self.assertIn('src="/assets/tt-download.js?v=', html)

    def test_home_lists_constellation_as_available(self):
        apps = json.loads((ROOT / "_products/apps.json").read_text())["apps"]
        app = next(a for a in apps if a["id"] == "byeolchae")
        self.assertEqual(app["status"], "available")
        for lang, home in (("en", ROOT / "index.html"), ("ko", ROOT / "ko/index.html")):
            route = app["page"]["href_ko" if lang == "ko" else "href"]
            self.assertIn(f'href="{route}"', home.read_text())
            self.assertIn(f"https://207studio.dev{route}", (ROOT / "sitemap.xml").read_text())


if __name__ == "__main__":
    unittest.main()
