"""Karussell mit Musik: Slide 1 als Video (Instagram), Facebook bekommt Bilder. Ohne Netz."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import musik  # noqa: E402
import publish  # noqa: E402
import render_karussell as rk  # noqa: E402
import render_story as rs  # noqa: E402
import warteschlange as w  # noqa: E402


class Ziele(unittest.TestCase):
    def test_instagram_mischt_video_und_bilder(self):
        calls = []

        def graph(method, path, token, **p):
            calls.append(p)
            return {"id": f"c{len(calls)}"}
        with mock.patch.multiple(publish, graph=graph, wait_ready=lambda *a, **k: None, AI_LABEL=False):
            publish.instagram("ig", "t", ["https://x/a.mp4", "https://x/b.jpg"], "cap", False)
        self.assertEqual((calls[0]["media_type"], calls[0]["video_url"]), ("VIDEO", "https://x/a.mp4"))
        self.assertEqual(calls[1]["image_url"], "https://x/b.jpg")
        self.assertNotIn("media_type", calls[1])
        self.assertEqual((calls[2]["media_type"], calls[2]["children"]), ("CAROUSEL", "c1,c2"))

    def test_facebook_bekommt_nur_bilder(self):
        got = {}
        row = {"slot": "T17-K", "kind": "karussell", "caption": "c", "urls": ["v.mp4", "b.jpg"], "cover_url": "a.jpg",
               "targets": ["ig", "fb"]}
        with mock.patch.multiple(publish, instagram=lambda i, t, u, c, p: got.update(ig=u) or {},
                                 facebook=lambda i, t, u, c, p: got.update(fb=u) or {}), \
                mock.patch.dict(w.ENV, {"IG_USER_ID": "ig", "FB_PAGE_ID": "fb"}):
            w.publish_row(row, "t", {"ki": False})
            self.assertEqual(got, {"ig": ["v.mp4", "b.jpg"], "fb": ["a.jpg", "b.jpg"]})
            w.publish_row({**row, "urls": ["a.jpg", "b.jpg"], "cover_url": None}, "t", {"ki": False})
            self.assertEqual(got["fb"], ["a.jpg", "b.jpg"])


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg fehlt")
class Rendern(unittest.TestCase):
    def test_video_entsteht_und_wird_eingeplant(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as td:
            t = Path(td)
            slides = t / "output" / "T17-K" / "slides"
            slides.mkdir(parents=True)
            for i in (1, 2, 3):
                Image.new("RGB", (1080, 1350), (90, 60 * i, 80)).save(slides / f"slide-{i}.png")
            m = t / "medien" / "musik"
            m.mkdir(parents=True)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=duration=40", str(m / "a.mp3")], check=True)
            with mock.patch.multiple(musik, ROOT=t, DIR=m, LIST=t / "medien" / "l.jsonl"), \
                    mock.patch.object(rs, "ROOT", t), mock.patch.object(rk, "ROOT", t), \
                    mock.patch.object(publish, "ROOT", t), mock.patch.object(w, "ROOT", t), \
                    mock.patch.object(sys, "argv", ["x", "T17-K", "--datum", "2026-12-30"]):
                self.assertEqual(w.prepare("T17-K", t)[2], None)  # ohne Video wie bisher
                musik.scan()
                rk.main()
                v = t / "output" / "T17-K" / "karussell-1.mp4"
                secs, b, h, ton = publish.video_daten(v)
                self.assertEqual((round(secs), b, h, ton), (10, 1080, 1350, True))
                self.assertEqual(musik.read_list()[0]["verwendet"][0]["slot"], "T17-K")
                kind, files, cover = w.prepare("T17-K", t)
                self.assertEqual([f.name for f in files], ["karussell-1.mp4", "slide-2.jpg", "slide-3.jpg"])
                self.assertEqual(cover.name, "slide-1.jpg")
                os.utime(slides / "slide-1.png", (v.stat().st_mtime + 5,) * 2)
                with self.assertRaises(publish.Fehler):  # Slide danach geändert
                    w.prepare("T17-K", t)


if __name__ == "__main__":
    unittest.main()
