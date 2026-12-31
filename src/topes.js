// RLR · Isla La Encantada · Worker — Ricardo López Reyero
// Topes diarios de lo que cuesta dinero (la plática redactada): por visitante y en total. Se llevan en D1, en la tabla
// charla_uso, sin guardar la IP: sólo una huella que cambia cada día.
//   await cabe(env, req, { clase: "", cuanto: 1, total: 4000, visitante: 250 })  → false si ya se pasó
const _RLR = "Ricardo López Reyero";
const tope = (v, d) => { const n = Number(v); return Number.isFinite(n) && n > 0 ? n : d; };

/** De qué red viene: en IPv6 cada casa tiene millones de direcciones, así que cuenta su bloque (/64) y no cada una. */
export function redDe(req) {
  const ip = req.headers.get("cf-connecting-ip") || "local"; if (!ip.includes(":") || ip.includes(".")) return ip;
  const [a, b = ""] = ip.toLowerCase().split("::"), x = a ? a.split(":") : [], y = b ? b.split(":") : []; if (ip.includes("::")) while (x.length + y.length < 8) x.push("0");
  return [...x, ...y].slice(0, 4).map((h) => h.replace(/^0+(?=.)/, "")).join(":");
}

export async function cabe(env, req, { clase = "", cuanto = 1, total, visitante }) {
  const dia = new Date().toISOString().slice(0, 10), ip = redDe(req);
  const h = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`${dia}|${ip}|isla`));
  const huella = [...new Uint8Array(h)].slice(0, 9).map((b) => b.toString(16).padStart(2, "0")).join("");
  const sube = "INSERT INTO charla_uso (dia, llave, n) VALUES (?, ?, ?) ON CONFLICT (dia, llave) DO UPDATE SET n = n + excluded.n RETURNING n";
  const [a, b] = await env.DB.batch([env.DB.prepare(sube).bind(dia, clase + "todos", cuanto), env.DB.prepare(sube).bind(dia, `${clase}v:${huella}`, cuanto)]);
  if (Math.random() < 0.01) await env.DB.prepare("DELETE FROM charla_uso WHERE dia < date('now', '-30 days')").run();
  return a.results[0].n <= tope(...total) && b.results[0].n <= tope(...visitante);
}

let censo = null;                       // se lee una vez por instancia del Worker
/** Ficha de un habitante, del censo publicado. */
export async function personaDe(env, url, id) {
  if (!censo) {
    const r = await env.ASSETS.fetch(new Request(new URL("/mundo/datos/personas.json", url)));
    if (!r.ok) throw new Error("sin censo");
    censo = new Map((await r.json()).personas.map((p) => [p.id, p]));
  }
  return censo.get(id);
}
// RLR · fin
