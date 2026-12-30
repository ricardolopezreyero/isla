// RLR · Isla La Encantada — Ricardo López Reyero
// El obrero del fondo: esculpe el paso inundado por rebanadas de 48 m, en otro hilo, para que la imagen nunca se detenga. De la matemática
// de fondo_traza.js saca la roca (redes de superficie), le siembra lo que toca a cada tramo (columnas, cristales, raíces, basalto, el barco…)
// y deja horneada en cada vértice la luz que le llega. Devuelve arreglos listos para la gráfica; no sabe nada de three.js.
// El mismo archivo es la página y el ayudante:  prepara(alturas)  ·  pide(k, { h, dens }) → Promise<rebanada>  ·  ruidos() → texturas del sombreador
// Atributos: aN normal+oclusión · aLuz luz de lo que brilla (raíz, tope 4) + claridad de afuera · aTipo calcita, brasa, brillo propio, clase
//            (0 roca · 0.5 madera · 1 liso) · aTinte color + aspereza.
import { campo, fijaAltura, normal, RUTA, N, TRAMOS, LADO, caja, azarDe, vn, fija, suave, deBoca, BOCAS, ESCALERA, PUERTA, C } from './fondo_traza.js';

const { X, Y, Z, RX, RY, TR, S } = RUTA, TAU = Math.PI * 2;
const id = i => TRAMOS[TR[fija(i, 0, N - 1)]].id;
const lado = i => { const a = Math.max(0, i - 1), b = Math.min(N - 1, i + 1), dx = X[b] - X[a], dz = Z[b] - Z[a], l = Math.hypot(dx, dz) || 1; return [-dz / l, dx / l, dx / l, dz / l]; };

/** Del eje del paso, hacia el ángulo `a` (0 = derecha, π/2 = arriba), hasta topar con roca. Devuelve punto y normal (hacia el agua). */
const _n = [0, 0, 0];
function topa(i, a, corre = 0) {
  const [sx, sz, fx, fz] = lado(i), ca = Math.cos(a), sa = Math.sin(a), x0 = X[i] + fx * corre, y0 = Y[i], z0 = Z[i] + fz * corre; let t = 1.2, g = campo(x0 + sx * ca * t, y0 + sa * t, z0 + sz * ca * t);
  for (let k = 0; k < 40 && t < 34; k++) { t += Math.max(0.16, -g * 0.7); g = campo(x0 + sx * ca * t, y0 + sa * t, z0 + sz * ca * t); if (g > -0.04) break; }
  const p = [x0 + sx * ca * t, y0 + sa * t, z0 + sz * ca * t]; normal(p[0], p[1], p[2], _n, 0.3); return { p, n: [-_n[0], -_n[1], -_n[2]], t };
}
/** Piso (o techo, con sube = 1) en la vertical de un punto que está en el agua. */
function vertical(x, y, z, sube) {
  let g = campo(x, y, z); if (g > -0.3) return null;
  for (let k = 0; k < 60; k++) { y += (sube ? 1 : -1) * Math.max(0.08, -g * 0.7); g = campo(x, y, z); if (g > -0.03) return y; } return null;
}

// ── Lo que alumbra ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
// Se decide por el lugar en la ruta (no por la rebanada): dos rebanadas vecinas ven los mismos focos y la luz no se corta entre ellas.
const VIVOS = [[0.10, 0.55, 1.0], [0.08, 0.95, 0.72], [0.62, 0.20, 1.0], [0.05, 0.80, 1.0], [1.0, 0.25, 0.62]];
const GEMAS = [[0.62, 0.42, 1.0], [0.30, 0.86, 1.0], [1.0, 0.52, 0.74], [0.56, 0.66, 1.0]];
const focosDe = new Map();
function focos(i) {
  if (focosDe.has(i)) return focosDe.get(i);
  const r = azarDe(9100 + i * 31), L = [], t = id(i), foco = (p, col, f, R, que, mas) => L.push({ x: p[0], y: p[1], z: p[2], c: [col[0] * f, col[1] * f, col[2] * f], R, que, i, ...mas });
  const sobre = (a, d) => { const h = topa(i, a); return { ...h, q: [h.p[0] + h.n[0] * d, h.p[1] + h.n[1] * d, h.p[2] + h.n[2] * d] }; };
  if (i > 3 && i < N - 4) {
    if (t === 'cristales' && RX[i] > 5.0) { const a = r() < 0.55 ? -0.35 - r() * 0.75 : r() * TAU, s = r() < 0.5 ? a : Math.PI - a, h = sobre(s, 1.4), g = Math.floor(i / 9) % 4; foco(h.q, GEMAS[r() < 0.8 ? g : (g + 1) % 4], 1.5 + r() * 1.2, 9, 'gema', { h, tam: 1.5 + r() * r() * 4.6, tono: g }); }
    if (t === 'viva') for (let w = 0; w < 2; w++) { const h = sobre(r() * TAU, 0.6); foco(h.q, VIVOS[(Math.floor(i / 7) + (r() < 0.25 ? 1 : 0)) % 5], 0.5 + r() * 0.65, 6, 'vivo', { h, tam: 0.8 + r() * 1.5 }); }
    if (t === 'brasa' && i % 2 === 0) { const h = sobre((r() < 0.5 ? -0.55 : -2.6) + (r() - 0.5) * 0.5, 1.0); foco(h.q, [1.0, 0.30, 0.055], 2.3 + r() * 1.8, 10, 'brasa', { h, tam: 1 + r() * 1.6 }); }
    if ((t === 'raices' || t === 'columnas' || t === 'bruma' || t === 'nacar') && i % 4 === 0) {
      const h = sobre(-0.2 - r() * 0.6 - (r() < 0.5 ? Math.PI * 0.62 : 0), 0.7), col = { raices: [0.35, 1.0, 0.42], columnas: [1.0, 0.66, 0.30], bruma: [0.52, 0.80, 1.0], nacar: [1.0, 0.82, 0.62] }[t];
      foco(h.q, col, t === 'nacar' ? 1.5 : 1.15, 9, t === 'raices' ? 'hongo' : t === 'nacar' ? 'perla' : 'anemona', { h, tam: 0.8 + r() * 0.8 });
    }
    if ((t === 'haces' && i % 5 === 2 && RX[i] > 7) || (t === 'canon' && i % 7 === 3) || (t === 'raices' && i % 11 === 4) || (t === 'barco' && i % 9 === 4 && RX[i] > 8)) {
      const [sx, sz] = lado(i), o = (r() - 0.5) * RX[i] * 0.95, x = X[i] + sx * o, z = Z[i] + sz * o, y1 = vertical(x, Y[i], z, 1), y0 = vertical(x, Y[i], z, 0);
      if (y1 !== null && y0 !== null) { const col = t === 'raices' ? [0.62, 1.0, 0.52] : [0.62, 0.94, 1.0]; foco([x, y0 + 1.6, z], col, t === 'haces' ? 2.3 : 1.4, 9, 'haz', { y0, y1, ancho: 1.2 + r() * 1.7, k: t === 'haces' ? 1 : 0.6 }); foco([x, y1 - 1.5, z], col, 1.7, 8, 'nada'); }
    }
    // en cada estrechez, un anillo de pólipos: es lo que se alcanza a ver desde la sala anterior y dice por dónde se sigue
    if (RX[i] < 4.9 && i % 2 === 0 && deBoca(X[i], Z[i]) > 6 && (Z[i] > 565 || Z[i] < 500)) { const h = sobre(r() * TAU, 0.6); foco(h.q, [0.20, 0.92, 0.86], t === 'viva' ? 0.45 : 0.95, 7, 'anemona', { h, tam: 0.7 + r() * 0.6 }); }
  }
  if (Math.abs(Z[i] - 536) < 1.6) {
    foco([45.5, 3.6, 516], [1.0, 0.62, 0.30], 3.0, 13, 'nada'); foco([37, 3.4, 511.5], [1.0, 0.62, 0.30], 2.0, 11, 'nada'); foco([24, -3.6, 540], [0.12, 0.78, 0.82], 3.2, 16, 'nada'); foco([33, -2.4, 526], [0.14, 0.86, 0.80], 2.4, 12, 'nada');
    foco([46.5, 23.6, 548], [0.10, 0.62, 0.60], 0.55, 8, 'nada');
    for (const [x, z, y] of ESCALERA.slice(1, 8)) foco([x + 0.7, y + 0.6, z], [1.0, 0.64, 0.32], y > 14 ? 0.34 : 1.0, 7, 'nada');
  }
  if (Math.abs(Z[i] - 1598) < 1.6) foco([BARCO.x + 1.0, BARCO.y + 2.6, BARCO.z - 4], [1.0, 0.62, 0.26], 2.6, 11, 'nada'), foco([X[i], Y[i] + 4, Z[i]], [0.24, 0.62, 0.72], 1.7, 17, 'nada');
  focosDe.set(i, L); return L;
}
const BARCO = { x: -103.5, y: -31, z: 1597, giro: 0.42 };

function luzEn(x, y, z, nx, ny, nz, F, o) {
  let r = 0, g = 0, b = 0;
  for (const f of F) {
    const dx = f.x - x, dy = f.y - y, dz = f.z - z, d2 = dx * dx + dy * dy + dz * dz, R = f.R * 1.9; if (d2 > R * R) continue;
    const d = Math.sqrt(d2) + 1e-3, c = (dx * nx + dy * ny + dz * nz) / d, w = Math.max(0, c * 0.72 + 0.28) * (1 - d / R) ** 2 / (1 + d2 * 14 / (f.R * f.R)); r += f.c[0] * w; g += f.c[1] * w; b += f.c[2] * w;
  }
  o[0] = r; o[1] = g; o[2] = b;
}
/** Cuánta luz del día entra desde la boca más cercana. */
function claridad(x, y, z) {
  const b = deBoca(x, z); if (b < 40) { const h = alturaAqui(x, -z); if (y > h - 1 && b < 4) return 1; }
  let m = 0; for (const q of BOCAS) { const s = q.id === 's' ? 0 : S[N - 1], i = indice(z), a = Math.abs(S[i] - s) - 10; if (a < 90) m = Math.max(m, Math.exp(-Math.max(0, a) / 13)); } return m;
}
let alturaAqui = () => 0;
const indice = z => { let a = 0, b = N - 1; while (b - a > 1) { const m = (a + b) >> 1; if (Z[m] > z) a = m; else b = m; } return a; };

// ── Una malla que se va llenando ────────────────────────────────────────────────────────────────────────────────────────────────────
class Masa {
  constructor() { this.p = []; this.n = []; this.t = []; this.c = []; this.ix = []; }
  v(x, y, z, nx, ny, nz, tipo, tin) { this.p.push(x, y, z); this.n.push(nx, ny, nz); this.t.push(tipo[0], tipo[1], tipo[2], tipo[3]); this.c.push(tin[0], tin[1], tin[2], tin[3] ?? 0.8); return this.p.length / 3 - 1; }
  /** Cuerpo de revolución (o prisma) sobre un camino de puntos [x, y, z, radio]. `lados` pocos y `duro` = facetas. */
  tubo(C_, lados, tipo, tin, o = {}) {
    const m = C_.length; let ax = [0, 1, 0], ux = [1, 0, 0]; const base = this.p.length / 3, L = o.duro ? lados * 2 : lados;
    for (let k = 0; k < m; k++) {
      const a = C_[Math.max(0, k - 1)], b = C_[Math.min(m - 1, k + 1)], q = C_[k], dl = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) || 1; ax = [(b[0] - a[0]) / dl, (b[1] - a[1]) / dl, (b[2] - a[2]) / dl];
      if (k === 0) ux = Math.abs(ax[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
      const dp = ux[0] * ax[0] + ux[1] * ax[1] + ux[2] * ax[2]; ux = [ux[0] - ax[0] * dp, ux[1] - ax[1] * dp, ux[2] - ax[2] * dp]; const ul = Math.hypot(...ux) || 1; ux = ux.map(v => v / ul);
      const w = [ax[1] * ux[2] - ax[2] * ux[1], ax[2] * ux[0] - ax[0] * ux[2], ax[0] * ux[1] - ax[1] * ux[0]], dr = ((b[3] - a[3]) / dl);
      for (let j = 0; j < L; j++) {
        const s = o.duro ? Math.floor((j + 1) / 2) : j, an = s / lados * TAU + (o.gira || 0), sn = o.duro ? (Math.floor(j / 2) + 0.5) / lados * TAU + (o.gira || 0) : an, r = q[3] * (o.onda ? o.onda(an, k / (m - 1)) : 1);
        const ca = Math.cos(an), sa = Math.sin(an), cn = Math.cos(sn), nn = Math.sin(sn), nl = Math.hypot(1, dr);
        const N_ = [(ux[0] * cn + w[0] * nn - ax[0] * dr) / nl, (ux[1] * cn + w[1] * nn - ax[1] * dr) / nl, (ux[2] * cn + w[2] * nn - ax[2] * dr) / nl], tc = o.tinte ? o.tinte(k / (m - 1), tin) : tin;
        this.v(q[0] + (ux[0] * ca + w[0] * sa) * r, q[1] + (ux[1] * ca + w[1] * sa) * r, q[2] + (ux[2] * ca + w[2] * sa) * r, N_[0], N_[1], N_[2], o.tipo ? o.tipo(k / (m - 1), tipo) : tipo, tc);
      }
    }
    for (let k = 0; k < m - 1; k++) for (let j = 0; j < lados; j++) {
      const a = o.duro ? base + k * L + (j * 2) % L : base + k * L + j, b = o.duro ? a + 1 : base + k * L + (j + 1) % lados; this.ix.push(a, b, a + L, b, b + L, a + L);
    }
    if (o.tapa) { const q = C_[m - 1], c = this.v(q[0] + ax[0] * (o.pico || 0), q[1] + ax[1] * (o.pico || 0), q[2] + ax[2] * (o.pico || 0), ...ax, tipo, tin), b0 = base + (m - 1) * L; for (let j = 0; j < lados; j++) { const a = o.duro ? b0 + (j * 2) % L : b0 + j, b = o.duro ? a + 1 : b0 + (j + 1) % lados; this.ix.push(a, b, c); } }
  }
  /** Caja orientada: centro, ejes (tres vectores unitarios) y medios lados. */
  caja(c, e, m, tipo, tin) {
    for (let f = 0; f < 6; f++) {
      const k = f >> 1, s = f & 1 ? -1 : 1, a = (k + 1) % 3, b = (k + 2) % 3, i0 = this.p.length / 3;
      for (const [u, w] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) this.v(...[0, 1, 2].map(q => c[q] + e[k][q] * m[k] * s + e[a][q] * m[a] * u * s + e[b][q] * m[b] * w), e[k][0] * s, e[k][1] * s, e[k][2] * s, tipo, tin);
      this.ix.push(i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3);
    }
  }
  /** Piedra o bola abollada. */
  bola(c, r, tipo, tin, o = {}) {
    const A = o.a || 7, B = o.b || 5, i0 = this.p.length / 3, ay = o.ay || 1, s = o.s || 0;
    for (let j = 0; j <= B; j++) for (let i = 0; i <= A; i++) {
      const f = j / B * Math.PI, a = (i % A) / A * TAU, x = Math.sin(f) * Math.cos(a), y = Math.cos(f), z = Math.sin(f) * Math.sin(a), k = 1 + (o.rug || 0) * (vn(x * 1.7 + s, y * 1.7 + s * 0.3, z * 1.7) + 0.35 * vn(x * 4.1 + s, y * 4.1, z * 4.1 + s));
      this.v(c[0] + x * r * k, c[1] + y * r * k * ay, c[2] + z * r * k, x, y / ay, z, tipo, tin);
    }
    if (o.rug > 0.3) {                                                // la luz sigue las abolladuras: normales de la forma, no de la esfera
      const P = this.p, N_ = this.n, W = A + 1;
      for (let j = 1; j < B; j++) for (let i = 0; i <= A; i++) {
        const q = i % A, a = (i0 + j * W + (q + 1) % A) * 3, b = (i0 + j * W + (q + A - 1) % A) * 3, d = (i0 + (j - 1) * W + q) * 3, e = (i0 + (j + 1) * W + q) * 3, ux = P[a] - P[b], uy = P[a + 1] - P[b + 1], uz = P[a + 2] - P[b + 2], wx = P[d] - P[e], wy = P[d + 1] - P[e + 1], wz = P[d + 2] - P[e + 2];
        let nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx; const t = (i0 + j * W + i) * 3, l = Math.hypot(nx, ny, nz) || 1, sg = nx * N_[t] + ny * N_[t + 1] + nz * N_[t + 2] < 0 ? -1 / l : 1 / l; N_[t] = nx * sg; N_[t + 1] = ny * sg; N_[t + 2] = nz * sg;
      }
    }
    for (let j = 0; j < B; j++) for (let i = 0; i < A; i++) { const a = i0 + j * (A + 1) + i, b = a + 1, d = a + A + 1; if (j > 0) this.ix.push(a, b, d); if (j < B - 1) this.ix.push(b, d + 1, d); }
  }
  empaca(F, conAO) {
    const m = this.p.length / 3; if (!m) return null;
    const pos = new Float32Array(this.p), n8 = new Int8Array(m * 4), l8 = new Uint8Array(m * 4), t8 = new Uint8Array(m * 4), c8 = new Uint8Array(m * 4), o = [0, 0, 0];
    for (let i = 0; i < m; i++) {
      let [nx, ny, nz] = [this.n[i * 3], this.n[i * 3 + 1], this.n[i * 3 + 2]]; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
      const x = pos[i * 3], y = pos[i * 3 + 1], z = pos[i * 3 + 2];
      let ao = 1; if (conAO) ao = fija(0.30 + 0.42 * fija(-campo(x + nx * 0.7, y + ny * 0.7, z + nz * 0.7) / 0.7, 0, 1) + 0.30 * fija(-campo(x + nx * 2.4, y + ny * 2.4, z + nz * 2.4) / 2.2, 0, 1), 0, 1);
      if (y > 15 && z > 500 && z < 560) ao *= 0.28 + 0.72 * suave(PUERTA + 1, PUERTA + 13, x);                 // arriba la escalera se va oscureciendo: llega con la luz de la puerta de al lado
      n8[i * 4] = nx * 127; n8[i * 4 + 1] = ny * 127; n8[i * 4 + 2] = nz * 127; n8[i * 4 + 3] = ao * 127;
      luzEn(x, y, z, nx, ny, nz, F, o); for (let q = 0; q < 3; q++) l8[i * 4 + q] = Math.sqrt(fija(o[q] * (y > 15 && z > 500 ? ao : 0.45 + 0.55 * ao) / 4, 0, 1)) * 255; l8[i * 4 + 3] = claridad(x, y, z) * 255;
      for (let q = 0; q < 4; q++) { t8[i * 4 + q] = fija(this.t[i * 4 + q], 0, 1) * 255; c8[i * 4 + q] = fija(this.c[i * 4 + q] / (q < 3 ? 1.6 : 1), 0, 1) * 255; }
    }
    return { pos, n8, l8, t8, c8, ix: m > 65535 ? new Uint32Array(this.ix) : new Uint16Array(this.ix) };
  }
}

// ── La roca ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
function roca(k, h, M) {
  const c = caja(k); if (c[0] > c[3]) return;
  const i0 = Math.floor(c[0] / h), j0 = Math.floor(c[1] / h), l0 = Math.round(c[2] / h) - 1, nx = Math.ceil(c[3] / h) - i0 + 1, ny = Math.ceil(c[4] / h) - j0 + 1, nz = Math.round(LADO / h) + 2, nxy = nx * ny, G = new Float32Array(nxy * nz), B = 6;
  for (let bl = 0; bl < nz; bl += B) for (let bj = 0; bj < ny; bj += B) for (let bi = 0; bi < nx; bi += B) {
    const e1 = Math.min(nx, bi + B), e2 = Math.min(ny, bj + B), e3 = Math.min(nz, bl + B), g = campo((i0 + bi + B / 2) * h, (j0 + bj + B / 2) * h, (l0 + bl + B / 2) * h), lejos = Math.abs(g) > B * h * 1.05 + 1.1;
    for (let l = bl; l < e3; l++) for (let j = bj; j < e2; j++) for (let i = bi; i < e1; i++) G[i + j * nx + l * nxy] = lejos ? g : campo((i0 + i) * h, (j0 + j) * h, (l0 + l) * h, true);
  }
  const V = new Int32Array(nxy * nz).fill(-1), n = [0, 0, 0];
  const vertice = (i, j, l) => {
    const q = i + j * nx + l * nxy; if (V[q] >= 0) return V[q];
    let sx = 0, sy = 0, sz = 0, m = 0;
    for (let e = 0; e < 12; e++) {
      const ax = e >> 2, u = e & 1, w = (e >> 1) & 1, a = ax === 0 ? [0, u, w] : ax === 1 ? [u, 0, w] : [u, w, 0], qa = q + a[0] + a[1] * nx + a[2] * nxy, qb = qa + (ax === 0 ? 1 : ax === 1 ? nx : nxy), ga = G[qa], gb = G[qb];
      if ((ga < 0) === (gb < 0)) continue; const t = ga / (ga - gb); sx += a[0] + (ax === 0 ? t : 0); sy += a[1] + (ax === 1 ? t : 0); sz += a[2] + (ax === 2 ? t : 0); m++;
    }
    m ||= 1; let x = (i0 + i + sx / m) * h, y = (j0 + j + sy / m) * h, z = (l0 + l + sz / m) * h;
    normal(x, y, z, n, 0.16, true); const g = fija(campo(x, y, z, true), -h * 0.35, h * 0.35); x -= n[0] * g; y -= n[1] * g; z -= n[2] * g;
    // de qué está hecha aquí la piedra
    const qi = C.i, t = TRAMOS[TR[qi]], tid = t.id, vario = vn(x * 0.22, y * 0.22, z * 0.22);
    const techo = suave(0.1, 0.7, n[1]), cal = { columnas: 0.75, nacar: 1, gruta: 0.45, haces: 0.35, raices: 0.25, cristales: 0.35, barco: 0.12, bruma: 0.35, canon: 0.15 }[tid] || 0;
    const calcita = fija(cal * (0.35 + 0.8 * vn(x * 0.11 + 5, y * 0.05, z * 0.11) + 0.45 * techo), 0, 1), brasa = tid === 'brasa' ? fija(0.62 + 0.9 * vn(x * 0.05, y * 0.05, z * 0.05 + 40) - 0.3 * techo, 0, 1) * suave(0, 40, Math.min(S[qi] - S0.brasa, S1.brasa - S[qi])) : 0, vivo = tid === 'viva' ? fija(0.35 + 1.1 * vn(x * 0.13, y * 0.13 + 9, z * 0.13), 0, 1) : 0;
    const f = 1 + 0.16 * vario;
    return V[q] = M.v(x, y, z, -n[0], -n[1], -n[2], [calcita, brasa, vivo, 0], [t.tinte[0] * f, t.tinte[1] * f, t.tinte[2] * f, enCerro(x, y, z) ? 0.1 : 0.85]);
  };
  const vale = (x, y, z) => { if (x < PUERTA - 1.0 && y > 15) return false; const b = deBoca(x, z); return !(b > 2.6 && b < 24 && y > alturaAqui(x, -z) - 1.0); };
  const cuad = (a, b, c1, d, si) => { if (!vale(M.p[a * 3], M.p[a * 3 + 1], M.p[a * 3 + 2])) return; if (si) M.ix.push(a, b, c1, a, c1, d); else M.ix.push(a, c1, b, a, d, c1); };
  for (let l = 1; l < nz - 1; l++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
    const q = i + j * nx + l * nxy, s = G[q] < 0;
    if (s !== G[q + 1] < 0) cuad(vertice(i, j - 1, l - 1), vertice(i, j, l - 1), vertice(i, j, l), vertice(i, j - 1, l), !s);
    if (s !== G[q + nx] < 0) cuad(vertice(i - 1, j, l - 1), vertice(i - 1, j, l), vertice(i, j, l), vertice(i, j, l - 1), !s);
    if (s !== G[q + nxy] < 0) cuad(vertice(i - 1, j - 1, l), vertice(i, j - 1, l), vertice(i, j, l), vertice(i - 1, j, l), !s);
  }
}
const S0 = {}, S1 = {}; for (let i = 0; i < N; i++) { S0[id(i)] ??= S[i]; S1[id(i)] = S[i]; }

// ── Lo que se le siembra ────────────────────────────────────────────────────────────────────────────────────────────────────────────
const ROCA = [0.6, 0, 0, 0], LISO = [0, 0, 0, 1], MADERA = [0, 0, 0, 0.5], tin = (t, k) => [t[0] * k, t[1] * k, t[2] * k, 0.8];
function gotera(M, x, y, z, largo, r0, abajo, r, tipo, t) {            // estalactita (abajo) o estalagmita: anillos de crecida y punta fina
  const m = 7, P = [], s = abajo ? -1 : 1, bx = (r() - 0.5) * 0.16 * largo, bz = (r() - 0.5) * 0.16 * largo;
  for (let k = 0; k <= m; k++) { const u = k / m; P.push([x + bx * u * u, y + s * (largo * u - 0.35 * r0), z + bz * u * u, r0 * ((1 - u) ** (abajo ? 1.5 : 0.8) * 0.92 + 0.05) * (1 + 0.13 * Math.sin(k * 2.4 + x))]); }
  const f = r() * 6; M.tubo(P, 9, tipo, t, { onda: a => 1 + 0.10 * Math.sin(a * 3 + f) + 0.06 * Math.sin(a * 7 + f * 2), tapa: true, pico: 0.05 });
}
const enCerro = (x, y, z) => deBoca(x, z) < 3 && y > alturaAqui(x, -z) + 0.9;
function jardines(M, z0, z1, dens) {                               // sobre los montículos de las bocas crece coral: desde afuera es un arrecife más
  const COL = [[0.95, 0.42, 0.22], [0.98, 0.72, 0.24], [0.62, 0.30, 0.72], [0.90, 0.36, 0.52], [0.46, 0.62, 0.30], [0.86, 0.80, 0.52], [0.30, 0.52, 0.78]];
  for (const b of BOCAS) { if (b.z + b.r < z0 || b.z - b.r > z1) continue;
    for (let q = 0; q < 430 * dens; q++) {
      const r = azarDe(71000 + q * 37 + (b.id === 's' ? 0 : 9000)), a = r() * TAU, d = Math.sqrt(r()) * (b.r + 1.5), x = b.x + Math.cos(a) * d, z = b.z + Math.sin(a) * d; if (z < z0 || z >= z1) continue;
      const h = alturaAqui(x, -z); let y = h + 10.5; while (y > h - 1 && campo(x, y, z) < 0) y -= 0.2; if (y < h + 0.6) continue; for (let u = 0, s = 0.2; u < 5; u++) { s /= 2; y += campo(x, y, z) < 0 ? -s : s; }
      const c = COL[Math.floor(r() * 7)], n = [0, 0, 0]; normal(x, y, z, n, 0.4); const up = [-n[0] * 0.6, 0.5 - n[1] * 0.6, -n[2] * 0.6], que = r(), s = 0.7 + r() * r() * 1.9, col = k => [c[0] * k, c[1] * k, c[2] * k, 0.9];
      if (que < 0.30) M.bola([x, y + 0.12 * s, z], 0.36 * s, [0, 0, 0, 1], col(0.62), { a: 12, b: 8, rug: 0.16, ay: 0.78, s: r() * 40 });
      else if (que < 0.52) for (let e = 0; e < 5; e++) { const g = r() * TAU, w = r() * 0.28 * s, L = (0.35 + r() * 0.5) * s, R = (0.05 + r() * 0.04) * s; M.tubo([0, 1, 2, 3].map(j => { const u = j / 3; return [x + Math.cos(g) * w * (1 + u * 0.5) + up[0] * L * u, y - 0.05 + L * u, z + Math.sin(g) * w * (1 + u * 0.5) + up[2] * L * u, R * (0.8 + 0.45 * u)]; }), 8, [0, 0, 0, 1], col(0.75), { tapa: true, pico: -L * 0.4 }); }
      else if (que < 0.80) for (let e = 0; e < 9; e++) { const g = r() * TAU, i = 0.25 + r() * 0.75, L = (0.35 + r() * 0.35) * s, dx = Math.cos(g) * i, dz = Math.sin(g) * i; M.tubo([0, 1, 2, 3].map(j => { const u = j / 3; return [x + dx * L * u, y - 0.04 + L * u * (1.15 - i * 0.3 * u), z + dz * L * u, 0.034 * s * (1.25 - 0.75 * u)]; }), 6, [0, 0, 0, 1], col(0.85), { tapa: true, tinte: (u, t) => [t[0] + 0.25 * u * u, t[1] + 0.25 * u * u, t[2] + 0.25 * u * u, 0.9] }); }
      else { const g = r() * TAU, cx = Math.cos(g), cz = Math.sin(g), L = (0.6 + r() * 0.6) * s; for (let e = 0; e < 11; e++) { const an = (e - 5) * 0.2; M.tubo([0, 1, 2, 3, 4].map(j => { const u = j / 4, w = Math.sin(an * (0.5 + 0.7 * u)) * L * u; return [x + cx * w, y - 0.04 + Math.cos(an) * L * u, z + cz * w, 0.02 * s * (1.4 - u)]; }), 4, [0, 0, 0, 1], col(0.8)); } }
    } }
}
function siembra(k, dens, M, Q, H, peces) {
  const z0 = k * LADO, z1 = z0 + LADO;
  for (let i = 3; i < N - 3; i++) {
    if (Z[i] < z0 || Z[i] >= z1) continue;
    const t = id(i), r = azarDe(60000 + i * 53), [sx, sz, fx, fz] = lado(i), tr = TRAMOS[TR[i]], fuera = deBoca(X[i], Z[i]) < 8, enGruta = t === 'gruta';
    // goteras: donde la piedra es caliza
    const g = { columnas: 5.5, nacar: 6.5, gruta: 3.2, haces: 2.2, raices: 1.2, cristales: 1.4, bruma: 3.0, canon: 1.2, barco: 1.4, viva: 1.4 }[t] || 0;
    if (!fuera) for (let q = 0, c = g * dens * Math.min(1.4, RX[i] / 9); q < c && (c - q >= 1 || r() < c - q); q++) {
      const o = (r() * 2 - 1) * RX[i] * 0.94, w = (r() - 0.5) * 3, x = X[i] + sx * o + fx * w, z = Z[i] + sz * o + fz * w, lejos = Math.abs(o) > 3.0, y1 = vertical(x, Y[i], z, 1), y0 = vertical(x, Y[i], z, 0); if (y1 === null || y0 === null) continue;
      const alto = y1 - y0, L = Math.min(alto * (lejos ? 0.62 : 0.24), 0.5 + r() * r() * (t === 'nacar' ? 5.5 : 4.4)), r0 = 0.09 + L * (0.05 + r() * 0.045), cal = [t === 'nacar' || t === 'columnas' ? 1 : 0.6, 0, t === 'viva' ? 0.5 : 0, 0], col = tin(tr.tinte, 1.0 + r() * 0.25);
      gotera(M, x, y1, z, L, r0, true, r, cal, col); if (lejos && r() < 0.62) gotera(M, x, y0, z, Math.min(L * (0.3 + r() * 0.5), alto - L - 0.3), r0 * 1.35, false, r, cal, col);
    }
    // piedras sueltas al pie de las paredes
    if (!enGruta || Z[i] > 560) for (let q = 0; q < 2 * dens; q++) { const o = (r() < 0.5 ? -1 : 1) * (0.62 + r() * 0.34) * RX[i], x = X[i] + sx * o, z = Z[i] + sz * o, y = vertical(x, Y[i], z, 0), R = 0.25 + r() * r() * 1.3; if (y !== null && Math.abs(o) > 2.8) M.bola([x, y + R * 0.18, z], R, [0.2, 0, 0, 0], tin(tr.tinte, 0.85 + r() * 0.2), { a: dens > 0.7 ? 16 : 10, b: dens > 0.7 ? 11 : 7, rug: 0.5, s: r() * 50, ay: 0.72 }); }
    for (const f of focos(i)) {
      const h = f.h, c = f.c, mx = Math.max(...c), col = c.map(v => v / mx);
      if (f.que === 'gema') racimo(Q, h, f, r, dens);
      else if (f.que === 'vivo' || f.que === 'anemona' || f.que === 'hongo') polipos(M, h, f, col, r, dens);
      else if (f.que === 'perla') for (let q = 0; q < 5 * dens; q++) { const a = r() * TAU, d = r() * 1.6 * f.tam, p = pega(h, a, d); if (p) M.bola([p[0], p[1], p[2]], 0.10 + r() * r() * 0.42, [1, 0, 0.42, 1], [1.25, 1.12, 0.96, 0.15], { a: 12, b: 8 }); }
      else if (f.que === 'brasa') for (let q = 0; q < 3 * dens; q++) { const p = pega(h, r() * TAU, r() * 1.8); if (p) M.bola([p[0], p[1], p[2]], 0.3 + r() * 0.7, [0, 1, 0, 0], [0.34, 0.28, 0.28, 0.9], { a: 8, b: 6, rug: 0.6, s: r() * 30, ay: 0.7 }); }
      else if (f.que === 'haz') haz(H, f, r);
    }
    if (t === 'brasa' && RX[i] > 6) basalto(M, i, r, dens);
    if (t === 'raices') raices(M, i, r, dens);
    if (t === 'canon' || t === 'garganta') if (deBoca(X[i], Z[i]) > -9) abanicos(M, i, r, dens, t);
    if (i % 9 === 4) { const que = { garganta: 'plata', barco: 'plata', columnas: 'ciego', haces: 'plata', raices: 'plata', cristales: 'faro', gruta: 'ciego', viva: 'faro', nacar: 'ciego', bruma: 'ciego', canon: 'plata' }[t]; if (que && RX[i] > 6) peces.push({ que, x: X[i] + sx * (r() - 0.5) * RX[i] * 0.7, y: Y[i] + (r() - 0.35) * RY[i] * 0.5, z: Z[i] + sz * (r() - 0.5) * RX[i] * 0.7, r: Math.min(RX[i], RY[i] * 1.3) * (0.32 + r() * 0.16), s: r() * 100 }); }
  }
  if (BARCO.z >= z0 && BARCO.z < z1) barco(M);
  jardines(M, z0, z1, dens);
  if (z0 < 556 && z1 > 505) escalones(M, z0, z1);
}
/** Un punto sobre la piedra cerca de h, a d metros en la dirección a (se asienta con el campo). */
function pega(h, a, d) {
  const n = h.n, u = Math.abs(n[1]) < 0.9 ? [n[2], 0, -n[0]] : [1, 0, 0], ul = Math.hypot(...u), U = u.map(v => v / ul), W = [n[1] * U[2] - n[2] * U[1], n[2] * U[0] - n[0] * U[2], n[0] * U[1] - n[1] * U[0]];
  const p = [0, 1, 2].map(q => h.p[q] + (U[q] * Math.cos(a) + W[q] * Math.sin(a)) * d + n[q] * 0.8);
  let g = campo(...p); for (let k = 0; k < 14 && g < -0.05; k++) { for (let q = 0; q < 3; q++) p[q] += -n[q] * Math.min(0.5, -g * 0.8); g = campo(...p); }
  return Math.abs(g) < 0.16 ? p : null;
}
function polipos(M, h, f, col, r, dens) {                              // racimo que brilla: tubitos de punta encendida y botones
  for (let q = 0; q < 13 * dens * f.tam; q++) {
    const p = pega(h, r() * TAU, Math.sqrt(r()) * 1.5 * f.tam); if (!p) continue; const n = h.n, L = 0.10 + r() * r() * 0.55, R = 0.022 + r() * 0.03, j = [(r() - 0.5) * 0.7, (r() - 0.5) * 0.7, (r() - 0.5) * 0.7], P = [];
    for (let k = 0; k <= 3; k++) { const u = k / 3; P.push([p[0] + (n[0] + j[0] * u) * L * u, p[1] + (n[1] + j[1] * u) * L * u, p[2] + (n[2] + j[2] * u) * L * u, R * (1 - 0.35 * u) * (k === 3 ? 1.9 : 1)]); }
    M.tubo(P, 5, [0, 0, 0.8, 1], [...col, 0.4], { tapa: true, pico: R, tipo: (u, b) => [0, 0, 0.12 + 0.88 * u * u, 1], tinte: () => [col[0] * 1.3, col[1] * 1.3, col[2] * 1.3, 0.4] });
  }
}
function racimo(Q, h, f, r, dens) {                                    // cristales: prismas de seis caras que nacen del mismo punto
  const n = h.n, m = Math.round((7 + r() * 8) * Math.max(0.6, dens));
  for (let q = 0; q < m; q++) {
    const a = r() * TAU, inc = q === 0 ? 0.1 : 0.25 + r() * 0.75, d = [n[0] + Math.cos(a) * inc, n[1] + (r() - 0.3) * inc, n[2] + Math.sin(a) * inc], l = Math.hypot(...d).valueOf(), L = f.tam * (q === 0 ? 1.15 : 0.25 + r() * 0.8), R = L * (0.055 + r() * 0.06), b = h.p.map((v, w) => v - n[w] * 0.35), D = d.map(v => v / l);
    const g = GEMAS[r() < 0.85 ? f.tono : (f.tono + 3) % 4], P = [0, 0.84, 1].map((u, w) => [b[0] + D[0] * L * u, b[1] + D[1] * L * u, b[2] + D[2] * L * u, R * (w === 2 ? 0.12 : 1 - 0.12 * u)]);
    Q.tubo(P, 6, [r(), 0, 0, 0], [g[0], g[1], g[2], 0.5], { duro: true, tapa: true, pico: 0, gira: r() * 3, tipo: u => [r(), u, 0, 0] });
  }
}
function haz(H, f, r) {                                                // haz de luz: cono abierto que baja y se abre
  const m = 14, dx = (r() - 0.5) * 2.2, dz = (r() - 0.5) * 2.2, i0 = H.p.length / 3, a0 = f.ancho * 0.45, a1 = f.ancho * 1.25;
  for (let k = 0; k <= m; k++) for (const u of [0, 1]) { const a = k / m * TAU, R = u ? a1 : a0, y = u ? f.y0 - 0.2 : f.y1 + 0.5; H.v(f.x + Math.cos(a) * R + (u ? dx : 0), y, f.z + Math.sin(a) * R + (u ? dz : 0), Math.cos(a), 0, Math.sin(a), [u, k / m, f.k, r() * 0], [f.c[0], f.c[1], f.c[2], 1]); }
  for (let k = 0; k < m; k++) { const a = i0 + k * 2; H.ix.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); }
}
function basalto(M, i, r, dens) {                                      // órganos de basalto: prismas de seis lados, apretados, en escalera hacia la pared
  const [sx, sz, fx, fz] = lado(i), R = 0.52;
  for (const s of [-1, 1]) { if (vn(X[i] * 0.03 + s * 7, 1.5, Z[i] * 0.03) < -0.12) continue;
    for (let f = 0; f < 6 * dens; f++) for (let e = 0; e < 3; e++) {
      const o = s * (RX[i] * 0.97 - f * R * 1.55), w = (e - 1) * R * 1.8 + (f & 1) * R * 0.9; if (Math.abs(o) < 4) continue;
      const x = X[i] + sx * o + fx * w, z = Z[i] + sz * o + fz * w, y0 = vertical(X[i] + sx * o * 0.8, Y[i], Z[i] + sz * o * 0.8, 0); if (y0 === null) continue;
      const al = (0.5 + (6 - f) * 0.62) * (0.7 + 0.75 * r()) * RY[i] / 9, c = 0.32 + r() * 0.12; M.tubo([[x, y0 - 1.6, z, R], [x, y0 + al, z, R * 0.98]], 6, [0, 0.35, 0, 0], [c, c * 0.93, c * 0.96, 0.8], { duro: true, tapa: true, gira: 0.3 });
    } }
}
function raices(M, i, r, dens) {                                       // raíces que cuelgan del techo y se abren al llegar al fondo
  const [sx, sz, fx, fz] = lado(i);
  for (let q = 0; q < 3.4 * dens * RX[i] / 9; q++) {
    const o = (r() * 2 - 1) * RX[i] * 0.92, w = (r() - 0.5) * 3; let x = X[i] + sx * o + fx * w, z = Z[i] + sz * o + fz * w; const y1 = vertical(x, Y[i], z, 1), y0 = vertical(x, Y[i], z, 0); if (y1 === null || y0 === null) continue;
    const gorda = Math.abs(o) > 3.6 && r() < 0.42, L = (y1 - y0) * (gorda ? 1.06 : Math.abs(o) < 3 ? 0.10 + r() * 0.2 : 0.3 + r() * 0.55), R = gorda ? 0.13 + r() * 0.24 : 0.025 + r() * 0.04, m = gorda ? 11 : 6, P = [], b = r() * 9, c = 0.5 + r() * 0.35, t = [0.74 * c, 0.56 * c, 0.38 * c, 0.85];
    for (let k = 0; k <= m; k++) { const u = k / m, vx = Math.sin(u * 5 + b) * 0.5 + vn(b, u * 3, 2) * 0.7, vz = Math.cos(u * 4 + b * 2) * 0.5 + vn(u * 3, b, 5) * 0.7; P.push([x + vx * u * (gorda ? 1 : 0.6), y1 + 0.4 - (L + 0.4) * u, z + vz * u * (gorda ? 1 : 0.6), R * (gorda ? 1 - 0.45 * Math.sin(u * Math.PI) + 0.5 * u * u : 1 - 0.85 * u)]); }
    M.tubo(P, gorda ? 7 : 4, [0, 0, 0, 0.5], t, { onda: gorda ? a => 1 + 0.16 * Math.sin(a * 3 + b) : null });
    if (gorda) for (let e = 0; e < 5; e++) { const a = r() * TAU, k = 3 + Math.floor(r() * 7), p = P[k], Ld = 0.8 + r() * 1.8; M.tubo([0, 1, 2, 3].map(j => { const u = j / 3; return [p[0] + Math.cos(a) * Ld * u * 0.8, p[1] - Ld * u * u, p[2] + Math.sin(a) * Ld * u * 0.8, R * 0.32 * (1 - 0.8 * u)]; }), 4, [0, 0, 0, 0.5], t); }
  }
}
function abanicos(M, i, r, dens, t) {                                  // cerca del mar: esponjas y abanicos de colores en las paredes
  if (t === 'garganta' && r() < 0.3) return;
  for (let q = 0; q < 1.6 * dens; q++) {
    const h = topa(i, r() * TAU); if (h.t > 9) continue; const n = h.n, c = [[0.9, 0.28, 0.20], [0.95, 0.60, 0.16], [0.62, 0.22, 0.60], [0.85, 0.80, 0.35]][Math.floor(r() * 4)];
    if (r() < 0.5) for (let e = 0; e < 4; e++) { const p = pega(h, r() * TAU, r() * 0.5); if (!p) continue; const L = 0.25 + r() * 0.6, R = 0.05 + r() * 0.07; M.tubo([0, 1, 2, 3].map(j => { const u = j / 3; return [p[0] + n[0] * L * u, p[1] + (n[1] * 0.5 + 0.6) * L * u, p[2] + n[2] * L * u, R * (0.8 + 0.5 * u)]; }), 8, [0, 0, 0, 1], [...c.map(v => v * 0.8), 0.9]); }
    else { const p = pega(h, 0, 0); if (!p) continue; const a0 = r() * TAU; for (let e = 0; e < 9; e++) { const a = a0 + (e - 4) * 0.2, L = 0.7 + r() * 0.9, ux = Math.cos(a), uy = Math.sin(a), P = []; const T1 = Math.abs(n[1]) < 0.9 ? [n[2], 0, -n[0]] : [1, 0, 0]; for (let j = 0; j <= 4; j++) { const u = j / 4; P.push([p[0] + (n[0] * 0.9 + T1[0] * ux * 0.7) * L * u, p[1] + (n[1] * 0.9 + uy * 0.6) * L * u, p[2] + (n[2] * 0.9 + T1[2] * ux * 0.7) * L * u, 0.022 * (1.2 - u)]); } M.tubo(P, 4, [0, 0, 0, 1], [...c, 0.9]); } }
  }
}
function escalones(M, z0, z1) {                                        // la escalera natural: lajas que alguien (o el agua) fue acomodando
  const r = azarDe(515); let acum = 0, q = 0;
  for (let k = 0; k < ESCALERA.length - 2; k++) {
    const a = ESCALERA[k], b = ESCALERA[k + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]), dx = (b[0] - a[0]) / L, dz = (b[1] - a[1]) / L;
    for (let d = acum; d < L; d += 0.78) {
      const u = d / L, x = a[0] + dx * d, z = a[1] + dz * d, y = a[2] + (b[2] - a[2]) * u, g = (r() - 0.5) * 0.16, c = Math.cos(g), s = Math.sin(g), ex = [dx * c - dz * s, 0, dz * c + dx * s], c0 = 0.92 + r() * 0.24, an = 1.25 + r() * 0.35, of = (r() - 0.5) * 0.3; q++; acum = d + 0.78 - L;
      if (z >= z0 && z < z1 && (x > PUERTA + 0.4 || y < 15)) M.caja([x - dz * of, y - 0.20, z + dx * of], [ex, [0, 1, 0], [-ex[2], 0, ex[0]]], [0.47 + r() * 0.06, 0.25, an], ROCA, [1.0 * c0, 0.93 * c0, 0.82 * c0, 0.8]);
    }
  }
}
function barco(M) {                                              // un velero chico y antiguo, dormido de costado en la arena
  const r = azarDe(1711), L = 15.5, ci = Math.cos(BARCO.giro), si = Math.sin(BARCO.giro), esc = 0.30, ce = Math.cos(esc), se = Math.sin(esc); campo(BARCO.x, Y[60], BARCO.z); const y0 = (vertical(BARCO.x, BARCO.y + 5, BARCO.z, 0) ?? BARCO.y) - 0.55;
  const w = (x, y, z) => { const X1 = x * ce - y * se, Y1 = x * se + y * ce; return [BARCO.x + X1 * ci + z * si, y0 + Y1 + z * 0.045, BARCO.z - X1 * si + z * ci]; };       // x manga, y puntal, z eslora
  const manga = u => 2.35 * Math.pow(Math.sin(Math.PI * fija(u * 0.93 + 0.06, 0, 1)), 0.62), puntal = u => 2.5 + 1.0 * (2 * u - 1) ** 2, quilla = u => 0.9 * Math.max(0, u - 0.82) ** 1.5 * 9;
  const casco = (u, v, s) => { const b = manga(u), a = fija(v, 0, 0.9999) * Math.PI / 2; return w(s * b * Math.pow(Math.sin(a), 0.75), quilla(u) + (puntal(u) - quilla(u)) * (1 - Math.pow(Math.cos(a), 1.15) + Math.max(0, v - 1)), (u - 0.5) * L); };
  const mad = () => { const c = 0.42 + r() * 0.26; return [0.80 * c, 0.62 * c, 0.44 * c, 0.9]; };
  const tabla = (a, b, nrm, an, gr, t) => { const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...d) || 1, e = d.map(v => v / l), k = nrm[0] * e[0] + nrm[1] * e[1] + nrm[2] * e[2], n = nrm.map((v, q) => v - e[q] * k), nl = Math.hypot(...n) || 1, nn = n.map(v => v / nl), o = [e[1] * nn[2] - e[2] * nn[1], e[2] * nn[0] - e[0] * nn[2], e[0] * nn[1] - e[1] * nn[0]]; M.caja([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], [e, nn, o], [l / 2 + 0.012, gr, an], MADERA, t); };
  // tablas del forro: les faltan varias por la banda alta y hay un boquete por donde se ve adentro
  const F = 11, E = 18; for (const s of [-1, 1]) for (let j = 0; j < F; j++) { let rota = false; const t = mad(); for (let e = 0; e < E; e++) { const u0 = e / E, u1 = (e + 1) / E, v = (j + 0.5) / F, um = (u0 + u1) / 2; if (r() < 0.05 + 0.16 * v) rota = !rota; if ((rota && v > 0.35) || (s > 0 && Math.hypot((um - 0.60) * 5.2, (v - 0.55) * 2.6) < 0.62) || (v > 0.8 && um > 0.36 && um < 0.52)) continue; const a = casco(u0, v, s), b = casco(u1, v, s), c = casco(um, Math.min(1, v + 0.05), s), d = casco(um, v - 0.05, s), e1 = [c[0] - d[0], c[1] - d[1], c[2] - d[2]], el = Math.hypot(...e1) || 1, l = [b[0] - a[0], b[1] - a[1], b[2] - a[2]]; const nr = [e1[1] * l[2] - e1[2] * l[1], e1[2] * l[0] - e1[0] * l[2], e1[0] * l[1] - e1[1] * l[0]]; tabla(a, b, nr, el * (0.455 + r() * 0.03) * (1 / F) / 0.1, 0.035, t); } }
  for (let e = 0; e <= 19; e++) { const u = 0.03 + e / 19 * 0.94, alto = 0.72 + r() * 0.36; for (const s of [-1, 1]) { const P = []; for (let k = 0; k <= 8; k++) { const q = casco(u, k / 8 * alto, s * 0.965); P.push([...q, 0.075]); } M.tubo(P, 4, MADERA, mad(), { gira: 0.78, tapa: true }); } }
  { const P = []; for (let k = 0; k <= 16; k++) P.push([...w(0, quilla(k / 16) - 0.08, (k / 16 - 0.5) * L), 0.15]); M.tubo(P, 4, MADERA, mad(), { gira: 0.78 }); const R = []; for (let k = 0; k <= 6; k++) R.push([...w(0, 1.0 + k * 0.62, L * (0.5 + 0.035 * k)), 0.14 - k * 0.008]); M.tubo(R, 5, MADERA, mad(), { tapa: true }); const B = []; for (let k = 0; k <= 5; k++) B.push([...w(0, 3.6 + k * 0.22, L * 0.52 + k * 0.62), 0.11 - k * 0.012]); M.tubo(B, 6, MADERA, mad(), { tapa: true }); }
  for (let e = 0; e < 10; e++) { const u = 0.1 + e * 0.085; if (e === 5 || e === 6) continue; const b = manga(u) * 0.93; M.tubo([-1, -0.5, 0, 0.5, 1].map(q => [...w(q * b, puntal(u) - 0.42 + 0.1 * (1 - q * q), (u - 0.5) * L), 0.085]), 4, MADERA, mad(), { gira: 0.78 }); }
  for (let e = 0; e < 34; e++) { const u = 0.07 + r() * 0.30, x = (r() * 2 - 1) * manga(u) * 0.8, l = 0.7 + r() * 1.5, a = w(x, puntal(u) - 0.30, (u - 0.5) * L - l / 2), b = w(x, puntal(u) - 0.30, (u - 0.5) * L + l / 2); tabla(a, b, [-se * ci, ce, se * si], 0.10, 0.02, mad()); }      // cubierta de popa
  M.tubo([0, 1, 2, 3, 4, 5].map(k => [...w(0.1 - k * 0.92, 1.4 + k * 0.92, 0.7 + k * 0.42), 0.16 - k * 0.012]), 8, MADERA, mad(), { tapa: true });       // palo roto
  { const a = w(-2.6, 0.7, 5.5), b = w(-6.4, 0.55, -3.0); M.tubo([0, 1, 2, 3, 4, 5].map(k => { const u = k / 5, x = a[0] + (b[0] - a[0]) * u, z = a[2] + (b[2] - a[2]) * u; return [x, (vertical(x, y0 + 4, z, 0) ?? y0) + 0.12, z, 0.13 - 0.04 * u]; }), 7, MADERA, mad(), { tapa: true }); }
  for (let e = 0; e < 13; e++) {                                      // ánforas y un cofre regados por la arena
    const a = -0.4 + r() * 2.2, d = 3.6 + r() * 3.4, x = BARCO.x + Math.cos(a) * d * 0.9, z = BARCO.z + (r() - 0.5) * 12, y = vertical(x, y0 + 4, z, 0); if (y === null) continue; const g = r() * TAU, inc = 1.2 + r() * 0.3, D = [Math.cos(g) * Math.sin(inc), Math.cos(inc), Math.sin(g) * Math.sin(inc)], c = 0.7 + r() * 0.3, P = [[0, 0.03], [0.16, 0.14], [0.38, 0.19], [0.60, 0.165], [0.74, 0.07], [0.88, 0.055], [0.92, 0.075]];
    M.tubo(P.map(([u, R]) => [x + D[0] * u, y + 0.13 + D[1] * u, z + D[2] * u, R]), 10, [0.1, 0, 0, 1], [0.86 * c, 0.52 * c, 0.34 * c, 0.9]);
  }
  { const c = w(1.0, 0.95, -4.0), e = [[ci, 0, -si], [0, 1, 0], [si, 0, ci]]; M.caja(c, e, [0.32, 0.22, 0.5], MADERA, [0.36, 0.24, 0.15, 0.7]); for (const q of [-0.32, 0, 0.32]) M.caja([c[0] + e[2][0] * q, c[1], c[2] + e[2][2] * q], e, [0.335, 0.235, 0.03], LISO, [0.9, 0.66, 0.26, 0.2]); const f = w(1.0, 1.55, -4.0); M.bola([f[0], f[1] + 0.2, f[2]], 0.13, [0, 0, 1, 1], [1.5, 0.92, 0.42, 0.2], { a: 9, b: 7 }); M.caja([f[0], f[1] + 0.38, f[2]], e, [0.09, 0.02, 0.09], LISO, [0.5, 0.36, 0.18, 0.4]); M.caja([f[0], f[1] + 0.05, f[2]], e, [0.10, 0.025, 0.10], LISO, [0.5, 0.36, 0.18, 0.4]); }
}

/** Corta lo que se pasa de la puerta de arriba (de ahí para allá la pared es de la capa de al lado), con orilla irregular. Se corta aquí y no en el
 *  sombreador: un `discard` obliga a la gráfica a pintar también todo lo que queda tapado. */
function recorta(M) {
  const P = M.p, f = i => P[i * 3] - PUERTA - 0.25 * Math.sin(P[i * 3 + 1] * 5 + P[i * 3 + 2] * 3), nuevo = [], corte = (a, b) => { const u = f(a) / (f(a) - f(b)), m = (A, n, i = a, j = b) => Array.from({ length: n }, (_, q) => A[i * n + q] + (A[j * n + q] - A[i * n + q]) * u); return M.v(...m(P, 3), ...m(M.n, 3), m(M.t, 4), m(M.c, 4)); };
  for (let q = 0; q < M.ix.length; q += 3) {
    const t = [M.ix[q], M.ix[q + 1], M.ix[q + 2]], d = t.map(f); if (d.every(v => v >= 0) || t.some(i => P[i * 3 + 1] <= 15)) { nuevo.push(...t); continue; } if (d.every(v => v < 0)) continue;
    const L = []; for (let e = 0; e < 3; e++) { const a = t[e], b = t[(e + 1) % 3]; if (d[e] >= 0) L.push(a); if ((d[e] >= 0) !== (d[(e + 1) % 3] >= 0)) L.push(corte(a, b)); } for (let e = 1; e < L.length - 1; e++) nuevo.push(L[0], L[e], L[e + 1]);
  }
  M.ix = nuevo;
}

// ── Una rebanada completa ───────────────────────────────────────────────────────────────────────────────────────────────────────────
export function esculpe(k, { h = 0.6, dens = 1 } = {}) {
  const t0 = performance.now(), M = new Masa(), Q = new Masa(), H = new Masa(), peces = [], F = [];
  for (let i = 0; i < N; i++) if (Z[i] > k * LADO - 22 && Z[i] < (k + 1) * LADO + 22) F.push(...focos(i));
  const t1 = performance.now(); roca(k, h, M); const t2 = performance.now(), nr = M.ix.length / 3; siembra(k, dens, M, Q, H, peces); if (k * LADO < 560 && (k + 1) * LADO > 500) recorta(M); const t3 = performance.now();
  const r = { k, roca: M.empaca(F, true), cristal: Q.empaca(F, false), haz: H.empaca([], false), peces, tris: [nr, M.ix.length / 3 - nr, Q.ix.length / 3] };
  r.ms = [t1 - t0, t2 - t1, t3 - t2, performance.now() - t3].map(v => v | 0); return r;
}

// ── Los ruidos del sombreador ───────────────────────────────────────────────────────────────────────────────────────────────────────
/** Tres cubos de 64³ × 4 bytes que se repiten sin costura (fondo_material.js los lee en vez de calcular ruido por pixel):
 *  suelto  cuatro valores al azar por esquina
 *  onda    ruido suave en 16 celdas: altura, y su pendiente en x y en z (el tercer eje es el tiempo)
 *  grieta  para cada cuarto de celda, cuáles son las cuatro placas más próximas (número 0…26 de vecina); el centro de cada placa sale de `suelto` */
export function ruidos() {
  const L = 64, r = azarDe(4242), suelto = new Uint8Array(L ** 3 * 4), onda = new Uint8Array(L ** 3 * 4), grieta = new Uint8Array(L ** 3 * 4), s = t => t * t * (3 - 2 * t), ds = t => 6 * t * (1 - t);
  for (let i = 0; i < suelto.length; i++) suelto[i] = r() * 256;
  const val = (x, y, z) => suelto[((x & 15) + 20 + ((y & 15) + 20) * L + ((z & 15) + 20) * L * L) * 4] / 255, byte = v => Math.round(fija(v, 0, 1) * 255);
  for (let k = 0, q = 0; k < L; k++) for (let j = 0; j < L; j++) for (let i = 0; i < L; i++, q += 4) {
    const x = i >> 2, y = j >> 2, z = k >> 2, a = ((i & 3) + 0.5) / 4, b = ((j & 3) + 0.5) / 4, u = s(a), v = s(b), w = s(((k & 3) + 0.5) / 4), e = (p, o) => val(x + p, y + o, z) * (1 - w) + val(x + p, y + o, z + 1) * w, A = e(0, 0), B = e(1, 0), C1 = e(0, 1), D = e(1, 1);
    onda[q] = byte((A * (1 - u) + B * u) * (1 - v) + (C1 * (1 - u) + D * u) * v); onda[q + 1] = byte(((B - A) * (1 - v) + (D - C1) * v) * ds(a) / 3.2 + 0.5); onda[q + 2] = byte(((C1 - A) * (1 - u) + (D - B) * u) * ds(b) / 3.2 + 0.5); onda[q + 3] = 255;
  }
  const cen = new Float32Array(16 ** 3 * 3); for (let k = 0, q = 0; k < 16; k++) for (let j = 0; j < 16; j++) for (let i = 0; i < 16; i++) for (let e = 0; e < 3; e++) cen[q++] = 0.08 + 0.84 * s(suelto[(i + j * L + k * L * L) * 4 + e] / 255);
  const D4 = [0, 0, 0, 0], I4 = [0, 0, 0, 0];
  for (let k = 0, q = 0; k < L; k++) for (let j = 0; j < L; j++) for (let i = 0; i < L; i++, q += 4) {
    const x = (i & 3) / 4 + 0.125, y = (j & 3) / 4 + 0.125, z = (k & 3) / 4 + 0.125; D4.fill(99);
    for (let m = 0; m < 27; m++) {
      const ox = m % 3 - 1, oy = ((m / 3) | 0) % 3 - 1, oz = ((m / 9) | 0) - 1, c = (((i >> 2) + ox & 15) + ((j >> 2) + oy & 15) * 16 + ((k >> 2) + oz & 15) * 256) * 3, d = (ox + cen[c] - x) ** 2 + (oy + cen[c + 1] - y) ** 2 + (oz + cen[c + 2] - z) ** 2;
      if (d >= D4[3]) continue; let e = 3; while (e > 0 && D4[e - 1] > d) { D4[e] = D4[e - 1]; I4[e] = I4[e - 1]; e--; } D4[e] = d; I4[e] = m;
    }
    grieta.set(I4, q);
  }
  return { suelto, onda, grieta };
}

// ── Página y ayudante ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
/** Recortes del relieve de la isla alrededor de cada boca: { e0, n0, paso, lado, v: Float32Array }. Lejos de ellas no hace falta saberlo. */
export function recortes(altura) { return BOCAS.map(b => { const paso = 4, lado_ = 33, e0 = Math.round(b.x / 4) * 4 - 64, n0 = Math.round(-b.z / 4) * 4 - 64, v = new Float32Array(lado_ * lado_); for (let i = 0; i < lado_; i++) for (let j = 0; j < lado_; j++) v[i * lado_ + j] = altura(e0 + j * paso, n0 + i * paso); return { e0, n0, paso, lado: lado_, v }; }); }
export function conRecortes(R) {
  const f = (e, n) => { for (const r of R) { const a = (e - r.e0) / r.paso, b = (n - r.n0) / r.paso, j = Math.floor(a), i = Math.floor(b); if (j < 0 || i < 0 || j >= r.lado - 1 || i >= r.lado - 1) continue; const u = a - j, w = b - i, q = i * r.lado + j; return (r.v[q] * (1 - u) + r.v[q + 1] * u) * (1 - w) + (r.v[q + r.lado] * (1 - u) + r.v[q + r.lado + 1] * u) * w; } return 1e4; };
  fijaAltura(f); alturaAqui = f;
}
const ayudante = typeof window === 'undefined' && typeof self !== 'undefined' && typeof self.postMessage === 'function';
if (ayudante) self.onmessage = ({ data: d }) => {
  if (d.recortes) return conRecortes(d.recortes);
  if (d.k === 'ruidos') { const q = ruidos(); return self.postMessage({ k: d.k, ...q }, [q.suelto.buffer, q.onda.buffer, q.grieta.buffer]); }
  const r = esculpe(d.k, d); const T = []; for (const g of [r.roca, r.cristal, r.haz]) if (g) T.push(g.pos.buffer, g.n8.buffer, g.l8.buffer, g.t8.buffer, g.c8.buffer, g.ix.buffer);
  self.postMessage(r, T);
};
let hilo = null; const esperan = new Map();
export function prepara(altura) {
  if (hilo) return; hilo = new Worker(import.meta.url, { type: 'module' });
  hilo.onmessage = ({ data }) => { esperan.get(data.k)?.(data); esperan.delete(data.k); }; hilo.onerror = err => console.error('[buceo] obrero', err.message);
  hilo.postMessage({ recortes: recortes(altura) });
}
export function pide(k, o) { return new Promise(listo => { esperan.set(k, listo); hilo.postMessage({ k, ...o }); }); }
export function despide() { hilo?.terminate(); hilo = null; esperan.clear(); }
