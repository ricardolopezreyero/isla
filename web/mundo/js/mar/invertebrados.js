// RLR · Isla La Encantada — Ricardo López Reyero
// Los que caminan, se arrastran o flotan: una función por fila de INVERTEBRADOS (especies.js), con el mismo nombre.
// Medidas de verdad en metros, el pie en el origen y +Y arriba. Las medusas van aparte: son de gelatina y laten.
import * as THREE from 'three';
import { AGUA, GLSL_AGUA } from './mar.js';
import { Malla, AT, uvAt, tubo, domo, tarjeta, lin, por } from './corales.js';

const TAU = Math.PI * 2, _RLR = 'Ricardo López Reyero', BLANCO = [1, 1, 1];
/** Gusano: tubo por puntos [x, y, z, radio] de un solo color (o uno por punto). */
const hilo = (M, pts, col, lados = 5, celda = AT.liso, fluo = 0) => tubo(M, pts.map(([x, y, z, r, c, m = 0]) => ({ x, y, z, r, c: c || col, m, f: 1 })), lados, celda, fluo);
/** Bola achatada. */
const bola = (r, M, x, y, z, rx, ry, rz, col, celda = AT.liso, seg = 8, an = 5, amp = 0.04) => domo(r, { rx, ry, rz, seg, an, celda, col, amp, bajo: 1.2 }, M, x, y, z);
const ojos = (r, M, x, y, z, q, col = [0.02, 0.02, 0.02]) => { for (const s of [-1, 1]) bola(r, M, x, y, z * s, q, q, q, col, AT.liso, 5, 3, 0); };
/** Estrella: brazos con lomo; `ancho` 0…1 del brazo, `alto` del centro. */
function estrella(r, { R, n = 5, ancho = 0.3, alto = 0.03, col, borde = col, celda = AT.lunares, afila = 1 }) {
  const M = new Malla(), c = M.v(0, alto * 1.15, 0, 0, 1, 0, ...uvAt(celda, 0.5, 0.5), por(col, 1.1)), PASOS = 5;
  const P = (a, d, y, k, tono) => M.v(Math.cos(a) * d, y, Math.sin(a) * d, Math.cos(a) * (1 - k) * 0.8, 0.35 + k, Math.sin(a) * (1 - k) * 0.8, ...uvAt(celda, 0.5 + Math.cos(a) * d / R * 0.47, 0.5 + Math.sin(a) * d / R * 0.47), tono);
  const cen = [], izq = [], der = []; let ant = null, pri = null;
  for (let b = 0; b < n; b++) {
    const a0 = b / n * TAU, largo = R * (0.94 + r() * 0.12), tuerce = (r() - 0.5) * 0.35, L = [], I = [], D = [];
    for (let k = 0; k <= PASOS; k++) { const t = k / PASOS, d = largo * (0.12 + 0.88 * t), w = ancho * R * Math.pow(1 - t * 0.94, 0.55 * afila) * (t < 0.99 ? 1 : 0.1), a = a0 + tuerce * t * t, da = Math.atan2(w, d), y = alto * (1 - t * 0.72); L.push(P(a, d, y, 1, por(col, 1.05))); I.push(P(a - da, Math.hypot(d, w), 0.002, 0, borde)); D.push(P(a + da, Math.hypot(d, w), 0.002, 0, borde)); }
    for (let k = 0; k < PASOS; k++) { M.cuad(I[k], L[k], L[k + 1], I[k + 1]); M.cuad(L[k], D[k], D[k + 1], L[k + 1]); }
    M.tri(c, L[0], I[0]); M.tri(c, D[0], L[0]); if (ant) M.tri(c, I[0], ant); else pri = I[0]; ant = D[0]; cen.push(L); izq.push(I); der.push(D);
  }
  M.tri(c, pri, ant);
  return { M, cen };
}
/** Erizo: testa redonda y sus púas. */
function erizo(r, { R, n, largo, grosor, testa, pua, punta = pua, celda = AT.liso, mueve = 0 }) {
  const M = new Malla(); bola(r, M, 0, R * 0.75, 0, R, R * 0.78, R, testa, AT.lunares, 9, 5);
  for (let k = 0; k < n; k++) {
    const y = 1 - (k + 0.5) / n * 1.18, q = Math.sqrt(Math.max(0, 1 - y * y)), a = k * 2.39996 + r() * 0.3, d = [Math.cos(a) * q + (r() - 0.5) * 0.2, y + (r() - 0.5) * 0.2, Math.sin(a) * q + (r() - 0.5) * 0.2], l = largo * (0.7 + r() * 0.4), P = (t, w, c, m = 0) => [d[0] * (R * 0.8 + l * t), Math.max(0.004, R * 0.75 + d[1] * (R * 0.8 + l * t)), d[2] * (R * 0.8 + l * t), w, c, m];
    hilo(M, [P(0, grosor, pua), P(1, grosor * 0.12, punta, mueve)], pua, 3, celda);
  }
  return M;
}

export const INVERT = {
  pulpo(r) {
    const M = new Malla(), c = lin('#a8623e'), o = lin('#7c4028'); domo(r, { rx: 0.085, ry: 0.10, rz: 0.07, seg: 10, an: 6, celda: AT.lunares, col: c, amp: 0.16, frec: 3, bajo: 1.0 }, M, -0.05, 0.11, 0);
    bola(r, M, 0.035, 0.085, 0, 0.055, 0.055, 0.058, c, AT.lunares); for (const s of [-1, 1]) { bola(r, M, 0.055, 0.135, 0.034 * s, 0.018, 0.016, 0.018, por(c, 1.3)); bola(r, M, 0.068, 0.137, 0.038 * s, 0.009, 0.004, 0.009, [0.02, 0.02, 0.02], AT.liso, 5, 3, 0); }
    for (let k = 0; k < 8; k++) { const a = k / 8 * TAU + r() * 0.3, g = (r() < 0.5 ? -1 : 1) * (1.2 + r()), l = 0.26 + r() * 0.14, p = []; for (let j = 0; j <= 7; j++) { const t = j / 7, b = a + g * t * t * 1.1, d = 0.03 + l * t; p.push([0.02 + Math.cos(b) * d, 0.05 * (1 - t) + 0.012 + Math.sin(t * 7 + k) * 0.008, Math.sin(b) * d, 0.021 * (1 - t * 0.86), j & 1 ? c : por(o, 1.2), t * 0.03]); } hilo(M, p, c, 5, AT.lunares); }
    return M;
  },
  langosta(r) {
    const M = new Malla(), c = lin('#5f7a6a'), o = lin('#33506a'), n = lin('#d8a050');
    hilo(M, [[0.15, 0.055, 0, 0.012], [0.12, 0.06, 0, 0.036], [0.06, 0.065, 0, 0.046], [0, 0.062, 0, 0.044]], c, 8, AT.lunares);
    const cola = []; for (let k = 0; k <= 10; k++) { const t = k / 10; cola.push([-t * 0.19, 0.056 - t * 0.022, 0, (0.041 - t * 0.014) * (k & 1 ? 1 : 0.86), k & 1 ? o : por(c, 1.15)]); } hilo(M, cola, c, 8, AT.rayas);
    for (let k = -2; k <= 2; k++) { const a = Math.PI + k * 0.38, b = M.v(-0.185, 0.034, 0, 0, 1, 0, ...uvAt(AT.rayas, 0.5, 0), o); const p = da => M.v(-0.185 + Math.cos(a + da) * 0.075, 0.02, Math.sin(a + da) * 0.075, 0, 1, 0, ...uvAt(AT.rayas, 0.5 + da * 2, 1), n); M.tri(b, p(-0.19), p(0.19)); }
    for (const s of [-1, 1]) { hilo(M, [[0.14, 0.07, 0.018 * s, 0.009], [0.22, 0.10, 0.05 * s, 0.007], [0.40, 0.15, 0.14 * s, 0.004, null, 0.02], [0.62, 0.17, 0.26 * s, 0.0015, null, 0.05]], por(o, 1.5), 4); hilo(M, [[0.14, 0.066, 0.01 * s, 0.004], [0.24, 0.12, 0.03 * s, 0.001, null, 0.02]], n, 3);
      for (let k = 0; k < 5; k++) { const x = 0.08 - k * 0.028, ab = (k - 1.5) * 0.028; hilo(M, [[x, 0.05, 0.03 * s, 0.006], [x + ab * -0.6, 0.085, 0.09 * s, 0.005], [x - ab * 1.6, 0.003, 0.155 * s, 0.002]], k & 1 ? c : n, 3); } }
    ojos(r, M, 0.145, 0.085, 0.017, 0.008); return M;
  },
  flecha(r) {
    const M = new Malla(), c = lin('#d8b070'), o = lin('#7a4a2a'); hilo(M, [[-0.022, 0.075, 0, 0.004], [-0.014, 0.078, 0, 0.014], [0.008, 0.084, 0, 0.009], [0.055, 0.108, 0, 0.0012]], c, 6, AT.rayas);
    for (const s of [-1, 1]) for (let k = 0; k < 5; k++) { const a = (k - 2) * 0.5 + 0.05, l = k === 4 ? 0.10 : 0.12, x = Math.sin(a), z = Math.cos(a) * s; hilo(M, [[x * 0.012, 0.075, z * 0.012, 0.0028, o], [x * l * 0.55, 0.125 - (k === 4 ? 0.04 : 0), z * l * 0.55, 0.0022, c], [x * l, k === 4 ? 0.05 : 0.002, z * l, 0.0012, k === 4 ? lin('#5a4ab0') : o]], c, 3); }
    ojos(r, M, 0.012, 0.092, 0.010, 0.004); return M;
  },
  ermitano(r) { const M = INVERT.caracol(r, lin('#a89a86'), 0.8), c = lin('#c8502a'); for (const s of [-1, 1]) { for (let k = 0; k < 3; k++) hilo(M, [[0.05, 0.02, 0.01 * s, 0.007], [0.075 + k * 0.012, 0.045, (0.035 + k * 0.012) * s, 0.006], [0.09 + k * 0.02, 0.002, (0.06 + k * 0.008) * s, 0.002]], k & 1 ? por(c, 1.6) : c, 4); bola(r, M, 0.10, 0.02, 0.028 * s, 0.02, 0.013, 0.012, por(c, 1.3), AT.lunares, 6, 4); hilo(M, [[0.06, 0.035, 0.008 * s, 0.003], [0.085, 0.062, 0.014 * s, 0.002]], c, 3); hilo(M, [[0.07, 0.035, 0.006 * s, 0.002], [0.15, 0.06, 0.04 * s, 0.0006, null, 0.02]], c, 3); } ojos(r, M, 0.086, 0.063, 0.014, 0.0045, [0.05, 0.25, 0.3]); return M; },
  caracol(r, col = lin('#cdbda4'), k = 1) {                                               // concha en espiral con hombros de espinas y boca rosa
    const M = new Malla(), V = 3, PV = 10, filas = [];
    for (let i = 0; i <= V * PV; i++) { const t = i / (V * PV), a = t * V * TAU, q = 0.012 + 0.052 * t, R = q * 0.62, cx = -0.075 + 0.105 * Math.pow(t, 0.75), cy = 0.05 + Math.cos(a) * R, cz = Math.sin(a) * R, esp = i % 3 === 0 ? 1.4 : 1; const f = []; for (let j = 0; j <= 6; j++) { const b = j / 6 * TAU, w = q * 0.62 * (Math.cos(b) > 0.4 ? esp : 1), nx = Math.sin(b), nr = Math.cos(b); f.push(M.v((cx + nx * w) * k, Math.max(0, (cy + Math.cos(a) * nr * w) * k), (cz + Math.sin(a) * nr * w) * k, nx, Math.cos(a) * nr, Math.sin(a) * nr, ...uvAt(AT.rayas, j / 6, (i % 8) / 8), por(col, 0.75 + 0.4 * (i % 3 === 0)))); } filas.push(f); }
    for (let i = 0; i < filas.length - 1; i++) for (let j = 0; j < 6; j++) M.cuad(filas[i][j], filas[i][j + 1], filas[i + 1][j + 1], filas[i + 1][j]);
    bola(r, M, 0.052 * k, 0.03 * k, 0.012 * k, 0.026 * k, 0.026 * k, 0.018 * k, lin('#e0667e')); hilo(M, [[0.05 * k, 0.02 * k, 0.01 * k, 0.018 * k], [0.10 * k, 0.012 * k, 0.012 * k, 0.005 * k]], por(col, 1.1), 5); return M;
  },
  nacar(r) { const M = new Malla(), c = lin('#6a705c'); for (const [abre, tono] of [[0.55, c], [0.95, por(c, 0.8)]]) { const p = [], cen = M.v(0, 0.01, 0, 0, 0.3, 1, ...uvAt(AT.placa, 0.5, 0.05), tono), den = M.v(0.004, 0.02, 0, 0, 0.3, 1, ...uvAt(AT.liso, 0.5, 0.5), lin('#e8e2d2')); for (let k = 0; k <= 10; k++) { const a = (k / 10 - 0.5) * 3.6, R = 0.075 * (1 + 0.08 * Math.sin(k * 2.7)); p.push([Math.sin(a) * R, Math.max(0.0, Math.cos(a) * R + 0.035) * Math.sin(abre + 0.6) + 0.004, (Math.cos(a) * R + 0.035) * Math.cos(abre + 0.6)]); }
      const f = (o, t, cel, dy) => p.map(([x, y, z], k) => M.v(x, y + dy, z, 0, 0.7, 0.7, ...uvAt(cel, k / 10, 0.95), t)), A = f(cen, por(tono, 1.3), AT.placa, 0.004), B = f(den, lin('#cfd4d6'), AT.liso, 0); for (let k = 0; k < 10; k++) { M.tri(cen, A[k], A[k + 1]); M.tri(den, B[k + 1], B[k]); } } return M; },
  estrellaAzul: r => estrella(r, { R: 0.085, ancho: 0.13, alto: 0.016, col: lin('#4a72b8'), borde: lin('#e0b04a'), afila: 0.7 }).M,
  estrellaChispas(r) { const { M, cen } = estrella(r, { R: 0.075, ancho: 0.46, alto: 0.035, col: lin('#d8a868'), borde: lin('#b07038') }), n = lin('#2a1812'); const pua = (x, y, z) => hilo(M, [[x, y - 0.004, z, 0.0055], [x, y + 0.014, z, 0.001]], n, 4); for (const L of cen) for (const k of [0, 2, 3]) pua(M.p[L[k] * 3], M.p[L[k] * 3 + 1], M.p[L[k] * 3 + 2]); pua(0, 0.04, 0); return M; },
  estrellaCojin(r) { const { M, cen } = estrella(r, { R: 0.12, ancho: 0.42, alto: 0.055, col: lin('#c8552e'), borde: lin('#e0a85a') }), n = lin('#f0c878'); for (const L of cen) for (const k of [0, 1, 2, 3, 4]) { const x = M.p[L[k] * 3], y = M.p[L[k] * 3 + 1], z = M.p[L[k] * 3 + 2]; hilo(M, [[x, y - 0.003, z, 0.007], [x, y + 0.011, z, 0.002]], n, 4); } return M; },
  estrellaSol: r => estrella(r, { R: 0.10, n: 22, ancho: 0.062, alto: 0.022, col: lin('#6a6e5c'), borde: lin('#c8bfa2'), afila: 0.6 }).M,
  erizo: r => erizo(r, { R: 0.035, n: 54, largo: 0.17, grosor: 0.0017, testa: lin('#17141a'), pua: lin('#1c1920'), punta: lin('#3a3442'), mueve: 0.03 }),
  erizoLapiz: r => erizo(r, { R: 0.026, n: 26, largo: 0.045, grosor: 0.0048, testa: lin('#4a2c22'), pua: lin('#8a6a50'), punta: lin('#b89a7c'), celda: AT.rayas }),
  erizoFlor(r) { const M = erizo(r, { R: 0.055, n: 40, largo: 0.014, grosor: 0.0014, testa: lin('#c87a8c'), pua: lin('#e8d2d0') }); for (let k = 0; k < 46; k++) { const y = 1 - (k + 0.5) / 46, q = Math.sqrt(1 - y * y), a = k * 2.39996, x = Math.cos(a) * q, z = Math.sin(a) * q, c = M.v(x * 0.062, 0.041 + y * 0.052, z * 0.062, x, y, z, ...uvAt(AT.liso, 0.5, 0.5), lin('#a83a5a'), 0.004), f = []; for (let j = 0; j < 5; j++) { const b = j / 5 * TAU, u = Math.cos(b) * 0.009, v = Math.sin(b) * 0.009; f.push(M.v(x * 0.068 - z * u - x * y * v, 0.041 + y * 0.058 + q * v, z * 0.068 + x * u - z * y * v, x, y, z, ...uvAt(AT.liso, 0.2, 0.2), lin('#f2d4d2'), 0.006)); } for (let j = 0; j < 5; j++) M.tri(c, f[j], f[(j + 1) % 5]); } return M; },
  pepino(r) { const M = new Malla(), c = lin('#6a4630'), p = []; for (let k = 0; k <= 8; k++) { const t = k / 8, s = Math.sin(Math.PI * (0.06 + t * 0.88)); p.push([(t - 0.5) * 0.27, 0.036 * s + 0.004, Math.sin(t * 3) * 0.02, 0.038 * Math.sqrt(s), por(c, 0.9 + (k & 1) * 0.2)]); } hilo(M, p, c, 9, AT.lunares); for (let k = 0; k < 34; k++) { const t = 0.06 + 0.88 * r(), a = (r() - 0.5) * 2.4, s = Math.sin(Math.PI * t), q = 0.038 * Math.sqrt(s), x = (t - 0.5) * 0.27, z0 = Math.sin(t * 3) * 0.02; hilo(M, [[x, 0.036 * s + Math.cos(a) * q * 0.9, z0 + Math.sin(a) * q * 0.9, 0.006], [x, 0.036 * s + Math.cos(a) * (q + 0.015), z0 + Math.sin(a) * (q + 0.015), 0.001]], lin('#c88a4a'), 4); } return M; },
  caballito(r) {                                                                          // parado, con la cola enroscada en su rama
    const M = new Malla(), c = lin('#c89a4a'), o = lin('#8a5a2e'), p = []; for (let k = 0; k <= 26; k++) { const t = k / 26; let x, y, q; if (t < 0.42) { const u = t / 0.42; y = 0.21 - u * 0.10; x = 0.012 - 0.022 * Math.sin(u * 2.6); q = 0.011 + 0.013 * Math.sin(Math.PI * Math.min(1, 0.25 + u * 0.8)); } else { const u = (t - 0.42) / 0.58, a = 1.5 + u * 7.6, R = 0.036 * (1 - u * 0.8); y = 0.072 + 0.038 * (1 - u) + Math.sin(a) * R - 0.036 * (1 - u * 0.6); x = 0.0 + Math.cos(a) * R + 0.012 * u; q = 0.0125 * (1 - u * 0.82); } p.push([x, y, 0, q * (k & 1 ? 1.12 : 0.92), k & 1 ? c : o]); } hilo(M, p, c, 6, AT.rayas);
    hilo(M, [[0.002, 0.215, 0, 0.010], [0.014, 0.228, 0, 0.016], [0.030, 0.222, 0, 0.011], [0.045, 0.214, 0, 0.0055], [0.066, 0.206, 0, 0.0055]], c, 7, AT.rayas); hilo(M, [[0.010, 0.238, 0, 0.006], [0.004, 0.254, 0, 0.002]], o, 4); ojos(r, M, 0.022, 0.230, 0.012, 0.004, [0.05, 0.04, 0.02]);
    const a = M.v(-0.022, 0.155, 0, 0, 0, 1, ...uvAt(AT.rayas, 0, 0), por(c, 1.3)), b = M.v(-0.022, 0.125, 0, 0, 0, 1, ...uvAt(AT.rayas, 1, 0), por(c, 1.3)), d = M.v(-0.045, 0.128, 0, 0, 0, 1, ...uvAt(AT.rayas, 1, 1), por(c, 1.6), 0.02), e = M.v(-0.043, 0.152, 0, 0, 0, 1, ...uvAt(AT.rayas, 0, 1), por(c, 1.6), 0.02); M.cuad(a, b, d, e); return M;
  },
  anemonaTubo(r) { const M = new Malla(), c = lin('#c9b8c8'), t = lin('#6a4a68'); hilo(M, [[0, -0.02, 0, 0.022], [0, 0.10, 0, 0.024], [0, 0.112, 0, 0.018]], lin('#5a4a40'), 7, AT.liso); for (const [n, R, h, w] of [[26, 0.13, 0.10, 0.0036], [14, 0.045, 0.05, 0.003]]) for (let k = 0; k < n; k++) { const a = k / n * TAU + r() * 0.1, l = 0.85 + r() * 0.3, C = Math.cos(a), S = Math.sin(a), P = (q, y, w2, col, m) => [C * R * q * l, 0.105 + y * h, S * R * q * l, w2, col, m]; hilo(M, [P(0.12, 0, w, t, 0), P(0.42, 0.75, w, c, 0.03), P(0.8, 0.95, w * 0.8, k & 1 ? c : por(c, 1.3), 0.08), P(1.08, 0.55, w * 0.2, por(c, 1.4), 0.14)], c, 3, AT.liso, 0.8); } return M; },
};

// ── Medusas ─────────────────────────────────────────────────────────────────────────────────────────────────
const campana = (P, seg, col) => { const M = new Malla(), f = []; for (const [q, y, a] of P) { const l = []; for (let j = 0; j <= seg; j++) { const t = j / seg * TAU; l.push(M.v(Math.cos(t) * q, y, Math.sin(t) * q, Math.cos(t) * q, 0.05 + y, Math.sin(t) * q, j / seg, y, col, a)); } f.push(l); } for (let i = 0; i < f.length - 1; i++) for (let j = 0; j < seg; j++) M.cuad(f[i][j], f[i][j + 1], f[i + 1][j + 1], f[i + 1][j]); return M; };
export const MEDUSA = {
  medusaBala(r) { const M = campana([[0.001, 0.085, 0.75], [0.05, 0.078, 0.75], [0.082, 0.05, 0.8], [0.092, 0.012, 0.9], [0.086, -0.02, 1]], 16, lin('#d8e2ea')); for (let k = 0; k < 8; k++) { const a = k / 8 * TAU, C = Math.cos(a), S = Math.sin(a); hilo(M, [[C * 0.02, 0.0, S * 0.02, 0.016], [C * 0.032, -0.05, S * 0.032, 0.018], [C * 0.024, -0.105, S * 0.024, 0.005]], lin('#c8a88c'), 5); } for (let k = 0; k < M.a.length; k += 3) if (M.p[k + 1] < -0.021 || Math.hypot(M.p[k], M.p[k + 2]) < 0.04 && M.p[k + 1] < 0.03) M.a[k] = 0.85; return M; },
  medusaLuna(r) { const M = campana([[0.001, 0.055, 0.25], [0.06, 0.05, 0.28], [0.11, 0.034, 0.32], [0.145, 0.006, 0.5], [0.15, -0.012, 0.8]], 24, lin('#c8d4e6')); for (let k = 0; k < 4; k++) { const a = k / 4 * TAU + 0.4, p = []; for (let j = 0; j <= 8; j++) { const b = a + Math.PI + (j / 8 - 0.5) * 4.4; p.push([Math.cos(a) * 0.042 + Math.cos(b) * 0.024, 0.026, Math.sin(a) * 0.042 + Math.sin(b) * 0.024, 0.0055]); } const v0 = M.a.length; hilo(M, p, lin('#c88ab0'), 4); for (let i = v0; i < M.a.length; i += 3) M.a[i] = 0.75; const v1 = M.a.length; hilo(M, [[Math.cos(a) * 0.012, 0.01, Math.sin(a) * 0.012, 0.007], [Math.cos(a) * 0.05, -0.06, Math.sin(a) * 0.05, 0.005], [Math.cos(a) * 0.075, -0.14, Math.sin(a) * 0.075, 0.001]], lin('#d8d8ea'), 4); for (let i = v1; i < M.a.length; i += 3) M.a[i] = 0.5; }
    for (let k = 0; k < 40; k++) { const a = k / 40 * TAU, C = Math.cos(a), S = Math.sin(a), v = M.a.length; hilo(M, [[C * 0.148, -0.01, S * 0.148, 0.0012], [C * 0.142, -0.06 - r() * 0.03, S * 0.142, 0.0003]], lin('#e0e6f0'), 3); for (let i = v; i < M.a.length; i += 3) M.a[i] = 0.35; } return M; },
};
/** Gelatina: se transparenta de frente y se ve en la orilla; la campana late y con cada latido sube un poco. (aux.x = qué tan opaca) */
export function materialMedusa(uRadio) {
  return new THREE.ShaderMaterial({
    uniforms: { uRadio, ...AGUA, ...THREE.UniformsLib.fog }, fog: true, transparent: true, depthWrite: false, side: THREE.DoubleSide,
    vertexShader: /* glsl */`
      attribute vec3 tinte, aux; attribute vec4 iCol; uniform float uT; varying vec3 vW, vN, vC; varying float vO;
      #include <fog_pars_vertex>
      void main(){
        vec3 o = instanceMatrix[3].xyz; float f = uT * 1.7 + o.x * 3.1 + o.z * 1.7, l = 0.5 + 0.5 * sin(f), borde = smoothstep(0.06, -0.02, position.y);
        vec3 p = position; p.xz *= 1.0 + (l - 0.5) * 0.34 * borde; p.y += (l - 0.5) * 0.02 * borde + sin(f - 1.2) * 0.02;
        p.xz += vec2(sin(uT * 1.1 + p.y * 14.0 + o.x), cos(uT * 0.9 + p.y * 12.0 + o.z)) * max(-p.y, 0.0) * 0.16;
        p *= 1.0 - smoothstep(iCol.w * 0.8, iCol.w, distance(cameraPosition, o));
        vec4 w = instanceMatrix * vec4(p, 1.0); w.xyz += vec3(sin(uT * 0.21 + o.z), sin(uT * 0.33 + o.x) * 0.5, cos(uT * 0.18 + o.x)) * 0.55; w.y = min(w.y, -0.25);
        vW = w.xyz; vN = normalize(mat3(instanceMatrix) * normal); vC = tinte; vO = aux.x;
        vec4 mvPosition = viewMatrix * w; gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      precision highp float; varying vec3 vW, vN, vC; varying float vO;
      #include <common>
      #include <fog_pars_fragment>
      ${GLSL_AGUA}
      void main(){
        vec3 V = normalize(cameraPosition - vW), N = normalize(vN); float b = pow(1.0 - abs(dot(N, V)), 1.6), prof = max(-vW.y, 0.0);
        vec3 col = vC * (uLuzCol * atenua(prof) * (0.55 + 0.5 * b + 0.5 * causticas(vW)) + uAmbCol * atenua(prof * 0.6)) + vec3(0.10, 0.45, 0.65) * uNocheA * (0.05 + 0.25 * b);
        gl_FragColor = vec4(traga(col, vW), clamp(vO * (0.34 + 0.75 * b), 0.0, 0.92));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  });
}
export { _RLR };
