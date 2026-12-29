# pamina.best – Content-Orchestrator

Dieses Repo automatisiert den Workflow für Paminas persönlichen Instagram-Account **pamina.best** (echte Aufnahmen draussen in Wald und auf dem Hof, Kinder nur von hinten, „Zeit statt Zeug“, ehrlicher „Mein Weg“ zu etwas Eigenem). Absenderin und Stimme: **Pamina** in Ich-Form.

**Eigenständig seit 15.12.2026:** pamina.best hat eigene Daten und Quelldateien und unterscheidet sich klar von @zeit.reichtum (eigenes Repo, gesichtslos, alte Weisheit). Nichts von dort übernehmen. Die frühere Kopie der @zeit.reichtum-Daten liegt nur lokal in `data/private/archiv-zeit.reichtum/` und wird nicht verwendet. Plan, Hook-Bank, Qualitätsprüfung und die Agenten 1, 2 und 7 sind auf pamina.best umgestellt; die übrigen Agenten und Skills tragen die pamina.best-Regeln vorne. Wo ein alter Satz der Marken-DNA widerspricht (Sunday Mode, Leuchtturm/Zitate, Fokus A–D, „START“, faceless), gilt die Marken-DNA. Antworte immer auf Deutsch, in **Schweizer Schreibweise (immer „ss“, nie „ß“)** – im Chat wie im Content.

@data/brand-dna.md

## So arbeitest du hier
- **Startsignal** (nur wenn Pamina das Regelwerk lädt oder `/start` nutzt): erzeuge noch keinen Content, antworte nur mit dem Satz aus dem Skill `start`.
- **Einen Post erstellen** („Reel 1 von Tag 5", „Karussell von Tag 3", „Story-Sequenz", „Reel Pitch/Nurture"): nutze den Skill `create-post`. Es wird **nur dieser eine Post** erstellt.
- **Plan** („14-Tage-Plan“): Skill `content-plan`. Pro Woche 7 Reels (täglich 18:30) + 2 Karussells (Mi, Sa, 12:30), Säulen Z/W/S. Paminas Wunschthemen stehen in `data/themen-wuensche.md` und landen über `plan.py themen` in der Spalte „Thema“.
- **Stories:** täglich 2 kurze Sequenzen (09:00 `Txx-SN`, 19:00 `Txx-SP`, je ca. 3 Slides), seit 16.12.2026; nur nach Paminas Freigabe einplanen. Ständige Regeln von Pamina: `data/lernregeln.md`.
- **Woche vorbereiten** (Wochenbeginn): Skill `woche-vorbereiten` – 18 Gemini-Fotos (2 pro Tag für Nurture- und Verkaufs-Story, an Karussell-Tagen zusätzlich 2 fürs Karussell, klar verschiedene Szenen) für Stories, Karussells und Reel-Titelbilder. Posts der Woche nutzen diesen Pool (Pool-Modus), statt neue Bilder zu erzeugen.
- **Videos des Monats** (Monatsbeginn): Skill `videos-monat` – 18 Video-Prompts (`output/videos-<YYYY-MM>.md`); Pamina erzeugt die Videos in ihrer App und legt sie als `medien/videos/<Monat>/<ID>.mp4` ab, eigene Handy-Videos in `medien/eigene-videos/`. Jedes Video höchstens 3× (original, gespiegelt, gespiegelt + Ausschnitt), 10 Tage Pause. Das fertige Reel (Text, Loop, Titelbild, Musik) baut `scripts/render_reel.py`. Seit 19.11.2026 hat alles Veröffentlichte Audio: Soundstripe-Musik aus `medien/musik/` leise unter dem Originalton (Reels und Story-Videos via `render_story.py`), keine Trend-Musik in Instagram. **Zitat-Ideen**: Skill `quote-pack` (4er-Pack). **Hooks** (Vorrat, Plan-Slots füllen, A/B-Varianten): Skill `hook-generator`, Vorrat in `data/hook-bank.md`. **Hook-Recherche** („virale Hooks suchen“, Input: Nische): Subagent `zr-12-hook-scout` – 5 Keywords × 10 Instagram-Accounts, viral = Aufrufe ≥ 2× Follower, Bericht in `output/hook-recherche-<Datum>.md`; Pamina muss im Browser-Fenster bei Instagram angemeldet sein. Seine Hook-Ideen kommen erst nach Paminas OK in die Hook-Bank. **Positionierung prüfen** („passt das zu mir?“, Neupositionierung, Input: Account + 1–4 Varianten): Subagent `zr-13-positionierung` – Konkurrenz-Recherche, Bewertung nach 8 Kriterien, Risiken, Empfehlung und 3-Wochen-Test, Bericht in `output/positionierung-<Datum>.md`; private Fakten in `data/private/positionierung-fakten.md`. **Nischen-Radar** („was macht die Konkurrenz?“, Wochen-Check, 1× pro Woche): Subagent `zr-14-nischen-radar` – Beobachtungsliste von ca. 22 Accounts in 4 Feldern, neue Accounts, Trends, Lücken, 5 Ideen, Bericht in `output/nischen-radar-<Datum>.md` (nur lokal); Liste und Verlauf in `data/private/nischen-radar/`.
- **Test-Reels** („Hook testen“, „Trial Reel“, „was hat der Test ergeben?“): Subagent `zr-15-test-reels` erstellt Test-Pakete (3–5 Hooks, ein Hauptteil; Slots `V01-R1`, `V01-R2`) und wertet sie nach 72 Stunden aus. V-Slots gehen immer als Instagram-Test-Reel raus: nur Nicht-Follower, nicht im Profilraster, nie auf Facebook. Sie laufen zusätzlich zu den normalen Posts, bis zu 5 pro Tag, aber nur mit verschiedenen Clips (Pamina, 28.12.2026). Ins Profil gibt nur Pamina frei („Mit allen teilen“ in der App). Gebaut werden sie mit `create-post`, eingeplant erst nach ihrem Ja (gesammelt für mehrere Tage).
- Der Workflow läuft **sequenziell** über 11 getrennte Subagenten in `.claude/agents/` (`zr-01-…` bis `zr-11-…`). Jeder Agent hat genau eine Aufgabe und gibt nur seinen eigenen Block zurück. Du (Hauptsession) orchestrierst, übergibst Ergebnisse und setzt den Post zusammen. Du schreibst keine Agenten-Inhalte selbst.
- Qualitätssicherung ist doppelt: Agent 10 (inhaltlich) **und** `scripts/qa_check.py` (deterministisch). Ein Post wird erst ausgegeben, wenn `qa_check.py --final` ohne `FAIL` durchläuft.
- Zufall (Pitch/Nurture, Caption-Variante) kommt aus `scripts/roll.py`, nicht aus dem Bauchgefühl.
- Gedächtnis des Workflows: `data/content-plan.md` (Plan), `data/prompt-history.jsonl` (bisherige Bild-/Video-Variablen, Motive, Audio). Ohne dieses Gedächtnis können Agent 4, 5 und 6 Wiederholungen nicht vermeiden.
- Fertige Posts liegen in `output/<slot>.md`, Slides in `output/<slot>/slides/`. Wochen-Medien (Fotos, Videos, eigene Fotos, `bildliste.jsonl`) liegen in `medien/` – nur lokal, nie im öffentlichen Repo. Fotos im Feed höchstens einmal in 42 Tagen, in Stories beliebig oft.
- Slide-Design: ungerade Plan-Tage „glas“ (sehr transparente Karte), gerade Tage „ohne“ (Text direkt auf dem Foto); nie innerhalb eines Tages mischen.

## Harte Regeln (gelten für alle Agenten)
1. Blacklist niemals verletzen. Kein Name des Erstellers, kein Kursname (privat in `data/private/forbidden-names.txt`, Vorlage `data/forbidden-names.example.txt`).
2. Nichts erfinden: keine Zitate, keine Einkommens-/Mitgliederzahlen, keine unbelegbaren Zeit- oder Ergebnisversprechen, keine erfundenen persönlichen Rückblicke. Im Zweifel `RÜCKFRAGE:` an Pamina.
3. Wörtliche Formeln (Abdunkelung) niemals umformulieren.
4. Prüfen vor Behaupten: was nicht gelaufen ist (z. B. ein Check), wird nicht als bestanden gemeldet.

## Befehle
- `python3 scripts/qa_check.py output/<slot>.md [--final] [--log]` – deterministische Qualitätsprüfung
- `python3 scripts/plan.py generate | slot T05-R1 | set-hook T05-R1 "Idee" | set-thema T04-S "Thema" | themen [--neu]` – Content-Plan (Slots `Txx-R1/R2`, `Txx-K`, `Txx-S`)
- `python3 scripts/hooks.py check "Hook" | add --stil spiegel --fokus B --trigger Paradoxon "Hook" | list [--frei] | open | use H001 T05-R1 | messen H001 --hold 62 --speichern 14 --teilen 5 --start 3 | auswertung` – Hook-Bank inkl. Insights. Reel-Typ: Morgen-Reel A „Ein Satz“, Abend-Reel B „Schichten“ (`reel_typ` in `plan.py slot`)
- `python3 scripts/media.py init <KW> --plan-woche 1 | plan | status | scan | add-eigen [--fuer ID] | wunsch | pick <SLOT> | use` – Wochen-Medien-Pool (inkl. Foto-Wünsche an Pamina)
- `python3 scripts/qa_check.py output/woche-<KW>.md --week [--log]` – Wochen-Prompts prüfen
- `python3 scripts/media.py monat-init [2026-12] | monat-status | add-video DATEI --ort … | video-pick SLOT | video-use SLOT ID VARIANTE` – Monats-Video-Pool
- `python3 scripts/qa_check.py output/videos-<YYYY-MM>.md --month [--log]` – Monats-Video-Prompts prüfen
- `python3 scripts/render_reel.py output/<SLOT>.md [--video PFAD] [--variante original|spiegel|ausschnitt] [--dry-run]` – fertiges Reel (`reel.mp4`) und Titelbild (`cover.jpg`), braucht ffmpeg und Pillow
- `python3 scripts/render_karussell.py <SLOT> [--datum …] [--musik M14]` – Karussell mit Musik: Slide 1 wird ein 10-Sekunden-Video (Standard ab 29.12.2026), Facebook bekommt weiter Bilder
- `python3 scripts/musik.py schneiden | verlauf | pruefen SLOT --datum … | gleich M15 M02` – Musik-Clips und Abwechslung (Prüfung läuft beim Einplanen automatisch)
- `python3 scripts/testreels.py status | auswertung [V01] [--live]` – Test-Reels messen und vergleichen (einplanen: `warteschlange.py add V01-R1 --at "…"`)
- `python3 scripts/roll.py pitch-nurture | caption-variant` – Zufall 50/50
- `python3 scripts/render_images.py output/woche-<KW>.md --week [--only ID] [--redo] [--dry-run]` – Fotos der Woche erzeugen (Schlüssel `GEMINI_API_KEY` in `.env`)
- `python3 scripts/render_images.py output/<slot>.md --pool [--design glas|ohne]` – Slides aus Pool-Fotos (keine API-Kosten)
- `python3 scripts/render_images.py output/<slot>.md [--slides] [--model gemini-pro|gemini-flash|imagen-4] [--list-models] [--count 2] [--dry-run]` – Bilder direkt erzeugen (ohne Wochen-Pool)
- `python3 scripts/validate_repo.py` und `bash tests/run_tests.sh` – Selbsttest des Repos
