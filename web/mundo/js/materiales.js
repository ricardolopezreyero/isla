// RLR · Isla La Encantada — Ricardo López Reyero
// Biblioteca de materiales. Los modelos (modelos/*.glb) sólo traen el NOMBRE de cada material; aquí se decide
// cómo se ve cada uno. Cambiar el aspecto de «teca» o «travertino» en toda la isla = editar una línea aquí.
// Las UV de los modelos vienen en metros: `m` = cuántos metros cubre una repetición de la textura.
import * as THREE from 'three';

const cargador = new THREE.TextureLoader();
const cache = new Map();
const vivos = [];          // materiales que reaccionan a la hora (luces) o al tiempo (agua, fuego)
let aniso = 8;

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

const tablas = (ancho, junta = 0.5) => function tablas(g, L) {            // duela / deck: tablas a lo largo de X
  const n = Math.round(L / ancho);
  for (let i = 0; i < n; i++) {
    const v = 176 + azar() * 46;
    g.fillStyle = rgb(v, v * 0.97, v * 0.93); g.fillRect(0, i * L / n, L, L / n);
    for (let k = 0; k < 46; k++) { g.fillStyle = gris(azar() < 0.6 ? 70 : 255, 0.045); g.fillRect(azar() * L, i * L / n + azar() * L / n, 50 + azar() * 200, 1); }
    g.fillStyle = gris(30, junta); g.fillRect(0, i * L / n, L, 1.5);
    const corte = azar() * L; g.fillRect(corte, i * L / n, 1.5, L / n);
  }
};
const losas = (n, junta = 0.22, var_ = 14) => function losas(g, L) {      // piedra en losas grandes, junta fina
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const v = 228 - azar() * var_;
    g.fillStyle = rgb(v, v * 0.985, v * 0.96); g.fillRect(i * L / n, j * L / n, L / n, L / n);
  }
  grano(g, L, 7000, 0.035);
  vetas(g, L, 26, 170, 0.10, 2.2, 22);
  for (let k = 0; k < 140; k++) { g.fillStyle = gris(120, 0.10); const x = azar() * L, y = azar() * L; g.fillRect(x, y, 2 + azar() * 5, 1 + azar()); }   // poros del travertino
  g.fillStyle = gris(110, junta);
  for (let i = 0; i <= n; i++) { g.fillRect(i * L / n - 0.75, 0, 1.5, L); g.fillRect(0, i * L / n - 0.75, L, 1.5); }
};
function mosaico(g, L) {
  const n = 32;
  g.fillStyle = 'rgb(150,214,220)'; g.fillRect(0, 0, L, L);
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const k = azar();
    g.fillStyle = rgb(36 + k * 44, 156 + k * 58, 182 + k * 52);
    g.fillRect(i * L / n + 0.8, j * L / n + 0.8, L / n - 1.6, L / n - 1.6);
  }
}
function paja(g, L) {
  g.fillStyle = 'rgb(150,120,78)'; g.fillRect(0, 0, L, L);
  for (let i = 0; i < 9000; i++) {
    const v = azar();
    g.strokeStyle = rgb(90 + v * 120, 70 + v * 100, 40 + v * 60, 0.55);
    g.lineWidth = 1 + azar();
    const x = azar() * L, y = azar() * L, l = 20 + azar() * 60;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + (azar() - 0.5) * 8, y + l); g.stroke();
  }
  for (let j = 0; j < 8; j++) { g.fillStyle = 'rgba(40,28,14,0.22)'; g.fillRect(0, j * L / 8, L, 5); }
}
function marmol(g, L) {                                            // calacatta: fondo blanco cálido, pocas vetas largas gris-oro
  g.fillStyle = 'rgb(240,238,233)'; g.fillRect(0, 0, L, L);
  for (let k = 0; k < 14; k++) { const x = azar() * L, y = azar() * L, r = 60 + azar() * 120; const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, gris(205, 0.16)); q.addColorStop(1, gris(205, 0)); g.fillStyle = q; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  for (let k = 0; k < 5; k++) {
    const x = azar() * L, dir = (azar() - 0.5) * 1.2, oro = azar() < 0.35, s0 = semilla;
    for (const [w, a] of [[14, 0.035], [5, 0.07], [1.4, 0.16]]) {
      semilla = 1000 + k * 77;                                       // las tres pasadas siguen el mismo trazo
      let px = x, py = -20;
      g.strokeStyle = oro ? rgb(168, 140, 96, a) : rgb(118, 122, 130, a); g.lineWidth = w; g.beginPath(); g.moveTo(px, py);
      while (py < L + 20) { px += dir * 40 + (azar() - 0.5) * 22; py += 34 + azar() * 40; g.lineTo(px, py); }
      g.stroke();
    }
    semilla = s0 + k;
  }
  vetas(g, L, 10, 150, 0.04, 1, 30);
}
function adoquin(g, L) {                                           // piedra cortada en hiladas, poco contraste y junta fina
  const n = 8;
  g.fillStyle = 'rgb(176,168,154)'; g.fillRect(0, 0, L, L);
  for (let j = 0; j < n * 2; j++) for (let i = -1; i < n; i++) {
    const v = 204 + azar() * 20, d = (j % 2) * L / n / 2;
    g.fillStyle = rgb(v, v * 0.972, v * 0.925);
    g.fillRect(i * L / n + d + 0.9, j * L / n / 2 + 0.9, L / n - 1.8, L / n / 2 - 1.8);
  }
  grano(g, L, 9000, 0.04);
}
function asfalto(g, L) { g.fillStyle = gris(128); g.fillRect(0, 0, L, L); grano(g, L, 30000, 0.16); }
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
function fibra(g, L) {                                             // tapete de yute en espiga
  g.fillStyle = 'rgb(198,176,140)'; g.fillRect(0, 0, L, L);
  for (let j = 0; j < L; j += 6) for (let i = 0; i < L; i += 12) {
    g.strokeStyle = rgb(150 + azar() * 70, 126 + azar() * 60, 90 + azar() * 50, 0.8); g.lineWidth = 2.2;
    g.beginPath(); const s = ((j / 6) | 0) % 2 ? 1 : -1; g.moveTo(i, j + 3 - s * 3); g.lineTo(i + 12, j + 3 + s * 3); g.stroke();
  }
}
function tapete(g, L) {                                            // tapete tejido a mano: campo arena, cenefa y flecos
  g.fillStyle = 'rgb(214,200,176)'; g.fillRect(0, 0, L, L);
  for (let j = 0; j < L; j += 3) { g.fillStyle = rgb(190 + azar() * 40, 176 + azar() * 36, 150 + azar() * 34, 0.6); g.fillRect(0, j, L, 2); }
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
function llama(g, L) {                                             // lenguas de fuego: amarillo al centro, naranja y rojo afuera
  g.clearRect(0, 0, L, L);
  for (const [c, k] of [['rgb(214,60,14)', 1], ['rgb(255,132,24)', 0.74], ['rgb(255,214,90)', 0.46], ['rgb(255,246,200)', 0.22]]) {
    g.fillStyle = c;
    for (let i = 0; i < 5; i++) {
      const x = L * (0.5 + (i - 2) * 0.15 * k), alto = L * (0.55 + 0.4 * ((i * 37) % 5) / 5) * (0.5 + k * 0.5), a = L * 0.13 * k;
      g.beginPath(); g.moveTo(x - a, L); g.quadraticCurveTo(x - a * 1.3, L - alto * 0.5, x + a * 0.2, L - alto); g.quadraticCurveTo(x + a * 1.4, L - alto * 0.45, x + a, L); g.fill();
    }
  }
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
function laja(g, L) {                                              // piedra laja en hiladas de 4 a 9 cm, sin junta: cada pieza con su tono y su canto en sombra
  g.fillStyle = gris(60); g.fillRect(0, 0, L, L);
  const alturas = [22, 34, 18, 28, 40, 24, 30, 20, 36, 26, 32, 22, 38, 24, 30, 28, 34, 26], suma = alturas.reduce((a, b) => a + b, 0);
  let y = 0;
  for (const a0 of alturas) {
    const h = a0 * L / suma; let x = -azar() * L * 0.2; const x0 = x;
    while (x < x0 + L) {
      let w = L * (0.10 + azar() * 0.20); if (x + w > x0 + L - L * 0.07) w = x0 + L - x;
      const v = 176 + azar() * 70, c = azar() * 14 - 5;
      for (const d of [0, L]) {
        g.fillStyle = rgb(v + c, v, v - c * 1.4); g.fillRect(x + d, y, w - 1.4, h - 1.6);
        g.fillStyle = gris(255, 0.20); g.fillRect(x + d, y, w - 1.4, 1.6); g.fillStyle = gris(20, 0.26); g.fillRect(x + d, y + h - 5, w - 1.4, 3.6);
      }
      x += w;
    }
    y += h;
  }
  grano(g, L, 9000, 0.09); vetas(g, L, 22, 110, 0.10, 1.4, 5);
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
const trama = () => t('tejido', () => pinta(256, 0.22, tejido));
const tela = (c, extra = {}) => S({ color: c, roughness: 0.95, side: THREE.DoubleSide, map: trama(), bumpMap: trama(), bumpScale: 0.6, ...extra });
const madera = (c, m = 1.6, r = 0.6, extra = {}) => S({ color: c, map: t('madera' + m, () => tex('madera.jpg', m)), normalMap: t('madera_n' + m, () => tex('madera_n.jpg', m, false)), roughness: r, ...extra });
const hoja = (nombre, base, flor) => { const tx = t('fol_' + nombre, () => pinta(256, 0.9, follaje(base, flor))); return S({ color: col(1, 1, 1), map: tx, bumpMap: tx, bumpScale: 1.5, roughness: 0.8 }); };
const calada = (nombre, f, lado, extra = {}) => S({ map: t(nombre, () => pinta(lado, 1, f, true, true)), alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.85, ...extra });
const arte = (nombre, f) => { const tx = t(nombre, () => pinta([256, 320], 1, f, true, true)); return luz(nombre, col(1, 1, 1), col(1, 0.82, 0.62), 0.03, 0.32, { map: tx, emissiveMap: tx, roughness: 0.75 }, 'int'); };
const piedra = (c, m, extra = {}) => S({ color: c, map: t('piedra' + m, () => tex('piedra.jpg', m)), normalMap: t('piedra_n' + m, () => tex('piedra_n.jpg', m, false)), roughness: 0.88, ...extra });

const RECETAS = {
  // Obra
  estuco: () => S({ color: col(1.22, 1.19, 1.13), map: t('estuco', () => tex('estuco.jpg', 3)), normalMap: t('estuco_n', () => tex('estuco_n.jpg', 3, false)), normalScale: new THREE.Vector2(0.5, 0.5), roughness: 0.9 }),
  estuco_arena: () => S({ color: col(0.78, 0.66, 0.50), map: t('estuco', () => tex('estuco.jpg', 3)), normalMap: t('estuco_n', () => tex('estuco_n.jpg', 3, false)), normalScale: new THREE.Vector2(0.6, 0.6), roughness: 0.92 }),
  // Muros y plafón de interior: de noche «recogen» la luz cálida del cuarto (no hay luz rebotada real)
  interior: () => luz('interior', col(0.74, 0.70, 0.63), CALIDO, 0.09, 0.30, { roughness: 0.92 }, 'int', 0.28),
  plafon: () => luz('plafon', col(0.84, 0.82, 0.78), CALIDO, 0.08, 0.36, { roughness: 0.95 }, 'int', 0.36),
  piedra_muro: () => piedra(col(0.90, 0.83, 0.72), 2.6),
  piedra_bola: () => piedra(col(0.78, 0.72, 0.64), 1.5, { roughness: 0.8 }),
  piedra_volcanica: () => S({ color: col(0.62, 0.60, 0.60), map: t('rocav', () => tex('roca_volcanica.jpg', 3)), normalMap: t('rocav_n', () => tex('roca_volcanica_n.jpg', 3, false)), roughness: 0.9 }),
  piedra_oscura: () => S({ color: col(0.13, 0.13, 0.135), map: t('rocav2', () => tex('roca_volcanica.jpg', 1.6)), normalMap: t('rocav_n2', () => tex('roca_volcanica_n.jpg', 1.6, false)), normalScale: new THREE.Vector2(0.25, 0.25), roughness: 0.36 }),
  roca_obj: () => S({ color: col(0.6, 0.57, 0.52), map: t('roca', () => tex('roca.jpg', 8)), normalMap: t('roca_n', () => tex('roca_n.jpg', 8, false)), roughness: 0.95 }),
  travertino: () => S({ color: col(0.88, 0.82, 0.72), map: t('losas', () => pinta(512, 2.4, losas(2))), roughness: 0.5 }),
  caliza: () => S({ color: col(0.91, 0.88, 0.81), map: t('losas4', () => pinta(512, 3.2, losas(4, 0.18, 10))), roughness: 0.46 }),
  marmol: () => S({ color: col(0.97, 0.96, 0.94), map: t('marmol', () => pinta(512, 3.2, marmol)), roughness: 0.14, metalness: 0.0, envMapIntensity: 1.2 }),
  concreto: () => S({ color: col(0.56, 0.55, 0.53), map: t('asfalto', () => pinta(256, 3, asfalto)), roughness: 0.92 }),
  asfalto: () => S({ color: col(0.16, 0.16, 0.17), map: t('asfalto', () => pinta(256, 3, asfalto)), roughness: 0.95 }),
  blanco_pintura: () => S({ color: col(0.86, 0.86, 0.84), roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }),
  blanco_laca: () => S({ color: col(0.95, 0.95, 0.94), roughness: 0.22, envMapIntensity: 1.2 }),
  adoquin: () => S({ color: col(0.84, 0.79, 0.70), map: t('adoquin', () => pinta(512, 2.4, adoquin)), bumpMap: t('adoquin', () => pinta(512, 2.4, adoquin)), bumpScale: 1.2, roughness: 0.82 }),
  mosaico: () => S({ color: col(0.80, 0.98, 1.0), map: t('mosaico', () => pinta(512, 1.6, mosaico)), roughness: 0.3 }),
  // Madera y techos
  teca: () => madera(col(1.0, 1.12, 1.2), 1.6),
  nogal: () => madera(col(0.42, 0.44, 0.48), 1.3, 0.48),
  madera_oscura: () => madera(col(0.16, 0.16, 0.19), 1.6, 0.55),
  madera_clara: () => madera(col(1.5, 2.0, 2.2), 1.6),
  deck: () => S({ color: col(0.74, 0.54, 0.38), map: t('tablas', () => pinta(512, 1.8, tablas(40, 0.5))), bumpMap: t('tablas', () => pinta(512, 1.8, tablas(40, 0.5))), bumpScale: 0.8, roughness: 0.7 }),
  duela: () => luz('duela', col(0.80, 0.62, 0.44), col(0.9, 0.5, 0.24), 0.0, 0.05, { map: t('tablas2', () => pinta(512, 2.4, tablas(32, 0.22))), roughness: 0.36 }, 'int'),
  celosia: () => calada('celosia', celosia, 256, { roughness: 0.7 }),
  paja: () => S({ color: col(0.86, 0.72, 0.50), map: t('paja', () => pinta(512, 2.5, paja)), roughness: 1, side: THREE.DoubleSide }),
  paja_borde: () => S({ color: col(0.55, 0.44, 0.28), map: t('paja', () => pinta(512, 2.5, paja)), roughness: 1, side: THREE.DoubleSide }),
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
  laja: () => S({ color: col(0.92, 0.82, 0.68), map: t('laja', () => pinta(512, 1.15, laja)), bumpMap: t('laja', () => pinta(512, 1.15, laja)), bumpScale: 2.6, roughness: 0.9 }),
  laja_volcan: () => S({ color: col(0.30, 0.29, 0.29), map: t('laja', () => pinta(512, 1.15, laja)), bumpMap: t('laja', () => pinta(512, 1.15, laja)), bumpScale: 2.6, roughness: 0.78 }),
  zellige: () => S({ color: col(0.34, 0.66, 0.62), map: t('zellige', () => pinta(256, 0.8, zellige)), bumpMap: t('zellige', () => pinta(256, 0.8, zellige)), bumpScale: 0.9, roughness: 0.14, envMapIntensity: 1.0 }),
  zellige_crudo: () => S({ color: col(0.95, 0.80, 0.70), map: t('zellige', () => pinta(256, 0.8, zellige)), bumpMap: t('zellige', () => pinta(256, 0.8, zellige)), bumpScale: 0.9, roughness: 0.16, envMapIntensity: 0.9 }),
  zellige_olivo: () => S({ color: col(0.42, 0.46, 0.30), map: t('zellige', () => pinta(256, 0.8, zellige)), bumpMap: t('zellige', () => pinta(256, 0.8, zellige)), bumpScale: 0.9, roughness: 0.18, envMapIntensity: 0.9 }),
  marmol_verde: () => S({ color: col(0.16, 0.34, 0.27), map: t('marmol', () => pinta(512, 3.2, marmol)), roughness: 0.12, envMapIntensity: 1.2 }),
  pano_verde: () => tela(col(0.10, 0.27, 0.20)),
  terciopelo: () => tela(col(0.15, 0.28, 0.36), { roughness: 0.8 }),
  tela_olivo: () => tela(col(0.36, 0.38, 0.24)),
  laca_negra: () => S({ color: col(0.012, 0.012, 0.014), roughness: 0.06, metalness: 0.1, envMapIntensity: 1.6 }),
  cuero_miel: () => S({ color: col(0.50, 0.27, 0.12), roughness: 0.46, side: THREE.DoubleSide }),
  cuero_negro: () => S({ color: col(0.05, 0.045, 0.045), roughness: 0.42, side: THREE.DoubleSide }),
  luz_cava: () => luz('luz_cava', col(0.42, 0.27, 0.16), col(1.0, 0.50, 0.20), 0.10, 0.42, { roughness: 0.7 }, 'int', 0.34),
  luz_brasa: () => { const tx = t('brasa', () => pinta(128, 0.4, brasa)); const m = luz('luz_brasa', col(0.25, 0.10, 0.05), col(1.0, 0.42, 0.12), 1.0, 2.6, { map: tx, emissiveMap: tx }); m.userData.parpadea = true; return m; },
  velo: () => S({ color: col(0.98, 0.97, 0.94), roughness: 0.95, side: THREE.DoubleSide, transparent: true, opacity: 0.42, depthWrite: false, map: trama() }),
  foco: () => luz('foco', col(1, 1, 1), col(1.0, 0.80, 0.52), 0.35, 4.2, { map: t('foco', () => pinta(64, 1, foco, true, true)), emissiveMap: t('foco_luz', () => pinta(64, 1, focoLuz, true, true)), alphaTest: 0.5 }, 'int', 4.6),
  sombra_suave: () => new THREE.MeshBasicMaterial({ color: 0x120a05, map: t('sombra', () => pinta(64, 1, sombra)), transparent: true, opacity: 0.62, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }),
  capitone: () => S({ color: col(0.74, 0.66, 0.55), roughness: 0.95, map: t('capitone', () => pinta(256, 0.5, capitone)), bumpMap: t('capitone', () => pinta(256, 0.5, capitone)), bumpScale: 3 }),
  cortina: () => luz('cortina', col(0.88, 0.84, 0.76), CALIDO, 0.0, 0.30, { roughness: 0.95, side: THREE.DoubleSide, map: trama() }, 'int', 0.45),
  gasa: () => S({ color: col(0.97, 0.96, 0.93), roughness: 0.9, side: THREE.DoubleSide, transparent: true, opacity: 0.62, depthWrite: false, map: trama() }),
  tapete: () => S({ map: t('tapete', () => pinta(256, 1, tapete)), roughness: 1, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }),
  tapete_fibra: () => S({ map: t('fibra', () => pinta(128, 0.2, fibra)), roughness: 1, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }),
  tierra: () => S({ color: col(0.16, 0.11, 0.07), roughness: 1 }),
  hoja: () => hoja('hoja', [52, 110, 40]),
  hoja_clara: () => hoja('hoja_clara', [96, 150, 52]),
  flor_buganvilia: () => hoja('buganvilia', [50, 104, 40], [226, 36, 128]),
  flor_blanca: () => hoja('flor_blanca', [56, 112, 46], [246, 242, 230]),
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
  luz_fuego: () => { const tx = t('llama', () => pinta(128, 1, llama)); const m = luz('luz_fuego', col(1.0, 0.6, 0.25), col(1.0, 0.45, 0.12), 1.8, 4.5, { map: tx, emissiveMap: tx, alphaTest: 0.35, side: THREE.DoubleSide }); m.userData.parpadea = true; return m; },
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
