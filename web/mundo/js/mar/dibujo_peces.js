// RLR · Isla La Encantada — Ricardo López Reyero
// El pincel del mar: dibuja a cada animal de especies.js, de perfil (peces) o visto desde arriba (rayas y tortugas), en dos láminas.
// La malla de peces.js usa exactamente la misma silueta que se dibuja aquí, así que cuerpo y pintura siempre coinciden.
//   lamina de peces     8 × 8 cuadros de 512 × 256; abajo a la derecha de cada cuadro va su aleta del pecho
//   lamina de grandes   4 × 4 cuadros de 512 × 256: rayas, tortugas, delfín y lobo marino
//
// Los trazos que entiende `pinta` (x y anchos en % del largo; f = −1 vientre … +1 lomo; siempre recortados al cuerpo):
//   linea color · brillo · escamas color · mancha x f radio color · lunares cuántos r0 r1 color [x0 x1 f0 f1] · nubes cuántas r0 r1 color
//   barra x ancho color [f0 f1 inclinación] · raya f ancho color [x0 x1] · banda [[x,f]…] ancho color · garabatos cuántos ancho color [x0 x1]
//   velo x radio color · delante x color suave · detras x color suave · encima [[x,f]…] color · abajo f color
//   pico color · rayosOjo cuántos color · puas cuántas largo color · branquias x color · reja color
import * as THREE from 'three';
import { sorteo } from '../nucleo/sorteo.js';
import { PECES, PLANOS, TORTUGAS } from './especies.js';

const TAU = Math.PI * 2, _RLR = 'Ricardo López Reyero';
export const COLS = 8, FILS = 8, GRANDES = [...Object.keys(PLANOS), ...Object.keys(TORTUGAS), 'delfin', 'lobo'];
const CORTES = [0, 0.05, 0.13, 0.25, 0.42, 0.60, 0.80, 1];

/** Curva suave por los puntos (xs, ys). */
function curva(xs, ys, x) {
  const n = xs.length; if (x <= xs[0]) return ys[0]; if (x >= xs[n - 1]) return ys[n - 1];
  let i = 0; while (x > xs[i + 1]) i++;
  const h = xs[i + 1] - xs[i], t = (x - xs[i]) / h, pend = k => k <= 0 ? (ys[1] - ys[0]) / (xs[1] - xs[0]) : k >= n - 1 ? (ys[n - 1] - ys[n - 2]) / (xs[n - 1] - xs[n - 2]) : (ys[k + 1] - ys[k - 1]) / (xs[k + 1] - xs[k - 1]);
  const m0 = pend(i) * h, m1 = pend(i + 1) * h, t2 = t * t, t3 = t2 * t;
  return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * m0 + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * m1;
}
/** La silueta en el corte t (0 hocico … 1 arranque de la cola), en largos de pez: { x, sup, inf }. */
export function perfil(e, t) { return { x: 0.5 - t * (0.5 - e.cola0 / 100), sup: Math.max(0.002, curva(CORTES, e.lomo, t) / 100), inf: -Math.max(0.002, curva(CORTES, e.panza, t) / 100) }; }
const corteDe = (e, x) => (0.5 - x) / (0.5 - e.cola0 / 100);

/** Cómo cabe el pez en su cuadro: U = puntos por largo de pez, oy = cuánto se corre hacia abajo para centrarlo. */
export function encuadre(e) {
  if (e._u) return e._u;
  let s = 0, i = 0;
  for (let k = 0; k <= 40; k++) { const q = perfil(e, k / 40); s = Math.max(s, q.sup); i = Math.max(i, -q.inf); }
  for (const [lista, sg] of [[e.dorsal, 1], [e.anal, -1]]) for (const a of lista || []) for (const [t, h] of a) { const q = perfil(e, t); if (sg > 0) s = Math.max(s, q.sup + h / 100); else i = Math.max(i, -q.inf + h / 100); }
  s = Math.max(s, e.cola[1] / 100 * (e.cola[0] === 'tiburon' ? 1.25 : 1)); i = Math.max(i, e.cola[1] / 100);
  let U = Math.min(500, 246 / (s + i + 0.02)); const oy = (s - i) / 2;
  if (e.pect) for (let k = 0; k < 60; k++) { let toca = false; for (let j = 0; j < 14; j++) { const q = perfil(e, j / 40); if (q.x * U > 209 && (oy - q.inf) * U > 81) toca = true; } if (!toca) break; U *= 0.985; }      // que la quijada no tape la aleta del pecho
  return (e._u = { U, oy });
}

const transparente = c => c.startsWith('rgba') ? c.replace(/[\d.]+\)$/, '0)') : `rgba(${parseInt(c.slice(1, 3), 16)},${parseInt(c.slice(3, 5), 16)},${parseInt(c.slice(5, 7), 16)},0)`;

function pintaPez(g, e, nombre) {
  const { U, oy } = encuadre(e), X = x => x * U, Y = y => -(y - oy) * U, r = sorteo(88).en(nombre);
  const fin = -0.5 + (e.filamento || 0) / 100, pe = perfil(e, 1), xc = e.cola0 / 100;
  const [aCol, aBorde] = e.aletas;
  g.fillStyle = `rgba(${parseInt(aCol.slice(1, 3), 16)},${parseInt(aCol.slice(3, 5), 16)},${parseInt(aCol.slice(5, 7), 16)},0.03)`;       // para que la orilla de las aletas no se aclare de lejos
  g.fillRect(-256, -128, 512, 256);
  g.lineCap = g.lineJoin = 'round';

  // ── Cola ──
  const [forma, altoC, colC, bordeC] = e.cola, h = altoC / 100;
  if (forma !== 'nada') {
    const xr = xc + 0.03, traza = () => {
      g.beginPath(); g.moveTo(X(xr), Y(pe.sup));
      if (forma === 'tiburon') {                                                        // el lóbulo de arriba, mucho más largo
        const L = xc - fin; g.quadraticCurveTo(X(xc - L * 0.35), Y(pe.sup + h * 0.35), X(fin), Y(h * 1.2)); g.quadraticCurveTo(X(fin + L * 0.1), Y(h * 0.75), X(fin + L * 0.42), Y(h * 0.22));
        g.quadraticCurveTo(X(xc - L * 0.42), Y(-h * 0.05), X(xc - L * 0.55), Y(-h * 0.72)); g.quadraticCurveTo(X(xc - L * 0.2), Y(-h * 0.4), X(xr), Y(pe.inf)); g.closePath(); return;
      }
      const hondo = { horquilla: 0.55, luna: 0.38, recta: 0.06, redonda: -0.2, punta: -0.5 }[forma] * (xc - fin);
      const xp = forma === 'redonda' ? fin + (xc - fin) * 0.22 : fin;
      g.quadraticCurveTo(X(xc - (xc - fin) * 0.35), Y(pe.sup + (h - pe.sup) * 0.62), X(xp), Y(h));
      if (forma === 'luna') { g.quadraticCurveTo(X(xp + hondo * 1.05), Y(h * 0.62), X(fin + hondo), Y(0)); g.quadraticCurveTo(X(xp + hondo * 1.05), Y(-h * 0.62), X(xp), Y(-h)); }
      else if (forma === 'horquilla') { g.quadraticCurveTo(X(xp + hondo * 0.62), Y(h * 0.34), X(fin + hondo), Y(0)); g.quadraticCurveTo(X(xp + hondo * 0.62), Y(-h * 0.34), X(xp), Y(-h)); }
      else { g.quadraticCurveTo(X(fin + hondo), Y(h * 0.45), X(fin + hondo * (forma === 'redonda' ? 0.2 : 1)), Y(0)); g.quadraticCurveTo(X(fin + hondo), Y(-h * 0.45), X(xp), Y(-h)); }
      g.quadraticCurveTo(X(xc - (xc - fin) * 0.35), Y(pe.inf - (h + pe.inf) * 0.62), X(xr), Y(pe.inf)); g.closePath();
    };
    traza(); g.fillStyle = colC; g.fill();
    g.save(); traza(); g.clip();
    g.strokeStyle = 'rgba(0,0,0,.17)'; g.lineWidth = 1; for (let k = -7; k <= 7; k++) { g.beginPath(); g.moveTo(X(xc + 0.01), Y(pe.sup * k / 8)); g.lineTo(X(fin - 0.02), Y(h * 1.15 * k / 7)); g.stroke(); }
    if (bordeC && !e.punta) { traza(); g.strokeStyle = bordeC; g.lineWidth = 7; g.stroke(); g.fillStyle = colC; g.fillRect(X(xc - (xc - fin) * 0.4), Y(h), (xc - fin) * 0.5 * U, h * 2 * U); }
    if (bordeC && e.punta) { g.fillStyle = bordeC; g.beginPath(); g.arc(X(fin), Y(h * 1.15), h * 0.62 * U, 0, 7); g.fill(); }
    g.restore();
    if (e.filamento) { g.strokeStyle = colC; g.lineWidth = 1.6; g.beginPath(); g.moveTo(X(fin + 0.03), Y(0)); g.lineTo(X(-0.497), Y(0.002)); g.stroke(); }
  }

  // ── Dorsal y anal: velas con sus radios ──
  const atras = e.atras ?? 0.42;
  const aleta = (pts, sg) => {
    const m = 26, t0 = pts[0][0], t1 = pts.at(-1)[0], xs = pts.map(p => p[0]), ys = pts.map(p => p[1]), base = [], cima = [], lista = [...new Set([...Array.from({ length: m + 1 }, (_, k) => t0 + (t1 - t0) * k / m), ...xs])].sort((a, b) => a - b);
    for (const t of lista) { let i = 0; while (i < xs.length - 2 && t > xs[i + 1]) i++; const s = Math.min(1, Math.max(0, (t - xs[i]) / (xs[i + 1] - xs[i]))), a = (ys[i] + (ys[i + 1] - ys[i]) * (s * s * (3 - 2 * s) * 0.5 + s * 0.5)) / 100, q = perfil(e, t), y = sg > 0 ? q.sup : q.inf; base.push([q.x, y - sg * 0.014]); cima.push([q.x - a * atras, y + sg * a]); }
    const traza = () => { g.beginPath(); g.moveTo(X(base[0][0]), Y(base[0][1])); for (const p of cima) g.lineTo(X(p[0]), Y(p[1])); for (let k = base.length - 1; k >= 0; k--) g.lineTo(X(base[k][0]), Y(base[k][1])); g.closePath(); };
    traza(); g.fillStyle = aCol; g.fill();
    g.save(); traza(); g.clip();
    g.strokeStyle = 'rgba(0,0,0,.2)'; g.lineWidth = 1; for (let k = 1; k < base.length; k += 1) { g.beginPath(); g.moveTo(X(base[k][0]), Y(base[k][1])); g.lineTo(X(cima[k][0]), Y(cima[k][1])); g.stroke(); }
    if (aBorde) { if (e.punta) { const c = cima.reduce((a, b) => sg * b[1] > sg * a[1] ? b : a); g.fillStyle = aBorde; g.beginPath(); g.arc(X(c[0] - 0.004), Y(c[1]), 0.026 * U, 0, 7); g.fill(); } else { g.strokeStyle = aBorde; g.lineWidth = 4; g.beginPath(); cima.forEach((p, k) => k ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1]))); g.stroke(); } }
    g.restore();
  };
  for (const a of e.dorsal || []) aleta(a, 1);
  for (const a of e.anal || []) aleta(a, -1);
  if (e.pect && !e.punta && e.cola[0] !== 'tiburon') { const q = perfil(e, 0.36), l = Math.max(0.035, Math.min(0.1, -q.inf * 0.6)); g.fillStyle = aCol; g.beginPath(); g.moveTo(X(q.x + 0.02), Y(q.inf + 0.012)); g.quadraticCurveTo(X(q.x - l * 0.4), Y(q.inf - l * 0.35), X(q.x - l * 1.15), Y(q.inf - l * 0.62)); g.quadraticCurveTo(X(q.x - l * 0.95), Y(q.inf - l * 0.05), X(q.x - 0.055), Y(q.inf + 0.012)); g.fill(); }   // las del vientre
  if (e.barbas) { g.strokeStyle = e.barbas; g.lineWidth = 3; g.beginPath(); g.moveTo(X(0.46), Y(perfil(e, 0.05).inf)); g.quadraticCurveTo(X(0.43), Y(perfil(e, 0.1).inf - 0.035), X(0.37), Y(perfil(e, 0.16).inf - 0.02)); g.stroke(); }

  // ── Cuerpo ──
  const N = 44, cuerpo = () => { g.beginPath(); for (let k = 0; k <= N; k++) { const q = perfil(e, k / N); k ? g.lineTo(X(q.x), Y(q.sup)) : g.moveTo(X(q.x), Y(q.sup * 0.6)); } for (let k = N; k >= 0; k--) { const q = perfil(e, k / N); g.lineTo(X(q.x), Y(q.inf * (k ? 1 : 0.6))); } g.closePath(); };
  const enF = (x, f) => { const q = perfil(e, Math.min(1, Math.max(0, corteDe(e, x)))); return f >= 0 ? q.sup * f + (q.sup + q.inf) * 0.5 * (1 - f) : -q.inf * f + (q.sup + q.inf) * 0.5 * (1 + f); };      // de «f» (−1…1) a la altura en ese punto
  const cont = (pts, n = 24) => { const o = [], xs = pts.map(p => -p[0] / 100), fs = pts.map(p => p[1]); const asc = xs[0] < xs.at(-1), a = asc ? xs : [...xs].reverse(), b = asc ? fs : [...fs].reverse(); for (let k = 0; k <= n; k++) { const x = a[0] + (a.at(-1) - a[0]) * k / n; let i = 0; while (i < a.length - 2 && x > a[i + 1]) i++; const s = (x - a[i]) / (a[i + 1] - a[i] || 1), q = s * s * (3 - 2 * s); o.push([-x, enF(-x, b[i] + (b[i + 1] - b[i]) * q)]); } return o; };
  const linea = pts => { g.beginPath(); pts.forEach((p, k) => k ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1]))); };
  const maxS = Math.max(...e.lomo) / 100, maxI = Math.max(...e.panza) / 100;
  cuerpo(); g.lineWidth = 2; g.strokeStyle = e.color[1]; g.stroke();
  const gr = g.createLinearGradient(0, Y(maxS), 0, Y(-maxI)); gr.addColorStop(0, e.color[0]); gr.addColorStop(0.16, e.color[0]); gr.addColorStop(0.48, e.color[1]); gr.addColorStop(0.62, e.color[1]); gr.addColorStop(1, e.color[2]);
  g.fillStyle = gr; g.fill();
  g.save(); cuerpo(); g.clip();
  const todo = () => g.fillRect(-256, -128, 512, 256), azarX = (x0, x1) => (x0 + r() * (x1 - x0)) / 100;
  const TRAZO = {
    linea: c => { g.strokeStyle = c; g.lineWidth = 1.8; linea(cont([[27, 0.42], [12, 0.45], [-6, 0.1], [e.cola0, 0]])); g.stroke(); },
    brillo: () => { const v = g.createLinearGradient(0, Y(maxS * 0.55), 0, Y(-maxI * 0.4)); v.addColorStop(0, 'rgba(255,255,255,0)'); v.addColorStop(0.5, 'rgba(255,255,255,.30)'); v.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = v; todo(); },
    escamas: c => { g.strokeStyle = c; g.lineWidth = 1.2; const d = 0.026; for (let y = -0.34, j = 0; y < 0.34; y += d * 0.62, j++) for (let x = -0.42 + (j & 1 ? d / 2 : 0); x < 0.30; x += d) { g.beginPath(); g.arc(X(x), Y(y), d * 0.54 * U, 1.9, 4.4); g.stroke(); } },
    mancha: (x, f, q, c) => { const y = enF(x / 100, f), v = g.createRadialGradient(X(x / 100), Y(y), 0, X(x / 100), Y(y), q / 100 * U); v.addColorStop(0, c); v.addColorStop(0.78, c); v.addColorStop(1, transparente(c)); g.fillStyle = v; g.beginPath(); g.arc(X(x / 100), Y(y), q / 100 * U, 0, 7); g.fill(); },
    lunares: (n, q0, q1, c, x0 = e.cola0 - 2, x1 = 47, f0 = -0.95, f1 = 1) => { g.fillStyle = c; const puestos = []; for (let k = 0, s = 0; k < n && s < n * 6; s++) { const x = azarX(x0, x1), y = enF(x, f0 + r() * (f1 - f0)), q = (q0 + r() * (q1 - q0)) / 100; if (puestos.some(p => (p[0] - x) ** 2 + (p[1] - y) ** 2 < (p[2] + q) ** 2 * 1.35)) continue; puestos.push([x, y, q]); k++; g.beginPath(); g.ellipse(X(x), Y(y), q * U, q * U * (0.8 + r() * 0.3), r() * 3, 0, 7); g.fill(); } },
    nubes: (n, q0, q1, c) => { for (let k = 0; k < n; k++) { const x = azarX(e.cola0, 46), y = enF(x, r() * 1.9 - 0.9), q = (q0 + r() * (q1 - q0)) / 100 * U; for (let j = 0; j < 4; j++) { const a = X(x) + (r() - 0.5) * q * 1.6, b = Y(y) + (r() - 0.5) * q * 1.2, v = g.createRadialGradient(a, b, 0, a, b, q * 0.75); v.addColorStop(0, c); v.addColorStop(0.55, c); v.addColorStop(1, transparente(c)); g.fillStyle = v; g.beginPath(); g.arc(a, b, q * 0.75, 0, 7); g.fill(); } } },
    barra: (x, w, c, f0 = -1.1, f1 = 1.1, inc = 0) => { g.fillStyle = c; g.beginPath(); const L = [], R = []; for (let k = 0; k <= 10; k++) { const f = f0 + (f1 - f0) * k / 10, cx = x / 100 + inc / 100 * f * 0.5 - 0.008 * (1 - f * f), y = enF(x / 100, f), a = w / 200 * (0.7 + 0.3 * Math.sin(Math.PI * k / 10)) ; L.push([cx - a, y]); R.push([cx + a, y]); } [...L, ...R.reverse()].forEach((p, k) => k ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1]))); g.closePath(); g.fill(); },
    raya: (f, w, c, x0 = e.cola0 - 3, x1 = 49) => { g.strokeStyle = c; g.lineWidth = w / 100 * U; linea(cont([[x1, f * 0.85], [(x0 + x1) / 2, f], [x0, f * 0.8]])); g.stroke(); },
    banda: (pts, w, c) => { g.strokeStyle = c; g.lineWidth = w / 100 * U; linea(cont(pts)); g.stroke(); },
    garabatos: (n, w, c, x0 = e.cola0, x1 = 46) => { const q = sorteo(9).en(nombre, n); g.strokeStyle = c; g.lineWidth = w / 100 * U; for (let k = 0; k < n; k++) { let x = (x0 + q() * (x1 - x0)) / 100, y = enF(x, q() * 1.9 - 0.95), a = q() * TAU; g.beginPath(); g.moveTo(X(x), Y(y)); for (let j = 0; j < 5; j++) { a += (q() - 0.5) * 2.2; x += Math.cos(a) * 0.012; y += Math.sin(a) * 0.012; g.lineTo(X(x), Y(y)); } g.stroke(); } },
    velo: (x, q, c) => { const v = g.createRadialGradient(X(x / 100), Y(0), 0, X(x / 100), Y(0), q / 100 * U); v.addColorStop(0, c); v.addColorStop(1, transparente(c)); g.fillStyle = v; todo(); },
    delante: (x, c, s = 6) => { const v = g.createLinearGradient(X((x - s / 2) / 100), 0, X((x + s / 2) / 100), 0); v.addColorStop(0, transparente(c)); v.addColorStop(1, c); g.fillStyle = v; todo(); },
    detras: (x, c, s = 6) => { const v = g.createLinearGradient(X((x + s / 2) / 100), 0, X((x - s / 2) / 100), 0); v.addColorStop(0, transparente(c)); v.addColorStop(1, c); g.fillStyle = v; todo(); },
    encima: (pts, c) => { g.fillStyle = c; const l = pts.map(([x, f]) => [x / 100, enF(x / 100, f)]); g.beginPath(); g.moveTo(X(l[0][0]), Y(l[0][1])); for (let k = 1; k < l.length; k++) { const a = l[k - 1], b = l[k]; g.quadraticCurveTo(X((a[0] + b[0]) / 2), Y((a[1] + b[1]) / 2 + 0.004), X(b[0]), Y(b[1])); } g.lineTo(X(l.at(-1)[0]), Y(0.6)); g.lineTo(X(l[0][0]), Y(0.6)); g.closePath(); g.fill(); },
    abajo: (f, c) => { g.fillStyle = c; const l = cont([[50, f], [0, f], [-50, f * 0.6]]); linea(l); g.lineTo(X(-0.5), Y(-0.6)); g.lineTo(X(0.5), Y(-0.6)); g.closePath(); g.fill(); },
    pico: c => { g.fillStyle = c; g.beginPath(); g.arc(X(0.5), Y(-0.002), 0.03 * U, 0, 7); g.fill(); g.strokeStyle = 'rgba(0,0,0,.45)'; g.lineWidth = 1.4; g.beginPath(); g.moveTo(X(0.5), Y(-0.004)); g.lineTo(X(0.465), Y(-0.01)); g.stroke(); },
    rayosOjo: (n, c) => { const x = 0.5 - (e.xojo ?? 0.13) * (0.5 - xc), y = enF(x, 0.5); g.strokeStyle = c; g.lineWidth = 2; for (let k = 0; k < n; k++) { const a = k / n * TAU; g.beginPath(); g.moveTo(X(x + Math.cos(a) * 0.03), Y(y + Math.sin(a) * 0.03)); g.lineTo(X(x + Math.cos(a) * 0.075), Y(y + Math.sin(a) * 0.075)); g.stroke(); } },
    puas: (n, l, c) => { g.strokeStyle = c; g.lineWidth = 1.5; for (let k = 0; k < n; k++) { const x = azarX(e.cola0 + 4, 40), y = enF(x, r() * 1.9 - 0.95); g.beginPath(); g.moveTo(X(x), Y(y)); g.lineTo(X(x - l / 100 * (0.7 + r() * 0.5)), Y(y + (r() - 0.6) * 0.006)); g.stroke(); } },
    branquias: (x, c) => { g.strokeStyle = c; g.lineWidth = 1.7; for (let k = 0; k < 5; k++) { const a = x / 100 - k * 0.0145; g.beginPath(); g.moveTo(X(a), Y(enF(a, 0.32))); g.quadraticCurveTo(X(a - 0.008), Y(enF(a, -0.05)), X(a), Y(enF(a, -0.42))); g.stroke(); } },
    reja: c => { g.strokeStyle = c; g.lineWidth = 1.2; for (let x = -34; x < 40; x += 3.6) { g.beginPath(); g.moveTo(X(x / 100), Y(enF(x / 100, 1))); g.quadraticCurveTo(X(x / 100 - 0.006), Y(enF(x / 100, 0.4)), X(x / 100), Y(enF(x / 100, -0.2))); g.stroke(); } g.fillStyle = c; for (let x = -32; x < 46; x += 1.8) for (let f = -0.2; f < 1; f += 0.2) if (((x * 10 | 0) + 320) % 36 > 6) { g.beginPath(); g.arc(X(x / 100 + (r() - 0.5) * 0.004), Y(enF(x / 100, f)), (x > 26 ? 1.1 : 1.9), 0, 7); g.fill(); } },
  };
  for (const [que, ...arg] of e.pinta) TRAZO[que](...arg);
  // Volumen: el lomo un poco en sombra, el vientre con la luz que devuelve la arena; y una piel que no es pareja
  for (let k = 0; k < 90; k++) { g.fillStyle = k & 1 ? 'rgba(0,0,0,.035)' : 'rgba(255,255,255,.04)'; g.beginPath(); g.arc(X(r() - 0.5), Y((r() - 0.5) * 0.5), (0.008 + r() * 0.03) * U, 0, 7); g.fill(); }
  const som = g.createLinearGradient(0, Y(maxS), 0, Y(-maxI)); som.addColorStop(0, 'rgba(8,16,22,.52)'); som.addColorStop(0.18, 'rgba(8,16,22,.34)'); som.addColorStop(0.46, 'rgba(8,16,22,0)'); som.addColorStop(0.66, 'rgba(255,255,255,0)'); som.addColorStop(1, 'rgba(255,255,255,.24)');      // lomo oscuro, panza clara: así se esconden en el agua
  g.fillStyle = som; todo();
  g.restore();

  // ── Cabeza: opérculo, boca y ojo ──
  const sinCuello = !e.pect;
  if (!sinCuello && e.cola[0] !== 'tiburon') { const x = 0.5 - 0.27 * (0.5 - xc), q = perfil(e, 0.27); g.strokeStyle = 'rgba(0,0,0,.26)'; g.lineWidth = 1.8; g.beginPath(); g.ellipse(X(x + 0.045), Y((q.sup + q.inf) / 2 - 0.004), 0.05 * U, (q.sup - q.inf) * 0.33 * U, 0, 1.75, 4.5, false); g.stroke(); }
  const tj = e.xojo ?? 0.13, qj = perfil(e, tj), [tam, iris] = e.ojo || [2.2, '#e8dcae'], ro = tam / 122, y = enF(qj.x, e.fojo ?? 0.42);
  g.fillStyle = 'rgba(0,0,0,.35)'; g.beginPath(); g.arc(X(qj.x), Y(y), ro * 1.16 * U, 0, 7); g.fill();
  g.fillStyle = iris; g.beginPath(); g.arc(X(qj.x), Y(y), ro * U, 0, 7); g.fill();
  g.fillStyle = '#0b0c0f'; g.beginPath(); g.arc(X(qj.x), Y(y), ro * 0.6 * U, 0, 7); g.fill();
  g.fillStyle = 'rgba(255,255,255,.9)'; g.beginPath(); g.arc(X(qj.x + ro * 0.3), Y(y + ro * 0.32), ro * 0.17 * U, 0, 7); g.fill();
  if (e.cola[0] !== 'tiburon') { g.strokeStyle = 'rgba(0,0,0,.45)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(X(0.498), Y(-0.002)); g.lineTo(X(0.465), Y(perfil(e, 0.05).inf * 0.45)); g.stroke(); }

  // ── La aleta del pecho, en su esquina ──
  g.clearRect(212, 84, 44, 44);
  if (e.pect) {                                                                         // la raíz a la derecha, la punta a la izquierda
    const c = e.pect[2] || aCol, tib = e.cola[0] === 'tiburon'; g.fillStyle = `rgba(${parseInt(c.slice(1, 3), 16)},${parseInt(c.slice(3, 5), 16)},${parseInt(c.slice(5, 7), 16)},.03)`; g.fillRect(212, 84, 44, 44);
    const traza = () => { g.beginPath(); if (tib) { g.moveTo(255, 87); g.quadraticCurveTo(232, 96, 214, 124); g.quadraticCurveTo(236, 118, 255, 119); } else { g.moveTo(255, 99); g.quadraticCurveTo(236, 84, 216, 90); g.quadraticCurveTo(211, 106, 220, 124); g.quadraticCurveTo(240, 122, 255, 111); } g.closePath(); };
    traza(); g.fillStyle = c; g.fill(); g.save(); traza(); g.clip(); g.strokeStyle = 'rgba(0,0,0,.18)'; g.lineWidth = 0.9; for (let k = 0; k < 9; k++) { g.beginPath(); g.moveTo(256, 105); g.lineTo(210, 84 + k * 5.5); g.stroke(); }
    if (e.punta) { g.fillStyle = '#e9e9df'; g.beginPath(); g.arc(214, 124, 9, 0, 7); g.fill(); } g.restore();
  }
}

// ── Vistos desde arriba (derecha del cuadro = el frente) ────────────────────────────────────────────────────
function pintaPlano(g, e, nombre) {
  const r = sorteo(89).en(nombre), X = x => x * 500, Y = y => -y * 244, [c0, c1] = e.color;
  g.fillStyle = transparente(c0); g.fillRect(-256, -128, 512, 256); g.lineCap = g.lineJoin = 'round';
  // media silueta de cada forma, del hocico a la punta de la cola: [x, y] o [cx, cy, x, y]
  const F = {
    manta: { m: [[0.36, 0], [0.37, 0.05], [0.42, 0.055, 0.49, 0.045], [0.5, 0.085, 0.44, 0.105], [0.36, 0.13], [0.30, 0.30, 0.02, 0.495], [0.03, 0.36, -0.06, 0.20], [-0.12, 0.06, -0.18, 0.035], [-0.2, 0.012]], cola: [-0.2, -0.46, 2.4] },
    mobula: { m: [[0.38, 0], [0.39, 0.06], [0.44, 0.065, 0.5, 0.06], [0.5, 0.11, 0.42, 0.13], [0.3, 0.30, 0.04, 0.495], [0.04, 0.32, -0.08, 0.17], [-0.12, 0.06, -0.17, 0.035], [-0.19, 0.012]], cola: [-0.19, -0.5, 2.2] },
    aguila: { m: [[0.5, 0], [0.5, 0.05, 0.43, 0.06], [0.38, 0.075, 0.34, 0.1], [0.26, 0.28, 0.12, 0.49], [0.14, 0.32, 0.06, 0.14], [0.03, 0.07, 0.0, 0.05], [-0.015, 0.02]], cola: [-0.01, -0.5, 2.4] },
    latigo: { m: [[0.5, 0], [0.42, 0.16, 0.26, 0.49], [0.1, 0.40, 0.02, 0.17], [-0.01, 0.08, -0.03, 0.05], [-0.05, 0.02]], cola: [-0.05, -0.5, 3] },
    redonda: { m: [[0.5, 0], [0.49, 0.36, 0.22, 0.47], [-0.02, 0.48, -0.08, 0.18], [-0.12, 0.16, -0.14, 0.08], [-0.16, 0.055]], cola: [-0.14, -0.5, 11] },
    guitarra: { m: [[0.5, 0], [0.42, 0.10, 0.28, 0.33], [0.2, 0.49, 0.10, 0.42], [0.07, 0.24, 0.05, 0.18], [0.0, 0.34, -0.06, 0.30], [-0.05, 0.16, -0.08, 0.11], [-0.35, 0.05], [-0.5, 0.02]], cola: null },
    lenguado: { m: [[0.5, 0], [0.42, 0.2, 0.3, 0.38], [0.05, 0.56, -0.2, 0.33], [-0.3, 0.14, -0.33, 0.08], [-0.42, 0.24, -0.49, 0.2], [-0.5, 0]], cola: null },
  }[e.forma];
  const traza = (k = 1) => { g.beginPath(); g.moveTo(X(F.m[0][0]), Y(F.m[0][1])); for (const p of F.m.slice(1)) p.length === 2 ? g.lineTo(X(p[0]), Y(p[1] * k)) : g.quadraticCurveTo(X(p[0]), Y(p[1] * k), X(p[2]), Y(p[3] * k)); };
  const media = s => { traza(s); g.lineTo(X(F.m.at(-1)[0]), Y(0)); g.closePath(); }, llena = c => { g.fillStyle = c; for (const s of [-1, 1]) { media(s); g.fill(); } }, dentro = f => { g.save(); g.beginPath(); for (const s of [1, -1]) { const p0 = F.m[0]; g.moveTo(X(p0[0]), Y(0)); for (const p of F.m) p.length === 2 ? g.lineTo(X(p[0]), Y(p[1] * s)) : g.quadraticCurveTo(X(p[0]), Y(p[1] * s), X(p[2]), Y(p[3] * s)); g.lineTo(X(F.m.at(-1)[0]), Y(0)); g.closePath(); } g.clip(); f(); g.restore(); };
  if (F.cola) { const [a, b, w] = F.cola; g.fillStyle = e.forma === 'redonda' ? c0 : '#20242a'; g.beginPath(); g.moveTo(X(a), Y(0) - w * 2.2); g.quadraticCurveTo(X((a + b) / 2), Y(0) - w * 0.9, X(b), Y(0) - (e.forma === 'redonda' ? 7 : 1)); g.lineTo(X(b), Y(0) + (e.forma === 'redonda' ? 7 : 1)); g.quadraticCurveTo(X((a + b) / 2), Y(0) + w * 0.9, X(a), Y(0) + w * 2.2); g.fill(); }
  if (e.forma === 'aguila' || e.forma === 'latigo') { g.fillStyle = e.forma === 'aguila' ? c0 : '#5a5344'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(X(-0.005), Y(0.055 * s), 16, 11, 0.5 * s, 0, 7); g.fill(); } }
  llena(c0); g.lineWidth = 1.5; g.strokeStyle = c0; for (const s of [-1, 1]) { media(s); g.stroke(); }
  const manchas = (n, q0, q1, c, borde) => { for (let k = 0; k < n; k++) { const x = r() - 0.5, y = r() - 0.5, q = q0 + r() * (q1 - q0); g.beginPath(); g.ellipse(X(x), Y(y), q, q * 0.85, 0, 0, 7); g.fillStyle = c; g.fill(); if (borde) { g.strokeStyle = borde; g.lineWidth = 1.4; g.stroke(); } } };
  dentro(() => {
    const v = g.createRadialGradient(X(0.18), 0, 10, X(0.18), 0, 190); v.addColorStop(0, 'rgba(255,255,255,.12)'); v.addColorStop(1, 'rgba(0,0,0,.28)');
    if (e.forma === 'manta') { for (const s of [-1, 1]) { const q = g.createRadialGradient(X(0.2), Y(0.17 * s), 3, X(0.2), Y(0.17 * s), 62); q.addColorStop(0, c1); q.addColorStop(0.35, c1); q.addColorStop(1, transparente(c1)); g.fillStyle = q; g.beginPath(); g.moveTo(X(0.34), Y(0.1 * s)); g.quadraticCurveTo(X(0.24), Y(0.36 * s), X(0.1), Y(0.3 * s)); g.quadraticCurveTo(X(0.18), Y(0.16 * s), X(0.22), Y(0.05 * s)); g.fill(); } }
    else if (e.forma === 'mobula') { g.fillStyle = 'rgba(20,28,38,.5)'; g.fillRect(X(0.28), -128, 30, 256); manchas(30, 6, 22, 'rgba(110,140,165,.10)'); }
    else if (e.forma === 'aguila') { for (let k = 0, s = 0; k < 130 && s < 900; s++) { const x = -0.02 + r() * 0.42, y = r() - 0.5, q = 2 + r() * 2.6; g.beginPath(); g.ellipse(X(x), Y(y), q, q, 0, 0, 7); if (r() < 0.4) { g.strokeStyle = c1; g.lineWidth = 1.7; g.stroke(); } else { g.fillStyle = c1; g.fill(); } k++; } }
    else if (e.forma === 'latigo') { manchas(130, 3, 12, 'rgba(50,46,36,.12)'); manchas(70, 1, 2.4, 'rgba(220,206,170,.25)'); g.strokeStyle = 'rgba(40,36,28,.5)'; g.lineWidth = 3; g.setLineDash([3, 6]); g.beginPath(); g.moveTo(X(0.3), 0); g.lineTo(X(0), 0); g.stroke(); g.setLineDash([]); }
    else if (e.forma === 'redonda') { g.strokeStyle = c1; for (let k = 1; k < 9; k++) { g.lineWidth = 2 + (k & 1) * 1.8; g.beginPath(); for (let a = 0; a <= 60; a++) { const t = a / 60 * TAU, w = 1 + 0.09 * Math.sin(t * 9 + k * 2) + 0.05 * Math.sin(t * 17 + k); const x = X(0.18) + Math.cos(t) * k * 21 * w, y = Math.sin(t) * k * 15 * w; a ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); } manchas(90, 1, 3, c1); }
    else if (e.forma === 'guitarra') { manchas(60, 2, 7, 'rgba(70,56,36,.28)'); g.fillStyle = 'rgba(230,214,180,.35)'; g.beginPath(); g.ellipse(X(0.42), 0, 26, 12, 0, 0, 7); g.fill(); g.strokeStyle = 'rgba(60,48,32,.6)'; g.lineWidth = 3; g.setLineDash([2, 5]); g.beginPath(); g.moveTo(X(0.2), 0); g.lineTo(X(-0.45), 0); g.stroke(); g.setLineDash([]); }
    else { manchas(46, 5, 11, 'rgba(238,228,200,.55)', c1); manchas(120, 1.2, 3, c1); manchas(30, 2, 5, 'rgba(120,160,170,.6)'); g.strokeStyle = 'rgba(60,46,30,.6)'; g.lineWidth = 1.6; g.beginPath(); g.moveTo(X(0.3), 0); g.lineTo(X(-0.33), 0); g.stroke(); }
    if (e.forma !== 'lenguado') { g.fillStyle = v; g.fillRect(-256, -128, 512, 256); }
    else { g.strokeStyle = 'rgba(90,70,44,.7)'; g.lineWidth = 1; for (let k = 0; k < 60; k++) { const x = 0.42 - k * 0.0125; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(X(x), Y(0.3 * s)); g.lineTo(X(x - 0.03), Y(0.5 * s)); g.stroke(); } } }
  });
  if (e.forma === 'guitarra') { g.fillStyle = '#7a6a4a'; for (const x of [-0.2, -0.36]) { g.beginPath(); g.moveTo(X(x + 0.05), 0); g.lineTo(X(x - 0.03), -9); g.lineTo(X(x - 0.03), 9); g.fill(); } }
  // ojos y respiraderos
  const ojos = { manta: [0.385, 0.115], mobula: [0.4, 0.135], aguila: [0.4, 0.07], latigo: [0.31, 0.075], redonda: [0.29, 0.13], guitarra: [0.27, 0.10] }[e.forma];
  if (ojos) for (const s of [-1, 1]) { g.fillStyle = '#d8c890'; g.beginPath(); g.arc(X(ojos[0]), Y(ojos[1] * s), 3.6, 0, 7); g.fill(); g.fillStyle = '#0c0d10'; g.beginPath(); g.arc(X(ojos[0]), Y(ojos[1] * s), 2.2, 0, 7); g.fill(); if (!/man|mob/.test(e.forma)) { g.fillStyle = 'rgba(20,18,14,.8)'; g.beginPath(); g.ellipse(X(ojos[0] - 0.03), Y(ojos[1] * s), 5, 3.4, 0, 0, 7); g.fill(); } }
  else for (const [x, y] of [[0.36, 0.13], [0.30, -0.02]]) { g.fillStyle = '#e8dcb0'; g.beginPath(); g.arc(X(x), Y(y), 8, 0, 7); g.fill(); g.fillStyle = '#14140f'; g.beginPath(); g.ellipse(X(x), Y(y), 5, 3, 0, 0, 7); g.fill(); }      // el lenguado: los dos del mismo lado
}

/** Tortuga: a la izquierda el caparazón (la cabeza hacia la derecha), a la derecha arriba la piel y abajo el vientre. */
function pintaTortuga(g, e, nombre) {
  const r = sorteo(90).en(nombre), [f0, f1, f2] = e.escudo, [p0, p1] = e.piel;
  g.fillStyle = p0; g.fillRect(0, -128, 256, 128);
  for (let y = -132, j = 0; y < 4; y += 13, j++) for (let x = (j & 1) * 8; x < 262; x += 16) { const q = 7.4 + r() * 1.6; g.beginPath(); for (let k = 0; k < 6; k++) g.lineTo(x + Math.cos(k * 1.047 + 0.3) * q + r() * 1.5, y + Math.sin(k * 1.047 + 0.3) * q * 0.9 + r() * 1.5); g.closePath(); g.fillStyle = `rgba(${20 + r() * 24 | 0},${20 + r() * 20 | 0},${14 + r() * 14 | 0},.6)`; g.fill(); g.strokeStyle = p1; g.lineWidth = 1.7; g.stroke(); }
  g.fillStyle = '#ddd2a4'; g.fillRect(0, 0, 256, 128); g.strokeStyle = 'rgba(140,124,80,.55)'; g.lineWidth = 2; for (let k = 0; k < 7; k++) { g.beginPath(); g.moveTo(0, k * 20); g.lineTo(256, k * 20 + 4); g.stroke(); }
  g.fillStyle = f0; g.fillRect(-256, -128, 256, 256);
  const escudo = (cx, cy, w, h, lados = 6) => {
    const pts = Array.from({ length: lados }, (_, k) => [-128 + cx + Math.cos(k / lados * TAU + 0.52) * w, cy + Math.sin(k / lados * TAU + 0.52) * h]);
    const traza = () => { g.beginPath(); pts.forEach((p, k) => k ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); };
    const q = g.createRadialGradient(-128 + cx - w * 0.3, cy, 2, -128 + cx, cy, Math.max(w, h)); q.addColorStop(0, f1); q.addColorStop(0.65, f1); q.addColorStop(1, f0);
    traza(); g.fillStyle = q; g.fill(); g.save(); traza(); g.clip();
    for (let k = 0; k < 16; k++) { const a = r() * TAU, c = r() < 0.5 ? f2 : f0; g.strokeStyle = c; g.globalAlpha = 0.35 + r() * 0.4; g.lineWidth = 1.2 + r() * (e.sierra ? 4 : 2); g.beginPath(); g.moveTo(-128 + cx - w * 0.4, cy); g.lineTo(-128 + cx - w * 0.4 + Math.cos(a) * w * 1.8, cy + Math.sin(a) * h * 1.8); g.stroke(); } g.globalAlpha = 1; g.restore();
    traza(); g.strokeStyle = f2; g.lineWidth = 1.8; g.stroke();
  };
  const n = e.costillas; for (const s of [-1, 1]) for (let k = 0; k < n; k++) escudo(86 - (k + 0.5) * 172 / n - 4, s * 56, 96 / n * 1.02, 34);
  for (let k = 0; k < 5; k++) escudo(92 - k * 45, 0, 27, 27);
  for (let k = 0; k < 26; k++) { const a = k / 26 * TAU; escudo(Math.cos(a) * 112, Math.sin(a) * 104, 14, 13, e.sierra ? 4 : 5); }
}

function pintaPiel(g, cual) {
  const gr = g.createLinearGradient(0, -128, 0, 128), r = sorteo(91).en(cual);
  for (const [t, c] of cual === 'delfin' ? [[0, '#3f5262'], [0.45, '#73858f'], [0.62, '#b9c3c8'], [1, '#eceeec']] : [[0, '#5e4836'], [0.5, '#7d624a'], [1, '#a4886a']]) gr.addColorStop(t, c);
  g.fillStyle = gr; g.fillRect(-256, -128, 512, 256);
  if (cual === 'lobo') { for (let k = 0; k < 900; k++) { g.strokeStyle = k & 1 ? 'rgba(40,28,18,.10)' : 'rgba(230,206,170,.10)'; g.lineWidth = 1; const x = r() * 512 - 256, y = r() * 256 - 128; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 9, y + 2); g.stroke(); }
    for (const s of [0, 1]) { g.fillStyle = '#0d0c0b'; g.beginPath(); g.arc(214, -34 + s * 0, 6, 0, 7); g.fill(); } g.fillStyle = 'rgba(255,255,255,.8)'; g.beginPath(); g.arc(216, -36, 1.6, 0, 7); g.fill(); }
}

function lamina(cols, fils, k, dibuja) {
  const cv = document.createElement('canvas'); cv.width = Math.round(cols * 512 * k); cv.height = Math.round(fils * 256 * k);
  const g = cv.getContext('2d'); g.scale(k, k);
  dibuja((i, f) => { g.save(); g.translate((i % cols) * 512 + 256, Math.floor(i / cols) * 256 + 128); g.beginPath(); g.rect(-256, -128, 512, 256); g.clip(); f(g); g.restore(); });
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
export const laminaPeces = k => lamina(COLS, FILS, k, en => Object.entries(PECES).forEach(([n, e], i) => en(i, g => pintaPez(g, e, n))));
export const laminaGrandes = k => lamina(4, 4, k, en => GRANDES.forEach((n, i) => en(i, g => PLANOS[n] ? pintaPlano(g, PLANOS[n], n) : TORTUGAS[n] ? pintaTortuga(g, TORTUGAS[n], n) : pintaPiel(g, n))));
export { _RLR };
