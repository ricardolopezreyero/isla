// RLR · Isla La Encantada — Ricardo López Reyero
// Capa: las tres cuevas escondidas de la isla. No salen en el mapa: hay que encontrarlas.
//   1 · De las Raíces   — en plena selva; raíces colgantes, tragaluces de luz verde y helechos.
//   2 · Del Cráter      — entra por la ladera alta del volcán y sale a un balcón sobre el cráter.
//   3 · Del Lago        — una sala enorme con un cenote turquesa que brilla desde abajo y playa de arena.
// Cómo está hecha: cada cueva es un «campo de distancias» (túneles + salas + ruido de roca) muestreado en una
// retícula 3D. De ese campo salen la malla (redes de superficie), la luz horneada en los vértices (cuánta luz de
// las bocas llega a cada punto), el piso que pisa el caminante y los muros que lo detienen, y el hueco que se
// abre en el terreno (terreno.js descarta los fragmentos de las bocas con la textura que se arma aquí).
// Para mover o rediseñar una cueva: sólo `defineCuevas()`.
import * as THREE from 'three';
import { campoPuerta, PUERTA } from '../mar/fondo_traza.js';
import { textura } from '../nucleo/carga.js';
import { D, altura } from '../nucleo/datos.js';
import { cargaFlora, AZULEJOS } from '../naturaleza/flora.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';

// ── Azar y ruido ────────────────────────────────────────────────────────────────────────────
function azarDe(semilla) {
  let s = semilla >>> 0 || 1;
  return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const PERM = new Uint8Array(512), VAL = new Float32Array(256);
{
  const r = azarDe(977);
  for (let i = 0; i < 256; i++) { VAL[i] = r() * 2 - 1; PERM[i] = i; }
  for (let i = 255; i > 0; i--) { const j = (r() * (i + 1)) | 0, t = PERM[i]; PERM[i] = PERM[j]; PERM[j] = t; }
  for (let i = 0; i < 256; i++) PERM[i + 256] = PERM[i];
}
/** Ruido de valor 3D suave, en [−1, 1]. */
function vn(x, y, z) {
  const xi = Math.floor(x), yi = Math.floor(y), zi = Math.floor(z);
  let fx = x - xi, fy = y - yi, fz = z - zi;
  fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); fz = fz * fz * (3 - 2 * fz);
  const X = xi & 255, Y = yi & 255, Z = zi & 255;
  const a = PERM[X] + Y, b = PERM[X + 1] + Y;
  const aa = PERM[a] + Z, ab = PERM[a + 1] + Z, ba = PERM[b] + Z, bb = PERM[b + 1] + Z;
  const v00 = VAL[PERM[aa]] + (VAL[PERM[ba]] - VAL[PERM[aa]]) * fx, v10 = VAL[PERM[ab]] + (VAL[PERM[bb]] - VAL[PERM[ab]]) * fx;
  const v01 = VAL[PERM[aa + 1]] + (VAL[PERM[ba + 1]] - VAL[PERM[aa + 1]]) * fx, v11 = VAL[PERM[ab + 1]] + (VAL[PERM[bb + 1]] - VAL[PERM[ab + 1]]) * fx;
  const v0 = v00 + (v10 - v00) * fy, v1 = v01 + (v11 - v01) * fy;
  return v0 + (v1 - v0) * fz;
}
/** Relieve de la roca: bultos grandes, medianos y chicos (estirados en vertical, como escurre la piedra). */
const ruido = (x, y, z) => 0.60 * vn(x * 0.085, y * 0.06, z * 0.085) + 0.30 * vn(x * 0.21 + 17.3, y * 0.15 + 5.1, z * 0.21 + 9.7) + 0.13 * vn(x * 0.5 + 31.7, y * 0.42 + 11.3, z * 0.5 + 3.9);
const ruidoPiso = (x, z) => 0.30 * vn(x * 0.16, 7.7, z * 0.16) + 0.10 * vn(x * 0.47, 3.3, z * 0.47);
const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };
const smax = (a, b, k) => -smin(-a, -b, k);
const fija = (x, a, b) => x < a ? a : x > b ? b : x;
const suave = (a, b, x) => { const t = fija((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

// ── El diseño de las tres cuevas ────────────────────────────────────────────────────────────
// Todo en coordenadas de mapa (e, n, h). `tubo`: de un punto del piso a otro, con radio en cada extremo.
// `sala`: elipsoide (radios e-o, vertical, n-s, girado `az` grados) cortado por un piso plano o por una función.
// `pozo`: tragaluz que sube hasta la superficie. `pilar`: columna de roca que se deja sin excavar.
function defineCuevas() {
  const P = (e, n, h) => ({ x: e, y: h, z: -n });
  const tubo = (a, b, ra, rb, o = {}) => ({ t: 0, a, b, ra, rb, ky: o.ky ?? 1, rug: o.rug ?? 0.75, conPiso: o.piso ?? true });
  const sala = (c, r, o = {}) => ({ t: 1, c, r, az: o.az ?? 0, piso: o.piso, pisoFn: o.pisoFn, yMin: o.yMin, rug: o.rug ?? 1.5, conPiso: true });
  const pozo = (e, n, yBajo, rBajo, rAlto, de = 0, dn = 0) => {
    const y1 = altura(e + de, n + dn) + 2.5;
    return { ...tubo(P(e, n, yBajo), P(e + de, n + dn, y1), rBajo, rAlto, { rug: 0.3, piso: false }), esPozo: true, e: e + de, n: n + dn, r: rAlto };
  };
  const pilar = (e, n, y0, y1, r, rug = 0.5) => ({ x: e, z: -n, y0, y1, r, rug });

  // 1 · De las Raíces: ladera noroeste, selva cerrada entre el camino norte y el volcán
  const b1 = [-505, 852], h1 = altura(...b1);
  const raices = {
    id: 'raices', nombre: 'Cueva de las Raíces', boca: b1, rumboBoca: 187, lambda: 9.5, musgo: 1,
    tinte: [0.98, 0.86, 0.68], roca: 'caliza', niebla: [0.020, 0.034, 0.024], densidad: 0.016, calcita: 0.75, colB1: [1.0, 0.50, 0.17],
    aire: [
      tubo(P(-504.3, 858.5, h1 + 1.0), P(b1[0], b1[1], h1 - 0.15), 1.9, 2.0, { rug: 0.3 }),
      tubo(P(b1[0], b1[1], h1 - 0.15), P(-507, 838, h1 - 3.6), 2.0, 2.5, { rug: 0.55 }),
      tubo(P(-507, 838, h1 - 3.6), P(-512, 822, 90.6), 2.5, 2.8),
      tubo(P(-512, 822, 90.6), P(-512, 808, 90.1), 2.8, 3.3),
      sala(P(-512, 803, 96), [13, 12.5, 12], { piso: 90, az: 20, rug: 1.6 }),
      tubo(P(-506, 801.5, 90), P(-482, 797, 89.4), 3.1, 2.8),
      tubo(P(-482, 797, 89.4), P(-472, 797, 89.1), 2.8, 3.4),
      sala(P(-463, 797, 95), [17, 13, 13], { piso: 89, az: 80, rug: 1.8 }),
      tubo(P(-458, 793, 88.9), P(-452, 789, 88.7), 3.0, 2.7),
      tubo(P(-452, 789, 88.7), P(-441, 776, 86.2), 2.7, 2.5),
      tubo(P(-441, 776, 86.2), P(-437.5, 771, 85.6), 2.5, 3.0),
      sala(P(-436, 768, 89.5), [9, 8.5, 9.5], { piso: 85.5, rug: 1.2 }),
      pozo(-515, 800, 103, 2.4, 1.7, 0.8, -0.6),
      pozo(-470, 800, 103, 2.6, 1.9, -0.7, 0.5),
      pozo(-455, 794, 103, 2.0, 1.4, 0.4, 0.4),
    ],
    pilares: [pilar(-474, 790, 86, 110, 1.5), pilar(-457, 803, 86, 110, 1.1), pilar(-520, 808, 87, 110, 1.0)],
    brillos: [],
    hongos: [{ e: -436, n: 768, r: 9, cuantos: 150 }, { e: -447, n: 783, r: 5, cuantos: 40 }, { e: -492, n: 799, r: 6, cuantos: 40 }],
    luciernagas: [{ e: -436, n: 768, r: 8, cuantos: 500 }],
    fuentes: [
      { e: -512, n: 803, h: 93, tipo: 'gotas', radio: 26, vol: 0.5 }, { e: -463, n: 797, h: 92, tipo: 'gotas', radio: 30, vol: 0.6 },
      { e: -436, n: 768, h: 88, tipo: 'gotas', radio: 18, vol: 0.45 }, { e: b1[0], n: b1[1] - 6, h: h1 - 1, tipo: 'viento', radio: 16, vol: 0.25 },
    ],
    secretas: [
      { nombre: 'Raíces · boca (afuera)', e: -504, n: 866, rumbo: 184 },
      { nombre: 'Raíces · sala de los tragaluces', e: -512, n: 806, h: 90.3, rumbo: 110 },
      { nombre: 'Raíces · sala grande', e: -476, n: 797, h: 89.4, rumbo: 95 },
      { nombre: 'Raíces · gruta de los hongos', e: -438, n: 771, h: 85.9, rumbo: 150 },
    ],
    recorrido: [[-505, 851], [-507, 838], [-512, 822], [-512, 806], [-503, 801.3], [-482, 797], [-466, 796], [-455, 791], [-441, 776], [-437, 770]],
  };

  // 2 · Del Cráter: entra por la ladera este, a 30 m bajo el filo, y sale a un balcón que mira al ocaso
  const b2 = [306.5, 147], h2 = altura(...b2);
  const crater = {
    id: 'crater', nombre: 'Cueva del Cráter', boca: b2, rumboBoca: 316, lambda: 20,
    tinte: [0.50, 0.44, 0.44], roca: 'volcanica', niebla: [0.034, 0.018, 0.024], densidad: 0.011, calcita: 0.0, grietas: 1,
    aire: [
      tubo(P(312.8, 143.8, h2 + 1.3), P(b2[0], b2[1], h2 - 0.15), 2.0, 2.1, { rug: 0.3 }),
      tubo(P(b2[0], b2[1], h2 - 0.15), P(296, 158, h2 + 0.8), 2.1, 2.5, { rug: 0.55 }),
      tubo(P(296, 158, h2 + 0.8), P(286, 175, 375), 2.5, 2.9),
      tubo(P(286, 175, 375), P(280, 186.5, 375.5), 2.9, 3.4),
      sala(P(276, 193, 381), [11, 11, 13.5], { piso: 375.5, az: 10, rug: 1.7 }),
      tubo(P(274, 198, 375.7), P(271, 203, 376), 3.3, 3.1),
      tubo(P(271, 203, 376), P(254, 219, 377.4), 3.1, 3.0),
      tubo(P(254, 219, 377.4), P(247.5, 226, 377.8), 3.0, 3.3),
      sala(P(243, 230.5, 381.2), [10.5, 5.2, 12.5], { piso: 377.8, az: 158, rug: 0.9 }),
    ],
    pilares: [pilar(280.5, 199, 372, 395, 1.2), pilar(247, 224, 374, 390, 0.8, 0.3)],
    brillos: [   // una grieta con resplandor de brasa en la sala del medio y vetas de mineral
      { e: 268, n: 188, h: 376.2, r: 10, canal: 2, f: 1.6 }, { e: 269, n: 194, h: 376.0, r: 9, canal: 2, f: 1.5 }, { e: 271, n: 200, h: 376.3, r: 7, canal: 2, f: 1.1 }, { e: 262, n: 211, h: 376.8, r: 6, canal: 2, f: 0.9 },
    ],
    colB1: [1.0, 0.30, 0.06], colB2: [1.0, 0.56, 0.20],
    hongos: [], cristales: [{ e: 284, n: 197, h: 378, r: 7, cuantos: 170 }, { e: 277, n: 204, h: 378, r: 6, cuantos: 130 }, { e: 259, n: 213, h: 378.5, r: 5, cuantos: 90 }], colCristal: [0.62, 0.30, 1.0],
    chispas: [{ e: 276, n: 193, r: 12, cuantos: 500 }, { e: 262, n: 211, r: 7, cuantos: 150 }],
    fuentes: [
      { e: 240, n: 229, h: 379.5, tipo: 'viento', radio: 34, vol: 0.7 }, { e: 276, n: 193, h: 378, tipo: 'gotas', radio: 24, vol: 0.35 },
      { e: b2[0] - 4, n: b2[1] + 4, h: h2 + 1, tipo: 'viento', radio: 18, vol: 0.4 },
    ],
    secretas: [
      { nombre: 'Cráter · boca (afuera)', e: 318, n: 141, rumbo: 298 },
      { nombre: 'Cráter · sala de la brasa', e: 282, n: 186, h: 375.9, rumbo: 330 },
      { nombre: 'Cráter · balcón', e: 244, n: 229.5, h: 378.1, rumbo: 247 },
    ],
    recorrido: [[306.5, 147], [296, 158], [286, 175], [279, 188], [273, 199.5], [254, 219], [246, 228], [238, 229.5]],
  };

  // 3 · Del Lago: al pie de la ladera sur, a diez minutos del hotel; baja a un cenote bajo 30 m de roca
  const b3 = [20, -648], h3 = altura(...b3), NIVEL = 21;
  const lagoO = { x: 18, z: 533 }, RADIO_LAGO = 19;
  const pisoLago = (x, z) => {
    const s = Math.hypot(x - lagoO.x, z - lagoO.z) - RADIO_LAGO;       // > 0: playa; < 0: agua
    let f = s >= 0 ? Math.min(1.7, 0.10 * s + 0.004 * s * s) : s > -6.5 ? Math.max(-1.25, s * 0.55) : Math.max(-8, -1.25 + (s + 6.5) * 1.3);
    const isla = Math.hypot(x - 28.5, z - 536.5);                        // una roca redonda que asoma: se llega con el agua a la cintura
    if (isla < 6) f = Math.max(f, 0.55 - isla * isla * 0.085);
    return NIVEL + f;
  };
  const lago = {
    id: 'lago', nombre: 'Cueva del Lago', boca: b3, rumboBoca: 14, lambda: 13, musgo: 0.5, nivel: NIVEL, lagoO, radioLago: RADIO_LAGO,
    tinte: [1.0, 0.94, 0.84], roca: 'caliza', niebla: [0.010, 0.030, 0.036], densidad: 0.010, calcita: 1.0,
    aire: [
      tubo(P(18.9, -654.6, h3 + 1.0), P(b3[0], b3[1], h3 - 0.15), 1.9, 2.0, { rug: 0.3 }),
      tubo(P(b3[0], b3[1], h3 - 0.15), P(24, -633, h3 - 4.0), 2.0, 2.5, { rug: 0.55 }),
      tubo(P(24, -633, h3 - 4.0), P(34, -612, 26.4), 2.5, 2.7),
      tubo(P(34, -612, 26.4), P(30, -592, 24.6), 2.7, 2.6),
      tubo(P(30, -592, 24.6), P(22, -574, 23.3), 2.6, 3.0),
      tubo(P(22, -574, 23.3), P(20, -562, 22.45), 3.0, 3.8),
      sala(P(18, -540, 28), [27, 15, 24], { pisoFn: pisoLago, yMin: NIVEL - 8.5, rug: 2.1 }),
      pozo(12, -530, 39, 3.0, 2.0, -1.0, 1.5),
    ],
    pilares: [pilar(7, -527, 12, 46, 1.9, 0.7), pilar(33, -552, 18, 46, 1.2, 0.5)],
    brillos: [],
    colB1: [0.17, 0.52, 0.55], colB2: [1.0, 0.52, 0.18],
    hongos: [], cristales: [{ e: 33, n: -552, h: 23, r: 5, cuantos: 40 }, { e: 7, n: -527, h: 23, r: 6, cuantos: 34 }], colCristal: [0.40, 0.78, 0.86],
    velas: [[13, -558.8], [16.2, -560.6], [24.2, -560.2], [27.8, -558.6], [9, -556.6], [30.4, -555.6], [28.2, -535.2]],
    luciernagas: [{ e: 18, n: -536, r: 24, cuantos: 1400 }],
    fuentes: [
      { e: 18, n: -536, h: NIVEL + 1, tipo: 'agua', radio: 40, vol: 0.55 }, { e: 8, n: -528, h: NIVEL + 4, tipo: 'gotas', radio: 34, vol: 0.6 },
      { e: 32, n: -603, h: 27, tipo: 'gotas', radio: 20, vol: 0.4 }, { e: b3[0], n: b3[1] + 6, h: h3 - 1, tipo: 'viento', radio: 16, vol: 0.25 },
    ],
    asientos: [   // en la arena, mirando al agua
      { e: 14, n: -558.5, rumbo: 5 }, { e: 20.5, n: -559.5, rumbo: 355 }, { e: 27, n: -557.5, rumbo: 338 }, { e: 8, n: -556, rumbo: 22 },
      { e: 28.5, n: -536.5, rumbo: 285, h: NIVEL + 0.5, texto: 'Sentarse en la roca' },
    ],
    secretas: [
      { nombre: 'Lago · boca (afuera)', e: 18, n: -662, rumbo: 8 },
      { nombre: 'Lago · galería', e: 32, n: -602, h: 25.6, rumbo: 350 },
      { nombre: 'Lago · playa del cenote', e: 20, n: -561, h: 22.4, rumbo: 355 },
    ],
    recorrido: [[20, -649], [24, -633], [34, -612], [30, -592], [22, -574], [20, -562], [19, -556]],
  };
  return [raices, crater, lago];
}

// Senderos: salen de una calle, se internan y se desdibujan antes de llegar (la boca queda 45–65 m más allá).
const SENDEROS = [
  { cueva: 'raices', calle: 'Camino norte', pts: [[-556.6, 964.2], [-541, 947], [-515, 938], [-494, 921], [-481, 901], [-473, 884]] },
  { cueva: 'crater', calle: 'Villas este', pts: [[1239, 191], [1197, 161], [1140, 143], [1062, 160], [981, 139], [900, 158], [821, 176], [741, 160], [661, 182], [591, 166], [521, 186], [456, 168], [402, 176], [369, 163]] },
  { cueva: 'lago', calle: 'Calle de las alas', pts: [[149, -973.4], [148, -935], [141, -893], [118, -852], [101, -806], [72, -768], [58, -733], [44, -703]] },
];

// ── Campo de distancias de una cueva (negativo = aire, positivo = roca) ─────────────────────
function preparaCampo(c) {
  let rugMax = 0.5;
  for (const p of c.aire) {
    rugMax = Math.max(rugMax, p.rug);
    if (p.t === 0) {
      const sa = p.conPiso ? p.ra * 0.5 : 0, sb = p.conPiso ? p.rb * 0.5 : 0;      // el eje va medio radio arriba del piso
      p.ax = p.a.x; p.ay = p.a.y + sa; p.az = p.a.z;
      p.ux = p.b.x - p.a.x; p.uy = p.b.y + sb - p.ay; p.uz = p.b.z - p.a.z;
      p.il = 1 / (p.ux * p.ux + p.uy * p.uy + p.uz * p.uz);
      p.fa = p.a.y; p.fb = p.b.y;
    } else {
      const a = THREE.MathUtils.degToRad(p.az);
      p.cx = p.c.x; p.cy = p.c.y; p.cz = p.c.z;
      p.co = Math.sin(a); p.si = -Math.cos(a);                                       // eje local X hacia el azimut `az`
      p.irx = 1 / p.r[0]; p.iry = 1 / p.r[1]; p.irz = 1 / p.r[2]; p.rmin = Math.min(...p.r);
    }
  }
  c.rugMax = rugMax * 0.95 + 0.45;
  const T = c.aire, R = c.pilares || [];
  /** n: ruido de roca en el punto (0 = forma lisa); nf: ruido del piso. */
  c.campo = (x, y, z, n, nf) => {
    let A = 1e9, sw = 0, sf = 0;
    for (let i = 0; i < T.length; i++) {
      const p = T[i];
      let s, f = 0;
      if (p.t === 0) {
        const dx = x - p.ax, dy = y - p.ay, dz = z - p.az;
        let t = (dx * p.ux + dy * p.uy + dz * p.uz) * p.il;
        t = t < 0 ? 0 : t > 1 ? 1 : t;
        const qx = dx - p.ux * t, qy = (dy - p.uy * t) * p.ky, qz = dz - p.uz * t;
        s = Math.sqrt(qx * qx + qy * qy + qz * qz) - (p.ra + (p.rb - p.ra) * t);
        f = p.fa + (p.fb - p.fa) * t;
      } else {
        const dx = x - p.cx, dy = y - p.cy, dz = z - p.cz;
        const lx = dx * p.co + dz * p.si, lz = dz * p.co - dx * p.si;
        const a = lx * p.irx, b = dy * p.iry, e = lz * p.irz;
        const k0 = Math.sqrt(a * a + b * b + e * e), k1 = Math.sqrt(a * a * p.irx * p.irx + b * b * p.iry * p.iry + e * e * p.irz * p.irz);
        s = k1 > 1e-6 ? k0 * (k0 - 1) / k1 : -p.rmin;
        f = p.pisoFn ? p.pisoFn(x, z) : p.piso;
      }
      if (p.conPiso) { const m = s + 1.5, w = 1 / (0.05 + (m > 0 ? m : 0)), w3 = w * w * w; sw += w3; sf += w3 * f; }
      s += p.rug * n;
      A = A > 1e8 ? s : smin(A, s, 2.0);
    }
    let g = sw > 0 ? smax(A, sf / sw + nf - y, 0.9) : A;
    for (let i = 0; i < R.length; i++) {
      const p = R[i];
      if (y < p.y0 - 3 || y > p.y1 + 3) continue;
      const t = fija((y - p.y0) / (p.y1 - p.y0), 0, 1), k = 2 * t - 1;
      const d = Math.hypot(x - p.x, z - p.z) - p.r * (1 + 0.9 * k * k) + p.rug * n;
      if (d < 3) g = smax(g, -d, 0.9);
    }
    return g;
  };
}

/** Muestrea el campo en una retícula de celda `h` (sólo con detalle cerca de la superficie de la roca). */
function construyeReticula(c, h) {
  let x0 = 1e9, y0 = 1e9, z0 = 1e9, x1 = -1e9, y1 = -1e9, z1 = -1e9;
  const M = 3.6;
  const mete = (x, y, z, rx, ry, rz) => { x0 = Math.min(x0, x - rx); x1 = Math.max(x1, x + rx); y0 = Math.min(y0, y - ry); y1 = Math.max(y1, y + ry); z0 = Math.min(z0, z - rz); z1 = Math.max(z1, z + rz); };
  for (const p of c.aire) {
    if (p.t === 0) { mete(p.ax, p.ay, p.az, p.ra + M, p.ra + M, p.ra + M); mete(p.ax + p.ux, p.ay + p.uy, p.az + p.uz, p.rb + M, p.rb + M, p.rb + M); }
    else {
      const rh = Math.max(p.r[0], p.r[2]) + M;
      mete(p.cx, p.cy, p.cz, rh, 0, rh);
      y1 = Math.max(y1, p.cy + p.r[1] + M); y0 = Math.min(y0, (p.yMin ?? p.piso ?? p.cy - p.r[1]) - 2.2);
    }
  }
  const nx = Math.ceil((x1 - x0) / h) + 1, ny = Math.ceil((y1 - y0) / h) + 1, nz = Math.ceil((z1 - z0) / h) + 1;
  const G = new Float32Array(nx * ny * nz);
  const B = 4, bx = Math.ceil(nx / B), by = Math.ceil(ny / B), bz = Math.ceil(nz / B);
  const activo = new Uint8Array(bx * by * bz);
  const BANDA = c.rugMax + B * h * 0.87 * 1.6 + 1.2, f = c.campo, LIM = 6;
  for (let jb = 0; jb < by; jb++) for (let kb = 0; kb < bz; kb++) for (let ib = 0; ib < bx; ib++) {
    const i0 = ib * B, j0 = jb * B, k0 = kb * B, i1 = Math.min(nx, i0 + B), j1 = Math.min(ny, j0 + B), k1 = Math.min(nz, k0 + B);
    const v = f(x0 + (i0 + 1.5) * h, y0 + (j0 + 1.5) * h, z0 + (k0 + 1.5) * h, 0, 0);
    if (Math.abs(v) > BANDA) {
      const r = v > 0 ? LIM : -LIM;
      for (let j = j0; j < j1; j++) for (let k = k0; k < k1; k++) G.fill(r, i0 + nx * (k + nz * j), i1 + nx * (k + nz * j));
      continue;
    }
    activo[ib + bx * (kb + bz * jb)] = 1;
    for (let j = j0; j < j1; j++) for (let k = k0; k < k1; k++) {
      const y = y0 + j * h, z = z0 + k * h;
      let q = i0 + nx * (k + nz * j);
      for (let i = i0; i < i1; i++, q++) {
        const x = x0 + i * h;
        let g = f(x, y, z, 0, 0);
        if (Math.abs(g) < c.rugMax + 0.7) g = f(x, y, z, ruido(x, y, z), ruidoPiso(x, z));
        G[q] = g < -LIM ? -LIM : g > LIM ? LIM : g;
      }
    }
  }
  Object.assign(c, { G, nx, ny, nz, x0, y0, z0, h, ih: 1 / h, activo, B, bx, by, bz, x1: x0 + (nx - 1) * h, y1: y0 + (ny - 1) * h, z1: z0 + (nz - 1) * h });
}

/** La Cueva del Lago tiene un nicho al oriente que da a mar/capa_buceo.js. Se talla aparte (`c.conNicho`), sobre la retícula ya hecha:
 *  así lo que se sortea adentro cae donde siempre. Lo que queda más allá de PUERTA es la tapa del nicho: malla aparte (`c.tapa`), se quita cuando atrás ya hay algo. */
const NICHO = { x0: 33, z0: 543, z1: 555, y0: 18, y1: 28, fondo: PUERTA + 0.8 };
const fija0 = (v, a, b) => v < a ? a : v > b ? b : v;
function tallaNicho(c) {
  const G = c.G.slice(), activo = c.activo.slice(), { nx, ny, nz, h, B, bx, by, bz } = c, f = c.campo;
  // los bloques dormidos que toca el nicho sólo guardan «lejos»: se miden de verdad, si no la pared queda con escalones
  const bl = (v, o, m) => fija0(Math.floor((v - o) / h / B), 0, m - 1);
  for (let jb = bl(NICHO.y0, c.y0, by); jb <= bl(NICHO.y1, c.y0, by); jb++) for (let kb = bl(NICHO.z0, c.z0, bz); kb <= bl(NICHO.z1, c.z0, bz); kb++) for (let ib = bl(NICHO.x0, c.x0, bx); ib < bx; ib++) {
    const q0 = ib + bx * (kb + bz * jb); if (activo[q0]) continue; activo[q0] = 1;
    for (let j = jb * B; j < Math.min(ny, jb * B + B); j++) for (let k = kb * B; k < Math.min(nz, kb * B + B); k++) for (let i = ib * B; i < Math.min(nx, ib * B + B); i++) { const x = c.x0 + i * h, y = c.y0 + j * h, z = c.z0 + k * h; let g = f(x, y, z, 0, 0); if (Math.abs(g) < c.rugMax + 0.7) g = f(x, y, z, ruido(x, y, z), ruidoPiso(x, z)); G[i + nx * (k + nz * j)] = Math.max(-6, Math.min(6, g)); }
  }
  for (let j = Math.floor((NICHO.y0 - c.y0) / h); j < Math.min(ny, (NICHO.y1 - c.y0) / h); j++) for (let k = Math.floor((NICHO.z0 - c.z0) / h); k < Math.min(nz, (NICHO.z1 - c.z0) / h); k++) for (let i = Math.floor((NICHO.x0 - c.x0) / h); i < nx; i++) {
    const x = c.x0 + i * h, g = Math.max(campoPuerta(x, c.y0 + j * h, c.z0 + k * h), x - NICHO.fondo), q = i + nx * (k + nz * j);
    if (g < G[q]) G[q] = Math.max(-6, g); if (g < 2.5) activo[Math.floor(i / B) + bx * (Math.floor(k / B) + bz * Math.floor(j / B))] = 1;
  }
  return { G, activo };
}
/** Saca de los índices los triángulos de la tapa y los devuelve. */
function apartaTapa(P, idx) {
  const a = [], b = [];
  for (let t = 0; t < idx.length; t += 3) { const x = Math.min(P[idx[t] * 3], P[idx[t + 1] * 3], P[idx[t + 2] * 3]), y = P[idx[t] * 3 + 1], z = P[idx[t] * 3 + 2]; (x > PUERTA && y > NICHO.y0 && y < NICHO.y1 && z > NICHO.z0 && z < NICHO.z1 ? b : a).push(idx[t], idx[t + 1], idx[t + 2]); }
  idx.length = 0; for (const i of a) idx.push(i); return b;
}

/** Valor del campo en cualquier punto (trilineal). Fuera de la retícula: roca. */
function muestra(c, x, y, z) {
  const fx = (x - c.x0) * c.ih, fy = (y - c.y0) * c.ih, fz = (z - c.z0) * c.ih;
  if (!(fx >= 0 && fy >= 0 && fz >= 0 && fx < c.nx - 1 && fy < c.ny - 1 && fz < c.nz - 1)) return 6;
  const ix = fx | 0, iy = fy | 0, iz = fz | 0, tx = fx - ix, ty = fy - iy, tz = fz - iz;
  const G = c.G, nx = c.nx, s = nx * c.nz, i = ix + nx * (iz + c.nz * iy);
  const a = G[i] + (G[i + 1] - G[i]) * tx, b = G[i + nx] + (G[i + nx + 1] - G[i + nx]) * tx;
  const d = G[i + s] + (G[i + s + 1] - G[i + s]) * tx, e = G[i + s + nx] + (G[i + s + nx + 1] - G[i + s + nx]) * tx;
  const ab = a + (b - a) * tz, de = d + (e - d) * tz;
  return ab + (de - ab) * ty;
}
const _g = [0, 0, 0];
/** Gradiente del campo (apunta hacia la roca), sin normalizar. */
function gradiente(c, x, y, z, o = _g) {
  const e = c.h * 0.6;
  o[0] = muestra(c, x + e, y, z) - muestra(c, x - e, y, z);
  o[1] = muestra(c, x, y + e, z) - muestra(c, x, y - e, z);
  o[2] = muestra(c, x, y, z + e) - muestra(c, x, y, z - e);
  return o;
}
/** Baja desde un punto en el aire hasta tocar roca: devuelve la altura del piso (o null si no hay). */
function pisoDesde(c, x, y, z, maximo = 60) {
  let ya = y, ga = muestra(c, x, y, z);
  if (ga >= 0) return null;
  const paso = c.h * 0.5;
  for (let d = 0; d < maximo; d += paso) {
    const yb = ya - paso, gb = muestra(c, x, yb, z);
    if (gb >= 0) return yb + paso * gb / (gb - ga);
    ya = yb; ga = gb;
  }
  return null;
}
/** Sube desde un punto en el aire hasta el techo (o null si sale a cielo abierto o no hay). */
function techoDesde(c, x, y, z, maximo = 50) {
  let ya = y, ga = muestra(c, x, y, z);
  if (ga >= 0) return null;
  const paso = c.h * 0.5;
  for (let d = 0; d < maximo; d += paso) {
    const yb = ya + paso;
    if (yb > c.y1 - c.h) return null;
    const gb = muestra(c, x, yb, z);
    if (gb >= 0) return yb - paso * gb / (gb - ga);
    ya = yb; ga = gb;
  }
  return null;
}

// ── Malla de la roca: redes de superficie sobre la retícula ─────────────────────────────────
function mallaDeRoca(c) {
  const { G, nx, ny, nz, x0, y0, z0, h, activo, B, bx, bz, by } = c;
  const sx = 1, sz = nx, sy = nx * nz;
  const ESQ = [0, sx, sy, sx + sy, sz, sx + sz, sy + sz, sx + sy + sz];             // bit0 x, bit1 y, bit2 z
  const EX = [0, 1, 0, 1, 0, 1, 0, 1], EY = [0, 0, 1, 1, 0, 0, 1, 1], EZ = [0, 0, 0, 0, 1, 1, 1, 1];
  const ARI = [0, 1, 2, 3, 4, 5, 6, 7, 0, 2, 1, 3, 4, 6, 5, 7, 0, 4, 1, 5, 2, 6, 3, 7];
  const vid = new Int32Array(nx * ny * nz).fill(-1);
  const pos = [], v = new Float32Array(8);
  for (let jb = 0; jb < by; jb++) for (let kb = 0; kb < bz; kb++) for (let ib = 0; ib < bx; ib++) {
    if (!activo[ib + bx * (kb + bz * jb)]) continue;
    const i1 = Math.min(nx - 1, ib * B + B), j1 = Math.min(ny - 1, jb * B + B), k1 = Math.min(nz - 1, kb * B + B);
    for (let j = jb * B; j < j1; j++) for (let k = kb * B; k < k1; k++) for (let i = ib * B; i < i1; i++) {
      const q = i + nx * (k + nz * j);
      let m = 0;
      for (let e = 0; e < 8; e++) { v[e] = G[q + ESQ[e]]; if (v[e] < 0) m |= 1 << e; }
      if (m === 0 || m === 255) continue;
      let px = 0, py = 0, pz = 0, n = 0;
      for (let a = 0; a < 24; a += 2) {
        const e0 = ARI[a], e1 = ARI[a + 1], a0 = v[e0], a1 = v[e1];
        if ((a0 < 0) === (a1 < 0)) continue;
        const t = a0 / (a0 - a1);
        px += EX[e0] + (EX[e1] - EX[e0]) * t; py += EY[e0] + (EY[e1] - EY[e0]) * t; pz += EZ[e0] + (EZ[e1] - EZ[e0]) * t; n++;
      }
      vid[q] = pos.length / 3;
      pos.push(x0 + (i + px / n) * h, y0 + (j + py / n) * h, z0 + (k + pz / n) * h);
    }
  }
  // Qué tan arriba del terreno queda cada vértice: lo que asoma al aire libre no se dibuja
  const nv = pos.length / 3, sobre = new Float32Array(nv);
  for (let i = 0; i < nv; i++) sobre[i] = pos[i * 3 + 1] - altura(pos[i * 3], -pos[i * 3 + 2]);
  const idx = [], LABIO = 0.75;
  const cuad = (a, b, d, e) => {
    if (a < 0 || b < 0 || d < 0 || e < 0) return;
    if (sobre[a] > LABIO && sobre[b] > LABIO && sobre[d] > LABIO && sobre[e] > LABIO) return;
    idx.push(a, b, d, a, d, e);
  };
  for (let jb = 0; jb < by; jb++) for (let kb = 0; kb < bz; kb++) for (let ib = 0; ib < bx; ib++) {
    if (!activo[ib + bx * (kb + bz * jb)]) continue;
    const i1 = Math.min(nx - 1, ib * B + B), j1 = Math.min(ny - 1, jb * B + B), k1 = Math.min(nz - 1, kb * B + B);
    for (let j = Math.max(1, jb * B); j < j1; j++) for (let k = Math.max(1, kb * B); k < k1; k++) for (let i = Math.max(1, ib * B); i < i1; i++) {
      const q = i + nx * (k + nz * j), g0 = G[q] < 0;
      if (g0 !== (G[q + sx] < 0)) cuad(vid[q - sy - sz], vid[q - sz], vid[q], vid[q - sy]);
      if (g0 !== (G[q + sy] < 0)) cuad(vid[q - sx - sz], vid[q - sz], vid[q], vid[q - sx]);
      if (g0 !== (G[q + sz] < 0)) cuad(vid[q - sx - sy], vid[q - sy], vid[q], vid[q - sx]);
    }
  }
  // Compacta (quita vértices sin usar), saca normales del gradiente y orienta las caras hacia el aire
  const mapa = new Int32Array(nv).fill(-1), P = [], N = [];
  const g = [0, 0, 0];
  for (let t = 0; t < idx.length; t++) {
    const a = idx[t];
    if (mapa[a] < 0) {
      mapa[a] = P.length / 3;
      const x = pos[a * 3], y = pos[a * 3 + 1], z = pos[a * 3 + 2];
      gradiente(c, x, y, z, g);
      const l = Math.hypot(g[0], g[1], g[2]) || 1;
      P.push(x, y, z); N.push(-g[0] / l, -g[1] / l, -g[2] / l);
    }
    idx[t] = mapa[a];
  }
  for (let t = 0; t < idx.length; t += 3) {
    const a = idx[t] * 3, b = idx[t + 1] * 3, d = idx[t + 2] * 3;
    const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], wx = P[d] - P[a], wy = P[d + 1] - P[a + 1], wz = P[d + 2] - P[a + 2];
    const cx = uy * wz - uz * wy, cy = uz * wx - ux * wz, cz = ux * wy - uy * wx;
    if (cx * (N[a] + N[b] + N[d]) + cy * (N[a + 1] + N[b + 1] + N[d + 1]) + cz * (N[a + 2] + N[b + 2] + N[d + 2]) < 0) { const s = idx[t + 1]; idx[t + 1] = idx[t + 2]; idx[t + 2] = s; }
  }
  return { P, N, idx };
}

// ── Luz horneada: cuánta claridad de las bocas y tragaluces alcanza cada punto ──────────────
function inundaDeLuz(c) {
  const { G, nx, ny, nz, h } = c, hx = ((nx - 1) >> 1) + 1, hy = ((ny - 1) >> 1) + 1, hz = ((nz - 1) >> 1) + 1, hc = h * 2;
  const d = new Float32Array(hx * hy * hz).fill(1e9), aire = new Uint8Array(hx * hy * hz);
  for (let j = 0; j < hy; j++) for (let k = 0; k < hz; k++) for (let i = 0; i < hx; i++) {
    if (G[2 * i + nx * (2 * k + nz * 2 * j)] >= 0) continue;
    const q = i + hx * (k + hz * j);
    aire[q] = 1;
    if (c.y0 + j * hc > altura(c.x0 + i * hc, -(c.z0 + k * hc)) - 0.6) d[q] = 0;      // aire a cielo abierto: de aquí sale la luz
  }
  const vec = [];
  for (let dj = -1; dj <= 1; dj++) for (let dk = -1; dk <= 1; dk++) for (let di = -1; di <= 1; di++) {
    if (dj < 0 || (dj === 0 && (dk < 0 || (dk === 0 && di < 0)))) vec.push([di + hx * (dk + hz * dj), Math.hypot(di, dj, dk) * hc]);
  }
  for (let pasada = 0; pasada < 3; pasada++) {
    for (let j = 1; j < hy - 1; j++) for (let k = 1; k < hz - 1; k++) for (let i = 1, q = 1 + hx * (k + hz * j); i < hx - 1; i++, q++) {
      if (!aire[q]) continue;
      let m = d[q];
      for (let v = 0; v < 13; v++) { const e = d[q + vec[v][0]] + vec[v][1]; if (e < m) m = e; }
      d[q] = m;
    }
    for (let j = hy - 2; j > 0; j--) for (let k = hz - 2; k > 0; k--) for (let i = hx - 2, q = hx - 2 + hx * (k + hz * j); i > 0; i--, q--) {
      if (!aire[q]) continue;
      let m = d[q];
      for (let v = 0; v < 13; v++) { const e = d[q - vec[v][0]] + vec[v][1]; if (e < m) m = e; }
      d[q] = m;
    }
  }
  Object.assign(c, { dLuz: d, hx, hy, hz });
}
/** Claridad del cielo (0–1) que llega a un punto de la cueva. */
function claridad(c, x, y, z) {
  const hc = c.h * 2, fx = fija((x - c.x0) / hc, 0, c.hx - 1.001), fy = fija((y - c.y0) / hc, 0, c.hy - 1.001), fz = fija((z - c.z0) / hc, 0, c.hz - 1.001);
  const ix = fx | 0, iy = fy | 0, iz = fz | 0, tx = fx - ix, ty = fy - iy, tz = fz - iz, d = c.dLuz;
  let sw = 0, sd = 0;
  for (let e = 0; e < 8; e++) {
    const v = d[ix + (e & 1) + c.hx * (iz + ((e >> 2) & 1) + c.hz * (iy + ((e >> 1) & 1)))];
    if (v > 1e8) continue;
    const w = ((e & 1) ? tx : 1 - tx) * ((e & 2) ? ty : 1 - ty) * ((e & 4) ? tz : 1 - tz) + 1e-4;
    sw += w; sd += w * v;
  }
  return sw > 0 ? Math.exp(-(sd / sw) / c.lambda) : 0;
}
/** Luz horneada de un punto con normal: [claridad del cielo, oclusión, brillo 1 (agua/brasa), brillo 2 (hongos)]. */
function luzDe(c, x, y, z, nx, ny, nz, o) {
  let L = claridad(c, x + nx, y + ny, z + nz);
  for (const s of c.pozos) {                                 // mancha de luz bajo cada tragaluz
    const dh = Math.hypot(x - s.x, z - s.z);
    if (dh < s.r * 3 && y < s.y) L += 0.75 * suave(s.r * 3, s.r * 0.8, dh) * Math.max(0, ny * 0.7 + 0.3);
  }
  const ao = 0.3 + 0.7 * Math.pow(fija(-muestra(c, x + nx * 1.8, y + ny * 1.8, z + nz * 1.8) / 1.8, 0, 1), 0.8);
  let b1 = 0, b2 = 0;
  for (const s of c.brillosXYZ) {
    const dx = s.x - x, dy = s.y - y, dz = s.z - z, dd = Math.hypot(dx, dy, dz);
    if (dd > s.r) continue;
    const k = 1 - dd / s.r, cara = 0.45 + 0.55 * Math.max(0, (dx * nx + dy * ny + dz * nz) / (dd + 1e-3));
    if (s.canal === 2) b1 += s.f * k * k * cara; else b2 += s.f * k * k * cara;
  }
  if (c.nivel !== undefined) {                               // el lago alumbra desde abajo: más a lo que mira hacia el agua
    const dh = Math.hypot(x - c.lagoO.x, z - c.lagoO.z), sobreAgua = Math.max(0, y - c.nivel);
    b1 += 1.15 * Math.exp(-sobreAgua / 15) * Math.exp(-Math.max(0, dh - c.radioLago) / 13) * (0.55 + 0.45 * Math.max(0, -ny * 0.8 + 0.25 + 0.6 * Math.exp(-sobreAgua / 3)));
  }
  o[0] = Math.min(1.5, L); o[1] = ao; o[2] = b1; o[3] = b2;
  return o;
}

// ── Constructor de mallas sueltas (estalactitas, raíces, hongos…) con la misma luz horneada ─
class Malla {
  constructor() { this.p = []; this.n = []; this.l = []; this.m = []; this.i = []; }
  get nv() { return this.p.length / 3; }
  /** Tubo por una lista de puntos {x,y,z,r,(mx,my)}; `luz(x,y,z,nx,ny,nz,o)` da la luz horneada. */
  tubo(pts, lados, luz, tapa = true) {
    const o = [0, 0, 0, 0], base = this.nv, baja = pts[pts.length - 1].y < pts[0].y;       // si el tubo baja, las caras se voltean para que miren afuera
    for (let k = 0; k < pts.length; k++) {
      const p = pts[k];
      for (let s = 0; s < lados; s++) {
        const a = s / lados * Math.PI * 2 + (p.giro || 0), cx = Math.cos(a), cz = Math.sin(a);
        const rr = p.r * (p.lob ? 1 + p.lob * Math.sin(a * 3 + p.fase) + p.lob * 0.6 * Math.sin(a * 5 - p.fase * 1.7 + p.y * 1.3) : 1), x = p.x + cx * rr, z = p.z + cz * rr;
        luz(x, p.y, z, cx, p.ny || 0, cz, o);
        this.p.push(x, p.y, z); this.n.push(cx, p.ny || 0, cz); this.l.push(o[0], o[1], o[2], o[3]); this.m.push(p.mx || 0, p.my || 0);
      }
    }
    for (let k = 0; k < pts.length - 1; k++) for (let s = 0; s < lados; s++) {
      const a = base + k * lados + s, b = base + k * lados + (s + 1) % lados, d = a + lados, e = b + lados;
      if (baja) this.i.push(a, b, d, b, e, d); else this.i.push(a, d, b, b, d, e);
    }
    if (tapa) {                                                // punta
      const u = pts[pts.length - 1], v = this.nv;
      luz(u.x, u.y, u.z, 0, u.punta || -1, 0, o);
      this.p.push(u.x, u.y + (u.punta || -1) * u.r * 1.5, u.z); this.n.push(0, u.punta || -1, 0); this.l.push(o[0], o[1], o[2], o[3]); this.m.push(u.mx || 0, u.my || 0);
      const f = base + (pts.length - 1) * lados;
      for (let s = 0; s < lados; s++) baja ? this.i.push(f + s, f + (s + 1) % lados, v) : this.i.push(f + s, v, f + (s + 1) % lados);
    }
  }
  geo() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('aLuz', new THREE.Float32BufferAttribute(this.l, 4));
    if (this.m.some(v => v !== 0)) g.setAttribute('aMece', new THREE.Float32BufferAttribute(this.m, 2));
    g.setIndex(this.i);
    g.computeBoundingSphere();
    return g;
  }
}

// ── Material de cueva: no usa las luces de la escena (bajo tierra el sol no llega); todo es luz horneada ─
const GLSL_RUIDO = `
  float h31(vec3 p){ p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }
  float vn3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
    return mix(mix(mix(h31(i), h31(i+vec3(1,0,0)), f.x), mix(h31(i+vec3(0,1,0)), h31(i+vec3(1,1,0)), f.x), f.y),
               mix(mix(h31(i+vec3(0,0,1)), h31(i+vec3(1,0,1)), f.x), mix(h31(i+vec3(0,1,1)), h31(i+vec3(1,1,1)), f.x), f.y), f.z); }`;

function materialCueva(comun, c, o = {}) {
  const defines = {};
  for (const k of ['RAIZ', 'ESPEJO', 'HOJA', 'HONGO', 'INSTANCIAS']) if (o[k]) defines[k] = 1;
  const u = {
    ...comun,
    uTinte: { value: new THREE.Color(...c.tinte).multiplyScalar(c.roca === 'volcanica' ? 0.66 : 0.78) }, uNiebla: { value: new THREE.Color(...c.niebla) }, uDens: { value: c.densidad },
    uColB1: { value: new THREE.Color(...(c.colB1 || [0.2, 0.9, 0.8])) }, uColB2: { value: new THREE.Color(...(c.colB2 || [0.25, 1.0, 0.7])) },
    uNivel: { value: c.nivel ?? -1e4 }, tRoca: { value: comun.tCaliza.value },
    uMapa: { value: o.mapa || null }, uMusgo: { value: c.musgo ?? 0 }, uCalcita: { value: c.calcita ?? 0 }, uGrietas: { value: c.grietas ?? 0 },
  };
  return new THREE.ShaderMaterial({
    uniforms: u, defines, side: THREE.DoubleSide, fog: false,
    vertexShader: `
      attribute vec4 aLuz;
      attribute vec2 aMece;                                   // raíz: cuánto se mece y su fase · piedra: x = 1 si la hizo la gota
      #ifdef INSTANCIAS
        attribute vec4 aLuzI;
      #endif
      uniform float uT, uNivel;
      varying vec3 vP, vW, vN; varying vec4 vLuz; varying vec2 vUv; varying float vGota;
      void main(){
        vGota = aMece.x;
        vec3 p = position, n = normal;
        vUv = uv;
        #ifdef USE_INSTANCING
          p = (instanceMatrix * vec4(p, 1.0)).xyz; n = mat3(instanceMatrix) * n;
        #endif
        #ifdef INSTANCIAS
          vLuz = aLuzI;
        #else
          vLuz = aLuz;
        #endif
        #ifdef RAIZ
          p.xz += vec2(sin(uT * 0.62 + aMece.y), cos(uT * 0.47 + aMece.y * 1.7)) * aMece.x;
        #endif
        #ifdef HOJA
          p.xz += vec2(sin(uT * 0.9 + p.x * 0.7), cos(uT * 0.7 + p.z * 0.6)) * 0.03 * position.y;
        #endif
        vP = p; vN = n;
        vec4 w = modelMatrix * vec4(p, 1.0);
        #ifdef ESPEJO
          float hondo = max(0.0, uNivel - w.y);                // el reflejo tiembla más cuanto más lejos del agua
          w.xz += vec2(sin(uT * 1.3 + w.y * 2.1 + w.z * 0.6), cos(uT * 1.1 + w.y * 1.7 + w.x * 0.6)) * min(0.22, 0.012 * hondo + 0.02);
        #endif
        vW = w.xyz;
        gl_Position = projectionMatrix * viewMatrix * w;
      }`,
    fragmentShader: `
      precision highp float;
      uniform sampler2D tRoca, tRocaN, tArena, tAlt, uMapa;
      uniform vec3 uSol, uColSol, uCielo, uTinte, uNiebla, uColB1, uColB2;
      uniform float uT, uDens, uLinterna, uAmb, uBio, uNivel, uLadoAlt, uDia, uMusgo, uCalcita, uGrietas;
      varying vec3 vP, vW, vN; varying vec4 vLuz; varying vec2 vUv; varying float vGota;
      ${GLSL_RUIDO}
      void main(){
        float labio = 0.0;
        #ifdef ESPEJO
          if (vP.y < uNivel + 0.03) discard;
        #else
          if (vP.y < uNivel - 0.55) discard;                    // bajo el agua honda no hay fondo: ahí se ve el reflejo
          #if !defined(HOJA) && !defined(HONGO)
            float hT = texture2D(tAlt, vec2(vP.x, -vP.z) / uLadoAlt + 0.5).r;
            if (vP.y > hT + 0.16) discard;                       // lo que asoma del terreno se recorta: queda un labio de piedra
            labio = 1.0 - smoothstep(0.0, 1.7, hT - vP.y);      // y ese labio recibe la luz de afuera, como el suelo que lo rodea
          #endif
        #endif
        vec3 N = normalize(vN);
        if (!gl_FrontFacing) N = -N;
        vec3 aC = cameraPosition - vW; float dist = length(aC); vec3 V = aC / dist;
        float L = vLuz.x, ao = vLuz.y;
        vec3 alb; vec3 Np = N; float brilloProp = 0.0; float mojado = 0.0; vec3 brasa = vec3(0.0);
        #if defined(HOJA)
          vec4 hoja = texture2D(uMapa, vUv);
          if (hoja.a < 0.4) discard;
          alb = hoja.rgb * vec3(1.15, 1.25, 1.0) * (0.75 + 0.5 * vn3(vP * 0.8)); ao = mix(ao, 1.0, 0.35);
          Np = normalize(N + vec3(0.0, 0.6, 0.0));
        #elif defined(HONGO)
          float sombrero = smoothstep(0.58, 0.9, vUv.y), lamina = smoothstep(0.2, 0.42, vUv.y) * (1.0 - smoothstep(0.55, 0.7, vUv.y));
          float raya = 0.55 + 0.45 * sin(vUv.x * 6.2832 * 28.0), mota = smoothstep(0.62, 0.72, vn3(vP * 90.0));
          alb = mix(vec3(0.62, 0.56, 0.44), mix(vec3(0.16, 0.34, 0.33), vec3(0.55, 0.75, 0.66), mota), sombrero);
          float canto = pow(1.0 - abs(dot(N, V)), 2.0);                                  // la carne es translúcida: brilla en el borde
          brilloProp = (lamina * (0.45 + 0.55 * raya) + sombrero * (0.10 + 0.55 * canto + 0.25 * mota) + (1.0 - sombrero) * (1.0 - lamina) * 0.16 * vUv.y * 5.0) * (0.82 + 0.18 * sin(uT * 0.9 + vP.x * 3.0 + vP.z * 5.0));
        #elif defined(RAIZ)
          float veta = vn3(vec3(vP.x * 9.0, vP.y * 1.3, vP.z * 9.0));
          vec3 wr = pow(abs(N), vec3(3.0)); wr /= wr.x + wr.y + wr.z;
          float corteza = texture2D(tRoca, vec2(vP.z * 1.6, vP.y * 0.34)).g * (wr.x + wr.y) + texture2D(tRoca, vec2(vP.x * 1.6, vP.y * 0.34)).g * wr.z;     // la piedra estirada a lo largo se lee como corteza fibrosa
          alb = mix(vec3(0.17, 0.12, 0.08), vec3(0.42, 0.33, 0.23), veta) * (0.35 + 1.5 * corteza) * (0.75 + 0.5 * vn3(vP * 2.0));
          alb = mix(alb, vec3(0.12, 0.17, 0.06), smoothstep(0.55, 0.8, vn3(vP * vec3(1.7, 0.6, 1.7))) * smoothstep(0.05, 0.4, L) * 0.7);
          Np = normalize(N + 0.5 * vec3(vn3(vP * vec3(14.0, 2.0, 14.0)) - 0.5, 0.0, vn3(vP * vec3(14.0, 2.0, 14.0) + 7.0) - 0.5));
        #else
          // Roca en tres proyecciones (sin costuras), a dos escalas
          vec3 w = pow(abs(N), vec3(5.0)); w /= (w.x + w.y + w.z);
          vec3 ax = texture2D(tRoca, vP.zy / 4.6).rgb, ay = texture2D(tRoca, vP.xz / 4.6).rgb, az = texture2D(tRoca, vP.xy / 4.6).rgb;
          alb = ax * w.x + ay * w.y + az * w.z;
          float gran = vn3(vP * 0.11) * 0.6 + vn3(vP * 0.37) * 0.4;
          alb *= uTinte * (0.72 + 0.56 * gran);
          alb *= 0.90 + 0.10 * sin(vP.y * 2.3 + gran * 9.0);    // vetas horizontales de la piedra
          // De cerca: la misma piedra cuatro veces más fina (grano nítido a un palmo)
          float cerca = 1.0 - smoothstep(5.0, 22.0, dist);
          vec3 fina = texture2D(tRoca, vP.zy / 1.07).rgb * w.x + texture2D(tRoca, vP.xz / 1.07).rgb * w.y + texture2D(tRoca, vP.xy / 1.07).rgb * w.z;
          alb *= mix(1.0, clamp(dot(fina, vec3(0.333)) * 1.75 + 0.12, 0.35, 1.8), 0.75 * cerca);
          // Cortinas de calcita: el agua bajó siglos por aquí y dejó pliegues crema que brillan
          float pared = 1.0 - smoothstep(0.45, 0.8, N.y);
          float pliegue = vn3(vec3(vP.x * 2.1, vP.y * 0.16, vP.z * 2.1) + gran * 1.2), hilo = vn3(vec3(vP.x * 7.0, vP.y * 0.45, vP.z * 7.0));
          float calcita = uCalcita * pared * smoothstep(0.46, 0.72, vn3(vP * vec3(0.17, 0.05, 0.17) + 3.0) + 0.18 * pliegue);
          #ifndef RAIZ
            calcita = max(calcita, vGota * (0.55 + 0.4 * hilo) * step(0.01, uCalcita));
          #endif
          alb = mix(alb, mix(vec3(0.50, 0.36, 0.21), vec3(0.86, 0.77, 0.61), smoothstep(0.2, 0.8, pliegue * 0.7 + hilo * 0.3)), calcita * 0.85);
          vec3 nx = texture2D(tRocaN, vP.zy / 4.6).xyz * 2.0 - 1.0, ny = texture2D(tRocaN, vP.xz / 4.6).xyz * 2.0 - 1.0, nz = texture2D(tRocaN, vP.xy / 4.6).xyz * 2.0 - 1.0;
          Np = normalize(N + (vec3(0.0, nx.y, nx.x) * w.x + vec3(ny.x, 0.0, ny.y) * w.y + vec3(nz.x, nz.y, 0.0) * w.z) * 1.1);
          vec3 fx = texture2D(tRocaN, vP.zy / 1.07).xyz * 2.0 - 1.0, fy = texture2D(tRocaN, vP.xz / 1.07).xyz * 2.0 - 1.0, fz = texture2D(tRocaN, vP.xy / 1.07).xyz * 2.0 - 1.0;
          Np = normalize(Np + (vec3(0.0, fx.y, fx.x) * w.x + vec3(fy.x, 0.0, fy.y) * w.y + vec3(fz.x, fz.y, 0.0) * w.z) * 0.9 * cerca * (1.0 - 0.7 * calcita));
          {   // relieve de los pliegues, con derivadas de pantalla
            float alt = (pliegue * 0.16 + hilo * 0.035) * calcita + 0.05 * gran;
            vec3 sx = dFdx(vP), sy = dFdy(vP), r1 = cross(sy, N), r2 = cross(N, sx);
            float det = dot(sx, r1);
            vec3 gr = sign(det) * (dFdx(alt) * r1 + dFdy(alt) * r2);
            Np = normalize(abs(det) * Np - clamp(gr, -1.2 * abs(det), 1.2 * abs(det)));
          }
          // Piso: tierra y arena fina donde se camina; musgo donde entra claridad; piedra mojada cerca del agua
          float piso = smoothstep(0.62, 0.9, N.y);
          vec3 tierra = texture2D(tArena, vP.xz / 2.7).rgb;
          float orilla = uNivel > -1e3 ? 1.0 - smoothstep(0.5, 3.4, vP.y - uNivel) : 0.0;
          tierra = mix(tierra * vec3(0.50, 0.40, 0.30), tierra * vec3(1.15, 1.05, 0.86), orilla);
          alb = mix(alb, tierra, piso * (0.55 + 0.45 * orilla) * smoothstep(0.25, 0.6, gran + 0.25 + orilla));
          float musgo = smoothstep(0.10, 0.5, L) * smoothstep(-0.2, 0.6, N.y) * smoothstep(0.35, 0.7, vn3(vP * 0.55) + 0.15) * uMusgo;
          alb = mix(alb, vec3(0.13, 0.22, 0.06) * (0.7 + 0.6 * gran), musgo * 0.75);
          mojado = max(max(orilla * 0.8, smoothstep(0.5, 0.75, vn3(vP * 0.23 + 4.0)) * 0.7), calcita * 0.9);
          alb *= 1.0 - 0.30 * mojado * (1.0 - calcita);
          if (uGrietas > 0.5) {                                  // grietas de brasa viva: la costra se abre donde la roca aún quema
            float calor = smoothstep(0.10, 0.95, vLuz.z);
            vec3 qg = vP * 0.62 + 0.55 * vec3(vn3(vP * 0.9), vn3(vP * 0.9 + 11.0), vn3(vP * 0.9 + 23.0));
            float g1 = abs(vn3(qg) - 0.5), g2 = abs(vn3(qg * 2.3 + 5.0) - 0.5);
            float ancho = 0.004 + 0.034 * calor;
            float g = max(smoothstep(ancho, ancho * 0.15, g1), 0.75 * smoothstep(ancho * 0.8, 0.0, g2) * calor);
            float halo = smoothstep(0.16, 0.0, g1) * calor;
            float pulso = 0.78 + 0.22 * sin(uT * 0.9 + vn3(vP * 0.4) * 12.0);
            brasa = (vec3(1.0, 0.36, 0.06) * g * 3.4 + vec3(1.0, 0.75, 0.30) * g * g * calor * 3.0 + vec3(0.9, 0.12, 0.02) * halo * 0.35) * calor * pulso;
            alb *= 1.0 - 0.45 * calor * (1.0 - halo);
          }
        #endif
        // Luz: claridad del cielo que entra por las bocas, sol si le da, brillo del agua o la brasa, hongos, y la vista ya hecha a lo oscuro
        vec3 luz = uCielo * L * (0.62 + 0.38 * Np.y);
        luz += uColSol * L * L * max(dot(Np, uSol), 0.0);
        luz *= 1.0 + 0.6 * labio;
        luz += uAmb * ao * ao * vec3(0.55, 0.66, 0.80) * (0.7 + 0.3 * Np.y);
        float cau = 0.0;
        if (uNivel > -1e3) { vec3 q = vec3(vP.xz * 0.35, uT * 0.35); cau = pow(0.5 + 0.5 * sin(6.283 * (vn3(q) + vn3(q * 2.1 + 7.0) * 0.5)), 3.0); }
        luz += uColB1 * vLuz.z * (0.75 + 0.9 * cau) * ao;
        luz += uColB2 * vLuz.w * uBio * (0.55 + 0.45 * dot(Np, V)) * (0.94 + 0.06 * sin(uT * 6.0 + vP.x * 0.8));
        luz += uLinterna * vec3(1.0, 0.88, 0.72) * (0.12 + 0.88 * pow(max(dot(Np, V), 0.0), 1.4)) * ao / (1.0 + dist * dist / 60.0);
        vec3 col = alb * luz;
        // Destello de la roca mojada hacia quien mira
        float esp = pow(max(dot(reflect(-V, Np), V), 0.0), 60.0) * mojado, rasante = pow(1.0 - max(dot(Np, V), 0.0), 4.0) * mojado;
        col += esp * (uLinterna * 0.16 + uColB1 * vLuz.z * 0.6 + uColB2 * vLuz.w * uBio * 0.6 + uCielo * L * 0.5);
        col += rasante * (uColB1 * vLuz.z * 0.35 + uColB2 * vLuz.w * uBio * 0.3 + uCielo * L * 0.25);
        col += brasa * uBio;
        #ifdef HONGO
          col += uColB2 * brilloProp * (0.10 + 0.55 * uBio);
        #endif
        float f = 1.0 - exp(-dist * uDens);
        col = mix(col, uNiebla * (1.0 + 14.0 * L * uDia) + uColB1 * 0.012 * step(-1e3, uNivel), f);
        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
}

// Distancia en planta de un punto al recorrido de la cueva (para dejar libre el paso)
function distRuta(c, x, z) {
  let m = 1e9;
  for (let i = 0; i + 1 < c.recorrido.length; i++) {
    const ax = c.recorrido[i][0], az = -c.recorrido[i][1], bx = c.recorrido[i + 1][0], bz = -c.recorrido[i + 1][1];
    const dx = bx - ax, dz = bz - az, t = fija(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1), 0, 1);
    m = Math.min(m, Math.hypot(x - ax - dx * t, z - az - dz * t));
  }
  return m;
}

// ── Montaje ─────────────────────────────────────────────────────────────────────────────────
export async function monta(mundo) {
  const t0 = performance.now();
  const cal = mundo.calidad?.nombre || 'alta';
  const CELDA = cal === 'baja' ? 1.05 : cal === 'media' ? 0.9 : 0.78;
  const DENS = cal === 'baja' ? 0.5 : cal === 'media' ? 0.75 : 1;
  const terreno = mundo.capas.terreno?.terreno;
  const cuevas = defineCuevas();
  const grupo = new THREE.Group();
  grupo.name = 'cuevas';
  mundo.escena.add(grupo);

  const tex = (ruta, srgb = true) => { return textura(ruta, { color: srgb, anisotropia: 4 }); };
  const tu = terreno?.u;
  const comun = {
    tCaliza: { value: tu?.tPena.value || tex('./tex/escaneo/roca.webp') }, // roca escaneada, neutra: el color lo pone `tinte`
    tRocaN: { value: tu?.nPena.value || tex('./tex/escaneo/roca_n.webp', false) }, tArena: { value: tu?.tArena.value || tex('./tex/arena.jpg') },
    tAlt: { value: D.texAlturas }, uLadoAlt: { value: 2 * D.meta.media + D.meta.paso },
    uT: { value: 0 }, uSol: { value: new THREE.Vector3(0, 1, 0) }, uColSol: { value: new THREE.Color() }, uCielo: { value: new THREE.Color() },
    uLinterna: { value: 0.3 }, uAmb: { value: 0.03 }, uBio: { value: 1 }, uDia: { value: 1 },
  };

  const bocas = [], fuentes = [], secretas = [];
  const m4 = new THREE.Matrix4(), v3 = new THREE.Vector3(), q4 = new THREE.Quaternion(), s3 = new THREE.Vector3();

  // Atlas de huecos del terreno: un mosaico por cueva
  const MOS = 256, atlas = new Uint8Array(MOS * 3 * MOS).fill(255), cajas = [];

  for (let ci = 0; ci < cuevas.length; ci++) {
    const c = cuevas[ci], ta = performance.now();
    const r = azarDe(4100 + ci * 37);
    preparaCampo(c);
    construyeReticula(c, CELDA);
    c.pozos = c.aire.filter(p => p.esPozo).map(p => ({ x: p.e, z: -p.n, r: p.r, y: altura(p.e, p.n) - 1.5, suelo: altura(p.e, p.n) }));
    c.brillosXYZ = (c.brillos || []).map(b => ({ x: b.e, y: b.h, z: -b.n, r: b.r, canal: b.canal, f: b.f }));
    inundaDeLuz(c);

    // Hueco en el terreno: donde la superficie cae dentro del aire de la cueva
    const ancho = c.x1 - c.x0, fondo = c.z1 - c.z0;
    let abiertos = 0;
    for (let j = 1; j < MOS - 1; j++) for (let i = 1; i < MOS - 1; i++) {
      const x = c.x0 + (i + 0.5) / MOS * ancho, z = c.z0 + (j + 0.5) / MOS * fondo;
      const g = muestra(c, x, altura(x, -z), z);
      atlas[j * MOS * 3 + ci * MOS + i] = Math.round(fija(0.5 + g / 16, 0, 1) * 255);
      if (g < -0.16) abiertos++;
    }
    cajas.push({ x0: c.x0, z0: c.z0, ancho, fondo });
    c.areaHueco = abiertos * (ancho / MOS) * (fondo / MOS);

    // Hongos que alumbran: se reparten antes de hornear la luz para que tiñan la roca de alrededor
    c.setas = [];
    for (const z of c.hongos || []) {
      const n = Math.round(z.cuantos * DENS);
      let grupoX = 0, grupoZ = 0, quedan = 0;
      for (let k = 0, intentos = 0; k < n && intentos < n * 12; intentos++) {
        if (quedan <= 0) { const a = r() * 6.283, d = Math.sqrt(r()) * z.r; grupoX = z.e + Math.cos(a) * d; grupoZ = -z.n + Math.sin(a) * d; quedan = 4 + (r() * 9 | 0); }
        const x = grupoX + (r() - 0.5) * 1.6, zz = grupoZ + (r() - 0.5) * 1.6;
        quedan--;
        // busca roca cerca: piso, o pared a la altura de la mano
        const y0 = (c.nivel ?? -1e9) + 0.4;
        let y = null;
        for (let yy = c.y0 + 1; yy < c.y1 - 1 && y === null; yy += 1.1) if (muestra(c, x, yy, zz) < -0.3) y = pisoDesde(c, x, yy, zz, 8);
        if (y === null || y < y0) continue;
        if (claridad(c, x, y + 1, zz) > 0.16) continue;                      // sólo en lo oscuro
        gradiente(c, x, y, zz);
        const l = Math.hypot(_g[0], _g[1], _g[2]) || 1;
        c.setas.push({ x, y, z: zz, nx: -_g[0] / l, ny: -_g[1] / l, nz: -_g[2] / l, s: 0.5 + r() * 1.1, f: r() * 6.283 });
        if (k % 3 === 0) c.brillosXYZ.push({ x, y: y + 0.25, z: zz, r: 2.6, canal: 3, f: 0.55 });
        k++;
      }
    }

    // Velas: racimos bajos a los lados del camino (y donde se pidan), antes de hornear para que doren la piedra
    c.velitas = [];
    {
      const rv = azarDe(7700 + ci * 13), canal = c.id === 'raices' ? 2 : 3, sitios = (c.velas || []).map(v => [v[0], v[1], 0]);
      let falta = 9;
      for (let k = 2; k < c.recorrido.length; k++) {
        const [ea, na] = c.recorrido[k - 1], [eb, nb] = c.recorrido[k], l = Math.hypot(eb - ea, nb - na);
        for (let q = falta; q < l; q += 10.5) { const t = q / l, lado = sitios.length % 2 ? 1 : -1; sitios.push([ea + (eb - ea) * t, na + (nb - na) * t, lado, -(nb - na) / l, (eb - ea) / l]); }
        falta = 4 + rv() * 4;
      }
      for (const [e, n, lado, le, ln] of sitios) {
        let x = e, z = -n, y = null;
        const yRef = (() => { for (let yy = c.y0 + 1; yy < c.y1 - 1; yy += 0.9) if (muestra(c, e, yy, -n) < -0.4) return yy; return null; })();
        if (yRef === null) continue;
        if (lado) for (let d = 0.8; d < 5; d += 0.2) { const xx = e + le * lado * d, zz = -(n + ln * lado * d); if (muestra(c, xx, yRef + 0.5, zz) > -0.42) break; x = xx; z = zz; }
        y = pisoDesde(c, x, yRef + 0.6, z, 6);
        if (y === null || y < (c.nivel ?? -1e9) + 0.05) continue;
        const cuantas = 3 + (rv() * 4 | 0);
        for (let k = 0; k < cuantas; k++) {
          const a = rv() * 6.283, d = k ? 0.10 + rv() * 0.26 : 0, vx = x + Math.cos(a) * d, vz = z + Math.sin(a) * d, vy = pisoDesde(c, vx, y + 0.6, vz, 3) ?? y;
          c.velitas.push({ x: vx, y: vy, z: vz, alto: 0.08 + rv() * 0.20, r: 0.028 + rv() * 0.018, f: rv() * 6.283 });
        }
        c.brillosXYZ.push({ x, y: y + 0.45, z, r: 6.2, canal, f: 1.25 });
      }
    }

    // Roca
    const liso = c.id === 'lago' ? { G: c.G, activo: c.activo } : null; if (liso) Object.assign(c, c.conNicho = tallaNicho(c));
    const { P, N, idx } = mallaDeRoca(c); if (liso) { c.idxTapa = apartaTapa(P, idx); Object.assign(c, liso); }
    const enNicho = (x, z) => liso && x > 37.5 && z > 545.5 && z < 552.5;          // ahí no cuelga nada: por el nicho se pasa
    const M = new Malla();
    M.p = P; M.n = N; M.i = idx; M.l = new Array(P.length / 3 * 4); M.m = new Array(P.length / 3 * 2).fill(0);
    const o = [0, 0, 0, 0];
    for (let i = 0, nv = P.length / 3; i < nv; i++) {
      luzDe(c, P[i * 3], P[i * 3 + 1], P[i * 3 + 2], N[i * 3], N[i * 3 + 1], N[i * 3 + 2], o);
      M.l[i * 4] = o[0]; M.l[i * 4 + 1] = o[1]; M.l[i * 4 + 2] = o[2]; M.l[i * 4 + 3] = o[3];
    }
    const luz = (x, y, z, nx, ny, nz, oo) => luzDe(c, x, y, z, nx, ny, nz, oo);

    // Estalactitas y estalagmitas, en racimos
    const nEst = Math.round((c.id === 'crater' ? 220 : 520) * DENS);
    c.puntas = [];
    for (let k = 0, intentos = 0; k < nEst && intentos < nEst * 20; intentos++) {
      const x = c.x0 + 3 + r() * (c.x1 - c.x0 - 6), z = c.z0 + 3 + r() * (c.z1 - c.z0 - 6);
      if (vn(x * 0.12, 1.7, z * 0.12) < -0.05) continue;
      let ya = null;
      for (let yy = c.y0 + 1.2; yy < c.y1 - 1 && ya === null; yy += 1.3) if (muestra(c, x, yy, z) < -0.4) ya = yy;
      if (ya === null) continue;
      const yt = techoDesde(c, x, ya, z), yp = pisoDesde(c, x, ya, z);
      if (yt === null || yp === null || yt - yp < 2.6 || yt > altura(x, -z) - 1.2) continue;
      gradiente(c, x, yt, z);
      if (_g[1] / (Math.hypot(_g[0], _g[1], _g[2]) || 1) < 0.55) continue;            // sólo donde el techo mira hacia abajo
      const alto = yt - yp, grande = r() < 0.10, cerca = distRuta(c, x, z);
      // Proporción de piedra que gotea: gruesa arriba, nunca un palo; y sobre el paso, que deje caminar erguido
      let largo = (grande ? 1.6 + r() * 3.4 : 0.3 + r() * r() * 1.9) * (0.75 + alto / 24);
      largo = Math.min(largo, alto * 0.5, cerca < 3.2 ? Math.max(0.25, alto - 2.9) : 99);
      const rad = 0.05 + largo * (0.075 + r() * 0.075);
      // Crece por capas: arranca abierta como falda del techo, baja con anillos y costillas y remata en popote
      const dx = (r() - 0.5) * 0.10, dz = (r() - 0.5) * 0.10, pts = [], giro = r() * 6, fase = r() * 6.28, filas = largo > 1.4 ? 12 : largo > 0.7 ? 8 : 5, lados = largo > 1.4 ? 12 : largo > 0.7 ? 8 : 6;
      for (let s = 0; s <= filas; s++) {
        const t = s / filas, falda = 0.9 * Math.exp(-t * 9), cuerpo = Math.pow(1 - t, 1.15) * 0.92 + 0.07, anillo = 1 + 0.10 * Math.sin(t * largo * 9 + fase) + 0.10 * vn(x * 3 + s * 0.7, t * 5, z * 3);
        pts.push({ x: x + dx * largo * t, y: yt + 0.35 - (largo + 0.35) * t, z: z + dz * largo * t, r: rad * (cuerpo + falda) * anillo, ny: -0.22 - 0.5 * Math.exp(-t * 9), giro, lob: 0.13 * (1 - t), fase, mx: 1 });
      }
      if (!enNicho(x, z)) M.tubo(pts, lados, luz);
      if (largo > 1.2) for (let h = 0, nh = 2 + (r() * 4 | 0); h < nh; h++) {                      // hijas alrededor: nunca crecen solas
        const a = r() * 6.28, d = rad * (1.3 + r() * 1.6), hx = x + Math.cos(a) * d, hz = z + Math.sin(a) * d, hl = largo * (0.15 + r() * 0.35), hr = 0.035 + hl * 0.07, hy = techoDesde(c, hx, yt - 1.2, hz);
        if (hy === null || Math.abs(hy - yt) > 1.2) continue;
        if (!enNicho(hx, hz)) M.tubo([0, 0.12, 0.35, 0.65, 1].map(t => ({ x: hx, y: hy + 0.25 - (hl + 0.25) * t, z: hz, r: hr * (Math.pow(1 - t, 1.1) * 0.9 + 0.08 + 0.8 * Math.exp(-t * 9)), ny: -0.25, giro: a, mx: 1 })), 6, luz);
      }
      c.puntas.push({ x, y: yt - largo, z });
      const enPlaya = c.id === 'lago' && z > 546 && z < 568 && Math.abs(x - 18) < 17;
      if (r() < 0.4 && cerca > 2.8 && !enPlaya && (c.nivel === undefined || yp > c.nivel + 0.1)) {   // la gota de abajo también hizo su montículo (nunca en medio del paso)
        const la = Math.min(alto * 0.3, 0.25 + largo * (0.3 + r() * 0.6)), ra = 0.10 + la * (0.17 + r() * 0.10), pt2 = [], fs = la > 0.8 ? 11 : 7;
        for (let s = 0; s <= fs; s++) {                                   // platos apilados y cabeza redonda: la gota salpica al caer
          const t = s / fs, plato = 1 + 0.13 * Math.sin(t * la * 11 + fase) + 0.12 * vn(x * 2 + s, 3.1, z * 2), pie = 0.75 * Math.exp(-t * 7), cabeza = Math.sqrt(Math.max(0.02, 1 - Math.pow(fija((t - 0.72) / 0.29, 0, 1), 2)));
          pt2.push({ x, y: yp - 0.3 + (la + 0.3) * t, z, r: ra * (0.78 - 0.34 * t + pie) * plato * cabeza, ny: 0.30 + 0.6 * Math.exp(-t * 7) + 0.8 * fija((t - 0.8) / 0.2, 0, 1), giro, punta: 0.4, lob: 0.10 * (1 - t), fase, mx: 1 });
        }
        if (!enNicho(x, z)) M.tubo(pt2, la > 0.8 ? 12 : 8, luz);
      }
      k++;
    }
    const geo = M.geo();
    c.mat = materialCueva(comun, c);
    c.malla = new THREE.Mesh(geo, c.mat);
    c.malla.name = c.nombre;
    c.grupo = new THREE.Group();                 // lo que sólo se ve estando cerca (raíces, hongos, agua, haces…)
    grupo.add(c.malla, c.grupo);
    if (liso) { const g = new THREE.BufferGeometry(); for (const a in geo.attributes) g.setAttribute(a, geo.attributes[a]); g.setIndex(c.idxTapa); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(PUERTA + 1, 23, 548), 6); c.tapa = new THREE.Mesh(g, c.mat); c.malla.add(c.tapa); }
    c.centro = new THREE.Vector3((c.x0 + c.x1) / 2, (c.y0 + c.y1) / 2, (c.z0 + c.z1) / 2);
    c.radio = Math.hypot(c.x1 - c.x0, c.z1 - c.z0) / 2;
    c.tris = geo.index.count / 3;
    c.ms = performance.now() - ta;
    c.azar = r;
    c.luz = luz;
    await new Promise(res => setTimeout(res, 0));
  }

  // El terreno se abre
  const texHuecos = new THREE.DataTexture(atlas, MOS * 3, MOS, THREE.RedFormat, THREE.UnsignedByteType);
  texHuecos.magFilter = texHuecos.minFilter = THREE.LinearFilter;
  texHuecos.needsUpdate = true;
  terreno?.fijaHuecos(texHuecos, cajas);

  // ── Dentro de cada cueva ──────────────────────────────────────────────────────────────────
  const animados = [];                           // materiales con reloj propio
  const haces = [];
  const [raices, crater, lago] = cuevas;

  for (const c of cuevas) {
    const r = c.azar;
    // Hongos bioluminiscentes
    if (c.setas.length) {
      // perfil torneado: pie que se adelgaza, laminillas por debajo, borde y campana. uv.y: 0 pie · 0.5 laminillas · 1 sombrero; uv.x: vuelta
      const g = new THREE.BufferGeometry(), p = [], n = [], uv = [], ix = [], L = 12;
      const PERFIL = [[0.021, -0.02, 0], [0.013, 0.03, 0], [0.011, 0.075, 0.1], [0.020, 0.086, 0.4], [0.055, 0.076, 0.5], [0.083, 0.060, 0.55], [0.090, 0.060, 0.8], [0.086, 0.076, 0.95], [0.070, 0.098, 1], [0.045, 0.114, 1], [0.020, 0.122, 1], [0.001, 0.125, 1]];
      PERFIL.forEach(([rp, y, z], a) => {
        const A = PERFIL[Math.max(0, a - 1)], B = PERFIL[Math.min(PERFIL.length - 1, a + 1)], tx = B[0] - A[0], ty = B[1] - A[1], l = Math.hypot(tx, ty) || 1;
        for (let s = 0; s <= L; s++) { const an = s / L * 6.2832, on = z > 0.5 ? 1 + 0.05 * Math.sin(an * 3 + 1) : 1; p.push(Math.cos(an) * rp * on, y, Math.sin(an) * rp * on); n.push(Math.cos(an) * ty / l, -tx / l, Math.sin(an) * ty / l); uv.push(s / L, z); }
      });
      for (let a = 0; a < PERFIL.length - 1; a++) for (let s = 0; s < L; s++) { const q = a * (L + 1) + s, w = q + L + 1; ix.push(q, w, q + 1, q + 1, w, w + 1); }
      g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      g.setAttribute('aLuz', new THREE.Float32BufferAttribute(new Float32Array(p.length / 3 * 4), 4));
      g.setIndex(ix);
      const luzI = new Float32Array(c.setas.length * 4);
      const im = new THREE.InstancedMesh(g, materialCueva(comun, c, { HONGO: 1, INSTANCIAS: 1 }), c.setas.length);
      const arriba = new THREE.Vector3(0, 1, 0), oo = [0, 0, 0, 0];
      c.setas.forEach((s, i) => {
        q4.setFromUnitVectors(arriba, v3.set(s.nx * 0.6, s.ny * 0.6 + 0.4, s.nz * 0.6).normalize());
        im.setMatrixAt(i, m4.compose(v3.set(s.x, s.y - 0.02, s.z), q4, s3.set(s.s, s.s * (0.8 + (i % 5) * 0.12), s.s)));
        luzDe(c, s.x, s.y + 0.1, s.z, s.nx, s.ny, s.nz, oo);
        luzI.set([oo[0], 1, oo[2], 0.2], i * 4);
      });
      g.setAttribute('aLuzI', new THREE.InstancedBufferAttribute(luzI, 4));
      im.frustumCulled = false;
      c.grupo.add(im);
    }

    // Velas: cera que se transluce y llama que tiembla
    if (c.velitas.length) {
      const nv = c.velitas.length, g = new THREE.CylinderGeometry(0.92, 1, 1, 9, 3); g.translate(0, 0.5, 0);
      const cera = new THREE.ShaderMaterial({
        uniforms: { uF: { value: 1 } },
        vertexShader: `varying float vY; varying vec3 vN, vV; void main(){ vY = position.y; vec4 w = modelMatrix * instanceMatrix * vec4(position, 1.0); vN = normal; vV = normalize(cameraPosition - w.xyz); gl_Position = projectionMatrix * viewMatrix * w; }`,
        fragmentShader: `uniform float uF; varying float vY; varying vec3 vN, vV;
          void main(){ float c = 0.6 + 0.4 * max(dot(normalize(vN), vV), 0.0); vec3 col = mix(vec3(0.30, 0.17, 0.08), vec3(1.0, 0.56, 0.22), smoothstep(0.1, 1.0, vY)) * c * uF; gl_FragColor = vec4(col, 1.0);
            #include <tonemapping_fragment>
            #include <colorspace_fragment>
          }`,
      });
      const im = new THREE.InstancedMesh(g, cera, nv), pos = new Float32Array(nv * 3), fase = new Float32Array(nv);
      c.velitas.forEach((v, i) => { im.setMatrixAt(i, m4.compose(v3.set(v.x, v.y - 0.02, v.z), q4.identity(), s3.set(v.r, v.alto + 0.02, v.r))); pos.set([v.x, v.y + v.alto + 0.028, v.z], i * 3); fase[i] = v.f; });
      im.frustumCulled = false;
      const gl = new THREE.BufferGeometry();
      gl.setAttribute('position', new THREE.BufferAttribute(pos, 3)); gl.setAttribute('fase', new THREE.BufferAttribute(fase, 1));
      const llama = new THREE.ShaderMaterial({
        transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
        uniforms: { uT: comun.uT, uF: { value: 1 }, uAlto: { value: 720 } },
        vertexShader: `attribute float fase; uniform float uT, uAlto; varying float vB;
          void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv;
            vB = 0.88 + 0.12 * sin(uT * 9.0 + fase * 5.0) * sin(uT * 5.3 + fase); gl_PointSize = clamp(uAlto * 0.42 / -mv.z, 3.0, 220.0); }`,
        fragmentShader: `uniform float uF; varying float vB;
          void main(){ vec2 p = (gl_PointCoord - 0.5) * vec2(2.0, -2.0); float halo = pow(max(0.0, 1.0 - length(p)), 3.2);
            vec2 f = p * vec2(17.0, 8.0) ; f.x *= 1.0 + 0.9 * smoothstep(-0.2, 1.0, f.y); float nucleo = smoothstep(1.0, 0.15, length(f));
            gl_FragColor = vec4((vec3(1.0, 0.42, 0.12) * halo * 0.34 + vec3(1.0, 0.82, 0.48) * nucleo * 2.4) * vB * uF, 1.0);
            #include <tonemapping_fragment>
            #include <colorspace_fragment>
          }`,
      });
      const pl = new THREE.Points(gl, llama); pl.frustumCulled = false; pl.renderOrder = 7;
      c.grupo.add(im, pl);
      c.matVelas = [cera, llama];
    }

    // Cristales: puntas hexagonales en racimos, con luz por dentro
    if (c.cristales) {
      const rc = azarDe(3131), g = new THREE.CylinderGeometry(1, 1.06, 1, 6, 1, true), punta = new THREE.ConeGeometry(1, 0.32, 6, 1, true);
      g.translate(0, 0.5, 0); punta.translate(0, 1.16, 0);
      const pp = [...g.toNonIndexed().attributes.position.array, ...punta.toNonIndexed().attributes.position.array], gg = new THREE.BufferGeometry();
      gg.setAttribute('position', new THREE.Float32BufferAttribute(pp, 3)); gg.computeVertexNormals();
      const M4 = [];
      for (const z of c.cristales) {
        let hechos = 0;
        for (let racimo = 0; racimo < 40 && hechos < z.cuantos; racimo++) {
          const dir = rc() * 6.283, dy = (rc() - 0.62) * 0.9; let x = z.e, y = z.h, zz = -z.n;
          if (muestra(c, x, y, zz) > -0.3) break;
          for (let t = 0; t < z.r * 2.4 && muestra(c, x, y, zz) < -0.05; t += 0.15) { x += Math.cos(dir) * 0.15; zz += Math.sin(dir) * 0.15; y += dy * 0.15; }
          if (muestra(c, x, y, zz) < -0.05 || (c.nivel !== undefined && y < c.nivel + 0.15) || distRuta(c, x, zz) < 1.7) continue;
          gradiente(c, x, y, zz); const l = Math.hypot(..._g) || 1, n = v3.set(-_g[0] / l, -_g[1] / l, -_g[2] / l).clone();
          const cuantos = 11 + (rc() * 16 | 0), talla = 0.45 + rc() * rc() * 1.35;
          for (let k = 0; k < cuantos; k++, hechos++) {
            const eje = n.clone().add(new THREE.Vector3(rc() - 0.5, rc() - 0.35, rc() - 0.5).multiplyScalar(1.25)).normalize(), largo = talla * (0.25 + rc() * rc() * 1.45) * (k < 2 ? 1.3 : 1), ra = largo * (0.10 + rc() * 0.09);
            q4.setFromUnitVectors(new THREE.Vector3(0, 1, 0), eje);
            M4.push(new THREE.Matrix4().compose(new THREE.Vector3(x + (rc() - 0.5) * talla * 0.8, y + (rc() - 0.5) * talla * 0.5, zz + (rc() - 0.5) * talla * 0.8).addScaledVector(n, -0.12), q4, new THREE.Vector3(ra, largo, ra)));
          }
        }
      }
      const mc = new THREE.ShaderMaterial({
        uniforms: { uT: comun.uT, uF: { value: 1 }, uCol: { value: new THREE.Color(...c.colCristal) }, uCalido: { value: new THREE.Color(...c.colB2) } },
        vertexShader: `varying vec3 vN, vV, vL; varying float vS; void main(){ vL = position; vS = fract(sin(dot(instanceMatrix[3].xz, vec2(12.9, 78.2))) * 43758.5); vec4 w = modelMatrix * instanceMatrix * vec4(position, 1.0);
          vN = normalize(mat3(instanceMatrix) * (normal / vec3(dot(instanceMatrix[0], instanceMatrix[0]), dot(instanceMatrix[1], instanceMatrix[1]), dot(instanceMatrix[2], instanceMatrix[2])))); vV = cameraPosition - w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
        fragmentShader: `uniform float uT, uF; uniform vec3 uCol, uCalido; varying vec3 vN, vV, vL; varying float vS;
          ${GLSL_RUIDO}
          void main(){ vec3 V = normalize(vV), N = normalize(vN); float fr = pow(1.0 - abs(dot(N, V)), 2.5);
            float alma = smoothstep(0.0, 1.1, vL.y), velo = vn3(vec3(vL.xz * 3.0, vL.y * 5.0) + vS * 30.0);
            vec3 col = uCol * (0.05 + 0.30 * alma * alma + 0.24 * velo * velo + 0.30 * smoothstep(0.62, 0.9, velo)) + mix(uCol, vec3(1.0), 0.55) * fr * 0.55;     // turbio en la base, claro en la punta, con velos y fracturas
            vec3 R = reflect(-V, N); col += vec3(1.0, 0.9, 0.8) * pow(max(R.y, 0.0), 24.0) * 0.9 + uCalido * pow(max(dot(R, normalize(vec3(sin(vS * 6.28), -0.2, cos(vS * 6.28)))), 0.0), 9.0) * 0.55;
            col *= 0.88 + 0.12 * sin(uT * 0.7 + vS * 6.28);
            gl_FragColor = vec4(col * uF, 1.0);
            #include <tonemapping_fragment>
            #include <colorspace_fragment>
          }`,
      });
      const im = new THREE.InstancedMesh(gg, mc, Math.max(1, M4.length));
      M4.forEach((m, i) => im.setMatrixAt(i, m)); im.count = M4.length; im.frustumCulled = false; im.name = 'cristales';
      c.grupo.add(im); c.matCristal = mc;
    }

    // Luciérnagas del techo (gusanos de luz) y chispas de mineral: puntos que titilan
    const puntos = (zonas, color, tam, enTecho) => {
      const pos = [], fase = [];
      for (const z of zonas) {
        const n = Math.round(z.cuantos * DENS);
        for (let k = 0, intentos = 0; k < n && intentos < n * 10; intentos++) {
          const a = r() * 6.283, d = Math.sqrt(r()) * z.r, x = z.e + Math.cos(a) * d, zz = -z.n + Math.sin(a) * d;
          if (vn(x * 0.25, 9.1, zz * 0.25) < -0.1) continue;                           // en manchas, como constelaciones
          let ya = null;
          for (let yy = c.y0 + 1.2; yy < c.y1 - 1 && ya === null; yy += 1.3) if (muestra(c, x, yy, zz) < -0.4) ya = yy;
          if (ya === null) continue;
          let y;
          if (enTecho) { y = techoDesde(c, x, ya, zz); if (y === null) continue; y -= 0.06; }
          else {                                                                       // chispas: en cualquier pared
            const dir = r() * 6.283, dx = Math.cos(dir), dz = Math.sin(dir); let t = 0, yy = ya + r() * 6;
            if (muestra(c, x, yy, zz) >= -0.2) continue;
            while (t < 16 && muestra(c, x + dx * t, yy, zz + dz * t) < -0.08) t += 0.25;
            if (t >= 16) continue;
            pos.push(x + dx * t, yy, zz + dz * t); fase.push(r() * 6.283); k++; continue;
          }
          pos.push(x, y, zz); fase.push(r() * 6.283); k++;
        }
      }
      if (!pos.length) return null;
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('fase', new THREE.Float32BufferAttribute(fase, 1));
      const mat = new THREE.ShaderMaterial({
        transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
        uniforms: { uT: comun.uT, uCol: { value: new THREE.Color(...color) }, uAlto: { value: 720 }, uTam: { value: tam }, uF: { value: 1 } },
        vertexShader: `attribute float fase; uniform float uT, uAlto, uTam; varying float vB;
          void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vec4 mv = viewMatrix * w; gl_Position = projectionMatrix * mv;
            vB = 0.45 + 0.55 * sin(uT * (0.6 + fract(fase * 3.7)) + fase) ; vB *= vB;
            gl_PointSize = clamp(uAlto * uTam * (0.7 + 0.6 * fract(fase * 7.3)) / -mv.z, 1.0, 26.0); }`,
        fragmentShader: `uniform vec3 uCol; uniform float uF; varying float vB;
          void main(){ float d = length(gl_PointCoord - 0.5) * 2.0; float a = pow(max(0.0, 1.0 - d), 2.5); gl_FragColor = vec4(uCol * a * vB * uF, 1.0);
            #include <tonemapping_fragment>
            #include <colorspace_fragment>
          }`,
      });
      const pt = new THREE.Points(g, mat);
      pt.frustumCulled = false; pt.renderOrder = 5;
      c.grupo.add(pt);
      animados.push(mat);
      return pt;
    };
    if (c.luciernagas) c.gusanos = puntos(c.luciernagas, [0.35, 0.95, 1.0], 0.05, true);
    if (c.chispas) c.destellos = puntos(c.chispas, [1.0, 0.72, 0.35], 0.028, false);

    // Haces de luz bajo los tragaluces, con polvo flotando
    for (const s of c.pozos) {
      const yPiso = pisoDesde(c, s.x, s.y - 4, s.z) ?? s.y - 14, alto = s.suelo + 0.5 - yPiso;
      const g = new THREE.CylinderGeometry(s.r * 0.85, s.r * 2.1, alto, 20, 1, true);
      g.translate(0, alto / 2, 0);
      const mat = new THREE.ShaderMaterial({
        transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
        uniforms: { uT: comun.uT, uCol: { value: new THREE.Color(1, 1, 1) }, uF: { value: 1 }, uAlto: { value: alto }, uPot: { value: c.id === 'lago' ? 5.5 : 2.6 } },
        vertexShader: `varying vec3 vN, vV; varying vec2 vU; varying float vY; uniform float uAlto;
          void main(){ vU = uv; vY = position.y / uAlto; vec4 w = modelMatrix * vec4(position, 1.0); vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - w.xyz); gl_Position = projectionMatrix * viewMatrix * w; }`,
        fragmentShader: `uniform vec3 uCol; uniform float uF, uT, uPot; varying vec3 vN, vV; varying vec2 vU; varying float vY;
          void main(){ float borde = pow(abs(dot(normalize(vN), normalize(vV))), uPot);
            float rayas = 0.6 + 0.4 * sin(vU.x * 60.0 + sin(vU.x * 17.0) * 3.0 + uT * 0.15) * sin(vU.x * 23.0 - uT * 0.1);
            float a = borde * rayas * smoothstep(0.0, 0.12, vY) * (0.35 + 0.65 * vY) * (1.0 - smoothstep(0.86, 1.0, vY));
            gl_FragColor = vec4(uCol * a * uF, 1.0);
            #include <tonemapping_fragment>
            #include <colorspace_fragment>
          }`,
      });
      const haz = new THREE.Mesh(g, mat);
      haz.position.set(s.x, yPiso - 0.2, s.z);
      haz.renderOrder = 6;
      c.grupo.add(haz);
      haces.push({ mat, c });
      // polvo
      const np = Math.round(90 * DENS), pp = new Float32Array(np * 3), ff = new Float32Array(np);
      for (let i = 0; i < np; i++) { const a = r() * 6.283, t = r(), d = Math.sqrt(r()) * s.r * (2.0 - 1.15 * t); pp[i * 3] = s.x + Math.cos(a) * d; pp[i * 3 + 1] = yPiso + t * alto; pp[i * 3 + 2] = s.z + Math.sin(a) * d; ff[i] = r() * 6.283; }
      const gp = new THREE.BufferGeometry();
      gp.setAttribute('position', new THREE.BufferAttribute(pp, 3)); gp.setAttribute('fase', new THREE.BufferAttribute(ff, 1));
      const mp = new THREE.ShaderMaterial({
        transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
        uniforms: { uT: comun.uT, uCol: mat.uniforms.uCol, uF: mat.uniforms.uF, uAlto: { value: 720 } },
        vertexShader: `attribute float fase; uniform float uT, uAlto; varying float vB;
          void main(){ vec3 p = position; p.x += sin(uT * 0.21 + fase) * 0.35; p.z += cos(uT * 0.17 + fase * 1.3) * 0.35; p.y += sin(uT * 0.13 + fase * 2.1) * 0.5;
            vec4 mv = modelViewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * mv; vB = 0.5 + 0.5 * sin(uT * 0.8 + fase * 5.0); gl_PointSize = clamp(uAlto * 0.022 / -mv.z, 1.0, 7.0); }`,
        fragmentShader: `uniform vec3 uCol; uniform float uF; varying float vB;
          void main(){ float d = length(gl_PointCoord - 0.5) * 2.0; gl_FragColor = vec4(uCol * max(0.0, 1.0 - d) * vB * uF * 1.6, 1.0);
            #include <tonemapping_fragment>
            #include <colorspace_fragment>
          }`,
      });
      const polvo = new THREE.Points(gp, mp);
      polvo.frustumCulled = false; polvo.renderOrder = 6;
      c.grupo.add(polvo);
      animados.push(mp);
    }
  }

  // ── Raíces colgantes (cueva 1) ────────────────────────────────────────────────────────────
  {
    const c = raices, r = azarDe(9173), R = new Malla();
    const cuelga = (x, z, gruesa) => {
      let ya = null;
      for (let yy = c.y0 + 1.2; yy < c.y1 - 1 && ya === null; yy += 1.3) if (muestra(c, x, yy, z) < -0.4) ya = yy;
      if (ya === null) return;
      const yt = techoDesde(c, x, ya, z), yp = pisoDesde(c, x, ya, z);
      if (yp === null) return;
      const arriba = yt === null ? altura(x, -z) + 0.6 : yt + 0.5;                      // por un tragaluz: nace afuera, en la selva
      if (arriba - yp < 4) return;
      const hastaPiso = gruesa || r() < 0.12;
      const largo = hastaPiso ? arriba - yp + 0.3 : Math.min(arriba - yp - 1.9, 2.5 + r() * r() * 11);
      const r0 = gruesa ? 0.16 + r() * 0.2 : 0.035 + r() * 0.07, n = Math.max(4, Math.round(largo / (gruesa ? 1.1 : 0.8)));
      const f = r() * 6.283, pts = [];
      let ox = 0, oz = 0, vx = (r() - 0.5) * 0.12, vz = (r() - 0.5) * 0.12;
      for (let s = 0; s <= n; s++) {
        const t = s / n;
        vx += (r() - 0.5) * 0.1; vz += (r() - 0.5) * 0.1; vx *= 0.8; vz *= 0.8; ox += vx; oz += vz;
        const libre = hastaPiso ? Math.sin(Math.PI * t) : t;                             // las que llegan al piso sólo se mecen en medio
        pts.push({ x: x + ox, y: arriba - largo * t, z: z + oz, r: r0 * (1 - 0.72 * t) * (hastaPiso && t > 0.85 ? 1 + (t - 0.85) * 5 : 1), mx: (gruesa ? 0.012 : 0.05) * libre * Math.min(1.6, largo / 6), my: f, giro: s * 0.4 });
      }
      for (const q of pts) { q.lob = gruesa ? 0.22 : 0.1; q.fase = f + q.y * 0.55; }
      R.tubo(pts, gruesa ? 12 : 5, c.luz, !hastaPiso);
      if (gruesa) for (let h = 0, nh = 2 + (r() * 3 | 0); h < nh; h++) {                             // hebras que se trenzan alrededor de la madre
        const fh = r() * 6.28, vuelta = 0.35 + r() * 0.5, rh = r0 * (0.18 + r() * 0.2);
        R.tubo(pts.map((q, s) => ({ ...q, x: q.x + Math.cos(fh + s * vuelta) * (q.r * 1.02 + rh * 0.4), z: q.z + Math.sin(fh + s * vuelta) * (q.r * 1.02 + rh * 0.4), r: rh * (1 - 0.5 * s / pts.length), lob: 0.1 })), 5, c.luz, true);
      }
    };
    // Racimos: bajo cada tragaluz, y manchones por el techo de las dos salas de arriba
    const racimos = [...c.pozos.map(s => ({ x: s.x, z: s.z, r: s.r + 1.6, n: 26, gruesas: 4 }))];
    for (const [e, n, rad, cuantos] of [[-512, 803, 11, 9], [-463, 797, 15, 14], [-492, 799, 3, 2], [-509, 826, 2, 2]]) {
      for (let k = 0; k < cuantos; k++) { const a = r() * 6.283, d = Math.sqrt(r()) * rad; racimos.push({ x: e + Math.cos(a) * d, z: -n + Math.sin(a) * d, r: 1.0 + r() * 2.2, n: 5 + (r() * 12 | 0), gruesas: r() < 0.35 ? 1 : 0 }); }
    }
    for (const q of racimos) {
      for (let k = 0; k < Math.round(q.n * DENS); k++) { const a = r() * 6.283, d = Math.sqrt(r()) * q.r; cuelga(q.x + Math.cos(a) * d, q.z + Math.sin(a) * d, false); }
      for (let k = 0; k < q.gruesas; k++) { const a = r() * 6.283, d = (0.75 + r() * 0.3) * q.r; cuelga(q.x + Math.cos(a) * d, q.z + Math.sin(a) * d, true); }
    }
    const malla = new THREE.Mesh(R.geo(), materialCueva(comun, c, { RAIZ: 1 }));
    malla.name = 'raices colgantes';
    malla.frustumCulled = false;
    c.grupo.add(malla);
    c.trisExtra = R.i.length / 3;
  }

  // ── Helechos donde entra claridad (cuevas 1 y 3) ──────────────────────────────────────────
  {
    const tHoja = (await cargaFlora(mundo.calidad)).color, [hu, hv, hw, hh] = AZULEJOS.helecho;         // la misma fronda escaneada de la selva
    // una mata: frondas arqueadas en corona, dobladas en V por el nervio y con la punta vencida
    const p = [], n = [], uv = [], ix = [], rf = azarDe(77), NF = DENS > 0.7 ? 15 : 9;
    for (let f = 0; f < NF; f++) {
      const joven = f > NF * 0.65, an = f * 2.4 + rf() * 0.5, la = (joven ? 0.55 : 0.85) + rf() * 0.45, ar = (joven ? 1.05 : 0.5) + rf() * 0.3, b = p.length / 3, S = 6, w = la * 0.095, ca = Math.cos(an), sa = Math.sin(an), tuerce = (rf() - 0.5) * 0.5;
      for (let s = 0; s <= S; s++) {
        const t = s / S, d = la * t * (joven ? 0.72 : 1), y = Math.sin(t * Math.PI * (joven ? 0.5 : 0.66)) * ar * la * 0.8 + 0.03, gx = tuerce * t * t * la;
        for (const lado of [-1, 0, 1]) {
          const q = w * lado; p.push(ca * d - sa * (q + gx), y + (lado ? w * 0.45 : 0), sa * d + ca * (q + gx));
          const nx = -0.45 * ca * t + sa * lado * 0.4, nz = -0.45 * sa * t - ca * lado * 0.4, l = Math.hypot(nx, 1, nz); n.push(nx / l, 1 / l, nz / l); uv.push(hu + hw * (0.03 + 0.95 * t), hv + hh * (0.5 + lado * 0.49));
        }
      }
      for (let s = 0; s < S; s++) for (const k of [0, 1]) { const q = b + s * 3 + k; ix.push(q, q + 1, q + 3, q + 1, q + 4, q + 3); }
    }
    for (const c of [raices, lago]) {
      const r = azarDe(5 + c.id.length), puestos = [], cuantos = Math.round((c === raices ? 420 : 90) * DENS), o = [0, 0, 0, 0];
      for (let k = 0, intentos = 0; k < cuantos && intentos < cuantos * 30; intentos++) {
        const x = c.x0 + 3 + r() * (c.x1 - c.x0 - 6), z = c.z0 + 3 + r() * (c.z1 - c.z0 - 6);
        let ya = null;
        for (let yy = c.y0 + 1.2; yy < c.y1 - 1 && ya === null; yy += 1.3) if (muestra(c, x, yy, z) < -0.4) ya = yy;
        if (ya === null) continue;
        const y = pisoDesde(c, x, ya, z);
        if (y === null || y > altura(x, -z) - 0.4 || (c.nivel !== undefined && y < c.nivel + 0.25)) continue;
        luzDe(c, x, y + 0.3, z, 0, 1, 0, o);
        if (o[0] < 0.13 || r() > o[0] * 2.2) continue;                                   // más tupido donde hay más luz
        gradiente(c, x, y, z);
        if (-_g[1] / (Math.hypot(_g[0], _g[1], _g[2]) || 1) < 0.6) continue;
        puestos.push({ x, y, z, s: 0.6 + r() * 0.9, g: r() * 6.283, l: [o[0], o[1], o[2], o[3]] });
        k++;
      }
      if (!puestos.length) continue;
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      g.setAttribute('aLuz', new THREE.Float32BufferAttribute(new Float32Array(p.length / 3 * 4), 4));
      g.setIndex(ix);
      const luzI = new Float32Array(puestos.length * 4), eje = new THREE.Vector3(0, 1, 0);
      const im = new THREE.InstancedMesh(g, materialCueva(comun, c, { HOJA: 1, INSTANCIAS: 1, mapa: tHoja }), puestos.length);
      puestos.forEach((h, i) => { im.setMatrixAt(i, m4.compose(v3.set(h.x, h.y - 0.03, h.z), q4.setFromAxisAngle(eje, h.g), s3.setScalar(h.s))); luzI.set(h.l, i * 4); });
      g.setAttribute('aLuzI', new THREE.InstancedBufferAttribute(luzI, 4));
      im.frustumCulled = false;
      c.grupo.add(im);
    }
  }

  // ── El lago (cueva 3): agua que brilla desde abajo y el reflejo de la bóveda ──────────────
  {
    const c = lago, NIV = c.nivel, paso = 1.3;
    const xa = c.lagoO.x - 30, za = c.lagoO.z - 30, nn = Math.ceil(60 / paso) + 1;
    const p = [], prof = [], ix = [], dentro = [];
    for (let j = 0; j < nn; j++) for (let i = 0; i < nn; i++) {
      const x = xa + i * paso, z = za + j * paso;
      p.push(x, NIV, z);
      const g = muestra(c, x, NIV + 0.08, z);
      const yp = g < 0 ? pisoDesde(c, x, NIV + 0.08, z, 10) : null;
      prof.push(g >= 0 ? 0 : yp === null ? 8 : NIV - yp);
      dentro.push(g < 0.9);
    }
    for (let j = 0; j < nn - 1; j++) for (let i = 0; i < nn - 1; i++) {
      const q = j * nn + i;
      if (dentro[q] || dentro[q + 1] || dentro[q + nn] || dentro[q + nn + 1]) ix.push(q, q + nn, q + 1, q + 1, q + nn, q + nn + 1);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('aProf', new THREE.Float32BufferAttribute(prof, 1));
    g.setIndex(ix);
    const tN = tex('./tex/agua_n.jpg', false);
    c.matAgua = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false,
      uniforms: { uT: comun.uT, tN: { value: tN }, uCol: { value: new THREE.Color(0.06, 0.78, 0.74) }, uF: { value: 1 }, uNiebla: { value: new THREE.Color(...c.niebla) }, uDens: { value: c.densidad }, uCielo: comun.uCielo },
      vertexShader: `attribute float aProf; varying float vProf; varying vec3 vW;
        void main(){ vProf = aProf; vW = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: `precision highp float; uniform sampler2D tN; uniform vec3 uCol, uNiebla, uCielo; uniform float uT, uF, uDens; varying float vProf; varying vec3 vW;
        ${GLSL_RUIDO}
        void main(){
          vec3 aC = cameraPosition - vW; float dist = length(aC); vec3 V = aC / dist;
          vec2 q = vW.xz;
          vec3 n1 = texture2D(tN, q / 5.0 + vec2(uT * 0.012, uT * 0.008)).xyz * 2.0 - 1.0, n2 = texture2D(tN, q / 13.0 - vec2(uT * 0.006, -uT * 0.009)).xyz * 2.0 - 1.0;
          vec3 N = normalize(vec3((n1.x + n2.x) * 0.10, 1.0, (n1.y + n2.y) * 0.10));
          float fres = pow(1.0 - max(dot(V, N), 0.0), 3.2);
          // El agua alumbra: clara en la orilla, turquesa vivo a media agua, más honda y azul al centro
          float h = smoothstep(0.0, 1.4, vProf), h2 = smoothstep(1.2, 7.0, vProf);
          vec3 col = mix(vec3(0.34, 0.86, 0.72), uCol, h); col = mix(col, uCol * vec3(0.35, 0.72, 0.95), h2 * 0.75);
          vec3 c3 = vec3(q * 0.45, uT * 0.4);
          float cau = pow(0.5 + 0.5 * sin(6.283 * (vn3(c3) + 0.5 * vn3(c3 * 2.3 + 5.0))), 2.0);
          col *= (0.80 + 0.55 * cau * (1.0 - h2 * 0.6)) * uF * (1.0 - 0.55 * fres);
          col += (n1.x + n2.y) * 0.03 * uF;                                       // rizos
          float a = smoothstep(0.0, 0.8, vProf) * mix(0.88, 0.16, fres);            // de frente: brillo; rasante: el espejo de la bóveda
          col = mix(col, uNiebla + uCol * 0.02, 1.0 - exp(-dist * uDens));
          gl_FragColor = vec4(col, a);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    });
    const agua = new THREE.Mesh(g, c.matAgua);
    agua.name = 'agua del cenote'; agua.renderOrder = 4;
    c.grupo.add(agua);
    // Reflejo: la misma bóveda, de cabeza bajo el agua (se asoma donde el fondo no se dibuja)
    c.matEspejo = materialCueva(comun, c, { ESPEJO: 1 });
    const espejo = new THREE.Mesh(c.malla.geometry, c.matEspejo);
    espejo.scale.y = -1; espejo.position.y = 2 * NIV;
    espejo.name = 'reflejo de la bóveda'; espejo.frustumCulled = false;
    c.grupo.add(espejo);
    if (c.gusanos) {
      const e2 = new THREE.Points(c.gusanos.geometry, c.gusanos.material);
      e2.scale.y = -1; e2.position.y = 2 * NIV; e2.frustumCulled = false; e2.renderOrder = 3;
      c.grupo.add(e2);
    }
    // Asientos en la arena
    for (const a of c.asientos) {
      const y = a.h ?? pisoDesde(c, a.e, NIV + 2.5, -a.n) ?? NIV + 0.5;
      const pos = new THREE.Vector3(a.e, y, -a.n);
      mundo.interacciones?.push({ pos, radio: 1.5, texto: a.texto || 'Sentarse junto al agua', accion: () => mundo.capas.yo?.sienta(pos, a.rumbo) });
    }
  }

  // ── Afuera: rocas que esconden cada boca, anillos de piedra en los tragaluces ─────────────
  const matRoca = new THREE.MeshStandardMaterial({ map: comun.tCaliza.value, normalMap: comun.tRocaN.value, roughness: 0.95, vertexColors: true, color: 0x8d887a });
  const matRocaV = new THREE.MeshStandardMaterial({ map: comun.tCaliza.value, normalMap: comun.tRocaN.value, roughness: 0.95, vertexColors: true, color: 0x8a7a74 });
  function penasco(G, r, x, z, rad, o = {}) {
    const base = new THREE.IcosahedronGeometry(1, rad > 1.1 ? 3 : 2);
    const pp = base.getAttribute('position'), sem = r() * 100, ay = o.aplasta ?? 0.62 + r() * 0.3, ax = 0.8 + r() * 0.5, giro = r() * 6.283;
    const y0 = (o.y ?? altura(x, -z)) - rad * ay * (o.hunde ?? 0.42);
    const co = Math.cos(giro), si = Math.sin(giro), b = G.p.length / 3;
    for (let i = 0; i < pp.count; i++) {
      let px = pp.getX(i), py = pp.getY(i), pz = pp.getZ(i);
      const d = 1 + 0.26 * vn(px * 1.3 + sem, py * 1.3, pz * 1.3) + 0.12 * vn(px * 3.1 + sem, py * 3.1 + 7, pz * 3.1) + 0.05 * vn(px * 7 + sem, py * 7, pz * 7 + 3);
      px *= d * ax; py *= d * ay; pz *= d;
      const X = x + (px * co - pz * si) * rad, Y = y0 + py * rad, Z = z + (px * si + pz * co) * rad;
      G.p.push(X, Y, Z);
      G.uv.push((X + Y * 0.6) * 0.27, (Z + Y * 0.6) * 0.27);
      const som = 0.55 + 0.45 * suave(-0.9, 0.5, py), mus = suave(0.2, 0.9, py) * (0.5 + 0.5 * vn(X * 0.8, Y * 0.8, Z * 0.8)) * (o.musgo ?? 0.5);
      G.c.push(som * (1 - 0.62 * mus), som * (1 - 0.42 * mus), som * (1 - 0.78 * mus));
    }
    const ii = base.index;
    if (ii) for (let i = 0; i < ii.count; i++) G.i.push(b + ii.getX(i)); else for (let i = 0; i < pp.count; i++) G.i.push(b + i);
    base.dispose();
  }
  const geoRocas = G => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(G.p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(G.uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(G.c, 3));
    g.setIndex(G.i);
    const gg = mergeVertices(g, 1e-3); g.dispose();            // el icosaedro repite vértices: se sueldan para que la piedra salga lisa
    gg.computeVertexNormals();
    return gg;
  };
  const tapones = [];
  for (const c of cuevas) {
    const r = azarDe(700 + c.id.length * 13), G = { p: [], uv: [], c: [], i: [] };
    const [be, bn] = c.boca, a = THREE.MathUtils.degToRad(c.rumboBoca);           // rumboBoca: hacia dónde se interna el túnel
    const ax = Math.sin(a), az = -Math.cos(a), lx = -az, lz = ax;                  // adelante (hacia adentro) y a la derecha, en x/z
    const pon = (ad, la, rad, o) => penasco(G, r, be + ax * ad + lx * la, -bn + az * ad + lz * la, rad, o);
    const mus = c.id === 'crater' ? 0.05 : 0.75;
    pon(1.0, -3.9, 2.0, { musgo: mus }); pon(0.6, 3.8, 1.8, { musgo: mus });      // jambas
    pon(-2.6, -3.3, 1.3, { musgo: mus }); pon(-1.8, 3.9, 1.2, { musgo: mus });
    pon(-7.0, 1.4, 2.3, { musgo: mus, aplasta: 0.8 }); pon(-6.2, -2.6, 1.6, { musgo: mus }); pon(-9.5, -1.0, 1.3, { musgo: mus });   // biombo: tapa la vista de frente y deja pasar por un lado
    for (let k = 0; k < 9; k++) { const an = r() * 6.283, d = 4 + r() * 8; pon(Math.cos(an) * d - 3, Math.sin(an) * d, 0.25 + r() * 0.55, { musgo: mus, hunde: 0.3 }); }
    c.pista = { x: be - ax * 9.5 + lx * 2.5, z: -bn - az * 9.5 + lz * 2.5 };
    // Dintel: una laja grande sobre la boca, donde el terreno ya cierra
    let dd = 2; while (dd < 14 && muestra(c, be + ax * dd, altura(be + ax * dd, bn + Math.cos(a) * dd), -bn + az * dd) < 0) dd += 0.5;
    pon(dd + 1.3, 0.3, 2.4, { musgo: mus, aplasta: 0.5, hunde: 0.25 });
    for (const s of c.pozos) {
      const cuantas = 7;
      for (let k = 0; k < cuantas; k++) { const an = k / cuantas * 6.283 + r() * 0.5, d = s.r + 1.5 + r() * 0.7; penasco(G, r, s.x + Math.cos(an) * d, s.z + Math.sin(an) * d, 0.5 + r() * 0.55, { musgo: 0.8, hunde: 0.35 }); }
      bocas.push({ e: s.x, n: -s.z, r: s.r + 2.6, tipo: 'tragaluz', cueva: c.id });
      tapones.push({ x: s.x, z: s.z, r: s.r + 1, c });
    }
    bocas.push({ e: be + ax * 2, n: bn + Math.cos(a) * 2, r: 6.5, tipo: 'boca', cueva: c.id });
    tapones.push({ x: be + ax * 3, z: -bn + az * 3, r: 3.4, c });
    const g = geoRocas(G);
    const malla = new THREE.Mesh(g, c.id === 'crater' ? matRocaV : matRoca);
    malla.castShadow = malla.receiveShadow = true;
    malla.name = 'rocas de ' + c.nombre;
    grupo.add(malla);
    mundo.colisiones?.agrega(g);
    c.rocas = malla;
  }
  bocas.push({ e: 236, n: 229, r: 11, tipo: 'balcon', cueva: 'crater' });

  // Tapones: de lejos la roca de adentro no se dibuja; un parche oscuro bajo cada hueco evita ver el cielo por él
  for (const c of cuevas) {
    const p = [], ix = [];
    for (const t of tapones) {
      if (t.c !== c) continue;
      const b = p.length / 3, y = altura(t.x, -t.z) - 2.2;
      p.push(t.x, y, t.z);
      for (let s = 0; s < 8; s++) { const an = s / 8 * 6.283; p.push(t.x + Math.cos(an) * t.r * 1.5, y, t.z + Math.sin(an) * t.r * 1.5); }
      for (let s = 0; s < 8; s++) ix.push(b, b + 1 + (s + 1) % 8, b + 1 + s);
    }
    if (c === crater) {                                        // el balcón del cráter: un parche recostado en la ladera
      const b = p.length / 3;
      for (const [e, n, h] of [[236, 216, 372], [236, 244, 372], [250, 244, 392], [250, 216, 392]]) p.push(e, h, -n);
      ix.push(b, b + 1, b + 2, b, b + 2, b + 3);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix);
    c.tapon = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0x050605, side: THREE.DoubleSide, fog: false }));
    c.tapon.name = 'tapón de ' + c.nombre; c.tapon.visible = false;
    grupo.add(c.tapon);
  }

  // ── Senderos de tierra que se desdibujan ──────────────────────────────────────────────────
  const senderos = [];
  let cinta;
  {
    const p = [], col = [], uv = [], ix = [], r = azarDe(55);
    for (const s of SENDEROS) {
      const calle = D.caminos.find(k => k.nombre === s.calle);
      const pts = s.pts.map(q => [...q]);
      if (calle) {                                               // arranca justo en el borde de la calle
        let mejor = null, md = 1e9;
        const cur = new THREE.CatmullRomCurve3(calle.pts.map(([e, n]) => new THREE.Vector3(e, 0, -n)), false, 'centripetal');
        for (const q of cur.getSpacedPoints(Math.round(cur.getLength() / 2))) { const d = Math.hypot(q.x - pts[0][0], q.z + pts[0][1]); if (d < md) { md = d; mejor = q; } }
        const dx = pts[1][0] - mejor.x, dn = pts[1][1] + mejor.z, l = Math.hypot(dx, dn) || 1, sal = calle.ancho / 2 - 0.2;
        pts[0] = [mejor.x + dx / l * sal, -mejor.z + dn / l * sal];
      }
      const curva = new THREE.CatmullRomCurve3(pts.map(([e, n]) => new THREE.Vector3(e, 0, -n)), false, 'centripetal');
      const largo = curva.getLength(), n = Math.round(largo / 1.4), sp = curva.getSpacedPoints(n), base = p.length / 3;
      const sem = r() * 50;
      for (let i = 0; i <= n; i++) {
        const q = sp[i], a = sp[Math.max(0, i - 1)], b = sp[Math.min(n, i + 1)], t = i / n;
        const tx = b.x - a.x, tz = b.z - a.z, l = Math.hypot(tx, tz) || 1, nx = -tz / l, nz = tx / l;
        const serp = vn(i * 0.07, sem, 0) * 0.9, ancho = 0.5 + 0.22 * vn(i * 0.11, sem + 3, 0);
        // Se pierde hacia el final: primero a manchones, luego nada
        const resto = (1 - t) * largo;
        const borra = suave(0, Math.min(110, largo * 0.55), resto), mancha = suave(-0.35, 0.25, vn(i * 0.16, sem + 9, 0) + (borra - 0.55) * 1.6);
        const alfa = Math.min(1, borra * 1.5) * mancha * suave(0, 3, t * largo);
        for (const k of [-1.6, -0.75, 0, 0.75, 1.6]) {
          const x = q.x + nx * (serp + k * ancho), z = q.z + nz * (serp + k * ancho);
          p.push(x, altura(x, -z) + 0.075, z);
          uv.push(k * ancho * 0.5, i * 0.7);
          const tono = 0.85 + 0.3 * vn(x * 0.9, 2.2, z * 0.9);
          col.push(0.47 * tono, 0.36 * tono, 0.25 * tono, alfa * (Math.abs(k) > 1 ? 0 : Math.abs(k) > 0.5 ? 0.6 : 0.92));
        }
        if (i < n) { const q0 = base + i * 5; for (let k = 0; k < 4; k++) ix.push(q0 + k, q0 + k + 1, q0 + k + 5, q0 + k + 1, q0 + k + 6, q0 + k + 5); }
      }
      const fin = sp[n];
      senderos.push({ cueva: s.cueva, calle: s.calle, largo: Math.round(largo), inicio: [+pts[0][0].toFixed(1), +pts[0][1].toFixed(1)], fin: [+fin.x.toFixed(1), +(-fin.z).toFixed(1)], pts: sp.filter((_, i) => i % 6 === 0 || i === n).map(q => [+q.x.toFixed(1), +(-q.z).toFixed(1)]) });
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4));
    g.setIndex(ix); g.computeVertexNormals();
    const mat = new THREE.MeshStandardMaterial({ map: comun.tArena.value, vertexColors: true, transparent: true, depthWrite: false, roughness: 1, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
    cinta = new THREE.Mesh(g, mat);
    cinta.receiveShadow = true; cinta.name = 'senderos'; cinta.renderOrder = 1; cinta.frustumCulled = false;
    grupo.add(cinta);
  }

  // ── Una pista por cueva, nada más ─────────────────────────────────────────────────────────
  const mariposas = { value: 0 };
  {
    // Cráter: un montoncito de piedras donde se pierde el sendero
    const fin = senderos.find(s => s.cueva === 'crater').fin, r = azarDe(12), G = { p: [], uv: [], c: [], i: [] };
    let y = altura(fin[0] + 1.6, fin[1] + 1.2) - 0.05;
    for (const rad of [0.34, 0.27, 0.21, 0.15, 0.1]) { penasco(G, r, fin[0] + 1.6 + (r() - 0.5) * 0.06, -(fin[1] + 1.2) + (r() - 0.5) * 0.06, rad, { y: y + rad * 0.42, aplasta: 0.5, hunde: 0, musgo: 0 }); y += rad * 0.78; }
    const m = new THREE.Mesh(geoRocas(G), matRocaV); m.castShadow = true; m.name = 'montoncito de piedras'; grupo.add(m);

    // Lago: una linterna vieja, apagada, olvidada sobre una piedra al final del sendero
    const fl = senderos.find(s => s.cueva === 'lago').fin, GL = { p: [], uv: [], c: [], i: [] };
    const lx = fl[0] - 1.4, lz = -(fl[1] + 0.8);
    penasco(GL, r, lx, lz, 0.55, { aplasta: 0.45, hunde: 0.3, musgo: 0.9 });
    const piedra = new THREE.Mesh(geoRocas(GL), matRoca); piedra.castShadow = piedra.receiveShadow = true; grupo.add(piedra);
    const linterna = new THREE.Group(), hierro = new THREE.MeshStandardMaterial({ color: 0x2b2420, roughness: 0.75, metalness: 0.6 });
    const vidrio = new THREE.MeshStandardMaterial({ color: 0x6b7466, roughness: 0.35, transparent: true, opacity: 0.45 });
    const caja = (w, h, d, x, y, z, mat = hierro) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); b.position.set(x, y, z); b.castShadow = true; linterna.add(b); };
    caja(0.17, 0.02, 0.17, 0, 0.01, 0); caja(0.17, 0.02, 0.17, 0, 0.27, 0); caja(0.11, 0.24, 0.11, 0, 0.14, 0, vidrio);
    for (const [sx, sz] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) caja(0.014, 0.25, 0.014, sx * 0.075, 0.14, sz * 0.075);
    const tapa = new THREE.Mesh(new THREE.ConeGeometry(0.13, 0.07, 4), hierro); tapa.position.y = 0.315; tapa.rotation.y = Math.PI / 4; linterna.add(tapa);
    const asa = new THREE.Mesh(new THREE.TorusGeometry(0.065, 0.006, 5, 14, Math.PI), hierro); asa.position.y = 0.35; linterna.add(asa);
    linterna.position.set(lx, altura(lx, -lz) + 0.36, lz); linterna.rotation.set(0.05, 0.8, -0.04);
    linterna.name = 'linterna vieja'; grupo.add(linterna);

    // Raíces: unas cuantas mariposas azules que rondan cerca de la boca
    const c = raices, np = 9, pp = new Float32Array(np * 3), ff = new Float32Array(np);
    const cx = c.pista.x, cz = c.pista.z, cy = altura(cx, -cz) + 1.5;
    for (let i = 0; i < np; i++) { pp[i * 3] = cx; pp[i * 3 + 1] = cy; pp[i * 3 + 2] = cz; ff[i] = i * 2.399 + 0.5; }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pp, 3)); g.setAttribute('fase', new THREE.BufferAttribute(ff, 1));
    const mat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false,
      uniforms: { uT: comun.uT, uAlto: { value: 720 }, uLuz: { value: 1 } },
      vertexShader: `attribute float fase; uniform float uT, uAlto; varying float vAla, vF;
        void main(){ float t = uT * (0.22 + 0.06 * fract(fase * 1.7)) + fase; vec3 p = position;
          p.x += sin(t * 1.0) * 3.4 + sin(t * 2.7 + fase) * 0.9; p.z += cos(t * 0.8 + fase * 0.6) * 3.0 + cos(t * 3.1) * 0.7; p.y += sin(t * 1.7 + fase * 2.0) * 0.9 + sin(t * 6.0) * 0.12;
          vAla = abs(sin(uT * 11.0 + fase * 4.0)); vF = fase;
          vec4 mv = modelViewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = clamp(uAlto * 0.12 / -mv.z, 1.5, 40.0); }`,
      fragmentShader: `uniform float uLuz; varying float vAla, vF;
        void main(){ vec2 q = (gl_PointCoord - 0.5) * 2.0; q.x /= max(0.18, vAla);                 // el aleteo cierra las alas
          float ax = abs(q.x); if (ax > 1.0) discard;
          float sup = length(vec2(ax - 0.48, q.y + 0.22) * vec2(1.0, 1.25)), inf = length(vec2(ax - 0.34, q.y - 0.42) * vec2(1.25, 1.35));
          float ala = min(sup - 0.46, inf - 0.3); if (ala > 0.0 || ax < 0.04) discard;
          vec3 azul = mix(vec3(0.03, 0.22, 0.85), vec3(0.15, 0.75, 1.0), smoothstep(-0.4, 0.0, ala - 0.1 + ax * 0.3));
          vec3 col = mix(azul, vec3(0.02, 0.02, 0.04), smoothstep(-0.09, -0.02, ala)) * (0.25 + 0.75 * uLuz);
          gl_FragColor = vec4(col, 1.0);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    });
    const mp = new THREE.Points(g, mat); mp.frustumCulled = false; mp.name = 'mariposas azules'; grupo.add(mp);
    mariposas.mat = mat; mariposas.obj = mp; mariposas.pos = new THREE.Vector3(cx, cy, cz);
  }

  // ── Lo que se expone a las demás capas ────────────────────────────────────────────────────
  for (const c of cuevas) {
    for (const f of c.fuentes) fuentes.push({ pos: new THREE.Vector3(f.e, f.h, -f.n), tipo: f.tipo, radio: f.radio, vol: f.vol, cueva: c.id });
    for (const s of c.secretas) secretas.push({ ...s, h: s.h ?? altura(s.e, s.n), cueva: c.id });
  }

  // ── El caminante bajo tierra ──────────────────────────────────────────────────────────────
  const jug = mundo.jugador, CINT = 0.9;
  const cuevaEn = (x, z) => { for (const c of cuevas) if (x > c.x0 && x < c.x1 && z > c.z0 && z < c.z1) return c; return null; };
  /** ¿Está (con los pies en y) dentro del aire de la cueva y bajo el terreno? */
  const adentro = (c, x, y, z) => y + CINT < altura(x, -z) + 0.45 && muestra(c, x, y + CINT, z) < 0;
  const cede = (x, y, z) => !!mundo.capas.buceo?.manda(x, y, z);         // del nicho para allá, y abajo, manda mar/capa_buceo.js
  function suelo(x, z, y, h) {
    const c = cuevaEn(x, z);
    if (!c || (c.id === 'lago' && cede(x, y - 0.55, z))) return undefined;
    const hT = altura(x, -z), pies = y - 0.55, cint = pies + CINT;
    let p;
    if (cint >= hT + 0.45) {                                   // anda por la superficie: ¿pisa un hueco?
      if (muestra(c, x, hT, z) >= -0.12) return undefined;
      p = pisoDesde(c, x, hT, z);
      if (p === null) return undefined;
    } else if (muestra(c, x, cint, z) < 0) p = pisoDesde(c, x, cint, z);      // bajo tierra, con aire a la cintura
    else {                                                     // roca a la cintura: un escalón alto o una pared
      if (muestra(c, x, hT, z) < -0.12 && pies > hT - 1.2) return undefined;
      for (let s = 0.3; s <= 2.1 && p === undefined; s += 0.3) if (muestra(c, x, cint + s, z) < 0) p = pisoDesde(c, x, cint + s, z);
      if (p === undefined) return c.dentro ? pies : undefined; // pared: no cambia de altura; el empuje lo saca
    }
    if (p === null || p === undefined) return c.dentro ? pies : undefined;
    if (c.nivel !== undefined && p < c.nivel - 1.42) p = c.nivel - 1.42;        // agua honda: flota con la cabeza fuera
    return p;
  }
  jug?.suelos?.push(suelo);

  Object.assign(lago, lago.conNicho);                                    // ya sembrado todo, se camina con el nicho abierto
  const ultima = new THREE.Vector3(), g3 = [0, 0, 0];
  let cuevaActual = null;
  function contiene(dt) {
    if (!jug || jug.libre) { cuevaActual = null; for (const c of cuevas) c.dentro = false; return; }
    const p = jug.pos, c = cuevaEn(p.x, p.z);
    for (const o of cuevas) if (o !== c) o.dentro = false;
    if (!c || (c.id === 'lago' && cede(p.x, p.y, p.z))) { if (c) c.dentro = false; cuevaActual = null; return; }
    const hT = altura(p.x, -p.z);
    // Tragaluces: desde arriba no se cae por ellos (un cerco de piedras y raíces los rodea)
    if (p.y > hT - 1.5) for (const s of c.pozos) {
      const dx = p.x - s.x, dz = p.z - s.z, d = Math.hypot(dx, dz), R = s.r + 1.35;
      if (d < R && d > 1e-3) { p.x = s.x + dx / d * R; p.z = s.z + dz / d * R; }
    }
    // Si lo movieron de golpe (un «ir a…» del menú, coloca()), no es un paso: se olvida dónde estaba
    if (c.dentro && Math.hypot(p.x - ultima.x, p.z - ultima.z) > 2.6) c.dentro = false;
    const era = c.dentro;
    let ok = adentro(c, p.x, p.y, p.z);
    if (ok || era) {
      // Paredes: se empuja al caminante hacia el aire en tres alturas (rodilla, pecho, cabeza)
      for (let it = 0; it < 3; it++) {
        let movio = false;
        for (const [alto, R] of [[0.62, 0.34], [1.1, 0.36], [1.55, 0.26]]) {
          const d = muestra(c, p.x, p.y + alto, p.z);
          if (d <= -R) continue;
          gradiente(c, p.x, p.y + alto, p.z, g3);
          const gh = Math.hypot(g3[0], g3[2]);
          if (gh < 1e-4) continue;
          const pend = Math.hypot(g3[0], g3[1], g3[2]) || 1;
          if (alto < 0.7 && Math.abs(g3[1]) / pend > 0.72) continue;                 // a la rodilla, el piso en rampa no es pared
          p.x -= g3[0] / gh * Math.min(0.45, d + R + 0.004); p.z -= g3[2] / gh * Math.min(0.45, d + R + 0.004);
          movio = true;
        }
        if (!movio) break;
      }
      ok = adentro(c, p.x, p.y, p.z);
      const enRoca = p.y + CINT < hT + 0.45 && muestra(c, p.x, p.y + CINT, p.z) >= 0;
      if (!ok && era && (enRoca || p.y > ultima.y + 2.0)) {
        p.copy(ultima); jug.vel.set(0, 0); jug.velY = 0;                             // se metió en la roca o brincó a la superficie: vuelve
        ok = true;
      }
      if (ok) ultima.copy(p);
      jug._camara?.();
    }
    c.dentro = ok;
    cuevaActual = ok ? c : null;
  }

  // ── Cada cuadro ───────────────────────────────────────────────────────────────────────────
  const colCielo = new THREE.Color(), blanco = new THREE.Color(1, 1, 1);
  let adapt = 0;
  function actualiza(dt, t) {
    contiene(dt);
    const amb = mundo.amb, cam = mundo.camara.position;
    comun.uT.value = t;
    comun.uSol.value.copy(amb.dirSol);
    comun.uColSol.value.copy(amb.sol.color).multiplyScalar(amb.sol.intensity * 0.34);
    comun.uCielo.value.copy(amb.hemi.color).multiplyScalar(amb.hemi.intensity * 0.62);
    const dia = 1 - amb.noche;
    comun.uDia.value = dia;
    // La vista se acostumbra a lo oscuro al entrar (y la cueva se ve negra desde afuera)
    adapt += ((cuevaActual || mundo.capas.buceo?.dentro ? 1 : 0) - adapt) * Math.min(1, dt * 0.9);
    const rev = mundo.revelado ? amb.revelado : null, exp = (mundo.renderer.toneMappingExposure || 1) * (rev ? rev.exposicion / 1.25 : 1);
    if (rev) rev.encierro = adapt;                                     // adentro manda la penumbra: la exposición automática no la aclara
    comun.uLinterna.value = (0.10 + 0.62 * adapt) / exp;
    comun.uAmb.value = (0.012 + 0.055 * adapt) / exp;
    comun.uBio.value = (0.75 + 0.5 * amb.noche) / exp;
    const alto = mundo.renderer.domElement.height;
    for (const c of cuevas) {
      const d = Math.hypot(cam.x - c.centro.x, cam.z - c.centro.z) - c.radio;
      const ve = cuevaActual ? c === cuevaActual : d < (c.id === 'crater' ? 520 : 110);   // adentro de una, las otras no se dibujan
      c.malla.visible = ve;
      c.grupo.visible = c === cuevaActual || d < 35;
      c.rocas.visible = d < 900;
      c.tapon.visible = !ve;
      if (c.grupo.visible) {
        if (c.gusanos) { c.gusanos.material.uniforms.uAlto.value = alto; c.gusanos.material.uniforms.uF.value = 1.1 / exp; }
        if (c.destellos) { c.destellos.material.uniforms.uAlto.value = alto; c.destellos.material.uniforms.uF.value = 0.5 / exp; }
        if (c.matVelas) { c.matVelas[0].uniforms.uF.value = 0.75 / exp; c.matVelas[1].uniforms.uF.value = 1 / exp; c.matVelas[1].uniforms.uAlto.value = alto; }
        if (c.matCristal) c.matCristal.uniforms.uF.value = 0.55 / exp;
        if (c.matAgua) c.matAgua.uniforms.uF.value = 0.5 / exp;
      }
    }
    for (const h of haces) {
      if (!h.c.grupo.visible) continue;
      // de día: claridad filtrada por las hojas (verde en la selva); al ocaso se dora; de noche, un hilo de luna
      colCielo.copy(amb.sol.color).lerp(blanco, 0.35).multiplyScalar(0.05 + 0.5 * dia);
      if (h.c.id === 'raices') colCielo.multiply(blanco.clone().setRGB(0.80, 1.0, 0.62));
      h.mat.uniforms.uCol.value.copy(colCielo);
      h.mat.uniforms.uF.value = (h.c.id === 'lago' ? 0.36 : 0.55) / exp;
    }
    const dm = cam.distanceTo(mariposas.pos);
    mariposas.obj.visible = dm < 140;
    if (mariposas.obj.visible) { mariposas.mat.uniforms.uAlto.value = alto; mariposas.mat.uniforms.uLuz.value = 0.25 + 0.75 * dia; }
  }

  const total = performance.now() - t0;
  if (mundo.q.has('cuevadatos')) console.info(`[cuevas] ${cuevas.map(c => `${c.id}: ${c.nx}×${c.ny}×${c.nz} celdas, ${c.tris | 0} tri, hueco ${c.areaHueco.toFixed(0)} m², ${c.ms | 0} ms`).join(' · ')} · total ${total | 0} ms`);

  return {
    bocas, senderos, fuentes, secretas,
    /** Cueva en la que está el caminante ('raices' | 'crater' | 'lago') o null. */
    get dentro() { return cuevaActual ? cuevaActual.id : null; },
    cuevas: cuevas.map(c => ({ id: c.id, nombre: c.nombre, boca: { e: c.boca[0], n: c.boca[1], h: altura(...c.boca) }, recorrido: c.recorrido, nivelAgua: c.nivel })),
    /** Abre o tapa el nicho del Lago (lo pide capa_buceo.js cuando ya tiene hecho lo de atrás). */
    nicho(abierto) { lago.tapa.visible = !abierto; },
    /** Para pruebas: valor del campo de una cueva (negativo = aire) y altura del piso bajo un punto. */
    _campo: (id, e, h, n) => muestra(cuevas.find(c => c.id === id), e, h, -n),
    _piso: (id, e, h, n) => pisoDesde(cuevas.find(c => c.id === id), e, h, -n),
    actualiza,
  };
}
