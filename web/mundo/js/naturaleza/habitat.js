// RLR · Isla La Encantada — Ricardo López Reyero
// Dónde vive cada animal: máscaras de la isla (arena, roca, jardín, selva), la orilla ángulo por ángulo y, sobre todo, las flores, hojas y ramas
// de verdad de cada planta sembrada. Cada forma de planta trae sus posaderos (malla.js → posaderos) y aquí se pasan al mundo, con el mismo viento
// que la mece en la gráfica (enjambre.js): la mariposa se posa en la flor que se ve y se mueve con ella.
//   const H = await habitat(mundo);   H.punto('flores', planta, cuál, t, P, N)      // P y N se llenan: lugar y hacia dónde mira
import * as THREE from 'three';
import { D, altura } from '../nucleo/datos.js';
import { pixeles } from '../nucleo/red.js';

const TAU = Math.PI * 2, CEL = 24, lerp = (a, b, t) => a + (b - a) * t;
/** Azar fijo por número (0…1): el mismo sitio siempre tiene el mismo animal. */
export const dado = (a, b = 0) => { let h = Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

/** Rejilla de puntos sueltos: «qué hay cerca» sin recorrer la isla. */
export class Rejilla {
  constructor(celda) { this.c = celda; this.m = new Map(); this.n = 0; }
  mete(p) { const k = (Math.floor(p.x / this.c) + 2048) * 4096 + Math.floor(p.z / this.c) + 2048; let l = this.m.get(k); if (!l) this.m.set(k, l = []); l.push(p); this.n++; }
  cerca(x, z, radio, sal) {
    const c = this.c, r2 = radio * radio;
    for (let i = Math.floor((x - radio) / c); i <= Math.floor((x + radio) / c); i++) for (let j = Math.floor((z - radio) / c); j <= Math.floor((z + radio) / c); j++) { const l = this.m.get((i + 2048) * 4096 + j + 2048); if (l) for (const p of l) { const d = (p.x - x) ** 2 + (p.z - z) ** 2; if (d < r2) { p._d = d; sal.push(p); } } }
    return sal;
  }
}

export async function habitat(mundo) {
  const [mk, sv] = await Promise.all([pixeles('./datos/mascaras.png'), pixeles('./datos/selva.png')]), { media } = D.meta, lado = 2 * media;
  const px = (im, x, z, canal) => { const i = Math.min(im.w - 1, Math.max(0, Math.round((x + media) / lado * (im.w - 1)))), j = Math.min(im.h - 1, Math.max(0, Math.round((media + z) / lado * (im.h - 1)))); return im.d[(j * im.w + i) * 4 + canal] / 255; };
  const arena = (x, z) => px(mk, x, z, 0), roca = (x, z) => px(mk, x, z, 1), jardin = (x, z) => px(mk, x, z, 2), selva = (x, z) => px(sv, x, z, 0), suelo = (x, z) => altura(x, -z);

  // La orilla: por dónde vuelan pelícanos y garzas (r, suavizada) y dónde está de verdad (rr)
  const NC = 720, costa = [], radios = new Float32Array(NC);
  for (let k = 0; k < NC; k++) { const th = k / NC * TAU, s = Math.sin(th), c = Math.cos(th); let r = 2560; for (; r > 300; r -= 4) if (altura(s * r, c * r) > 0) break; radios[k] = r; }
  for (let k = 0; k < NC; k++) { let r = 0; for (let j = -5; j <= 5; j++) r += radios[(k + j + NC) % NC]; const th = k / NC * TAU; costa.push({ s: Math.sin(th), c: Math.cos(th), r: r / 11, rr: radios[k] }); }
  const costaCerca = (x, z) => { const k = Math.round(Math.atan2(x, -z) / TAU * NC); return ((k % NC) + NC) % NC; };
  const puntoCosta = (kf, fuera, v) => { const k0 = Math.floor(kf), t = kf - k0, a = costa[((k0 % NC) + NC) % NC], b = costa[(((k0 + 1) % NC) + NC) % NC], r = lerp(a.r, b.r, t) + fuera; return v.set(lerp(a.s, b.s, t) * r, 0, -lerp(a.c, b.c, t) * r); };

  // Plantas sembradas con flor, hoja donde posarse o rama: por celda, sólo su número
  const enj = mundo.capas.vegetacion?.enjambre, TIPOS = { flores: 7, hojas: 7, ramas: 6 }, celdas = { flores: new Map(), hojas: new Map(), ramas: new Map() }, total = { flores: 0, hojas: 0, ramas: 0 };
  if (enj) for (let i = 0; i < enj.fijas; i++) {
    const q = enj.formas[enj.f[i]].posan; if (!q) continue; const k = (Math.floor(enj.x[i] / CEL) + 2048) * 4096 + Math.floor(enj.z[i] / CEL) + 2048;
    for (const t in TIPOS) if (q[t].length) { let l = celdas[t].get(k); if (!l) celdas[t].set(k, l = []); l.push(i); total[t]++; }
  }
  /** Llena `sal` con las plantas de ese tipo que hay cerca. */
  const plantas = (tipo, x, z, radio, sal) => {
    sal.length = 0; if (!enj) return sal; const m = celdas[tipo], r2 = radio * radio;
    for (let i = Math.floor((x - radio) / CEL); i <= Math.floor((x + radio) / CEL); i++) for (let j = Math.floor((z - radio) / CEL); j <= Math.floor((z + radio) / CEL); j++) { const l = m.get((i + 2048) * 4096 + j + 2048); if (l) for (let q = 0; q < l.length; q++) { const p = l[q]; if ((enj.x[p] - x) ** 2 + (enj.z[p] - z) ** 2 < r2) sal.push(p); } }
    return sal;
  };
  const cuantos = (tipo, i) => enj.formas[enj.f[i]].posan[tipo].length / TIPOS[tipo];
  /** El posadero `j` de la planta `i`, en el mundo y en este instante (t: el mismo reloj del viento). */
  const punto = (tipo, i, j, t, P, N) => {
    const a = enj.formas[enj.f[i]].posan[tipo], n = TIPOS[tipo], o = j * n, q = i * 8, B = enj.P, X = B[q], Z = B[q + 2], g = B[q + 3], sx = B[q + 4], sy = B[q + 5], cg = Math.cos(g), sg = Math.sin(g), v = a[o + n - 1];
    let x = a[o], y = a[o + 1], z = a[o + 2]; const f = X * 0.11 + Z * 0.13, w1 = Math.sin(t * 1.1 + f + y * 0.15), w2 = Math.sin(t * 2.7 + f * 1.7 + x * 0.8 + z * 0.6), w3 = Math.sin(t * 6.1 + x * 3.7 + y * 2.9 + f);
    x = (x + v * (w1 * 0.15 + w2 * 0.045 + w3 * 0.010)) * sx; const yy = (y + v * (w2 * 0.03 + w3 * 0.010)) * sy; z = (z + v * (w1 * 0.085 - w2 * 0.04 + w3 * 0.008)) * sx; P.set(X + x * cg + z * sg, B[q + 1] + yy, Z - x * sg + z * cg);
    if (N) { if (n === 7) N.set(a[o + 3] * cg + a[o + 5] * sg, a[o + 4], -a[o + 3] * sg + a[o + 5] * cg); else N.set(a[o + 3] * sx, a[o + 4] + g, 0); }      // rama: grueso y rumbo
    return P;
  };
  return { arena, roca, jardin, selva, suelo, media, NC, costa, costaCerca, puntoCosta, plantas, cuantos, punto, total, enj, faroles: mundo.capas.caminos?.faroles || [] };
}
