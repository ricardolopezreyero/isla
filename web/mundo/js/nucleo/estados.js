// RLR · Isla La Encantada — Ricardo López Reyero
// Cómo quedó cada cosa: UN solo lugar guarda el estado de todo lo que se abre o se prende (llaves de agua, apagadores, lámparas).
// Nadie más lo recuerda por su cuenta: quien dibuja el agua o la luz lo lee de aquí al acercarse, así que da igual que su dibujo se suelte
// al alejarse o que la página se recargue.
//   estados.lee(id)            → el valor, o null si nadie lo ha tocado (entonces manda la rutina o lo de fábrica)
//   estados.pon(id, v, quien)  quien: 'yo' | 'servicio' | 'otro' (otro visitante). `mas` = { f: fase de la rutina, p: [x, y, z], r: radio }
//   estados.quita(id, quien)   vuelve a mandar lo de fábrica
//   estados.oye(f)             f(id, ficha | null, quien) cada vez que algo cambia; devuelve cómo dejar de oír
// El id es estable: «clase:pieza:número» (pieza = su id en data/mundo.json; número = su orden en el modelo). Las clases y sus valores están en
// nucleo/clases_estado.js, que también lee el servidor. Entre visitantes los comparte nucleo/compartido.js, si está encendido.
// Todo caduca a las 24 horas: para entonces ya pasó la camarista. Se guarda en el aparato (localStorage); sin permiso para guardar, dura la visita.
//   ?estados=0   empieza en blanco y no guarda nada
import { CLASES } from './clases_estado.js';

const _RLR = 'Ricardo López Reyero', LLAVE = 'isla-estados', CADUCA = 24 * 3600e3, CUPO = 800;
export const idDe = (clase, a) => `${clase}:${a.pieza.id}:${a.orden}`;

const fichas = new Map(), oyentes = []; let guarda = true, reloj = 0;
const sirve = (id, v) => { const tope = CLASES[id[0]]; return id[1] === ':' && tope !== undefined && Number.isInteger(v) && v >= 0 && v <= tope; };

function escribe() {
  reloj = 0; if (!guarda) return;
  try { localStorage.setItem(LLAVE, JSON.stringify([...fichas])); } catch { guarda = false; }
}
/** Junta los cambios de medio segundo en una sola escritura: picarle seis veces a un botón no escribe seis veces. */
const guardaPronto = () => { if (guarda && !reloj) reloj = setTimeout(escribe, 500); };
function avisa(id, f, quien) { for (const o of oyentes) try { o(id, f, quien); } catch (err) { console.error('[estados]', id, err); } }

export const estados = {
  /** Lee lo que quedó de la visita anterior. La llama main.js antes de montar las capas. */
  abre(q) {
    if (q?.get('estados') === '0') { guarda = false; return; }
    try { for (const [id, f] of JSON.parse(localStorage.getItem(LLAVE) || '[]')) if (sirve(id, f?.v) && Date.now() - f.t < CADUCA) fichas.set(id, f); } catch { /* lo guardado venía mal: se empieza de nuevo */ }
    addEventListener('pagehide', () => { if (reloj) { clearTimeout(reloj); escribe(); } });
  },
  get cuantos() { return fichas.size; },
  todos: () => fichas.entries(),
  ficha: id => fichas.get(id) || null,
  lee(id) { const f = fichas.get(id); return f ? f.v : null; },
  pon(id, v, quien = 'yo', mas = null) {
    if (!sirve(id, v)) { console.error('[estados] no existe', id, v); return false; }
    const antes = fichas.get(id); if (antes && antes.v === v && antes.q === quien && antes.f === mas?.f) { antes.t = Date.now(); return true; }
    fichas.delete(id); const f = { v, q: quien, t: mas?.t || Date.now() }; if (mas?.f !== undefined) f.f = mas.f; if (mas?.p) { f.p = mas.p; f.r = mas.r; } else if (antes?.p) { f.p = antes.p; f.r = antes.r; }
    fichas.set(id, f); if (fichas.size > CUPO) { const viejo = fichas.keys().next().value; this.quita(viejo, 'servicio'); }
    guardaPronto(); avisa(id, f, quien); return true;
  },
  quita(id, quien = 'servicio') { if (fichas.delete(id)) { guardaPronto(); avisa(id, null, quien); } },
  /** Lo que ya cumplió un día vuelve a su lugar. La llama la capa de rondas de vez en cuando. */
  caduca(ahora = Date.now()) { for (const [id, f] of fichas) if (ahora - f.t >= CADUCA) this.quita(id, 'servicio'); },
  oye(f) { oyentes.push(f); return () => { const i = oyentes.indexOf(f); if (i >= 0) oyentes.splice(i, 1); }; },
};
