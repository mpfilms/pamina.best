"""Tests für scripts/musik.py und die Musik-Mischung in render_reel.py (mit synthetischen Tönen, ohne echte Musik)."""
import datetime
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import musik  # noqa: E402
import render_reel as rr  # noqa: E402

HAVE_FFMPEG = shutil.which("ffmpeg") and shutil.which("ffprobe")


def tone(path, secs, freq=330):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"sine=frequency={freq}:duration={secs}",
                    str(path)], check=True)


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg fehlt")
class Musik(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self._old = (musik.ROOT, musik.DIR, musik.LIST)
        musik.ROOT, musik.DIR, musik.LIST = t, t / "medien" / "musik", t / "medien" / "musikliste.jsonl"
        musik.DIR.mkdir(parents=True)
        for i, secs in enumerate((35, 35, 25)):
            tone(musik.DIR / f"Stueck {i}.mp3", secs, 300 + i * 50)
        musik.scan()

    def tearDown(self):
        musik.ROOT, musik.DIR, musik.LIST = self._old
        self.tmp.cleanup()

    def test_scan_names_and_segments(self):
        recs = musik.read_list()
        self.assertEqual([r["id"] for r in recs], ["M01", "M02", "M03"])
        self.assertEqual([len(musik.segments(r)) for r in recs], [3, 3, 2])
        self.assertTrue(recs[0]["datei"].startswith("medien/musik/M01_"))

    def test_same_track_not_on_neighbour_days(self):
        d = datetime.date(2026, 11, 18)
        a = musik.pick("T03-R1", d.isoformat())
        musik.use("T03-R1", a["id"], a["start"], d.isoformat())
        b = musik.pick("T04-R1", (d + datetime.timedelta(days=1)).isoformat())
        self.assertNotEqual(a["id"], b["id"])

    def test_segment_pause_30_days(self):
        d = datetime.date(2026, 11, 18)
        used = set()
        for i in range(8):  # genau 8 Abschnitte vorhanden (3+3+2)
            day = (d + datetime.timedelta(days=i * 2)).isoformat()
            p = musik.pick(f"T{i:02d}-R1", day)
            self.assertIsNotNone(p, i)
            self.assertNotIn((p["id"], p["start"]), used)
            used.add((p["id"], p["start"]))
            musik.use(f"T{i:02d}-R1", p["id"], p["start"], day)
        # alle Abschnitte benutzt und jünger als 30 Tage → nichts frei; nach 30 Tagen wieder alles frei
        self.assertIsNone(musik.pick("T20-R1", (d + datetime.timedelta(days=17)).isoformat()))
        self.assertIsNotNone(musik.pick("T21-R1", (d + datetime.timedelta(days=60)).isoformat()))

    def test_leiser_anfang_wird_uebersprungen(self):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                        "sine=frequency=440:duration=35,volume='if(lt(t,2),0,1)':eval=frame",
                        str(musik.DIR / "Leise.mp3")], check=True)
        musik.scan()
        rec = next(r for r in musik.read_list() if "leise" in r["datei"].lower())
        self.assertTrue(musik.leiser_anfang(rec, 0))
        self.assertGreater(musik.erster_abschnitt(rec), 0)
        laut = musik.read_list()[0]
        self.assertFalse(musik.leiser_anfang(laut, 0))
        self.assertEqual(musik.erster_abschnitt(laut), 0)

    def test_neuer_ausschnitt_weit_weg_vom_alten(self):
        a = musik.pick("T01-R1", "2026-11-01")
        musik.use("T01-R1", a["id"], a["start"], "2026-11-01")
        later = None
        for i, day in enumerate(("2026-11-05", "2026-11-09", "2026-11-13")):
            p = musik.pick(f"T0{i + 2}-R1", day)
            musik.use(f"T0{i + 2}-R1", p["id"], p["start"], day)
            if p["id"] == a["id"]:
                later = p
                break
        self.assertIsNotNone(later)
        self.assertGreaterEqual(abs(later["start"] - a["start"]), 20)

    def test_same_slot_gets_same_segment(self):
        d = "2026-11-18"
        a = musik.pick("T03-R1", d)
        musik.use("T03-R1", a["id"], a["start"], d)
        again = musik.pick("T03-R1", d)
        self.assertEqual((a["id"], a["start"]), (again["id"], again["start"]))


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg fehlt")
class Mix(unittest.TestCase):
    def test_music_is_mixed_into_reel_audio(self):
        with tempfile.TemporaryDirectory() as td:
            t = Path(td)
            vid, mus, out = t / "v.mp4", t / "m.mp3", t / "out.mp4"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=gray:s=720x1280:d=3",
                            "-f", "lavfi", "-i", "sine=frequency=500:duration=3", "-shortest", str(vid)], check=True)
            tone(mus, 12)
            cmd = rr.ffmpeg_cmd(vid, [], "original", 3.0, out, True, (mus, 1.0, -12.0), 1.0)
            r = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                                "stream=codec_name,channels", "-of", "csv=p=0", str(out)], capture_output=True, text=True)
            self.assertIn("aac", p.stdout)
            # ohne Musik bleibt es beim Originalton
            cmd2 = rr.ffmpeg_cmd(vid, [], "original", 3.0, t / "o2.mp4", True)
            self.assertEqual(subprocess.run(cmd2, capture_output=True, text=True).returncode, 0)


class SaeulenRegel(unittest.TestCase):
    """Bedingte Stücke nur für ihre Säule (Pamina, 16.12.2026; Automatik 18.12.2026)."""
    R = {
        "M01": {"stimmung": "bedingt: nur S Waldspiel, ruhiger Teil; hell, schnelle Hi-Hats"},
        "M02": {"stimmung": "passt: warmer Beat ~103 BPM; Z Draussen-Alltag, S Waldspiel"},
        "M03": {"stimmung": "bedingt: nur ruhiger Anfang, W Mein Weg; steigert sich später episch"},
        "M04": {"stimmung": "bedingt: nur humorvolle Hof-Momente (Z); Western-Klang"},
        "M06": {"stimmung": "bedingt: selten, W Mein Weg; Piano, kaum Beat"},
    }

    def test_saeule_aus_post(self):
        self.assertEqual(musik.saeule_aus_post("- **Fokus:** W) Mein Weg"), "W")
        self.assertEqual(musik.saeule_aus_post("- **Fokus:** Z) Draussen"), "Z")
        self.assertIsNone(musik.saeule_aus_post("kein Fokus"))

    def test_erlaubt(self):
        e = lambda mid, s: musik.erlaubt(self.R[mid], s)
        self.assertTrue(e("M01", "S")); self.assertFalse(e("M01", "Z")); self.assertFalse(e("M01", "W"))
        self.assertTrue(e("M02", "Z")); self.assertTrue(e("M02", "W")); self.assertTrue(e("M02", None))
        self.assertTrue(e("M03", "W")); self.assertFalse(e("M03", "Z"))
        for s in ("Z", "W", "S", None):
            self.assertFalse(e("M04", s))  # nur mit ausdrücklichem --musik M04
        self.assertTrue(e("M06", "W")); self.assertFalse(e("M06", "S"))
        self.assertFalse(e("M03", None))  # bedingt und Säule unbekannt → nicht automatisch

    def test_regel_flags(self):
        self.assertTrue(musik.regel(self.R["M03"])["nur_anfang"])
        self.assertTrue(musik.regel(self.R["M06"])["selten"])
        self.assertFalse(musik.regel(self.R["M02"])["selten"])


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg fehlt")
class SaeulenPick(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self._old = (musik.ROOT, musik.DIR, musik.LIST)
        musik.ROOT, musik.DIR, musik.LIST = t, t / "medien" / "musik", t / "medien" / "musikliste.jsonl"
        musik.DIR.mkdir(parents=True)
        for i in range(3):
            tone(musik.DIR / f"Stueck {i}.mp3", 65, 300 + i * 50)
        musik.scan()
        recs = musik.read_list()
        recs[0]["stimmung"] = "bedingt: nur S Waldspiel"
        recs[1]["stimmung"] = "bedingt: nur ruhiger Anfang, W Mein Weg"
        recs[2]["stimmung"] = "bedingt: nur humorvolle Hof-Momente (Z)"
        musik.write_list(recs)

    def tearDown(self):
        musik.ROOT, musik.DIR, musik.LIST = self._old
        self.tmp.cleanup()

    def test_pick_nach_saeule(self):
        self.assertEqual(musik.pick("T01-R1", "2026-12-19", saeule="S")["id"], "M01")
        w = musik.pick("T02-R1", "2026-12-19", saeule="W")
        self.assertEqual(w["id"], "M02")
        self.assertLess(w["start"], musik.ANFANG_SEK)  # nur der ruhige Anfang
        self.assertIsNone(musik.pick("T03-R1", "2026-12-19", saeule="Z"))  # M04-artig: nie automatisch


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg fehlt")
class Abwechslung(unittest.TestCase):
    """Pamina, 29.12.2026: Clips schneiden und wirklich abwechseln."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self._old = (musik.ROOT, musik.DIR, musik.LIST)
        musik.ROOT, musik.DIR, musik.LIST = t, t / "medien" / "musik", t / "medien" / "musikliste.jsonl"
        musik.DIR.mkdir(parents=True)
        for i in range(4):
            tone(musik.DIR / f"Stueck {i}.mp3", 45, 300 + i * 50)
        musik.scan()

    def tearDown(self):
        musik.ROOT, musik.DIR, musik.LIST = self._old
        self.tmp.cleanup()

    def test_schneiden(self):
        n = len(list(musik.DIR.glob("*.mp3")))
        musik.schneiden()
        musik.schneiden()  # zweimal: keine doppelten Clips
        clips = list((musik.DIR / "clips").glob("M01-*.m4a"))
        rec = musik.read_list()[0]
        self.assertEqual(len(clips), len(rec["abschnitte"]))
        self.assertGreaterEqual(len(clips), 3)
        self.assertTrue(all(b - a >= musik.SEG for a, b in zip(rec["abschnitte"], rec["abschnitte"][1:])))
        self.assertAlmostEqual(musik.duration(clips[0]), 10, delta=0.2)
        self.assertEqual(len(list(musik.DIR.glob("*.mp3"))), n)
        musik.scan()
        self.assertEqual(len(musik.read_list()), 4)  # Clips werden nicht als neue Lieder aufgenommen

    def test_schnittstelle_auf_einsatz_nicht_in_stille(self):
        k = [-60.0] * 30 + [-15.0] * 120 + [-60.0] * 40
        self.assertEqual(musik.schnittstellen(k), [3.0])

    def test_viele_posts_pro_tag(self):
        letzte, gesehen = None, set()
        for tag in range(2):
            for i, zeit in enumerate(("10:30", "12:30", "14:30", "18:30", "20:30")):
                d, slot = f"2026-12-{10 + tag}", f"V{tag}{i}-R1"
                p = musik.pick(slot, d, zeit=zeit)
                self.assertIsNotNone(p)
                self.assertNotEqual(p["id"], letzte)
                self.assertNotIn((p["id"], p["start"]), gesehen)
                musik.use(slot, p["id"], p["start"], d); musik.termin(slot, d, zeit)
                self.assertEqual(musik.pruefen(slot, d, zeit), [])
                letzte = p["id"]; gesehen.add((p["id"], p["start"]))

    def test_pruefen_und_gleiches_lied(self):
        musik.use("V01-R1", "M01", 0, "2026-12-10"); musik.termin("V01-R1", "2026-12-10", "10:30")
        musik.use("T10-R1", "M02", 0, "2026-12-10")
        self.assertEqual(musik.pruefen("T10-R1", "2026-12-10", "18:30"), [])
        recs = musik.read_list(); recs[1]["gleich_wie"] = "M01"; musik.write_list(recs)
        self.assertIn("dasselbe Lied", musik.pruefen("T10-R1", "2026-12-10", "18:30")[0])
        musik.use("T20-R1", "M01", 5, "2026-12-20")
        self.assertIn("derselbe Ausschnitt", musik.pruefen("T20-R1", "2026-12-20", "18:30")[-1])
        self.assertEqual(musik.pruefen("T99-K", "2026-12-20"), [])  # Post ohne Musik

    def test_story_braucht_langes_stueck(self):
        recs = musik.read_list(); recs[2]["dauer"] = 90.0; musik.write_list(recs)
        self.assertEqual(musik.pick("T01-SN", "2026-12-10", laenge=60)["id"], "M03")

    def test_festes_stueck_neuer_ausschnitt(self):
        musik.use("T01-R1", "M01", 0, "2026-12-01")
        rec = musik.read_list()[0]
        self.assertEqual(musik.bester_abschnitt(rec, "T02-R1"), 30)
        self.assertEqual(musik.bester_abschnitt(rec, "T01-R1"), 0)

    def test_warteschlange_lehnt_ab(self):
        import warteschlange as w
        musik.use("V01-R1", "M01", 0, "2026-12-10"); musik.use("V01-R2", "M01", 20, "2026-12-10")
        with self.assertRaises(w.Fehler):
            w.musik_pruefen("V01-R2", "2026-12-10 18:30")
        w.musik_pruefen("V01-R2", "2026-12-10 18:30", musik_egal=True)


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg fehlt")
class ReelCheck(unittest.TestCase):
    def test_check_reel_accepts_vertical_and_rejects_landscape(self):
        import publish
        with tempfile.TemporaryDirectory() as td:
            t = Path(td)
            ok, bad = t / "ok.mp4", t / "bad.mp4"
            for f, size in ((ok, "720x1280"), (bad, "1280x720")):
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=gray:s={size}:d=4",
                                "-f", "lavfi", "-i", "sine=duration=4", "-shortest", str(f)], check=True)
            orig_root = publish.ROOT
            publish.ROOT = t
            try:
                secs, w, h, ton = publish.check_reel(ok)
                self.assertTrue(ton and (w, h) == (720, 1280))
                with self.assertRaises(publish.Fehler):
                    publish.check_reel(bad)
            finally:
                publish.ROOT = orig_root
