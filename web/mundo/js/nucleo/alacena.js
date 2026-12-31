// RLR · Isla La Encantada — Ricardo López Reyero
// La alacena: hasta 100 MB de la isla se quedan en el aparato del visitante, para que la próxima vez abra casi sin internet.
//   · busca(url)          lo que ya está guardado (y sigue siendo la versión de hoy), o null
//   · guarda(url, blob)   lo apunta para guardarlo; se escribe de uno en uno y sólo cuando la isla ya abrió
//   · surte(mundo)        con todo puesto, va bajando suave lo que más se usa (datos/frecuentes.json). Se detiene si la imagen se cansa, si la pestaña se esconde,
//                         con el ahorro de datos o con red de celular: ahí sólo se guarda lo que de todos modos se bajó
//   · cuanto() · vacia()  para Ajustes → Tu privacidad
// Cada archivo lleva su huella (datos/huellas.json, se escribe sola al publicar): si cambió, lo guardado ya no sirve y se baja otra vez. Sin ese archivo la alacena no se usa.
// Las personas vienen del Avatar y no traen huella: se usa lo guardado y, si tiene más de un día, se refresca por detrás.
// Todo pasa por aquí desde nucleo/red.js.   ?sinalacena=1 la apaga.   Prueba: herramientas/pruebas/alacena.cjs
const _RLR = 'Ricardo López Reyero', NOMBRE = 'isla-alacena', TOPE = 100e6, DIA = 864e5, CUENTA = '/mundo/alacena.json';
const base = new URL('../../', import.meta.url), deAqui = u => u.origin === location.origin, espera = ms => new Promise(r => setTimeout(r, ms));
const real = window.fetch.bind(window), cola = new Map();
let caja = null, huellas = null, cuenta = {}, tope = 0, escribiendo = false, cerrada = false, permiso = false, apunta = 0;

const hoy = () => Math.floor(Date.now() / DIA), llave = u => u.pathname + '?h=' + (deAqui(u) ? huellas[decodeURIComponent(u.pathname)] : 'avatar');
/** Primero la caja, que está en el aparato y abre al instante; luego la lista de huellas, que viene de internet y puede tardar o no llegar. */
const local = (async () => {
  try {
    if (!('caches' in window) || !isSecureContext || new URLSearchParams(location.search).has('sinalacena')) return false;
    caja = await caches.open(NOMBRE); cuenta = await (await caja.match(CUENTA))?.json().catch(() => null) || {}; return true;
  } catch { return false; }
})();
const lista = async () => { for (let v = 1; v < 4; v++) try { const r = await real(new URL('datos/huellas.json', base), { cache: 'no-cache', signal: AbortSignal.timeout(3000 * v) }); return r.ok ? await r.json() : null; } catch { await espera(500); } return null; };
const abierta = (async () => {
  try {
    const l = lista(); if (!(await local) || !(huellas = await l)) return false; const sitio = await navigator.storage?.estimate?.().catch(() => null);
    tope = cerrada ? 0 : Math.min(TOPE, sitio?.quota ? total() + Math.max(0, sitio.quota - sitio.usage) * 0.2 : TOPE / 2); return true;
  } catch { return false; }
})();
const pronto = Promise.race([abierta, espera(3000).then(() => false)]);          // para abrir no se espera más que esto: si la lista no llegó, se baja todo como siempre
abierta.then(si => { if (si) espera(4000).then(barre); });

export async function busca(url) {
  if (!(await local) || !Object.keys(cuenta).length || !(await pronto)) return null; const u = new URL(url);      // la primera visita no espera a nada: no hay qué buscar
  if (deAqui(u) && !huellas[decodeURIComponent(u.pathname)] || /gente\.json$/.test(u.pathname)) return null;
  const k = llave(u), x = cuenta[k]; if (!x) return null;
  try {
    const r = await caja.match(k); if (!r) { delete cuenta[k]; return null; } const cuerpo = await r.blob(); if (cuerpo.size !== x[0]) { delete cuenta[k]; caja.delete(k); return null; }
    if (!deAqui(u) && hoy() - x[2] > 1) { x[2] = hoy(); tranquilo().then(() => real(u.href, { cache: 'no-cache', priority: 'low' })).then(async n => { if (n.ok) guarda(u.href, await n.blob(), true); }).catch(() => {}); }
    x[1] = hoy(); anota(); return { cuerpo, status: 200 };
  } catch { return null; }
}

/** Aparta un archivo recién bajado. `otraVez`: aunque ya esté (llegó una versión más nueva). */
export async function guarda(url, cuerpo, otraVez = false) {
  if (!(await abierta) || cerrada || !cuerpo?.size) return; const u = new URL(url); if (deAqui(u) && !huellas[decodeURIComponent(u.pathname)] || /gente\.json$/.test(u.pathname)) return;
  const k = llave(u); if (cuenta[k] && !otraVez) return; cola.set(k, cuerpo); escribe();
}
async function escribe() {
  if (escribiendo) return; escribiendo = true;
  try {
    while (cola.size) {
      await tranquilo(); const [k, cuerpo] = cola.entries().next().value; cola.delete(k);
      if (!hazLugar(cuerpo.size - (cuenta[k]?.[0] || 0))) continue;
      await caja.put(k, new Response(cuerpo, { headers: { 'content-type': cuerpo.type } })); if (cerrada) break; cuenta[k] = [cuerpo.size, hoy(), hoy()]; anota(); await espera(30);
      if (!permiso) { permiso = true; if (!/firefox/i.test(navigator.userAgent)) navigator.storage?.persist?.().catch(() => {}); }             // que el navegador no la tire cuando le falte espacio (en Firefox no: ahí sale una pregunta)
    }
  } catch { tope = 0; cola.clear(); /* ya no cupo: con lo que hay */ } finally { escribiendo = false; }
}
/** Mientras la isla se está abriendo, la alacena no estorba. En la portada (que no tiene mundo) escribe de una vez. */
async function tranquilo() { while (document.getElementById('lienzo') && !window.__completo) await espera(700); }
const total = () => { let s = 0; for (const k in cuenta) s += cuenta[k][0]; return s; };
/** Si no cabe, sale lo que lleva más días sin usarse; lo de hoy no se toca. */
function hazLugar(falta) {
  let libre = tope - total(); if (libre >= falta) return true;
  for (const k of Object.keys(cuenta).filter(k => cuenta[k][1] < hoy()).sort((a, b) => cuenta[a][1] - cuenta[b][1])) { libre += cuenta[k][0]; delete cuenta[k]; caja.delete(k); if (libre >= falta) return true; } return false;
}
/** Lo que ya es de otra versión, fuera. */
async function barre() {
  try { const vale = new Set(Object.entries(huellas).map(([u, h]) => u + '?h=' + h)); for (const r of await caja.keys()) { const u = new URL(r.url), k = u.pathname + u.search; if (u.pathname === CUENTA) continue; if (!cuenta[k] || !k.endsWith('=avatar') && !vale.has(decodeURIComponent(u.pathname) + u.search)) { delete cuenta[k]; await caja.delete(r); } } anota(); } catch { /* otro día */ }
}
function anota() { if (!apunta && !cerrada) apunta = setTimeout(() => { apunta = 0; caja.put(CUENTA, new Response(JSON.stringify(cuenta))).catch(() => {}); }, 1200); }

const barata = () => { const c = navigator.connection; return !c || !c.saveData && c.type !== 'cellular' && (!c.effectiveType || c.effectiveType === '4g'); };
/** Baja, suave y de uno en uno, lo que más se usa. `fluida()`: ¿la imagen va bien? */
export async function surte(calidad, fluida = () => true) {
  try {
    if (!(await abierta) || !barata()) return; const r = await real(new URL('datos/frecuentes.json', base)); if (!r.ok) return; const l = await r.json();
    for (const [ruta] of l[calidad] || l.alta) {
      const u = new URL(ruta, location.origin); if (!huellas[decodeURIComponent(u.pathname)] || cuenta[llave(u)] || cola.has(llave(u))) continue;
      while (document.hidden || !fluida() || cola.size > 3) await espera(2500);
      if (cerrada || !barata() || total() > tope * 0.97) return;
      const x = await real(u, { priority: 'low' }); if (x.ok) await guarda(u.href, await x.blob()); await espera(160);
    }
  } catch { /* sin red: mañana sigue */ }
}

/** Bytes guardados. `vacia` la deja en cero y ya no guarda nada hasta la próxima visita. */
export const cuanto = async () => await abierta ? total() : 0;
export async function vacia() { cerrada = true; tope = 0; cola.clear(); cuenta = {}; clearTimeout(apunta); apunta = 0; if ('caches' in window) await caches.delete(NOMBRE); }
