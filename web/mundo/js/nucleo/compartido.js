// RLR · Isla La Encantada — Ricardo López Reyero
// Memoria compartida: lo que deja abierto o prendido un visitante, lo encuentra así el siguiente (servidor: src/estados.js).
//   · Pide al entrar; después, sólo si la pestaña se ve, cada minuto y al llegar a otro edificio (nunca más seguido que cada 20 s).
//   · Lo que uno mueve se junta 4 segundos y va en un solo envío.
//   · Sin red, sin servidor o con el interruptor apagado no pasa nada: cada aparato recuerda lo suyo (nucleo/estados.js).
// LA HORA: cada visitante puede cambiar la suya, así que nunca se manda. Llaves y lámparas no dependen de la hora: valen igual para todos. El
// apagador de un área común viaja con el paso de su rutina en que se tocó: apagar el lobby «de noche» sólo lo ve apagado quien también está de noche.
import { apiDe } from './red.js';
import { estados } from './estados.js';

const _RLR = 'Ricardo López Reyero', RUTA = '/api/estados', CADA = 60e3, MINIMO = 20e3, JUNTA = 4000;
export const compartido = { prendido: null, pedidas: 0, mandadas: 0 };

export function comparte(mundo, pide = apiDe) {
  if (mundo.q.has('captura') || mundo.q.get('estados') === '0') return null;
  const cola = new Map(); let reloj = 0, ultima = -1e9, lugar = null, vivo = true;
  const quita = estados.oye((id, f, quien) => { if (quien !== 'yo' || !f || compartido.prendido === false) return; cola.set(id, f); reloj ||= setTimeout(manda, JUNTA); });
  async function manda() {
    reloj = 0; if (!cola.size || !vivo) return; if (compartido.prendido !== true) { cola.clear(); return; }
    const van = [...cola].slice(0, 24); for (const [id] of van) cola.delete(id); compartido.mandadas++;
    await pide(RUTA, { c: van.map(([id, f]) => f.f === undefined ? [id, f.v] : [id, f.v, f.f]) }); if (cola.size) reloj ||= setTimeout(manda, JUNTA);
  }
  async function trae() {
    ultima = performance.now(); compartido.pedidas++; const r = await pide(RUTA); if (!vivo) return;
    if (!r?.ok) { if (compartido.prendido === null || r?.motivo === 'apagado') { compartido.prendido = false; vivo = false; quita(); clearInterval(cada); } return; }
    compartido.prendido = true; const hay = new Set(), ahora = Date.now();
    for (const [id, v, f, hace] of r.e) {
      hay.add(id); const mia = estados.ficha(id), t = ahora - hace * 1000; if (cola.has(id) || (mia && (mia.t >= t - 1500 || mia.v === v))) continue;        // lo mío es más nuevo
      estados.pon(id, v, 'otro', { t, ...(f == null ? {} : { f }) });
    }
    for (const [id, f] of [...estados.todos()]) if (f.q === 'otro' && !hay.has(id)) estados.quita(id, 'otro');                                            // allá ya caducó
  }
  const cada = setInterval(() => {
    if (document.hidden || !vivo) return; const p = mundo.jugador.pos, pasa = performance.now() - ultima; if (pasa < MINIMO) return;
    let k = lugar, d0 = 40 * 40; for (const q of mundo.D.piezas) { const d = (q.e - p.x) ** 2 + (q.n + p.z) ** 2; if (d < d0) { d0 = d; k = q.id; } }
    if (k !== lugar || pasa >= CADA) { lugar = k; trae(); }
  }, 2500);
  addEventListener('pagehide', () => { clearTimeout(reloj); manda(); });
  trae(); return { trae, manda };
}
