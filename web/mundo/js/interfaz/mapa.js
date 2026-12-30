// RLR · Isla La Encantada — Ricardo López Reyero
// El dibujo del mapa de la isla: relieve, playa, laguna, calles y edificios. Uno solo para todos: la hoja del mapa y el mapita redondo
// (interfaz/ui.js) y los mapas gigantes que transportan (objetos/capa_portales.js).
//   pintaMapa(lado, { e, n, media, fino })   → { cv, g, X, Y, E, N, alturas }
//       claro = mar más luminoso, para los que se ven a pleno sol
//       e, n, media = centro y medio lado de lo que se ve (metros); fino = pixeles del relieve (las calles y los edificios siempre van a `lado`)
import { D, altura } from '../nucleo/datos.js';

const TALLA = { ala: 3.4, villa: 2.2, horizonte: 6, restaurante: 5, lobby: 4, alberca: 4 };

export function pintaMapa(lado, { e: ce = 0, n: cn = 0, media = D.meta.media, fino = lado, claro = false } = {}) {
  const chico = document.createElement('canvas'); chico.width = chico.height = fino;
  const c = chico.getContext('2d'), img = c.createImageData(fino, fino), H = new Float32Array(fino * fino), borde = D.meta.media;
  for (let y = 0, k = 0; y < fino; y++) for (let x = 0; x < fino; x++, k++) {
    const e = ce + (x / (fino - 1) * 2 - 1) * media, n = cn + (1 - y / (fino - 1) * 2) * media, i = k * 4;
    const h = H[k] = Math.abs(e) > borde || Math.abs(n) > borde ? -40 : altura(e, n);
    let r, v, a;
    if (h < 0) { const t = Math.min(1, -h / 9); r = 70 - 58 * t; v = 200 - 120 * t; a = 205 - 75 * t; if (claro) { r = 128 - 92 * t; v = 222 - 92 * t; a = 222 - 62 * t; } }
    else {
      const luz = 0.86 + Math.max(-0.3, Math.min(0.35, (altura(e - 9, n + 9) - h) * -0.035));
      if (h < 2.4) { r = 232; v = 218; a = 184; }
      else if (h > 300) { r = 118; v = 96; a = 84; }
      else { const t = Math.min(1, h / 260); r = 86 - 30 * t; v = 140 - 38 * t; a = 70 - 20 * t; }
      r *= luz; v *= luz; a *= luz;
    }
    img.data[i] = r; img.data[i + 1] = v; img.data[i + 2] = a; img.data[i + 3] = 255;
  }
  c.putImageData(img, 0, 0);
  let cv = chico, g = c;
  if (fino !== lado) { cv = document.createElement('canvas'); cv.width = cv.height = lado; g = cv.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(chico, 0, 0, lado, lado); }
  const X = e => ((e - ce) / media + 1) / 2 * lado, Y = n => (1 - (n - cn) / media) / 2 * lado, k = lado / 1024 * D.meta.media / media;
  g.lineJoin = g.lineCap = 'round';
  for (const cam of D.caminos) {
    g.strokeStyle = 'rgba(255,246,225,0.9)'; g.lineWidth = Math.max(1, lado / 420);
    g.beginPath(); cam.pts.forEach(([e, n], i) => i ? g.lineTo(X(e), Y(n)) : g.moveTo(X(e), Y(n))); g.stroke();
  }
  for (const p of D.piezas) {
    if (p.tipo === 'pista') { g.fillStyle = '#d9d4c8'; g.fillRect(X(p.e - 22), Y(p.n + 900), X(p.e + 22) - X(p.e - 22), Y(p.n - 900) - Y(p.n + 900)); continue; }
    if (p.tipo === 'portal') continue;
    const s = (TALLA[p.tipo] || 2.4) * k; g.fillStyle = p.tipo === 'alberca' ? '#4fd3e0' : '#fff7ea'; g.fillRect(X(p.e) - s, Y(p.n) - s, 2 * s, 2 * s);
  }
  return { cv, g, X, Y, E: x => ce + (x / lado * 2 - 1) * media, N: y => cn + (1 - y / lado * 2) * media, alturas: H, fino };
}
