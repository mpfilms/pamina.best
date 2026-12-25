// Aufruf: node --experimental-strip-types --test tests/test_weg_antwort.mjs (kein Netz, Meta und Supabase sind nachgestellt)
import test from "node:test";
import assert from "node:assert/strict";
import { createHmac } from "node:crypto";
import { erstelleHandler, leseEnv, istStichwort, treffer } from "../supabase/functions/weg-antwort/handler.ts";
import { NACHRICHT } from "../supabase/functions/weg-antwort/nachricht.ts";

const IG = "111";
const ENV = {
  SUPABASE_URL: "https://db.test", SUPABASE_SECRET_KEYS: '{"default":"sb_secret_x"}', META_APP_SECRET: "geheim", META_SYSTEM_TOKEN: "sys",
  WEBHOOK_PRUEFWORT: "pruef", IG_USER_ID: IG, FB_PAGE_ID: "222", WORKSHOP_LINK: "https://example.test/?a=1", WEG_AKTIV: "ja",
};
const kommentar = (text, id = "k1", von = "999") => ({ object: "instagram", entry: [{ id: IG, changes: [{ field: "comments", value: { id, text, from: { id: von } } }] }] });
const dm = (text, extra = {}) => ({ object: "instagram", entry: [{ id: IG, messaging: [{ sender: { id: "999" }, recipient: { id: IG }, message: { mid: "m1", text, ...extra } }] }] });

function aufbau(env = {}, metaFehler = false) {
  const zeilen = [], gesendet = [], arbeit = [];
  const json = (o, status = 200) => new Response(JSON.stringify(o), { status });
  const holen = async (url, init = {}) => {
    const u = new URL(url);
    if (u.host === "db.test") {
      if (init.method === "POST") {
        const z = JSON.parse(init.body);
        if (zeilen.some((x) => x.quelle_id === z.quelle_id)) return json([]);
        zeilen.push({ id: zeilen.length + 1, ...z });
        return json([zeilen.at(-1)], 201);
      }
      if (init.method === "PATCH") { Object.assign(zeilen[Number(u.searchParams.get("id").slice(3)) - 1], JSON.parse(init.body)); return new Response(null, { status: 204 }); }
      const p = u.searchParams.get("person_id").slice(3);
      return json(zeilen.filter((z) => z.person_id === p && ["laeuft", "gesendet"].includes(z.status)));
    }
    if (u.pathname.endsWith("/messages")) {
      if (metaFehler) return json({ error: { code: 10, message: "kein Zugriff" } }, 400);
      gesendet.push({ token: init.headers.Authorization, ...JSON.parse(init.body) });
      return json({ message_id: "x" });
    }
    return json({ access_token: "seite" });
  };
  const h = erstelleHandler((n) => ({ ...ENV, ...env })[n], holen, (p) => arbeit.push(p));
  const sende = async (body, geheimnis = "geheim") => {
    const roh = JSON.stringify(body);
    const r = await h(new Request("https://f.test/", { method: "POST", body: roh, headers: { "x-hub-signature-256": "sha256=" + createHmac("sha256", geheimnis).update(roh).digest("hex") } }));
    await Promise.all(arbeit);
    return r;
  };
  return { h, sende, zeilen, gesendet };
}

test("Stichwort", () => {
  for (const t of ["WEG", "weg", " Weg! ", "„WEG“", "WEG 🤍", "WEG bitte", "Ich möchte WEG"]) assert.ok(istStichwort(t), t);
  for (const t of ["Bin schon weg", "Der Weg war schön", "DER WEG IST DAS ZIEL", "unterwegs", "WEGE", "", undefined]) assert.ok(!istStichwort(t), String(t));
});
test("Nachricht: höchstens 1000 Bytes, Kennzeichnung vor dem Link, kein ß", () => {
  const link = "https://www.beispiel-partnerseite-mit-reserve.de/beweisvideo/?aff=paminabest";
  assert.ok(Buffer.byteLength(NACHRICHT.replace("{{LINK}}", link)) <= 1000);
  assert.ok(NACHRICHT.indexOf("Werbung") > 0 && NACHRICHT.indexOf("Werbung") < NACHRICHT.indexOf("{{LINK}}"));
  assert.ok(!NACHRICHT.includes("ß"));
});
test("Kommentar bekommt eine private Antwort mit Link", async () => {
  const a = aufbau();
  assert.equal((await a.sende(kommentar("WEG"))).status, 200);
  assert.deepEqual(a.gesendet[0].recipient, { comment_id: "k1" });
  assert.equal(a.gesendet[0].token, "Bearer seite");
  assert.ok(a.gesendet[0].message.text.includes(ENV.WORKSHOP_LINK));
  assert.equal(a.zeilen[0].status, "gesendet");
});
test("Direktnachricht wird an die Person beantwortet", async () => {
  const a = aufbau();
  await a.sende(dm("weg"));
  assert.deepEqual(a.gesendet[0].recipient, { id: "999" });
});
test("Doppelte Meldung und zweiter Kommentar derselben Person: nur eine Nachricht", async () => {
  const a = aufbau();
  await a.sende(kommentar("WEG"));
  await a.sende(kommentar("WEG"));
  await a.sende(kommentar("WEG", "k2"));
  assert.equal(a.gesendet.length, 1);
});
test("Eigene Kommentare, Echos, andere Konten und normale Texte lösen nichts aus", () => {
  assert.equal(treffer(kommentar("WEG", "k1", IG), IG).length, 0);
  assert.equal(treffer(dm("WEG", { is_echo: true }), IG).length, 0);
  assert.equal(treffer(kommentar("WEG"), "333").length, 0);
  assert.equal(treffer(kommentar("So schön!"), IG).length, 0);
});
test("Falsche Signatur wird abgelehnt", async () => {
  const a = aufbau();
  assert.equal((await a.sende(kommentar("WEG"), "falsch")).status, 401);
  assert.equal(a.zeilen.length, 0);
});
test("Probebetrieb sendet nichts", async () => {
  const a = aufbau({ WEG_AKTIV: undefined });
  await a.sende(kommentar("WEG"));
  assert.equal(a.gesendet.length, 0);
  assert.equal(a.zeilen[0].status, "probe");
});
test("Meta-Fehler wird festgehalten", async () => {
  const a = aufbau({}, true);
  await a.sende(kommentar("WEG"));
  assert.equal(a.zeilen[0].status, "fehler");
  assert.match(a.zeilen[0].fehler, /Code 10/);
});
test("Bestätigung der Adresse", async () => {
  const { h } = aufbau();
  const url = (w) => new Request(`https://f.test/?hub.mode=subscribe&hub.verify_token=${w}&hub.challenge=42`);
  assert.equal(await (await h(url("pruef"))).text(), "42");
  assert.equal((await h(url("falsch"))).status, 403);
});
test("Alter Service-Role-Schlüssel geht weiterhin", async () => {
  const a = aufbau({ SUPABASE_SECRET_KEYS: undefined, SUPABASE_SERVICE_ROLE_KEY: "eyJalt" });
  await a.sende(kommentar("WEG"));
  assert.equal(a.zeilen[0].status, "gesendet");
});
test("Secrets: Gross-/Kleinschreibung und Leerraum egal", () => {
  const env = leseEnv({ Meta_System_Token: " abc\n" });
  assert.equal(env("META_SYSTEM_TOKEN"), "abc");
  assert.equal(env("FEHLT"), undefined);
});
