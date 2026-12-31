// RLR · Isla La Encantada — Ricardo López Reyero
// El llavero de este aparato: su identidad de invitado, sus llaves del chat y su código de recuperación. Vive en la base del navegador (IndexedDB)
// y no sale de aquí: las llaves privadas se guardan de modo que ni esta misma página las puede volver a leer, sólo usar.
//   const l = await abreLlavero()   → { invitado, codigo, yo, nuevo, actual: { kid, publica, privada, sellado }, privadas: Map kid → llave, agrega(), conoce(), guardaConoce() }
// CADA AVATAR TIENE SU PROPIA LLAVE en este aparato: si dos usaran la misma, los demás podrían darse cuenta de que son la misma persona. El código de recuperación es uno solo.
//   l.elige(id | null)  con cuál de mis avatares entro (null: el primero) · l.estrena() prepara uno nuevo · l.entro(id, primero) el servidor ya dijo cuál es · l.descarta()
//   l.cola(id) · l.ponCola(id, lista)   lo que se escribió y todavía no llega al servidor: sobrevive a que se cierre la página
//   l.pasajero = true si el navegador no deja guardar (ventana privada): sirve para platicar hoy, pero al cerrar se olvida, y se le dice a la persona.
import * as K from './cifrado.js';

const _RLR = 'Ricardo López Reyero', BASE = 'isla-llavero', CAJON = 'cosas';
const espera = r => new Promise((si, no) => { r.onsuccess = () => si(r.result); r.onerror = () => no(r.error); });

/** El almacén del navegador. `cambia` lee y escribe de un jalón: así dos pestañas abiertas no se borran las llaves una a la otra. */
async function delNavegador() {
  const p = indexedDB.open(BASE, 1); p.onupgradeneeded = () => p.result.createObjectStore(CAJON); const b = await espera(p);
  return {
    lee: k => espera(b.transaction(CAJON).objectStore(CAJON).get(k)),
    cambia: (k, f) => new Promise((si, no) => { const t = b.transaction(CAJON, 'readwrite'), c = t.objectStore(CAJON), r = c.get(k); let v; r.onsuccess = () => { try { v = f(r.result); v === undefined ? c.delete(k) : c.put(v, k); } catch (err) { no(err); t.abort(); } }; t.oncomplete = () => si(v); t.onerror = t.onabort = () => no(t.error); }),
    vacia: () => new Promise((si, no) => { const t = b.transaction(CAJON, 'readwrite'); t.objectStore(CAJON).clear(); t.oncomplete = si; t.onerror = t.onabort = () => no(t.error); }),
  };
}
/** Un almacén en memoria, para las pruebas y las ventanas privadas. */
export function enMemoria() { const m = new Map(); return { lee: async k => m.get(k), cambia: async (k, f) => { const v = f(m.get(k)); v === undefined ? m.delete(k) : m.set(k, v); return v; }, vacia: async () => m.clear() }; }

export async function abreLlavero(caja = null, codigo = null) {
  let pasajero = false, d = null; try { caja ||= await delNavegador(); d = await caja.lee('yo'); } catch (err) { console.warn('[llavero] este navegador no deja guardar', err); pasajero = true; caja = enMemoria(); }
  const llave = async cod => { const a = await K.estrena(), sellado = await K.sella(a.cruda, cod, a.kid); a.cruda.fill(0); return { kid: a.kid, publica: a.publica, privada: a.privada, sellado }; };
  if (!d?.actual) {                                                      // dos pestañas a la vez: gana la primera que guardó, y las dos usan la misma
    const cod = codigo || K.codigoNuevo(), a = await llave(cod), fresca = { invitado: K.azar(32), codigo: cod, actual: a, privadas: new Map([[a.kid, a.privada]]), conoce: {} };
    try { d = await caja.cambia('yo', ya => ya?.actual ? ya : fresca); } catch (err) { console.warn('[llavero]', err); d = fresca; pasajero = true; }
  }
  let yo = d.yo || null, nuevo = d.nuevo || null;                         // con quién entra ESTA ventana: otra pestaña puede andar con otro avatar
  const guarda = async f => { try { d = await caja.cambia('yo', ya => { const x = ya?.actual ? ya : d; f(x); return x; }); } catch (err) { console.warn('[llavero] no se guardó', err); f(d); l.pasajero = true; } };
  const anota = (x, id, a) => { x.privadas.set(a.kid, a.privada); (x.llaves ||= {})[id] = a; };
  const l = {
    pasajero, get invitado() { return d.invitado; }, get codigo() { return d.codigo; }, get privadas() { return d.privadas; }, get yo() { return nuevo ? null : yo; }, get nuevo() { return nuevo?.t || null; },
    get actual() { return nuevo?.llave || (yo && d.llaves?.[yo]) || d.actual; },
    /** Una llave de otro aparato mío, ya abierta con mi código. */
    agrega: (kid, publica, privada) => guarda(x => { x.privadas.set(kid, privada); }),
    async elige(id) { const a = id && !d.llaves?.[id] ? await llave(d.codigo) : null; nuevo = null; yo = id || null; await guarda(x => { if (a && !x.llaves?.[id]) anota(x, id, a); x.yo = yo; delete x.nuevo; }); },
    async estrena() { const a = await llave(d.codigo); nuevo = { t: K.azar(12), llave: a, antes: yo }; await guarda(x => { x.privadas.set(a.kid, a.privada); x.nuevo = nuevo; }); },
    async entro(id, primero) { const n = nuevo; if (!n) return; nuevo = null; yo = primero ? null : id; await guarda(x => { if (primero) x.actual = n.llave; else anota(x, id, n.llave); x.yo = yo; delete x.nuevo; }); },
    /** No se pudo: se vuelve al de antes (o al primero). */
    descarta() { yo = nuevo?.antes || null; nuevo = null; return guarda(x => { delete x.nuevo; x.yo = yo; }); },
    /** Borró su cuenta: aquí tampoco queda nada. */
    vacia: () => caja.vacia(),
    /** Qué aparatos se le han visto a cada quien (para avisar si aparece uno nuevo). */
    conoce: async () => d.conoce, guardaConoce(c) { guarda(x => { x.conoce = { ...x.conoce, ...c }; }); },
    cola: id => caja.lee('cola:' + id).then(x => x || [], () => []), ponCola: (id, lista) => caja.cambia('cola:' + id, () => lista.length ? lista : undefined).catch(() => {}),
  };
  if (!pasajero) globalThis.navigator?.storage?.persist?.().catch(() => {});                  // que el navegador no lo tire cuando le falte espacio
  return l;
}
