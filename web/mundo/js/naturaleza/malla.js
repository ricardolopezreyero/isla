// RLR · Isla La Encantada — Ricardo López Reyero
// Las herramientas con las que se arma cualquier planta: un tronco que sigue una curva, una hoja que se arquea, una rama que nace y
// se vence, un penacho, un fruto, una flor. Cada especie (flora.js, especies.js) es una receta hecha con éstas.
// Una misma receta da varios detalles sin escribirla varias veces: con `Malla.nivel = 0.5` («medio», de unos 25 metros en adelante) cada
// herramienta gasta menos —tubos de menos caras, dos de cada cinco ramas pero más grandes, flores de una pieza— y la silueta queda igual;
// con −2 («mínima», a más de medio kilómetro) un árbol son cuatro o cinco hojas enormes y nada más.
import * as THREE from 'three';

// ── Azar determinista ───────────────────────────────────────────────────────────────────────
export function azarDe(semilla) {
  let s = semilla >>> 0 || 1;
  return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export const lerp = (a, b, t) => a + (b - a) * t;
export const rango = (r, [a, b]) => a + r() * (b - a);
export const mez = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
export const por = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
export const terna = c => c.length ? c : [c, c, c];

// ── El atlas de hojas y las cortezas: nombres y medidas ─────────────────────────────────────
export const TILES = {};                                            // azulejo → [u, v, ancho, alto] en el atlas (hojas.json)
const CAPAS = { palma: 1, rugosa: 2, lisa: 3, liquen: 4, tallo: 5, oscura: 6 };                       // corteza → capa de la tira (en el orden de flora.py)
const METROS = { palma: [0.52, 1.05], rugosa: [1.0, 1.0], lisa: [0.65, 1.3], liquen: [1.2, 1.2], tallo: [0.55, 0.55], oscura: [0.9, 0.9] };   // lo que mide cada corteza de verdad

// ── Constructor de mallas ───────────────────────────────────────────────────────────────────
const COPA = /^(rama|flor(Bugan|Masa)|racimo|pasto|bejuco|umbela)/, SOLIDO = /^(liso|espinas)$/;
export class Malla {
  static nivel = 1;                                          // 1 cerca · 0.5 medio · 0 silueta · −2 silueta mínima: lo pone `especies` antes de llamar a cada receta
  get medio() { return this.nivel === 0.5; }
  get crece() { return this.menuda ? 1.18 : 1.42; }           // lo que crece cada rama del detalle medio para tapar el hueco de las que faltan
  get minima() { return this.nivel === -2; }
  /** En el detalle medio se dibujan dos de cada cinco (tres en las copas de hoja menuda, y crecen menos: `menuda`); en la silueta mínima, una de cada dos: ¿ésta sí? */
  toca() { return this.medio ? this.cta++ % 5 < (this.menuda ? 3 : 2) : this.minima ? this.cta++ % 2 === 0 : true; }
  constructor() { this.nivel = Malla.nivel; this.cta = 0; this.p = []; this.n = []; this.u = []; this.c = []; this.v = []; this.k = []; this.i = []; this.tile('liso'); }
  /** Azulejo activo. Guarda también si es corteza (capa) y si su normal es de copa (1), sólida (0.5) o de hoja suelta (0). */
  tile(nombre) { this.t = TILES[nombre] || [0, 0, 1, 1]; this.capa = CAPAS[nombre] || 0; this.nombre = nombre; this.mac = COPA.test(nombre) ? 1 : SOLIDO.test(nombre) || this.capa ? 0.5 : 0; return this; }
  vert(x, y, z, nx, ny, nz, u, v, col = 1, viento = 0, cu = 0, cv = 0) {
    const t = this.t, l = Math.hypot(nx, ny, nz) || 1;
    this.p.push(x, y, z); this.n.push(nx / l, ny / l, nz / l); this.u.push(t[0] + u * t[2], t[1] + v * t[3]);
    if (col.length) this.c.push(col[0], col[1], col[2]); else this.c.push(col, col, col);
    this.v.push(viento); this.k.push(cu, cv, this.capa, this.mac);
    return this.p.length / 3 - 1;
  }
  cuad(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  tri(a, b, c) { this.i.push(a, b, c); }
  /** Segunda lista de triángulos, más barata, sobre los MISMOS vértices (palmas muy lejanas). */
  cuadLigero(a, b, c, d) { (this.ligera ||= []).push(a, b, c, a, c, d); }
  /** La misma malla vista por su lista barata. */
  aligerada() { return this.ligera ? { p: this.p, n: this.n, u: this.u, c: this.c, v: this.v, k: this.k, i: this.ligera } : this; }
}

/**
 * Tubo que sigue una lista de puntos {x, y, z, r, w (viento), c (color), l (lóbulos)}; los anillos van perpendiculares al
 * recorrido. `l` > 0 abre costillas de raíz en ese anillo. La corteza se repite en metros reales.
 */
export function tubo(M, pts, lados, { vm = 1.3, col = 1, costillas = 5, fase = 0 } = {}) {
  if (M.minima) return;
  if (M.medio) {                                          // detalle medio: menos caras y la mitad de los anillos; las ramitas ya no se notan
    let g = 0; for (const p of pts) g = Math.max(g, p.r); if (g < 0.02 || (pts.length === 2 && g < 0.06)) return;
    lados = Math.max(3, Math.round(lados * 0.55)); if (pts.length > 3) pts = pts.filter((p, k) => !(k % 2) || k === pts.length - 1);
  }
  if (M.nivel === 1 && M.capa) for (let k = 1; k < pts.length; k++) {        // ramas casi acostadas y del grueso de una pata: ahí se paran las aves (posaderos)
    const a = pts[k - 1], b = pts[k], dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, l = Math.hypot(dx, dz), g = (a.r + b.r) / 2; if (l < 0.18 || Math.abs(dy) > l * 0.55 || g < 0.008 || g > 0.13) continue;
    (M.ramas ||= []).push((a.x + b.x) / 2, (a.y + b.y) / 2 + g, (a.z + b.z) / 2, g, Math.atan2(dx, dz), ((a.w || 0) + (b.w || 0)) / 2);
  }
  const filas = [], me = METROS[M.nombre] || [1, 1], rm = pts[Math.min(1, pts.length - 1)].r, rep = Math.max(1, Math.round(6.283 * rm / me[0]));
  let largo = 0;
  for (let k = 0; k < pts.length; k++) {
    const p = pts[k], a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)];
    if (k) largo += Math.hypot(p.x - a.x, p.y - a.y, p.z - a.z);
    let tx = b.x - a.x, ty = b.y - a.y, tz = b.z - a.z; const tl = Math.hypot(tx, ty, tz) || 1; tx /= tl; ty /= tl; tz /= tl;
    // marco: N1 = T × ref, N2 = T × N1
    let rx = 0, ry = 0, rz = 1; if (Math.abs(tz) > 0.9) { rx = 1; rz = 0; }
    let ax = ty * rz - tz * ry, ay = tz * rx - tx * rz, az = tx * ry - ty * rx; const al = Math.hypot(ax, ay, az) || 1; ax /= al; ay /= al; az /= al;
    const bx = ty * az - tz * ay, by = tz * ax - tx * az, bz = tx * ay - ty * ax;
    const fila = [], x2 = largo / vm % 2, vv = x2 > 1 ? 2 - x2 : x2;
    for (let s = 0; s <= lados; s++) {
      const an = s / lados * 6.2832, ca = Math.cos(an), sa = Math.sin(an), nx = ax * ca + bx * sa, ny = ay * ca + by * sa, nz = az * ca + bz * sa;
      const R = p.r * (p.l ? 1 + p.l * Math.pow(0.5 + 0.5 * Math.cos(an * costillas + fase), 2) : 1);
      fila.push(M.vert(p.x + nx * R, p.y + ny * R, p.z + nz * R, nx, ny + 0.1 + (p.l || 0) * 0.5, nz, s / lados, vv, p.c ?? col, p.w || 0, s / lados * rep, -largo / me[1]));
    }
    filas.push(fila);
  }
  for (let k = 0; k < filas.length - 1; k++) for (let s = 0; s < lados; s++) M.cuad(filas[k][s], filas[k + 1][s], filas[k + 1][s + 1], filas[k][s + 1]);
}

/**
 * Hoja en tira que se arquea: nace en (x, y, z) con rumbo y elevación, y va cayendo. `quilla` > 0 pliega las
 * alas hacia arriba (V), < 0 las deja colgar. `plano`: sin vértice central (versión barata). `faldon`: la mitad de
 * afuera de cada ala cae ese ángulo de más (folíolos de palma). `tuerce`: gira la hoja sobre su eje hacia la punta.
 */
export function hoja(M, o) {
  if (M.minima) { if (o.largo < 1.2 || M.cta++ % 3) return; o = { ...o, segs: 1, ancho: o.ancho * 2.1, largo: o.largo * 0.94 }; }
  if (M.medio) o = { ...o, segs: Math.max(1, Math.ceil((o.segs ?? 4) / 2)), plano: true, faldon: 0, ancho: o.ancho * 1.08, rd: null, mudo: o.ancho < 0.013 && o.largo < 1.2 };      // `mudo`: tallito que a esa distancia no se ve
  const { x, y, z, rumbo, elev, largo, ancho, segs = 4, caida = 1, quilla = 0, col = 1, colPunta = null, viento = 1, vientoBase = 0, plano = false, rd = null, perfil = null, u0 = 0, u1 = 1, faldon = 0, tuerce = 0, ladeo = 0, mudo = false } = o;
  const cr = Math.cos(rumbo), sr = Math.sin(rumbo);
  let d = 0, h = 0, e = elev, ant = null;
  for (let k = 0; k <= segs; k++) {
    const s = k / segs, w = ancho * (perfil ? perfil(s) : 1), ce = Math.cos(e), se = Math.sin(e), tw = ladeo + tuerce * s * s, ct = Math.cos(tw), st = Math.sin(tw);
    const px = x + cr * d, py = y + h, pz = z + sr * d;
    let nx = -se * cr, ny = ce, nz = -se * sr, lx = -sr, ly = 0, lz = cr;
    if (tw) { const ax = lx * ct + nx * st, ay = ny * st, az = lz * ct + nz * st; nx = nx * ct - lx * st; ny = ny * ct; nz = nz * ct - lz * st; lx = ax; ly = ay; lz = az; }
    const c = colPunta ? mez(col, colPunta, s) : col, wv = vientoBase + viento * s * s, uu = u0 + (u1 - u0) * s;
    /** Punto del ala `lado` (±1) a la fracción f del ancho, con la quilla q acumulada. */
    const ala = (lado, f, q, ox, on, F = 1) => { const cq = Math.cos(q), sq = Math.sin(q), a = ox + cq * w * f, b = on + sq * w * f; return [a, b, M.vert(px + lx * a * lado + nx * b, py + ly * a * lado + ny * b, pz + lz * a * lado + nz * b, nx * cq - lx * sq * lado, ny * cq - ly * sq * lado + 0.12, nz * cq - lz * sq * lado, uu, 0.5 - 0.5 * lado * F, c, wv)]; };
    let fila;
    if (faldon) { const A = ala(1, 0.5, quilla, 0, 0, 0.5), B = ala(-1, 0.5, quilla, 0, 0, 0.5); fila = [ala(1, 0.5, quilla - faldon, A[0], A[1])[2], A[2], M.vert(px, py, pz, nx, ny + 0.12, nz, uu, 0.5, c, wv), B[2], ala(-1, 0.5, quilla - faldon, B[0], B[1])[2]]; }
    else { const a = ala(1, 1, quilla, 0, 0)[2], b = ala(-1, 1, quilla, 0, 0)[2]; fila = plano ? [a, b] : [a, M.vert(px, py, pz, nx, ny + 0.12, nz, uu, 0.5, c, wv), b]; }
    if (ant && !mudo) for (let q = 0; q < fila.length - 1; q++) M.cuad(ant[q], fila[q], fila[q + 1], ant[q + 1]);
    ant = fila;
    const paso = largo / segs;
    d += ce * paso; h += se * paso;
    e -= caida / segs * (0.5 + s * 1.2) * (rd ? 0.85 + rd() * 0.3 : 1);
  }
  return { x: x + cr * d, y: y + h, z: z + sr * d, e };
}

const _N = new THREE.Vector3(), _U = new THREE.Vector3(), _V = new THREE.Vector3(), _Y = new THREE.Vector3(0, 1, 0), _X = new THREE.Vector3(1, 0, 0);
/** Tarjeta de follaje centrada en (px, py, pz), perpendicular a (nx, ny, nz); la normal de luz sale del centro `cn` (copa redonda). */
export function tarjeta(M, px, py, pz, nx, ny, nz, tam, giro, col, viento, cn) {
  if (!M.toca()) return; if (M.medio) tam *= M.crece; else if (M.minima) tam *= 1.34;
  _N.set(nx, ny, nz).normalize();
  _U.crossVectors(_N, Math.abs(_N.y) > 0.92 ? _X : _Y).normalize(); _V.crossVectors(_N, _U);
  const cg = Math.cos(giro) * tam, sg = Math.sin(giro) * tam;
  const ux = _U.x * cg + _V.x * sg, uy = _U.y * cg + _V.y * sg, uz = _U.z * cg + _V.z * sg, vx = _V.x * cg - _U.x * sg, vy = _V.y * cg - _U.y * sg, vz = _V.z * cg - _U.z * sg;
  const q = [[-1, -1, 0, 0], [1, -1, 1, 0], [1, 1, 1, 1], [-1, 1, 0, 1]].map(([a, b, tu, tv]) => {
    const x = px + ux * a + vx * b, y = py + uy * a + vy * b, z = pz + uz * a + vz * b;
    return M.vert(x, y, z, x - cn[0] + _N.x * tam * 0.4, y - cn[1] + _N.y * tam * 0.4, z - cn[2] + _N.z * tam * 0.4, tu, tv, col, viento);
  });
  M.cuad(q[0], q[1], q[2], q[3]);
}

/**
 * Rama: tarjeta que NACE en (x, y, z) y crece `tam` metros hacia d, girada sobre su eje y vencida por su peso. Adentro de
 * la copa va en penumbra (`hondo`) y se aclara hacia la punta.
 */
export function rama(M, x, y, z, dx, dy, dz, tam, giro, col, viento, cn, { hondo = 0.55, vence = 0.16, segs = 2, ancho = 1 } = {}) {
  if (!M.toca()) return; if (M.medio || M.minima) { const l = Math.hypot(dx, dy, dz) || 1, e = tam * 0.2 / l; x -= dx * e; y -= dy * e; z -= dz * e; tam *= M.medio ? M.crece : 1.42; segs = vence > 0.2 && M.medio ? 2 : 1; }
  _N.set(dx, dy, dz).normalize(); const D = [_N.x, _N.y, _N.z];
  _U.crossVectors(_N, Math.abs(_N.y) > 0.96 ? _X : _Y).normalize(); _V.crossVectors(_U, _N);            // U: lado · V: arriba
  const c = Math.cos(giro), s = Math.sin(giro), lx = _U.x * c + _V.x * s, ly = _U.y * c + _V.y * s, lz = _U.z * c + _V.z * s, nx = _V.x * c - _U.x * s, ny = _V.y * c - _U.y * s, nz = _V.z * c - _U.z * s, w = tam * 0.5 * ancho;
  let ant = null;
  for (let k = 0; k <= segs; k++) {
    const t = k / segs, a = t * tam, b = -vence * tam * t * t, px = x + D[0] * a, py = y + D[1] * a + b, pz = z + D[2] * a, q = por(terna(col), hondo + (1 - hondo) * Math.min(1, t * 1.3)), wv = viento * (0.35 + 0.65 * t);
    const f = l => { const X = px + lx * w * l, Y = py + ly * w * l, Z = pz + lz * w * l; return M.vert(X, Y, Z, (X - cn[0]) + nx * tam * 0.45 + D[0] * tam * 0.2, (Y - cn[1]) + ny * tam * 0.45, (Z - cn[2]) + nz * tam * 0.45 + D[2] * tam * 0.2, t, 0.5 + 0.5 * l, q, wv); };
    const fila = [f(-1), f(1)];
    if (ant) M.cuad(ant[0], fila[0], fila[1], ant[1]);
    ant = fila;
  }
}

/** Penacho de follaje: ramas que salen del centro de un elipsoide hacia su orilla; las de adentro y de abajo, más oscuras. */
export function penacho(M, rd, o) {
  const { cx, cy, cz, rx, ry, rz = rx, n, tam, hojas, col = [1, 1, 1], cn, flor = null, viento = 0.3, bajo = -0.35, brote = null, segs = 2, hondo = 0.5, lleno = 0.66 } = o;
  for (let i = 0; i < n; i++) {
    const uy = Math.min(1, bajo + (i + rd()) / n * (1.12 - bajo)), a = i * 2.39996 + rd() * 0.9, q = Math.sqrt(Math.max(0, 1 - uy * uy)), dx = Math.cos(a) * q, dz = Math.sin(a) * q;
    const k = lleno + (1.06 - lleno) * Math.sqrt(rd());
    const px = cx + dx * rx * k, py = cy + uy * ry * k, pz = cz + dz * rz * k;                    // hasta aquí llega la punta
    const luz = (0.62 + 0.38 * Math.min(1, k * k)) * (0.70 + 0.30 * Math.max(0, uy * 0.6 + 0.4)) * (0.86 + rd() * 0.28);
    const esFlor = flor && (flor.todo ? uy > -0.75 : k > 0.72 && uy > -0.25) && rd() < flor.frac;
    let c = esFlor ? por(flor.col, 0.72 + 0.4 * luz) : por(col, luz);
    if (!esFlor) { const v = rd() - 0.5; c = [c[0] * (1 + v * 0.22), c[1], c[2] * (1 - v * 0.3)]; }  // unas ramas más tiernas que otras
    if (!esFlor && brote && rd() < brote.frac) c = [c[0] * brote.col[0], c[1] * brote.col[1], c[2] * brote.col[2]];
    const tile = esFlor ? flor.tile || 'florMasa' : hojas; M.tile(tile);
    if (tile === 'florMasa') { const s = tam * (0.75 + rd() * 0.4) * (flor.tam || 0.9), f = 1.05; tarjeta(M, cx + (px - cx) * f, cy + (py - cy) * f, cz + (pz - cz) * f, dx + (rd() - 0.5) * 0.9, uy + 0.35 + (rd() - 0.5) * 0.9, dz + (rd() - 0.5) * 0.9, s, rd() * 6.2832, c, viento * (0.6 + 0.6 * Math.max(0, uy)), cn); continue; }
    const s = Math.min(tam * 2.05 * (0.82 + rd() * 0.36), Math.max(rx, ry, rz) * 1.7) * (esFlor ? (flor.tam || 1) : 1);
    let ex = dx * rx + (rd() - 0.5) * rx * 0.75, ey = uy * ry * 0.75 + (rd() - 0.35) * ry * 0.5, ez = dz * rz + (rd() - 0.5) * rz * 0.75; const el = Math.hypot(ex, ey, ez) || 1; ex /= el; ey /= el; ez /= el;
    rama(M, px - ex * s * 0.92, py - ey * s * 0.92 + s * 0.12, pz - ez * s * 0.92, ex, ey, ez, s, (rd() + rd() - 1) * (esFlor ? 3 : 1.25), c, viento * (0.6 + 0.6 * Math.max(0, uy)), cn, { segs, hondo });
  }
}

/** Fruto: elipsoide de `la` gajos y `an` anillos. `col` puede ser un color o una función de la altura relativa (−1 abajo … 1 arriba). */
export function esfera(M, x, y, z, rx, ry, rz, col, viento = 0, pera = 0, la = 6, an = 3, tile = 'liso') {
  if (M.minima) return; if (M.medio) { if (rx < 0.055 && !M.toca()) return; la = Math.min(la, 5); an = 2; }
  M.tile(tile);
  const filas = [];
  for (let i = 0; i <= an; i++) {
    const f = i / an * Math.PI, b = Math.cos(f), q = Math.sin(f), e = 1 - pera * Math.max(0, b), c = typeof col === 'function' ? col(b) : col, fila = [];
    if (i === 0 || i === an) fila.push(M.vert(x, y + b * ry, z, 0, b, 0, 0.5, 0.5, c, viento));
    else for (let s = 0; s < la; s++) { const a = (s + i * 0.5) / la * 6.2832, ca = Math.cos(a) * q, sa = Math.sin(a) * q; fila.push(M.vert(x + ca * rx * e, y + b * ry, z + sa * rz * e, ca, b, sa, 0.5, 0.5, c, viento)); }
    filas.push(fila);
  }
  for (let i = 0; i < an; i++) for (let s = 0; s < la; s++) {
    const A = filas[i], B = filas[i + 1], n = (s + 1) % la;
    if (A.length === 1) M.tri(A[0], B[n], B[s]); else if (B.length === 1) M.tri(A[s], A[n], B[0]); else { M.cuad(A[s], A[n], B[n], B[s]); }
  }
}

/** Flor con forma: `np` pétalos en copa alrededor del eje D, y estambre opcional. */
export function flor(M, x, y, z, dx, dy, dz, R, col, colBase, apertura = 0.55, np = 5, estambre = null, viento = 0.3, anchoP = 0.5, tile = 'petalo') {
  if (M.minima) return; if (M.medio) { const n = M.nombre; tarjeta(M.tile('florChica'), x + dx * R * 0.3, y + dy * R * 0.3, z + dz * R * 0.3, dx, dy, dz, R * 0.8, 0, col, viento, [x - dx, y - dy, z - dz]); M.tile(n); return; }
  _N.set(dx, dy, dz).normalize();
  _U.crossVectors(_N, Math.abs(_N.y) > 0.92 ? _X : _Y).normalize(); _V.crossVectors(_N, _U);
  const ca = Math.cos(apertura), sa = Math.sin(apertura);
  M.tile(tile);
  for (let i = 0; i < np; i++) {
    const a = i / np * 6.2832, c = Math.cos(a), s = Math.sin(a);
    const rx = _U.x * c + _V.x * s, ry = _U.y * c + _V.y * s, rz = _U.z * c + _V.z * s, tx = -_U.x * s + _V.x * c, ty = -_U.y * s + _V.y * c, tz = -_U.z * s + _V.z * c;
    const ex = (rx * ca + _N.x * sa) * R, ey = (ry * ca + _N.y * sa) * R, ez = (rz * ca + _N.z * sa) * R, w = R * anchoP, w0 = w * 0.8;
    const nx = _N.x * ca - rx * sa + _N.x * 0.6, ny = _N.y * ca - ry * sa + _N.y * 0.6, nz = _N.z * ca - rz * sa + _N.z * 0.6;
    const v0 = M.vert(x - tx * w0, y - ty * w0, z - tz * w0, nx, ny, nz, 0.02, 0, colBase, viento), v1 = M.vert(x + tx * w0, y + ty * w0, z + tz * w0, nx, ny, nz, 0.02, 1, colBase, viento);
    const v2 = M.vert(x + ex + tx * w, y + ey + ty * w, z + ez + tz * w, nx, ny, nz, 1, 1, col, viento), v3 = M.vert(x + ex - tx * w, y + ey - ty * w, z + ez - tz * w, nx, ny, nz, 1, 0, col, viento);
    M.cuad(v0, v1, v2, v3);
  }
  if (estambre) {
    M.tile('liso');
    const L = R * 0.95, w = R * 0.07;
    const a = M.vert(x - _U.x * w, y - _U.y * w, z - _U.z * w, _V.x, _V.y, _V.z, 0.2, 0.2, colBase, viento), b = M.vert(x + _U.x * w, y + _U.y * w, z + _U.z * w, _V.x, _V.y, _V.z, 0.8, 0.2, colBase, viento);
    const c = M.vert(x + _N.x * L + _U.x * w * 1.6, y + _N.y * L + _U.y * w * 1.6, z + _N.z * L + _U.z * w * 1.6, _V.x, _V.y, _V.z, 0.8, 0.8, estambre, viento), d = M.vert(x + _N.x * L - _U.x * w * 1.6, y + _N.y * L - _U.y * w * 1.6, z + _N.z * L - _U.z * w * 1.6, _V.x, _V.y, _V.z, 0.2, 0.8, estambre, viento);
    M.cuad(a, b, c, d);
  }
}

/** Tarjeta vertical que cuelga de (x, y, z): racimos de dátiles, lianas. */
export function colgante(M, x, y, z, rumbo, ancho, alto, col, viento) {
  if (M.minima) return;
  const cx = Math.cos(rumbo) * ancho / 2, cz = Math.sin(rumbo) * ancho / 2, nx = -Math.sin(rumbo), nz = Math.cos(rumbo);
  const a = M.vert(x - cx, y, z - cz, nx, 0.6, nz, 0, 0, col, viento * 0.3), b = M.vert(x + cx, y, z + cz, nx, 0.6, nz, 1, 0, col, viento * 0.3);
  const c = M.vert(x + cx, y - alto, z + cz, nx, 0.6, nz, 1, 1, col, viento), d = M.vert(x - cx, y - alto, z - cz, nx, 0.6, nz, 0, 1, col, viento);
  M.cuad(a, b, c, d);
}

const FLORES = ['petalo', 'petaloLargo', 'florBugan', 'florMasa', 'florChica', 'vinca', 'gazania', 'ursinia', 'plumeria', 'orquidea', 'racimoOro', 'umbela', 'espata'], HOJAS = ['ramaAncha', 'ramaGrande', 'ramaChica', 'ramaArbusto', 'ramaCroton', 'ramaUva', 'ramaMangle', 'ramaAlmendro', 'ramaCafe', 'platano', 'orejaB', 'calatea', 'anturioB', 'monstera', 'monsteraD', 'hojaClara'];
/**
 * Dónde se puede parar un animal en esta planta, sacado de su propia malla: { flores, hojas: [x, y, z, nx, ny, nz, viento]…, ramas: [x, y, z, grueso, rumbo, viento]… }
 * en las medidas de la planta. Se lee antes de mandarla a la gráfica (flora.js) y lo usa la fauna: la mariposa se posa en la flor que se ve, no junto a ella.
 */
export function posaderos(M, max = 28) {
  const sal = { flores: [], hojas: [], ramas: M.ramas || [] }, cuadros = (nombres, de, lista, dentro) => {
    const T = nombres.map(n => TILES[n]).filter(Boolean), vistos = new Set();
    for (let k = 0; k + 5 < M.i.length; k += 3) {
      const [a, b, c] = [M.i[k], M.i[k + 1], M.i[k + 2]], d = M.i[k + 3] === a && M.i[k + 4] === c ? M.i[k + 5] : -1; if (d < 0) continue; k += 3;
      const u = (M.u[a * 2] + M.u[c * 2]) / 2, v = (M.u[a * 2 + 1] + M.u[c * 2 + 1]) / 2, t = T.findIndex(q => u >= q[0] - 1e-3 && u <= q[0] + q[2] + 1e-3 && v >= q[1] - 1e-3 && v <= q[1] + q[3] + 1e-3); if (t < 0) continue;
      const petalo = de && t < 2, P = i => [M.p[i * 3], M.p[i * 3 + 1], M.p[i * 3 + 2]], A = P(a), B = P(b), C = P(c), E = P(d), pt = petalo ? [0, 1, 2].map(j => (A[j] + B[j]) / 2 * 0.8 + (C[j] + E[j]) / 2 * 0.2) : [0, 1, 2].map(j => (A[j] + B[j] + C[j] + E[j]) / 4);
      let nx, ny, nz; if (petalo) [nx, ny, nz] = [M.n[a * 3], M.n[a * 3 + 1], M.n[a * 3 + 2]];
      else { const x = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], y = [E[0] - A[0], E[1] - A[1], E[2] - A[2]]; nx = x[1] * y[2] - x[2] * y[1]; ny = x[2] * y[0] - x[0] * y[2]; nz = x[0] * y[1] - x[1] * y[0]; const l = Math.hypot(nx, ny, nz) || 1, s = nx * M.n[a * 3] + ny * M.n[a * 3 + 1] + nz * M.n[a * 3 + 2] < 0 ? -1 : 1; nx *= s / l; ny *= s / l; nz *= s / l; }
      if (!dentro(pt, ny)) continue; const g = de ? 14 : 5, q = Math.round(pt[0] * g) + ',' + Math.round(pt[1] * g) + ',' + Math.round(pt[2] * g); if (vistos.has(q)) continue; vistos.add(q);      // cinco pétalos son una sola flor
      lista.push([...pt, nx, ny, nz, (M.v[a] + M.v[c]) / 2]);
    }
    const paso = Math.max(1, lista.length / max), corta = []; for (let k = 0; k < lista.length; k += paso) corta.push(...lista[Math.floor(k)]); return new Float32Array(corta);
  };
  sal.flores = cuadros(FLORES, true, [], (p, ny) => ny > -0.35); sal.hojas = cuadros(HOJAS, false, [], (p, ny) => ny > 0.45 && p[1] < 3.2 && p[1] > 0.15); return sal;
}
