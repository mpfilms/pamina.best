-- Protokoll der automatischen Antworten auf „WEG“ (einmal im Supabase SQL Editor ausführen).
-- Speichert nur Kennungen von Meta, keine Namen und keine Texte. Einträge werden nach 90 Tagen gelöscht.
create table if not exists public.dm_antworten (
  id         bigint generated always as identity primary key,
  quelle_id  text        not null unique,
  person_id  text        not null,
  art        text        not null check (art in ('kommentar','nachricht')),
  status     text        not null check (status in ('laeuft','probe','gesendet','fehler')),
  fehler     text,
  erstellt   timestamptz not null default now()
);
create index if not exists dm_antworten_person on public.dm_antworten (person_id, erstellt);
-- Zeilen-Sicherheit an, ohne Regeln: nur der geheime Schlüssel kommt an die Tabelle.
alter table public.dm_antworten enable row level security;
