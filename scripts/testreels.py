#!/usr/bin/env python3
"""Test-Reels (Instagram „Trial Reels“) messen und auswerten. Postet nichts.

    python3 scripts/testreels.py status            # alle Test-Reels: geplant, läuft, gemessen
    python3 scripts/testreels.py auswertung        # Urteil je Test-Reel und Vergleich je Runde (72-Stunden-Werte)
    python3 scripts/testreels.py auswertung V01    # nur Runde V01
    python3 scripts/testreels.py auswertung --live # aktuelle Werte statt der 72-Stunden-Werte (Zwischenstand, kein Urteil)

Slots: V<Runde>-R<Variante>, z. B. V01-R1 und V01-R2 (gleiches Thema, anderer Hook und anderer Einstieg).
Einplanen: scripts/warteschlange.py add V01-R1 --at "…". Der GitHub-Lauf misst jedes Test-Reel einmal nach 72 Stunden
und legt die Werte in publish_queue.result.messung ab, damit alle im gleichen Alter verglichen werden.
Vergleichswert ist der Median der normalen Reels aus dem neuesten data/private/insights/<Datum>.json (wird nur gelesen).
Gibt nie einen Schlüssel oder Token aus.
"""
import argparse
import datetime
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish  # noqa: E402

TABLE = "publish_queue"
MESSEN_NACH_STUNDEN = 72    # Instagram beurteilt Test-Reels selbst nach den ersten 72 Stunden
KENNZAHLEN = ["reach", "views", "likes", "comments", "saved", "shares", "ig_reels_avg_watch_time", "reels_skip_rate"]

# Faustregeln für einen kleinen Account, keine Statistik
MIN_REICHWEITE = 100        # darunter ist jedes Urteil Zufall
GEWINNER_FAKTOR = 1.5       # Reichweite gegenüber dem Median der normalen Reels
MIN_REAKTIONEN = 2          # Kommentare + Speichern + Teilen: Reichweite allein bringt keine Mamas
SKIP_ABSTAND = 10.0         # Prozentpunkte Unterschied, ab denen ein Hook als besser gilt


def zeit(iso):
    return datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))


def alter_stunden(row, now):
    """Stunden seit der Veröffentlichung (nicht seit der geplanten Zeit, der Lauf kommt oft später)."""
    start = (row.get("result") or {}).get("veroeffentlicht_am") or row["publish_at"]
    return (zeit(now) - zeit(start)).total_seconds() / 3600


def messen(media_id, token):
    """Kennzahlen eines Reels. Lehnt Meta eine Kennzahl ab, werden sie einzeln geholt; Fehlendes bleibt weg."""
    def lesen(metric):
        d = publish.graph("GET", f"{media_id}/insights", token, metric=metric)
        return {x["name"]: (x.get("values") or [{}])[0].get("value", (x.get("total_value") or {}).get("value"))
                for x in d.get("data", [])}
    try:
        return lesen(",".join(KENNZAHLEN))
    except publish.Fehler:
        out, letzter = {}, None
        for k in KENNZAHLEN:
            try:
                out.update(lesen(k))
            except publish.Fehler as e:
                letzter = e
        if not out:
            raise letzter
        return out


def testreels(rest, status=None):
    params = {"targets": "cs.{ig-test}", "select": "id,slot,publish_at,status,result,error", "order": "publish_at.asc"}
    if status:
        params["status"] = f"eq.{status}"
    return rest.call("GET", TABLE, params=params) or []


def messen_faellige(rest, token, now):
    """Vom GitHub-Lauf aufgerufen: misst veröffentlichte Test-Reels einmal, sobald sie 72 Stunden alt sind.
    Gibt keine Zahlen aus (die Protokolle des Repos sind öffentlich)."""
    n = 0
    for r in testreels(rest, "done"):
        res = dict(r.get("result") or {})
        mid = (res.get("instagram") or {}).get("media_id")
        if not mid or res.get("messung") or alter_stunden(r, now) < MESSEN_NACH_STUNDEN:
            continue
        try:
            werte = messen(mid, token)
        except publish.Fehler as e:
            print(f"  {r['slot']}: Messung nicht möglich, nächster Lauf versucht es wieder: {publish.redact(e)[:160]}")
            continue
        res["messung"] = {**werte, "alter_stunden": round(alter_stunden(r, now)), "gemessen_am": now}
        rest.call("PATCH", TABLE, {"result": res}, params={"id": f"eq.{r['id']}"}, prefer="return=minimal")
        print(f"  {r['slot']}: Test-Reel nach 72 Stunden gemessen")
        n += 1
    return n


# ---------- Auswertung ----------
def basis():
    """Median der normalen Reels aus dem neuesten Insights-Abruf oder None."""
    files = sorted((publish.ROOT / "data" / "private" / "insights").glob("20??-??-??.json"))
    if not files:
        return None
    d = json.loads(files[-1].read_text(encoding="utf-8"))
    ins = [m.get("insights") or {} for m in d.get("beitraege", []) if m.get("media_product_type") == "REELS"]
    ins = [i for i in ins if i.get("reach")]
    if not ins:
        return None
    return {"reach": statistics.median(i["reach"] for i in ins),
            "watch": statistics.median(i.get("ig_reels_avg_watch_time") or 0 for i in ins),
            "anzahl": len(ins), "datum": files[-1].stem}


def reaktionen(m):
    return sum(m.get(k) or 0 for k in ("comments", "saved", "shares"))


def urteil(m, b):
    """(Urteil, Begründung) für ein gemessenes Test-Reel."""
    reach, watch, re_ = m.get("reach") or 0, m.get("ig_reels_avg_watch_time") or 0, reaktionen(m)
    if reach < MIN_REICHWEITE:
        return "zu wenig Daten", f"nur {reach} erreichte Konten"
    if not b:
        return "kein Vergleichswert", "erst scripts/insights.py laufen lassen"
    if reach >= GEWINNER_FAKTOR * b["reach"]:
        if re_ >= MIN_REAKTIONEN:
            return "Gewinner", f"Reichweite {reach} (Median {b['reach']:.0f}), {re_} Reaktionen"
        return "Reichweite ohne Reaktion", f"Reichweite {reach}, aber nur {re_} Kommentare/Speichern/Teilen"
    if reach < b["reach"] and watch < b["watch"] and re_ < MIN_REAKTIONEN:
        return "nicht zeigen", f"Reichweite {reach} und Wiedergabe {watch / 1000:.1f} s unter dem Median"
    return "offen", f"Reichweite {reach}, {re_} Reaktionen: kein klares Signal"


def hook_vergleich(runde):
    """Vergleicht die Hooks einer Runde ([(slot, messung)]) über die Absprungrate in den ersten 3 Sekunden."""
    gut = [(s, m["reels_skip_rate"]) for s, m in runde
           if m.get("reels_skip_rate") is not None and (m.get("reach") or 0) >= MIN_REICHWEITE]
    if len(gut) < 2:
        return "Hook-Vergleich nicht möglich (weniger als 2 Varianten mit genug Daten)"
    gut.sort(key=lambda x: x[1])
    (s1, a), (_, z) = gut[0], gut[1]
    if z - a < SKIP_ABSTAND:
        return f"kein klarer Hook-Sieger (Absprung in den ersten 3 s: {', '.join(f'{s} {v:.0f} %' for s, v in gut)})"
    return f"bester Hook: {s1} ({a:.0f} % springen in den ersten 3 s ab, die nächste Variante {z:.0f} %)"


def cmd_status(rest, now):
    rows = testreels(rest)
    if not rows:
        print("Noch keine Test-Reels.")
    for r in rows:
        res = r.get("result") or {}
        if r["status"] != "done":
            stand = f"{r['status']}, geplant {r['publish_at']}" + (f", FEHLER: {r['error'][:120]}" if r.get("error") else "")
        elif res.get("messung"):
            stand = "gemessen, bereit für die Auswertung"
        else:
            stand = f"läuft seit {alter_stunden(r, now):.0f} Stunden (Messung nach {MESSEN_NACH_STUNDEN})"
        print(f"{r['slot']}  {stand}  {(res.get('instagram') or {}).get('link') or ''}")


def cmd_auswertung(rest, runde, live, token):
    b = basis()
    print(f"Vergleich: Median von {b['anzahl']} normalen Reels, Reichweite {b['reach']:.0f}, Wiedergabe "
          f"{b['watch'] / 1000:.1f} s (Stand {b['datum']})" if b else "Kein Vergleichswert: data/private/insights/ ist leer.")
    runden = {}
    for r in testreels(rest, "done"):
        if runde and not r["slot"].startswith(runde.upper() + "-"):
            continue
        res = r.get("result") or {}
        mid = (res.get("instagram") or {}).get("media_id")
        m = messen(mid, token) if live and mid else res.get("messung")
        runden.setdefault(r["slot"][:3], []).append((r["slot"], m))
    if not runden:
        print("Keine veröffentlichten Test-Reels" + (f" in Runde {runde}" if runde else "") + ".")
    for v, eintraege in sorted(runden.items()):
        print(f"\nRunde {v}")
        for slot, m in eintraege:
            if not m:
                print(f"  {slot}: noch nicht gemessen (nach {MESSEN_NACH_STUNDEN} Stunden)")
                continue
            skip = m.get("reels_skip_rate")
            print(f"  {slot}: Reichweite {m.get('reach', '-')}, Aufrufe {m.get('views', '-')}, "
                  f"Wiedergabe {(m.get('ig_reels_avg_watch_time') or 0) / 1000:.1f} s, "
                  f"Absprung 3 s {f'{skip:.0f} %' if skip is not None else '-'}, Kommentare {m.get('comments', '-')}, "
                  f"gespeichert {m.get('saved', '-')}, geteilt {m.get('shares', '-')}")
            if live:
                continue
            u, warum = urteil(m, b)
            print(f"      → {u}: {warum}")
        if not live:
            print("  " + hook_vergleich([(s, m) for s, m in eintraege if m]))
    if live:
        print("\nZwischenstand, kein Urteil: Entschieden wird mit den Werten nach 72 Stunden.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    p = sub.add_parser("auswertung")
    p.add_argument("runde", nargs="?", help="z. B. V01")
    p.add_argument("--live", action="store_true")
    a = ap.parse_args()
    import warteschlange
    rest = warteschlange.Rest()
    if a.cmd == "status":
        cmd_status(rest, warteschlange.now_iso())
    else:
        if a.live and not publish.ENV.get("META_SYSTEM_TOKEN"):
            raise publish.Fehler("META_SYSTEM_TOKEN fehlt in .env")
        cmd_auswertung(rest, a.runde, a.live, publish.ENV.get("META_SYSTEM_TOKEN"))


if __name__ == "__main__":
    try:
        main()
    except publish.Fehler as e:
        print(f"\nFEHLER: {publish.redact(e)}", file=sys.stderr)
        sys.exit(1)
