// Empfänger für Instagram-Meldungen von Meta: Wer „WEG“ kommentiert oder schreibt, bekommt genau eine Nachricht.
import { NACHRICHT } from "./nachricht.ts";

const GRAPH = "https://graph.facebook.com/v25.0";
const SPERRE_STUNDEN = 24; // dieselbe Person bekommt höchstens eine Nachricht in dieser Zeit

export type Ereignis = { art: "kommentar" | "nachricht"; quelleId: string; personId: string };
type Env = (name: string) => string | undefined;

/** „weg“ allein (egal wie geschrieben) oder WEG in Grossbuchstaben in höchstens 4 Wörtern.
 *  „Bin schon weg“ oder „Der Weg war schön“ lösen nichts aus. */
export function istStichwort(text: unknown): boolean {
  if (typeof text !== "string") return false;
  const worte = text.match(/\p{L}+/gu) ?? [];
  if (worte.length === 1) return worte[0].toLowerCase() === "weg";
  return worte.length <= 4 && worte.includes("WEG");
}

/** Liest aus Metas Meldung alle Stichwort-Treffer, ohne Paminas eigene Kommentare und Nachrichten. */
// deno-lint-ignore no-explicit-any
export function treffer(meldung: any, igId: string): Ereignis[] {
  const liste: Ereignis[] = [];
  if (meldung?.object !== "instagram") return liste;
  for (const e of meldung.entry ?? []) {
    if (String(e.id) !== igId) continue;
    for (const c of e.changes ?? []) {
      const v = c.value;
      if (c.field !== "comments" || !v?.id || !v.from?.id || String(v.from.id) === igId) continue;
      if (istStichwort(v.text)) liste.push({ art: "kommentar", quelleId: String(v.id), personId: String(v.from.id) });
    }
    for (const m of e.messaging ?? []) {
      const n = m.message;
      if (!n?.mid || n.is_echo || n.is_deleted || !m.sender?.id || String(m.sender.id) === igId) continue;
      if (istStichwort(n.text)) liste.push({ art: "nachricht", quelleId: String(n.mid), personId: String(m.sender.id) });
    }
  }
  return liste;
}

export async function signaturGueltig(roh: string, kopf: string | null, geheimnis: string): Promise<boolean> {
  const hex = /^sha256=([0-9a-f]{64})$/i.exec(kopf ?? "")?.[1];
  if (!hex || !geheimnis) return false;
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey("raw", enc.encode(geheimnis), { name: "HMAC", hash: "SHA-256" }, false, ["verify"]);
  const sig = Uint8Array.from(hex.match(/../g)!, (h) => parseInt(h, 16));
  return crypto.subtle.verify("HMAC", key, sig, enc.encode(roh));
}

/** Liest Secrets unabhängig von Gross-/Kleinschreibung (Meta_System_Token = META_SYSTEM_TOKEN), ohne Leerraum am Rand. */
export function leseEnv(alle: Record<string, string>): Env {
  const klein = new Map(Object.entries(alle).map(([k, v]) => [k.toLowerCase(), v.trim()]));
  return (name) => klein.get(name.toLowerCase());
}

export function erstelleHandler(env: Env, holen: typeof fetch, imHintergrund: (p: Promise<unknown>) => void) {
  const muss = (n: string) => {
    const v = env(n);
    if (!v) throw new Error(`Secret ${n} fehlt`);
    return v;
  };

  // Neue Supabase-Schlüssel (JSON-Verzeichnis) zuerst, der alte Service-Role-Schlüssel ist abgekündigt.
  const dbSchluessel = () => {
    const neu = Object.values(JSON.parse(env("SUPABASE_SECRET_KEYS") || "{}") as Record<string, string>)[0];
    return neu || muss("SUPABASE_SERVICE_ROLE_KEY");
  };

  async function db(pfad: string, init: RequestInit = {}) {
    const key = dbSchluessel();
    const kopf: Record<string, string> = { apikey: key, "Content-Type": "application/json", ...(init.headers as Record<string, string>) };
    if (key.startsWith("ey")) kopf.Authorization = `Bearer ${key}`;
    const r = await holen(`${muss("SUPABASE_URL")}/rest/v1/dm_antworten${pfad}`, { ...init, headers: kopf });
    if (!r.ok) throw new Error(`Datenbank antwortet mit ${r.status}`);
    const text = await r.text();
    return text ? JSON.parse(text) : [];
  }

  async function meta(pfad: string, token: string, body?: unknown) {
    const r = await holen(`${GRAPH}/${pfad}`, {
      method: body ? "POST" : "GET",
      headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
      body: body ? JSON.stringify(body) : undefined,
    });
    const j = await r.json().catch(() => ({}));
    if (!r.ok || j.error) throw new Error(`Meta: Code ${j.error?.code ?? r.status}/${j.error?.error_subcode ?? "-"} ${j.error?.message ?? ""}`.slice(0, 300));
    return j;
  }

  async function beantworte(e: Ereignis) {
    const seit = new Date(Date.now() - SPERRE_STUNDEN * 3600_000).toISOString();
    const schon = await db(`?select=id&person_id=eq.${encodeURIComponent(e.personId)}&status=in.(laeuft,gesendet)&erstellt=gt.${seit}&limit=1`);
    if (schon.length) return;
    // Zuerst eintragen, dann senden: Meta meldet manchmal doppelt, die eindeutige quelle_id verhindert Doppelnachrichten.
    const neu = await db("?on_conflict=quelle_id", {
      method: "POST",
      headers: { Prefer: "resolution=ignore-duplicates,return=representation" },
      body: JSON.stringify({ quelle_id: e.quelleId, person_id: e.personId, art: e.art, status: "laeuft" }),
    });
    if (!neu.length) return;
    let ergebnis: { status: string; fehler?: string };
    try {
      if (env("WEG_AKTIV") !== "ja") {
        ergebnis = { status: "probe" };
      } else {
        const seite = muss("FB_PAGE_ID");
        const { access_token } = await meta(`${seite}?fields=access_token`, muss("META_SYSTEM_TOKEN"));
        if (!access_token) throw new Error("Meta gibt keinen Seiten-Token heraus");
        await meta(`${seite}/messages`, access_token, {
          recipient: e.art === "kommentar" ? { comment_id: e.quelleId } : { id: e.personId },
          message: { text: NACHRICHT.replace("{{LINK}}", muss("WORKSHOP_LINK")) },
        });
        ergebnis = { status: "gesendet" };
      }
    } catch (err) {
      ergebnis = { status: "fehler", fehler: err instanceof Error ? err.message : "unbekannt" };
      console.error("Antwort fehlgeschlagen:", ergebnis.fehler);
    }
    await db(`?id=eq.${neu[0].id}`, { method: "PATCH", body: JSON.stringify(ergebnis) });
  }

  async function verarbeite(ereignisse: Ereignis[]) {
    for (const e of ereignisse) {
      try {
        await beantworte(e);
      } catch (err) {
        console.error("Ereignis nicht verarbeitet:", err instanceof Error ? err.message : "unbekannt");
      }
    }
  }

  return async (req: Request): Promise<Response> => {
    if (req.method === "GET") { // einmalige Bestätigung beim Eintragen der Adresse in der Meta-App
      const q = new URL(req.url).searchParams;
      const token = env("WEBHOOK_PRUEFWORT");
      if (token && q.get("hub.mode") === "subscribe" && q.get("hub.verify_token") === token) {
        return new Response(q.get("hub.challenge") ?? "", { headers: { "Content-Type": "text/plain" } });
      }
      return new Response("Nicht erlaubt", { status: 403 });
    }
    if (req.method !== "POST") return new Response("Nicht erlaubt", { status: 405 });
    const roh = await req.text();
    if (!(await signaturGueltig(roh, req.headers.get("x-hub-signature-256"), env("META_APP_SECRET") ?? ""))) {
      return new Response("Signatur ungültig", { status: 401 });
    }
    let meldung: unknown;
    try {
      meldung = JSON.parse(roh);
    } catch {
      return new Response("Kein JSON", { status: 400 });
    }
    const liste = treffer(meldung, env("IG_USER_ID") ?? "");
    if (liste.length) imHintergrund(verarbeite(liste)); // Meta erwartet sofort eine Antwort
    return new Response("ok");
  };
}
