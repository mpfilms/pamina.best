# DM-Automation über Meta (pamina.best)

**Keyword „WEG“ (Pamina, 15.12.2026), eigener Weg über Meta statt Manychat (Pamina, 25.12.2026). Für Kommentare eingerichtet.**
Test mit fremdem Konto am 25.12.2026 geklappt: Posts dürfen „Kommentiere WEG“ verwenden. WEG als direkte Nachricht (auch als Story-Antwort) ist noch nicht getestet, darum dazu noch nicht aufrufen.

Wer „WEG“ kommentiert oder als Nachricht schreibt (auch als Story-Antwort), bekommt genau **eine** Nachricht.
Text: `supabase/functions/weg-antwort/nachricht.ts`. Der Workshop-Link steht nur im Secret, nie im Repo.
Andere Kommentare beantwortet der Empfänger nicht. Gilt nur für Instagram, nicht für Facebook.

## Einrichten
1. Supabase: `sql/dm_antworten.sql` im SQL Editor ausführen.
2. Supabase: Edge Function `weg-antwort` mit den drei Dateien anlegen, „Verify JWT“ ausschalten (Schutz ist Metas Signatur).
3. Supabase-Secrets (trägt Pamina selbst ein): `META_APP_SECRET`, `META_SYSTEM_TOKEN`, `WEBHOOK_PRUEFWORT` (frei gewählt), `IG_USER_ID`, `FB_PAGE_ID`, `WORKSHOP_LINK`.
4. Meta-App: Adresse der Funktion und Prüfwort bei den Instagram-Webhooks eintragen, Felder `comments` und `messages` abonnieren, Seite mit der App verbinden (`subscribed_apps`).
5. Datenschutzerklärung um die automatischen Antworten und Supabase ergänzen (Text gibt Pamina frei), danach Meta-App veröffentlichen (braucht die Adresse der Datenschutz-Seite). Vorher kommen echte Kommentare nicht an.
6. Probe: ohne `WEG_AKTIV` wird nur in `dm_antworten` notiert (Status `probe`), nichts gesendet.
7. `WEG_AKTIV` = `ja`, dann mit einem fremden Konto ohne Rolle in der App kommentieren und schreiben. Kommt nichts an oder steht `fehler` in der Tabelle, verlangt Meta vermutlich erweiterten Zugriff (App-Prüfung).

Ausschalten: Secret `WEG_AKTIV` löschen.
