// RLR · Isla La Encantada — Ricardo López Reyero
// EL MOLDE de las bebidas: de un renglón de datos/bebidas.json salen dos mallas, la opaca (adornos, popote, espuma, orilla, servilleta, tazas) y la
// transparente (vidrio, líquido, hielo, sombra), cada una en versión fina (de cerca, 2 000 a 5 000 triángulos) y ligera (de lejos, ~200). No se baja nada:
// se tornean aquí, al acercarse. Las dibuja bebidas_lote.js y las pinta bebidas_glsl.js.
// Cada punto lleva: color, tono (segundo color), parte = (tipo, cómo se mueve, p, q) y ancla = de dónde cuelga. «Cómo se mueve»:
//   0 quieto · 1 flota y baja con el líquido hasta su lugar en el fondo · 2 espuma (sigue a la superficie) · 3 líquido · 4 orilla escarchada (se gasta donde uno toma) · 5 popote (se ve quebrado dentro del líquido)
import * as THREE from 'three';
import { VASOS, T, V, azar, rgb } from './bebidas_vasos.js';
import { ADORNOS, BASES, popote } from './bebidas_adornos.js';

const CM = 0.01, TAU = Math.PI * 2;

const _v = new THREE.Vector3(), _n = new THREE.Vector3();
/** Barro para modelar: junta puntos y triángulos. `m` es el acomodo actual; `con` cambia el estilo de lo que sigue. */
export class Masa {
  constructor(fina, detalle = 1) { this.fina = fina; this.detalle = detalle; this.P = []; this.N = []; this.U = []; this.C = []; this.K = []; this.W = []; this.A = []; this.I = []; this.m = new THREE.Matrix4(); this.pila = []; this.e = { col: [1, 1, 1], tono: [1, 1, 1], rug: 0.5, tipo: 0, modo: 0, p: 0, q: 0, ancla: null }; }
  /** Segmentos según el detalle: los que se piden de cerca, una fracción de lejos. */
  s(n, min = 3) { return Math.max(min, Math.round(n * (this.fina ? this.detalle : 0.28))); }
  con(o) { for (const k in o) this.e[k] = (k === 'col' || k === 'tono') && typeof o[k] === 'string' ? rgb(o[k]) : o[k]; return this; }
  /** Trabaja dentro de un acomodo (posición en cm, giros en grados). */
  en(x, y, z, rx, ry, rz, s, f) {
    this.pila.push(this.m.clone()); _q.setFromEuler(_e.set((rx || 0) * RAD, (ry || 0) * RAD, (rz || 0) * RAD, 'YXZ'));
    this.m.multiply(new THREE.Matrix4().compose(_v.set(x, y, z), _q, _n.setScalar(s || 1))); f(); this.m = this.pila.pop(); return this;
  }
  hacia(o, dir, arriba, f) { this.pila.push(this.m.clone()); const z = new THREE.Vector3(...dir).normalize(), y = new THREE.Vector3(...arriba); y.addScaledVector(z, -y.dot(z)).normalize(); const x = new THREE.Vector3().crossVectors(y, z); this.m.multiply(new THREE.Matrix4().makeBasis(x, y, z).setPosition(...o)); f(); this.m = this.pila.pop(); return this; }
  punto(x, y, z, nx, ny, nz, u, v, col) {
    const { e } = this; _v.set(x, y, z).applyMatrix4(this.m); this.P.push(_v.x * CM, _v.y * CM, _v.z * CM);
    _n.set(nx, ny, nz).transformDirection(this.m); this.N.push(_n.x * 127, _n.y * 127, _n.z * 127, 0); this.U.push(u, v);
    const c = col || e.col; this.C.push(c[0] * 255, c[1] * 255, c[2] * 255, e.rug * 255); this.K.push(e.tono[0] * 255, e.tono[1] * 255, e.tono[2] * 255, 255);
    this.W.push(e.tipo, this.aparte ? 6 : e.modo, e.p, e.q); const a = e.ancla; this.A.push(a ? a[0] * CM : 0, a ? a[1] * CM : 0, a ? a[2] * CM : 0, a ? a[3] * CM : 0); return this.P.length / 3 - 1;
  }
  tri(a, b, c) { this.I.push(a, b, c); }
  /** Superficie f(u,v) → [x,y,z]; las normales salen de la malla. `uv` cambia las coordenadas; `col(u,v)` el color por punto. */
  malla(f, nu, nv, { cierra = false, voltea = false, uv = null, col = null } = {}) {
    const g = [], n = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { g.push(f(i / nu, j / nv)); n.push([0, 0, 0]); }
    const w = nu + 1, id = (i, j) => j * w + i, T3 = [];
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = id(i, j), b = id(i + 1, j), c = id(i + 1, j + 1), d = id(i, j + 1); voltea ? T3.push([a, c, b], [a, d, c]) : T3.push([a, b, c], [a, c, d]); }
    for (const [a, b, c] of T3) { const A = g[a], B = g[b], C = g[c], ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], vx = C[0] - A[0], vy = C[1] - A[1], vz = C[2] - A[2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; for (const k of [a, b, c]) { n[k][0] += x; n[k][1] += y; n[k][2] += z; } }
    if (cierra) for (let j = 0; j <= nv; j++) { const a = n[id(0, j)], b = n[id(nu, j)]; for (let k = 0; k < 3; k++) a[k] = b[k] = a[k] + b[k]; }
    const b0 = this.P.length / 3;
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const p = g[id(i, j)], q = n[id(i, j)], u = i / nu, v = j / nv, t = uv ? uv(u, v) : [u, v], l = Math.hypot(q[0], q[1], q[2]) || 1; this.punto(p[0], p[1], p[2], q[0] / l, q[1] / l, q[2] / l, t[0], t[1], col ? col(u, v) : null); }
    for (const [a, b, c] of T3) this.tri(b0 + a, b0 + b, b0 + c); return this;
  }
  /** Torno: perfil [[r, y], …] de abajo hacia arriba por fuera. */
  torno(perfil, seg, { voltea = false, uvm = false, ang = 38, ondas = null } = {}) {
    const n = perfil.length, tr = []; for (let i = 0; i < n - 1; i++) { const dr = perfil[i + 1][0] - perfil[i][0], dy = perfil[i + 1][1] - perfil[i][1], l = Math.hypot(dr, dy) || 1; tr.push([dy / l, -dr / l]); }
    const cos = Math.cos(ang * RAD), fila = (k, nr, ny, vy) => { const b = this.P.length / 3, [r, y] = perfil[k]; for (let i = 0; i <= seg; i++) { const a = i / seg * TAU, R = ondas ? r + ondas(a, y, r) : r; this.punto(Math.cos(a) * R, y, Math.sin(a) * R, Math.cos(a) * nr * (voltea ? -1 : 1), ny * (voltea ? -1 : 1), Math.sin(a) * nr * (voltea ? -1 : 1), ondas ? R - r : i / seg, vy); } return b; };
    let largo = 0; const L = [0]; for (let i = 1; i < n; i++) L.push(largo += Math.hypot(perfil[i][0] - perfil[i - 1][0], perfil[i][1] - perfil[i - 1][1]));
    const suave = (a, b) => a && b && a[0] * b[0] + a[1] * b[1] > cos, m = (a, b) => { const x = a[0] + b[0], y = a[1] + b[1], l = Math.hypot(x, y) || 1; return [x / l, y / l]; };
    let a = -1; for (let i = 0; i < n - 1; i++) {
      const sigue = suave(tr[i], tr[i + 1]), n1 = sigue ? m(tr[i], tr[i + 1]) : tr[i]; if (a < 0) a = fila(i, tr[i][0], tr[i][1], uvm ? perfil[i][1] : L[i] / largo); const b = fila(i + 1, n1[0], n1[1], uvm ? perfil[i + 1][1] : L[i + 1] / largo);
      const abajo = perfil[i][0] > 1e-3, arriba = perfil[i + 1][0] > 1e-3; for (let k = 0; k < seg; k++) { const p = a + k, q = a + k + 1, r = b + k + 1, z = b + k; if (abajo) voltea ? this.tri(p, q, r) : this.tri(p, r, q); if (arriba) voltea ? this.tri(p, r, z) : this.tri(p, z, r); }
      a = sigue ? b : -1;
    }
    return this;
  }
  /** Tubo por una lista de puntos; radio fijo o función de t. */
  tubo(camino, radio, seg, { tapas = true, uvLargo = false } = {}) {
    const n = camino.length, pts = camino.map(p => new THREE.Vector3(...p)), R = typeof radio === 'function' ? radio : () => radio, x = new THREE.Vector3(), y = new THREE.Vector3(), t = new THREE.Vector3(), ref = new THREE.Vector3(0, 1, 0);
    t.subVectors(pts[1], pts[0]).normalize(); if (Math.abs(t.y) > 0.9) ref.set(1, 0, 0); x.crossVectors(ref, t).normalize(); let L = 0; const b0 = this.P.length / 3;
    for (let i = 0; i < n; i++) {
      t.subVectors(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]).normalize(); x.addScaledVector(t, -x.dot(t)).normalize(); y.crossVectors(t, x); if (i) L += pts[i].distanceTo(pts[i - 1]); const r = R(i / (n - 1));
      for (let k = 0; k <= seg; k++) { const a = k / seg * TAU, c = Math.cos(a), s = Math.sin(a), nx = x.x * c + y.x * s, ny = x.y * c + y.y * s, nz = x.z * c + y.z * s; this.punto(pts[i].x + nx * r, pts[i].y + ny * r, pts[i].z + nz * r, nx, ny, nz, k / seg, uvLargo ? L : i / (n - 1)); }
    }
    for (let i = 0; i < n - 1; i++) for (let k = 0; k < seg; k++) { const a = b0 + i * (seg + 1) + k, b = a + 1, c = a + seg + 1, d = c + 1; this.tri(a, b, d); this.tri(a, d, c); }
    if (tapas) for (const [i, sg] of [[0, -1], [n - 1, 1]]) { t.subVectors(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]).normalize().multiplyScalar(sg); const c = this.punto(pts[i].x, pts[i].y, pts[i].z, t.x, t.y, t.z, 0.5, uvLargo ? 0 : i ? 1 : 0), f = b0 + i * (seg + 1), b = this.P.length / 3; for (let k = 0; k <= seg; k++) { const o = (f + k) * 3; _v.set(this.P[o] / CM, this.P[o + 1] / CM, this.P[o + 2] / CM).applyMatrix4(_inv.copy(this.m).invert()); this.punto(_v.x, _v.y, _v.z, t.x, t.y, t.z, k / seg, uvLargo ? 0 : i ? 1 : 0); } for (let k = 0; k < seg; k++) sg > 0 ? this.tri(c, b + k, b + k + 1) : this.tri(c, b + k + 1, b + k); }
    return this;
  }
  esfera(r, nu, nv, { sx = 1, sy = 1, sz = 1, f = null, col = null } = {}) { return this.malla((u, v) => { const a = -u * TAU, b = (v - 0.5) * Math.PI, k = f ? f(u, v) : 1; return [Math.cos(a) * Math.cos(b) * r * sx * k, Math.sin(b) * r * sy * k, Math.sin(a) * Math.cos(b) * r * sz * k]; }, nu, nv, { cierra: true, voltea: true, col }); }
  /** Plancha: contorno [[x, y], …] (antihorario) extruido en z, centrado. Tapas con el estilo actual; el canto con `canto`. uv = coordenadas del dibujo entre `esc`. */
  plancha(cont, g, { canto = null, esc = 1, centro = [0, 0], abanico = null } = {}) {
    const n = cont.length, h = g / 2, m = abanico || [cont.reduce((s, p) => s + p[0], 0) / n, cont.reduce((s, p) => s + p[1], 0) / n];
    for (const sg of [1, -1]) { const c = this.punto(m[0], m[1], h * sg, 0, 0, sg, (m[0] - centro[0]) / esc, (m[1] - centro[1]) / esc), b = this.P.length / 3; for (const p of cont) this.punto(p[0], p[1], h * sg, 0, 0, sg, (p[0] - centro[0]) / esc, (p[1] - centro[1]) / esc); for (let k = 0; k < n; k++) { const j = (k + 1) % n; sg > 0 ? this.tri(c, b + k, b + j) : this.tri(c, b + j, b + k); } }
    const g0 = { ...this.e }; if (canto) this.con(canto); let L = 0;
    for (let k = 0; k < n; k++) { const p = cont[k], q = cont[(k + 1) % n], dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy) || 1, nx = dy / l, ny = -dx / l, a = this.punto(p[0], p[1], h, nx, ny, 0, L, 1), b = this.punto(q[0], q[1], h, nx, ny, 0, L + l, 1), c = this.punto(q[0], q[1], -h, nx, ny, 0, L + l, 0), d = this.punto(p[0], p[1], -h, nx, ny, 0, L, 0); this.tri(a, c, b); this.tri(a, d, c); L += l; }
    this.e = g0; return this;
  }
  get tris() { return this.I.length / 3; }
  geometria() {
    const g = new THREE.BufferGeometry(), f = (n, a, k) => g.setAttribute(n, new THREE.BufferAttribute(a, k, a instanceof Uint8Array || a instanceof Int8Array)), u8 = a => { const r = new Uint8Array(a.length); for (let i = 0; i < a.length; i++) r[i] = Math.max(0, Math.min(255, Math.round(a[i]))); return r; };
    f('position', new Float32Array(this.P), 3); f('normal', new Int8Array(this.N), 4); f('uv', new Float32Array(this.U), 2); f('aCol', u8(this.C), 4); f('aTono', u8(this.K), 4); f('aParte', new Float32Array(this.W), 4); f('aAncla', new Float32Array(this.A), 4);
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(this.I), 1)); return g;
  }
}
const RAD = Math.PI / 180, _q = new THREE.Quaternion(), _e = new THREE.Euler(), _inv = new THREE.Matrix4();

/** Suaviza un perfil (Catmull-Rom con pasos cortos) para que la copa no se vea en facetas. */
function suaviza(p, n) {
  if (n < 2) return p; const r = [];
  for (let i = 0; i < p.length - 1; i++) { const a = p[Math.max(0, i - 1)], b = p[i], c = p[i + 1], d = p[Math.min(p.length - 1, i + 2)], corto = Math.hypot(c[0] - b[0], c[1] - b[1]) < 0.35; for (let k = 0; k < (corto ? 1 : n); k++) { const t = k / n, h = j => { const m0 = (c[j] - a[j]) * 0.42, m1 = (d[j] - b[j]) * 0.42, t2 = t * t, t3 = t2 * t; return (2 * t3 - 3 * t2 + 1) * b[j] + (t3 - 2 * t2 + t) * m0 + (-2 * t3 + 3 * t2) * c[j] + (t3 - t2) * m1; }; r.push([Math.max(0, h(0)), h(1)]); } }
  r.push(p[p.length - 1]);
  for (let i = 1; i < r.length - 1;) { const a = r[i - 1], b = r[i], c = r[i + 1], l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1; if (Math.abs((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / l < 0.036 && l < 5) r.splice(i, 1); else i++; }      // lo que ya va derecho no necesita más puntos
  return r;
}

export const PASOS = 64;
/** Lo que se sabe del hueco de un vaso: radio a cada altura y cuánto cabe hasta ahí. */
export function huecoDe(nombre) {
  let h = huecos.get(nombre); if (h) return h;
  const v = VASOS[nombre], p = suaviza(v.dentro, 6), y0 = p[0][1], y1 = p[p.length - 1][1], R = new Float32Array(PASOS), vol = new Float32Array(PASOS);
  for (let i = 0, k = 0; i < PASOS; i++) { const y = y0 + (y1 - y0) * i / (PASOS - 1); while (k < p.length - 2 && p[k + 1][1] < y) k++; const a = p[k], b = p[k + 1], t = Math.min(1, Math.max(0, (y - a[1]) / Math.max(1e-6, b[1] - a[1]))); R[i] = i ? a[0] + (b[0] - a[0]) * t : 0; vol[i] = i ? vol[i - 1] + (R[i] ** 2 + R[i - 1] ** 2 + R[i] * R[i - 1]) / 3 * (y1 - y0) / (PASOS - 1) : 0; }
  h = { y0, y1, R, vol, radio: y => { const t = Math.min(PASOS - 1.001, Math.max(0, (y - y0) / (y1 - y0) * (PASOS - 1))), i = t | 0; return R[i] + (R[i + 1] - R[i]) * (t - i); },
    cabe: y => { const t = Math.min(PASOS - 1.001, Math.max(0, (y - y0) / (y1 - y0) * (PASOS - 1))), i = t | 0; return vol[i] + (vol[i + 1] - vol[i]) * (t - i); },
    altura: q => { let i = 1; while (i < PASOS - 1 && vol[i] < q) i++; const t = (q - vol[i - 1]) / Math.max(1e-6, vol[i] - vol[i - 1]); return y0 + (y1 - y0) * (i - 1 + Math.min(1, Math.max(0, t))) / (PASOS - 1); } };
  huecos.set(nombre, h); return h;
}
const huecos = new Map();
/** Espuma: «grosor en cm · color · de qué»: cerveza, fina, burbuja, lisa, arte_hoja, arte_corazon. */
export function espumaDe(b) { if (b.granizado) return { alto: 1.0, col: b.capas[b.capas.length - 1][1], que: 'granizado' }; if (!b.espuma) return b.crema ? { alto: 0.05, col: b.crema, que: 'crema' } : null; const [a, col, que = 'fina'] = b.espuma.split(' '); return { alto: +a, col, que }; }
/** Alturas del líquido servido y de la boca, en metros. */
export function medidasDe(b) { const v = VASOS[b.vaso], h = huecoDe(b.vaso), e = espumaDe(b), lleno = Math.min(v.lleno, h.y1 - 0.25) - (e ? Math.min(e.alto, 2.4) * (e.que === 'granizado' ? 0.5 : 0.8) : 0); return { lleno, boca: h.y1, rBoca: h.radio(h.y1), fondo: h.y0 }; }

/** Acomoda `n` bolas en el hueco del vaso: primero flotando contra la superficie, luego asentadas en el fondo. */
function acomoda(hueco, n, r, techo, semilla, copete = 0) {
  const a = azar(semilla), B = []; for (let i = 0; i < n; i++) { const y = hueco.y0 + (techo - hueco.y0) * (0.35 + 0.65 * (i + 0.5) / n), g = a() * TAU, q = Math.sqrt(a()) * Math.max(0, hueco.radio(y) - r) * 0.8; B.push([Math.cos(g) * q, y, Math.sin(g) * q]); }
  const paso = (P, g, tope) => {
    for (let it = 0; it < 90; it++) {
      for (const p of P) p[1] += g * r * 0.12;
      for (let k = 0; k < 2; k++) for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) { const p = P[i], q = P[j], dx = q[0] - p[0], dy = q[1] - p[1], dz = q[2] - p[2], d = Math.hypot(dx, dy, dz) || 1e-3, m = 2 * r * 0.9 - d; if (m > 0) { const f = m / d * 0.5; p[0] -= dx * f; p[1] -= dy * f; p[2] -= dz * f; q[0] += dx * f; q[1] += dy * f; q[2] += dz * f; } }
      for (const p of P) { const alto = Math.min(p[1], hueco.y1 - 0.01); if (p[1] > tope(p)) p[1] = tope(p); if (p[1] < hueco.y0 + r * 0.72) p[1] = hueco.y0 + r * 0.72; const L = Math.max(0, hueco.radio(p[1] > hueco.y1 ? hueco.y1 : Math.max(hueco.y0 + 0.2, alto - r * 0.3)) - r * 0.86), d = Math.hypot(p[0], p[2]); if (d > L) { const f = L / d; p[0] *= f; p[2] *= f; if (g < 0 && L < 0.05) p[1] += r * 0.1; } }
    }
    return P.map(p => [...p]);
  };
  const flota = paso(B, 1, p => techo + copete * (1 - (Math.hypot(p[0], p[2]) / Math.max(0.1, hueco.radio(hueco.y1))) ** 2)), hondo = paso(flota.map(p => [...p]), -1, () => 99);
  return flota.map((p, i) => ({ alto: p, hondo: [hondo[i][0], Math.min(hondo[i][1], p[1]), hondo[i][2]] }));
}

/** Un cubo con cantos redondos: caras, biseles y esquinas. uv = posición en la cara (−1 a 1). */
function cubo(m, w, h, d, bis, n) {
  const S = [w / 2, h / 2, d / 2];
  for (let e = 0; e < 3; e++) for (const sg of [1, -1]) {
    const a = (e + 1) % 3, b = (e + 2) % 3, N = n + 2, b0 = m.P.length / 3;
    const xs = n > 0 ? Array.from({ length: N + 1 }, (_, i) => (i === 0 ? -1 : i === N ? 1 : -1 + 2 * (0.5 * bis / S[a] + (i - 1) / Math.max(1, N - 2) * (1 - bis / S[a])))) : [-1, 1];
    const M = xs.length - 1;
    for (let j = 0; j <= M; j++) for (let i = 0; i <= M; i++) {
      const u = xs[i] * S[a], v = xs[j] * S[b], iu = Math.max(-S[a] + bis, Math.min(S[a] - bis, u)), iv = Math.max(-S[b] + bis, Math.min(S[b] - bis, v)), q = [0, 0, 0], no = [0, 0, 0];
      let nu = (u - iu) / bis, nv = (v - iv) / bis, nz = 1; if (M > 1) { const l = Math.hypot(nu, nv, 1); nu /= l; nv /= l; nz = 1 / l; } else nu = nv = 0;
      if (M > 1) { q[a] = iu + nu * bis; q[b] = iv + nv * bis; q[e] = (S[e] - bis + nz * bis) * sg; } else { q[a] = u; q[b] = v; q[e] = S[e] * sg; }
      no[a] = nu; no[b] = nv; no[e] = nz * sg; m.punto(q[0], q[1], q[2], no[0], no[1], no[2], xs[i], xs[j]);
    }
    for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { const p = b0 + j * (M + 1) + i, q = p + 1, r = p + M + 2, s = p + M + 1; sg > 0 ? (m.tri(p, q, r), m.tri(p, r, s)) : (m.tri(p, r, q), m.tri(p, s, r)); }
  }
}
/** Trocito de hielo picado: un octaedro chueco. */
function astilla(m, r, a) { const p = [[r * (0.7 + a() * 0.5), 0, 0], [-r * (0.7 + a() * 0.5), 0, 0], [0, r * (0.6 + a() * 0.5), 0], [0, -r * (0.6 + a() * 0.5), 0], [0, 0, r * (0.7 + a() * 0.5)], [0, 0, -r * (0.7 + a() * 0.5)]]; for (const q of p) for (let k = 0; k < 3; k++) q[k] += (a() - 0.5) * r * 0.5; for (const [i, j, k] of [[0, 2, 4], [4, 2, 1], [1, 2, 5], [5, 2, 0], [4, 3, 0], [1, 3, 4], [5, 3, 1], [0, 3, 5]]) { const A = p[i], B = p[j], C = p[k], u = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], v = [C[0] - A[0], C[1] - A[1], C[2] - A[2]], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1, b = m.P.length / 3; for (const [q, x, y] of [[A, -0.8, -0.8], [B, 0, 0.9], [C, 0.8, -0.8]]) m.punto(q[0], q[1], q[2], n[0] / l, n[1] / l, n[2] / l, x, y); m.tri(b, b + 1, b + 2); } }

function hielos(m, b, hueco, med, semilla) {
  const [que, extra] = (b.hielo || '').split(' '), v = VASOS[b.vaso], a = azar(semilla + 7); if (!que) return;
  const trozo = (c, giro, f) => { const [x, y, z] = c.alto; m.con({ modo: 1, ancla: [x, y, z, c.hondo[1]], p: c.hondo[0] * CM, q: c.hondo[2] * CM }); m.en(x, y, z, giro[0], giro[1], giro[2], 1, f); };
  m.con({ tipo: V.hielo, col: [1, 1, 1], rug: 0.05 });
  if (que === 'cubos') {
    const n = m.fina ? +extra : Math.min(3, +extra), l = v.hielo * (n < 3 ? 1.05 : 1), L = acomoda(hueco, n, l * 0.62, med.lleno - l * 0.22, semilla);
    for (const c of L) { m.con({ tono: [a(), a(), a()] }); trozo(c, [a() * 34 - 17, a() * 360, a() * 34 - 17], () => cubo(m, l * (0.95 + a() * 0.1), l * (0.92 + a() * 0.16), l, l * 0.11, m.fina ? 1 : 0)); }
  } else if (que === 'bloque' || que === 'esfera' || que === 'collins') {
    const R = hueco.radio(med.lleno) * 0.98; m.con({ tono: [a(), a(), a()] });
    if (que === 'esfera') { const r = Math.min(R * 0.86, 2.9), y = Math.max(hueco.y0 + r * 1.02, med.lleno - r * 0.62), h = Math.max(hueco.y0 + r, y - 9); trozo({ alto: [0, y, 0], hondo: [0, h, 0] }, [0, 20, 0], () => m.esfera(r, m.s(28), m.s(18))); }
    else if (que === 'bloque') { const l = Math.min(R * 1.34, 5.1), y = Math.max(hueco.y0 + l * 0.52, med.lleno - l * 0.28); trozo({ alto: [0, y, 0], hondo: [0, hueco.y0 + l * 0.52, 0] }, [2, 24, -3], () => cubo(m, l, l, l, l * 0.06, m.fina ? 2 : 0)); }
    else { const l = R * 1.22, alto = (med.lleno - hueco.y0) * 0.98, y = hueco.y0 + alto * 0.5 + 0.7; trozo({ alto: [0, y, 0], hondo: [0, hueco.y0 + alto * 0.5, 0] }, [0, 24, 0], () => cubo(m, l, alto, l, l * 0.08, m.fina ? 2 : 0)); }
  } else {
    const copete = extra === 'copete', n = m.fina ? (copete ? 84 : 58) : 12, r = m.fina ? 0.62 : 1.15, L = acomoda(hueco, n, r, copete ? med.boca + 0.25 : med.lleno + 0.15, semilla, copete ? 1.3 : 0);
    for (const c of L) { m.con({ tono: [a(), a(), a()] }); trozo(c, [a() * 360, a() * 360, 0], () => astilla(m, r * 1.22, a)); }
  }
}

/** Las dos mallas de una bebida. */
export function moldea(b, fina, semilla = 1) {
  const v = VASOS[b.vaso], hueco = huecoDe(b.vaso), med = medidasDe(b), A = new Masa(fina, b.detalle), B = new Masa(fina, b.detalle), seg = fina ? 34 : 10, vidrio = !v.de, espuma = espumaDe(b);
  const alza = b.base === 'plato' && v.plato ? 0.55 : b.base === 'tabla' ? 1.0 : b.base === 'portavasos' ? 0.32 : b.base ? 0.12 : 0;     // lo que levanta la servilleta, el plato o la tabla
  const cx = { b, v, hueco, med, fina, alza, semilla, a: azar(semilla), espuma, T };
  // ── sombra de contacto y, si es de vidrio, la mancha de luz que pasa por el líquido ──
  const rs = v.fuera.reduce((m, p) => Math.max(m, p[0]), 0) * 2.3; B.con({ tipo: V.sombra, modo: 0, p: v.fuera[1][0] / rs, q: vidrio ? 1 : 0 }); { const y = alza + 0.02, i = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, z]) => B.punto(x * rs, y, z * rs, 0, 1, 0, x, z)); B.tri(i[0], i[2], i[1]); B.tri(i[0], i[3], i[2]); }
  // ── todo lo que sigue va parado sobre la base ──
  A.m.makeTranslation(0, alza, 0); B.m.makeTranslation(0, alza, 0);
  const fuera = suaviza(v.fuera, fina ? 5 : 1), dentro = suaviza(v.dentro, fina ? 5 : 1), tallo = v.fuera.some((p, i) => i > 2 && p[0] < 1.0 && p[1] > 1), [facetas, t0, t1] = v.tallado || [0, 0, 0];
  let frente = null; if (vidrio) { B.con({ tipo: V.vidrio, modo: 0, p: facetas, q: tallo ? 1 : 0, tono: [t0 / 25, t1 / 25, 0], rug: 0.02 }); const i0 = B.I.length; B.torno(fuera, seg, { uvm: true }); frente = B.I.splice(i0); for (let i = 0; i < frente.length; i += 3) B.tri(frente[i], frente[i + 2], frente[i + 1]); }     // la pared de atrás; la de enfrente usa los mismos puntos y va al final
  // ── líquido: pared y espejo; su forma la da el sombreador con el nivel ──
  B.con({ modo: 3, rug: 0.06, col: [1, 1, 1] }); const nv = fina ? 9 : 3, nr = fina ? 5 : 2, sl = fina ? 34 : 10;
  const fr = vidrio ? 0.985 : 1, punto = (tipo, i, t, rr) => { const g = i / sl * TAU, y = tipo === V.liquido ? hueco.y0 + (med.lleno - hueco.y0) * t : med.lleno, r = hueco.radio(y) * (tipo === V.liquido ? 1 : rr) * fr; B.e.tipo = tipo; B.e.ancla = [Math.cos(g) / CM, (tipo === V.liquido ? t : rr) / CM, Math.sin(g) / CM, 0]; return B.punto(Math.cos(g) * r, y, Math.sin(g) * r, Math.cos(g), tipo === V.liquido ? 0 : 1, Math.sin(g), i / sl, t); };
  const reja = (tipo, n, cara) => { const F = []; for (let j = 0; j <= n; j++) { const t = tipo === V.liquido ? (j / n) ** 1.5 : (fina ? [0, 0.45, 0.8, 0.93, 0.98, 1] : [0, 0.9, 1])[j]; const f = []; for (let i = 0; i <= sl; i++) f.push(punto(tipo, i, t, t)); F.push(f); } for (let j = 0; j < n; j++) for (let i = 0; i < sl; i++) { const p = F[j][i], q = F[j][i + 1], r = F[j + 1][i + 1], s = F[j + 1][i]; cara ? (B.tri(p, r, q), B.tri(p, s, r)) : (B.tri(p, q, r), B.tri(p, r, s)); } };
  reja(V.liquido, nv, true); B.e.p = 0; reja(V.espejo, nr, false); B.e.p = 1; if (vidrio) reja(V.espejo, nr, true); B.e.ancla = null;
  hielos(B, b, hueco, med, semilla);
  if (vidrio) {
    B.con({ modo: 0, ancla: null, rug: 0.02 }); for (const i of frente) B.I.push(i);
    if (fina) { B.con({ tipo: V.labio, p: 0, q: 0 }); const [r, y] = v.fuera[v.fuera.length - 1], g = (r - v.dentro[v.dentro.length - 1][0]) * 0.5, k = []; for (let i = 0; i <= 4; i++) { const t = -0.4 + i / 4 * (Math.PI + 0.8); k.push([r - g + Math.cos(t) * g * 1.15, y + Math.sin(t) * g * 1.15]); } B.torno(k, 34, { ang: 80 }); B.con({ tipo: V.base }); B.torno([[0.001, hueco.y0 - 0.04], ...dentro.filter(p => p[1] < hueco.y0 + 0.7 && p[0] > 0.1).map(p => [p[0] * 1.0, p[1] - 0.04])], 24, { voltea: true }); }
    if (v.asa) { B.con({ tipo: V.vidrio, p: 0, q: 2 }); asa(B, v, fina); }
  } else vasija(A, v, b, fuera, dentro, seg, fina, asa);
  if (b.vapor && fina) { B.con({ tipo: V.vapor, modo: 0, p: 0, q: 0 }); const w = hueco.radio(med.lleno) * 0.95, y = med.lleno, i = [[-w, 0, 0, 0], [w, 0, 1, 0], [w, 11, 1, 1], [-w, 11, 0, 1]].map(([x, yy, u, vv]) => B.punto(x, y + yy, 0, 0, 1, 0, u, vv)); B.tri(i[0], i[1], i[2]); B.tri(i[0], i[2], i[3]); B.tri(i[0], i[2], i[1]); B.tri(i[0], i[3], i[2]); }
  // ── espuma ──
  if (espuma) espumea(A, espuma, hueco, med, fina);
  // ── orilla escarchada ──
  if (b.escarcha) escarcha(A, b, v, fina, semilla);
  // ── popote, adornos y base ──
  if (b.popote) popote(A, b, cx);
  const lugar = { borde: [38, 142, 318], n: 0 }; for (const t of b.adornos || []) { const [que, ...resto] = t.split(' '); const f = ADORNOS[que]; if (f) { A.aparte = que === 'sal' || resto.includes('plato') || resto.includes('aparte'); f(A, resto, cx, lugar, B); A.aparte = false; } else console.warn('[bebidas] no hay adorno', que); }
  A.m.identity(); A.con({ modo: 0, ancla: null, p: 0, q: 0 }); A.aparte = true; if (b.base) BASES[b.base]?.(A, cx); A.aparte = false;
  return { A: A.geometria(), B: B.geometria(), tris: A.tris + B.tris, med, alza };
}

function asa(m, v, fina) { const [an, al, yc, g] = v.asa, R = y => { const p = v.fuera; let i = 0; while (i < p.length - 2 && p[i + 1][1] < y) i++; const t = (y - p[i][1]) / (p[i + 1][1] - p[i][1]); return p[i][0] + (p[i + 1][0] - p[i][0]) * t; }, P = [], n = fina ? 18 : 6; for (let i = 0; i <= n; i++) { const t = i / n, a = (t - 0.5) * Math.PI * 1.04, y = yc + Math.sin(a) * al / 2, x = R(Math.max(0.1, y)) - g * 0.4 + Math.max(0, Math.cos(a)) ** 0.72 * an; P.push([x, y - (1 - t) * 0.3, 0]); } m.tubo(P, t => g * (1 + 0.35 * Math.abs(t - 0.5) * 2 * Math.abs(t - 0.5) * 2), fina ? 12 : 5, { tapas: false }); }

/** Lo que no es de vidrio: por fuera y por dentro, con su asa. */
function vasija(m, v, b, fuera, dentro, seg, fina, asa) {
  const D = { porcelana: { tipo: T.porcelana, col: v.tono || '#f3f1ea', tono: '#b99a5a', rug: 0.12 }, barro: { tipo: T.barro, col: '#a9552f', tono: '#7c3718', rug: 0.72 }, cobre: { tipo: T.metal, col: '#d98a5c', tono: '#d98a5c', rug: 0.24, p: 1 }, plata: { tipo: T.metal, col: '#dcdcd8', tono: '#ffffff', rug: 0.2, p: 0 }, coco: { tipo: T.coco, col: '#5d8f34', tono: '#e9dfc4', rug: 0.62 }, pina: { tipo: T.pinaCascara, col: '#c98a1c', tono: '#5d7a24', rug: 0.6, p: 1 }, tiki: { tipo: T.tiki, col: b.tono || '#2f6f62', tono: '#1c2a26', rug: 0.22 }, bambu: { tipo: T.bambu, col: '#9db24a', tono: '#d9c98a', rug: 0.36 }, jicara: { tipo: T.coco, col: '#5a2f14', tono: '#c99a5c', rug: 0.42, p: 1 } }[v.de];
  m.con({ modo: 0, ancla: null, p: 0, q: 0, ...D }); const oct = fina ? 48 : seg;
  const bulto = v.de === 'pina' ? (a, y) => { const k = 13, u = a / TAU * k, w = y / 1.75, s = Math.abs(Math.sin((u + w) * Math.PI)) * Math.abs(Math.sin((u - w) * Math.PI)); return (Math.sqrt(s) - 0.35) * 0.30; } : v.de === 'coco' ? (a, y) => Math.cos(a * 3 + 0.4) * 0.22 * Math.sin(Math.min(1, y / 13) * Math.PI) : v.de === 'tiki' ? (a, y) => cara(a - 1.1, y, 15) : null;
  const denso = bulto && fina ? remuestrea(fuera, v.de === 'coco' ? 12 : 36) : fuera; m.torno(denso, bulto && fina ? (v.de === 'coco' ? 34 : 60) : oct, { uvm: true, ondas: bulto, ang: 70 });
  const [r1, y1] = v.fuera[v.fuera.length - 1], [r0] = v.dentro[v.dentro.length - 1]; const den = { porcelana: ['#faf8f2'], barro: ['#8a4022'], cobre: ['#d8d6d0'], plata: ['#d8d6d0'], coco: ['#f7f4ea'], pina: ['#f2c64a'], tiki: ['#e7dcc4'], bambu: ['#e6d9a8'], jicara: ['#7a4422'] }[v.de][0];
  m.con({ col: den, tipo: { coco: T.liso, pina: T.pina, cobre: T.metal, plata: T.metal, bambu: T.liso, tiki: T.porcelana, jicara: T.liso, barro: T.barro, porcelana: T.porcelana }[v.de], p: 0, q: 1 }); if (v.de === 'pina') m.con({ tono: '#e8b22e', p: 9 });
  m.torno([[r1, y1], [(r1 + r0) / 2 + 0.02, y1 + Math.min(0.14, (r1 - r0) * 0.45)], [r0, y1]], oct, { ang: 80 }); m.torno([...dentro].reverse().map(p => [p[0], p[1]]), fina ? 32 : 8, { uvm: true });
  if (v.asa) { m.con({ ...D, p: D.p || 0, q: 0 }); asa(m, v, fina); }
}
const remuestrea = (p, n) => { const y0 = p[0][1], y1 = p[p.length - 1][1], r = [p[0]]; let k = 0; for (let i = 1; i <= n; i++) { const y = y0 + (y1 - y0) * i / n; while (k < p.length - 2 && p[k + 1][1] < y) k++; const t = Math.min(1, Math.max(0, (y - p[k][1]) / Math.max(1e-6, p[k + 1][1] - p[k][1]))); r.push([p[k][0] + (p[k + 1][0] - p[k][0]) * t, y]); } return r; };
/** La cara del ídolo: relieve de cejas, ojos, nariz y dientes en el frente del vaso. */
function cara(a, y, H) {
  let g = ((a + 3 * Math.PI) % TAU) - Math.PI; const x = Math.abs(g) * 4, s = (d, w) => 1 / (1 + Math.exp(d / w)), ov = (cx, cy, rx, ry, w = 0.10) => s(Math.hypot((x - cx) / rx, (y - cy) / ry) - 1, w);
  let r = 0.62 * ov(0, 7.4, 0.72, 2.3) + 0.42 * ov(0.62, 6.0, 0.5, 0.7);                                 // nariz y sus aletas
  r += 0.75 * s(Math.abs(y - (11.3 + 0.5 * Math.cos(x * 0.9))) - 0.55, 0.16) * s(x - 3.4, 0.2);             // ceja corrida
  r += 0.3 * ov(1.85, 9.0, 1.25, 1.25) - 0.75 * ov(1.85, 9.0, 0.86, 0.8); r += 0.42 * ov(1.85, 9.0, 0.42, 0.42);  // ojos hundidos con su pupila
  r += 0.55 * ov(0, 3.2, 3.1, 1.9) - 0.6 * ov(0, 3.2, 2.5, 1.22); if (x < 2.3 && Math.abs(y - 3.2) < 1.15) r += 0.42 * Math.max(0, Math.abs(Math.sin(x * 2.9 + 1.57)) - 0.25) * (Math.abs(y - 3.2) > 0.12 ? 1 : 0.2);   // boca con dientes
  if (Math.abs(g) > 2.0) r += 0.14 * Math.sin(y * 3.0); r += 0.22 * s(Math.abs(y - H + 0.9) - 0.4, 0.1) * (0.5 + 0.5 * Math.cos(a * 16)); return r;
}

function espumea(m, e, hueco, med, fina) {
  const que = { cerveza: 0, fina: 1, burbuja: 2, lisa: 3, granizado: 4, arte_hoja: 5, arte_corazon: 6, crema: 7 }[e.que] ?? 1, sg = fina ? 40 : 10, domo = que === 0 ? 0.34 : que === 4 ? 0.6 : que > 4 ? 0.02 : 0.05;
  m.con({ tipo: que === 5 || que === 6 ? T.arte : T.espuma, modo: 2, col: e.col, tono: e.col, rug: que === 3 || que === 5 || que === 6 ? 0.32 : que === 7 ? 0.2 : 0.75, p: que, q: domo * CM });
  const F = [], filas = fina ? [[0, 1], [0.25, 1], [0.5, 1], [0.7, 1], [0.86, 1], [0.95, 0.94], [1, 0.8], [1, 0.4], [1, 0]] : [[0, 1], [0.7, 1], [1, 0.85], [1, 0]];
  for (const [r, h] of filas) { const f = []; for (let i = 0; i <= sg; i++) { const g = i / sg * TAU, R = hueco.radio(med.lleno) * r * 0.985; m.e.ancla = [Math.cos(g) / CM, r / CM, Math.sin(g) / CM, h * e.alto]; f.push(m.punto(Math.cos(g) * R, med.lleno + h * e.alto, Math.sin(g) * R, r === 1 && h < 0.8 ? Math.cos(g) : Math.cos(g) * r * 0.2, r === 1 && h < 0.8 ? 0 : 1, r === 1 && h < 0.8 ? Math.sin(g) : Math.sin(g) * r * 0.2, Math.cos(g) * r, Math.sin(g) * r)); } F.push(f); }
  for (let j = 0; j < F.length - 1; j++) for (let i = 0; i < sg; i++) { const p = F[j][i], q = F[j][i + 1], r = F[j + 1][i + 1], s = F[j + 1][i]; m.tri(p, q, r); m.tri(p, r, s); }
  m.e.ancla = null;
}

/** La orilla: una costra irregular sobre el labio y granitos sueltos. */
function escarcha(m, b, v, fina, semilla) {
  const [r, y] = v.fuera[v.fuera.length - 1], ri = v.dentro[v.dentro.length - 1][0], a = azar(semilla + 3), [col, tono] = { sal: ['#f6f6f2', '#ffffff'], azucar: ['#fbf7ef', '#ffffff'], chile: ['#b5381a', '#f1d9c0'], sal_negra: ['#3a3638', '#8d8788'], coco: ['#fbfaf4', '#ffffff'] }[b.escarcha], sg = fina ? 96 : 14, media = b.id === 'paloma';
  m.con({ tipo: T.grano, modo: 4, col, tono, rug: 0.55, p: 0, q: 0 }); const falda = Array.from({ length: sg + 1 }, () => 0.42 + a() * 0.34); falda[sg] = falda[0];
  m.malla((u, w) => { const i = Math.round(u * sg), g = u * TAU, f = falda[i] * (media ? Math.max(0.12, Math.min(1, 1.6 + 2.4 * Math.sin(g))) : 1), t = w * 5, k = 0.09 + 0.03 * Math.sin(g * 23 + w * 9); const p = t < 1 ? [r + 0.02 + k * t, y - f * (1 - t * 0.6)] : t < 2 ? [r + k, y - f * 0.4 * (2 - t)] : t < 3 ? [r + k - (r - ri + 2 * k) * (t - 2) * 0.5, y + 0.12 * (t - 2)] : t < 4 ? [(r + ri) / 2 - ((r - ri) / 2 + k) * (t - 3), y + 0.12 * (4 - t)] : [ri - k * (5 - t) - 0.01, y - f * 0.55 * (t - 4)]; return [Math.cos(g) * p[0], p[1], Math.sin(g) * p[0]]; }, sg, fina ? 8 : 5, { cierra: true, voltea: true });
}
