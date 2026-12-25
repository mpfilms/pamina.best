#!/usr/bin/env python3
"""Nischen-Radar: fremde Business-/Creator-Accounts über die Meta-Business-Discovery messen.

Nur lesend (GET). Kein Browser, keine Anmeldung nötig. Schlüssel kommt aus .env
(IG_USER_ID, META_SYSTEM_TOKEN) und wird nie ausgegeben.

  python3 scripts/radar_discovery.py --liste            # aktive Accounts der Beobachtungsliste
  python3 scripts/radar_discovery.py mama.verdient …     # einzelne Handles
  Optionen: --limit 20 (letzte n Posts) · --out DATEI · --tage 14

Ergebnis: data/private/nischen-radar/discovery-<Datum>.json (privat, nie im Repo).
Accounts, die Meta nicht findet (privat oder persönliches Konto), stehen mit
"nicht_gefunden": true drin und müssen im Browser gemessen oder markiert werden.
Aufrufe fremder Reels liefert Meta nicht; die bleiben Browser-Arbeit.
Meldet Meta ein Abfragelimit, bricht das Skript ab und markiert den Rest als
„nicht gemessen (Meta-Abfragelimit)“ (später erneut oder im Browser messen).
"""
import argparse
import json
import re
import statistics
import sys
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LISTE = ROOT / "data" / "private" / "nischen-radar" / "beobachtungsliste.md"
OUT_DIR = ROOT / "data" / "private" / "nischen-radar"


def parse_liste(text):
    """Handles der aktiven Accounts (erste Tabellenspalte), ohne ersetzte."""
    handles = []
    for line in text.splitlines():
        if not line.startswith("|") or line.startswith("|---") or "ersetzt am" in line:
            continue
        first = line.strip("|").split("|")[0].strip().strip("`*@ ")
        if first.lower() in ("handle", "") or not re.fullmatch(r"[A-Za-z0-9._]+", first):
            continue
        handles.append(first)
    return handles


def _ts(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S%z")


def summarize(d, now, tage=14):
    """Kennzahlen aus einer business_discovery-Antwort (reine Funktion, testbar)."""
    media = (d.get("media") or {}).get("data", [])
    recent = [m for m in media if (now - _ts(m["timestamp"])).days < tage]
    com = [m.get("comments_count") or 0 for m in media]
    likes = [m["like_count"] for m in media if m.get("like_count") is not None]
    top = max(media, key=lambda m: m.get("comments_count") or 0, default=None)
    f = d.get("followers_count") or 0
    return {
        "handle": d.get("username"),
        "follower": d.get("followers_count"),
        "posts_gesamt": d.get("media_count"),
        "bio": (d.get("biography") or "")[:160].replace("\n", " / "),
        "letzter_post": media[0]["timestamp"][:10] if media else None,
        f"posts_{tage}t": len(recent),
        f"reels_{tage}t": sum(1 for m in recent if m.get("media_product_type") == "REELS"),
        "fenster_voll": len(recent) == len(media) and len(media) > 0,  # Limit erreicht → evtl. mehr Posts
        "kommentare_median": statistics.median(com) if com else None,
        "likes_median": statistics.median(likes) if likes else None,
        "kommentare_pro_100_follower": round(100 * statistics.median(com) / f, 2) if com and f else None,
        "top_kommentare": {
            "n": top.get("comments_count"), "datum": top["timestamp"][:10], "link": top.get("permalink"),
            "caption_anfang": (top.get("caption") or "")[:120].replace("\n", " / "),
        } if top else None,
    }


def is_rate_limit(msg):
    """Meta-Abfragelimit (Codes 4, 17, 32, 613): dann später erneut versuchen."""
    return bool(re.search(r"\(Code (4|17|32|613)/", msg)) or "request limit" in msg.lower()


def fetch(handle, limit):
    sys.path.insert(0, str(ROOT / "scripts"))
    import publish
    ig, tok = publish.ENV.get("IG_USER_ID"), publish.ENV.get("META_SYSTEM_TOKEN")
    if not ig or not tok:
        raise SystemExit("IG_USER_ID oder META_SYSTEM_TOKEN fehlt in .env")
    fields = (f"business_discovery.username({handle}){{username,biography,followers_count,media_count,"
              f"media.limit({limit}){{caption,media_product_type,media_type,timestamp,like_count,comments_count,permalink}}}}")
    return publish.graph("GET", ig, tok, fields=fields)["business_discovery"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("handles", nargs="*")
    ap.add_argument("--liste", action="store_true", help="aktive Accounts der Beobachtungsliste messen")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--tage", type=int, default=14)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    handles = list(a.handles)
    if a.liste:
        if not LISTE.exists():
            raise SystemExit(f"{LISTE.relative_to(ROOT)} fehlt")
        handles += parse_liste(LISTE.read_text(encoding="utf-8"))
    if not handles:
        ap.error("Handles oder --liste angeben")
    now = datetime.now(timezone.utc)
    rows = []
    limit_hit = False
    for h in dict.fromkeys(handles):
        if limit_hit:  # Meta-Abfragelimit: nicht weiter anfragen, Rest markieren
            rows.append({"handle": h, "nicht_gefunden": False, "fehler": "nicht gemessen (Meta-Abfragelimit)"})
            continue
        try:
            rows.append(summarize(fetch(h, a.limit), now, a.tage))
        except SystemExit:
            raise
        except Exception as e:  # publish.Fehler ist bereits geschwärzt
            msg = str(e)[:200]
            rows.append({"handle": h, "nicht_gefunden": "cannot be found" in msg or "2207013" in msg, "fehler": msg})
            limit_hit = is_rate_limit(msg)
    out = Path(a.out) if a.out else OUT_DIR / f"discovery-{date.today().isoformat()}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"datum": now.isoformat(timespec="seconds"), "accounts": rows},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    for r in rows:
        if "fehler" in r:
            print(f"{r['handle']}: {'nicht gefunden (Browser)' if r['nicht_gefunden'] else 'Fehler: ' + r['fehler']}")
        else:
            print(f"{r['handle']}: {r['follower']} Follower · letzter Post {r['letzter_post']} · "
                  f"{r[f'posts_{a.tage}t']} Posts/{a.tage} T · Kommentare Median {r['kommentare_median']}")
    print(f"→ {out}")


if __name__ == "__main__":
    main()
