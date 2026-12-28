#!/usr/bin/env python3
"""14-Tage-Content-Plan (Blaupause aus data/brand-dna.md / CLAUDE.md).

  plan.py generate [--force]      Gerüst erzeugen (Hook-Ideen bleiben erhalten, --force setzt sie zurück)
  plan.py slot T05-R1             Zeile als JSON ausgeben (auch: "5 reel1", "t3-k")
  plan.py set-hook T05-R1 "Idee"  Hook-Idee eintragen
  plan.py set-thema T04-S "Thema" Thema für einen Slot setzen ("" löscht es)
  plan.py themen [--neu]          Wunschthemen aus data/themen-wuensche.md auf freie Slots verteilen
                                  (--neu: alle Themen zurücksetzen und neu verteilen)
  plan.py show                    Tabelle ausgeben
  plan.py kalender [--anker 2026-11-09] [--von 2026-11-11] [--bis 2026-11-30] [--md DATEI]
                                  Plan auf echte Daten legen (Anker = Montag von Plan-Tag 1, wird gemerkt)

Regeln pamina.best (Pamina, 15.12.2026; gilt für Woche 1 = Tag 1-7 und Woche 2 = Tag 8-14):
- Start Montag. Pro Woche 7 Reels (täglich 18:30) + 2 Karussells (Mi „Waldspiel der Woche“, Sa „Mein Weg“, je 12:30).
- Säulen (data/brand-dna.md): Z Draussen-Alltag „Zeit statt Zeug“ · W Mein Weg · S Waldspiel der Woche.
  Reels: Mo Z · Di W · Mi Z · Do Z · Fr W (Sprech-Reel-Test) · Sa Z · So Z. → pro Woche Z 5 · W 3 · S 1.
- Stil: B-Roll (echte Aufnahmen mit Text-Hook) · Sprech (Pamina spricht, Test 1× pro Woche) · Karussell.
- Ausrichtung: Mein-Weg-Posts = Pitch (leiser Hinweis, Keyword erst, wenn in Meta eingerichtet), sonst Nurture.
  Verkauft wird in Storys und DMs; Storys postet Pamina selbst, sie stehen nicht im Plan.
- Reel-Typ: W-Reels (Di, Fr) = B „Schichten“, alle anderen Reels = A „Ein Satz“.
- Slide-Design: immer „foto“ (Text direkt aufs echte Foto, Weiss, roter Akzent).
"""
import datetime
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN = ROOT / "data" / "content-plan.md"
WISHES = ROOT / "data" / "themen-wuensche.md"
WEEKDAYS = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
FOCUS = {
    "Z": "Draussen-Alltag „Zeit statt Zeug“",
    "W": "Mein Weg",
    "S": "Waldspiel der Woche",
}
HEAD = "| Slot | Tag & Uhrzeit | Format & Typ | Fokus | Stil | Thema | Hook-Idee |"
SEP = "|---|---|---|---|---|---|---|"
COLS = ["slot", "tag", "fmt", "fokus", "stil", "thema", "hook"]
NO_THEME = "–"
OPEN = "(offen)"
KALENDER = ROOT / "data" / "kalender.json"
WD = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


CAROUSEL_DAYS = {3, 6, 10, 13}
STORY_TIME = "17:30"          # alte Einzel-Story (Txx-S), nur noch für bestehende Posts
STORY_NURTURE_TIME = "08:30"
STORY_PITCH_TIME = "20:30"
STORY_ERFOLG_TIME = "18:30"
ERFOLG_WEEKDAYS = {1, 5}      # Dienstag, Samstag (0 = Montag)
STORY_RE = re.compile(r"-S[NPEH]?$")


def slide_design(day):
    """pamina.best (15.12.2026): immer „foto“ – Text direkt auf Paminas echtem Foto, Weiss, roter Akzent."""
    return "foto"


FEED_TIME = "18:30"
CAROUSEL_TIME = "12:30"   # Mi + Sa zusätzlich zum Reel; zwei Posts nie zur selben Zeit
# Wochentag (0 = Montag) → (Säule Reel, Stil Reel, Säule Karussell oder None)
WEEK = {
    0: ("Z", "B-Roll", None),
    1: ("W", "B-Roll", None),
    2: ("Z", "B-Roll", "S"),
    3: ("Z", "B-Roll", None),
    4: ("W", "Sprech", None),
    5: ("Z", "B-Roll", "W"),
    6: ("Z", "B-Roll", None),
}


def build_rows():
    rows = []

    def row(slot, day, time, fmt, code, stil):
        ausr = "Pitch" if code == "W" else "Nurture"
        rows.append({"slot": slot, "tag": f"Tag {day} · {WEEKDAYS[(day - 1) % 7][:2]} · {time}",
                     "fmt": f"{fmt} · {ausr}", "fokus": f"{code}) {FOCUS[code]}", "stil": stil,
                     "thema": NO_THEME, "hook": OPEN})

    for day in range(1, 15):
        reel, stil, karussell = WEEK[(day - 1) % 7]
        if karussell:
            row(f"T{day:02d}-K", day, CAROUSEL_TIME, "Karussell", karussell, "Karussell")
        row(f"T{day:02d}-R1", day, FEED_TIME, "Reel 1", reel, stil)
    return rows


def parse_plan():
    if not PLAN.exists():
        return []
    rows = []
    for line in PLAN.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| T"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 6:  # alter Plan ohne Thema-Spalte
            cells.insert(5, NO_THEME)
        if len(cells) == 7:
            rows.append(dict(zip(COLS, cells)))
    return rows


def write_plan(rows):
    lines = [
        "# 14-Tage-Content-Plan pamina.best",
        "",
        "Start Montag · erzeugt mit `python3 scripts/plan.py generate`.",
        "Pro Woche: 7 Reels (täglich 18:30) + 2 Karussells (Mi Waldspiel, Sa Mein Weg, je 12:30). Storys postet Pamina selbst.",
        "Säulen: Z Draussen-Alltag „Zeit statt Zeug“ · W Mein Weg · S Waldspiel der Woche (siehe `data/brand-dna.md`).",
        "Stil: B-Roll (echte Aufnahmen mit Text-Hook) · Sprech (Pamina spricht, Test 1× pro Woche) · Karussell.",
        "Slide-Design: immer „foto“ (Text direkt aufs echte Foto, Montserrat Bold Italic in Weiss, roter Akzent).",
        "Themen aus `data/themen-wuensche.md` verteilt `python3 scripts/plan.py themen`.",
        "Einzelne Posts anfordern, z. B. „Reel von Tag 5“ (Slot `T05-R1`) oder „Karussell von Tag 3“ (`T03-K`).",
        "",
        HEAD,
        SEP,
    ]
    for r in rows:
        lines.append("| " + " | ".join(r[c] for c in COLS) + " |")
    PLAN.write_text("\n".join(lines) + "\n", encoding="utf-8")


def norm_slot(s):
    s = s.strip().lower().replace("_", "-")
    if re.fullmatch(r"v\d{2}-r[1-9]", s):  # Test-Reels, ausserhalb des 14-Tage-Plans
        return s.upper()
    m = re.match(r"^t?0*(\d{1,2})[-\s]*(?:r(?:eel)?\s*([12])|(k)(?:arussell)?|s(?:tory)?\s*-?\s*([npe])?)$", s)
    if not m:
        sys.exit(f"Unbekannter Slot: {s!r} (erwartet z. B. T05-R1, T03-K, T02-SN, T02-SP, T02-SE)")
    day = int(m.group(1))
    if m.group(2):
        return f"T{day:02d}-R{m.group(2)}"
    if m.group(3):
        return f"T{day:02d}-K"
    return f"T{day:02d}-S" + (m.group(4) or "").upper()


def cmd_generate(force):
    old = {} if force else {r["slot"]: r for r in parse_plan()}
    rows = build_rows()
    for r in rows:
        src = old.get(r["slot"])
        if not src and r["slot"].endswith(("-SN", "-SP")):  # alte Einzel-Story Txx-S → passende neue Story
            o = old.get(r["slot"][:-1])
            if o and o["fmt"].endswith("Pitch") == r["slot"].endswith("-SP"):
                src = o
        if src:
            r["hook"] = src["hook"]
            r["thema"] = src["thema"]
    write_plan(rows)
    print(f"Plan geschrieben: {PLAN.relative_to(ROOT)} ({len(rows)} Slots)")


def reel_typ(slot):
    """Reel-Typ: Mein-Weg-Reels (Di, Fr) = B „Schichten", alle anderen Reels = A „Ein Satz". Sonst None."""
    if not re.search(r"-R\d$", slot):
        return None
    return "B" if (int(slot[1:3]) - 1) % 7 in (1, 4) else "A"


def cmd_slot(arg):
    slot = norm_slot(arg)
    rows = {r["slot"]: r for r in parse_plan()}
    if slot not in rows:
        sys.exit(f"Slot {slot} nicht im Plan. Erst `python3 scripts/plan.py generate` ausführen.")
    r = rows[slot]
    day = int(slot[1:3])
    m = re.search(r"· (\w\w) · (\d\d:\d\d)", r["tag"])
    fmt, _, ausr = r["fmt"].partition(" · ")
    sunday = r["fokus"].startswith("Sunday")
    print(json.dumps({
        "slot": slot,
        "tag": day,
        "wochentag": WEEKDAYS[(day - 1) % 7],
        "uhrzeit": m.group(2) if m else None,
        "format": ("Karussell" if fmt.startswith("Karussell") else "Story-Erfolg" if fmt.startswith("Story-Erfolg")
                   else "Story-Sequenz" if fmt.startswith("Story") else "Reel"),
        "highlight": highlight_for(slot, None if r["thema"] == NO_THEME else r["thema"]),
        "woche": 1 if day <= 7 else 2,
        "slide_design": slide_design(day),
        "reel_nummer": int(fmt.split()[1]) if fmt.startswith("Reel") else None,
        "reel_typ": reel_typ(slot),
        "ausrichtung": ausr,
        "fokus": r["fokus"],
        "stil": r["stil"],
        "sunday_mode": sunday,
        "thema": None if r["thema"] == NO_THEME else r["thema"],
        "thema_hinweise": wish_hints(r["thema"]),
        "hook_idee": None if r["hook"] == OPEN else r["hook"],
    }, ensure_ascii=False, indent=2))


def cmd_set_hook(arg, text):
    slot = norm_slot(arg)
    rows = parse_plan()
    hit = [r for r in rows if r["slot"] == slot]
    if not hit:
        sys.exit(f"Slot {slot} nicht im Plan.")
    hit[0]["hook"] = text.replace("|", "/").replace("\n", " ").strip() or OPEN
    write_plan(rows)
    print(f"{slot}: Hook-Idee gesetzt")


def clean_cell(s):
    return s.replace("|", "/").replace("\n", " ").strip()


def read_wishes():
    """Tabelle aus data/themen-wuensche.md → [dict(thema, format, anzahl, tage, hinweise)]."""
    if not WISHES.exists():
        return []
    out = []
    for line in WISHES.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or line.startswith("|---") or line.startswith("| Thema |"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) < 5 or not c[0]:
            continue
        try:
            n = int(c[2])
        except ValueError:
            n = 1
        tage = [x.strip()[:2].capitalize() for x in re.split(r"[,/ ]+", c[3]) if x.strip()]
        out.append({"thema": clean_cell(c[0]), "format": c[1].strip().lower(), "anzahl": n,
                    "tage": tage, "hinweise": c[4]})
    return out


def wish_hints(thema):
    for w in read_wishes():
        if thema and w["thema"] == thema:
            return w["hinweise"]
    return None


def is_story(slot):
    return bool(STORY_RE.search(slot))


def slot_kind(slot):
    return "karussell" if slot.endswith("-K") else "story" if is_story(slot) else "reel"


# Highlights (Pamina, 2026-11-19): jede Story bekommt ein Ziel-Highlight; Pamina fügt sie in der App hinzu
HIGHLIGHTS = ["START", "Erfolg", "Über mich", "Ehrlich", "Fragen"]


def highlight_for(slot, thema=None):
    if slot.endswith("-SE"):
        return "Erfolg"
    if slot.endswith("-SP"):
        return "START"
    if slot.endswith(("-SN", "-S")) and thema:
        for h in HIGHLIGHTS:  # Thema „Highlight Über mich: …“ aus den Wunschthemen
            if thema.lower().startswith(f"highlight {h.lower()}"):
                return h
        if thema.lower().startswith("q&a"):
            return "Fragen"
        if thema.lower().startswith("community-einblick"):
            return "Erfolg"
    return "–" if is_story(slot) else None


def cmd_themen(reset):
    rows = parse_plan()
    if not rows:
        sys.exit("Noch kein Plan – erst `python3 scripts/plan.py generate`.")
    wishes = read_wishes()
    if not wishes:
        sys.exit(f"Keine Wunschthemen in {WISHES.relative_to(ROOT)}")
    if reset:
        for r in rows:
            r["thema"] = NO_THEME
    report = []
    for w in wishes:
        fmt = w["format"].split("-")[0]
        cands = [r for r in rows if r["thema"] == NO_THEME and (fmt.startswith("bel") or slot_kind(r["slot"]) == fmt)
                 and not r["fokus"].startswith("Sunday")
                 and not r["slot"].endswith(("-SE", "-SP"))]  # Story-Themen in die Nurture-Story; SP verkauft, SE zeigt Erfolge
        if w["tage"]:
            cands = [r for r in cands if WEEKDAYS[(int(r["slot"][1:3]) - 1) % 7][:2] in w["tage"]]
            pick = cands[:w["anzahl"]]
        else:  # gleichmässig über die 14 Tage verteilen
            k = len(cands)
            pick = [cands[round(i * k / w["anzahl"])] for i in range(w["anzahl"])] if k >= w["anzahl"] else cands
        for r in pick:
            r["thema"] = w["thema"]
        report.append(f"{w['thema'][:60]}: {', '.join(r['slot'] for r in pick) or 'kein freier passender Slot'}"
                      + ("" if len(pick) == w["anzahl"] else f" ({len(pick)}/{w['anzahl']})"))
    write_plan(rows)
    print("\n".join(report))


def cmd_set_thema(arg, text):
    slot = norm_slot(arg)
    rows = parse_plan()
    hit = [r for r in rows if r["slot"] == slot]
    if not hit:
        sys.exit(f"Slot {slot} nicht im Plan.")
    hit[0]["thema"] = clean_cell(text) or NO_THEME
    write_plan(rows)
    print(f"{slot}: Thema gesetzt")


def load_kalender():
    return json.loads(KALENDER.read_text(encoding="utf-8")) if KALENDER.exists() else {}


def plan_tag(datum, anker):
    """Datum → Plan-Tag 1-14 (Anker = Montag von Tag 1; danach läuft der 14-Tage-Zyklus weiter)."""
    return (datum - anker).days % 14 + 1


def cmd_kalender(args):
    import argparse
    ap = argparse.ArgumentParser(prog="plan.py kalender")
    ap.add_argument("--anker")
    ap.add_argument("--von")
    ap.add_argument("--bis")
    ap.add_argument("--md")
    a = ap.parse_args(args)
    kal = load_kalender()
    if a.anker:
        anker = datetime.date.fromisoformat(a.anker)
        if anker.weekday() != 0:
            sys.exit("Der Anker muss ein Montag sein (Plan-Tag 1 = Montag).")
        kal["anker"] = anker.isoformat()
    if not kal.get("anker"):
        sys.exit("Noch kein Anker: plan.py kalender --anker <Montag von Plan-Tag 1>")
    if a.von:
        kal["von"] = a.von
    if a.bis:
        kal["bis"] = a.bis
    KALENDER.write_text(json.dumps(kal, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    anker = datetime.date.fromisoformat(kal["anker"])
    von = datetime.date.fromisoformat(kal.get("von") or kal["anker"])
    bis = datetime.date.fromisoformat(kal.get("bis") or (von + datetime.timedelta(days=13)).isoformat())
    rows = parse_plan()
    if not rows:
        sys.exit("Kein Plan: python3 scripts/plan.py generate")
    by_day = {}
    for r in rows:
        by_day.setdefault(int(r["slot"][1:3]), []).append(r)
    lines = [f"# Kalender @zeit.reichtum · {von.strftime('%d.%m.')}–{bis.strftime('%d.%m.%Y')}", "",
             f"Plan-Tag 1 = Montag {anker.strftime('%d.%m.%Y')}; der 14-Tage-Plan läuft danach im Kreis weiter.",
             "Fotos: Wochen-Pool der Kalenderwoche (Skill woche-vorbereiten). Videos: Monats-Pool (Skill videos-monat).",
             "Reel-Typ: A = „Ein Satz“ (morgens), B = „Schichten“ (abends).", "",
             "| Datum | Zeit | Slot | Format & Typ | Reel-Typ | Fokus | Stil | Thema | Medien | Hook-Idee |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    weeks = {}
    d = von
    while d <= bis:
        tag = plan_tag(d, anker)
        y, kw, _ = d.isocalendar()
        weeks.setdefault(f"{y}-KW{kw:02d}", set()).add(1 if tag <= 7 else 2)
        for r0 in sorted(by_day.get(tag, []), key=lambda r: r["tag"].split("·")[-1]):
            zeit = r0["tag"].split("·")[-1].strip()
            r = r0
            # Tausch: kalender.json {"tausch": {"2026-11-19 T04-R2": "T02-R2"}} – an diesem Datum und dieser Uhrzeit läuft der andere Slot
            neu = (kal.get("tausch") or {}).get(f"{d.isoformat()} {r0['slot']}")
            if neu:
                r = next((x for x in rows if x["slot"] == neu), r0)
            typ = reel_typ(r["slot"]) or "–"
            fokus = r["fokus"].split(")")[0] if ")" in r["fokus"] else "–" if r["fokus"] == "–" else "Sonntag"
            if r["slot"].endswith(("-R1", "-R2")):
                med = f"Video {d.year}-{d.month:02d} + Titelbild KW{kw:02d}"
            elif r["slot"].endswith("-K"):
                med = f"2 Fotos KW{kw:02d}"
            elif r["slot"].endswith("-SE"):
                med = "Erfolg aus medien/erfolge/"
            else:
                med = f"Foto KW{kw:02d}"
            lines.append(f"| {WD[d.weekday()]} {d.strftime('%d.%m.')} | {zeit} | {r['slot']} | {r['fmt']} | {typ} | "
                         f"{fokus} | {r['stil']} | {r['thema']} | {med} | {r['hook']} |")
        d += datetime.timedelta(days=1)
    lines += ["", "## Medien-Wochen", ""]
    for k, pws in weeks.items():
        lines.append(f"- {k}: Plan-Woche {', '.join(map(str, sorted(pws)))} → "
                     + " / ".join(f"`python3 scripts/media.py init {k} --plan-woche {pw}`" for pw in sorted(pws)))
    text = "\n".join(lines) + "\n"
    if a.md:
        Path(a.md).write_text(text, encoding="utf-8")
        print(f"Geschrieben: {a.md}")
    else:
        print(text)


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    cmd = argv[1]
    if cmd == "generate":
        cmd_generate("--force" in argv)
    elif cmd == "slot" and len(argv) >= 3:
        cmd_slot(" ".join(argv[2:]))
    elif cmd == "set-hook" and len(argv) == 4:
        cmd_set_hook(argv[2], argv[3])
    elif cmd == "set-thema" and len(argv) == 4:
        cmd_set_thema(argv[2], argv[3])
    elif cmd == "themen":
        cmd_themen("--neu" in argv)
    elif cmd == "kalender":
        cmd_kalender(argv[2:])
    elif cmd == "show":
        print(PLAN.read_text(encoding="utf-8") if PLAN.exists() else "Noch kein Plan.")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
