// RLR · Isla La Encantada · Worker — Ricardo López Reyero
// /api/estados: cómo quedó cada llave, apagador y lámpara, para que lo que deja abierto un visitante lo encuentre así el siguiente.
//   GET   → { ok, e: [[id, valor, paso | null, hace cuántos segundos], …] }   sólo lo vigente
//   POST  { c: [[id, valor, paso?], …] }   hasta 24 cambios juntos; se guardan los que existen y se ignoran los demás
// Está APAGADO mientras la variable ESTADOS de wrangler.jsonc no sea "1": contesta «apagado» y la página se queda con lo de cada aparato.
// Lista cerrada: el id tiene que ser de algo que existe en la isla publicada (plano.json + indice.json) y el valor, un entero de su clase.
// No se guarda quién fue, ni texto de nadie. Topes por visitante y en total como en topes.js (tabla charla_uso, clase «e:»).
// Qué caduca y cuándo: cuartos y villas a las 24 h; luces de áreas comunes, 1 h (para entonces ya pasó la ronda); su agua, 5 min.
import { cabe } from "./topes.js";
import { CLASES, CASAS_LLAVES } from "../web/mundo/js/nucleo/clases_estado.js";
import { USOS } from "../web/mundo/js/objetos/usos_tabla.js";
import { rutinaDe, aguaComun, AGUA } from "../web/mundo/js/gente/rutinas.js";

const _RLR = "Ricardo López Reyero";
const TOPE_DIA = 20000, TOPE_VISITANTE = 600, JUNTOS = 24, FILAS = 1000, GUARDA = 20, HORA = 3600e3;
const json = (datos, status = 200, h = {}) => new Response(JSON.stringify(datos), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", "x-content-type-options": "nosniff", "x-robots-tag": "noindex", ...h } });
const VARIANTES = ["villa", "villa_b", "villa_c"], ANCLA = { r: "regadera", l: "lavabo", k: "tarja", t: "tina", f: "luz", v: "vano" };

const SE_PRENDEN = new Set(USOS.filter((u) => u.hace === "luz" && !u.ancla).map((u) => u.id));

let isla = null;                       // se lee una vez por instancia del Worker
async function laIsla(env, url) {
  if (isla) return isla;
  const [p, i] = await Promise.all(["/mundo/datos/plano.json", "/mundo/modelos/indice.json"].map(async (r) => { const x = await env.ASSETS.fetch(new Request(new URL(r, url))); if (!x.ok) throw new Error("sin " + r); return x.json(); }));
  const piezas = new Map(p.piezas.map((q) => [q.id, { tipo: q.tipo, modelo: q.tipo === "villa" ? VARIANTES[q.variante || 0] : q.tipo }]));
  return (isla = { piezas, anclas: (m) => i[m]?.anclas || {} });
}

/** Revisa un cambio contra lo que existe. Devuelve { id, v, f, vive } o null. */
export function revisa(I, c) {
  if (!Array.isArray(c) || typeof c[0] !== "string" || c[0].length > 90) return null;
  const [id, v, f = null] = c, m = /^([a-z]):([a-z0-9_]{1,40}):([a-z0-9_.]{0,44})$/.exec(id); if (!m) return null;
  const [, clase, pieza, cual] = m, tope = Object.hasOwn(CLASES, clase) ? CLASES[clase] : -1; if (tope < 0 || !Number.isInteger(v) || v < 0 || v > tope) return null;
  if (Object.hasOwn(CASAS_LLAVES, pieza)) return CASAS_LLAVES[pieza].includes(`${clase}:${cual}`) ? { id, v, f: null, vive: 24 * HORA } : null;
  const p = I.piezas.get(pieza); if (!p) return null; const A = I.anclas(p.modelo), n = (k) => (A[k] || []).length;
  if (clase === "z") {
    if (!(A.apagador || []).some((a) => (a.zona || "") === cual)) return null;
    const r = rutinaDe(p.tipo === "villa" ? "villa" : p.modelo, cual); if (!r) return { id, v, f: null, vive: 24 * HORA };
    return Number.isInteger(f) && f >= 0 && f < r.pasos.length ? { id, v, f, vive: HORA } : null;
  }
  if (clase === "o") { const o = /^(\d{1,4})\.([a-z_]{1,30})\.(\d{1,3})$/.exec(cual); return o && +o[1] < n("conjunto") && SE_PRENDEN.has(o[2]) ? { id, v, f: null, vive: 24 * HORA } : null; }
  if (!/^\d{1,3}$/.test(cual) || +cual >= n(ANCLA[clase])) return null;
  return { id, v, f: null, vive: clase !== "f" && aguaComun(p.modelo, clase) ? AGUA.olvidada * 1000 : 24 * HORA };
}

export async function estados(req, env, url, ctx, origenOk) {
  if (env.ESTADOS !== "1") return json({ ok: false, motivo: "apagado" });
  const ahora = Date.now();
  if (req.method === "GET") {
    const de = req.headers.get("sec-fetch-site"); if (de && de !== "same-origin") return json({ ok: false, motivo: "origen" }, 403);
    // Todos reciben lo mismo: se guarda unos segundos en la orilla, y así mil visitantes no son mil lecturas a la base
    const guardado = globalThis.caches?.default, llave = new Request(new URL("/api/estados", url)); const ya = await guardado?.match(llave); if (ya) return ya;
    const { results } = await env.DB.prepare("SELECT id, v, f, t FROM estados WHERE hasta > ? ORDER BY t DESC LIMIT ?").bind(ahora, FILAS).all();
    const r = json({ ok: true, e: results.map((x) => [x.id, x.v, x.f, Math.max(0, Math.round((ahora - x.t) / 1000))]) }, 200, { "cache-control": `public, max-age=${GUARDA}` });
    if (guardado) ctx?.waitUntil?.(guardado.put(llave, r.clone()));
    return r;
  }
  if (req.method !== "POST") return json({ ok: false }, 405);
  if (!origenOk) return json({ ok: false, motivo: "origen" }, 403);
  let cuerpo; try { const t = await req.text(); if (t.length > 4000) return json({ ok: false, motivo: "largo" }, 413); cuerpo = JSON.parse(t); } catch { return json({ ok: false, motivo: "cuerpo" }, 400); }
  if (!Array.isArray(cuerpo?.c) || !cuerpo.c.length || cuerpo.c.length > JUNTOS) return json({ ok: false, motivo: "cuerpo" }, 400);
  const I = await laIsla(env, url), buenos = new Map(); for (const c of cuerpo.c) { const b = revisa(I, c); if (b) buenos.set(b.id, b); }
  if (!buenos.size) return json({ ok: false, motivo: "no-existe" }, 400);
  if (!(await cabe(env, req, { clase: "e:", cuanto: buenos.size, total: [env.ESTADOS_TOPE_DIA, TOPE_DIA], visitante: [env.ESTADOS_TOPE_VISITANTE, TOPE_VISITANTE] }))) return json({ ok: false, motivo: "tope" }, 429);
  const pon = env.DB.prepare("INSERT INTO estados (id, v, f, t, hasta) VALUES (?, ?, ?, ?, ?) ON CONFLICT (id) DO UPDATE SET v = excluded.v, f = excluded.f, t = excluded.t, hasta = excluded.hasta");
  const lote = [...buenos.values()].map((b) => pon.bind(b.id, b.v, b.f, ahora, ahora + b.vive));
  if (Math.random() < 0.03) lote.push(env.DB.prepare("DELETE FROM estados WHERE hasta <= ? OR t < (SELECT t FROM estados ORDER BY t DESC LIMIT 1 OFFSET ?)").bind(ahora, FILAS));      // de vez en cuando barre lo caducado y lo que pase del cupo
  await env.DB.batch(lote);
  return json({ ok: true, n: buenos.size });
}
// RLR · fin
