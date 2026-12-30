// RLR · Isla La Encantada — Ricardo López Reyero
// Capa «casas»: seis casas del árbol escondidas en la isla. Cada una es para seis personas —estancia con dos
// sofás, bar, tres camas dobles con mosquitero y una proa-mirador con hamaca, tina o cama de día— y se sube
// caminando: por una escalera de caracol en torno al tronco, por una pasarela colgante desde la ladera, por un
// puente de cuerdas entre dos árboles o por una torre de escaleras en zigzag.
// Todo se arma aquí con código (árbol anfitrión incluido) y se junta en UNA malla por material y por casa:
//   árbol (corteza + follaje, un solo lienzo) · madera · palma · tela · gasa · linternas · piedra · fuego
// y, sólo de cerca, metal, cristal y agua. Para mover o cambiar una casa: la tabla CASAS.
// Para otras capas: `asientos`, `sitios` (al pie de cada casa), `miradores` (de pie en la proa) y DESPEJES
// (lo que la vegetación debe dejar libre: la casa y la ventana de su vista).
import * as THREE from 'three';
import { altura } from '../nucleo/datos.js';
import { material, actualizaMateriales } from '../materiales/materiales.js';
import { azarDe, uViento, cargaFlora, AZULEJOS } from '../naturaleza/flora.js';

const RAD = Math.PI / 180, TAU = Math.PI * 2;
const Y = new THREE.Vector3(0, 1, 0), UNO = new THREE.Vector3(1, 1, 1);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const lerp = (a, b, t) => a + (b - a) * t;
const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
/** Polar de la casa: ángulo en grados desde el frente (−Z) en el sentido del reloj, y radio → [x, z]. */
const pol = (a, r) => [r * Math.sin(a * RAD), -r * Math.cos(a * RAD)];
const tabla = t => [t * 0.95, t * 0.86, t * 0.75];                              // tono de una tabla de teca

// Tonos (multiplican el color del material por vértice)
const BLANCO = [1, 0.955, 0.87], ARENA = [0.80, 0.68, 0.52], LINO = [0.90, 0.84, 0.72], YUTE = [0.62, 0.45, 0.27], TURQ = [0.15, 0.58, 0.62], CORAL = [0.92, 0.40, 0.29], OLIVA = [0.52, 0.56, 0.36];
const TECA = [0.84, 0.77, 0.68], CLARA = [1.10, 1.02, 0.90], NOGAL = [0.47, 0.41, 0.35], OSCURA = [0.25, 0.20, 0.17], HIERRO = [0.10, 0.10, 0.10], CUERDA = [1.5, 1.3, 1.0], BARRO = [1.15, 0.56, 0.38];

// ── Dónde va cada casa ──────────────────────────────────────────────────────────────────────
// e, n: pie del árbol · mira: hacia dónde ve la proa (grados) · alto: altura de la plataforma sobre el pie.
// puerta (pasarelas de ladera): por qué lado del octágono sale la pasarela, en grados desde el frente (180 = atrás).
// ventana: claros que se piden a la vegetación hacia la vista [distancia, radio].
export const CASAS = [
  { id: 'casa1', nombre: 'Casa de la Ceiba · acantilado del noreste', e: 964, n: 1279, mira: 26, alto: 9.0, acceso: 'caracol', techo: 'pagoda', hojas: 'ramA', semilla: 11, acento: TURQ, telescopio: true, aIni: 175, firma: 'red', ficha: ["Casa de la Ceiba", "Una escalera de caracol abraza la ceiba y, a nueve metros, el bosque se abre de golpe: mar abierto hacia el noreste, donde sale el sol. Junto a la proa cuelga una red de cuerda tejida a mano, tensada sobre el vacío: ahí se desayuna acostado, con las olas quince metros más abajo. Palma en dos aguas, tres camas king con mosquitero y lino lavado, barra de teca con café recién molido y un telescopio apuntando al horizonte. Para seis. La hora buena: las seis de la mañana, antes que nadie."],
    ventana: [[16, 10], [28, 12], [40, 13]] },
  { id: 'casa2', nombre: 'Las Gemelas · península norte', e: 345, n: 1705, mira: 310, alto: 9.4, acceso: 'gemelas', techo: 'teja', hojas: 'ramB', semilla: 23, acento: CORAL, rama: true, proa: 'daybed', firma: 'columpio', ficha: ["Las Gemelas", "Dos árboles, una sola casa. Se sube por uno y se cruza al otro por un puente de cuerda que cruje lo justo. Una rama viva atraviesa el piso, y de la viga del frente cuelga un columpio para dos que se mece hacia la península. En la proa, una cama de día redonda llena de cojines coral. Teja de madera, tres camas king bajo gasa. Para seis, o para dos parejas que saben perderse. La hora buena: cuando el sol toca el agua y nadie se baja del columpio."],
    ventana: [[16, 10], [28, 12], [42, 14], [58, 16], [76, 18]] },
  { id: 'casa3', nombre: 'Nido del Poniente · acantilado del noroeste', e: -613, n: 1376, mira: 309, alto: 9.0, acceso: 'zigzag', techo: 'palapa', hojas: 'ramA', semilla: 37, acento: ARENA, rama: true, proa: 'tina', firma: 'fuego', ficha: ["Nido del Poniente", "La torre de escaleras sube en zigzag entre las copas hasta una tina de cedro asomada al acantilado. El día se acaba despacio: el sol baja justo frente a la proa, el brasero de hierro se enciende y las linternas toman su lugar. Toallas enrolladas, champaña fría al alcance de la mano, palma, lino color arena y tres camas king con mosquitero. Para seis. La hora buena: agua caliente y último rayo, al mismo tiempo."],
    ventana: [[16, 10], [28, 12], [40, 13]] },
  { id: 'casa4', nombre: 'Balcón del Volcán · ladera sur', e: 120, n: -150, mira: 150, alto: 10.5, acceso: 'caracol', techo: 'palapa', hojas: 'ramB', semilla: 41, acento: TURQ, telescopio: true, aIni: 180, firma: 'red', ficha: ["Balcón del Volcán", "La más alta de las seis: diez metros y medio sobre la ladera sur, con la isla entera a los pies. Se ven la selva, los techos, la línea blanca de la playa y, con el telescopio, los barcos que llegan. Una red de cuerda flota junto a la proa para tirarse a ver pasar las nubes por debajo de uno. Caracol alrededor del tronco, palapa y acentos turquesa. Para seis. La hora buena: de noche, con el volcán atrás, negro contra las estrellas."],
    ventana: [[16, 10], [28, 12], [42, 14]] },
  { id: 'casa5', nombre: 'Atalaya del Cráter · bosque alto del poniente', e: -140, n: 250, mira: 258, alto: 9.0, acceso: 'ladera', puerta: 225, techo: 'pagoda', hojas: 'ramA', semilla: 59, acento: CORAL, rama: true, proa: 'tina', firma: 'libros', ficha: ["Atalaya del Cráter", "Escondida en el bosque alto. Se llega a pie plano por una pasarela que sale de la ladera y de pronto deja el suelo muy abajo; algunas mañanas la niebla pasa por dentro de la casa. Tiene biblioteca: un librero de piso a techo, una mesita de lectura y una rama que entra a la sala como si fuera dueña. En la proa, tina de cedro hacia el poniente. Para seis. La hora buena: lluvia en la palma, un libro y nadie que pregunte la hora. La más callada."],
    ventana: [[16, 10], [28, 12], [42, 14]] },
  { id: 'casa6', nombre: 'Vigía de la Marina · selva del sureste', e: 820, n: -450, mira: 145, alto: 7.6, acceso: 'ladera', puerta: 180, techo: 'teja', hojas: 'ramB', semilla: 67, acento: OLIVA, rama: true, proa: 'daybed', firma: 'musica', ficha: ["Vigía de la Marina", "Entre la selva del sureste, con los mástiles asomando entre las hojas. La pasarela llega por atrás y la casa se guarda la vista hasta el final: una cama de día en la proa y la marina encendiéndose al anochecer. Un tocadiscos, una caja de discos y la barra a tres pasos: aquí se viene a poner música bajito. Teja de madera y verdes oliva. Para seis. La hora buena: después de cenar, descalzos, con la aguja bajando al disco."],
    ventana: [[16, 10], [28, 12], [42, 14], [58, 16]] },
];
const BAJO_TECHO = { x0: -5.6, x1: 5.6, y0: -5.6, y1: 5.6, z0: 0, z1: 4.6, px: 0.85, nx: 0.85, fr: 1, at: 0.7, ao: 0, luz: true };   // sin muros: entra luz por los cuatro lados y se apaga hacia el tronco
const RADIO = 6.6, LADOS = 8, APOTEMA = RADIO * Math.cos(Math.PI / LADOS);     // la plataforma: un octágono
const GEMELA = { ang: 270, dist: 24.5 };                                         // dónde queda el segundo árbol de «Las Gemelas»
/** Punto del marco de una casa (x derecha, z atrás; el frente es −Z) → [e, n] del mapa. */
const aMapa = (c, x, z) => { const m = c.mira * RAD, cm = Math.cos(m), sm = Math.sin(m); return [c.e + x * cm - z * sm, c.n - (x * sm + z * cm)]; };

/** Lo que la vegetación debe dejar sin árboles: cada casa, la ventana de su vista y el paso de puentes y pasarelas. */
export const DESPEJES = CASAS.flatMap(c => {
  const L = [], pon = (x, z, r) => { const [e, n] = aMapa(c, x, z); L.push({ e: +e.toFixed(1), n: +n.toFixed(1), r, casa: c.id }); };
  pon(0, 0, 14.5);
  for (const [d, r] of c.ventana) pon(0, -d, r);
  if (c.acceso === 'ladera') for (let d = 14; d <= 38; d += 6) pon(...pol(c.puerta, d), 5);
  if (c.acceso === 'gemelas') { const [x, z] = pol(GEMELA.ang, GEMELA.dist); pon(x, z, 10); pon(x * 0.6, z * 0.6, 6); }
  if (c.acceso === 'zigzag') { const [x, z] = pol(270, APOTEMA + 4); pon(x - 0, z + 2.8, 7); }
  return L;
});

// ── Constructor de mallas: junta todo por material, con color por vértice ─────────────────
class Cubo {
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.w = []; this.i = []; }
  get nv() { return this.p.length / 3; }
  geo(viento) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    if (viento) g.setAttribute('viento', new THREE.Float32BufferAttribute(this.w, 1));
    g.setIndex(this.i);
    g.computeBoundingSphere();
    return g;
  }
}

// caras de una caja: [eje de la normal, signo, eje u, eje v] con u × v = normal
const CARAS = [[0, 1, 1, 2], [0, -1, 2, 1], [1, 1, 2, 0], [1, -1, 0, 2], [2, 1, 0, 1], [2, -1, 1, 0]];
const _K = new THREE.Matrix4(), _L = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3(), _d = new THREE.Vector3();
const _N = new THREE.Vector3(), _U = new THREE.Vector3(), _W = new THREE.Vector3(), _X = new THREE.Vector3(1, 0, 0);

/** El taller de una casa: marco actual (pila de transformaciones), primitivas, colisiones, asientos y luces. */
class Taller {
  constructor(casa, mundoM, h0, fino) {
    this.casa = casa; this.mundoM = mundoM; this.h0 = h0; this.fino = fino;
    this.cubos = {}; this.M = new THREE.Matrix4(); this.pila = []; this.giro = 0;
    this.choque = []; this.llaves = []; this.asientos = []; this.brillos = []; this.charcos = []; this.luces = []; this.conjuntos = [];
    this.azar = azarDe(casa.semilla * 977 + 3); this.du = 0;
  }
  cubo(n) { return this.cubos[n] ??= new Cubo(); }
  /** Abre un marco: origen (x, y, z) y giro en grados (sentido del reloj visto desde arriba); el frente es −Z. */
  en(x, y, z, giro, f) {
    this.pila.push([this.M.clone(), this.giro]);
    this.M.multiply(_L.compose(_a.set(x, y, z), _q.setFromAxisAngle(Y, -giro * RAD), UNO)); this.giro += giro;
    const r = f();
    [this.M, this.giro] = this.pila.pop();
    return r;
  }
  polar(a, r, y, giro, f) { const [x, z] = pol(a, r); return this.en(x, y, z, giro, f); }
  /** Punto del marco actual → marco de la casa. */
  pt(x, y, z) { return V(x, y, z).applyMatrix4(this.M); }
  /** Altura del terreno bajo un punto del marco actual, medida en ese mismo marco. */
  suelo(x, z) { const p = this.pt(x, 0, z), q = p.clone().applyMatrix4(this.mundoM); return altura(q.x, -q.z) - this.h0 - p.y; }

  _k(x, y, z, rx = 0, ry = 0, rz = 0) { return _K.compose(_a.set(x, y, z), _q.setFromEuler(_e.set(rx, ry, rz, 'YXZ')), UNO).premultiply(this.M); }
  _emite(C, K, x, y, z, nx, ny, nz, u, v, col, w = 0) {
    const e = K.elements, l = Math.hypot(nx, ny, nz) || 1;
    C.p.push(e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14]);
    C.n.push((e[0] * nx + e[4] * ny + e[8] * nz) / l, (e[1] * nx + e[5] * ny + e[9] * nz) / l, (e[2] * nx + e[6] * ny + e[10] * nz) / l);
    C.u.push(u, v);
    if (col.length) C.c.push(col[0], col[1], col[2]); else C.c.push(col, col, col);
    C.w.push(w);
    return C.p.length / 3 - 1;
  }

  /** Caja centrada en (x, y, z). La veta de la madera corre a lo largo del lado mayor de cada cara. */
  caja(b, x, y, z, sx, sy, sz, o = {}) {
    const K = o.K || this._k(x, y, z, o.rx, o.ry, o.rz), C = this.cubo(b), col = o.col ?? 1, h = [sx / 2, sy / 2, sz / 2];
    const du = (this.du = (this.du + 0.371) % 1.6);
    for (const [a, s, t1, t2] of CARAS) {
      const p = [0, 0, 0], n = [0, 0, 0]; n[a] = s; p[a] = s * h[a];
      const largo1 = h[t1] >= h[t2], q = [];
      for (const [f1, f2] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
        p[t1] = f1 * h[t1]; p[t2] = f2 * h[t2];
        q.push(this._emite(C, K, p[0], p[1], p[2], n[0], n[1], n[2], (largo1 ? p[t1] : p[t2]) + du, (largo1 ? p[t2] : p[t1]) + du * 0.6, col));
      }
      C.i.push(q[0], q[1], q[2], q[0], q[2], q[3]);
    }
  }
  /** Cilindro o cono truncado de eje vertical centrado en (x, y, z). tapa: 1 arriba, 2 abajo, 3 las dos. */
  cil(b, x, y, z, rSup, rInf, alto, seg = 10, o = {}) {
    const K = o.K || this._k(x, y, z, o.rx, o.ry, o.rz), C = this.cubo(b), col = o.col ?? 1, col2 = o.col2 ?? col, h = alto / 2;
    const pend = (rInf - rSup) / alto, base = C.nv, rm = Math.max((rSup + rInf) / 2, 0.03), du = (this.du = (this.du + 0.371) % 1.6);
    if (!o.sinLado) for (let s = 0; s <= seg; s++) {
      const a = s / seg * TAU, ca = Math.cos(a), sa = Math.sin(a), c = a * rm;
      const uv = o.aro ? [c, 0, c, alto] : [du, c, du + alto, c];
      this._emite(C, K, rInf * ca, -h, rInf * sa, ca, pend, sa, uv[0], uv[1], col);
      this._emite(C, K, rSup * ca, h, rSup * sa, ca, pend, sa, uv[2], uv[3], col2);
    }
    if (!o.sinLado) for (let s = 0; s < seg; s++) { const a = base + 2 * s; C.i.push(a + 2, a, a + 1, a + 2, a + 1, a + 3); }
    const tapa = o.tapa ?? 0;
    for (const [bit, yy, r, ny, cc] of [[1, h, rSup, 1, col2], [2, -h, rInf, -1, col]]) {
      if (!(tapa & bit) || r < 0.001) continue;
      const c0 = this._emite(C, K, 0, yy, 0, 0, ny, 0, 0, 0, cc), b0 = C.nv;
      for (let s = 0; s <= seg; s++) { const a = s / seg * TAU; this._emite(C, K, r * Math.cos(a), yy, r * Math.sin(a), 0, ny, 0, r * Math.cos(a), r * Math.sin(a), cc); }
      for (let s = 0; s < seg; s++) { if (ny > 0) C.i.push(c0, b0 + s + 1, b0 + s); else C.i.push(c0, b0 + s, b0 + s + 1); }
    }
  }
  /** Poste redondo de A a B (puntos del marco actual). */
  tubo(b, A, B, rA, rB, seg = 8, o = {}) {
    _d.subVectors(B, A); const L = _d.length(); if (L < 1e-4) return;
    _d.divideScalar(L);
    const K = new THREE.Matrix4().compose(_c.addVectors(A, B).multiplyScalar(0.5), _q.setFromUnitVectors(Y, _d), UNO).premultiply(this.M);
    this.cil(b, 0, 0, 0, rB, rA, L, seg, { ...o, K });
  }
  /** Viga de A a B: `ancho` en horizontal y `alto` hacia `arriba` (por omisión, la vertical). */
  viga(b, A, B, ancho, alto, o = {}) {
    _a.subVectors(B, A); const L = _a.length(); if (L < 1e-4) return;
    _a.divideScalar(L);
    _b.copy(o.arriba || Y); if (Math.abs(_b.dot(_a)) > 0.985) _b.set(0, 0, 1);
    _b.addScaledVector(_a, -_b.dot(_a)).normalize(); _c.crossVectors(_a, _b);
    const K = new THREE.Matrix4().makeBasis(_a, _b, _c).setPosition((A.x + B.x) / 2, (A.y + B.y) / 2, (A.z + B.z) / 2).premultiply(this.M);
    this.caja(b, 0, 0, 0, L + (o.mas || 0), alto, ancho, { ...o, K });
  }
  /** Prisma de planta convexa `pts` ([x, z]…) entre y0 e y1. `veta`: giro (grados) de la veta en la cara de arriba. */
  prisma(b, pts, y0, y1, o = {}) {
    const C = this.cubo(b), K = this.M, col = o.col ?? 1, n = pts.length, du = (this.du = (this.du + 0.371) % 1.6);
    const cv = Math.cos((o.veta || 0) * RAD), sv = Math.sin((o.veta || 0) * RAD);
    let cx = 0, cz = 0; for (const [x, z] of pts) { cx += x / n; cz += z / n; }
    const dx1 = pts[1][0] - pts[0][0], dz1 = pts[1][1] - pts[0][1], dx2 = pts[2][0] - pts[0][0], dz2 = pts[2][1] - pts[0][1];
    const sube = dz1 * dx2 - dx1 * dz2 > 0;                       // ¿el orden dado mira hacia arriba?
    for (const [yy, ny] of [[y1, 1], [y0, -1]]) {
      if (ny < 0 && (o.sinFondo || o.soloArriba)) continue;
      const q = pts.map(([x, z]) => this._emite(C, K, x, yy, z, 0, ny, 0, x * cv + z * sv + du, -x * sv + z * cv, col));
      for (let k = 1; k < n - 1; k++) { if ((ny > 0) === sube) C.i.push(q[0], q[k], q[k + 1]); else C.i.push(q[0], q[k + 1], q[k]); }
    }
    if (!o.soloArriba && !o.sinLados) for (let k = 0; k < n; k++) {
      const [xa, za] = pts[k], [xb, zb] = pts[(k + 1) % n], dx = xb - xa, dz = zb - za, l = Math.hypot(dx, dz) || 1;
      let nx = -dz / l, nz = dx / l; const geo = (nx * ((xa + xb) / 2 - cx) + nz * ((za + zb) / 2 - cz)) > 0;
      if (!geo) { nx = -nx; nz = -nz; }
      const q0 = this._emite(C, K, xa, y0, za, nx, 0, nz, du, y0, col), q1 = this._emite(C, K, xb, y0, zb, nx, 0, nz, du + l, y0, col), q2 = this._emite(C, K, xb, y1, zb, nx, 0, nz, du + l, y1, col), q3 = this._emite(C, K, xa, y1, za, nx, 0, nz, du, y1, col);
      if (geo) C.i.push(q0, q1, q2, q0, q2, q3); else C.i.push(q1, q0, q3, q1, q3, q2);
    }
  }
  /** Cojín: caja de cantos redondos, inflada por arriba. */
  cojin(b, x, y, z, sx, sy, sz, o = {}) {
    const K = this._k(x, y, z, o.rx, o.ry, o.rz), C = this.cubo(b), col = o.col ?? 1, h = [sx / 2, sy / 2, sz / 2];
    const r = Math.min(o.r ?? 0.07, h[0] * 0.9, h[1] * 0.98, h[2] * 0.9), infla = o.infla ?? 0.03, mullido = o.mullido === true && this.fino;
    const cortes = k => k === 1 || o.plano ? [-1, 1] : mullido ? [-1, -(1 - r / h[k]), 0, 1 - r / h[k], 1] : [-1, -(1 - r / h[k]), 1 - r / h[k], 1];
    const du = (this.du = (this.du + 0.371) % 1.6);
    for (const [a, s, t1, t2] of CARAS) {
      if (a === 1 && s < 0) continue;                              // la cara de abajo no se ve
      const c1 = cortes(t1), c2 = cortes(t2), fila = [];
      for (const f2 of c2) for (const f1 of c1) {
        const p = [0, 0, 0]; p[a] = s * h[a]; p[t1] = f1 * h[t1]; p[t2] = f2 * h[t2];
        const q = p.map((v, k) => clamp(v, -(h[k] - r), h[k] - r)), d = [p[0] - q[0], p[1] - q[1], p[2] - q[2]], l = Math.hypot(d[0], d[1], d[2]);
        let nx = 0, ny = 0, nz = 0;
        if (l > 1e-6) { nx = d[0] / l; ny = d[1] / l; nz = d[2] / l; } else { nx = a === 0 ? s : 0; ny = a === 1 ? s : 0; nz = a === 2 ? s : 0; }
        let py = q[1] + ny * r;
        if (a === 1 && s > 0) py += infla * (1 - f1 * f1) * (1 - f2 * f2);
        fila.push(this._emite(C, K, q[0] + nx * r, py, q[2] + nz * r, nx, ny, nz, p[t1] + du, p[t2] + du, col));
      }
      const n1 = c1.length;
      for (let j = 0; j < c2.length - 1; j++) for (let i = 0; i < n1 - 1; i++) { const q = j * n1 + i; C.i.push(fila[q], fila[q + 1], fila[q + n1 + 1], fila[q], fila[q + n1 + 1], fila[q + n1]); }
    }
  }
  /** Superficie paramétrica f(u, v) → [x, y, z]. `centro`: un punto que queda del lado de atrás (para orientar las caras). */
  sup(b, nu, nv, f, o = {}) {
    const C = this.cubo(b), K = this.M, P = [], base = C.nv;
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) P.push(f(i / nu, j / nv, i, j));
    const en = (i, j) => P[clamp(j, 0, nv) * (nu + 1) + clamp(i, 0, nu)];
    let inv = false;
    if (o.centro) {
      const i = nu >> 1, j = nv >> 1, p = en(i, j), a = en(i + 1, j), c = en(i, j + 1);
      _a.set(a[0] - p[0], a[1] - p[1], a[2] - p[2]).cross(_b.set(c[0] - p[0], c[1] - p[1], c[2] - p[2]));
      inv = _a.dot(_b.set(p[0] - o.centro[0], p[1] - o.centro[1], p[2] - o.centro[2])) < 0;
    }
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
      const p = en(i, j), a = en(i + 1, j), a0 = en(i - 1, j), c = en(i, j + 1), c0 = en(i, j - 1);
      _a.set(a[0] - a0[0], a[1] - a0[1], a[2] - a0[2]).cross(_b.set(c[0] - c0[0], c[1] - c0[1], c[2] - c0[2])); if (inv) _a.negate();
      if (_a.lengthSq() < 1e-12) _a.set(0, 1, 0);
      const u = i / nu, v = j / nv, uv = o.uv ? o.uv(u, v) : [u * (o.su ?? 1), v * (o.sv ?? 1)];
      this._emite(C, K, p[0], p[1], p[2], _a.x, _a.y, _a.z, uv[0], uv[1], typeof o.col === 'function' ? o.col(u, v, i, j) : o.col ?? 1, o.w ? o.w(u, v) : 0);
    }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
      const q = base + j * (nu + 1) + i, r = q + nu + 1;
      if (inv) C.i.push(q, r + 1, q + 1, q, r, r + 1); else C.i.push(q, q + 1, r + 1, q, r + 1, r);
    }
  }
  /** Bola (icosaedro) para frutas y remates. */
  bola(b, x, y, z, r, col) {
    const C = this.cubo(b), K = this._k(x, y, z), base = C.nv, t = 1.618;
    for (const [a, c, d] of [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]]) this._emite(C, K, a * r / 1.9, c * r / 1.9, d * r / 1.9, a, c, d, 0, 0, col);
    for (const [a, c, d] of [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]) C.i.push(base + a, base + c, base + d);
  }
  /** Dos planos cruzados con una textura 0..1 (llamas). */
  cruz(b, x, y, z, ancho, alto, n = 2, giro0 = 0) {
    const C = this.cubo(b);
    for (let k = 0; k < n; k++) {
      const K = this._k(x, y, z, 0, giro0 + k * Math.PI / n, 0), q = [[-1, 0, 0, 0], [1, 0, 1, 0], [1, 1, 1, 1], [-1, 1, 0, 1]].map(([a, c, u, v]) => this._emite(C, K, a * ancho / 2, c * alto, 0, 0, 0.4, 1, u, v, 1));
      C.i.push(q[0], q[1], q[2], q[0], q[2], q[3]);
    }
  }

  // ── Colisiones (en el marco actual; se guardan en el marco de la casa) ──
  _tri(a, b, c) { for (const p of [a, b, c]) { _a.copy(p).applyMatrix4(this.M); this.choque.push(_a.x, _a.y, _a.z); } }
  chocaCuad(a, b, c, d) { this._tri(a, b, c); this._tri(a, c, d); }
  chocaPared(x1, z1, x2, z2, y0, y1) { this.chocaCuad(V(x1, y0, z1), V(x2, y0, z2), V(x2, y1, z2), V(x1, y1, z1)); }
  chocaPoli(pts, y) { for (let k = 1; k < pts.length - 1; k++) this._tri(V(pts[0][0], y, pts[0][1]), V(pts[k][0], y, pts[k][1]), V(pts[k + 1][0], y, pts[k + 1][1])); }
  chocaCil(x, z, r, y0, y1, n = 8) { for (let k = 0; k < n; k++) { const a = k / n * TAU, b = (k + 1) / n * TAU; this.chocaPared(x + Math.cos(a) * r, z + Math.sin(a) * r, x + Math.cos(b) * r, z + Math.sin(b) * r, y0, y1); } }
  chocaCaja(x, z, sx, sz, giro, y0, y1) { this.en(x, 0, z, giro, () => { const a = sx / 2, c = sz / 2; this.chocaPared(-a, -c, a, -c, y0, y1); this.chocaPared(a, -c, a, c, y0, y1); this.chocaPared(a, c, -a, c, y0, y1); this.chocaPared(-a, c, -a, -c, y0, y1); }); }

  // ── Asientos y luces ──
  asiento(x, y, z, giro, tipo) { this.asientos.push({ pos: this.pt(x, y, z), rumbo: (((this.casa.mira + this.giro + giro) % 360) + 360) % 360, tipo, grupo: this.casa.id }); }
  /** Un conjunto del catálogo de objetos (modelos/objetos): su frente queda hacia −Z del marco actual. */
  conj(id, x, y, z, giro = 0, v) { this.conjuntos.push({ id, var: v ?? 'ABCD'[(this.casa.semilla + this.conjuntos.length) % 4], pos: this.pt(x, y, z), rumbo: (((this.casa.mira + this.giro + giro) % 360) + 360) % 360 }); }
  /** Resplandor de una linterna y, si se da `piso`, el charco de luz que deja ahí. */
  brillo(x, y, z, tam = 1, piso, radio = 1.7, fuerza = 1) { this.brillos.push(this.pt(x, y, z), tam); if (piso !== undefined) this.charcos.push(this.pt(x, piso + 0.035, z), radio, fuerza); }

  /** Linterna de bastidor oscuro con vela; `cuelga` > 0: metros de cuerda hacia arriba. (x, y, z) = base de la linterna. */
  linterna(x, y, z, o = {}) {
    const a = o.tam ?? 0.2, h = a * 1.45, C = this.cubo('luz'), K = this._k(x, y + h / 2, z, 0, o.giro ?? 0.6, 0);
    for (let k = 0; k < 4; k++) {                                  // cuatro cristales, cada uno con la vela entera
      const an = k * Math.PI / 2, ca = Math.cos(an), sa = Math.sin(an), q = [];
      for (const [f, g] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) q.push(this._emite(C, K, ca * a / 2 - sa * f * a / 2, g * h / 2, sa * a / 2 + ca * f * a / 2, ca, 0, sa, f > 0 ? 0 : 0.28, g > 0 ? 0 : 0.4, 1));
      C.i.push(q[0], q[1], q[2], q[0], q[2], q[3]);
    }
    this.en(x, 0, z, -(o.giro ?? 0.6) / RAD, () => this.prisma('madera', [[-a * 0.56, -a * 0.56], [a * 0.56, -a * 0.56], [a * 0.56, a * 0.56], [-a * 0.56, a * 0.56]], y - 0.02, y, { col: HIERRO, sinLados: true }));
    this.cil('madera', x, y + h + a * 0.2, z, 0.012, a * 0.8, a * 0.4, 4, { ry: (o.giro ?? 0.6) + Math.PI / 4, col: HIERRO });
    if (o.cuelga) this.tubo('madera', V(x, y + h + a * 0.38, z), V(x, y + h + a * 0.38 + o.cuelga, z), 0.007, 0.007, 3, { col: CUERDA });
    this.brillo(x, y + h * 0.5, z, o.fuerza ?? 1, o.piso, o.radio ?? 1.7);
  }
  /** Antorcha baja de jardín: vara, cazoleta y llama. */
  antorcha(x, z, alto = 1.15) {
    const y = this.suelo(x, z);
    this.tubo('madera', V(x, y - 0.25, z), V(x, y + alto, z), 0.024, 0.02, 5, { col: NOGAL });
    this.cil('madera', x, y + alto + 0.05, z, 0.065, 0.035, 0.12, 7, { col: HIERRO });
    this.cruz('fuego', x, y + alto + 0.08, z, 0.2, 0.3);
    this.brillo(x, y + alto + 0.2, z, 1.25, y, 2.4, 1.6);
  }
}

// ── Las hojas y la corteza del árbol, escaneados ────────────
const CORT = -100;                                                              // la corteza va en su propia textura: u corrido
const MOS = {};                                                                  // azulejos del atlas escaneado: se llenan al cargar la flora (hojas.json)
function azulejos() {
  const A = AZULEJOS, f = A.helecho;
  Object.assign(MOS, { ramA: A.ramaGrande, ramB: A.ramaAncha, liana: f && [f[0] + f[2] * 0.02, f[1], f[2] * 0.96, f[3]] });
}

/**
 * Material del árbol: una sola pasada para corteza y follaje, con las mismas hojas y cortezas escaneadas de la selva.
 * El follaje (uv dentro del atlas) se mece y deja pasar la luz; la corteza (uv corrido −100 en u) se repite en metros,
 * mezclada consigo misma a otra escala para que en un tronco tan grueso no se note la repetición.
 */
function materialArbol(tex) {
  const U = { uT: uViento, uSolV: { value: V(0, 1, 0) }, uSolC: { value: new THREE.Color(1, 1, 1) }, tHojaN: { value: tex.normal }, tCorteza: { value: tex.corteza }, tCortezaN: { value: tex.cortezaN }, uLado: { value: tex.lado } };
  const m = new THREE.MeshStandardMaterial({ map: tex.color, alphaTest: 0.5, alphaToCoverage: true, side: THREE.DoubleSide, roughness: 0.58, metalness: 0, vertexColors: true });
  const mece = sh => { sh.vertexShader = sh.vertexShader
    .replace('#include <common>', '#include <common>\nattribute float viento; uniform float uT;')
    .replace('#include <begin_vertex>', `#include <begin_vertex>
        { float fase = position.x * 0.21 + position.z * 0.17;
          float w1 = sin(uT * 1.1 + fase + position.y * 0.15), w2 = sin(uT * 2.7 + fase * 1.7 + position.x * 0.8 + position.z * 0.6);
          transformed.x += viento * (w1 * 0.16 + w2 * 0.045); transformed.z += viento * (w1 * 0.09 - w2 * 0.04); transformed.y += viento * w2 * 0.03; }`); };
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U); mece(sh);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        uniform vec3 uSolV, uSolC; uniform sampler2D tHojaN; uniform mediump sampler2DArray tCorteza, tCortezaN; uniform float uLado;
        void marcoUV(vec3 P, vec2 uv, out vec3 T, out vec3 B, out vec3 N) {
          vec3 q0 = dFdx(P), q1 = dFdy(P); vec2 s0 = dFdx(uv), s1 = dFdy(uv); float d = s0.x * s1.y - s1.x * s0.y; d = d < 0.0 ? -1.0 : 1.0;
          T = (q0 * s1.y - q1 * s0.y) * d; B = (q0 * s1.x - q1 * s0.x) * d; N = cross(q0, q1);
          T /= length(T) + 1e-9; B /= length(B) + 1e-9; N /= length(N) + 1e-12;
        }`)
      .replace('#include <map_fragment>', `
        bool esHoja = vMapUv.x > -50.0;
        vec2 hx = dFdx(vMapUv), hy = dFdy(vMapUv); float nivel = max(0.0, 0.5 * log2(max(dot(hx, hx), dot(hy, hy)) * uLado * uLado + 1e-9));
        vec2 uc = vMapUv * vec2(2.0, 1.95), ug = vMapUv * vec2(1.0, 0.9) + 0.37; vec4 texel; float parche = 0.0;
        if (esHoja) { texel = textureGrad(map, vMapUv, hx, hy); texel.a = min(1.0, texel.a * (1.0 + nivel * 0.07)); }
        else {
          vec3 fina = textureGrad(tCorteza, vec3(uc, 2.0), hx * 2.0, hy * 1.95).rgb, gruesa = textureGrad(tCorteza, vec3(ug, 3.0), hx, hy * 0.9).rgb;
          parche = smoothstep(0.42, 0.62, 0.5 + 0.28 * sin(vMapUv.y * 5.3 + sin(vMapUv.x * 6.2832) * 1.7) + 0.24 * sin(vMapUv.y * 11.0 + cos(vMapUv.x * 6.2832) * 2.3) + (gruesa.g - 0.4) * 0.8);
          texel = vec4(mix(fina, gruesa, parche * 0.75), 1.0);
        }
        diffuseColor *= texel;`)
      .replace('#include <alphatest_fragment>', `
        if (esHoja) { float a = diffuseColor.a, duro = clamp((a - 0.5) / max(fwidth(a), 1e-4) + 0.5, 0.0, 1.0); diffuseColor.a = mix(duro, clamp(a * 1.12, 0.0, 1.0), smoothstep(1.0, 2.6, nivel)); if (diffuseColor.a < 0.2) discard; }`)
      .replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>
        float pasaLuz = 0.0;
        { vec3 T, B, N;
          if (esHoja) {                                              // la hoja se ilumina con la normal de su copa, más el relieve de cada hoja
            normal *= faceDirection; vec3 nt = textureGrad(tHojaN, vMapUv, hx, hy).xyz; pasaLuz = nt.z; nt.xy = nt.xy * 2.0 - 1.0; float z = sqrt(max(0.05, 1.0 - dot(nt.xy, nt.xy)));
            marcoUV(-vViewPosition, vMapUv, T, B, N); normal = normalize(mix(normal, normalize(T * nt.x + B * nt.y + N * z), 0.5 * (1.0 - smoothstep(2.2, 4.5, nivel))));
          } else {
            vec3 nt = mix(textureGrad(tCortezaN, vec3(uc, 2.0), hx * 2.0, hy * 1.95).xyz, textureGrad(tCortezaN, vec3(ug, 3.0), hx, hy * 0.9).xyz, parche * 0.75) * 2.0 - 1.0;
            marcoUV(-vViewPosition, vMapUv, T, B, N); normal = normalize(normal * max(nt.z, 0.2) + (T * nt.x + B * nt.y) * 1.5);
          }
        }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = esHoja ? mix(roughness, 0.92, smoothstep(0.5, 3.5, nivel)) : 0.88;')
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        reflectedLight.directSpecular *= esHoja ? 0.5 : 0.4; reflectedLight.indirectSpecular *= esHoja ? 0.3 : 0.2; reflectedLight.indirectDiffuse *= esHoja ? 1.32 : 1.1;
        #if NUM_DIR_LIGHTS > 0
        if (pasaLuz > 0.02 && esHoja) {
          float atras = max(dot(-normal, directLight.direction), 0.0), halo = pow(max(dot(-geometryViewDir, directLight.direction), 0.0), 5.0);
          vec3 savia = diffuseColor.rgb * vec3(0.94, 1.12, 0.48);
          reflectedLight.directDiffuse += savia * directLight.color * pasaLuz * (0.10 + 0.62 * atras + 0.85 * halo) * RECIPROCAL_PI;
          reflectedLight.directDiffuse += savia * uSolC * pasaLuz * (0.05 + 0.10 * pow(max(dot(-geometryViewDir, uSolV), 0.0), 3.0));
        }
        #endif`);
  };
  m.customProgramCacheKey = () => 'casas-arbol';
  m.name = 'casas_arbol';
  // la sombra lleva la silueta de las hojas; la corteza (uv corrido) es maciza
  const sombra = new THREE.MeshDepthMaterial({ map: tex.color, alphaTest: 0.5, side: THREE.DoubleSide });
  sombra.onBeforeCompile = sh => { sh.uniforms.uT = uViento; mece(sh); sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', 'diffuseColor.a = vMapUv.x > -50.0 ? texture2D(map, vMapUv, -1.2).a * 1.25 : 1.0;'); };
  sombra.customProgramCacheKey = () => 'casas-arbol-sombra';
  return { m, U, sombra };
}

// ── El árbol anfitrión ──────────────────────────────────────────────────────────────────────
/** Tubo de corteza que sigue una lista de puntos {x, y, z, r, w}. */
function rama(T, pts, lados, col) {
  const C = T.cubo('arbol'), K = T.M, filas = [];
  let largo = 0;
  for (let k = 0; k < pts.length; k++) {
    const p = pts[k], a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)];
    if (k) largo += Math.hypot(p.x - a.x, p.y - a.y, p.z - a.z);
    _a.set(b.x - a.x, b.y - a.y, b.z - a.z).normalize();
    _b.set(0, 0, 1); if (Math.abs(_a.z) > 0.9) _b.set(1, 0, 0);
    _c.crossVectors(_a, _b).normalize(); _d.crossVectors(_a, _c);
    const fila = [], vv = largo / 3.4, nu = Math.max(1, Math.round(TAU * pts[0].r / 1.75));
    for (let s = 0; s <= lados; s++) {
      const an = s / lados * TAU, ca = Math.cos(an), sa = Math.sin(an), nx = _c.x * ca + _d.x * sa, ny = _c.y * ca + _d.y * sa, nz = _c.z * ca + _d.z * sa;
      fila.push(T._emite(C, K, p.x + nx * p.r, p.y + ny * p.r, p.z + nz * p.r, nx, ny + 0.1, nz, CORT + s / lados * nu, vv, p.c || col, p.w || 0));
    }
    filas.push(fila);
  }
  for (let k = 0; k < filas.length - 1; k++) for (let s = 0; s < lados; s++) C.i.push(filas[k][s], filas[k + 1][s], filas[k + 1][s + 1], filas[k][s], filas[k + 1][s + 1], filas[k][s + 1]);
}
/** Tarjeta de follaje centrada en p, perpendicular a n; la normal de luz sale del centro de la copa `cn`. */
function tarjeta(T, px, py, pz, nx, ny, nz, tam, giro, col, viento, cn, mos) {
  const C = T.cubo('arbol'), K = T.M;
  _N.set(nx, ny, nz).normalize();
  _U.crossVectors(_N, Math.abs(_N.y) > 0.92 ? _X : Y).normalize(); _W.crossVectors(_N, _U);
  const cg = Math.cos(giro) * tam, sg = Math.sin(giro) * tam;
  const ux = _U.x * cg + _W.x * sg, uy = _U.y * cg + _W.y * sg, uz = _U.z * cg + _W.z * sg, vx = _W.x * cg - _U.x * sg, vy = _W.y * cg - _U.y * sg, vz = _W.z * cg - _U.z * sg;
  const q = [[-1, -1, 0, 0], [1, -1, 1, 0], [1, 1, 1, 1], [-1, 1, 0, 1]].map(([a, b, tu, tv]) => {
    const x = px + ux * a + vx * b, y = py + uy * a + vy * b, z = pz + uz * a + vz * b;
    return T._emite(C, K, x, y, z, x - cn[0] + _N.x * tam * 0.4, y - cn[1] + _N.y * tam * 0.4, z - cn[2] + _N.z * tam * 0.4, mos[0] + tu * mos[2], mos[1] + tv * mos[3], col, viento);
  });
  C.i.push(q[0], q[1], q[2], q[0], q[2], q[3]);
}
/** Penacho: tarjetas repartidas en un elipsoide; las de adentro y de abajo, más oscuras. */
function penacho(T, r, cx, cy, cz, rx, ry, n, tam, mos, col, cn, viento = 0.3) {
  for (let i = 0; i < n; i++) {
    const uy = Math.min(1, -0.5 + r() * 1.75), a = r() * TAU, q = Math.sqrt(Math.max(0, 1 - uy * uy)), dx = Math.cos(a) * q, dz = Math.sin(a) * q, k = 0.5 + 0.5 * Math.sqrt(r());
    const luz = (0.5 + 0.5 * k * k) * (0.7 + 0.3 * Math.max(0, uy)) * (0.9 + r() * 0.2);
    tarjeta(T, cx + dx * rx * k, cy + uy * ry * k, cz + dz * rx * k, dx + (r() - 0.5) * 1.1, uy + 0.3 + (r() - 0.5) * 1.1, dz + (r() - 0.5) * 1.1, tam * (0.8 + r() * 0.45), r() * TAU, [col[0] * luz, col[1] * luz, col[2] * luz], viento * (0.6 + 0.6 * Math.max(0, uy)), cn, mos);
  }
}

/**
 * Árbol gigante: tronco con aletas de raíz, raíces de superficie, ramas maestras en sombrilla, copa, lianas y, si se pide,
 * una rama baja que atraviesa la plataforma y ramas que cuelgan a los lados de la vista.
 * o: { rt, Hf (altura de la horquilla), copa, sube, radio(y), aletas, ampAleta, decAleta, tinte, hojas, semilla, rChoque, yChoque, ramaBaja, cuelgan }
 */
function arbol(T, o) {
  const C = T.cubo('arbol'), K = T.M, r = azarDe(o.semilla || 7), fino = T.fino, mos = MOS[o.hojas || 'ramA'];
  const { rt, Hf, copa, radio } = o, tinte = o.tinte || [0.92, 0.9, 0.84], verde = o.verde || [0.95, 1, 0.9];
  const nb = o.aletas ?? 6, amp = o.ampAleta ?? 1.25, dec = o.decAleta ?? 1.25;
  const fa = Array.from({ length: nb }, (_, k) => k / nb * TAU + r() * 0.5), fk = fa.map(() => 0.55 + r() * 0.75);
  const aleta = (a, y) => { let s = 0; for (let k = 0; k < nb; k++) { const c = Math.cos(a - fa[k]); if (c > 0) s += Math.pow(c, 14) * fk[k]; } return s * rt * amp * Math.exp(-Math.max(y, -1.2) / dec); };
  const lados = o.lados ?? (fino ? 32 : 20), ys = [-1.8, -0.7, 0, 0.5, 1.1, 1.8, 2.7, 3.8, 5.2, 7, 9, 11.5, 14, 17, 20, 24].filter(y => y < Hf - 0.8).concat([Hf]);
  const filas = [], nuT = Math.max(2, Math.round(TAU * rt * 1.15 / 1.75));
  for (const y of ys) {
    const fila = [], R0 = radio(y), musgo = clamp(1 - y / 2.4, 0, 1), base = Math.exp(-Math.max(y, 0) / dec);
    for (let s = 0; s <= lados; s++) {
      const a = s / lados * TAU, al = aleta(a, y), R = R0 + al, dR = (aleta(a + 0.03, y) - aleta(a - 0.03, y)) / 0.06, ca = Math.cos(a), sa = Math.sin(a);
      const pliegue = lerp(1, 0.72 + 0.28 * clamp(al / (rt * 0.35), 0, 1), base * (nb ? 1 : 0)), ruido = 0.93 + 0.14 * Math.sin(a * 7 + y * 1.3) * Math.sin(a * 3 - y * 0.7);
      const c = [tinte[0] * pliegue * ruido * lerp(1, 0.74, musgo * 0.6), tinte[1] * pliegue * ruido * lerp(1, 0.9, musgo * 0.6), tinte[2] * pliegue * ruido * lerp(1, 0.66, musgo * 0.6)];
      fila.push(T._emite(C, K, ca * R, y, sa * R, ca * R + sa * dR, 0.12 * R, sa * R - ca * dR, CORT + s / lados * nuT, y / 3.4, c, 0));
    }
    filas.push(fila);
  }
  for (let k = 0; k < filas.length - 1; k++) for (let s = 0; s < lados; s++) C.i.push(filas[k][s], filas[k + 1][s], filas[k + 1][s + 1], filas[k][s], filas[k + 1][s + 1], filas[k][s + 1]);
  // Raíces de superficie: salen del pie de cada aleta y se pierden en la hojarasca
  for (let k = 0; k < nb; k++) {
    if (!fino && k % 2) continue;
    const a = fa[k], l = rt * (2.6 + r() * 2.2) * (0.6 + fk[k] * 0.5), r0 = radio(0) + aleta(a, 0) * 0.82, g = rt * (0.13 + r() * 0.07), tuerce = (r() - 0.5) * 0.9, pts = [];
    for (let j = 0; j <= 4; j++) { const f = j / 4, d = r0 + l * f, an = a + tuerce * f * f, x = Math.cos(an) * d, z = Math.sin(an) * d; pts.push({ x, y: T.suelo(x, z) + g * (0.9 - 1.5 * f), z, r: g * (1 - 0.8 * f) + 0.02, c: [tinte[0] * 0.78, tinte[1] * 0.84, tinte[2] * 0.7] }); }
    rama(T, pts, 5, tinte);
  }
  if (o.rChoque) T.chocaCil(0, 0, o.rChoque, -1.5, o.yChoque ?? Hf, 12);

  // Copa en sombrilla: ramas maestras, ramas hijas y penachos
  const nL = o.ramas ?? 8, cn = [0, Hf - 2.5, 0], nT = o.tarjetas ?? (fino ? 15 : 8), tam = copa * (o.tam ?? 0.108), pen = [];
  for (let k = 0; k < nL; k++) {
    const a = k / nL * TAU + r() * 0.5, L = copa * (0.78 + r() * 0.28), sube = o.sube * (0.65 + r() * 0.7), cae = (o.cae ?? 2.4) * (0.5 + r()), ca = Math.cos(a), sa = Math.sin(a), r0 = radio(Hf) * 0.6, fase = r() * 6, pts = [];
    const P = f => { const lat = L * 0.1 * Math.sin(f * 2.6 + fase) * f; return { x: ca * L * f - sa * lat, y: Hf - 0.5 + sube * (1 - (1 - f) * (1 - f)) - cae * f * f * f, z: sa * L * f + ca * lat }; };
    for (let j = 0; j <= 5; j++) { const f = j / 5; pts.push({ ...P(f), r: r0 * Math.pow(1 - f, 1.5) * 0.95 + 0.04, w: 0.1 * f * f }); }
    for (const q of pts) { const k = 1 - 0.5 * Math.min(1, Math.hypot(q.x, q.z) / 5); q.c = [tinte[0] * k, tinte[1] * k, tinte[2] * k]; }
    rama(T, pts, fino ? 7 : 5, tinte);
    pen.push([P(1), 0.95], [P(0.62), 0.9], [P(0.3), 0.75]);
    for (const [f, s] of [[0.42, 1], [0.68, -1]]) {                       // ramas hijas, a un lado y al otro
      const b = P(f), an = a + s * (0.6 + r() * 0.5), l = L * (0.36 + r() * 0.16), e = { x: b.x + Math.cos(an) * l, y: b.y + 0.8 + r() * 1.6, z: b.z + Math.sin(an) * l };
      rama(T, [{ ...b, r: r0 * Math.pow(1 - f, 1.5) * 0.6 + 0.03 }, { x: lerp(b.x, e.x, 0.5), y: lerp(b.y, e.y, 0.65), z: lerp(b.z, e.z, 0.5), r: r0 * 0.14, w: 0.06 }, { ...e, r: 0.04, w: 0.15 }], 5, [tinte[0] * 0.5, tinte[1] * 0.5, tinte[2] * 0.5]);
      pen.push([e, 0.9]);
    }
  }
  pen.push([{ x: (r() - 0.5) * 1.5, y: Hf + o.sube * 1.15, z: (r() - 0.5) * 1.5 }, 1.1], [{ x: (r() - 0.5) * 3, y: Hf + o.sube * 0.8, z: (r() - 0.5) * 3 }, 1]);
  rama(T, [{ x: 0, y: Hf - 0.3, z: 0, r: radio(Hf) * 0.55 }, { x: pen[pen.length - 2][0].x, y: Hf + o.sube * 1.05, z: pen[pen.length - 2][0].z, r: 0.08, w: 0.1 }], 5, tinte);
  for (const [p, k] of pen) { const t = 0.78 + r() * 0.3, oliva = r() < 0.3 ? 0.9 : 1; penacho(T, r, p.x, p.y + 0.3, p.z, copa * 0.25 * k, copa * 0.13 * k, nT, tam, mos, [verde[0] * t, verde[1] * t * oliva, verde[2] * t * oliva * oliva], cn); }
  // Lianas que cuelgan de la copa
  const nLi = fino ? 9 : 4, tl = MOS.liana;
  for (let k = 0; k < nLi; k++) {
    const [p] = pen[Math.floor(r() * (pen.length - 2))], f = 0.45 + r() * 0.5, x = p.x * f, z = p.z * f, y1 = p.y - 0.6, largo = 3 + r() * 4.5, an = r() * TAU, ax = Math.cos(an) * 0.3, az = Math.sin(an) * 0.3, cl = 0.8 + r() * 0.3;
    if (Math.hypot(x, z) < (o.libre || 0)) continue;
    let ant = null;
    for (let j = 0; j <= 4; j++) { const v = j / 4, w = 0.15 + 1.1 * v * v, col = [cl, cl, cl]; const q = [T._emite(C, K, x - ax, y1 - largo * v, z - az, az, 0.3, -ax, tl[0] + v * tl[2], tl[1], col, w), T._emite(C, K, x + ax, y1 - largo * v, z + az, az, 0.3, -ax, tl[0] + v * tl[2], tl[1] + tl[3], col, w)]; if (ant) C.i.push(ant[0], ant[1], q[1], ant[0], q[1], q[0]); ant = q; }
  }
  // Ramas que cuelgan a los lados de la vista: follaje en primer plano desde la proa
  for (const q of o.cuelgan || []) {
    const [x1, z1] = pol(q.a, q.r), [x0, z0] = pol(q.a + (q.a > 180 ? 14 : -14), copa * 0.5), y0 = Hf + o.sube * 0.7;
    const pts = [];
    for (let j = 0; j <= 5; j++) { const f = j / 5; pts.push({ x: lerp(x0, x1, f) * (1 + 0.04 * f), y: lerp(y0, q.y, f * f) + 0.5 * Math.sin(f * Math.PI), z: lerp(z0, z1, f) * (1 + 0.04 * f), r: 0.2 * (1 - f) + 0.025, w: 0.5 * f * f, c: [tinte[0] * 0.6, tinte[1] * 0.6, tinte[2] * 0.6] }); }
    rama(T, pts, 5, tinte);
    for (const [k, rx, ry] of [[1, 2.2, 1.1], [2, 2.1, 1.0], [3, 1.8, 0.9], [4, 1.5, 0.9], [5, 1.0, 0.8]]) penacho(T, r, pts[k].x, pts[k].y + 0.25, pts[k].z, rx, ry, fino ? 9 : 4, 0.85, mos, [verde[0] * 0.9, verde[1] * 0.9, verde[2] * 0.9], [pts[k].x * 0.7, pts[k].y + 2.5, pts[k].z * 0.7], 0.2 + 0.07 * k);
  }
  // Rama baja que nace del tronco bajo la plataforma, la atraviesa y sigue hacia afuera
  if (o.ramaBaja) {
    const q = o.ramaBaja, tg = Math.tan(q.pend * RAD), ra = rt * 0.34, pts = [];
    const yEn = d => q.H + (d - q.cruza) * tg + Math.max(0, d - 8) * Math.max(0, d - 8) * 0.12;
    for (let j = 0; j <= 6; j++) { const f = j / 6, d = lerp(rt * 0.45, q.fin, f), a = q.a + 7 * Math.sin(f * 3), [x, z] = pol(a, d); pts.push({ x, y: yEn(d), z, r: ra * (1 - 0.8 * f) + 0.05, w: f > 0.7 ? 0.12 : 0 }); }
    rama(T, pts, fino ? 8 : 6, tinte);
    const e = pts[6], m = pts[5];
    penacho(T, r, e.x, e.y + 0.7, e.z, 2.1, 1.3, fino ? 12 : 6, 1.15, mos, verde, [e.x * 0.7, e.y - 2, e.z * 0.7], 0.45);
    penacho(T, r, m.x, m.y + 1.2, m.z, 1.5, 1.0, fino ? 7 : 4, 1.0, mos, verde, [m.x, m.y - 2, m.z], 0.4);
    const aC = q.a + 7 * Math.sin((q.cruza - rt * 0.45) / (q.fin - rt * 0.45) * 3), rC = ra * (1 - 0.8 * (q.cruza - rt * 0.45) / (q.fin - rt * 0.45)) + 0.05;
    const [xc, zc] = pol(aC, q.cruza), [xk, zk] = pol(aC, q.cruza + 0.75 / tg);
    T.chocaCil(xk, zk, rC + 0.3, q.H - 0.3, q.H + 1.9, 7);
    T.cil('madera', xc, q.H + 0.03, zc, rC * 1.5, rC * 1.5, 0.08, 10, { col: CUERDA });
    return { rama: pts, yEn };
  }
  return {};
}

// ── Piezas de carpintería ───────────────────────────────────────────────────────────────────
/** Duela: tablas a lo largo de X que cubren el polígono convexo `pts` a la altura y; `hueco`: radio de un pozo en el origen. */
function duela(T, pts, y, hueco = 0) {
  const r = T.azar, ancho = 0.19, junta = 0.012, g = 0.045;
  let z0 = 1e9, z1 = -1e9; for (const [, z] of pts) { z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
  const corte = z => {                                           // tramo [x0, x1] del polígono a la altura z
    let a = 1e9, b = -1e9;
    for (let k = 0; k < pts.length; k++) { const [xa, za] = pts[k], [xb, zb] = pts[(k + 1) % pts.length]; if ((za - z) * (zb - z) > 0 || za === zb) continue; const x = xa + (xb - xa) * (z - za) / (zb - za); a = Math.min(a, x); b = Math.max(b, x); }
    return [a, b];
  };
  // fondo: una lámina bajo las tablas (oscura por arriba: la sombra de las juntas; madera por abajo)
  const C = T.cubo('madera'), K = T.M, lam = (P4, ny, col) => { const q = P4.map(([x, z]) => T._emite(C, K, x, y - g, z, 0, ny, 0, x, z, col)); if (ny > 0) C.i.push(q[0], q[1], q[2], q[0], q[2], q[3]); else C.i.push(q[0], q[2], q[1], q[0], q[3], q[2]); };
  const dos = P4 => { const a = P4[1][0] - P4[0][0], b = P4[1][1] - P4[0][1], c = P4[2][0] - P4[0][0], d = P4[2][1] - P4[0][1]; if (b * c - a * d < 0) P4 = [P4[0], P4[3], P4[2], P4[1]]; lam(P4, 1, [0.1, 0.085, 0.07]); lam(P4, -1, tabla(0.8)); };
  if (hueco) for (let k = 0; k < pts.length; k++) for (let j = 0; j < 3; j++) {
    const [xa, za] = pts[k], [xb, zb] = pts[(k + 1) % pts.length], p0 = [lerp(xa, xb, j / 3), lerp(za, zb, j / 3)], p1 = [lerp(xa, xb, (j + 1) / 3), lerp(za, zb, (j + 1) / 3)], l0 = hueco / Math.hypot(...p0), l1 = hueco / Math.hypot(...p1);
    dos([p0, p1, [p1[0] * l1, p1[1] * l1], [p0[0] * l0, p0[1] * l0]]);
  } else dos(pts);
  const n = Math.round((z1 - z0) / ancho), w = (z1 - z0) / n;
  for (let k = 0; k < n; k++) {
    const za = z0 + k * w + 1e-4, zb = z0 + (k + 1) * w - 1e-4, [a0, a1] = corte(za), [b0, b1] = corte(zb);
    if (a0 > a1 || b0 > b1) continue;
    const col = 0.8 + r() * 0.28, tono = [col * 0.97, col * (0.87 + r() * 0.05), col * (0.76 + r() * 0.07)];
    const tabla = (xa0, xa1, xb0, xb1) => {
      if (xa1 - xa0 < 0.02 && xb1 - xb0 < 0.02) return;
      T.prisma('madera', [[xa0, za + junta / 2], [xa1, za + junta / 2], [xb1, zb - junta / 2], [xb0, zb - junta / 2]], y - g, y, { col: tono, soloArriba: true });
      T.chocaPoli([[xa0, za - 0.001], [xa1, za - 0.001], [xb1, zb + 0.001], [xb0, zb + 0.001]], y);
    };
    const ha = hueco > Math.abs(za) ? Math.sqrt(hueco * hueco - za * za) : 0, hb = hueco > Math.abs(zb) ? Math.sqrt(hueco * hueco - zb * zb) : 0;
    if (ha > 0 || hb > 0) { tabla(a0, -ha, b0, -hb); tabla(ha, a1, hb, b1); } else tabla(a0, a1, b0, b1);
  }
}
/** Amarre: vueltas de cuerda alrededor de un poste, entre y e y + alto. */
function amarre(T, x, y, z, r, alto = 0.16) { const n = T.fino ? Math.round(alto / 0.026) : 1, h = alto / n; for (let k = 0; k < n; k++) { T.cil('madera', x, y + h * (k + 0.25), z, r + 0.012, r + 0.004, h / 2, 9, { col: CUERDA, aro: true }); T.cil('madera', x, y + h * (k + 0.75), z, r + 0.004, r + 0.012, h / 2, 9, { col: CUERDA, aro: true }); } }
/** Cincho de hierro con sus pernos, alrededor del tronco. */
function cincho(T, y, r) { T.cil('madera', 0, y, 0, r + 0.02, r + 0.02, 0.15, 28, { col: HIERRO, aro: true }); if (T.fino) for (let k = 0; k < 16; k++) { const a = k / 16 * TAU; T.bola('madera', Math.cos(a) * (r + 0.025), y + (k % 2 ? 0.035 : -0.035), Math.sin(a) * (r + 0.025), 0.022, HIERRO); } }
/** Red de cuerda para recostarse sobre el vacío: tres esquinas [x, z] con marco de madera, tensada con un poco de comba. */
function redVacio(T, A, B, C, y) {
  const P = (u, v) => { const w = 1 - u - v; return V(A[0] * w + B[0] * u + C[0] * v, y - 27 * u * v * w * 0.20, A[1] * w + B[1] * u + C[1] * v); }, n = T.fino ? 13 : 7, m = T.fino ? 5 : 2;
  for (const [p, q] of [[B, C], [A, B], [A, C]]) { T.tubo('madera', V(p[0], y - 0.03, p[1]), V(q[0], y - 0.03, q[1]), 0.075, 0.075, 10, { col: TECA }); T.tubo('madera', V(p[0], y + 0.05, p[1]), V(q[0], y + 0.05, q[1]), 0.018, 0.018, 5, { col: CUERDA }); }
  for (let k = 1; k < n; k++) { const f = k / n; for (const g of [t => P(f * 1, t * (1 - f)), t => P(t * (1 - f), f), t => P(f * t, f * (1 - t))]) for (let j = 0; j < m; j++) T.tubo('madera', g(j / m), g((j + 1) / m), 0.0085, 0.0085, 3, { col: CUERDA }); }
  for (let j = 0; j < 4; j++) for (let i = 0; i + j < 4; i++) { const a = P(i / 4, j / 4), b = P((i + 1) / 4, j / 4), c = P(i / 4, (j + 1) / 4); T._tri(a, b, c); if (i + j < 3) T._tri(b, P((i + 1) / 4, (j + 1) / 4), c); }
  T.chocaPared(B[0], B[1], C[0], C[1], y - 0.4, y + 1.5);
  const o = P(0.36, 0.36), gi = Math.atan2(C[0] - A[0] + B[0] - A[0], -(C[1] - A[1] + B[1] - A[1])) / RAD;
  T.en(o.x, 0, o.z, gi, () => { T.cojin('tela', -0.32, y - 0.10, 0.62, 0.62, 0.2, 0.44, { r: 0.09, rx: -0.35, ry: 0.2, col: T.casa.acento, infla: 0.05, mullido: true }); T.cojin('tela', 0.40, y - 0.11, 0.55, 0.56, 0.18, 0.42, { r: 0.08, rx: -0.3, ry: -0.25, col: BLANCO, infla: 0.05, mullido: true }); T.asiento(-0.05, y - 0.02, 0.15, 0, 'hamaca'); });
}
/** Columpio para dos: tabla gruesa, cojín y cuatro cuerdas a la viga. Mira hacia −Z. */
function columpio(T, yViga) {
  T.caja('madera', 0, 0.50, 0, 1.35, 0.055, 0.52, { col: CLARA }); T.cojin('tela', 0, 0.565, 0, 1.24, 0.08, 0.47, { r: 0.035, col: BLANCO, infla: 0.015 });
  T.caja('madera', 0, 0.98, 0.27, 1.35, 0.09, 0.03, { col: CLARA }); T.caja('madera', 0, 0.80, 0.27, 1.35, 0.09, 0.03, { col: CLARA });
  for (const s of [-1, 1]) { const N = V(s * 0.60, 1.42, 0.02); for (const z of [-0.22, 0.24]) T.tubo('madera', V(s * 0.63, 0.48, z), N, 0.012, 0.012, 5, { col: CUERDA }); T.tubo('madera', N, V(s * 0.58, yViga, 0.02), 0.015, 0.015, 6, { col: CUERDA }); T.bola('madera', N.x, N.y, N.z, 0.034, CUERDA); T.asiento(s * 0.30, 0.62, -0.04, 0, 'banco'); }
  T.cojin('tela', -0.44, 0.79, 0.12, 0.42, 0.4, 0.14, { r: 0.065, rx: 0.25, ry: 0.2, col: T.casa.acento, mullido: false });
}
/** Brasero de hierro sobre tres patas, con leños y fuego; alrededor, nada que se queme. */
function brasero(T) {
  T.cil('piedra', 0, 0.02, 0, 0.52, 0.52, 0.04, 20, { tapa: 1 }); for (let k = 0; k < 3; k++) { const a = k * TAU / 3; T.tubo('madera', V(Math.cos(a) * 0.30, 0.03, Math.sin(a) * 0.30), V(Math.cos(a) * 0.22, 0.40, Math.sin(a) * 0.22), 0.016, 0.016, 5, { col: HIERRO }); }
  T.cil('madera', 0, 0.40, 0, 0.36, 0.17, 0.20, 20, { col: HIERRO }); T.cil('madera', 0, 0.45, 0, 0.31, 0.31, 0.01, 18, { col: [0.05, 0.045, 0.04], tapa: 1 }); T.cil('madera', 0, 0.505, 0, 0.385, 0.36, 0.02, 20, { col: HIERRO });
  for (let k = 0; k < 5; k++) { const a = k * TAU / 5 + 0.3; T.tubo('madera', V(Math.cos(a) * 0.25, 0.47, Math.sin(a) * 0.25), V(-Math.cos(a) * 0.04, 0.66, -Math.sin(a) * 0.04), 0.038, 0.030, 7, { col: k % 2 ? OSCURA : NOGAL }); }
  T.cruz('fuego', 0, 0.48, 0, 0.42, 0.52, 3); T.brillo(0, 0.72, 0, 2.0, 0, 2.8, 1.7); T.chocaCil(0, 0, 0.42, 0, 1.0, 8);
}
/** Campanillas de bambú que cuelgan del alero. */
function campanillas(T, x, y, z) {
  T.tubo('madera', V(x, y, z), V(x, y - 0.22, z), 0.004, 0.004, 3, { col: CUERDA }); T.cil('madera', x, y - 0.23, z, 0.075, 0.075, 0.018, 12, { col: NOGAL, tapa: 3 });
  for (let k = 0; k < 6; k++) { const a = k / 6 * TAU, px = x + Math.cos(a) * 0.055, pz = z + Math.sin(a) * 0.055, l = 0.2 + ((k * 5) % 6) * 0.035; T.tubo('madera', V(px, y - 0.24, pz), V(px, y - 0.3, pz), 0.002, 0.002, 3, { col: CUERDA }); T.tubo('madera', V(px, y - 0.3, pz), V(px, y - 0.3 - l, pz), 0.0105, 0.0105, 7, { col: CLARA }); }
  T.tubo('madera', V(x, y - 0.24, z), V(x, y - 0.62, z), 0.002, 0.002, 3, { col: CUERDA }); T.cil('madera', x, y - 0.40, z, 0.028, 0.028, 0.012, 8, { col: OSCURA, tapa: 3 }); T.caja('madera', x, y - 0.67, z, 0.045, 0.10, 0.006, { col: NOGAL });
}
/** Barandal de (x1, z1) a (x2, z2) a la altura del piso y: pasamanos redondo, balaustres y cuerdas; con su muro de colisión. */
function baranda(T, x1, z1, x2, z2, y, o = {}) {
  const L = Math.hypot(x2 - x1, z2 - z1); if (L < 0.15) return;
  const n = Math.max(1, Math.round(L / 1.45)), alto = o.alto ?? 1.05;
  for (let k = o.sinA ? 1 : 0; k <= n - (o.sinB ? 1 : 0); k++) { const f = k / n, x = lerp(x1, x2, f), z = lerp(z1, z2, f); T.tubo('madera', V(x, y - 0.1, z), V(x, y + alto, z), 0.035, 0.03, 5, { col: TECA }); }
  T.tubo('madera', V(x1, y + alto, z1), V(x2, y + alto, z2), 0.042, 0.042, 6, { col: CLARA });
  if (o.red && T.fino) {                                             // red de cuerda en rombos, atada a dos relingas
    const a = 0.09, b = alto - 0.09, H = b - a, paso = H / 5, P = (t, h) => V(lerp(x1, x2, t / L), y + h, lerp(z1, z2, t / L));
    for (const h of [a, b]) T.tubo('madera', P(0, h), P(L, h), 0.013, 0.013, 4, { col: CUERDA });
    for (const s of [1, -1]) for (let t = -H; t < L; t += paso) { const t0 = Math.max(0, t), t1 = Math.min(L, t + H); if (t1 - t0 < 0.03) continue; const h = q => s > 0 ? a + (q - t) : b - (q - t); T.tubo('madera', P(t0, h(t0)), P(t1, h(t1)), 0.0055, 0.0055, 3, { col: CUERDA }); }
  } else for (const h of T.fino ? [0.27, 0.53, 0.79] : [0.35, 0.7]) T.tubo('madera', V(x1, y + h, z1), V(x2, y + h, z2), 0.012, 0.012, 3, { col: CUERDA });
  if (!o.sinChoque) T.chocaPared(x1, z1, x2, z2, y - 0.15, y + 1.7);
}
/** Cortina de lino recogida en un poste: cuelga plegada de la viga, se ciñe con una cuerda y cae. `lado` = ±1: hacia qué lado de la viga se abre. */
function cortina(T, x, z, y, lado) {
  const l = Math.hypot(x, z), rx = x / l, rz = z / l, tx = -rz * lado, tz = rx * lado, nu = T.fino ? 5 : 3;
  const ancho = v => v > 0.6 ? lerp(0.05, 0.66, (v - 0.6) / 0.4) : lerp(0.16, 0.05, v / 0.6);   // filas en v = 0, 1/3, 2/3 (el lazo) y 1
  T.sup('tela', nu, 3, (u, v) => {
    const w = ancho(v), d = 0.07 + u * w, pl = 0.045 * Math.sin(u * Math.PI * 3.5) * Math.min(1, w * 3), dentro = 0.15 + pl;
    return [x - rx * dentro + tx * d, y + 0.1 + v * 2.26, z - rz * dentro + tz * d];
  }, { centro: [x * 2, y + 1, z * 2], su: 1.2, sv: 2.2, col: (u, v) => { const k = 0.9 + 0.1 * Math.cos(u * Math.PI * 3.5); return [BLANCO[0] * k, BLANCO[1] * k, BLANCO[2] * k]; } });
  T.tubo('madera', V(x - rx * 0.13 + tx * 0.02, y + 1.27, z - rz * 0.13 + tz * 0.02), V(x - rx * 0.13 + tx * 0.2, y + 1.27, z - rz * 0.13 + tz * 0.2), 0.02, 0.02, 4, { col: CUERDA });
}

/** Techo: postes, anillo, cabrios y cubierta de palma (una o dos aguas en pagoda) o de teja de madera. */
function techo(T, H, o) {
  const { R, rc, tipo } = o, r = T.azar, seg = T.fino ? 36 : 20, re = R + 0.9, yE = H + 2.22, yA = H + (tipo === 'palapa' ? 6.3 : 6.0);
  const post = k => pol((k + 0.5) * 45, R - 0.22);
  for (let k = 0; k < LADOS; k++) { const [x, z] = post(k), [x2, z2] = post(k + 1); T.tubo('madera', V(x, H - 0.05, z), V(x, H + 2.5, z), 0.105, 0.09, 10, { col: TECA }); T.viga('madera', V(x, H + 2.46, z), V(x2, H + 2.46, z2), 0.12, 0.16, { col: NOGAL, mas: 0.1 }); T.chocaCil(x, z, 0.12, H, H + 2, 6); }
  /** Un agua de palma de (rB, yB) en el alero a (rT, yT) arriba, con fleco irregular. */
  const agua = (rB, yB, rT, yT) => {
    const largo = Math.hypot(rB - rT, yT - yB), rm = (rB + rT) / 2;
    T.sup('paja', seg, 4, (u, v, i) => {
      const a = u * TAU, fleco = v === 0 ? (i % 2 ? 0.11 : -0.03) + r() * 0.05 : 0, rr = lerp(rB, rT, v) + fleco, y = yB + (yT - yB) * Math.pow(v, 1.22) - fleco * 1.2;
      return [Math.cos(a) * rr, y, Math.sin(a) * rr];
    }, { centro: [0, yB - 3, 0], uv: (u, v) => [u * TAU * rm, v * largo], col: (u, v) => { const k = (v < 0.01 ? 0.62 : 0.9 + r() * 0.18); return [k, k * 0.98, k * 0.94]; } });
    T.sup('paja', seg, 1, (u, v, i) => { const a = u * TAU, rr = lerp(rB, rB - 0.34, v) + (v === 0 ? (i % 2 ? 0.11 : -0.03) : 0); return [Math.cos(a) * rr, yB - 0.13 + v * 0.05 - (v === 0 ? 0.02 : 0), Math.sin(a) * rr]; }, { centro: [0, yB + 3, 0], uv: (u, v) => [u * TAU * rB, v * 0.3], col: [0.5, 0.45, 0.38] });
  };
  const cabrios = (rB, yB, rT, yT, n, grosor = 0.1) => { for (let k = 0; k < n; k++) { const a = (k + 0.5) * 360 / n, [x, z] = pol(a, rB), [x2, z2] = pol(a, rT); T.viga('madera', V(x, yB, z), V(x2, yT, z2), grosor * 0.7, grosor, { col: k % 2 ? TECA : NOGAL }); } };
  if (tipo === 'palapa') {
    agua(re, yE, rc + 0.12, yA);
    cabrios(R - 0.2, H + 2.42, rc + 0.06, yA - 0.42, T.fino ? 16 : 8);
  } else if (tipo === 'pagoda') {
    const r1 = 3.0, y1 = H + 4.3;
    agua(re, yE, r1, y1); agua(3.95, H + 4.62, rc + 0.12, yA + 0.5);
    cabrios(R - 0.2, H + 2.42, r1 + 0.05, y1 - 0.2, T.fino ? 16 : 8); cabrios(3.75, H + 4.56, rc + 0.06, yA + 0.12, 8, 0.08);
    for (let k = 0; k < 8; k++) { const [x, z] = pol(k * 45, 3.1), [x2, z2] = pol(k * 45 + 45, 3.1), [x3, z3] = pol(k * 45, 3.7), [x4, z4] = pol(k * 45 + 45, 3.7); T.viga('madera', V(x, y1 - 0.14, z), V(x2, y1 - 0.14, z2), 0.1, 0.12, { col: NOGAL, mas: 0.08 }); T.viga('madera', V(x3, H + 4.5, z3), V(x4, H + 4.5, z4), 0.09, 0.1, { col: NOGAL, mas: 0.08 }); T.tubo('madera', V(x, y1 - 0.1, z), V(x3, H + 4.5, z3), 0.045, 0.04, 6, { col: TECA }); }
    for (let k = 0; k < 4; k++) { const [x, z] = pol(k * 90 + 45, rc), [x2, z2] = pol(k * 90 + 45, 3.05); T.viga('madera', V(x, H + 3.3, z), V(x2, y1 - 0.2, z2), 0.08, 0.1, { col: TECA }); }
  } else {                                                       // teja de madera: ocho paños con hiladas traslapadas
    const m = 10, yB = H + 2.3, rB = (R + 0.75), yT = H + 5.7, rT = rc + 0.25, C = T.cubo('madera'), K = T.M;
    for (let k = 0; k < LADOS; k++) for (let j = 0; j < m; j++) {
      const f0 = j / m, f1 = (j + 1) / m, a0 = (k - 0.5) * 45, a1 = (k + 0.5) * 45, tono = 0.5 + r() * 0.22 + (j % 2) * 0.06, col = [tono * 1.02, tono * 0.98, tono * 0.96];
      const ra = lerp(rB, rT, f0) + 0.05, rb = lerp(rB, rT, f1), ya = lerp(yB, yT, f0) + 0.035 - (j === 0 ? 0.06 : 0), yb = lerp(yB, yT, f1);
      const P = [pol(a0, ra), pol(a1, ra), pol(a1, rb), pol(a0, rb)], [nx, nz] = pol(k * 45, 1), ny = (rB - rT) / (yT - yB), q = [];
      P.forEach(([x, z], i) => q.push(T._emite(C, K, x, i < 2 ? ya : yb, z, nx, ny, nz, (i < 2 ? f0 : f1) * 6 + k * 0.7, (i === 0 || i === 3 ? 0 : 1) * (i < 2 ? ra : rb) * 0.76 + j * 0.31, col)));
      C.i.push(q[0], q[2], q[1], q[0], q[3], q[2]);
    }
    for (let k = 0; k < LADOS; k++) {                               // forro de tabla por debajo
      const a0 = (k - 0.5) * 45, a1 = (k + 0.5) * 45, [nx, nz] = pol(k * 45, -1), ny = -(rB - rT) / (yT - yB), P = [[...pol(a0, rB), yB - 0.07], [...pol(a1, rB), yB - 0.07], [...pol(a1, rT), yT - 0.07], [...pol(a0, rT), yT - 0.07]];
      const q = P.map(([x, z, yy], i) => T._emite(C, K, x, yy, z, nx, ny, nz, (i < 2 ? 0 : 5.2), (i === 0 || i === 3 ? -1 : 1) * (i < 2 ? rB : rT) * 0.4, tabla(0.78)));
      C.i.push(q[0], q[1], q[2], q[0], q[2], q[3]);
    }
    for (let k = 0; k < LADOS; k++) { const [x, z] = pol((k + 0.5) * 45, rB + 0.04), [x2, z2] = pol((k + 0.5) * 45, rT); T.viga('madera', V(x, yB + 0.02, z), V(x2, yT + 0.06, z2), 0.16, 0.07, { col: NOGAL }); }   // limatesas
    cabrios(R - 0.2, H + 2.42, rT + 0.02, yT - 0.32, T.fino ? 16 : 8);
    T.cil('madera', 0, yT + 0.12, 0, rc + 0.2, rc + 0.42, 0.3, 12, { col: NOGAL });
  }
  T.cil('madera', 0, yA + (tipo === 'pagoda' ? 0.55 : tipo === 'palapa' ? 0.05 : -0.2), 0, rc + 0.16, rc + 0.2, 0.34, 14, { col: CUERDA });   // el cuello: cuerda enrollada al tronco
}

/**
 * Escalera de caracol en torno al eje del marco actual: sube girando hasta un descanso centrado en `aFin` a la altura y1.
 * o: { rIn, rOut, y1, aFin, aIni, s (1 = sube en el sentido del reloj), medio (medio ángulo del descanso), rDesc, salida: 'fuera' | 'puente', rTronco(y) }
 */
function caracol(T, o) {
  const { rIn, rOut, y1, aFin, s = 1, medio = 20, rDesc, rTronco } = o, rm = (rIn + rOut) / 2;
  const [xi, zi] = pol(o.aIni, rm), y0 = T.suelo(xi, zi) - 0.02, n = Math.max(6, Math.round((y1 - y0) / 0.182)), dy = (y1 - y0) / n;
  const base = (((s * (aFin - o.aIni) - medio) % 360) + 360) % 360, total = base + 360 * Math.max(0, Math.round((n * 22.5 - base) / 360)), dA = total / n;
  const A = j => o.aIni + s * j * dA, yR = j => Math.min(y1, y0 + (j + 0.5) * dy - 0.03);
  for (let i = 1; i <= n; i++) {
    const a0 = A(i - 1) - s * 1.6, a1 = A(i), y = y0 + i * dy, tono = 0.9 + T.azar() * 0.2;
    T.prisma('madera', [pol(a0, rIn), pol(a0, rOut), pol(a1, rOut), pol(a1, rIn)], y - 0.055, y, { col: tabla(tono), veta: 90 - (a0 + a1) / 2 });
    // piso y muro exterior de colisión: una rampa continua unos centímetros bajo los peldaños
    const [ax, az] = pol(A(i - 1), rIn - 0.2), [bx, bz] = pol(A(i - 1), rOut + 0.06), [cx, cz] = pol(A(i), rOut + 0.06), [dx, dz] = pol(A(i), rIn - 0.2);
    T.chocaCuad(V(ax, yR(i - 1), az), V(bx, yR(i - 1), bz), V(cx, yR(i), cz), V(dx, yR(i), dz));
    T.chocaCuad(V(bx, yR(i - 1) - 0.3, bz), V(cx, yR(i) - 0.3, cz), V(cx, yR(i) + 1.75, cz), V(bx, yR(i - 1) + 1.75, bz));
    if (i % 2 === 0) {                                             // zancas, poste, pasamanos y cuerda cada dos peldaños
      const j = i - 2, pA = (rr, dyy) => { const [x, z] = pol(A(j), rr); return V(x, y0 + (j + 0.5) * dy + dyy, z); }, pB = (rr, dyy) => { const [x, z] = pol(A(i), rr); return V(x, y0 + (i + 0.5) * dy + dyy, z); };
      T.viga('madera', pA(rOut - 0.04, -0.2), pB(rOut - 0.04, -0.2), 0.055, 0.2, { col: NOGAL, mas: 0.04 });
      T.tubo('madera', pB(rOut - 0.05, -0.2), pB(rOut - 0.05, 0.95), 0.028, 0.024, 5, { col: TECA });
      if (i > 2) { T.tubo('madera', pA(rOut - 0.05, 0.95), pB(rOut - 0.05, 0.95), 0.036, 0.036, 5, { col: CLARA }); T.tubo('madera', pA(rOut - 0.05, 0.45), pB(rOut - 0.05, 0.45), 0.012, 0.012, 3, { col: CUERDA }); }
      if (i % 4 === 0 && rTronco) { const [x, z] = pol(A(i - 0.5), rTronco(y) - 0.05), [x2, z2] = pol(A(i - 0.5), rIn + 0.35); T.viga('madera', V(x, y - 0.62, z), V(x2, y - 0.06, z2), 0.07, 0.09, { col: NOGAL }); }
      if (i % 8 === 4 && i < n - 2) { const p = pB(rOut - 0.05, 0.95); T.linterna(p.x, p.y + 0.03, p.z, { tam: 0.13, piso: y0 + (i + 0.5) * dy, radio: 1.3, fuerza: 0.8 }); }
    }
  }
  { const [ax, az] = pol(A(0) - s * dA, rIn - 0.2), [bx, bz] = pol(A(0) - s * dA, rOut + 0.06), [cx, cz] = pol(A(0), rOut + 0.06), [dx, dz] = pol(A(0), rIn - 0.2); T.chocaCuad(V(ax, y0 - dy * 0.6, az), V(bx, y0 - dy * 0.6, bz), V(cx, yR(0), cz), V(dx, yR(0), dz)); }
  { const [x, z] = pol(A(0), rOut - 0.05); T.tubo('madera', V(x, y0 - 0.3, z), V(x, y0 + 1.15, z), 0.06, 0.05, 8, { col: TECA }); T.linterna(x, y0 + 1.18, z, { tam: 0.17, piso: T.suelo(x, z) }); const p2 = pol(A(2), rOut - 0.05); T.tubo('madera', V(x, y0 + 1.05, z), V(p2[0], y0 + 2.5 * dy + 0.95, p2[1]), 0.036, 0.036, 5, { col: CLARA }); }
  // Descanso: un sector a nivel, en cuatro tramos
  const b0 = aFin - s * medio, b1 = aFin + s * medio, rI = rIn - 0.05;
  for (let k = 0; k < 4; k++) { const a = lerp(b0, b1, k / 4) - (k ? 0 : s * 1.2), b = lerp(b0, b1, (k + 1) / 4), P = [pol(a, rI), pol(a, rDesc), pol(b, rDesc), pol(b, rI)]; T.prisma('madera', P, y1 - 0.06, y1 + 0.012, { col: tabla(0.98), veta: 90 - (a + b) / 2 }); T.chocaPoli(P, y1); }
  const fin = (rr0, rr1) => { const [x, z] = pol(b1, rr0), [x2, z2] = pol(b1, rr1); baranda(T, x, z, x2, z2, y1); };
  if (o.salida === 'puente') {
    const boca = Math.asin(0.66 / rDesc) / RAD;                    // el puente sale por el centro del arco exterior
    fin(rI + 0.05, rDesc - 0.04);
    { const [x, z] = pol(b0, rOut + 0.04), [x2, z2] = pol(b0, rDesc - 0.04); baranda(T, x, z, x2, z2, y1); }
    for (const [a, b] of [[b0, aFin - s * boca], [aFin + s * boca, b1]]) for (let k = 0; k < 2; k++) { const [x, z] = pol(lerp(a, b, k / 2), rDesc - 0.04), [x2, z2] = pol(lerp(a, b, (k + 1) / 2), rDesc - 0.04); baranda(T, x, z, x2, z2, y1); }
    for (const a of [b0 + s * 6, b1 - s * 6]) { const [x, z] = pol(a, rTronco(y1 - 0.9) - 0.05), [x2, z2] = pol(a, rDesc - 0.3); T.viga('madera', V(x, y1 - 0.95, z), V(x2, y1 - 0.1, z2), 0.1, 0.12, { col: NOGAL }); }
  } else fin(rI + 0.05, rDesc - 0.35);
  const [px, pz] = pol(o.aIni - s * 24, rm + 0.5), ruta = [T.pt(px, T.suelo(px, pz), pz)];
  for (let j = 0; j <= n; j++) { const [x, z] = pol(A(j), rm); ruta.push(T.pt(x, y0 + j * dy, z)); }
  { const [x, z] = pol(aFin, o.salida === 'puente' ? rDesc - 0.5 : rm); ruta.push(T.pt(x, y1, z)); }
  return { pie: [px, pz], y0, n, dA, total, A, ruta };
}

/** Puente colgante de A a B (puntos del marco actual): tablas, cables, pasamanos de cuerda con tirantes; con su piso y muros de colisión. */
function puente(T, A, B, o = {}) {
  const ancho = o.ancho ?? 1.12, L = A.distanceTo(B), comba = o.comba ?? Math.min(1.15, L * 0.042), n = Math.max(6, Math.round(L / 0.31)), r = T.azar;
  const dh = V(B.x - A.x, 0, B.z - A.z).normalize(), lado = V(-dh.z, 0, dh.x);
  const P = f => A.clone().lerp(B, f).addScaledVector(Y, -comba * 4 * f * (1 - f));
  const borde = (f, s, dy = 0, mas = 0) => P(f).addScaledVector(lado, s * (ancho / 2 + mas)).addScaledVector(Y, dy);
  for (let i = 0; i < n; i++) {
    const f = (i + 0.5) / n, p = P(f), tg = P(f + 0.01).sub(P(f - 0.01)).normalize(), arriba = V().crossVectors(lado, tg).normalize(), tono = 0.82 + r() * 0.3;
    if (arriba.y < 0) arriba.negate();
    T.viga('madera', p.clone().addScaledVector(lado, -ancho / 2), p.clone().addScaledVector(lado, ancho / 2), 0.26, 0.04, { arriba, col: tabla(tono) });
  }
  const m = Math.max(4, Math.round(L / 1.35));
  for (let j = 0; j < m; j++) {
    const f0 = j / m, f1 = (j + 1) / m;
    for (const s of [-1, 1]) {
      T.tubo('madera', borde(f0, s, -0.05, -0.05), borde(f1, s, -0.05, -0.05), 0.024, 0.024, 4, { col: CUERDA });
      T.tubo('madera', borde(f0, s, 1.05, 0.03), borde(f1, s, 1.05, 0.03), 0.021, 0.021, 4, { col: CUERDA });
      T.tubo('madera', borde(f0, s, 0.54, 0.03), borde(f1, s, 0.54, 0.03), 0.012, 0.012, 3, { col: CUERDA });
      T.tubo('madera', borde(f0, s, j % 2 ? 0 : 1.05, 0.03), borde(f1, s, j % 2 ? 1.05 : 0, 0.03), 0.009, 0.009, 3, { col: CUERDA });       // tirantes en zigzag
      T.chocaCuad(borde(f0, s, -0.3, 0.04), borde(f1, s, -0.3, 0.04), borde(f1, s, 1.75, 0.04), borde(f0, s, 1.75, 0.04));
    }
    T.chocaCuad(borde(f0, -1, -0.025, 0.06), borde(f0, 1, -0.025, 0.06), borde(f1, 1, -0.025, 0.06), borde(f1, -1, -0.025, 0.06));
  }
  return { L, lado, dh };
}

/** Tramo recto de escalera de A (abajo) a B (arriba): peldaños, zancas, pasamanos a los dos lados y su rampa de colisión. */
function tramo(T, A, B, ancho) {
  const n = Math.max(3, Math.round((B.y - A.y) / 0.184)), dh = V(B.x - A.x, 0, B.z - A.z), lado = V(-dh.z, 0, dh.x).normalize();
  const P = (f, s = 0, dy = 0) => A.clone().lerp(B, f).addScaledVector(lado, s * ancho / 2).addScaledVector(Y, dy);
  for (let i = 1; i < n; i++) { const p = P((i - 0.5) / n); p.y = A.y + i * (B.y - A.y) / n - 0.022; const tono = 0.9 + T.azar() * 0.2; T.viga('madera', p.clone().addScaledVector(lado, -ancho / 2), p.clone().addScaledVector(lado, ancho / 2), 0.29, 0.045, { col: tabla(tono) }); }
  for (const s of [-1, 1]) {
    T.viga('madera', P(0, s * 0.97, -0.16), P(1, s * 0.97, -0.16), 0.055, 0.24, { col: NOGAL });
    for (const f of [0.02, 0.5, 0.98]) T.tubo('madera', P(f, s * 0.97, -0.1), P(f, s * 0.97, 1.0), 0.028, 0.024, 5, { col: TECA });
    T.tubo('madera', P(0, s * 0.97, 1.0), P(1, s * 0.97, 1.0), 0.036, 0.036, 5, { col: CLARA });
    T.tubo('madera', P(0, s * 0.97, 0.5), P(1, s * 0.97, 0.5), 0.012, 0.012, 3, { col: CUERDA });
    T.chocaCuad(P(0, s * 1.04, -0.3), P(1, s * 1.04, -0.3), P(1, s * 1.04, 1.75), P(0, s * 1.04, 1.75));
  }
  T.chocaCuad(P(-0.02, -1.1, -0.035), P(-0.02, 1.1, -0.035), P(1.0, 1.1, -0.035), P(1.0, -1.1, -0.035));
}

// ── Muebles (el frente de cada mueble es −Z de su marco; y = 0 es el piso) ────────────────
/** Cama doble: tarima de teca, colchón, edredón, almohadas, pie de cama del color de la casa y mosquitero de gasa colgado del techo. */
function cama(T, acento, yTecho) {
  T.caja('madera', 0, 0.07, 0, 1.76, 0.14, 1.9, { col: OSCURA });
  T.caja('madera', 0, 0.22, -0.02, 2.18, 0.16, 2.2, { col: TECA });
  T.caja('madera', 0, 0.76, 1.16, 2.24, 1.3, 0.07, { col: NOGAL });                                 // cabecera de duelas
  for (let k = 0; k < 9; k++) T.caja('madera', (k - 4) * 0.243, 0.86, 1.115, 0.225, 1.02, 0.028, { col: tabla(0.9 + (k * 37 % 7) * 0.035) });
  T.caja('madera', 0, 1.43, 1.15, 2.3, 0.05, 0.13, { col: CLARA });
  T.cojin('tela', 0, 0.43, 0, 2.0, 0.26, 2.0, { r: 0.05, col: BLANCO, plano: true });               // colchón; la ropa de cama es la del catálogo
  if (T.fino) { T.conj('cama_ropa', 0, 0, 0); T.conj('cama_detalle', 0, 0, 0); }
  else { T.cojin('tela', 0, 0.6, -0.2, 2.06, 0.08, 1.6, { r: 0.035, col: LINO, plano: true }); for (const s of [-1, 1]) T.cojin('tela', s * 0.47, 0.76, 0.78, 0.78, 0.17, 0.46, { r: 0.08, rx: -1.0, col: BLANCO }); }
  for (const s of [-1, 1]) T.asiento(s * 0.48, 0.66, 0.22, 0, 'cama');
  // mosquitero: aro, campana de gasa abierta a los pies y cuerda al techo
  const ya = 2.86, seg = T.fino ? 16 : 10;
  T.cil('madera', 0, ya, 0, 0.42, 0.42, 0.03, 12, { col: CLARA });
  T.sup('gasa', seg, 4, (u, v) => { const th = lerp(0.42, TAU - 0.42, u), sn = Math.sin(th), cs = Math.cos(th), f = 1 - Math.pow(1 - v, 2.3), bx = 1.22 * Math.sign(sn) * Math.sqrt(Math.abs(sn)), bz = (cs < 0 ? -1.05 : -1.3) * Math.sign(cs) * Math.sqrt(Math.abs(cs)); return [lerp(0.42 * sn, bx, f), lerp(ya, 0.3, v), lerp(-0.42 * cs, bz, f)]; }, { centro: [0, 1.2, 0], su: 6, sv: 2.4, col: BLANCO });
  T.sup('gasa', 8, 1, (u, v) => [0.42 * (1 - v) * Math.sin(u * TAU), ya + v * 0.42, -0.42 * (1 - v) * Math.cos(u * TAU)], { centro: [0, ya - 1, 0], col: BLANCO });
  T.tubo('madera', V(0, ya + 0.42, 0), V(0, yTecho, 0), 0.008, 0.008, 3, { col: CUERDA });
  T.chocaCaja(0, 0, 2.2, 2.3, 0, 0, 1.15);
}
/** Sofá de tres plazas: base de teca, asientos y respaldos mullidos, brazos y cojines sueltos. */
function sofa(T, acento) {
  T.caja('madera', 0, 0.06, 0.02, 2.1, 0.12, 0.72, { col: OSCURA });
  T.caja('madera', 0, 0.2, 0, 2.36, 0.16, 0.96, { col: TECA });
  T.caja('madera', 0, 0.56, 0.45, 2.36, 0.62, 0.06, { col: TECA });
  for (const s of [-1, 1]) { T.caja('madera', s * 1.15, 0.45, 0, 0.06, 0.4, 0.96, { col: TECA }); T.cil('tela', s * 1.02, 0.56, -0.02, 0.085, 0.085, 0.62, 8, { rx: Math.PI / 2, aro: true, col: LINO, tapa: 3 }); }
  for (let k = -1; k <= 1; k++) {
    T.cojin('tela', k * 0.72, 0.37, -0.06, 0.7, 0.18, 0.8, { r: 0.07, col: BLANCO, infla: 0.035, mullido: true });
    T.cojin('tela', k * 0.72, 0.68, 0.3, 0.68, 0.44, 0.17, { r: 0.075, rx: 0.2, col: BLANCO, infla: 0 });
    T.asiento(k * 0.72, 0.5, -0.08, 0, 'sofa');
  }
  T.cojin('tela', -0.78, 0.63, 0.14, 0.4, 0.38, 0.13, { r: 0.06, rx: 0.3, ry: 0.35, col: acento, mullido: false });
  T.cojin('tela', 0.6, 0.61, 0.15, 0.36, 0.34, 0.12, { r: 0.055, rx: 0.3, ry: -0.3, col: ARENA, mullido: false });
  T.conj('sofa_manta', 1.04, 0.648, -0.06); T.conj('villa_canasta', -1.52, 0, 0.12);
  T.chocaCaja(0, 0.02, 2.4, 1.0, 0, 0, 1.15);
}
/** Mesa baja: rodaja de tronco sobre un tocón, con linterna, charola y fruta. */
function mesaBaja(T, y) {
  T.cil('madera', 0, 0.19, 0, 0.24, 0.3, 0.38, 10, { col: NOGAL });
  T.cil('madera', 0, 0.42, 0, 0.66, 0.62, 0.08, 18, { col: CLARA, tapa: 1 });
  T.linterna(0.06, 0.46, 0.36, { tam: 0.15, piso: y, radio: 2.1 }); if (T.fino) T.conj('mesa_salita', 0, 0.461, -0.08);
  if (!T.fino) T.cil('madera', -0.2, 0.475, -0.1, 0.17, 0.11, 0.05, 10, { col: OSCURA, tapa: 1 });
  if (!T.fino) for (const [x, z, c] of [[-0.25, -0.1, [1, 0.5, 0.08]], [-0.15, -0.06, [0.95, 0.75, 0.1]], [-0.2, -0.17, [0.55, 0.75, 0.12]]]) T.bola('tela', x, 0.53, z, 0.048, c);
  T.chocaCil(0, 0, 0.64, 0, 1.1, 8);
}
/** Bar y cafetera: barra contra el barandal, repisa, máquina de espresso, botellas, hielera y tres bancos. */
function bar(T, y) {
  T.caja('madera', 0, 0.48, 0.3, 2.5, 0.96, 0.5, { col: TECA });
  for (let k = -3; k <= 3; k++) T.caja('madera', k * 0.35, 0.48, 0.04, 0.24, 0.9, 0.025, { col: k % 2 ? NOGAL : CLARA });
  T.caja('madera', 0, 0.99, 0.22, 2.66, 0.06, 0.74, { col: OSCURA });
  T.caja('madera', 0, 1.5, 0.52, 2.2, 0.035, 0.2, { col: NOGAL });                                  // repisa
  for (const s of [-1, 1]) T.caja('madera', s * 1.06, 1.26, 0.52, 0.04, 0.5, 0.18, { col: NOGAL });
  T.conj('villa_bar', 0.38, 1.021, 0.2); T.conj('villa_cocina_cafe', -0.92, 1.021, 0.58); for (const x of [-0.52, 0.52]) T.conj('repisa_botellas', x, 1.519, 0.52, 0, 'ABCDEF'[(T.casa.semilla + (x > 0 ? 3 : 0)) % 6]);   // café, botellas y lo de servir: del catálogo
  for (const lx of [-0.55, 0.55]) T.linterna(lx, 1.9, 0.22, { tam: 0.15, cuelga: 0.5, piso: y, radio: 1.8 });
  for (let k = -1; k <= 1; k++) {                                    // bancos
    const x = k * 0.74, z = -0.5;
    T.cil('madera', x, 0.72, z, 0.2, 0.19, 0.05, 12, { col: CLARA, tapa: 1 }); T.cojin('tela', x, 0.765, z, 0.34, 0.05, 0.34, { r: 0.024, col: LINO, plano: true });
    for (let j = 0; j < 4; j++) { const a = j * Math.PI / 2 + 0.78; T.tubo('madera', V(x + Math.cos(a) * 0.2, 0, z + Math.sin(a) * 0.2), V(x + Math.cos(a) * 0.13, 0.7, z + Math.sin(a) * 0.13), 0.02, 0.018, 4, { col: NOGAL }); }
    T.cil('madera', x, 0.28, z, 0.17, 0.18, 0.02, 10, { col: NOGAL });
    T.asiento(x, 0.8, z, 180, 'banco');
  }
  T.chocaCaja(0, 0.24, 2.6, 0.72, 0, 0, 1.2);
}
/** Hamaca de A a B (ganchos en el marco actual): tela, cuerdas y almohada. Uno se recuesta con la cabeza hacia A, mirando hacia B. */
function hamaca(T, A, B, acento) {
  const L = A.distanceTo(B), dh = V(B.x - A.x, 0, B.z - A.z).normalize(), lado = V(-dh.z, 0, dh.x), comba = L * 0.21, t0 = 0.13, t1 = 0.87;
  const eje = f => A.clone().lerp(B, f).addScaledVector(Y, -comba * 4 * f * (1 - f));
  T.sup('tela', T.fino ? 10 : 6, 4, (u, v) => { const p = eje(lerp(t0, t1, u)), w = 0.56 * Math.pow(Math.sin(Math.PI * u), 0.5), s = v * 2 - 1; return [p.x + lado.x * w * s, p.y + 0.24 * s * s * (0.35 + 0.65 * Math.sin(Math.PI * u)), p.z + lado.z * w * s]; },
    { centro: [(A.x + B.x) / 2, Math.min(A.y, B.y) - 3, (A.z + B.z) / 2], su: L, sv: 1.2, col: (u, v) => { const k = 0.84 + 0.16 * Math.cos(v * Math.PI * 4); return [LINO[0] * k, LINO[1] * k, LINO[2] * k]; } });
  for (const [P, f, w0] of [[A, t0, t0 + 0.02], [B, t1, t1 - 0.02]]) {   // del gancho al anillo una cuerda; del anillo a la tela, el abanico de cordones
    const an = eje(f < 0.5 ? f * 0.38 : 1 - (1 - f) * 0.38), n = T.fino ? 9 : 3, q = eje(w0), w = 0.56 * Math.pow(Math.sin(Math.PI * 0.03), 0.5) + 0.12;
    T.tubo('madera', P, an, 0.011, 0.011, 5, { col: CUERDA }); T.bola('madera', an.x, an.y, an.z, 0.026, HIERRO);
    for (let k = 0; k < n; k++) { const s = k / (n - 1) * 2 - 1; T.tubo('madera', an, V(q.x + lado.x * w * s, q.y + 0.09 * s * s, q.z + lado.z * w * s), 0.0045, 0.0045, 3, { col: CUERDA }); }
  }
  const m = eje(0.5), c = eje(0.22), giro = Math.atan2(dh.x, -dh.z) / RAD;
  T.cojin('tela', c.x, c.y + 0.09, c.z, 0.5, 0.12, 0.32, { r: 0.055, ry: Math.atan2(dh.x, dh.z), col: acento });
  T.asiento(m.x - dh.x * 0.12, m.y + 0.07, m.z - dh.z * 0.12, giro, 'hamaca');
}
/** Cama de día redonda: tambor de ratán, colchón, media luna de respaldo y muchos cojines. Mira hacia −Z. */
function daybed(T, acento) {
  T.cil('madera', 0, 0.17, 0, 1.12, 1.05, 0.34, 20, { col: CLARA });
  for (let k = 0; k < 12; k++) { const a = k / 12 * TAU; T.caja('madera', Math.cos(a) * 1.1, 0.17, Math.sin(a) * 1.1, 0.03, 0.3, 0.12, { ry: -a, col: NOGAL }); }
  T.cil('tela', 0, 0.44, 0, 1.06, 1.1, 0.2, 20, { aro: true, col: BLANCO, tapa: 1 });
  T.sup('madera', 10, 2, (u, v) => { const a = lerp(-0.1, Math.PI + 0.1, u); return [Math.cos(a) * 1.13, 0.3 + v * (0.62 + 0.25 * Math.sin(u * Math.PI)), Math.sin(a) * 1.13]; }, { centro: [0, 0.6, 0], su: 3.4, sv: 0.8, col: CLARA });
  T.sup('madera', 10, 2, (u, v) => { const a = lerp(-0.1, Math.PI + 0.1, u); return [Math.cos(a) * 1.08, 0.3 + v * (0.62 + 0.25 * Math.sin(u * Math.PI)), Math.sin(a) * 1.08]; }, { centro: [0, 0.6, 3], su: 3.4, sv: 0.8, col: TECA });
  const cs = [BLANCO, acento, LINO, BLANCO, ARENA, acento, BLANCO];
  for (let k = 0; k < 7; k++) { const a = lerp(0.25, Math.PI - 0.25, k / 6); T.cojin('tela', Math.cos(a) * 0.8, 0.74, Math.sin(a) * 0.8, 0.46, 0.42, 0.14, { r: 0.065, ry: Math.PI / 2 - a, rx: 0.25, col: cs[k], mullido: false }); }
  for (const s of [-1, 1]) T.asiento(s * 0.4, 0.58, 0.05, 0, 'cama');
  T.chocaCil(0, 0, 1.12, 0, 1.15, 10);
}
/** Tina de madera para dos: duelas, cinchos, agua tibia y un banquito para subir. */
function tina(T, y) {
  const n = 32, r = 0.92, h = 0.78;
  for (let k = 0; k < n; k++) { const a = k / n * TAU, t = 0.85 + (k % 3) * 0.1; T.caja('madera', Math.cos(a) * r, h / 2, Math.sin(a) * r, 0.05, h, TAU * r / n * 0.97, { ry: -a, col: [t, t * 0.97, t * 0.93] }); }
  for (const yy of [0.14, 0.62]) T.cil('madera', 0, yy, 0, r + 0.034, r + 0.034, 0.04, 36, { col: HIERRO, aro: true });
  T.cil('madera', 0, 0.1, 0, r, r, 0.04, 18, { col: NOGAL, tapa: 1 });
  T.cil('madera', 0, 0.3, 0, r - 0.03, r - 0.03, 0.5, 32, { col: [0.7, 0.66, 0.6] });            // el interior, visto por encima del agua
  T.cubo('agua'); T.cil('agua', 0, h - 0.13, 0, r - 0.03, r - 0.03, 0.005, 32, { tapa: 1 });
  T.caja('madera', 0, 0.2, r + 0.36, 1.1, 0.06, 0.4, { col: TECA }); for (const s of [-1, 1]) T.caja('madera', s * 0.48, 0.09, r + 0.36, 0.05, 0.18, 0.34, { col: NOGAL });   // banco para subir, del lado de la casa
  for (const dz of [-0.07, 0.07]) T.cil('tela', 0.3, 0.3, r + 0.36 + dz, 0.07, 0.07, 0.36, 8, { rz: Math.PI / 2, aro: true, col: BLANCO, tapa: 3 });   // toallas enrolladas
  T.linterna(-r - 0.22, 0, -0.5, { tam: 0.2, piso: y });
  for (const s of [-1, 1]) T.asiento(s * 0.36, 0.42, 0.18, 0, 'banco');
  T.chocaCil(0, 0, r + 0.06, 0, 1.1, 10);
}
/** Telescopio de latón sobre trípode de madera. */
/** Regadera de lluvia al aire libre: muro de tablones con tubo cuadrado y placa de medio metro. El agua y sus botones los pone capa_agua.js (`llaves`). */
function regadera(T) {
  const M = T.fino ? 'metal' : 'madera', o = { col: HIERRO };
  T.caja('piedra', 0, 0.02, -0.62, 1.3, 0.04, 1.24, { col: CLARA });
  for (let k = 0; k < 7; k++) T.caja('madera', -0.54 + k * 0.18, 1.2, 0.03, 0.172, 2.4, 0.05, { col: k % 2 ? NOGAL : TECA });
  for (const s of [-1, 1]) { T.caja('madera', s * 0.66, 1.22, 0.03, 0.08, 2.44, 0.08, { col: NOGAL }); for (let k = 0; k < 9; k++) T.caja('madera', s * 0.66, 0.42 + k * 0.17, -0.30, 0.03, 0.09, 0.56, { col: TECA }); T.caja('madera', s * 0.66, 0.98, -0.57, 0.06, 1.96, 0.05, { col: NOGAL }); }
  T.caja(M, 0, 1.61, -0.012, 0.11, 0.11, 0.02, o); T.caja(M, 0, 1.90, -0.055, 0.064, 0.56, 0.064, o); T.caja(M, 0, 2.186, -0.30, 0.064, 0.064, 0.554, o); T.caja(M, 0, 2.166, -0.55, 0.50, 0.022, 0.50, o);
  T.llaves.push({ clase: 'regadera', pos: T.pt(0, 0, 0), giro: T.giro ?? 0, afuera: 1, h: 0.65, f: 1.24, alto: 2.3, yd: 0.62, zb: 0.04, zd: 0.04, muro: 0, lado: 1, py: 0.55, pa: 0.25, bz: 2.153, px: 0.41, pz: 1.15, pm: 0.004 });
  T.chocaPared(-0.68, 0.04, 0.68, 0.04, 0, 2.4);
}

function telescopio(T) {
  for (let k = 0; k < 3; k++) { const a = k * TAU / 3 + 0.5; T.tubo('madera', V(Math.cos(a) * 0.42, 0, Math.sin(a) * 0.42), V(0, 1.28, 0), 0.02, 0.016, 5, { col: NOGAL }); }
  T.cil('metal', 0, 1.3, 0, 0.035, 0.045, 0.08, 8);
  T.tubo('metal', V(0, 1.3, 0.42), V(0, 1.56, -0.5), 0.05, 0.062, 10); T.tubo('metal', V(0, 1.27, 0.52), V(0, 1.3, 0.42), 0.03, 0.036, 8); T.tubo('metal', V(0, 1.56, -0.5), V(0, 1.575, -0.56), 0.068, 0.07, 10);
  T.chocaCil(0, 0, 0.25, 0, 1.3, 6);
}
/** Maceta de barro con una mata de hoja ancha (del mismo lienzo del árbol). */
function maceta(T, x, y, z, s = 1) {
  T.cil('madera', x, y + 0.21 * s, z, 0.25 * s, 0.17 * s, 0.42 * s, 9, { col: BARRO });
  T.tubo('madera', V(x, y + 0.3 * s, z), V(x + 0.04, y + 0.75 * s, z - 0.03), 0.018, 0.012, 4, { col: NOGAL });
  penacho(T, T.azar, x, y + 0.72 * s, z, 0.46 * s, 0.4 * s, T.fino ? 10 : 5, 0.36 * s, MOS.ramB, [1.05, 1.15, 0.95], [x, y + 0.4 * s, z], 0.1);
}

/** Repisa de servicio: tarima a ras del suelo y biombo de celosía, bajo la plataforma. Lo que lleva encima es el conjunto `red_casa_arbol_repisa`
 *  (herramientas/estudio/servicios_redes.py); aquí se le pone el piso y suben sus tres tubos hasta la casa. Su frente ve al tronco. */
function repisa(T, H) {
  const px = 4.35, esq = []; for (const dx of [-0.6, 0.6]) for (const dz of [-1.3, 1.3]) esq.push(T.suelo(px + dx, dz));
  const y = Math.max(...esq) + 0.14, x = px + 0.55;                              // el biombo va hacia afuera
  T.caja('madera', px, y - 0.05, 0, 1.24, 0.10, 2.64, { col: TECA });
  for (const dx of [-0.5, 0.5]) for (const dz of [-1.2, 1.2]) { const g = T.suelo(px + dx, dz) - 0.4; T.caja('madera', px + dx, (y - 0.1 + g) / 2, dz, 0.12, y - 0.1 - g, 0.12, { col: NOGAL }); }
  for (const dz of [-1.28, 0, 1.28]) T.caja('madera', x + 0.02, y + 1.06, dz, 0.07, 2.12, 0.07, { col: NOGAL });
  for (let k = 0; k < 15; k++) T.caja('madera', x, y + 0.12 + k * 0.137, 0, 0.022, 0.10, 2.56, { col: tabla(0.95 + (k % 3) * 0.05) });
  T.chocaPoli([[px - 0.62, -1.32], [px + 0.62, -1.32], [px + 0.62, 1.32], [px - 0.62, 1.32]], y); T.chocaPared(x, -1.3, x, 1.3, y, y + 2.1);
  T.conj('red_casa_arbol_repisa', px, y, 0, 270, 'A');
  for (const [cx, r, col] of [[1.20, 0.020, [0.24, 0.50, 0.32]], [1.06, 0.013, [0.75, 0.75, 0.74]], [-1.10, 0.013, [0.70, 0.52, 0.16]]]) {      // agua, luz y sol: del biombo a la plataforma
    T.tubo('madera', V(px + 0.44, y + 2.05, -cx), V(px + 0.44, H - 0.30, -cx), r, r, 8, { col });
  }
  for (const h of [0.42, 0.72]) { const yy = y + 2.1 + (H - 2.4 - y) * h; T.caja('madera', px + 0.46, yy, 0, 0.05, 0.07, 2.62, { col: NOGAL }); }   // travesaños donde se abrazan
  for (const dz of [-1.28, 1.28]) T.caja('madera', px + 0.50, (y + 2.1 + H - 0.3) / 2, dz, 0.07, H - 2.4 - y, 0.07, { col: NOGAL });
}

// ── Una casa completa ───────────────────────────────────────────────────────────────────────
function construye(T, c) {
  const H = c.alto, R = RADIO, ap = APOTEMA, caracolCasa = c.acceso === 'caracol', r = T.azar;
  const rt = caracolCasa ? 1.12 : 1.18, Hf = H + 7.3;
  const radio = y => rt * (1 + 0.55 * Math.exp(-Math.max(y, -1.2) / 0.9)) * (1 - 0.2 * clamp((y - 3) / (Hf - 3), 0, 1));
  const rIn = 1.42, rOut = 2.82, rPozo = caracolCasa ? rOut + 0.12 : radio(H) + 0.05;
  const puerta = c.acceso === 'ladera' ? c.puerta : c.acceso === 'caracol' ? null : 270;        // por qué lado del octágono se entra
  const entra = caracolCasa ? 270 : puerta;                                                // el sector que no lleva cama
  const camas = [135, 180, 225, 270].filter(a => a !== entra);

  // 1) El árbol
  const cuelgan = [{ a: 48, r: 10.2, y: H + 3.9 }, { a: 309, r: 10.6, y: H + 4.2 }];
  const A = arbol(T, {
    rt, Hf, copa: 13.5, sube: 4.6, radio, semilla: c.semilla, hojas: c.hojas, aletas: caracolCasa ? 5 : 7, ampAleta: caracolCasa ? 0.75 : 1.5, decAleta: caracolCasa ? 0.8 : 1.35,
    tinte: c.hojas === 'ramB' ? [0.72, 0.62, 0.52] : [0.95, 0.9, 0.82], verde: c.hojas === 'ramB' ? [1.1, 1.2, 1.05] : [1.2, 1.24, 1.0],
    rChoque: caracolCasa ? rIn - 0.12 : radio(1.2), cuelgan, libre: 8.5,
    ramaBaja: c.rama ? { a: 318, cruza: 5.95, pend: 44, H, fin: 11.6 } : null,
  });

  // 2) Plataforma octogonal y proa
  const vert = k => pol((k + 0.5) * 45, R), poste = k => pol((k + 0.5) * 45, R - 0.22);
  const octo = Array.from({ length: LADOS }, (_, k) => vert(k));
  const xv = R * Math.sin(22.5 * RAD), largoProa = 3.9, punta = 1.62;
  const proa = [[-xv, -ap], [xv, -ap], [punta, -ap - largoProa], [-punta, -ap - largoProa]];
  duela(T, octo, H, rPozo);
  duela(T, proa, H, 0);
  for (let k = 0; k < LADOS; k++) {                                 // faldón, viguetas y pies derechos
    const [x, z] = vert(k), [x2, z2] = vert(k + 1), [mx, mz] = [(x + x2) / 2, (z + z2) / 2];
    if (k !== 7) T.viga('madera', V(x, H - 0.15, z), V(x2, H - 0.15, z2), 0.07, 0.3, { col: NOGAL, mas: 0.06 });
    for (const [px, pz, f] of [[x, z, 1], [mx, mz, 0.96]]) { const l = Math.hypot(px, pz), q = rPozo / l; T.viga('madera', V(px * q, H - 0.17, pz * q), V(px * f, H - 0.17, pz * f), 0.11, 0.24, { col: TECA }); }
    const [x3, z3] = pol((k + 0.5) * 45, R * 0.62), [x4, z4] = pol((k + 1.5) * 45, R * 0.62); T.viga('madera', V(x3, H - 0.3, z3), V(x4, H - 0.3, z4), 0.09, 0.16, { col: NOGAL });
    if (caracolCasa) {                                              // zancos al suelo
      const [qx, qz] = poste(k), g = T.suelo(qx * 1.07, qz * 1.07), [nx, nz] = poste(k + 1), [ax, az] = poste(k - 1);
      T.tubo('madera', V(qx * 1.07, g - 0.6, qz * 1.07), V(qx, H - 0.05, qz), 0.2, 0.14, 9, { col: TECA });
      T.chocaCil(qx * 1.06, qz * 1.06, 0.2, g - 0.5, g + 2.4, 6);
      T.viga('madera', V(qx * 1.018, H - 2.6, qz * 1.018), V(nx * 1.018, H - 2.6, nz * 1.018), 0.1, 0.18, { col: NOGAL });
      for (const [bx, bz] of [[nx, nz], [ax, az]]) { const l = Math.hypot(bx - qx, bz - qz), f = 1.5 / l; T.viga('madera', V(qx * 1.014, H - 1.75, qz * 1.014), V(qx + (bx - qx) * f, H - 0.3, qz + (bz - qz) * f), 0.09, 0.11, { col: TECA }); }
    } else {                                                        // jabalcones al tronco
      const [bx, bz] = pol((k + 0.5) * 45, radio(H - 3.7) * 0.85), [ex, ez] = pol((k + 0.5) * 45, R * 0.64);
      T.viga('madera', V(bx, H - 3.7, bz), V(ex, H - 0.3, ez), 0.15, 0.17, { col: TECA });
    }
  }
  T.cil('madera', 0, H - 0.2, 0, rPozo + 0.05, rPozo + 0.05, 0.3, 20, { col: NOGAL });
  // la proa: faldón, soporte y barandal con dos postes altos en la punta
  T.viga('madera', V(xv, H - 0.15, -ap), V(punta, H - 0.15, -ap - largoProa), 0.07, 0.3, { col: NOGAL, mas: 0.06 }); T.viga('madera', V(-xv, H - 0.15, -ap), V(-punta, H - 0.15, -ap - largoProa), 0.07, 0.3, { col: NOGAL, mas: 0.06 });
  T.viga('madera', V(-punta, H - 0.15, -ap - largoProa), V(punta, H - 0.15, -ap - largoProa), 0.07, 0.3, { col: NOGAL, mas: 0.06 });
  for (const s of [-1, 1]) {
    T.viga('madera', V(s * 1.5, H - 0.17, -ap + 0.3), V(s * 1.2, H - 0.17, -ap - largoProa + 0.1), 0.11, 0.24, { col: TECA });
    if (caracolCasa) { const g = T.suelo(s * 1.5, -ap - largoProa + 0.25); T.tubo('madera', V(s * 1.62, g - 0.6, -ap - largoProa + 0.2), V(s * 1.5, H - 0.05, -ap - largoProa + 0.28), 0.16, 0.12, 10, { col: TECA }); }
    else T.viga('madera', V(s * 0.6, H - 5.2, -radio(H - 5.2) * 0.8), V(s * 1.25, H - 0.3, -ap - largoProa * 0.62), 0.15, 0.18, { col: TECA });
  }
  const pz0 = -ap - largoProa + 0.14, px0 = punta - 0.12, [q0x, q0z] = poste(0), [q7x, q7z] = poste(7);
  for (const s of [-1, 1]) {
    T.tubo('madera', V(s * px0, H - 0.1, pz0), V(s * px0, H + 2.15, pz0), 0.07, 0.055, 8, { col: TECA });
    T.viga('madera', V(s * (px0 - 0.08), H + 2.05, pz0 + 0.08), V(s * (px0 + 0.36), H + 2.05, pz0 - 0.36), 0.05, 0.05, { col: NOGAL });   // el farol cuelga hacia afuera: no estorba la vista
    T.linterna(s * (px0 + 0.32), H + 1.55, pz0 - 0.32, { cuelga: 0.14 }); T.charcos.push(T.pt(s * (px0 - 0.5), H + 0.035, pz0 + 0.5), 1.6, 0.9);
    if (!(c.firma === 'red' && s === 1)) baranda(T, s * q0x, q0z, s * px0, pz0, H, { sinA: true, sinB: true });
  }
  baranda(T, -px0, pz0, px0, pz0, H, { sinA: true, sinB: true });
  T.chocaPared(q7x, q7z, -xv, -ap, H - 0.15, H + 1.7); if (c.firma !== 'red') T.chocaPared(q0x, q0z, xv, -ap, H - 0.15, H + 1.7);

  // 3) Barandal del octágono (el frente queda abierto a la proa; la puerta, con dos postes y linternas)
  for (let k = 1; k < LADOS; k++) {
    const [x, z] = poste(k - 1), [x2, z2] = poste(k), a = k * 45;
    if (a === puerta) {
      const ux = (x2 - x) / Math.hypot(x2 - x, z2 - z), uz = (z2 - z) / Math.hypot(x2 - x, z2 - z), mx = (x + x2) / 2, mz = (z + z2) / 2, g = 0.66;
      baranda(T, x, z, mx - ux * g, mz - uz * g, H, { sinA: true }); baranda(T, mx + ux * g, mz + uz * g, x2, z2, H, { sinB: true });
      for (const s of [-1, 1]) { const gx = mx + s * ux * g, gz = mz + s * uz * g; T.tubo('madera', V(gx, H, gz), V(gx, H + 1.5, gz), 0.055, 0.045, 8, { col: TECA }); T.linterna(gx, H + 1.52, gz, { tam: 0.16, piso: H }); }
    } else if (!(c.firma === 'red' && a === 45)) baranda(T, x, z, x2, z2, H, { sinA: true, sinB: true, red: true });
  }

  // 4) Techo, cortinas de gasa en los postes y linternas bajo el alero
  techo(T, H, { R, rc: radio(H + 6) + 0.1, tipo: c.techo });
  repisa(T, H);
  for (let k = 0; k < LADOS; k++) {
    const [x, z] = poste(k), a = (k + 0.5) * 45;
    if (k !== 0) cortina(T, x, z, H, 1);
    if (k !== 7) cortina(T, x, z, H, -1);
    const [lx, lz] = pol(k * 45, ap - 0.42); T.linterna(lx, H + 1.99, lz, { cuelga: 0.12, tam: 0.19, piso: H, radio: 2.0 });   // del anillo, a media crujía, por encima de las cabezas
  }
  for (const [a, rr, cu] of [[20, 2.2, 1.5], [150, 2.5, 1.1], [265, 2.3, 1.8]]) { const [x, z] = pol(a, caracolCasa ? rPozo + 0.45 : rr); T.linterna(x, H + 4.3 - cu - 0.5, z, { cuelga: cu, tam: 0.24, piso: H, radio: 2.6, fuerza: 1.3 }); }

  for (let k = 0; k < LADOS; k++) { const [x, z] = poste(k); amarre(T, x, H + 1.0, z, 0.075, 0.2); amarre(T, x, H + 2.14, z, 0.075, 0.26); }
  if (!caracolCasa) cincho(T, H - 3.75, radio(H - 3.75));
  for (const a of [22, 158]) { const [x, z] = pol(a, ap - 0.5); campanillas(T, x, H + 2.45, z); }

  // 5) Acceso
  let pie, llegada;
  const ruta = [], porPolar = (...L) => { for (const [a, rr] of L) { const [x, z] = pol(a, rr); ruta.push(V(x, H, z)); } };
  if (caracolCasa) {
    const e = caracol(T, { rIn, rOut, y1: H, aFin: 270, aIni: c.aIni, s: 1, medio: 20, rDesc: rPozo + 0.32, salida: 'fuera', rTronco: radio });
    // barandal del pozo: todo el contorno salvo el descanso
    const n = 12, a0 = 270 + 20, a1 = 270 - 20 + 360;
    for (let k = 0; k < n; k++) { const [x, z] = pol(lerp(a0, a1, k / n), rPozo + 0.02), [x2, z2] = pol(lerp(a0, a1, (k + 1) / n), rPozo + 0.02); baranda(T, x, z, x2, z2, H, { sinB: k < n - 1, alto: 1.0 }); }
    pie = e.pie; llegada = c.aIni - 40;
    ruta.push(...e.ruta); porPolar([270, 4.6], [300, 5.3], [328, 5.4]);
  } else if (c.acceso === 'ladera') {
    T.polar(puerta, ap - 0.1, 0, puerta, () => {                    // en este marco, −Z sale de la casa cuesta arriba
      let d = 6; while (d < 40 && T.suelo(0, -d) < H - 0.3) d += 0.5;
      const yB = Math.max(T.suelo(0, -d), H - 2.2) + 0.06, A0 = V(0, H, 0), B0 = V(0, yB, -d);
      puente(T, A0, B0);
      // estribo en la ladera: tarima, postes y antorchas
      T.prisma('madera', [[-1.2, -d - 2.3], [1.2, -d - 2.3], [1.2, -d + 0.1], [-1.2, -d + 0.1]], yB - 0.5, yB, { col: TECA }); T.chocaPoli([[-1.2, -d - 2.3], [1.2, -d - 2.3], [1.2, -d + 0.1], [-1.2, -d + 0.1]], yB);
      for (const s of [-1, 1]) { T.tubo('madera', V(s * 0.64, yB - 1.2, -d), V(s * 0.64, yB + 1.5, -d), 0.09, 0.07, 8, { col: TECA }); T.linterna(s * 0.64, yB + 1.52, -d, { tam: 0.17, piso: yB }); T.chocaPared(s * 0.62, -d + 0.1, s * 1.2, -d + 0.1, yB - 0.2, yB + 1.7); }
      const q = T.pt(0, 0, -d - 3.2); pie = [q.x, q.z];
      ruta.push(T.pt(0, T.suelo(0, -d - 3.2), -d - 3.2), T.pt(0, Math.max(yB, T.suelo(0, -d - 1.2)), -d - 1.2), T.pt(0, yB, -d), T.pt(0, H, 0));
    });
    porPolar([puerta, 5.2], [puerta, 2.0]); for (let a = puerta + 45; a <= 315; a += 45) porPolar([a, 1.9]);
    porPolar([350, 2.0]); ruta.push(V(-0.3, H, -3.2), V(-1.5, H, -4.4));
    llegada = puerta + 25;
  } else if (c.acceso === 'gemelas') {
    const [gx, gz] = pol(GEMELA.ang, GEMELA.dist), yg = T.suelo(gx, gz);
    T.en(gx, yg, gz, 0, () => {
      const rt2 = 0.74, Hf2 = H - yg + 4.2, radio2 = y => rt2 * (1 + 0.5 * Math.exp(-Math.max(y, -1.2) / 0.8)) * (1 - 0.18 * clamp((y - 3) / (Hf2 - 3), 0, 1));
      arbol(T, { rt: rt2, Hf: Hf2, copa: 8.5, sube: 4.2, radio: radio2, semilla: c.semilla + 5, hojas: 'ramA', aletas: 5, ampAleta: 0.7, decAleta: 0.8, tinte: [0.95, 0.9, 0.82], verde: [1.2, 1.24, 1.0], rChoque: 0.88, ramas: 6, libre: 4, lados: T.fino ? 24 : 16, tarjetas: T.fino ? 11 : 6, tam: 0.125 });
      const e = caracol(T, { rIn: 1.0, rOut: 2.3, y1: H - yg, aFin: 90, aIni: 250, s: 1, medio: 34, rDesc: 3.25, salida: 'puente', rTronco: radio2 });
      const q = T.pt(e.pie[0], 0, e.pie[1]); pie = [q.x, q.z]; ruta.push(...e.ruta);
      for (const a of [56, 124]) { const [x, z] = pol(a, 3.21); T.linterna(x, H - yg + 1.08, z, { tam: 0.15, piso: H - yg, radio: 1.5 }); }
    });
    const [ax, az] = pol(GEMELA.ang, GEMELA.dist - 3.2), [bx, bz] = pol(puerta, ap - 0.15);
    puente(T, V(bx, H, bz), V(ax, H, az));
    llegada = GEMELA.ang - 20;
    ruta.push(V(ax, H, az), V(bx, H, bz)); porPolar([270, 4.6], [298, 4.9], [324, 4.9]);
  } else {                                                          // torre de escaleras en zigzag junto a la puerta
    T.polar(puerta, ap - 0.1, 0, puerta, () => {                    // x: a lo largo del barandal; −Z: hacia afuera
      const w = 1.1, zA = -1.9, zB = -3.1, x0 = -5.0, x1 = -0.62, g = T.suelo(x0 - 0.6, zB), dH = (H - g) / 3;
      const losa = (xa, xb, y, abre) => {
        const P = [[xa, -3.68], [xb, -3.68], [xb, -1.32], [xa, -1.32]];
        T.prisma('madera', P, y - 0.07, y, { col: tabla(0.98) }); T.chocaPoli(P, y);
        const ext = xa < -3 ? xa : xb;                               // el lado de fuera (lejos de los tramos)
        baranda(T, ext, -3.68, ext, -1.32, y); baranda(T, xa, -3.68, xb, -3.68, y);
        if (abre !== 'casa') baranda(T, xa, -1.32, xb, -1.32, y);
      };
      losa(-0.62, 0.62, H, 'casa'); losa(-0.62, 0.62, H - 2 * dH); losa(-6.24, -5.0, H - dH);
      // pasarela de la losa alta a la puerta
      { const P = [[-0.62, -1.34], [0.62, -1.34], [0.62, 0.3], [-0.62, 0.3]]; T.prisma('madera', P, H - 0.07, H + 0.008, { col: tabla(0.98) }); T.chocaPoli(P, H); for (const s of [-1, 1]) baranda(T, s * 0.62, -1.32, s * 0.62, 0.02, H, { sinB: true }); }
      baranda(T, -0.62, -2.5, -0.62, -1.32, H);                     // la losa alta, cerrada sobre el carril interior
      tramo(T, V(x0, H - dH, zB), V(x1, H, zB), w);                 // tercer tramo (carril exterior)
      tramo(T, V(x1, H - 2 * dH, zA), V(x0, H - dH, zA), w);        // segundo (carril interior)
      tramo(T, V(x0, g + 0.02, zB), V(x1, H - 2 * dH, zB), w);      // primero, desde el suelo
      for (const [x, z] of [[0.66, -1.28], [0.66, -3.72], [-0.66, -3.72], [-6.28, -1.28], [-6.28, -3.72], [-4.96, -3.72], [-2.8, -3.72], [-4.96, -1.28]]) { const gg = T.suelo(x, z); T.tubo('madera', V(x, gg - 0.6, z), V(x, x > -1 ? H + 1.05 : H - dH + 1.05, z), 0.1, 0.075, 8, { col: TECA }); T.chocaCil(x, z, 0.1, gg - 0.3, gg + 2.2, 5); }
      for (const [x, z, y] of [[0.66, -3.72, H], [-6.28, -3.72, H - dH], [0.66, -3.72, H - 2 * dH]]) T.linterna(x, y + 1.1, z, { tam: 0.16, piso: y });
      const q = T.pt(x0 - 2.2, 0, zB); pie = [q.x, q.z];
      for (const [x, y, z] of [[x0 - 2.2, g, zB], [x0, g, zB], [x1, H - 2 * dH, zB], [0, H - 2 * dH, zB], [0, H - 2 * dH, zA], [x1, H - 2 * dH, zA], [x0, H - dH, zA], [x0 - 0.6, H - dH, zA], [x0 - 0.6, H - dH, zB], [x0, H - dH, zB], [x1, H, zB], [0, H, zB], [0, H, -1.2], [0, H, 0.2]]) ruta.push(T.pt(x, y, z));
      const l = T.pt(x0 - 0.6, 0, zB); T.linterna(l.x * 0 + x0 - 0.5, g + 1.2, zB - 0.7, { tam: 0.16, piso: g }); T.tubo('madera', V(x0 - 0.5, g - 0.3, zB - 0.7), V(x0 - 0.5, g + 1.2, zB - 0.7), 0.05, 0.04, 6, { col: TECA });
    });
    llegada = puerta - 55;
    porPolar([270, 4.6], [298, 4.9], [324, 4.9]);
  }

  // 6) Interior: estancia al frente, bar a la derecha, camas atrás
  const rSofa = caracolCasa ? rPozo + 0.85 : 3.0, rCama = caracolCasa ? rPozo + 1.52 : 3.75, yTecho = H + 3.4;
  for (const s of [-1, 1]) T.polar(s * (caracolCasa ? 40 : 50), rSofa, H, s * (caracolCasa ? 28 : 35), () => sofa(T, c.acento));
  T.en(0, H, -(rSofa + (caracolCasa ? 1.2 : 1.4)), 0, () => { for (const [k, rr, cc] of [[0, 1.7, [0.4, 0.28, 0.16]], [1, 1.52, YUTE], [2, 1.0, [0.46, 0.33, 0.19]], [3, 0.86, YUTE]]) T.cil('tela', 0, 0.002 + k * 0.004, 0, rr, rr, 0.008, 56, { col: cc, tapa: 1, sinLado: true }); mesaBaja(T, 0); });
  T.polar(90, ap - 0.72, H, 90 + 180, () => bar(T, 0));
  for (const a of camas) T.polar(a, rCama, H, a, () => cama(T, c.acento, yTecho - 0.3 * Math.abs(Math.sin(a * RAD))));
  for (const a of camas.slice(0, -1).map((a, k) => (a + camas[k + 1]) / 2)) if (Math.abs(a - (entra ?? -1)) > 30) T.polar(a, rCama + 1.25, H, a, () => { T.cil('madera', 0, 0.26, 0, 0.27, 0.23, 0.52, 14, { col: CLARA, tapa: 1 }); T.conj('buro_der', 0.03, 0.521, -0.03); T.linterna(-0.15, 0.52, 0.12, { tam: 0.16, piso: 0, radio: 1.9 }); });
  for (const [a, t] of c.proa ? [[115, 0.9], [337.5, 1.1]] : [[65, 1.0], [115, 0.9], [337.5, 1.1]]) { const [x, z] = pol(a, R - 0.95); maceta(T, x, H, z, t); }
  T.polar(292.5, 5.55, H, 292.5 + 180, () => regadera(T));          // la regadera, en la esquina entre la entrada y la rama
  // 7) La proa: hamacas, tina o cama de día, telescopio
  const mirador = c.proa ? [0.72, pz0 + 0.95] : [0, pz0 + 1.15];      // dónde se para uno a mirar
  if (c.proa) {                                                     // tina o cama de día a la izquierda; la hamaca, bajo el alero entre dos postes
    const [ax, az] = pol(67.5, R - 0.29), [bx, bz] = pol(22.5, R - 0.29);
    hamaca(T, V(ax, H + 1.78, az), V(bx, H + 1.78, bz), c.acento);
    if (c.proa === 'daybed') T.en(-0.85, H, -ap - 1.9, -8, () => daybed(T, c.acento)); else T.en(-0.9, H, -ap - 2.1, 0, () => tina(T, 0));
  } else {                                                          // dos hamacas a lo largo de los barandales y, en la punta, el telescopio
    for (const s of c.firma === 'red' ? [-1] : [1, -1]) hamaca(T, V(s * (q0x - 0.42), H + 1.72, q0z - 0.25), V(s * (px0 - 0.4), H + 1.72, pz0 + 0.12), c.acento);
    if (c.telescopio) T.en(-0.55, H, pz0 + 0.62, -14, () => { if (T.fino) { T.conj('villa_telescopio', 0, 0, 0); T.chocaCil(0, 0, 0.25, 0, 1.3, 6); } else telescopio(T); });
  }
  // La firma de cada casa
  if (c.firma === 'red') { const [vx, vz] = vert(1); redVacio(T, [xv + 0.02, -ap - 0.02], [vx, vz], [punta + 0.02, -ap - largoProa], H - 0.02); }
  if (c.firma === 'columpio') T.en(1.35, H, -ap + 0.42, -10, () => { T.viga('madera', V(-1.5, 2.62, 0.02), V(1.5, 2.62, 0.02), 0.1, 0.12, { col: NOGAL }); columpio(T, 2.58); });
  if (c.firma === 'fuego') T.en(0.95, H, -ap - 1.35, 0, () => brasero(T));
  if (c.firma === 'libros') T.polar(112, ap - 0.95, H, 292, () => { T.caja('madera', 0, 1.0, 0.16, 0.94, 2.0, 0.03, { col: NOGAL }); for (const s of [-1, 1]) T.caja('madera', s * 0.46, 1.0, 0, 0.03, 2.0, 0.3, { col: NOGAL }); for (const y of [0.06, 0.45, 0.85, 1.25, 1.65, 1.98]) T.caja('madera', 0, y, 0, 0.9, 0.028, 0.3, { col: TECA }); T.conj('villa_librero', 0, 0, 0, 0, 'BDF'[c.semilla % 3]); T.chocaCaja(0, 0, 0.96, 0.34, 0, 0, 1.9); T.en(0.95, 0, -0.25, 0, () => { T.cil('madera', 0, 0.27, 0, 0.27, 0.2, 0.54, 14, { col: CLARA, tapa: 1 }); T.conj('villa_lectura', 0, 0.541, 0); }); });
  if (c.firma === 'musica') T.polar(48, ap - 0.55, H, 228, () => { T.caja('madera', 0, 0.56, 0.2, 2.66, 0.07, 0.46, { col: NOGAL }); for (const s of [-1.2, 0, 1.2]) T.caja('madera', s, 0.27, 0.2, 0.05, 0.54, 0.4, { col: TECA }); T.caja('madera', 0, 0.2, 0.2, 2.6, 0.03, 0.4, { col: TECA }); T.conj('villa_musica', -0.03, 0.596, 0.42, 0, 'AB'[c.semilla % 2]); T.chocaCaja(0, 0.2, 2.7, 0.5, 0, 0, 1.0); });
  if (c.proa === 'tina') T.en(-2.05, H, -ap - 1.15, 0, () => { T.cil('madera', 0, 0.27, 0, 0.25, 0.22, 0.54, 14, { col: CLARA, tapa: 1 }); T.conj('villa_jacuzzi', 0.04, 0.541, 0); });
  if (caracolCasa) T.conj('villa_tapete', -4.9, H + 0.006, 0, 90); else T.polar(puerta, ap - 0.75, H + 0.006, puerta, () => T.conj('villa_tapete', 0, 0, 0));
  for (const [a, rr, id] of [[158, ap - 0.55, 'rincon_planta'], [202, ap - 0.55, 'villa_jarron_piso']]) T.polar(a, rr, H, a + 180, () => T.conj(id, 0, 0, 0));
  if (A.rama) for (const [f, cu] of [[0.62, 0.9], [0.72, 1.5], [0.84, 1.1]]) { const k = f * 6, i = Math.floor(k), p = A.rama[i], q = A.rama[Math.min(6, i + 1)], t = k - i, x = lerp(p.x, q.x, t), y = lerp(p.y, q.y, t), z = lerp(p.z, q.z, t); T.linterna(x, y - 0.3 - cu - 0.3, z, { cuelga: cu, tam: 0.2, fuerza: 1.2 }); }

  // 8) Senderito discreto: lajas y un par de antorchas bajas que llegan al pie del acceso
  { // de las direcciones que no vuelven hacia el árbol, la más llana: el sendero sigue la curva de nivel
    const h0p = T.suelo(pie[0], pie[1]), lp = Math.hypot(pie[0], pie[1]) || 1; let mejor = 1e9, mejorA = llegada;
    for (let a = 0; a < 360; a += 15) {
      const [dx, dz] = pol(a, 1), fuera = (dx * pie[0] + dz * pie[1]) / lp; if (fuera < -0.2) continue;
      let desnivel = 0; for (const d of [3, 6, 9, 12, 15]) desnivel = Math.max(desnivel, Math.abs(T.suelo(pie[0] + dx * d, pie[1] + dz * d) - h0p));
      const nota = desnivel * 0.35 + Math.abs(((a - llegada + 540) % 360) - 180) * 0.004 - fuera * 0.3;
      if (nota < mejor) { mejor = nota; mejorA = a; }
    }
    llegada = mejorA;
  }
  const dir = llegada * RAD, sx = Math.sin(dir), sz = -Math.cos(dir), tx = -sz, tz = sx;
  let ult = pie;
  for (let k = 0; k < 13; k++) {
    const d = 0.6 + k * 1.1, lat = Math.sin(k * 0.55) * 0.9 + (r() - 0.5) * 0.16, x = pie[0] + sx * d + tx * lat, z = pie[1] + sz * d + tz * lat, y = T.suelo(x, z);
    T.cil('piedra', x, y + 0.02, z, 0.27 + r() * 0.08, 0.31 + r() * 0.08, 0.09, 6, { ry: r() * 3, tapa: 1, aro: true });
    if (k % 5 === 2) T.antorcha(x + tx * (k % 10 === 2 ? 0.95 : -0.95), z + tz * (k % 10 === 2 ? 0.95 : -0.95));
    ult = [x, z];
  }
  // luces reales: una en la estancia y otra junto a las camas (las reparte la capa de luces)
  { const [x, z] = pol(180, rCama - 0.4); T.luces.push([T.pt(0, H + 2.5, -(rSofa + 1.2)), 0.34], [T.pt(x, H + 2.5, z), 0.3]); }
  ruta.push(V(-1.25, H, -6.2), V(mirador[0] * 0.8, H, -7.3), V(mirador[0], H, mirador[1]));
  return { H, pie, ult, ruta, mirador, rumboLlegada: llegada + 180 };
}

// ── Resplandor de las linternas y charcos de luz en el piso (una malla cada uno para las seis casas) ──
function resplandor(brillos) {
  const n = brillos.length / 2, pos = new Float32Array(n * 3), tam = new Float32Array(n), g = new THREE.BufferGeometry();
  for (let i = 0; i < n; i++) { const p = brillos[i * 2]; pos.set([p.x, p.y, p.z], i * 3); tam[i] = brillos[i * 2 + 1]; }
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('tam', new THREE.BufferAttribute(tam, 1));
  const m = new THREE.Points(g, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uF: { value: 0 }, uAlto: { value: 720 }, uT: { value: 0 } },
    vertexShader: 'attribute float tam; uniform float uAlto, uT, uF; varying float vF; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; float fuego = step(1.22, tam); vF = mix(uF, 0.3 + 0.7 * uF, fuego) * (1.0 - fuego * 0.18 * sin(uT * 9.0 + position.x * 3.0) * sin(uT * 5.3 + position.z)); gl_PointSize = clamp(uAlto * 1.25 * tam / -mv.z, 2.0, 220.0); }',
    fragmentShader: 'varying float vF; void main(){ float d = length(gl_PointCoord - 0.5) * 2.0; float a = pow(max(0.0, 1.0 - d), 2.6); gl_FragColor = vec4(vec3(1.0, 0.6, 0.26) * a * vF, 1.0); }',
  }));
  m.frustumCulled = false; m.renderOrder = 4; m.name = 'casas:resplandor';
  return m;
}
function charcosDeLuz(items) {
  const n = items.length / 3, P = new Float32Array(n * 12), U = new Float32Array(n * 12), I = [];
  for (let i = 0; i < n; i++) {
    const p = items[i * 3], r = items[i * 3 + 1], f = items[i * 3 + 2];
    [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([a, b], k) => { P.set([p.x + a * r, p.y, p.z + b * r], i * 12 + k * 3); U.set([a, b, f], i * 12 + k * 3); });
    I.push(i * 4, i * 4 + 2, i * 4 + 1, i * 4, i * 4 + 3, i * 4 + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('dato', new THREE.BufferAttribute(U, 3)); g.setIndex(I);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, uniforms: { uF: { value: 0 }, uT: { value: 0 } },
    vertexShader: 'attribute vec3 dato; varying vec3 vD; void main(){ vD = dato; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform float uF, uT; varying vec3 vD; void main(){ float a = pow(max(0.0, 1.0 - length(vD.xy)), 2.2); float fuego = step(1.5, vD.z); float k = mix(uF, 0.12 + 0.88 * uF, fuego) * (1.0 + fuego * 0.12 * sin(uT * 8.0) * sin(uT * 5.1 + 1.3)); gl_FragColor = vec4(vec3(1.0, 0.52, 0.2) * a * k * min(vD.z, 1.4) * 0.5, 1.0); }',
  }));
  m.frustumCulled = false; m.renderOrder = 3; m.name = 'casas:charcos';
  return m;
}

// ── La capa ─────────────────────────────────────────────────────────────────────────────────
export async function monta(mundo) {
  const fino = mundo.calidad.nombre !== 'baja';
  const clon = (nombre, extra = {}) => { const m = material(nombre).clone(); m.vertexColors = true; Object.assign(m, extra); m.name = 'casas_' + nombre; return m; };
  const arb = materialArbol(await cargaFlora(mundo.calidad)); azulejos();
  const MAT = {
    arbol: arb.m, madera: clon('teca'), paja: clon('paja'), tela: clon('tela_blanca'), gasa: clon('gasa', { opacity: 0.34 }),
    luz: material('linterna'), piedra: material('piedra_bola'), fuego: material('luz_fuego'),
    metal: material('bronce'), vidrio: material('vidrio'), agua: material('agua_tina'),
  };
  const RANGO = { arbol: 1e9, madera: 1400, paja: 1e9, tela: 250, gasa: 200, luz: 600, piedra: 140, fuego: 400, metal: 60, vidrio: 45, agua: 120 };   // hasta dónde se dibuja cada malla (m)
  const SOMBRA = /^(arbol|madera|paja)$/;

  const grupo = new THREE.Group(); grupo.name = 'casas';
  const casas = [], asientos = [], conjuntos = [], sitios = [], miradores = [], brillos = [], charcos = [], llaves = [], rutas = {};
  let tris = 0;
  for (const c of CASAS) {
    const h0 = altura(c.e, c.n), g = new THREE.Group(); g.name = c.id;
    g.position.set(c.e, h0, -c.n); g.rotation.y = -c.mira * RAD; g.updateMatrixWorld(true);
    const T = new Taller(c, g.matrixWorld, h0, fino);
    let info;
    try { info = construye(T, c); } catch (err) { console.error(`[casas] ${c.id}`, err); continue; }
    const mallas = [];
    for (const [nombre, C] of Object.entries(T.cubos)) {
      if (!C.i.length || (!fino && /^(metal|vidrio)$/.test(nombre))) continue;
      const m = new THREE.Mesh(C.geo(nombre === 'arbol'), MAT[nombre]);
      m.name = `${c.id}:${nombre}`; m.castShadow = SOMBRA.test(nombre); m.receiveShadow = nombre !== 'gasa';
      if (nombre === 'arbol') m.customDepthMaterial = arb.sombra;
      m.userData.rango = RANGO[nombre] ?? 300; if (nombre === 'gasa' || nombre === 'vidrio' || nombre === 'agua') m.renderOrder = 2;
      g.add(m); mallas.push(m); tris += C.i.length / 3;
    }
    // colisiones, en coordenadas de mundo
    const gc = new THREE.BufferGeometry(); gc.setAttribute('position', new THREE.Float32BufferAttribute(T.choque, 3)); gc.applyMatrix4(g.matrixWorld);
    mundo.colisiones.agrega(gc); gc.dispose();
    const aMundo = p => p.clone().applyMatrix4(g.matrixWorld);
    for (const q of T.conjuntos) conjuntos.push({ ...q, pos: aMundo(q.pos) });
    for (const a of T.llaves) llaves.push({ ...a, pos: aMundo(a.pos), rumbo: c.mira + a.giro, pieza: { id: c.id, tipo: 'casa_arbol' }, orden: 0 });
    for (const a of T.asientos) asientos.push({ pos: aMundo(a.pos), rumbo: a.rumbo, tipo: a.tipo, grupo: a.grupo });
    for (let i = 0; i < T.brillos.length; i += 2) brillos.push(aMundo(T.brillos[i]), T.brillos[i + 1]);
    for (let i = 0; i < T.charcos.length; i += 3) charcos.push(aMundo(T.charcos[i]), T.charcos[i + 1], T.charcos[i + 2]);
    for (const [p, f] of T.luces) mundo.capas.luces?.agrega?.(aMundo(p), f);
    const [se, sn] = aMapa(c, info.ult[0], info.ult[1]), [me, mn] = aMapa(c, info.mirador[0], info.mirador[1]);
    sitios.push({ id: c.id, nombre: c.nombre, e: +se.toFixed(1), n: +sn.toFixed(1), h: +altura(se, sn).toFixed(2), rumbo: (((c.mira + info.rumboLlegada) % 360) + 360) % 360 });
    miradores.push({ id: c.id, nombre: c.nombre, e: +me.toFixed(1), n: +mn.toFixed(1), h: +(h0 + info.H).toFixed(2), rumbo: c.mira });
    rutas[c.id] = info.ruta.map(p => { const q = aMundo(p); return { e: +q.x.toFixed(2), n: +(-q.z).toFixed(2), h: +q.y.toFixed(2) }; });
    mundo.techos?.agrega?.(BAJO_TECHO, c.e, c.n, h0 + info.H, c.mira);
    casas.push({ c, g, mallas, centro: V(c.e, h0 + c.alto, -c.n) });
    grupo.add(g);
  }
  const brillo = resplandor(brillos), charco = charcosDeLuz(charcos);
  grupo.add(brillo, charco);
  mundo.escena.add(grupo);

  for (const a of asientos) {
    const rec = a.tipo === 'cama' || a.tipo === 'hamaca';
    mundo.interacciones.push({ pos: a.pos, radio: rec ? 1.5 : 1.3, texto: rec ? 'Recostarse' : 'Sentarse', accion: () => mundo.capas.yo?.sienta(a.pos, a.rumbo, rec ? 1 : 0) });
  }
  console.info(`[casas] ${casas.length} casas del árbol · ${Math.round(tris / 1000)} mil triángulos · ${asientos.length} asientos (${asientos.filter(a => a.tipo === 'cama').length} plazas de cama) · ${brillos.length / 2} linternas`);

  let espera = 0;
  const _sv = new THREE.Vector3();
  return {
    casas: CASAS, fichas: CASAS.map(c => ({ e: c.e, n: c.n, radio: 30, nombre: c.ficha[0], texto: c.ficha[1] })), asientos, conjuntos, sitios, miradores, llaves, rutas, despejes: DESPEJES, triangulos: tris,   // rutas: por dónde se sube a cada casa, del pie a la proa
    actualiza(dt, t) {
      const amb = mundo.amb, cam = mundo.camara.position;
      if (!mundo.capas.edificios) actualizaMateriales(amb, t);        // si se carga sola (pruebas), ella misma enciende sus linternas
      if (!mundo.capas.vegetacion) uViento.value = t;
      arb.U.uSolV.value.copy(amb.dirSol).transformDirection(mundo.camara.matrixWorldInverse);
      arb.U.uSolC.value.copy(amb.sol.color).multiplyScalar(amb.sol.intensity);
      const k = amb.luces;
      brillo.visible = k > 0.02; brillo.material.uniforms.uF.value = k * 0.5; brillo.material.uniforms.uT.value = t; brillo.material.uniforms.uAlto.value = mundo.renderer.domElement.height;
      charco.visible = k > 0.02; charco.material.uniforms.uF.value = k; charco.material.uniforms.uT.value = t;
      espera -= dt;
      if (espera > 0) return;
      espera = 0.4;
      for (const h of casas) { const d = _sv.copy(cam).sub(h.centro).length(); for (const m of h.mallas) m.visible = d < m.userData.rango; }
    },
  };
}
