"""Tests für scripts/radar_discovery.py (ohne Netz)."""
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import radar_discovery as rd  # noqa: E402

LISTE = """| Handle | Feld | Land | Grösse | Warum | Status | Aufgenommen am |
|---|---|---|---|---|---|---|
| biohof_paulsen | A | DE | gross | x | aktiv | 2026-12-09 |
| stephanie.hamal | A | – | klein | x | ruht · **ersetzt am 2026-12-09** durch melis | 2026-12-09 |
| melis_garden.familylife | A | DE | klein | x | aktiv | 2026-12-09 |
Text ohne Tabelle
"""


class Discovery(unittest.TestCase):
    def test_parse_liste_ohne_ersetzte(self):
        self.assertEqual(rd.parse_liste(LISTE), ["biohof_paulsen", "melis_garden.familylife"])

    def test_summarize(self):
        now = datetime(2026, 12, 25, tzinfo=timezone.utc)
        d = {"username": "x", "followers_count": 1000, "media_count": 50, "biography": "a\nb",
             "media": {"data": [
                 {"timestamp": "2026-12-24T10:00:00+0000", "media_product_type": "REELS",
                  "like_count": 10, "comments_count": 4, "permalink": "p1", "caption": "eins"},
                 {"timestamp": "2026-12-20T10:00:00+0000", "media_product_type": "FEED",
                  "like_count": 20, "comments_count": 30, "permalink": "p2", "caption": "zwei"},
                 {"timestamp": "2026-11-01T10:00:00+0000", "media_product_type": "REELS",
                  "comments_count": 0, "permalink": "p3"},
             ]}}
        s = rd.summarize(d, now)
        self.assertEqual(s["posts_14t"], 2)
        self.assertEqual(s["reels_14t"], 1)
        self.assertEqual(s["letzter_post"], "2026-12-24")
        self.assertEqual(s["kommentare_median"], 4)
        self.assertEqual(s["likes_median"], 15)
        self.assertEqual(s["top_kommentare"]["link"], "p2")
        self.assertFalse(s["fenster_voll"])
        self.assertEqual(s["bio"], "a / b")

    def test_rate_limit(self):
        self.assertTrue(rd.is_rate_limit("Meta: (#4) Application request limit reached (Code 4/None)"))
        self.assertFalse(rd.is_rate_limit("Meta: Cannot find user (Code 110/2207013)"))

    def test_summarize_ohne_posts(self):
        s = rd.summarize({"username": "leer", "followers_count": 5}, datetime.now(timezone.utc))
        self.assertIsNone(s["letzter_post"])
        self.assertIsNone(s["kommentare_median"])


if __name__ == "__main__":
    unittest.main()
