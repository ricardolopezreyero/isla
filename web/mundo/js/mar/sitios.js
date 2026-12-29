// RLR · Isla La Encantada — Ricardo López Reyero
// La forma del arrecife: dónde hay piedra viva, qué tan alta, dónde arena, dónde pradera de pasto y dónde camas de rodolitos;
// y los sitios de buceo con nombre, con sus grandes bancos de peces. Sólo cuentas: aquí no se dibuja nada.
// En esta costa el arrecife crece sobre «barras»: lomos de basalto que salen de la playa mar adentro, con canales de arena entre
// uno y otro. Frente a la playa principal se nada por esos canales, con el coral a los dos lados.
//   relieve(e, n, h)   metros de piedra sobre la arena; negativo = la falda, ya enterrada
//   roca(e, n, h)      lo mismo, pero 0 donde es arena                       pradera / cama (e, n, h, piedra)   0…1
//   COLECCION          el rincón con los corales y peces de otros mares: el único lugar donde crecen
//   Mover un sitio: su e, n. Que haya más o menos piedra: `alto` y `radio`. Los bancos de peces usan los modos de especies.js.
import * as THREE from 'three';
import { D, altura } from '../nucleo/datos.js';
import { deBoca } from './fondo_traza.js';

const TAU = Math.PI * 2, _RLR = 'Ricardo López Reyero';
function hash2(i, j) { let h = Math.imul(i, 374761393) + Math.imul(j, 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
export function ruido(x, y) {
  const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  const a = hash2(i, j), b = hash2(i + 1, j), c = hash2(i, j + 1), d = hash2(i + 1, j + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
export function fbm(x, y, oct = 3) { let s = 0, a = 0.5, t = 0; for (let k = 0; k < oct; k++) { s += a * ruido(x, y); t += a; x = x * 2.03 + 7.1; y = y * 2.03 + 3.7; a *= 0.5; } return s / t; }
export const sm = (a, b, x) => { let t = (x - a) / (b - a); t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); };

// ── Los sitios ──────────────────────────────────────────────────────────────────────────────────────────────
//   alto: metros de piedra   barras: 1 = lomos y canales, 0 = bolos sueltos   claro: radio de arena despejada al centro
//   bancos: [especie, modo, { n, radio, alto, vel, sobre: metros sobre el fondo, sup: metros bajo la superficie, dx, dn: metros desde el centro }]
export const SITIOS = [
  { id: 'jardin', nombre: 'Jardín de la Encantada', nota: 'Snorkel frente a la playa principal', e: 46, n: -1476, radio: 104, alto: 1.75, barras: 1, claro: 0, bancos: [
    ['pargoRayado', 'nube', { sobre: 0.8, n: 110, radio: 4.2, alto: 1.3, dx: -10, dn: 14 }], ['cirujano', 'banco', { sobre: 1.3, n: 70, radio: 17, vel: 0.55, ancho: 1.6 }],
    ['burro', 'nube', { sobre: 0.8, n: 70, radio: 3.8, alto: 1.4, dx: 16, dn: -22 }], ['sargento', 'nube', { sobre: 0.9, n: 60, radio: 4, alto: 1.2, dx: 6, dn: 34 }], ['sardina', 'banco', { sup: 0.75, n: 420, radio: 13, vel: 0.8, ancho: 1.1, dx: -14, dn: 44, amp: 0.15 }],
    ['pampano', 'banco', { sup: 0.8, n: 26, radio: 16, vel: 0.9, ancho: 1, dx: 8, dn: 62, amp: 0.1 }], ['burroBandera', 'nube', { sobre: 0.7, n: 34, radio: 2.6, alto: 1, dx: -22, dn: -10 }], ['castaneta', 'nube', { sobre: 1.2, n: 90, radio: 5, alto: 1, dx: 24, dn: 10 }],
    // los que reciben a quien entra por la playa
    ['sargento', 'nube', { sobre: 0.7, n: 80, radio: 4.2, alto: 1.2, dx: -18, dn: 41 }], ['burroBandera', 'nube', { sobre: 0.7, n: 44, radio: 2.8, alto: 0.9, dx: -6, dn: 38 }], ['chopa', 'nube', { sobre: 0.8, n: 34, radio: 3.2, alto: 0.9, dx: 12, dn: 47 }], ['cirujano', 'banco', { sobre: 0.9, n: 60, radio: 10, vel: 0.5, ancho: 1.1, dx: -12, dn: 45 }], ['pargoRayado', 'nube', { sobre: 0.7, n: 90, radio: 3.4, alto: 1, dx: -32, dn: 30 }],
    ['tortuga', 'ronda', { sobre: 1.6, n: 2, radio: 19, vel: 0.42, amp: 0.4, dn: 20 }], ['carey', 'ronda', { sobre: 1.2, n: 1, radio: 9, vel: 0.35, amp: 0.3, dx: 20, dn: -6 }], ['aguila', 'ronda', { sobre: 1.5, n: 3, radio: 30, vel: 0.95, amp: 0.2, dn: -30 }],
    ['angel', 'ronda', { sobre: 1.1, n: 5, radio: 8, vel: 0.33, dx: 4, dn: 6 }], ['barbero', 'nube', { sobre: 1.3, n: 20, radio: 2, alto: 1, dx: 10, dn: 24 }], ['idolo', 'ronda', { sobre: 1.1, n: 5, radio: 9, vel: 0.4, dx: -8, dn: 28 }], ['loro', 'ronda', { sobre: 1.1, n: 5, radio: 13, vel: 0.5 }],
    ['lobo', 'ronda', { sup: 1.0, n: 3, radio: 15, vel: 1.6, amp: 0.45, dx: 30, dn: -52, exc: 0.7 }], ['jardinera', 'jardin', { sobre: 0, n: 60, radio: 5, dx: -34, dn: 34 }],
    // estación de limpieza: la cabrilla se queda quieta y los barberos la revisan
    ['cabrilla', 'nube', { sobre: 1.5, n: 1, radio: 0.05, alto: 0.1, dx: -4, dn: 46 }], ['barbero', 'nube', { sobre: 1.4, n: 7, radio: 0.75, alto: 0.7, dx: -4, dn: 46 }]] },
  { id: 'carrusel', nombre: 'El Carrusel de Jureles', nota: 'El gran cardumen que gira', e: 16, n: -1606, radio: 44, alto: 1.6, barras: 0, claro: 15, bancos: [
    ['jurel', 'tornado', { sobre: 0.9, columna: 2.0, n: 560, r0: 2.6, r1: 9.5, vel: 1.25, sentido: 1 }], ['pargo', 'banco', { sobre: 1.7, n: 50, radio: 19, vel: 0.6, ancho: 1.5 }],
    ['jardinera', 'jardin', { sobre: 0, n: 90, radio: 8, dx: 3, dn: 4 }], ['golfina', 'ronda', { sobre: 2.4, n: 1, radio: 20, vel: 0.45, amp: 0.7 }], ['latigo', 'posado', { sobre: 0.035, n: 2, radio: 5, dx: 6, dn: -7 }], ['puntaBlanca', 'ronda', { sobre: 0.9, n: 2, radio: 15, vel: 0.75, amp: 0.2 }], ['rabirrubia', 'nube', { sobre: 2, n: 60, radio: 4, alto: 1.4, dx: 20, dn: 8 }]] },
  { id: 'pared', nombre: 'La Pared del Sur', nota: 'Buceo en el borde del mar abierto', e: 142, n: -1672, radio: 70, alto: 3.1, barras: 0, claro: 0, bancos: [
    ['jurel', 'tornado', { sobre: 2.5, columna: 5.5, n: 700, r0: 3.5, r1: 12, vel: 1.35, sentido: -1, dn: -18 }], ['pargo', 'banco', { sobre: 3.4, n: 90, radio: 25, vel: 0.65, ancho: 2, exc: 0.5 }], ['barracuda', 'banco', { sobre: 5, n: 60, radio: 20, vel: 0.5, ancho: 2.4, dn: -6 }],
    ['rabirrubia', 'nube', { sobre: 3.6, n: 120, radio: 7, alto: 2.4, dn: 14, dx: 6 }], ['pargoRayado', 'nube', { sobre: 2.4, n: 90, radio: 5, alto: 1.6, dn: 16, dx: -14 }], ['cirujano', 'banco', { sobre: 3, n: 46, radio: 15, vel: 0.5, ancho: 1.4, dn: 14 }],
    ['manta', 'ronda', { prof: 6.5, n: 2, radio: 34, vel: 1.1, amp: 1.2, dn: -26, exc: 0.55 }], ['mobula', 'banco', { prof: 3.4, n: 34, radio: 40, vel: 1.5, ancho: 3, dn: -34, exc: 0.6 }], ['ballena', 'ronda', { prof: 6, n: 1, radio: 62, vel: 0.9, amp: 0.8, dn: -58, exc: 0.45 }], ['golfina', 'ronda', { sobre: 4, n: 1, radio: 22, vel: 0.42, amp: 1.2, dn: 6 }],
    ['mero', 'ronda', { sobre: 2.6, n: 2, radio: 9, vel: 0.22, amp: 0.2, dn: 8 }], ['puntaBlanca', 'ronda', { sobre: 2.8, n: 3, radio: 18, vel: 0.8, amp: 0.3, dn: 2 }], ['angelCortes', 'ronda', { sobre: 2.6, n: 4, radio: 9, vel: 0.33, dn: 12 }], ['idolo', 'ronda', { sobre: 2.6, n: 6, radio: 8, vel: 0.4, dn: 16 }]] },
  { id: 'nautico', nombre: 'Bajo del Náutico', nota: 'Jardín de coral al oriente de la marina', e: 1095, n: -1176, radio: 62, alto: 1.9, barras: 0.4, claro: 0, bancos: [
    ['burro', 'nube', { sobre: 0.9, n: 90, radio: 4, alto: 1.3, dx: -8, dn: 6 }], ['pargo', 'banco', { sobre: 1.6, n: 60, radio: 18, vel: 0.62, ancho: 1.7 }], ['sargento', 'nube', { sobre: 1, n: 60, radio: 5, alto: 1.2, dx: 12, dn: -10 }], ['cirujano', 'banco', { sobre: 1.3, n: 40, radio: 13, vel: 0.5, ancho: 1.3 }],
    ['tortuga', 'ronda', { sobre: 1.6, n: 2, radio: 21, vel: 0.42, amp: 0.4 }], ['aguila', 'ronda', { sobre: 1.6, n: 2, radio: 26, vel: 0.9, amp: 0.3 }], ['barbero', 'nube', { sobre: 1.4, n: 24, radio: 2, alto: 1, dx: 4, dn: 10 }], ['loroJorobado', 'ronda', { sobre: 1.2, n: 4, radio: 15, vel: 0.5 }], ['tiburonGata', 'posado', { sobre: 0.14, n: 1, radio: 1, dx: -22, dn: 12, limpio: 1 }]] },
];

/** El «jardín de coral»: una plataforma baja, con su anillo de arena, donde viven las especies marcadas `lejos` en especies.js
 *  (Caribe e Indo-Pacífico). Va al centro de un cuadro de 16 m de la siembra (e y n terminan en 8 al dividir entre 16): así es una sola pieza. */
export const COLECCION = { nombre: 'Jardín de Coral', nota: 'Pez payaso, almeja gigante y corales de otros mares', e: 40, n: -1464, radio: 6.6, alto: 0.55, bancos: [
  ['cirujanoAmarillo', 'ronda', { sobre: 1.0, n: 9, radio: 4.2, vel: 0.36, amp: 0.25 }], ['cromisAzul', 'abrigo', { sobre: 1.15, n: 60, radio: 1.7, alto: 0.7, dx: -1.6, dn: 1.2 }], ['anthias', 'nube', { sobre: 1.2, n: 46, radio: 2, alto: 0.6, dx: 2, dn: -1.4 }]] };

// ── La piedra ───────────────────────────────────────────────────────────────────────────────────────────────
const ENTERRADA = -0.12;
/** Metros de piedra viva sobre la arena en un punto del mapa cuyo fondo está a la altura h (negativa bajo el agua). Nace con
 *  pendiente suave y sigue un poco por debajo de la arena: así la orilla sale redonda y no en dientes de sierra. */
export function relieve(e, n, h) {
  if (deBoca(e, -n) < 3) return -1;                      // aquí la piedra la pone fondo_obrero.js
  if (h > -1.75 || h < -34) return ENTERRADA;
  let m = 0, alto = 1.3, barras = 0;
  const lag = 1 - sm(-7, -8.5, h);
  if (lag > 0) { const k = fbm(e * 0.0105 + 11.3, n * 0.0105 - 4.1, 3); if (k > 0.5) m = lag * sm(0.50, 0.58, k); }                 // manchones de la laguna
  const cre = sm(-5.5, -7.5, h) * (1 - sm(-24, -33, h)); if (cre > m) { m = cre; alto = 2.3; }                                      // el borde donde la laguna cae al mar abierto
  for (const s of SITIOS) {
    const r = Math.hypot(e - s.e, n - s.n); if (r >= s.radio) continue;
    const w = 1 - sm(0.8 * s.radio, s.radio, r), libre = s.claro ? sm(s.claro, s.claro + 5, r + (ruido(e * 0.2, n * 0.2) - 0.5) * 5) : 1;
    if (s.claro && r < s.claro + 6) m *= 1 - (1 - libre) * w;
    if (w * libre > m || w > 0.5) { m = Math.max(m, w) * libre; alto = alto + (s.alto - alto) * w; barras = s.barras * w; }
  }
  const dc = Math.hypot(e - COLECCION.e, n - COLECCION.n), isla = 1 - sm(COLECCION.radio + 0.2, COLECCION.radio + 1.6, dc + (ruido(e * 0.4, n * 0.4) - 0.5) * 1.6);      // despeja su lugar a la colección
  if (m <= 0.02 && !isla) return ENTERRADA;
  const orilla = (fbm(e * 0.11 + 5, n * 0.11 - 2, 2) - 0.5) * 0.9, bolo = sm(0.42, 0.60, fbm(e * 0.062 + 3.1, n * 0.062 + 8.7, 2) + orilla * 0.18);
  let forma = bolo;
  // lomos y canales; y en los canales, cabezas de coral sueltas
  if (barras > 0) { const a = (e * 0.955 + n * 0.30 + (fbm(e * 0.021 + 60, n * 0.021, 2) - 0.5) * 22) / 19, c = 0.5 + 0.5 * Math.cos(TAU * a), lomo = sm(0.24, 0.50, c + orilla * 0.5) * (0.45 + 0.55 * sm(0.30, 0.46, fbm(e * 0.05 + 21, n * 0.05 + 4, 2))), suelto = 0.55 * sm(0.60, 0.70, fbm(e * 0.21 + 9, n * 0.21 - 6, 2)); forma += (Math.max(lomo, suelto) - bolo) * barras; }
  const cuerpo = 0.42 + 1.05 * fbm(e * 0.17 + 31, n * 0.17 - 12, 2), bulto = (ruido(e * 0.62, n * 0.62) - 0.5) * 0.55 + (ruido(e * 1.4 + 9, n * 1.4) - 0.5) * 0.24;
  const q = Math.sqrt(Math.max(0, m * forma)), pie = sm(0, 0.42, q);                 // el pie se tiende: la arena se le sube
  let y = q * pie * alto * cuerpo + bulto * Math.min(1, forma * 1.6) * m * pie + ENTERRADA;
  if (isla) y += (COLECCION.alto * (1 - 0.35 * sm(0, COLECCION.radio, dc)) * sm(COLECCION.radio + 0.6, COLECCION.radio - 1.6, dc) + bulto * 0.35 * sm(COLECCION.radio, 2, dc) + ENTERRADA - y) * isla;
  if (y <= 0) return y;
  const tope = (-h - 1.35) * 0.80 * sm(-1.75, -2.1, h);                               // siempre queda agua para pasar nadando por encima
  return tope <= 0.01 ? 0 : y / Math.pow(1 + Math.pow(y / tope, 4), 0.25);
}
export const roca = (e, n, h) => Math.max(0, relieve(e, n, h));
/** Pradera de pasto marino: arena de lo somero, y también en los canales entre barras. */
export function pradera(e, n, h, piedra) {
  if (h > -1.35 || h < -6.5 || piedra > 0) return 0;
  return sm(0.50, 0.60, fbm(e * 0.034 + 40.3, n * 0.034 + 17.9, 2)) * sm(-1.35, -1.9, h) * (1 - sm(-5, -6.5, h));
}
/** Cama de rodolitos: las bolitas rosas de alga coralina que tapizan la arena de esta costa. */
export function cama(e, n, h, piedra) { return h > -1.6 || h < -16 || piedra > 0 ? 0 : sm(0.55, 0.66, fbm(e * 0.045 - 12.7, n * 0.045 + 71.3, 2)); }

/** Mapa del arrecife para el mar (las manchas oscuras que se ven desde arriba) y para el fondo. */
export function mapaArrecife(lado = 1024) {
  const d = new Uint8Array(lado * lado * 4), { media } = D.meta, L = 2 * media + D.meta.paso;
  for (let y = 0; y < lado; y++) for (let x = 0; x < lado; x++) {
    const e = (x + 0.5) / lado * L - L / 2, n = (y + 0.5) / lado * L - L / 2, h = altura(e, n), i = (y * lado + x) * 4; let v = 0;
    if (h < -1.3 && h > -34) { const p = roca(e, n, h); v = p > 0 ? 0.45 + 0.5 * sm(0, 0.7, p) : Math.max(pradera(e, n, h, 0) * 0.5, cama(e, n, h, 0) * 0.18); }
    d[i] = Math.round(v * 255); d[i + 3] = 255;
  }
  const t = new THREE.DataTexture(d, lado, lado, THREE.RGBAFormat);
  t.magFilter = t.minFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true;
  return t;
}
export { _RLR };
