// RLR · Isla La Encantada — Ricardo López Reyero
// Lo que se prende con la mano (lámparas, velas, faroles, teles…) se queda como lo dejaste, aunque te alejes, recargues o lo haya
// dejado así otro visitante. Aquí se une cada cosa de capa_usos.js con su renglón en nucleo/estados.js; ese archivo no sabe nada de esto.
//   memoria.nombra(c)   le pone a la cosa su id estable (c.sid), o null si no es de las que se recuerdan
//   memoria.guarda(c)   alguien la usó: se anota cómo quedó          memoria.empieza()  al montar: deja todo como estaba
//   lamparas()          las lámparas de pie y de mesa que declaran los modelos (ancla `luz`, tipo `lampara`), menos las que ya son de un buró
// Ids: o:<pieza>:<núm. de conjunto>.<uso>.<marca>  ·  f:<pieza>:<núm. de su ancla luz>
import { estados, idDe } from '../nucleo/estados.js';
import { D } from '../nucleo/datos.js';
import { anclasMundo } from '../nucleo/anclas.js';

const _RLR = 'Ricardo López Reyero';
export async function lamparas() {
  const buros = (await anclasMundo('conjunto')).filter(a => /^buro_/.test(a.id));
  return (await anclasMundo('luz')).filter(a => a.tipo === 'lampara' && !buros.some(b => Math.hypot(b.pos.x - a.pos.x, b.pos.z - a.pos.z) < 0.7 && Math.abs(b.pos.y - a.pos.y) < 1.2));
}

export function creaMemoria({ objetos, cosas, obras, vivas, deConjunto }) {
  let mia = false, refs = null; const fijas = new Map(), l = [];
  function nombra(c) {
    c.sid = null; if (c.fila.hace !== 'luz') return;
    if (c.ancla?.pieza) { c.sid = idDe('f', c.ancla); fijas.set(c.sid, c); return; }
    const m = /^(\d+)\.(\d+)$/.exec(c.ref?.id || ''), p = m && D.piezas[+m[1]]; if (!p?.id) return;
    c.sid = `o:${p.id}:${m[2]}.${c.fila.id}.${/\d*$/.exec(c.marca)[0] || 0}`;
  }
  /** La cosa que lleva ese id, aunque nadie se haya acercado a ella. */
  function busca(sid) {
    if (sid[0] === 'f') return fijas.get(sid); if (sid[0] !== 'o') return null;
    const [, pieza, resto] = sid.split(':'), k = D.piezas.findIndex(p => p.id === pieza), i = parseInt(resto); if (k < 0) return null;
    if (!refs) { refs = new Map(); objetos?.todos?.(ref => refs.set(ref.id, ref)); }
    const ref = refs.get(`${k}.${i}`); if (!ref) return null; l.length = 0; deConjunto(ref, l); return l.find(c => c.sid === sid) || null;
  }
  function aplica(sid, v) {
    const c = busca(sid); if (!c || (c.tocada && c.uso === v)) return;
    if (c.armada) { c.uso = c.meta = v; if (!vivas.includes(c)) vivas.push(c); return; }                              // está a la vista: cambia con su animación
    const f = c.fila; c.tocada = true; c.uso = c.k = c.meta = v; c.armada = obras.luz.arma(c) || true; c.d.tope = f.viva || 1; c.d.brillo = 1 / c.d.tope; obras.luz.cuadro(c, v);
  }
  const callate = estados.oye((id, f, quien) => { if (mia || (id[0] !== 'o' && id[0] !== 'f')) return; if (f) aplica(id, f.v); });
  return {
    nombra, aplica,
    guarda(c) { if (!c.sid) return; mia = true; estados.pon(c.sid, c.uso ? 1 : 0, 'yo'); mia = false; },
    empieza() { for (const [id, f] of estados.todos()) if (id[0] === 'o' || id[0] === 'f') aplica(id, f.v); },
    desmonta: callate,
  };
}
