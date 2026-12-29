import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import musik  # noqa: E402
import plan  # noqa: E402
import publish  # noqa: E402
import testreels as t  # noqa: E402
import warteschlange as w  # noqa: E402

BASIS = {"reach": 192, "watch": 5000, "anzahl": 241, "datum": "2026-12-24"}


class FakeRest:
    def __init__(self, rows):
        self.rows = rows
        self.posted = []

    def call(self, method, path, body=None, params=None, prefer=None):
        params = params or {}
        if method == "POST":
            self.posted.append(body)
            return None

        def match(r):
            for k, v in params.items():
                op, _, val = v.partition(".")
                if k in ("select", "order", "limit"):
                    continue
                if op == "eq" and str(r.get(k)) != val:
                    return False
                if op == "lte" and not r[k] <= val:
                    return False
                if op == "lt" and not r[k] < val:
                    return False
                if op == "cs" and val.strip("{}") not in r[k]:
                    return False
                if op == "in" and str(r.get(k)) not in val.strip("()").split(","):
                    return False
            return True
        hit = [r for r in self.rows if match(r)]
        if method == "PATCH":
            for r in hit:
                r.update(body)
        return [dict(r) for r in hit]


class MitFakes(unittest.TestCase):
    def setUp(self):
        self.orig = {n: getattr(publish, n) for n in
                     ("graph", "wait_ready", "Storage", "facebook_video", "read_caption", "AI_LABEL")}
        self.orig_w = (w.Rest, w.prepare)
        self.calls, self.fb = [], []
        self.fehler = None

        def graph(method, path, token, **p):
            self.calls.append((method, path, p))
            if self.fehler and path.endswith("/media"):
                raise publish.Fehler(self.fehler)
            if path.endswith("/insights"):
                return {"data": [{"name": k, "values": [{"value": 5}]} for k in p["metric"].split(",")]}
            return {"id": f"id{len(self.calls)}", "permalink": "https://www.instagram.com/reel/x/"}

        class S:
            paths = ["p"]
            def upload(s, f, slot): return "https://x/" + Path(f).name
            def verify(s, u): pass
            def cleanup(s): pass
        publish.graph, publish.wait_ready, publish.Storage = graph, lambda *a, **k: None, S
        publish.facebook_video = lambda *a, **k: self.fb.append(a) or {"video_id": "1"}
        publish.read_caption = lambda slot: "Werbung 🤍"
        w.ENV.update({"IG_USER_ID": "ig", "FB_PAGE_ID": "pg", "META_SYSTEM_TOKEN": "tok"})

    def tearDown(self):
        for n, f in self.orig.items():
            setattr(publish, n, f)
        w.Rest, w.prepare = self.orig_w

    def row(self, **k):
        return {"id": 1, "slot": "V01-R1", "kind": "reel", "publish_at": "2027-01-04T17:30:00Z", "caption": "c",
                "urls": ["u"], "cover_url": None, "targets": ["ig-test"], "paths": [], "status": "pending", "attempts": 0,
                "result": {"ki": False}, "error": None, "updated_at": "2027-01-03T10:00:00Z", **k}

    def container(self):
        return [p for m, path, p in self.calls if m == "POST" and path == "ig/media"]

    def run_queue(self, rows, now="2027-01-04T17:40:00Z"):
        rest = FakeRest(rows)
        w.Rest = lambda: rest
        return w.cmd_run(now)


class VeroeffentlichenTest(MitFakes):
    def test_testreel_nur_instagram_mit_trial_params(self):
        rows = [self.row()]
        self.assertEqual(self.run_queue(rows), 0)
        c, = self.container()
        self.assertEqual(json.loads(c["trial_params"]), {"graduation_strategy": "MANUAL"})
        self.assertNotIn("share_to_feed", c)
        self.assertEqual(self.fb, [])
        self.assertEqual(rows[0]["status"], "done")

    def test_normales_reel_bleibt_normal(self):
        self.run_queue([self.row(slot="T18-R1", targets=["ig", "fb"])])
        c, = self.container()
        self.assertNotIn("trial_params", c)
        self.assertEqual(c["share_to_feed"], "true")
        self.assertEqual(len(self.fb), 1)

    def test_ablehnung_postet_nie_normal(self):
        self.fehler = "Meta: Invalid parameter trial_params"
        rows = [self.row(result={"ki": True})]
        self.assertEqual(self.run_queue(rows), 1)
        self.assertTrue(self.container())
        self.assertTrue(all("trial_params" in c for c in self.container()))
        self.assertFalse(any(path.endswith("media_publish") for _, path, _ in self.calls))

    def test_ki_kennzeichnung_aus_der_warteschlange(self):
        self.run_queue([self.row()])
        self.assertNotIn("is_ai_generated", self.container()[0])
        self.calls.clear()
        self.run_queue([self.row(result={"ki": True})])
        self.assertEqual(self.container()[0]["is_ai_generated"], "true")
        self.calls.clear()
        self.run_queue([self.row(slot="T99-R1", targets=["ig"], result={})])  # alte Zeilen: Standard an
        self.assertEqual(self.container()[0]["is_ai_generated"], "true")


class EinplanenTest(MitFakes):
    def setUp(self):
        super().setUp()
        # eigene, leere Musikliste: nie die echte lesen oder verändern
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, musik, "LIST", musik.LIST)
        musik.LIST = Path(tmp.name) / "musikliste.jsonl"
        self.addCleanup(setattr, w, "nach_datum_ansicht", w.nach_datum_ansicht)
        w.nach_datum_ansicht = lambda: None

    def add(self, slot, targets):
        rest = FakeRest([])
        w.Rest = lambda: rest
        w.prepare = lambda s, tmp: ("reel", [Path("reel.mp4")], None)
        w.cmd_add(slot, "2027-01-04 18:30", targets)
        return rest.posted[0]

    def test_v_slot_wird_testreel(self):
        self.assertEqual(self.add("V01-R1", ["ig", "fb"])["targets"], ["ig-test"])
        self.assertEqual(self.add("V01-R1", ["ig"])["targets"], ["ig-test"])

    def test_gewinner_darf_auf_facebook(self):
        self.assertEqual(self.add("V01-R1", ["fb"])["targets"], ["fb"])

    def test_normaler_slot_unveraendert(self):
        row = self.add("T18-R1", ["ig", "fb"])
        self.assertEqual(row["targets"], ["ig", "fb"])
        self.assertIn("ki", row["result"])

    def test_slotnamen(self):
        self.assertEqual(plan.norm_slot("v01-r2"), "V01-R2")
        self.assertEqual(plan.norm_slot("Tag5 R1".replace("Tag", "T")), "T05-R1")
        for s in ("T01-R1", "V1-R1", "V01-K", "V01-R1x"):
            self.assertFalse(publish.ist_testreel(s))


class MessenTest(MitFakes):
    def done(self, **res):
        return self.row(status="done", result={"instagram": {"media_id": "m1"},
                                              "veroeffentlicht_am": "2027-01-04T20:00:00Z", **res})

    def test_erst_nach_72_stunden_ab_veroeffentlichung(self):
        rows = [self.done()]
        self.assertEqual(t.messen_faellige(FakeRest(rows), "tok", "2027-01-07T19:00:00Z"), 0)  # 72 h ab Plan, 71 ab Post
        self.assertEqual(t.messen_faellige(FakeRest(rows), "tok", "2027-01-07T20:00:00Z"), 1)
        self.assertEqual(rows[0]["result"]["messung"]["reach"], 5)
        self.assertEqual(rows[0]["result"]["instagram"]["media_id"], "m1")
        self.assertEqual(t.messen_faellige(FakeRest(rows), "tok", "2027-01-08T20:00:00Z"), 0)  # nur einmal

    def test_messfehler_stoppt_posten_nicht(self):
        orig, t.messen_faellige = t.messen_faellige, lambda *a: 1 / 0
        try:
            self.assertEqual(self.run_queue([self.row()]), 0)
        finally:
            t.messen_faellige = orig

    def test_einzelabruf_wenn_eine_kennzahl_fehlt(self):
        def graph(method, path, token, metric):
            if "reels_skip_rate" in metric:
                raise publish.Fehler("nicht erlaubt")
            return {"data": [{"name": metric, "values": [{"value": 7}]}]}
        publish.graph = graph
        m = t.messen("m1", "tok")
        self.assertEqual(m["reach"], 7)
        self.assertNotIn("reels_skip_rate", m)


class UrteilTest(unittest.TestCase):
    def u(self, reach, watch=5000, **k):
        return t.urteil({"reach": reach, "ig_reels_avg_watch_time": watch, **k}, BASIS)[0]

    def test_urteile(self):
        self.assertEqual(self.u(60, comments=5), "zu wenig Daten")
        self.assertEqual(self.u(400, comments=1, shares=1), "Gewinner")
        self.assertEqual(self.u(1500), "Reichweite ohne Reaktion")
        self.assertEqual(self.u(150, 3000), "nicht zeigen")
        self.assertEqual(self.u(200, comments=1), "offen")

    def test_hook_vergleich(self):
        m = lambda skip, reach=200: {"reach": reach, "reels_skip_rate": skip}
        self.assertIn("bester Hook: V01-R2", t.hook_vergleich([("V01-R1", m(60)), ("V01-R2", m(40))]))
        self.assertIn("kein klarer", t.hook_vergleich([("V01-R1", m(45)), ("V01-R2", m(40))]))
        self.assertIn("nicht möglich", t.hook_vergleich([("V01-R1", m(60)), ("V01-R2", m(40, 50))]))

    def test_basis_nur_normale_tagesdateien(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "data" / "private" / "insights"
            p.mkdir(parents=True)
            reel = lambda r: {"media_product_type": "REELS", "insights": {"reach": r, "ig_reels_avg_watch_time": 5000}}
            (p / "2026-12-24.json").write_text(json.dumps({"beitraege": [reel(100), reel(200), reel(900)]}))
            (p / "vollhistorie-2026-12-07.json").write_text("{}")
            orig, publish.ROOT = publish.ROOT, Path(d)
            try:
                self.assertEqual(t.basis()["reach"], 200)
            finally:
                publish.ROOT = orig


if __name__ == "__main__":
    unittest.main()
