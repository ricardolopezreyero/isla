// RLR · Isla La Encantada — Ricardo López Reyero
// El servidor de voz, con una ElevenLabs de mentiras (no gasta crédito): sin llave avisa, con llave pasa el audio con el
// modelo y la voz correctos, respeta los topes y no deja pasar lo que no debe.
//   node herramientas/pruebas/voz.mjs
import fs from 'node:fs';
import { voz, vozDe } from '../../src/voz.js';
const _RLR = 'Ricardo López Reyero', RAIZ = new URL('../../', import.meta.url), censo = fs.readFileSync(new URL('web/mundo/datos/personas.json', RAIZ), 'utf8'), P = JSON.parse(censo).personas;
const usos = new Map(), DB = { prepare: () => ({ bind: (d, l, n) => ({ d, l, n }) }), batch: async l => l.map(x => { usos.set(x.l, (usos.get(x.l) || 0) + x.n); return { results: [{ n: usos.get(x.l) }] }; }) };
const env = { DB, ASSETS: { fetch: async () => new Response(censo) } }, url = new URL('https://isla/api/voz'), con = { ...env, ELEVENLABS_API_KEY: 'x' };
const pide = (c, e = con, ok = true) => voz(new Request(url, { method: 'POST', body: typeof c === 'string' ? c : JSON.stringify(c) }), e, url, ok);
let mal = 0, visto = null; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); };
globalThis.fetch = async (u, o) => { visto = { u: String(u), b: JSON.parse(o.body), h: o.headers }; return new Response(new Uint8Array([1, 0, 2, 0])); };
dice((await pide({ id: 1, texto: 'hola' }, env)).status === 503, 'sin llave: 503, el mundo usa la voz del navegador');
dice((await pide({ id: 1, texto: 'hola' }, con, false)).status === 403, 'desde otra página: 403');
const r = await pide({ id: P[3].id, texto: 'Hola, <b>¿vamos</b> a la playa? [shouting]' });
dice(r.status === 200 && (await r.arrayBuffer()).byteLength === 4 && visto.b.model_id === 'eleven_v4_turbo', `con llave: pasa el audio, modelo ${visto.b.model_id}`);
dice(visto.u.includes(vozDe(P[3])) && visto.u.includes('/stream?output_format=pcm_24000') && !/[<>]|shouting\]/.test(visto.b.text), `texto limpio: «${visto.b.text}»`);
dice((await pide({ id: 999999, texto: 'hola' })).status === 404 && (await pide('no es json')).status === 400 && (await pide({ id: 1, texto: '  ' })).status === 400, 'persona que no existe o cuerpo malo: se rechaza');
usos.clear(); let n = 0; while ((await pide({ id: 1, texto: 'a'.repeat(400) }, { ...con, VOZ_TOPE_VISITANTE: '2500' })).status === 200) n++;
dice(n === 6, `tope por visitante: ${n} frases de 400 letras y luego 429`);
const cuantas = s => new Set(P.filter(p => p.sexo === s).map(vozDe)).size; dice(cuantas('f') > 8 && (cuantas('m') > 6 || !P.some(p => p.sexo === 'm')) && P.every(p => vozDe(p)), `voces: ${cuantas('f')} de mujer, ${cuantas('m')} de hombre`);
process.exit(mal ? 1 : 0);
