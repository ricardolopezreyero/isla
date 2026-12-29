// RLR · Isla La Encantada — Ricardo López Reyero
// Capa: el arrecife y la vida del mar. Todo se hace aquí con código, sin descargar nada:
//   · Jardines de coral en la laguna (1.5–8 m), una barrera en el borde donde la laguna cae al mar abierto y
//     sitios de buceo con nombre. El coral se «siembra» por celdas alrededor del nadador (sólo existe lo cercano).
//   · Corales cerebro, montículo, coliflor, cuerno de ciervo y de alce, mesa, lechuga; abanicos y plumas de mar
//     que se mecen; esponjas tubo y barril; anémonas; pastos marinos y algas; rocas, macizos, estrellas, almejas.
//   · Cardúmenes: el «tornado» de jureles, pargos, roncadores, sargentos, cirujanos amarillos, cromis, anthias…
//     y solitarios: loros, ángeles, ídolos moros, mariposas, meros, tortugas y mantarrayas. El nado, la ruta del
//     banco y el esquive al nadador se calculan en la tarjeta gráfica; aquí sólo se reparten los bancos cercanos.
//   · Delfines que saltan frente a la playa principal.
// Devuelve { sitios, fuentes, actualiza }. La luz submarina (dirección, color, cáusticas) viene de mar.js.
import * as THREE from 'three';
import { D, altura } from '../nucleo/datos.js';
import { AGUA, GLSL_AGUA } from './mar.js';

const TAU = Math.PI * 2;

// ── Azar y ruido deterministas ──────────────────────────────────────────────────────────────
function azarDe(semilla) {
  let s = semilla >>> 0 || 1;
  return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
function hash2(i, j) { let h = Math.imul(i, 374761393) + Math.imul(j, 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
function ruido(x, y) {
  const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  const a = hash2(i, j), b = hash2(i + 1, j), c = hash2(i, j + 1), d = hash2(i + 1, j + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
function fbm(x, y, oct = 3) { let s = 0, a = 0.5, t = 0; for (let k = 0; k < oct; k++) { s += a * ruido(x, y); t += a; x = x * 2.03 + 7.1; y = y * 2.03 + 3.7; a *= 0.5; } return s / t; }
const sm = (a, b, x) => { let t = (x - a) / (b - a); t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); };
const elige = (r, lista) => lista[Math.min(lista.length - 1, Math.floor(r() * lista.length))];
const entre = (r, a, b) => a + r() * (b - a);
const lin = hex => { const c = new THREE.Color(hex); return [c.r, c.g, c.b]; };
const por = (c, k) => [c[0] * k, c[1] * k, c[2] * k];

// ── Sitios de buceo y snorkel ───────────────────────────────────────────────────────────────
export const SITIOS = [
  { id: 'jardin', nombre: 'Jardín de la Encantada', nota: 'Snorkel frente a la playa principal', e: 50, n: -1478, radio: 56, tipo: 'jardin' },
  { id: 'carrusel', nombre: 'El Carrusel de Jureles', nota: 'El gran cardumen que gira', e: 16, n: -1600, radio: 36, tipo: 'carrusel' },
  { id: 'pared', nombre: 'La Pared del Sur', nota: 'Buceo en el borde del mar abierto', e: 142, n: -1672, radio: 62, tipo: 'pared' },
  { id: 'nautico', nombre: 'Bajo del Náutico', nota: 'Jardín de coral al oriente de la marina', e: 1095, n: -1176, radio: 52, tipo: 'jardin' },
];

/** Cuánto coral hay en un punto (0…1): parches en la laguna, barrera continua en el borde y los sitios con nombre. */
function campo(e, n, h) {
  if (h > -1.25 || h < -34) return 0;
  let d = 0;
  const lag = sm(-1.25, -2.0, h) * (1 - sm(-6.5, -8.5, h));
  if (lag > 0) {
    const m = fbm(e * 0.0105 + 11.3, n * 0.0105 - 4.1, 3);
    if (m > 0.5) d = lag * sm(0.50, 0.64, m) * (0.22 + 0.78 * sm(0.36, 0.60, fbm(e * 0.085, n * 0.085, 2)));
  }
  const cre = sm(-5.5, -7.5, h) * (1 - sm(-24, -33, h));
  if (cre > 0) d = Math.max(d, cre * (0.26 + 0.74 * sm(0.36, 0.62, fbm(e * 0.035 + 3.1, n * 0.035 + 8.7, 2))) * 0.92);
  for (const s of SITIOS) {
    const r = Math.hypot(e - s.e, n - s.n);
    if (r < s.radio) {
      const w = (1 - sm(0.62 * s.radio, s.radio, r)) * sm(-1.25, -1.9, h);
      const g = s.tipo === 'carrusel' ? 0.16 + 0.5 * sm(0.5, 0.7, fbm(e * 0.10 + s.e, n * 0.10 - s.n, 2)) * sm(0.45 * s.radio, 0.8 * s.radio, r)   // claro de arena al centro
        : 0.10 + 0.90 * sm(0.34, 0.56, fbm(e * 0.10 + s.e, n * 0.10 - s.n, 2));
      d = Math.max(d, w * g);
    }
  }
  return d;
}
/** Praderas de pasto marino: sobre arena, en lo somero, junto a los parches. */
function pradera(e, n, h, d) {
  if (h > -1.3 || h < -6) return 0;
  return sm(0.54, 0.66, fbm(e * 0.021 + 40.3, n * 0.021 + 17.9, 2)) * (1 - sm(0.12, 0.38, d)) * sm(-1.3, -1.8, h) * (1 - sm(-4.6, -6, h));
}

/** Mapa del arrecife para el mar (manchas oscuras desde arriba) y para el fondo. */
function mapaArrecife(lado = 1024) {
  const d = new Uint8Array(lado * lado * 4), { media } = D.meta, L = 2 * media + D.meta.paso;
  for (let y = 0; y < lado; y++) for (let x = 0; x < lado; x++) {
    const e = (x + 0.5) / lado * L - L / 2, n = (y + 0.5) / lado * L - L / 2, h = altura(e, n);
    let v = 0;
    if (h < -1.25 && h > -34) { const c = campo(e, n, h); v = Math.max(Math.pow(c, 0.7), pradera(e, n, h, c) * 0.5); }
    const i = (y * lado + x) * 4;
    d[i] = Math.round(v * 255); d[i + 3] = 255;
  }
  const t = new THREE.DataTexture(d, lado, lado, THREE.RGBAFormat);
  t.magFilter = t.minFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  t.needsUpdate = true;
  return t;
}

// ── Constructor de mallas ───────────────────────────────────────────────────────────────────
// Por vértice: posición, normal, uv (atlas), color y «aux» = (mece: cuánto lo mueve la corriente, fluo: brillo
// nocturno, roca: 1 = textura de roca por proyección en vez del atlas).
class Malla {
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.a = []; this.i = []; }
  v(x, y, z, nx, ny, nz, u, v, col, mece = 0, fluo = 0, roca = 0) {
    this.p.push(x, y, z); this.n.push(nx, ny, nz); this.u.push(u, v); this.c.push(col[0], col[1], col[2]); this.a.push(mece, fluo, roca);
    return this.p.length / 3 - 1;
  }
  tri(a, b, c) { this.i.push(a, b, c); }
  cuad(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  /** Suma otra malla, transformada por la matriz `m` y teñida. */
  une(o, m, tinte = [1, 1, 1], mece = 1) {
    const base = this.p.length / 3, e = m ? m.elements : null, v = new THREE.Vector3();
    let esc = 1;
    if (e) esc = Math.hypot(e[0], e[1], e[2]);
    for (let k = 0; k < o.p.length; k += 3) {
      if (e) {
        v.set(o.p[k], o.p[k + 1], o.p[k + 2]).applyMatrix4(m); this.p.push(v.x, v.y, v.z);
        v.set(o.n[k], o.n[k + 1], o.n[k + 2]).transformDirection(m); this.n.push(v.x, v.y, v.z);
      } else { this.p.push(o.p[k], o.p[k + 1], o.p[k + 2]); this.n.push(o.n[k], o.n[k + 1], o.n[k + 2]); }
      this.c.push(o.c[k] * tinte[0], o.c[k + 1] * tinte[1], o.c[k + 2] * tinte[2]);
      this.a.push(o.a[k] * esc * mece, o.a[k + 1], o.a[k + 2]);
    }
    for (const u of o.u) this.u.push(u);
    for (const i of o.i) this.i.push(i + base);
    return this;
  }
  geo() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    g.setAttribute('aux', new THREE.Float32BufferAttribute(this.a, 3));
    g.setIndex(this.i);
    g.computeBoundingSphere();
    return g;
  }
}

// ── Atlas del arrecife: 16 dibujos de 256 px en un lienzo de 1024 ───────────────────────────
const AT = { cerebro: 0, poros: 1, rama: 2, mesa: 3, abanico: 4, pluma: 5, esponja: 6, pasto: 7, alga: 8, estrella: 9, liso: 10, coliflor: 11, manto: 12, placa: 13, rayas: 14 };
const MARGEN = 0.03;
/** (u, v) dentro de un dibujo del atlas → uv de la textura. v = 0 abajo. */
function uvAt(celda, u, v) {
  const col = celda % 4, fil = Math.floor(celda / 4);
  return [(col + MARGEN + u * (1 - 2 * MARGEN)) / 4, 1 - (fil + 1 - MARGEN - v * (1 - 2 * MARGEN)) / 4];
}

function atlasArrecife(K = 2) {
  const cv = document.createElement('canvas'); cv.width = cv.height = 1024 * K;
  const g = cv.getContext('2d'), S = 256, r = azarDe(4242);
  g.scale(K, K);
  const en = (celda, f, alfa = false) => {
    g.save(); g.translate((celda % 4) * S, Math.floor(celda / 4) * S);
    g.beginPath(); g.rect(0, 0, S, S); g.clip();
    g.fillStyle = alfa ? 'rgba(255,255,255,0.004)' : '#d2d2d2'; g.fillRect(0, 0, S, S);
    f(); g.restore();
  };
  const gris = (v, a = 1) => `rgba(${v | 0},${v | 0},${v | 0},${a})`;
  const porPixel = (celda, f) => {
    const L = S * K, img = g.createImageData(L, L);
    for (let y = 0; y < L; y++) for (let x = 0; x < L; x++) { const v = Math.max(0, Math.min(255, f(x / K, y / K) * 255)), i = (y * L + x) * 4; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 255; }
    g.putImageData(img, (celda % 4) * L, Math.floor(celda / 4) * L);
  };
  // 0 cerebro: meandros (isolíneas de un ruido)
  porPixel(AT.cerebro, (x, y) => { const q = (x * 0.86 + y * 0.5) * 0.78 + fbm(x * 0.024 + 5, y * 0.024 + 9, 3) * 44; const s = Math.sin(q); return 0.58 + 0.34 * sm(-0.8, 0.5, s) + (r() - 0.5) * 0.06; });
  // 1 poros: pólipos pequeños
  en(AT.poros, () => {
    for (let i = 0; i < 300; i++) { g.fillStyle = gris(170 + r() * 70, 0.25); g.beginPath(); g.arc(r() * S, r() * S, 6 + r() * 16, 0, 7); g.fill(); }
    for (let y = 3; y < S; y += 7) for (let x = 3; x < S; x += 7) { g.fillStyle = gris(120 + r() * 40, 0.75); g.beginPath(); g.arc(x + r() * 3.5 + (y % 14 ? 3.5 : 0), y + r() * 3.5, 1.2 + r() * 1.1, 0, 7); g.fill(); }
  });
  // 2 rama: piel rugosa con pólipos claros
  en(AT.rama, () => {
    g.fillStyle = '#bdbdbd'; g.fillRect(0, 0, S, S);
    for (let i = 0; i < 1400; i++) { g.fillStyle = gris(150 + r() * 105, 0.55); g.beginPath(); g.arc(r() * S, r() * S, 1 + r() * 2.2, 0, 7); g.fill(); }
    for (let i = 0; i < 300; i++) { g.fillStyle = gris(90 + r() * 40, 0.3); g.beginPath(); g.arc(r() * S, r() * S, 1 + r() * 2, 0, 7); g.fill(); }
  });
  // 3 mesa: vista de arriba, ramitas radiales y anillos de crecimiento
  en(AT.mesa, () => {
    g.translate(S / 2, S / 2);
    for (let k = 8; k > 0; k--) { g.strokeStyle = gris(140 + r() * 40, 0.5); g.lineWidth = 2 + r() * 2; g.beginPath(); g.arc(0, 0, k * 15 + r() * 4, 0, 7); g.stroke(); }
    for (let i = 0; i < 520; i++) { const a = r() * TAU, d0 = r() * 110, l = 6 + r() * 14; g.strokeStyle = gris(r() < 0.6 ? 235 : 120, 0.7); g.lineWidth = 1.2 + r() * 1.4; g.beginPath(); g.moveTo(Math.cos(a) * d0, Math.sin(a) * d0); g.lineTo(Math.cos(a + (r() - 0.5) * 0.5) * (d0 + l), Math.sin(a + (r() - 0.5) * 0.5) * (d0 + l)); g.stroke(); }
    const gr = g.createRadialGradient(0, 0, 80, 0, 0, 128); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(1, 'rgba(255,255,255,0.55)'); g.fillStyle = gr; g.fillRect(-S / 2, -S / 2, S, S);
  });
  // 4 abanico de mar: encaje que se ramifica desde el pie
  en(AT.abanico, () => {
    g.lineCap = 'round';
    const rama = (x, y, a, l, w, n) => {
      const x2 = x + Math.cos(a) * l, y2 = y + Math.sin(a) * l;
      if (Math.hypot(x2 - S / 2, y2 - S) > S * 0.97 || x2 < 4 || x2 > S - 4) return;
      g.strokeStyle = gris(205 + r() * 50); g.lineWidth = w; g.beginPath(); g.moveTo(x, y); g.lineTo(x2, y2); g.stroke();
      if (n <= 0) return;
      const k = n > 4 ? 2 : (r() < 0.75 ? 2 : 3);
      for (let i = 0; i < k; i++) rama(x2, y2, a + (i - (k - 1) / 2) * (0.42 + r() * 0.25) + (r() - 0.5) * 0.2, l * (0.74 + r() * 0.16), Math.max(0.9, w * 0.72), n - 1);
    };
    for (const a of [-1.57, -1.15, -1.99, -0.8, -2.34]) rama(S / 2, S - 2, a, 42, 6.5, 7);
    // malla fina entre ramas
    for (let i = 0; i < 500; i++) { const a = -r() * Math.PI, d0 = 40 + r() * 200, x = S / 2 + Math.cos(a) * d0, y = S + Math.sin(a) * d0; g.strokeStyle = gris(225, 0.85); g.lineWidth = 0.9; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 16, y + (r() - 0.5) * 16); g.stroke(); }
  }, true);
  // 5 pluma de mar
  en(AT.pluma, () => {
    g.lineCap = 'round';
    for (const [cx, alto] of [[S * 0.5, S * 0.96], [S * 0.24, S * 0.74], [S * 0.77, S * 0.8]]) {
      g.strokeStyle = gris(215); g.lineWidth = 4; g.beginPath(); g.moveTo(cx, S); g.quadraticCurveTo(cx + 6, S - alto * 0.5, cx - 4, S - alto); g.stroke();
      for (let i = 0; i < 46; i++) { const t = 0.12 + 0.86 * i / 45, y = S - alto * t, l = 34 * Math.sin(Math.PI * Math.min(1, t * 1.1)) + 8; for (const s of [-1, 1]) { g.strokeStyle = gris(190 + r() * 60, 0.95); g.lineWidth = 1.8; g.beginPath(); g.moveTo(cx, y); g.quadraticCurveTo(cx + s * l * 0.6, y - 5, cx + s * l, y + 7 + r() * 6); g.stroke(); } }
    }
  }, true);
  // 6 esponja: poros y estrías
  en(AT.esponja, () => {
    for (let x = 0; x < S; x += 9) { g.strokeStyle = gris(150, 0.35); g.lineWidth = 2; g.beginPath(); g.moveTo(x + r() * 3, 0); g.lineTo(x + r() * 3, S); g.stroke(); }
    for (let i = 0; i < 420; i++) { g.fillStyle = gris(80 + r() * 50, 0.5 + r() * 0.3); g.beginPath(); g.arc(r() * S, r() * S, 1 + r() * 3.4, 0, 7); g.fill(); }
  });
  // 7 pasto marino: cintas desde el pie
  en(AT.pasto, () => {
    g.lineCap = 'round';
    for (let i = 0; i < 46; i++) {
      const x = 12 + r() * (S - 24), h = S * (0.5 + r() * 0.48), dx = (r() - 0.5) * 60, w = 5 + r() * 5, v = 150 + r() * 105;
      g.fillStyle = gris(v); g.beginPath(); g.moveTo(x - w / 2, S); g.quadraticCurveTo(x - w / 2 + dx * 0.3, S - h * 0.6, x + dx, S - h); g.quadraticCurveTo(x + w / 2 + dx * 0.3, S - h * 0.6, x + w / 2, S); g.fill();
      g.strokeStyle = gris(v * 0.72, 0.6); g.lineWidth = 1; g.beginPath(); g.moveTo(x, S); g.quadraticCurveTo(x + dx * 0.3, S - h * 0.6, x + dx, S - h); g.stroke();
    }
  }, true);
  // 8 alga: una cinta ancha, rizada
  en(AT.alga, () => {
    g.fillStyle = gris(210); g.beginPath(); g.moveTo(S * 0.42, S);
    for (let y = S; y >= 0; y -= 8) g.lineTo(S * 0.5 - (S * 0.30 * Math.sin(Math.PI * Math.min(1, (S - y) / S * 1.15 + 0.08)) + 8 * Math.sin(y * 0.21)), y);
    for (let y = 0; y <= S; y += 8) g.lineTo(S * 0.5 + (S * 0.30 * Math.sin(Math.PI * Math.min(1, (S - y) / S * 1.15 + 0.08)) + 8 * Math.sin(y * 0.17 + 2)), y);
    g.fill();
    g.strokeStyle = gris(140, 0.8); g.lineWidth = 5; g.beginPath(); g.moveTo(S / 2, S); g.lineTo(S / 2, 8); g.stroke();
    for (let i = 0; i < 40; i++) { const y = r() * S; g.strokeStyle = gris(160, 0.5); g.lineWidth = 1.5; g.beginPath(); g.moveTo(S / 2, y); g.lineTo(S / 2 + (r() < 0.5 ? -1 : 1) * 60, y - 18); g.stroke(); }
  }, true);
  // 9 estrella: gránulos en hileras
  en(AT.estrella, () => { g.fillStyle = '#c4c4c4'; g.fillRect(0, 0, S, S); for (let y = 4; y < S; y += 8) for (let x = 4; x < S; x += 8) { g.fillStyle = gris(215 + r() * 40); g.beginPath(); g.arc(x + r() * 3, y + r() * 3, 1.8 + r(), 0, 7); g.fill(); } });
  // 10 liso
  en(AT.liso, () => { g.fillStyle = '#e2e2e2'; g.fillRect(0, 0, S, S); for (let i = 0; i < 260; i++) { g.fillStyle = gris(200 + r() * 55, 0.3); g.beginPath(); g.arc(r() * S, r() * S, 3 + r() * 10, 0, 7); g.fill(); } });
  // 11 coliflor: verrugas apretadas
  en(AT.coliflor, () => {
    g.fillStyle = '#8f8f8f'; g.fillRect(0, 0, S, S);
    for (let i = 0; i < 520; i++) { const x = r() * S, y = r() * S, q = 5 + r() * 6, gr = g.createRadialGradient(x, y, 0, x, y, q); gr.addColorStop(0, gris(250)); gr.addColorStop(0.7, gris(190)); gr.addColorStop(1, gris(120, 0.9)); g.fillStyle = gr; g.beginPath(); g.arc(x, y, q, 0, 7); g.fill(); }
  });
  // 12 manto de almeja gigante: vetas y lunares
  en(AT.manto, () => {
    g.fillStyle = '#6e6e6e'; g.fillRect(0, 0, S, S);
    for (let i = 0; i < 60; i++) { g.strokeStyle = gris(230, 0.7); g.lineWidth = 2 + r() * 3; g.beginPath(); const x = r() * S; g.moveTo(x, 0); g.bezierCurveTo(x + 30 * (r() - 0.5), S * 0.3, x + 40 * (r() - 0.5), S * 0.6, x + 30 * (r() - 0.5), S); g.stroke(); }
    for (let i = 0; i < 260; i++) { g.fillStyle = gris(255, 0.9); g.beginPath(); g.arc(r() * S, r() * S, 1.5 + r() * 2.5, 0, 7); g.fill(); }
  });
  // 13 placa: surcos concéntricos (corales lechuga y de plato)
  en(AT.placa, () => {
    for (let k = 0; k < 30; k++) { g.strokeStyle = gris(k % 2 ? 235 : 135, 0.65); g.lineWidth = 3 + r() * 2; g.beginPath(); g.arc(S / 2, S * 1.05, 14 + k * 9 + r() * 3, 0, 7); g.stroke(); }
    for (let i = 0; i < 200; i++) { const a = -r() * Math.PI; g.strokeStyle = gris(120, 0.25); g.lineWidth = 1; g.beginPath(); g.moveTo(S / 2, S * 1.05); g.lineTo(S / 2 + Math.cos(a) * 300, S * 1.05 + Math.sin(a) * 300); g.stroke(); }
  });
  // 14 rayas a lo largo (aletas, tentáculos)
  en(AT.rayas, () => { for (let x = 0; x < S; x += 6) { g.fillStyle = gris(190 + r() * 60); g.fillRect(x, 0, 6, S); } });

  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  return t;
}

// ── Piezas del arrecife (cada una devuelve una Malla en su propio marco: el pie en el origen, +Y arriba) ───
function marco(t) {            // dos ejes perpendiculares a una dirección
  const a = Math.abs(t[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
  let bx = t[1] * a[2] - t[2] * a[1], by = t[2] * a[0] - t[0] * a[2], bz = t[0] * a[1] - t[1] * a[0];
  const l = Math.hypot(bx, by, bz); bx /= l; by /= l; bz /= l;
  return [[bx, by, bz], [t[1] * bz - t[2] * by, t[2] * bx - t[0] * bz, t[0] * by - t[1] * bx]];
}
/** Tubo por una lista de puntos {x,y,z,r,c:[rgb],m:mece}. Cierra la punta en pico. */
function tubo(M, pts, lados, celda, fluo = 0) {
  const filas = [];
  for (let k = 0; k < pts.length; k++) {
    const p = pts[k], q = pts[Math.min(pts.length - 1, k + 1)], o = pts[Math.max(0, k - 1)];
    let t = [q.x - o.x, q.y - o.y, q.z - o.z]; const l = Math.hypot(...t) || 1; t = t.map(v => v / l);
    const [a, b] = marco(t), fila = [];
    for (let s = 0; s <= lados; s++) {
      const an = s / lados * TAU, ca = Math.cos(an), sa = Math.sin(an);
      const nx = a[0] * ca + b[0] * sa, ny = a[1] * ca + b[1] * sa, nz = a[2] * ca + b[2] * sa;
      const [u, v] = uvAt(celda, s / lados, (k / (pts.length - 1)) * 0.98);
      fila.push(M.v(p.x + nx * p.r, p.y + ny * p.r, p.z + nz * p.r, nx, ny, nz, u, v, p.c, p.m || 0, (p.f ?? 0) * fluo));
    }
    filas.push(fila);
  }
  for (let k = 0; k < filas.length - 1; k++) for (let s = 0; s < lados; s++) M.cuad(filas[k][s], filas[k][s + 1], filas[k + 1][s + 1], filas[k + 1][s]);
  return filas;
}

/** Domo abultado (corales masivos, rocas). */
function domo(r, { rx = 0.45, ry = 0.36, rz = 0.45, seg = 9, an = 5, celda = AT.poros, col = [1, 1, 1], amp = 0.1, frec = 2.2, bajo = 0.3, roca = 0, fluo = 0 } = {}, M = new Malla(), cx = 0, cy = 0, cz = 0) {
  const s0 = r() * 90, base = [];
  for (let i = 0; i <= an; i++) {
    const phi = (i / an) * (Math.PI * 0.5 + bajo), fila = [];
    for (let j = 0; j <= seg; j++) {
      const th = (j % seg) / seg * TAU;
      const dx = Math.sin(phi) * Math.cos(th), dy = Math.cos(phi), dz = Math.sin(phi) * Math.sin(th);
      const k = 1 + amp * (fbm(dx * frec + s0 + dy * 1.3, dz * frec - s0 * 0.7 + dy * 0.9, 2) * 2 - 1) * (i === 0 ? 0.4 : 1);
      let nx = dx / rx, ny = dy / ry, nz = dz / rz; const l = Math.hypot(nx, ny, nz);
      const ao = Math.min(1, 0.50 + 0.6 * Math.max(0, dy + 0.1));
      const [u, v] = uvAt(celda, 0.5 + dx * 0.48, 0.5 + dz * 0.48);
      fila.push(M.v(cx + dx * rx * k, cy + dy * ry * k, cz + dz * rz * k, nx / l, ny / l, nz / l, u, v, por(col, ao), 0, fluo * Math.max(0, dy), roca));
    }
    base.push(fila);
  }
  for (let i = 0; i < an; i++) for (let j = 0; j < seg; j++) M.cuad(base[i][j], base[i][j + 1], base[i + 1][j + 1], base[i + 1][j]);
  return M;
}

const PAL = {
  cerebro: ['#c9a544', '#9aa646', '#d6b455', '#7f9c58', '#b98a52', '#c4b06a'].map(lin),
  monticulo: ['#dcc24e', '#c09252', '#a694d6', '#e2ac42', '#86ad66', '#c4a4dc', '#d9b68c'].map(lin),
  coliflor: ['#dc8a78', '#c89a52', '#b4bf62', '#e6a268', '#d27aa6', '#e6a4ac', '#c98ad0'].map(lin),
  ciervo: ['#e0b852', '#d6a66a', '#8cbcd8', '#bccb72', '#e4c87a', '#b7a0dc'].map(lin),
  alce: ['#d6a846', '#c4923e', '#deb85c'].map(lin),
  mesa: ['#c8b272', '#a6bc86', '#d0ae88', '#8ab0c4', '#d2b2cc', '#b8c46a'].map(lin),
  abanico: ['#9a58c0', '#c8503a', '#e2b040', '#dc7434', '#b85a94', '#8468d0'].map(lin),
  pluma: ['#9a70b0', '#b8945a', '#6f9a5a', '#c07a4a'].map(lin),
  tubos: ['#f0cc1c', '#9562d6', '#3fa8e0', '#ee7c28', '#d84c80'].map(lin),
  barril: ['#9a4e3a', '#a85e40', '#864a58'].map(lin),
  tentaculo: ['#f07cba', '#bc7cf0', '#7cf0b8', '#f0cc7c'].map(lin),
  estrella: ['#ee6628', '#d6302a', '#2f74e0', '#eeaa30', '#9a4ac0'].map(lin),
  pasto: ['#5c8c48', '#68934c', '#4f7e44', '#779450'].map(lin),
  alga: ['#70822a', '#927f30', '#4f823a'].map(lin),
  lechuga: ['#bca268', '#92b47a', '#b48cc0', '#ccaa6e', '#80b4aa'].map(lin),
  manto: ['#1f84f0', '#20d0bc', '#7f3ff0', '#30e078'].map(lin),
};
const BLANCO = [1, 1, 1];

const PIEZA = {
  cerebro: (r, o = {}) => domo(r, { rx: 0.45, ry: 0.36, rz: 0.43, seg: o.seg || 10, an: o.an || 5, celda: AT.cerebro, amp: 0.07, frec: 1.6, col: o.col || BLANCO, fluo: 0.25 }),
  monticulo: (r, o = {}) => {
    const M = new Malla(), n = o.n || 5, col = o.col || BLANCO;
    domo(r, { rx: 0.42, ry: 0.40, rz: 0.40, seg: 8, an: 4, celda: AT.poros, amp: 0.12, col }, M);
    for (let k = 0; k < n - 1; k++) { const a = r() * TAU, d = 0.26 + r() * 0.22, q = 0.18 + r() * 0.16; domo(r, { rx: q, ry: q * (0.9 + r() * 0.5), rz: q, seg: 7, an: 3, celda: AT.poros, amp: 0.12, col: por(col, 0.9 + r() * 0.2) }, M, Math.cos(a) * d, 0.05 + r() * 0.12, Math.sin(a) * d); }
    return M;
  },
  coliflor: (r, o = {}) => domo(r, { rx: 0.30, ry: 0.24, rz: 0.30, seg: o.seg || 11, an: o.an || 5, celda: AT.coliflor, amp: 0.26, frec: 6.5, col: o.col || BLANCO, fluo: 0.2 }),
  ciervo: (r, o = {}) => {
    const M = new Malla(), col = o.col || BLANCO, punta = [1.5, 1.5, 1.4], niv = o.nivel ?? 2;
    const rama = (p, d, largo, rad, nivel) => {
      const l = Math.hypot(...d); d = d.map(v => v / l);
      const m = [p[0] + d[0] * largo * 0.55 + (r() - 0.5) * 0.05, p[1] + d[1] * largo * 0.55 + 0.02, p[2] + d[2] * largo * 0.55 + (r() - 0.5) * 0.05];
      const f = [p[0] + d[0] * largo, p[1] + d[1] * largo + 0.03, p[2] + d[2] * largo];
      const k0 = 0.72 + 0.25 * Math.min(1, p[1] * 2), k1 = Math.min(1.1, k0 + 0.2);
      tubo(M, [{ x: p[0], y: p[1], z: p[2], r: rad, c: por(col, k0) }, { x: m[0], y: m[1], z: m[2], r: rad * 0.82, c: por(col, k1) },
        { x: f[0], y: f[1], z: f[2], r: rad * (nivel ? 0.6 : 0.30), c: nivel ? por(col, 1.05) : [col[0] * punta[0], col[1] * punta[1], col[2] * punta[2]], f: 1 }], nivel === niv ? 5 : nivel ? 4 : 3, AT.rama, 0.6);
      if (nivel <= 0) return;
      const hijos = nivel > 1 ? 2 : (r() < 0.6 ? 2 : 1);
      for (let h = 0; h < hijos; h++) {
        const a = r() * TAU, ab = 0.40 + r() * 0.35, [e1, e2] = marco(d);
        const nd = [d[0] + (e1[0] * Math.cos(a) + e2[0] * Math.sin(a)) * ab, d[1] + (e1[1] * Math.cos(a) + e2[1] * Math.sin(a)) * ab + 0.35, d[2] + (e1[2] * Math.cos(a) + e2[2] * Math.sin(a)) * ab];
        rama(h ? f : m, nd, largo * (0.68 + r() * 0.22), rad * 0.70, nivel - 1);
      }
    };
    const n = o.n || 5;
    for (let k = 0; k < n; k++) { const a = k / n * TAU + r() * 0.6, d0 = 0.04 + r() * 0.16; rama([Math.cos(a) * d0, -0.03, Math.sin(a) * d0], [Math.cos(a) * (0.30 + r() * 0.55), 1, Math.sin(a) * (0.30 + r() * 0.55)], 0.27 + r() * 0.15, 0.036 + r() * 0.010, niv); }
    return M;
  },
  alce: (r, o = {}) => {
    const M = new Malla(), col = o.col || BLANCO, n = o.n || 7;
    tubo(M, [{ x: 0, y: -0.05, z: 0, r: 0.11, c: por(col, 0.6) }, { x: 0, y: 0.16, z: 0, r: 0.09, c: por(col, 0.8) }, { x: 0, y: 0.26, z: 0, r: 0.05, c: col }], 5, AT.rama);
    for (let k = 0; k < n; k++) {
      const a = k / n * TAU + r() * 0.5, sube = 0.25 + r() * 0.5, largo = 0.45 + r() * 0.3, ancho = 0.16 + r() * 0.1;
      const dx = Math.cos(a), dz = Math.sin(a), lx = -dz, lz = dx, y0 = 0.14 + r() * 0.12, filas = [];
      for (let i = 0; i <= 3; i++) {
        const t = i / 3, w = ancho * (0.35 + 1.0 * Math.sin(Math.PI * Math.min(1, t * 0.8 + 0.12))) * (i === 3 ? 0.85 : 1), d = 0.04 + largo * t, y = y0 + largo * t * sube + (i === 3 ? 0.03 : 0), fila = [];
        for (let j = -1; j <= 1; j++) {
          const lob = i === 3 ? (j === 0 ? 0.07 : -0.03) * (1 + r()) : 0;
          const [u, v] = uvAt(AT.rama, 0.5 + j * 0.45, t * 0.95);
          fila.push(M.v(dx * (d + lob) + lx * w * j, y - Math.abs(j) * 0.035 * (1 - t * 0.5), dz * (d + lob) + lz * w * j, -dx * sube * 0.7, 1, -dz * sube * 0.7, u, v, por(col, 0.72 + 0.42 * t + (j ? 0.06 : 0)), 0, 0.4 * t));
        }
        filas.push(fila);
      }
      for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) M.cuad(filas[i][j], filas[i][j + 1], filas[i + 1][j + 1], filas[i + 1][j]);
    }
    return M;
  },
  mesa: (r, o = {}) => {
    const M = new Malla(), col = o.col || BLANCO, pisos = o.pisos || (r() < 0.35 ? 2 : 1), seg = o.seg || 12;
    let y = 0, R = 0.75;
    for (let p = 0; p < pisos; p++) {
      const alto = 0.17 + r() * 0.15, ox = p ? (r() - 0.5) * 0.4 : 0, oz = p ? (r() - 0.5) * 0.4 : 0;
      tubo(M, [{ x: ox, y: y - 0.06, z: oz, r: 0.15, c: por(col, 0.5) }, { x: ox, y: y + alto * 0.6, z: oz, r: 0.10, c: por(col, 0.6) }, { x: ox, y: y + alto - 0.05, z: oz, r: 0.24, c: por(col, 0.72) }], 5, AT.rama);
      y += alto;
      const s0 = r() * 50, arr = [], aba = [];
      const [uc, vc] = uvAt(AT.mesa, 0.5, 0.5);
      const c0 = M.v(ox, y, oz, 0, 1, 0, uc, vc, por(col, 0.9), 0, 0.2), c1 = M.v(ox, y - 0.07, oz, 0, -1, 0, uc, vc, por(col, 0.4));
      for (const [q, dy, k] of [[0.42, 0.012, 0.95], [0.78, 0.04, 1.05], [1, 0.075, 1.3]]) {
        const fa = [], fb = [];
        for (let j = 0; j <= seg; j++) {
          const th = (j % seg) / seg * TAU, lob = fbm(Math.cos(th) * 1.7 + s0, Math.sin(th) * 1.7, 2) * 2 - 1, rr = R * q * (1 + (0.06 + 0.16 * q) * lob);
          const [u, v] = uvAt(AT.mesa, 0.5 + Math.cos(th) * 0.47 * q, 0.5 + Math.sin(th) * 0.47 * q);
          const yy = y + dy + 0.03 * q * lob;
          fa.push(M.v(ox + Math.cos(th) * rr, yy, oz + Math.sin(th) * rr, -Math.cos(th) * 0.2, 1, -Math.sin(th) * 0.2, u, v, por(col, k), 0, 0.3 * q));
          fb.push(M.v(ox + Math.cos(th) * rr, yy - 0.05 + 0.02 * q, oz + Math.sin(th) * rr, Math.cos(th) * 0.3, -1, Math.sin(th) * 0.3, u, v, por(col, 0.42)));
        }
        arr.push(fa); aba.push(fb);
      }
      for (let j = 0; j < seg; j++) {
        M.tri(c0, arr[0][j + 1], arr[0][j]); M.cuad(arr[0][j], arr[0][j + 1], arr[1][j + 1], arr[1][j]); M.cuad(arr[1][j], arr[1][j + 1], arr[2][j + 1], arr[2][j]);
        M.tri(c1, aba[0][j], aba[0][j + 1]); M.cuad(aba[0][j + 1], aba[0][j], aba[2][j], aba[2][j + 1]);
        M.cuad(arr[2][j], arr[2][j + 1], aba[2][j + 1], aba[2][j]);
      }
      R *= 0.62;
    }
    return M;
  },
  lechuga: (r, o = {}) => {
    const M = new Malla(), col = o.col || BLANCO, n = o.n || 6, seg = 7;
    tubo(M, [{ x: 0, y: -0.05, z: 0, r: 0.15, c: por(col, 0.55) }, { x: 0, y: 0.3, z: 0, r: 0.11, c: por(col, 0.65) }, { x: 0, y: 0.52, z: 0, r: 0.04, c: por(col, 0.75) }], 5, AT.rama);
    for (let k = 0; k < n; k++) {
      const a0 = k * 2.4 + r() * 0.8, arco = 2.6 + r() * 1.6, R = (0.46 + r() * 0.30) * (1 - 0.35 * k / n), y = 0.04 + k / n * 0.46 + r() * 0.04, s0 = r() * 40, f0 = [], f1 = [], f2 = [];
      for (let j = 0; j <= seg; j++) {
        const t = j / seg, th = a0 + (t - 0.5) * arco, ond = 1 + 0.14 * Math.sin(t * 9 + s0), cae = Math.sin(t * Math.PI);
        const [u0, v0] = uvAt(AT.placa, 0.5 + (t - 0.5) * 0.3, 0.04), [u1, v1] = uvAt(AT.placa, 0.5 + (t - 0.5) * 0.7, 0.5), [u2, v2] = uvAt(AT.placa, t, 0.96);
        f0.push(M.v(Math.cos(th) * 0.08, y + 0.02, Math.sin(th) * 0.08, 0, 1, 0, u0, v0, por(col, 0.6)));
        f1.push(M.v(Math.cos(th) * R * 0.6, y + 0.07 + 0.04 * cae, Math.sin(th) * R * 0.6, 0, 1, 0, u1, v1, por(col, 0.85), 0, 0.15));
        f2.push(M.v(Math.cos(th) * R * ond * (0.6 + 0.4 * cae), y + 0.16 + 0.03 * Math.sin(t * 13 + s0), Math.sin(th) * R * ond * (0.6 + 0.4 * cae), Math.cos(th) * 0.3, 1, Math.sin(th) * 0.3, u2, v2, por(col, 1.2), 0, 0.5));
      }
      for (let j = 0; j < seg; j++) { M.cuad(f0[j], f0[j + 1], f1[j + 1], f1[j]); M.cuad(f1[j], f1[j + 1], f2[j + 1], f2[j]); }
    }
    return M;
  },
  /** Tarjetas con dibujo recortado: abanicos, plumas, pasto, algas. */
  tarjeta: (M, { x = 0, y = 0, z = 0, giro = 0, ancho = 0.8, alto = 0.8, cols = 2, filas = 3, celda, col = BLANCO, mece = 0.5, exp = 1.5, inclina = 0, ondula = 0, fluo = 0, nArriba = 0 }) => {
    const cg = Math.cos(giro), sg = Math.sin(giro), vs = [];
    for (let i = 0; i <= filas; i++) {
      const t = i / filas, fila = [];
      for (let j = 0; j <= cols; j++) {
        const s = j / cols - 0.5, lx = s * ancho + Math.sin(t * 5 + giro) * ondula * t, lz = inclina * t * alto + Math.sin(t * 4.2 + s * 3) * ondula * 0.6;
        const [u, v] = uvAt(celda, 0.5 + s * 0.98, t);
        const nx = -sg * (1 - nArriba), nz = cg * (1 - nArriba);
        fila.push(M.v(x + lx * cg - lz * sg, y + t * alto, z + lx * sg + lz * cg, nx, nArriba, nz, u, v, por(col, 0.62 + 0.5 * t), mece * Math.pow(t, exp), fluo * t));
      }
      vs.push(fila);
    }
    for (let i = 0; i < filas; i++) for (let j = 0; j < cols; j++) M.cuad(vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]);
    return M;
  },
  abanico: (r, o = {}) => {
    const M = new Malla(), col = o.col || BLANCO, n = o.n || (2 + (r() < 0.4 ? 1 : 0)), g0 = r() * TAU;
    for (let k = 0; k < n; k++) { const s = k ? 0.55 + r() * 0.3 : 1; PIEZA.tarjeta(M, { x: (r() - 0.5) * 0.3 * k, z: (r() - 0.5) * 0.3 * k, y: -0.03, giro: g0 + (r() - 0.5) * 0.7, ancho: 0.95 * s, alto: 0.9 * s, cols: 2, filas: 3, celda: AT.abanico, col: por(col, 0.9 + r() * 0.25), mece: 0.20, exp: 1.6, inclina: (r() - 0.5) * 0.25, fluo: 0.35 }); }
    return M;
  },
  pluma: (r, o = {}) => {
    const M = new Malla(), col = o.col || BLANCO, g0 = r() * TAU;
    for (let k = 0; k < 3; k++) PIEZA.tarjeta(M, { y: -0.03, giro: g0 + k * 1.05, ancho: 0.62, alto: 1.0 + r() * 0.2, cols: 1, filas: 4, celda: AT.pluma, col: por(col, 0.9 + r() * 0.2), mece: 0.34, exp: 1.4, fluo: 0.3 });
    return M;
  },
  pasto: (r, o = {}) => {
    const M = new Malla(), col = o.col || BLANCO;
    for (let k = 0; k < (o.n || 6); k++) { const a = r() * TAU, d = Math.sqrt(r()) * 0.62; PIEZA.tarjeta(M, { x: Math.cos(a) * d, z: Math.sin(a) * d, y: -0.02, giro: r() * TAU, ancho: 0.6 + r() * 0.3, alto: 0.30 + r() * 0.26, cols: 1, filas: 2, celda: AT.pasto, col: por(col, 0.8 + r() * 0.4), mece: 0.16, exp: 1.4, nArriba: 0.75 }); }
    return M;
  },
  alga: (r, o = {}) => {
    const M = new Malla(), col = o.col || BLANCO;
    for (let k = 0; k < (o.n || 5); k++) { const a = r() * TAU, d = r() * 0.3; PIEZA.tarjeta(M, { x: Math.cos(a) * d, z: Math.sin(a) * d, y: -0.03, giro: r() * TAU, ancho: 0.2 + r() * 0.1, alto: 0.9 + r() * 0.8, cols: 1, filas: 5, celda: AT.alga, col: por(col, 0.8 + r() * 0.4), mece: 0.5, exp: 1.25, ondula: 0.07, nArriba: 0.35 }); }
    return M;
  },
  tubos: (r, o = {}) => {
    const M = new Malla(), col = o.col || BLANCO, n = o.n || 3 + Math.floor(r() * 3), lados = o.lados || 6;
    for (let k = 0; k < n; k++) {
      const a = r() * TAU, d = k ? 0.06 + r() * 0.12 : 0, q = 0.05 + r() * 0.035, h = 0.26 + r() * 0.34, inc = 0.12 + r() * 0.25;
      const bx = Math.cos(a) * d, bz = Math.sin(a) * d, tx = Math.cos(a) * inc * h, tz = Math.sin(a) * inc * h, c = por(col, 0.85 + r() * 0.3), osc = por(col, 0.10);
      tubo(M, [{ x: bx, y: -0.03, z: bz, r: q * 0.75, c: por(c, 0.55) }, { x: bx + tx * 0.6, y: h * 0.6, z: bz + tz * 0.6, r: q * 1.05, c: por(c, 0.9) }, { x: bx + tx, y: h, z: bz + tz, r: q * 0.96, c: por(c, 1.15), f: 1 },
        { x: bx + tx, y: h + 0.001, z: bz + tz, r: q * 0.68, c: por(c, 0.5) }, { x: bx + tx * 0.7, y: h * 0.62, z: bz + tz * 0.7, r: q * 0.5, c: osc }], lados, AT.esponja, 0.5);
    }
    return M;
  },
  barril: (r, o = {}) => {
    const M = new Malla(), col = o.col || BLANCO, lados = 10, h = 0.9, perfil = [[-0.04, 0.27, 0.5], [0.3 * h, 0.42, 0.8], [0.7 * h, 0.45, 1], [h, 0.36, 1.15], [h + 0.001, 0.27, 0.45], [0.36 * h, 0.14, 0.07]], filas = [];
    for (let k = 0; k < perfil.length; k++) {
      const [y, q, kc] = perfil[k], fila = [];
      for (let s = 0; s <= lados; s++) { const th = (s % lados) / lados * TAU, rr = q * (1 + 0.07 * Math.cos(th * 5) + 0.04 * Math.sin(th * 3 + 1)); const [u, v] = uvAt(AT.esponja, s / lados, Math.min(0.98, k / 3)); const dn = k >= 4 ? -1 : 1; fila.push(M.v(Math.cos(th) * rr, y, Math.sin(th) * rr, Math.cos(th) * dn, k === 3 ? 0.6 : 0.1, Math.sin(th) * dn, u, v, por(col, kc))); }
      filas.push(fila);
    }
    for (let k = 0; k < filas.length - 1; k++) for (let s = 0; s < lados; s++) M.cuad(filas[k][s], filas[k][s + 1], filas[k + 1][s + 1], filas[k + 1][s]);
    return M;
  },
  anemona: (r, o = {}) => {
    const M = new Malla(), tip = o.col || PAL.tentaculo[0], cuerpo = lin('#7a4a6a'), crema = lin('#d8d0a8');
    domo(r, { rx: 0.2, ry: 0.11, rz: 0.2, seg: 8, an: 3, celda: AT.liso, amp: 0.05, col: cuerpo }, M);
    const n = o.n || 30;
    for (let k = 0; k < n; k++) {
      const a = r() * TAU, d = Math.sqrt(r()) * 0.17, l = 0.15 + r() * 0.12, ab = 0.3 + d * 3.5;
      const x = Math.cos(a) * d, z = Math.sin(a) * d, y = 0.095 - d * d * 1.2, dx = Math.cos(a) * ab, dz = Math.sin(a) * ab, ll = Math.hypot(dx, 1, dz);
      tubo(M, [{ x, y, z, r: 0.016, c: por(crema, 0.8), m: 0 }, { x: x + dx / ll * l * 0.55, y: y + l * 0.55 / ll, z: z + dz / ll * l * 0.55, r: 0.013, c: crema, m: 0.05 },
        { x: x + dx / ll * l, y: y + l / ll, z: z + dz / ll * l, r: 0.011, c: por(tip, 1.25), m: 0.13, f: 1 }], 3, AT.liso, 1);
    }
    return M;
  },
  roca: (r, o = {}) => domo(r, { rx: o.rx || 0.6, ry: o.ry || 0.36, rz: o.rz || 0.55, seg: o.seg || 10, an: o.an || 5, amp: 0.34, frec: 2.4, roca: 1, col: o.col || BLANCO, bajo: 0.35 }),
  estrella: (r, o = {}) => {
    const M = new Malla(), col = o.col || BLANCO, R = 0.17, pun = [], rid = [], mue = [];
    const [uc, vc] = uvAt(AT.estrella, 0.5, 0.5), c = M.v(0, 0.038, 0, 0, 1, 0, uc, vc, por(col, 1.1));
    for (let k = 0; k < 5; k++) {
      const a = k / 5 * TAU + 0.2, b = a + TAU / 10, l = R * (0.9 + r() * 0.2), cur = (r() - 0.5) * 0.3;
      const P = (ang, d, y, kc) => { const [u, v] = uvAt(AT.estrella, 0.5 + Math.cos(ang) * d / R * 0.45, 0.5 + Math.sin(ang) * d / R * 0.45); return M.v(Math.cos(ang) * d, y, Math.sin(ang) * d, Math.cos(ang) * 0.5, 1, Math.sin(ang) * 0.5, u, v, por(col, kc)); };
      pun.push(P(a + cur, l, 0.008, 0.85)); rid.push(P(a + cur * 0.4, l * 0.5, 0.03, 1.1)); mue.push(P(b, R * 0.27, 0.008, 0.75));
    }
    for (let k = 0; k < 5; k++) { const ant = mue[(k + 4) % 5]; M.tri(c, rid[k], ant); M.tri(c, mue[k], rid[k]); M.tri(rid[k], pun[k], ant); M.tri(rid[k], mue[k], pun[k]); }
    return M;
  },
  almeja: (r, o = {}) => {
    const M = new Malla(), manto = o.col || PAL.manto[0], concha = lin('#c9c2ae'), seg = 8, R = 0.3, bordes = [];
    for (const lado of [-1, 1]) {
      const pie = [], med = [], bor = [];
      for (let j = 0; j <= seg; j++) {
        const t = j / seg, th = (t - 0.5) * 2.3, zig = (j % 2 ? 0.03 : -0.012);
        const ab = 0.34 * lado;                                    // cada valva se abre hacia su lado
        const P = (q, kc, extra = 0) => { const x = Math.sin(th) * R * q * 1.25, yy = Math.cos(th) * R * q + extra, y = yy * Math.cos(ab), z = yy * Math.sin(ab) + lado * 0.02 * q; const [u, v] = uvAt(AT.placa, t, q * 0.95); return M.v(x, y - 0.04, z, 0, Math.sin(ab) * -lado * 0.2 + 0.2, lado, u, v, por(concha, kc)); };
        pie.push(P(0.12, 0.55)); med.push(P(0.62, 0.8)); bor.push(P(1, 1.0, zig));
      }
      for (let j = 0; j < seg; j++) { M.cuad(pie[j], pie[j + 1], med[j + 1], med[j]); M.cuad(med[j], med[j + 1], bor[j + 1], bor[j]); }
      bordes.push(bor);
    }
    // El manto: la joya azul eléctrico entre las dos valvas
    const cen = [];
    for (let j = 0; j <= seg; j++) {
      const t = j / seg, th = (t - 0.5) * 2.3, [u, v] = uvAt(AT.manto, t, 0.5);
      cen.push(M.v(Math.sin(th) * R * 1.02, Math.cos(th) * R * 0.74 - 0.04 + (j % 2 ? 0.012 : 0), 0, 0, 1, 0, u, v, por(manto, 0.9), 0.012, 1));
    }
    for (let j = 0; j < seg; j++) for (const [b, k] of [[bordes[0], 0.05], [bordes[1], 0.95]]) {
      const P = i => { const o2 = i * 3; const [u, v] = uvAt(AT.manto, i / seg, k); return M.v(M.p[b[i] * 3], M.p[b[i] * 3 + 1] - 0.012, M.p[b[i] * 3 + 2], 0, 1, 0, u, v, por(manto, 1.25), 0.006, 1); };
      const a1 = P(j), a2 = P(j + 1); M.cuad(a1, a2, cen[j + 1], cen[j]);
    }
    return M;
  },
};

/** Macizo de arrecife: una mole de roca viva con su jardín encima (corales, abanicos, esponjas) ya colocado.
 *  Devuelve dos mallas del mismo macizo: `alta` (de cerca) y `baja` (de lejos, entre la bruma del agua). */
function macizo(r, forma) {
  const moles = forma === 'pinaculo'
    ? [[0, 0.2, 0, 1.45, 2.3, 1.35], [0.3, 2.0, 0.1, 1.05, 1.6, 1.0], [-0.15, 3.3, 0, 0.72, 1.05, 0.7], [1.25, 0.1, -0.6, 0.95, 1.2, 0.9], [-1.1, 0, 0.7, 0.8, 0.9, 0.85]]
    : forma === 'cornisa'
      ? [[0, 0, 0, 2.3, 1.25, 1.5], [1.7, 0.1, 0.5, 1.4, 1.0, 1.2], [-1.8, 0, -0.3, 1.5, 0.9, 1.1], [0.4, 0.95, -0.1, 1.5, 0.7, 1.0], [-0.9, 0.3, 1.0, 0.9, 0.7, 0.8]]
      : [[0, 0, 0, 1.55, 1.25, 1.45], [1.1, 0, 0.5, 1.0, 0.9, 1.0], [-0.95, 0, -0.75, 1.1, 0.95, 0.9], [0.15, 0.85, -0.15, 0.82, 0.7, 0.8]];
  const sem = Math.floor(r() * 1e6), grises = moles.map(() => { const k = 0.8 + r() * 0.35; return [k, k * 0.97, k * 0.92]; });
  // Jardín: piezas sobre la superficie, las de arriba mirando al cielo y las de los costados hacia fuera
  const q = new THREE.Quaternion(), arriba = new THREE.Vector3(0, 1, 0), nrm = new THREE.Vector3(), pos = new THREE.Vector3(), esc = new THREE.Vector3(), qg = new THREE.Quaternion();
  const n = forma === 'pinaculo' ? 34 : forma === 'cornisa' ? 32 : 24, lista = [];
  for (let k = 0; k < n; k++) {
    const mi = Math.floor(r() * moles.length), [x, y, z, rx, ry, rz] = moles[mi];
    const phi = 0.08 + r() * 1.45, th = r() * TAU;
    const dx = Math.sin(phi) * Math.cos(th), dy = Math.cos(phi), dz = Math.sin(phi) * Math.sin(th);
    pos.set(x + dx * rx * 0.97, y + dy * ry * 0.97, z + dz * rz * 0.97);
    if (pos.y < 0.15) continue;
    let dentro = false;
    for (let j = 0; j < moles.length; j++) if (j !== mi) { const o = moles[j]; if (((pos.x - o[0]) / o[3]) ** 2 + ((pos.y - o[1]) / o[4]) ** 2 + ((pos.z - o[2]) / o[5]) ** 2 < 0.86) { dentro = true; break; } }
    if (dentro) continue;
    nrm.set(dx / rx, dy / ry, dz / rz).normalize();
    const costado = nrm.y < 0.62;
    let tipo; const dir = nrm.clone();
    if (costado) {
      tipo = elige(r, ['abanico', 'abanico', 'abanico', 'lechuga', 'lechuga', 'tubos', 'tubos', 'pluma', 'monticulo', 'coliflor']);
      if (tipo === 'lechuga' || tipo === 'pluma') dir.set(nrm.x * 0.35, 1, nrm.z * 0.35).normalize(); else dir.set(nrm.x, nrm.y + 0.55, nrm.z).normalize();
    } else tipo = elige(r, ['cerebro', 'monticulo', 'coliflor', 'coliflor', 'ciervo', nrm.y > 0.9 ? 'mesa' : 'coliflor', 'tubos', 'abanico', 'pluma', 'alce', 'anemona']);
    const tinte = elige(r, PAL[tipo === 'anemona' ? 'tentaculo' : tipo]);
    const s = { cerebro: 0.55 + r() * 0.7, monticulo: 0.5 + r() * 0.5, coliflor: 0.7 + r() * 0.7, ciervo: 0.6 + r() * 0.5, mesa: 0.45 + r() * 0.4, tubos: 0.8 + r() * 0.7, abanico: 0.7 + r() * 0.9, pluma: 0.6 + r() * 0.5, alce: 0.55 + r() * 0.4, lechuga: 0.6 + r() * 0.5, anemona: 0.8 + r() * 0.4 }[tipo];
    q.setFromUnitVectors(arriba, dir); qg.setFromAxisAngle(arriba, r() * TAU); q.multiply(qg);
    esc.setScalar(s);
    lista.push({ tipo, tinte, m: new THREE.Matrix4().compose(pos, q, esc), sem: Math.floor(r() * 1e6) });
  }
  const ALTA = {
    cerebro: a => PIEZA.cerebro(a, { seg: 7, an: 3 }), monticulo: a => PIEZA.monticulo(a, { n: 3 }), coliflor: a => PIEZA.coliflor(a, { seg: 8, an: 3 }), ciervo: a => PIEZA.ciervo(a, { n: 4, nivel: 1 }),
    mesa: a => PIEZA.mesa(a, { pisos: 1, seg: 9 }), tubos: a => PIEZA.tubos(a, { n: 3, lados: 6 }), abanico: a => PIEZA.abanico(a, { n: 1 }), alce: a => PIEZA.alce(a, { n: 5 }), lechuga: a => PIEZA.lechuga(a, { n: 4 }),
    anemona: (a, c) => PIEZA.anemona(a, { n: 16, col: c.tinte }), pluma: a => PIEZA.pluma(a),
  };
  const bulto = (a, celda, rx, ry, amp, frec) => domo(a, { rx, ry, rz: rx, seg: 4, an: 2, celda, amp, frec });
  const BAJA = {
    cerebro: a => bulto(a, AT.cerebro, 0.45, 0.36, 0.07, 1.6), monticulo: a => bulto(a, AT.poros, 0.50, 0.42, 0.12, 2.2), coliflor: a => bulto(a, AT.coliflor, 0.30, 0.24, 0.26, 6.5),
    ciervo: a => bulto(a, AT.rama, 0.34, 0.40, 0.3, 5), alce: a => bulto(a, AT.rama, 0.55, 0.30, 0.3, 4), lechuga: a => bulto(a, AT.placa, 0.45, 0.50, 0.25, 4), anemona: a => bulto(a, AT.liso, 0.22, 0.16, 0.1, 3),
    mesa: a => domo(a, { rx: 0.72, ry: 0.07, rz: 0.72, seg: 7, an: 1, celda: AT.mesa, amp: 0.1, bajo: 0.9 }, new Malla(), 0, 0.26, 0), tubos: a => PIEZA.tubos(a, { n: 1, lados: 3 }),
    abanico: a => PIEZA.abanico(a, { n: 1 }), pluma: a => PIEZA.pluma(a),
  };
  const arma = baja => {
    const M = new Malla(), rr = azarDe(sem);
    moles.forEach(([x, y, z, rx, ry, rz], i) => domo(rr, { rx, ry, rz, seg: baja ? 7 : 12, an: baja ? 3 : 6, amp: 0.26, frec: 1.9, roca: 1, col: grises[i], bajo: 0.42 }, M, x, y, z));
    for (const c of lista) M.une((baja ? BAJA : ALTA)[c.tipo](azarDe(c.sem), c), c.m, c.tipo === 'anemona' && !baja ? BLANCO : c.tinte);
    return M;
  };
  return { alta: arma(false), baja: arma(true) };
}

// ── Material del arrecife: luz submarina propia (se apaga y se azula al bajar), cáusticas y vaivén ──────────
function materialArrecife(atlas, uRadio) {
  return new THREE.ShaderMaterial({
    uniforms: { tAtlas: { value: atlas }, uRadio, ...AGUA, ...THREE.UniformsLib.fog },
    fog: true, side: THREE.DoubleSide,
    vertexShader: /* glsl */`
      attribute vec3 tinte, aux, iCol;
      uniform float uT, uRadio;
      varying vec3 vW, vN, vCol, vAux, vObj; varying vec2 vUv;
      #include <fog_pars_vertex>
      void main(){
        vec3 origen = instanceMatrix[3].xyz;
        float ap = 1.0 - smoothstep(uRadio * 0.80, uRadio * 0.98, distance(cameraPosition.xz, origen.xz));   // nace al acercarse
        vec4 w = instanceMatrix * vec4(position * ap, 1.0);
        float esc = length(instanceMatrix[0].xyz);
        // La corriente mece lo blando (abanicos, plumas, pastos, tentáculos)
        float fase = uT * 1.1 + origen.x * 0.31 + origen.z * 0.27, m = aux.x * esc;
        w.x += (sin(fase + w.y * 0.9) + 0.35 * sin(fase * 2.3 + w.x * 1.7)) * m;
        w.z += cos(fase * 0.83 + w.y * 0.7) * 0.7 * m;
        w.y -= smoothstep(-0.15, -1.2, origen.y) * distance(cameraPosition, origen) * 0.004;                 // como el terreno
        vW = w.xyz; vN = normalize(mat3(instanceMatrix) * normal); vCol = tinte * iCol; vAux = aux; vUv = uv;
        vObj = position * esc + origen * 0.37;
        vec4 mvPosition = viewMatrix * w;
        gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      precision highp float;
      uniform sampler2D tAtlas;
      varying vec3 vW, vN, vCol, vAux, vObj; varying vec2 vUv;
      #include <common>
      #include <fog_pars_fragment>
      ${GLSL_AGUA}
      float h31(vec3 p){ p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
      float vn3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
        return mix(mix(mix(h31(i), h31(i + vec3(1,0,0)), f.x), mix(h31(i + vec3(0,1,0)), h31(i + vec3(1,1,0)), f.x), f.y),
                   mix(mix(h31(i + vec3(0,0,1)), h31(i + vec3(1,0,1)), f.x), mix(h31(i + vec3(0,1,1)), h31(i + vec3(1,1,1)), f.x), f.y), f.z); }
      void main(){
        vec3 N = normalize(vN), V = normalize(cameraPosition - vW), alb;
        float blando = step(0.0004, vAux.x), alt;
        float lejos = smoothstep(3.0, 14.0, distance(cameraPosition, vW));
        float grano = mix(vn3(vObj * 46.0) * 0.6 + vn3(vObj * 150.0) * 0.4, 0.5, lejos);          // el detalle fino sólo de cerca
        if (vAux.z > 0.5) {
          // Roca viva: caliza vieja cubierta de costras (alga coralina rosada, césped de algas, esponjas ocres)
          vec3 q = vObj;
          float g1 = vn3(q * 2.3), g2 = vn3(q * 9.0), g3 = vn3(q * 24.0);
          alb = mix(vec3(0.25, 0.21, 0.15), vec3(0.52, 0.44, 0.31), g1) * (0.62 + 0.76 * g2);
          float rosa = smoothstep(0.52, 0.74, vn3(q * 1.6 + 7.0) + (g2 - 0.5) * 0.35);
          alb = mix(alb, vec3(0.60, 0.36, 0.42) * (0.7 + 0.6 * g2), rosa * 0.7);
          float cesped = smoothstep(0.48, 0.74, vn3(q * 2.2 + 19.0) + (g3 - 0.5) * 0.35) * max(N.y, 0.0);
          alb = mix(alb, vec3(0.34, 0.39, 0.21) * (0.6 + 0.8 * g3), cesped * 0.6);
          float esponja = smoothstep(0.73, 0.80, vn3(q * 3.6 + 41.0) + (g3 - 0.5) * 0.15);
          alb = mix(alb, vec3(0.82, 0.43, 0.12), esponja * 0.85);
          alb *= vCol * (0.85 + 0.3 * grano);
          alt = (g1 * 0.5 + g2 * 0.35 + g3 * 0.15) * 0.05 + grano * 0.006;
        } else {
          vec4 t = texture2D(tAtlas, vUv);
          if (t.a < 0.42) discard;
          alb = t.rgb * vCol * mix(1.9, 1.45, blando) * (0.78 + 0.44 * grano);
          alb = mix(vec3(dot(alb, vec3(0.3, 0.5, 0.2))), alb, 1.18);
          alt = (t.r * 0.014 + grano * 0.005) * (1.0 - blando);
        }
        if (dot(N, V) < 0.0) N = -N;
        { // Relieve: surcos del coral cerebro, verrugas, poros y costras, a partir de su propia altura
          vec3 dpx = dFdx(vW), dpy = dFdy(vW); float hx = dFdx(alt), hy = dFdy(alt);
          vec3 r1 = cross(dpy, N), r2 = cross(N, dpx); float det = dot(dpx, r1);
          N = normalize(abs(det) * N - sign(det) * (hx * r1 + hy * r2));
        }
        float prof = max(-vW.y, 0.0), ndl = dot(N, uLuzDir);
        // Bajo el agua la luz llega muy difusa: media sombra suave; lo blando (abanicos, pastos) se deja atravesar
        float dif = mix(pow(max(ndl * 0.5 + 0.5, 0.0), 1.6), 0.50 + 0.50 * abs(ndl), blando);
        float c = causticas(vW) * smoothstep(0.0, 0.75, N.y);
        vec3 luz = uLuzCol * dif * (0.60 + 1.7 * c) * atenua(prof) + uAmbCol * atenua(prof * 0.6) * (0.60 + 0.40 * N.y)
          + uLuzCol * atenua(prof) * 0.15 * max(-N.y, 0.0);                  // la arena clara devuelve luz hacia arriba
        vec3 col = alb * luz;
        col += alb * vAux.y * uNocheA * vec3(0.20, 1.0, 0.70) * 0.12;        // de noche los pólipos fluorescen apenas
        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  });
}

// ── El jardín: celdas de 16 m sembradas con azar fijo; sólo se dibujan las que rodean a la cámara ───────────
const CEL = 16, DESF = 4096;
function creaJardin(mundo) {
  const cal = mundo.calidad.nombre;
  const RADIO = { alta: 52, media: 46, baja: 38 }[cal] || 46;
  const DENS = { alta: 0.30, media: 0.24, baja: 0.16 }[cal] || 0.24;
  const kCap = { alta: 1, media: 0.75, baja: 0.5 }[cal] || 0.75;
  const uRadio = { value: RADIO };
  const mat = materialArrecife(atlasArrecife(cal === 'baja' ? 1 : 2), uRadio);
  const r0 = azarDe(20261228);
  const MOLE = { macizo: [2.4, 2.1], macizo2: [2.4, 2.1], pinaculo: [2.2, 4.7], cornisa: [3.1, 2.3] };       // radio y alto (con su jardín) a escala 1
  const CERCA = { alta: 19, media: 15, baja: 11 }[cal] || 15;                                               // hasta dónde se dibuja el macizo detallado
  // Variantes: cada una es una sola llamada de dibujo, repetida por instancias
  const V = {
    cerebro: [PIEZA.cerebro(r0), 420], monticulo: [PIEZA.monticulo(r0, { n: 4 }), 420], coliflor: [PIEZA.coliflor(r0), 520],
    ciervo: [PIEZA.ciervo(r0), 80], alce: [PIEZA.alce(r0), 220], mesa: [PIEZA.mesa(r0, { pisos: 1 }), 360], mesa2: [PIEZA.mesa(r0, { pisos: 2 }), 200],
    lechuga: [PIEZA.lechuga(r0), 260], abanico: [PIEZA.abanico(r0, { n: 3 }), 520], pluma: [PIEZA.pluma(r0), 360], tubos: [PIEZA.tubos(r0, { n: 5 }), 360],
    barril: [PIEZA.barril(r0), 140], anemona: [PIEZA.anemona(r0), 90], roca: [PIEZA.roca(r0), 420], estrella: [PIEZA.estrella(r0), 220],
    pasto: [PIEZA.pasto(r0), 2600], alga: [PIEZA.alga(r0), 360], almeja: [PIEZA.almeja(r0), 90],
  };
  // Los macizos llevan dos mallas: la detallada para los pocos que están cerca y la ligera para el resto
  for (const [nombre, forma] of [['macizo', 'mole'], ['macizo2', 'mole'], ['pinaculo', 'pinaculo'], ['cornisa', 'cornisa']]) { const m = macizo(r0, forma); V[nombre] = [m.alta, cal === 'alta' ? 6 : 4]; V[nombre + '_l'] = [m.baja, 44]; }
  const grupo = new THREE.Group(); grupo.name = 'Arrecife';
  const mallas = {};
  let tris = 0;
  for (const [nombre, [M, cap0]] of Object.entries(V)) {
    const cap = Math.ceil(cap0 * (nombre in MOLE ? 1 : kCap)), g = M.geo();
    g.setAttribute('tinte', g.getAttribute('color')); g.deleteAttribute('color');
    g.setAttribute('iCol', new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3));
    const im = new THREE.InstancedMesh(g, mat, cap);
    im.count = 0; im.frustumCulled = false; im.name = 'arrecife:' + nombre;
    im.userData.tris = g.index.count / 3; tris += im.userData.tris;
    mallas[nombre] = im; grupo.add(im);
  }
  mundo.escena.add(grupo);

  // Qué crece dónde: [tipo, peso]. La laguna es jardín somero; el borde, pared con macizos, platos y abanicos grandes
  const LAGUNA = [['cerebro', 10], ['monticulo', 10], ['coliflor', 15], ['ciervo', 9], ['alce', 5], ['mesa', 7], ['mesa2', 2], ['lechuga', 3], ['abanico', 9], ['pluma', 6], ['tubos', 5], ['barril', 1], ['anemona', 1.6], ['roca', 8], ['alga', 3], ['almeja', 1.2], ['macizo', 1.7], ['macizo2', 1.7], ['cornisa', 1.0]];
  const PARED = [['cerebro', 4], ['monticulo', 6], ['coliflor', 5], ['mesa', 9], ['mesa2', 5], ['lechuga', 8], ['abanico', 15], ['pluma', 6], ['tubos', 6], ['barril', 5], ['roca', 7], ['anemona', 1], ['macizo', 0.8], ['macizo2', 0.8], ['pinaculo', 1.4], ['cornisa', 1.1]];
  const suma = t => t.reduce((s, x) => s + x[1], 0), sL = suma(LAGUNA), sP = suma(PARED);
  const saca = (r, tabla, total) => { let x = r() * total; for (const [t, p] of tabla) { x -= p; if (x <= 0) return t; } return tabla[0][0]; };
  const ESC = { cerebro: [0.6, 1.8], monticulo: [0.7, 1.8], coliflor: [0.7, 1.5], ciervo: [0.8, 1.7], alce: [0.8, 1.6], mesa: [0.7, 1.9], mesa2: [0.8, 1.7], lechuga: [0.7, 1.5], abanico: [0.7, 1.6], pluma: [0.7, 1.4], tubos: [0.8, 1.7], barril: [0.6, 1.4], anemona: [0.8, 1.4], roca: [0.5, 2.2], estrella: [0.8, 1.5], pasto: [0.8, 1.35], alga: [0.7, 1.3], almeja: [0.7, 1.5], macizo: [0.7, 1.5], macizo2: [0.7, 1.5], pinaculo: [0.8, 1.6], cornisa: [0.8, 1.5] };
  const palDe = t => PAL[{ mesa2: 'mesa', anemona: 'tentaculo', almeja: 'manto' }[t] || t];

  const celdas = new Map();
  const m4 = new THREE.Matrix4(), pos = new THREE.Vector3(), q = new THREE.Quaternion(), qg = new THREE.Quaternion(), esc = new THREE.Vector3(), arriba = new THREE.Vector3(0, 1, 0), nrm = new THREE.Vector3();
  function celda(ci, cj) {
    const clave = ci * 8192 + cj;
    let c = celdas.get(clave);
    if (c) return c;
    c = { tipos: {}, bancos: [], burbuja: null, moles: [], n: 0, e: ci * CEL - DESF + CEL / 2, nn: cj * CEL - DESF + CEL / 2 };
    celdas.set(clave, c);
    const e0 = ci * CEL - DESF, n0 = cj * CEL - DESF;
    // ¿hay agua de arrecife en la celda?
    let hmin = 1e9, hmax = -1e9;
    for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1], [0.5, 0.5]]) { const h = altura(e0 + a * CEL, n0 + b * CEL); if (h < hmin) hmin = h; if (h > hmax) hmax = h; }
    if (hmin > -1.2 || hmax < -36) return c;
    const r = azarDe(Math.imul(ci, 73856093) ^ Math.imul(cj, 19349663) ^ 0x5bd1e995);
    const tmp = {};
    const pon = (tipo, e, n, h, s, inclina, col) => {
      const dx = (altura(e + 1, n) - altura(e - 1, n)) / 2, dn = (altura(e, n + 1) - altura(e, n - 1)) / 2;
      nrm.set(-dx * inclina, 1, dn * inclina).normalize();
      q.setFromUnitVectors(arriba, nrm); qg.setFromAxisAngle(arriba, r() * TAU); q.multiply(qg);
      pos.set(e, h - 0.03 * s, -n); esc.setScalar(s);
      m4.compose(pos, q, esc);
      const t = tmp[tipo] || (tmp[tipo] = { m: [], c: [] });
      for (let k = 0; k < 16; k++) t.m.push(m4.elements[k]);
      const k = 0.85 + r() * 0.3; t.c.push(col[0] * k, col[1] * k, col[2] * k);
      c.n++;
    };
    const N = Math.round(CEL * CEL * DENS);
    let mejor = 0, corales = 0;
    for (let k = 0; k < N; k++) {
      const e = e0 + r() * CEL, n = n0 + r() * CEL, u = r(), h = altura(e, n);
      if (h > -1.25) continue;
      const d = campo(e, n, h), prof = -h, pared = prof > 6.5;
      if (u > d * (pared ? 0.62 : 0.9)) continue;
      let tipo = pared ? saca(r, PARED, sP) : saca(r, LAGUNA, sL);
      if (tipo === 'alce' && prof > 4.5) tipo = 'mesa';
      if (tipo === 'alga' && prof > 5) tipo = 'pluma';
      let s = entre(r, ESC[tipo][0], ESC[tipo][1]) * (0.75 + 0.35 * d) * (pared ? 1.3 : 1);
      const mole = MOLE[tipo];
      if (mole) {
        if (d < 0.5) tipo = 'roca', s = entre(r, 0.8, 2.0);
        else {
          if (pared) s *= 1.25;
          const tope = (prof - 1.75) / mole[1];                  // la cima queda siempre bajo el agua, lejos de la superficie
          if (tope < 0.55) tipo = 'roca', s = Math.min(1.6, s);
          else { s = Math.min(s, tope); c.moles.push({ x: e, z: -n, y0: h, R: mole[0] * s, H: mole[1] * s }); }
        }
      } else if (tipo === 'mesa' || tipo === 'mesa2' || tipo === 'barril' || tipo === 'pluma' || tipo === 'alga') s = Math.min(s, (prof - 0.7) / 1.3);
      else s = Math.min(s, (prof - 0.5) / 0.75);
      if (s < 0.35) continue;
      const blando = tipo === 'abanico' || tipo === 'pluma' || tipo === 'alga';
      pon(tipo, e, n, h, s, mole ? 0.35 : blando ? 0.25 : 0.85, mole || tipo === 'roca' ? BLANCO : elige(r, palDe(tipo)));
      corales++;
      if (d > mejor && !mole) { mejor = d; c.burbuja = new THREE.Vector3(e, h + 0.2, -n); }
      // Vida menuda pegada a su coral
      if ((tipo === 'ciervo' || tipo === 'coliflor' || tipo === 'mesa') && r() < 0.30) c.bancos.push({ esp: 'cromis', modo: 'nube', x: e, y: h + 0.55 * s, z: -n, n: 7 + Math.floor(r() * 10), radio: 0.5 + 0.3 * s, alto: 0.7 });
      if (tipo === 'anemona') c.bancos.push({ esp: 'payaso', modo: 'nube', x: e, y: h + 0.22 * s, z: -n, n: 2 + Math.floor(r() * 2), radio: 0.22, alto: 0.22 });
      if (mole && pared && r() < 0.6) c.bancos.push({ esp: 'anthias', modo: 'nube', x: e, y: h + mole[1] * s * 0.8, z: -n, n: 16 + Math.floor(r() * 22), radio: mole[0] * s * 0.8, alto: 1.6 });
    }
    // Praderas de pasto marino y estrellas sobre la arena
    const NP = Math.round(CEL * CEL * DENS * 1.5);
    for (let k = 0; k < NP; k++) {
      const e = e0 + r() * CEL, n = n0 + r() * CEL, u = r(), h = altura(e, n);
      if (h > -1.3 || h < -6) continue;
      const d = campo(e, n, h), pr = pradera(e, n, h, d);
      if (u < pr * 0.95) pon('pasto', e, n, h, entre(r, 0.8, 1.35), 0.9, elige(r, PAL.pasto));
      else if (u > 0.985 && d > 0.03 && d < 0.6) pon('estrella', e, n, h + 0.035, entre(r, 0.8, 1.5), 1, elige(r, PAL.estrella));
    }
    for (const [t, v] of Object.entries(tmp)) c.tipos[t] = { m: new Float32Array(v.m), c: new Float32Array(v.c), n: v.c.length / 3 };
    // Peces del parche: según cuánto coral hay
    if (corales >= 8) {
      const hC = altura(c.e, c.nn), prof = -hC, y = a => Math.min(-0.9, hC + a);
      if (prof > 1.8) {
        if (r() < 0.55) c.bancos.push({ esp: 'sargento', modo: 'nube', x: c.e + entre(r, -5, 5), y: y(1.3), z: -c.nn + entre(r, -5, 5), n: 6 + Math.floor(r() * 9), radio: 2.2, alto: 1.0 });
        if (r() < 0.34) c.bancos.push({ esp: 'mariposa', modo: 'ronda', x: c.e, y: y(0.8), z: -c.nn, n: 2, radio: entre(r, 2.5, 5), vel: 0.35 });
        if (r() < 0.24) c.bancos.push({ esp: 'loro', modo: 'ronda', x: c.e, y: y(0.9), z: -c.nn, n: 1 + Math.floor(r() * 2), radio: entre(r, 5, 9), vel: 0.5 });
        if (r() < 0.20) c.bancos.push({ esp: 'angel', modo: 'ronda', x: c.e, y: y(1.0), z: -c.nn, n: 1 + Math.floor(r() * 2), radio: entre(r, 3, 6), vel: 0.32 });
        if (r() < 0.14) c.bancos.push({ esp: 'idolo', modo: 'ronda', x: c.e, y: y(1.0), z: -c.nn, n: 2 + Math.floor(r() * 2), radio: entre(r, 3, 6), vel: 0.4 });
        if (r() < 0.30) c.bancos.push({ esp: 'cirujano', modo: 'banco', x: c.e, y: y(1.1), z: -c.nn, n: 4 + Math.floor(r() * 7), radio: entre(r, 4, 7), vel: 0.55, ancho: 1.0 });
        if (prof > 6 && r() < 0.22) c.bancos.push({ esp: 'roncador', modo: 'nube', x: c.e, y: y(2.0), z: -c.nn, n: 14 + Math.floor(r() * 16), radio: 2.6, alto: 1.4 });
      }
    }
    return c;
  }

  /** Piso para el nadador: los macizos no se atraviesan, se pasa por encima. */
  function piso(x, z, y, h) {
    if (h > -2.2) return undefined;
    const ci = Math.floor((x + DESF) / CEL), cj = Math.floor((-z + DESF) / CEL);
    let alto = h;
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
      const c = celdas.get((ci + a) * 8192 + cj + b);
      if (!c) continue;
      for (const m of c.moles) { const d2 = ((x - m.x) ** 2 + (z - m.z) ** 2) / (m.R * m.R); if (d2 < 1) { const t = m.y0 + m.H * Math.pow(1 - d2, 0.6); if (t > alto) alto = t; } }
    }
    return alto > h ? alto : undefined;
  }

  const ult = { x: 1e9, z: 1e9, activo: false }, cerca = [];
  /** Vuelve a repartir las instancias alrededor de la cámara. Devuelve las celdas activas (para peces y burbujas). */
  function refresca(cam, forzar) {
    const activo = cam.y < 30;
    if (!activo) { if (ult.activo) { grupo.visible = false; ult.activo = false; } return null; }
    if (!forzar && ult.activo && Math.hypot(cam.x - ult.x, cam.z - ult.z) < 5) return null;
    ult.x = cam.x; ult.z = cam.z; ult.activo = true; grupo.visible = true;
    const e = cam.x, n = -cam.z, alc = RADIO + CEL * 0.71;
    cerca.length = 0;
    for (let ci = Math.floor((e - alc + DESF) / CEL); ci <= Math.floor((e + alc + DESF) / CEL); ci++) for (let cj = Math.floor((n - alc + DESF) / CEL); cj <= Math.floor((n + alc + DESF) / CEL); cj++) {
      const c = celda(ci, cj);
      if (!c.n && !c.bancos.length) continue;
      const d = Math.hypot(c.e - e, c.nn - n);
      if (d < alc) { c.d = d; cerca.push(c); }
    }
    cerca.sort((a, b) => a.d - b.d);
    const cuenta = {};
    for (const k in mallas) cuenta[k] = 0;
    for (const c of cerca) for (const t in c.tipos) {
      const dat = c.tipos[t];
      if (t in MOLE) {                                    // macizos: uno por uno, detallado o ligero según su distancia
        for (let i = 0; i < dat.n; i++) {
          const lejos = Math.hypot(dat.m[i * 16 + 12] - cam.x, dat.m[i * 16 + 14] - cam.z) > CERCA;
          let nom = lejos ? t + '_l' : t;
          if (cuenta[nom] >= mallas[nom].instanceMatrix.count) { nom = t + '_l'; if (cuenta[nom] >= mallas[nom].instanceMatrix.count) continue; }
          const im = mallas[nom], o = cuenta[nom]++;
          im.instanceMatrix.array.set(dat.m.subarray(i * 16, i * 16 + 16), o * 16);
          im.geometry.attributes.iCol.array.set(dat.c.subarray(i * 3, i * 3 + 3), o * 3);
        }
        continue;
      }
      const im = mallas[t], libre = im.instanceMatrix.count - cuenta[t], k = Math.min(dat.n, libre);
      if (k <= 0) continue;
      im.instanceMatrix.array.set(k === dat.n ? dat.m : dat.m.subarray(0, k * 16), cuenta[t] * 16);
      im.geometry.attributes.iCol.array.set(k === dat.n ? dat.c : dat.c.subarray(0, k * 3), cuenta[t] * 3);
      cuenta[t] += k;
    }
    for (const k in mallas) { const im = mallas[k]; im.count = cuenta[k]; im.visible = cuenta[k] > 0; im.instanceMatrix.needsUpdate = true; im.geometry.attributes.iCol.needsUpdate = true; }
    // Si la memoria de celdas crece mucho, se olvidan las lejanas
    if (celdas.size > 2600) for (const [k, c] of celdas) if (Math.hypot(c.e - e, c.nn - n) > 400) celdas.delete(k);
    return cerca;
  }
  return { refresca, piso, mallas, grupo, RADIO, tris };
}

// ── Peces ───────────────────────────────────────────────────────────────────────────────────
// Cada especie se dibuja de perfil en un lienzo (cuerpo, aletas, ojo, librea) y su malla es ese mismo perfil
// con volumen: el cuerpo es un huso de sección elíptica y las aletas van en el plano medio, recortadas por el dibujo.
// U = píxeles por «largo de pez»; H = media altura del cuerpo; xp = dónde empieza la cola (todo en largos de pez).
const ESP = {
  jurel: { c: 0, U: 450, H: 0.150, ped: 0.016, xp: -0.33, adel: 0.60, red: 0.80, W: 0.36, col: ['#4f6f80', '#c4d2d8', '#f2f5f3'], cola: { alto: 0.18, muesca: 0.13, col: '#59675f' }, dorsal: { t0: 0.40, t1: 0.96, alto: 0.075, forma: 0.38, col: '#55707c' }, anal: { t0: 0.52, t1: 0.96, alto: 0.065, forma: 0.38, col: '#d6d9c6' },
    largo: [0.42, 0.62], plata: 1.0, aleteo: 7, huye: 2.8, cap: 1300, pinta(a) { a.linea('rgba(120,140,150,0.7)'); a.mancha(0.275, 0.035, 0.017, '#1c2428'); a.brillo(); } },
  pargo: { c: 1, U: 450, H: 0.160, ped: 0.020, xp: -0.32, adel: 0.58, red: 0.78, W: 0.40, col: ['#b07d26', '#ecc54c', '#f7ecc6'], cola: { alto: 0.15, muesca: 0.08, col: '#e0b02c' }, dorsal: { t0: 0.30, t1: 0.94, alto: 0.075, forma: 0.6, col: '#d6a62c', espinas: 1 }, anal: { t0: 0.60, t1: 0.94, alto: 0.06, forma: 0.6, col: '#e6c24a' },
    largo: [0.34, 0.52], plata: 0.45, aleteo: 6.5, huye: 2.4, cap: 330, pinta(a) { for (let y = -0.10; y < 0.12; y += 0.034) a.raya(y, 0.007, 'rgba(190,120,30,0.5)'); a.velo(0.5, 0.2, 'rgba(225,120,110,0.35)'); a.brillo(); } },
  sargento: { c: 2, U: 400, H: 0.215, ped: 0.028, xp: -0.30, adel: 0.55, red: 0.70, W: 0.30, col: ['#c7c03a', '#dfe6dc', '#f1f3ef'], cola: { alto: 0.17, muesca: 0.09, col: '#6f7a7a' }, dorsal: { t0: 0.25, t1: 0.92, alto: 0.08, forma: 0.7, col: '#8a8f60', espinas: 1 }, anal: { t0: 0.6, t1: 0.92, alto: 0.08, forma: 0.7, col: '#7a8080' },
    largo: [0.13, 0.18], plata: 0.5, aleteo: 10, huye: 1.8, cap: 300, pinta(a) { for (const x of [0.24, 0.12, 0.0, -0.12, -0.23]) a.barra(x, 0.034, '#1a1d1f'); } },
  cirujano: { c: 3, U: 350, H: 0.255, ped: 0.028, xp: -0.30, adel: 0.50, red: 0.62, W: 0.24, col: ['#e6b60e', '#f6d41c', '#f9e14c'], cola: { alto: 0.17, muesca: 0.03, col: '#f2cc18' }, dorsal: { t0: 0.24, t1: 0.95, alto: 0.15, forma: 0.75, col: '#f0c814' }, anal: { t0: 0.45, t1: 0.95, alto: 0.14, forma: 0.75, col: '#f0c814' },
    largo: [0.15, 0.20], plata: 0.2, aleteo: 9, huye: 1.8, cap: 220, pinta(a) { a.mancha(-0.275, 0.0, 0.012, '#fffbe8'); a.velo(0.3, 0.3, 'rgba(255,240,150,0.3)'); } },
  loro: { c: 4, U: 450, H: 0.165, ped: 0.034, xp: -0.31, adel: 0.50, red: 0.62, W: 0.46, col: ['#1c8a86', '#36b7a6', '#84d8b2'], cola: { alto: 0.15, muesca: 0.05, col: '#2aa7a0', borde: '#e88aa8' }, dorsal: { t0: 0.22, t1: 0.94, alto: 0.05, forma: 0.35, col: '#3a8fc0', borde: '#e88aa8' }, anal: { t0: 0.58, t1: 0.94, alto: 0.045, forma: 0.4, col: '#3a8fc0' },
    largo: [0.40, 0.62], plata: 0.25, aleteo: 5, huye: 2.2, cap: 40, pinta(a) { a.escamas('rgba(232,120,160,0.55)'); a.velo(0.42, 0.14, 'rgba(240,150,120,0.55)'); a.pico(); } },
  angel: { c: 5, U: 340, H: 0.285, ped: 0.034, xp: -0.28, adel: 0.50, red: 0.60, W: 0.22, col: ['#131d47', '#1b2c68', '#22387a'], cola: { alto: 0.16, muesca: 0.0, col: '#f2a21e' }, dorsal: { t0: 0.22, t1: 0.97, alto: 0.15, forma: 1.5, col: '#182660', borde: '#3d8cf0' }, anal: { t0: 0.45, t1: 0.97, alto: 0.15, forma: 1.5, col: '#182660', borde: '#3d8cf0' },
    largo: [0.22, 0.32], plata: 0.15, aleteo: 6, huye: 2.0, cap: 40, pinta(a) { a.velo(0.5, 0.17, 'rgba(110,100,70,0.75)'); a.barra(0.165, 0.030, '#f4f4ee'); a.escamas('rgba(70,120,220,0.30)'); a.pectoral = '#f2a21e'; } },
  idolo: { c: 6, U: 330, H: 0.30, ped: 0.028, xp: -0.28, adel: 0.44, red: 0.58, W: 0.20, col: ['#f1efe2', '#f6f3e6', '#f7f1d6'], cola: { alto: 0.13, muesca: 0.03, col: '#16181c', borde: '#f4f4ee' }, dorsal: { t0: 0.25, t1: 0.9, alto: 0.16, forma: 0.9, col: '#f1efe2', filamento: 1 }, anal: { t0: 0.5, t1: 0.92, alto: 0.13, forma: 1.2, col: '#16181c' },
    largo: [0.16, 0.21], plata: 0.2, aleteo: 8, huye: 1.8, cap: 40, pinta(a) { a.barra(0.25, 0.10, '#15171b'); a.barra(-0.13, 0.12, '#15171b'); a.velo(-0.02, 0.10, 'rgba(244,206,40,0.85)'); a.velo(0.46, 0.06, 'rgba(240,130,30,0.9)'); a.barra(-0.265, 0.02, '#f4f4ee'); } },
  mariposa: { c: 7, U: 340, H: 0.265, ped: 0.030, xp: -0.29, adel: 0.46, red: 0.60, W: 0.20, col: ['#e6c41c', '#f5dd3a', '#f7f1da'], cola: { alto: 0.13, muesca: 0.0, col: '#f1d430' }, dorsal: { t0: 0.22, t1: 0.95, alto: 0.10, forma: 0.9, col: '#eccc24', espinas: 1 }, anal: { t0: 0.5, t1: 0.95, alto: 0.10, forma: 1.0, col: '#eccc24' },
    largo: [0.12, 0.16], plata: 0.2, aleteo: 9, huye: 1.6, cap: 60, pinta(a) { a.barra(0.335, 0.030, '#17191c'); a.mancha(-0.17, 0.12, 0.035, '#17191c'); for (let k = 0; k < 7; k++) a.diagonal(-0.2 + k * 0.07, 'rgba(120,90,20,0.35)'); } },
  roncador: { c: 8, U: 440, H: 0.165, ped: 0.022, xp: -0.31, adel: 0.55, red: 0.75, W: 0.40, col: ['#b3952a', '#e9d04c', '#f3edca'], cola: { alto: 0.14, muesca: 0.08, col: '#e2c63a' }, dorsal: { t0: 0.30, t1: 0.94, alto: 0.07, forma: 0.6, col: '#dcc040', espinas: 1 }, anal: { t0: 0.62, t1: 0.94, alto: 0.055, forma: 0.6, col: '#e6cf50' },
    largo: [0.22, 0.30], plata: 0.4, aleteo: 7, huye: 2.0, cap: 420, pinta(a) { for (let y = -0.11; y < 0.13; y += 0.038) a.raya(y, 0.011, 'rgba(60,130,210,0.75)'); } },
  cromis: { c: 9, U: 400, H: 0.20, ped: 0.028, xp: -0.30, adel: 0.55, red: 0.70, W: 0.34, col: ['#2796c2', '#5fd0e2', '#aeeeee'], cola: { alto: 0.17, muesca: 0.11, col: '#4bbcd6' }, dorsal: { t0: 0.26, t1: 0.92, alto: 0.07, forma: 0.7, col: '#3aa6cc' }, anal: { t0: 0.6, t1: 0.92, alto: 0.07, forma: 0.7, col: '#6ad4e4' },
    largo: [0.07, 0.10], plata: 0.7, aleteo: 13, huye: 1.5, cap: 340, pinta(a) { a.escamas('rgba(255,255,255,0.22)'); a.brillo(); } },
  payaso: { c: 10, U: 400, H: 0.185, ped: 0.036, xp: -0.30, adel: 0.52, red: 0.66, W: 0.40, col: ['#dd6418', '#f08226', '#f59c40'], cola: { alto: 0.12, muesca: -0.03, col: '#f08226', borde: '#17191c' }, dorsal: { t0: 0.22, t1: 0.93, alto: 0.07, forma: 0.6, col: '#ee7a22', borde: '#17191c' }, anal: { t0: 0.6, t1: 0.93, alto: 0.065, forma: 0.7, col: '#ee7a22', borde: '#17191c' },
    largo: [0.08, 0.11], plata: 0.1, aleteo: 12, huye: 0.8, cap: 40, pinta(a) { for (const [x, w] of [[0.27, 0.05], [0.02, 0.06], [-0.25, 0.04]]) { a.barra(x, w + 0.02, '#17191c'); a.barra(x, w, '#f7f7f2'); } } },
  anthias: { c: 11, U: 420, H: 0.150, ped: 0.022, xp: -0.30, adel: 0.55, red: 0.72, W: 0.38, col: ['#e6642a', '#f68a4c', '#fab47c'], cola: { alto: 0.19, muesca: 0.14, col: '#f0703a' }, dorsal: { t0: 0.24, t1: 0.93, alto: 0.08, forma: 0.5, col: '#ee6a50', filamento: 0.4 }, anal: { t0: 0.6, t1: 0.93, alto: 0.07, forma: 0.7, col: '#f4a078' },
    largo: [0.08, 0.12], plata: 0.3, aleteo: 12, huye: 1.5, cap: 340, pinta(a) { a.diagonal(0.36, 'rgba(170,80,200,0.8)', 0.012); a.velo(-0.1, 0.2, 'rgba(250,200,90,0.35)'); } },
  mero: { c: 12, U: 450, H: 0.175, ped: 0.045, xp: -0.33, adel: 0.50, red: 0.62, W: 0.62, col: ['#474332', '#686247', '#8d876b'], cola: { alto: 0.14, muesca: -0.04, col: '#4c4836' }, dorsal: { t0: 0.26, t1: 0.95, alto: 0.07, forma: 0.6, col: '#504c38', espinas: 1 }, anal: { t0: 0.62, t1: 0.95, alto: 0.06, forma: 0.8, col: '#5a563f' },
    largo: [0.85, 1.25], plata: 0.1, aleteo: 2.6, huye: 1.5, cap: 8, pinta(a) { const r = azarDe(77); for (let k = 0; k < 90; k++) a.mancha(-0.3 + r() * 0.75, -0.14 + r() * 0.28, 0.008 + r() * 0.014, 'rgba(30,26,18,0.55)'); for (let k = 0; k < 5; k++) a.barra(0.2 - k * 0.11, 0.05, 'rgba(40,36,24,0.25)'); } },
  tortuga: { c: 13, largo: [0.85, 1.15], plata: 0.05, aleteo: 2.0, huye: 1.2, cap: 10, onda: 0 },
  manta: { c: 14, largo: [0.9, 1.35], plata: 0.08, aleteo: 1.5, huye: 1.5, cap: 8, onda: 0 },
  delfin: { c: 15, largo: [1, 1], plata: 0.5, aleteo: 5.5, huye: 0, cap: 10, onda: 0 },
};
function perfil(e, t) {            // t: 0 hocico … 1 pedúnculo
  const x = 0.5 - t * (0.5 - e.xp), f = Math.pow(Math.sin(Math.PI * Math.pow(t, e.adel)), e.red);
  const h = e.H * f + e.ped * t * t;
  return { x, sup: h * (e.ks || 1), inf: -h * (e.ki || 1) };
}

function atlasPeces(baja) {
  const k = baja ? 0.5 : 1, cv = document.createElement('canvas');
  cv.width = 2048 * k; cv.height = 1024 * k;
  const g = cv.getContext('2d');
  g.scale(k, k);
  for (const e of Object.values(ESP)) {
    g.save();
    g.translate((e.c % 4) * 512 + 256, Math.floor(e.c / 4) * 256 + 128);
    g.beginPath(); g.rect(-256, -128, 512, 256); g.clip();
    if (e.U) pintaPez(g, e);
    else if (e.c === 13) pintaTortuga(g);
    else if (e.c === 14) pintaManta(g);
    else { const gr = g.createLinearGradient(0, -128, 0, 128); gr.addColorStop(0, '#3f5262'); gr.addColorStop(0.45, '#73858f'); gr.addColorStop(0.62, '#b9c3c8'); gr.addColorStop(1, '#eceeec'); g.fillStyle = gr; g.fillRect(-256, -128, 512, 256); }
    g.restore();
  }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

function pintaPez(g, e) {
  const U = e.U, N = 28, X = x => x * U, Y = y => -y * U;
  const fondo = new THREE.Color(e.dorsal.col);
  g.fillStyle = `rgba(${fondo.r * 255 | 0},${fondo.g * 255 | 0},${fondo.b * 255 | 0},0.03)`;      // el borde de las aletas no se aclara al filtrar
  g.fillRect(-256, -128, 512, 256);
  const pe = perfil(e, 1);
  const rayos = (x0, y0, pts, n) => { g.strokeStyle = 'rgba(0,0,0,0.16)'; g.lineWidth = 1.2; for (let i = 1; i < n; i++) { const p = pts(i / n); g.beginPath(); g.moveTo(X(x0), Y(y0)); g.lineTo(X(p[0]), Y(p[1])); g.stroke(); } };
  // Cola
  const c = e.cola, xt = -0.5 + 0.012, xr = pe.x + 0.035;
  const cola = () => {
    g.beginPath(); g.moveTo(X(xr), Y(pe.sup * 1.05));
    g.quadraticCurveTo(X(pe.x - 0.04), Y(pe.sup + c.alto * 0.5), X(xt), Y(c.alto));
    if (c.muesca > 0) { g.quadraticCurveTo(X(xt + c.muesca * 0.75), Y(c.alto * 0.3), X(xt + c.muesca), Y(0)); g.quadraticCurveTo(X(xt + c.muesca * 0.75), Y(-c.alto * 0.3), X(xt), Y(-c.alto)); }
    else g.quadraticCurveTo(X(xt + c.muesca * 2), Y(0), X(xt), Y(-c.alto));
    g.quadraticCurveTo(X(pe.x - 0.04), Y(pe.inf - c.alto * 0.5), X(xr), Y(pe.inf * 1.05));
    g.closePath();
  };
  cola(); g.fillStyle = c.col; g.fill();
  if (c.borde) { g.save(); cola(); g.clip(); g.strokeStyle = c.borde; g.lineWidth = 9; g.beginPath(); g.moveTo(X(xt + Math.max(c.muesca, 0) + 0.004), Y(c.alto * 1.2)); g.lineTo(X(xt + Math.max(c.muesca, 0) + 0.004), Y(-c.alto * 1.2)); g.stroke(); g.restore(); }
  rayos(pe.x, 0, s => [xt + Math.max(0, c.muesca) * (1 - Math.abs(s * 2 - 1)), c.alto * (1 - 2 * s)], 9);
  // Dorsal y anal
  const aleta = (a, signo) => {
    const pts = [], base = [];
    for (let i = 0; i <= 14; i++) {
      const s = i / 14, q = perfil(e, a.t0 + (a.t1 - a.t0) * s), y0 = signo > 0 ? q.sup : q.inf;
      const alto = a.alto * Math.pow(Math.sin(Math.PI * Math.pow(s, a.forma)), 0.7) * (a.espinas ? 1 + 0.10 * Math.cos(s * 44) * (s < 0.6 ? 1 : 0) : 1);
      base.push([q.x, y0 - signo * 0.012]); pts.push([q.x - alto * 0.35 * s, y0 + signo * alto]);
    }
    const traza = () => { g.beginPath(); g.moveTo(X(base[0][0]), Y(base[0][1])); for (const p of pts) g.lineTo(X(p[0]), Y(p[1])); for (let i = base.length - 1; i >= 0; i--) g.lineTo(X(base[i][0]), Y(base[i][1])); g.closePath(); };
    traza(); g.fillStyle = a.col; g.fill();
    if (a.borde) { g.save(); traza(); g.clip(); g.strokeStyle = a.borde; g.lineWidth = 5; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1]))); g.stroke(); g.restore(); }
    g.strokeStyle = 'rgba(0,0,0,0.15)'; g.lineWidth = 1.1;
    for (let i = 1; i < 14; i += 1) { g.beginPath(); g.moveTo(X(base[i][0]), Y(base[i][1])); g.lineTo(X(pts[i][0]), Y(pts[i][1])); g.stroke(); }
    if (a.filamento) {       // el penacho largo del ídolo moro
      const p0 = pts[5]; g.strokeStyle = a.col; g.lineWidth = 5; g.lineCap = 'round';
      g.beginPath(); g.moveTo(X(p0[0]), Y(p0[1] - 0.02)); g.quadraticCurveTo(X(p0[0] - 0.12 * a.filamento), Y(p0[1] + 0.10 * a.filamento), X(p0[0] - 0.42 * a.filamento), Y(p0[1] + 0.02 * a.filamento)); g.stroke();
    }
  };
  aleta(e.dorsal, 1); aleta(e.anal, -1);
  // Pélvica
  { const q = perfil(e, 0.42); g.fillStyle = e.anal.col; g.beginPath(); g.moveTo(X(q.x + 0.03), Y(q.inf + 0.01)); g.lineTo(X(q.x - 0.07), Y(q.inf - e.H * 0.42)); g.lineTo(X(q.x - 0.05), Y(q.inf + 0.01)); g.closePath(); g.fill(); }
  // Cuerpo
  const cuerpo = () => { g.beginPath(); for (let i = 0; i <= N; i++) { const q = perfil(e, i / N); i ? g.lineTo(X(q.x), Y(q.sup)) : g.moveTo(X(q.x), Y(q.sup)); } for (let i = N; i >= 0; i--) { const q = perfil(e, i / N); g.lineTo(X(q.x), Y(q.inf)); } g.closePath(); };
  const gr = g.createLinearGradient(0, Y(e.H), 0, Y(-e.H));
  gr.addColorStop(0, e.col[0]); gr.addColorStop(0.22, e.col[0]); gr.addColorStop(0.52, e.col[1]); gr.addColorStop(1, e.col[2]);
  cuerpo(); g.fillStyle = gr; g.fill();
  g.save(); cuerpo(); g.clip();
  const api = {
    barra: (x, w, col) => { g.fillStyle = col; g.beginPath(); g.moveTo(X(x - w / 2), Y(0.5)); g.quadraticCurveTo(X(x - w / 2 - 0.012), Y(0), X(x - w / 2), Y(-0.5)); g.lineTo(X(x + w / 2), Y(-0.5)); g.quadraticCurveTo(X(x + w / 2 - 0.012), Y(0), X(x + w / 2), Y(0.5)); g.fill(); },
    raya: (y, w, col) => { g.strokeStyle = col; g.lineWidth = w * U; g.beginPath(); g.moveTo(X(0.5), Y(y * 0.5)); g.quadraticCurveTo(X(0.1), Y(y * 1.25), X(-0.4), Y(y * 0.4)); g.stroke(); },
    diagonal: (x, col, w = 0.006) => { g.strokeStyle = col; g.lineWidth = w * U; g.beginPath(); g.moveTo(X(x + 0.12), Y(0.4)); g.lineTo(X(x - 0.12), Y(-0.4)); g.stroke(); },
    mancha: (x, y, q, col) => { g.fillStyle = col; g.beginPath(); g.arc(X(x), Y(y), q * U, 0, 7); g.fill(); },
    velo: (x, q, col) => { const v = g.createRadialGradient(X(x), 0, 0, X(x), 0, q * U); v.addColorStop(0, col); v.addColorStop(1, col.replace(/[\d.]+\)$/, '0)')); g.fillStyle = v; g.fillRect(-256, -128, 512, 256); },
    linea: col => { g.strokeStyle = col; g.lineWidth = 1.6; g.beginPath(); g.moveTo(X(0.28), Y(0.045)); g.quadraticCurveTo(X(0.05), Y(0.065), X(-0.12), Y(0.005)); g.lineTo(X(pe.x), Y(0)); g.stroke(); },
    escamas: col => { g.strokeStyle = col; g.lineWidth = 1.3; const d = 0.030; for (let y = -0.32; y < 0.32; y += d * 0.8) for (let x = -0.4 + ((Math.round(y / d) & 1) ? d / 2 : 0); x < 0.32; x += d) { g.beginPath(); g.arc(X(x), Y(y), d * 0.55 * U, 2.0, 4.3); g.stroke(); } },
    brillo: () => { const v = g.createLinearGradient(0, Y(e.H * 0.5), 0, Y(-e.H * 0.3)); v.addColorStop(0, 'rgba(255,255,255,0)'); v.addColorStop(0.5, 'rgba(255,255,255,0.30)'); v.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = v; g.fillRect(-256, -128, 512, 256); },
    pico: () => { g.fillStyle = '#e9e2c8'; g.beginPath(); g.arc(X(0.5), Y(-0.005), 0.035 * U, 0, 7); g.fill(); },
    pectoral: null,
  };
  e.pinta(api);
  // Sombra propia: lomo más oscuro, panza con luz
  const som = g.createLinearGradient(0, Y(e.H), 0, Y(-e.H)); som.addColorStop(0, 'rgba(0,0,0,0.22)'); som.addColorStop(0.3, 'rgba(0,0,0,0)'); som.addColorStop(0.8, 'rgba(255,255,255,0)'); som.addColorStop(1, 'rgba(255,255,255,0.18)');
  g.fillStyle = som; g.fillRect(-256, -128, 512, 256);
  g.restore();
  // Opérculo, pectoral, ojo y boca
  const qo = perfil(e, 0.30), qj = perfil(e, 0.13);
  g.strokeStyle = 'rgba(0,0,0,0.28)'; g.lineWidth = 2; g.beginPath(); g.arc(X(qo.x + 0.07), Y(0), (qo.sup - qo.inf) * 0.42 * U, -1.0, 1.0); g.stroke();
  g.fillStyle = api.pectoral || e.anal.col; g.globalAlpha = 0.85; g.beginPath(); g.moveTo(X(qo.x + 0.01), Y(-0.01)); g.quadraticCurveTo(X(qo.x - 0.05), Y(0.02), X(qo.x - 0.11), Y(-e.H * 0.42)); g.quadraticCurveTo(X(qo.x - 0.03), Y(-e.H * 0.34), X(qo.x + 0.01), Y(-0.01)); g.fill(); g.globalAlpha = 1;
  const ro = Math.max(0.017, e.H * 0.15), oy = qj.sup * 0.42;
  g.fillStyle = '#f2efe2'; g.beginPath(); g.arc(X(qj.x), Y(oy), ro * U, 0, 7); g.fill();
  g.fillStyle = '#0c0d10'; g.beginPath(); g.arc(X(qj.x + ro * 0.12), Y(oy), ro * 0.62 * U, 0, 7); g.fill();
  g.fillStyle = 'rgba(255,255,255,0.9)'; g.beginPath(); g.arc(X(qj.x + ro * 0.35), Y(oy + ro * 0.3), ro * 0.2 * U, 0, 7); g.fill();
  g.strokeStyle = 'rgba(0,0,0,0.4)'; g.lineWidth = 1.6; g.beginPath(); g.moveTo(X(0.497), Y(-0.008)); g.lineTo(X(0.46), Y(-0.022)); g.stroke();
}
function pintaTortuga(g) {
  const r = azarDe(313);
  // derecha: piel (escamas claras sobre verde oliva) arriba y plastrón crema abajo
  g.fillStyle = '#5d6544'; g.fillRect(0, -128, 256, 128);
  for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(${40 + r() * 30 | 0},${48 + r() * 30 | 0},${30 + r() * 20 | 0},0.9)`; const x = r() * 256, y = -128 + r() * 128, q = 5 + r() * 7; g.beginPath(); g.moveTo(x + q, y); for (let k = 1; k < 6; k++) g.lineTo(x + Math.cos(k * 1.047) * q, y + Math.sin(k * 1.047) * q); g.closePath(); g.fill(); g.strokeStyle = 'rgba(214,204,160,0.8)'; g.lineWidth = 1.6; g.stroke(); }
  g.fillStyle = '#e2d6a4'; g.fillRect(0, 0, 256, 128);
  for (let i = 0; i < 6; i++) { g.strokeStyle = 'rgba(150,135,90,0.5)'; g.lineWidth = 2; g.beginPath(); g.moveTo(0, i * 22); g.lineTo(256, i * 22 + 4); g.stroke(); }
  // izquierda: carapacho visto desde arriba (la cabeza hacia arriba del dibujo)
  g.fillStyle = '#4b4a2c'; g.fillRect(-256, -128, 256, 256);
  const gr = g.createRadialGradient(-128, 0, 10, -128, 0, 130); gr.addColorStop(0, '#7a6a3a'); gr.addColorStop(1, '#3d3c24'); g.fillStyle = gr; g.fillRect(-256, -128, 256, 256);
  const escudo = (cx, cy, w, h) => { g.beginPath(); for (let k = 0; k < 6; k++) { const a = k * 1.047 + 0.52; const x = -128 + cx + Math.cos(a) * w, y = cy + Math.sin(a) * h; k ? g.lineTo(x, y) : g.moveTo(x, y); } g.closePath(); const q = g.createRadialGradient(-128 + cx, cy, 2, -128 + cx, cy, Math.max(w, h)); q.addColorStop(0, '#9a7f42'); q.addColorStop(0.6, '#6a5a30'); q.addColorStop(1, '#3e3a22'); g.fillStyle = q; g.fill(); g.strokeStyle = 'rgba(215,200,140,0.75)'; g.lineWidth = 2.2; g.stroke(); for (let k = 0; k < 7; k++) { g.strokeStyle = 'rgba(30,26,14,0.35)'; g.lineWidth = 1; g.beginPath(); g.moveTo(-128 + cx, cy); g.lineTo(-128 + cx + Math.cos(k * 0.9 + cx) * w, cy + Math.sin(k * 0.9 + cx) * h); g.stroke(); } };
  for (let k = 0; k < 5; k++) escudo(0, -92 + k * 46, 30, 25);
  for (let k = 0; k < 4; k++) { escudo(-52, -72 + k * 48, 27, 27); escudo(52, -72 + k * 48, 27, 27); }
  for (let k = 0; k < 22; k++) { const a = k / 22 * TAU; escudo(Math.cos(a) * 100, Math.sin(a) * 114, 13, 13); }
}
function pintaManta(g) {
  const r = azarDe(99);
  // izquierda: lomo carbón con hombros claros; derecha: vientre blanco con lunares y branquias
  const gr = g.createLinearGradient(0, -128, 0, 128); gr.addColorStop(0, '#20262c'); gr.addColorStop(1, '#2c343b'); g.fillStyle = gr; g.fillRect(-256, -128, 256, 256);
  for (const s of [-1, 1]) { const v = g.createRadialGradient(-128 + s * 46, 38, 4, -128 + s * 46, 38, 60); v.addColorStop(0, 'rgba(200,210,215,0.85)'); v.addColorStop(1, 'rgba(200,210,215,0)'); g.fillStyle = v; g.fillRect(-256, -128, 256, 256); }
  g.fillStyle = '#eef0ee'; g.fillRect(0, -128, 256, 256);
  for (let i = 0; i < 34; i++) { g.fillStyle = `rgba(60,70,80,${0.3 + r() * 0.5})`; g.beginPath(); g.arc(128 + (r() - 0.5) * 120, -20 + (r() - 0.5) * 120, 3 + r() * 9, 0, 7); g.fill(); }
  for (const s of [-1, 1]) for (let k = 0; k < 5; k++) { g.strokeStyle = 'rgba(50,58,66,0.75)'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(128 + s * 16, 40 - k * 12); g.lineTo(128 + s * 44, 46 - k * 12); g.stroke(); }
  const v = g.createLinearGradient(0, 0, 256, 0); v.addColorStop(0, 'rgba(40,48,56,0.55)'); v.addColorStop(0.18, 'rgba(40,48,56,0)'); v.addColorStop(0.82, 'rgba(40,48,56,0)'); v.addColorStop(1, 'rgba(40,48,56,0.55)'); g.fillStyle = v; g.fillRect(0, -128, 256, 256);
}

// Mallas de los animales. «anim» por vértice = (ondeo lateral de pez, aleteo vertical en metros, desfase del aleteo)
class Bicho {
  constructor(c) { this.p = []; this.n = []; this.u = []; this.a = []; this.i = []; this.col = c % 4; this.fil = Math.floor(c / 4); }
  /** cu, cv: posición dentro del dibujo (0…1, v hacia arriba). */
  v(x, y, z, nx, ny, nz, cu, cv, a0 = 0, a1 = 0, a2 = 0) { this.p.push(x, y, z); const l = Math.hypot(nx, ny, nz) || 1; this.n.push(nx / l, ny / l, nz / l); this.u.push((this.col + cu) / 4, 1 - (this.fil + 1 - cv) / 4); this.a.push(a0, a1, a2); return this.p.length / 3 - 1; }
  cuad(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  tri(a, b, c) { this.i.push(a, b, c); }
  geo() {
    const g = new THREE.InstancedBufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2));
    g.setAttribute('anim', new THREE.Float32BufferAttribute(this.a, 3));
    g.setIndex(this.i);
    return g;
  }
}
function geoPez(e) {
  const B = new Bicho(e.c), U = e.U;
  const cu = x => (256 + x * U) / 512, cv = y => (128 + y * U) / 256;
  const ondeo = x => Math.pow(Math.min(1, Math.max(0, (0.30 - x) / 0.8)), 1.5);
  const fino = e.largo[1] > 0.3 && e.cap < 100, chico = e.largo[1] <= 0.21;     // los grandes y escasos, con más malla; los menudos, con muy poca
  const TS = fino ? [0, 0.05, 0.14, 0.28, 0.45, 0.63, 0.82, 1] : chico ? [0, 0.16, 0.5, 1] : [0, 0.07, 0.24, 0.48, 0.76, 1], NR = fino ? 6 : chico ? 4 : 5, anillos = [];
  for (const t of TS) {
    const q = perfil(e, t), cy = (q.sup + q.inf) / 2, hh = Math.max(1e-4, (q.sup - q.inf) / 2), ww = Math.max(1e-4, hh * e.W * (1 - 0.4 * t)), fila = [];
    for (let k = 0; k <= NR; k++) { const a = k / NR * TAU, ca = Math.cos(a), sa = Math.sin(a); fila.push(B.v(q.x, cy + ca * hh, sa * ww, 0.0, ca / hh, sa / ww, cu(q.x), cv(cy + ca * hh * 0.86), ondeo(q.x))); }
    anillos.push(fila);
  }
  for (let i = 0; i < TS.length - 1; i++) for (let k = 0; k < NR; k++) B.cuad(anillos[i][k], anillos[i][k + 1], anillos[i + 1][k + 1], anillos[i + 1][k]);
  // plano medio: cola, dorsal y anal salen del dibujo
  const xm = 256 / U * 0.985, ym = 128 / U * 0.985, SEG = fino ? 8 : chico ? 3 : 5, abajo = [], arriba = [];
  for (let i = 0; i <= SEG; i++) { const x = -xm + 2 * xm * i / SEG; abajo.push(B.v(x, -ym, 0, 0, 0, 1, cu(x), cv(-ym), ondeo(x))); arriba.push(B.v(x, ym, 0, 0, 0, 1, cu(x), cv(ym), ondeo(x))); }
  for (let i = 0; i < SEG; i++) B.cuad(abajo[i], abajo[i + 1], arriba[i + 1], arriba[i]);
  return B.geo();
}
function geoTortuga() {
  const B = new Bicho(13), AN = 4, SEG = 10, filas = [];
  for (let i = 0; i <= AN; i++) {
    const phi = i / AN * Math.PI / 2, fila = [];
    for (let j = 0; j <= SEG; j++) {
      const th = (j % SEG) / SEG * TAU, dx = Math.sin(phi) * Math.cos(th), dy = Math.cos(phi), dz = Math.sin(phi) * Math.sin(th);
      const est = 1 - 0.28 * Math.max(0, -dx);                       // más angosta atrás
      fila.push(B.v(dx * 0.43, 0.02 + dy * 0.16, dz * 0.34 * est, dx / 0.43, dy / 0.16, dz / 0.34, 0.25 + dz * 0.225, 0.5 + dx * 0.46));
    }
    filas.push(fila);
  }
  for (let i = 0; i < AN; i++) for (let j = 0; j < SEG; j++) B.cuad(filas[i][j], filas[i][j + 1], filas[i + 1][j + 1], filas[i + 1][j]);
  const c = B.v(0, -0.03, 0, 0, -1, 0, 0.75, 0.25);                  // plastrón
  for (let j = 0; j < SEG; j++) { const a = filas[AN][j], b = filas[AN][j + 1]; const pa = B.v(B.p[a * 3], 0.015, B.p[a * 3 + 2], 0, -1, 0, 0.75 + B.p[a * 3 + 2] * 0.6, 0.25 + B.p[a * 3] * 0.5), pb = B.v(B.p[b * 3], 0.015, B.p[b * 3 + 2], 0, -1, 0, 0.75 + B.p[b * 3 + 2] * 0.6, 0.25 + B.p[b * 3] * 0.5); B.tri(c, pa, pb); }
  // cabeza
  const cab = [];
  for (let i = 0; i <= 4; i++) { const phi = i / 4 * Math.PI, fila = []; for (let j = 0; j <= 6; j++) { const th = (j % 6) / 6 * TAU, dx = Math.cos(phi), dy = Math.sin(phi) * Math.cos(th), dz = Math.sin(phi) * Math.sin(th); fila.push(B.v(0.50 + dx * 0.13, 0.055 + dy * 0.065, dz * 0.075, dx, dy, dz, 0.62 + j / 6 * 0.3, 0.60 + i / 4 * 0.3)); } cab.push(fila); }
  for (let i = 0; i < 4; i++) for (let j = 0; j < 6; j++) B.cuad(cab[i][j], cab[i][j + 1], cab[i + 1][j + 1], cab[i + 1][j]);
  // aletas: las de delante reman (aleteo vertical que crece hacia la punta); las de atrás timonean
  for (const s of [-1, 1]) {
    const del = [[0.27, 0.03, 0.25, 0.17], [0.20, 0.03, 0.47, 0.16], [0.06, 0.025, 0.68, 0.12], [-0.12, 0.02, 0.84, 0.045]], bo = [];
    del.forEach(([x, y, z, cuerda], k) => { const t = k / 3, w = Math.pow(t, 1.3) * 0.34; bo.push([B.v(x + cuerda / 2, y, z * s, 0, 1, 0, 0.55 + t * 0.4, 0.95, 0, w, t * 1.4), B.v(x - cuerda / 2, y, z * s, 0, 1, 0, 0.55 + t * 0.4, 0.62, 0, w, t * 1.4 + 0.3)]); });
    for (let k = 0; k < 3; k++) B.cuad(bo[k][0], bo[k + 1][0], bo[k + 1][1], bo[k][1]);
    const a = B.v(-0.30, 0.02, 0.17 * s, 0, 1, 0, 0.6, 0.9), b = B.v(-0.42, 0.02, 0.10 * s, 0, 1, 0, 0.7, 0.9), d = B.v(-0.60, 0.015, 0.30 * s, 0, 1, 0, 0.7, 0.65, 0, 0.05, 2.0), f = B.v(-0.50, 0.015, 0.36 * s, 0, 1, 0, 0.6, 0.65, 0, 0.05, 2.0);
    B.cuad(a, b, d, f);
  }
  return B.geo();
}
function geoManta() {
  const B = new Bicho(14), NS = 16, NC = 5, sup = [], inf = [];
  for (let i = 0; i <= NS; i++) {
    const s = i / NS * 2 - 1, as = Math.abs(s), fs = [], fi = [];
    const xL = 0.55 - 0.56 * Math.pow(as, 1.25) - 0.14 * as, xT = -0.75 + 0.55 * Math.pow(as, 0.9);
    for (let j = 0; j <= NC; j++) {
      const c = j / NC, x = xL + (xT - xL) * c, z = s * 1.7, th = 0.17 * Math.pow(1 - as, 1.3) * Math.pow(Math.sin(Math.PI * Math.pow(c, 0.7)), 0.9);
      const w = Math.pow(as, 1.6) * 0.62, des = as * 1.9 + c * 0.5, comba = -0.10 * as * as;
      fs.push(B.v(x, th + comba, z, s * 0.25, 1, 0, 0.25 + s * 0.235, 0.97 - c * 0.94, 0, w, des));
      fi.push(B.v(x, -th * 0.55 + comba, z, s * 0.2, -1, 0, 0.75 + s * 0.235, 0.97 - c * 0.94, 0, w, des));
    }
    sup.push(fs); inf.push(fi);
  }
  for (let i = 0; i < NS; i++) for (let j = 0; j < NC; j++) { B.cuad(sup[i][j], sup[i][j + 1], sup[i + 1][j + 1], sup[i + 1][j]); B.cuad(inf[i][j], inf[i + 1][j], inf[i + 1][j + 1], inf[i][j + 1]); }
  for (const s of [-1, 1]) { const a = B.v(0.50, 0.02, 0.10 * s, 0, 1, 0, 0.25, 0.95), b = B.v(0.50, 0.0, 0.26 * s, 0, 1, 0, 0.25, 0.95), c = B.v(0.80, -0.03, 0.20 * s, 0, 1, 0, 0.25, 0.99); B.tri(a, b, c); }   // aletas cefálicas
  const t0 = B.v(-0.70, 0.02, -0.022, 0, 1, 0, 0.25, 0.1), t1 = B.v(-0.70, 0.02, 0.022, 0, 1, 0, 0.25, 0.1), t2 = B.v(-2.3, 0.0, 0, 0, 1, 0, 0.25, 0.05, 0, 0.06, 3.0);
  B.tri(t0, t1, t2);
  return B.geo();
}
function geoDelfin() {
  const B = new Bicho(15), est = [[1.30, 0.015, -0.03], [1.14, 0.05, -0.03], [0.98, 0.07, -0.02], [0.86, 0.17, 0.02], [0.60, 0.25, 0.01], [0.20, 0.285, 0], [-0.20, 0.265, 0], [-0.60, 0.185, 0.01], [-0.95, 0.095, 0.02], [-1.22, 0.045, 0.02]], NR = 8, filas = [];
  const cola = x => Math.pow(Math.min(1, Math.max(0, (0.15 - x) / 1.5)), 2) * 0.40;
  for (const [x, q, cy] of est) { const fila = []; for (let k = 0; k <= NR; k++) { const a = k / NR * TAU, ca = Math.cos(a), sa = Math.sin(a); fila.push(B.v(x, cy + ca * q, sa * q * 0.92, 0, ca, sa, 0.5, 0.5 + ca * 0.47, 0, cola(x), -x * 1.5)); } filas.push(fila); }
  for (let i = 0; i < est.length - 1; i++) for (let k = 0; k < NR; k++) B.cuad(filas[i][k], filas[i][k + 1], filas[i + 1][k + 1], filas[i + 1][k]);
  const T = (pts, cvv) => { const v = pts.map(([x, y, z]) => B.v(x, y, z, 0, y > 0.2 ? 0 : 1, y > 0.2 ? 1 : 0, 0.5, cvv, 0, cola(x), -x * 1.5)); B.tri(v[0], v[1], v[2]); if (v[3] !== undefined) B.tri(v[0], v[2], v[3]); };
  T([[0.10, 0.26, 0], [-0.30, 0.255, 0], [-0.36, 0.56, 0], [-0.22, 0.50, 0]], 0.93);                       // dorsal
  for (const s of [-1, 1]) T([[0.58, -0.16, 0.19 * s], [0.36, -0.19, 0.21 * s], [0.20, -0.36, 0.54 * s]], 0.75);   // pectorales
  for (const s of [-1, 1]) T([[-1.14, 0.02, 0], [-1.46, 0.02, 0.37 * s], [-1.50, 0.02, 0.26 * s], [-1.34, 0.02, 0]], 0.85);   // aleta caudal, horizontal
  return B.geo();
}

/** Material de peces. `matriz`: la posición viene de instanceMatrix (delfines); si no, de la ruta del banco. */
function materialPeces(atlas, e, matriz) {
  return new THREE.ShaderMaterial({
    uniforms: { tPeces: { value: atlas }, uPlata: { value: e.plata }, uAleteo: { value: e.aleteo }, uHuye: { value: e.huye }, uOnda: { value: e.onda ?? 7.5 }, uFlex: { value: e.U ? 0.085 : 1 }, uVer: { value: 75 }, ...AGUA, ...THREE.UniformsLib.fog },
    defines: matriz ? { MATRIZ: 1 } : {},
    fog: true, side: THREE.DoubleSide,
    vertexShader: /* glsl */`
      attribute vec3 anim;
      #ifndef MATRIZ
        attribute vec3 aAncla; attribute vec4 aRuta, aLocal, aVar;
      #endif
      uniform float uT, uAleteo, uHuye, uOnda, uFlex, uVer; uniform vec3 uNadador;
      varying vec3 vW, vN; varying vec2 vUv; varying float vTinte;
      #include <fog_pars_vertex>
      void main(){
        vec3 o, tang, lado, arr; float escala, sem;
        #ifdef MATRIZ
          o = instanceMatrix[3].xyz; tang = normalize(instanceMatrix[0].xyz); arr = normalize(instanceMatrix[1].xyz); lado = normalize(instanceMatrix[2].xyz);
          escala = length(instanceMatrix[0].xyz); sem = fract(o.x * 0.013);
        #else
          sem = aLocal.w; escala = aVar.x;
          float R = aRuta.x;
          if (aVar.y < 0.5) {                     // sigue la ruta del banco: una elipse alrededor del ancla
            float ang = aRuta.y + aRuta.z * uT, ca = cos(ang), sa = sin(ang), sub = ang * 2.0 + sem * 6.283;
            o = aAncla + vec3(ca * R, sin(sub) * aVar.z, sa * R * aRuta.w);
            tang = normalize(vec3(-sa * R, cos(sub) * 2.0 * aVar.z, ca * R * aRuta.w)) * sign(aRuta.z);
          } else {                                // flota en su sitio, de cara a la corriente
            float rb = aRuta.y + (fract(sem * 13.7) - 0.5) * 1.3 + sin(uT * 0.33 + sem * 20.0) * 0.45;
            tang = vec3(cos(rb), 0.0, sin(rb));
            o = aAncla;
          }
          lado = normalize(cross(vec3(0.0, 1.0, 0.0), tang)); arr = cross(tang, lado);
          vec3 deriva = vec3(sin(uT * 0.70 + sem * 31.0), sin(uT * 0.53 + sem * 17.0) * 0.6, cos(uT * 0.61 + sem * 23.0)) * aVar.w;
          o += lado * aLocal.x + vec3(0.0, aLocal.y, 0.0) + tang * aLocal.z + deriva;
          // El nadador: el banco se abre a su paso; los tímidos se meten entre las ramas de su coral
          vec3 dn = o - uNadador; float dl = length(dn) + 1e-4;
          float susto = 1.0 - smoothstep(0.0, uHuye, dl);
          o += dn / dl * susto * susto * uHuye * 0.75;
          if (aVar.y > 1.5) o.y -= aLocal.y * 0.85 * (1.0 - smoothstep(0.9, 3.2, dl));
          o.y = min(o.y, -0.22);
        #endif
        float latido = uT * uAleteo * (0.8 + 0.4 * fract(sem * 7.0)) + sem * 40.0;
        vec3 p = position * escala;
        p.z += sin(position.x * uOnda - latido) * anim.x * uFlex * escala;
        p.y += sin(anim.z - latido) * anim.y * uFlex * escala;
        vec3 w = o + tang * p.x + arr * p.y + lado * p.z;
        vW = w; vN = normalize(tang * normal.x + arr * normal.y + lado * normal.z); vUv = uv; vTinte = 0.86 + 0.28 * fract(sem * 91.7);
        vec4 mvPosition = viewMatrix * vec4(w, 1.0);
        gl_Position = projectionMatrix * mvPosition;
        if (distance(o, cameraPosition) > uVer) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      precision highp float;
      uniform sampler2D tPeces; uniform float uPlata;
      varying vec3 vW, vN; varying vec2 vUv; varying float vTinte;
      #include <common>
      #include <fog_pars_fragment>
      ${GLSL_AGUA}
      void main(){
        vec4 t = texture2D(tPeces, vUv);
        if (t.a < 0.5) discard;
        vec3 N = normalize(vN), V = normalize(cameraPosition - vW);
        if (dot(N, V) < 0.0) N = -N;
        float prof = max(-vW.y, 0.0), ndl = dot(N, uLuzDir);
        float dif = pow(max(ndl * 0.5 + 0.5, 0.0), 1.4);
        float c = causticas(vW) * smoothstep(-0.2, 0.6, N.y);
        vec3 at = atenua(prof);
        vec3 luz = uLuzCol * dif * (0.65 + 1.4 * c) * at + uAmbCol * atenua(prof * 0.6) * (0.70 + 0.30 * N.y);
        vec3 col = t.rgb * vTinte * 1.25 * luz;
        vec3 H = normalize(V + uLuzDir);
        col += uLuzCol * at * pow(max(dot(N, H), 0.0), 16.0) * uPlata * (0.25 + t.g) * 0.9;     // destello de escamas al girar
        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  });
}

/** Reparte los peces de un banco: devuelve los cuatro arreglos por instancia (ancla, ruta, local, var). */
function armaBanco(b, kq) {
  if (b._d) return b._d;
  const e = ESP[b.esp], r = azarDe((b.x * 131 + b.z * 71 + b.n * 7 + (b.sem || 0)) | 0);
  const n = b.n > 3 ? Math.max(2, Math.round(b.n * kq)) : b.n;
  const an = new Float32Array(n * 3), ru = new Float32Array(n * 4), lo = new Float32Array(n * 4), va = new Float32Array(n * 4);
  const sentido = b.sentido || (r() < 0.5 ? -1 : 1), fase0 = r() * TAU, exc = b.exc ?? entre(r, 0.7, 1), rumbo = r() * TAU;
  for (let i = 0; i < n; i++) {
    const largo = entre(r, e.largo[0], e.largo[1]) * (b.talla || 1);
    let ax = b.x, ay = b.y, az = b.z, R = 0, fase = 0, om = 0, ex = exc, ox = 0, oy = 0, oz = 0, tipo = 0, ampV = 0, der = 0.12;
    if (b.modo === 'nube') {                       // flotan juntos sobre su coral
      const a = r() * TAU, d = Math.sqrt(r()) * b.radio;
      ox = Math.cos(a) * d; oz = Math.sin(a) * d; oy = (0.15 + r() * 0.85) * b.alto;
      tipo = (b.esp === 'cromis' || b.esp === 'anthias' || b.esp === 'payaso') ? 2 : 1; fase = rumbo; der = b.esp === 'payaso' ? 0.05 : 0.10 + r() * 0.14;
      R = 0; ex = 1;
    } else if (b.modo === 'tornado') {             // cada jurel gira a su radio; el embudo se abre hacia arriba
      const u = r(), ancho = b.r0 + (b.r1 - b.r0) * Math.pow(u, 1.15);
      ay = b.y + u * (b.alto);
      R = ancho * (0.42 + 0.66 * Math.sqrt(r())); fase = r() * TAU; om = sentido * b.vel / R * (0.85 + r() * 0.3);
      ex = 1; ampV = 0.22; der = 0.16;
    } else if (b.modo === 'banco') {               // banco apretado que recorre su ronda
      const largoB = Math.sqrt(n) * e.largo[1] * 1.5;
      R = b.radio; fase = fase0 + (r() + r() - 1) * largoB / R; om = sentido * b.vel / R;
      ox = (r() + r() - 1) * (b.ancho || 1.2); oy = (r() + r() - 1) * (b.ancho || 1.2) * 0.55; ampV = b.ampV ?? 0.35; der = 0.14;
    } else {                                       // ronda: pocos, cada uno a su aire
      R = b.radio * (0.8 + r() * 0.4); fase = fase0 + i * (0.5 + r() * 1.2); om = sentido * b.vel / R * (0.85 + r() * 0.3);
      oy = (r() - 0.5) * 0.5; ampV = b.ampV ?? 0.3; der = 0.08;
    }
    an.set([ax, ay, az], i * 3); ru.set([R, fase, om, ex], i * 4); lo.set([ox, oy, oz, r()], i * 4); va.set([largo, tipo, ampV, der], i * 4);
  }
  return (b._d = { n, an, ru, lo, va });
}

function creaPeces(mundo) {
  const cal = mundo.calidad.nombre, kq = { alta: 1, media: 0.7, baja: 0.45 }[cal] || 0.7;
  const atlas = atlasPeces(cal === 'baja');
  const grupo = new THREE.Group(); grupo.name = 'Peces';
  const fondos = {};
  for (const [nombre, e] of Object.entries(ESP)) {
    if (nombre === 'delfin') continue;
    const g = e.U ? geoPez(e) : nombre === 'tortuga' ? geoTortuga() : geoManta(), cap = Math.ceil(e.cap * (e.cap > 50 ? kq : 1));
    const at = { aAncla: new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3), aRuta: new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4), aLocal: new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4), aVar: new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4) };
    for (const k in at) g.setAttribute(k, at[k]);
    g.instanceCount = 0;
    const m = new THREE.Mesh(g, materialPeces(atlas, e, false));
    m.frustumCulled = false; m.visible = false; m.name = 'peces:' + nombre;
    grupo.add(m);
    fondos[nombre] = { m, g, at, cap, tris: g.index.count / 3 };
  }
  mundo.escena.add(grupo);
  return {
    atlas, grupo, kq,
    /** Pone en escena los bancos dados (los más cercanos primero; lo que no cabe se queda fuera). */
    pon(bancos) {
      const cuenta = {};
      for (const k in fondos) cuenta[k] = 0;
      for (const b of bancos) {
        const f = fondos[b.esp]; if (!f) continue;
        const d = armaBanco(b, kq), libre = f.cap - cuenta[b.esp], k = Math.min(d.n, libre);
        if (k <= 0) continue;
        const o = cuenta[b.esp];
        f.at.aAncla.array.set(k === d.n ? d.an : d.an.subarray(0, k * 3), o * 3);
        f.at.aRuta.array.set(k === d.n ? d.ru : d.ru.subarray(0, k * 4), o * 4);
        f.at.aLocal.array.set(k === d.n ? d.lo : d.lo.subarray(0, k * 4), o * 4);
        f.at.aVar.array.set(k === d.n ? d.va : d.va.subarray(0, k * 4), o * 4);
        cuenta[b.esp] += k;
      }
      let total = 0;
      for (const k in fondos) { const f = fondos[k]; f.g.instanceCount = cuenta[k]; f.m.visible = cuenta[k] > 0; for (const a in f.at) f.at[a].needsUpdate = true; total += cuenta[k]; }
      this.total = total;
      return total;
    },
    total: 0, fondos,
  };
}

// ── Delfines: dos grupos que patrullan la laguna frente a la playa principal y saltan ────────────────────────
function creaDelfines(mundo, atlas) {
  const N = 8, e = ESP.delfin;
  const g = geoDelfin();
  const im = new THREE.InstancedMesh(g, materialPeces(atlas, e, true), N);
  im.frustumCulled = false; im.name = 'Delfines';
  mundo.escena.add(im);
  const r = azarDe(606), CX = 70, CN = -1572, A = 240, Bn = 62, OM = 5.4 / 165;
  const ds = [];
  for (let i = 0; i < N; i++) ds.push({ grupo: i < 4 ? 0 : 1, atras: entre(r, -0.045, 0.045), lado: entre(r, -6, 6), per: entre(r, 7.5, 13), des: r() * 13, alto: entre(r, 1.5, 2.4), talla: entre(r, 0.9, 1.12), cab: 0, uPrev: 99, y: -1 });
  // Salpicaduras
  const NS = 96, so = new Float32Array(NS * 3), sv = new Float32Array(NS * 4);
  for (let i = 0; i < NS; i++) sv[i * 4 + 3] = -99;
  const gs = new THREE.BufferGeometry();
  gs.setAttribute('position', new THREE.BufferAttribute(so, 3)); gs.setAttribute('vel', new THREE.BufferAttribute(sv, 4));
  const us = { uT: AGUA.uT, uEsc: { value: 300 }, uLuz: { value: new THREE.Color(1, 1, 1) }, ...THREE.UniformsLib.fog };
  const ms = new THREE.ShaderMaterial({
    uniforms: us, transparent: true, depthWrite: false, fog: true,
    vertexShader: /* glsl */`
      attribute vec4 vel; uniform float uT, uEsc; varying float vA;
      #include <fog_pars_vertex>
      void main(){
        float e = uT - vel.w;
        vec3 w = position + vec3(vel.x, vel.y, vel.z) * e + vec3(0.0, -4.9 * e * e, 0.0);
        vA = (e > 0.0 && e < 1.6 && w.y > -0.05) ? 1.0 - e / 1.6 : 0.0;
        vec4 mvPosition = viewMatrix * vec4(w, 1.0);
        gl_Position = projectionMatrix * mvPosition;
        gl_PointSize = clamp(uEsc * 0.16 / max(-mvPosition.z, 0.1), 1.5, 30.0);
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      uniform vec3 uLuz; varying float vA;
      #include <common>
      #include <fog_pars_fragment>
      void main(){
        if (vA <= 0.0) discard;
        float q = length(gl_PointCoord - 0.5); if (q > 0.5) discard;
        gl_FragColor = vec4(uLuz, vA * (1.0 - q * 1.6) * 0.9);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  });
  const salp = new THREE.Points(gs, ms); salp.frustumCulled = false; salp.renderOrder = 3; salp.name = 'Salpicaduras';
  mundo.escena.add(salp);
  let iS = 0;
  const salpica = (x, z, vx, vz, t) => {
    for (let k = 0; k < 12; k++) {
      const a = r() * TAU, v = 0.8 + r() * 1.8;
      so[iS * 3] = x; so[iS * 3 + 1] = 0.02; so[iS * 3 + 2] = z;
      sv[iS * 4] = Math.cos(a) * v + vx * 0.25; sv[iS * 4 + 1] = 2.2 + r() * 2.6; sv[iS * 4 + 2] = Math.sin(a) * v + vz * 0.25; sv[iS * 4 + 3] = t;
      iS = (iS + 1) % NS;
    }
    gs.attributes.position.needsUpdate = true; gs.attributes.vel.needsUpdate = true;
  };
  const m4 = new THREE.Matrix4(), pos = new THREE.Vector3(), q = new THREE.Quaternion(), eu = new THREE.Euler(0, 0, 0, 'YZX'), esc = new THREE.Vector3();
  const centros = [new THREE.Vector3(), new THREE.Vector3()];
  const TJ = 1.25;
  return {
    centros,
    actualiza(dt, t) {
      centros[0].set(0, 0, 0); centros[1].set(0, 0, 0);
      const px = mundo.renderer.getPixelRatio() * mundo.renderer.domElement.clientHeight / (2 * Math.tan(THREE.MathUtils.degToRad(mundo.camara.fov) / 2));
      us.uEsc.value = px;
      us.uLuz.value.copy(mundo.amb.luzAgua).multiplyScalar(1.1).addScalar(0.05);
      for (let i = 0; i < N; i++) {
        const d = ds[i], ang = t * OM + d.grupo * Math.PI + d.atras;
        const ca = Math.cos(ang), sa = Math.sin(ang);
        // elipse en el mapa (e, n); el desvío lateral va hacia fuera
        const ee = CX + ca * (A + d.lado), nn = CN + sa * (Bn + d.lado * 0.5);
        const ve = -sa * A, vn = ca * Bn, vl = Math.hypot(ve, vn);
        // ciclo: nada marsopeando y, cada tanto, salta
        const u = (t + d.des) % d.per;
        let y, vy;
        if (u < TJ) { const s = u / TJ; y = -0.05 + d.alto * 4 * s * (1 - s); vy = d.alto * 4 * (1 - 2 * s) / TJ; }
        else { const k = Math.max(1, Math.round((d.per - TJ) / 3.2)), f = Math.PI / 2 + TAU * k * (u - TJ) / (d.per - TJ); y = -0.75 + 0.70 * Math.sin(f); vy = 0.70 * Math.cos(f) * TAU * k / (d.per - TJ); }
        if ((d.uPrev > u) || (d.uPrev < TJ && u >= TJ)) salpica(ee, -nn, ve / vl * 5, -vn / vl * 5, t);
        d.uPrev = u;
        const cab = Math.atan2(vy, 5.4);
        d.cab += (cab - d.cab) * Math.min(1, dt * 7);
        pos.set(ee, y, -nn);
        eu.set(0, Math.atan2(vn, ve), d.cab);          // rumbo en el plano (x = e, z = −n) y cabeceo
        q.setFromEuler(eu); esc.setScalar(d.talla);
        m4.compose(pos, q, esc);
        im.setMatrixAt(i, m4);
        centros[d.grupo].add(pos);
      }
      centros[0].multiplyScalar(0.25); centros[1].multiplyScalar(0.25);
      im.instanceMatrix.needsUpdate = true;
    },
  };
}

// ── La capa ─────────────────────────────────────────────────────────────────────────────────
export async function monta(mundo) {
  const { camara, jugador, calidad } = mundo, mar = mundo.capas.mar;
  mar?.ponArrecife?.(mapaArrecife(calidad.nombre === 'baja' ? 512 : 1024));
  const jardin = creaJardin(mundo);
  jugador.suelos.push(jardin.piso);
  const peces = creaPeces(mundo);
  const delfines = creaDelfines(mundo, peces.atlas);

  // Los grandes bancos de cada sitio
  const sitios = SITIOS.map(s => ({ ...s, prof: Math.round(-altura(s.e, s.n) * 10) / 10 }));
  const bancosSitio = [];
  const B = (s, b) => { bancosSitio.push({ ...b, x: s.e + (b.dx || 0), z: -(s.n + (b.dn || 0)), alcance: (b.radio || b.r1 || 10) + 82 }); };
  for (const s of sitios) {
    const h = dn => altura(s.e, s.n + (dn || 0)), sobre = (a, dn) => Math.min(-1.0, h(dn) + a);
    if (s.tipo === 'jardin') {
      B(s, { esp: 'roncador', modo: 'nube', y: sobre(0.7), n: 150, radio: 5.5, alto: 1.5, dx: -8, dn: 6 });
      B(s, { esp: 'pargo', modo: 'banco', y: sobre(1.4), n: 95, radio: 21, vel: 0.62, ancho: 1.7 });
      B(s, { esp: 'sargento', modo: 'nube', y: sobre(1.1), n: 55, radio: 6, alto: 1.3, dx: 12, dn: -10 });
      B(s, { esp: 'cirujano', modo: 'banco', y: sobre(1.0), n: 42, radio: 13, vel: 0.5, ancho: 1.3 });
      B(s, { esp: 'tortuga', modo: 'ronda', y: sobre(1.5), n: 2, radio: 24, vel: 0.42, ampV: 0.8 });
      B(s, { esp: 'loro', modo: 'ronda', y: sobre(0.9), n: 4, radio: 15, vel: 0.5 });
      B(s, { esp: 'angel', modo: 'ronda', y: sobre(1.0), n: 4, radio: 9, vel: 0.33 });
      B(s, { esp: 'idolo', modo: 'ronda', y: sobre(1.0), n: 5, radio: 11, vel: 0.4 });
      B(s, { esp: 'mariposa', modo: 'ronda', y: sobre(0.8), n: 6, radio: 7, vel: 0.35 });
      if (s.id === 'nautico') B(s, { esp: 'manta', modo: 'ronda', y: sobre(1.6), n: 1, radio: 30, vel: 0.9, ampV: 0.4 });
    } else if (s.tipo === 'carrusel') {
      const fondo = h(0);
      B(s, { esp: 'jurel', modo: 'tornado', y: fondo + 0.9, alto: Math.max(1.5, -fondo - 2.0), n: 520, r0: 2.6, r1: 9.5, vel: 1.25, sentido: 1 });
      B(s, { esp: 'pargo', modo: 'banco', y: sobre(1.6), n: 60, radio: 17, vel: 0.6, ancho: 1.5 });
      B(s, { esp: 'tortuga', modo: 'ronda', y: sobre(1.8), n: 1, radio: 20, vel: 0.4, ampV: 1.0 });
      B(s, { esp: 'manta', modo: 'ronda', y: sobre(2.2), n: 1, radio: 27, vel: 0.9, ampV: 0.5 });
    } else {
      // La pared: el gran tornado de jureles sobre el talud, mantarrayas que planean en el azul, meros, pargos
      B(s, { esp: 'jurel', modo: 'tornado', y: h(-18) + 2.5, alto: Math.max(4, -h(-18) - 5.5), n: 720, r0: 3.5, r1: 12, vel: 1.35, sentido: -1, dn: -18 });
      B(s, { esp: 'pargo', modo: 'banco', y: sobre(2.5, 0), n: 120, radio: 26, vel: 0.65, ancho: 2.0, exc: 0.5 });
      B(s, { esp: 'roncador', modo: 'nube', y: sobre(1.0, 14), n: 110, radio: 6, alto: 1.8, dn: 14, dx: 10 });
      B(s, { esp: 'cirujano', modo: 'banco', y: sobre(1.6, 10), n: 46, radio: 15, vel: 0.5, ancho: 1.4, dn: 10 });
      B(s, { esp: 'manta', modo: 'ronda', y: -7.5, n: 2, radio: 36, vel: 0.95, ampV: 1.6, dn: -30, exc: 0.55 });
      B(s, { esp: 'tortuga', modo: 'ronda', y: sobre(3.0, 6), n: 2, radio: 22, vel: 0.42, ampV: 1.5, dn: 6 });
      B(s, { esp: 'mero', modo: 'ronda', y: sobre(1.2, 4), n: 2, radio: 9, vel: 0.22, ampV: 0.2, dn: 4 });
      B(s, { esp: 'angel', modo: 'ronda', y: sobre(1.3, 8), n: 4, radio: 10, vel: 0.33, dn: 8 });
      B(s, { esp: 'idolo', modo: 'ronda', y: sobre(1.3, 12), n: 5, radio: 8, vel: 0.4, dn: 12 });
      B(s, { esp: 'loro', modo: 'ronda', y: sobre(1.2, 12), n: 4, radio: 14, vel: 0.5, dn: 12 });
    }
  }

  // Sonido: quien monte el audio puede leer estas fuentes (posiciones vivas para los delfines)
  const fuentes = [
    ...sitios.map(s => ({ pos: new THREE.Vector3(s.e, -s.prof * 0.6, -s.n), tipo: 'arrecife', radio: s.radio + 25, vol: 0.5 })),
    { pos: delfines.centros[0], tipo: 'delfines', radio: 320, vol: 0.7 }, { pos: delfines.centros[1], tipo: 'delfines', radio: 320, vol: 0.7 },
  ];

  // Letrero discreto: avisa al empezar a nadar y al llegar a un sitio
  let letrero = null, tLetrero = 0, sitioActual = null, yaNado = false;
  const raiz = document.getElementById('ui');
  if (raiz && mundo.q.get('ui') !== '0' && !mundo.q.has('captura')) {
    letrero = document.createElement('div');
    letrero.style.cssText = 'position:fixed;left:50%;bottom:17%;transform:translateX(-50%);max-width:86vw;padding:.7em 1.3em;border-radius:999px;background:rgba(8,32,44,.55);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);color:#f4fbfb;font:500 15px/1.35 system-ui,sans-serif;letter-spacing:.02em;text-align:center;pointer-events:none;opacity:0;transition:opacity .8s;z-index:5;text-shadow:0 1px 6px rgba(0,0,0,.4)';
    raiz.append(letrero);
  }
  const dice = (html, seg = 6) => { if (!letrero) return; letrero.innerHTML = html; letrero.style.opacity = '1'; tLetrero = seg; };
  const tactil = matchMedia('(pointer: coarse)').matches;

  let espera = 0;
  const lista = [];
  function reparte(cerca) {
    const cx = camara.position.x, cz = camara.position.z;
    lista.length = 0;
    for (const b of bancosSitio) if (Math.hypot(b.x - cx, b.z - cz) < b.alcance) lista.push(b);
    const vents = [];
    for (const c of cerca) { for (const b of c.bancos) lista.push(b); if (c.burbuja && c.n > 14 && vents.length < 14 && (c.e * 7 + c.nn * 3 & 3) === 0) vents.push(c.burbuja); }
    peces.pon(lista);
    mar?.submarino?.ponBurbujas(vents);
  }

  return {
    sitios: sitios.map(s => ({ nombre: s.nombre, e: s.e, n: s.n, prof: s.prof, nota: s.nota, radio: s.radio })),
    fuentes, jardin, peces, delfines,
    actualiza(dt, t) {
      const cam = camara.position;
      const cerca = jardin.refresca(cam, false);
      if (cerca) reparte(cerca);
      peces.grupo.visible = cam.y < 30;
      delfines.actualiza(dt, t);
      // Letreros
      if (letrero) {
        if (tLetrero > 0) { tLetrero -= dt; if (tLetrero <= 0) letrero.style.opacity = '0'; }
        espera -= dt;
        if (espera <= 0) {
          espera = 0.5;
          if (jugador.nadando && !yaNado && (jugador.activo || document.pointerLockElement)) { yaNado = true; dice(tactil ? 'Estás nadando · mira hacia abajo y avanza para sumergirte' : 'Estás nadando · mira hacia abajo y avanza para sumergirte · <b>Espacio</b> sube · <b>C</b> baja · <b>Shift</b> aletea fuerte', 9); }
          let s = null;
          if (jugador.nadando || jugador.sumergido) for (const x of sitios) if (Math.hypot(cam.x - x.e, -cam.z - x.n) < x.radio * 0.8) { s = x; break; }
          if (s !== sitioActual) { sitioActual = s; if (s && yaNado && tLetrero < 6.5) dice(`<b>${s.nombre}</b> · ${s.nota}`, 6); }
        }
      }
    },
  };
}
