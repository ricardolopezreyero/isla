// RLR · Isla La Encantada · Worker — Ricardo López Reyero
// /api/comentarios: lo que la gente escribe en Ajustes → Sugerencias y comentarios.
//   POST { cid, gusta, no_gusta, pondria, cambiaria, piropo } → { ok }      basta con contestar una
// 1. Primero se guarda en la base (tabla comentarios): aunque el correo falle, no se pierde.
// 2. Luego llega a soporte@ con el asunto «[Isla] Comentario …», por el buzón de la casa (Worker correo-capitaltorreon, enlace CORREO). Si no se pudo, el reloj lo intenta cada hora.
// 3. El día 1 de cada mes, a las 9 de Torreón, sale «[Isla] Resumen de …»: todo lo del mes, junto y ordenado por pregunta.
// La etiqueta: el remitente es soporte+isla-…@ y el asunto empieza con [Isla]. Quien escribe no deja nombre ni correo, así que no hay a quién contestarle.
// Ese buzón también atiende a CapitalTorreon y acepta 60 por hora: de aquí salen cuando mucho 20 por hora y 60 al día, y los demás esperan turno (en el resumen del mes van todos).
// Prueba: herramientas/pruebas/comentarios.mjs
import { cabe } from "./topes.js";
import { PREGUNTAS, LARGO } from "../web/mundo/js/nucleo/preguntas.js";

const _RLR = "Ricardo López Reyero", HORA = 3600e3, DIA = 24 * HORA, AQUI = -6 * HORA;      // Torreón: seis horas menos, todo el año
const TOPE_DIA = 1000, TOPE_VISITANTE = 8, POR_HORA = 20, POR_DIA = 60, GUARDA = 365 * DIA, HOJA = 9000;  // HOJA: letras por correo del resumen (el buzón corta en 10,000)
const MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"];
const json = (datos, status = 200) => new Response(JSON.stringify(datos), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", "x-content-type-options": "nosniff", "x-robots-tag": "noindex" } });
const limpia = (x) => (typeof x === "string" ? x : "").replace(/\r\n?/g, "\n").replace(/[\u0000-\u0009\u000b-\u001f\u007f\u202a-\u202e\u2066-\u2069]/g, " ").replace(/\n{3,}/g, "\n\n").trim().slice(0, LARGO);
const ABC = "23456789abcdefghjkmnpqrstuvwxyz", folio = () => [...crypto.getRandomValues(new Uint8Array(8))].map((n) => ABC[n % ABC.length]).join("");
const fecha = (t) => { const d = new Date(t + AQUI); return `${d.getUTCDate()} de ${MESES[d.getUTCMonth()]}`; };
const reloj = (t) => new Date(t + AQUI).toISOString().slice(11, 16);

export async function comentarios(req, env, ctx, origenOk) {
  if (req.method !== "POST") return json({ ok: false }, 405);
  if (!origenOk) return json({ ok: false, motivo: "origen" }, 403);
  let c; try { const t = await req.text(); if (t.length > 30000) return json({ ok: false, motivo: "largo" }, 413); c = JSON.parse(t); } catch { return json({ ok: false, motivo: "cuerpo" }, 400); }
  if (!c || typeof c !== "object" || !/^[\w-]{12,40}$/.test(c.cid || "")) return json({ ok: false, motivo: "cuerpo" }, 400);
  const dice = PREGUNTAS.map((p) => limpia(c[p.id])); if (!dice.some((x) => x.length > 1)) return json({ ok: false, motivo: "vacio" }, 400);
  if (await env.DB.prepare("SELECT 1 FROM comentarios WHERE cid = ?").bind(c.cid).first()) return json({ ok: true });
  if (!(await cabe(env, req, { clase: "s:", total: [TOPE_DIA, TOPE_DIA], visitante: [TOPE_VISITANTE, TOPE_VISITANTE] }))) return json({ ok: false, motivo: "tope" }, 429);
  await env.DB.prepare(`INSERT INTO comentarios (cid, folio, t, ${PREGUNTAS.map((p) => p.id).join(", ")}) VALUES (?, ?, ?${", ?".repeat(PREGUNTAS.length)}) ON CONFLICT (cid) DO NOTHING`).bind(c.cid, folio(), Date.now(), ...dice).run();
  ctx?.waitUntil?.(reparte(env, 2).catch(() => {}));
  return json({ ok: true });
}

/** Un correo a soporte@, por el buzón de la casa. */
async function manda(env, seña, asunto, mensaje) {
  if (!env.CORREO) return false;
  const r = await env.CORREO.fetch("https://correo.capitaltorreon.com/api/soporte", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ correo: `soporte+isla-${seña}@capitaltorreon.com`, nombre: "Isla La Encantada", asunto: `[Isla] ${asunto}`, mensaje }) });
  return r.ok && (await r.json()).ok === true;
}

/** Manda los que esperan, del más viejo al más nuevo. Cada uno se aparta antes de salir, para que no salga dos veces. */
export async function reparte(env, cuantos = POR_HORA, ahora = Date.now()) {
  const { dia, hora } = await env.DB.prepare("SELECT count(*) AS dia, coalesce(sum(toca > ?1), 0) AS hora FROM comentarios WHERE estado <> 'espera' AND toca > ?2").bind(ahora - HORA, ahora - DIA).first(), caben = Math.min(cuantos, POR_HORA - hora, POR_DIA - dia); if (caben <= 0) return 0;
  const { results } = await env.DB.prepare("UPDATE comentarios SET estado = 'saliendo', toca = ?1 WHERE cid IN (SELECT cid FROM comentarios WHERE estado = 'espera' OR (estado = 'saliendo' AND toca < ?2) ORDER BY toca, t LIMIT ?3) RETURNING *").bind(ahora, ahora - 15 * 60e3, caben).all();
  let van = 0;
  for (const c of results) {
    const texto = PREGUNTAS.filter((p) => c[p.id]).map((p) => `${p.pregunta}\n${c[p.id]}`).join("\n\n"), asunto = PREGUNTAS.every((p) => p.id === "piropo" || !c[p.id]) ? "Piropo" : "Comentario";
    const si = await manda(env, c.folio, `${asunto} ${c.folio}`, `${texto}\n\n—\nEscrito en Isla La Encantada el ${fecha(c.t)} a las ${reloj(c.t)}, en Ajustes → Sugerencias y comentarios. Es sólo para leer: no dejó correo para contestarle.`).catch(() => false);
    await env.DB.prepare("UPDATE comentarios SET estado = ? WHERE cid = ?").bind(si ? "enviado" : "espera", c.cid).run(); if (!si) break; van++;      // si el buzón no contesta, los demás esperan a la siguiente hora
  }
  return van;
}

/** El resumen de un mes, en hojas que caben en un correo. Nada se recorta: si es mucho, son más hojas. */
export function resumen(filas, titulo) {
  const hojas = [""], pon = (x) => { if (hojas.at(-1).length + x.length > HOJA) hojas.push(""); hojas[hojas.length - 1] += x; };
  pon(`${titulo}: ${filas.length === 1 ? "escribió 1 persona" : `${filas.length} comentarios`}.\n`);
  for (const p of PREGUNTAS) { const l = filas.filter((c) => c[p.id]); if (!l.length) continue; pon(`\n\n${p.junta.toUpperCase()} (${l.length})\n`); for (const c of l) pon(`\n· ${c[p.id].replace(/\n+/g, "\n  ")}  [${fecha(c.t)}]`); }
  return hojas.map((h) => h.trim());
}

/** Cada hora: lo que no ha salido, el resumen si ya toca, y borrar lo de hace más de un año. */
export async function cadaHora(env, ahora = Date.now()) {
  await reparte(env, POR_HORA, ahora);
  const hoy = new Date(ahora + AQUI), a = hoy.getUTCFullYear(), m = hoy.getUTCMonth(), fin = Date.UTC(a, m, 1) - AQUI, de = Date.UTC(a, m - 1, 1) - AQUI;
  if (ahora >= fin + 9 * HORA) {
    const mes = new Date(Date.UTC(a, m - 1, 1)).toISOString().slice(0, 7), titulo = `${MESES[(m + 11) % 12]} de ${m ? a : a - 1}`;
    await env.DB.prepare("INSERT INTO comentarios_resumen (mes) VALUES (?) ON CONFLICT (mes) DO NOTHING").bind(mes).run();
    const r = await env.DB.prepare("UPDATE comentarios_resumen SET toca = ?1 WHERE mes = ?2 AND listo = 0 AND toca < ?3 RETURNING partes").bind(ahora, mes, ahora - 15 * 60e3).first();
    if (r) {
      const filas = (await env.DB.prepare("SELECT * FROM comentarios WHERE t >= ? AND t < ? ORDER BY t").bind(de, fin).all()).results, hojas = filas.length ? resumen(filas, `Lo que dijeron en Isla La Encantada en ${titulo}`) : [];
      let van = r.partes; while (van < hojas.length && van < r.partes + 10 && await manda(env, `resumen-${mes}-${van + 1}`, `Resumen de ${titulo}${hojas.length > 1 ? ` (${van + 1} de ${hojas.length})` : ""}`, hojas[van]).catch(() => false)) van++;
      await env.DB.prepare("UPDATE comentarios_resumen SET partes = ?, listo = ? WHERE mes = ?").bind(van, van >= hojas.length ? 1 : 0, mes).run();
    }
  }
  await env.DB.prepare("DELETE FROM comentarios WHERE t < ?").bind(ahora - GUARDA).run();
}
// RLR · fin
