// RLR · Isla La Encantada — Ricardo López Reyero
// Biblioteca de materiales. Los modelos (modelos/*.glb) sólo traen el NOMBRE de cada material; aquí se decide
// cómo se ve cada uno. Cambiar el aspecto de «teca» o «travertino» en toda la isla = editar una línea aquí.
// Las UV de los modelos vienen en metros: `m` = cuántos metros cubre una repetición de la textura.
import * as THREE from 'three';
import { textura } from '../nucleo/carga.js';
import { platillo } from './comida.js';
import { obedece, recortable, seRecorta, UNIFORMES, GLSL as MANDO, corredizo } from './mando.js';

// El color por vértice se lee dentro del triángulo («centroid»). Sin esto, en las franjas de medio milímetro (cenefas, bordes de
// toalla) el suavizado de bordes lo lee afuera, el color se dispara y salen puntitos morados y celestes.
for (const k of ['color_pars_vertex', 'color_pars_fragment']) {
  const s = THREE.ShaderChunk[k]; if (s.includes('centroid')) continue;
  if (!s.includes('varying vec4 vColor;')) console.error('[materiales] three cambió', k);
  THREE.ShaderChunk[k] = s.replace('varying vec4 vColor;', 'centroid varying vec4 vColor;');
}

const cache = new Map();
const vivos = [];          // materiales que reaccionan a la hora (luces) o al tiempo (agua, fuego)
let aniso = 8;
const CHICO = globalThis.matchMedia?.('(pointer: coarse)').matches ?? false;      // teléfonos y tabletas: texturas pintadas a la mitad

function tex(archivo, m, color = true) {
  return textura(new URL('../../tex/' + archivo, import.meta.url).href, { color, m });   // relativo a este módulo: sirve igual desde /mundo/ y /catalogo/
}

/** Textura pintada en un lienzo (para lo que no hay foto: duela, mosaico, paja, mármol, cuadros, pantallas…).
 *  `lado` = tamaño (o [ancho, alto]); `m` = metros que cubre una repetición (1 para las piezas con UV propias 0..1). */
function pinta(lado, m, f, color = true, derecha = false) {
  const cv = document.createElement('canvas');
  const [w, h] = Array.isArray(lado) ? lado : [lado, lado];
  cv.width = w; cv.height = h;
  const g = cv.getContext('2d');
  semilla = 7 + w * 31 + (f.name || '').length * 977;
  f(g, w, h);
  const t = new THREE.CanvasTexture(cv);
  if (derecha) t.flipY = false;                                    // piezas con UV propias (cuadros, tele, plantas): el GLB cuenta la V de arriba abajo
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.setScalar(1 / m);
  t.anisotropy = aniso;
  if (color) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// Azar determinista: la isla se ve igual cada vez
let semilla = 7;
const azar = () => { semilla = (semilla * 16807) % 2147483647; return semilla / 2147483647; };
const gris = (v, a = 1) => `rgba(${v | 0},${v | 0},${v | 0},${a})`;
const rgb = (r, g, b, a = 1) => `rgba(${r | 0},${g | 0},${b | 0},${a})`;

function grano(g, L, n, a) {
  for (let i = 0; i < n; i++) { g.fillStyle = gris(azar() < 0.5 ? 0 : 255, azar() * a); g.fillRect(azar() * L, azar() * L, 1 + azar() * 2, 1 + azar() * 2); }
}
/** Vetas suaves que cruzan el lienzo (piedra, mármol, madera). */
function vetas(g, L, n, tono, a, ancho = 2, quiebre = 40) {
  for (let k = 0; k < n; k++) {
    g.strokeStyle = gris(tono + azar() * 40 - 20, a * (0.4 + azar() * 0.6)); g.lineWidth = 0.5 + azar() * ancho;
    g.beginPath(); let x = -20, y = azar() * L; g.moveTo(x, y);
    while (x < L + 20) { x += 30 + azar() * 60; y += (azar() - 0.5) * quiebre; g.lineTo(x, y); }
    g.stroke();
  }
}

/** Ruido suave que se repite cada `n` celdas (0..1), para texturas sin costura. */
function ruidoTeja(n, k) {
  const v = new Float32Array(n * n); semilla = 4001 + k * 131 + n; for (let i = 0; i < v.length; i++) v[i] = azar();
  return (x, y) => {                                               // x, y en 0..1
    x = (x - Math.floor(x)) * n; y = (y - Math.floor(y)) * n;
    const xi = x | 0, yi = y | 0, fx = x - xi, fy = y - yi, u = fx * fx * (3 - 2 * fx), w = fy * fy * (3 - 2 * fy), x1 = (xi + 1) % n, y0 = (yi % n) * n, y1 = ((yi + 1) % n) * n, x0 = xi % n;
    return (v[y0 + x0] * (1 - u) + v[y0 + x1] * u) * (1 - w) + (v[y1 + x0] * (1 - u) + v[y1 + x1] * u) * w;
  };
}
function mosaico(g, L) {                                           // teselas de vidrio de 2.5 cm: cada una con su tono, su canto claro y su boquilla
  const n = 64, d = L / n, nube = ruidoTeja(6, 3);
  g.fillStyle = 'rgb(176,214,214)'; g.fillRect(0, 0, L, L);
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const k = azar(), m = nube(i / n, j / n), c = k > 0.94 ? [186, 226, 220] : k < 0.07 ? [22, 104, 142] : [30 + k * 44 + m * 26, 138 + k * 50 + m * 34, 166 + k * 44 + m * 26], x = i * d + 1, y = j * d + 1, w = d - 2;
    g.fillStyle = rgb(...c); g.fillRect(x, y, w, w);
    const q = g.createLinearGradient(x, y, x + w, y + w); q.addColorStop(0, gris(255, 0.28)); q.addColorStop(0.35, gris(255, 0.02)); q.addColorStop(1, gris(0, 0.16));
    g.fillStyle = q; g.fillRect(x, y, w, w);
  }
}
function marmol(g, L) {                                            // calacatta: nubes tibias y vetas que se ramifican, gris con un hilo de oro; sin costura
  const im = g.createImageData(L, L), d = im.data;
  const a = ruidoTeja(3, 1), b = ruidoTeja(3, 2), c = ruidoTeja(7, 4), e = ruidoTeja(17, 5), f = ruidoTeja(41, 6), h = ruidoTeja(5, 7), o = ruidoTeja(4, 8);
  for (let y = 0; y < L; y++) for (let x = 0; x < L; x++) {
    const u = x / L, v = y / L;
    const wx = (a(u, v) - 0.5) * 0.42 + (c(u, v) - 0.5) * 0.15 + (e(u, v) - 0.5) * 0.05 + (f(u, v) - 0.5) * 0.016, wy = (b(u, v) - 0.5) * 0.42 + (c(v, u) - 0.5) * 0.15 + (e(v, u) - 0.5) * 0.05;
    const t1 = Math.abs(Math.sin((u + v + wx * 2.1) * Math.PI)), t2 = Math.abs(Math.sin((2 * u - v + wy * 2.6 + 0.21) * Math.PI)), t3 = Math.abs(Math.sin((3 * v - u + wx * 3.4 + 0.6) * Math.PI));
    const p = h(u + wx, v + wy), v1 = Math.exp(-t1 * (15 + 38 * p)) * (0.12 + 0.70 * p * p), v2 = Math.exp(-t2 * 34) * Math.max(0, p * 1.7 - 0.55), v3 = Math.exp(-t3 * 60) * Math.max(0, 0.8 - p) * 0.55;
    const nube = (c(u + wx, v + wy) * 0.6 + e(u, v) * 0.4 - 0.5) * 9, hilo = Math.exp(-t1 * 90) * 0.5, oro = Math.max(0, o(u, v) * 2 - 1), k = Math.min(0.62, v1 * 0.34 + v2 * 0.20 + v3 * 0.18 + hilo * (0.10 + 0.22 * e(v, u))), i = (y * L + x) * 4;
    d[i] = 241 + nube - k * (118 - 46 * oro); d[i + 1] = 238 + nube - k * (112 - 14 * oro); d[i + 2] = 232 + nube - k * (98 + 36 * oro); d[i + 3] = 255;
  }
  g.putImageData(im, 0, 0);
}
function tejido(g, L) {                                            // trama de lino: hilos finos en los dos sentidos
  g.fillStyle = gris(236); g.fillRect(0, 0, L, L);
  for (let i = 0; i < L; i += 2) { g.fillStyle = gris(azar() < 0.5 ? 196 : 255, 0.20 + azar() * 0.16); g.fillRect(i, 0, 1, L); g.fillStyle = gris(azar() < 0.5 ? 196 : 255, 0.18 + azar() * 0.16); g.fillRect(0, i, L, 1); }
  for (let k = 0; k < 90; k++) { g.fillStyle = gris(255, 0.10); g.fillRect(azar() * L, azar() * L, 14 + azar() * 40, 1); }
}
function capitone(g, L) {                                          // tapiz acolchado en rombos con botón
  tejido(g, L);
  const n = 4, d = L / n;
  for (let i = 0; i <= n; i++) for (let j = 0; j <= n * 2; j++) {
    const x = i * d + (j % 2) * d / 2, y = j * d / 2;
    const q = g.createRadialGradient(x, y, 0, x, y, d * 0.55); q.addColorStop(0, gris(40, 0.42)); q.addColorStop(0.25, gris(60, 0.14)); q.addColorStop(1, gris(60, 0));
    g.fillStyle = q; g.fillRect(x - d, y - d, 2 * d, 2 * d);
  }
}
function tapete(g, L) {                                            // tapete de lana tejido a mano: campo arena jaspeado, cenefas y nudos que no quedan parejos
  g.fillStyle = 'rgb(206,193,170)'; g.fillRect(0, 0, L, L);
  const e = L / 256, borde = (m, w, c) => { for (const [x, y, a, b] of [[m, m, L - 2 * m, w], [m, L - m - w, L - 2 * m, w], [m, m, w, L - 2 * m], [L - m - w, m, w, L - 2 * m]]) { g.fillStyle = c; g.fillRect(x, y, a, b); } };
  for (let j = 0; j < L; j += 2 * e) { const v = azar(); g.fillStyle = rgb(188 + v * 40, 174 + v * 37, 149 + v * 36, 0.55); g.fillRect(0, j, L, 1.4 * e); }
  for (let k = 0; k < 26; k++) { const v = azar(); g.fillStyle = rgb(170 + v * 60, 156 + v * 58, 130 + v * 58, 0.10); g.fillRect(0, azar() * L, L, (3 + azar() * 14) * e); }      // abrash: madejas de distinto teñido
  borde(L * 0.055, L * 0.020, 'rgba(112,90,66,0.85)'); borde(L * 0.088, L * 0.006, 'rgba(236,228,210,0.9)'); borde(L * 0.110, L * 0.0055, 'rgba(58,112,114,0.75)'); borde(L * 0.124, L * 0.003, 'rgba(112,90,66,0.6)');
  for (let k = 0; k < 150 * e * e * 8; k++) { g.fillStyle = gris(azar() < 0.5 ? 60 : 255, 0.05 + azar() * 0.07); g.fillRect(azar() * L, azar() * L, (1 + azar() * 2.4) * e, 0.8 * e); }
}
function moqueta(g, L) {                                          // alfombra de nudo tallada en olas: el dibujo es el mismo hilo, rapado más bajo
  g.fillStyle = 'rgb(196,186,170)'; g.fillRect(0, 0, L, L);
  const n = 6, r = L / n / 2;
  for (let j = 2 * n + 1; j >= -1; j--) for (let i = -1; i <= n; i++) {                                                  // abanicos encimados, de atrás para adelante
    const x = (i + (j % 2 ? 0.5 : 0) + 0.5) * 2 * r, y = L - j * r * 1.0; let v = 0;
    for (const [q, c] of [[1.0, 178], [0.93, 199], [0.66, 182], [0.60, 198], [0.33, 183], [0.27, 197]]) { v = c; g.fillStyle = rgb(v, v * 0.95, v * 0.87); g.beginPath(); g.arc(x, y, r * q, 0, 6.3); g.fill(); }
  }
  for (let k = 0; k < L * L / 14; k++) { g.fillStyle = gris(azar() < 0.5 ? 60 : 255, 0.05 + azar() * 0.09); g.fillRect(azar() * L, azar() * L, 1 + azar() * 1.6, 1 + azar() * 1.6); }                 // puntas del hilo
}
function flecos(g, L) {                                            // flecos anudados: mechones torcidos que se abren en la punta
  g.clearRect(0, 0, L, L);
  const n = 12;
  for (let i = 0; i < n; i++) for (let h = 0; h < 5; h++) {
    const x0 = (i + 0.5) * L / n, v = 200 + azar() * 46; g.strokeStyle = rgb(v, v * 0.95, v * 0.84); g.lineWidth = L * 0.013;
    g.beginPath(); g.moveTo(x0 + (h - 2) * L * 0.008, 0); g.quadraticCurveTo(x0, L * 0.22, x0 + (h - 2) * L * (0.004 + azar() * 0.014), L * (0.80 + azar() * 0.18)); g.stroke();
  }
}
function contacto(g, W, H) {                                       // placa de dos contactos con tierra y un cargador al centro
  g.fillStyle = 'rgb(238,235,228)'; g.fillRect(0, 0, W, H);
  g.strokeStyle = 'rgba(110,104,94,0.65)'; g.lineWidth = 2; g.strokeRect(2, 2, W - 4, H - 4); g.fillStyle = 'rgba(255,255,255,0.7)'; g.fillRect(3, 3, W - 6, 2);
  for (const c of [0.24, 0.76]) {
    g.fillStyle = 'rgb(228,225,217)'; g.strokeStyle = 'rgba(120,114,104,0.8)'; g.lineWidth = 1.5; g.beginPath(); g.roundRect(W * (c - 0.15), H * 0.18, W * 0.30, H * 0.64, 8); g.fill(); g.stroke();
    g.fillStyle = 'rgb(26,24,22)'; g.fillRect(W * (c - 0.065), H * 0.32, W * 0.022, H * 0.18); g.fillRect(W * (c + 0.043), H * 0.29, W * 0.022, H * 0.24);
    g.beginPath(); g.arc(W * c, H * 0.65, W * 0.024, 0, 6.3); g.fill();
  }
  g.fillStyle = 'rgb(20,20,22)'; for (const y of [0.36, 0.56]) { g.beginPath(); g.roundRect(W * 0.468, H * y, W * 0.064, H * 0.09, 3); g.fill(); }
}
function boquillas(g, L) {                                         // cara del plato de lluvia: anillos de boquillas de silicón
  g.clearRect(0, 0, L, L);
  for (let a = 1; a <= 6; a++) for (let i = 0, n = a * 7; i < n; i++) {
    const t = i / n * 6.2832 + a * 0.4, x = L / 2 + Math.cos(t) * a * L * 0.072, y = L / 2 + Math.sin(t) * a * L * 0.072;
    g.fillStyle = 'rgb(226,222,212)'; g.beginPath(); g.arc(x, y, L * 0.0135, 0, 6.3); g.fill(); g.fillStyle = 'rgb(40,38,36)'; g.beginPath(); g.arc(x, y, L * 0.005, 0, 6.3); g.fill();
  }
}
function boquillasCuadro(g, L) {                                   // cara de la placa de lluvia de 50 cm: cuadrícula de 16 × 16 salidas
  g.clearRect(0, 0, L, L); const n = 16, p = L / n;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const x = (i + 0.5) * p, y = (j + 0.5) * p; g.fillStyle = 'rgb(226,222,212)'; g.beginPath(); g.arc(x, y, p * 0.24, 0, 6.3); g.fill(); g.fillStyle = 'rgb(30,28,26)'; g.beginPath(); g.arc(x, y, p * 0.10, 0, 6.3); g.fill();
  }
}
function haloLampara(g, L) {                                       // resplandor de una pantalla sobre el muro: abre hacia arriba y hacia abajo, y se apaga suave
  const im = g.createImageData(L, L);
  for (let j = 0; j < L; j++) for (let i = 0; i < L; i++) {
    const x = (i + 0.5) / L * 2 - 1, y = (j + 0.5) / L * 2 - 1, r = Math.hypot(x, y), borde = Math.max(0, 1 - r), ay = Math.abs(y) + 0.10, cono = Math.exp(-1.6 * (x / (0.30 + 0.62 * ay)) ** 2) * Math.min(1, ay * 2.2);
    const v = borde * borde * (0.45 + 0.75 * cono) * (0.35 + 0.65 / (1 + 5 * r * r)); const k = (j * L + i) * 4, d = im.data;
    d[k] = d[k + 1] = d[k + 2] = 255 * Math.min(1, v * 1.25); d[k + 3] = 255;
  }
  g.putImageData(im, 0, 0);
}
function haloFoco(g, L) {                                          // concha de luz de un foco del plafón: borde de arriba en parábola, dos lóbulos y caída larga
  const im = g.createImageData(L, L), s = (a, b, x) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };
  for (let j = 0; j < L; j++) for (let i = 0; i < L; i++) {
    const x = (i + 0.5) / L * 2 - 1, y = (j + 0.5) / L, d = y - (0.05 + 0.62 * x * x), v = s(-0.01, 0.20, d) * Math.exp(-Math.max(0, d) * 2.6) * (1 - s(0.55, 1, Math.abs(x))) * (1 - s(0.75, 1, y)) * (1 + 0.25 * Math.exp(-(((d - 0.13) / 0.05) ** 2)));
    const k = (j * L + i) * 4; im.data[k] = im.data[k + 1] = im.data[k + 2] = 255 * Math.min(1, v * 0.85); im.data[k + 3] = 255;
  }
  g.putImageData(im, 0, 0);
}
function degradado(g, W, H) { const im = g.createImageData(W, H); for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const u = j / (H - 1), v = 255 * (1 - u) * (1 - u) * (1 - 0.35 * u), k = (j * W + i) * 4; im.data[k] = im.data[k + 1] = im.data[k + 2] = v; im.data[k + 3] = 255; } g.putImageData(im, 0, 0); }
function follaje(base, flor) {                                     // mata vista de cerca: hojas en capas y, si lleva, racimos de flor
  return function follaje(g, L) {
    g.fillStyle = rgb(base[0] * 0.45, base[1] * 0.45, base[2] * 0.45); g.fillRect(0, 0, L, L);
    for (let i = 0; i < 900; i++) {
      const x = azar() * L, y = azar() * L, r = 5 + azar() * 9, a = azar() * Math.PI, k = 0.55 + azar() * 0.7;
      g.fillStyle = rgb(base[0] * k, base[1] * k, base[2] * k, 0.95);
      g.beginPath(); g.ellipse(x, y, r, r * 0.42, a, 0, 6.3); g.fill();
      g.strokeStyle = rgb(base[0] * k * 1.5 + 20, base[1] * k * 1.4 + 24, base[2] * k * 1.2, 0.5); g.lineWidth = 0.7;
      g.beginPath(); g.moveTo(x - Math.cos(a) * r, y - Math.sin(a) * r); g.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); g.stroke();
    }
    if (flor) for (let i = 0; i < 150; i++) {
      const x = azar() * L, y = azar() * L;
      for (let p = 0; p < 5; p++) { const k = 0.7 + azar() * 0.5; g.fillStyle = rgb(flor[0] * k, flor[1] * k, flor[2] * k); g.beginPath(); g.ellipse(x + (azar() - 0.5) * 12, y + (azar() - 0.5) * 12, 4 + azar() * 3, 3, azar() * 3, 0, 6.3); g.fill(); }
    }
  };
}
function enredadera(g, L) {                                        // cortina de buganvilia que cuelga: borde inferior deshilachado
  g.clearRect(0, 0, L, L);
  for (let i = 0; i < 2600; i++) {
    const x = azar() * L, cae = 0.55 + 0.45 * Math.abs(Math.sin(x * 0.045) * Math.sin(x * 0.013 + 1)), y = Math.pow(azar(), 0.8) * L * cae;
    const flor = azar() < 0.42 + 0.3 * (y / L), r = 4 + azar() * 6, k = 0.6 + azar() * 0.6;
    g.fillStyle = flor ? rgb(214 * k, 30 * k + 10, 120 * k) : rgb(40 * k, 92 * k, 30 * k);
    g.beginPath(); g.ellipse(x, y, r, r * 0.55, azar() * 3, 0, 6.3); g.fill();
    if (x < 12) { g.beginPath(); g.ellipse(x + L, y, r, r * 0.55, 0, 0, 6.3); g.fill(); }
  }
}
function planta(g, L) {                                            // planta tropical de hoja ancha (ave del paraíso / platanillo)
  g.clearRect(0, 0, L, L);
  const hojas = [[-1.05, 0.60], [1.0, 0.64], [-0.62, 0.84], [0.66, 0.80], [-0.3, 0.97], [0.34, 0.93], [0.02, 0.74], [-0.82, 0.44], [0.86, 0.48]];
  for (const [inc, largo] of hojas) {
    const tono = 0.62 + azar() * 0.5, cx = L / 2 + inc * L * 0.03, cy = L;
    const a = -Math.PI / 2 + inc * 0.62, tallo = L * largo * 0.5, hoja = L * largo * 0.52;
    const px = cx + Math.cos(a) * tallo, py = cy + Math.sin(a) * tallo;                    // donde empieza la hoja
    const a2 = a + inc * 0.42, qx = px + Math.cos(a2) * hoja, qy = py + Math.sin(a2) * hoja + Math.abs(inc) * L * 0.05;
    g.strokeStyle = rgb(74 * tono, 124 * tono, 52 * tono); g.lineWidth = L / 60; g.lineCap = 'round';
    g.beginPath(); g.moveTo(cx, cy); g.lineTo(px, py); g.stroke();
    const nx = -(qy - py) / hoja, ny = (qx - px) / hoja, w = hoja * 0.26;
    const grad = g.createLinearGradient(px + nx * w, py + ny * w, px - nx * w, py - ny * w);
    grad.addColorStop(0, rgb(30 * tono, 104 * tono, 44 * tono)); grad.addColorStop(0.5, rgb(58 * tono, 150 * tono, 62 * tono)); grad.addColorStop(1, rgb(24 * tono, 92 * tono, 40 * tono));
    g.fillStyle = grad;
    g.beginPath(); g.moveTo(px, py);
    g.bezierCurveTo(px + nx * w * 1.5 + (qx - px) * 0.25, py + ny * w * 1.5 + (qy - py) * 0.25, qx + nx * w * 0.9 - (qx - px) * 0.25, qy + ny * w * 0.9 - (qy - py) * 0.25, qx, qy);
    g.bezierCurveTo(qx - nx * w * 0.9 - (qx - px) * 0.25, qy - ny * w * 0.9 - (qy - py) * 0.25, px - nx * w * 1.5 + (qx - px) * 0.25, py - ny * w * 1.5 + (qy - py) * 0.25, px, py);
    g.fill();
    g.strokeStyle = rgb(96 * tono, 170 * tono, 84 * tono); g.lineWidth = L / 128; g.beginPath(); g.moveTo(px, py); g.lineTo(qx, qy); g.stroke();
    g.strokeStyle = rgb(26 * tono, 84 * tono, 36 * tono); g.lineWidth = 1;
    for (let v = 1; v < 9; v++) { const u = v / 9, mx = px + (qx - px) * u, my = py + (qy - py) * u, ww = w * Math.sin(Math.PI * u) * 0.95; for (const d of [-1, 1]) { g.beginPath(); g.moveTo(mx, my); g.lineTo(mx + d * nx * ww + (qx - px) * 0.06, my + d * ny * ww + (qy - py) * 0.06); g.stroke(); } }
  }
}
function flores(g, L) {                                            // ramo: orquídeas blancas y aves del paraíso sobre tallos
  g.clearRect(0, 0, L, L);
  for (let k = 0; k < 9; k++) {
    const x0 = L / 2 + (azar() - 0.5) * 16, x1 = L * (0.14 + 0.72 * k / 8), y1 = L * (0.08 + azar() * 0.34);
    g.strokeStyle = rgb(60, 110, 50); g.lineWidth = 2.5; g.beginPath(); g.moveTo(x0, L); g.quadraticCurveTo(x0, L * 0.5, x1, y1); g.stroke();
    const blanca = k % 3 !== 1;
    for (let p = 0; p < (blanca ? 5 : 3); p++) {
      const u = p / 5, x = x1 + (x0 - x1) * u * 0.5 + (azar() - 0.5) * 12, y = y1 + (L * 0.5 - y1) * u * 0.7;
      for (let q = 0; q < 5; q++) { const a = q * 1.257 + k; g.fillStyle = blanca ? rgb(250, 246, 240) : rgb(240, 120 + azar() * 60, 30); g.beginPath(); g.ellipse(x + Math.cos(a) * 9, y + Math.sin(a) * 9, 10, 5.5, a, 0, 6.3); g.fill(); }
      g.fillStyle = blanca ? rgb(200, 60, 130) : rgb(90, 60, 160); g.beginPath(); g.arc(x, y, 3.2, 0, 6.3); g.fill();
    }
  }
  for (let k = 0; k < 6; k++) { g.fillStyle = rgb(30 + azar() * 30, 100 + azar() * 50, 40); g.beginPath(); g.ellipse(L / 2 + (k - 2.5) * 22, L * 0.72, 9, 50, (k - 2.5) * 0.28, 0, 6.3); g.fill(); }
}
function panelSolar(g, w, h) {                                     // panel monocristalino de media celda: 6 × 20 celdas casi negras, hilos de plata finísimos y marco
  g.fillStyle = 'rgb(20,24,30)'; g.fillRect(0, 0, w, h);
  const m = w * 0.022, a = (w - 2 * m) / 6, b = (h - 2 * m) / 20;
  for (let i = 0; i < 6; i++) for (let j = 0; j < 20; j++) {
    const k = azar(), x = m + i * a, y = m + j * b;
    g.fillStyle = rgb(13 + k * 6, 24 + k * 9, 46 + k * 14); g.fillRect(x + 0.8, y + 0.8, a - 1.6, b - 1.6);
    g.fillStyle = 'rgba(190,200,215,0.20)'; for (let q = 1; q < 5; q++) g.fillRect(x + a * q / 5, y, 0.6, b);
  }
  g.fillStyle = 'rgb(60,64,70)'; g.fillRect(m, h / 2 - 1, w - 2 * m, 2);
  g.strokeStyle = 'rgb(150,154,160)'; g.lineWidth = m; g.strokeRect(m / 2, m / 2, w - m, h - m);
}
function azoteaVerde(g, L) {                                        // cubresuelos en manchones: suculentas, cola de borrego y pasto fino, vistos desde arriba
  const a = ruidoTeja(4, 3), b = ruidoTeja(9, 6);
  g.fillStyle = 'rgb(52,48,34)'; g.fillRect(0, 0, L, L);
  const TONOS = [[66, 82, 34], [84, 102, 48], [98, 112, 62], [76, 94, 46], [106, 108, 58]];
  for (let k = 0; k < L * 26; k++) {
    const x = azar() * L, y = azar() * L, n = a(x / L, y / L) * 0.7 + b(x / L, y / L) * 0.3, t = TONOS[Math.min(4, Math.max(0, (n * 0.5 + 0.5) * 5 | 0))], v = 0.55 + azar() * 0.75, r = (1.2 + azar() * 2.6) * L / 512;
    g.fillStyle = rgb(t[0] * v, t[1] * v, t[2] * v);
    for (const dx of [0, x < 8 ? L : x > L - 8 ? -L : 0]) for (const dy of [0, y < 8 ? L : y > L - 8 ? -L : 0]) { g.beginPath(); g.arc(x + dx, y + dy, r, 0, 6.3); g.fill(); }
  }
  for (let k = 0; k < 90; k++) { g.fillStyle = k % 3 ? 'rgba(214,206,150,0.8)' : 'rgba(196,120,140,0.8)'; g.fillRect(azar() * L, azar() * L, 2, 2); }
}
function grava(g, L) {                                              // piedra bola clara de río, de 2 a 4 cm
  g.fillStyle = 'rgb(118,108,92)'; g.fillRect(0, 0, L, L);
  for (let k = 0; k < 5200; k++) {
    const x = azar() * L, y = azar() * L, v = 0.72 + azar() * 0.42, f = azar(), r = (3.4 + azar() * 4.6) * L / 512, e = 0.6 + azar() * 0.4, q = azar() * 3.2;
    for (const dx of [0, x < 9 ? L : x > L - 9 ? -L : 0]) for (const dy of [0, y < 9 ? L : y > L - 9 ? -L : 0]) {
      g.fillStyle = 'rgba(60,52,42,0.45)'; g.beginPath(); g.ellipse(x + dx + 1, y + dy + 1.6, r, r * e, q, 0, 6.3); g.fill();
      g.fillStyle = rgb((196 + f * 18) * v, (182 + f * 10) * v, (158 - f * 8) * v); g.beginPath(); g.ellipse(x + dx, y + dy, r * 0.93, r * e * 0.93, q, 0, 6.3); g.fill();
    }
  }
}
function celosia(g, L) {                                           // listones verticales de madera con hueco entre uno y otro
  g.clearRect(0, 0, L, L);
  const n = 8, w = L / n;
  for (let i = 0; i < n; i++) {
    const v = 0.8 + azar() * 0.3;
    g.fillStyle = rgb(196 * v, 150 * v, 104 * v); g.fillRect(i * w + w * 0.2, 0, w * 0.6, L);
    g.fillStyle = 'rgba(40,22,10,0.25)'; g.fillRect(i * w + w * 0.2, 0, w * 0.1, L);
    for (let k = 0; k < 10; k++) { g.fillStyle = gris(40, 0.08); g.fillRect(i * w + w * 0.2 + azar() * w * 0.6, 0, 1, L); }
  }
}
function botellas(g, w, h) {                                       // botellas de bar a contraluz
  g.clearRect(0, 0, w, h);
  const tonos = [[150, 84, 22], [36, 80, 44], [208, 190, 150], [96, 30, 22], [190, 140, 60], [60, 96, 110], [226, 220, 204]];
  let x = 6;
  while (x < w - 26) {
    const c = tonos[(azar() * tonos.length) | 0], a = 16 + azar() * 12, alto = h * (0.62 + azar() * 0.34), cuello = a * 0.34;
    g.fillStyle = rgb(c[0], c[1], c[2], 0.92);
    g.beginPath(); g.roundRect(x, h - alto * 0.68, a, alto * 0.68, 4); g.fill();
    g.fillRect(x + a / 2 - cuello / 2, h - alto, cuello, alto * 0.36);
    g.fillStyle = 'rgba(255,255,255,0.35)'; g.fillRect(x + 2, h - alto * 0.64, 2.5, alto * 0.5);
    g.fillStyle = 'rgba(245,238,220,0.85)'; g.fillRect(x + 2, h - alto * 0.42, a - 4, alto * 0.2);
    g.fillStyle = rgb(30, 24, 20); g.fillRect(x + a / 2 - cuello / 2, h - alto - 3, cuello, 5);
    x += a + 3 + azar() * 7;
  }
}
function nicho(g, w, h) {                                          // interior de clóset abierto: barra, dos batas y repisa con toallas
  const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, 'rgb(120,84,54)'); q.addColorStop(1, 'rgb(64,42,26)'); g.fillStyle = q; g.fillRect(0, 0, w, h);
  g.fillStyle = 'rgb(210,170,110)'; g.fillRect(0, h * 0.13, w, 3);
  for (const x of [0.3, 0.68]) {
    g.fillStyle = 'rgb(238,234,226)'; g.beginPath(); g.moveTo(w * x - w * 0.16, h * 0.17); g.lineTo(w * x + w * 0.16, h * 0.17); g.lineTo(w * x + w * 0.19, h * 0.60); g.lineTo(w * x - w * 0.19, h * 0.60); g.fill();
    g.fillStyle = 'rgba(120,110,96,0.35)'; g.fillRect(w * x - 1, h * 0.17, 2, h * 0.43); g.fillRect(w * x - w * 0.17, h * 0.36, w * 0.34, 3);
  }
  g.fillStyle = 'rgb(150,108,70)'; g.fillRect(0, h * 0.70, w, 4);
  for (let k = 0; k < 3; k++) { g.fillStyle = rgb(236 - k * 6, 232 - k * 8, 222 - k * 12); g.beginPath(); g.roundRect(w * 0.18, h * (0.83 - k * 0.045), w * 0.5, h * 0.04, 4); g.fill(); }
  g.fillStyle = 'rgb(180,150,110)'; g.beginPath(); g.roundRect(w * 0.2, h * 0.90, w * 0.24, h * 0.06, 3); g.fill(); g.beginPath(); g.roundRect(w * 0.55, h * 0.90, w * 0.24, h * 0.06, 3); g.fill();
}
function apagador(g, L) {                                          // placa de dos teclas grandes con su piloto ámbar (de cerca las tapan las de verdad: luz/apagadores.js)
  g.fillStyle = 'rgb(226,221,211)'; g.fillRect(0, 0, L, L);
  for (const x of [0.085, 0.525]) { g.fillStyle = 'rgb(244,241,234)'; g.fillRect(L * x, L * 0.09, L * 0.39, L * 0.82); g.strokeStyle = 'rgba(110,100,86,0.55)'; g.lineWidth = L * 0.012; g.strokeRect(L * x, L * 0.09, L * 0.39, L * 0.82); }
}
function apagadorLuz(g, L) { g.fillStyle = '#000'; g.fillRect(0, 0, L, L); g.fillStyle = 'rgb(255,170,70)'; for (const x of [0.28, 0.72]) g.fillRect(L * (x - 0.05), L * 0.83, L * 0.10, L * 0.025); }
function linterna(g, L) {                                          // linterna: bastidor negro y cristal con vela
  const q = g.createRadialGradient(L / 2, L * 0.62, 2, L / 2, L * 0.62, L * 0.6); q.addColorStop(0, 'rgb(255,240,200)'); q.addColorStop(0.5, 'rgb(250,170,80)'); q.addColorStop(1, 'rgb(120,60,20)');
  g.fillStyle = q; g.fillRect(0, 0, L, L);
  g.fillStyle = 'rgb(12,12,14)'; g.fillRect(0, 0, L, L * 0.07); g.fillRect(0, L * 0.93, L, L * 0.07); g.fillRect(0, 0, L * 0.07, L); g.fillRect(L * 0.93, 0, L * 0.07, L); g.fillRect(L * 0.47, 0, L * 0.06, L);
}
function ratan(g, L) {                                             // ratán tejido: varas redondas que pasan por arriba y por abajo de las guías
  g.fillStyle = 'rgb(74,46,22)'; g.fillRect(0, 0, L, L);
  const n = 8, c = L / n;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const v = 0.80 + azar() * 0.26, x = i * c, y = j * c, tiende = (i + j) % 2, q = tiende ? g.createLinearGradient(0, y, 0, y + c) : g.createLinearGradient(x, 0, x + c, 0);
    q.addColorStop(0.04, rgb(96 * v, 64 * v, 32 * v)); q.addColorStop(0.38, rgb(232 * v, 190 * v, 128 * v)); q.addColorStop(0.55, rgb(222 * v, 178 * v, 116 * v)); q.addColorStop(0.96, rgb(88 * v, 56 * v, 28 * v));
    g.fillStyle = q; if (tiende) g.fillRect(x - c * 0.10, y + c * 0.06, c * 1.2, c * 0.88); else g.fillRect(x + c * 0.06, y - c * 0.10, c * 0.88, c * 1.2);
  }
}
/** Fuego vivo: lenguas de ruido que suben y se deshilachan sobre las láminas cruzadas; claro en la base, naranja y rojo en la punta.
 *  UV 0..1 con v = 0 en la base. Cada fogata lleva su propio compás (sale de su lugar en el mundo). */
function fuego() {
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
    uniforms: { uT: { value: 0 }, uF: { value: 1 }, ...UNIFORMES },
    vertexShader: `#include <common>
      #include <batching_pars_vertex>
      varying vec2 vU; varying vec3 vP, vN, vW; varying float vS;
      void main() {
        #include <batching_vertex>
        vU = uv; vec4 p = vec4( position, 1.0 ); vec3 n = normal;
        #ifdef USE_INSTANCING
          p = instanceMatrix * p; n = mat3( instanceMatrix ) * n;
        #endif
        #ifdef USE_BATCHING
          p = batchingMatrix * p; n = mat3( batchingMatrix ) * n;
        #endif
        vec4 w = modelMatrix * p; vW = w.xyz; vS = floor( w.x * 0.7 ) * 3.17 + floor( w.z * 0.7 ) * 5.31;
        vec4 mv = viewMatrix * w; vP = - mv.xyz; vN = normalMatrix * n; gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: `uniform float uT, uF; varying vec2 vU; varying vec3 vP, vN, vW; varying float vS; ${MANDO}
      float h2( vec2 p ) { p = fract( p * vec2( 123.34, 345.45 ) ); p += dot( p, p + 34.345 ); return fract( p.x * p.y ); }
      float vn( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( h2( i ), h2( i + vec2( 1, 0 ) ), f.x ), mix( h2( i + vec2( 0, 1 ) ), h2( i + vec2( 1, 1 ) ), f.x ), f.y ); }
      float fb( vec2 p ) { return vn( p ) * 0.55 + vn( p * 2.1 + 7.3 ) * 0.29 + vn( p * 4.3 + 3.1 ) * 0.16; }
      void main() {
        float nM = mandoDe( vW ); if ( nM < 0.0 ) nM = 1.0; if ( vU.y > nM ) discard;          // al apagarla se va achicando desde arriba
        float v = clamp( vU.y / nM, 0.0, 1.0 ), x = ( vU.x - 0.5 ) * 2.0, s = mod( vS, 61.0 ), t = uT * 1.25 + s;
        float n = fb( vec2( x * 1.7 + s, v * 2.3 - t * 1.9 ) ), q = fb( vec2( x * 3.4 - s, v * 3.6 - t * 3.1 ) );
        x += ( n - 0.5 ) * ( 0.25 + 1.5 * v ) + 0.10 * sin( t * 2.3 + v * 4.0 ) * v;
        float ancho = 0.80 * pow( 1.0 - v, 0.62 ) * smoothstep( -0.10, 0.16, v ) + 0.02;
        float lengua = 0.55 + 0.45 * sin( ( x + s ) * 9.0 + n * 5.0 );                     // se abre en varias puntas
        float d = 1.0 - abs( x ) / ancho, f = smoothstep( 0.0, 0.9, d ) * ( 1.0 - v * ( 0.55 + 0.75 * ( 1.0 - lengua ) ) );
        f = clamp( f * 1.55 - q * ( 0.25 + 1.05 * v ), 0.0, 1.0 );
        f *= smoothstep( 1.0, 0.72, v ) * smoothstep( 0.0, 0.05, v ) * smoothstep( 0.04, 0.45, abs( dot( normalize( vN ), normalize( vP ) ) ) );
        if ( f < 0.004 ) discard;
        vec3 c = mix( vec3( 0.60, 0.045, 0.004 ), vec3( 1.0, 0.24, 0.022 ), smoothstep( 0.0, 0.35, f ) );
        c = mix( c, vec3( 1.0, 0.56, 0.13 ), smoothstep( 0.30, 0.68, f ) ); c = mix( c, vec3( 1.0, 0.84, 0.46 ), smoothstep( 0.68, 1.0, f ) );
        gl_FragColor = vec4( c * f * uF * ( 0.9 + 1.5 * f ), smoothstep( 0.0, 0.8, f ) * 0.62 );
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
  m.name = 'luz_fuego'; m.userData.luz = { dia: 1, noche: 1 };
  m.userData.anima = (t, k) => { m.uniforms.uT.value = t; m.uniforms.uF.value = 1.55 - 0.45 * k; };
  vivos.push(m);
  return m;
}
function arteMar(g, w, h) {                                        // óleo abstracto: bandas de mar, bruma y arena
  const bandas = [[232, 226, 212], [214, 226, 224], [126, 190, 196], [38, 132, 150], [20, 86, 112], [206, 180, 140], [236, 222, 196]];
  let y = 0;
  bandas.forEach((c, i) => { const a = h * [0.26, 0.1, 0.1, 0.14, 0.12, 0.1, 0.2][i]; g.fillStyle = rgb(...c); g.fillRect(0, y - 2, w, a + 4); y += a; });
  for (let k = 0; k < 1400; k++) { const yy = azar() * h; g.fillStyle = gris(azar() < 0.5 ? 255 : 30, 0.05); g.fillRect(azar() * w, yy, 20 + azar() * 90, 1 + azar() * 2); }
  g.fillStyle = 'rgba(214,170,90,0.9)'; g.beginPath(); g.arc(w * 0.7, h * 0.2, h * 0.07, 0, 6.3); g.fill();
}
function artePalma(g, w, h) {                                      // lámina botánica: hoja de palma en tinta sobre papel crema
  g.fillStyle = 'rgb(238,230,212)'; g.fillRect(0, 0, w, h);
  g.strokeStyle = 'rgb(36,70,52)'; g.lineCap = 'round';
  g.lineWidth = 3; g.beginPath(); g.moveTo(w * 0.5, h * 0.95); g.quadraticCurveTo(w * 0.46, h * 0.5, w * 0.56, h * 0.08); g.stroke();
  for (let s = 0; s < 22; s++) {
    const u = s / 22, x = w * (0.5 - 0.04 * Math.sin(u * 3) + 0.06 * u), y = h * (0.9 - 0.8 * u), l = w * 0.36 * Math.sin(Math.PI * (0.12 + u * 0.88));
    g.lineWidth = 2.4;
    for (const d of [-1, 1]) { g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + d * l * 0.6, y - h * 0.07, x + d * l, y - h * 0.02 + u * h * 0.06); g.stroke(); }
  }
}
function arteSol(g, w, h) {                                        // abstracto cálido: soles superpuestos coral, oro y terracota
  g.fillStyle = 'rgb(232,220,200)'; g.fillRect(0, 0, w, h);
  for (const [x, y, r, c] of [[0.36, 0.42, 0.3, [206, 96, 64]], [0.62, 0.56, 0.26, [222, 168, 80]], [0.5, 0.7, 0.2, [150, 72, 52]], [0.7, 0.3, 0.12, [28, 110, 122]]]) {
    g.fillStyle = rgb(c[0], c[1], c[2], 0.86); g.beginPath(); g.arc(w * x, h * y, w * r, 0, 6.3); g.fill();
  }
  for (let k = 0; k < 900; k++) { g.fillStyle = gris(azar() < 0.5 ? 255 : 40, 0.05); g.fillRect(azar() * w, azar() * h, 2 + azar() * 30, 1.5); }
}
/** Lo que pasa en la tele: un arrecife (como Cabo Pulmo) con rayos de sol, corales y cardúmenes. Se repite en X para poder correr. */
function arrecife(g, w, h) {
  const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, 'rgb(70,214,232)'); q.addColorStop(0.45, 'rgb(14,128,182)'); q.addColorStop(1, 'rgb(4,40,86)'); g.fillStyle = q; g.fillRect(0, 0, w, h);
  for (let k = 0; k < 9; k++) { const x = (k + 0.5) * w / 9 + (azar() - 0.5) * 30, a = 18 + azar() * 26; const r = g.createLinearGradient(0, 0, 0, h * 0.8); r.addColorStop(0, 'rgba(200,255,255,0.30)'); r.addColorStop(1, 'rgba(200,255,255,0)'); g.fillStyle = r; g.beginPath(); g.moveTo(x - a / 2, 0); g.lineTo(x + a / 2, 0); g.lineTo(x + a * 1.6 - 50, h * 0.8); g.lineTo(x - a * 1.6 - 50, h * 0.8); g.fill(); }
  const dos = f => { f(0); f(-w); f(w); };                         // todo se pinta también desplazado para que el borde cierre
  for (let k = 0; k < 26; k++) {                                   // corales y abanicos en el fondo
    const x = azar() * w, r = 16 + azar() * 34, c = [[232, 96, 80], [240, 170, 60], [170, 80, 170], [60, 170, 150], [236, 130, 150]][k % 5], y = h - 6 - azar() * 16;
    dos(d => { for (let p = 0; p < 9; p++) { g.fillStyle = rgb(c[0] * (0.6 + p * 0.05), c[1] * (0.6 + p * 0.05), c[2] * (0.6 + p * 0.05)); g.beginPath(); g.arc(x + d + Math.cos(p * 0.7 + k) * r * 0.6, y - Math.abs(Math.sin(p * 0.7 + k)) * r * 0.8, r * 0.3, 0, 6.3); g.fill(); } });
  }
  g.fillStyle = 'rgba(6,30,60,0.55)'; g.fillRect(0, h - 10, w, 10);
  for (let c = 0; c < 5; c++) {                                    // cardúmenes
    const cx = azar() * w, cy = h * (0.22 + azar() * 0.42), n = 26 + (azar() * 30 | 0), col = [[255, 214, 70], [240, 244, 250], [255, 140, 60], [120, 220, 255], [250, 240, 160]][c], t = 5 + azar() * 4;
    for (let i = 0; i < n; i++) {
      const x = cx + (azar() - 0.5) * 150, y = cy + (azar() - 0.5) * 50 * (1 - Math.abs(x - cx) / 110);
      dos(d => { g.fillStyle = rgb(col[0], col[1], col[2], 0.95); g.beginPath(); g.ellipse(x + d, y, t, t * 0.42, 0, 0, 6.3); g.fill(); g.beginPath(); g.moveTo(x + d - t * 0.8, y); g.lineTo(x + d - t * 1.7, y - t * 0.5); g.lineTo(x + d - t * 1.7, y + t * 0.5); g.fill(); });
    }
  }
  dos(d => {                                                       // una tortuga y una mantarraya de paso
    g.fillStyle = 'rgb(52,92,60)'; g.beginPath(); g.ellipse(w * 0.72 + d, h * 0.34, 30, 19, -0.2, 0, 6.3); g.fill(); g.beginPath(); g.ellipse(w * 0.72 + 34 + d, h * 0.34 - 8, 9, 6, 0, 0, 6.3); g.fill();
    for (const [a, b] of [[-14, 20], [16, 18], [-18, -14], [14, -18]]) { g.beginPath(); g.ellipse(w * 0.72 + a + d, h * 0.34 + b, 13, 5, b > 0 ? 0.8 : -0.8, 0, 6.3); g.fill(); }
    g.fillStyle = 'rgba(10,30,60,0.8)'; g.beginPath(); g.moveTo(w * 0.2 + d, h * 0.66); g.quadraticCurveTo(w * 0.2 + 40 + d, h * 0.66 - 34, w * 0.2 + 84 + d, h * 0.66); g.quadraticCurveTo(w * 0.2 + 40 + d, h * 0.66 + 16, w * 0.2 + d, h * 0.66); g.fill();
  });
}

/** Detalle pintado para interiores: lambrín de listones, azulejo, foco empotrado y sombra de contacto. */
function lambrin(g, L) {                                           // listones verticales con ranura oscura (se tiñe con el color)
  const n = 8, w = L / n;
  for (let i = 0; i < n; i++) {
    const v = 190 + azar() * 40;
    g.fillStyle = gris(v); g.fillRect(i * w, 0, w, L);
    for (let k = 0; k < 16; k++) { g.fillStyle = gris(azar() < 0.6 ? 90 : 255, 0.05); g.fillRect(i * w + azar() * w, 0, 1 + azar(), L); }
    g.fillStyle = gris(255, 0.22); g.fillRect(i * w + 3, 0, 1.5, L);
    g.fillStyle = gris(18, 0.9); g.fillRect(i * w, 0, 3, L); g.fillStyle = gris(20, 0.35); g.fillRect((i + 1) * w - 2, 0, 2, L);
  }
}
function azulejo(g, L) {                                           // piezas de 30 × 10 cm a soga, esmalte que varía y junta clara
  g.fillStyle = gris(196); g.fillRect(0, 0, L, L);
  const n = 6, h = L / n, w = L / 2;
  for (let j = 0; j < n; j++) for (let i = -1; i < 2; i++) {
    const v = 226 + azar() * 26, x = i * w + (j % 2) * w / 2;
    g.fillStyle = rgb(v, v, v * 0.985); g.fillRect(x + 1.5, j * h + 1.5, w - 3, h - 3);
    g.fillStyle = gris(255, 0.35); g.fillRect(x + 1.5, j * h + 1.5, w - 3, 2);
    g.fillStyle = gris(90, 0.12); g.fillRect(x + 1.5, (j + 1) * h - 4, w - 3, 2.5);
    if (i === 1 && j % 2) { g.fillStyle = rgb(v, v, v * 0.985); }
  }
}
function zellige(g, L) {                                           // azulejo de barro esmaltado a mano, 10 × 10 cm: cada pieza refleja distinto
  g.fillStyle = gris(172); g.fillRect(0, 0, L, L);
  const n = 8, w = L / n;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const v = 178 + azar() * 74, x = i * w + 1, y = j * w + 1, q = g.createLinearGradient(x, y, x + w * (azar() - 0.3), y + w);
    q.addColorStop(0, gris(Math.min(255, v + 20))); q.addColorStop(1, gris(v - 14)); g.fillStyle = q; g.fillRect(x, y, w - 2 - azar(), w - 2 - azar());
  }
}
function brasa(g, L) {                                             // carbón encendido: grietas naranjas entre trozos negros
  g.fillStyle = 'rgb(255,120,30)'; g.fillRect(0, 0, L, L);
  for (let k = 0; k < 90; k++) { const x = azar() * L, y = azar() * L, r = L * (0.03 + azar() * 0.05), v = 14 + azar() * 40; for (const dx of [0, -L, L]) for (const dy of [0, -L, L]) { g.fillStyle = rgb(v + azar() * 60, v * 0.7, v * 0.6, 0.86); g.beginPath(); g.ellipse(x + dx, y + dy, r, r * 0.7, azar() * 3, 0, 6.3); g.fill(); } }
}
function foco(g, L) {                                              // foco empotrado: aro blanco, embudo y lámpara al centro
  g.clearRect(0, 0, L, L);
  for (const [r, c] of [[0.5, 'rgb(236,232,224)'], [0.42, 'rgb(150,142,130)'], [0.38, 'rgb(206,190,164)'], [0.26, 'rgb(255,240,210)']]) { g.fillStyle = c; g.beginPath(); g.arc(L / 2, L / 2, L * r * 0.98, 0, 6.3); g.fill(); }
}
function focoLuz(g, L) {
  g.fillStyle = '#000'; g.fillRect(0, 0, L, L);
  const q = g.createRadialGradient(L / 2, L / 2, 0, L / 2, L / 2, L * 0.38); q.addColorStop(0, 'rgb(255,255,255)'); q.addColorStop(0.62, 'rgb(255,236,200)'); q.addColorStop(0.72, 'rgb(120,80,40)'); q.addColorStop(1, 'rgb(30,18,8)');
  g.fillStyle = q; g.beginPath(); g.arc(L / 2, L / 2, L * 0.38, 0, 6.3); g.fill();
}
function sombra(g, L) {                                            // mancha suave de contacto (rectángulo difuminado)
  const im = g.createImageData(L, L), b = 0.30, s = x => { const u = Math.min(1, Math.max(0, x)); return u * u * (3 - 2 * u); };
  for (let j = 0; j < L; j++) for (let i = 0; i < L; i++) {
    const x = Math.min(i + 0.5, L - i - 0.5) / L, y = Math.min(j + 0.5, L - j - 0.5) / L;
    im.data[(j * L + i) * 4 + 3] = 255 * s(x / b) * s(y / b);
  }
  g.putImageData(im, 0, 0);
}

function tecaCubierta(g, L) {                                      // duelas de teca de 6 cm asoleadas y su calafate negro, a lo largo del barco
  const n = 16, w = L / n;
  for (let i = 0; i < n; i++) {
    const v = 0.90 + azar() * 0.20; g.fillStyle = rgb(196 * v, 158 * v, 116 * v); g.fillRect(i * w, 0, w, L);
    for (let k = 0; k < 70; k++) { g.fillStyle = azar() < 0.62 ? `rgba(104,70,40,${0.05 + azar() * 0.13})` : `rgba(240,214,176,${0.05 + azar() * 0.12})`; g.fillRect(i * w + azar() * w, 0, 0.6 + azar() * 1.6, L); }
    g.fillStyle = 'rgb(38,34,31)'; g.fillRect(i * w, 0, w * 0.085, L);
  }
}
function ventanalNoche(g, W, H) {                                  // lo que se adivina de noche tras el cristal ahumado: plafón encendido, cortinas, lámparas y muebles a contraluz
  const f = g.createLinearGradient(0, 0, 0, H); for (const [p, c] of [[0, '#ffe2b0'], [0.10, '#d9ab6c'], [0.34, '#96693a'], [0.72, '#5a3b20'], [1, '#2a1a0e']]) f.addColorStop(p, c); g.fillStyle = f; g.fillRect(0, 0, W, H);
  for (let x = 0; x < W; x += W / 8) { const q = g.createRadialGradient(x + W / 16, H * 0.02, 0, x + W / 16, H * 0.02, H * 0.55); q.addColorStop(0, 'rgba(255,232,190,0.85)'); q.addColorStop(1, 'rgba(255,220,170,0)'); g.fillStyle = q; g.fillRect(x, 0, W / 8, H); }      // focos del plafón
  for (const x0 of [0.0, 0.47, 0.90]) for (let k = 0; k < 9; k++) { g.fillStyle = k % 2 ? 'rgba(255,226,178,0.34)' : 'rgba(70,42,20,0.42)'; g.fillRect((x0 + k * 0.011) * W, 0, 0.011 * W, H); }      // cortinas recogidas
  for (const x of [0.22, 0.74]) { const q = g.createRadialGradient(x * W, H * 0.62, 0, x * W, H * 0.62, H * 0.42); q.addColorStop(0, 'rgba(255,214,150,0.95)'); q.addColorStop(1, 'rgba(255,196,120,0)'); g.fillStyle = q; g.fillRect((x - 0.12) * W, 0, 0.24 * W, H); g.fillStyle = '#fff0cf'; g.beginPath(); g.moveTo((x - 0.013) * W, H * 0.54); g.lineTo((x + 0.013) * W, H * 0.54); g.lineTo((x + 0.021) * W, H * 0.71); g.lineTo((x - 0.021) * W, H * 0.71); g.fill(); }
  g.fillStyle = 'rgba(16,9,5,0.88)'; for (const [x, y, w] of [[0.12, 0.86, 0.08], [0.27, 0.80, 0.17], [0.60, 0.84, 0.10], [0.79, 0.80, 0.09]]) g.fillRect(x * W, y * H, w * W, H);      // respaldos
  for (const x of [0, 0.25, 0.5, 0.75]) { g.fillStyle = 'rgb(9,7,6)'; g.fillRect(x * W - 2, 0, 5, H); }      // montantes
}
function resplandor(g, L) {                                        // luz bajo el agua: intensa junto al casco y que se deshace en lo hondo
  const q = g.createRadialGradient(L / 2, L / 2, 0, L / 2, L / 2, L / 2); g.fillStyle = '#000'; g.fillRect(0, 0, L, L);
  for (const [r, v] of [[0, 255], [0.18, 190], [0.42, 84], [0.72, 20], [1, 0]]) q.addColorStop(r, rgb(v, v, v)); g.fillStyle = q; g.fillRect(0, 0, L, L);
}
function pantallasPuente(g, W, H) {                                // cuatro pantallas: carta náutica, radar, máquinas y rumbo
  const w = W / 4, c = (x, y, r) => { g.beginPath(); g.arc(x, y, r, 0, 6.3); g.stroke(); }; g.fillStyle = 'rgb(4,10,16)'; g.fillRect(0, 0, W, H);
  g.fillStyle = 'rgb(20,74,104)'; g.fillRect(4, 4, w - 8, H - 8); g.fillStyle = 'rgb(214,190,120)'; g.beginPath(); g.ellipse(w * 0.62, H * 0.36, w * 0.24, H * 0.20, 0.5, 0, 6.3); g.fill(); g.fillStyle = 'rgb(96,140,88)'; g.beginPath(); g.ellipse(w * 0.62, H * 0.35, w * 0.17, H * 0.13, 0.5, 0, 6.3); g.fill();
  g.strokeStyle = 'rgba(170,220,235,0.55)'; g.lineWidth = 1.4; for (const k of [1.35, 1.75, 2.2]) { g.beginPath(); g.ellipse(w * 0.62, H * 0.36, w * 0.24 * k, H * 0.20 * k, 0.5, 0, 6.3); g.stroke(); }
  g.strokeStyle = 'rgb(255,96,80)'; g.lineWidth = 3; g.beginPath(); g.moveTo(w * 0.12, H * 0.88); g.lineTo(w * 0.24, H * 0.62); g.lineTo(w * 0.34, H * 0.50); g.stroke();
  g.fillStyle = 'rgb(3,20,14)'; g.fillRect(w + 4, 4, w - 8, H - 8); g.strokeStyle = 'rgba(70,235,150,0.65)'; g.lineWidth = 1.6; for (const r of [0.14, 0.28, 0.42]) c(w * 1.5, H / 2, H * r);
  const q = g.createLinearGradient(w * 1.5, H / 2, w * 1.8, H * 0.2); q.addColorStop(0, 'rgba(90,255,170,0.75)'); q.addColorStop(1, 'rgba(90,255,170,0)'); g.fillStyle = q; g.beginPath(); g.moveTo(w * 1.5, H / 2); g.arc(w * 1.5, H / 2, H * 0.42, -1.1, -0.45); g.fill();
  g.fillStyle = 'rgb(150,255,190)'; for (let k = 0; k < 9; k++) { const a = azar() * 6.3, r = H * (0.12 + azar() * 0.28); g.beginPath(); g.arc(w * 1.5 + Math.cos(a) * r, H / 2 + Math.sin(a) * r, 2 + azar() * 4, 0, 6.3); g.fill(); }
  for (const [x, y, v, k] of [[2.27, 0.33, 0.70, '90,220,255'], [2.73, 0.33, 0.70, '90,220,255'], [2.27, 0.78, 0.45, '255,196,90'], [2.73, 0.78, 0.55, '255,196,90']]) { g.lineWidth = 7; g.strokeStyle = 'rgba(255,255,255,0.13)'; g.beginPath(); g.arc(w * x, H * y, H * 0.155, 2.4, 7.0); g.stroke(); g.strokeStyle = `rgb(${k})`; g.beginPath(); g.arc(w * x, H * y, H * 0.155, 2.4, 2.4 + 4.6 * v); g.stroke(); g.fillStyle = '#fff'; g.font = `600 ${H * 0.10}px sans-serif`; g.textAlign = 'center'; g.fillText(`${Math.round(v * 100)}`, w * x, H * y + H * 0.035); }
  g.strokeStyle = 'rgba(235,240,245,0.8)'; g.lineWidth = 2; c(w * 3.5, H / 2, H * 0.36); for (let k = 0; k < 36; k++) { const a = k * Math.PI / 18, r = k % 9 ? 0.33 : 0.28; g.beginPath(); g.moveTo(w * 3.5 + Math.cos(a) * H * 0.36, H / 2 + Math.sin(a) * H * 0.36); g.lineTo(w * 3.5 + Math.cos(a) * H * r, H / 2 + Math.sin(a) * H * r); g.stroke(); }
  g.fillStyle = 'rgb(255,120,90)'; g.beginPath(); g.moveTo(w * 3.5, H * 0.24); g.lineTo(w * 3.5 - 9, H * 0.52); g.lineTo(w * 3.5 + 9, H * 0.52); g.fill(); g.fillStyle = '#fff'; g.font = `600 ${H * 0.12}px sans-serif`; g.fillText('140°', w * 3.5, H * 0.70);
}

const T = {};      // texturas compartidas (se crean una sola vez, bajo demanda)
const t = (k, f) => (T[k] ??= f());

const S = (o) => new THREE.MeshStandardMaterial(o);
const col = (r, g, b) => new THREE.Color(r, g, b);
/** Material que se enciende con la hora. `cuando`: 'int' = luz de interior (empieza a prender desde la tarde),
 *  'agua' = albercas (un poco antes del anochecer), sin valor = alumbrado exterior (sigue a amb.luces). */
function luz(nombre, base, emis, dia, noche, extra = {}, cuando, tarde) {
  const m = S({ color: base, emissive: emis, emissiveIntensity: dia, roughness: 0.6, ...extra });
  m.userData.luz = { dia, noche, cuando, tarde };       // `tarde`: brillo con el sol bajo (contra un cielo aún claro hace falta más que de noche)
  vivos.push(m);
  return m;
}
const MURO_LUZ = col(1.0, 0.84, 0.66);                            // lo que devuelve un muro claro bajo esa misma luz
const CALIDO = col(1.0, 0.75, 0.50);                              // 3000 K con el ojo ya adaptado: miel, no naranja
/** Material escaneado (tex/escaneo/, lo prepara herramientas/materiales/prepara.py). El mapa es neutro, con promedio 0.5:
 *  `r, g, b` es el albedo real de la pieza. `m` = metros por repetición; `rug` multiplica la rugosidad medida. */
const capaEsc = (id, m, s, color) => t('esc_' + id + s + m, () => tex('escaneo/' + id + s + '.webp', m, color));
const mapas = (id, m, rel = 1) => ({ map: capaEsc(id, m, '', true), normalMap: capaEsc(id, m, '_n', false), normalScale: new THREE.Vector2(rel, rel) });
const esc = (id, m, [r, g, b], { rug = 1, rel = 1, ...extra } = {}) => { const arm = capaEsc(id, m, '_r', false); return S({ color: col(r * 2, g * 2, b * 2), ...mapas(id, m, rel), roughnessMap: arm, aoMap: arm, aoMapIntensity: 0.9, roughness: rug, ...extra }); };
const trama = () => t('tejido', () => pinta(256, 0.22, tejido));
const tela = (c, extra = {}) => S({ color: c.clone().multiplyScalar(1.75), roughness: 0.95, side: THREE.DoubleSide, ...mapas('lino', 0.27, 1.2), ...extra });
const madera = (c, m = 1.6, r = 0.6, extra = {}) => S({ color: c, map: t('madera' + m, () => tex('madera.jpg', m)), normalMap: t('madera_n' + m, () => tex('madera_n.jpg', m, false)), roughness: r, ...extra });
const hoja = (nombre, base, flor) => { const tx = t('fol_' + nombre, () => pinta(256, 0.9, follaje(base, flor))); return S({ color: col(1, 1, 1), map: tx, bumpMap: tx, bumpScale: 1.5, roughness: 0.8 }); };
const calada = (nombre, f, lado, extra = {}) => S({ map: t(nombre, () => pinta(lado, 1, f, true, true)), alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.85, ...extra });
const arte = (nombre, f) => { const tx = t(nombre, () => pinta([256, 320], 1, f, true, true)); return luz(nombre, col(1, 1, 1), col(1, 0.82, 0.62), 0.03, 0.32, { map: tx, emissiveMap: tx, roughness: 0.75 }, 'int'); };
const piedra = (c, m, extra = {}) => S({ color: c, map: t('piedra' + m, () => tex('piedra.jpg', m)), normalMap: t('piedra_n' + m, () => tex('piedra_n.jpg', m, false)), roughness: 0.88, ...extra });

/** Junta distinta para cada pieza: el sombreador sabe en qué loseta está (UV en metros) y a cada una le da su tono, su
 *  ladeo de un pelo (el reflejo se quiebra de pieza en pieza) y, con `revuelve`, otro pedazo de la textura volteado al
 *  azar: la veta no se repite. `junta` = ancho en metros de la junta que se dibuja (0 = ya viene en la textura). */
function porPieza(m, metros, { an, al, soga = 0, par = 0, tinte = 0.05, ladeo = 0.004, revuelve = false, junta = 0, tono = [0.60, 0.57, 0.52] }) {
  const f = v => v.toFixed(5);
  m.onBeforeCompile = sh => {
    let s = sh.fragmentShader.replace('#include <common>', `#include <common>
      vec3 azarP( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * vec3( 0.1031, 0.1030, 0.0973 ) ); q += dot( q, q.yxz + 33.33 ); return fract( ( q.xxy + q.yzz ) * q.zyx ); }`)
      .replace('#include <map_fragment>', `
      vec2 mP = vMapUv * ${f(metros)}; float rP = floor( mP.y / ${f(al)} ); mP.x += ${f(soga)} * step( 0.5, abs( mod( rP, 2.0 ) - ${f(par)} ) );
      vec2 idP = vec2( floor( mP.x / ${f(an)} ), rP ), enP = fract( vec2( mP.x / ${f(an)}, mP.y / ${f(al)} ) ); vec3 aP = azarP( idP + 7.31 );
      ${revuelve ? 'vec2 vP = sign( aP.xy - 0.5 ), uvP = vMapUv * vP + aP.yz * 7.0; vec4 sampledDiffuseColor = textureGrad( map, uvP, dFdx( vMapUv ) * vP, dFdy( vMapUv ) * vP );' : 'vec4 sampledDiffuseColor = texture2D( map, vMapUv );'}
      diffuseColor *= sampledDiffuseColor; diffuseColor.rgb *= 1.0 + ( aP.z - 0.5 ) * ${f(2 * tinte)};
      float juntaP = 0.0;
      ${junta ? `{ vec2 bP = min( enP, 1.0 - enP ) * vec2( ${f(an)}, ${f(al)} ), wP = fwidth( mP ) * 0.75 + 0.0001; vec2 jP = ( 1.0 - smoothstep( vec2( ${f(junta / 2)} ), ${f(junta / 2)} + wP, bP ) ) * clamp( ${f(junta)} / wP, 0.0, 1.0 ); juntaP = max( jP.x, jP.y ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( ${tono.map(f).join(', ')} ), juntaP ); }` : ''}`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n      roughnessFactor = mix( roughnessFactor * ( 0.9 + 0.35 * aP.x ), 0.85, juntaP );')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n      normal = normalize( normal + ( aP - 0.5 ) * ${f(2 * ladeo)} );`);
    sh.fragmentShader = s;
  };
  m.customProgramCacheKey = () => `pieza${[metros, an, al, soga, par, tinte, ladeo, revuelve, junta]}`;
  return m;
}
/** Duela: cada hilada de tablas se recorre por su cuenta y cada una trae su tono, así el dibujo de la tabla nunca se repite. */
function hiladas(m, n) {
  m.onBeforeCompile = sh => {
    const c = k => THREE.ShaderChunk[k].replace(/vMapUv|vNormalMapUv|vRoughnessMapUv/g, 'uvH');
    sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', `float hH = floor( vMapUv.y * ${n}.0 ), aH = fract( sin( hH * 12.9898 ) * 43758.5453 ); vec2 uvH = vMapUv + vec2( aH * 5.0, 0.0 );
      ${c('map_fragment')}
      float tH = floor( ( uvH.x + fract( aH * 17.0 ) ) * 0.5 ); diffuseColor.rgb *= 0.93 + 0.14 * fract( sin( hH * 3.17 + tH * 7.7 ) * 951.7 );`)
      .replace('#include <roughnessmap_fragment>', c('roughnessmap_fragment')).replace('#include <normal_fragment_maps>', c('normal_fragment_maps'));
  };
  m.customProgramCacheKey = () => 'hiladas' + n;
  return m;
}
/** Tapete con pelo: la lana se despeina en manchas, atrapa luz de canto y el hilo se ve de cerca (UV 0..1; el grano va en metros de mundo). */
function lana(m) {
  m.onBeforeCompile = sh => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vLana;').replace('#include <project_vertex>', `#include <project_vertex>
      { vec4 pL = vec4( transformed, 1.0 );
      #ifdef USE_INSTANCING
        pL = instanceMatrix * pL;
      #endif
      #ifdef USE_BATCHING
        pL = batchingMatrix * pL;
      #endif
        vLana = ( modelMatrix * pL ).xz; }`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      varying vec2 vLana;
      float hL( vec2 p ) { p = fract( p * vec2( 0.3183, 0.3678 ) + 0.1 ); p *= 17.0; return fract( p.x * p.y * ( p.x + p.y ) * 3.7 ); }
      float rL( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( hL( i ), hL( i + vec2( 1, 0 ) ), f.x ), mix( hL( i + vec2( 0, 1 ) ), hL( i + vec2( 1, 1 ) ), f.x ), f.y ); }`)
      .replace('#include <map_fragment>', `#include <map_fragment>
      vec2 pL = mod( vLana, 64.0 ); float lejosL = clamp( fwidth( pL.x ) * 260.0, 0.0, 1.0 ), mechon = rL( pL * 9.0 ) * 0.6 + rL( pL * 27.0 ) * 0.4, fibra = mix( rL( pL * vec2( 420.0, 190.0 ) + mechon * 3.0 ), 0.5, lejosL );
      diffuseColor.rgb *= 0.80 + 0.20 * mechon + 0.26 * fibra;`)
      .replace('#include <opaque_fragment>', `float cantoL = pow( 1.0 - clamp( abs( dot( normalize( vNormal ), normalize( vViewPosition ) ) ), 0.0, 1.0 ), 3.0 );
      outgoingLight *= 1.0 + 0.30 * cantoL * ( 0.6 + 0.8 * fibra );
      #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'lana';
  return m;
}
/** Luz que se suma sobre lo que haya detrás (sin tapar): sólo brilla con las lámparas encendidas. */
function suma(nombre, mapa, noche, tarde) {
  const m = luz(nombre, col(0, 0, 0), col(1.0, 0.74, 0.47), 0.0, noche, { emissiveMap: mapa, roughness: 1, envMapIntensity: 0, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }, 'int', tarde ?? noche);
  m.onBeforeCompile = sh => {                                       // sólo suma su propia luz: ni refleja ni recibe
    sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>', `outgoingLight = totalEmissiveRadiance;
      #ifdef TONE_MAPPING
        outgoingLight = pow( outgoingLight * 0.62, vec3( 2.2 ) );      // sin revelado la suma ocurre ya codificada: se compensa para no quemar
      #endif
      #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'suma';
  return m;
}
const BRISA = { value: 0 };                                        // reloj de la brisa (lo mueve actualizaMateriales)
/** Pintura de barco: pulida como espejo y, cerca del agua, con la red de luz que le devuelven las olas. No pide otra luz ni otra
 *  pasada: reparte la que el casco ya recibe, así de noche se apaga sola. En celulares se queda sólo lo pulido. */
function barniz(m) {
  if (CHICO) return m;
  m.onBeforeCompile = sh => {
    sh.uniforms.uBrisa = BRISA;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vMar;').replace('#include <project_vertex>', `#include <project_vertex>
      { vec4 pR = vec4( transformed, 1.0 );
      #ifdef USE_INSTANCING
        pR = instanceMatrix * pR;
      #endif
      #ifdef USE_BATCHING
        pR = batchingMatrix * pR;
      #endif
        vMar = ( modelMatrix * pR ).xyz; }`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vMar; uniform float uBrisa;').replace('#include <opaque_fragment>', `
      float faja = ( 1.0 - smoothstep( 0.1, 3.0, vMar.y ) ) * ( 1.0 - smoothstep( 40.0, 110.0, vViewPosition.z ) );
      if ( faja > 0.01 ) {
        vec3 nR = inverseTransformDirection( normal, viewMatrix ); faja *= 1.0 - smoothstep( 0.45, 0.85, abs( nR.y ) );
        vec2 pR = vec2( ( vMar.x + vMar.z ) * 0.8, vMar.y * 2.2 );
        pR += 0.35 * vec2( sin( pR.y * 1.9 + uBrisa * 0.9 ), sin( pR.x * 1.3 - uBrisa * 0.7 ) );
        float a = abs( sin( pR.x * 2.3 + pR.y * 1.1 + uBrisa * 0.8 ) ), b = abs( sin( pR.x * 1.5 - pR.y * 2.1 - uBrisa * 1.1 ) ), c = abs( sin( pR.x * 0.7 + pR.y * 3.1 + uBrisa * 0.6 ) );
        float red = pow( 1.0 - min( a, min( b, c + 0.12 ) ), 4.0 ) * ( 0.55 + 0.45 * sin( pR.x * 0.37 - uBrisa * 0.33 ) );
        outgoingLight += ( ( reflectedLight.indirectDiffuse + reflectedLight.directDiffuse * 0.5 ) * 0.34 + reflectedLight.indirectSpecular * 1.1 ) * red * faja;
      }
      #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'barniz';
  return m;
}
/** Tela colgada: la brisa la mece de abajo (la V cuenta los metros desde el riel) y la luz de afuera la atraviesa; donde
 *  la onda queda de canto hay más tela y pasa menos. `mece` = metros de vaivén por metro² de caída, `pasa` = translucidez. */
function colgada(m, mece, pasa, capa, detras = false) {          // `detras`: cuelga tras otra tela, la brisa la lleva hacia el cristal y nunca atraviesa a la de adelante
  m.onBeforeCompile = sh => {
    sh.uniforms.uBrisa = BRISA;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uBrisa;').replace('#include <begin_vertex>', `#include <begin_vertex>
      { float cae = max( 0.0, uv.y - 1.0 ); vec3 pB = position;
      #ifdef USE_INSTANCING
        pB = ( instanceMatrix * vec4( position, 1.0 ) ).xyz;
      #endif
      #ifdef USE_BATCHING
        pB = ( batchingMatrix * vec4( position, 1.0 ) ).xyz;
      #endif
        float fB = pB.x * 0.9 + pB.z * 1.1, racha = 0.45 + 0.55 * sin( uBrisa * 0.31 + fB * 0.13 );
        float vB = 0.62 * sin( uBrisa * 0.95 + fB ) + 0.28 * sin( uBrisa * 1.9 + fB * 2.3 - cae * 1.4 ) + 0.10 * sin( uBrisa * 3.7 + fB * 5.0 - cae * 3.0 );
        ${detras ? `float dB = ${mece.toFixed(4)} * cae * cae * racha * ( vB - 0.35 ); transformed.z += dB > 0.0 ? dB * 0.12 : dB;` : `transformed.z += ${mece.toFixed(4)} * cae * cae * racha * ( vB + 0.35 );`}
        transformed.x += ${(mece * 0.25).toFixed(4)} * cae * cae * racha * sin( uBrisa * 1.3 + fB * 1.7 - cae ); }`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>', `
      float canB = clamp( abs( dot( normalize( normal ), normalize( vViewPosition ) ) ), 0.12, 1.0 );
      ${capa ? `diffuseColor.a = 1.0 - pow( 1.0 - diffuseColor.a, 1.0 / canB );` : ''}
      outgoingLight += diffuseColor.rgb * irradiancePasa * ${pasa.toFixed(3)} * mix( 0.45, 1.0, canB );
      #include <opaque_fragment>`)
      .replace('#include <lights_fragment_begin>', `#include <lights_fragment_begin>
      vec3 irradiancePasa = vec3( 0.0 );
      #if NUM_DIR_LIGHTS > 0
        irradiancePasa += directionalLights[ 0 ].color * techoSol * max( 0.0, - dot( geometryNormal, directionalLights[ 0 ].direction ) ) * 0.32;
      #endif
      irradiancePasa += getHemisphereLightIrradiance( hemisphereLights[ 0 ], - geometryNormal ) * 0.32 * techoLuz;`);
  };
  m.customProgramCacheKey = () => `colgada${mece}_${pasa}_${capa}_${detras}`;
  return m;
}

/** LA PALETA: el color real (albedo, 0 a 1) de lo que más se repite en la isla. Cambiar «teca» aquí la cambia en los edificios,
 *  las casas del árbol, los muebles, los utensilios de madera y las esculturas, sin tocar nada más. */
export const PALETA = {
  teca: [0.40, 0.235, 0.125], nogal: [0.155, 0.090, 0.055], roble: [0.58, 0.44, 0.29], deck: [0.33, 0.205, 0.120],
  estuco: [0.80, 0.765, 0.70], estuco_arena: [0.55, 0.45, 0.33], coralina: [0.50, 0.44, 0.35], travertino: [0.60, 0.52, 0.41], caliza: [0.68, 0.63, 0.54],
  volcanica: [0.17, 0.155, 0.145], concreto: [0.40, 0.39, 0.37], adoquin: [0.52, 0.47, 0.39], laja: [0.50, 0.43, 0.34], paja: [0.36, 0.265, 0.155],
};
const DE_FABRICA = structuredClone(PALETA);
/** Cuánto se ha movido un color de la paleta respecto al original: lo usan las piezas que ya traen su tono pintado. */
export const deriva = nombre => PALETA[nombre].map((v, i) => v / DE_FABRICA[nombre][i]);

const RECETAS = {
  // Obra
  estuco: () => esc('estuco', 2.4, PALETA.estuco, { rel: 1.5 }),
  estuco_arena: () => esc('estuco', 2.4, PALETA.estuco_arena, { rel: 1.5 }),
  // Muros y plafón de interior: de noche «recogen» la luz cálida del cuarto (no hay luz rebotada real)
  interior: () => luz('interior', col(0.82, 0.812, 0.79), MURO_LUZ, 0.035, 0.11, { roughness: 0.92 }, 'int', 0.14),
  plafon: () => luz('plafon', col(0.92, 0.915, 0.90), MURO_LUZ, 0.030, 0.13, { roughness: 0.95 }, 'int', 0.18),
  piedra_muro: () => esc('coralina', 2, PALETA.coralina),
  piedra_bola: () => piedra(col(0.78, 0.72, 0.64), 1.5, { roughness: 0.8 }),
  piedra_volcanica: () => esc('volcanica', 2, PALETA.volcanica),
  piedra_oscura: () => S({ color: col(0.13, 0.13, 0.135), map: t('rocav2', () => tex('roca_volcanica.jpg', 1.6)), normalMap: t('rocav_n2', () => tex('roca_volcanica_n.jpg', 1.6, false)), normalScale: new THREE.Vector2(0.25, 0.25), roughness: 0.36 }),
  roca_obj: () => esc('roca', 2.7, [0.30, 0.27, 0.235]),
  travertino: () => esc('losa', 2.4, PALETA.travertino, { rug: 0.85 }),
  caliza: () => esc('losa', 3.2, PALETA.caliza, { rug: 0.75 }),
  marmol: () => S({ color: col(0.97, 0.96, 0.94), map: t('marmol', () => pinta(CHICO ? 512 : 1024, 3.0, marmol)), roughness: 0.14, metalness: 0.0, envMapIntensity: 1.2 }),
  marmol_piso: () => porPieza(S({ color: col(0.95, 0.94, 0.92), map: t('marmol', () => pinta(CHICO ? 512 : 1024, 3.0, marmol)), roughness: 0.15, envMapIntensity: 1.2 }), 3.0, { an: 1.2, al: 0.6, soga: 0.6, tinte: 0.022, ladeo: 0.0022, revuelve: true, junta: 0.0024 }),
  concreto: () => esc('concreto', 2, PALETA.concreto, { rug: 1.4 }),
  asfalto: () => esc('asfalto', 2, [0.085, 0.085, 0.09]),
  blanco_pintura: () => S({ color: col(0.86, 0.86, 0.84), roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }),
  blanco_laca: () => S({ color: col(0.95, 0.95, 0.94), roughness: 0.22, envMapIntensity: 1.2 }),
  adoquin: () => esc('adoquin', 2.4, PALETA.adoquin, { rug: 1.15 }),
  mosaico: () => S({ color: col(0.80, 0.98, 1.0), map: t('mosaico', () => pinta(CHICO ? 512 : 1024, 1.6, mosaico)), roughness: 0.3 }),
  // Azoteas (herramientas/estudio/azoteas.py)
  panel_solar: () => S({ color: col(1, 1, 1), map: t('panel_solar', () => pinta([256, 420], 1, panelSolar, true, true)), roughness: 0.12, metalness: 0.35, envMapIntensity: 1.1 }),
  azotea_verde: () => { const tx = t('azotea_verde', () => pinta(CHICO ? 256 : 512, 3.4, azoteaVerde)); return S({ color: col(1, 1, 1), map: tx, bumpMap: tx, bumpScale: 3, roughness: 1 }); },
  grava: () => { const tx = t('grava', () => pinta(CHICO ? 256 : 512, 1.25, grava)); return S({ color: col(0.92, 0.92, 0.92), map: tx, bumpMap: tx, bumpScale: 2, roughness: 0.95 }); },
  // Madera y techos
  teca: () => esc('teca', 1, PALETA.teca, { rug: 0.9 }),
  nogal: () => esc('nogal', 1, PALETA.nogal, { rug: 0.62 }),
  madera_oscura: () => esc('teca', 1, [0.062, 0.042, 0.030], { rug: 0.8 }),
  madera_clara: () => esc('roble', 1, PALETA.roble, { rug: 1.1 }),
  deck: () => esc('deck', 1.8, PALETA.deck, { rug: 1.05 }),
  duela: () => hiladas(luz('duela', col(0.90, 0.665, 0.455), col(0.9, 0.6, 0.36), 0.0, 0.03, { ...mapas('duela', 2.4), roughnessMap: capaEsc('duela', 2.4, '_r', false), roughness: 0.55, envMapIntensity: 1.25 }, 'int'), 14),
  celosia: () => calada('celosia', celosia, 256, { roughness: 0.7 }),
  paja: () => esc('paja', 2.5, PALETA.paja, { side: THREE.DoubleSide }),
  paja_borde: () => esc('paja', 2.5, [0.24, 0.175, 0.10], { side: THREE.DoubleSide }),
  paja_bajo: () => S({ color: col(0.42, 0.32, 0.2), roughness: 1 }),
  ratan: () => luz('ratan', col(0.9, 0.8, 0.62), CALIDO, 0.0, 0.9, { map: t('ratan', () => pinta(256, 0.16, ratan)), side: THREE.DoubleSide, roughness: 0.9 }, 'int'),
  barro: () => S({ color: col(0.60, 0.34, 0.22), roughness: 0.85, map: t('estuco', () => tex('estuco.jpg', 3)) }),
  // Cristal y metal
  vidrio: () => { const m = S({ color: col(0.30, 0.42, 0.46), metalness: 1, roughness: 0.04, transparent: true, opacity: 0.55, depthWrite: false, envMapIntensity: 1.5, side: THREE.DoubleSide }); cristales.push(m); return m; },
  vidrio_corre: () => { const m = corredizo(S({ color: col(0.30, 0.42, 0.46), metalness: 1, roughness: 0.04, transparent: true, opacity: 0.42, depthWrite: false, envMapIntensity: 1.5, side: THREE.DoubleSide }), 'vidrio_corre'); cristales.push(m); return m; },      // la hoja del ventanal (mando.js)
  vidrio_baranda: () => S({ color: col(0.70, 0.86, 0.88), metalness: 1, roughness: 0.04, transparent: true, opacity: 0.16, depthWrite: false, envMapIntensity: 2.0, side: THREE.DoubleSide }),
  vidrio_oscuro: () => S({ color: col(0.03, 0.05, 0.07), metalness: 0.9, roughness: 0.06, envMapIntensity: 2.2 }),
  espejo: () => S({ color: col(0.9, 0.92, 0.93), metalness: 1, roughness: 0.02, envMapIntensity: 2 }),
  negro: () => S({ color: col(0.035, 0.035, 0.04), metalness: 0.6, roughness: 0.45 }),
  acero: () => S({ color: col(0.78, 0.79, 0.80), metalness: 1, roughness: 0.22 }),
  bronce: () => S({ color: col(0.70, 0.48, 0.24), metalness: 1, roughness: 0.32 }),
  bronce_oscuro: () => S({ color: col(0.17, 0.12, 0.08), metalness: 0.85, roughness: 0.42 }),
  bronce_corre: () => corredizo(S({ color: col(0.36, 0.25, 0.14), metalness: 0.95, roughness: 0.36 }), 'bronce_corre'),      // herrajes que viajan: carritos, contrapesos y marco de las hojas
  laton: () => S({ color: col(0.86, 0.64, 0.30), metalness: 1, roughness: 0.26, side: THREE.DoubleSide }),
  casco: () => barniz(S({ color: col(0.94, 0.94, 0.93), roughness: 0.13, metalness: 0.04, envMapIntensity: 1.3 })),
  casco_azul: () => barniz(S({ color: col(0.009, 0.024, 0.066), roughness: 0.08, metalness: 0.05, envMapIntensity: 1.5 })),
  // Yates: cascos, cubierta de teca calafateada, ventanal que de día refleja y de noche se entibia, y sus luces
  casco_perla: () => barniz(S({ color: col(0.80, 0.72, 0.60), roughness: 0.15, metalness: 0.30, envMapIntensity: 1.4 })),
  casco_grafito: () => barniz(S({ color: col(0.060, 0.064, 0.072), roughness: 0.11, metalness: 0.30, envMapIntensity: 1.6 })),
  teca_cubierta: () => S({ color: col(1, 1, 1), map: t('teca_cubierta', () => pinta(CHICO ? 512 : 1024, 0.96, tecaCubierta)), roughness: 0.72, envMapIntensity: 0.8 }),
  vidrio_yate: () => { const m = luz('vidrio_yate', col(0.050, 0.056, 0.060), col(1.0, 0.86, 0.70), 0.0, 0.62, { metalness: 0.55, roughness: 0.06, envMapIntensity: 1.5, emissiveMap: t('ventanal_noche', () => pinta([CHICO ? 512 : 1024, 192], 1, ventanalNoche, true, true)) }, 'int', 0.30); m.userData.pasaLuz = true; return m; },
  vidrio_interior: () => S({ color: col(0.62, 0.74, 0.76), metalness: 1, roughness: 0.04, transparent: true, opacity: 0.13, depthWrite: false, envMapIntensity: 1.2, side: THREE.DoubleSide }),
  moqueta: () => { const tx = t('moqueta', () => pinta(CHICO ? 256 : 512, 0.84, moqueta)); return lana(S({ color: col(0.92, 0.80, 0.66), map: tx, bumpMap: tx, bumpScale: 2.6, roughness: 1, envMapIntensity: 0.5 })); },      // tono miel a propósito: la luz que entra del mar es azul y lo empareja
  luz_cortesia: () => luz('luz_cortesia', col(0.90, 0.86, 0.78), CALIDO, 0.0, 2.6),
  luz_submarina: () => { const m = suma('luz_submarina', t('resplandor', () => pinta(128, 1, resplandor, true, true)), 1.5); m.emissive.copy(col(0.05, 0.80, 0.86)); m.userData.orden = 3; return m; },
  pantalla_puente: () => { const tx = t('pantallas_puente', () => pinta([1024, 256], 1, pantallasPuente, true, true)); return luz('pantalla_puente', col(0.05, 0.05, 0.05), col(1, 1, 1), 0.75, 0.62, { emissiveMap: tx, roughness: 0.15 }); },
  ceramica: () => S({ color: col(0.95, 0.95, 0.94), roughness: 0.12, side: THREE.DoubleSide }),
  // Telas y plantas
  tela_blanca: () => tela(col(0.93, 0.92, 0.89)),
  tela_arena: () => tela(col(0.76, 0.66, 0.52)),
  tela_turquesa: () => tela(col(0.10, 0.56, 0.60)),
  tela_coral: () => tela(col(0.86, 0.36, 0.26)),
  lino: () => tela(col(0.84, 0.80, 0.72)),
  sabana: () => tela(col(0.97, 0.96, 0.94), { roughness: 0.8 }),
  // Interiores de cuarto: lambrín, azulejo de regadera, velo, foco empotrado y sombra de contacto
  lambrin: () => S({ color: col(0.50, 0.36, 0.25), map: t('lambrin', () => pinta(256, 0.48, lambrin)), bumpMap: t('lambrin', () => pinta(256, 0.48, lambrin)), bumpScale: 2.2, roughness: 0.55 }),
  azulejo: () => porPieza(S({ color: col(0.80, 0.86, 0.83), map: t('azulejo', () => pinta(CHICO ? 256 : 512, 0.6, azulejo)), bumpMap: t('azulejo', () => pinta(CHICO ? 256 : 512, 0.6, azulejo)), bumpScale: 1.1, roughness: 0.13, envMapIntensity: 1.0 }), 0.6, { an: 0.3, al: 0.1, soga: 0.15, par: 1, tinte: 0.075, ladeo: 0.016 }),
  // Villas y Villa Horizonte: laja, zellige, piedra verde, laca de piano, terciopelo y brasas
  laja: () => esc('laja', 1.15, PALETA.laja),
  laja_volcan: () => esc('laja', 1.15, [0.13, 0.125, 0.12]),
  zellige: () => porPieza(S({ color: col(0.34, 0.66, 0.62), map: t('zellige', () => pinta(CHICO ? 256 : 512, 0.8, zellige)), bumpMap: t('zellige', () => pinta(CHICO ? 256 : 512, 0.8, zellige)), bumpScale: 0.9, roughness: 0.14, envMapIntensity: 1.0 }), 0.8, { an: 0.1, al: 0.1, tinte: 0.05, ladeo: 0.018 }),
  zellige_crudo: () => porPieza(S({ color: col(0.95, 0.80, 0.70), map: t('zellige', () => pinta(CHICO ? 256 : 512, 0.8, zellige)), bumpMap: t('zellige', () => pinta(CHICO ? 256 : 512, 0.8, zellige)), bumpScale: 0.9, roughness: 0.16, envMapIntensity: 0.9 }), 0.8, { an: 0.1, al: 0.1, tinte: 0.07, ladeo: 0.018 }),
  zellige_olivo: () => porPieza(S({ color: col(0.42, 0.46, 0.30), map: t('zellige', () => pinta(CHICO ? 256 : 512, 0.8, zellige)), bumpMap: t('zellige', () => pinta(CHICO ? 256 : 512, 0.8, zellige)), bumpScale: 0.9, roughness: 0.18, envMapIntensity: 0.9 }), 0.8, { an: 0.1, al: 0.1, tinte: 0.05, ladeo: 0.018 }),
  marmol_verde: () => S({ color: col(0.16, 0.34, 0.27), map: t('marmol', () => pinta(CHICO ? 512 : 1024, 3.0, marmol)), roughness: 0.12, envMapIntensity: 1.2 }),
  pano_verde: () => tela(col(0.10, 0.27, 0.20)),
  terciopelo_azul: () => tela(col(0.15, 0.28, 0.36), { roughness: 0.8 }),
  terciopelo_vino: () => tela(col(0.17, 0.028, 0.050), { roughness: 0.8 }),                     // el de los muros y muebles; «terciopelo», abajo, es el de los objetos y pinta con el color de cada vértice
  tela_olivo: () => tela(col(0.36, 0.38, 0.24)),
  tela_marina: () => tela(col(0.075, 0.185, 0.40)),
  marmol_rosa: () => S({ color: col(0.90, 0.70, 0.63), map: t('marmol', () => pinta(CHICO ? 512 : 1024, 3.0, marmol)), roughness: 0.13, envMapIntensity: 1.2 }),
  directorio: () => S({ color: col(0.95, 0.92, 0.86), roughness: 0.5 }),                       // la placa del mapa de cada piso de Casa Marea: el plano se lo pinta objetos/capa_tienda.js
  laca_negra: () => S({ color: col(0.012, 0.012, 0.014), roughness: 0.06, metalness: 0.1, envMapIntensity: 1.6 }),
  cuero_miel: () => S({ color: col(0.50, 0.27, 0.12), roughness: 0.46, side: THREE.DoubleSide }),
  cuero_negro: () => S({ color: col(0.05, 0.045, 0.045), roughness: 0.42, side: THREE.DoubleSide }),
  luz_cava: () => luz('luz_cava', col(0.42, 0.27, 0.16), col(1.0, 0.50, 0.20), 0.10, 0.42, { roughness: 0.7 }, 'int', 0.34),
  luz_brasa: () => { const tx = t('brasa', () => pinta(128, 0.4, brasa)); const m = luz('luz_brasa', col(0.25, 0.10, 0.05), col(1.0, 0.42, 0.12), 0.8, 1.1, { map: tx, emissiveMap: tx }); m.userData.parpadea = true; return m; },
  velo: () => corredizo(colgada(S({ color: col(0.98, 0.975, 0.96), roughness: 0.95, side: THREE.DoubleSide, transparent: true, opacity: 0.40, depthWrite: false, map: trama() }), 0.022, 1.15, true, true), 'velo'),
  foco: () => luz('foco', col(1, 1, 1), col(1.0, 0.80, 0.52), 0.35, 4.2, { map: t('foco', () => pinta(64, 1, foco, true, true)), emissiveMap: t('foco_luz', () => pinta(64, 1, focoLuz, true, true)), alphaTest: 0.5 }, 'int', 4.6),
  sombra_suave: () => new THREE.MeshBasicMaterial({ color: 0x120a05, map: t('sombra', () => pinta(64, 1, sombra)), transparent: true, opacity: 0.62, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }),
  capitone: () => S({ color: col(0.74, 0.66, 0.55), roughness: 0.95, map: t('capitone', () => pinta(256, 0.5, capitone)), bumpMap: t('capitone', () => pinta(256, 0.5, capitone)), bumpScale: 3 }),
  cortina: () => corredizo(colgada(luz('cortina', col(1.50, 1.42, 1.28), CALIDO, 0.0, 0.16, { roughness: 0.95, side: THREE.DoubleSide, ...mapas('lino', 0.34, 1.5) }, 'int', 0.22), 0.0018, 0.10, false), 'cortina'),
  persiana: () => corredizo(luz('persiana', col(0.90, 0.86, 0.78), CALIDO, 0.0, 0.10, { roughness: 0.92, side: THREE.DoubleSide, ...mapas('lino', 0.5, 0.9) }, 'int', 0.18), 'persiana'),
  gasa: () => colgada(S({ color: col(0.97, 0.96, 0.93), roughness: 0.9, side: THREE.DoubleSide, transparent: true, opacity: 0.60, depthWrite: false, map: trama() }), 0.016, 0.9, true),
  tapete: () => lana(S({ map: t('tapete', () => pinta(CHICO ? 512 : 1024, 1, tapete)), roughness: 1, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 })),
  flecos: () => S({ map: t('flecos', () => pinta(256, 1, flecos, true, true)), alphaTest: 0.4, side: THREE.DoubleSide, roughness: 1 }),
  contacto: () => S({ map: t('contacto', () => pinta([192, 128], 1, contacto, true, true)), roughness: 0.35 }),
  boquillas_cuadro: () => S({ map: t('boquillas_cuadro', () => pinta(512, 1, boquillasCuadro, true, true)), alphaTest: 0.5, roughness: 0.6 }),
  boquillas: () => S({ map: t('boquillas', () => pinta(256, 1, boquillas, true, true)), alphaTest: 0.5, roughness: 0.6 }),
  canto_vidrio: () => S({ color: col(0.20, 0.46, 0.38), roughness: 0.12, metalness: 0.2, envMapIntensity: 1.4, transparent: true, opacity: 0.82 }),
  // Luz que se queda en los muros: resplandor de las pantallas, conchas de los focos y baño de la luz indirecta en el plafón
  halo_lampara: () => suma('halo_lampara', t('halo_lampara', () => pinta(128, 1, haloLampara, true, true)), 0.24),
  halo_foco: () => suma('halo_foco', t('halo_foco', () => pinta(128, 1, haloFoco, true, true)), 0.40),
  luz_degradada: () => suma('luz_degradada', t('degradado', () => pinta([4, 64], 1, degradado, true, true)), 0.55, 0.7),
  pantalla_lino: () => {                                           // lino con el foco adentro: arde a media altura, se entibia hacia las orillas, y la trama se ve a contraluz
    const m = luz('pantalla_lino', col(0.90, 0.86, 0.78), col(1.0, 0.76, 0.50), 0.03, 1.35, { side: THREE.DoubleSide, roughness: 0.95 }, 'int', 1.7);
    m.onBeforeCompile = sh => {
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vPan;').replace('#include <begin_vertex>', '#include <begin_vertex>\n  vPan = uv;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vPan;').replace('#include <emissivemap_fragment>', `
        float hP = 1.0 - vPan.y, hilo = 0.93 + 0.07 * sin( vPan.x * 900.0 ) * sin( vPan.y * 300.0 );
        float foco = exp( - pow( ( hP - 0.40 ) / 0.30, 2.0 ) );
        totalEmissiveRadiance *= ( 0.34 + 0.95 * foco ) * hilo * mix( vec3( 1.0, 0.84, 0.66 ), vec3( 1.0, 1.05, 1.16 ), foco );`);
    };
    m.customProgramCacheKey = () => 'pantalla_lino';
    return m;
  },
  tapete_fibra: () => esc('yute', 0.27, [0.42, 0.33, 0.21], { rug: 1.6, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }),
  tierra: () => S({ color: col(0.16, 0.11, 0.07), roughness: 1 }),
  hoja: () => hoja('hoja', [44, 64, 30]),
  hoja_clara: () => hoja('hoja_clara', [62, 82, 38]),
  flor_buganvilia: () => hoja('buganvilia', [44, 64, 30], [176, 34, 98]),
  flor_blanca: () => hoja('flor_blanca', [46, 66, 34], [206, 202, 188]),
  enredadera: () => calada('enredadera', enredadera, 512, { roughness: 0.8 }),
  planta: () => calada('planta', planta, 256),
  flores: () => calada('flores', flores, 256),
  fruta: () => S({ color: col(0.90, 0.46, 0.10), roughness: 0.55 }),
  // Cuadros, pantallas y detalle pintado
  arte_mar: () => arte('arte_mar', arteMar),
  arte_palma: () => arte('arte_palma', artePalma),
  arte_sol: () => arte('arte_sol', arteSol),
  nicho: () => { const tx = t('nicho', () => pinta([128, 256], 1, nicho, true, true)); return luz('nicho', col(1, 1, 1), col(1, 0.8, 0.6), 0.1, 0.8, { map: tx, emissiveMap: tx, roughness: 0.9 }, 'int'); },
  botellas: () => calada('botellas', botellas, [512, 128], { roughness: 0.25 }),
  apagador: () => luz('apagador', col(1, 1, 1), col(1, 0.7, 0.3), 0.0, 3.0, { map: t('apagador', () => pinta(64, 1, apagador, true, true)), emissiveMap: t('apagador_luz', () => pinta(64, 1, apagadorLuz, true, true)), roughness: 0.4 }, 'int'),
  // La tele con el océano puesto: un arrecife que pasa despacio y alumbra el cuarto
  pantalla_mar: () => {
    const tx = t('arrecife', () => pinta([1024, 576], 1, arrecife, true, true));
    const m = S({ color: col(0.02, 0.03, 0.04), emissive: col(1, 1, 1), emissiveMap: tx, emissiveIntensity: 1.0, roughness: 0.18, metalness: 0.0 });
    m.userData.luz = { dia: 0.85, noche: 1.35, cuando: 'int' };
    m.userData.anima = (tt) => { tx.offset.x = tt * 0.012; };
    vivos.push(m);
    return m;
  },
  // Agua de alberca: turquesa, viva, deja ver el mosaico; de noche se enciende desde abajo
  agua_alberca: () => agua(col(0.04, 0.60, 0.74), 0.80, 0.22, 0.12, 5, 1),
  agua_jacuzzi: () => agua(col(0.10, 0.66, 0.76), 0.74, 0.5, 0.19, 1.6, 4),
  agua_tina: () => agua(col(0.30, 0.70, 0.74), 0.55, 0.12, 0.0, 2.5, 0.4),
  // Luces: de día casi apagadas, de noche encendidas (cálidas, 2700 K)
  luz_calida: () => luz('luz_calida', col(0.93, 0.90, 0.84), col(1.0, 0.62, 0.30), 0.05, 2.4, {}, 'int'),
  luz_indirecta: () => luz('luz_indirecta', col(0.92, 0.86, 0.76), col(1.0, 0.73, 0.45), 0.03, 2.5, { side: THREE.DoubleSide }, 'int', 3.6),
  luz_foco: () => luz('luz_foco', col(1.0, 0.92, 0.78), col(1.0, 0.79, 0.54), 0.25, 4.2, { side: THREE.DoubleSide }, 'int'),
  luz_botellero: () => luz('luz_botellero', col(0.9, 0.7, 0.45), col(1.0, 0.58, 0.22), 0.35, 2.6, {}, 'int'),
  linterna: () => { const tx = t('linterna', () => pinta(64, 1, linterna)); tx.repeat.set(1 / 0.28, 1 / 0.4); return luz('linterna', col(1, 1, 1), col(1.0, 0.62, 0.28), 0.25, 3.0, { map: tx, emissiveMap: tx }, 'int'); },
  luz_alberca: () => luz('luz_alberca', col(0.8, 0.95, 1.0), col(0.45, 0.95, 1.0), 0.10, 2.2, {}, 'agua'),
  // Luminarias de cielo oscuro (luz/luminarias.js): el metal y la fuente traen su color por vértice; en la copa, el disco de adentro brilla y la pared apenas recoge
  luminaria: () => S({ vertexColors: true, color: 0xffffff, metalness: 0.72, roughness: 0.38, side: THREE.DoubleSide }),
  luz_copa: () => { const m = luz('luz_copa', col(0.05, 0.045, 0.04), col(1.0, 0.60, 0.27), 0.02, 6.0, { vertexColors: true, side: THREE.DoubleSide }); m.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance *= vColor.rgb;'); }; return m; },
  luz_farol: () => luz('luz_farol', col(0.95, 0.90, 0.78), col(1.0, 0.58, 0.24), 0.05, 2.6),
  luz_vela: () => luz('luz_vela', col(1.0, 0.85, 0.6), col(1.0, 0.62, 0.25), 0.6, 5.0, { side: THREE.DoubleSide }),
  luz_fuego: fuego,
  luz_pista: () => luz('luz_pista', col(1.0, 0.86, 0.6), col(1.0, 0.60, 0.26), 0.1, 3.0),          // ámbar y baja: guía, no deslumbra
  pantalla_luz: () => luz('pantalla_luz', col(0.92, 0.86, 0.74), col(1.0, 0.76, 0.50), 0.04, 1.6, { side: THREE.DoubleSide, map: trama() }, 'int', 3.2),
};

// ── Objetos chicos (herramientas/objetos → modelos/objetos/*.glb) ──────────────────────────────────────────
// Pocos materiales para cientos de objetos: los marcados «vc» toman el color de los vértices del modelo, así una
// sola receta («comida», «textil», «vidrio_color»…) sirve para cosas de cualquier color sin sumar llamadas de dibujo.
function tejidoFino(g, L) { tejido(g, L); for (let k = 0; k < 400; k++) { g.fillStyle = gris(azar() < 0.5 ? 150 : 255, 0.10); g.fillRect(azar() * L, azar() * L, 1 + azar() * 6, 1); } }
/** Mapa de normales de tela planchada a mano: arruguitas curvas que se cruzan y se deshacen. Se repite sin costura cada `m` metros. */
function arrugas(L, m) {
  semilla = 90211; const H = new Float32Array(L * L), px = m / L;
  for (let k = 0; k < 150; k++) {
    const x0 = azar() * L, y0 = azar() * L, a = azar() * 3.1416, lar = L * (0.05 + 0.15 * azar()), an = L * (0.005 + 0.010 * azar()), al = (0.0004 + 0.0011 * azar() * azar()) * (azar() < 0.35 ? -1 : 1), cu = (azar() - 0.5) * 5 / L, c = Math.cos(a), s = Math.sin(a), R = Math.ceil(lar * 1.9);
    for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) {
      const p = i * c + j * s, q = -i * s + j * c - cu * p * p, w = an * (0.6 + 1.2 * Math.abs(p) / lar), e = p * p / (lar * lar) * 1.5 + q * q / (w * w); if (e > 7) continue;
      H[((y0 + j + 4 * L) % L | 0) * L + ((x0 + i + 4 * L) % L | 0)] += al * Math.exp(-e);
    }
  }
  const D = new Uint8Array(L * L * 4);
  for (let j = 0; j < L; j++) for (let i = 0; i < L; i++) {
    const h = (x, y) => H[((y + L) % L) * L + (x + L) % L], nx = -(h(i + 1, j) - h(i - 1, j)) / (2 * px), ny = -(h(i, j + 1) - h(i, j - 1)) / (2 * px), n = 1 / Math.hypot(nx, ny, 1), o = (j * L + i) * 4;
    D[o] = (nx * n * 0.5 + 0.5) * 255; D[o + 1] = (ny * n * 0.5 + 0.5) * 255; D[o + 2] = (n * 0.5 + 0.5) * 255; D[o + 3] = 255;
  }
  const tx = new THREE.DataTexture(D, L, L); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.magFilter = THREE.LinearFilter; tx.minFilter = THREE.LinearMipmapLinearFilter; tx.generateMipmaps = true; tx.anisotropy = aniso; tx.repeat.set(1 / m, 1 / m); tx.needsUpdate = true;
  return tx;
}
function rizo(g, L) {                                              // toalla: bucles apretados
  g.fillStyle = gris(226); g.fillRect(0, 0, L, L);
  for (let i = 0; i < 5200; i++) { const x = azar() * L, y = azar() * L, v = azar(); g.fillStyle = gris(v < 0.5 ? 168 + v * 60 : 255, 0.5); g.beginPath(); g.arc(x, y, 0.8 + azar() * 1.5, 0, 6.3); g.fill(); }
}
function granoCuero(g, L) {
  g.fillStyle = gris(232); g.fillRect(0, 0, L, L);
  for (let i = 0; i < 2600; i++) { g.strokeStyle = gris(azar() < 0.6 ? 150 : 255, 0.22); g.lineWidth = 0.7; const x = azar() * L, y = azar() * L, r = 2 + azar() * 4; g.beginPath(); g.arc(x, y, r, azar() * 6, azar() * 6 + 2.4); g.stroke(); }
}
function vetaClara(g, L) {                                         // madera sin color propio: lo pone el vértice
  g.fillStyle = gris(238); g.fillRect(0, 0, L, L);
  for (let k = 0; k < 70; k++) { g.strokeStyle = gris(120 + azar() * 60, 0.10 + azar() * 0.16); g.lineWidth = 0.6 + azar() * 2.2; let x = -10, y = azar() * L; g.beginPath(); g.moveTo(x, y); while (x < L + 10) { x += 24 + azar() * 40; y += (azar() - 0.5) * 5; g.lineTo(x, y); } g.stroke(); }
}
function poros(g, L) { g.fillStyle = gris(214); g.fillRect(0, 0, L, L); for (let i = 0; i < 3800; i++) { g.fillStyle = gris(azar() < 0.7 ? 70 : 255, 0.25 + azar() * 0.3); g.beginPath(); g.arc(azar() * L, azar() * L, 0.5 + azar() * 1.8, 0, 6.3); g.fill(); } }
function mimbre(g, L) {
  g.fillStyle = gris(150); g.fillRect(0, 0, L, L);
  for (let j = 0; j < L; j += 8) for (let i = 0; i < L; i += 8) { const v = 200 + azar() * 55; g.fillStyle = gris(v); if (((i + j) / 8) % 2) g.fillRect(i, j + 1, 8, 6); else g.fillRect(i + 1, j, 6, 8); g.fillStyle = gris(40, 0.5); g.fillRect(i, j, 1.5, 1.5); }
}
function hiloSeda(g, L) {                                          // satén: hilos paralelos finísimos, apenas distintos entre sí
  g.fillStyle = gris(236); g.fillRect(0, 0, L, L); for (let i = 0; i < L; i++) { g.fillStyle = gris(azar() < 0.5 ? 190 : 255, 0.12 + azar() * 0.16); g.fillRect(0, i, L, 1); }
}
function pelusa(g, L) {                                            // terciopelo: pelo corto peinado a mano, con manchas suaves
  g.fillStyle = gris(214); g.fillRect(0, 0, L, L);
  for (let i = 0; i < 60; i++) { const x = azar() * L, y = azar() * L, r = 14 + azar() * 30, v = azar() < 0.5 ? 176 : 250; for (const dx of [-L, 0, L]) for (const dy of [-L, 0, L]) { const h = g.createRadialGradient(x + dx, y + dy, 0, x + dx, y + dy, r); h.addColorStop(0, gris(v, 0.16)); h.addColorStop(1, gris(v, 0)); g.fillStyle = h; g.fillRect(x + dx - r, y + dy - r, 2 * r, 2 * r); } }
  for (let i = 0; i < 9000; i++) { g.fillStyle = gris(azar() < 0.5 ? 150 : 255, 0.16); g.fillRect(azar() * L, azar() * L, 1, 1 + azar() * 2); }
}
/** Las tramas que comparte el material de los cajones (objetos/tesoro.js): `m` metros por repetición, `relieve` en metros, `tinta` cuánto oscurece. */
export const TRAMAS = [{ nombre: 'tejido', f: tejidoFino, m: 0.05, relieve: 0.00016, tinta: 0.9 }, { nombre: 'rizo', f: rizo, m: 0.06, relieve: 0.0008, tinta: 0.9 }, { nombre: 'cuero', f: granoCuero, m: 0.07, relieve: 0.00022, tinta: 0.8 },
  { nombre: 'veta', f: vetaClara, m: 0.16, relieve: 0.00006, tinta: 1 }, { nombre: 'mimbre', f: mimbre, m: 0.045, relieve: 0.0007, tinta: 1 }, { nombre: 'poros', f: poros, m: 0.08, relieve: 0.0003, tinta: 0.8 },
  { nombre: 'seda', f: hiloSeda, m: 0.03, relieve: 0.00002, tinta: 0.6 }, { nombre: 'terciopelo', f: pelusa, m: 0.09, relieve: 0.00012, tinta: 1 }];
export function lienzoTrama(f, L) { const cv = document.createElement('canvas'); cv.width = cv.height = L; const g = cv.getContext('2d', { willReadFrequently: true }); semilla = 7 + f.name.length * 977; f(g, L); return g.getImageData(0, 0, L, L).data; }
/** Vidrio soplado, el mismo de las bebidas servidas: de frente casi no está, en el canto se oscurece un poco, y el reflejo se suma entero aunque el vidrio
 *  no tape. `tinte` = el vidrio trae su color en los vértices: el claro se queda claro y el ámbar (un whisky, un farolito) se llena de color. */
function vidrio(m, tinte = false) {
  m.onBeforeCompile = sh => {
    sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>', `
  { float canto = pow( 1.0 - clamp( abs( dot( normalize( normal ), normalize( vViewPosition ) ) ), 0.0, 1.0 ), 2.4 );
    vec3 luzV = totalDiffuse / max( diffuseColor.rgb, vec3( 0.02 ) );
    ${tinte ? `vec3 cV = diffuseColor.rgb; float claro = sqrt( min( cV.r, min( cV.g, cV.b ) ) ), dV = 1.0 - smoothstep( 0.08, 0.76, claro ), a = clamp( mix( 0.08, 0.88, dV ) + canto * 0.46, 0.0, 0.97 );
    float q = pow( canto, 0.4167 ), paso = 1.0 - 0.62 * smoothstep( 0.16, 0.50, q ) + 0.34 * smoothstep( 0.52, 0.74, q );                 // lo que hay detrás se dobla: centro claro, banda oscura y otra vez luz junto al canto
    luzV = mix( luzV, vec3( dot( luzV, vec3( 0.333 ) ) ) * 0.55 + 0.9 * reflectedLight.indirectDiffuse / max( cV, vec3( 0.02 ) ), 0.65 );      // la luz lo atraviesa: casi sin lado en sombra
    vec3 cuerpo = mix( cV * mix( 1.0, 0.25, canto ), pow( cV, vec3( 1.32 ) ) * paso, dV ) * luzV;`
    : 'float a = 0.028 + 0.62 * canto; vec3 cuerpo = vec3( 0.13, 0.17, 0.165 ) * luzV;'}
    float lu = max( totalSpecular.r, max( totalSpecular.g, totalSpecular.b ) ), a2 = 1.0 - ( 1.0 - a ) * ( 1.0 - lu / ( lu + 0.8 ) );
    outgoingLight = ( cuerpo * a + totalSpecular ) / max( a2, 0.004 ); diffuseColor.a = a2; }
  #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => `vidrio${tinte ? 'T' : ''}`;
  return m;
}
/** Lo pulido refleja un cuarto, no un cielo parejo: `k` marca las ventanas y las sombras que se corren por la curva (`soloLuz`: esmalte, que sólo suma brillos). */
function pulido(m, k = 0.8, soloLuz = false) {
  m.onBeforeCompile = sh => {
    sh.fragmentShader = sh.fragmentShader.replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
  #if defined( RE_IndirectSpecular )
  { vec3 rP = inverseTransformDirection( reflect( - geometryViewDir, geometryNormal ), viewMatrix ); float vP = sin( rP.x * 5.0 + 1.3 ) * sin( rP.z * 4.3 + 0.7 );
    radiance *= 1.0 + ${k.toFixed(2)} * smoothstep( 0.12, 0.50, vP )${soloLuz ? '' : ` - ${(k * 0.62).toFixed(2)} * smoothstep( -0.05, -0.48, vP )`}; }
  #endif`);
  };
  m.customProgramCacheKey = () => `pulido${k}${soloLuz}`;
  return m;
}
/** Tela con pelillo: a contraluz la orilla se aclara, como pasa con el lino, la toalla y el terciopelo. Una cuenta por punto, sin capas de más. */
function conPelillo(m, f) {
  m.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>', `outgoingLight *= 1.0 + ${f.toFixed(2)} * pow(1.0 - clamp(abs(dot(normalize(normal), normalize(vViewPosition))), 0.0, 1.0), 3.0);\n  #include <opaque_fragment>`); };
  m.customProgramCacheKey = () => `pelillo${f}`;
  return m;
}
const vc = (o) => S({ vertexColors: true, ...o });
const fina = (k, f, m, lado = 256) => t(k, () => pinta(lado, m, f, false));
function impreso(nombre) {                                         // atlas de etiquetas, cartas y letreros de una familia
  const tx = textura(new URL(`../../modelos/objetos/${nombre}.webp`, import.meta.url).href, { volteada: false, repite: false });
  return S({ map: tx, roughness: 0.62, side: THREE.DoubleSide });
}
Object.assign(RECETAS, {
  porcelana: () => pulido(S({ color: col(0.88, 0.875, 0.85), roughness: 0.10, envMapIntensity: 1.1, side: THREE.DoubleSide }), 2.2, true),
  loza: () => pulido(vc({ roughness: 0.24, envMapIntensity: 0.9, side: THREE.DoubleSide }), 1.4, true),
  cristal: () => vidrio(S({ color: col(0.94, 0.98, 0.99), metalness: 0, roughness: 0.03, transparent: true, depthWrite: false, envMapIntensity: 1.6, side: THREE.DoubleSide, forceSinglePass: true })),
  vidrio_color: () => vidrio(vc({ metalness: 0, roughness: 0.05, transparent: true, depthWrite: false, envMapIntensity: 1.6 }), true),
  liquido: () => vc({ roughness: 0.08, metalness: 0.0, envMapIntensity: 0.7 }),
  acero_pulido: () => pulido(S({ color: col(0.77, 0.77, 0.755), metalness: 1, roughness: 0.14, envMapIntensity: 1.0 }), 0.9),
  acero_cepillado: () => pulido(S({ color: col(0.70, 0.71, 0.72), metalness: 1, roughness: 0.34 }), 0.5),
  plata: () => pulido(S({ color: col(0.93, 0.905, 0.85), metalness: 1, roughness: 0.13, envMapIntensity: 1.0, side: THREE.DoubleSide }), 0.9),
  cobre: () => pulido(S({ color: col(0.84, 0.46, 0.30), metalness: 1, roughness: 0.20, envMapIntensity: 1.0, side: THREE.DoubleSide }), 0.7),
  hierro: () => S({ color: col(0.045, 0.045, 0.05), metalness: 0.55, roughness: 0.62, side: THREE.DoubleSide }),
  metal: () => vc({ metalness: 1, roughness: 0.2, side: THREE.DoubleSide }),
  seda: () => vc({ roughness: 0.34, map: fina('hilo_seda', hiloSeda, 0.03), side: THREE.DoubleSide }),
  terciopelo: () => conPelillo(vc({ roughness: 0.96, map: fina('pelusa', pelusa, 0.09), side: THREE.DoubleSide }), 0.85),
  textil: () => conPelillo(vc({ roughness: 0.95, side: THREE.DoubleSide, map: fina('tejido_fino', tejidoFino, 0.05), bumpMap: fina('tejido_fino', tejidoFino, 0.05), bumpScale: 0.6 }), 0.28),
  lino_cama: () => { const r = CHICO ? 256 : 512; return vc({ roughness: 0.93, side: THREE.DoubleSide, map: fina('tejido_fino', tejidoFino, 0.05), normalMap: t('arrugas', () => arrugas(r, 0.85)), normalScale: new THREE.Vector2(1, 1) }); },
  rizo: () => conPelillo(vc({ roughness: 1, side: THREE.DoubleSide, map: fina('rizo', rizo, 0.06), bumpMap: fina('rizo', rizo, 0.06), bumpScale: 1.6 }), 0.40),
  cuero: () => vc({ roughness: 0.48, map: fina('cuero', granoCuero, 0.07), bumpMap: fina('cuero', granoCuero, 0.07), bumpScale: 0.7, side: THREE.DoubleSide }),
  mimbre: () => vc({ roughness: 0.85, map: fina('mimbre', mimbre, 0.045, 128), bumpMap: fina('mimbre', mimbre, 0.045, 128), bumpScale: 1.4, side: THREE.DoubleSide }),
  madera_obj: () => vc({ color: col(...deriva('teca')), roughness: 0.5, map: fina('veta_clara', vetaClara, 0.22), bumpMap: fina('veta_clara', vetaClara, 0.22), bumpScale: 0.35 }),
  piedra_obj: () => vc({ roughness: 0.92, map: fina('poros', poros, 0.08), bumpMap: fina('poros', poros, 0.08), bumpScale: 0.9, side: THREE.DoubleSide }),
  papel: () => vc({ roughness: 0.9, side: THREE.DoubleSide }),
  mate: () => vc({ roughness: 0.85, side: THREE.DoubleSide }),
  satinado: () => vc({ roughness: 0.4, side: THREE.DoubleSide }),
  brillo: () => vc({ roughness: 0.1, envMapIntensity: 1.3, side: THREE.DoubleSide }),
  comida: () => vc({ roughness: 0.72, side: THREE.DoubleSide }),
  comida_brillo: () => vc({ roughness: 0.42, envMapIntensity: 0.22, side: THREE.DoubleSide }),
  platillo,                                                        // todo lo que va servido en un plato, y el plato (materiales/comida.js)
  follaje: () => {                                               // hojas y ramitas escaneadas: comparte el atlas de la flora
    const m = vc({ roughness: 0.52, alphaTest: 0.5, alphaToCoverage: true, side: THREE.DoubleSide, visible: false });
    import('../naturaleza/flora.js').then(f => f.cargaFlora({ nombre: CHICO ? 'baja' : 'alta' })).then(tx => { m.map = tx.color; m.normalMap = tx.normal; m.normalScale.set(0.8, -0.8); m.visible = true; m.needsUpdate = true; globalThis.dispatchEvent?.(new Event('follaje')); })
      .catch(err => console.error('[materiales] follaje', err));
    return m;
  },
  cera: () => luz('cera', col(1, 1, 1), col(1.0, 0.55, 0.22), 0.0, 0.55, { vertexColors: true, roughness: 0.5 }),
  luz_pantalla: () => new THREE.MeshBasicMaterial({ vertexColors: true }),
});

function agua(c, opacidad, relieve, noche, m, corre) {
  const n = tex('agua_n.jpg', m, false);
  const mt = S({ color: c, roughness: 0.04, metalness: 0.0, transparent: true, opacity: opacidad, normalMap: n, normalScale: new THREE.Vector2(relieve, relieve), envMapIntensity: 1.3, side: THREE.DoubleSide, depthWrite: false, emissive: col(0.10, 0.75, 0.85), emissiveIntensity: 0 });
  mt.userData.luz = { dia: 0.0, noche, cuando: 'agua' };
  mt.userData.corre = n;
  mt.userData.rapidez = corre;
  vivos.push(mt);
  return mt;
}

/** Devuelve (y recuerda) el material con ese nombre. Nombre desconocido → gris neutro y aviso en consola. */
export function material(nombre) {
  let m = cache.get(nombre);
  if (!m) {
    const receta = RECETAS[nombre] || (nombre.startsWith('impreso_') ? () => impreso(nombre) : null);
    if (!receta) console.warn('[materiales] falta la receta de', nombre);
    m = receta ? obedece(receta(), nombre) : S({ color: 0x999999, roughness: 0.8 });
    m.name = nombre;
    cache.set(nombre, m);
  }
  return m;
}

/** El material para una pieza suelta (el cajón que sale, la puerta que gira): el mismo, pero a ella no la borra ningún recorte. */
export function materialSuelto(nombre) {
  if (!seRecorta(nombre)) return material(nombre);
  const k = nombre + '|suelto'; let m = cache.get(k);
  if (!m) { m = recortable(RECETAS[nombre](), true); m.name = k; cache.set(k, m); }
  return m;
}

/** ¿Es de esta biblioteca (compartido por todo el mundo)? Entonces nadie más lo libera. */
export const esDeLaBiblioteca = m => cache.get(m.name) === m;

export function preparaMateriales(renderer) { aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy()); }

const cristales = [];
const sube = (a, b, x) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };

/** Cada cuadro: enciende las luces según la hora, mueve el agua de las albercas, la tele y hace bailar el fuego.
 *  Tres ritmos: el alumbrado exterior sigue a `amb.luces`; los interiores empiezan a prender desde la tarde
 *  (tenues con el sol bajo, plenos de noche) y las albercas se encienden un poco antes de que oscurezca. */
export function actualizaMateriales(amb, t) {
  const k = amb.luces;
  BRISA.value = t;
  const elev = amb.elev ?? (k > 0.5 ? -10 : 40);
  const tarde = sube(26, 7, elev);                                  // 0 de día … 1 con el sol ya bajo
  const kAgua = Math.max(k, 0.45 * sube(20, 5, elev));
  for (const m of cristales) m.opacity = 0.46 - 0.24 * Math.max(k, 0.85 * tarde);   // de día el cristal refleja; con las luces prendidas deja ver el interior
  for (const m of vivos) {
    const l = m.userData.luz;
    const kk = l.cuando === 'int' ? Math.max(k, tarde) : l.cuando === 'agua' ? kAgua : k;
    let e;
    if (l.cuando === 'int') { const t0 = l.tarde ?? l.dia + 0.6 * (l.noche - l.dia); e = l.dia + (t0 - l.dia) * tarde; e += (l.noche - e) * k; }
    else e = l.dia + (l.noche - l.dia) * kk;
    if (m.userData.parpadea) e *= 0.82 + 0.18 * Math.sin(t * 11.0) * Math.sin(t * 7.3 + 1.7);
    m.emissiveIntensity = e;
    if (m.userData.corre) { const r = m.userData.rapidez ?? 1; m.userData.corre.offset.set(t * 0.012 * r, t * 0.008 * r); }
    if (m.userData.anima) m.userData.anima(t, kk);
  }
}

/** Materiales que no se pisan ni estorban al caminar (agua, plantas, telas, luces). */
export const NO_CHOCA = /^(agua_|halo_|velo|flecos|hoja|flor_|tela_|lino|luz_|paja|pantalla_|tierra)/;
