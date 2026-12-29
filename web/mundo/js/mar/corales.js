// RLR · Isla La Encantada — Ricardo López Reyero
// Los corales, abanicos, esponjas, algas y pastos de la tabla CORALES (especies.js), hechos con código y sin descargar nada.
// Cada pieza se arma una vez y se repite por miles; PIEZA.<id> la detallada, LEJOS.<id> la sencilla que se usa entre la bruma.
// Aquí viven también las herramientas para armar mallas (Malla, tubo, domo, tarjeta), que usa invertebrados.js.
import * as THREE from 'three';
import { sorteo } from '../nucleo/sorteo.js';
import { fbm, sm } from './sitios.js';

const TAU = Math.PI * 2, _RLR = 'Ricardo López Reyero', BLANCO = [1, 1, 1];
export const lin = hex => { const c = new THREE.Color(hex); return [c.r, c.g, c.b]; };
export const por = (c, k) => [c[0] * k, c[1] * k, c[2] * k];

// ── Constructor de mallas ───────────────────────────────────────────────────────────────────
// Por vértice: posición, normal, uv (atlas), color y «aux» = (mece: cuánto lo mueve la corriente, fluo: brillo
// nocturno, roca: 1 = textura de roca por proyección en vez del atlas; negativo = claro de la punta en piezas ya teñidas).
export class Malla {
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
      this.a.push(o.a[k] * esc * mece, o.a[k + 1], o.a[k + 2] || -Math.max(o.c[k], o.c[k + 1], o.c[k + 2]));      // aunque se tiña, la pieza recuerda qué tan clara era esa punta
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
export const AT = { cerebro: 0, poros: 1, rama: 2, latigo: 3, abanico: 4, pluma: 5, esponja: 6, pasto: 7, alga: 8, estrella: 9, liso: 10, coliflor: 11, arbusto: 12, placa: 13, rayas: 14, lunares: 15 };
const MARGEN = 0.03;
/** (u, v) dentro de un dibujo del atlas → uv de la textura. v = 0 abajo. */
export function uvAt(celda, u, v) {
  const col = celda % 4, fil = Math.floor(celda / 4);
  return [(col + MARGEN + u * (1 - 2 * MARGEN)) / 4, 1 - (fil + 1 - MARGEN - v * (1 - 2 * MARGEN)) / 4];
}

export function atlasArrecife(K = 2) {
  const cv = document.createElement('canvas'); cv.width = cv.height = 1024 * K;
  const g = cv.getContext('2d'), S = 256, r = sorteo(4242);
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
  // 3 látigo: varas largas que se abren desde un pie, como candelabro
  en(AT.latigo, () => {
    g.lineCap = 'round';
    const vara = (x, y, a, l, w, n) => { let px = x, py = y; for (let k = 0; k < 9; k++) { a += (-1.57 - a) * 0.10 + (r() - 0.5) * 0.10; const qx = px + Math.cos(a) * l / 9, qy = py + Math.sin(a) * l / 9; if (qx < 6 || qx > S - 6 || qy < 5) break; g.strokeStyle = gris(185 + r() * 60); g.lineWidth = w; g.beginPath(); g.moveTo(px, py); g.lineTo(qx, qy); g.stroke(); for (let j = 0; j < 3; j++) { g.fillStyle = gris(255, 0.9); g.beginPath(); g.arc(px + (r() - 0.5) * w * 1.6, py + (r() - 0.5) * 8, 1.1, 0, 7); g.fill(); } if (n > 0 && k > 0 && k < 6 && r() < 0.55) vara(qx, qy, a + (r() < 0.5 ? -1 : 1) * (0.55 + r() * 0.3), l * (0.8 - k * 0.07), w * 0.86, n - 1); px = qx; py = qy; } };
    for (const a of [-1.57, -1.1, -2.04, -0.7, -2.45, -1.35, -1.8]) vara(S / 2, S - 2, a, 215, 5.6, 2);
  }, true);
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
    for (let i = 0; i < 500; i++) { const a = -r() * Math.PI, d0 = 40 + r() * 125, x = S / 2 + Math.cos(a) * d0, y = S + Math.sin(a) * d0; g.strokeStyle = gris(225, 0.85); g.lineWidth = 0.9; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 16, y + (r() - 0.5) * 16); g.stroke(); }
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
  // 8 sargazo: un tallo con hojitas aserradas y vejigas que lo hacen flotar
  en(AT.alga, () => {
    g.lineCap = 'round';
    for (const [x0, dx, al] of [[0.5, 0.02, 0.97], [0.32, -0.16, 0.8], [0.68, 0.17, 0.84]]) {
      const P = t => [S * (0.5 + (x0 - 0.5) * Math.min(1, t * 3) + dx * t * t), S - S * al * t]; g.strokeStyle = gris(150); g.lineWidth = 3.4; g.beginPath(); g.moveTo(...P(0)); for (let k = 1; k <= 12; k++) g.lineTo(...P(k / 12)); g.stroke();
      for (let k = 0; k < 40; k++) { const t = 0.06 + 0.93 * k / 40, [x, y] = P(t), s = k & 1 ? 1 : -1, a = -0.5 - r() * 0.5, l = 15 + r() * 15; g.save(); g.translate(x, y); g.scale(s, 1); g.rotate(a); g.fillStyle = gris(165 + r() * 85); g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(l * 0.5, -5.5, l, 0); g.quadraticCurveTo(l * 0.5, 5.5, 0, 0); g.fill(); g.restore(); if (r() < 0.42) { g.fillStyle = gris(245); g.beginPath(); g.arc(x + s * 7, y + 4, 3.6, 0, 7); g.fill(); } }
    }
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
  // 12 arbusto: ramitas tupidas y nudosas (gorgonia dorada, coral negro)
  en(AT.arbusto, () => {
    g.lineCap = 'round';
    const rama = (x, y, a, l, w, n) => { const x2 = x + Math.cos(a) * l, y2 = y + Math.sin(a) * l; if (x2 < 6 || x2 > S - 6 || y2 < 6) return; g.strokeStyle = gris(150 + r() * 80); g.lineWidth = w; g.beginPath(); g.moveTo(x, y); g.lineTo(x2, y2); g.stroke(); g.strokeStyle = gris(245, 0.85); g.lineWidth = 1.1; for (let k = 0; k < l / 3.4; k++) { const t = r(), s = r() < 0.5 ? -1 : 1, bx = x + (x2 - x) * t, by = y + (y2 - y) * t; g.beginPath(); g.moveTo(bx, by); g.lineTo(bx - Math.sin(a) * s * (w * 0.5 + 3.4), by + Math.cos(a) * s * (w * 0.5 + 3.4) - 1.5); g.stroke(); }
      if (n <= 0) return; const k = r() < 0.7 ? 2 : 3; for (let i = 0; i < k; i++) rama(x2, y2, a + (i - (k - 1) / 2) * (0.55 + r() * 0.3) + (r() - 0.5) * 0.24 + (-1.57 - a) * 0.12, l * (0.78 + r() * 0.14), Math.max(2, w * 0.8), n - 1); };
    for (const a of [-1.57, -1.0, -2.14]) rama(S / 2, S - 2, a, 46, 7, 6);
  }, true);
  // 13 placa: surcos concéntricos (corales lechuga y de plato)
  en(AT.placa, () => {
    for (let k = 0; k < 30; k++) { g.strokeStyle = gris(k % 2 ? 235 : 135, 0.65); g.lineWidth = 3 + r() * 2; g.beginPath(); g.arc(S / 2, S * 1.05, 14 + k * 9 + r() * 3, 0, 7); g.stroke(); }
    for (let i = 0; i < 200; i++) { const a = -r() * Math.PI; g.strokeStyle = gris(120, 0.25); g.lineWidth = 1; g.beginPath(); g.moveTo(S / 2, S * 1.05); g.lineTo(S / 2 + Math.cos(a) * 300, S * 1.05 + Math.sin(a) * 300); g.stroke(); }
  });
  // 14 rayas a lo largo (aletas, tentáculos)
  en(AT.rayas, () => { for (let x = 0; x < S; x += 6) { g.fillStyle = gris(190 + r() * 60); g.fillRect(x, 0, 6, S); } });

  // 15 lunares: anillos y puntos (langosta, estrella, pulpo)
  en(AT.lunares, () => { g.fillStyle = '#a8a8a8'; g.fillRect(0, 0, S, S); for (let i = 0; i < 420; i++) { g.fillStyle = gris(r() < 0.5 ? 245 : 90, 0.75); g.beginPath(); g.arc(r() * S, r() * S, 1 + r() * 3.2, 0, 7); g.fill(); } });

  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  return t;
}

// ── Herramientas de armado (el pie en el origen, +Y arriba) ─────────────────────────────────────────────────
export function marco(t) {            // dos ejes perpendiculares a una dirección
  const a = Math.abs(t[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
  let bx = t[1] * a[2] - t[2] * a[1], by = t[2] * a[0] - t[0] * a[2], bz = t[0] * a[1] - t[1] * a[0];
  const l = Math.hypot(bx, by, bz); bx /= l; by /= l; bz /= l;
  return [[bx, by, bz], [t[1] * bz - t[2] * by, t[2] * bx - t[0] * bz, t[0] * by - t[1] * bx]];
}
/** Tubo por una lista de puntos {x,y,z,r,c:[rgb],m:mece}. Cierra la punta en pico. */
export function tubo(M, pts, lados, celda, fluo = 0) {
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
export function domo(r, { rx = 0.45, ry = 0.36, rz = 0.45, seg = 9, an = 5, celda = AT.poros, col = [1, 1, 1], amp = 0.1, frec = 2.2, bajo = 0.3, roca = 0, fluo = 0, rep = 1 } = {}, M = new Malla(), cx = 0, cy = 0, cz = 0) {
  const s0 = r() * 90, base = [], dobla = v => rep === 1 ? v : 1 - Math.abs((v * rep) % 2 - 1);      // rep: el dibujo se repite en espejo, para poros más finos
  for (let i = 0; i <= an; i++) {
    const phi = (i / an) * (Math.PI * 0.5 + bajo), fila = [];
    for (let j = 0; j <= seg; j++) {
      const th = (j % seg) / seg * TAU;
      const dx = Math.sin(phi) * Math.cos(th), dy = Math.cos(phi), dz = Math.sin(phi) * Math.sin(th);
      const k = 1 + amp * (fbm(dx * frec + s0 + dy * 1.3, dz * frec - s0 * 0.7 + dy * 0.9, 2) * 2 - 1) * (i === 0 ? 0.4 : 1);
      let nx = dx / rx, ny = dy / ry, nz = dz / rz; const l = Math.hypot(nx, ny, nz);
      const ao = Math.min(1, 0.50 + 0.6 * Math.max(0, dy + 0.1));
      const [u, v] = uvAt(celda, dobla(0.5 + Math.cos(th) * i / an * 0.48), dobla(0.5 + Math.sin(th) * i / an * 0.48));
      fila.push(M.v(cx + dx * rx * k, cy + dy * ry * k, cz + dz * rz * k, nx / l, ny / l, nz / l, u, v, por(col, ao), 0, fluo * Math.max(0, dy), roca));
    }
    base.push(fila);
  }
  for (let i = 0; i < an; i++) for (let j = 0; j < seg; j++) M.cuad(base[i][j], base[i][j + 1], base[i + 1][j + 1], base[i + 1][j]);
  return M;
}

  /** Tarjetas con dibujo recortado: abanicos, plumas, pasto, algas. */
export const tarjeta = (M, { x = 0, y = 0, z = 0, giro = 0, ancho = 0.8, alto = 0.8, cols = 2, filas = 3, celda, col = BLANCO, mece = 0.5, exp = 1.5, inclina = 0, ondula = 0, fluo = 0, nArriba = 0 }) => {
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
};

// ── Las piezas ──────────────────────────────────────────────────────────────────────────────────────────────
/** Dirección k de n repartida parejo en media esfera (espiral de girasol). `abre` 1 = hasta el horizonte. */
const girasol = (k, n, abre = 1) => { const y = 1 - (k + 0.5) / n * abre, q = Math.sqrt(1 - y * y), a = k * 2.39996; return [Math.cos(a) * q, y, Math.sin(a) * q]; };
/** Mata de ramas gruesas y chatas que salen de un centro: así crecen las Pocillopora de Cabo Pulmo. */
function mata(r, { n, R, alza, grueso, punta }) {
  const M = new Malla(); domo(r, { rx: R * 0.62, ry: R * 0.5, rz: R * 0.62, seg: 8, an: 3, celda: AT.rama, col: [0.28, 0.27, 0.25] }, M);
  for (let k = 0; k < n; k++) {
    let [x, y, z] = girasol(k, n, 0.98); const s = 0.84 + r() * 0.28; x += (r() - 0.5) * 0.16; z += (r() - 0.5) * 0.16; y = y * alza + (r() - 0.5) * 0.1;
    const P = (t, q, c) => ({ x: x * R * t, y: Math.max(-0.02, y * R * t) + 0.02, z: z * R * t, r: q, c: [c, c, c] });
    const o = Math.max(0.55, Math.min(1, 0.6 + y * 0.5));
    const filas = tubo(M, [P(0.42, grueso * 0.85, 0.34), P(0.98 * s, grueso * punta, 1.0 * o), P(1.07 * s, grueso * punta * 0.55, 1.28 * o)], 5, AT.rama, 0.3), u = filas.at(-1), c = M.v(x * R * s * 1.09, Math.max(0, y * R * s * 1.09) + 0.02, z * R * s * 1.09, x, y, z, ...uvAt(AT.rama, 0.5, 0.9), por(BLANCO, 1.32 * o), 0, 0.3);
    for (let j = 0; j < 5; j++) M.tri(u[j], u[j + 1], c);
  }
  return M;
}
/** La mata a media distancia: pocas ramas gordas de tres caras; conserva la silueta erizada, que es lo que se reconoce. */
function mataSencilla(r, n, R, alza, q) {
  const M = new Malla();
  for (let k = 0; k < n; k++) {
    const [x, y0, z] = girasol(k, n, 0.96), y = y0 * alza, s = 0.85 + r() * 0.3, [a, b] = marco([x, y0, z]), f = [[], []], g = r() * 2, o = 0.62 + y0 * 0.5;
    [[0.15, 0.55, 0.36], [0.9, 0.8, 0.98]].forEach(([t, w, c], i) => { for (let j = 0; j < 3; j++) { const an = g + j / 3 * TAU, C = Math.cos(an), S = Math.sin(an), nx = a[0] * C + b[0] * S, ny = a[1] * C + b[1] * S, nz = a[2] * C + b[2] * S; f[i].push(M.v(x * R * s * t + nx * q * w, Math.max(0, y * R * s * t + ny * q * w) + 0.02, z * R * s * t + nz * q * w, nx * 0.7 + x * 0.5, ny * 0.7 + y0 * 0.6, nz * 0.7 + z * 0.5, ...uvAt(AT.rama, j / 2, t * 0.9), [c * o, c * o, c * o])); } });
    for (let j = 0; j < 3; j++) M.cuad(f[0][j], f[0][(j + 1) % 3], f[1][(j + 1) % 3], f[1][j]); const pt = M.v(x * R * s * 1.08, Math.max(0, y * R * s * 1.08) + 0.02, z * R * s * 1.08, x, y0, z, ...uvAt(AT.rama, 0.5, 0.95), [1.25 * o, 1.25 * o, 1.25 * o]); for (let j = 0; j < 3; j++) M.tri(f[1][j], f[1][(j + 1) % 3], pt);
  }
  return M;
}
/** Bulto para lo lejano: dos anillos de gajos disparejos y su punta, oscuro abajo, con el dibujo enrollado alrededor. */
export function bulto(r, celda, rx, ry, amp = 0.2, gajos = 4) {
  const M = new Malla(), n = gajos * 2, f = [], g0 = r() * TAU, k0 = 0.5 + r();
  for (const [q, y, c] of [[0.92, 0, 0.34], [1, 0.5, 0.86], [0.55, 0.92, 1.18]]) { const l = []; for (let j = 0; j <= n; j++) { const a = g0 + (j % n) / n * TAU + y * 0.35, s = 1 + amp * (j & 1 ? -0.75 : 0.45) + amp * 0.5 * Math.sin((j % n) * 2.3 * k0 + y * 5), C = Math.cos(a), S = Math.sin(a); l.push(M.v(C * rx * q * s, ry * y * (1 + amp * 0.4 * Math.sin((j % n) * 3.7)), S * rx * q * s, C, 0.2 + y * 1.3, S, ...uvAt(celda, Math.abs(((j / n) * 2) % 2 - 1), 0.04 + y * 0.8), [c, c, c])); } f.push(l); }
  const p = M.v(0, ry, 0, 0, 1, 0, ...uvAt(celda, 0.5, 0.96), [1.2, 1.2, 1.2]);
  for (let i = 0; i < 2; i++) for (let j = 0; j < n; j++) M.cuad(f[i][j], f[i][j + 1], f[i + 1][j + 1], f[i + 1][j]);
  for (let j = 0; j < n; j++) M.tri(f[2][j], f[2][j + 1], p); return M;
}
const tubos = (r, { n, q, h, abre, boca = 0.68 }) => {
  const M = new Malla();
  for (let k = 0; k < n; k++) {
    const a = r() * TAU, d = k ? 0.06 + r() * 0.13 : 0, g = q * (0.75 + r() * 0.5), l = h * (0.5 + r() * 0.6), inc = abre * (0.4 + r()), x = Math.cos(a) * d, z = Math.sin(a) * d, tx = Math.cos(a) * inc * l, tz = Math.sin(a) * inc * l, c = 0.85 + r() * 0.3, C = v => [v, v, v];
    tubo(M, [{ x, y: -0.03, z, r: g * 0.8, c: C(c * 0.5) }, { x: x + tx * 0.5, y: l * 0.55, z: z + tz * 0.5, r: g * 1.08, c: C(c * 0.85) }, { x: x + tx, y: l, z: z + tz, r: g * 0.95, c: C(c * 1.15), f: 1 }, { x: x + tx, y: l + 0.002, z: z + tz, r: g * boca, c: C(c * 0.5) }, { x: x + tx * 0.7, y: l * 0.62, z: z + tz * 0.7, r: g * boca * 0.7, c: C(0.08) }], 7, AT.esponja, 0.3);
  }
  return M;
};
const cartas = (r, n, o) => { const M = new Malla(), g0 = r() * TAU; for (let k = 0; k < n; k++) { const s = k ? o.menor ?? 0.8 + r() * 0.2 : 1, c = 0.9 + r() * 0.2; tarjeta(M, { x: (r() - 0.5) * (o.riega || 0) * k, z: (r() - 0.5) * (o.riega || 0) * k, y: -0.03, giro: g0 + (o.paralelas ? (r() - 0.5) * 0.7 : k * Math.PI / n + (r() - 0.5) * 0.3), inclina: (r() - 0.5) * 0.25, ...o, ancho: o.ancho * s, alto: o.alto * s, col: [c, c, c] }); } return M; };

export const PIEZA = {
  pocilopora: r => mata(r, { n: 24, R: 0.30, alza: 0.86, grueso: 0.040, punta: 1.18 }),
  capitata: r => mata(r, { n: 22, R: 0.42, alza: 1.12, grueso: 0.036, punta: 0.92 }),
  porites: r => { const M = new Malla(); domo(r, { rx: 0.34, ry: 0.2, rz: 0.32, seg: 9, an: 3, celda: AT.poros, amp: 0.2, col: [0.7, 0.7, 0.7] }, M); for (let k = 0; k < 11; k++) { const [x, y, z] = girasol(k, 11, 0.8), q = 0.075 + r() * 0.05, c = 0.8 + y * 0.35; domo(r, { rx: q, ry: q * (1.3 + r() * 0.8), rz: q, seg: 6, an: 3, celda: AT.poros, amp: 0.2, frec: 3, col: [c, c, c], bajo: 0.1 }, M, x * 0.27, 0.05 + y * 0.13, z * 0.25); } return M; },
  pavona: r => { const M = new Malla(); domo(r, { rx: 0.46, ry: 0.34, rz: 0.42, seg: 16, an: 8, celda: AT.poros, rep: 4, amp: 0.3, frec: 2.8 }, M); domo(r, { rx: 0.26, ry: 0.3, rz: 0.26, seg: 11, an: 5, celda: AT.poros, rep: 2, amp: 0.3, frec: 3 }, M, 0.3, 0.02, 0.16); return M; },
  hojas: r => {
    const M = new Malla(), n = 7, seg = 7; domo(r, { rx: 0.24, ry: 0.3, rz: 0.24, seg: 7, an: 3, celda: AT.rama, col: [0.4, 0.4, 0.4] }, M);
    for (let k = 0; k < n; k++) {
      const a0 = k * 2.4 + r() * 0.8, arco = 2.2 + r() * 1.4, R = (0.44 + r() * 0.24) * (1 - 0.4 * k / n), y = 0.04 + k / n * 0.42 + r() * 0.04, s0 = r() * 40, f = [[], [], [], []];
      for (let j = 0; j <= seg; j++) { const t = j / seg, th = a0 + (t - 0.5) * arco, on = 1 + 0.12 * Math.sin(t * 9 + s0), cae = Math.sin(t * Math.PI), cx = Math.cos(th), cz = Math.sin(th), C = v => [v, v, v];
        f[0].push(M.v(cx * 0.08, y, cz * 0.08, 0, 1, 0, ...uvAt(AT.placa, 0.5 + (t - 0.5) * 0.3, 0.04), C(0.5))); f[1].push(M.v(cx * R * 0.62, y + 0.05 + 0.03 * cae, cz * R * 0.62, 0, 1, 0, ...uvAt(AT.placa, 0.5 + (t - 0.5) * 0.7, 0.5), C(0.85)));
        const q = R * on * (0.62 + 0.38 * cae), yy = y + 0.11 + 0.025 * Math.sin(t * 13 + s0); f[2].push(M.v(cx * q, yy, cz * q, cx * 0.3, 1, cz * 0.3, ...uvAt(AT.placa, t, 0.96), C(1.25), 0, 0.3)); f[3].push(M.v(cx * q * 0.97, yy - 0.03, cz * q * 0.97, cx, -0.6, cz, ...uvAt(AT.placa, t, 0.9), C(0.4))); }
      for (let j = 0; j < seg; j++) for (let i = 0; i < 3; i++) M.cuad(f[i][j], f[i][j + 1], f[i + 1][j + 1], f[i + 1][j]);
    }
    return M;
  },
  copa: r => {                                                                        // racimo de copas; de noche abren y brillan
    const M = new Malla(); domo(r, { rx: 0.15, ry: 0.07, rz: 0.15, seg: 8, an: 2, celda: AT.esponja, col: [0.45, 0.4, 0.4] }, M);
    for (let k = 0; k < 15; k++) { const [x, y, z] = girasol(k, 15, 0.85), q = 0.021 + r() * 0.010, l = 0.05 + r() * 0.03, bx = x * 0.12, by = y * 0.055, bz = z * 0.12, P = (t, w, c, f = 0) => ({ x: bx + x * l * t, y: by + (y * 0.8 + 0.25) * l * t, z: bz + z * l * t, r: w, c: Array.isArray(c) ? c : [c, c, c], f }); tubo(M, [P(0, q * 0.9, 0.6), P(0.95, q * 1.05, 1.0, 1), P(1.05, q * 0.72, [1.25, 1.9, 2.4], 1), P(0.7, q * 0.2, 0.35)], 6, AT.liso, 0.8); }
    return M;
  },
  abanico: r => cartas(r, 2, { paralelas: 1, riega: 0.3, menor: 0.6, ancho: 0.95, alto: 0.9, cols: 3, filas: 4, celda: AT.abanico, mece: 0.13, exp: 1.6, fluo: 0.2 }),
  gorgonia: r => cartas(r, 3, { ancho: 0.8, alto: 0.95, cols: 2, filas: 4, celda: AT.latigo, mece: 0.24, exp: 1.5, fluo: 0.2 }),
  muricea: r => cartas(r, 3, { ancho: 0.75, alto: 0.72, cols: 2, filas: 3, celda: AT.arbusto, mece: 0.10, exp: 1.5, fluo: 0.2 }),
  coralNegro: r => cartas(r, 4, { ancho: 1.0, alto: 1.15, cols: 2, filas: 4, celda: AT.arbusto, mece: 0.16, exp: 1.4, nArriba: 0.2 }),
  esponja: r => tubos(r, { n: 7, q: 0.038, h: 0.34, abre: 0.3 }),
  esponjaAzul: r => { const M = tubos(r, { n: 6, q: 0.06, h: 0.12, abre: 0.7, boca: 0.42 }); domo(r, { rx: 0.2, ry: 0.06, rz: 0.18, seg: 9, an: 2, celda: AT.esponja, amp: 0.25, col: [0.8, 0.8, 0.8] }, M); return M; },
  pluma: r => { const M = new Malla(), C = v => [v, v, v]; tubo(M, [{ x: 0, y: -0.05, z: 0, r: 0.028, c: C(0.8) }, { x: 0, y: 0.14, z: 0, r: 0.034, c: C(1) }, { x: 0.02, y: 0.42, z: 0, r: 0.022, c: C(1.05), m: 0.05 }, { x: 0.04, y: 0.6, z: 0, r: 0.006, c: C(1.1), m: 0.1 }], 6, AT.liso, 0.6); for (let k = 0; k < 11; k++) for (const s of [-1, 1]) { const t = k / 10, y = 0.15 + t * 0.4, l = 0.15 * Math.sin(Math.PI * Math.min(1, t * 0.85 + 0.15)) + 0.02, a = M.v(0.01, y, 0, s * 0.4, 0.8, 0.4, ...uvAt(AT.rayas, 0.1, 0.1), C(0.85), 0.03 + t * 0.06, 0.6), b = M.v(0.012, y + 0.045, 0, s * 0.4, 0.8, 0.4, ...uvAt(AT.rayas, 0.9, 0.1), C(0.9), 0.03 + t * 0.06, 0.6), c = M.v(0.01, y + 0.075, s * l, s * 0.2, 1, 0.2, ...uvAt(AT.rayas, 0.8, 0.9), C(1.35), 0.05 + t * 0.07, 1), d = M.v(0.01, y + 0.02, s * l * 0.92, s * 0.2, 1, 0.2, ...uvAt(AT.rayas, 0.2, 0.9), C(1.25), 0.05 + t * 0.07, 1); M.cuad(a, b, c, d); } return M; },
  sargazo: r => cartas(r, 4, { riega: 0.35, ancho: 0.62, alto: 0.95, cols: 1, filas: 5, celda: AT.alga, mece: 0.34, exp: 1.3, ondula: 0.05, nArriba: 0.4 }),
  padina: r => {
    const M = new Malla(), C = v => [v, v, v];
    for (let k = 0; k < 9; k++) { const a = r() * TAU, d = Math.sqrt(r()) * 0.17, R = 0.06 + r() * 0.06, g = r() * TAU, cg = Math.cos(g), sg = Math.sin(g), x0 = Math.cos(a) * d, z0 = Math.sin(a) * d, f = [[], [], []];
      for (let j = 0; j <= 6; j++) { const t = j / 6, th = (t - 0.5) * 3.4, lx = Math.sin(th), ly = Math.cos(th) * 0.8 + 0.25; [[0.12, 0.6], [0.7, 0.95], [1, 1.5]].forEach(([q, c], i) => { const px = lx * R * q, py = ly * R * q, pz = Math.pow(q, 2) * R * (0.35 + 0.35 * Math.abs(lx)); f[i].push(M.v(x0 + px * cg - pz * sg, Math.max(0, py), z0 + px * sg + pz * cg, -sg * 0.6, 0.5, cg * 0.6, ...uvAt(AT.placa, 0.5 + lx * q * 0.45, 0.05 + q * 0.85), C(c), 0.012 * q)); }); }
      for (let j = 0; j < 6; j++) for (let i = 0; i < 2; i++) M.cuad(f[i][j], f[i][j + 1], f[i + 1][j + 1], f[i + 1][j]); }
    return M;
  },
  rodolito: r => { const M = new Malla(); for (let k = 0; k < 9; k++) { const a = r() * TAU, d = Math.sqrt(r()) * 0.42, q = 0.028 + r() * 0.035, c = 0.75 + r() * 0.5; domo(r, { rx: q, ry: q * 0.9, rz: q, seg: 6, an: 3, celda: AT.coliflor, amp: 0.35, frec: 6, col: [c, c, c], bajo: 0.5 }, M, Math.cos(a) * d, q * 0.45, Math.sin(a) * d); } return M; },
  pasto: r => { const M = new Malla(); for (let k = 0; k < 7; k++) { const a = r() * TAU, d = Math.sqrt(r()) * 0.6, c = 0.8 + r() * 0.4; tarjeta(M, { x: Math.cos(a) * d, z: Math.sin(a) * d, y: -0.02, giro: r() * TAU, ancho: 0.55 + r() * 0.25, alto: 0.2 + r() * 0.18, cols: 1, filas: 2, celda: AT.pasto, col: [c, c, c], mece: 0.12, exp: 1.4, nArriba: 0.75 }); } return M; },
  piedra: r => domo(r, { rx: 0.5, ry: 0.34, rz: 0.44, seg: 11, an: 5, amp: 0.36, frec: 2.4, roca: 1, bajo: 0.35 }),
};
/** A media distancia (sólo las que hacen falta) y de lejos: ahí basta un bulto con su color y su textura. */
export const MEDIO = { pocilopora: r => mataSencilla(r, 10, 0.31, 0.86, 0.082), capitata: r => mataSencilla(r, 8, 0.44, 1.12, 0.062) };
export const LEJOS = {
  pocilopora: r => bulto(r, AT.coliflor, 0.30, 0.27, 0.22, 4), capitata: r => bulto(r, AT.rama, 0.38, 0.40, 0.28, 4), porites: r => bulto(r, AT.poros, 0.34, 0.25, 0.22, 3), pavona: r => bulto(r, AT.poros, 0.50, 0.36, 0.12, 3), hojas: r => { const M = bulto(r, AT.placa, 0.32, 0.32, 0.2, 3); for (let k = 0; k < 4; k++) { const a = k * 1.7 + r(), R = 0.6, y = 0.12 + k * 0.1, p = d => [Math.cos(a + d) * R, y + 0.1, Math.sin(a + d) * R], V = (q, u, v, c) => M.v(q[0], q[1], q[2], q[0] * 0.3, 1, q[2] * 0.3, ...uvAt(AT.placa, u, v), [c, c, c]), o = V([0, y, 0], 0.5, 0.05, 0.6), b = [-0.8, -0.28, 0.28, 0.8].map((d, i) => V(p(d), i / 3, 0.95, 1.2)); for (let i = 0; i < 3; i++) M.tri(o, b[i], b[i + 1]); } return M; },
  esponja: r => { const M = new Malla(), C = v => [v, v, v]; for (let k = 0; k < 5; k++) { const a = r() * TAU, d = 0.05 + r() * 0.1, x = Math.cos(a) * d, z = Math.sin(a) * d, l = 0.2 + r() * 0.2; tubo(M, [{ x, y: 0, z, r: 0.034, c: C(0.6) }, { x: x * 1.5, y: l, z: z * 1.5, r: 0.04, c: C(1.1) }, { x: x * 1.5, y: l - 0.01, z: z * 1.5, r: 0.012, c: C(0.12) }], 4, AT.esponja); } return M; },
  padina: r => { const M = new Malla(); for (let k = 0; k < 8; k++) { const a = r() * TAU, d = Math.sqrt(r()) * 0.17, g = r() * TAU, q = 0.075 + r() * 0.05, x = Math.cos(a) * d, z = Math.sin(a) * d, V = (l, y, f, u, v, c) => M.v(x + Math.cos(g) * l * q - Math.sin(g) * f * q, y * q, z + Math.sin(g) * l * q + Math.cos(g) * f * q, 0, 0.9, 0.4, ...uvAt(AT.placa, u, v), [c, c, c]); M.cuad(V(-0.25, 0, 0, 0.4, 0.05, 0.6), V(0.25, 0, 0, 0.6, 0.05, 0.6), V(0.9, 1, 0.6, 0.9, 0.95, 1.4), V(-0.9, 1, 0.6, 0.1, 0.95, 1.4)); } return M; },
  esponjaAzul: r => bulto(r, AT.esponja, 0.2, 0.12, 0.45, 3), copa: r => bulto(r, AT.coliflor, 0.15, 0.10, 0.3, 3),
  rodolito: r => { const M = new Malla(); for (let k = 0; k < 4; k++) { const a = r() * TAU, d = Math.sqrt(r()) * 0.42, q = 0.035 + r() * 0.035; domo(r, { rx: q, ry: q, rz: q, seg: 4, an: 2, celda: AT.coliflor, amp: 0.2 }, M, Math.cos(a) * d, q * 0.4, Math.sin(a) * d); } return M; }, piedra: r => domo(r, { rx: 0.5, ry: 0.34, rz: 0.44, seg: 6, an: 3, amp: 0.36, frec: 2.4, roca: 1, bajo: 0.35 }),
};
/** Pináculo: moles de piedra apiladas con su jardín encima, para que la pared tenga torres. Devuelve la detallada y la sencilla. */
export function pinaculo(r, COL) {
  const moles = [[0, 0.2, 0, 1.45, 2.3, 1.35], [0.3, 2.0, 0.1, 1.05, 1.6, 1.0], [-0.15, 3.3, 0, 0.72, 1.05, 0.7], [1.25, 0.1, -0.6, 0.95, 1.2, 0.9], [-1.1, 0, 0.7, 0.8, 0.9, 0.85]], lista = [];
  const q = new THREE.Quaternion(), qg = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), nrm = new THREE.Vector3(), pos = new THREE.Vector3();
  for (let k = 0; k < 64; k++) {
    r.en('jardín del pináculo', k); const mi = Math.floor(r() * moles.length), [x, y, z, rx, ry, rz] = moles[mi], phi = 0.08 + r() * 1.5, th = r() * TAU, dx = Math.sin(phi) * Math.cos(th), dy = Math.cos(phi), dz = Math.sin(phi) * Math.sin(th);
    pos.set(x + dx * rx * 0.97, y + dy * ry * 0.97, z + dz * rz * 0.97); if (pos.y < 0.2 || moles.some((o, j) => j !== mi && ((pos.x - o[0]) / o[3]) ** 2 + ((pos.y - o[1]) / o[4]) ** 2 + ((pos.z - o[2]) / o[5]) ** 2 < 0.86)) continue;
    nrm.set(dx / rx, dy / ry, dz / rz).normalize(); const lado = nrm.y < 0.6, op = lado ? ['abanico', 'abanico', 'abanico', 'copa', 'copa', 'hojas', 'esponja', 'gorgonia', 'coralNegro'] : ['pocilopora', 'pocilopora', 'pocilopora', 'porites', 'capitata', 'gorgonia', 'muricea'], tipo = op[Math.floor(r() * op.length)], cs = COL[tipo].colores;
    if (tipo !== 'copa') nrm.set(nrm.x, nrm.y + (lado ? 0.6 : 0.2), nrm.z).normalize(); q.setFromUnitVectors(Y, nrm).multiply(qg.setFromAxisAngle(Y, r() * TAU));
    lista.push({ tipo, k, tinte: lin(cs[Math.floor(r() * cs.length)]), m: new THREE.Matrix4().compose(pos, q, new THREE.Vector3().setScalar((COL[tipo].esc[0] + r() * 0.5) * (tipo === 'copa' ? 1.6 : 0.9))) });
  }
  const arma = baja => { const M = new Malla(); moles.forEach(([x, y, z, rx, ry, rz], i) => domo(r.en('mole', i), { rx, ry, rz, seg: baja ? 8 : 16, an: baja ? 4 : 8, amp: 0.3, frec: 2, roca: 1, bajo: 0.42 }, M, x, y, z)); for (const c of lista) if (!baja || c.tipo !== 'copa') M.une(((baja && LEJOS[c.tipo]) || PIEZA[c.tipo])(r.en('pieza', c.k)), c.m, c.tinte); return M; };
  return { cerca: arma(false), lejos: arma(true) };
}
export { _RLR };
