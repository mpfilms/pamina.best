#!/usr/bin/env python3
"""Gibt einem Karussell Musik: Slide 1 wird ein 10-Sekunden-Video mit Lied, die übrigen Slides bleiben Bilder.

    python3 scripts/render_karussell.py T17-K [--datum 2026-12-30]     # Lied automatisch (Regeln in musik.py)
    python3 scripts/render_karussell.py T17-K --musik M14              # bestimmtes Lied, frischer Ausschnitt

Instagram gibt Bilder-Karussells beim automatischen Posten keinen Ton, Videos im Karussell aber schon (Pamina, 29.12.2026).
Ergebnis: output/<slot>/karussell-1.mp4 in der Grösse der Slide (Text und Foto unverändert). publish.py und warteschlange.py
nehmen es automatisch für Instagram; Facebook bekommt weiterhin alle Slides als Bilder. Datei löschen = wieder ohne Musik.
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import musik  # noqa: E402
import render_story as rs  # noqa: E402

ROOT = musik.ROOT


def main():
    from PIL import Image
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slot")
    ap.add_argument("--musik", default="auto", help="auto | M## (Standard auto)")
    ap.add_argument("--datum", help="YYYY-MM-DD (Sendetag, Standard heute)")
    a = ap.parse_args()
    if "-K" not in a.slot:
        sys.exit("Nur für Karussells (Slot Txx-K)")
    slide = rs.slides_of(a.slot)[0]
    w, h = (x // 2 * 2 for x in Image.open(slide).size)
    rec, start = rs.choose_music(a.slot, musik.SEG, a.datum, a.musik)
    out = ROOT / "output" / a.slot / "karussell-1.mp4"
    c = rs.cmd(slide, out, ROOT / rec["datei"], start, musik.SEG, musik.MUSIK_ZIEL_DB - rec.get("laut_db", -18.0), True, True, (w, h))
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"ffmpeg-Fehler: {r.stderr.strip()[-500:]}")
    musik.use(a.slot, rec["id"], start, a.datum)
    print(f"{out.relative_to(ROOT)}: {w}x{h}, {musik.SEG:.0f} s, Musik {rec['id']} ab {start:.0f} s")


if __name__ == "__main__":
    main()
