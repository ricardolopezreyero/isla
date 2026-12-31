// RLR · Isla La Encantada — Ricardo López Reyero
// La red del mundo. Internet de verdad se calla, falla y llega a ratos: aquí se resuelve una sola vez para todos.
//   · Todo fetch a modelos/, datos/, tex/ y lib/ (y a las personas del Avatar) pasa por `trae`, sin que quien lo pide haga nada: si una descarga se queda callada
//     o el servidor falla, se vuelve a pedir.
//   · adelanta()   al abrir la página pide en paralelo lo que se va a usar (lista: herramientas/precarga.cjs, una por calidad), para que
//                  ninguna parte del mundo espere a que otra termine. Lo adelantado se guarda hasta que alguien lo usa.
//   · Lo bajado se queda en el aparato (nucleo/alacena.js): la siguiente visita lo toma de ahí.
//   · imagenDe(url) → Image ya abierta · pixeles(url) → { w, h, d } sus píxeles
//   · window.__latido sube con cada pedazo que llega: lo lee el vigilante de index.html, que recarga si todo se detiene.
// Prueba: herramientas/pruebas/red.cjs (la isla abre aunque la red falle).  ?sinadelanto=1 apaga el adelanto.
import { eligeCalidad } from './ajustes.js';
import { busca, guarda } from './alacena.js';

const CALLADA = 9000, INTENTOS = 6, A_LA_VEZ = 8, NUESTRO = /^\/mundo\/(modelos|datos|tex|lib)\//;     // ms sin que llegue nada para darla por muerta
export const GENERADOR = 'https://avatar.capitaltorreon.com/isla/2/';                                                // las personas que hace el Avatar también bajan por aquí (gente/generador.js)
const real = window.fetch.bind(window), guardado = new Map(), pedidos = new Set(), leidos = new Map();
const base = new URL('../../', import.meta.url), espera = ms => new Promise(r => setTimeout(r, ms));
window.__latido = 0;

/** Baja un archivo completo; si se calla o el servidor truena, lo vuelve a pedir. Un 404 se entrega tal cual. */
async function baja(url) {
  for (let v = 1; ; v++) {
    const corte = new AbortController(); let reloj = 0;
    const vivo = () => { clearTimeout(reloj); reloj = setTimeout(() => corte.abort(new Error('se quedó callada')), CALLADA); window.__latido++; };
    try {
      vivo(); const r = await real(url, { signal: corte.signal, cache: v > 2 ? 'reload' : 'default' });
      if (r.status === 429 || r.status >= 500) throw new Error(r.status);
      const partes = [], lector = r.body?.getReader(); vivo();
      for (let p; lector && !(p = await lector.read()).done;) { partes.push(p.value); vivo(); }
      return { cuerpo: new Blob(partes, { type: r.headers.get('content-type') || '' }), status: r.status };
    } catch (err) {
      if (v >= INTENTOS) throw new TypeError(`No bajó ${url}: ${err?.message || err}`);
      await espera(Math.min(4000, 250 * 2 ** v));
    } finally { clearTimeout(reloj); }
  }
}

/** De la alacena si ya está; si no, de internet, y se guarda. */
async function consigue(url) {
  const ya = await busca(url); if (ya) { window.__latido++; return ya; }
  const r = await baja(url); if (r.status === 200) guarda(url, r.cuerpo); return r;
}

/** Como fetch, pero insistente; si ya se había adelantado, entrega eso y lo suelta. */
export async function trae(url) {
  const dir = new URL(url, document.baseURI).href; pedidos.add(dir);
  const ya = guardado.get(dir); guardado.delete(dir);
  const { cuerpo, status } = await (ya || consigue(dir));
  return new Response(cuerpo, { status, headers: { 'content-type': cuerpo.type } });
}
window.fetch = (que, op) => {
  const pide = que instanceof Request, u = new URL(pide ? que.url : que, document.baseURI);
  return (u.origin === location.origin && NUESTRO.test(u.pathname) || u.href.startsWith(GENERADOR)) && ((op?.method || (pide && que.method) || 'GET') === 'GET') ? trae(u.href) : real(que, op);
};

let lista = null;
async function adelantaEstos(archivos, obreros) {
  const cola = archivos.slice();
  await Promise.all(Array.from({ length: obreros }, async () => {
    for (let a; (a = cola.shift());) {
      const dir = new URL(a[0], location.origin).href; if (pedidos.has(dir)) continue;                   // alguien ya lo pidió por su cuenta
      pedidos.add(dir); const p = consigue(dir); guardado.set(dir, p); await p.catch(() => {});
    }
  }));
}
/** Se llama una vez, antes que nada: el código por su vía y lo demás de ocho en ocho. */
export async function adelanta() {
  const q = new URLSearchParams(location.search); if (['sinadelanto', 'solo', 'sin'].some(k => q.has(k))) return;
  try {
    const todas = await (await trae(new URL('datos/precarga.json', base))).json(); lista = todas[eligeCalidad(q).nombre] || todas.alta;
    for (const [u] of lista.archivos) if (u.endsWith('.js') && !/\/libs?\/.*(transcoder|worker)/.test(u)) document.head.append(Object.assign(document.createElement('link'), { rel: 'modulepreload', href: u }));
    lista.archivos = lista.archivos.map((a, i) => [...a, i < lista.entrada]).filter(([u]) => NUESTRO.test(u) && !/\.(js|css)$/.test(u));
    await adelantaEstos(lista.archivos.filter(a => a[2]), A_LA_VEZ);
  } catch (err) { console.warn('[red] sin adelanto', err); }
}
/** Al abrir el telón: lo de la segunda tanda, con menos prisa para no estorbar al que ya camina. */
export const adelantaResto = () => lista && adelantaEstos(lista.archivos.filter(a => !a[2]), 4);
/** Con todo puesto, lo adelantado que nadie usó se suelta. */
export const sueltaAdelanto = () => { guardado.clear(); leidos.clear(); lista = null; };

/** Preguntarle algo a nuestro servidor (/api/…): una sola vez, con prisa y sin insistir. Devuelve su respuesta o null: la isla nunca depende de esto. */
export async function apiDe(ruta, cuerpo = null, tope = 6000) {
  const corte = new AbortController(), reloj = setTimeout(() => corte.abort(), tope);
  try { const r = await real(ruta, { signal: corte.signal, ...(cuerpo ? { method: 'POST', keepalive: true, headers: { 'content-type': 'application/json' }, body: JSON.stringify(cuerpo) } : {}) }); return r.ok || r.status === 429 ? await r.json() : null; } catch { return null; } finally { clearTimeout(reloj); }
}

/** La plaza (los visitantes en vivo y su chat, social/linea.js): su conexión abierta y el ir y venir de fotos y audios, que ya van cifrados. */
export const enchufa = ruta => new WebSocket(location.origin.replace(/^http/, 'ws') + ruta);
export async function apiCruda(ruta, op = {}, tope = 45000) {
  const corte = new AbortController(), reloj = setTimeout(() => corte.abort(), tope);
  try { return await real(ruta, { ...op, signal: corte.signal }); } catch { throw Object.assign(new Error('red'), { motivo: 'red' }); } finally { clearTimeout(reloj); }
}

export async function imagenDe(url) {
  const r = await fetch(url); if (!r.ok) throw new Error(`${r.status} ${url}`);
  const img = new Image(), dir = URL.createObjectURL(await r.blob()); img.src = dir;
  try { await img.decode(); } finally { URL.revokeObjectURL(dir); }
  return img;
}
/** Compartido: las máscaras del terreno las leen varias capas y se abren una sola vez (sólo lectura). */
export function pixeles(url) { if (!leidos.has(url)) leidos.set(url, abrePixeles(url)); return leidos.get(url); }
async function abrePixeles(url) {
  const img = await imagenDe(url), cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
  const g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0);
  return { w: img.width, h: img.height, d: g.getImageData(0, 0, img.width, img.height).data };
}
