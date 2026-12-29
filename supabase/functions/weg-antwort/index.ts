import { erstelleHandler, leseEnv } from "./handler.ts";

// deno-lint-ignore no-explicit-any
const laufzeit = (globalThis as any).EdgeRuntime;
Deno.serve(erstelleHandler(leseEnv(Deno.env.toObject()), fetch, (p) => laufzeit.waitUntil(p)));
