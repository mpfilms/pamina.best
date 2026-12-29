import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import nach_datum as nd  # noqa: E402


class TestReelAnsicht(unittest.TestCase):
    def test_termin_und_entwurf(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "output"
            for s in ("V02-R3", "V05-R1"):
                (out / s).mkdir(parents=True)
                (out / s / "reel.mp4").write_bytes(b"x")
            (out / "V02-R3.md").write_text("- **Tag/Format:** Donnerstag, 31.12.2026, Test-Reel, ca. 10:30\n**Hook:** „Was packst du ein?“\n")
            (out / "V05-R1.md").write_text("- **Tag/Format:** Freitag, 1.1.2027, Test-Reel, ca. 10:30\n**Hook:** „Der Vorsatz: weg.“\n")
            (out / "T17-R1").mkdir()
            (out.parent / "medien").mkdir()
            (out.parent / "medien" / "musikliste.jsonl").write_text(json.dumps(
                {"id": "M1", "verwendet": [{"slot": "V02-R3", "datum": "2026-12-30", "start": 0, "zeit": "10:30"},
                                           {"slot": "V05-R1", "datum": "2027-01-01", "start": 0}]}) + "\n")
            with mock.patch.object(nd, "OUT", out):
                nd.main()
                nd.main()  # wiederholbar
            names = {p.name for p in (out / "nach-datum").iterdir()}
            self.assertIn("2026-12-30 Mi 10.30 Test-Reel V02-R3 Was packst du ein.mp4", names)  # echte Sendezeit vor dem Post
            self.assertIn("2027-01-01 Fr 10.30 ENTWURF Test-Reel V05-R1 Der Vorsatz weg.mp4", names)
            self.assertIn("2026-12-30 Mi 18.30 Reel T17-R1", names)
            self.assertTrue((out / "nach-datum" / "2026-12-30 Mi 10.30 Test-Reel V02-R3 Was packst du ein.mp4").exists())


if __name__ == "__main__":
    unittest.main()
