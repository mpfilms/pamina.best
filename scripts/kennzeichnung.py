"""Werbe-Kennzeichnung der Captions (Pamina, 28.12.2026).

- Post mit Angebot („Kommentiere WEG“, Link, Workshop, Kurs, Info-Video …): erste Zeile exakt „Werbung 🤍“.
- Reiner Themen-Post (Reise, Alltag, Träume): kein „Werbung“ vorne, dafür als letzte Zeile der Transparenz-Hinweis.
  „Werbung 🤍“ vorne bleibt auch dort erlaubt.
"""
import re

HEADER = "Werbung 🤍"
TRANSPARENZ = "Transparenz: Auf diesem Kanal empfehle ich auch Angebote mit Partnerlinks. 🤍"
ANGEBOT = re.compile(
    r"\bWEG\b|(?i:https?://|\bwww\.|\blinks?\b|"
    r"\bworkshops?\b|\b(?:online-?|video-?)?kurs(?:e|es)?\b|\binfo-?videos?\b|\berklärvideos?\b|\bfahrplan\b|\brabatt\b"
    r"|\bpartnerlinks?\b|\b(?:wo)?mit (?:was )?ich angefangen habe\b|\bwie ich angefangen habe\b)")


def angebot(text):
    """Erste Fundstelle eines Angebots im Text (ohne den Transparenz-Hinweis) oder None."""
    m = ANGEBOT.search(text.replace(TRANSPARENZ, ""))
    return m.group(0) if m else None


def fehler(caption):
    """Fehlermeldung zur Kennzeichnung einer Feed-Caption oder None."""
    zeilen = [z.strip() for z in caption.splitlines() if z.strip()]
    if zeilen and zeilen[0] == HEADER:
        return f"Transparenz-Hinweis und {HEADER!r} zusammen: nur eines von beiden" if TRANSPARENZ in caption else None
    if not zeilen or zeilen[-1] != TRANSPARENZ:
        return (f"Kennzeichnung fehlt: erste Zeile exakt {HEADER!r} oder (nur reine Themen-Posts) "
                f"letzte Zeile exakt {TRANSPARENZ!r}")
    a = angebot(caption)
    if a:
        return f"Caption enthält ein Angebot („{a}“): Dann muss {HEADER!r} die erste Zeile sein"
    return None
