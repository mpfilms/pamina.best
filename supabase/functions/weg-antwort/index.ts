import { erstelleHandler } from "./handler.ts";

// deno-lint-ignore no-explicit-any
const laufzeit = (globalThis as any).EdgeRuntime;
Deno.serve(erstelleHandler((n) => Deno.env.get(n), fetch, (p) => laufzeit.waitUntil(p)));
