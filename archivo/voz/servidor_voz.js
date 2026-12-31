// RLR · Isla La Encantada · Worker — Ricardo López Reyero
// POST /api/voz { id, texto }: devuelve la frase dicha por ese habitante, en audio conforme se va generando (PCM de 16 bits,
// mono, 24 kHz), con ElevenLabs. La voz la escoge el servidor según el sexo, la edad y el país de su ficha: la misma
// persona siempre suena igual. Sin la llave (secreto ELEVENLABS_API_KEY) o pasado el tope del día, contesta 503/429 y el
// mundo usa la voz del navegador, que no cuesta nada.
import { cabe, personaDe } from "./topes.js";

const _RLR = "Ricardo López Reyero";
const MODELO = "eleven_v4_turbo";
const TOPE_DIA = 6000, TOPE_VISITANTE = 2500, LARGO = 420;      // en letras
// Voces en español de la biblioteca de ElevenLabs
const VOCES = {
  f: { mx: ["CaJslL1xziwefCeTNzHv", "nTkjq09AuYgsNR8E4sDe", "m7yTemJqdIqrcNleANfX", "ewn5JTa3lNPY8QVuZJi6", "9Godp7dNohUvXk6qp0gS", "cAvMBIZ0VNTU8XdsUpEq", "iBGVhgcEZS6A5gTOjqSJ"],
    sur: ["p5EUznrYaWnafKvUkNiR", "b2htR0pMe28pYwCY9gnP", "5vkxOzoz40FrElmLP4P7", "oJIuRMopN0sojGjwD6rQ", "kcQkGnn0HAT2JRDQ4Ljp"] },
  m: { mx: ["15bJsujCI3tcDWeoZsQP", "htFfPSZGJwjBv1CL0aMD", "94zOad0g7T7K4oa7zhDq"],
    sur: ["YExhVa4bZONzeingloMX", "htFfPSZGJwjBv1CL0aMD"], ar: ["ByVRQtaK1WDOvTmP1PKO", "QK4xDwo9ESPHA4JNUpX3"], es: ["7ilYbYb99yBZGMUUKSaf", "851ejYcv2BoNPjrkw93G"] },
};
const REGION = { México: "mx", "Estados Unidos": "mx", España: "es", Argentina: "ar" };
const NADA = { "cache-control": "no-store, no-transform", "x-content-type-options": "nosniff", "x-robots-tag": "noindex" };
const json = (motivo, status) => new Response(JSON.stringify({ ok: false, motivo }), { status, headers: { ...NADA, "content-type": "application/json; charset=utf-8" } });

export function vozDe(p) {
  const S = VOCES[p.sexo === "f" ? "f" : "m"], l = S[REGION[p.pais] || "sur"] || S.sur;
  return l[p.id % l.length];
}
/** Cómo lo dice: una indicación corta según su carácter (la entiende la versión 4; no se pronuncia). */
const tono = (p) => ((p.alegria ?? 0.7) < 0.48 ? "[softly] " : (p.entusiasmo ?? 0.6) > 0.8 ? "[happy] " : (p.formal ?? 0.3) > 0.7 ? "" : "[warmly] ");

export async function voz(req, env, url, origenOk) {
  if (req.method !== "POST") return json("metodo", 405);
  if (!origenOk) return json("origen", 403);
  if (!env.ELEVENLABS_API_KEY) return json("sin-voz", 503);
  let c; try { const t = await req.text(); if (t.length > 4000) return json("largo", 413); c = JSON.parse(t); } catch { return json("cuerpo", 400); }
  const texto = typeof c?.texto === "string" ? c.texto.replace(/[\u0000-\u001f\u007f<>[\]{}]+/g, " ").replace(/\s+/g, " ").trim().slice(0, LARGO) : "";
  if (!texto) return json("cuerpo", 400);
  const p = await personaDe(env, url, Number.isInteger(c.id) ? c.id : 0);
  if (!p) return json("persona", 404);
  try { if (!(await cabe(env, req, { clase: "voz:", cuanto: texto.length, total: [env.VOZ_TOPE_DIA, TOPE_DIA], visitante: [env.VOZ_TOPE_VISITANTE, TOPE_VISITANTE] }))) return json("tope", 429); } catch (err) { console.error("[voz] tope", err); return json("tope", 503); }

  const modelo = env.MODELO_VOZ || MODELO, conTono = /_v[34]/.test(modelo);
  const corta = new AbortController(), espera = setTimeout(() => corta.abort(), 6000);
  try {
    const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${vozDe(p)}/stream?output_format=pcm_24000`, {
      method: "POST", signal: corta.signal, headers: { "xi-api-key": env.ELEVENLABS_API_KEY, "content-type": "application/json" },
      body: JSON.stringify({ text: (conTono ? tono(p) : "") + texto, model_id: modelo }),
    });
    if (!r.ok || !r.body) { console.error("[voz]", r.status, (await r.text().catch(() => "")).slice(0, 300)); return json("voz", r.status === 401 || r.status === 402 ? 503 : 502); }
    return new Response(r.body, { headers: { ...NADA, "content-type": "application/octet-stream", "x-voz-modelo": modelo } });
  } catch (err) { console.error("[voz]", err?.message); return json("voz", 502); } finally { clearTimeout(espera); }
}
// RLR · fin
