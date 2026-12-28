// RLR · Isla La Encantada · Worker — Ricardo López Reyero
// POST /api/charla: redacta lo que contesta un habitante de la isla con un modelo de lenguaje (Claude).
// El navegador manda quién habla (id del censo de habitantes), la plática hasta ahora y el «acto» que decidió el
// algoritmo de naturalidad (web/mundo/js/gente/naturalidad.js); aquí se arma el guion de esa persona y se devuelve la
// frase en texto, conforme sale. Lo que llega del navegador se toma como dato, nunca como instrucción: el guion
// sale del censo publicado y el acto es uno de una lista cerrada.
// Sin la llave (secreto ANTHROPIC_API_KEY) contesta 503 y el mundo usa su motor local, que no cuesta nada.
// Topes diarios en D1 (tabla charla_uso) para que nadie gaste de más: por visitante y en total.
import Anthropic from "@anthropic-ai/sdk";
import { GUION_COMUN, guion, apunte, ACTOS_VALIDOS, CITAS } from "../web/mundo/js/gente/naturalidad.js";

const MODELO = "claude-opus-5-6";
const TOPE_DIA = 4000, TOPE_VISITANTE = 250;
const TEXTO = { "content-type": "text/plain; charset=utf-8", "cache-control": "no-store, no-transform", "x-content-type-options": "nosniff", "x-robots-tag": "noindex" };
const json = (datos, status) => new Response(JSON.stringify(datos), { status, headers: { ...TEXTO, "content-type": "application/json; charset=utf-8" } });

let censo = null;                       // se lee una vez por instancia del Worker
async function personaDe(env, url, id) {
  if (!censo) {
    const r = await env.ASSETS.fetch(new Request(new URL("/mundo/datos/personas.json", url)));
    if (!r.ok) throw new Error("sin censo");
    censo = new Map((await r.json()).personas.map((p) => [p.id, p]));
  }
  return censo.get(id);
}

/** Cuenta este turno; devuelve false si ya se pasó el tope del día (por visitante o en total). */
async function cabe(env, req) {
  const dia = new Date().toISOString().slice(0, 10);
  const ip = req.headers.get("cf-connecting-ip") || "local";
  const h = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`${dia}|${ip}|isla`));
  const llave = "v:" + [...new Uint8Array(h)].slice(0, 9).map((b) => b.toString(16).padStart(2, "0")).join("");
  const sube = "INSERT INTO charla_uso (dia, llave, n) VALUES (?, ?, 1) ON CONFLICT (dia, llave) DO UPDATE SET n = n + 1 RETURNING n";
  const [a, b] = await env.DB.batch([env.DB.prepare(sube).bind(dia, "todos"), env.DB.prepare(sube).bind(dia, llave)]);
  if (Math.random() < 0.01) await env.DB.prepare("DELETE FROM charla_uso WHERE dia < date('now', '-30 days')").run();
  const tope = (v, d) => { const n = Number(v); return Number.isFinite(n) && n > 0 ? n : d; };
  return a.results[0].n <= tope(env.CHARLA_TOPE_DIA, TOPE_DIA) && b.results[0].n <= tope(env.CHARLA_TOPE_VISITANTE, TOPE_VISITANTE);
}

/** Deja de lo que mandó el navegador sólo lo que tiene la forma esperada. */
function limpia(c) {
  const e = c.estado && typeof c.estado === "object" ? c.estado : {};
  const acto = ACTOS_VALIDOS.includes(c.acto) ? c.acto : "platica";
  const mensajes = [];
  for (const m of Array.isArray(c.mensajes) ? c.mensajes.slice(-16) : []) {
    const texto = typeof m?.texto === "string" ? m.texto.replace(/[\u0000-\u001f\u007f]+/g, " ").trim().slice(0, 400) : "";
    if (!texto || (m.de !== "v" && m.de !== "h")) continue;
    const role = m.de === "v" ? "user" : "assistant", ant = mensajes[mensajes.length - 1];
    if (ant && ant.role === role) ant.content += "\n" + texto; else mensajes.push({ role, content: texto });
  }
  if (!mensajes.length || mensajes[0].role !== "user") mensajes.unshift({ role: "user", content: "(Un visitante se te acerca.)" });
  if (mensajes[mensajes.length - 1].role !== "user") mensajes.push({ role: "user", content: acto.endsWith("_llega") ? "(Llegan juntos al lugar.)" : "(El visitante te mira, esperando.)" });
  return {
    id: Number.isInteger(c.id) ? c.id : 0,
    d: { acto, extra: (Array.isArray(c.extra) ? c.extra : []).filter((x) => x === "invita" || x === "sugiere_cuenta"), lugar: Object.hasOwn(CITAS, c.lugar) ? c.lugar : null },
    e: {
      visitante: typeof e.visitante === "string" && /^[A-Za-zÁÉÍÓÚÑáéíóúñ]{2,20}$/.test(e.visitante) ? e.visitante : null,
      veces: Math.min(99, Math.max(0, Math.floor(Number(e.veces)) || 0)), enMesa: e.enMesa === true,
      invito: e.invito === "avatar" || e.invito === "visitante" ? e.invito : null, seguidas: Math.min(5, Math.max(0, Math.floor(Number(e.seguidas)) || 0)),
    },
    ctx: { hora: Number.isFinite(c.hora) ? ((c.hora % 24) + 24) % 24 : 19, sitio: typeof c.sitio === "string" && /^[A-Za-zÁÉÍÓÚÑáéíóúñ ]{3,40}$/.test(c.sitio) ? c.sitio : null },
    mensajes,
  };
}

export async function charla(req, env, url, ctx, origenOk) {
  if (req.method !== "POST") return json({ ok: false }, 405);
  if (!origenOk) return json({ ok: false, motivo: "origen" }, 403);
  if (!env.ANTHROPIC_API_KEY) return json({ ok: false, motivo: "sin-cerebro" }, 503);
  let cuerpo;
  try { const t = await req.text(); if (t.length > 24000) return json({ ok: false, motivo: "largo" }, 413); cuerpo = JSON.parse(t); } catch { return json({ ok: false, motivo: "cuerpo" }, 400); }
  if (!cuerpo || typeof cuerpo !== "object") return json({ ok: false, motivo: "cuerpo" }, 400);
  const q = limpia(cuerpo);
  const p = await personaDe(env, url, q.id);
  if (!p) return json({ ok: false, motivo: "persona" }, 404);
  try { if (!(await cabe(env, req))) return json({ ok: false, motivo: "tope" }, 429); } catch (err) { console.error("[charla] tope", err); return json({ ok: false, motivo: "tope" }, 503); }

  const modelo = env.MODELO_CHARLA || MODELO, ligero = /haiku/.test(modelo);
  const cliente = new Anthropic({ apiKey: env.ANTHROPIC_API_KEY, maxRetries: 1, timeout: 25000 });
  const pedido = {
    model: modelo,
    system: [{ type: "text", text: GUION_COMUN }, { type: "text", text: guion(p) }, { type: "text", text: "Indicación para este turno (no la menciones): " + apunte(q.e, q.d, q.ctx) }],
    messages: q.mensajes,
    output_config: { effort: "low" },
    // Haiku contesta sin pensar en voz baja (es lo más rápido); en los demás el pensamiento no se apaga y cuenta para max_tokens
    ...(ligero ? { max_tokens: 220, thinking: { type: "disabled" } } : { max_tokens: 1500, betas: ["server-side-fallback-2026-07-01"], fallbacks: "default" }),
  };
  let flujo, it, primero;
  try {
    flujo = cliente.beta.messages.stream(pedido);
    it = flujo[Symbol.asyncIterator]();
    primero = await it.next();                    // si la llave o el modelo fallan, se sabe aquí y el mundo contesta por su cuenta
  } catch (err) {
    console.error("[charla]", err?.status, err?.message);
    return json({ ok: false, motivo: "modelo" }, err?.status === 429 || err?.status === 529 ? 503 : 502);
  }
  const { readable, writable } = new TransformStream(), sale = writable.getWriter(), cod = new TextEncoder();
  ctx.waitUntil((async () => {
    try {
      for (let r = primero; !r.done; r = await it.next()) {
        const ev = r.value;
        if (ev.type === "content_block_delta" && ev.delta.type === "text_delta") await sale.write(cod.encode(ev.delta.text));
      }
      const fin = await flujo.finalMessage();
      if (fin.stop_reason === "refusal") console.warn("[charla] el modelo declinó", fin.stop_details?.category ?? "");
    } catch (err) { console.error("[charla] corte", err?.status, err?.message); } finally { try { await sale.close(); } catch { /* ya cerrado */ } }
  })());
  return new Response(readable, { headers: TEXTO });
}
// RLR · fin
