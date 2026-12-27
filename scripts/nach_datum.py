#!/usr/bin/env python3
"""Legt output/nach-datum/ an: Verknüpfungen auf alle Post-Ordner und -Texte,
benannt nach Sendedatum (z. B. "2026-12-28 Mo 18.30 Reel T15-R1").
Die echten Ordner output/<SLOT>/ bleiben unverändert, damit Skripte und
Warteschlange weiterlaufen. Einfach nach neuen Posts erneut starten."""
import datetime, re
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "output"
START = datetime.date(2026, 12, 14)  # Tag 1 des Plans
WT = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
ART = {"SN": ("09.00", "Story-Morgen"), "S": ("09.00", "Story"), "K": ("12.30", "Karussell"),
       "R1": ("18.30", "Reel"), "R2": ("18.30", "Reel"), "SP": ("19.00", "Story-Abend")}
HIGHLIGHTS = {"waldspiele": "2026-12-27", "ueber-mich": "2026-12-28", "mein-weg": "2026-12-29",
              "fragen": "2026-12-30", "anfangen": "2027-01-02", "draussen": "2027-01-03"}


def main():
    view = OUT / "nach-datum"
    view.mkdir(exist_ok=True)
    for p in view.iterdir():
        if p.is_symlink():
            p.unlink()
    n = 0
    for p in sorted(OUT.iterdir()):
        m = re.fullmatch(r"T(\d\d)-(SN|SP|K|R1|R2|S)(\.md)?", p.name)
        if not m:
            continue
        d = START + datetime.timedelta(days=int(m.group(1)) - 1)
        zeit, art = ART[m.group(2)]
        name = f"{d.isoformat()} {WT[d.weekday()]} {zeit} {art} T{m.group(1)}-{m.group(2)}"
        (view / (name + (" Text.md" if m.group(3) else ""))).symlink_to(Path("..") / p.name)
        n += 1
    for ordner, datum in HIGHLIGHTS.items():
        if (OUT / "highlights" / ordner).is_dir():
            d = datetime.date.fromisoformat(datum)
            (view / f"{datum} {WT[d.weekday()]} Highlight {ordner}").symlink_to(Path("..") / "highlights" / ordner)
            n += 1
    print(f"{n} Verknüpfungen in {view}")


if __name__ == "__main__":
    main()
