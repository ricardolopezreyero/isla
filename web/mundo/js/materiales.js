// RLR · Isla La Encantada — Ricardo López Reyero
// Biblioteca de materiales. Los modelos (modelos/*.glb) sólo traen el NOMBRE de cada material; aquí se decide
// cómo se ve cada uno. Cambiar el aspecto de «teca» o «travertino» en toda la isla = editar una línea aquí.
// Las UV de los modelos vienen en metros: `m` = cuántos metros cubre una repetición de la textura.
import * as THREE from 'three';

const cargador = new THREE.TextureLoader();
const cache = new Map();
const vivos = [];          // materiales que reaccionan a la hora (luces) o al tiempo (agua, fuego)
let aniso = 8;
const CHICO = globalThis.matchMedia?.('(pointer: coarse)').matches ?? false;      // teléfonos y tabletas: texturas pintadas a la mitad

function tex(archivo, m, color = true) {
  const t = cargador.load(new URL('../tex/' + archivo, import.meta.url).href);   // relativo a este módulo: sirve igual desde /mundo/ y /catalogo/
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.setScalar(1 / m);
  t.anisotropy = aniso;
  if (color) t.colorSpace = THREE.SRGBColorSpace;
  return t;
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
    const p = h(u + wx, v + wy), v1 = Math.exp(-t1 * (9 + 26 * p)) * (0.25 + 0.75 * p), v2 = Math.exp(-t2 * 34) * Math.max(0, p * 1.7 - 0.55), v3 = Math.exp(-t3 * 60) * Math.max(0, 0.8 - p) * 0.55;
    const nube = (c(u + wx, v + wy) * 0.6 + e(u, v) * 0.4 - 0.5) * 9, hilo = Math.exp(-t1 * 90) * 0.5, oro = Math.max(0, o(u, v) * 2 - 1), k = Math.min(0.62, v1 * 0.42 + v2 * 0.34 + v3 * 0.3 + hilo * 0.3), i = (y * L + x) * 4;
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
function tapete(g, L) {                                            // tapete tejido a mano: campo arena, cenefa y flecos
  g.fillStyle = 'rgb(214,200,176)'; g.fillRect(0, 0, L, L);
  for (let j = 0; j < L; j += 3) { g.fillStyle = (v => rgb(188 + v * 40, 173 + v * 37, 146 + v * 36, 0.6))(azar()); g.fillRect(0, j, L, 2); }
  for (let k = 0; k < 2600; k++) { g.fillStyle = gris(azar() < 0.5 ? 90 : 255, 0.07); g.fillRect(azar() * L, azar() * L, 3, 1); }
  g.strokeStyle = 'rgba(120,96,70,0.75)'; g.lineWidth = L * 0.018; g.strokeRect(L * 0.07, L * 0.07, L * 0.86, L * 0.86);
  g.strokeStyle = 'rgba(236,228,210,0.9)'; g.lineWidth = L * 0.008; g.strokeRect(L * 0.10, L * 0.10, L * 0.80, L * 0.80);
  g.strokeStyle = 'rgba(60,120,124,0.55)'; g.lineWidth = L * 0.006; g.strokeRect(L * 0.125, L * 0.125, L * 0.75, L * 0.75);
}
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
function apagador(g, L) {                                          // placa de dos teclas con piloto ámbar
  g.fillStyle = 'rgb(236,232,224)'; g.fillRect(0, 0, L, L);
  g.strokeStyle = 'rgba(120,110,96,0.7)'; g.lineWidth = 2; g.strokeRect(3, 3, L - 6, L - 6);
  g.strokeRect(L * 0.16, L * 0.2, L * 0.3, L * 0.6); g.strokeRect(L * 0.54, L * 0.2, L * 0.3, L * 0.6);
}
function apagadorLuz(g, L) { g.fillStyle = '#000'; g.fillRect(0, 0, L, L); g.fillStyle = 'rgb(255,170,70)'; g.fillRect(L * 0.27, L * 0.26, L * 0.08, L * 0.06); g.fillRect(L * 0.65, L * 0.26, L * 0.08, L * 0.06); }
function linterna(g, L) {                                          // linterna: bastidor negro y cristal con vela
  const q = g.createRadialGradient(L / 2, L * 0.62, 2, L / 2, L * 0.62, L * 0.6); q.addColorStop(0, 'rgb(255,240,200)'); q.addColorStop(0.5, 'rgb(250,170,80)'); q.addColorStop(1, 'rgb(120,60,20)');
  g.fillStyle = q; g.fillRect(0, 0, L, L);
  g.fillStyle = 'rgb(12,12,14)'; g.fillRect(0, 0, L, L * 0.07); g.fillRect(0, L * 0.93, L, L * 0.07); g.fillRect(0, 0, L * 0.07, L); g.fillRect(L * 0.93, 0, L * 0.07, L); g.fillRect(L * 0.47, 0, L * 0.06, L);
}
function ratan(g, L) {                                             // ratán tejido
  g.fillStyle = 'rgb(206,170,118)'; g.fillRect(0, 0, L, L);
  for (let j = 0; j < L; j += 8) for (let i = 0; i < L; i += 8) {
    const v = 0.72 + azar() * 0.4; g.fillStyle = rgb(214 * v, 176 * v, 120 * v);
    if (((i + j) / 8) % 2) g.fillRect(i, j + 1, 8, 6); else g.fillRect(i + 1, j, 6, 8);
    g.fillStyle = 'rgba(60,36,14,0.45)'; g.fillRect(i, j, 1.5, 1.5);
  }
}
/** Fuego vivo: lenguas de ruido que suben y se deshilachan sobre las láminas cruzadas; claro en la base, naranja y rojo en la punta.
 *  UV 0..1 con v = 0 en la base. Cada fogata lleva su propio compás (sale de su lugar en el mundo). */
function fuego() {
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
    uniforms: { uT: { value: 0 }, uF: { value: 1 } },
    vertexShader: `varying vec2 vU; varying vec3 vP, vN; varying float vS;
      void main() {
        vU = uv; vec4 p = vec4( position, 1.0 ); vec3 n = normal;
        #ifdef USE_INSTANCING
          p = instanceMatrix * p; n = mat3( instanceMatrix ) * n;
        #endif
        vec4 w = modelMatrix * p; vS = floor( w.x * 0.7 ) * 3.17 + floor( w.z * 0.7 ) * 5.31;
        vec4 mv = viewMatrix * w; vP = - mv.xyz; vN = normalMatrix * n; gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: `uniform float uT, uF; varying vec2 vU; varying vec3 vP, vN; varying float vS;
      float h2( vec2 p ) { p = fract( p * vec2( 123.34, 345.45 ) ); p += dot( p, p + 34.345 ); return fract( p.x * p.y ); }
      float vn( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( h2( i ), h2( i + vec2( 1, 0 ) ), f.x ), mix( h2( i + vec2( 0, 1 ) ), h2( i + vec2( 1, 1 ) ), f.x ), f.y ); }
      float fb( vec2 p ) { return vn( p ) * 0.55 + vn( p * 2.1 + 7.3 ) * 0.29 + vn( p * 4.3 + 3.1 ) * 0.16; }
      void main() {
        float v = clamp( vU.y, 0.0, 1.0 ), x = ( vU.x - 0.5 ) * 2.0, s = mod( vS, 61.0 ), t = uT * 1.25 + s;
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
const CALIDO = col(1.0, 0.64, 0.34);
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

const RECETAS = {
  // Obra
  estuco: () => esc('estuco', 2.4, [0.80, 0.765, 0.70], { rel: 1.5 }),
  estuco_arena: () => esc('estuco', 2.4, [0.55, 0.45, 0.33], { rel: 1.5 }),
  // Muros y plafón de interior: de noche «recogen» la luz cálida del cuarto (no hay luz rebotada real)
  interior: () => luz('interior', col(0.74, 0.70, 0.63), CALIDO, 0.09, 0.30, { roughness: 0.92 }, 'int', 0.28),
  plafon: () => luz('plafon', col(0.86, 0.84, 0.80), CALIDO, 0.015, 0.36, { roughness: 0.95 }, 'int', 0.36),
  piedra_muro: () => esc('coralina', 2, [0.50, 0.44, 0.35]),
  piedra_bola: () => piedra(col(0.78, 0.72, 0.64), 1.5, { roughness: 0.8 }),
  piedra_volcanica: () => esc('volcanica', 2, [0.17, 0.155, 0.145]),
  piedra_oscura: () => S({ color: col(0.13, 0.13, 0.135), map: t('rocav2', () => tex('roca_volcanica.jpg', 1.6)), normalMap: t('rocav_n2', () => tex('roca_volcanica_n.jpg', 1.6, false)), normalScale: new THREE.Vector2(0.25, 0.25), roughness: 0.36 }),
  roca_obj: () => esc('roca', 2.7, [0.30, 0.27, 0.235]),
  travertino: () => esc('losa', 2.4, [0.60, 0.52, 0.41], { rug: 0.85 }),
  caliza: () => esc('losa', 3.2, [0.68, 0.63, 0.54], { rug: 0.75 }),
  marmol: () => S({ color: col(0.97, 0.96, 0.94), map: t('marmol', () => pinta(CHICO ? 512 : 1024, 3.0, marmol)), roughness: 0.14, metalness: 0.0, envMapIntensity: 1.2 }),
  concreto: () => esc('concreto', 2, [0.40, 0.39, 0.37], { rug: 1.4 }),
  asfalto: () => esc('asfalto', 2, [0.085, 0.085, 0.09]),
  blanco_pintura: () => S({ color: col(0.86, 0.86, 0.84), roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }),
  blanco_laca: () => S({ color: col(0.95, 0.95, 0.94), roughness: 0.22, envMapIntensity: 1.2 }),
  adoquin: () => esc('adoquin', 2.4, [0.52, 0.47, 0.39], { rug: 1.15 }),
  mosaico: () => S({ color: col(0.80, 0.98, 1.0), map: t('mosaico', () => pinta(CHICO ? 512 : 1024, 1.6, mosaico)), roughness: 0.3 }),
  // Madera y techos
  teca: () => esc('teca', 1, [0.40, 0.235, 0.125], { rug: 0.9 }),
  nogal: () => esc('nogal', 1, [0.155, 0.090, 0.055], { rug: 0.62 }),
  madera_oscura: () => esc('teca', 1, [0.062, 0.042, 0.030], { rug: 0.8 }),
  madera_clara: () => esc('roble', 1, [0.58, 0.44, 0.29], { rug: 1.1 }),
  deck: () => esc('deck', 1.8, [0.33, 0.205, 0.120], { rug: 1.05 }),
  duela: () => luz('duela', col(0.92, 0.62, 0.38), col(0.9, 0.5, 0.24), 0.0, 0.05, { ...mapas('duela', 2.4), roughnessMap: capaEsc('duela', 2.4, '_r', false), roughness: 0.62 }, 'int'),
  celosia: () => calada('celosia', celosia, 256, { roughness: 0.7 }),
  paja: () => esc('paja', 2.5, [0.36, 0.265, 0.155], { side: THREE.DoubleSide }),
  paja_borde: () => esc('paja', 2.5, [0.24, 0.175, 0.10], { side: THREE.DoubleSide }),
  paja_bajo: () => S({ color: col(0.42, 0.32, 0.2), roughness: 1 }),
  ratan: () => luz('ratan', col(0.9, 0.8, 0.62), CALIDO, 0.0, 0.9, { map: t('ratan', () => pinta(128, 0.3, ratan)), side: THREE.DoubleSide, roughness: 0.9 }, 'int'),
  barro: () => S({ color: col(0.60, 0.34, 0.22), roughness: 0.85, map: t('estuco', () => tex('estuco.jpg', 3)) }),
  // Cristal y metal
  vidrio: () => { const m = S({ color: col(0.30, 0.42, 0.46), metalness: 1, roughness: 0.04, transparent: true, opacity: 0.55, depthWrite: false, envMapIntensity: 1.5, side: THREE.DoubleSide }); cristales.push(m); return m; },
  vidrio_baranda: () => S({ color: col(0.70, 0.86, 0.88), metalness: 1, roughness: 0.04, transparent: true, opacity: 0.16, depthWrite: false, envMapIntensity: 2.0, side: THREE.DoubleSide }),
  vidrio_oscuro: () => S({ color: col(0.03, 0.05, 0.07), metalness: 0.9, roughness: 0.06, envMapIntensity: 2.2 }),
  espejo: () => S({ color: col(0.9, 0.92, 0.93), metalness: 1, roughness: 0.02, envMapIntensity: 2 }),
  negro: () => S({ color: col(0.035, 0.035, 0.04), metalness: 0.6, roughness: 0.45 }),
  acero: () => S({ color: col(0.78, 0.79, 0.80), metalness: 1, roughness: 0.22 }),
  bronce: () => S({ color: col(0.70, 0.48, 0.24), metalness: 1, roughness: 0.32 }),
  bronce_oscuro: () => S({ color: col(0.17, 0.12, 0.08), metalness: 0.85, roughness: 0.42 }),
  laton: () => S({ color: col(0.86, 0.64, 0.30), metalness: 1, roughness: 0.26, side: THREE.DoubleSide }),
  casco: () => S({ color: col(0.94, 0.94, 0.93), roughness: 0.18, metalness: 0.1, envMapIntensity: 1.4 }),
  casco_azul: () => S({ color: col(0.03, 0.07, 0.16), roughness: 0.2, metalness: 0.2, envMapIntensity: 1.4 }),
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
  azulejo: () => S({ color: col(0.80, 0.86, 0.83), map: t('azulejo', () => pinta(256, 0.6, azulejo)), bumpMap: t('azulejo', () => pinta(256, 0.6, azulejo)), bumpScale: 0.8, roughness: 0.16, envMapIntensity: 0.9 }),
  // Villas y Villa Horizonte: laja, zellige, piedra verde, laca de piano, terciopelo y brasas
  laja: () => esc('laja', 1.15, [0.50, 0.43, 0.34]),
  laja_volcan: () => esc('laja', 1.15, [0.13, 0.125, 0.12]),
  zellige: () => S({ color: col(0.34, 0.66, 0.62), map: t('zellige', () => pinta(256, 0.8, zellige)), bumpMap: t('zellige', () => pinta(256, 0.8, zellige)), bumpScale: 0.9, roughness: 0.14, envMapIntensity: 1.0 }),
  zellige_crudo: () => S({ color: col(0.95, 0.80, 0.70), map: t('zellige', () => pinta(256, 0.8, zellige)), bumpMap: t('zellige', () => pinta(256, 0.8, zellige)), bumpScale: 0.9, roughness: 0.16, envMapIntensity: 0.9 }),
  zellige_olivo: () => S({ color: col(0.42, 0.46, 0.30), map: t('zellige', () => pinta(256, 0.8, zellige)), bumpMap: t('zellige', () => pinta(256, 0.8, zellige)), bumpScale: 0.9, roughness: 0.18, envMapIntensity: 0.9 }),
  marmol_verde: () => S({ color: col(0.16, 0.34, 0.27), map: t('marmol', () => pinta(CHICO ? 512 : 1024, 3.0, marmol)), roughness: 0.12, envMapIntensity: 1.2 }),
  pano_verde: () => tela(col(0.10, 0.27, 0.20)),
  terciopelo: () => tela(col(0.15, 0.28, 0.36), { roughness: 0.8 }),
  tela_olivo: () => tela(col(0.36, 0.38, 0.24)),
  laca_negra: () => S({ color: col(0.012, 0.012, 0.014), roughness: 0.06, metalness: 0.1, envMapIntensity: 1.6 }),
  cuero_miel: () => S({ color: col(0.50, 0.27, 0.12), roughness: 0.46, side: THREE.DoubleSide }),
  cuero_negro: () => S({ color: col(0.05, 0.045, 0.045), roughness: 0.42, side: THREE.DoubleSide }),
  luz_cava: () => luz('luz_cava', col(0.42, 0.27, 0.16), col(1.0, 0.50, 0.20), 0.10, 0.42, { roughness: 0.7 }, 'int', 0.34),
  luz_brasa: () => { const tx = t('brasa', () => pinta(128, 0.4, brasa)); const m = luz('luz_brasa', col(0.25, 0.10, 0.05), col(1.0, 0.42, 0.12), 0.8, 1.1, { map: tx, emissiveMap: tx }); m.userData.parpadea = true; return m; },
  velo: () => S({ color: col(0.98, 0.97, 0.94), roughness: 0.95, side: THREE.DoubleSide, transparent: true, opacity: 0.42, depthWrite: false, map: trama() }),
  foco: () => luz('foco', col(1, 1, 1), col(1.0, 0.80, 0.52), 0.35, 4.2, { map: t('foco', () => pinta(64, 1, foco, true, true)), emissiveMap: t('foco_luz', () => pinta(64, 1, focoLuz, true, true)), alphaTest: 0.5 }, 'int', 4.6),
  sombra_suave: () => new THREE.MeshBasicMaterial({ color: 0x120a05, map: t('sombra', () => pinta(64, 1, sombra)), transparent: true, opacity: 0.62, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }),
  capitone: () => S({ color: col(0.74, 0.66, 0.55), roughness: 0.95, map: t('capitone', () => pinta(256, 0.5, capitone)), bumpMap: t('capitone', () => pinta(256, 0.5, capitone)), bumpScale: 3 }),
  cortina: () => luz('cortina', col(0.88, 0.84, 0.76), CALIDO, 0.0, 0.30, { roughness: 0.95, side: THREE.DoubleSide, map: trama() }, 'int', 0.45),
  gasa: () => S({ color: col(0.97, 0.96, 0.93), roughness: 0.9, side: THREE.DoubleSide, transparent: true, opacity: 0.62, depthWrite: false, map: trama() }),
  tapete: () => S({ map: t('tapete', () => pinta(256, 1, tapete)), roughness: 1, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }),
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
  agua_alberca: () => agua(col(0.04, 0.60, 0.74), 0.80, 0.22, 0.62, 5, 1),
  agua_jacuzzi: () => agua(col(0.10, 0.66, 0.76), 0.74, 0.5, 0.8, 1.6, 4),
  agua_tina: () => agua(col(0.30, 0.70, 0.74), 0.55, 0.12, 0.0, 2.5, 0.4),
  // Luces: de día casi apagadas, de noche encendidas (cálidas, 2700 K)
  luz_calida: () => luz('luz_calida', col(0.93, 0.90, 0.84), col(1.0, 0.62, 0.30), 0.05, 2.4, {}, 'int'),
  luz_indirecta: () => luz('luz_indirecta', col(0.92, 0.86, 0.76), col(1.0, 0.60, 0.28), 0.03, 3.2, { side: THREE.DoubleSide }, 'int', 5.0),
  luz_foco: () => luz('luz_foco', col(1.0, 0.92, 0.78), col(1.0, 0.70, 0.38), 0.25, 5.0, { side: THREE.DoubleSide }, 'int'),
  luz_botellero: () => luz('luz_botellero', col(0.9, 0.7, 0.45), col(1.0, 0.58, 0.22), 0.35, 2.6, {}, 'int'),
  linterna: () => { const tx = t('linterna', () => pinta(64, 1, linterna)); tx.repeat.set(1 / 0.28, 1 / 0.4); return luz('linterna', col(1, 1, 1), col(1.0, 0.62, 0.28), 0.25, 3.0, { map: tx, emissiveMap: tx }, 'int'); },
  luz_alberca: () => luz('luz_alberca', col(0.8, 0.95, 1.0), col(0.45, 0.95, 1.0), 0.15, 6.0, {}, 'agua'),
  luz_farol: () => luz('luz_farol', col(0.95, 0.90, 0.78), col(1.0, 0.58, 0.24), 0.05, 2.6),
  luz_vela: () => luz('luz_vela', col(1.0, 0.85, 0.6), col(1.0, 0.62, 0.25), 0.6, 5.0, { side: THREE.DoubleSide }),
  luz_fuego: fuego,
  luz_pista: () => luz('luz_pista', col(0.8, 0.9, 1.0), col(0.7, 0.85, 1.0), 0.2, 7.0),
  pantalla_luz: () => luz('pantalla_luz', col(0.92, 0.86, 0.74), col(1.0, 0.72, 0.42), 0.04, 2.4, { side: THREE.DoubleSide, map: trama() }, 'int', 3.2),
};

// ── Objetos chicos (herramientas/objetos → modelos/objetos/*.glb) ──────────────────────────────────────────
// Pocos materiales para cientos de objetos: los marcados «vc» toman el color de los vértices del modelo, así una
// sola receta («comida», «textil», «vidrio_color»…) sirve para cosas de cualquier color sin sumar llamadas de dibujo.
function tejidoFino(g, L) { tejido(g, L); for (let k = 0; k < 400; k++) { g.fillStyle = gris(azar() < 0.5 ? 150 : 255, 0.10); g.fillRect(azar() * L, azar() * L, 1 + azar() * 6, 1); } }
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
/** Cristal barato y creíble: casi invisible de frente, brillante y más opaco en el canto (como el vidrio de verdad). */
function conCanto(m, fuerza = 0.85, potencia = 2.4) {
  m.onBeforeCompile = sh => {
    sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>',
      `float canto = pow(1.0 - clamp(abs(dot(normalize(normal), normalize(vViewPosition))), 0.0, 1.0), ${potencia.toFixed(2)});\n  diffuseColor.a = mix(diffuseColor.a, ${fuerza.toFixed(2)}, canto);\n  outgoingLight += canto * 0.10;\n  #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => `canto${fuerza}_${potencia}`;
  return m;
}
const vc = (o) => S({ vertexColors: true, ...o });
const fina = (k, f, m, lado = 256) => t(k, () => pinta(lado, m, f, false));
function impreso(nombre) {                                         // atlas de etiquetas, cartas y letreros de una familia
  const tx = cargador.load(new URL(`../modelos/objetos/${nombre}.webp`, import.meta.url).href);
  tx.flipY = false; tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = aniso;
  return S({ map: tx, roughness: 0.62, side: THREE.DoubleSide });
}
Object.assign(RECETAS, {
  porcelana: () => S({ color: col(0.94, 0.935, 0.91), roughness: 0.2, envMapIntensity: 0.8, side: THREE.DoubleSide }),
  loza: () => vc({ roughness: 0.34, envMapIntensity: 0.7, side: THREE.DoubleSide }),
  cristal: () => conCanto(S({ color: col(0.94, 0.98, 0.99), metalness: 1, roughness: 0.02, transparent: true, opacity: 0.05, depthWrite: false, envMapIntensity: 2.2, side: THREE.DoubleSide, forceSinglePass: true }), 0.72, 3.4),
  vidrio_color: () => conCanto(vc({ metalness: 0.35, roughness: 0.05, transparent: true, opacity: 0.74, depthWrite: false, envMapIntensity: 1.8 }), 0.96, 2.0),
  liquido: () => vc({ roughness: 0.08, metalness: 0.0, envMapIntensity: 0.7 }),
  acero_pulido: () => S({ color: col(0.80, 0.80, 0.79), metalness: 0.55, roughness: 0.26, envMapIntensity: 0.6 }),
  acero_cepillado: () => S({ color: col(0.74, 0.75, 0.76), metalness: 1, roughness: 0.36 }),
  plata: () => S({ color: col(0.95, 0.93, 0.88), metalness: 0.85, roughness: 0.24, envMapIntensity: 0.95, side: THREE.DoubleSide }),
  cobre: () => S({ color: col(0.86, 0.50, 0.34), metalness: 0.8, roughness: 0.28, envMapIntensity: 0.8, side: THREE.DoubleSide }),
  hierro: () => S({ color: col(0.045, 0.045, 0.05), metalness: 0.55, roughness: 0.62, side: THREE.DoubleSide }),
  textil: () => vc({ roughness: 0.95, side: THREE.DoubleSide, map: fina('tejido_fino', tejidoFino, 0.05), bumpMap: fina('tejido_fino', tejidoFino, 0.05), bumpScale: 0.5 }),
  rizo: () => vc({ roughness: 1, side: THREE.DoubleSide, map: fina('rizo', rizo, 0.06), bumpMap: fina('rizo', rizo, 0.06), bumpScale: 1.6 }),
  cuero: () => vc({ roughness: 0.48, map: fina('cuero', granoCuero, 0.07), bumpMap: fina('cuero', granoCuero, 0.07), bumpScale: 0.7, side: THREE.DoubleSide }),
  mimbre: () => vc({ roughness: 0.85, map: fina('mimbre', mimbre, 0.045, 128), bumpMap: fina('mimbre', mimbre, 0.045, 128), bumpScale: 1.4, side: THREE.DoubleSide }),
  madera_obj: () => vc({ roughness: 0.5, map: fina('veta_clara', vetaClara, 0.22), bumpMap: fina('veta_clara', vetaClara, 0.22), bumpScale: 0.35 }),
  piedra_obj: () => vc({ roughness: 0.92, map: fina('poros', poros, 0.08), bumpMap: fina('poros', poros, 0.08), bumpScale: 1.8, side: THREE.DoubleSide }),
  papel: () => vc({ roughness: 0.9, side: THREE.DoubleSide }),
  mate: () => vc({ roughness: 0.85, side: THREE.DoubleSide }),
  satinado: () => vc({ roughness: 0.4, side: THREE.DoubleSide }),
  brillo: () => vc({ roughness: 0.1, envMapIntensity: 1.3, side: THREE.DoubleSide }),
  comida: () => vc({ roughness: 0.72, side: THREE.DoubleSide }),
  comida_brillo: () => vc({ roughness: 0.42, envMapIntensity: 0.22, side: THREE.DoubleSide }),
  follaje: () => {                                               // hojas y ramitas escaneadas: comparte el atlas de la flora
    const m = vc({ roughness: 0.52, alphaTest: 0.5, alphaToCoverage: true, side: THREE.DoubleSide, visible: false });
    import('./flora.js').then(f => f.cargaFlora({ nombre: CHICO ? 'baja' : 'alta' })).then(tx => { m.map = tx.color; m.normalMap = tx.normal; m.normalScale.set(0.8, -0.8); m.visible = true; m.needsUpdate = true; globalThis.dispatchEvent?.(new Event('follaje')); })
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
    m = receta ? receta() : S({ color: 0x999999, roughness: 0.8 });
    m.name = nombre;
    cache.set(nombre, m);
  }
  return m;
}

export function preparaMateriales(renderer) { aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy()); }

const cristales = [];
const sube = (a, b, x) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };

/** Cada cuadro: enciende las luces según la hora, mueve el agua de las albercas, la tele y hace bailar el fuego.
 *  Tres ritmos: el alumbrado exterior sigue a `amb.luces`; los interiores empiezan a prender desde la tarde
 *  (tenues con el sol bajo, plenos de noche) y las albercas se encienden un poco antes de que oscurezca. */
export function actualizaMateriales(amb, t) {
  const k = amb.luces;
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
export const NO_CHOCA = /^(agua_|hoja|flor_|tela_|lino|luz_|paja|pantalla_|tierra)/;
