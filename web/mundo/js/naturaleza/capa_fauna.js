// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de fauna: la vida que se mueve. Mariposas de ocho especies y colibríes en las flores, pajaritos posados
// en faroles y copas que alzan el vuelo si te acercas, guacamayas y loros cruzando la selva, pelícanos en fila
// sobre la laguna, fragatas planeando, gaviotas y garzas en la orilla; de noche, luciérnagas y un búho.
// Nada incómodo: ni mosquitos ni moscas. Todo está hecho con código (geometría y alas pintadas en un lienzo);
// las alas se articulan en el vertex shader y sólo se simula lo que queda cerca del caminante.
// `emisores()` entrega a la capa de sonido dónde está cada animal que canta, para que el canto salga de ahí.
import * as THREE from 'three';
import { D, altura } from '../nucleo/datos.js';
import { tabla } from '../nucleo/carga.js';

const TAU = Math.PI * 2;
const lerp = (a, b, t) => a + (b - a) * t;
const lim = (x, a, b) => Math.min(b, Math.max(a, x));
const suave = (a, b, x) => { const t = lim((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
function azarDe(semilla) {
  let s = semilla >>> 0 || 1;
  return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
/** Azar fijo por número (0…1): el mismo sitio siempre tiene el mismo animal. */
const dado = (a, b = 0) => { let h = Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

async function pixeles(url) {
  const img = new Image();
  img.src = url;
  await img.decode();
  const cv = document.createElement('canvas');
  cv.width = img.width; cv.height = img.height;
  const g = cv.getContext('2d', { willReadFrequently: true });
  g.drawImage(img, 0, 0);
  return { w: img.width, h: img.height, d: g.getImageData(0, 0, img.width, img.height).data };
}

/** Rejilla espacial para preguntar «qué hay cerca» sin recorrer toda la isla. */
class Rejilla {
  constructor(celda) { this.c = celda; this.m = new Map(); this.n = 0; }
  clave(ix, iz) { return (ix + 2048) * 4096 + (iz + 2048); }
  mete(p) { const k = this.clave(Math.floor(p.x / this.c), Math.floor(p.z / this.c)); let l = this.m.get(k); if (!l) this.m.set(k, l = []); l.push(p); this.n++; }
  cerca(x, z, radio, sal = []) {
    const c = this.c, r2 = radio * radio;
    for (let ix = Math.floor((x - radio) / c); ix <= Math.floor((x + radio) / c); ix++) for (let iz = Math.floor((z - radio) / c); iz <= Math.floor((z + radio) / c); iz++) {
      const l = this.m.get(this.clave(ix, iz));
      if (l) for (const p of l) { const d = (p.x - x) * (p.x - x) + (p.z - z) * (p.z - z); if (d < r2) { p._d = d; sal.push(p); } }
    }
    return sal;
  }
}

/** Reparte un número fijo de lugares entre las anclas cercanas sin que los animales «salten» de sitio. */
class Enjambre {
  constructor(max) { this.max = max; this.porAncla = new Map(); this.libres = []; for (let i = max - 1; i >= 0; i--) this.libres.push(i); }
  asigna(cercanas, pon, quita) {
    const vivos = new Set(cercanas.length > this.max ? cercanas.slice(0, this.max) : cercanas);
    let cambio = false;
    for (const [a, i] of this.porAncla) if (!vivos.has(a)) { this.porAncla.delete(a); this.libres.push(i); quita(i); cambio = true; }
    for (const a of vivos) if (!this.porAncla.has(a) && this.libres.length) { const i = this.libres.pop(); this.porAncla.set(a, i); pon(i, a); cambio = true; }
    return cambio;
  }
}

// ── Mariposas: alas pintadas ────────────────────────────────────────────────────────────────
// Cada casilla del atlas trae el par de alas derechas (delantera y trasera) vistas desde arriba; el cuerpo
// queda en el borde izquierdo. La izquierda es el espejo.
const MARIPOSAS = [
  { nombre: 'monarca', base: ['#ff9a1f', '#e2570c'], borde: '#140c08', venas: 'rgba(20,10,6,0.9)', puntos: '#fff6e0', tam: 1.0 },
  { nombre: 'morfo azul', base: ['#8fe6ff', '#1560e8'], borde: '#070b18', venas: 'rgba(10,30,90,0.35)', puntos: null, tam: 1.45, brillo: true },
  { nombre: 'cola de golondrina', base: ['#ffe873', '#f2c21a'], borde: '#15110a', venas: 'rgba(25,18,8,0.8)', puntos: '#ffe873', franjas: '#15110a', tam: 1.2 },
  { nombre: 'blanca', base: ['#ffffff', '#eef0e4'], borde: '#2a2a2a', venas: 'rgba(120,120,110,0.35)', puntos: null, punta: '#262626', tam: 0.8 },
  { nombre: 'azufre', base: ['#f4ff7a', '#d9e83a'], borde: '#6b5a1a', venas: 'rgba(120,130,40,0.35)', puntos: null, lunar: '#c8742a', tam: 0.85 },
  { nombre: 'malaquita', base: ['#9cf07a', '#2fae4a'], borde: '#120d08', venas: 'rgba(18,13,8,0.95)', puntos: '#9cf07a', manchas: '#120d08', tam: 1.15 },
  { nombre: 'cartero', base: ['#17110d', '#0c0907'], borde: '#0a0705', venas: 'rgba(60,40,30,0.5)', puntos: null, banda: '#e8261c', raya: '#ffe46b', tam: 1.05 },
  { nombre: 'julia', base: ['#ffb347', '#f46a12'], borde: '#3a1c08', venas: 'rgba(90,40,10,0.55)', puntos: null, tam: 1.1 },
];

function texturaMariposas() {
  const S = 128, cv = document.createElement('canvas');
  cv.width = S * 4; cv.height = S * 2;
  const g = cv.getContext('2d');
  const delantera = () => { g.beginPath(); g.moveTo(1, S * 0.50); g.bezierCurveTo(S * 0.20, S * 0.20, S * 0.62, S * 0.03, S * 0.96, S * 0.07); g.bezierCurveTo(S * 0.99, S * 0.26, S * 0.86, S * 0.48, S * 0.66, S * 0.60); g.bezierCurveTo(S * 0.40, S * 0.61, S * 0.2, S * 0.59, 1, S * 0.575); g.closePath(); };
  const trasera = () => { g.beginPath(); g.moveTo(1, S * 0.53); g.bezierCurveTo(S * 0.3, S * 0.50, S * 0.60, S * 0.53, S * 0.70, S * 0.63); g.bezierCurveTo(S * 0.76, S * 0.80, S * 0.60, S * 0.965, S * 0.42, S * 0.955); g.bezierCurveTo(S * 0.22, S * 0.94, S * 0.08, S * 0.80, 1, S * 0.665); g.closePath(); };
  MARIPOSAS.forEach((m, i) => {
    const r = azarDe(900 + i);
    g.save(); g.translate((i % 4) * S, (i >> 2) * S);
    for (const [k, ala] of [[1, trasera], [0, delantera]]) {
      g.save(); ala(); g.clip();
      const gr = g.createRadialGradient(0, S * 0.55, S * 0.05, 0, S * 0.55, S * 0.95);
      gr.addColorStop(0, m.base[1]); gr.addColorStop(m.brillo ? 0.35 : 0.5, m.base[0]); gr.addColorStop(1, m.base[1]);
      g.fillStyle = gr; g.fillRect(0, 0, S, S);
      if (m.franjas && k === 0) { g.strokeStyle = m.franjas; g.lineWidth = S * 0.055; for (let j = 0; j < 4; j++) { const x = S * (0.2 + j * 0.17); g.beginPath(); g.moveTo(x, 0); g.lineTo(x - S * 0.1, S * 0.62); g.stroke(); } }
      if (m.manchas) { g.fillStyle = m.manchas; for (let j = 0; j < 16; j++) { g.beginPath(); g.ellipse(r() * S, r() * S, S * (0.05 + r() * 0.06), S * (0.03 + r() * 0.03), r() * 3, 0, TAU); g.fill(); } }
      if (m.banda && k === 0) { g.strokeStyle = m.banda; g.lineWidth = S * 0.15; g.lineCap = 'round'; g.beginPath(); g.moveTo(S * 0.42, S * 0.22); g.lineTo(S * 0.70, S * 0.50); g.stroke(); }
      if (m.raya && k === 1) { g.strokeStyle = m.raya; g.lineWidth = S * 0.055; g.beginPath(); g.moveTo(S * 0.06, S * 0.62); g.quadraticCurveTo(S * 0.35, S * 0.62, S * 0.6, S * 0.72); g.stroke(); }
      if (m.punta && k === 0) { g.fillStyle = m.punta; g.beginPath(); g.arc(S * 0.97, S * 0.06, S * 0.2, 0, TAU); g.fill(); g.beginPath(); g.arc(S * 0.6, S * 0.33, S * 0.035, 0, TAU); g.fill(); }
      if (m.lunar) { g.fillStyle = m.lunar; g.beginPath(); g.arc(k ? S * 0.36 : S * 0.52, k ? S * 0.74 : S * 0.3, S * 0.03, 0, TAU); g.fill(); }
      // venas que salen de la base
      g.strokeStyle = m.venas; g.lineWidth = Math.max(1, S * 0.012);
      for (let j = 0; j < 7; j++) { const a = k ? 0.05 + j * 0.2 : -0.62 + j * 0.115; g.beginPath(); g.moveTo(0, S * (k ? 0.58 : 0.54)); g.quadraticCurveTo(Math.cos(a) * S * 0.5, S * 0.55 + Math.sin(a) * S * 0.5 + S * 0.03, Math.cos(a) * S * 1.05, S * 0.55 + Math.sin(a) * S * 1.05); g.stroke(); }
      // borde oscuro y lunares claros de la orilla
      ala(); g.strokeStyle = m.borde; g.lineWidth = S * (m.brillo ? 0.13 : m.nombre === 'blanca' || m.nombre === 'azufre' ? 0.03 : 0.11); g.stroke();
      if (m.puntos) {
        g.fillStyle = m.puntos;
        const n = k ? 7 : 8;
        for (let j = 0; j < n; j++) {
          const t = j / (n - 1);
          const x = k ? S * (0.70 - 0.55 * t * t - 0.03) + (t < 0.5 ? S * 0.0 : 0) : S * (0.94 - 0.30 * t);
          const y = k ? S * (0.66 + 0.26 * Math.sin(t * 1.9)) : S * (0.12 + 0.44 * t);
          g.beginPath(); g.arc(x - S * 0.035, y, S * 0.014 + (j % 2) * S * 0.004, 0, TAU); g.fill();
        }
      }
      g.restore();
    }
    g.fillStyle = '#17120e'; g.fillRect(0, S - 8, 8, 8);            // parche oscuro: el cuerpo
    g.restore();
  });
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.magFilter = THREE.LinearFilter;
  return t;
}

function geoMariposa() {
  const W = 0.062, L = 0.062, p = [], u = [], a = [], idx = [];
  const v = (x, y, z, uu, vv, ala) => { p.push(x, y, z); u.push(uu, vv); a.push(ala); return p.length / 3 - 1; };
  for (const lado of [1, -1]) {                                   // ala: 2 × 2 cuadros para que se curve un poco
    const f = [];
    for (let i = 0; i <= 2; i++) for (let j = 0; j <= 2; j++) f.push(v(lado * W * i / 2, 0, L * (0.5 - j / 2), i / 2, j / 2, lado));
    for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { const q = i * 3 + j; idx.push(f[q], f[q + 3], f[q + 4], f[q], f[q + 4], f[q + 1]); }
  }
  // cuerpo: dos tiras cruzadas (se ve desde cualquier lado)
  const cz0 = L * 0.30, cz1 = -L * 0.34, g = 0.0030;
  for (const [dx, dy] of [[g, 0], [0, g]]) {
    const b = [v(-dx, -dy, cz0, 0.02, 0.975, 0), v(dx, dy, cz0, 0.02, 0.975, 0), v(dx * 0.5, dy * 0.5, cz1, 0.02, 0.975, 0), v(-dx * 0.5, -dy * 0.5, cz1, 0.02, 0.975, 0)];
    idx.push(b[0], b[1], b[2], b[0], b[2], b[3]);
  }
  const geo = new THREE.InstancedBufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2));
  geo.setAttribute('aAla', new THREE.Float32BufferAttribute(a, 1));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(new Float32Array(p.length).map((_, i) => i % 3 === 1 ? 1 : 0), 3));
  geo.setIndex(idx);
  return geo;
}

function matMariposa(uT, uAct, uPosa) {
  const m = new THREE.MeshLambertMaterial({ map: texturaMariposas(), alphaTest: 0.5, side: THREE.DoubleSide });
  m.onBeforeCompile = sh => {
    sh.uniforms.uT = uT; sh.uniforms.uAct = uAct; sh.uniforms.uPosa = uPosa;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        attribute vec3 aOrigen; attribute vec4 aDatos; attribute float aAla;
        uniform float uT; uniform float uAct; uniform float uPosa;
        vec3 rutaM(float t, float s) {
          return vec3(sin(t * 0.37 + s * 61.0) * 0.58 + sin(t * 0.91 + s * 137.0) * 0.30 + sin(t * 2.3 + s * 33.0) * 0.12,
                      sin(t * 0.53 + s * 92.0) * 0.50 + sin(t * 1.7 + s * 44.0) * 0.32 + sin(t * 4.1 + s * 77.0) * 0.18,
                      cos(t * 0.31 + s * 29.0) * 0.58 + sin(t * 0.77 + s * 83.0) * 0.30 + cos(t * 2.1 + s * 59.0) * 0.12);
        }`)
      .replace('#include <uv_vertex>', `#include <uv_vertex>
        vec2 casilla = vec2(mod(aDatos.y, 4.0), floor(aDatos.y / 4.0));
        vMapUv = vec2((casilla.x + uv.x) * 0.25, 1.0 - (casilla.y + uv.y) * 0.5);`)
      .replace('#include <begin_vertex>', `
        float sm = aDatos.x;
        float tm = uT * (0.75 + 0.5 * fract(sm * 17.0)) + sm * 100.0;
        vec3 ampM = vec3(aDatos.w, 0.55, aDatos.w);
        vec3 r0 = rutaM(tm, sm), r1 = rutaM(tm + 0.12, sm);
        vec3 pv = aOrigen + vec3(0.0, 0.75, 0.0) + r0 * ampM;
        vec3 vel = (r1 - r0) * ampM;
        // de vez en cuando baja a posarse en su flor y abre y cierra las alas despacio
        float per = 17.0 + fract(sm * 23.0) * 15.0;
        float ph = fract(uT / per + sm * 7.0);
        float posa = max(uPosa, smoothstep(0.60, 0.69, ph) * (1.0 - smoothstep(0.90, 0.99, ph)));
        pv = mix(pv, aOrigen + vec3(0.0, 0.03, 0.0), posa);
        float rumbo = atan(vel.x, vel.z);
        float bat = sin(uT * (40.0 + fract(sm * 31.0) * 22.0) + sm * 50.0);
        float planea = smoothstep(-0.35, 0.3, sin(uT * 1.9 + sm * 20.0) + 0.6 * sin(uT * 0.7 + sm * 9.0));
        float ang = mix(0.42, 0.12 + bat * 1.08, planea);
        ang = mix(ang, 0.25 + 1.1 * (0.5 + 0.5 * sin(uT * 1.6 + sm * 30.0)), posa);
        pv.y -= bat * 0.012 * planea * (1.0 - posa);
        float tam = aDatos.z * step(fract(sm * 91.7), uAct);
        vec3 pm = position * tam;
        if (aAla != 0.0) { float xa = abs(pm.x); pm.x = aAla * xa * cos(ang); pm.y += xa * sin(ang) + xa * xa * 3.0 * (1.0 - posa) * (0.3 - bat * 0.5); }
        float cr = cos(rumbo), sr = sin(rumbo);
        vec3 transformed = pv + vec3(pm.x * cr + pm.z * sr, pm.y + pm.z * 0.25 * (1.0 - posa), -pm.x * sr + pm.z * cr);`);
  };
  m.customProgramCacheKey = () => 'mariposa';
  return m;
}

// ── Aves: geometría propia con alas de dos tramos ───────────────────────────────────────────
// Marco del ave: +Z al frente, +Y arriba. Cada vértice de ala lleva aAla = (lado ±1, ¿tramo exterior?, x del
// hombro, x del codo); el shader gira el tramo interior en el hombro y el exterior en el codo.
class Pieza {
  constructor() { this.p = []; this.n = []; this.c = []; this.a = []; this.i = []; }
  // los colores se escriben «como se ven» (sRGB) y aquí se pasan a lineal, que es lo que espera el material
  v(x, y, z, nx, ny, nz, col, ala = [0, 0, 0, 0]) { this.p.push(x, y, z); this.n.push(nx, ny, nz); this.c.push(col[0] ** 2.2, col[1] ** 2.2, col[2] ** 2.2); this.a.push(ala[0], ala[1], ala[2], ala[3]); return this.p.length / 3 - 1; }
  cuad(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  geo() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    g.setAttribute('aAla', new THREE.Float32BufferAttribute(this.a, 4));
    g.setIndex(this.i);
    return g;
  }
}
const mezclaC = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

/** Tubo por una ruta en el plano YZ: [z, y, radio, colorArriba, colorAbajo?, anchoX?]. */
function cuerpo(P, ruta, lados = 10) {
  const filas = [];
  for (let k = 0; k < ruta.length; k++) {
    const [z, y, r, ca, cb = ca, ex = 1] = ruta[k];
    const a = ruta[Math.max(0, k - 1)], b = ruta[Math.min(ruta.length - 1, k + 1)];
    let tz = b[0] - a[0], ty = b[1] - a[1]; const l = Math.hypot(tz, ty) || 1; tz /= l; ty /= l;
    const fila = [];
    for (let s = 0; s <= lados; s++) {
      const an = s / lados * TAU, sx = Math.sin(an), cy = Math.cos(an);
      // normal del anillo: (0, tz, −ty) apunta «arriba» respecto a la ruta
      fila.push(P.v(sx * r * ex, y + cy * r * tz, z - cy * r * ty, sx, cy * tz, -cy * ty, mezclaC(cb, ca, suave(-0.45, 0.35, cy))));
    }
    filas.push(fila);
  }
  for (let k = 0; k < filas.length - 1; k++) for (let s = 0; s < lados; s++) P.cuad(filas[k][s], filas[k][s + 1], filas[k + 1][s + 1], filas[k + 1][s]);
}

function alas(P, { hx, y = 0, sec, codo }) {
  const xc = sec[codo][0];
  for (const lado of [1, -1]) {
    const f = sec.map(([x, zd, zt, cd, ct, cm = mezclaC(cd, ct, 0.5)], j) => {       // colores: borde de ataque, de salida y (opcional) centro
      const al = [lado, j > codo ? 1 : 0, hx, xc];
      return [P.v(lado * x, y, zd, 0, 1, 0, cd, al), P.v(lado * x, y, (zd + zt) / 2, 0, 1, 0, cm, al), P.v(lado * x, y, zt, 0, 1, 0, ct, al)];
    });
    for (let j = 0; j < f.length - 1; j++) for (let k = 0; k < 2; k++) P.cuad(f[j][k], f[j + 1][k], f[j + 1][k + 1], f[j][k + 1]);
  }
}

function cola(P, { z0, z1, a0, a1, y = 0, y1 = y, c0, c1 = c0, horquilla = 0 }) {
  if (horquilla) {
    for (const s of [1, -1]) { const a = P.v(0, y, z0, 0, 1, 0, c0), b = P.v(s * a0, y, z0, 0, 1, 0, c0), c = P.v(s * a1, y1, z1, 0, 1, 0, c1), d = P.v(s * a1 * 0.5, y1, z1 + horquilla, 0, 1, 0, c1); P.cuad(a, b, c, d); }
  } else {
    // dos aguas con un lomo al centro: de perfil no se vuelve una raya
    const lomo = a0 * 0.22, m0 = P.v(0, y + lomo, z0, 0, 1, 0, c0), m1 = P.v(0, y1 + lomo * 0.6, z1 - (z0 - z1) * 0.12, 0, 1, 0, c1);
    for (const s of [1, -1]) { const a = P.v(s * a0, y - lomo * 0.4, z0, s * 0.5, 1, 0, c0), c = P.v(s * a1, y1, z1, s * 0.5, 1, 0, c1); P.cuad(m0, a, c, m1); }
  }
}

/** Pata: cajita delgada; el shader la recoge contra el cuerpo cuando el ave vuela (aAla.y = 2, aAla.z = raíz). */
function caja(P, x0, x1, y0, y1, z0, z1, col) {
  const q = (a, b, c, d, n) => { const k = [a, b, c, d].map(([x, y, z]) => P.v(x, y, z, n[0], n[1], n[2], col, [0, 2, y1, 0])); P.cuad(k[0], k[1], k[2], k[3]); };
  q([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], [0, 0, 1]); q([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], [0, 0, -1]);
  q([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [1, 0, 0]); q([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], [-1, 0, 0]);
}

function ojos(P, x, y, z, r, col = [0.02, 0.02, 0.02]) {
  for (const s of [1, -1]) { const a = P.v(s * x, y + r, z, s, 0.2, 0, col), b = P.v(s * x, y, z + r, s, 0.2, 0, col), c = P.v(s * x, y - r, z, s, 0.2, 0, col), d = P.v(s * x, y, z - r, s, 0.2, 0, col); P.cuad(a, b, c, d); }
}

const K = { negro: [0.06, 0.06, 0.07], blanco: [0.95, 0.95, 0.93], gris: [0.55, 0.58, 0.62], pico: [0.95, 0.72, 0.15] };

function geoPajarito() {            // el color lo pone la instancia: cuerpo claro, alas y cola más oscuras
  const P = new Pieza(), c = [0.9, 0.9, 0.9], v = [1.12, 1.1, 1.05], o = [0.5, 0.48, 0.47], pk = [0.3, 0.27, 0.24];
  cuerpo(P, [[-0.058, 0, 0.004, c], [-0.04, 0, 0.021, c, v], [-0.01, 0, 0.031, c, v], [0.022, 0.005, 0.031, c, v], [0.046, 0.014, 0.023, c, v], [0.062, 0.022, 0.0225, c], [0.078, 0.022, 0.013, c], [0.084, 0.021, 0.007, pk], [0.104, 0.017, 0.001, pk]]);
  alas(P, { hx: 0.022, y: 0.014, codo: 1, sec: [[0.022, 0.032, -0.03, o, o], [0.062, 0.036, -0.036, o, o], [0.105, 0.02, -0.042, o, mezclaC(o, c, 0.3)], [0.142, -0.012, -0.034, o, o]] });
  cola(P, { z0: -0.045, z1: -0.125, a0: 0.014, a1: 0.026, y: 0.004, c0: o });
  ojos(P, 0.0215, 0.027, 0.066, 0.0045);
  for (const s of [1, -1]) caja(P, s * 0.012 - 0.0016, s * 0.012 + 0.0016, -0.05, -0.022, -0.004, -0.001, pk);
  return P.geo();
}

function geoGuacamaya(verde = false) {
  const P = new Pieza();
  // guacamaya roja: hombros rojos, franja amarilla y plumas de vuelo azules; el loro: verde con las puntas azules
  const R = verde ? [0.25, 0.62, 0.20] : [0.84, 0.10, 0.08], A = verde ? [0.55, 0.78, 0.22] : [0.98, 0.80, 0.10], Z = verde ? [0.10, 0.36, 0.72] : [0.08, 0.26, 0.78];
  const cara = verde ? [0.92, 0.82, 0.25] : [0.95, 0.92, 0.86], pk = verde ? [0.82, 0.76, 0.66] : [0.92, 0.88, 0.78], lc = verde ? 0.36 : 0.64;
  cuerpo(P, [[-0.22, 0, 0.01, R], [-0.13, 0, 0.058, R], [0, 0, 0.085, R], [0.10, 0.012, 0.076, R], [0.165, 0.03, 0.058, R], [0.21, 0.042, 0.064, R, cara], [0.245, 0.038, 0.05, R, cara], [0.262, 0.03, 0.036, pk, K.negro], [0.30, -0.012, 0.006, pk, K.negro]]);
  alas(P, { hx: 0.07, y: 0.02, codo: 2, sec: [[0.07, 0.09, -0.10, R, Z, R], [0.16, 0.10, -0.115, R, Z, A], [0.25, 0.105, -0.125, R, Z, A], [0.41, 0.065, -0.135, verde ? R : Z, Z, Z], [0.53, -0.02, -0.10, Z, Z, Z]] });
  const zm = -0.16 - (lc - 0.16) * 0.55;
  cola(P, { z0: -0.16, z1: zm, a0: 0.055, a1: 0.036, y: 0.0, c0: R });
  cola(P, { z0: zm, z1: -lc, a0: 0.036, a1: 0.02, y: 0.0, c0: R, c1: Z });
  ojos(P, 0.05, 0.05, 0.225, 0.011);
  return P.geo();
}

function geoGaviota() {
  const P = new Pieza(), b = K.blanco, g = [0.60, 0.63, 0.67], pt = [0.94, 0.64, 0.42];
  cuerpo(P, [[-0.20, 0, 0.008, b], [-0.12, 0, 0.05, b], [0, 0, 0.075, mezclaC(b, g, 0.3), b], [0.10, 0.01, 0.066, b], [0.16, 0.03, 0.044, b], [0.20, 0.04, 0.045, b], [0.235, 0.038, 0.026, b], [0.245, 0.036, 0.016, K.pico], [0.30, 0.026, 0.004, K.pico]]);
  alas(P, { hx: 0.06, y: 0.03, codo: 1, sec: [[0.06, 0.07, -0.075, g, g], [0.26, 0.085, -0.075, g, mezclaC(g, b, 0.6)], [0.47, 0.04, -0.085, g, g], [0.62, -0.035, -0.075, K.negro, K.negro]] });
  cola(P, { z0: -0.16, z1: -0.27, a0: 0.035, a1: 0.065, y: 0.005, c0: b });
  ojos(P, 0.038, 0.05, 0.21, 0.007);
  for (const s of [1, -1]) caja(P, s * 0.025 - 0.004, s * 0.025 + 0.004, -0.15, -0.06, -0.012, -0.004, pt);
  return P.geo();
}

function geoPelicano() {
  const P = new Pieza(), c = [0.50, 0.44, 0.38], o = [0.20, 0.17, 0.15], cab = [0.95, 0.9, 0.72], pk = [0.78, 0.66, 0.42], v = [0.34, 0.29, 0.25];
  // en vuelo lleva el cuello recogido y el pico enorme apoyado al frente
  cuerpo(P, [[-0.42, 0, 0.012, o], [-0.28, 0, 0.10, c, v], [0, 0, 0.17, c, v], [0.22, 0.03, 0.15, c, v], [0.33, 0.10, 0.085, cab], [0.36, 0.17, 0.07, cab], [0.44, 0.19, 0.058, cab], [0.50, 0.165, 0.04, pk], [0.68, 0.08, 0.028, pk], [0.86, 0.03, 0.006, pk]]);
  alas(P, { hx: 0.12, y: 0.05, codo: 1, sec: [[0.12, 0.17, -0.17, c, o], [0.46, 0.20, -0.19, c, o], [0.82, 0.12, -0.20, mezclaC(c, o, 0.5), o], [1.04, -0.02, -0.14, o, o]] });
  cola(P, { z0: -0.34, z1: -0.50, a0: 0.07, a1: 0.11, c0: o });
  ojos(P, 0.052, 0.20, 0.43, 0.012);
  return P.geo();
}

function geoFragata() {
  const P = new Pieza(), n = [0.05, 0.05, 0.065], n2 = [0.10, 0.10, 0.13], rojo = [0.8, 0.08, 0.06];
  cuerpo(P, [[-0.30, 0, 0.008, n], [-0.16, 0, 0.055, n], [0, 0, 0.08, n, n2], [0.14, 0.01, 0.07, n, rojo], [0.22, 0.03, 0.045, n, rojo], [0.27, 0.04, 0.046, n], [0.31, 0.038, 0.026, n], [0.33, 0.035, 0.014, [0.5, 0.5, 0.5]], [0.46, 0.012, 0.004, [0.45, 0.45, 0.45]]]);
  // ala larga y angosta, con el codo adelantado y la punta barrida: la «M» inconfundible de la fragata
  alas(P, { hx: 0.07, y: 0.03, codo: 1, sec: [[0.07, 0.10, -0.07, n2, n], [0.42, 0.19, 0.03, n2, n], [0.80, 0.06, -0.10, n, n], [1.10, -0.20, -0.26, n, n]] });
  cola(P, { z0: -0.24, z1: -0.62, a0: 0.04, a1: 0.13, c0: n, horquilla: 0.30 });
  return P.geo();
}

function geoColibri() {
  const P = new Pieza(), v = [0.06, 0.62, 0.34], v2 = [0.10, 0.78, 0.55], b = [0.92, 0.94, 0.9], g = [0.75, 0.2, 0.55], a = [0.30, 0.32, 0.36], pk = [0.06, 0.05, 0.05];
  // cuerpo erguido (postura de vuelo suspendido): la ruta sube de la cola al pico
  cuerpo(P, [[-0.034, -0.030, 0.002, v], [-0.022, -0.018, 0.011, v, b], [-0.006, 0.0, 0.016, v2, b], [0.010, 0.016, 0.0145, v2, g], [0.018, 0.027, 0.011, v, g], [0.024, 0.036, 0.0115, v2], [0.032, 0.041, 0.006, v], [0.036, 0.042, 0.0028, pk], [0.072, 0.046, 0.0006, pk]], 6);
  alas(P, { hx: 0.010, y: 0.012, codo: 1, sec: [[0.010, 0.010, -0.012, a, a], [0.030, 0.012, -0.016, a, a], [0.052, 0.006, -0.018, a, a], [0.068, -0.006, -0.014, a, a]] });
  cola(P, { z0: -0.022, z1: -0.055, a0: 0.007, a1: 0.016, y: -0.02, y1: -0.052, c0: v, c1: [0.05, 0.2, 0.25] });
  ojos(P, 0.0108, 0.038, 0.027, 0.0026);
  return P.geo();
}

function geoGarza() {
  const P = new Pieza(), b = [0.97, 0.97, 0.95], s = [0.84, 0.86, 0.88], pk = [0.96, 0.74, 0.12], pt = [0.07, 0.07, 0.07];
  cuerpo(P, [[-0.30, 0.50, 0.008, b], [-0.17, 0.55, 0.07, b, s], [0, 0.62, 0.10, b, s, 0.8], [0.12, 0.70, 0.085, b, s, 0.8], [0.19, 0.79, 0.04, b], [0.15, 0.92, 0.027, b], [0.165, 1.04, 0.025, b], [0.21, 1.115, 0.034, b], [0.255, 1.12, 0.022, b], [0.275, 1.118, 0.013, pk], [0.43, 1.085, 0.002, pk]], 7);
  for (const k of [1, -1]) { caja(P, k * 0.035 - 0.007, k * 0.035 + 0.007, -0.15, 0.56, -0.027, -0.013, pt); }
  ojos(P, 0.03, 1.125, 0.225, 0.007);
  return P.geo();
}

function geoBuho() {
  const P = new Pieza(), r = azarDe(77), m = () => { const k = 0.75 + r() * 0.4; return [0.42 * k, 0.31 * k, 0.20 * k]; }, cl = [0.72, 0.62, 0.48], am = [1.6, 1.2, 0.1];
  cuerpo(P, [[0, 0.0, 0.02, m()], [0.0, 0.07, 0.085, m(), cl], [0.005, 0.19, 0.105, m(), cl], [0.01, 0.29, 0.092, m(), cl], [0.015, 0.36, 0.098, m(), cl], [0.015, 0.43, 0.085, m()], [0.012, 0.475, 0.035, m()]], 8);
  for (const s of [1, -1]) {                                       // disco de la cara, ojos y penachos
    const o = P.v(s * 0.036, 0.385, 0.112, 0, 0, 1, am), a = P.v(s * 0.036 + 0.02, 0.385, 0.105, 0, 0, 1, am), b = P.v(s * 0.036, 0.405, 0.105, 0, 0, 1, am), c = P.v(s * 0.036 - 0.02, 0.385, 0.105, 0, 0, 1, am), d = P.v(s * 0.036, 0.365, 0.105, 0, 0, 1, am);
    P.i.push(o, a, b, o, b, c, o, c, d, o, d, a);
    const e = P.v(s * 0.036, 0.385, 0.114, 0, 0, 1, K.negro), f = P.v(s * 0.036 + 0.008, 0.385, 0.113, 0, 0, 1, K.negro), g = P.v(s * 0.036, 0.393, 0.113, 0, 0, 1, K.negro), h = P.v(s * 0.036 - 0.008, 0.385, 0.113, 0, 0, 1, K.negro), i = P.v(s * 0.036, 0.377, 0.113, 0, 0, 1, K.negro);
    P.i.push(e, f, g, e, g, h, e, h, i, e, i, f);
    const t0 = P.v(s * 0.045, 0.45, 0.03, 0, 1, 0, m()), t1 = P.v(s * 0.085, 0.455, 0.02, 0, 1, 0, m()), t2 = P.v(s * 0.08, 0.53, 0.0, 0, 1, 0, m());
    P.i.push(t0, t1, t2);
  }
  const k0 = P.v(-0.012, 0.365, 0.108, 0, 0, 1, [0.5, 0.45, 0.3]), k1 = P.v(0.012, 0.365, 0.108, 0, 0, 1, [0.5, 0.45, 0.3]), k2 = P.v(0, 0.335, 0.118, 0, 0, 1, [0.3, 0.27, 0.2]);
  P.i.push(k0, k1, k2);
  return P.geo();
}

/** Material de ave. `colibri`: la posición la calcula el shader (revolotea alrededor de su flor). */
function matAve(uT, colibri = false) {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  m.onBeforeCompile = sh => {
    sh.uniforms.uT = uT;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        attribute vec4 aAla; uniform float uT;
        ${colibri ? `attribute vec3 aOrigen; attribute vec4 aDatos;
        vec3 azar3(float n) { return fract(sin(vec3(n * 12.9898, n * 78.233, n * 37.719)) * 43758.5453) * 2.0 - 1.0; }` : 'attribute vec4 aVuelo;'}`)
      .replace('#include <beginnormal_vertex>', `
        ${colibri ? `float sc = aDatos.x, Tc = 2.2 + fract(sc * 13.0) * 1.8, tc = uT / Tc + sc * 31.0, kc = floor(tc), fc = fract(tc);
        float salto = smoothstep(0.80, 1.0, fc);
        vec3 pa = azar3(kc + sc * 97.0), pb = azar3(kc + 1.0 + sc * 97.0);
        vec3 pcol = mix(pa, pb, salto) * vec3(aDatos.w, 0.32, aDatos.w) + vec3(0.0, 0.30, 0.0) + vec3(sin(uT * 7.0 + sc * 9.0), sin(uT * 9.0 + sc * 5.0), cos(uT * 6.0 + sc * 3.0)) * 0.012;
        vec4 vuelo = vec4(uT * 95.0 + sc * 40.0, 1.05, 0.0, 0.15);` : 'vec4 vuelo = aVuelo;'}
        float angA = vuelo.y * sin(vuelo.x) + vuelo.w;
        float angB = vuelo.y * 0.8 * sin(vuelo.x - 1.05) - vuelo.y * 0.32 - vuelo.w * 1.6;
        vec3 objectNormal = vec3(normal);
        if (aAla.x != 0.0) { float an = aAla.y < 0.5 ? angA : angA + angB; objectNormal = normalize(mix(vec3(-aAla.x * sin(an), cos(an), 0.0), vec3(aAla.x, 0.35, 0.0), vuelo.z)); }`)
      .replace('#include <begin_vertex>', `
        vec3 transformed = vec3(position);
        if (aAla.x != 0.0) {
          float xr = abs(position.x) - aAla.z, xc = aAla.w - aAla.z;
          vec2 qa = aAla.y < 0.5 ? xr * vec2(cos(angA), sin(angA)) : xc * vec2(cos(angA), sin(angA)) + (xr - xc) * vec2(cos(angA + angB), sin(angA + angB));
          float barre = max(0.0, -sin(vuelo.x)) * vuelo.y * 0.18 * aAla.y;
          vec3 abierta = vec3(aAla.x * (aAla.z + qa.x * cos(barre)), position.y + qa.y, position.z - qa.x * sin(barre));
          // plegada: el ala se vuelve un parche sobre el flanco, del hombro a la base de la cola
          vec3 plegada = vec3(aAla.x * (aAla.z * 1.42 - xr * 0.07), position.y + position.z * 0.5 - xr * 0.12, aAla.z * 0.9 - xr * 0.62);
          transformed = mix(abierta, plegada, vuelo.z);
        } else if (aAla.y > 1.5) {
          transformed.y = aAla.z + (position.y - aAla.z) * vuelo.z;            // patas recogidas en vuelo
        }
        ${colibri ? `vec3 haciaFlor = -pcol; float rc = atan(haciaFlor.x, haciaFlor.z) + (pb.x - pa.x) * salto * (1.0 - salto) * 3.0;
        float cc = cos(rc), sn = sin(rc);
        transformed *= aDatos.z;
        transformed = aOrigen + pcol + vec3(transformed.x * cc + transformed.z * sn, transformed.y, -transformed.x * sn + transformed.z * cc);` : ''}`);
  };
  m.customProgramCacheKey = () => (colibri ? 'ave-colibri' : 'ave');
  return m;
}

/** Un tipo de ave dibujado por instancias; cada cuadro se vuelve a llenar con las que están activas. */
class Parvada {
  constructor(escena, geo, max, mat) {
    this.max = max;
    this.vuelo = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4);
    this.vuelo.setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('aVuelo', this.vuelo);
    this.im = new THREE.InstancedMesh(geo, mat, max);
    this.im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.im.setColorAt(0, new THREE.Color(1, 1, 1));
    for (let i = 0; i < max; i++) this.im.setColorAt(i, Parvada.blanco);
    this.im.count = 0;
    this.im.frustumCulled = false;
    this.n = 0;
    escena.add(this.im);
  }
  inicia() { this.n = 0; }
  /** yaw: rumbo (0 = +Z, hacia +X positivo); cabeceo: + sube el pico; alabeo: + baja el ala izquierda. */
  pon(x, y, z, yaw, cabeceo, alabeo, esc, fase, amp, plie, diedro, color) {
    if (this.n >= this.max) return;
    const i = this.n++;
    Parvada.e.set(-cabeceo, yaw, alabeo, 'YXZ');
    Parvada.q.setFromEuler(Parvada.e);
    this.im.setMatrixAt(i, Parvada.m.compose(Parvada.p.set(x, y, z), Parvada.q, Parvada.s.setScalar(esc)));
    this.vuelo.setXYZW(i, fase % TAU, amp, plie, diedro);
    this.im.setColorAt(i, color || Parvada.blanco);
  }
  cierra() {
    this.im.count = this.n;
    this.im.visible = this.n > 0;
    if (!this.n) return;
    this.im.instanceMatrix.needsUpdate = true; this.vuelo.needsUpdate = true; this.im.instanceColor.needsUpdate = true;
  }
}
Parvada.e = new THREE.Euler(); Parvada.q = new THREE.Quaternion(); Parvada.m = new THREE.Matrix4(); Parvada.p = new THREE.Vector3(); Parvada.s = new THREE.Vector3(); Parvada.blanco = new THREE.Color(1, 1, 1);

// Pajaritos: color del plumaje y la voz que les pone la capa de sonido
const PAJAROS = [
  { voz: 'calandria', color: new THREE.Color().setRGB(1.0, 0.58, 0.04, THREE.SRGBColorSpace), esc: 1.35 },
  { voz: 'cardenal', color: new THREE.Color().setRGB(0.86, 0.07, 0.05, THREE.SRGBColorSpace), esc: 1.3 },
  { voz: 'reinita', color: new THREE.Color().setRGB(0.12, 0.38, 0.9, THREE.SRGBColorSpace), esc: 1.1 },
  { voz: 'zorzal', color: new THREE.Color().setRGB(0.50, 0.36, 0.22, THREE.SRGBColorSpace), esc: 1.5 },
  { voz: 'chipe', color: new THREE.Color().setRGB(0.95, 0.84, 0.16, THREE.SRGBColorSpace), esc: 1.05 },
  { voz: 'paloma', color: new THREE.Color().setRGB(0.62, 0.57, 0.54, THREE.SRGBColorSpace), esc: 1.9 },
];
const OCULTOS = ['zorzal', 'momoto', 'paloma', 'calandria', 'cenzontle', 'reinita', 'momoto', 'chipe', 'cardenal', 'cenzontle'];

export async function monta(mundo) {
  const { escena, camara, amb, calidad } = mundo;
  const [mk, sv] = await Promise.all([pixeles('./datos/mascaras.png'), pixeles('./datos/selva.png')]);
  const { media } = D.meta, lado = 2 * media;
  const px = (im, x, z, canal) => {
    const i = Math.min(im.w - 1, Math.max(0, Math.round((x + media) / lado * (im.w - 1))));
    const j = Math.min(im.h - 1, Math.max(0, Math.round((media + z) / lado * (im.h - 1))));
    return im.d[(j * im.w + i) * 4 + canal] / 255;
  };
  const arena = (x, z) => px(mk, x, z, 0), roca = (x, z) => px(mk, x, z, 1), jardin = (x, z) => px(mk, x, z, 2), selva = (x, z) => px(sv, x, z, 0);
  const suelo = (x, z) => altura(x, -z);
  const K_CAL = { alta: 1, media: 0.7, baja: 0.42 }[calidad.nombre] ?? 1;
  const R = azarDe(4107);

  // ── Hábitats: dónde vive cada quien ───────────────────────────────────────────────────────
  const rJardin = new Rejilla(60), rSelva = new Rejilla(80), rPlaya = new Rejilla(80), rFlor = new Rejilla(50), rPercha = new Rejilla(60);
  const PASO = 18;
  let nid = 1;
  for (let z = -media + 60; z < media - 60; z += PASO) for (let x = -media + 60; x < media - 60; x += PASO) {
    const qx = x + (R() - 0.5) * PASO, qz = z + (R() - 0.5) * PASO, h = suelo(qx, qz);
    if (h < 0.55) continue;
    const ar = arena(qx, qz), ro = roca(qx, qz);
    if (ar > 0.3 && h < 3.2) rPlaya.mete({ x: qx, y: h, z: qz, id: nid++ });
    else if (ro > 0.55) continue;
    else if (jardin(qx, qz) > 0.35 && h > 1.5) rJardin.mete({ x: qx, y: h, z: qz, id: nid++ });
    else { const se = selva(qx, qz); if (se > 0.3 && h > 2 && h < 345) rSelva.mete({ x: qx, y: h, z: qz, id: nid++, d: se }); }
  }
  // La orilla, ángulo por ángulo (para pelícanos, fragatas, gaviotas y garzas)
  const NC = 720, costa = [];
  {
    const radios = new Float32Array(NC);
    for (let k = 0; k < NC; k++) {
      const th = k / NC * TAU, s = Math.sin(th), c = Math.cos(th);
      let r = 2560; for (; r > 300; r -= 4) if (altura(s * r, c * r) > 0) break;
      radios[k] = r;
    }
    for (let k = 0; k < NC; k++) {
      let r = 0; for (let j = -5; j <= 5; j++) r += radios[(k + j + NC) % NC]; r /= 11;       // suavizada: ruta de vuelo
      const th = k / NC * TAU;
      costa.push({ s: Math.sin(th), c: Math.cos(th), r, rr: radios[k] });
    }
  }
  const costaCerca = (x, z) => { let k = Math.round(Math.atan2(x, -z) / TAU * NC); return ((k % NC) + NC) % NC; };
  const puntoCosta = (kf, fuera, v) => {
    const k0 = Math.floor(kf), t = kf - k0, a = costa[((k0 % NC) + NC) % NC], b = costa[(((k0 + 1) % NC) + NC) % NC];
    const r = lerp(a.r, b.r, t) + fuera, s = lerp(a.s, b.s, t), c = lerp(a.c, b.c, t);
    return v.set(s * r, 0, -c * r);
  };

  // Flores y árboles: los de la capa de vegetación si los expone; si no, se deducen de las máscaras
  const veg = mundo.capas.vegetacion;
  const normal = p => Array.isArray(p) ? (p.length >= 3 ? { x: p[0], y: p[1], z: p[2] } : { x: p[0], y: suelo(p[0], -p[1]) + 0.8, z: -p[1] })
    : 'e' in p ? { x: p.e, y: (p.h ?? altura(p.e, p.n)) + (p.h === undefined ? 0.8 : 0), z: -p.n } : { x: p.x, y: p.y ?? suelo(p.x, p.z) + 0.8, z: p.z };
  let nFlores = 0, nArboles = 0;
  try {
    if (veg?.puntos?.flores?.length) for (const p of veg.puntos.flores) { const q = normal(p); q.id = nid++; rFlor.mete(q); nFlores++; }
    for (const p of veg?.puntos?.arboles || []) { const q = normal(p); rPercha.mete({ x: q.x, y: q.y + (p.alto ?? 6), z: q.z, id: nid++, tipo: 'copa' }); nArboles++; }
    // Sin lista de árboles: sirven de percha los árboles en flor y los frutales que la vegetación sí expone (el punto
    // cae dentro de la copa). Es una aproximación: no se sabe la especie, así que en una palma el ave queda entre
    // las pencas. Lo correcto sería que la vegetación diera `puntos.perchas` (rama, altura).
    if (!veg?.puntos?.arboles && !veg?.bloques) {
      const copa = (p, prob, k, min, max) => { const alto = p.y - suelo(p.x, p.z); if (alto < min || alto > max || dado(k, 3) > prob) return; const a = dado(k, 5) * TAU, rr = 0.4 + dado(k, 6) * 0.6; rPercha.mete({ x: p.x + Math.cos(a) * rr, y: p.y + 0.1 + dado(k, 7) * 0.3, z: p.z + Math.sin(a) * rr, id: nid++, tipo: 'copa' }); nArboles++; };
      (veg?.puntos?.flores || []).forEach((p, k) => copa(p, 0.4, k + 300000, 3.2, 9.5));
      (veg?.puntos?.frutales || []).forEach((p, k) => copa(p, 0.25, k + 100000, 2.8, 7.4));
    }
    if (veg?.bloques?.values) for (const b of veg.bloques.values()) for (const l of Object.values(b.plantas || {})) {
      if (!nFlores || l._f) { if (l.especie === 'flor') { l._f = 1; for (const it of l.items) { rFlor.mete({ x: it.x, y: it.y + 0.95 * it.s, z: it.z, id: nid++ }); } } }
      if (l.especie === 'arbol' && !veg?.puntos?.arboles) for (const it of l.items) {
        if (dado(nid++, 3) > 0.12) continue;
        const a = dado(nid, 5) * TAU, rr = 0.3 + dado(nid, 6) * 0.9;       // dentro de la copa, cerca del tronco
        rPercha.mete({ x: it.x + Math.cos(a) * rr * it.s, y: it.y + (6.5 + dado(nid, 7) * 0.7) * it.s, z: it.z + Math.sin(a) * rr * it.s, id: nid, tipo: 'copa' });
        nArboles++;
      }
    }
  } catch (err) { console.warn('[fauna] no pude leer la vegetación:', err); }
  nFlores = rFlor.n;
  if (rFlor.n < 200) for (const l of rJardin.m.values()) for (const p of l) if (dado(p.id, 1) < 0.6) rFlor.mete({ x: p.x, y: p.y + 0.9, z: p.z, id: nid++ });      // sin capa de vegetación: jardines
  for (const l of rSelva.m.values()) for (const p of l) if (p.d < 0.62 && dado(p.id, 2) < 0.16) rFlor.mete({ x: p.x, y: p.y + 0.7, z: p.z, id: nid++, claro: true });   // claros de selva
  const altoFarol = (await tabla('./modelos/indice.json').catch(() => ({}))).farol?.caja?.[5] ?? 3.6;
  for (const f of mundo.capas.caminos?.faroles || []) rPercha.mete({ x: f.x, y: f.y + altoFarol + 0.01, z: f.z, id: nid++, tipo: 'farol' });
  for (const l of rJardin.m.values()) for (const p of l) if (dado(p.id, 4) < 0.5) rPercha.mete({ x: p.x, y: p.y + 0.01, z: p.z, id: nid++, tipo: 'suelo' });
  if (nArboles < 50) for (const l of rSelva.m.values()) for (const p of l) if (dado(p.id, 8) < 0.2) rPercha.mete({ x: p.x, y: p.y + 0.01, z: p.z, id: nid++, tipo: 'suelo' });

  const uT = { value: 0 }, uAct = { value: 1 }, uPosa = { value: 0 }, uNoche = { value: 0 }, uAlto = { value: 720 };
  const grupo = new THREE.Group();
  grupo.name = 'fauna';
  escena.add(grupo);
  const tmp = [], V = new THREE.Vector3(), V2 = new THREE.Vector3();

  // ── Mariposas ─────────────────────────────────────────────────────────────────────────────
  const N_MAR = Math.round(240 * K_CAL), R_MAR = 62;
  const gMar = geoMariposa();
  const marO = new THREE.InstancedBufferAttribute(new Float32Array(N_MAR * 3), 3), marD = new THREE.InstancedBufferAttribute(new Float32Array(N_MAR * 4), 4);
  gMar.setAttribute('aOrigen', marO); gMar.setAttribute('aDatos', marD);
  gMar.instanceCount = N_MAR;
  const mariposas = new THREE.Mesh(gMar, matMariposa(uT, uAct, uPosa));
  mariposas.frustumCulled = false;
  grupo.add(mariposas);
  const enjMar = new Enjambre(N_MAR);
  const ponMar = (i, a) => {
    const s = dado(a.id, 11);
    // especie según el lugar: morfos y carteros en la selva; monarcas, blancas y azufres en los jardines
    const e = a.claro ? [1, 1, 6, 5, 7, 2][Math.floor(dado(a.id, 12) * 6)] : [0, 0, 3, 4, 2, 7, 5, 3, 4, 1][Math.floor(dado(a.id, 12) * 10)];
    marO.setXYZ(i, a.x, a.y, a.z);
    marD.setXYZW(i, s, e, MARIPOSAS[e].tam * (0.85 + dado(a.id, 13) * 0.4) * 1.45, 1.6 + dado(a.id, 14) * 2.6);
  };
  const quitaMar = i => marD.setZ(i, 0);
  for (let i = 0; i < N_MAR; i++) quitaMar(i);

  // ── Colibríes ─────────────────────────────────────────────────────────────────────────────
  const N_COL = Math.round(14 * K_CAL), R_COL = 46;
  const gCol0 = geoColibri(), gCol = new THREE.InstancedBufferGeometry();
  for (const k of ['position', 'normal', 'color', 'aAla']) gCol.setAttribute(k, gCol0.getAttribute(k));
  gCol.setIndex(gCol0.index);
  const colO = new THREE.InstancedBufferAttribute(new Float32Array(N_COL * 3), 3), colD = new THREE.InstancedBufferAttribute(new Float32Array(N_COL * 4), 4);
  gCol.setAttribute('aOrigen', colO); gCol.setAttribute('aDatos', colD);
  gCol.instanceCount = N_COL;
  const colibries = new THREE.Mesh(gCol, matAve(uT, true));
  colibries.frustumCulled = false;
  grupo.add(colibries);
  const enjCol = new Enjambre(N_COL), colVivos = new Map();
  const ponCol = (i, a) => { colO.setXYZ(i, a.x, a.y + 0.05, a.z); colD.setXYZW(i, dado(a.id, 21), 0, 1.55, 0.55 + dado(a.id, 22) * 0.5); colVivos.set(a, { id: 'col' + a.id, voz: 'colibri', pos: new THREE.Vector3(a.x, a.y + 0.35, a.z) }); };
  const quitaCol = i => colD.setZ(i, 0);
  for (let i = 0; i < N_COL; i++) quitaCol(i);

  // ── Luciérnagas ───────────────────────────────────────────────────────────────────────────
  const POR = 10, N_LUC = Math.round(42 * K_CAL), R_LUC = 58;
  const gLuc = new THREE.BufferGeometry();
  const lucP = new THREE.BufferAttribute(new Float32Array(N_LUC * POR * 3), 3), lucS = new THREE.BufferAttribute(new Float32Array(N_LUC * POR), 1);
  gLuc.setAttribute('position', lucP); gLuc.setAttribute('aSem', lucS);
  const luciernagas = new THREE.Points(gLuc, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uT, uNoche, uAlto },
    vertexShader: `attribute float aSem; uniform float uT, uNoche, uAlto; varying float vB;
      void main() {
        float s = aSem;
        vec3 p = position + vec3(sin(uT * 0.31 + s * 40.0) + 0.4 * sin(uT * 0.83 + s * 71.0), 0.45 * sin(uT * 0.47 + s * 23.0), cos(uT * 0.27 + s * 55.0) + 0.4 * sin(uT * 0.71 + s * 13.0)) * 0.9;
        float ciclo = fract(uT * (0.16 + 0.12 * fract(s * 7.0)) + s * 13.0);
        vB = smoothstep(0.0, 0.07, ciclo) * (1.0 - smoothstep(0.26, 0.55, ciclo)) * uNoche * step(0.001, s);
        vec4 mv = modelViewMatrix * vec4(p, 1.0);
        gl_Position = projectionMatrix * mv;
        gl_PointSize = clamp(uAlto * 0.24 / -mv.z, 3.0, 30.0) * (0.6 + 0.4 * vB);
      }`,
    fragmentShader: `varying float vB; void main() { float d = length(gl_PointCoord - 0.5) * 2.0; float a = max(0.0, 1.0 - d); gl_FragColor = vec4(vec3(0.70, 1.0, 0.25) * (pow(a, 2.4) * 0.9 + pow(a, 9.0) * 2.2) * vB + vec3(1.0, 1.0, 0.75) * pow(a, 22.0) * 1.6 * vB, 1.0);
          gl_FragColor.rgb = pow(max(gl_FragColor.rgb, 0.0), vec3(2.0));
          #include <colorspace_fragment>
 }`,
  }));
  luciernagas.frustumCulled = false;
  luciernagas.renderOrder = 5;
  grupo.add(luciernagas);
  const enjLuc = new Enjambre(N_LUC);
  const ponLuc = (i, a) => { for (let j = 0; j < POR; j++) { const k = i * POR + j; lucP.setXYZ(k, a.x + (dado(a.id, 30 + j) - 0.5) * 16, a.y + 0.35 + dado(a.id, 40 + j) * (a.d ? 3.2 : 2.0), a.z + (dado(a.id, 50 + j) - 0.5) * 16); lucS.setX(k, 0.01 + dado(a.id, 60 + j) * 0.98); } };
  const quitaLuc = i => { for (let j = 0; j < POR; j++) lucS.setX(i * POR + j, 0); };

  // ── Aves ──────────────────────────────────────────────────────────────────────────────────
  const mAve = matAve(uT);
  const pv = {
    pajarito: new Parvada(grupo, geoPajarito(), 40, mAve),
    guacamaya: new Parvada(grupo, geoGuacamaya(false), 8, mAve),
    loro: new Parvada(grupo, geoGuacamaya(true), 12, mAve),
    gaviota: new Parvada(grupo, geoGaviota(), 16, mAve),
    pelicano: new Parvada(grupo, geoPelicano(), 8, mAve),
    fragata: new Parvada(grupo, geoFragata(), 4, mAve),
    garza: new Parvada(grupo, geoGarza(), 10, mAve),
    buho: new Parvada(grupo, geoBuho(), 2, mAve),
  };

  // Posadores: pajaritos en faroles, copas y pasto; gaviotas en la arena. Alzan el vuelo si te acercas.
  function creaPosadores({ n, parvada, perchas, radio, susto, vel, esc, especies, arco }) {
    const aves = [];
    for (let i = 0; i < n; i++) aves.push({ i, estado: 'nuevo', pos: new THREE.Vector3(0, -999, 0), a: new THREE.Vector3(), b: new THREE.Vector3(), u: 0, dur: 1, yaw: R() * TAU, t: R() * 30, fase: R() * TAU, percha: null, esp: especies[i % especies.length], k: 0.9 + R() * 0.25, brinco: 0, id: parvada === pv.gaviota ? 'gav' + i : 'paj' + i, voz: especies[i % especies.length].voz });
    const ocupadas = new Set();
    const busca = (cx, cz, rmin, rmax, lejosDe) => {
      tmp.length = 0; perchas(cx, cz, rmax, tmp);
      let mejor = null, mp = -1;
      for (let k = 0; k < 6 && tmp.length; k++) {
        const p = tmp[Math.floor(R() * tmp.length)];
        if (ocupadas.has(p) || p._d < rmin * rmin) continue;
        const pts = R() + (lejosDe ? Math.min(1, Math.hypot(p.x - lejosDe.x, p.z - lejosDe.z) / 20) : 0);
        if (pts > mp) { mp = pts; mejor = p; }
      }
      return mejor;
    };
    const despega = (v, p) => {
      if (v.percha) ocupadas.delete(v.percha);
      v.percha = p; ocupadas.add(p);
      v.a.copy(v.pos); v.b.set(p.x, p.y, p.z);
      const d = v.a.distanceTo(v.b);
      v.dur = Math.max(0.9, d / vel); v.u = 0; v.alto = arco * (1 + d * 0.06); v.estado = 'vuelo';
    };
    return {
      aves,
      actualiza(dt, t, cam, activo) {
        const jug = mundo.jugador, rapido = jug?.vel ? jug.vel.length() : 0;
        for (const v of aves) {
          const dj = Math.hypot(v.pos.x - cam.x, v.pos.z - cam.z);
          if (v.estado === 'nuevo' || dj > radio * 1.5) {                     // lejos del caminante: se muda cerca sin que se note
            const p = busca(cam.x, cam.z, v.estado === 'nuevo' ? 4 : radio * 0.45, radio, null);
            if (!p) { v.estado = 'nuevo'; continue; }
            if (v.percha) ocupadas.delete(v.percha);
            v.percha = p; ocupadas.add(p); v.pos.set(p.x, p.y, p.z); v.estado = 'posado'; v.t = 4 + R() * 40; v.yaw = R() * TAU;
            continue;
          }
          if (v.estado === 'posado') {
            v.t -= dt; v.brinco = Math.max(0, v.brinco - dt * 5);
            if (R() < dt * 0.35) { v.yaw += (R() - 0.5) * 1.6; v.brinco = 1; }                   // brinquito y mira a otro lado
            const asusta = dj < susto && Math.abs(v.pos.y - cam.y + 1.6) < susto * 1.2 && (rapido > 0.4 || dj < susto * 0.45);
            if (asusta || (v.t <= 0 && activo)) {
              const p = busca(v.pos.x, v.pos.z, asusta ? 10 : 6, asusta ? 45 : 38, asusta ? cam : null);
              if (p) despega(v, p); else v.t = 5;
            }
            parvada.pon(v.pos.x, v.pos.y + (0.06 + Math.sin(v.brinco * Math.PI) * 0.03) * v.esp.esc * esc, v.pos.z, v.yaw, 0.38, 0, v.esp.esc * esc * v.k, 0, 0, 1, 0, v.esp.color);
          } else {
            v.u += dt / v.dur;
            if (v.u >= 1) { v.estado = 'posado'; v.pos.copy(v.b); v.t = 6 + R() * 50; v.yaw = Math.atan2(v.b.x - v.a.x, v.b.z - v.a.z) + (R() - 0.5); v.brinco = 1; continue; }
            const u = v.u, e = u * u * (3 - 2 * u);
            // vuelo ondulado: ráfagas de aleteo y pequeños planeos con las alas recogidas
            const onda = Math.sin(u * v.dur * 5.5 + v.fase), bate = suave(-0.25, 0.35, onda);
            v.pos.lerpVectors(v.a, v.b, e);
            v.pos.y += Math.sin(Math.PI * u) * v.alto + onda * 0.10 * Math.sin(Math.PI * u);
            const dy = (v.b.y - v.a.y) * 6 * u * (1 - u) / (v.a.distanceTo(v.b) + 0.01) + Math.cos(Math.PI * u) * v.alto * Math.PI / (v.a.distanceTo(v.b) + 0.01);
            v.yaw = Math.atan2(v.b.x - v.a.x, v.b.z - v.a.z);
            v.fase += dt * TAU * (parvada === pv.gaviota ? 3.4 : 13);
            const llega = suave(0.9, 1.0, u), sale = 1 - suave(0, 0.08, u);
            parvada.pon(v.pos.x, v.pos.y + 0.06 * v.esp.esc * esc, v.pos.z, v.yaw, lim(dy, -0.9, 0.9) * 0.8 + llega * 0.5, 0, v.esp.esc * esc * v.k, v.fase, lerp(0.25, 1.0, bate) * (parvada === pv.gaviota ? 0.7 : 1), Math.max((1 - bate) * 0.55 * (parvada === pv.gaviota ? 0 : 1), sale * 0.6), 0.05, v.esp.color);
          }
        }
      },
    };
  }
  const pajaritos = creaPosadores({ n: Math.round(30 * K_CAL), parvada: pv.pajarito, radio: 85, susto: 5.5, vel: 7.5, esc: 1, arco: 0.5, especies: PAJAROS, perchas: (x, z, r, sal) => rPercha.cerca(x, z, r, sal) });
  const GAV = [{ voz: 'gaviota', color: Parvada.blanco, esc: 1 }];
  const gaviotasArena = creaPosadores({ n: Math.round(9 * K_CAL), parvada: pv.gaviota, radio: 150, susto: 9, vel: 9, esc: 1, arco: 2.2, especies: GAV, perchas: (x, z, r, sal) => { const n0 = sal.length; rPlaya.cerca(x, z, r, sal); let k = n0; for (let i = n0; i < sal.length; i++) if (sal[i].y < 1.6) sal[k++] = sal[i]; sal.length = k; return sal; } });

  // Bandadas que cruzan: guacamayas en pareja y loros en grupo, sobre la selva
  function creaCruce({ parvada, n, vel, hz, alto, esc, voz, id, sep, quiereSelva }) {
    const b = { activo: false, espera: 3 + R() * 12, a: new THREE.Vector3(), b: new THREE.Vector3(), u: 0, largo: 1, y: 0, pos: new THREE.Vector3(0, -999, 0), fi: R() * 9, m: [], id, voz, vuela: false };
    for (let i = 0; i < n; i++) b.m.push({ dx: (i % 2 ? 1 : -1) * Math.ceil(i / 2) * sep * (0.8 + R() * 0.5), dz: -Math.ceil(i / 2) * sep * (0.6 + R() * 0.6), dy: (R() - 0.5) * sep * 0.6, fase: R() * TAU, f: 0.9 + R() * 0.2, k: 0.92 + R() * 0.16 });
    return {
      b,
      actualiza(dt, t, cam, dia) {
        if (!b.activo) {
          b.espera -= dt; b.vuela = false;
          if (b.espera > 0 || !dia) return;
          const ang = R() * TAU, lat = (R() - 0.5) * 260, L = 850, dx = Math.sin(ang), dz = Math.cos(ang);
          const mx = cam.x + dz * lat, mz = cam.z - dx * lat;
          b.a.set(mx - dx * L / 2, 0, mz - dz * L / 2); b.b.set(mx + dx * L / 2, 0, mz + dz * L / 2);
          let verde = 0;
          for (const u of [0.3, 0.5, 0.7]) { const x = lerp(b.a.x, b.b.x, u), z = lerp(b.a.z, b.b.z, u); if (suelo(x, z) > 1 && (selva(x, z) > 0.25 || (!quiereSelva && jardin(x, z) > 0.3))) verde++; }
          if (verde < 2) { b.espera = 1.5; return; }
          b.activo = true; b.u = 0; b.largo = L; b.y = Math.max(0, suelo(b.a.x, b.a.z)) + alto; b.fi = R() * 9;
        }
        b.u += vel * dt / b.largo;
        if (b.u >= 1) { b.activo = false; b.vuela = false; b.espera = 10 + R() * 28; b.pos.y = -999; return; }
        const dx = (b.b.x - b.a.x) / b.largo, dz = (b.b.z - b.a.z) / b.largo;
        const sinu = Math.sin(b.u * TAU + b.fi) * 38, dsin = Math.cos(b.u * TAU + b.fi) * 38 * TAU / b.largo;
        const cx = lerp(b.a.x, b.b.x, b.u) + dz * sinu, cz = lerp(b.a.z, b.b.z, b.u) - dx * sinu;
        const obj = Math.max(0, suelo(cx + dx * 40, cz + dz * 40), suelo(cx, cz)) + alto;
        b.y += (obj - b.y) * Math.min(1, dt * 0.8);
        b.pos.set(cx, b.y, cz); b.vuela = true;
        const yaw = Math.atan2(dx + dz * dsin, dz - dx * dsin), cy = Math.cos(yaw), sy = Math.sin(yaw);
        for (const m of b.m) {
          m.fase += dt * TAU * hz * m.f;
          const ox = m.dx + Math.sin(t * 0.7 * m.f + m.fase * 0.01) * sep * 0.25, oz = m.dz + Math.sin(t * 0.5 * m.f + 2) * sep * 0.3;
          parvada.pon(cx + ox * cy + oz * sy, b.y + m.dy + Math.sin(t * 0.9 * m.f + m.dz) * 0.5, cz - ox * sy + oz * cy, yaw, lim((obj - b.y) * 0.02, -0.3, 0.3), -dsin * 4, esc * m.k, m.fase, 0.62, 0, 0.04);
        }
      },
    };
  }
  const cruces = [
    creaCruce({ parvada: pv.guacamaya, n: 2, vel: 13, hz: 4.2, alto: 26, esc: 1.25, voz: 'guacamaya', id: 'gua0', sep: 2.6, quiereSelva: true }),
    creaCruce({ parvada: pv.guacamaya, n: K_CAL < 0.6 ? 2 : 4, vel: 12, hz: 4.0, alto: 34, esc: 1.25, voz: 'guacamaya', id: 'gua1', sep: 3.0, quiereSelva: true }),
    creaCruce({ parvada: pv.loro, n: Math.round(7 * Math.max(0.6, K_CAL)), vel: 15, hz: 7.5, alto: 19, esc: 0.75, voz: 'loro', id: 'lor0', sep: 1.5, quiereSelva: false }),
  ];
  cruces[1].b.espera += 25;

  // Pelícanos: en fila sobre la laguna, siguiendo la orilla; baten las alas en ola y luego planean
  const peli = { activo: false, espera: 6, k: 0, dir: 1, fin: 0, y: 6, m: [], pos: new THREE.Vector3() };
  for (let i = 0; i < Math.round(6 * Math.max(0.6, K_CAL)); i++) peli.m.push({ fase: R() * TAU, amp: 0, k: 0.94 + R() * 0.12 });
  function pelicanos(dt, t, cam, dia, kc, dCosta) {
    if (!peli.activo) {
      peli.espera -= dt;
      if (peli.espera > 0 || !dia || dCosta > 650) return;
      peli.dir = R() < 0.5 ? 1 : -1; peli.k = kc - peli.dir * 46; peli.fin = kc + peli.dir * 46; peli.activo = true; peli.fuera = 38 + R() * 50; peli.y = 4 + R() * 5;
    }
    const a = costa[((Math.round(peli.k) % NC) + NC) % NC];
    peli.k += peli.dir * dt * 11.5 / (a.r * TAU / NC);
    if ((peli.fin - peli.k) * peli.dir < 0) { peli.activo = false; peli.espera = 18 + R() * 40; return; }
    const ciclo = (t % 9) / 9;
    peli.m.forEach((m, i) => {
      const kk = peli.k - peli.dir * i * 3.4 / (a.r * TAU / NC);
      puntoCosta(kk, peli.fuera + i * 1.3, V); puntoCosta(kk + peli.dir * 0.5, peli.fuera + i * 1.3, V2);
      const yaw = Math.atan2(V2.x - V.x, V2.z - V.z);
      const c = ((ciclo - i * 0.045) % 1 + 1) % 1, bate = c < 0.3 ? 1 : 0;                     // la ola de aleteo recorre la fila
      m.amp += (bate * 0.5 - m.amp) * Math.min(1, dt * 3);
      m.fase += dt * TAU * 2.6;
      const y = peli.y + Math.sin(t * 0.4 + i) * 0.4 - 1.1 * (c < 0.3 ? 1 - c / 0.3 : (c - 0.3) / 0.7) + i * 0.12;   // gana altura al batir, la pierde al planear
      parvada_pon(pv.pelicano, V.x, Math.max(1.4, y), V.z, yaw, 0.03, 0, 1.15 * m.k, m.fase, m.amp, 0, 0.07 * (1 - m.amp * 2));
      if (i === 0) peli.pos.set(V.x, y, V.z);
    });
  }
  const parvada_pon = (p, ...a) => p.pon(...a);

  // Aves que planean en círculos: fragatas muy arriba, gaviotas sobre la playa
  function creaCirculo({ parvada, n, radio, altos, vel, flap, esc, fuera, id, voz }) {
    const c = { cx: 0, cz: 0, listo: false, m: [], pos: new THREE.Vector3(0, -999, 0), id, voz, vuela: false };
    for (let i = 0; i < n; i++) c.m.push({ ang: R() * TAU, r: lerp(radio[0], radio[1], R()), y: lerp(altos[0], altos[1], (i + R()) / n), sent: R() < 0.7 ? 1 : -1, fase: R() * TAU, amp: 0, k: 0.92 + R() * 0.16, tf: R() * 10 });
    return {
      c,
      actualiza(dt, t, cam, dia, kc, dCosta) {
        c.vuela = dia && dCosta < 900;
        if (!c.vuela) return;
        puntoCosta(kc, fuera, V);
        if (!c.listo || Math.hypot(V.x - c.cx, V.z - c.cz) > 500) { c.cx = V.x; c.cz = V.z; c.listo = true; }
        c.cx += (V.x - c.cx) * Math.min(1, dt * 0.05); c.cz += (V.z - c.cz) * Math.min(1, dt * 0.05);
        for (const m of c.m) {
          m.ang += m.sent * vel / m.r * dt;
          const rr = m.r * (1 + 0.25 * Math.sin(m.ang * 0.37 + m.fase));
          const x = c.cx + Math.cos(m.ang) * rr + Math.sin(t * 0.05 + m.fase) * 20, z = c.cz + Math.sin(m.ang) * rr;
          const yaw = Math.atan2(-Math.sin(m.ang) * m.sent, Math.cos(m.ang) * m.sent);
          m.tf -= dt; if (m.tf < -flap[1]) m.tf = flap[0] * (0.5 + R());
          m.amp += ((m.tf < 0 ? flap[2] : 0) - m.amp) * Math.min(1, dt * 2.5);
          m.fase += dt * TAU * flap[3];
          const y = m.y + Math.sin(t * 0.13 + m.fase * 0.001 + m.r) * 3;
          parvada.pon(x, Math.max(y, suelo(x, z) + 6), z, yaw, 0.02, -m.sent * 0.32, esc * m.k, m.fase, m.amp, 0, 0.10 * (1 - m.amp));
          if (m === c.m[0]) c.pos.set(x, y, z);
        }
      },
    };
  }
  const fragatas = creaCirculo({ parvada: pv.fragata, n: 3, radio: [55, 95], altos: [70, 115], vel: 9, flap: [14, 1.6, 0.35, 1.3], esc: 1.0, fuera: 30, id: 'fra0', voz: null });
  const gaviotasAire = creaCirculo({ parvada: pv.gaviota, n: Math.round(5 * Math.max(0.6, K_CAL)), radio: [22, 48], altos: [11, 24], vel: 8.5, flap: [3.5, 2.2, 0.55, 2.8], esc: 1.0, fuera: 10, id: 'gav-aire', voz: 'gaviota' });

  // Garzas: quietas en el agua baja de la orilla (cada cierto tramo de costa, siempre en el mismo sitio)
  const garzas = [];
  for (let k = 0; k < NC; k += 3) {
    if (dado(k, 71) > 0.16) continue;
    const a = costa[k];
    let r = a.rr + 1; for (; r < a.rr + 14; r += 0.5) if (altura(a.s * r, a.c * r) < -0.12) break;
    const x = a.s * r, z = -a.c * r, h = suelo(x, z);
    if (h > -0.05 || h < -0.4 || roca(x, z) > 0.5) continue;
    garzas.push({ x, y: h, z, yaw: Math.atan2(a.s, -a.c) + (dado(k, 72) - 0.5) * 2.4, k: 0.9 + dado(k, 73) * 0.25, id: 'gar' + k });
  }
  let garzasCerca = [];

  // Búho: uno o dos, de noche, en lo alto de un árbol cercano
  const buhos = [{ p: null, pos: new THREE.Vector3(0, -999, 0), id: 'buho0', voz: 'buho', yaw: 0 }, { p: null, pos: new THREE.Vector3(0, -999, 0), id: 'buho1', voz: 'buho', yaw: 0 }];
  // Cantores escondidos en la copa de la selva (no se ven: se oyen)
  const ocultos = new Map();
  let listaOcultos = [];

  // ── Reparto periódico de lo cercano ───────────────────────────────────────────────────────
  let listaEmisores = [];
  function reparte(cam, dia) {
    const porDist = (a, b) => a._d - b._d;
    tmp.length = 0; rFlor.cerca(cam.x, cam.z, R_MAR, tmp);
    const cand = tmp.filter(a => dado(a.id, 10) < (a.claro ? 1 : nFlores > 4000 ? 0.34 : 0.7)).sort(porDist);
    if (enjMar.asigna(cand, ponMar, quitaMar)) { marO.needsUpdate = true; marD.needsUpdate = true; }
    const candC = tmp.filter(a => !a.claro && a._d < R_COL * R_COL && dado(a.id, 20) < 0.12).sort(porDist);
    for (const [a] of colVivos) if (!candC.slice(0, N_COL).includes(a)) colVivos.delete(a);
    if (enjCol.asigna(candC, ponCol, quitaCol)) { colO.needsUpdate = true; colD.needsUpdate = true; }
    if (amb.noche > 0.15) {
      tmp.length = 0; rJardin.cerca(cam.x, cam.z, R_LUC, tmp); rSelva.cerca(cam.x, cam.z, R_LUC, tmp);
      const candL = tmp.filter(a => dado(a.id, 29) < 0.75).sort(porDist);
      if (enjLuc.asigna(candL, ponLuc, quitaLuc)) { lucP.needsUpdate = true; lucS.needsUpdate = true; }
    }
    garzasCerca = garzas.filter(g => (g._d = (g.x - cam.x) ** 2 + (g.z - cam.z) ** 2) < 420 * 420).sort(porDist).slice(0, 8);
    // búhos: se quedan en su árbol hasta que el caminante se aleja
    for (let i = 0; i < buhos.length; i++) {
      const b = buhos[i];
      if (b.p && Math.hypot(b.p.x - cam.x, b.p.z - cam.z) < 170) continue;
      tmp.length = 0; rPercha.cerca(cam.x, cam.z, 110, tmp);
      const copas = tmp.filter(p => p.tipo === 'copa' && p._d > 30 * 30 && p !== buhos[1 - i].p);
      b.p = copas.length ? copas[Math.floor(R() * copas.length)] : null;
      if (b.p) { b.pos.set(b.p.x, b.p.y + 0.15, b.p.z); b.yaw = R() * TAU; } else b.pos.y = -999;
    }
    // cantores escondidos
    tmp.length = 0; rSelva.cerca(cam.x, cam.z, 170, tmp);
    const vistos = new Set();
    for (const p of tmp) {
      if (dado(p.id, 80) > 0.2) continue;
      vistos.add(p.id);
      if (!ocultos.has(p.id)) ocultos.set(p.id, { id: 'oc' + p.id, voz: OCULTOS[Math.floor(dado(p.id, 81) * OCULTOS.length)], pos: new THREE.Vector3(p.x, p.y + 5 + dado(p.id, 82) * 6, p.z), oculto: true });
    }
    for (const k of ocultos.keys()) if (!vistos.has(k)) ocultos.delete(k);
    listaOcultos = [...ocultos.values()];

    // Lista para la capa de sonido
    const L = [];
    for (const v of pajaritos.aves) if (v.estado !== 'nuevo') L.push(v);
    for (const v of gaviotasArena.aves) if (v.estado !== 'nuevo') L.push(v);
    for (const c of cruces) if (c.b.vuela) L.push(c.b);
    if (gaviotasAire.c.vuela) L.push(gaviotasAire.c);
    for (const e of colVivos.values()) L.push(e);
    for (const b of buhos) if (b.p) L.push(b);
    for (const o of listaOcultos) L.push(o);
    listaEmisores = L;
  }

  let espera = 0;
  const camAnt = new THREE.Vector3(1e9, 0, 0);
  console.info(`[fauna] hábitats: ${rJardin.n} de jardín, ${rSelva.n} de selva, ${rPlaya.n} de playa · ${rFlor.n} flores (${nFlores} de la vegetación) · ${rPercha.n} perchas · ${garzas.length} garzas`);

  return {
    /** Animales que cantan cerca del caminante: [{ id, voz, pos: Vector3 (viva), oculto? }]. */
    emisores: () => listaEmisores,
    especies: { mariposas: MARIPOSAS.map(m => m.nombre), pajaros: PAJAROS.map(p => p.voz) },
    cuenta: () => ({ mariposas: enjMar.porAncla.size, colibries: enjCol.porAncla.size, luciernagas: enjLuc.porAncla.size * POR, pajaritos: pv.pajarito.n, guacamayas: pv.guacamaya.n, loros: pv.loro.n, gaviotas: pv.gaviota.n, pelicanos: pv.pelicano.n, fragatas: pv.fragata.n, garzas: pv.garza.n, buhos: pv.buho.n }),
    /** Para pruebas y para quien quiera encuadrar un animal: dónde anda cada grupo. */
    donde: () => ({ guacamayas: cruces[0].b.pos, guacamayas2: cruces[1].b.pos, loros: cruces[2].b.pos, pelicanos: peli.activo ? peli.pos : null, fragatas: fragatas.c.pos, gaviotas: gaviotasAire.c.pos, pajaritos: pajaritos.aves.map(v => v.pos), gaviotasArena: gaviotasArena.aves.map(v => v.pos), garzas: garzasCerca, buhos: buhos.map(b => b.pos), flores: rFlor, mariposas: [...enjMar.porAncla.keys()], colibries: [...colVivos.values()].map(c => c.pos) }),
    /** Sólo para revisar de cerca: todas las mariposas posadas (1) o libres (0). */
    posa(k) { uPosa.value = k; },
    /** Fuerza una pasada de guacamayas/loros/pelícanos ya mismo (pruebas). */
    llama() { for (const c of cruces) { c.b.espera = 0; } peli.espera = 0; },
    actualiza(dt, t) {
      const cam = camara.position;
      uT.value = t;
      uAlto.value = mundo.renderer.domElement.height;
      const noche = amb.noche, dia = noche < 0.45;
      uAct.value = 1 - suave(0.25, 0.7, noche);
      uNoche.value = suave(0.2, 0.75, noche);
      mariposas.visible = colibries.visible = uAct.value > 0.01;
      luciernagas.visible = uNoche.value > 0.01;
      espera -= dt;
      if (espera <= 0 || camAnt.distanceToSquared(cam) > 400) { espera = 0.7; camAnt.copy(cam); reparte(cam, dia); }

      const kc = costaCerca(cam.x, cam.z), ck = costa[kc], dCosta = Math.abs(Math.hypot(cam.x, cam.z) - ck.rr);
      for (const p of Object.values(pv)) p.inicia();
      pajaritos.actualiza(dt, t, cam, dia);
      gaviotasArena.actualiza(dt, t, cam, dia);
      for (const c of cruces) c.actualiza(dt, t, cam, dia);
      pelicanos(dt, t, cam, dia, kc, dCosta);
      fragatas.actualiza(dt, t, cam, dia, kc, dCosta);
      gaviotasAire.actualiza(dt, t, cam, dia, kc, dCosta);
      for (const g of garzasCerca) pv.garza.pon(g.x, g.y, g.z, g.yaw + Math.sin(t * 0.21 + g.x) * 0.06, Math.sin(t * 0.33 + g.z) * 0.015, 0, g.k, 0, 0, 1, 0);
      if (noche > 0.5) for (const b of buhos) if (b.p) pv.buho.pon(b.pos.x, b.pos.y, b.pos.z, b.yaw + Math.sin(t * 0.15 + b.pos.x) * 0.5, 0, 0, 1.25, 0, 0, 1, 0);
      for (const p of Object.values(pv)) p.cierra();
    },
  };
}
