// RLR · Isla La Encantada — Ricardo López Reyero
// El llavero de este aparato: su identidad de invitado, sus llaves del chat y su código de recuperación. Vive en la base del navegador (IndexedDB)
// y no sale de aquí: las llaves privadas se guardan de modo que ni esta misma página las puede volver a leer, sólo usar.
//   const l = await abreLlavero()   → { invitado, codigo, actual: { kid, publica, privada, sellado }, privadas: Map kid → llave, agrega(), conoce(), guardaConoce() }
//   l.pasajero = true si el navegador no deja guardar (ventana privada): sirve para platicar hoy, pero al cerrar se olvida, y se le dice a la persona.
import * as K from './cifrado.js';

const _RLR = 'Ricardo López Reyero', BASE = 'isla-llavero', CAJON = 'cosas';
const espera = r => new Promise((si, no) => { r.onsuccess = () => si(r.result); r.onerror = () => no(r.error); });

async function base() {
  const p = indexedDB.open(BASE, 1); p.onupgradeneeded = () => p.result.createObjectStore(CAJON); return espera(p);
}

export async function abreLlavero() {
  let b = null, d = null; try { b = await base(); d = await espera(b.transaction(CAJON).objectStore(CAJON).get('yo')); } catch (err) { console.warn('[llavero] este navegador no deja guardar', err); b = null; }
  const guarda = async () => { if (!b) return; try { const t = b.transaction(CAJON, 'readwrite'); t.objectStore(CAJON).put(d, 'yo'); await new Promise((si, no) => { t.oncomplete = si; t.onerror = t.onabort = () => no(t.error); }); } catch (err) { console.warn('[llavero] no se guardó', err); l.pasajero = true; } };
  const l = {
    pasajero: !b, get invitado() { return d.invitado; }, get codigo() { return d.codigo; }, get actual() { return d.actual; }, get privadas() { return d.privadas; },
    /** Una llave de otro aparato mío, ya abierta con mi código. */
    async agrega(kid, publica, privada) { d.privadas.set(kid, privada); await guarda(); },
    /** Qué aparatos se le han visto a cada quien (para avisar si aparece uno nuevo). */
    conoce: async () => d.conoce, guardaConoce(c) { d.conoce = c; guarda(); },
  };
  if (!d?.actual) {
    const codigo = K.codigoNuevo(), a = await K.estrena(), sellado = await K.sella(a.cruda, codigo, a.kid); a.cruda.fill(0);
    d = { invitado: K.azar(32), codigo, actual: { kid: a.kid, publica: a.publica, privada: a.privada, sellado }, privadas: new Map([[a.kid, a.privada]]), conoce: {} };
    if (b) {                                                             // dos pestañas a la vez: gana la primera que guardó, y las dos usan la misma
      try { const t = b.transaction(CAJON, 'readwrite'), c = t.objectStore(CAJON), ya = await espera(c.get('yo')); if (ya?.actual) d = ya; else await espera(c.put(d, 'yo')); } catch (err) { console.warn('[llavero]', err); l.pasajero = true; }
    }
  }
  if (b) navigator.storage?.persist?.().catch(() => {});                  // que el navegador no lo tire cuando le falte espacio
  return l;
}
