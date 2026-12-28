// RLR · Isla La Encantada — Ricardo López Reyero
// Flora hecha con código. Aquí vive el JARDÍN BOTÁNICO de la isla: cada especie es una función que arma su
// malla (tronco, ramas, hojas, flores y frutos) y devuelve dos versiones: «cerca» (todo el detalle, se mece con
// el viento) y «lejos» (silueta de pocos triángulos para ver la selva entera).
// Todas las hojas, cortezas, pétalos y racimos se pintan en UN solo lienzo (atlas): toda la flora comparte un
// material, así cada especie cuesta una sola llamada de dibujo. No se descarga ni una imagen.
// Para cambiar una planta: su pintor (pinta…) o su función (palma, arbol, platanera, hibisco…) más abajo.
// Para cambiar DÓNDE crece: capa_vegetacion.js.
import * as THREE from 'three';

// ── Azar determinista ───────────────────────────────────────────────────────────────────────
export function azarDe(semilla) {
  let s = semilla >>> 0 || 1;
  return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const lerp = (a, b, t) => a + (b - a) * t;
const rango = (r, [a, b]) => a + r() * (b - a);
const mez = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
const por = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const rgb = (r, g, b, k = 1) => `rgb(${Math.max(0, Math.min(255, r * k)) | 0},${Math.max(0, Math.min(255, g * k)) | 0},${Math.max(0, Math.min(255, b * k)) | 0})`;

// ── Atlas: todas las texturas de la flora en un lienzo ──────────────────────────────────────
const TILES = {};
const DEFS = [];
const tile = (nombre, w, h, fondo, pinta) => DEFS.push({ nombre, w, h, fondo, pinta });

/** Una hoja con degradado, media lámina en sombra (el pliegue) y nervio central. Base en (x, y), punta a `L`. */
function hojaP(g, x, y, L, A, ang, c1, c2, nervio = 'rgba(205,225,140,0.45)', punta = 0.75) {
  g.save(); g.translate(x, y); g.rotate(ang);
  const gr = g.createLinearGradient(0, 0, L, 0);
  gr.addColorStop(0, c1); gr.addColorStop(1, c2);
  g.fillStyle = gr;
  g.beginPath(); g.moveTo(0, 0);
  g.bezierCurveTo(L * 0.25, -A, L * punta, -A * 0.85, L, 0);
  g.bezierCurveTo(L * punta, A * 0.85, L * 0.25, A, 0, 0); g.fill();
  g.fillStyle = 'rgba(0,0,0,0.14)';
  g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(L * 0.25, A, L * punta, A * 0.85, L, 0); g.closePath(); g.fill();
  if (nervio) { g.strokeStyle = nervio; g.lineWidth = Math.max(0.8, A * 0.09); g.beginPath(); g.moveTo(0, 0); g.lineTo(L * 0.95, 0); g.stroke(); }
  g.restore();
}

/** Ramillete: ramitas que salen del centro con hojas alternas; las de atrás más oscuras (sombra interior). */
function pintaRamillete(semilla, { hojas = 74, L = [30, 45], A = [9, 14], base = [40, 92, 32], claro = [104, 152, 60], punta = 0.75, ramas = 6, nervio }) {
  return (g, w) => {
    const r = azarDe(semilla), c = w / 2, lista = [];
    g.strokeStyle = 'rgb(66,54,34)'; g.lineWidth = 2.5; g.lineCap = 'round';
    for (let b = 0; b < ramas; b++) {
      const a0 = b / ramas * 6.283 + r() * 0.6, n = Math.round(hojas * 0.7 / ramas);
      g.beginPath(); g.moveTo(c, c); g.lineTo(c + Math.cos(a0) * 0.30 * w, c + Math.sin(a0) * 0.30 * w); g.stroke();
      for (let i = 0; i < n; i++) {
        const t = (i + 0.5) / n, d = (0.05 + 0.26 * t) * w, a = a0 + (r() - 0.5) * 0.3, lado = i % 2 ? 1 : -1;
        lista.push({ x: c + Math.cos(a) * d, y: c + Math.sin(a) * d, ang: a + lado * (0.45 + r() * 0.55), L: rango(r, L), A: rango(r, A), k: 0.25 + 0.75 * r() * (0.5 + 0.5 * t) });
      }
    }
    for (let i = 0; i < hojas * 0.3; i++) { const a = r() * 6.283, d = Math.sqrt(r()) * 0.2 * w; lista.push({ x: c + Math.cos(a) * d, y: c + Math.sin(a) * d, ang: r() * 6.283, L: rango(r, L), A: rango(r, A), k: r() }); }
    lista.sort((p, q) => p.k - q.k);
    for (const h of lista) {
      const k = 0.52 + 0.48 * h.k, m = mez(base, claro, h.k);
      hojaP(g, h.x, h.y, h.L, h.A, h.ang, rgb(base[0], base[1], base[2], k * 0.8), rgb(m[0], m[1], m[2], k), nervio, punta);
    }
  };
}

// Fronda de palma: raquis al centro y folíolos afilados a los dos lados (base a la izquierda, punta a la derecha)
tile('fronda', 1024, 256, [50, 100, 34], (g, w, h) => {
  const r = azarDe(11), cy = h / 2, N = 58;
  for (let pasada = 0; pasada < 2; pasada++) for (let i = 0; i < N; i++) {
    const t = (i + (pasada ? 0.5 : 0)) / N, x = 0.07 * w + t * 0.90 * w;
    const l = h * 0.48 * Math.pow(Math.sin(Math.PI * (0.07 + 0.88 * t)), 0.5) * (0.84 + r() * 0.16);
    for (const s of [-1, 1]) {
      const k = r(), q = r(), av = l * (0.42 + 0.28 * t);
      if (q < 0.04) continue;
      const px = x + av + r() * 6, py = cy + s * l * (0.92 + r() * 0.07), ab = 5.4 - t * 2.4;
      const b = pasada ? [62 + k * 50, 120 + k * 50, 34 + k * 26] : [32 + k * 24, 76 + k * 30, 22 + k * 14];
      const gr = g.createLinearGradient(x, cy, px, py);
      gr.addColorStop(0, rgb(b[0], b[1], b[2], 0.78)); gr.addColorStop(0.7, rgb(b[0], b[1], b[2])); gr.addColorStop(1, rgb(b[0] + 46, b[1] + 22, b[2] + 4));
      g.fillStyle = gr;
      g.beginPath(); g.moveTo(x - ab, cy);
      g.quadraticCurveTo(x + av * 0.3 - ab * 0.4, cy + s * l * 0.6, px, py);
      g.quadraticCurveTo(x + av * 0.3 + ab * 1.7, cy + s * l * 0.5, x + ab, cy);
      g.fill();
    }
  }
  g.fillStyle = 'rgb(146,154,76)';
  g.beginPath(); g.moveTo(0, cy - 6); g.lineTo(w * 0.975, cy - 1); g.lineTo(w * 0.975, cy + 1); g.lineTo(0, cy + 6); g.fill();
  g.fillStyle = 'rgba(60,70,30,0.35)'; g.fillRect(0, cy + 1, w * 0.9, 2);
});

tile('ramaAncha', 256, 256, [40, 90, 32], pintaRamillete(23, { hojas: 78, L: [34, 46], A: [8, 12], base: [34, 86, 30], claro: [98, 148, 56], punta: 0.7 }));
tile('ramaChica', 256, 256, [42, 94, 34], pintaRamillete(29, { hojas: 170, L: [16, 25], A: [6, 9.5], base: [30, 84, 30], claro: [92, 150, 58], ramas: 9, punta: 0.65 }));
tile('ramaGrande', 256, 256, [40, 92, 34], pintaRamillete(37, { hojas: 46, L: [38, 46], A: [16, 23], base: [36, 96, 36], claro: [112, 160, 66], ramas: 5, punta: 0.62 }));

// Follaje fino (flamboyán, jacaranda): hojas compuestas, como plumas
tile('ramaFina', 256, 256, [58, 112, 40], (g, w) => {
  const r = azarDe(43), c = w / 2;
  for (let pasada = 0; pasada < 2; pasada++) for (let b = 0; b < 9; b++) {
    const a0 = b / 9 * 6.283 + r() * 0.5 + pasada * 0.35, largo = (0.34 + r() * 0.12) * w, k = pasada ? 1 : 0.62;
    const cx = Math.cos(a0), cy = Math.sin(a0);
    g.strokeStyle = rgb(86, 96, 44, k); g.lineWidth = 1.6; g.beginPath(); g.moveTo(c, c); g.lineTo(c + cx * largo, c + cy * largo); g.stroke();
    for (let i = 1; i <= 11; i++) {
      const t = i / 11, x = c + cx * largo * t, y = c + cy * largo * t, l = 0.10 * w * Math.sin(Math.PI * (0.12 + 0.8 * t));
      for (const s of [-1, 1]) { const v = r(); hojaP(g, x, y, l, 3.6, a0 + s * (1.05 - 0.2 * t), rgb(52 + v * 20, 108 + v * 24, 34, k), rgb(92 + v * 30, 150 + v * 20, 50, k), null, 0.6); }
    }
  }
});

// Masa de flores (blanca: el color lo pone cada especie): buganvilia, flamboyán, jacaranda, primavera
tile('florMasa', 256, 256, [150, 150, 150], (g, w) => {
  const r = azarDe(91), c = w / 2, fl = [];
  for (let i = 0; i < 170; i++) { const a = r() * 6.283, d = Math.pow(r(), 0.62) * 0.405 * w; fl.push({ x: c + Math.cos(a) * d, y: c + Math.sin(a) * d, R: 7 + r() * 7, v: 120 + r() * 135, a: r() * 6.283 }); }
  fl.sort((p, q) => p.v - q.v);
  for (const f of fl) {
    for (let p = 0; p < 3; p++) {
      const ap = f.a + p * 2.094;
      g.fillStyle = rgb(f.v, f.v, f.v, 0.86 + 0.14 * (p / 2));
      g.beginPath(); g.ellipse(f.x + Math.cos(ap) * f.R * 0.42, f.y + Math.sin(ap) * f.R * 0.42, f.R * 0.62, f.R * 0.42, ap, 0, 6.283); g.fill();
    }
    g.fillStyle = rgb(f.v, f.v, f.v, 0.6); g.beginPath(); g.arc(f.x, f.y, f.R * 0.14, 0, 6.283); g.fill();
  }
});

tile('monstera', 256, 256, [30, 92, 38], (g, w) => {
  const r = azarDe(47), cy = w / 2;
  const forma = () => {
    g.beginPath(); g.moveTo(0.20 * w, cy);
    g.bezierCurveTo(0.02 * w, cy - 0.28 * w, 0.26 * w, cy - 0.50 * w, 0.60 * w, cy - 0.40 * w);
    g.bezierCurveTo(0.84 * w, cy - 0.30 * w, 0.97 * w, cy - 0.12 * w, 0.985 * w, cy);
    g.bezierCurveTo(0.97 * w, cy + 0.12 * w, 0.84 * w, cy + 0.30 * w, 0.60 * w, cy + 0.40 * w);
    g.bezierCurveTo(0.26 * w, cy + 0.50 * w, 0.02 * w, cy + 0.28 * w, 0.20 * w, cy);
  };
  const gr = g.createLinearGradient(0, 0, w, w);
  gr.addColorStop(0, 'rgb(24,84,34)'); gr.addColorStop(0.55, 'rgb(46,120,50)'); gr.addColorStop(1, 'rgb(30,96,40)');
  g.fillStyle = gr; forma(); g.fill();
  g.save(); forma(); g.clip();
  g.fillStyle = 'rgba(0,0,0,0.12)'; g.fillRect(0, cy, w, w);
  g.strokeStyle = 'rgba(170,210,120,0.5)'; g.lineWidth = 1.6;
  const venas = [];
  for (let i = 0; i < 7; i++) { const x = (0.26 + i * 0.095) * w; for (const s of [-1, 1]) { venas.push([x, s]); g.beginPath(); g.moveTo(x, cy); g.quadraticCurveTo(x + 0.06 * w, cy + s * 0.2 * w, x + 0.16 * w, cy + s * 0.5 * w); g.stroke(); } }
  g.restore();
  g.globalCompositeOperation = 'destination-out';
  for (const [x, s] of venas) {                                           // rajas del borde hacia el nervio y agujeros
    const q = 0.16 + r() * 0.12;
    g.beginPath(); g.moveTo(x + 0.10 * w, cy + s * 0.52 * w); g.lineTo(x + 0.045 * w + 0.03 * w, cy + s * q * w); g.lineTo(x + 0.135 * w, cy + s * 0.52 * w); g.fill();
    if (r() < 0.6) { g.beginPath(); g.ellipse(x + 0.035 * w, cy + s * 0.075 * w, 0.022 * w, 0.011 * w, s * 1.1, 0, 6.283); g.fill(); }
  }
  g.globalCompositeOperation = 'source-over';
  g.strokeStyle = 'rgb(176,206,120)'; g.lineWidth = 3.5; g.beginPath(); g.moveTo(0, cy); g.lineTo(0.95 * w, cy); g.stroke();
});

tile('hojaPapaya', 256, 256, [50, 112, 40], (g, w) => {
  const r = azarDe(53), px = 0.24 * w, cy = w / 2;
  for (let i = 0; i < 7; i++) {
    const a = (-1.95 + i * 0.65) + (r() - 0.5) * 0.08, L = (0.50 + 0.22 * Math.cos(a * 0.8)) * w, v = r();
    const c1 = rgb(40 + v * 16, 100 + v * 20, 34), c2 = rgb(84 + v * 20, 146 + v * 16, 52);
    for (const s of [-1, 1]) hojaP(g, px + Math.cos(a) * L * 0.42, cy + Math.sin(a) * L * 0.42, L * 0.40, L * 0.075, a + s * 0.62, c1, c2, 'rgba(200,220,140,0.4)', 0.55);
    hojaP(g, px, cy, L, L * 0.105, a, c1, c2, 'rgba(210,226,150,0.6)', 0.6);
  }
  g.strokeStyle = 'rgb(170,196,110)'; g.lineWidth = 4; g.beginPath(); g.moveTo(0, cy); g.lineTo(px, cy); g.stroke();
});

// Hoja de platanera (y de heliconia / ave del paraíso): lámina con venas y rasgaduras del viento
tile('platano', 512, 160, [56, 124, 38], (g, w, h) => {
  const r = azarDe(41), cy = h / 2, A = h * 0.47;
  const forma = () => { g.beginPath(); g.moveTo(w * 0.10, cy); g.bezierCurveTo(w * 0.16, cy - A * 1.28, w * 0.82, cy - A * 1.12, w - 5, cy); g.bezierCurveTo(w * 0.82, cy + A * 1.12, w * 0.16, cy + A * 1.28, w * 0.10, cy); };
  const gr = g.createLinearGradient(0, 0, 0, h);
  gr.addColorStop(0, 'rgb(50,116,34)'); gr.addColorStop(0.48, 'rgb(92,160,52)'); gr.addColorStop(0.52, 'rgb(70,140,44)'); gr.addColorStop(1, 'rgb(42,104,32)');
  g.fillStyle = gr; forma(); g.fill();
  g.save(); forma(); g.clip();
  for (let x = w * 0.1; x < w; x += 6) {
    g.strokeStyle = r() < 0.5 ? 'rgba(22,66,16,0.22)' : 'rgba(160,206,96,0.20)'; g.lineWidth = 1.2;
    for (const s of [-1, 1]) { g.beginPath(); g.moveTo(x, cy); g.quadraticCurveTo(x + 9, cy + s * A * 0.5, x + 24, cy + s * A * 1.2); g.stroke(); }
  }
  g.restore();
  g.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < 7; i++) { const x = w * (0.22 + r() * 0.68), s = r() < 0.5 ? -1 : 1; g.beginPath(); g.moveTo(x + 22, cy + s * A * 1.3); g.lineTo(x + 5, cy + s * A * (0.12 + r() * 0.3)); g.lineTo(x + 29, cy + s * A * 1.3); g.fill(); }
  g.globalCompositeOperation = 'source-over';
  g.fillStyle = 'rgb(172,204,104)'; g.beginPath(); g.moveTo(0, cy - 4); g.lineTo(w - 10, cy - 0.8); g.lineTo(w - 10, cy + 0.8); g.lineTo(0, cy + 4); g.fill();
});

tile('helecho', 512, 128, [60, 124, 44], (g, w, h) => {
  const r = azarDe(59), cy = h / 2, N = 36;
  for (let i = 0; i < N; i++) {
    const t = (i + 0.5) / N, x = 0.04 * w + t * 0.93 * w, l = h * 0.46 * Math.pow(Math.sin(Math.PI * (0.04 + 0.93 * t)), 0.7) * (1 - 0.25 * t), v = r();
    for (const s of [-1, 1]) hojaP(g, x, cy, l, 5.2 - 1.6 * t, s * (1.22 - 0.25 * t), rgb(46 + v * 18, 106 + v * 22, 34), rgb(104 + v * 26, 166 + v * 18, 62), 'rgba(40,80,26,0.35)', 0.6);
  }
  g.strokeStyle = 'rgb(96,110,48)'; g.lineWidth = 2.6; g.beginPath(); g.moveTo(0, cy); g.lineTo(w * 0.97, cy); g.stroke();
});

// Mata de pasto: hojas que salen de la orilla de abajo
tile('pasto', 256, 128, [56, 100, 34], (g, w, h) => {
  const r = azarDe(61);
  for (let i = 0; i < 64; i++) {
    const x0 = w * (0.5 + (r() + r() + r() - 1.5) * 0.30), largo = h * (0.45 + r() * 0.52), cae = (x0 - w / 2) / (w / 2) * 0.55 + (r() - 0.5) * 0.5, ab = 3.2 + r() * 2.4, v = i / 64 * 0.6 + r() * 0.4;
    const xt = x0 + cae * largo * 0.8, yt = h - largo;
    const gr = g.createLinearGradient(x0, h, xt, yt);
    gr.addColorStop(0, rgb(34 + v * 20, 74 + v * 26, 22 + v * 8)); gr.addColorStop(1, rgb(108 + v * 50, 152 + v * 40, 56 + v * 20));
    g.fillStyle = gr;
    g.beginPath(); g.moveTo(x0 - ab, h); g.quadraticCurveTo(x0 + cae * largo * 0.25 - ab * 0.5, h - largo * 0.6, xt, yt); g.quadraticCurveTo(x0 + cae * largo * 0.25 + ab, h - largo * 0.55, x0 + ab, h); g.fill();
  }
});

tile('pastoAlto', 128, 256, [70, 110, 40], (g, w, h) => {
  const r = azarDe(67);
  for (let i = 0; i < 34; i++) {
    const x0 = w * (0.5 + (r() - 0.5) * 0.22), largo = h * (0.55 + r() * 0.36), cae = (r() - 0.5) * 0.9, v = r();
    const xt = Math.max(4, Math.min(w - 4, x0 + cae * largo * 0.5)), yt = h - largo;
    const gr = g.createLinearGradient(x0, h, xt, yt);
    gr.addColorStop(0, rgb(46 + v * 20, 88 + v * 24, 28)); gr.addColorStop(1, rgb(128 + v * 40, 164 + v * 30, 70));
    g.fillStyle = gr;
    g.beginPath(); g.moveTo(x0 - 2.6, h); g.quadraticCurveTo(x0 - 2, h - largo * 0.7, xt, yt); g.quadraticCurveTo(x0 + 3, h - largo * 0.6, x0 + 2.6, h); g.fill();
  }
  for (let i = 0; i < 6; i++) {                                           // espigas plumosas
    const x0 = w * (0.5 + (r() - 0.5) * 0.12), xt = w * (0.16 + i * 0.136 + r() * 0.04), yt = 26 + r() * 40;
    g.strokeStyle = 'rgb(150,150,90)'; g.lineWidth = 1.4; g.beginPath(); g.moveTo(x0, h); g.quadraticCurveTo(x0, h * 0.5, xt, yt + 30); g.stroke();
    for (let k = 0; k < 26; k++) { const t = k / 26; g.strokeStyle = `rgba(${226 + r() * 26 | 0},${196 + r() * 30 | 0},${170 + r() * 30 | 0},0.9)`; g.lineWidth = 1.5; g.beginPath(); g.moveTo(xt, yt + 34 - t * 44); g.lineTo(xt + (r() - 0.5) * 15 * Math.sin(Math.PI * t), yt + 26 - t * 44); g.stroke(); }
  }
});

tile('racimoDatil', 128, 256, [190, 120, 40], (g, w, h) => {
  const r = azarDe(71);
  g.strokeStyle = 'rgb(214,150,52)'; g.lineWidth = 5; g.beginPath(); g.moveTo(w / 2, 0); g.lineTo(w / 2, 34); g.stroke();
  for (let i = 0; i < 20; i++) {
    const xf = w * (0.08 + r() * 0.84), yf = h * (0.62 + r() * 0.36), xm = (w / 2 + xf) / 2 + (xf - w / 2) * 0.35;
    g.strokeStyle = 'rgb(210,146,50)'; g.lineWidth = 1.8; g.beginPath(); g.moveTo(w / 2, 30); g.quadraticCurveTo(xm, 54, xf, yf); g.stroke();
    for (let k = 0; k < 13; k++) {
      const t = 0.3 + 0.7 * k / 13, u = 1 - t, x = u * u * (w / 2) + 2 * u * t * xm + t * t * xf + (r() - 0.5) * 6, y = u * u * 30 + 2 * u * t * 54 + t * t * yf, v = r();
      g.fillStyle = v < 0.5 ? rgb(226, 150 + v * 60, 40) : v < 0.85 ? rgb(190, 100, 34) : rgb(104, 50, 26);
      g.beginPath(); g.ellipse(x, y, 3.6, 5.6, 0, 0, 6.283); g.fill();
      g.fillStyle = 'rgba(255,240,190,0.4)'; g.beginPath(); g.ellipse(x - 1, y - 1.6, 1.1, 1.8, 0, 0, 6.283); g.fill();
    }
  }
});

function cortezaP(semilla, base, f) {
  return (g, w, h) => {
    const r = azarDe(semilla);
    g.fillStyle = rgb(base[0], base[1], base[2]); g.fillRect(-8, -8, w + 16, h + 16);
    for (let i = 0; i < 380; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '30,22,14' : '236,220,196'},${0.03 + r() * 0.07})`; g.fillRect(r() * w, r() * h, 1.5 + r() * 2.5, 8 + r() * 46); }
    f(g, w, h, r);
  };
}
tile('palma', 64, 256, [140, 126, 106], cortezaP(71, [140, 126, 106], (g, w, h, r) => {
  for (let y = 4; y < h; y += 15 + r() * 4) {
    g.strokeStyle = `rgba(62,48,36,${0.34 + r() * 0.2})`; g.lineWidth = 1.6 + r() * 1.4; g.beginPath(); g.moveTo(-4, y); g.bezierCurveTo(w * 0.3, y + r() * 5 - 2, w * 0.7, y + r() * 5 - 2, w + 4, y); g.stroke();
    g.strokeStyle = 'rgba(226,212,188,0.22)'; g.lineWidth = 1.2; g.beginPath(); g.moveTo(-4, y + 3); g.lineTo(w + 4, y + 3); g.stroke();
  }
}));
tile('rugosa', 64, 256, [94, 74, 56], cortezaP(73, [94, 74, 56], (g, w, h, r) => {
  for (let i = 0; i < 90; i++) {
    const x = r() * w, y = r() * h, l = 24 + r() * 70;
    g.strokeStyle = `rgba(36,26,18,${0.28 + r() * 0.3})`; g.lineWidth = 1.2 + r() * 2.2; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + r() * 6 - 3, y + l * 0.3, x + r() * 6 - 3, y + l * 0.7, x + r() * 4 - 2, y + l); g.stroke();
    g.strokeStyle = 'rgba(176,150,120,0.16)'; g.lineWidth = 1; g.beginPath(); g.moveTo(x + 2.5, y); g.lineTo(x + 2.5, y + l); g.stroke();
  }
  for (let i = 0; i < 8; i++) { g.fillStyle = `rgba(${150 + r() * 30 | 0},${166 + r() * 20 | 0},${128 + r() * 20 | 0},0.14)`; g.beginPath(); g.ellipse(r() * w, r() * h, 5 + r() * 9, 4 + r() * 8, r() * 3, 0, 6.283); g.fill(); }
}));
tile('lisa', 64, 256, [170, 164, 150], cortezaP(79, [170, 164, 150], (g, w, h, r) => {
  for (let i = 0; i < 26; i++) { const v = r(); g.fillStyle = v < 0.4 ? 'rgba(226,222,208,0.25)' : v < 0.8 ? 'rgba(112,104,92,0.2)' : 'rgba(120,140,96,0.22)'; g.beginPath(); g.ellipse(r() * w, r() * h, 6 + r() * 14, 8 + r() * 22, r() * 3, 0, 6.283); g.fill(); }
  for (let i = 0; i < 30; i++) { g.fillStyle = 'rgba(70,60,50,0.3)'; g.fillRect(r() * w, r() * h, 5 + r() * 9, 1.2); }
}));
tile('tallo', 64, 256, [100, 136, 60], cortezaP(83, [100, 136, 60], (g, w, h, r) => {
  for (let i = 0; i < 46; i++) { g.fillStyle = r() < 0.5 ? 'rgba(176,206,110,0.22)' : 'rgba(40,74,26,0.2)'; g.fillRect(r() * w, 0, 1.5 + r() * 3, h); }
  for (let i = 0; i < 12; i++) { g.fillStyle = 'rgba(116,84,50,0.3)'; g.beginPath(); g.ellipse(r() * w, r() * h, 4 + r() * 8, 8 + r() * 24, 0, 0, 6.283); g.fill(); }
}));

// Pétalo blanco (el color lo da el vértice): base a la izquierda, punta redonda a la derecha
tile('petalo', 128, 64, [236, 236, 236], (g, w, h) => {
  const cy = h / 2, gr = g.createLinearGradient(0, 0, w, 0);
  gr.addColorStop(0, 'rgb(150,150,150)'); gr.addColorStop(0.45, 'rgb(232,232,232)'); gr.addColorStop(1, 'rgb(255,255,255)');
  g.fillStyle = gr;
  g.beginPath(); g.moveTo(3, cy); g.bezierCurveTo(w * 0.3, cy - h * 0.2, w * 0.62, cy - h * 0.62, w * 0.92, cy - h * 0.30);
  g.bezierCurveTo(w * 1.02, cy - h * 0.1, w * 1.02, cy + h * 0.1, w * 0.92, cy + h * 0.30); g.bezierCurveTo(w * 0.62, cy + h * 0.62, w * 0.3, cy + h * 0.2, 3, cy); g.fill();
  g.strokeStyle = 'rgba(120,120,120,0.22)'; g.lineWidth = 1;
  for (let i = -3; i <= 3; i++) { g.beginPath(); g.moveTo(6, cy); g.quadraticCurveTo(w * 0.5, cy + i * h * 0.1, w * 0.9, cy + i * h * 0.12); g.stroke(); }
});
tile('orquidea', 96, 96, [236, 210, 236], (g, w) => {
  const c = w / 2;
  for (const a of [-1.571, 0.52, 2.62]) hojaP(g, c, c, w * 0.44, w * 0.085, a, 'rgb(214,186,220)', 'rgb(246,232,248)', 'rgba(170,120,180,0.4)', 0.6);
  for (const a of [-0.45, 3.59]) hojaP(g, c, c, w * 0.42, w * 0.17, a, 'rgb(226,196,232)', 'rgb(255,246,255)', 'rgba(170,120,180,0.35)', 0.6);
  hojaP(g, c, c - 2, w * 0.3, w * 0.14, 1.571, 'rgb(150,20,110)', 'rgb(226,70,170)', 'rgba(255,220,120,0.7)', 0.55);
  g.fillStyle = 'rgb(255,214,70)'; g.beginPath(); g.arc(c, c, w * 0.045, 0, 6.283); g.fill();
});
tile('florChica', 64, 64, [240, 240, 240], (g, w) => {
  const c = w / 2;
  for (let i = 0; i < 5; i++) { const a = i * 1.2566 - 1.571; g.fillStyle = i % 2 ? 'rgb(246,246,246)' : 'rgb(226,226,226)'; g.beginPath(); g.ellipse(c + Math.cos(a) * w * 0.24, c + Math.sin(a) * w * 0.24, w * 0.23, w * 0.16, a, 0, 6.283); g.fill(); }
  g.fillStyle = 'rgb(255,214,90)'; g.beginPath(); g.arc(c, c, w * 0.1, 0, 6.283); g.fill();
});
tile('liso', 32, 32, [244, 244, 244], (g, w, h) => {
  const r = azarDe(97);
  g.fillStyle = 'rgb(244,244,244)'; g.fillRect(-8, -8, w + 16, h + 16);
  for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '0,0,0' : '255,255,255'},0.05)`; g.fillRect(r() * w, r() * h, 2, 2); }
});

function construyeAtlas(k) {
  const W = 2048, H = 1024, MG = 6;
  const cv = document.createElement('canvas');
  cv.width = W * k; cv.height = H * k;
  const g = cv.getContext('2d', { willReadFrequently: true });
  let x = 0, y = 0, hf = 0;
  const rects = [];
  for (const d of [...DEFS].sort((a, b) => b.h - a.h)) {
    if (x + d.w + 2 * MG > W) { x = 0; y += hf; hf = 0; }
    rects.push({ d, x: x + MG, y: y + MG });
    x += d.w + 2 * MG; hf = Math.max(hf, d.h + 2 * MG);
  }
  if (y + hf > H) console.warn('[flora] el atlas no cabe:', y + hf, '>', H);
  for (const r of rects) {
    g.save(); g.setTransform(k, 0, 0, k, r.x * k, r.y * k);
    g.beginPath(); g.rect(0, 0, r.d.w, r.d.h); g.clip();
    r.d.pinta(g, r.d.w, r.d.h);
    g.restore();
    TILES[r.d.nombre] = [(r.x + 0.75) / W, (r.y + 0.75) / H, (r.d.w - 1.5) / W, (r.d.h - 1.5) / H];
  }
  // Lo transparente se rellena con el color de su hoja (sin alfa): así los bordes no salen negros al filtrar
  const img = g.getImageData(0, 0, W * k, H * k), px = img.data, ancho = W * k;
  for (const r of rects) {
    const [fr, fg, fb] = r.d.fondo, x0 = Math.round((r.x - MG) * k), x1 = Math.round((r.x + r.d.w + MG) * k), y0 = Math.round((r.y - MG) * k), y1 = Math.round((r.y + r.d.h + MG) * k);
    for (let j = y0; j < y1; j++) for (let i = x0, p = (j * ancho + x0) * 4; i < x1; i++, p += 4) if (px[p + 3] < 10) { px[p] = fr; px[p + 1] = fg; px[p + 2] = fb; px[p + 3] = 0; }
  }
  const t = new THREE.DataTexture(new Uint8Array(px.buffer), W * k, H * k, THREE.RGBAFormat);
  t.colorSpace = THREE.SRGBColorSpace;
  t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter;
  t.anisotropy = 4;
  t.needsUpdate = true;
  return t;
}

// ── Materiales: uno para toda la flora (viento, luz que atraviesa la hoja, recorte por alfa) ───────
export const uViento = { value: 0 };
function materialesFlora(calidad) {
  const mapa = construyeAtlas(calidad?.nombre === 'baja' ? 0.5 : 1);
  const U = {
    uT: uViento, uSolV: { value: new THREE.Vector3(0, 1, 0) }, uSolC: { value: new THREE.Color(1, 1, 1) },
    uCerca: { value: new THREE.Vector3(0, 0, 0) },        // x, z del centro de la zona «cerca» y su radio
    uEnc: { value: new THREE.Vector2(30, 40) },           // plantas chicas: se encogen entre estas distancias
    uEncT: { value: new THREE.Vector2(20, 28) },          // tapiz (pasto, helechos del suelo)
  };
  const crea = (clave, { instancias = true, encoge = null, origen = false, opaco = false } = {}) => {
    const m = new THREE.MeshStandardMaterial({ map: mapa, alphaTest: opaco ? 0 : 0.5, side: THREE.DoubleSide, roughness: 0.62, metalness: 0, vertexColors: true });
    m.onBeforeCompile = sh => {
      Object.assign(sh.uniforms, U);
      sh.vertexShader = sh.vertexShader
        .replace('#include <common>', `#include <common>\n${instancias ? 'attribute float viento;' : ''}\n${origen ? 'attribute vec2 origen;' : ''}\nuniform float uT; uniform vec3 uCerca; uniform vec2 uEnc; uniform vec2 uEncT;`)
        .replace('#include <begin_vertex>', `#include <begin_vertex>
        ${instancias ? `#ifdef USE_INSTANCING
          vec3 ip = instanceMatrix[3].xyz;
          float fase = ip.x * 0.11 + ip.z * 0.13;
          float w1 = sin(uT * 1.1 + fase + position.y * 0.15), w2 = sin(uT * 2.7 + fase * 1.7 + position.x * 0.8 + position.z * 0.6);
          transformed.x += viento * (w1 * 0.16 + w2 * 0.045);
          transformed.z += viento * (w1 * 0.09 - w2 * 0.04);
          transformed.y += viento * w2 * 0.03;
          ${encoge ? `transformed *= 1.0 - smoothstep(${encoge}.x, ${encoge}.y, distance(cameraPosition.xz, ip.xz));` : ''}
        #endif` : ''}
        ${origen ? 'if (distance(origen * 0.01 + modelMatrix[3].xz, uCerca.xy) < uCerca.z) transformed = vec3(0.0);' : ''}`);
      sh.fragmentShader = sh.fragmentShader
        .replace('#include <common>', '#include <common>\nuniform vec3 uSolV; uniform vec3 uSolC;')
        .replace('#include <alphatest_fragment>', 'diffuseColor.a = min(1.0, diffuseColor.a * (1.0 + length(vViewPosition) * 0.02));\n#include <alphatest_fragment>')
        // Hojas: la normal «redondeada» de la copa vale por los dos lados, y la luz del sol las atraviesa
        .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n#ifdef DOUBLE_SIDED\n normal *= faceDirection;\n#endif')
        .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        reflectedLight.directSpecular *= 0.3; reflectedLight.indirectSpecular *= 0.2; reflectedLight.indirectDiffuse *= 1.55;
        reflectedLight.directDiffuse += diffuseColor.rgb * uSolC * (0.09 + 0.20 * max(dot(-normal, uSolV), 0.0) + 0.42 * pow(max(dot(normalize(vViewPosition), -uSolV), 0.0), 4.0)) * 0.3183;`);
    };
    m.customProgramCacheKey = () => 'flora-' + clave;
    return m;
  };
  return {
    U, mapa,
    cerca: crea('cerca'),
    chico: crea('chico', { encoge: 'uEnc' }),
    tapiz: crea('tapiz', { encoge: 'uEncT' }),
    lejos: crea('lejos', { instancias: false, origen: true }),
  };
}

// ── Constructor de mallas ───────────────────────────────────────────────────────────────────
class Malla {
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.v = []; this.i = []; this.t = TILES.liso || [0, 0, 1, 1]; }
  tile(nombre) { this.t = TILES[nombre] || [0, 0, 1, 1]; return this; }
  vert(x, y, z, nx, ny, nz, u, v, col = 1, viento = 0) {
    const t = this.t, l = Math.hypot(nx, ny, nz) || 1;
    this.p.push(x, y, z); this.n.push(nx / l, ny / l, nz / l); this.u.push(t[0] + u * t[2], t[1] + v * t[3]);
    if (col.length) this.c.push(col[0], col[1], col[2]); else this.c.push(col, col, col);
    this.v.push(viento);
    return this.p.length / 3 - 1;
  }
  cuad(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  tri(a, b, c) { this.i.push(a, b, c); }
  geo() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    g.setAttribute('viento', new THREE.Float32BufferAttribute(this.v, 1));
    g.setIndex(this.i);
    g.computeBoundingSphere();
    return g;
  }
  /** Datos crudos para hornear la versión lejana en la malla de su bloque. */
  datos() { return { p: new Float32Array(this.p), n: new Float32Array(this.n), u: new Float32Array(this.u), c: new Float32Array(this.c), i: new Uint16Array(this.i) }; }
}

/** Tubo que sigue una lista de puntos {x, y, z, r, w (viento), c (color)}; los anillos van perpendiculares al recorrido. */
function tubo(M, pts, lados, { vm = 1.3, col = 1 } = {}) {
  const filas = [];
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
      fila.push(M.vert(p.x + nx * p.r, p.y + ny * p.r, p.z + nz * p.r, nx, ny + 0.1, nz, s / lados, vv, p.c ?? col, p.w || 0));
    }
    filas.push(fila);
  }
  for (let k = 0; k < filas.length - 1; k++) for (let s = 0; s < lados; s++) M.cuad(filas[k][s], filas[k + 1][s], filas[k + 1][s + 1], filas[k][s + 1]);
}

/**
 * Hoja en tira que se arquea: nace en (x, y, z) con rumbo y elevación, y va cayendo. `quilla` > 0 pliega las
 * alas hacia arriba (V), < 0 las deja colgar. `plano`: sin vértice central (versión barata).
 */
function hoja(M, o) {
  const { x, y, z, rumbo, elev, largo, ancho, segs = 4, caida = 1, quilla = 0, col = 1, colPunta = null, viento = 1, vientoBase = 0, plano = false, rd = null, perfil = null, u0 = 0, u1 = 1 } = o;
  const cr = Math.cos(rumbo), sr = Math.sin(rumbo), lx = -sr, lz = cr, cq = Math.cos(quilla), sq = Math.sin(quilla);
  let d = 0, h = 0, e = elev, ant = null;
  for (let k = 0; k <= segs; k++) {
    const s = k / segs, w = ancho * (perfil ? perfil(s) : 1), ce = Math.cos(e), se = Math.sin(e);
    const px = x + cr * d, py = y + h, pz = z + sr * d, nx = -se * cr, ny = ce, nz = -se * sr;
    const c = colPunta ? mez(col, colPunta, s) : col, wv = vientoBase + viento * s * s, uu = u0 + (u1 - u0) * s;
    const a = M.vert(px + (lx * cq + nx * sq) * w, py + ny * sq * w, pz + (lz * cq + nz * sq) * w, nx * cq - lx * sq, ny * cq + 0.25, nz * cq - lz * sq, uu, 0, c, wv);
    const b = M.vert(px + (-lx * cq + nx * sq) * w, py + ny * sq * w, pz + (-lz * cq + nz * sq) * w, nx * cq + lx * sq, ny * cq + 0.25, nz * cq + lz * sq, uu, 1, c, wv);
    const m = plano ? -1 : M.vert(px, py, pz, nx, ny + 0.25, nz, uu, 0.5, c, wv);
    if (ant) { if (plano) M.cuad(ant[0], a, b, ant[1]); else { M.cuad(ant[0], a, m, ant[2]); M.cuad(ant[2], m, b, ant[1]); } }
    ant = [a, b, m];
    const paso = largo / segs;
    d += ce * paso; h += se * paso;
    e -= caida / segs * (0.5 + s * 1.2) * (rd ? 0.85 + rd() * 0.3 : 1);
  }
  return { x: x + cr * d, y: y + h, z: z + sr * d, e };
}

const _N = new THREE.Vector3(), _U = new THREE.Vector3(), _V = new THREE.Vector3(), _Y = new THREE.Vector3(0, 1, 0), _X = new THREE.Vector3(1, 0, 0);
/** Tarjeta de follaje centrada en (px, py, pz), perpendicular a (nx, ny, nz); la normal de luz sale del centro `cn` (copa redonda). */
function tarjeta(M, px, py, pz, nx, ny, nz, tam, giro, col, viento, cn) {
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

/** Penacho de follaje: tarjetas repartidas en un elipsoide; las de adentro y de abajo, más oscuras. */
function penacho(M, rd, o) {
  const { cx, cy, cz, rx, ry, rz = rx, n, tam, hojas, col = [1, 1, 1], cn, flor = null, viento = 0.3, bajo = -0.35, brote = null } = o;
  for (let i = 0; i < n; i++) {
    const uy = Math.min(1, bajo + rd() * (1.3 - bajo)), a = rd() * 6.2832, q = Math.sqrt(Math.max(0, 1 - uy * uy)), dx = Math.cos(a) * q, dz = Math.sin(a) * q;
    const k = 0.5 + 0.5 * Math.sqrt(rd());
    const px = cx + dx * rx * k, py = cy + uy * ry * k, pz = cz + dz * rz * k;
    const luz = (0.48 + 0.52 * k * k) * (0.70 + 0.30 * Math.max(0, uy)) * (0.92 + rd() * 0.16);
    const esFlor = flor && k > 0.74 && uy > -0.15 && rd() < flor.frac;
    let c = esFlor ? por(flor.col, 0.62 + 0.5 * luz) : por(col, luz);
    if (!esFlor && brote && rd() < brote.frac) c = [c[0] * brote.col[0], c[1] * brote.col[1], c[2] * brote.col[2]];
    M.tile(esFlor ? flor.tile || 'florMasa' : hojas);
    const s = tam * (0.8 + rd() * 0.45) * (esFlor ? flor.tam || 0.9 : 1), f = esFlor ? 1.08 : 1;
    tarjeta(M, cx + (px - cx) * f, cy + (py - cy) * f, cz + (pz - cz) * f, dx + (rd() - 0.5) * 1.1, uy + 0.25 + (rd() - 0.5) * 1.1, dz + (rd() - 0.5) * 1.1, s, rd() * 6.2832, c, viento * (0.6 + 0.6 * Math.max(0, uy)), cn);
  }
}

const ICO = (() => { const g = new THREE.IcosahedronGeometry(1, 0), p = g.getAttribute('position'), v = [], mapa = new Map(), idx = []; for (let k = 0; k < p.count; k++) { const key = `${p.getX(k).toFixed(3)},${p.getY(k).toFixed(3)},${p.getZ(k).toFixed(3)}`; if (!mapa.has(key)) { mapa.set(key, v.length); v.push([p.getX(k), p.getY(k), p.getZ(k)]); } idx.push(mapa.get(key)); } return { v, idx }; })();
/** Fruto: elipsoide de 20 caras. `col` puede ser un color o una función de la altura relativa (−1 abajo … 1 arriba). */
function esfera(M, x, y, z, rx, ry, rz, col, viento = 0, pera = 0) {
  M.tile('liso');
  const base = ICO.v.map(([a, b, c]) => { const e = 1 - pera * Math.max(0, b); return M.vert(x + a * rx * e, y + b * ry, z + c * rz * e, a, b, c, 0.5 + a * 0.4, 0.5 + b * 0.4, typeof col === 'function' ? col(b) : col, viento); });
  for (let k = 0; k < ICO.idx.length; k += 3) M.tri(base[ICO.idx[k]], base[ICO.idx[k + 1]], base[ICO.idx[k + 2]]);
}

/** Flor con forma: `np` pétalos en copa alrededor del eje D, y estambre opcional. */
function flor(M, x, y, z, dx, dy, dz, R, col, colBase, apertura = 0.55, np = 5, estambre = null, viento = 0.3, anchoP = 0.5) {
  _N.set(dx, dy, dz).normalize();
  _U.crossVectors(_N, Math.abs(_N.y) > 0.92 ? _X : _Y).normalize(); _V.crossVectors(_N, _U);
  const ca = Math.cos(apertura), sa = Math.sin(apertura);
  M.tile('petalo');
  for (let i = 0; i < np; i++) {
    const a = i / np * 6.2832, c = Math.cos(a), s = Math.sin(a);
    const rx = _U.x * c + _V.x * s, ry = _U.y * c + _V.y * s, rz = _U.z * c + _V.z * s, tx = -_U.x * s + _V.x * c, ty = -_U.y * s + _V.y * c, tz = -_U.z * s + _V.z * c;
    const ex = (rx * ca + _N.x * sa) * R, ey = (ry * ca + _N.y * sa) * R, ez = (rz * ca + _N.z * sa) * R, w = R * anchoP, w0 = w * 0.5;
    const nx = _N.x * ca - rx * sa + _N.x * 0.6, ny = _N.y * ca - ry * sa + _N.y * 0.6, nz = _N.z * ca - rz * sa + _N.z * 0.6;
    const v0 = M.vert(x - tx * w0, y - ty * w0, z - tz * w0, nx, ny, nz, 0.08, 0, colBase, viento), v1 = M.vert(x + tx * w0, y + ty * w0, z + tz * w0, nx, ny, nz, 0.08, 1, colBase, viento);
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
function colgante(M, x, y, z, rumbo, ancho, alto, col, viento) {
  const cx = Math.cos(rumbo) * ancho / 2, cz = Math.sin(rumbo) * ancho / 2, nx = -Math.sin(rumbo), nz = Math.cos(rumbo);
  const a = M.vert(x - cx, y, z - cz, nx, 0.6, nz, 0, 0, col, viento * 0.3), b = M.vert(x + cx, y, z + cz, nx, 0.6, nz, 1, 0, col, viento * 0.3);
  const c = M.vert(x + cx, y - alto, z + cz, nx, 0.6, nz, 1, 1, col, viento), d = M.vert(x - cx, y - alto, z - cz, nx, 0.6, nz, 0, 1, col, viento);
  M.cuad(a, b, c, d);
}

// ── Palmas ──────────────────────────────────────────────────────────────────────────────────
function palma(semilla, o, det) {
  const r = azarDe(semilla), rd = azarDe(semilla * 31 + 7), M = new Malla();
  const alto = rango(r, o.alto), curva = rango(r, o.curva || [0, 0]), onda = (r() - 0.5) * (o.onda ?? 0.3), wT = o.vientoT ?? 0.45;
  const eje = t => ({ x: curva * Math.pow(t, 1.7) + Math.sin(t * 3.1) * onda, y: alto * t, z: Math.sin(t * 2.3 + 1) * onda * 0.6 });
  const ns = det ? 9 : 2, pts = [];
  for (let k = 0; k <= ns; k++) {
    const t = k / ns, p = eje(t);
    let rr = o.rt * (o.panza ? 0.82 + o.panza * Math.sin(Math.PI * Math.min(1, t * 1.5)) : 1 - 0.35 * t);
    if (k === 0) rr *= 1.5;
    pts.push({ ...p, y: p.y - (k === 0 ? 0.25 : 0), r: rr, w: t * t * wT });
  }
  tubo(M.tile(o.corteza || 'palma'), pts, det ? 8 : 3, { vm: 1.3, col: o.colTronco || 1 });
  let c = eje(1);
  if (o.capitel) {                                                        // capitel verde y liso (palma real)
    const L = o.capitel;
    tubo(M.tile('tallo'), [{ x: c.x, y: c.y - 0.05, z: c.z, r: o.rt * 0.80, w: wT }, { x: c.x, y: c.y + L * 0.55, z: c.z, r: o.rt * 0.72, w: wT }, { x: c.x, y: c.y + L, z: c.z, r: o.rt * 0.34, w: wT }], det ? 7 : 3, { vm: 4, col: [0.62, 0.92, 0.5] });
    c = { x: c.x, y: c.y + L, z: c.z };
  }
  const n = det ? o.frondas : (o.frondasLejos || 7), ch = o.colHoja || [1, 1, 1];
  for (let i = 0; i < n; i++) {
    const t = n > 1 ? i / (n - 1) : 0, rumbo = i * 2.39996 + r() * 0.5, seca = det && i >= n - (o.secas || 0);
    const elev = seca ? -1.0 - rd() * 0.3 : lerp(o.elev[0], o.elev[1], Math.pow(t, 0.85)) + (r() - 0.5) * 0.22;
    const largo = o.largo * (0.72 + 0.28 * Math.sin(Math.PI * Math.min(1, t * 0.8 + 0.3))) * (0.92 + r() * 0.16);
    const col = seca ? [1.25, 0.82, 0.42] : t < 0.18 ? [ch[0] * 1.12, ch[1] * 1.08, ch[2] * 0.8] : por(ch, 1.06 - 0.26 * t);
    hoja(M.tile('fronda'), { x: c.x + Math.cos(rumbo) * 0.12, y: c.y + 0.05 - t * 0.22, z: c.z + Math.sin(rumbo) * 0.12, rumbo, elev, largo, ancho: o.ancho, segs: det ? (o.segs || 7) : 2, caida: seca ? 0.5 : o.caida * (0.65 + 0.7 * t), quilla: det ? o.quilla : 0, plano: !det, col, viento: 1.5, vientoBase: wT, rd: r });
  }
  if (det && o.cocos) for (let i = 0; i < o.cocos; i++) {
    const a = (i % 2 ? 0.6 : 3.6) + (rd() - 0.5) * 1.7, d = 0.20 + rd() * 0.16;
    esfera(M, c.x + Math.cos(a) * d, c.y - 0.34 - rd() * 0.3, c.z + Math.sin(a) * d, 0.115, 0.145, 0.115, o.colCoco[i % o.colCoco.length], wT);
  }
  if (o.datiles) for (let i = 0; i < (det ? o.datiles : 3); i++) {
    const a = i * 2.1 + r() * 0.8, d = 0.55 + rd() * 0.25, bx = c.x + Math.cos(a) * d, bz = c.z + Math.sin(a) * d;
    if (det) hoja(M.tile('liso'), { x: c.x, y: c.y - 0.1, z: c.z, rumbo: a, elev: 0.5, largo: d * 1.2, ancho: 0.022, segs: 3, caida: 1.7, plano: true, col: [0.95, 0.5, 0.1], viento: 0.3, vientoBase: wT });
    M.tile('racimoDatil');
    for (let q = 0; q < (det ? 2 : 1); q++) colgante(M, bx, c.y - 0.05, bz, a + 1.571 + q * 1.571, 0.62, 1.15, [1.1, 1.0, 0.9], wT + 0.3);
  }
  return { M, alto: alto + (o.capitel || 0) + 1, copa: o.largo * 0.8, tronco: o.rt * 1.1 };
}
const COCOS_VERDES = [[0.22, 0.42, 0.08], [0.30, 0.46, 0.08], [0.62, 0.52, 0.10], [0.26, 0.40, 0.09]], COCOS_ORO = [[0.80, 0.52, 0.10], [0.70, 0.56, 0.12], [0.34, 0.44, 0.09], [0.36, 0.22, 0.10]];
const COCO = { alto: [8.5, 11.5], curva: [0.6, 2.4], rt: 0.165, frondas: 20, largo: 4.6, ancho: 0.64, quilla: -0.5, caida: 1.35, elev: [1.3, -0.45], secas: 2, cocos: 8, colCoco: COCOS_VERDES };
const PALMAS = {
  cocotero: [COCO, { ...COCO, alto: [10.5, 13.5], curva: [1.4, 3.6], rt: 0.155, frondas: 17, largo: 4.3, secas: 3, cocos: 6, colCoco: COCOS_ORO }, { ...COCO, alto: [6.5, 8.5], curva: [0.2, 1.4], frondas: 18, cocos: 7, colCoco: COCOS_ORO }],
  cocoteroJoven: [{ ...COCO, alto: [2.6, 3.8], curva: [0.05, 0.5], rt: 0.18, frondas: 13, largo: 3.7, elev: [1.38, 0.05], secas: 0, cocos: 0, frondasLejos: 6 }, { ...COCO, alto: [4.2, 5.6], curva: [0.2, 1.0], rt: 0.17, frondas: 15, largo: 4.1, elev: [1.35, -0.1], secas: 1, cocos: 4, frondasLejos: 6 }],
  cocoteroPlaya: [{ ...COCO, alto: [7.5, 9.5], curva: [3.4, 4.8], onda: 0.5 }, { ...COCO, alto: [9.5, 12], curva: [4.6, 6.2], onda: 0.6, frondas: 18, colCoco: COCOS_ORO }],
  datilera: [0, 1].map(k => ({ alto: [5.2 + k * 1.6, 6.6 + k * 1.8], curva: [0, 0.35], onda: 0.08, rt: 0.31, colTronco: [0.86, 0.70, 0.56], frondas: 34, frondasLejos: 9, largo: 3.3, ancho: 0.42, segs: 5, quilla: 0.42, caida: 0.75, elev: [1.42, -0.62], colHoja: [0.78, 0.94, 0.92], secas: 0, datiles: 5, vientoT: 0.2 })),
  palmaReal: [0, 1].map(k => ({ alto: [10.5 + k * 2, 12.5 + k * 2.2], curva: [0, 0.3], onda: 0.06, rt: 0.27, panza: 0.34, corteza: 'lisa', colTronco: [1.06, 1.04, 1.0], capitel: 1.7, frondas: 15, frondasLejos: 7, largo: 4.3, ancho: 0.72, quilla: -0.22, caida: 1.5, elev: [1.3, -0.3], secas: 0, vientoT: 0.2 })),
  palmita: [{ alto: [1.1, 1.9], curva: [0, 0.3], rt: 0.05, corteza: 'tallo', frondas: 9, frondasLejos: 5, largo: 1.6, ancho: 0.30, segs: 4, quilla: -0.2, caida: 1.2, elev: [1.2, 0.1], secas: 0, vientoT: 0.2 }],
};

// ── Árboles de hoja ancha (selva, frutales, de flor) ────────────────────────────────────────
const FRUTOS = {
  naranja: (M, rd, x, y, z, w) => esfera(M, x, y, z, 0.046, 0.045, 0.046, [1.0, 0.42 + rd() * 0.1, 0.04], w),
  limon: (M, rd, x, y, z, w) => esfera(M, x, y, z, 0.034, 0.045, 0.034, rd() < 0.6 ? [0.95, 0.82, 0.12] : [0.42, 0.62, 0.10], w),
  guayaba: (M, rd, x, y, z, w) => esfera(M, x, y, z, 0.036, 0.04, 0.036, [0.72, 0.80, 0.26], w),
  aguacate: (M, rd, x, y, z, w) => esfera(M, x, y, z, 0.048, 0.072, 0.048, [0.07, 0.15, 0.05], w, 0.45),
};
function arbol(semilla, o, det) {
  const r = azarDe(semilla), rd = azarDe(semilla * 13 + 5), M = new Malla();
  const alto = rango(r, o.alto), rx = rango(r, o.rx), ry = rango(r, o.ry), rt = o.rt * (0.9 + r() * 0.25);
  const inc = (r() - 0.5) * (o.inclina ?? 0.6), gi = r() * 6.283, ex = Math.cos(gi) * inc, ez = Math.sin(gi) * inc;
  const eje = t => ({ x: ex * t * t, y: alto * t, z: ez * t * t }), top = eje(1);
  const corteza = o.corteza || 'rugosa', ct = o.colTronco || 1;
  // Estructura (igual de cerca que de lejos): centro de la copa, ramas maestras y sus penachos
  const C = [top.x, alto + ry * (o.centro ?? 0.55), top.z], cn = [C[0], C[1] - ry * 0.75, C[2]];
  const nR = o.ramas, pen = [];
  for (let i = 0; i < nR; i++) {
    const a = i / nR * 6.283 + r() * 0.9, f = 0.48 + r() * 0.24;
    pen.push({ x: C[0] + Math.cos(a) * rx * f, y: C[1] + ry * (-0.28 + r() * 0.5), z: C[2] + Math.sin(a) * rx * f, de: 0.62 + r() * 0.34 });
  }
  pen.push({ x: C[0] + (r() - 0.5) * rx * 0.2, y: C[1] + ry * 0.42, z: C[2] + (r() - 0.5) * rx * 0.2, de: 1 });
  const prx = rx * (o.penacho ?? 0.50), pry = ry * 0.62;
  if (det) {
    const pts = [];
    for (let k = 0; k <= 4; k++) { const t = k / 4, p = eje(t); pts.push({ ...p, y: p.y - (k ? 0 : 0.3), r: rt * (1 - 0.42 * t) * (k === 0 ? 1.55 : k === 1 && alto > 3 ? 1.06 : 1) }); }
    tubo(M.tile(corteza), pts, 8, { vm: 1.6, col: ct });
    for (let i = 0; i < (o.contrafuertes || 0); i++) {                    // contrafuertes: aletas de raíz (ceiba)
      const a = i / o.contrafuertes * 6.283 + r() * 0.5, ca = Math.cos(a), sa = Math.sin(a), hb = alto * (0.16 + r() * 0.1), rb = rt * (2.6 + r() * 1.6), g = rt * 0.34;
      const A = M.vert(ca * rt * 0.75, hb, sa * rt * 0.75, ca, 0.5, sa, 0.5, 0, ct, 0), B = M.vert(ca * rb, -0.3, sa * rb, ca, 0.6, sa, 0.5, 1, ct, 0);
      const L = M.vert(ca * rt * 0.5 - sa * g, -0.3, sa * rt * 0.5 + ca * g, -sa, 0.3, ca, 0, 1, por(ct.length ? ct : [ct, ct, ct], 0.8), 0), R = M.vert(ca * rt * 0.5 + sa * g, -0.3, sa * rt * 0.5 - ca * g, sa, 0.3, -ca, 1, 1, por(ct.length ? ct : [ct, ct, ct], 0.8), 0);
      M.tri(A, B, L); M.tri(A, R, B);
    }
    for (let i = 0; i < (o.raices || 0); i++) {                           // raíces aéreas y de superficie (higuera)
      const a = i / o.raices * 6.283 + r(), d = rx * (0.18 + r() * 0.3), ca = Math.cos(a), sa = Math.sin(a), g = 0.07 + r() * 0.08;
      tubo(M, [{ x: ca * d * 0.8, y: alto * (0.9 + r() * 0.2), z: sa * d * 0.8, r: g * 0.6 }, { x: ca * d + (r() - 0.5) * 0.3, y: alto * 0.45, z: sa * d + (r() - 0.5) * 0.3, r: g * 0.8 }, { x: ca * d, y: -0.2, z: sa * d, r: g * 1.5 }], 5, { vm: 1.6, col: ct });
      const l = rt * (3 + r() * 3);
      tubo(M, [{ x: ca * rt * 0.6, y: 0.35, z: sa * rt * 0.6, r: rt * 0.32 }, { x: ca * l * 0.5, y: 0.08, z: sa * l * 0.5, r: rt * 0.2 }, { x: ca * l + sa * 0.4, y: -0.12, z: sa * l - ca * 0.4, r: rt * 0.06 }], 5, { vm: 1.6, col: ct });
    }
    for (let i = 0; i < pen.length; i++) {                                // ramas maestras
      const p = pen[i], y0 = alto * (i === nR ? 0.98 : p.de * (o.horquilla ?? 0.9)), b = eje(Math.min(1, y0 / alto));
      tubo(M, [{ x: b.x, y: b.y - 0.1, z: b.z, r: rt * 0.42 }, { x: lerp(b.x, p.x, 0.5), y: lerp(b.y, p.y, 0.62), z: lerp(b.z, p.z, 0.5), r: rt * 0.26, w: 0.05 }, { x: p.x, y: p.y, z: p.z, r: rt * 0.09, w: 0.15 }], 5, { vm: 1.6, col: ct });
    }
  } else tubo(M.tile(corteza), [{ x: 0, y: -0.3, z: 0, r: rt * 1.25 }, { ...top, r: rt * 0.62 }], 3, { vm: 1.6, col: ct.length ? por(ct, 0.9) : ct * 0.9 });
  const ch = o.colHoja || [1, 1, 1];
  if (!det) {
    const tamL = Math.max(o.tam * 1.5, prx * 1.12);
    pen.forEach((p, i) => {
      const esTop = i === nR, a = Math.atan2(p.z - C[2], p.x - C[0]);
      const planos = esTop ? [[0, 1, 0, 1.15, 0.3], [Math.cos(gi), 0.12, Math.sin(gi), 1.05, 0]] : [[Math.cos(a) * 0.8, 0.6, Math.sin(a) * 0.8, 1, 0]];
      for (const [nx, ny, nz, k, sube] of planos) {
        const esFlor = o.flor && rd() < (o.flor.frac > 0.3 ? 0.7 : o.flor.frac * 1.5);
        M.tile(esFlor ? 'florMasa' : o.hojas);
        tarjeta(M, p.x, p.y + pry * sube, p.z, nx, ny, nz, tamL * k, rd() * 6.283, esFlor ? por(o.flor.col, 0.95) : por(ch, 0.76 + rd() * 0.22), 0, cn);
      }
    });
  } else for (const p of pen) {
    penacho(M, rd, { cx: p.x, cy: p.y, cz: p.z, rx: prx, ry: pry, n: det ? o.tarjetas : (p.de === 1 ? 2 : 1), tam: det ? o.tam : Math.max(o.tam * 1.5, prx * 1.12), hojas: o.hojas, col: ch, cn, flor: o.flor ? (det ? o.flor : { ...o.flor, frac: o.flor.frac > 0.3 ? 0.75 : o.flor.frac * 1.5, tam: 1 }) : null, viento: 0.32, bajo: det ? -0.5 : 0.15, brote: o.brote });
  }
  const frutas = [];
  if (det && o.fruto) for (let i = 0; i < o.fruto.n; i++) {
    const p = pen[i % pen.length], a = rd() * 6.283, d = prx * (0.55 + rd() * 0.4), tallo = o.fruto.tallo ?? 0.12;
    const x = p.x + Math.cos(a) * d, z = p.z + Math.sin(a) * d, y = p.y - pry * (0.45 + rd() * 0.4);
    if (tallo > 0.05) { M.tile('liso'); const q0 = M.vert(x - 0.006, y + tallo, z, 0, 0.3, 1, 0.5, 0.5, [0.3, 0.32, 0.12], 0.3), q1 = M.vert(x + 0.006, y + tallo, z, 0, 0.3, 1, 0.5, 0.5, [0.3, 0.32, 0.12], 0.3), q2 = M.vert(x + 0.006, y, z, 0, 0.3, 1, 0.5, 0.5, [0.3, 0.32, 0.12], 0.4), q3 = M.vert(x - 0.006, y, z, 0, 0.3, 1, 0.5, 0.5, [0.3, 0.32, 0.12], 0.4); M.cuad(q0, q1, q2, q3); }
    FRUTOS[o.fruto.tipo](M, rd, x, y - 0.04, z, 0.4);
    frutas.push([x, y, z]);
  }
  return { M, alto: C[1] + ry, copa: rx, tronco: rt, frutas };
}
FRUTOS.mango = (M, rd, x, y, z, w) => { const q = rd(); esfera(M, x, y, z, 0.056, 0.074, 0.05, b => mez([0.20, 0.32, 0.03], q < 0.5 ? [0.72, 0.09, 0.02] : [0.86, 0.36, 0.03], Math.max(0, Math.min(1, b * 0.6 + 0.45))), w); };

const ARBOLES = {
  // Selva: dosel alto de tronco limpio (se camina por debajo)
  selva: [
    { alto: [7, 10], rx: [4.6, 6.0], ry: [2.6, 3.4], rt: 0.34, ramas: 6, tarjetas: 17, tam: 1.3, hojas: 'ramaAncha' },
    { alto: [8.5, 12], rx: [5.0, 6.6], ry: [2.4, 3.0], rt: 0.38, ramas: 6, tarjetas: 17, tam: 1.4, hojas: 'ramaGrande', corteza: 'lisa', colTronco: [0.8, 0.76, 0.7], colHoja: [0.92, 1.0, 0.9] },
    { alto: [5.5, 7.5], rx: [3.8, 4.8], ry: [2.8, 3.6], rt: 0.28, ramas: 5, tarjetas: 18, tam: 1.15, hojas: 'ramaAncha', colHoja: [0.86, 0.96, 0.82] },
    { alto: [9.5, 13], rx: [4.4, 5.4], ry: [3.2, 4.2], rt: 0.36, ramas: 6, tarjetas: 17, tam: 1.25, hojas: 'ramaChica', colHoja: [0.82, 0.92, 0.8], centro: 0.7 },
  ],
  ceiba: [0, 1].map(k => ({ alto: [13 + k * 2, 16 + k * 2], rx: [9.5, 11.5], ry: [3.6, 4.4], rt: 0.85 + k * 0.15, ramas: 9, tarjetas: 20, tam: 1.75, hojas: 'ramaGrande', corteza: 'lisa', colTronco: [0.84, 0.82, 0.76], contrafuertes: 6, penacho: 0.36, horquilla: 1, inclina: 0.3, colHoja: [0.9, 1, 0.86] })),
  higuera: [{ alto: [7.5, 9.5], rx: [8, 10], ry: [3.4, 4.2], rt: 0.7, ramas: 9, tarjetas: 20, tam: 1.5, hojas: 'ramaChica', corteza: 'lisa', colTronco: [0.72, 0.68, 0.62], raices: 7, penacho: 0.38, colHoja: [0.74, 0.9, 0.74] }],
  // Frutales
  mango: [0, 1].map(k => ({ alto: [2.4, 3.2], rx: [3.4, 4.2], ry: [2.6, 3.2], rt: 0.26, ramas: 5, tarjetas: 20, tam: 0.95, hojas: 'ramaAncha', colHoja: [0.78, 0.92, 0.78], brote: { frac: 0.1, col: [1.7, 0.75, 0.6] }, fruto: { tipo: 'mango', n: 16 - k * 16, tallo: 0.34 }, centro: 0.62 })),
  naranjo: [{ alto: [1.1, 1.5], rx: [1.6, 2.0], ry: [1.5, 1.8], rt: 0.10, ramas: 4, tarjetas: 16, tam: 0.52, hojas: 'ramaChica', colHoja: [0.74, 0.92, 0.72], fruto: { tipo: 'naranja', n: 26, tallo: 0 }, centro: 0.7, penacho: 0.56 }],
  limonero: [{ alto: [1.0, 1.4], rx: [1.4, 1.8], ry: [1.4, 1.7], rt: 0.09, ramas: 4, tarjetas: 16, tam: 0.5, hojas: 'ramaChica', colHoja: [0.86, 1.0, 0.76], fruto: { tipo: 'limon', n: 26, tallo: 0 }, centro: 0.7, penacho: 0.56 }],
  guayabo: [{ alto: [1.5, 2.1], rx: [2.2, 2.8], ry: [1.6, 2.0], rt: 0.12, ramas: 5, tarjetas: 15, tam: 0.66, hojas: 'ramaChica', corteza: 'lisa', colTronco: [1.0, 0.82, 0.66], colHoja: [0.95, 1.02, 0.8], fruto: { tipo: 'guayaba', n: 20, tallo: 0.05 }, inclina: 1.2 }],
  aguacate: [{ alto: [2.2, 3.0], rx: [2.8, 3.4], ry: [3.0, 3.8], rt: 0.22, ramas: 5, tarjetas: 19, tam: 0.92, hojas: 'ramaAncha', colHoja: [0.7, 0.86, 0.7], fruto: { tipo: 'aguacate', n: 14, tallo: 0.22 }, centro: 0.72 }],
  // De flor: los acentos de color del paisaje
  flamboyan: [0, 1].map(k => ({ alto: [2.6, 3.4], rx: [5.6, 7.0], ry: [1.7, 2.1], rt: 0.30, ramas: 7, tarjetas: 15, tam: 1.2, hojas: 'ramaFina', corteza: 'lisa', colTronco: [0.78, 0.74, 0.68], flor: { col: k ? [1.0, 0.22, 0.03] : [0.95, 0.07, 0.03], frac: 0.62 }, centro: 0.5, penacho: 0.44, inclina: 0.9 })),
  jacaranda: [{ alto: [3.2, 4.2], rx: [4.0, 5.0], ry: [3.0, 3.6], rt: 0.24, ramas: 6, tarjetas: 16, tam: 1.1, hojas: 'ramaFina', colHoja: [0.9, 1, 0.9], flor: { col: [0.42, 0.26, 0.95], frac: 0.66 }, centro: 0.62 }],
  primavera: [{ alto: [3.0, 4.0], rx: [3.2, 4.0], ry: [2.8, 3.4], rt: 0.22, ramas: 5, tarjetas: 17, tam: 1.0, hojas: 'ramaAncha', corteza: 'lisa', colTronco: [0.8, 0.78, 0.72], flor: { col: [1.0, 0.72, 0.03], frac: 0.85 }, centro: 0.64 }],
};

/** Plumeria (frangipani): tronco grueso que se abre en candelabro, rosetas de hoja en las puntas y flores con forma. */
function plumeria(semilla, rosa, det) {
  const r = azarDe(semilla), rd = azarDe(semilla * 17 + 3), M = new Malla(), puntas = [], gris = [0.86, 0.84, 0.8];
  const rama = (x, y, z, rumbo, elev, largo, g, nivel) => {
    const x1 = x + Math.cos(rumbo) * Math.cos(elev) * largo, y1 = y + Math.sin(elev) * largo, z1 = z + Math.sin(rumbo) * Math.cos(elev) * largo;
    if (det) tubo(M.tile('lisa'), [{ x, y: y - (nivel ? 0 : 0.25), z, r: g * (nivel ? 1 : 1.3) }, { x: x1, y: y1, z: z1, r: g * 0.78, w: nivel * 0.05 }], 6, { vm: 1.2, col: gris });
    if (nivel >= 3) { puntas.push([x1, y1, z1]); return; }
    const n = nivel === 0 ? 3 : 2;
    for (let i = 0; i < n; i++) rama(x1, y1, z1, rumbo + (nivel === 0 ? i * 2.094 + r() : (i ? 1 : -1) * (0.7 + r() * 0.5)), 0.55 + r() * 0.45, largo * (0.72 + r() * 0.15), g * 0.7, nivel + 1);
  };
  rama(0, 0, 0, r() * 6.283, 1.5, 0.9 + r() * 0.3, 0.13, 0);
  if (!det) tubo(M.tile('lisa'), [{ x: 0, y: -0.2, z: 0, r: 0.16 }, { x: 0, y: 1.3, z: 0, r: 0.1 }], 3, { col: gris });
  const cn = [0, 1.2, 0];
  puntas.forEach((p, i) => {
    if (!det && i % 3) return;
    penacho(M, rd, { cx: p[0], cy: p[1] + 0.1, cz: p[2], rx: det ? 0.34 : 0.8, ry: det ? 0.22 : 0.5, n: det ? 4 : 2, tam: det ? 0.36 : 0.85, hojas: 'ramaAncha', col: [0.86, 1.0, 0.8], cn, viento: 0.2, bajo: 0.1 });
    if (det) for (let k = 0; k < 4; k++) { const a = rd() * 6.283, e = 0.5 + rd() * 0.8; flor(M, p[0] + Math.cos(a) * 0.12, p[1] + 0.24 + rd() * 0.1, p[2] + Math.sin(a) * 0.12, Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e), 0.05, rosa ? [1.0, 0.30, 0.45] : [1, 1, 0.96], rosa ? [1.0, 0.6, 0.1] : [1.0, 0.72, 0.05], 0.3, 5, null, 0.2, 0.44); }
    else { M.tile('florMasa'); tarjeta(M, p[0], p[1] + 0.35, p[2], 0, 1, 0.2, 0.45, i, rosa ? [1.0, 0.4, 0.5] : [1.1, 1.1, 1.0], 0, cn); }
  });
  return { M, alto: 3.2, copa: 2.2, tronco: 0.16 };
}

/** Papaya: tronco delgado con cicatrices, corona de hojas palmeadas y frutos pegados al tronco. */
function papaya(semilla, det) {
  const r = azarDe(semilla), rd = azarDe(semilla * 19 + 1), M = new Malla(), alto = 3.0 + r() * 1.6, inc = (r() - 0.5) * 0.5;
  tubo(M.tile('lisa'), [{ x: 0, y: -0.2, z: 0, r: 0.13 }, { x: inc * 0.3, y: alto * 0.5, z: 0, r: 0.09 }, { x: inc, y: alto, z: 0, r: 0.065, w: 0.1 }], det ? 7 : 3, { vm: 0.7, col: [0.8, 0.82, 0.68] });
  const n = det ? 13 : 6;
  for (let i = 0; i < n; i++) {
    const a = i * 2.39996 + r(), t = i / (n - 1), e = lerp(1.2, -0.25, t), L = 0.75 + r() * 0.35, ca = Math.cos(a), sa = Math.sin(a);
    const px = inc + ca * Math.cos(e) * L, py = alto - 0.1 - t * 0.35 + Math.sin(e) * L, pz = sa * Math.cos(e) * L;
    if (det) { M.tile('liso'); hoja(M, { x: inc, y: alto - 0.1 - t * 0.35, z: 0, rumbo: a, elev: e, largo: L, ancho: 0.014, segs: 1, caida: 0, plano: true, col: [0.62, 0.8, 0.4], viento: 0.25, vientoBase: 0.1 }); }
    hoja(M.tile('hojaPapaya'), { x: px - ca * 0.16, y: py, z: pz - sa * 0.16, rumbo: a, elev: e - 0.35, largo: det ? 0.78 : 1.3, ancho: det ? 0.39 : 0.6, segs: det ? 2 : 1, caida: 0.7, quilla: 0.12, plano: !det, col: por([0.92, 1, 0.86], 1.05 - 0.2 * t), viento: 0.5, vientoBase: 0.3 });
  }
  if (det) for (let i = 0; i < 9; i++) { const a = i * 2.2 + rd(), y = alto - 0.5 - i * 0.07, q = rd(); esfera(M, inc * (y / alto) + Math.cos(a) * 0.13, y, Math.sin(a) * 0.13, 0.065, 0.12, 0.065, b => mez([0.26, 0.44, 0.10], [0.98, 0.62, 0.10], q > 0.6 ? Math.max(0, 0.5 - b * 0.5) : 0), 0.08, 0.3); }
  return { M, alto: alto + 1, copa: 1.2, tronco: 0.12 };
}

/** Platanera: mata de 1 a 3 tallos, hojas rasgadas y, a veces, racimo con su flor morada. */
function platanera(semilla, racimo, det) {
  const r = azarDe(semilla), rd = azarDe(semilla * 23 + 9), M = new Malla(), tallos = det ? 1 + (semilla % 3) : 1;
  let altoMax = 0;
  for (let q = 0; q < tallos; q++) {
    const k = q ? 0.5 + r() * 0.3 : 1, ox = q ? Math.cos(q * 2.6) * 0.5 : 0, oz = q ? Math.sin(q * 2.6) * 0.5 : 0, alto = (1.9 + r() * 0.7) * k;
    altoMax = Math.max(altoMax, alto);
    tubo(M.tile('tallo'), det ? [{ x: ox, y: -0.15, z: oz, r: 0.15 * k }, { x: ox, y: alto * 0.6, z: oz, r: 0.11 * k }, { x: ox, y: alto, z: oz, r: 0.07 * k, w: 0.1 }] : [{ x: ox, y: -0.15, z: oz, r: 0.17 * k }, { x: ox, y: alto, z: oz, r: 0.1 * k }], det ? 7 : 3, { vm: 2.4, col: [0.9, 0.95, 0.8] });
    const n = det ? 8 : 5;
    for (let i = 0; i < n; i++) {
      const t = i / (n - 1), rumbo = i * 2.4 + r() * 0.8;
      hoja(M.tile('platano'), { x: ox, y: alto - 0.15, z: oz, rumbo, elev: lerp(1.32, 0.25, t) + (r() - 0.5) * 0.2, largo: (2.0 + r() * 0.8) * k, ancho: (det ? 0.34 : 0.42) * k, segs: det ? 5 : 1, caida: 1.2 + t * 0.7, quilla: 0.22, plano: !det, col: por([1, 1, 1], 1.05 - 0.22 * t), viento: 1.0, vientoBase: 0.1, rd: r });
    }
    if (det && racimo && q === 0) {                                       // racimo: raquis que cuelga, manos de plátanos y la bellota morada
      const a = r() * 6.283, ca = Math.cos(a), sa = Math.sin(a), pt = [];
      for (let s = 0; s <= 4; s++) { const t = s / 4; pt.push({ x: ox + ca * (0.12 + 0.55 * Math.sin(t * 1.5)), y: alto - 0.2 + 0.35 * Math.sin(t * 3.0) - t * 0.95, z: oz + sa * (0.12 + 0.55 * Math.sin(t * 1.5)), r: 0.026, w: 0.15 + t * 0.3 }); }
      tubo(M.tile('liso'), pt, 4, { col: [0.36, 0.5, 0.16] });
      for (let m = 0; m < 5; m++) {
        const b = pt[1 + (m > 2 ? 1 : 0)], c2 = pt[2 + (m > 2 ? 1 : 0)], f = (m % 3) / 3 + 0.15, bx = lerp(b.x, c2.x, f), by = lerp(b.y, c2.y, f), bz = lerp(b.z, c2.z, f), maduro = rd() * 0.5;
        for (let d = 0; d < 7; d++) {
          const an = d / 7 * 6.283 + m, cx = Math.cos(an), cz = Math.sin(an), col = mez([0.36, 0.60, 0.12], [0.98, 0.80, 0.14], maduro);
          tubo(M, [{ x: bx + cx * 0.03, y: by, z: bz + cz * 0.03, r: 0.016, w: 0.3 }, { x: bx + cx * 0.09, y: by + 0.02, z: bz + cz * 0.09, r: 0.021, w: 0.3 }, { x: bx + cx * 0.105, y: by + 0.11, z: bz + cz * 0.105, r: 0.011, w: 0.3 }], 3, { col });
        }
      }
      const f = pt[4]; esfera(M, f.x, f.y - 0.1, f.z, 0.055, 0.11, 0.055, [0.30, 0.05, 0.14], 0.5, -0.4);
    }
  }
  return { M, alto: altoMax + 1.2, copa: 1.8, tronco: 0 };
}

// ── Arbustos, flores con forma y plantas de sombra ──────────────────────────────────────────
function mata(semilla, o, det) {
  const rd = azarDe(semilla), M = new Malla(), cn = [0, o.cy - o.ry * 0.9, 0];
  if (det && o.ramas !== false) for (let i = 0; i < 3; i++) { const a = i * 2.1 + rd(); tubo(M.tile('rugosa'), [{ x: 0, y: -0.1, z: 0, r: 0.03 }, { x: Math.cos(a) * o.rx * 0.4, y: o.cy * 0.9, z: Math.sin(a) * (o.rz || o.rx) * 0.4, r: 0.012 }], 4, { col: 0.8 }); }
  penacho(M, rd, { cx: 0, cy: o.cy, cz: 0, rx: o.rx, ry: o.ry, rz: o.rz, n: det ? o.n : (o.nLejos || 3), tam: det ? o.tam : Math.max(o.rx, o.ry) * 0.95, hojas: o.hojas || 'ramaChica', col: o.col || [1, 1, 1], cn, flor: o.masa ? { ...o.masa, frac: det ? o.masa.frac : Math.min(0.8, o.masa.frac * 1.4) } : null, viento: o.viento ?? 0.22, bajo: -0.55, brote: o.brote });
  const flores = [];
  if (det && o.flores) for (let i = 0; i < o.flores.n; i++) {
    const uy = -0.1 + rd() * 1.0, a = rd() * 6.283, q = Math.sqrt(Math.max(0, 1 - uy * uy)), dx = Math.cos(a) * q, dz = Math.sin(a) * q;
    const x = dx * o.rx * 1.02, y = o.cy + uy * o.ry * 1.02, z = dz * (o.rz || o.rx) * 1.02, c = o.flores.col[i % o.flores.col.length];
    flor(M, x, y, z, dx, uy + 0.25, dz, o.flores.r, c, por(c, 0.45), o.flores.apertura ?? 0.55, 5, o.flores.estambre, 0.25);
    flores.push([x, y, z]);
  }
  if (!det && o.flores) { M.tile('florMasa'); for (let i = 0; i < 2; i++) tarjeta(M, (i - 0.5) * o.rx, o.cy + o.ry * 0.5, (0.5 - i) * o.rx * 0.6, i - 0.5, 1, 0.3, o.rx * 0.5, i, o.flores.col[0], 0, cn); }
  return { M, alto: o.cy + o.ry, copa: o.rx, flores };
}
const ROJO = [0.86, 0.03, 0.04], ROSA = [1.0, 0.22, 0.42], NARANJA = [1.0, 0.36, 0.04], AMARILLO = [1.0, 0.74, 0.05], BLANCO = [1.05, 1.03, 0.96], MAGENTA = [0.86, 0.03, 0.38], MORADO = [0.48, 0.07, 0.62], CORAL = [1.0, 0.24, 0.16];
const HIBISCO = c => ({ cy: 0.85, rx: 0.78, ry: 0.72, n: 20, tam: 0.36, flores: { n: 9, col: [c], r: 0.085, estambre: [1.0, 0.8, 0.1] }, col: [0.8, 0.95, 0.78] });
const BUGAN = (c, forma) => ({
  mata: { cy: 0.8, rx: 1.15, ry: 0.85, n: 24, tam: 0.5, masa: { col: c, frac: 0.74 }, col: [0.8, 0.95, 0.75], nLejos: 4, viento: 0.3 },
  trepa: { cy: 1.7, rx: 1.7, ry: 1.75, rz: 0.55, n: 40, tam: 0.55, masa: { col: c, frac: 0.72 }, col: [0.8, 0.95, 0.75], nLejos: 6, viento: 0.3 },
  techo: { cy: 0.1, rx: 2.3, ry: 0.5, rz: 1.8, n: 44, tam: 0.6, masa: { col: c, frac: 0.7 }, col: [0.8, 0.95, 0.75], nLejos: 6, viento: 0.3, ramas: false },
}[forma]);

/** Macolla de hojas largas (heliconia, ave del paraíso, jengibre) con sus flores con forma. */
function macolla(semilla, tipo, det) {
  const r = azarDe(semilla), rd = azarDe(semilla * 29 + 11), M = new Malla(), flores = [];
  if (tipo === 'heliconia') {
    const n = det ? 7 : 4;
    for (let i = 0; i < n; i++) { const a = i * 2.4 + r(), d = 0.12 + r() * 0.2; hoja(M.tile('platano'), { x: Math.cos(a) * d, y: 0, z: Math.sin(a) * d, rumbo: a, elev: 1.42 - r() * 0.25 - (det ? 0 : 0.25), largo: 1.5 + r() * 0.7, ancho: det ? 0.17 : 0.24, segs: det ? 4 : 1, caida: 0.75 + r() * 0.5, quilla: 0.3, plano: !det, col: [0.86, 1, 0.82], viento: 0.7 }); }
    for (let k = 0; k < (det ? 3 : 2); k++) {                             // inflorescencia: brácteas rojas con borde amarillo, en zigzag
      const a = k * 2.2 + r() * 2, d = 0.2 + r() * 0.15, x = Math.cos(a) * d, z = Math.sin(a) * d, h = 1.0 + r() * 0.5, cuelga = semilla % 2 === 1;
      if (det) { M.tile('liso'); hoja(M, { x, y: 0, z, rumbo: a, elev: 1.5, largo: h, ancho: 0.012, segs: 1, caida: 0, plano: true, col: [0.5, 0.7, 0.3], viento: 0.3 }); }
      const xt = x + Math.cos(a) * Math.cos(1.5) * h, zt = z + Math.sin(a) * Math.cos(1.5) * h;
      for (let b = 0; b < (det ? 7 : 1); b++) {
        const lado = b % 2 ? 1 : -1, y = cuelga ? h - b * 0.085 : h + b * 0.075;
        hoja(M.tile('petalo'), { x: xt, y, z: zt, rumbo: a + (lado > 0 ? 0 : Math.PI), elev: cuelga ? -0.35 : 0.5, largo: det ? 0.15 : 0.3, ancho: det ? 0.03 : 0.07, segs: 1, caida: 0, quilla: 0.9, plano: true, col: [0.9, 0.04, 0.03], colPunta: cuelga ? [1.0, 0.8, 0.1] : [1.0, 0.45, 0.05], viento: 0.3 });
      }
      flores.push([xt, h + 0.2, zt]);
    }
  } else if (tipo === 'ave') {
    const n = det ? 9 : 4;
    for (let i = 0; i < n; i++) {
      const a = i * 2.4 + r(), d = 0.08 + r() * 0.14, e = 1.45 - r() * 0.3, L = 0.6 + r() * 0.3, x = Math.cos(a) * d, z = Math.sin(a) * d;
      if (det) { M.tile('liso'); hoja(M, { x, y: 0, z, rumbo: a, elev: e, largo: L, ancho: 0.013, segs: 1, caida: 0, plano: true, col: [0.5, 0.66, 0.4], viento: 0.2 }); }
      hoja(M.tile('platano'), { x: x + Math.cos(a) * Math.cos(e) * L * (det ? 0.92 : 0), y: det ? Math.sin(e) * L * 0.92 : 0, z: z + Math.sin(a) * Math.cos(e) * L * (det ? 0.92 : 0), rumbo: a, elev: e - 0.1, largo: det ? 0.6 : 1.3, ancho: 0.13, segs: det ? 3 : 1, caida: 0.5, quilla: 0.35, plano: !det, col: [0.72, 0.92, 0.86], viento: 0.5, u0: 0.06 });
    }
    for (let k = 0; k < (det ? 4 : 2); k++) {                             // la flor: pico horizontal, cresta naranja y lengua azul
      const a = k * 1.7 + r() * 2, d = 0.1 + r() * 0.1, h = 1.05 + r() * 0.35, x = Math.cos(a) * d, z = Math.sin(a) * d;
      if (det) { M.tile('liso'); hoja(M, { x, y: 0, z, rumbo: a, elev: 1.52, largo: h, ancho: 0.011, segs: 1, caida: 0, plano: true, col: [0.46, 0.62, 0.36], viento: 0.25 }); }
      const xt = x + Math.cos(a) * 0.05 * h, zt = z + Math.sin(a) * 0.05 * h;
      M.tile('petalo');
      hoja(M, { x: xt, y: h, z: zt, rumbo: a, elev: 0.12, largo: 0.19, ancho: 0.028, segs: 1, caida: 0, quilla: 1.0, plano: true, col: [0.36, 0.5, 0.3], colPunta: [0.6, 0.25, 0.3], viento: 0.3 });
      const ks = det ? [1.25, 0.95, 0.62] : [1.0];
      for (const e of ks) hoja(M, { x: xt + Math.cos(a) * 0.04, y: h + 0.01, z: zt + Math.sin(a) * 0.04, rumbo: a, elev: e, largo: det ? 0.15 : 0.3, ancho: det ? 0.022 : 0.07, segs: 1, caida: 0, quilla: 0.5, plano: true, col: [1.0, 0.36, 0.02], colPunta: [1.0, 0.62, 0.05], viento: 0.3 });
      if (det) hoja(M, { x: xt + Math.cos(a) * 0.06, y: h + 0.01, z: zt + Math.sin(a) * 0.06, rumbo: a, elev: 0.36, largo: 0.12, ancho: 0.012, segs: 1, caida: 0, quilla: 0.4, plano: true, col: [0.10, 0.14, 0.75], viento: 0.3 });
      flores.push([xt, h + 0.1, zt]);
    }
  } else {                                                                // jengibre rojo: cañas con hojas alternas y cono de brácteas
    const n = det ? 6 : 3;
    for (let i = 0; i < n; i++) {
      const a = i * 2.4 + r(), e = 1.3 - r() * 0.35, L = 1.1 + r() * 0.6, d = 0.1 + r() * 0.12, x = Math.cos(a) * d, z = Math.sin(a) * d, ca = Math.cos(a) * Math.cos(e), sa = Math.sin(a) * Math.cos(e), se = Math.sin(e);
      if (det) { M.tile('liso'); hoja(M, { x, y: 0, z, rumbo: a, elev: e, largo: L, ancho: 0.011, segs: 1, caida: 0, plano: true, col: [0.44, 0.6, 0.28], viento: 0.3 }); }
      for (let q = det ? 2 : 4; q < 9; q += det ? 1 : 3) { const t = q / 9; hoja(M.tile('platano'), { x: x + ca * L * t, y: se * L * t, z: z + sa * L * t, rumbo: a + (q % 2 ? 1.3 : -1.3), elev: 0.35, largo: det ? 0.36 : 0.7, ancho: det ? 0.055 : 0.11, segs: det ? 2 : 1, caida: 0.6, quilla: 0.25, plano: true, col: [0.8, 1, 0.8], viento: 0.2 + t * 0.4, u0: 0.1 }); }
      if (i % 2 === 0) {
        const xt = x + ca * L, yt = se * L, zt = z + sa * L;
        M.tile('petalo');
        for (let f = 0; f < (det ? 4 : 1); f++) for (let b = 0; b < (det ? 4 : 2); b++) hoja(M, { x: xt + ca * f * 0.04, y: yt + se * f * 0.05, z: zt + sa * f * 0.04, rumbo: b * (det ? 1.571 : 3.14) + f * 0.8, elev: 0.75 + f * 0.12, largo: det ? 0.085 - f * 0.012 : 0.16, ancho: det ? 0.024 : 0.05, segs: 1, caida: 0, quilla: 0.6, plano: true, col: [0.66, 0.02, 0.05], colPunta: [1.0, 0.10, 0.10], viento: 0.5 });
        flores.push([xt, yt + 0.1, zt]);
      }
    }
  }
  return { M, alto: 1.8, copa: 0.9, flores };
}

function helecho(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), n = det ? 10 : 5;
  for (let i = 0; i < n; i++) { const t = i / (n - 1), a = i * 2.39996 + r(); hoja(M.tile('helecho'), { x: Math.cos(a) * 0.04, y: 0.02, z: Math.sin(a) * 0.04, rumbo: a, elev: lerp(1.2, 0.35, t) + (r() - 0.5) * 0.2, largo: 0.75 + r() * 0.45, ancho: 0.135, segs: det ? 3 : 2, caida: 1.3 + t * 0.5, quilla: 0.12, plano: true, col: por([1, 1, 1], 1.05 - 0.25 * t), viento: 0.35 }); }
  return { M, alto: 0.9, copa: 0.9 };
}
function monstera(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), n = det ? 8 : 4;
  for (let i = 0; i < n; i++) {
    const a = i * 2.39996 + r(), e = 1.25 - r() * 0.6, L = 0.45 + r() * 0.45, ca = Math.cos(a), sa = Math.sin(a), x = ca * Math.cos(e) * L, y = Math.sin(e) * L, z = sa * Math.cos(e) * L;
    if (det) { M.tile('liso'); hoja(M, { x: 0, y: 0, z: 0, rumbo: a, elev: e, largo: L, ancho: 0.012, segs: 1, caida: 0, plano: true, col: [0.4, 0.62, 0.3], viento: 0.15 }); }
    hoja(M.tile('monstera'), { x: x - ca * 0.1, y, z: z - sa * 0.1, rumbo: a, elev: e - 0.85, largo: 0.55 + r() * 0.2, ancho: 0.27 + r() * 0.06, segs: 2, caida: 0.5, quilla: 0.18, plano: !det, col: por([1, 1, 1], 0.85 + r() * 0.25), viento: 0.3, vientoBase: 0.1 });
  }
  return { M, alto: 1.1, copa: 0.8 };
}
function pastoAlto(semilla, det) {
  const r = azarDe(semilla), M = new Malla().tile('pastoAlto'), n = det ? 5 : 2;
  for (let i = 0; i < n; i++) { const a = i * 3.1416 / n + r() * 0.4, alto = 1.2 + r() * 0.5, an = 0.5 + r() * 0.2, cx = Math.cos(a) * an, cz = Math.sin(a) * an, ox = (r() - 0.5) * 0.3, oz = (r() - 0.5) * 0.3;
    const q = [M.vert(ox - cx, 0, oz - cz, 0, 1, 0, 0, 1, 0.8, 0), M.vert(ox + cx, 0, oz + cz, 0, 1, 0, 1, 1, 0.8, 0), M.vert(ox + cx * 1.3, alto, oz + cz * 1.3, 0, 1, 0, 1, 0, 1.05, 0.5), M.vert(ox - cx * 1.3, alto, oz - cz * 1.3, 0, 1, 0, 0, 0, 1.05, 0.5)]; M.cuad(q[0], q[1], q[2], q[3]); }
  return { M, alto: 1.6, copa: 0.7 };
}
function floresBajas(semilla, col) {
  const r = azarDe(semilla), M = new Malla(), cn = [0, -0.2, 0], flores = [];
  penacho(M, r, { cx: 0, cy: 0.12, cz: 0, rx: 0.34, ry: 0.14, n: 5, tam: 0.2, hojas: 'ramaChica', col: [0.85, 1, 0.8], cn, viento: 0.12, bajo: 0.2 });
  M.tile('florChica');
  for (let i = 0; i < 9; i++) { const a = r() * 6.283, d = Math.sqrt(r()) * 0.34, x = Math.cos(a) * d, z = Math.sin(a) * d, y = 0.2 + r() * 0.12; tarjeta(M, x, y, z, Math.cos(a) * 0.5, 1, Math.sin(a) * 0.5, 0.05 + r() * 0.02, r() * 6, por(col, 0.9 + r() * 0.3), 0.15, [x, y - 0.3, z]); flores.push([x, y, z]); }
  return { M, alto: 0.35, copa: 0.4, flores };
}
/** Orquídea: vara arqueada con flores, pegada a un tronco (crece hacia +x). */
function orquidea(semilla, col) {
  const r = azarDe(semilla), M = new Malla(), flores = [];
  for (let i = 0; i < 4; i++) hoja(M.tile('platano'), { x: 0, y: 0, z: 0, rumbo: (i - 1.5) * 0.7, elev: 0.5 + r() * 0.5, largo: 0.3 + r() * 0.1, ancho: 0.035, segs: 2, caida: 1.2, quilla: 0.4, plano: true, col: [0.7, 0.9, 0.7], viento: 0.1, u0: 0.12 });
  for (let v = 0; v < 2; v++) {
    const rumbo = (v - 0.5) * 0.9 + (r() - 0.5) * 0.3; let x = 0, y = 0, z = 0, e = 0.9;
    for (let k = 0; k < 8; k++) {
      const x1 = x + Math.cos(rumbo) * Math.cos(e) * 0.085, y1 = y + Math.sin(e) * 0.085, z1 = z + Math.sin(rumbo) * Math.cos(e) * 0.085;
      M.tile('liso'); const a = M.vert(x, y - 0.004, z, 0, 0, 1, 0.5, 0.5, [0.3, 0.45, 0.2], 0.1), b = M.vert(x, y + 0.004, z, 0, 0, 1, 0.5, 0.5, [0.3, 0.45, 0.2], 0.1), c = M.vert(x1, y1 + 0.004, z1, 0, 0, 1, 0.5, 0.5, [0.3, 0.45, 0.2], 0.15), d = M.vert(x1, y1 - 0.004, z1, 0, 0, 1, 0.5, 0.5, [0.3, 0.45, 0.2], 0.15); M.cuad(a, b, c, d);
      x = x1; y = y1; z = z1; e -= 0.2;
      if (k > 1) { M.tile('orquidea'); tarjeta(M, x, y - 0.02, z, Math.cos(rumbo) * 0.8 + (r() - 0.5) * 0.6, 0.35, Math.sin(rumbo) * 0.8 + (r() - 0.5) * 0.9, 0.05, Math.PI + (r() - 0.5) * 0.4, col, 0.15, [x - 0.3, y - 0.3, z]); flores.push([x, y, z]); }
    }
  }
  return { M, alto: 0.5, copa: 0.4, flores };
}
/** Seto recortado: tramo de 1.5 m (se alinea con la calle). */
function seto(semilla, det) {
  const rd = azarDe(semilla), M = new Malla(), cn = [0, -0.4, 0];
  penacho(M, rd, { cx: 0, cy: 0.45, cz: 0, rx: 0.82, ry: 0.46, rz: 0.38, n: det ? 22 : 3, tam: det ? 0.3 : 0.7, hojas: 'ramaChica', col: [0.72, 0.9, 0.7], cn, viento: 0.08, bajo: -0.7 });
  return { M, alto: 0.9, copa: 0.8 };
}
/** Matas de pasto para el tapiz vivo que acompaña al caminante. */
function mataPasto(alto, ancho, col) {
  const M = new Malla().tile('pasto');
  for (let i = 0; i < 3; i++) {
    const a = i * 1.047 + 0.3, cx = Math.cos(a) * ancho, cz = Math.sin(a) * ancho;
    const k = (i === 1 ? -1 : 1) * alto * 0.75, tx = -Math.sin(a) * k, tz = Math.cos(a) * k;       // cada plano se tiende hacia un lado: desde arriba cubre el suelo
    const q = [M.vert(-cx, -0.03, -cz, 0, 1, 0, 0, 1, por(col, 0.8), 0), M.vert(cx, -0.03, cz, 0, 1, 0, 1, 1, por(col, 0.8), 0), M.vert(cx * 1.15 + tx, alto, cz * 1.15 + tz, 0, 1, 0, 1, 0, col, alto * 0.6), M.vert(-cx * 1.15 + tx, alto, -cz * 1.15 + tz, 0, 1, 0, 0, 0, col, alto * 0.6)];
    M.cuad(q[0], q[1], q[2], q[3]);
  }
  return M;
}

// ── Catálogo ────────────────────────────────────────────────────────────────────────────────
/**
 * Devuelve { mat, cat, lista }. `lista[id]` = { nombre, clase, cerca (geometría), lejos (datos crudos o null), tronco, alto, copa,
 * flores, frutas }; `cat[nombre]` = ids de sus variantes. Clases: 'arbol' (se ve desde toda la isla y da sombra),
 * 'mata' (arbustos: silueta lejana hasta ~450 m) y 'chica' (sólo cerca del caminante).
 */
export function especies(calidad) {
  const mat = materialesFlora(calidad), cat = {}, lista = [];
  const pon = (nombre, clase, variantes, gen) => {
    cat[nombre] = [];
    for (let v = 0; v < variantes; v++) {
      const c = gen(v, 1), l = clase === 'chica' ? null : gen(v, 0);
      const e = { id: lista.length, nombre, clase, cerca: c.M.geo(), lejos: l ? l.M.datos() : null, tronco: c.tronco || 0, alto: c.alto || 1, copa: c.copa || 1, flores: c.flores || [], frutas: c.frutas || [], tris: c.M.i.length / 3, trisLejos: l ? l.M.i.length / 3 : 0 };
      lista.push(e); cat[nombre].push(e.id);
    }
  };
  let s = 100;
  for (const [nombre, vs] of Object.entries(PALMAS)) { const base = s += 10; pon(nombre, nombre === 'palmita' ? 'mata' : 'arbol', nombre === 'palmita' ? 2 : vs.length * (nombre === 'cocotero' ? 2 : 1), (v, d) => palma(base + v, vs[v % vs.length], d)); }
  for (const [nombre, vs] of Object.entries(ARBOLES)) { const base = s += 10, n = nombre === 'selva' ? 8 : nombre === 'ceiba' || nombre === 'mango' || nombre === 'flamboyan' ? 2 : vs.length * 2; pon(nombre, 'arbol', n, (v, d) => arbol(base + v, vs[v % vs.length], d)); }
  pon('plumeria', 'arbol', 3, (v, d) => plumeria(400 + v, v === 2, d));
  pon('papaya', 'arbol', 2, (v, d) => papaya(410 + v, d));
  pon('platanera', 'mata', 3, (v, d) => platanera(420 + v, v !== 1, d));
  pon('arbusto', 'mata', 2, (v, d) => mata(430 + v, { cy: 0.7, rx: 0.8 + v * 0.2, ry: 0.65, n: 18, tam: 0.42, hojas: v ? 'ramaAncha' : 'ramaChica', col: [0.82, 0.95, 0.8] }, d));
  pon('croton', 'mata', 2, (v, d) => mata(436 + v, { cy: 0.6, rx: 0.6, ry: 0.55, n: 16, tam: 0.36, hojas: 'ramaAncha', col: [1.0, 0.95, 0.5], brote: { frac: 0.5, col: v ? [1.6, 0.45, 0.3] : [1.5, 1.1, 0.3] } }, d));
  [ROJO, ROSA, AMARILLO, CORAL].forEach((c, k) => pon('hibisco' + k, 'mata', 1, (v, d) => mata(440 + k, HIBISCO(c), d)));
  [MAGENTA, MORADO, NARANJA, BLANCO].forEach((c, k) => { pon('buganvilia' + k, 'mata', 1, (v, d) => mata(450 + k, BUGAN(c, 'mata'), d)); pon('buganviliaTrepa' + k, 'mata', 1, (v, d) => mata(460 + k, BUGAN(c, 'trepa'), d)); });
  [MAGENTA, MORADO].forEach((c, k) => pon('buganviliaTecho' + k, 'mata', 1, (v, d) => mata(470 + k, BUGAN(c, 'techo'), d)));
  pon('seto', 'mata', 2, (v, d) => seto(480 + v, d));
  pon('heliconia', 'mata', 2, (v, d) => macolla(490 + v, 'heliconia', d));
  pon('ave', 'mata', 2, (v, d) => macolla(500 + v, 'ave', d));
  pon('jengibre', 'mata', 2, (v, d) => macolla(510 + v, 'jengibre', d));
  pon('helecho', 'chica', 2, v => helecho(520 + v, 1));
  pon('monstera', 'chica', 2, v => monstera(530 + v, 1));
  pon('pastoAlto', 'chica', 2, v => pastoAlto(540 + v, 1));
  [BLANCO, AMARILLO, ROSA, [0.5, 0.3, 1.0]].forEach((c, k) => pon('flores' + k, 'chica', 1, () => floresBajas(550 + k, c)));
  [[1, 1, 1], [1.0, 0.8, 1.0], [1.0, 0.9, 0.5]].forEach((c, k) => pon('orquidea' + k, 'chica', 1, () => orquidea(560 + k, c)));
  // Tapiz: pasto corto de jardín, pasto silvestre, y los helechos/monsteras del sotobosque
  const tapiz = {
    cesped: mataPasto(0.13, 0.26, [0.88, 0.68, 0.95]).geo(), silvestre: mataPasto(0.5, 0.42, [0.66, 0.6, 0.7]).geo(),
    helecho: helecho(521, 0).M.geo(), monstera: monstera(531, 0).M.geo(), flores: floresBajas(551, AMARILLO).M.geo(),
  };
  return { mat, cat, lista, tapiz, TILES };
}
