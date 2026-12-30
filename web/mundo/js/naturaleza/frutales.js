// RLR · Isla La Encantada — Ricardo López Reyero
// Los FRUTALES de la isla: limón, manzana verde, manzana roja, mandarina, toronja y aguacate. Aquí está todo lo que se decide de ellos:
//   · la regla: cada árbol tiene siempre 33 lugares para fruta. Arrancas una y ese lugar queda vacío; a los 3:33 ahí mismo empieza otra,
//     tarda 33 segundos en crecer y se puede volver a arrancar. FRUTAS, ESPERA y CRECE se escriben sólo aquí;
//   · el reloj, que es el de verdad: si te vas o la computadora se duerme, al volver cada fruta está donde debe;
//   · TIPOS: cómo se llama, cuánto mide y cómo es de perfil cada fruta, y el porte de su árbol;
//   · la receta del árbol (`frutal`), con las herramientas de malla.js. Devuelve también `frutas`: los 33 lugares, ya colgados de su rama.
// Dónde va cada árbol: `frutales` en data/mundo.json, y lo acomoda huerta.js. Cómo se pinta la fruta: fruta_glsl.js. Arrancar y comer: capa_frutales.js.
import { Malla, azarDe, lerp, mez, por, terna, tubo, tarjeta, rama } from './malla.js';

// ── La regla ────────────────────────────────────────────────────────────────────────────────
export const FRUTAS = 33;                                    // lugares por árbol, siempre
export const ESPERA = 3 * 60 + 33;                           // segundos entre arrancarla y que ahí mismo empiece otra
export const CRECE = 33;                                     // segundos que tarda en crecer
export const NUNCA = -1e7;                                   // «hora» de un lugar que tiene su fruta

/** Segundos desde que se arrancó, al milésimo. */
const edad = (ahora, corte) => Math.round((ahora - corte) * 1000) / 1000;
/** Qué tan crecida está: 0 = lugar vacío, 1 = lista. */
export const crecida = (ahora, corte) => { if (corte <= NUNCA) return 1; const u = (edad(ahora, corte) - ESPERA) / CRECE; return u <= 0 ? 0 : u >= 1 ? 1 : u; };
/** 'lista' · 'vacia' · 'creciendo' (desde el segundo 213.0 exacto). */
export const estado = (ahora, corte) => { if (corte <= NUNCA) return 'lista'; const s = edad(ahora, corte); return s < ESPERA ? 'vacia' : s < ESPERA + CRECE ? 'creciendo' : 'lista'; };

/** Segundos de reloj real desde que se abrió la isla. Nunca va para atrás; si el equipo se durmió, cuenta también lo dormido. Las pruebas lo adelantan o lo fijan. */
export class Reloj {
  constructor() { this.p0 = performance.now(); this.d0 = Date.now(); this.extra = 0; this.fijo = null; this.ultimo = 0; }
  ahora() {
    if (this.fijo !== null) return this.fijo;
    const p = (performance.now() - this.p0) / 1000, dormido = (Date.now() - this.d0) / 1000 - p; if (dormido > 2) { this.extra += dormido; this.d0 += dormido * 1000; }
    return this.ultimo = Math.max(this.ultimo, p + this.extra);
  }
  adelanta(s) { if (this.fijo !== null) this.fijo += s; else this.extra += s; }
  /** Detiene el reloj en `t` segundos (sin nada, lo echa a andar desde ahí). */
  fija(t = null) { const era = this.ahora(); this.fijo = t; if (t === null) { this.ultimo = 0; this.extra += era - (performance.now() - this.p0) / 1000 - this.extra; } }
}

// ── Las seis frutas ─────────────────────────────────────────────────────────────────────────
// perfil(t): de arriba (0, donde entra el rabito) a abajo (1) → [radio, altura], en metros. El orden de la lista es el número de cada tipo.
const gota = (x, a) => Math.exp(-(x / a) * (x / a));
const manzana = (R, alto, hombro) => t => { const a = Math.PI * t, s = Math.sin(a), c = Math.cos(a); return [R * Math.pow(s, 0.86) * (1 + hombro * c), R * alto * c - R * 0.40 * gota(a, 0.42) + R * 0.20 * gota(Math.PI - a, 0.34)]; };
export const TIPOS = [
  { id: 'limon', planta: 'frutalLimon', fruta: 'limón', la: 'el limón', una: 'un limón', arbol: 'limonero', tallo: 0.022, hoja: [0.088, 0.040], flor: 0, tinte: [0.62, 0.42, 0.02],
    perfil: t => { const a = Math.PI * t, c = Math.cos(a), s = Math.sin(a); return [0.0325 * Math.pow(s, 0.94) * (1 - 0.05 * c), 0.0385 * c + 0.0045 * gota(a, 0.36) - 0.0115 * gota(Math.PI - a, 0.40)]; } },
  { id: 'manzanaVerde', planta: 'frutalManzanaVerde', fruta: 'manzana verde', la: 'la manzana', una: 'una manzana verde', arbol: 'manzano', tallo: 0.028, hoja: [0.072, 0.040], flor: 1, tinte: [0.21, 0.31, 0.02], perfil: manzana(0.0405, 0.90, 0.075) },
  { id: 'manzanaRoja', planta: 'frutalManzanaRoja', fruta: 'manzana roja', la: 'la manzana', una: 'una manzana roja', arbol: 'manzano', tallo: 0.026, hoja: [0.072, 0.040], flor: 1, tinte: [0.30, 0.012, 0.010], perfil: manzana(0.0415, 0.93, 0.105) },
  { id: 'mandarina', planta: 'frutalMandarina', fruta: 'mandarina', la: 'la mandarina', una: 'una mandarina', arbol: 'mandarino', tallo: 0.018, hoja: [0.074, 0.030], flor: 0, tinte: [0.60, 0.155, 0.004],
    perfil: t => { const a = Math.PI * t, c = Math.cos(a), s = Math.sin(a); return [0.0375 * Math.pow(s, 0.84), 0.0268 * c + 0.0050 * gota(a, 0.30) - 0.0035 * gota(a, 0.10) + 0.0048 * gota(Math.PI - a, 0.36)]; } },
  { id: 'toronja', planta: 'frutalToronja', fruta: 'toronja', la: 'la toronja', una: 'una toronja', arbol: 'toronjo', tallo: 0.030, hoja: [0.118, 0.062], flor: 0, tinte: [0.62, 0.32, 0.04],
    perfil: t => { const a = Math.PI * t, c = Math.cos(a), s = Math.sin(a); return [0.0590 * Math.pow(s, 0.93) * (1 - 0.03 * c), 0.0535 * c - 0.0030 * gota(a, 0.22) + 0.0030 * gota(Math.PI - a, 0.25)]; } },
  { id: 'aguacate', planta: 'frutalAguacate', fruta: 'aguacate', la: 'el aguacate', una: 'un aguacate', arbol: 'aguacate', tallo: 0.085, hoja: [0.165, 0.062], flor: 2, tinte: [0.045, 0.075, 0.028],
    perfil: t => { const a = Math.PI * t, c = Math.cos(a), s = Math.sin(a), k = 0.5 + 0.5 * c; return [0.0375 * Math.pow(s, 0.90) * (1 - 0.40 * Math.pow(k, 1.15)), 0.0555 * c]; } },
];
export const NOMBRE_DE = Object.fromEntries(TIPOS.map((t, k) => [t.id, k]));

export const PASOS = 33;                                     // muestras del perfil que lee la gráfica
/** El perfil de todas las frutas en una tabla: [radio, altura (0 = donde entra el rabito), normal hacia afuera, normal hacia arriba] × PASOS × 6. */
export function tablaPerfiles() {
  const T = new Float32Array(PASOS * TIPOS.length * 4);
  TIPOS.forEach((q, k) => {
    const y0 = q.perfil(0)[1], e = 1e-3; let r = 0, arr = -9, aba = 9;
    for (let i = 0; i < PASOS; i++) {
      const t = i / (PASOS - 1), p = q.perfil(t), a = q.perfil(Math.max(0, t - e)), b = q.perfil(Math.min(1, t + e)), dr = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dr, dy) || 1, o = (k * PASOS + i) * 4, polo = i === 0 || i === PASOS - 1;
      T[o] = polo ? 0 : p[0]; T[o + 1] = p[1] - y0; T[o + 2] = polo ? 0 : -dy / l; T[o + 3] = polo ? (i ? -1 : 1) : dr / l; r = Math.max(r, p[0]); arr = Math.max(arr, p[1] - y0); aba = Math.min(aba, p[1] - y0);
    }
    q.radio = r; q.arriba = arr; q.abajo = aba;               // medidas, de paso
  });
  return T;
}
tablaPerfiles();

// ── El árbol ────────────────────────────────────────────────────────────────────────────────
// H alto · h0 a qué altura se abre · rx medio ancho · falda: hasta dónde bajan las hojas · tam: cuánto mide cada ramita (metros) · ramitas por penacho ·
// bulto: tamaño de los penachos · cuelga: cuánto se vence la ramita · junta: probabilidad de que la fruta salga pegada a otra (racimo) · aire: separación entre frutas
const PORTE = {
  limon: { H: [2.7, 3.0], h0: 0.52, rx: [1.28, 1.42], falda: 0.72, rt: 0.062, brazos: 5, pen: [8, 8, 5], bulto: 0.46, tam: 0.50, ramitas: 14, hojas: 'ramaCitrico', col: [1.14, 1.10, 0.92], corteza: 'lisa', colT: [0.66, 0.64, 0.54], cuelga: 0.20, brote: 0.16, junta: 0.30, aire: 0.15 },
  mandarina: { H: [2.6, 2.95], h0: 0.46, rx: [1.16, 1.30], falda: 0.64, rt: 0.060, brazos: 5, pen: [8, 8, 6], bulto: 0.44, tam: 0.43, ramitas: 16, hojas: 'ramaCitrico', col: [0.84, 0.98, 0.78], corteza: 'lisa', colT: [0.62, 0.60, 0.50], cuelga: 0.26, brote: 0.05, junta: 0.34, aire: 0.15 },
  toronja: { H: [3.4, 3.8], h0: 0.66, rx: [1.55, 1.75], falda: 0.74, rt: 0.085, brazos: 5, pen: [9, 9, 6], bulto: 0.56, tam: 0.66, ramitas: 14, hojas: 'ramaCitrico', col: [0.92, 1.04, 0.84], corteza: 'lisa', colT: [0.62, 0.60, 0.52], cuelga: 0.24, brote: 0.06, junta: 0.62, aire: 0.24 },
  manzanaVerde: { H: [3.1, 3.5], h0: 0.72, rx: [1.34, 1.50], falda: 0.86, rt: 0.070, brazos: 4, pen: [7, 8, 6], bulto: 0.42, tam: 0.46, ramitas: 12, hojas: 'ramaManzano', col: [1.02, 1.04, 0.92], corteza: 'oscura', colT: [0.86, 0.98, 1.06], cuelga: 0.16, brote: 0.08, junta: 0.24, aire: 0.17, abierto: 0.30 },
  manzanaRoja: { H: [3.0, 3.35], h0: 0.66, rx: [1.42, 1.58], falda: 0.84, rt: 0.074, brazos: 5, pen: [8, 8, 5], bulto: 0.43, tam: 0.46, ramitas: 12, hojas: 'ramaManzano', col: [0.90, 0.98, 0.84], corteza: 'oscura', colT: [0.78, 0.88, 0.96], cuelga: 0.18, brote: 0.05, junta: 0.24, aire: 0.17, abierto: 0.30 },
  aguacate: { H: [4.1, 4.5], h0: 0.80, rx: [1.55, 1.72], falda: 0.95, rt: 0.092, brazos: 5, pen: [8, 9, 9], bulto: 0.55, tam: 0.74, ramitas: 13, hojas: 'ramaAguacate', col: [0.98, 1.04, 0.92], corteza: 'rugosa', colT: [0.80, 0.84, 0.84], cuelga: 0.32, brote: 0.10, junta: 0.36, aire: 0.20 },
};
const AUREO = 2.39996;
export const LUGAR = 8;                                      // números por lugar: x, y, z, viento, giro, ladeo, talla, luz

const LUGARES = new Map();                                    // los mismos 33 lugares para todos los detalles del mismo árbol
function frutal(semilla, tipo, det) {
  const T = TIPOS[tipo], o = PORTE[T.id], r = azarDe(semilla), rd = azarDe(semilla * 17 + 3), M = new Malla(); M.menuda = true;
  const vence = M.medio ? Math.min(0.2, o.cuelga) : o.cuelga;                              // de lejos cada ramita va en una sola pieza: el doblez ya no se nota
  const H = lerp(o.H[0], o.H[1], r()), rx = lerp(o.rx[0], o.rx[1], r()), gi = r() * 6.283, ix = Math.cos(gi) * 0.10, iz = Math.sin(gi) * 0.10, yM = lerp(o.falda, H, 0.46);
  // Penachos: en la falda, a media altura y arriba. La copa sale dispareja: unos se asoman, otros se quedan adentro
  const pen = [], lob = r() * 6.283, sobre = (a, y) => { const q = y < yM ? (yM - y) / (yM - o.falda + 0.35) : (y - yM) / (H - yM + 0.12); return rx * Math.sqrt(Math.max(0.05, 1 - q * q)) * (1 + 0.09 * Math.sin(a * 2 + lob) + 0.07 * Math.sin(a * 3 - lob)); };
  o.pen.forEach((n, piso) => {
    for (let i = 0; i < n; i++) {
      const a = piso * 0.7 + i / n * 6.283 + (r() - 0.5) * 0.62, y = [lerp(o.falda + 0.26, o.falda + 0.52, r()), lerp(yM - 0.30, yM + (H - yM) * 0.42, r()), lerp(yM + (H - yM) * 0.55, H - 0.28, r())][piso], b = o.bulto * (0.80 + r() * 0.42);
      const R = Math.max(0.12, sobre(a, y) - b * 0.72) * (piso === 2 ? 0.55 + 0.45 * r() : 0.90 + 0.16 * r()); pen.push({ x: ix + Math.cos(a) * R, y, z: iz + Math.sin(a) * R, b, a, piso, t: r() });
    }
  });
  for (let i = 0; i < 4; i++) { const a = lob + i * 1.571 + r(), y = lerp(o.falda + 0.55, yM + 0.35, r()), R = sobre(a, y) * (o.abierto ? 0.62 : 0.52); pen.push({ x: ix + Math.cos(a) * R, y, z: iz + Math.sin(a) * R, b: o.bulto * 0.95, a, piso: 1, t: r() * 0.5 }); }      // relleno: que entre la falda y la copa no quede un hueco
  pen.push({ x: ix * 1.4, y: H - 0.16, z: iz * 1.4, b: o.bulto * 0.80, a: r() * 6.283, piso: 2, t: r() });
  const ct = terna(o.colT), C = [ix, yM, iz];
  // Madera: tronco corto con su pie, brazos que salen de la cruz y se abren, y una rama para cada penacho
  if (det) {
    const h0 = o.h0, nudo = { x: ix * 0.5, y: h0, z: iz * 0.5 };
    tubo(M.tile(o.corteza), [{ x: 0, y: -0.18, z: 0, r: o.rt * 1.75, l: 0.35 }, { x: 0.004, y: 0.05, z: 0, r: o.rt * 1.28, l: 0.22 }, { x: ix * 0.10, y: h0 * 0.45, z: iz * 0.12, r: o.rt * 1.02 }, { ...nudo, r: o.rt * 1.10 }, { x: ix * 0.7, y: h0 + 0.16, z: iz * 0.7, r: o.rt * 0.62 }], 9, { vm: 0.8, col: ct, costillas: 5, fase: gi });
    const codos = [];
    for (let i = 0; i < o.brazos; i++) {
      const a = gi + i / o.brazos * 6.283 + (r() - 0.5) * 0.5, L = rx * (0.50 + r() * 0.16), alto = lerp(yM + 0.30, H - 0.55, 0.25 + r() * 0.6), g = o.rt * (0.62 + r() * 0.14), pts = [], abre = 0.62 + r() * 0.25;
      for (let k = 0; k <= 5; k++) { const t = k / 5, e = Math.pow(t, abre), s = Math.sin(t * 5.5 + i * 2.3) * 0.085 * t; pts.push({ x: nudo.x + Math.cos(a) * L * e - Math.sin(a) * s, y: h0 - 0.05 + (alto - h0) * Math.pow(t, 1.25) + 0.05 * t, z: nudo.z + Math.sin(a) * L * e + Math.cos(a) * s, r: g * (1 - 0.70 * t), w: 0.06 * t * t }); }
      tubo(M, pts, 6, { vm: 0.8, col: por(ct, 0.94) }); for (let k = 1; k <= 5; k++) codos.push(pts[k]);
    }
    for (const p of pen) {                                    // la rama nace del codo que le queda mejor: más adentro y más abajo que el penacho (la falda, al revés: baja)
      let m = codos[0], dm = 1e9; for (const c of codos) { const d = (c.x - p.x) ** 2 + (c.z - p.z) ** 2 + (c.y - p.y) ** 2 * (c.y > p.y ? 0.8 : 1.3); if (d < dm) { dm = d; m = c; } }
      const g = Math.max(0.010, Math.min(m.r * 0.62, 0.012 + Math.sqrt(dm) * 0.012)), x = lerp(m.x, p.x, 0.5), z = lerp(m.z, p.z, 0.5), y = lerp(m.y, p.y, 0.5) + (p.y < m.y ? 0.07 : -0.05);
      tubo(M, [{ x: m.x, y: m.y, z: m.z, r: g, w: m.w }, { x, y, z, r: g * 0.74, w: 0.10 }, { x: p.x, y: p.y, z: p.z, r: g * 0.40, w: 0.20 }], 4, { vm: 0.6, col: mez(por(ct, 0.72), [0.50, 0.48, 0.34], 0.35) }); p.w = 0.20;
    }
  } else tubo(M.tile(o.corteza), [{ x: 0, y: -0.2, z: 0, r: o.rt * 1.3 }, { x: ix * 0.7, y: yM, z: iz * 0.7, r: o.rt * 0.7 }], 3, { vm: 0.8, col: por(ct, 0.85) });

  // Los 33 lugares, colgados de la orilla de los penachos, entre la rodilla y donde alcanza la mano. Se escogen lejos unos de otros, y algunos en racimo.
  const sabidos = LUGARES.get(semilla), frutas = sabidos || [], rf = azarDe(semilla * 29 + 11), D = T.radio * 2, largo = T.tallo - T.abajo;
  const hueco = (x, y, z) => { let d = 9; for (const f of frutas) d = Math.min(d, Math.hypot(f[0] - x, (f[1] - y) * 0.9, f[2] - z)); return d; };
  for (let k = 0; k < FRUTAS && !sabidos; k++) {
    let mejor = null, nota = -9; const enRacimo = frutas.length && rf() < o.junta, base = enRacimo ? frutas[frutas.length - 1 - (rf() * Math.min(3, frutas.length) | 0)] : null;
    for (let q = 0; q < 420; q++) {
      let x, y, z, p;
      if (base && q < 90) { p = pen[base[8]]; const a = rf() * 6.283, d = D * (1.04 + rf() * 0.25); x = base[0] + Math.cos(a) * d; z = base[2] + Math.sin(a) * d; y = base[1] + (rf() - 0.5) * D * 1.7; }
      else { p = pen[rf() * pen.length | 0]; const a = p.a + (rf() - 0.5) * 2.6, e = -0.80 + rf() * 1.25, c = Math.sqrt(Math.max(0, 1 - e * e * 0.8)), b = p.b * (0.95 + rf() * 0.28); x = p.x + Math.cos(a) * c * b; z = p.z + Math.sin(a) * c * b; y = p.y + e * b * 0.82; }
      const cy = y - T.tallo + (T.arriba + T.abajo) / 2; if (cy < 0.99 || cy > 2.30) continue;
      const h = hueco(x, y, z); if (h < D * 1.02) continue;
      let tapa = 0; for (const c of pen) if (c !== p) { const d = Math.hypot(c.x - x, c.y - cy, c.z - z) / c.b; if (d < 0.95) tapa += 0.95 - d; }            // que no quede enterrada en el penacho vecino
      const fuera = Math.hypot(x - ix, z - iz) / sobre(Math.atan2(z - iz, x - ix), cy);                                                                              // que se asome
      const v = (base && q < 90 ? 1.9 : Math.min(h, o.aire * 1.9) / (o.aire * 1.9)) - tapa * 1.5 + Math.min(1.12, fuera) * 1.2 + rf() * 0.06; if (v > nota) { nota = v; mejor = [x, y, z, 0.24, rf() * 6.283, (rf() - 0.5) * 0.42, 0.90 + rf() * 0.20, Math.min(1, 0.70 + 0.34 * Math.max(0, fuera - 0.3)), pen.indexOf(p)]; }
      if (q > 140 && nota > 1.9) break;
    }
    if (!mejor) throw new Error(`[frutales] a ${T.arbol} no le cupo la fruta ${k + 1}`);
    frutas.push(mejor);
  }
  LUGARES.set(semilla, frutas);

  /** ¿Esta ramita taparía una fruta vista desde afuera? Al árbol cargado la fruta se le asoma. */
  const estorba = (x, y, z, dx, dy, dz, s) => { if (M.medio) s *= M.crece; for (const f of frutas) { const a = Math.atan2(f[2] - iz, f[0] - ix), ca = Math.cos(a), sa = Math.sin(a), cy = f[1] - T.tallo + T.abajo * 0.5; for (const t of [0.45, 0.75, 1.0]) { const ex = x + dx * s * t - f[0], ey = y + dy * s * t - cy, ez = z + dz * s * t - f[2], l = ex * ca + ez * sa; if (l > -0.02 && l < 0.75 && Math.hypot(ex - ca * l, ey, ez - sa * l) < T.radio + s * 0.34) return true; } } return false; };
  // Hojas
  const ch = o.col, tono = t => [ch[0] * (0.90 + t * 0.24), ch[1] * (0.95 + t * 0.10), ch[2] * (1.06 - t * 0.2)];
  if (!det) {                                                 // silueta: una rama grande por penacho, y la fruta como puntos de color (para verla de lejos no hace falta más)
    M.tile(o.hojas);
    const n = pen.length; for (let i = 0; i < n; i++) { if (i % 3 === 2 && !M.minima) continue; const p = pen[i], dx = Math.cos(p.a), dz = Math.sin(p.a), k = 0.60 + 0.20 * Math.max(0, (p.y - yM) / (H - yM)) + p.t * 0.12; tarjeta(M, lerp(ix, p.x, 0.92), p.y, lerp(iz, p.z, 0.92), dx + (rd() - 0.5) * 0.5, (p.y - yM) * 0.9 + 0.25, dz + (rd() - 0.5) * 0.5, p.b * 1.36, rd() * 6.283, por(tono(p.t), k), 0, C); }
    M.ligera = M.i.slice(); if (!M.minima) { M.tile('liso'); const cta = M.nivel; for (let k = 0; k < FRUTAS; k += 2) { const f = frutas[k], a = Math.atan2(f[2] - iz, f[0] - ix); tarjeta(M, f[0] + Math.cos(a) * 0.10, f[1] - T.tallo - T.radio, f[2] + Math.sin(a) * 0.10, Math.cos(a), 0.15, Math.sin(a), T.radio * 1.25, 0.6, T.tinte, 0, C); } M.nivel = cta; }
  } else {

    for (const p of pen) {
      const cc = tono(p.t), cn = [lerp(C[0], p.x, 0.55), lerp(C[1], p.y - 0.25, 0.55), lerp(C[2], p.z, 0.55)], sx = Math.cos(p.a), sz = Math.sin(p.a), sube = (p.y - yM) / (H - yM);
      M.tile(o.hojas);
      for (let i = 0; i < o.ramitas; i++) {
        const e = 1 - 1.75 * (i + rd()) / o.ramitas, a = i * AUREO + p.t * 6, q = Math.sqrt(Math.max(0, 1 - e * e)); let dx = Math.cos(a) * q + sx * 0.62, dy = e * 0.72 + 0.16 + sube * 0.25, dz = Math.sin(a) * q + sz * 0.62; const l = Math.hypot(dx, dy, dz) || 1; dx /= l; dy /= l; dz /= l;
        const s = o.tam * (0.74 + rd() * 0.42), hacia = p.b * (0.16 + rd() * 0.26), x = p.x + dx * hacia, y = p.y + dy * hacia * 0.9, z = p.z + dz * hacia, fx = x + dx * s - ix, fz = z + dz * s - iz, fuera = Math.min(1.08, Math.hypot(fx, fz) / sobre(Math.atan2(fz, fx), Math.min(H - 0.02, y + dy * s)));
        if (y + dy * s < o.falda - 0.12) { dy = Math.max(dy, 0.04); }
        if (estorba(x, y, z, dx, dy, dz, s)) { rd(); rd(); rd(); continue; }
        const luz = (0.44 + 0.50 * fuera * fuera) * (0.84 + 0.16 * Math.max(-0.4, Math.min(1, sube + dy * 0.5))) * (0.88 + rd() * 0.24), tierna = rd() < o.brote && fuera > 0.7 ? [1.55, 1.36, 0.80] : [1, 1, 1];
        rama(M, x, y, z, dx, dy, dz, s, (rd() + rd() - 1) * 1.25, [cc[0] * luz * tierna[0], cc[1] * luz * tierna[1], cc[2] * luz * tierna[2]], 0.34, cn, { hondo: 0.58, vence, segs: 2 });
      }
      if (!M.medio) for (let i = 0; i < 2; i++) { const a = p.a + 3.14 + (rd() - 0.5) * 2.4; rama(M, p.x, p.y, p.z, Math.cos(a), 0.3 + rd() * 0.5, Math.sin(a), o.tam * 0.9, rd() * 3, por(cc, 0.34), 0.25, cn, { hondo: 0.7, vence, segs: 1 }); }      // adentro, en penumbra: por los claros se ven hojas y madera, no el otro lado
    }
    M.tile(o.corteza); for (const f of frutas) { const p = pen[f[8]]; if (!M.medio) tubo(M, [{ x: lerp(p.x, f[0], 0.18), y: p.y, z: lerp(p.z, f[2], 0.18), r: 0.0065, w: 0.21 }, { x: lerp(p.x, f[0], 0.72), y: lerp(p.y, f[1], 0.60) + 0.035, z: lerp(p.z, f[2], 0.72), r: 0.0045, w: 0.23 }, { x: f[0], y: f[1], z: f[2], r: 0.0030, w: f[3] }], 3, { vm: 0.5, col: mez(por(ct, 0.6), [0.40, 0.46, 0.22], 0.6) }); }      // la ramita de la que cuelga cada fruta
    M.tile(o.hojas); if (!M.medio) for (const f of frutas) { const p = pen[f[8]], a = Math.atan2(f[2] - iz, f[0] - ix) + (rd() - 0.5) * 1.2, x = lerp(p.x, f[0], 0.55), y = lerp(p.y, f[1], 0.45) + 0.04, z = lerp(p.z, f[2], 0.55); rama(M, x, y, z, Math.cos(a) * 0.8 + (f[0] - x) * 2, 0.22 + rd() * 0.35, Math.sin(a) * 0.8 + (f[2] - z) * 2, o.tam * (0.50 + rd() * 0.16), (rd() - 0.5) * 0.9, por(tono(p.t), 0.88 + rd() * 0.2), 0.24, [lerp(C[0], x, 0.5), y - 0.5, lerp(C[2], z, 0.5)], { hondo: 0.7, vence: 0.10, segs: 1 }); }      // y sus hojas, por encima: ninguna cuelga de un palo pelón
  }
  return { M, alto: H, copa: rx + 0.15, tronco: 0.135, frutas };
}

/** Para el catálogo de flora.js: dos formas de cada árbol. */
export const FRUTALES = TIPOS.map((t, k) => [t.planta, 'arbol', 2, (v, d) => frutal(2100 + k * 10 + v, k, d)]);
