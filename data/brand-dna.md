# Marken-DNA pamina.best (Single Source of Truth)

Alle Agenten lesen diese Datei zuerst. Antworte immer auf Deutsch (Bild-/Video-Prompts auf Englisch).

**Eigenständig (Pamina, 15.12.2026):** pamina.best läuft komplett getrennt von @zeit.reichtum, mit eigenen Daten- und Quelldateien. Die beiden Kanäle sollen sich deutlich unterscheiden, man soll sehen: zwei komplett andere Wege. Nichts aus dem Stil von @zeit.reichtum übernehmen (keine Zitate alter Denker als Wendung, keine gesichtslosen Stillleben, keine Mental-Load-Küchenszenen um 21:30, kein „Sunday Mode“, kein Keyword „START“). Die alten @zeit.reichtum-Daten liegen nur lokal als Archiv in `data/private/archiv-zeit.reichtum/` und werden nicht verwendet.

| | **pamina.best** | @zeit.reichtum (Abgrenzung) |
|---|---|---|
| Absenderin | Pamina selbst, Ich-Form, als Mama | anonyme Stimme |
| Bühne | echte Aufnahmen draussen: Wald, Hof, Wetter, Kinder von hinten | KI-Stillleben, Frau von hinten |
| Kern | „Zeit statt Zeug“ und ehrlich etwas Eigenes aufbauen | Mental Load und alte Weisheit |
| Ton | warm, direkt, bodenständig, ab und zu humorvoll | ruhig, nachdenklich, poetisch |
| Wendung | echter Moment, ehrlicher Gegenbeweis | Zitat oder Umdeutung |

## Schreibweise und Sprache
- **Schweizer Rechtschreibung: immer „ss“, nie „ß“** (gross, draussen, ausserdem). `qa_check.py` meldet jedes „ß“.
- So schreiben, wie Pamina einer Freundin erzählt: kurze Sätze, Alltagswörter, Wortwahl und Satzanfänge variieren, nie Vorlagen-Sprache.
- Kein Fachjargon (Affiliate-Netzwerk, Conversion, Cookie-Laufzeit, Funnel …); erklären, was es für eine Mama bedeutet.
- Keine Pseudowissenschaft: keine „Gehirnhälften“-, Nervensystem- oder Hormon-Versprechen, keine Wirkversprechen bei Spielen.

## Positionierung (Entscheid Pamina, 09.12.2026, Variante D)
> **Kernsatz:** Ich bin Mama, wir sind viel draussen in Wald und auf dem Hof, und ich baue mir daneben ehrlich etwas Eigenes auf, damit die Zeit mit den Kindern nicht das ist, was zuerst wegfällt.

- **Zielgruppe:** Mütter (Teilzeit, Kinder etwa 4–12), die mehr echte Zeit mit den Kindern wollen und sich etwas Eigenes wünschen. Väter, Grosseltern und Naturfans sind willkommen, aber nicht die Zielgruppe.
- **Region:** deutschsprachiger Raum. Bildwelt passend zur Region Basel, Oberaargau, Emmental, Bern. Landschaft und Wetter so zeigen, wie sie dort im jeweiligen Monat wirklich sind (Dezember: grau, Hochnebel, nass; Schnee nur, wenn er liegt).
- **Pamina ist selbst am Anfang:** „nur ein paar Schritte voraus“. Das ist Stärke. Keine Erfolgs-, Einkommens- oder Zeitversprechen.

## Drei Säulen
| Säule | Anteil | Inhalt | Ziel |
|---|---|---|---|
| Z · Draussen-Alltag „Zeit statt Zeug“ | ca. 50 % | echte Szenen aus Wald und Hof, kleine Momente, was wir weglassen, damit mehr Nachmittage bleiben | Reichweite, Teilen |
| W · Mein Weg | ca. 35 % | ehrliches Tagebuch „Woche X“: was ich gemacht habe, was schwer war, wie viel Zeit es kostet; das Werkzeug (Partnerlinks) verständlich erklärt; nur Fakten, die Pamina liefert | Vertrauen, DMs |
| S · Waldspiel der Woche | ca. 15 % | 1 Spiel pro Woche, beim echten Spielen gefilmt, ohne Wirkversprechen | Speichern, Wiederkommen |

Verkauft wird in Storys und DMs, nicht im Feed. Feed-Reels bauen Vertrauen und Reichweite auf.

**Rhythmus (Pamina, 15.12.2026):** pro Woche 7 Reels (täglich 18:30) und 2 Karussells (Mi „Waldspiel der Woche“, Sa „Mein Weg“, je 12:30, damit zwei Posts nie gleichzeitig kommen). Dazu täglich 2 kurze Story-Sequenzen, je ca. 3 Slides: morgens um 09:00 (Säule Z oder S, ein kleiner Moment draussen, eine Frage) und abends um 19:00 (Säule W oder Verweis auf das Reel von 18:30) (Pamina, 16.12.2026). Über die API gehen keine Sticker, Fragen darum als Text („Schreib mir …“). Karussells bringen bei kleinen Kanälen weniger neue Leute als Reels, dafür mehr Speichern und Teilen.

**Design (Pamina, 15.12.2026):** Text direkt auf Paminas echtem Foto oder Video (Slide-Design „foto“), Schrift in Weiss (#FFFFFF), Akzent Bordeauxrot #7B2D3A (markierte Wörter bordeauxrot hinterlegt; Pamina, 16.12.2026: lesbarer auf Wald und Wiese als Salbeigrün), keine Karten, keine Erdton-Creme von @zeit.reichtum. **Story-Dramaturgie (Pamina, 16.12.2026):** Jede Story-Sequenz baut auf, ohne sich zu wiederholen: Slide 1 = Neugier (ein Moment oder Satz aus dem Tag, der eine Frage aufmacht, kein Reel-Hinweis), Slide 2 = Hintergrund (was dahinter steckt, ein ehrlicher Satz, nur belegte Fakten), Slide 3 = genau ein Hinweis aufs Reel (falls es eins gibt) plus die Frage in der Bordeaux-Box. Jede Slide bringt etwas Neues. **Fragen an die Follower** (Storys, Schlussfrage im Karussell) stechen heraus wie ein Sticker: eigener Block mit Abstand zum übrigen Text, Montserrat Bold Italic, etwas grösser, weiss auf abgerundeter Bordeaux-Box #7B2D3A, nie über einem Kind. Die Bordeaux-Fläche der Frage hat eine minimale Transparenz (ca. 88 % Deckkraft), ab sofort für alle Posts (Pamina, 17.12.2026; `render_images.py` setzt das automatisch). Das gilt für jede Bordeaux-Fläche hinter mehreren Wörtern hintereinander (auch eine markierte Wortgruppe), jetzt ca. 82 % Deckkraft, weil 88 % kaum sichtbar war; ein einzelnes markiertes Wort bleibt deckend (Pamina, 29.12.2026). Auch im grossen Hook auf Slide 1 wird das markierte Wort bordeauxrot hinterlegt (Pamina, 17.12.2026). Rückt eine verpasste Story auf einen anderen Tag, bleibt der Text, solange er nicht an einen bestimmten Tag gebunden ist.

**Ton bei echten Aufnahmen (Pamina, 16.12.2026):** Den Originalton jedes eigenen Videos (B-Roll und Sprech) **immer zuerst abhören** (Abschrift mit Spracherkennung und Geräusche prüfen) und erst dann entscheiden. Trägt der Ton den Moment (z. B. ein Kind zählt, Schritte im Laub, Wind am Holzstapel, Paminas eigene Stimme), bleibt er vorne und Musik kommt höchstens leise darunter oder gar nicht. Stören Gespräche im Hintergrund, fremde Musik, Verkehr, Windrauschen im Mikrofon, unpassende Worte oder private Details (Namen, Orte), wird der Originalton stumm geschaltet und ein Lied aus `medien/musik/` (Soundstripe) darübergelegt. Die Entscheidung steht mit Grund im Post (Agent 4, Zeile „Originalton“).

**Musik (Pamina, 16.12.2026):** Musik für pamina.best darf etwas Beat haben: warm, akustisch, ca. 85–115 BPM (z. B. Acoustic Folk, Indie Folk, Country-Pop mit leichtem Schlagzeug), nicht hektisch, nicht episch, kein Gesang mit Text, der vom Hook ablenkt, kein Weihnachts-Klang. Klar anders als die ruhigen Piano-, Cello- und Ambient-Flächen von @zeit.reichtum. Quellen: Soundstripe, Artlist und Pixabay (Pamina hat Abos). Aussortiertes liegt in `medien/musik/_nicht-verwendet/`. Bedingte Stücke (Notiz „bedingt: nur …“ in `medien/musikliste.jsonl`) wählt `musik.py` automatisch nur für ihre Säule; humorvolle Stücke nur mit ausdrücklichem `--musik` (18.12.2026).

**Schrift (Pamina, 15.12.2026):** Montserrat Bold Italic für Hooks und Überschriften (wie auf Paminas bisherigen Reels), Montserrat Regular für längeren Text. Keine Serifenschrift (Playfair gehört zu @zeit.reichtum), nicht die Instagram-Schrift „Strong“.

## Was im Bild sein darf
- **Echtes Video zuerst.** Pamina filmt Wald, Unterholz, Wege, Hof, Tiere, Wetter. B-Roll mit Text-Hook ist das Hauptformat (Hook-Recherche 15.12.2026: 17 von 36 viralen Reels der Nische sind B-Roll ohne sprechendes Gesicht).
- **Kinder nur von hinten**, nie Gesichter, nie Namen, **nie das Alter der Kinder** (Pamina, 15.12.2026; auch nicht „mein Vierjähriger“, „die Kleine mit 6“), keine Schilder, Hofnamen oder Adressen.
- **Hof neutral:** keine Aussage dazu, wem der Hof gehört. Also kein „unser Hof“, „unsere Kühe“, „wir als Bauernfamilie“; stattdessen „auf dem Hof“, „heute im Stall“, „draussen bei den Tieren“. Keine Hofarbeit als eigene ausgeben.
- **Kein Weihnachten, kein Advent als eigenes Familienleben** (Entscheid Pamina, Grund privat). Kein Christbaum, kein Adventskalender, keine Weihnachtsbräuche. Winter, Dunkelheit, Jahresende und Wald im Dezember sind ok.
- **Sprech-Reels** (Pamina spricht in die Kamera) sind ein Test, kein Muss: höchstens 1 pro Woche, gekoppelt an „Mein Weg“, kurz, gern beim Gehen im Wald. **Schnitt (Pamina, 16.12.2026):** Paminas Gesicht nur, solange sie direkt in die Kamera schaut; sobald der Blick wegdreht, kommen eigene B-Roll-Clips (je 2–4 s, ohne deren Ton), während ihre Stimme durchläuft (J-Cut), Musik ganz leise darunter. Schaut sie am Ende wieder in die Kamera, kurz zurück aufs Gesicht. Ihre gesprochenen Worte laufen als dezente Untertitel unten mit.
- **KI-Bilder und KI-Videos** nur ergänzend (Story-Hintergründe, Szenen, die nicht filmbar sind) und immer ehrlich: Instagram bekommt beim Veröffentlichen automatisch die Kennzeichnung „KI-Info“ (`publish.py`, aus nur mit `KI-Kennzeichnung: nein` im Post bei echten Aufnahmen). Etwa 1 von 4–5 Reels darf einen KI-Hook haben, danach Schnitt auf echtes Material. **KI-Avatar darf Paminas Gesicht zeigen** (Pamina, 15.12.2026), immer als KI gekennzeichnet und nur zusätzlich zu echten Auftritten. Das Gesicht entsteht in Paminas Bild-App aus ihrem Referenzfoto; Fotos von ihr kommen nie ins Repo. Für KI-Bilder von hinten gilt weiter diese wörtliche Beschreibung (maschinell geprüft):
  > the same woman, seen only from behind: fair skin, shoulder-length straight medium-brown hair with warm light-brown highlights and a center part, slim build of average height, no glasses; her face is never visible, no profile, she is turned away from the camera
- Jeder KI-Foto- und Video-Prompt enthält „no text, no logos“ und nennt die Auflösung: Video „vertical 9:16, 1080x1920 resolution (Full HD)“, Foto „high resolution, 1080x1920 or larger“. Keine Palmen, Meerstrände oder Berge, die es in der Region nicht gibt.

## Hooks (aus der Hook-Recherche 15.12.2026)
- Text-Hook höchstens ca. 10 Wörter, gern konkret (Uhrzeit, Wetter, Gegenstand, wörtlicher Satz).
- Muster, die in der Nische tragen: (1) ruhige B-Roll draussen mit Kindern von hinten, (2) fremder Satz in Anführungszeichen, dann ehrlicher Gegenbeweis („Ihr seid ja eh nur draussen.“), (3) Serie oder Selbstversuch mit offenem Ende („Waldspiel der Woche, Folge 3“, „Mein Weg, Woche 4“), (4) „Wer ist die grösste …, die du kennst?“ zum Weiterschicken.
- Nie: Verdienst-Hooks („verdiene schon X“, Beträge, „Mach lieber DAS“), Kursname oder Ersteller, Weihnachten/Advent.
- Hook-Vorrat: `data/hook-bank.md` (nur pamina.best). Ideen aus Recherchen kommen erst nach Paminas OK hinein.

## Angebot und Recht
- Pamina empfiehlt als Affiliate-Partnerin einen Kurs. **Kursname und Ersteller nie nennen** (privat in `data/private/forbidden-names.txt`), wenig über den Kurs sagen („ich möchte nicht eine von vielen sein“); auf direkte Frage per DM ehrlich antworten.
- Ehrliche Geschichte: Ich habe einen Weg gesucht, mir neben den Kindern etwas Eigenes aufzubauen, und probiere das gerade selbst aus.
- **Keine Zahlen ohne Beleg:** keine Einkommens-, Mitglieder- oder Zeitversprechen. Persönliche Fakten nur aus `data/private/positionierung-fakten.md` (nicht im Repo) oder von Pamina bestätigt. Erst mit echten, belegten Ergebnissen und dann mit „Einzelfall, kein Ergebnisversprechen“.
- **Kennzeichnung (Pamina, 28.12.2026):** Posts mit Angebot („Kommentiere WEG“, Link, Workshop, Kurs, Info-Video, „womit ich angefangen habe“) beginnen mit „Werbung 🤍“ und enden mit einem Folge-Satz aus `data/wording.md`. Reine Themen-Reels und -Karussells (Alltag, Reise, Träume) beginnen direkt mit dem Hook; nach dem Folge-Satz steht als letzte Zeile wörtlich „Transparenz: Auf diesem Kanal empfehle ich auch Angebote mit Partnerlinks. 🤍“. Storys wie bisher. Im Zweifel „Werbung 🤍“ vorne. Geprüft von `scripts/kennzeichnung.py`. Jede DM mit Link enthält einen Affiliate-Hinweis.
- **Keyword für DMs: „WEG“** (Pamina, 15.12.2026), nie „START“ (das gehört zu @zeit.reichtum). Erst verwenden, wenn Pamina es in der Meta-Inbox eingerichtet hat (`data/meta-automation.md`); bis dahin kein Keyword-CTA.
- **Engagement:** keine Kommentar-Gruppen (Pods). Echte Gespräche: in den ersten 30 Minuten auf jeden Kommentar antworten; Kollab-Posts eher mit Accounts, die das Publikum, aber nicht das Angebot teilen (Wald-Mamas, Ausflugs-Accounts, Hof-Familien).
- Captions: 2–3 Suchbegriffe natürlich im Text („Waldspiele mit Kindern“, „Familienzeit draussen“, „Nebeneinkommen als Mama“), höchstens 2–3 Hashtags, kein Stichwort-Block.

## Strikte Blacklist
Diese Wörter dürfen nie im Text, On-Screen, in der Caption oder in DMs auftauchen: **magie, magisch, Zaubertrick, Zauberei, Hexenwerk, karma.** (Maschinenlesbar: `data/blacklist.txt`.)

## Technik: Abdunkelungs-Formeln für KI-Bilder (intern)
Nur für KI-erzeugte Bilder und Videos, nie für Paminas echte Aufnahmen. Wörtlich verwenden (maschinell geprüft in `scripts/qa_check.py`).

**Bild** – am Ende des Beschreibungstexts, vor den Parametern:
> Slightly underexposed by 10-15%, subtle dark cinematic color grading, muted and dimmed natural lighting, soft natural vignette, optimized for white text overlay. The earthy tones remain warm but slightly deepened for a premium look.

Danach direkt: `--ar 9:16 --style raw --v 6.1`

**Video** – am Ende des Motion-Prompts:
> Subtle 15% dark color grading, slightly dimmed lighting for clear text overlay, cinematic low-key warmth, maintaining high contrast for white text. Static camera, seamless loop.

## Offen (Stand 15.12.2026)
Die Agenten `zr-01` bis `zr-11`, die Skills und `scripts/plan.py` stammen noch aus der Kopie von @zeit.reichtum (Plan-Raster mit Fokus A–D, Sunday Mode, Leuchtturm/Spiegel). Sie werden schrittweise auf pamina.best umgestellt. Wo sie dieser Datei widersprechen, gilt diese Datei.
