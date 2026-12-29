// RLR · Isla La Encantada — Ricardo López Reyero
// La traza del paso inundado: por dónde va, qué tan ancho es, qué hay en cada tramo y dónde hay aire. Es pura matemática (sin three.js ni
// red), así que la usan igual el obrero que esculpe la roca (fondo_obrero.js) y el mundo, que con ella sabe dónde hay agua y dónde piedra
// sin esperar a que la malla exista (capa_buceo.js).
//   campo(x, y, z)   distancia con signo: negativo = agua o aire, positivo = roca. Coordenadas de escena (x = e, y = h, z = −n).
// Para mover o rediseñar el recorrido: sólo PUNTOS, SALAS y lo que sigue. La ruta siempre avanza de sur a norte (n crece): de eso depende
// que buscar «el tramo de junto» sea inmediato. Comprobación:  node herramientas/pruebas/buceo.cjs

// ── Ruido (el mismo de las demás rocas de la isla: así las piedras se tocan sin que se note) ─────────────────────────────────────────
export function azarDe(semilla) {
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
export function vn(x, y, z) {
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
const ruido = (x, y, z) => 0.60 * vn(x * 0.085, y * 0.06, z * 0.085) + 0.30 * vn(x * 0.21 + 17.3, y * 0.15 + 5.1, z * 0.21 + 9.7) + 0.13 * vn(x * 0.5 + 31.7, y * 0.42 + 11.3, z * 0.5 + 3.9);
export const ruidoPiso = (x, z) => 0.30 * vn(x * 0.16, 7.7, z * 0.16) + 0.10 * vn(x * 0.47, 3.3, z * 0.47);
export const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };
export const smax = (a, b, k) => -smin(-a, -b, k);
export const fija = (x, a, b) => x < a ? a : x > b ? b : x;
export const suave = (a, b, x) => { const t = fija((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

// ── Los tramos ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
// agua: color de la lejanía (lineal) · turbia: qué tan rápido se pierde la vista · tinte: color de la piedra · luz: claridad mínima
// rug: qué tan arrugada es la roca · piso: a qué fracción del medio alto queda la arena · dec: qué se le siembra (lo lee fondo_obrero.js)
export const TRAMOS = [
  { id: 'garganta',  agua: [0.012, 0.150, 0.235], turbia: 0.030, tinte: [0.78, 0.84, 0.86], luz: [0.050, 0.120, 0.150], rug: 1.9, piso: 0.62 },
  { id: 'barco',     agua: [0.008, 0.085, 0.135], turbia: 0.026, tinte: [0.80, 0.82, 0.78], luz: [0.030, 0.075, 0.090], rug: 2.0, piso: 0.55 },
  { id: 'columnas',  agua: [0.010, 0.090, 0.110], turbia: 0.025, tinte: [1.02, 0.94, 0.80], luz: [0.045, 0.080, 0.080], rug: 1.6, piso: 0.70 },
  { id: 'haces',     agua: [0.016, 0.170, 0.200], turbia: 0.022, tinte: [0.90, 0.90, 0.84], luz: [0.050, 0.110, 0.120], rug: 2.1, piso: 0.66 },
  { id: 'raices',    agua: [0.014, 0.075, 0.058], turbia: 0.030, tinte: [0.86, 0.80, 0.66], luz: [0.042, 0.075, 0.055], rug: 1.5, piso: 0.72 },
  { id: 'cristales', agua: [0.016, 0.070, 0.125], turbia: 0.022, tinte: [0.86, 0.84, 0.92], luz: [0.050, 0.075, 0.115], rug: 1.8, piso: 0.68 },
  { id: 'gruta',     agua: [0.006, 0.110, 0.140], turbia: 0.026, tinte: [1.00, 0.94, 0.84], luz: [0.050, 0.075, 0.080], rug: 1.6, piso: 0.75 },
  { id: 'viva',      agua: [0.002, 0.020, 0.040], turbia: 0.028, tinte: [0.56, 0.62, 0.72], luz: [0.012, 0.030, 0.046], rug: 1.6, piso: 0.70 },
  { id: 'brasa',     agua: [0.050, 0.022, 0.020], turbia: 0.026, tinte: [0.40, 0.36, 0.38], luz: [0.060, 0.030, 0.026], rug: 1.9, piso: 0.66 },
  { id: 'nacar',     agua: [0.030, 0.095, 0.110], turbia: 0.022, tinte: [1.20, 1.12, 1.00], luz: [0.070, 0.085, 0.085], rug: 1.4, piso: 0.70 },
  { id: 'bruma',     agua: [0.026, 0.070, 0.090], turbia: 0.030, tinte: [0.74, 0.78, 0.76], luz: [0.040, 0.065, 0.075], rug: 1.6, piso: 0.74 },
  { id: 'canon',     agua: [0.010, 0.140, 0.215], turbia: 0.026, tinte: [0.80, 0.84, 0.84], luz: [0.045, 0.100, 0.125], rug: 1.7, piso: 0.72 },
];
const T = Object.fromEntries(TRAMOS.map((t, i) => [t.id, i]));

// ── La ruta: [e, n, h del eje, medio ancho, medio alto, tramo] ──────────────────────────────────────────────────────────────────────
const PUNTOS = [
  [-196, -1752, -14.6, 3.0, 2.5, 'garganta'], [-192, -1737, -15.4, 3.0, 2.6, 'garganta'], [-186, -1719, -18.0, 3.4, 3.2, 'garganta'],
  [-172, -1697, -21.5, 4.4, 4.4, 'garganta'], [-152, -1664, -24.5, 5.0, 5.4, 'garganta'],
  [-131, -1632, -25.0, 9.5, 7.0, 'barco'], [-110, -1598, -25.5, 16.5, 10.0, 'barco'], [-86, -1562, -25.0, 10.5, 7.5, 'barco'], [-67, -1534, -24.0, 4.4, 4.0, 'barco'],
  [-51, -1504, -22.5, 8.0, 6.6, 'columnas'], [-42, -1460, -21.5, 11.5, 7.6, 'columnas'], [-58, -1414, -21.5, 11.0, 7.4, 'columnas'], [-50, -1370, -22.5, 8.0, 6.0, 'columnas'],
  [-31, -1333, -25.5, 4.2, 4.0, 'columnas'],
  [-14, -1290, -24.0, 9.0, 8.0, 'haces'], [-8, -1236, -23.0, 14.5, 11.5, 'haces'], [-3, -1180, -23.0, 13.5, 12.0, 'haces'], [-15, -1130, -24.0, 9.0, 8.0, 'haces'],
  [-31, -1094, -26.5, 4.2, 3.8, 'haces'],
  [-31, -1050, -23.5, 9.5, 8.4, 'raices'], [-13, -1000, -22.5, 11.5, 9.4, 'raices'], [-21, -950, -22.5, 11.0, 9.0, 'raices'], [-3, -902, -23.5, 8.0, 7.0, 'raices'],
  [13, -868, -26.5, 4.2, 3.8, 'raices'],
  [17, -830, -25.5, 9.0, 7.6, 'cristales'], [5, -785, -26.5, 16.0, 12.0, 'cristales'], [15, -735, -26.5, 14.5, 11.5, 'cristales'], [30, -692, -25.0, 7.0, 6.4, 'cristales'],
  [36, -656, -21.0, 4.0, 3.8, 'cristales'],
  [33, -618, -13.5, 4.4, 4.2, 'gruta'], [29, -580, -8.5, 7.5, 5.6, 'gruta'], [23, -545, -7.0, 10.0, 6.2, 'gruta'], [17, -512, -7.6, 8.5, 5.6, 'gruta'], [19, -482, -11.0, 5.0, 4.6, 'gruta'],
  [26, -452, -18.0, 4.2, 4.0, 'gruta'],
  [32, -420, -22.0, 8.0, 6.4, 'viva'], [45, -368, -23.0, 10.5, 7.4, 'viva'], [31, -308, -24.0, 9.5, 8.0, 'viva'], [48, -250, -24.0, 11.0, 7.4, 'viva'], [66, -196, -23.5, 8.0, 6.0, 'viva'],
  [80, -156, -25.5, 4.2, 4.0, 'viva'],
  [91, -110, -24.5, 8.5, 7.4, 'brasa'], [104, -50, -25.0, 11.0, 8.4, 'brasa'], [95, 12, -25.5, 9.0, 9.0, 'brasa'], [111, 82, -26.0, 13.0, 10.0, 'brasa'], [121, 150, -26.0, 19.0, 13.0, 'brasa'],
  [115, 225, -26.0, 13.0, 9.0, 'brasa'], [93, 298, -25.0, 9.0, 8.4, 'brasa'], [70, 368, -24.5, 9.5, 7.4, 'brasa'], [50, 430, -24.0, 7.0, 6.0, 'brasa'],
  [31, 474, -23.0, 4.2, 4.0, 'brasa'],
  [16, 520, -20.0, 8.0, 7.0, 'nacar'], [2, 570, -17.0, 12.0, 9.4, 'nacar'], [-14, 632, -18.5, 10.0, 8.0, 'nacar'], [-30, 690, -20.5, 8.0, 7.4, 'nacar'], [-45, 745, -21.5, 9.5, 7.4, 'nacar'], [-61, 796, -22.5, 7.0, 6.0, 'nacar'],
  [-77, 832, -25.0, 4.2, 3.8, 'nacar'],
  [-92, 876, -23.5, 8.5, 6.6, 'bruma'], [-111, 936, -23.0, 11.5, 7.6, 'bruma'], [-97, 1002, -22.0, 12.5, 8.4, 'bruma'], [-116, 1070, -22.5, 12.0, 8.4, 'bruma'], [-141, 1140, -22.5, 11.5, 7.4, 'bruma'], [-151, 1210, -23.5, 9.0, 7.0, 'bruma'],
  [-164, 1256, -25.5, 4.4, 4.0, 'bruma'],
  [-179, 1302, -22.5, 7.0, 7.4, 'canon'], [-197, 1362, -21.5, 9.5, 9.4, 'canon'], [-207, 1432, -21.5, 6.4, 10.0, 'canon'], [-229, 1502, -21.5, 9.5, 9.4, 'canon'], [-237, 1572, -21.5, 7.4, 9.4, 'canon'],
  [-250, 1640, -21.0, 11.0, 8.4, 'canon'], [-256, 1700, -21.0, 8.0, 7.0, 'canon'], [-259, 1748, -21.5, 4.6, 4.4, 'garganta'], [-263, 1784, -21.4, 3.8, 3.6, 'garganta'],
  [-271, 1805, -18.4, 3.3, 3.1, 'garganta'], [-283, 1820, -14.8, 3.0, 2.6, 'garganta'], [-296, 1829, -13.8, 3.0, 2.5, 'garganta'],
];

// Dónde hay aire: { x, z, r, nivel, ... }. `y1`: hasta dónde sube la bóveda. En la gruta el agua está al nivel del mar.
export const GRUTA = { x: 30, z: 533, r: 27, nivel: 0 };
export const CAMARAS = [
  { x: 2, z: -570, r: 13, nivel: -9.6 },          // la campana de nácar
  { x: 121, z: -150, r: 14, nivel: -13.4 },       // la cúpula de brasa
  { x: -97, z: -1002, r: 9, nivel: -13.2 },       // la nube quieta
];
// Bóvedas que se suman a la ruta: [x, y, z, rx, ry, rz, rugosidad]
const SALAS = [
  [28, 1.4, 535, 18, 6.8, 20, 1.5],               // la gruta de en medio
  [42, 2.8, 520, 8.5, 5.0, 8.5, 1.0],             // …y su playa
  [2, -12.2, -570, 10.5, 7.2, 11, 1.2],
  [121, -15.5, -150, 15, 9.6, 15, 1.6],
  [-97, -15.0, -1002, 9, 5.6, 9, 1.1],
];
// La escalera de roca: del agua a la playa de arriba. Cada par es un trecho con su piso.
export const ESCALERA = [[42, 512.5, 1.3], [50, 513.5, 4.5], [57.5, 519.5, 7.9], [61, 529, 11.7], [59, 538.5, 15.4], [53.5, 545.5, 18.9], [48.6, 547.6, 21.6], [44, 548.6, 22.15], [38, 549.5, 22.15]];
export const PUERTA = 47.2;                       // al poniente de esta x, a la altura de arriba, manda la cueva de al lado
const RADIO_ESC = 2.15;

/** Dónde abren al mar, con su montículo de piedra: elipsoides [dx, dy, dz, rx, ry, rz] desde (x, y, z). */
export const BOCAS = [
  { id: 's', x: -193, z: 1741, r: 15.5, cerros: [[0, 0.5, -5, 11, 6.6, 9], [-10, -2, 4, 6, 6.4, 6.5], [8.8, -1.5, 3, 5.4, 7, 6], [3, -4.5, 13.4, 3.6, 3.4, 3.0], [-14, -4, -6, 5, 4, 6]] },
  { id: 'n', x: -281, z: -1819, r: 15.5, cerros: [[5, 0.5, 2.4, 9.5, 6.8, 10.5], [-3, -1.6, 9.8, 6.4, 6.6, 5.4], [-4.6, -1.2, -9.4, 6, 7.2, 5.6], [-14.4, -4.2, 1.2, 3.0, 3.4, 3.6], [6, -3.5, -14, 6, 4.4, 5]] },
];

// ── La ruta hecha curva: un punto cada PASO metros ──────────────────────────────────────────────────────────────────────────────────
const PASO = 3, X = [], Y = [], Z = [], RX = [], RY = [], S = [], TR = [];
{
  const cr = (a, b, c, d, t) => 0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
  let s = 0;
  for (let i = 0; i < PUNTOS.length - 1; i++) {
    const p0 = PUNTOS[Math.max(0, i - 1)], p1 = PUNTOS[i], p2 = PUNTOS[i + 1], p3 = PUNTOS[Math.min(PUNTOS.length - 1, i + 2)];
    const n = Math.max(1, Math.round(Math.hypot(p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]) / PASO));
    for (let k = 0; k < n + (i === PUNTOS.length - 2 ? 1 : 0); k++) {
      const t = k / n, u = t * t * (3 - 2 * t), x = cr(p0[0], p1[0], p2[0], p3[0], t), z = -cr(p0[1], p1[1], p2[1], p3[1], t), y = cr(p0[2], p1[2], p2[2], p3[2], t);
      if (X.length) s += Math.hypot(x - X[X.length - 1], y - Y[Y.length - 1], z - Z[Z.length - 1]);
      X.push(x); Y.push(y); Z.push(z); RX.push(p1[3] + (p2[3] - p1[3]) * u); RY.push(p1[4] + (p2[4] - p1[4]) * u); S.push(s);
      TR.push(T[p1[5]] + (p1[5] === p2[5] ? 0 : u > 0.5 ? T[p2[5]] - T[p1[5]] : 0));
    }
  }
}
export const N = X.length, LARGO = S[N - 1];
export const RUTA = { X, Y, Z, RX, RY, S, TR };
const Z0 = Z[0];                                    // z baja al avanzar hacia el norte
export const Z_SUR = 1768, Z_NORTE = -1846;

/** Índice del punto de la ruta que queda a la altura de `z` (Z siempre va bajando). */
export function indiceDe(z) {
  let a = 0, b = N - 1;
  if (z >= Z0) return 0; if (z <= Z[b]) return b;
  while (b - a > 1) { const m = (a + b) >> 1; if (Z[m] > z) a = m; else b = m; }
  return a;
}
// Para no recorrer toda la ruta en cada consulta: por cada franja de 2 m en z, qué segmentos la pueden tocar
const CUBO = 2, FR0 = [], FR1 = [];
for (let z = Z_NORTE - 40; z <= Z_SUR + 40; z += CUBO) {
  let a = N, b = -1;
  for (let i = Math.max(0, indiceDe(z + 26) - 1); i < N - 1 && Z[i + 1] > z - 28; i++) {
    const r = Math.max(RX[i], RX[i + 1]) + 3.5, hi = Math.max(Z[i], Z[i + 1]) + r, lo = Math.min(Z[i], Z[i + 1]) - r;
    if (z <= hi && z + CUBO >= lo) { a = Math.min(a, i); b = Math.max(b, i); }
  }
  FR0.push(a); FR1.push(b);
}
const franja = z => fija(Math.floor((z - Z_NORTE + 40) / CUBO), 0, FR0.length - 1);

// ── Columnas de roca que se dejan sin excavar: [x, z, y0, y1, radio] ─────────────────────────────────────────────────────────────────
const PILARES = [], porFranja = FR0.map(() => null);
{
  const pon = (i, lado, r, arriba = 3) => {
    const dx = X[i + 1] - X[i], dz = Z[i + 1] - Z[i], l = Math.hypot(dx, dz);
    PILARES.push([X[i] - dz / l * lado, Z[i] + dx / l * lado, Y[i] - RY[i] - 1, Y[i] + RY[i] + arriba, r]);
  };
  for (let i = 4; i < N - 4; i++) {
    const r = azarDe(4100 + i * 17), id = TRAMOS[TR[i]].id;
    if (id === 'columnas' && i % 3 === 0 && RX[i] > 7) { const l = r() < 0.5 ? -1 : 1; pon(i, l * (3.6 + r() * (RX[i] - 5.4)), 0.7 + r() * 0.8); if (r() < 0.55) pon(i, -l * (4 + r() * (RX[i] - 5.6)), 0.55 + r() * 0.6); }
    else if (id === 'canon' && i % 9 === 0 && RX[i] > 7) pon(i, (r() < 0.5 ? -1 : 1) * (4.4 + r() * 2.6), 1.1 + r() * 0.8);
    else if ((id === 'nacar' || id === 'bruma') && i % 8 === 0 && RX[i] > 8.4) pon(i, (r() < 0.5 ? -1 : 1) * (4.4 + r() * (RX[i] - 6.6)), 0.7 + r() * 0.7);
    else if (id === 'brasa' && i % 12 === 0 && RX[i] > 10) pon(i, (r() < 0.5 ? -1 : 1) * (5.6 + r() * (RX[i] - 8)), 1.4 + r() * 1.1);
  }
  PILARES.push([33, 548, -14, 9, 1.5], [38.5, 536, -4, 9, 0.9]);
  for (const p of PILARES) for (let f = franja(p[1] - 6); f <= franja(p[1] + 6); f++) (porFranja[f] ??= []).push(p);
}
export { PILARES };

// ── Campo ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
let altura = () => 1e4;                             // relieve de la isla: se lo da quien lo tenga (en el mundo, datos.js; en el obrero, un recorte)
export function fijaAltura(f) { altura = f; }
export const C = { eje: 0, i: 0, t: 0, piso: 0 };     // lo último que se calculó: distancia al eje, segmento más cercano y su piso

function elipsoide(dx, dy, dz, rx, ry, rz) {
  const a = dx / rx, b = dy / ry, c = dz / rz, k0 = Math.sqrt(a * a + b * b + c * c), a1 = a / rx, b1 = b / ry, c1 = c / rz, k1 = Math.sqrt(a1 * a1 + b1 * b1 + c1 * c1);
  return k1 > 1e-6 ? k0 * (k0 - 1) / k1 : -Math.min(rx, ry, rz);
}

/** Distancia (aproximada) a la roca del paso, sin contar el mar de afuera. `fino` = con el detalle chico de la piedra. */
function hueco(x, y, z, fino) {
  const f = franja(z), a = FR0[f], b = FR1[f];
  if (b < a) { C.eje = 1e3; C.i = z > Z0 ? 0 : N - 2; C.t = 0; C.piso = -1e3; return 1e3; }      // más allá de las bocas
  let mejor = 1e9, d = 1e9, eje = 1e9, qi = a, qt = 0;
  for (let i = a; i <= b; i++) {
    const ux = X[i + 1] - X[i], uy = Y[i + 1] - Y[i], uz = Z[i + 1] - Z[i], px = x - X[i], py = y - Y[i], pz = z - Z[i];
    let t = (px * ux + py * uy + pz * uz) / (ux * ux + uy * uy + uz * uz); t = t < 0 ? 0 : t > 1 ? 1 : t;
    const qx = px - ux * t, qy = py - uy * t, qz = pz - uz * t, rx = RX[i] + (RX[i + 1] - RX[i]) * t, ry = RY[i] + (RY[i + 1] - RY[i]) * t, h2 = qx * qx + qz * qz;
    const k0 = Math.sqrt(h2 / (rx * rx) + qy * qy / (ry * ry));
    if (k0 < mejor) { mejor = k0; qi = i; qt = t; const k1 = Math.sqrt(h2 / (rx * rx * rx * rx) + qy * qy / (ry * ry * ry * ry)); d = k1 > 1e-6 ? k0 * (k0 - 1) / k1 : -Math.min(rx, ry); }
    const e2 = h2 + qy * qy; if (e2 < eje) eje = e2;
  }
  eje = Math.sqrt(eje); C.eje = eje; C.i = qi; C.t = qt;
  const tr = TRAMOS[TR[qi] ?? 0], tr2 = TRAMOS[TR[Math.min(N - 1, qi + 1)] ?? 0], n = ruido(x, y, z), rug = tr.rug + (tr2.rug - tr.rug) * qt, ry = RY[qi] + ((RY[qi + 1] ?? RY[qi]) - RY[qi]) * qt;
  // capas de la piedra: repisas que corren parejas por las paredes
  // …y bloques: aristas donde la piedra se partió (esto sí lo siente quien choca)
  const bloque = (0.24 - Math.abs(vn(x * 0.19 + 40, y * 0.26, z * 0.19))) * 1.5 * (tr.id === 'garganta' ? 1.2 : 1);
  const capas = bloque + (fino ? (Math.abs(vn(x * 0.03 + 9, y * 0.55, z * 0.03)) - 0.28) * 1.0 + vn(x * 0.62 + 3, y * 0.9, z * 0.62) * 0.26 + vn(x * 1.35, y * 1.5, z * 1.35) * 0.12 : 0);
  let g = d + (rug * n + capas) * fija((Math.min(RX[qi], ry) - 1.6) * 0.42, 0.25, 1);
  let piso = Y[qi] + ((Y[qi + 1] ?? Y[qi]) - Y[qi]) * qt - ry * (tr.piso + (tr2.piso - tr.piso) * qt), w = 0, sp = 0;
  const dGruta = z > 505 && z < 560;
  if (dGruta) {                                       // en la gruta el fondo sube a la playa
    const s = Math.hypot(x - 41, z - 517.5), m = Math.max(0, s - 5.2), orilla = 1.25 - m * (0.24 + 0.075 * m);
    piso = smax(piso, orilla, 1.2);
  }
  piso += ruidoPiso(x, z) * (dGruta ? 0.7 : 1.5);
  for (let k = 0; k < SALAS.length; k++) {
    const s = SALAS[k]; if (Math.abs(z - s[2]) > s[5] + 5 || Math.abs(x - s[0]) > s[3] + 6) continue;
    g = smin(g, elipsoide(x - s[0], y - s[1], z - s[2], s[3], s[4], s[5]) + s[6] * n + capas, 2.2);
  }
  // piso de arena (la escalera lleva el suyo)
  g = smax(g, piso - y, 1.0);
  if (z > 505 && z < 556 && x > 36) {
    let de = 1e9, pe = 0;
    for (let k = 0; k < ESCALERA.length - 1; k++) {
      const p = ESCALERA[k], q = ESCALERA[k + 1], ra = RADIO_ESC, ux = q[0] - p[0], uy = q[2] - p[2], uz = q[1] - p[1], px = x - p[0], py = y - p[2] - ra * 0.5, pz = z - p[1];
      let t = (px * ux + py * uy + pz * uz) / (ux * ux + uy * uy + uz * uz); t = t < 0 ? 0 : t > 1 ? 1 : t;
      const s = Math.sqrt((px - ux * t) ** 2 + ((py - uy * t) * 0.86) ** 2 + (pz - uz * t) ** 2) - ra;
      const r = s + (k >= ESCALERA.length - 3 ? 0.5 : 0.75) * n; if (r < de) { de = r; }
      const m = s + 1.5, w1 = 1 / (0.05 + (m > 0 ? m : 0)), w3 = w1 * w1 * w1; w += w3; sp += w3 * (p[2] + uy * t); 
    }
    if (de < 6) { pe = sp / w + ruidoPiso(x, z) * 0.5; g = smin(g, smax(de, pe - y, 0.7), 0.9); if (de < 0.6 && y > 1.2) piso = pe; }
    if (z < 532 && x < 63) {                                // donde la escalera todavía va por el aire de la gruta la carga un lomo de piedra
      let cer = 1e9, alto = 0;
      for (let k = 0; k < 3; k++) { const p = ESCALERA[k], q = ESCALERA[k + 1], ux = q[0] - p[0], uz = q[1] - p[1], t = fija(((x - p[0]) * ux + (z - p[1]) * uz) / (ux * ux + uz * uz), 0, 1), l = Math.hypot(x - p[0] - ux * t, z - p[1] - uz * t); if (l < cer) { cer = l; alto = p[2] + (q[2] - p[2]) * t; } }
      const lado = 1.75 + 0.18 * Math.max(0, alto - y) - cer + 0.35 * n; if (lado > -3) g = smax(g, smin(lado, alto + ruidoPiso(x, z) * 0.35 - 0.1 - y, 0.4), 0.5);
    }
  }
  const P = porFranja[f];
  if (P) for (let k = 0; k < P.length; k++) {
    const p = P[k]; if (y < p[2] - 3 || y > p[3] + 3) continue;
    const dx = x - p[0], dz = z - p[1], q = Math.sqrt(dx * dx + dz * dz); if (q > p[4] * 2.4 + 4) continue;
    const u = 2 * fija((y - p[2]) / (p[3] - p[2]), 0, 1) - 1;
    g = smax(g, -(q - p[4] * (1 + 1.1 * u * u * u * u) + 0.45 * n + 0.10 * Math.sin(y * 2.1 + dx) * (fino ? 1 : 0)), 1.0);
  }
  if (TR[qi] !== T.gruta || z < 500 || z > 565) g = smin(g, eje - 2.15, 0.8);      // pase lo que pase, por el centro siempre se cabe
  C.piso = piso;
  return g;
}

/** Piedra de los montículos de las bocas; 1e9 lejos de ellas. */
function cerro(x, y, z) {
  let m = 1e9;
  for (const b of BOCAS) {
    const dx = x - b.x, dz = z - b.z; if (dx * dx + dz * dz > 34 * 34) continue;
    const y0 = b.y ?? (b.y = altura(b.x, -b.z)), n = ruido(x, y, z);
    for (const c of b.cerros) m = smin(m, elipsoide(dx - c[0], y - y0 - c[1], dz - c[2], c[3], c[4], c[5]) + n * 1.9 + (Math.abs(vn(x * 0.05, y * 0.6, z * 0.05)) - 0.28) * 1.5 + (0.24 - Math.abs(vn(x * 0.21, y * 0.24, z * 0.21))) * 2.2 + vn(x * 0.7, y * 0.8, z * 0.7) * 0.4 + vn(x * 1.4, y * 1.4, z * 1.4) * 0.16, 1.0);
  }
  return m;
}
/** Distancia de la boca más cercana (en planta) menos su radio: < 0 sobre el montículo. */
export function deBoca(x, z) { let m = 1e9; for (const b of BOCAS) m = Math.min(m, Math.hypot(x - b.x, z - b.z) - b.r); return m; }

/** El campo completo: < 0 se puede nadar (o caminar), > 0 es roca. */
export function campo(x, y, z, fino = false) {
  let g = hueco(x, y, z, fino);
  const b = deBoca(x, z);
  if (b < 22) {
    const h = altura(x, -z) - 0.16 * suave(-3.5, 0, b), suelo = (y - h) * 0.94;
    g = smin(g, -smin(suelo, cerro(x, y, z), 1.6), 0.5);
  }
  return g;
}

/** El último trecho de la escalera, solo: la cueva de al lado talla con esto su puerta, así las dos paredes son la misma. */
export function campoPuerta(x, y, z) {
  let de = 1e9, w = 0, sp = 0; const n = ruido(x, y, z);
  for (let k = ESCALERA.length - 4; k < ESCALERA.length - 1; k++) {
    const p = ESCALERA[k], q = ESCALERA[k + 1], ux = q[0] - p[0], uy = q[2] - p[2], uz = q[1] - p[1], px = x - p[0], py = y - p[2] - RADIO_ESC * 0.5, pz = z - p[1];
    const t = fija((px * ux + py * uy + pz * uz) / (ux * ux + uy * uy + uz * uz), 0, 1), s = Math.sqrt((px - ux * t) ** 2 + ((py - uy * t) * 0.86) ** 2 + (pz - uz * t) ** 2) - RADIO_ESC;
    de = Math.min(de, s + (k >= ESCALERA.length - 3 ? 0.5 : 0.75) * n); const m = s + 1.5, w1 = 1 / (0.05 + (m > 0 ? m : 0)), w3 = w1 * w1 * w1; w += w3; sp += w3 * (p[2] + uy * t);
  }
  return de < 6 ? smax(de, sp / w + ruidoPiso(x, z) * 0.5 - y, 0.7) : de;
}

/** Hacia dónde está la roca (gradiente normalizado) en o. */
export function normal(x, y, z, o, e = 0.18, fino = false) {
  const gx = campo(x + e, y, z, fino) - campo(x - e, y, z, fino), gy = campo(x, y + e, z, fino) - campo(x, y - e, z, fino), gz = campo(x, y, z + e, fino) - campo(x, y, z - e, fino), l = Math.hypot(gx, gy, gz) || 1;
  o[0] = gx / l; o[1] = gy / l; o[2] = gz / l; return o;
}

/** Altura de la superficie del agua que hay en (x, z) a la altura y: 0 en el mar y en la gruta, la de su campana en las cámaras, Infinity donde todo es agua. */
export function nivel(x, y, z) {
  if (deBoca(x, z) < 6 && y > altura(x, -z) - 0.5) return 0;
  if (Math.hypot(x - GRUTA.x, z - GRUTA.z) < GRUTA.r || (y > 0.5 && z > 500 && z < 560)) return GRUTA.nivel;
  for (const c of CAMARAS) if (Math.hypot(x - c.x, z - c.z) < c.r) return c.nivel;
  return Infinity;
}
/** Avance (metros de ruta desde el sur) del punto más cercano a z. */
export function avanceDe(z) { const i = Math.min(N - 2, indiceDe(z)); return S[i] + (S[i + 1] - S[i]) * fija((Z[i] - z) / (Z[i] - Z[i + 1] || 1), 0, 1); }
export function tramoDe(z) { return TR[indiceDe(z)]; }

// ── Rebanadas: el paso se arma por pedazos de LADO metros en z ───────────────────────────────────────────────────────────────────────
export const LADO = 48;
export const K0 = Math.floor(Z_NORTE / LADO), K1 = Math.floor(Z_SUR / LADO);
/** Caja [x0, y0, z0, x1, y1, z1] de la rebanada k. */
export function caja(k) {
  const z0 = k * LADO, z1 = z0 + LADO, c = [1e9, 1e9, z0, -1e9, -1e9, z1], M = 3.2;
  for (let i = 0; i < N; i++) if (Z[i] > z0 - 24 && Z[i] < z1 + 24) {
    const rx = RX[i] + M, ry = RY[i] + M; if (Z[i] + rx < z0 || Z[i] - rx > z1) continue;
    c[0] = Math.min(c[0], X[i] - rx); c[3] = Math.max(c[3], X[i] + rx); c[1] = Math.min(c[1], Y[i] - ry); c[4] = Math.max(c[4], Y[i] + ry);
  }
  for (const s of SALAS) if (s[2] + s[5] + M > z0 && s[2] - s[5] - M < z1) { c[0] = Math.min(c[0], s[0] - s[3] - M); c[3] = Math.max(c[3], s[0] + s[3] + M); c[1] = Math.min(c[1], s[1] - s[4] - M); c[4] = Math.max(c[4], s[1] + s[4] + M); }
  for (const p of ESCALERA) if (p[1] + 5 > z0 && p[1] - 5 < z1) { c[0] = Math.min(c[0], p[0] - 5); c[3] = Math.max(c[3], p[0] + 5); c[4] = Math.max(c[4], p[2] + 6); c[1] = Math.min(c[1], p[2] - 3); }
  for (const b of BOCAS) if (b.z + b.r + 3 > z0 && b.z - b.r - 3 < z1) { const y = altura(b.x, -b.z); c[0] = Math.min(c[0], b.x - b.r - 3); c[3] = Math.max(c[3], b.x + b.r + 3); c[4] = Math.max(c[4], y + 11); c[1] = Math.min(c[1], y - 9); }
  return c;
}
