// RLR · Isla La Encantada — Ricardo López Reyero
// Las especies que llegaron después, cada una con su receta: palmas de otro porte, matapalos y guarumos de la selva, cactos y uva de
// mar de la costa, cafetos y cacaos, bastones y costos del jardín, y lo que vive prendido de los troncos.
// Cada receta es `especie(semilla, det)`: det 1 = la planta completa, 0 = su silueta de lejos (unas cuantas hojas). Devuelve
// { M, alto, copa, tronco?, flores?, frutas? }. Se arman con las herramientas de malla.js y entran al catálogo en flora.js.
// Para agregar una: su receta aquí, su renglón en NUEVAS (abajo) y dónde crece, en capa_vegetacion.js.
import { Malla, azarDe, lerp, mez, por, tubo, hoja, tarjeta, rama, penacho, esfera, flor, colgante } from './malla.js';

const TAU = 6.2832, AUREO = 2.39996;
const VERDE_TALLO = [0.20, 0.27, 0.09];
/** Hoja en tira que se afina hacia la punta (bromelia, piña, pandano, lirio…). */
const PUNTA = s => 1 - 0.88 * Math.pow(s, 1.7), CINTURA = s => (0.55 + 0.45 * Math.sin(Math.PI * Math.min(1, 0.2 + s * 0.75))) * (1 - 0.9 * Math.pow(s, 2.6)), RECTA = s => 1 - 0.92 * Math.pow(s, 3.2);
/** Tallito: una tira angosta y opaca de un punto a otro. */
function tallo(M, x, y, z, rumbo, elev, largo, ancho = 0.011, col = VERDE_TALLO, viento = 0.25) { hoja(M.tile('liso'), { x, y, z, rumbo, elev, largo, ancho, segs: 1, caida: 0, plano: true, col, viento }); return { x: x + Math.cos(rumbo) * Math.cos(elev) * largo, y: y + Math.sin(elev) * largo, z: z + Math.sin(rumbo) * Math.cos(elev) * largo }; }
/** Tarjeta parada sobre (x, y, z). */
const parada = (M, x, y, z, rumbo, ancho, alto, col, viento) => colgante(M, x, y + alto, z, rumbo, ancho, alto, col, viento);

// ── Palmas y parientes ──────────────────────────────────────────────────────────────────────
/** Areca: manojo de cañas amarillas, cada una con su corona de plumas. */
function areca(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), n = det ? 8 : 4, f = det ? 6 : 4; let alto = 0;
  for (let i = 0; i < n; i++) {
    const a = i * AUREO + r() * 0.6, d = 0.10 + 0.05 * i * r(), H = (1.1 + r() * 1.5) * (i < 3 ? 1.25 : 0.85), ab = 0.10 + r() * 0.22, ca = Math.cos(a), sa = Math.sin(a), x = ca * d, z = sa * d, X = x + ca * H * ab, Z = z + sa * H * ab; alto = Math.max(alto, H);
    if (det) tubo(M.tile('tallo'), [{ x, y: -0.1, z, r: 0.042 }, { x: lerp(x, X, 0.4), y: H * 0.55, z: lerp(z, Z, 0.4), r: 0.036 }, { x: X, y: H, z: Z, r: 0.026, w: 0.15 }], 6, { vm: 0.9, col: [1.5, 1.22, 0.42] });
    for (let k = 0; k < f; k++) { const g = a + k * AUREO + r() * 0.5, t = k / (f - 1); hoja(M.tile('fronda'), { x: X, y: H - 0.05, z: Z, rumbo: g, elev: lerp(1.42, 0.55, t), largo: 1.35 + r() * 0.5, ancho: det ? 0.25 : 0.34, segs: det ? 4 : 2, caida: 1.15 + t * 0.5, quilla: det ? 0.45 : 0, plano: !det, tuerce: det ? (r() - 0.5) * 0.8 : 0, col: mez([1.55, 1.42, 0.80], [1.15, 1.20, 0.78], t), viento: 0.7, vientoBase: 0.12 }); }
  }
  return { M, alto: alto + 1.1, copa: 1.7 };
}
/** Árbol del viajero: un abanico perfecto de hojas de plátano en un solo plano. */
function viajero(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), H = 1.6 + r() * 2.2, n = det ? 15 : 9;
  tubo(M.tile('palma'), [{ x: 0, y: -0.2, z: 0, r: 0.24 }, { x: 0, y: H, z: 0, r: 0.17 }], det ? 9 : 3, { vm: 1, col: [0.86, 0.82, 0.72] });
  for (let i = 0; i < n; i++) {
    const t = i / (n - 1) * 2 - 1, an = 1.5708 - t * 1.28, rumbo = t < 0 ? Math.PI : 0, e = Math.abs(t) < 0.02 ? 1.55 : t < 0 ? Math.PI - an : an, L = 1.5 + r() * 0.35, z = (i % 2 - 0.5) * 0.05, y0 = H - 0.10 + 0.12 * (1 - Math.abs(t)), c = Math.cos(e), s = Math.sin(e), dir = Math.cos(rumbo);
    if (det) hoja(M.tile('cinta'), { x: dir * 0.05, y: y0, z, rumbo, elev: e, largo: L, ancho: 0.055, segs: 1, caida: 0, quilla: 0.6, col: [0.72, 1.05, 0.42], viento: 0.15, perfil: q => 1.5 - q });
    hoja(M.tile('platano'), { x: dir * (det ? c * L * 0.97 : 0.1), y: y0 + (det ? s * L * 0.97 : 0.2), z, rumbo, elev: e - 0.05, largo: det ? 1.8 + r() * 0.4 : 3.3, ancho: det ? 0.33 : 0.36, segs: det ? 4 : 2, caida: 0.55 + Math.abs(t) * 0.5, quilla: 0.2, tuerce: (r() - 0.5) * 0.5, ladeo: 1.35, plano: !det, col: por([0.88, 1.0, 0.9], 0.92 + r() * 0.2), viento: 0.8, vientoBase: 0.12 });
  }
  return { M, alto: H + 3, copa: 2.6, tronco: 0.2 };
}
/** Pandano: tronco en horqueta sobre raíces de zanco y rosetas de espada que giran en espiral. */
function pandano(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), H = 1.5 + r() * 0.9, gris = [0.95, 0.88, 0.78], frutas = [], puntas = [];
  if (det) {
    tubo(M.tile('palma'), [{ x: 0, y: 0.35, z: 0, r: 0.11 }, { x: 0.05, y: H, z: 0, r: 0.09 }], 7, { vm: 0.6, col: gris });
    for (let i = 0; i < 9; i++) { const a = i / 9 * TAU + r() * 0.4, d = 0.45 + r() * 0.35, y = 0.55 + r() * 0.75; tubo(M.tile('lisa'), [{ x: Math.cos(a) * 0.07, y, z: Math.sin(a) * 0.07, r: 0.030 }, { x: Math.cos(a) * d, y: -0.1, z: Math.sin(a) * d, r: 0.036 }], 5, { col: gris }); }
  } else tubo(M.tile('palma'), [{ x: 0, y: -0.1, z: 0, r: 0.2 }, { x: 0.05, y: H, z: 0, r: 0.09 }], 3, { col: gris });
  for (let i = 0; i < 4; i++) { const a = i / 4 * TAU + r(), L = 0.7 + r() * 0.6, p = { x: 0.05 + Math.cos(a) * L * 0.75, y: H + L * 0.72, z: Math.sin(a) * L * 0.75 }; if (det) tubo(M.tile('palma'), [{ x: 0.05, y: H - 0.05, z: 0, r: 0.08 }, { x: p.x * 0.6, y: H + L * 0.3, z: p.z * 0.6, r: 0.07 }, { ...p, r: 0.06 }], 6, { vm: 0.6, col: gris }); puntas.push(p); }
  for (const p of puntas) {
    const n = det ? 24 : 6;
    for (let k = 0; k < n; k++) { const t = k / (n - 1), a = k * 1.92; hoja(M.tile('cinta'), { x: p.x, y: p.y - t * 0.12, z: p.z, rumbo: a, elev: lerp(1.35, -0.15, t), largo: 0.95 + r() * 0.35, ancho: det ? 0.036 : 0.10, segs: det ? 4 : 2, caida: 1.5, quilla: 0.55, plano: !det, tuerce: 0.7, perfil: PUNTA, col: mez([0.62, 0.92, 0.40], [0.34, 0.52, 0.26], t), viento: 0.45, vientoBase: 0.05 }); }
    if (det && r() < 0.6) { const x = p.x * 1.08, z = p.z * 1.08, y = p.y - 0.36; esfera(M, x, y, z, 0.11, 0.13, 0.11, b => mez([0.75, 0.26, 0.04], [0.46, 0.36, 0.07], b * 0.5 + 0.5), 0.1, 0, 9, 6, 'espinas'); frutas.push([x, y, z]); }
  }
  return { M, alto: H + 2, copa: 1.7, tronco: 0.13, frutas };
}
/** Bambú: mata de cañas altas que se vencen en la punta, con su follaje fino en los dos tercios de arriba. */
function bambu(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), n = det ? 13 : 6; let alto = 0;
  for (let i = 0; i < n; i++) {
    const a = i * AUREO + r() * 0.7, d = 0.14 + Math.sqrt(i / n) * 0.62, H = 5.6 + r() * 3.2, ab = 0.9 + r() * 1.7, ca = Math.cos(a), sa = Math.sin(a), eje = t => ({ x: ca * (d + ab * Math.pow(t, 2.4)), y: H * (t - 0.10 * Math.pow(t, 4)), z: sa * (d + ab * Math.pow(t, 2.4)) }); alto = Math.max(alto, H);
    if (det) tubo(M.tile('tallo'), [0, 0.25, 0.5, 0.75, 1].map(t => ({ ...eje(t), y: eje(t).y - (t ? 0 : 0.2), r: 0.052 * (1 - 0.75 * t), w: t * t * 1.2 })), 6, { vm: 0.42, col: i % 3 ? [1.12, 1.24, 0.42] : [1.5, 1.32, 0.46] });
    const h = det ? 17 : 3;
    for (let k = 0; k < h; k++) { const t = det ? 0.30 + 0.70 * (k + r()) / h : 0.42 + k * 0.27, p = eje(t), g = k * AUREO + r(), s = (det ? 1.15 : 2.4) * (1.15 - t * 0.35); rama(M.tile('ramaBambu'), p.x, p.y, p.z, Math.cos(g) + ca * 0.5, 0.25 - r() * 0.3, Math.sin(g) + sa * 0.5, s, (r() - 0.5) * 1.6, por([1.12, 1.16, 0.80], 0.66 + 0.42 * t), 0.35 + t * 0.9, [0, p.y - 1.4, 0], { hondo: 0.72, vence: 0.42, segs: det ? 2 : 1, ancho: det ? 0.52 : 0.7 }); }
  }
  return { M, alto, copa: 2.4, tronco: 0.45 };
}
/** Helecho arborescente: tronco de fibras oscuras y una sombrilla de frondas dos veces divididas. */
function helechoArbor(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), H = 1.7 + r() * 2.6, ix = (r() - 0.5) * 0.5, n = det ? 15 : 9;
  tubo(M.tile('oscura'), [{ x: 0, y: -0.15, z: 0, r: 0.15 }, { x: ix * 0.4, y: H * 0.5, z: 0, r: 0.085 }, { x: ix, y: H, z: 0, r: 0.075 }], det ? 8 : 3, { vm: 0.5, col: [0.50, 0.46, 0.44] });
  for (let i = 0; i < n; i++) { const t = i / (n - 1), a = i * AUREO + r() * 0.3, tierna = i < 2; hoja(M.tile('frondaArbor'), { x: ix, y: H, z: 0, rumbo: a, elev: lerp(1.25, 0.12, Math.pow(t, 0.7)), largo: (tierna ? 0.9 : 1.9) + r() * 0.4, ancho: det ? 0.36 : 0.44, segs: det ? 5 : 2, caida: 0.75 + t * 0.55, quilla: 0.12, plano: !det, tuerce: det ? (r() - 0.5) * 0.4 : 0, col: por(tierna ? [1.2, 1.26, 0.85] : [0.80, 0.92, 0.82], 1.08 - t * 0.28), viento: 0.6, vientoBase: 0.06 }); }
  if (det) for (let i = 0; i < 3; i++) { const a = i * 2.1 + r(), L = 0.22; const pts = [0, 1, 2, 3, 4, 5].map(k => { const q = k * 1.05, R = 0.09 * (1 - k * 0.13); return { x: ix + Math.cos(a) * (0.05 + (k < 2 ? 0 : R * Math.sin(q))), y: H + L + (k < 2 ? k * 0.12 - 0.12 : 0.07 + R * Math.cos(q)), z: Math.sin(a) * (0.05 + (k < 2 ? 0 : R * Math.sin(q))), r: 0.016 - k * 0.0015 }; }); tubo(M.tile('tallo'), pts, 5, { col: [0.75, 0.85, 0.35] }); }       // brotes en báculo
  return { M, alto: H + 0.8, copa: 1.7, tronco: H > 2 ? 0.13 : 0 };
}

// ── Selva ───────────────────────────────────────────────────────────────────────────────────
/** Guarumo: tronco pálido con anillos, brazos de candelabro y hojas como manos abiertas en cada punta. */
function guarumo(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), H = 5.2 + r() * 2.8, n = 5, col = [1.05, 1.06, 1.0], puntas = [{ x: 0.1, y: H + 1.7, z: 0 }];
  tubo(M.tile('palma'), [{ x: 0, y: -0.2, z: 0, r: 0.17 }, { x: 0, y: H * 0.5, z: 0.05, r: 0.13 }, { x: 0.1, y: H + 1.7, z: 0, r: 0.05, w: 0.12 }], det ? 8 : 3, { vm: 1.4, col });
  for (let i = 0; i < n; i++) { const a = i / n * TAU + r() * 0.6, L = 1.3 + r() * 0.8, y = H * (0.80 + 0.055 * i), p = { x: Math.cos(a) * L, y: y + L * 0.95, z: Math.sin(a) * L }; if (det) tubo(M, [{ x: 0.05, y, z: 0, r: 0.075 }, { x: p.x * 0.62, y: y + L * 0.28, z: p.z * 0.62, r: 0.055 }, { ...p, r: 0.035, w: 0.15 }], 5, { vm: 1.4, col }); puntas.push(p); }
  for (const p of puntas) {
    const h = det ? 9 : 3;
    for (let k = 0; k < h; k++) {
      const t = k / (h - 1), a = k * AUREO + r() * 0.5, e = lerp(0.95, -0.15, t), L = (0.98 + r() * 0.35) * (det ? 1 : 1.75), claro = 0.85 + r() * 0.3;
      hoja(M.tile('guarumo'), { x: p.x, y: p.y, z: p.z, rumbo: a, elev: e, largo: L, ancho: L * 0.5, segs: det ? 3 : 1, caida: det ? 1.3 : 0.5, quilla: 0.12, plano: !det, tuerce: (r() - 0.5) * 0.5, col: [1.02 * claro, 1.08 * claro, 0.95 * claro], viento: 0.5, vientoBase: 0.14 });
    }
  }
  return { M, alto: H + 2.4, copa: 2.6, tronco: 0.15 };
}
/** Cafeto: varas arqueadas con hoja lustrosa por pares y cerezas en cada nudo. */
function cafeto(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), H = 1.7 + r() * 0.5, frutas = [], n = det ? 19 : 4;
  if (det) tubo(M.tile('rugosa'), [{ x: 0, y: -0.1, z: 0, r: 0.035 }, { x: 0.03, y: H, z: 0, r: 0.012, w: 0.1 }], 5, { col: 0.9 });
  for (let i = 0; i < n; i++) {
    const t = 0.14 + 0.86 * (i + 0.5) / n, a = i * AUREO + r() * 0.3, s = (det ? 0.66 : 1.5) * (1.25 - t * 0.70) * (0.86 + r() * 0.28), y = H * t, ca = Math.cos(a), sa = Math.sin(a);
    for (const g of det ? [-0.55, 0.65] : [0]) { const v = r() - 0.5, tierna = t > 0.8 && r() < 0.5 ? 1.22 : 1; rama(M.tile('ramaCafe'), ca * s * 0.12, y, sa * s * 0.12, ca + v * 0.5, 0.46 + v * 0.3, sa - v * 0.5, s * (1 + v * 0.2), g, por([(1.02 + v * 0.26) * tierna, 1.08 * tierna, 0.98 - v * 0.3], 0.70 + 0.4 * t), 0.2, [0, y - 0.8, 0], { hondo: 0.6, vence: 0.48 }); }
    if (det) for (let k = 0; k < 7; k++) { const q = 0.22 + (k >> 1) * 0.17, x = ca * s * q * 0.9, z = sa * s * q * 0.9, yy = y + s * q * 0.36 - 0.02 - q * q * 0.12; esfera(M, x + (r() - 0.5) * 0.035, yy - r() * 0.02, z + (r() - 0.5) * 0.035, 0.014, 0.016, 0.014, r() < 0.7 ? [0.62, 0.02, 0.02] : [0.35, 0.42, 0.06], 0.2, 0, 5, 2); if (k === 3) frutas.push([x, yy, z]); }
  }
  return { M, alto: H + 0.3, copa: 0.95, frutas };
}

// ── Costa: agave, cactos y rastreras ────────────────────────────────────────────────────────
/** Agave: roseta de pencas azules con espina; el que ya es viejo levanta su quiote en flor. */
function agave(semilla, det, quiote) {
  const r = azarDe(semilla), M = new Malla(), n = det ? 30 : 9, k = 0.85 + r() * 0.3;
  for (let i = 0; i < n; i++) { const t = i / (n - 1), a = i * AUREO, L = (0.72 + 0.42 * Math.sin(Math.PI * Math.min(1, t * 0.7 + 0.25))) * k; hoja(M.tile('pencaAgave'), { x: Math.cos(a) * 0.09 * t, y: 0.02 + (1 - t) * 0.12, z: Math.sin(a) * 0.09 * t, rumbo: a, elev: lerp(1.45, 0.16, Math.pow(t, 0.8)), largo: L, ancho: det ? 0.105 * k : 0.16, segs: det ? 3 : 1, caida: -0.28, quilla: 0.45, plano: !det, col: por([1.0, 1.04, 1.0], 1.12 - t * 0.38), viento: 0.02 }); }
  if (quiote) {
    const H = 3.4; tubo(M.tile('tallo'), [{ x: 0, y: 0.1, z: 0, r: 0.055 }, { x: 0.05, y: H * 0.6, z: 0, r: 0.042, w: 0.05 }, { x: 0.1, y: H, z: 0, r: 0.018, w: 0.15 }], det ? 6 : 3, { col: [0.95, 0.95, 0.65] });
    for (let i = 0; i < (det ? 11 : 4); i++) { const t = 0.58 + 0.42 * i / (det ? 10 : 3), a = i * AUREO, L = 0.52 * (1.25 - t), x = 0.07 + Math.cos(a) * L, z = Math.sin(a) * L, y = H * t + L * 0.35; if (det) tallo(M, 0.07, H * t, 0, a, 0.35, L, 0.009, [0.4, 0.42, 0.2], 0.1); tarjeta(M.tile('florMasa'), x, y + 0.05, z, Math.cos(a) * 0.3, 1, Math.sin(a) * 0.3, det ? 0.15 : 0.28, a, [0.92, 0.66, 0.12], 0.15, [x, y - 0.3, z]); }
  }
  return { M, alto: quiote ? 3.6 : 1.1, copa: 1.0, flores: quiote ? [[0.1, 3.3, 0]] : [] };
}
/** Penca de nopal: disco grueso, inclinado y girado, con su piel de espinas. */
function penca(M, x, y, z, rumbo, inclina, ancho, alto, col) {
  const cr = Math.cos(rumbo), sr = Math.sin(rumbo), ci = Math.cos(inclina), si = Math.sin(inclina), la = M.nivel === 0 ? 4 : M.medio ? 5 : 8, g = ancho * 0.20;       // u: a lo ancho · v: hacia arriba de la penca · w: grueso
  const p = (u, v, w, n) => { const vy = v * ci - w * si, vz = v * si + w * ci, ny = n[1] * ci - n[2] * si, nz = n[1] * si + n[2] * ci; return M.vert(x + u * -sr + vz * cr, y + vy, z + u * cr + vz * sr, n[0] * -sr + nz * cr, ny, n[0] * cr + nz * sr, 0.5 + u / ancho * 0.48, 0.5 - (v / alto - 0.5) * 0.96, col); };
  M.tile('espinas');
  for (const s of [1, -1]) {
    const c = p(0, alto * 0.55, s * g, [0, 0, s]), A = [], B = [];
    for (let k = 0; k < la; k++) { const a = k / la * TAU, q = Math.cos(a), h = Math.sin(a), an = 1 - 0.22 * Math.max(0, -h); A.push(p(q * ancho * 0.30 * an, alto * (0.55 + h * 0.30), s * g * 0.82, [q * 0.4, h * 0.4, s])); B.push(p(q * ancho * 0.5 * an, alto * (0.5 + h * 0.5), 0, [q, h, s * 0.35])); }
    for (let k = 0; k < la; k++) { const m = (k + 1) % la; M.tri(c, s > 0 ? A[k] : A[m], s > 0 ? A[m] : A[k]); M.cuad(A[k], B[k], B[m], A[m]); }
  }
  return { x: x + Math.sin(inclina) * alto * 0.94 * cr, y: y + Math.cos(inclina) * alto * 0.94, z: z + Math.sin(inclina) * alto * 0.94 * sr };
}
function nopal(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), flores = [], VERDE = [0.95, 1.12, 0.86];
  const crece = (x, y, z, rumbo, inc, t, nivel) => {
    const an = 0.24 * t, al = 0.34 * t, c = por(VERDE, 0.8 + r() * 0.35), q = penca(M, x, y, z, rumbo, inc, an, al, c), hijos = nivel >= (det ? 3 : 1) ? 0 : nivel === 0 ? 2 + (r() < 0.5 ? 1 : 0) : 1 + (r() < 0.5 ? 1 : 0);
    for (let i = 0; i < hijos; i++) { const lado = hijos === 1 ? 0 : i / (hijos - 1) * 2 - 1, u = lado * an * 0.30; crece(q.x - Math.sin(rumbo) * u, q.y - Math.abs(lado) * al * 0.10, q.z + Math.cos(rumbo) * u, rumbo + lado * 0.9 + (r() - 0.5) * 0.9, (r() - 0.35) * 0.55 + Math.abs(lado) * 0.25, t * (0.84 + r() * 0.12), nivel + 1); }
    if (det && !hijos) for (let i = 0; i < 3; i++) { const u = (i - 1) * an * 0.28, X = q.x - Math.sin(rumbo) * u, Y = q.y - Math.abs(i - 1) * 0.02, Z = q.z + Math.cos(rumbo) * u; if (r() < 0.55) esfera(M, X, Y + 0.025, Z, 0.022, 0.036, 0.022, [0.62, 0.04, 0.10], 0, 0, 6, 3); else { flor(M, X, Y + 0.02, Z, 0, 1, 0, 0.055, [0.98, 0.72, 0.05], [0.85, 0.40, 0.03], 0.8, 6, null, 0, 0.4); flores.push([X, Y, Z]); } }
  };
  for (let i = 0; i < (det ? 3 : 2); i++) { const a = i * 2.1 + r(); crece(Math.cos(a) * 0.22 * (i ? 1 : 0), -0.04, Math.sin(a) * 0.22 * (i ? 1 : 0), a, (r() - 0.3) * 0.3, det ? 1.15 - i * 0.12 : 1.6, 0); }
  return { M, alto: 1.5, copa: 0.8, flores };
}
/** Órgano: columnas con costillas que se levantan como candelabro. */
function organo(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), H = 2.8 + r() * 1.6, n = 6, col = [0.80, 1.02, 0.80], flores = [];
  const columna = pts => { const u = pts[pts.length - 1]; if (det) { pts.push({ ...u, y: u.y + u.r * 0.7, r: u.r * 0.78 }, { ...u, y: u.y + u.r * 1.05, r: u.r * 0.12 }); } tubo(M.tile('espinas'), pts.map(p => ({ ...p, l: 0.30, r: p.r * 0.86 })), det ? 16 : 4, { vm: 0.55, col, costillas: 8 }); };
  columna([{ x: 0, y: -0.15, z: 0, r: 0.15 }, { x: 0, y: H * 0.5, z: 0, r: 0.14 }, { x: 0, y: H, z: 0, r: 0.12 }]);
  for (let i = 0; i < (det ? n : 3); i++) {
    const a = i / n * TAU + r() * 0.5, d = 0.34 + r() * 0.14, y = 0.35 + r() * 0.9, h = H * (0.55 + r() * 0.42), ca = Math.cos(a), sa = Math.sin(a);
    columna([...(det ? [{ x: ca * 0.08, y, z: sa * 0.08, r: 0.08 }, { x: ca * d * 0.8, y: y + 0.12, z: sa * d * 0.8, r: 0.10 }] : []), { x: ca * d, y: y + 0.38, z: sa * d, r: 0.115 }, { x: ca * d * 1.05, y: h, z: sa * d * 1.05, r: 0.10 }]);
    if (det && r() < 0.5) { flor(M, ca * d * 1.05 + ca * 0.09, h - 0.05, sa * d * 1.05 + sa * 0.09, ca, 0.6, sa, 0.10, [0.98, 0.95, 0.88], [0.75, 0.72, 0.30], 0.75, 8, null, 0, 0.32); flores.push([ca * d, h, sa * d]); }
  }
  return { M, alto: H + 0.1, copa: 0.7, tronco: 0.16, flores };
}
/** Biznaga: tres bolas con costillas y su corona de flor. */
function biznaga(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), flores = [];
  for (let i = 0; i < 4; i++) {
    const a = i * 2.2 + r(), d = i ? 0.30 : 0, R = i ? 0.10 + r() * 0.08 : 0.24, x = Math.cos(a) * d, z = Math.sin(a) * d, pts = [];
    for (let k = 0; k <= 6; k++) { const f = 0.35 + k / 6 * (Math.PI - 0.42), q = Math.max(0.05, Math.sin(f)); pts.push({ x, y: R * 0.75 - Math.cos(f) * R * 0.95, z, r: R * q * 0.90, l: 0.17 }); }
    tubo(M.tile('espinas'), pts, i ? 14 : 22, { vm: 0.3, col: [0.86, 1.05, 0.72], costillas: i ? 9 : 13 });
    for (let k = 0; k < (i ? 3 : 7); k++) { const g = k / (i ? 3 : 7) * TAU, x1 = x + Math.cos(g) * R * 0.26, z1 = z + Math.sin(g) * R * 0.26; flor(M, x1, R * 1.66, z1, Math.cos(g) * 0.5, 1, Math.sin(g) * 0.5, 0.045, [0.86, 0.10, 0.36], [0.95, 0.55, 0.25], 0.6, 7, null, 0, 0.32); if (!k) flores.push([x1, R * 1.7, z1]); }
  }
  return { M, alto: 0.5, copa: 0.5, flores };
}
/** Riñonina: la enredadera que amarra las dunas, con hoja partida y campanas moradas. */
function rinonina(semilla) {
  const r = azarDe(semilla), M = new Malla(), flores = [];
  for (let g = 0; g < 6; g++) {
    let a = g / 6 * TAU + r() * 0.5, x = 0, z = 0;
    for (let k = 0; k < 8; k++) {
      const x1 = x + Math.cos(a) * 0.15, z1 = z + Math.sin(a) * 0.15; hoja(M.tile('liso'), { x, y: 0.018, z, rumbo: a, elev: 0, largo: 0.155, ancho: 0.006, segs: 1, caida: 0, plano: true, col: [0.36, 0.16, 0.10], viento: 0 });
      const s = k % 2 ? 1 : -1, L = 0.085 + r() * 0.04; hoja(M.tile('pezuna'), { x: x1, y: 0.025, z: z1, rumbo: a + s * (0.9 + r() * 0.6), elev: 0.75 - r() * 0.35, largo: L, ancho: L * 0.5, segs: 1, caida: 0.4, quilla: 0.35, col: por([1.0, 1.05, 0.95], 0.85 + r() * 0.35), viento: 0.03 });
      if (k > 2 && r() < 0.26) { const y = 0.10 + r() * 0.03; flor(M, x1, y - 0.03, z1, Math.cos(a) * 0.4, 1, Math.sin(a) * 0.4, 0.058, [0.74, 0.22, 0.62], [0.42, 0.05, 0.34], 0.62, 5, null, 0.05, 0.62); flores.push([x1, y, z1]); }
      x = x1; z = z1; a += (r() - 0.5) * 0.8;
    }
  }
  return { M, alto: 0.2, copa: 1.2, flores };
}
/** Lirio de playa: cintas verdes y flores blancas de seis patas largas. */
function lirio(semilla) {
  const r = azarDe(semilla), M = new Malla(), flores = [];
  for (let i = 0; i < 15; i++) { const t = i / 14, a = i * AUREO + r() * 0.4; hoja(M.tile('cinta'), { x: 0, y: 0, z: 0, rumbo: a, elev: lerp(1.35, 0.55, t), largo: 0.55 + r() * 0.25, ancho: 0.026, segs: 3, caida: 1.1, quilla: 0.35, perfil: RECTA, col: mez([0.52, 0.95, 0.30], [0.30, 0.62, 0.22], t), viento: 0.25 }); }
  for (let v = 0; v < 2; v++) {
    const a = v * 2.6 + r(), p = tallo(M, 0, 0, 0, a, 1.35, 0.55 + r() * 0.15, 0.009, [0.26, 0.40, 0.14]);
    for (let f = 0; f < 4; f++) { const g = f / 4 * TAU + r(), D = [Math.cos(g) * 0.8, 0.6, Math.sin(g) * 0.8], x = p.x + D[0] * 0.05, y = p.y + D[1] * 0.05, z = p.z + D[2] * 0.05; for (let q = 0; q < 6; q++) hoja(M.tile('petaloLargo'), { x, y, z, rumbo: g + q * TAU / 6, elev: 0.75, largo: 0.12, ancho: 0.0075, segs: 2, caida: 1.7, plano: true, col: [0.97, 0.97, 0.92], viento: 0.3 }); flor(M, x, y, z, ...D, 0.032, [0.97, 0.97, 0.93], [0.75, 0.85, 0.5], 0.8, 5, [0.95, 0.7, 0.1], 0.3, 0.6); flores.push([x, y, z]); }
  }
  return { M, alto: 0.8, copa: 0.55, flores };
}

// ── Arbustos en flor ────────────────────────────────────────────────────────────────────────
/** Arbusto de follaje y flor: base común de adelfa, ixora y copa de oro. */
function floreado(semilla, o, det) {
  const rd = azarDe(semilla), M = new Malla(), cn = [0, o.cy - o.ry * 0.9, 0], flores = [];
  if (det) for (let i = 0; i < o.varas; i++) { const a = i * AUREO + rd(); tubo(M.tile('lisa'), [{ x: 0, y: -0.1, z: 0, r: 0.022 }, { x: Math.cos(a) * o.rx * 0.45, y: o.cy, z: Math.sin(a) * o.rx * 0.45, r: 0.010 }], 4, { col: 0.8 }); }
  penacho(M, rd, { cx: 0, cy: o.cy, cz: 0, rx: o.rx, ry: o.ry, n: det ? o.n : 3, tam: det ? o.tam : Math.max(o.rx, o.ry) * 0.95, hojas: o.hojas, segs: det ? 2 : 1, hondo: 0.42, lleno: det ? 0.32 : 0.66, col: o.col, cn, viento: 0.24, bajo: -0.95 });
  for (let i = 0; i < (det ? o.ramos : 2); i++) {
    const uy = det ? 0.95 - 1.15 * (i + rd() * 0.7) / o.ramos : 0.6, a = i * AUREO + rd() * 0.6, q = Math.sqrt(Math.max(0, 1 - uy * uy)), dx = Math.cos(a) * q, dz = Math.sin(a) * q, x = dx * o.rx * 0.98, y = o.cy + uy * o.ry * 0.97, z = dz * o.rx * 0.98;
    if (det) o.ramo(M, rd, x, y, z, dx, uy + 0.3, dz); else tarjeta(M.tile('florMasa'), x, y, z, dx, uy + 0.3, dz, o.rx * 0.45, i, o.tinta, 0, cn);
    flores.push([x, y, z]);
  }
  return { M, alto: o.cy + o.ry, copa: o.rx, flores };
}
const ADELFAS = [[0.94, 0.36, 0.50], [0.97, 0.94, 0.90]];
const adelfa = (s, det, k) => floreado(s, { cy: 1.15, rx: 0.85, ry: 1.05, n: 30, tam: 0.42, hojas: 'ramaLarga', col: [1.05, 1.08, 1.0], varas: 5, ramos: 13, tinta: ADELFAS[k], ramo: (M, rd, x, y, z, dx, dy, dz) => { for (let i = 0; i < 4; i++) { const g = i * 1.7 + rd(); flor(M, x + Math.cos(g) * 0.05, y + rd() * 0.05, z + Math.sin(g) * 0.05, dx + Math.cos(g) * 0.4, dy + 0.3, dz + Math.sin(g) * 0.4, 0.042, ADELFAS[k], por(ADELFAS[k], 0.7), 0.35, 5, null, 0.3, 0.55); } } }, det);
/** Ixora: bolas apretadas de florecitas rojas o naranjas sobre un arbusto redondo. */
const ixora = (s, det) => floreado(s, { cy: 0.62, rx: 0.68, ry: 0.55, n: 30, tam: 0.26, hojas: 'ramaCafe', col: [1.12, 1.18, 1.0], varas: 4, ramos: 17, tinta: [0.92, 0.14, 0.03], ramo: (M, rd, x, y, z, dx, dy, dz) => { M.tile('florMasa'); for (let i = 0; i < 3; i++) tarjeta(M, x, y, z, dx + (rd() - 0.5) * 1.3, dy + 0.4, dz + (rd() - 0.5) * 1.3, 0.085, rd() * 6, por([0.95, 0.13 + rd() * 0.06, 0.025], 0.85 + rd() * 0.2), 0.2, [x - dx * 0.2, y - 0.2, z - dz * 0.2]); } }, det);
/** Copa de oro: enredadera leñosa de cálices dorados del tamaño de una mano. */
const copaOro = (s, det) => floreado(s, { cy: 0.95, rx: 1.15, ry: 0.85, n: 30, tam: 0.44, hojas: 'ramaGrande', col: [1.05, 1.08, 0.95], varas: 5, ramos: 11, tinta: [0.95, 0.62, 0.05], ramo: (M, rd, x, y, z, dx, dy, dz) => { flor(M, x, y, z, dx, dy + 0.35, dz, 0.15, [0.98, 0.72, 0.10], [0.72, 0.40, 0.04], 1.02, 5, [0.75, 0.55, 0.1], 0.25, 0.62); } }, det);
/** Floripondio: arbolito de copa ligera del que cuelgan trompetas color durazno. */
function floripondio(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), flores = [], C = [0, 2.0, 0];
  tubo(M.tile('lisa'), [{ x: 0, y: -0.1, z: 0, r: 0.055 }, { x: 0.05, y: 1.35, z: 0, r: 0.04 }], det ? 6 : 3, { col: [1.05, 0.98, 0.84] });
  if (det) for (let i = 0; i < 5; i++) { const a = i * 1.26 + r(); tubo(M, [{ x: 0.05, y: 1.3, z: 0, r: 0.03 }, { x: Math.cos(a) * 0.6, y: 1.95, z: Math.sin(a) * 0.6, r: 0.012 }], 4, { col: 1 }); }
  penacho(M, r, { cx: 0, cy: C[1], cz: 0, rx: 1.15, ry: 0.55, n: det ? 26 : 4, tam: det ? 0.44 : 0.95, hojas: 'ramaGrande', col: [1.12, 1.14, 0.95], cn: [0, 1.3, 0], viento: 0.25, bajo: -0.6, segs: det ? 2 : 1, lleno: 0.45 });
  for (let i = 0; i < (det ? 17 : 0); i++) {
    const a = i * AUREO, d = 0.35 + 0.72 * Math.sqrt(r()), x = Math.cos(a) * d, z = Math.sin(a) * d, y = 1.72 + r() * 0.35 - d * 0.10, c0 = [0.55, 0.68, 0.30], c1 = [0.98, 0.80, 0.52], c2 = [1.0, 0.60, 0.36];
    tubo(M.tile('petalo'), [{ x, y, z, r: 0.012, c: c0, w: 0.2 }, { x, y: y - 0.10, z, r: 0.016, c: c1, w: 0.25 }, { x, y: y - 0.20, z, r: 0.034, c: c1, w: 0.35 }, { x, y: y - 0.26, z, r: 0.078, c: c2, w: 0.4 }], 7, { vm: 5 }); flores.push([x, y - 0.25, z]);
  }
  if (!det) for (let i = 0; i < 2; i++) tarjeta(M.tile('florMasa'), i - 0.5, 1.65, 0.4 - i * 0.8, i - 0.5, 0.2, 0.4 - i, 0.42, i, [0.98, 0.74, 0.46], 0, C);
  return { M, alto: 2.6, copa: 1.2, flores };
}
/** Cordilina: varas con penacho de hojas color vino que en la punta se vuelven rosa. */
function cordilina(semilla, det, k = 0) {
  const r = azarDe(semilla), M = new Malla(), [A, B] = k ? [[0.34, 0.52, 0.16], [0.95, 0.30, 0.42]] : [[0.30, 0.03, 0.10], [0.86, 0.08, 0.26]], n = det ? 4 : 2;
  for (let q = 0; q < n; q++) {
    const a = q * 1.7 + r(), d = q ? 0.16 : 0, H = 0.55 + r() * 0.75, x = Math.cos(a) * d, z = Math.sin(a) * d, X = x * 1.7, Z = z * 1.7, h = det ? 17 : 5;
    if (det) tubo(M.tile('palma'), [{ x, y: -0.05, z, r: 0.020 }, { x: X, y: H, z: Z, r: 0.016 }], 5, { vm: 0.3, col: [0.8, 0.74, 0.62] });
    for (let i = 0; i < h; i++) { const t = i / (h - 1), g = i * AUREO; hoja(M.tile('hojaClara'), { x: X, y: H - t * 0.24, z: Z, rumbo: g, elev: lerp(1.4, -0.05, t), largo: 0.46 + r() * 0.16, ancho: det ? 0.058 : 0.10, segs: det ? 3 : 1, caida: 1.0, quilla: 0.3, plano: !det, tuerce: (r() - 0.5) * 0.5, col: mez(B, A, Math.min(1, t * 1.5)), colPunta: mez(B, A, t * 0.7), viento: 0.3, vientoBase: 0.05 }); }
  }
  return { M, alto: 1.5, copa: 0.65 };
}

// ── Hierbas altas de sombra ─────────────────────────────────────────────────────────────────
/** Caña con hojas alternas (bastón, costo). `espiral`: la caña y sus hojas suben girando. */
function cana(M, r, x, z, rumbo, elev, L, o) {
  const ca = Math.cos(rumbo) * Math.cos(elev), sa = Math.sin(rumbo) * Math.cos(elev), se = Math.sin(elev), en = t => { const g = o.espiral ? t * o.espiral : 0, R = o.espiral ? 0.10 * L * t : 0; return { x: x + ca * L * t + Math.cos(g) * R, y: se * L * t, z: z + sa * L * t + Math.sin(g) * R, g }; };
  if (o.det) tubo(M.tile('tallo'), [0, 0.33, 0.66, 1].map(t => ({ ...en(t), r: 0.016 * (1 - 0.5 * t), w: t * 0.3 })), 4, { col: o.colCana });
  const n = o.det ? o.hojas : 4;
  for (let q = 0; q < n; q++) { const t = 0.24 + 0.76 * (q + 0.5) / n, p = en(t), lado = o.espiral ? p.g + 0.4 : rumbo + (q % 2 ? 1.35 : -1.35); hoja(M.tile('anturioB'), { ...p, rumbo: lado, elev: 0.55, largo: (o.det ? o.largo : o.largo * 1.7) * (0.8 + r() * 0.3), ancho: o.det ? o.ancho : o.ancho * 1.9, segs: o.det ? 3 : 1, caida: 0.95, quilla: 0.25, plano: !o.det, col: por(o.col, 0.8 + 0.3 * t), viento: 0.2 + t * 0.5, u0: 0.08 }); }
  return en(1);
}
/** Bastón de emperador: cañas de tres metros y, entre ellas, antorchas de cera rosa. */
function baston(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), flores = [];
  for (let i = 0; i < (det ? 9 : 4); i++) { const a = i * AUREO + r() * 0.4, d = 0.15 + r() * 0.35; cana(M, r, Math.cos(a) * d, Math.sin(a) * d, a, 1.38 - r() * 0.22, 2.1 + r() * 0.8, { det, hojas: 11, largo: 0.62, ancho: 0.085, col: [1.12, 1.2, 0.98], colCana: [0.9, 1.05, 0.55] }); }
  for (let k = 0; k < (det ? 4 : 1); k++) {
    const a = k * 1.7 + r(), d = 0.55 + r() * 0.25, H = 0.75 + r() * 0.35, x = Math.cos(a) * d, z = Math.sin(a) * d; if (det) tubo(M.tile('tallo'), [{ x, y: -0.05, z, r: 0.013 }, { x, y: H, z, r: 0.012, w: 0.1 }], 5, { col: [0.7, 0.6, 0.35] });
    for (let c = 0; c < (det ? 5 : 1); c++) for (let q = 0; q < 6; q++) hoja(M.tile('petalo'), { x, y: H + c * 0.022, z, rumbo: q * TAU / 6 + c * 0.5, elev: 0.15 + c * 0.30, largo: (det ? 0.13 : 0.30) - c * 0.013, ancho: det ? 0.034 - c * 0.004 : 0.08, segs: det ? 2 : 1, caida: c < 2 ? 0.5 : -0.5, quilla: 0.4, plano: true, col: [0.70, 0.03, 0.09], colPunta: c < 2 ? [0.96, 0.36, 0.42] : [0.86, 0.10, 0.16], viento: 0.1 });
    flores.push([x, H + 0.1, z]);
  }
  return { M, alto: 2.7, copa: 1.2, flores };
}
/** Costo (caña agria): el tallo sube en espiral y remata en una piña roja de la que asoma una flor. */
function costus(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), flores = [];
  for (let i = 0; i < (det ? 7 : 3); i++) {
    const a = i * AUREO + r() * 0.4, d = 0.08 + r() * 0.2, p = cana(M, r, Math.cos(a) * d, Math.sin(a) * d, a, 1.36 - r() * 0.25, 0.95 + r() * 0.5, { det, espiral: 7.5, hojas: 13, largo: 0.27, ancho: 0.052, col: [1.05, 1.22, 0.92], colCana: [0.95, 0.55, 0.35] });
    if (det) { for (let c = 0; c < 4; c++) for (let q = 0; q < 5; q++) hoja(M.tile('petalo'), { x: p.x, y: p.y + c * 0.022, z: p.z, rumbo: q * TAU / 5 + c * 0.63, elev: 0.75 + c * 0.2, largo: 0.055 - c * 0.006, ancho: 0.022, segs: 1, caida: 0, quilla: 0.6, plano: true, col: [0.62, 0.03, 0.03], colPunta: [0.86, 0.10, 0.05], viento: 0.5 }); if (i % 2 === 0) flor(M, p.x, p.y + 0.08, p.z, 0.4, 1, 0.2, 0.045, [1.0, 0.86, 0.45], [0.9, 0.5, 0.1], 0.8, 3, null, 0.5, 0.7); flores.push([p.x, p.y + 0.1, p.z]); }
  }
  return { M, alto: 1.4, copa: 0.65, flores };
}
/** Mata de hoja grande con su peciolo: base de costilla de Adán, filodendro y anturio. */
function hojaGrande(semilla, det, o) {
  const r = azarDe(semilla), M = new Malla(), n = det ? o.n : Math.max(4, Math.round(o.n * 0.45));
  for (let i = 0; i < n; i++) {
    const t = i / (n - 1), a = i * AUREO + r() * 0.5, e = lerp(1.38, o.bajo, t) + (r() - 0.5) * 0.15, L = o.peciolo * (0.75 + r() * 0.4), ca = Math.cos(a), sa = Math.sin(a), x = ca * Math.cos(e) * L, y = (o.base || 0) + Math.sin(e) * L, z = sa * Math.cos(e) * L, largo = o.largo * (0.78 + r() * 0.4);
    if (det) tubo(M.tile('tallo'), [{ x: ca * 0.02, y: (o.base || 0) - 0.03, z: sa * 0.02, r: o.grueso }, { x: x * 0.98, y, z: z * 0.98, r: o.grueso * 0.5, w: 0.1 }], 4, { col: [0.8, 1.0, 0.6] });
    hoja(M.tile(o.hoja), { x: x - ca * largo * 0.06, y: y + 0.01, z: z - sa * largo * 0.06, rumbo: a, elev: e - o.cabecea, largo, ancho: largo * o.ancha, segs: det ? 4 : 1, caida: o.caida, quilla: o.quilla ?? 0.14, tuerce: (r() - 0.5) * 0.5, plano: !det, col: por(o.col, 1.08 - t * 0.3 + (r() - 0.5) * 0.16), viento: 0.3, vientoBase: 0.1 });
  }
  return { M, r, alto: (o.base || 0) + o.peciolo + 0.3, copa: o.peciolo + o.largo * 0.6 };
}
const costilla = (s, det) => hojaGrande(s, det, { n: 11, hoja: 'monsteraD', peciolo: 0.72, grueso: 0.014, largo: 0.62, ancha: 0.50, bajo: 0.45, cabecea: 1.05, caida: 0.7, col: [1.05, 1.1, 1.0] });
function filodendro(s, det) { const h = hojaGrande(s, det, { n: 13, hoja: 'hojaPapaya', base: 0.25, peciolo: 0.80, grueso: 0.014, largo: 0.70, ancha: 0.42, bajo: 0.10, cabecea: 0.75, caida: 0.8, quilla: 0.3, col: [0.72, 0.92, 0.72] }); if (det) tubo(h.M.tile('palma'), [{ x: 0, y: -0.1, z: 0, r: 0.07 }, { x: 0, y: 0.30, z: 0, r: 0.055 }], 7, { vm: 0.3, col: [0.7, 0.66, 0.55] }); return h; }
/** Anturio: hoja de corazón y espata de charol con su espádice. */
function anturio(s) {
  const h = hojaGrande(s, 1, { n: 10, hoja: 'espata', peciolo: 0.30, grueso: 0.006, largo: 0.27, ancha: 0.44, bajo: 0.35, cabecea: 0.95, caida: 0.6, col: [0.10, 0.27, 0.075] }), { M, r } = h, flores = [];
  for (let k = 0; k < 5; k++) { const a = k * 1.4 + r(), p = tallo(M, 0, 0, 0, a, 1.25 - r() * 0.25, 0.42 + r() * 0.10, 0.004, [0.24, 0.34, 0.12]), L = 0.13, c = s % 2 ? [0.95, 0.42, 0.50] : [0.80, 0.02, 0.025]; hoja(M.tile('espata'), { x: p.x - Math.cos(a) * 0.02, y: p.y, z: p.z - Math.sin(a) * 0.02, rumbo: a, elev: 0.45, largo: L, ancho: L * 0.46, segs: 2, caida: 0.6, quilla: 0.2, col: c, viento: 0.25 }); hoja(M.tile('liso'), { x: p.x, y: p.y + 0.004, z: p.z, rumbo: a, elev: 0.95, largo: 0.065, ancho: 0.006, segs: 1, caida: 0, quilla: 0.6, col: [0.95, 0.72, 0.22], viento: 0.25 }); flores.push([p.x, p.y + 0.05, p.z]); }
  return { M, alto: 0.6, copa: 0.45, flores };
}
/** Nido de ave: embudo de hojas largas, enteras y lustrosas. */
function nido(semilla) {
  const r = azarDe(semilla), M = new Malla(), n = 17;
  for (let i = 0; i < n; i++) { const t = i / (n - 1), a = i * AUREO; hoja(M.tile('anturio'), { x: Math.cos(a) * 0.05, y: 0, z: Math.sin(a) * 0.05, rumbo: a, elev: lerp(1.35, 0.62, t), largo: 0.58 + r() * 0.30, ancho: 0.072 + r() * 0.014, segs: 4, caida: 0.75 + t * 0.4, quilla: 0.32, tuerce: (r() - 0.5) * 0.7, col: mez([1.5, 1.62, 0.72], [1.05, 1.25, 0.66], t), viento: 0.18, u0: 0.10 }); }
  return { M, alto: 0.8, copa: 0.7 };
}
/** Papiro: varas lisas que rematan en un plumero; crece con los pies en el agua. */
function papiro(semilla) {
  const r = azarDe(semilla), M = new Malla(), n = 15;
  for (let i = 0; i < n; i++) { const a = i * AUREO, d = Math.sqrt(r()) * 0.28, H = 0.95 + r() * 0.75, p = tallo(M, Math.cos(a) * d, -0.1, Math.sin(a) * d, a, 1.50 - r() * 0.26, H, 0.009, [0.24, 0.34, 0.12], 0.5), s = 0.44 + r() * 0.16; M.tile('umbela'); for (let k = 0; k < 2; k++) parada(M, p.x, p.y - s * 0.42, p.z, a + k * 1.571, s, s, por([1.15, 1.2, 1.0], 0.85 + r() * 0.3), 0.55); }
  return { M, alto: 1.9, copa: 0.8 };
}
/** Piña: roseta de espadas con su fruto coronado. */
function pina(semilla) {
  const r = azarDe(semilla), M = new Malla(), n = 30;
  for (let i = 0; i < n; i++) { const t = i / (n - 1), a = i * AUREO; hoja(M.tile('cinta'), { x: 0, y: 0.02, z: 0, rumbo: a, elev: lerp(1.25, 0.25, t), largo: 0.52 + 0.28 * Math.sin(t * 2.6) + r() * 0.08, ancho: 0.021, segs: 3, caida: 0.7, quilla: 0.5, perfil: PUNTA, col: mez([0.52, 0.78, 0.44], [0.36, 0.50, 0.30], t), colPunta: [0.55, 0.42, 0.28], viento: 0.05 }); }
  tubo(M.tile('tallo'), [{ x: 0, y: 0, z: 0, r: 0.02 }, { x: 0, y: 0.38, z: 0, r: 0.016 }], 5, { col: [0.7, 0.8, 0.5] });
  esfera(M, 0, 0.47, 0, 0.062, 0.10, 0.062, b => mez([1.55, 0.72, 0.16], [0.75, 0.62, 0.22], b * 0.5 + 0.5), 0.02, 0, 10, 6, 'espinas');
  for (let i = 0; i < 12; i++) hoja(M.tile('cinta'), { x: 0, y: 0.56, z: 0, rumbo: i * AUREO, elev: lerp(1.5, 0.75, i / 11), largo: 0.13, ancho: 0.011, segs: 2, caida: 0.5, quilla: 0.4, perfil: PUNTA, col: [0.42, 0.66, 0.34], viento: 0.04 });
  return { M, alto: 0.75, copa: 0.65, frutas: [[0, 0.5, 0]] };
}

// ── Lo que vive en los troncos (crece hacia +x: la capa lo gira para que salga del tronco) ─────
const BROMELIAS = [[[0.72, 0.03, 0.05], [0.24, 0.48, 0.14]], [[0.92, 0.32, 0.06], [0.30, 0.46, 0.13]], [[0.74, 0.10, 0.42], [0.34, 0.36, 0.24]]];
/** Bromelia: copa de cintas que junta agua, con el corazón encendido. En el tronco o en el suelo. */
function bromelia(semilla, k) {
  const r = azarDe(semilla), M = new Malla(), n = 24, [C, H] = BROMELIAS[k], flores = [[0, 0.2, 0]];
  for (let i = 0; i < n; i++) { const t = i / (n - 1), a = i * AUREO, rojo = Math.max(0, 1 - t * 2.4); hoja(M.tile('cinta'), { x: 0, y: 0, z: 0, rumbo: a, elev: lerp(1.35, 0.35, Math.pow(t, 0.8)), largo: lerp(0.15, 0.38, Math.min(1, t * 1.6)) * (0.9 + r() * 0.2), ancho: 0.020 + 0.006 * t, segs: 3, caida: 1.05, quilla: 0.45, perfil: CINTURA, col: por(mez(H, C, rojo), 0.8), colPunta: por(mez(H, C, Math.min(1, rojo * 1.6)), 1.35), viento: 0.05 }); }
  for (let i = 0; i < 6; i++) hoja(M.tile('petalo'), { x: 0, y: 0.09, z: 0, rumbo: i * 1.05, elev: 1.2, largo: 0.10, ancho: 0.014, segs: 1, caida: 0, quilla: 0.6, plano: true, col: C, colPunta: [0.98, 0.72, 0.12], viento: 0.05 });
  return { M, alto: 0.4, copa: 0.4, flores };
}
/** Cuerno de alce: escudo pegado al tronco y astas grises que cuelgan. */
function cuerno(semilla) {
  const r = azarDe(semilla), M = new Malla();
  for (let i = 0; i < 4; i++) tarjeta(M.tile('espata'), 0.03 + i * 0.012, (i % 2) * 0.10 - 0.03, (i - 1.5) * 0.07, 1, 0.15, (i - 1.5) * 0.3, 0.17, 1.571 + r(), por([0.42, 0.40, 0.20], 0.8 + r() * 0.4), 0, [-0.3, 0, 0]);
  for (let i = 0; i < 8; i++) { const L = 0.50 + r() * 0.28; hoja(M.tile('cuerno'), { x: 0.05, y: 0.02, z: (r() - 0.5) * 0.14, rumbo: (i / 7 - 0.5) * 2.5, elev: 0.95 - (i % 3) * 0.55, largo: L, ancho: L * 0.42, segs: 4, caida: 2.0, quilla: 0.1, tuerce: (r() - 0.5) * 0.8, col: por([1.15, 1.18, 1.1], 0.85 + r() * 0.35), viento: 0.18 }); }
  return { M, alto: 0.7, copa: 0.6 };
}
/** Teléfono: trepadora de hoja acorazonada, verde con jaspe amarillo, que envuelve el tronco. Mide como para un tronco de 36 cm de radio. */
function telefono(semilla) {
  const r = azarDe(semilla), M = new Malla(), H = 3.4;
  for (let v = 0; v < 5; v++) { const a0 = v / 5 * TAU + r(), h = H * (0.6 + r() * 0.4), g = q => a0 + q * 1.1 + Math.sin(q * 5 + v) * 0.12; tubo(M.tile('tallo'), [0, 0.33, 0.66, 1].map(q => ({ x: Math.cos(g(q)) * 0.37, y: h * q, z: Math.sin(g(q)) * 0.37, r: 0.012 })), 3, { col: [0.8, 0.85, 0.45] });
    for (let k = 0; k < 13; k++) { const q = (k + r() * 0.6) / 13, a = g(q) + (k % 2 ? 0.16 : -0.16), L = (0.15 + 0.16 * q) * (0.85 + r() * 0.35), jaspe = r(); hoja(M.tile('espata'), { x: Math.cos(a) * 0.38, y: h * q, z: Math.sin(a) * 0.38, rumbo: a + (r() - 0.5) * 0.9, elev: 0.45 - r() * 0.5, largo: L, ancho: L * 0.44, segs: 2, caida: 1.3, quilla: 0.2, col: mez([0.10, 0.30, 0.055], [0.42, 0.50, 0.10], jaspe * jaspe * 0.9), viento: 0.12 }); } }
  return { M, alto: H, copa: 0.7 };
}
/** Bejuco: lianas con hoja que bajan del dosel. Se pone a la altura de la copa y cuelga cuatro metros. */
function bejuco(semilla) {
  const r = azarDe(semilla), M = new Malla();
  for (let i = 0; i < 4; i++) { const a = r() * TAU, d = r() * 0.7, x = Math.cos(a) * d, z = Math.sin(a) * d, L = 2.4 + r() * 2.0; M.tile('bejuco'); for (let k = 0; k < 2; k++) for (let q = 0; q < 2; q++) colgante(M, x, 4.2 - q * L / 2, z, a + k * 1.571, 0.36, L / 2, por([0.95, 1.0, 0.9], 0.8 + r() * 0.25), q ? 0.75 : 0.35); }
  return { M, alto: 4.2, copa: 0.9 };
}

/** Catálogo: [nombre, clase, variantes, (variante, det) => planta]. Los números al final del nombre son colores de la misma especie. */
export const NUEVAS = [
  ['areca', 'mata', 2, (v, d) => areca(1010 + v, d)], ['viajero', 'arbol', 2, (v, d) => viajero(1020 + v, d)], ['pandano', 'arbol', 2, (v, d) => pandano(1030 + v, d)], ['bambu', 'arbol', 2, (v, d) => bambu(1040 + v, d)], ['helechoArbor', 'arbol', 3, (v, d) => helechoArbor(1050 + v, d)],
  ['guarumo', 'arbol', 2, (v, d) => guarumo(1060 + v, d)], ['cafeto', 'mata', 2, (v, d) => cafeto(1070 + v, d)],
  ['agave', 'mata', 3, (v, d) => agave(1080 + v, d, v === 2)], ['nopal', 'mata', 2, (v, d) => nopal(1090 + v, d)], ['organo', 'arbol', 2, (v, d) => organo(1100 + v, d)], ['biznaga', 'chica', 2, v => biznaga(1110 + v)], ['rinonina', 'chica', 2, v => rinonina(1120 + v)], ['lirio', 'chica', 2, v => lirio(1130 + v)],
  ['adelfa0', 'mata', 1, (v, d) => adelfa(1140, d, 0)], ['adelfa1', 'mata', 1, (v, d) => adelfa(1141, d, 1)], ['ixora', 'mata', 2, (v, d) => ixora(1150 + v, d)], ['copaOro', 'mata', 1, (v, d) => copaOro(1160 + v, d)], ['floripondio', 'mata', 2, (v, d) => floripondio(1170 + v, d)], ['cordilina', 'mata', 2, (v, d) => cordilina(1180 + v, d, v)],
  ['baston', 'mata', 2, (v, d) => baston(1190 + v, d)], ['costus', 'mata', 1, (v, d) => costus(1200 + v, d)], ['costilla', 'mata', 2, (v, d) => costilla(1210 + v, d)], ['filodendro', 'mata', 2, (v, d) => filodendro(1220 + v, d)], ['anturio', 'chica', 2, v => anturio(1230 + v)], ['nido', 'chica', 2, v => nido(1240 + v)], ['papiro', 'chica', 2, v => papiro(1250 + v)], ['pina', 'chica', 2, v => pina(1260 + v)],
  ...[0, 1, 2].map(k => ['bromelia' + k, 'chica', 1, () => bromelia(1270 + k, k)]), ['cuerno', 'chica', 2, v => cuerno(1280 + v)], ['telefono', 'chica', 2, v => telefono(1290 + v)], ['bejuco', 'chica', 2, v => bejuco(1300 + v)],
];
