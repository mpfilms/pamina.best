#!/usr/bin/env python3
"""Legt output/nach-datum/ an: Verknüpfungen auf alle Post-Ordner und -Texte,
benannt nach Sendedatum (z. B. "2026-12-28 Mo 18.30 Reel T15-R1").
Die echten Ordner output/<SLOT>/ bleiben unverändert, damit Skripte und
Warteschlange weiterlaufen. Einfach nach neuen Posts erneut starten.
Test-Reels (Vxx-Rn) erscheinen als Videodatei mit Sendetermin und Hook, z. B. "2026-12-30 Mi 10.30 Test-Reel V02-R3 Was packst
du ein ….mp4". Solange ein Test-Reel nicht eingeplant ist, steht "ENTWURF" davor (Pamina, 29.12.2026).
`warteschlange.py add` und `cancel` rufen das Script selbst auf."""
import datetime, json, re
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "output"
START = datetime.date(2026, 12, 14)  # Tag 1 des Plans
WT = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
ART = {"SN": ("09.00", "Story-Morgen"), "S": ("09.00", "Story"), "K": ("12.30", "Karussell"),
       "R1": ("18.30", "Reel"), "R2": ("18.30", "Reel"), "SP": ("19.00", "Story-Abend")}
HIGHLIGHTS = {"waldspiele": "2026-12-27", "ueber-mich": "2026-12-28", "mein-weg": "2026-12-29",
              "fragen": "2026-12-30", "anfangen": "2027-01-02", "draussen": "2027-01-03"}


def testreels():
    """[(Name, Slot)] der fertigen Test-Reels. Termin: Sendezeit aus der Musikliste (setzt das Einplanen), sonst aus dem Post."""
    liste = OUT.parent / "medien" / "musikliste.jsonl"
    termine = {u["slot"]: u for l in (liste.read_text(encoding="utf-8").splitlines() if liste.exists() else []) if l.strip()
               for u in json.loads(l).get("verwendet", [])}
    out = []
    for v in sorted(OUT.glob("V*-R*/reel.mp4")):
        slot, md = v.parent.name, OUT / f"{v.parent.name}.md"
        text = md.read_text(encoding="utf-8") if md.exists() else ""
        u, plan = termine.get(slot, {}), re.search(r"Tag/Format:\*\* \w+, (\d+)\.(\d+)\.(\d{4}).*?(\d\d):(\d\d)", text)
        if u.get("zeit"):
            d, zeit, wie = datetime.date.fromisoformat(u["datum"]), u["zeit"], ""
        elif plan:
            d, zeit, wie = datetime.date(int(plan[3]), int(plan[2]), int(plan[1])), f"{plan[4]}:{plan[5]}", "ENTWURF "
        else:
            continue
        h = re.search(r"\*\*Hook:\*\* „(.*?)“", text)
        hook = re.sub(r"\s+", " ", re.sub(r"[^\w ,-]", "", h[1])).strip()[:60].strip() if h else ""
        out.append((f"{d.isoformat()} {WT[d.weekday()]} {zeit.replace(':', '.')} {wie}Test-Reel {slot} {hook}".strip(), slot))
    return out


def main():
    view = OUT / "nach-datum"
    view.mkdir(parents=True, exist_ok=True)
    for p in view.iterdir():
        if p.is_symlink():
            p.unlink()
    n = 0
    for name, slot in testreels():
        (view / f"{name}.mp4").symlink_to(Path("..") / slot / "reel.mp4")
        if (OUT / f"{slot}.md").exists():
            (view / f"{name} Text.md").symlink_to(Path("..") / f"{slot}.md")
        n += 1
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
