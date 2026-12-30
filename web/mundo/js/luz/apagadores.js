// RLR · Isla La Encantada — Ricardo López Reyero
// La placa de cada apagador: dos teclas grandes, LUZ y LUZ SUAVE. Se le pica a la mitad de arriba y prende; a la de abajo y apaga. Un piloto
// ámbar queda encendido siempre muy tenue (para hallarla a oscuras) y brilla cuando su luz está prendida.
// Aquí sólo se dibuja y se dice qué tecla es cuál; quién guarda el estado es nucleo/estados.js y qué alumbra, luz/capa_luces.js.
// Para una placa con más teclas: agrega un renglón en TECLAS (bit = potencia de 2 dentro del valor de la zona) y sube el tope de `z` en estados.js.
const _RLR = 'Ricardo López Reyero';
const TECLAS = [
  { bit: 1, x: 0.039, icono: 4, si: 'Prender la luz', no: 'Apagar la luz' },
  { bit: 2, x: -0.039, icono: 5, si: 'Prender luz suave', no: 'Apagar luz suave' },
];
const PLACA = 0xd9d2c4, TECLA = 0xf4f0e6, AMBAR = 0xffa040, INCLINA = 0.075;

/** Pone una placa en cada ancla. `lee.valor(lugar)` = 0–3 · `lee.pon(lugar, valor, quien)`. */
export function ponApagadores(mundo, anclas, lee) {
  const B = mundo.capas.botones, de = new Map();
  for (const a of anclas) {
    const t = B?.pon({ pos: a.pos, giro: -a.rumbo * Math.PI / 180, arma });
    if (!t) continue; t.donde = a.lugar; let l = de.get(a.lugar); if (!l) de.set(a.lugar, l = []); l.push(t);
  }
  function arma(t) {
    t.piezas.push({ x: 0, y: 0.012, z: 0, w: 0.186, h: 0.166, d: 0.014, color: PLACA, rug: 0.35, metal: 0.15 });
    for (const T of TECLAS) {
      const i = t.piezas.length;
      t.piezas.push({ x: T.x, y: 0.024, z: 0, w: 0.074, h: 0.146, d: 0.014, color: TECLA, rug: 0.4, icono: T.icono }, { x: T.x, y: 0.0325, z: -0.058, w: 0.022, h: 0.005, d: 0.004, color: AMBAR, rug: 0.4 });
      for (const sube of [true, false]) t.teclas.push({ x: T.x, y: 0.03, z: sube ? 0.038 : -0.038, r: 0.045, pieza: i, bit: T.bit, sube, luz: 0.16, texto: () => sube ? T.si : T.no,
        accion: () => { const v = lee.valor(t.donde); mundo.capas.sonido?.toca?.('clic', t.pos, { vol: 0.5, tono: sube ? 1.05 : 0.92 }); lee.pon(t.donde, sube ? v | T.bit : v & ~T.bit, 'yo'); } });
    }
    pone(t);
  }
  function pone(t) {
    const v = lee.valor(t.donde);
    TECLAS.forEach((T, k) => { const si = !!(v & T.bit), p = t.piezas[1 + k * 2], l = t.piezas[2 + k * 2]; p.rx = l.rx = si ? INCLINA : -INCLINA; l.y = si ? 0.0372 : 0.0285; l.brillo = si ? 2.6 : 0.16;      // el piloto va pegado a su tecla: sale y se mete con ella
      });
    t.cambia();
  }
  return {
    /** Vuelve a leer el estado de una zona (o de todas las que se ven, con null). */
    pinta(lugar) { if (lugar != null) { for (const t of de.get(lugar) || []) if (t.piezas) pone(t); } else for (const t of B?.cerca || []) if (t.donde !== undefined && t.piezas) pone(t); },
    /** Alguien del servicio la toca: se hunde y suena, igual que con el visitante. */
    hunde(lugar, ancla) { for (const t of de.get(lugar) || []) if (t.pos === ancla.pos) { mundo.capas.sonido?.toca?.('clic', t.pos, { vol: 0.4 }); t.cambia(); } },
  };
}
