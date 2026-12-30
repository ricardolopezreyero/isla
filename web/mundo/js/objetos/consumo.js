// RLR · Isla La Encantada — Ricardo López Reyero
// CONSUMO: lo que se va acabando. Un trago baja sorbo a sorbo, un platillo mordida a mordida; al final queda el hueso o los hielos, alguien del
// servicio se lo lleva y, si uno quiere, trae otro. Aquí sólo vive la CUENTA (cuántas porciones, cuál va, cuándo se acabó, quién lo retira):
// no dibuja nada, no conoce a three y no sabe si es bebida o comida. La usan capa_bebidas.js y quien haga la comida por mordidas.
//
//   const consumos = new Consumos(() => mundo.reloj.t);              // un solo reloj, en segundos
//   const c = consumos.abre('mesa4:mojito', { clase: 'bebida', que: 'mojito', pos, zona: 'restaurante' });      // el mismo id da siempre la misma ficha
//   consumos.toma(c)          empieza UNA porción (false si ya no queda o si está a medio sorbo). Dura CLASES[clase].dura segundos
//   consumos.avanza(dt)       una vez por cuadro: mueve sólo lo que alguien está tomando ahora y lo que ya venció. No crea objetos
//   c.queda                   de 1 (lleno) a 0: baja CONTINUO mientras se toma. Es lo que se le da al sombreador
//   c.va · c.porciones        porciones terminadas y cuántas son. Para elegir modelo (0, 1, 2, 3 mordidas y vacío): c.va, o c.etapa si se quiere a media porción
//   c.estado                  'servido' → 'acabado' → 'retirado' ( → 'servido' si se pidió otro). `servido` incluye lo que va a medias
//   consumos.pide(c, que)     quiere otro: cuando se lleven éste (o de inmediato si ya no está) lo traen. que = null pide el mismo
//   consumos.recoge(c, quien) alguien del servicio ya lo trae en su charola: el reloj deja de llevárselo solo
//   consumos.retira(c)        ya no está en la mesa          consumos.repone(c, que)   llega uno nuevo, lleno: LO ÚNICO que hace subir el nivel
//   consumos.al('acabar' | 'tomar' | 'retirar' | 'servir', f(c))      avisos, para sonar, animar o mandar a alguien
//
// Lejos no se simula a nadie: al acabarse queda escrito a qué hora se lo llevan (`vence`) y a qué hora llega el otro (`llega`). Si un mesero va en camino
// lo hace él; si no hay quien lo vea, vence la hora y el resultado es el mismo. Lo que consume la gente de las mesas que uno no ve tampoco se simula:
//   aSuPaso(semilla, t, clase) dice, con pura cuenta, cuántas porciones lleva a esa hora y si ya se lo llevaron.
// `exporta()` e `importa()` sirven para guardar la visita (nucleo/estados.js).

/** Qué tan rápido se acaba cada cosa. Una clase nueva = un renglón.
 *  porciones  cuántas veces se le toma           dura     segundos de cada sorbo o mordida          [de, a] dentro de `dura` en que baja de verdad (0 a 1)
 *  sobra      lo que queda al terminar (0 a 1)   recoge   [mín, máx] segundos entre acabarse y que se lo lleven      trae   [mín, máx] lo que tarda el nuevo
 *  ritmo      [mín, máx] segundos entre porción y porción de quien está platicando en su mesa */
export const CLASES = {
  bebida: { porciones: 5, dura: 2.6, de: 0.36, a: 0.62, sobra: 0.045, recoge: [7, 13], trae: [9, 16], ritmo: [38, 95] },
  shot: { porciones: 2, dura: 2.2, de: 0.36, a: 0.60, sobra: 0.03, recoge: [7, 13], trae: [8, 14], ritmo: [50, 130] },
  comida: { porciones: 3, dura: 3.4, de: 0.40, a: 0.55, sobra: 0, recoge: [9, 18], trae: [14, 26], ritmo: [45, 110] },
};
const suave = x => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
/** Azar que depende sólo de quién es (mismo texto, mismo número), de 0 a 1. */
export function azarDe(texto, k = 0) { let h = 2166136261 ^ k; for (let i = 0; i < texto.length; i++) h = Math.imul(h ^ texto.charCodeAt(i), 16777619); h = Math.imul(h ^ (h >>> 15), 2246822507); h = Math.imul(h ^ (h >>> 13), 3266489909); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
const entre = ([a, b], u) => a + (b - a) * u;

export class Consumos {
  constructor(reloj) { this.reloj = reloj; this.fichas = new Map(); this.vivos = []; this.oyen = { tomar: [], acabar: [], retirar: [], servir: [] }; }
  al(que, f) { this.oyen[que].push(f); return () => { const l = this.oyen[que], i = l.indexOf(f); if (i >= 0) l.splice(i, 1); }; }
  _avisa(que, c) { const l = this.oyen[que]; for (let i = 0; i < l.length; i++) l[i](c); }

  /** La ficha de algo que se consume. Si ya existía se devuelve tal como quedó (así se acuerda de lo que dejaste a medias). */
  abre(id, { clase = 'bebida', que = null, pos = null, zona = '', porciones = 0, va = 0, dueno = null } = {}) {
    let c = this.fichas.get(id); if (c) return c;
    const K = CLASES[clase] || CLASES.bebida, n = porciones || K.porciones;
    c = { id, clase, K, que, pos, zona, dueno, porciones: n, va: Math.min(n, va), t: -1, queda: 1, estado: 'servido', vez: 0, fin: 0, vence: 0, llega: 0, otro: undefined, quien: null, vivo: false };
    c.queda = this._queda(c); if (c.va >= n) this._acabo(c);
    this.fichas.set(id, c); return c;
  }
  _queda(c) { return Math.max(c.K.sobra, 1 - (c.va + (c.t >= 0 ? suave((c.t / c.K.dura - c.K.de) / (c.K.a - c.K.de)) : 0)) / c.porciones * (1 - c.K.sobra)); }
  _vive(c) { if (!c.vivo) { c.vivo = true; this.vivos.push(c); } }
  /** Empieza una porción. */
  toma(c) { if (c.estado !== 'servido' || c.t >= 0 || c.va >= c.porciones) return false; c.t = 0; this._vive(c); this._avisa('tomar', c); return true; }
  /** Lo que avanzó sin que nadie lo viera: de aquí a `va` porciones terminadas (nunca para atrás). */
  alcanza(c, va) { if (c.estado !== 'servido' || c.t >= 0 || va <= c.va) return; c.va = Math.min(c.porciones, va); c.queda = this._queda(c); if (c.va >= c.porciones) this._acabo(c); }
  _acabo(c) { c.estado = 'acabado'; c.fin = this.reloj(); c.vence = c.fin + entre(c.K.recoge, azarDe(c.id, 11 + c.vez)); c.quien = null; this._vive(c); this._avisa('acabar', c); }

  /** Quiere otro. Vale pedirlo antes de que recojan el vacío. */
  pide(c, que = null) { c.otro = que || c.que; if (c.estado === 'retirado') { c.llega = this.reloj() + entre(c.K.trae, azarDe(c.id, 31 + c.vez)); this._vive(c); } return c; }
  /** Alguien ya lo trae en las manos (o va por él): el reloj no se lo lleva mientras tanto. Con null, lo suelta y vuelve a mandar el reloj. */
  recoge(c, quien) { c.quien = quien || null; if (!quien && c.estado === 'acabado') c.vence = Math.max(c.vence, this.reloj() + 1); }
  retira(c) {
    if (c.estado === 'retirado') return; c.estado = 'retirado'; c.quien = null; c.t = -1; c.fin = this.reloj();
    if (c.otro !== undefined) { c.llega = c.fin + entre(c.K.trae, azarDe(c.id, 31 + c.vez)); this._vive(c); }
    this._avisa('retirar', c);
  }
  /** Llega uno nuevo y lleno. */
  repone(c, que = null) { c.que = que || c.otro || c.que; c.otro = undefined; c.va = 0; c.t = -1; c.queda = 1; c.estado = 'servido'; c.quien = null; c.vez++; c.vence = c.llega = 0; this._avisa('servir', c); }

  /** Cuánto lleva en este momento, contando media porción (0 … porciones): sirve para fundir de un modelo al siguiente. */
  static etapa(c) { return (1 - c.queda) / (1 - c.K.sobra) * c.porciones; }

  avanza(dt) {
    const l = this.vivos, ahora = this.reloj();
    for (let i = l.length - 1; i >= 0; i--) {
      const c = l[i]; let sigue = false;
      if (c.t >= 0) {
        c.t += dt; if (c.t >= c.K.dura) { c.t = -1; c.va++; }
        c.queda = Math.min(c.queda, this._queda(c)); if (c.t < 0 && c.va >= c.porciones) this._acabo(c); sigue = true;
      }
      if (c.estado === 'acabado') { if (!c.quien && ahora >= c.vence) this.retira(c); sigue = true; }
      if (c.estado === 'retirado' && c.otro !== undefined) { if (!c.quien && ahora >= c.llega) this.repone(c); sigue = true; }
      if (!sigue) { c.vivo = false; l[i] = l[l.length - 1]; l.length--; }
    }
  }

  exporta() { const s = []; for (const c of this.fichas.values()) if (c.va || c.vez || c.estado !== 'servido') s.push([c.id, c.clase, c.que, c.va, c.estado, c.vez]); return s; }
  importa(l) { for (const [id, clase, que, va, estado, vez] of l || []) { const c = this.abre(id, { clase, que }); c.que = que; c.vez = vez; c.va = Math.min(va, c.porciones); c.queda = this._queda(c); c.estado = estado === 'acabado' ? 'retirado' : estado; } }
}

const _p = { va: 0, estado: 'servido', vuelta: 0 };
/** Lo que lleva consumido alguien a quien nadie está viendo: pura cuenta a partir de quién es y qué hora es. Repite: se lo toma, se queda vacío un rato, se
 *  lo llevan y le traen otro. Devuelve siempre el mismo objeto { va, estado, vuelta } (no guardarlo). */
export function aSuPaso(semilla, t, clase = 'bebida') {
  const K = CLASES[clase] || CLASES.bebida, cada = entre(K.ritmo, azarDe(semilla, 1)), vacio = entre(K.recoge, azarDe(semilla, 2)), sin = entre(K.trae, azarDe(semilla, 3)), ciclo = cada * K.porciones + vacio + sin;
  const x = t + azarDe(semilla, 4) * ciclo * 0.8, en = x % ciclo; _p.vuelta = Math.floor(x / ciclo); _p.va = Math.min(K.porciones, Math.floor(en / cada)); _p.estado = _p.va < K.porciones ? 'servido' : en < cada * K.porciones + vacio ? 'acabado' : 'retirado';
  return _p;
}
/** Cada cuántos segundos toma alguien (para que sus gestos vayan al mismo paso que la cuenta). */
export const ritmoDe = (semilla, clase = 'bebida') => entre((CLASES[clase] || CLASES.bebida).ritmo, azarDe(semilla, 1));
