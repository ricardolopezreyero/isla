// RLR · Isla La Encantada — Ricardo López Reyero
// El Jardín de Coral: el rincón frente a la playa principal donde viven las especies de otros mares (las filas con `mar` en especies.js):
// corales del Caribe, coral de mesa, esponjas barril, almejas gigantes y las anémonas con su pez payaso. Lo demás de la isla es del
// Golfo de California. Dónde está: COLECCION en sitios.js. Qué hay y cuánto: la lista PLANTEL, aquí abajo.
// Todas las colonias se arman una sola vez y se funden en UNA pieza: el jardín completo cuesta una llamada de dibujo.
//   armaColeccion(suelo) → { cerca, lejos (Mallas centradas en COLECCION), colonias [{ id, x, y, z }], bancos (los payasos de cada anémona) }
import * as THREE from 'three';
import { sorteo } from '../nucleo/sorteo.js';
import { altura } from '../nucleo/datos.js';
import { fbm, COLECCION } from './sitios.js';
import { CORALES, INVERTEBRADOS } from './especies.js';
import { Malla, AT, uvAt, marco, tubo, domo, tarjeta, bulto, lin, por } from './corales.js';

const _RLR = 'Ricardo López Reyero', TAU = Math.PI * 2, C = v => [v, v, v];

// ── El plantel: [especie, cuántas, tamaño, a qué distancia del centro (0…1), alto de la pieza] — de lo grande a lo chico ──
const PLANTEL = [
  ['alce', 4, [0.95, 1.35], [0, 0.5], 0.85], ['mesa', 6, [0.7, 1.2], [0.2, 0.85], 0.5], ['cerebro', 9, [0.5, 1.5], [0.2, 1.0], 0.4], ['monticulo', 7, [0.6, 1.3], [0.15, 0.95], 0.45], ['ciervo', 11, [0.7, 1.25], [0.1, 0.9], 0.85],
  ['barril', 2, [0.75, 0.95], [0.5, 0.8], 0.95], ['lechuga', 9, [0.55, 1.0], [0.15, 0.95], 0.65], ['abanicoMorado', 10, [0.5, 1.1], [0.15, 1.0], 0.95], ['plumaCaribe', 11, [0.45, 0.95], [0.1, 1.0], 1.15], ['tubosMorados', 9, [0.9, 1.5], [0.2, 0.9], 0.6],
  ['anemona', 4, [1.15, 1.6], [0.35, 0.85], 0.3], ['almeja', 4, [0.8, 1.35], [0.55, 0.98], 0.35],
];

const PIEZAS = {
  cerebro: r => domo(r, { rx: 0.45, ry: 0.36, rz: 0.43, seg: 18, an: 9, celda: AT.cerebro, amp: 0.08, frec: 1.6 }),
  monticulo: r => { const M = new Malla(); domo(r, { rx: 0.42, ry: 0.40, rz: 0.40, seg: 16, an: 8, celda: AT.coliflor, rep: 2, amp: 0.14 }, M); for (let k = 0; k < 5; k++) { const a = k * 1.3 + r(), d = 0.26 + r() * 0.22, q = 0.18 + r() * 0.16, c = 0.9 + r() * 0.2; domo(r, { rx: q, ry: q * (0.9 + r() * 0.5), rz: q, seg: 12, an: 6, celda: AT.coliflor, amp: 0.14, col: C(c) }, M, Math.cos(a) * d, 0.05 + r() * 0.12, Math.sin(a) * d); } return M; },
  /** Cuerno de ciervo: varas delgadas que se bifurcan y acaban en punta blanca. */
  ciervo: r => {
    const M = new Malla();
    const rama = (p, d, largo, q, nivel) => {
      const l = Math.hypot(...d); d = d.map(v => v / l);
      const m = [p[0] + d[0] * largo * 0.55 + (r() - 0.5) * 0.05, p[1] + d[1] * largo * 0.55 + 0.02, p[2] + d[2] * largo * 0.55 + (r() - 0.5) * 0.05], f = [p[0] + d[0] * largo, p[1] + d[1] * largo + 0.03, p[2] + d[2] * largo];
      const k0 = 0.60 + 0.25 * Math.min(1, p[1] * 2), k1 = Math.min(1, k0 + 0.2);
      tubo(M, [{ x: p[0], y: p[1], z: p[2], r: q, c: C(k0) }, { x: m[0], y: m[1], z: m[2], r: q * 0.84, c: C(k1) }, { x: f[0], y: f[1], z: f[2], r: q * (nivel ? 0.64 : 0.34), c: C(nivel ? 0.98 : 1.5) }], nivel > 1 ? 6 : 5, AT.rama);
      if (nivel <= 0) return;
      for (let h = 0, n = nivel > 1 || r() < 0.6 ? 2 : 1; h < n; h++) { const a = r() * TAU, ab = 0.40 + r() * 0.35, [e1, e2] = marco(d); rama(h ? f : m, d.map((v, i) => v + (e1[i] * Math.cos(a) + e2[i] * Math.sin(a)) * ab + (i === 1 ? 0.35 : 0)), largo * (0.68 + r() * 0.22), q * 0.74, nivel - 1); }
    };
    for (let k = 0; k < 7; k++) { const a = k / 7 * TAU + r() * 0.6, d = 0.04 + r() * 0.18, ab = 0.30 + r() * 0.6; rama([Math.cos(a) * d, -0.03, Math.sin(a) * d], [Math.cos(a) * ab, 1, Math.sin(a) * ab], 0.27 + r() * 0.15, 0.034 + r() * 0.010, 2); }
    return M;
  },
  /** Cuerno de alce: paletas anchas de orilla pálida que salen de un tronco. */
  alce: r => {
    const M = new Malla(), n = 15; tubo(M, [{ x: 0, y: -0.05, z: 0, r: 0.12, c: C(0.5) }, { x: 0, y: 0.18, z: 0, r: 0.10, c: C(0.7) }, { x: 0, y: 0.30, z: 0, r: 0.05, c: C(0.85) }], 7, AT.rama);
    for (let k = 0; k < n; k++) {
      const a = k * 2.4 + r() * 0.5, piso = k / n, sube = 0.18 + piso * 0.9 + r() * 0.35, largo = (0.62 - piso * 0.26) * (0.8 + r() * 0.4), ancho = 0.09 + r() * 0.07, dx = Math.cos(a), dz = Math.sin(a), y0 = 0.06 + piso * 0.24, tuerce = (r() - 0.5) * 0.7, F = [], B = [];
      for (let i = 0; i <= 5; i++) {
        const t = i / 5, w = ancho * (0.34 + 1.1 * t), gx = -dz * tuerce * t * t * largo, gz = dx * tuerce * t * t * largo, fa = [], ba = [];
        for (let j = -2; j <= 2; j++) {
          const s = j / 2, dedo = i === 5 ? (j & 1 ? -0.07 : 0.05 + r() * 0.09) : 0, d = 0.04 + largo * t + dedo, y = y0 + largo * t * sube - s * s * 0.03 + 0.012 * Math.sin(t * 9 + j), P = (dy, ny, c) => M.v(dx * d - dz * w * s + gx, y + dy, dz * d + dx * w * s + gz, -dx * sube * 0.6 * ny, ny, -dz * sube * 0.6 * ny, ...uvAt(AT.rama, 0.5 + s * 0.45, t * 0.95), C(c));
          fa.push(P(0.014, 1, i === 5 ? 1.45 : 0.75 + 0.3 * t)); ba.push(P(-0.014, -1, i === 5 ? 1.2 : 0.5));
        }
        F.push(fa); B.push(ba);
      }
      for (let i = 0; i < 5; i++) for (let j = 0; j < 4; j++) { M.cuad(F[i][j], F[i][j + 1], F[i + 1][j + 1], F[i + 1][j]); M.cuad(B[i][j + 1], B[i][j], B[i + 1][j], B[i + 1][j + 1]); }
      for (let j = 0; j < 4; j++) M.cuad(F[5][j], F[5][j + 1], B[5][j + 1], B[5][j]);
    }
    return M;
  },
  /** Coral de mesa: un tablero de ramitas apretadas sobre un pie. */
  mesa: r => {
    const M = new Malla(), seg = 24; let y = 0, R = 0.75;
    for (let p = 0, pisos = r() < 0.5 ? 2 : 1; p < pisos; p++) {
      const alto = 0.19 + r() * 0.12, ox = p ? (r() - 0.5) * 0.4 : 0, oz = p ? (r() - 0.5) * 0.4 : 0, s0 = r() * 50, A = [], B = [];
      tubo(M, [{ x: ox, y: y - 0.06, z: oz, r: 0.15, c: C(0.45) }, { x: ox, y: y + alto * 0.6, z: oz, r: 0.10, c: C(0.55) }, { x: ox, y: y + alto - 0.04, z: oz, r: 0.26, c: C(0.6) }], 7, AT.rama); y += alto;
      const c0 = M.v(ox, y, oz, 0, 1, 0, ...uvAt(AT.coliflor, 0.5, 0.02), C(0.85)), c1 = M.v(ox, y - 0.07, oz, 0, -1, 0, ...uvAt(AT.placa, 0.5, 0.05), C(0.4));
      for (const [q, dy, k] of [[0.25, 0.004, 0.88], [0.5, 0.016, 0.92], [0.78, 0.04, 1.0], [1, 0.07, 1.35]]) {
        const fa = [], fb = [];
        for (let j = 0; j <= seg; j++) { const th = (j % seg) / seg * TAU, lob = fbm(Math.cos(th) * 2.1 + s0, Math.sin(th) * 2.1, 2) * 2 - 1, rr = R * q * (1 + (0.05 + 0.2 * q) * lob + (j & 1 ? 0.012 : -0.012)), yy = y + dy + 0.03 * q * lob + (j & 1 ? 0.006 : -0.006), ct = Math.cos(th), st = Math.sin(th);
          fa.push(M.v(ox + ct * rr, yy, oz + st * rr, -ct * 0.2, 1, -st * 0.2, ...uvAt(AT.coliflor, Math.abs((j / 4) % 2 - 1), A.length & 1 ? 0.02 : 0.98), C(k))); fb.push(M.v(ox + ct * rr, yy - 0.045 + 0.02 * q, oz + st * rr, ct * 0.3, -1, st * 0.3, ...uvAt(AT.placa, 0.5 + ct * 0.4, 0.1 + q * 0.8), C(0.42))); }
        A.push(fa); B.push(fb);
      }
      for (let j = 0; j < seg; j++) { M.tri(c0, A[0][j + 1], A[0][j]); M.tri(c1, B[0][j], B[0][j + 1]); for (let i = 0; i < 3; i++) { M.cuad(A[i][j], A[i][j + 1], A[i + 1][j + 1], A[i + 1][j]); M.cuad(B[i][j + 1], B[i][j], B[i + 1][j], B[i + 1][j + 1]); } M.cuad(A[3][j], A[3][j + 1], B[3][j + 1], B[3][j]); }
      R *= 0.6;
    }
    return M;
  },
  /** Coral lechuga: hojas onduladas y apretadas, de orilla clara. */
  lechuga: r => {
    const M = new Malla(), n = 8, seg = 9; domo(r, { rx: 0.2, ry: 0.36, rz: 0.2, seg: 7, an: 3, celda: AT.rama, col: C(0.4) }, M);
    for (let k = 0; k < n; k++) {
      const a0 = k * 2.4 + r() * 0.8, arco = 2.6 + r() * 1.4, R = (0.46 + r() * 0.28) * (1 - 0.4 * k / n), y = 0.04 + k / n * 0.42, s0 = r() * 40, f = [[], [], [], []];
      for (let j = 0; j <= seg; j++) {
        const t = j / seg, th = a0 + (t - 0.5) * arco, cae = Math.sin(t * Math.PI), q = R * (1 + 0.12 * Math.sin(t * 11 + s0)) * (0.55 + 0.45 * cae), ct = Math.cos(th), st = Math.sin(th), P = (d, yy, ny, v, c) => M.v(ct * d, yy, st * d, ct * 0.3, ny, st * 0.3, ...uvAt(AT.placa, 0.5 + (t - 0.5) * 0.9, v), C(c));
        f[0].push(P(0.1, y, 1, 0.05, 0.5)); f[1].push(P(q * 0.6, y + 0.07 + 0.04 * cae, 1, 0.5, 0.8)); f[2].push(P(q, y + 0.17 + 0.035 * Math.sin(t * 15 + s0), 1, 0.96, 1.35)); f[3].push(P(q * 0.96, y + 0.14 + 0.035 * Math.sin(t * 15 + s0), -1, 0.9, 0.5));
      }
      for (let i = 0; i < 3; i++) for (let j = 0; j < seg; j++) M.cuad(f[i][j], f[i][j + 1], f[i + 1][j + 1], f[i + 1][j]);
    }
    return M;
  },
  abanicoMorado: r => { const M = new Malla(), g = r() * TAU; for (let k = 0; k < 2; k++) { const s = k ? 0.6 : 1; tarjeta(M, { x: 0.25 * k, z: 0.12 * k, y: -0.03, giro: g + k * 0.5, ancho: 0.95 * s, alto: 0.95 * s, cols: 4, filas: 5, celda: AT.abanico, col: C(1 - k * 0.1), mece: 0.14, exp: 1.6, inclina: (r() - 0.5) * 0.25 }); } return M; },
  plumaCaribe: r => { const M = new Malla(), g = r() * TAU; for (let k = 0; k < 3; k++) tarjeta(M, { y: -0.03, giro: g + k * 1.05, ancho: 0.62, alto: 1.0 + r() * 0.2, cols: 2, filas: 5, celda: AT.pluma, col: C(0.9 + r() * 0.2), mece: 0.30, exp: 1.4 }); return M; },
  tubosMorados: r => {
    const M = new Malla();
    for (let k = 0, n = 5 + Math.floor(r() * 3); k < n; k++) { const a = r() * TAU, d = k ? 0.06 + r() * 0.12 : 0, q = 0.05 + r() * 0.03, h = 0.26 + r() * 0.34, i = (0.12 + r() * 0.25) * h, x = Math.cos(a), z = Math.sin(a), c = 0.85 + r() * 0.25, P = (t, y, w, v) => ({ x: x * (d + i * t), y, z: z * (d + i * t), r: q * w, c: C(c * v) });
      tubo(M, [P(0, -0.03, 0.75, 0.55), P(0.3, h * 0.3, 1, 0.8), P(0.6, h * 0.62, 0.96, 0.95), P(1, h, 1.06, 1.3), P(1, h + 0.002, 0.74, 0.55), P(0.7, h * 0.6, 0.5, 0.08)], 9, AT.esponja); }
    return M;
  },
  barril: r => {
    const M = new Malla(), lados = 20, h = 0.9, F = [], s0 = r() * 9;
    for (const [y, q, k, dn] of [[-0.04, 0.27, 0.45, 1], [0.15, 0.36, 0.7, 1], [0.36, 0.43, 0.85, 1], [0.64, 0.45, 0.95, 1], [h, 0.37, 1.25, 1], [h + 0.001, 0.28, 0.5, -1], [0.34, 0.14, 0.06, -1]]) {
      const f = []; for (let s = 0; s <= lados; s++) { const th = (s % lados) / lados * TAU, rr = q * (1 + (s & 1 ? 0.045 : -0.045) + 0.05 * Math.sin(th * 3 + s0)); f.push(M.v(Math.cos(th) * rr, y, Math.sin(th) * rr, Math.cos(th) * dn, 0.15, Math.sin(th) * dn, ...uvAt(AT.esponja, Math.abs((s / lados * 4) % 2 - 1), Math.min(0.98, Math.max(0, y))), C(k * (s & 1 ? 1.08 : 0.86)))); } F.push(f); }
    for (let k = 0; k < F.length - 1; k++) for (let s = 0; s < lados; s++) M.cuad(F[k][s], F[k][s + 1], F[k + 1][s + 1], F[k + 1][s]);
    return M;
  },
  /** Anémona magnífica: un disco lleno de tentáculos romos que se mecen; aquí duerme el pez payaso. */
  anemona: (r, tono) => {
    const M = new Malla(), carne = lin('#b09a7c'); domo(r, { rx: 0.2, ry: 0.11, rz: 0.2, seg: 12, an: 4, celda: AT.liso, amp: 0.05, col: lin('#80586a') }, M);
    for (let k = 0; k < 130; k++) {
      const a = k * 2.39996 + r() * 0.3, d = Math.sqrt((k + 0.5) / 130) * 0.185, l = 0.09 + r() * 0.09, cae = 0.02 + r() * 0.05, ab = 0.2 + d * 4 + r() * 0.3, x = Math.cos(a) * d, z = Math.sin(a) * d, y = 0.1 - d * d * 1.2, dx = Math.cos(a) * ab, dz = Math.sin(a) * ab, ll = Math.hypot(dx, 1, dz), P = (t, q, c, m) => ({ x: x + dx / ll * l * t, y: y + l * t / ll - cae * d * 5 * t * t, z: z + dz / ll * l * t, r: q, c, m, f: t });      // se doblan con su peso
      tubo(M, [P(0, 0.009, por(carne, 0.5), 0), P(0.6, 0.0075, por(carne, 0.95), 0.03), P(0.95, 0.0085, tono, 0.07), P(1.04, 0.003, por(tono, 1.2), 0.075)], 4, AT.liso, 0.6);
    }
    return M;
  },
  /** Almeja gigante: dos valvas onduladas entreabiertas y, entre ellas, el manto moteado. */
  almeja: (r, tono) => {
    const M = new Malla(), concha = lin('#a89c86'), seg = 28, R = 0.3, bor = { '-1': [], 1: [] };
    for (const lado of [-1, 1]) {
      const F = [[], [], []], ab = 0.36 * lado;
      for (let j = 0; j <= seg; j++) { const t = j / seg, th = (t - 0.5) * 2.4, onda = Math.cos(t * TAU * 4), P = (q, c, sale) => { const x = Math.sin(th) * R * q * 1.25, h = Math.cos(th) * R * q * 0.9 + sale * 0.028, y = h * Math.cos(ab), z = h * Math.sin(ab) + lado * (0.05 * q * (1 - q) * 4 * 0.6 + sale * 0.02); return M.v(x, y - 0.03, z, 0, 0.3, lado, ...uvAt(AT.placa, t, q * 0.95), por(concha, c)); };
        F[0].push(P(0.1, 0.45, 0)); F[1].push(P(0.62, 0.75 + 0.12 * onda, onda * 0.4)); const b = P(1, 1.1, onda); F[2].push(b); bor[lado].push(b); }
      for (let i = 0; i < 2; i++) for (let j = 0; j < seg; j++) M.cuad(F[i][j], F[i][j + 1], F[i + 1][j + 1], F[i + 1][j]);
    }
    const cen = []; for (let j = 0; j <= seg; j++) { const t = j / seg, th = (t - 0.5) * 2.4; cen.push(M.v(Math.sin(th) * R * 1.05, Math.cos(th) * R * 0.66 - 0.03, 0, 0, 1, 0, ...uvAt(AT.lunares, t, 0.5), por(tono, 0.45), 0.004, 0.5)); }
    for (const l of [-1, 1]) { const f = bor[l].map((b, j) => M.v(M.p[b * 3] * 0.98, M.p[b * 3 + 1] + 0.004, M.p[b * 3 + 2] * 0.94, 0, 1, -l * 0.3, ...uvAt(AT.lunares, j / seg, l > 0 ? 0.95 : 0.05), por(tono, 1.1), 0.006, 0.7)); for (let j = 0; j < seg; j++) M.cuad(f[j], f[j + 1], cen[j + 1], cen[j]); }
    return M;
  },
};
/** Entre la bruma basta el bulto de cada quien; los que son lámina, con una sola. */
const SENCILLA = {
  cerebro: r => domo(r, { rx: 0.45, ry: 0.36, rz: 0.43, seg: 7, an: 3, celda: AT.cerebro, amp: 0.07 }), monticulo: r => bulto(r, AT.poros, 0.48, 0.42, 0.2, 3), ciervo: r => bulto(r, AT.rama, 0.36, 0.62, 0.4, 5), alce: r => bulto(r, AT.rama, 0.6, 0.45, 0.35, 5), mesa: r => { const M = bulto(r, AT.coliflor, 0.2, 0.26, 0.1, 3); domo(r, { rx: 0.72, ry: 0.07, rz: 0.7, seg: 9, an: 2, celda: AT.coliflor, amp: 0.2 }, M, 0, 0.24, 0); return M; }, lechuga: r => bulto(r, AT.placa, 0.5, 0.5, 0.3, 4),
  abanicoMorado: r => tarjeta(new Malla(), { giro: r() * TAU, ancho: 0.95, alto: 0.95, cols: 1, filas: 1, celda: AT.abanico }), plumaCaribe: r => tarjeta(new Malla(), { giro: r() * TAU, ancho: 0.62, alto: 1.1, cols: 1, filas: 1, celda: AT.pluma }), tubosMorados: r => bulto(r, AT.esponja, 0.2, 0.45, 0.4, 4), barril: r => bulto(r, AT.esponja, 0.44, 0.9, 0.08, 4),
  anemona: (r, t) => { const M = bulto(r, AT.liso, 0.24, 0.2, 0.15, 3); for (let k = 0; k < M.c.length; k++) M.c[k] *= t[k % 3]; return M; }, almeja: (r, t) => domo(r, { rx: 0.34, ry: 0.22, rz: 0.12, seg: 6, an: 2, celda: AT.lunares, col: t }),
};

export function armaColeccion(suelo) {
  const r = sorteo(20261229), S = COLECCION, cerca = new Malla(), lejos = new Malla(), colonias = [], bancos = [], q = new THREE.Quaternion(), m = new THREE.Matrix4(), Y = new THREE.Vector3(0, 1, 0), p = new THREE.Vector3(), e = new THREE.Vector3(), y0 = altura(S.e, S.n);
  for (const [id, n, esc, zona, alto] of PLANTEL) for (let k = 0; k < n; k++) {
    r.en(id, k); let x = 0, z = 0, s = esc[0] + r() * (esc[1] - esc[0]), libre = -1e9;
    for (let i = 0; i < 26; i++) { const a = r() * TAU, d = S.radio * (zona[0] + (zona[1] - zona[0]) * Math.sqrt(r())), X = S.e + Math.cos(a) * d, Z = -S.n + Math.sin(a) * d, f = Math.min(9, ...colonias.map(c => Math.hypot(c.x - X, c.z - Z) - (c.s + s) * 0.36)); if (f > libre) { libre = f; x = X; z = Z; } if (f > 0.15 && i > 8) break; }      // busca el hueco más amplio
    const h = suelo(x, z); s = Math.min(s, (-h - 0.6) / alto);
    const tonos = (CORALES[id] || INVERTEBRADOS[id]).colores.map(lin), propio = id === 'anemona' || id === 'almeja', a = tonos[Math.floor(r() * tonos.length)], b = tonos[Math.floor(r() * tonos.length)], u = r() * 0.6, luz = 0.8 + r() * 0.4, tono = a.map((v, i) => (v + (b[i] - v) * u) * luz);
    q.setFromAxisAngle(Y, r() * TAU); m.compose(p.set(x - S.e, h - 0.03 * s - y0, z + S.n), q, e.setScalar(s));
    cerca.une(PIEZAS[id](r.en(id, k, 'pieza'), tono), m, propio ? undefined : tono); lejos.une(SENCILLA[id](r.en(id, k, 'lejos'), tono), m, propio ? undefined : tono);
    colonias.push({ id, x, y: h + alto * s * 0.5, z, s });
    if (id === 'anemona') bancos.push({ esp: 'payaso', modo: 'abrigo', x, y: h + 0.24 * s, z, n: 3, radio: 0.2 * s, alto: 0.2, suelo });
  }
  return { cerca, lejos, colonias, bancos, x: S.e, y: y0, z: -S.n };
}
export { _RLR };
