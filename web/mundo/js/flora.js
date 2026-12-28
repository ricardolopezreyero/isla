// RLR · Isla La Encantada — Ricardo López Reyero
// Flora hecha con código: cocotero, árbol tropical, platanera y arbustos en flor. Cada especie devuelve su
// versión «cerca» (hojas de verdad, se mecen con el viento) y «lejos» (silueta barata para ver la selva entera).
// Las texturas de hoja se pintan aquí mismo en un lienzo: no se descarga ni una imagen.
import * as THREE from 'three';

// ── Azar determinista ───────────────────────────────────────────────────────────────────────
export function azarDe(semilla) {
  let s = semilla >>> 0 || 1;
  return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// ── Constructor de mallas ───────────────────────────────────────────────────────────────────
class Malla {
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.v = []; this.i = []; }
  vert(x, y, z, nx, ny, nz, u, v, col = 1, viento = 0) {
    this.p.push(x, y, z); this.n.push(nx, ny, nz); this.u.push(u, v); if (col.length) this.c.push(col[0], col[1], col[2]); else this.c.push(col, col, col); this.v.push(viento);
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
}

/** Tubo que sigue una lista de puntos {x,y,z,r}. */
function tubo(M, pts, lados, vMetros = 1, uvFijo = null, tinte = null) {
  const filas = [];
  let largo = 0;
  for (let k = 0; k < pts.length; k++) {
    const p = pts[k];
    if (k) largo += Math.hypot(p.x - pts[k - 1].x, p.y - pts[k - 1].y, p.z - pts[k - 1].z);
    const fila = [];
    for (let s = 0; s <= lados; s++) {
      const a = s / lados * Math.PI * 2, cx = Math.cos(a), cz = Math.sin(a);
      fila.push(M.vert(p.x + cx * p.r, p.y, p.z + cz * p.r, cx, 0.15, cz, uvFijo ? uvFijo[0] : s / lados * 2, uvFijo ? uvFijo[1] : largo / vMetros, tinte || 0.75 + 0.25 * Math.min(1, k / 2), (p.w || 0)));
    }
    filas.push(fila);
  }
  for (let k = 0; k < filas.length - 1; k++) for (let s = 0; s < lados; s++) M.cuad(filas[k][s], filas[k + 1][s], filas[k + 1][s + 1], filas[k][s + 1]);
}

// ── Texturas pintadas ───────────────────────────────────────────────────────────────────────
function lienzo(w, h, f, { alfa = true } = {}) {
  const cv = document.createElement('canvas');
  cv.width = w; cv.height = h;
  const g = cv.getContext('2d');
  f(g, w, h);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  t.wrapS = t.wrapT = alfa ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping;
  return t;
}
const verde = (r, k = 1) => { const v = r(); return `rgb(${(28 + v * 50) * k | 0},${(78 + v * 70) * k | 0},${(18 + v * 28) * k | 0})`; };

function hojaForma(g, x, y, largo, ancho, ang, color, nervio = true) {
  g.save(); g.translate(x, y); g.rotate(ang);
  g.fillStyle = color;
  g.beginPath(); g.moveTo(0, 0);
  g.bezierCurveTo(largo * 0.3, -ancho, largo * 0.75, -ancho * 0.8, largo, 0);
  g.bezierCurveTo(largo * 0.75, ancho * 0.8, largo * 0.3, ancho, 0, 0);
  g.fill();
  if (nervio) { g.strokeStyle = 'rgba(190,215,120,0.35)'; g.lineWidth = Math.max(1, ancho * 0.08); g.beginPath(); g.moveTo(0, 0); g.lineTo(largo * 0.96, 0); g.stroke(); }
  g.restore();
}

const texFronda = () => lienzo(512, 160, (g, w, h) => {              // hoja de cocotero: raquis + folíolos
  const r = azarDe(11), cy = h / 2;
  for (let i = 0; i < 74; i++) {
    const t = i / 73, x = 0.09 * w + t * (w * 0.91 - 16);
    const l = (h * 0.50) * Math.pow(Math.sin(Math.PI * (0.10 + 0.86 * t)), 0.55) * (0.86 + r() * 0.2);
    for (const s of [-1, 1]) {
      const k = r();
      g.strokeStyle = `rgb(${50 + k * 46 | 0},${106 + k * 60 | 0},${24 + k * 26 | 0})`;
      g.lineWidth = 4.4 - t * 1.6;
      g.lineCap = 'round';
      g.beginPath(); g.moveTo(x, cy);
      g.quadraticCurveTo(x + l * 0.35, cy + s * l * 0.55, x + l * 0.62 + r() * 5, cy + s * l);
      g.stroke();
    }
  }
  g.strokeStyle = 'rgb(126,140,62)'; g.lineWidth = 5; g.beginPath(); g.moveTo(0.08 * w, cy); g.lineTo(w - 10, cy); g.stroke();
  g.fillStyle = 'rgb(150,132,108)'; g.fillRect(0, 0, 0.055 * w, h);          // franja opaca: tronco de la palmera lejana
});

const texFollaje = (flor) => lienzo(256, 256, (g, w) => {            // racimo de hojas anchas (con o sin flor: color CSS)
  const r = azarDe(flor ? 31 + flor.length : 23);
  for (let i = 0; i < 150; i++) {
    const a = r() * Math.PI * 2, d = Math.sqrt(r()) * w * 0.40, k = 0.55 + 0.45 * (i / 150);
    hojaForma(g, w / 2 + Math.cos(a) * d, w / 2 + Math.sin(a) * d, 30 + r() * 26, 9 + r() * 7, a + (r() - 0.5) * 1.6, verde(r, k));
  }
  if (flor) for (let i = 0; i < 90; i++) {
    const a = r() * Math.PI * 2, d = Math.sqrt(r()) * w * 0.42, x = w / 2 + Math.cos(a) * d, y = w / 2 + Math.sin(a) * d, rr = 4 + r() * 5;
    g.fillStyle = flor; g.beginPath(); g.arc(x, y, rr, 0, 7); g.fill();
    g.fillStyle = 'rgba(255,225,120,0.9)'; g.beginPath(); g.arc(x, y, rr * 0.28, 0, 7); g.fill();
  }
});

const texPlatano = () => lienzo(128, 512, (g, w, h) => {             // hoja de platanera
  const r = azarDe(41);
  g.fillStyle = 'rgb(58,128,36)';
  g.beginPath(); g.moveTo(w / 2, h - 4);
  g.bezierCurveTo(-10, h * 0.75, 0, h * 0.2, w / 2, 6);
  g.bezierCurveTo(w, h * 0.2, w + 10, h * 0.75, w / 2, h - 4); g.fill();
  for (let i = 0; i < 60; i++) { const y = 20 + r() * (h - 40); g.strokeStyle = `rgba(${r() < 0.5 ? '20,60,14' : '130,180,70'},0.35)`; g.lineWidth = 1.5; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(w / 2, y); g.lineTo(w / 2 + s * w * 0.48, y - 18); g.stroke(); } }
  g.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < 9; i++) { const y = 40 + r() * (h - 90), s = r() < 0.5 ? -1 : 1; g.beginPath(); g.moveTo(w / 2 + s * w * 0.5, y - 22); g.lineTo(w / 2 + s * w * 0.18, y); g.lineTo(w / 2 + s * w * 0.5, y - 14); g.fill(); }
  g.globalCompositeOperation = 'source-over';
  g.strokeStyle = 'rgb(160,196,96)'; g.lineWidth = 4; g.beginPath(); g.moveTo(w / 2, h); g.lineTo(w / 2, 10); g.stroke();
});

const texCopa = () => lienzo(256, 256, (g, w) => {                   // copa vista de lejos (opaca)
  const r = azarDe(57);
  g.fillStyle = 'rgb(34,74,22)'; g.fillRect(0, 0, w, w);
  for (let i = 0; i < 420; i++) { const k = 0.6 + r() * 0.6; hojaForma(g, r() * w, r() * w, 16 + r() * 18, 6 + r() * 5, r() * 7, verde(r, k), false); }
}, { alfa: false });

const texCorteza = (anillos) => lienzo(128, 256, (g, w, h) => {
  const r = azarDe(anillos ? 71 : 73);
  g.fillStyle = anillos ? 'rgb(150,132,108)' : 'rgb(96,74,54)'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 500; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '40,30,20' : '200,180,150'},${0.04 + r() * (anillos ? 0.05 : 0.1)})`; g.fillRect(r() * w, r() * h, 2 + r() * 3, 10 + r() * 50); }
  if (anillos) for (let y = 0; y < h; y += 13) { g.strokeStyle = `rgba(70,54,40,${0.22 + r() * 0.2})`; g.lineWidth = 1.5 + r() * 1.5; g.beginPath(); const y0 = y + r() * 6; g.moveTo(0, y0); g.bezierCurveTo(w * 0.3, y0 + r() * 6 - 3, w * 0.7, y0 + r() * 6 - 3, w, y0); g.stroke(); }
}, { alfa: false });

// ── Materiales (con viento) ─────────────────────────────────────────────────────────────────
export const uViento = { value: 0 };
function conViento(m, fuerza = 1) {
  m.onBeforeCompile = sh => {
    sh.uniforms.uT = uViento;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float viento;\nuniform float uT;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        #ifdef USE_INSTANCING
          vec3 ip = instanceMatrix[3].xyz;
        #else
          vec3 ip = vec3(0.0);
        #endif
        float fase = ip.x * 0.11 + ip.z * 0.13;
        float w1 = sin(uT * 1.1 + fase + position.y * 0.15), w2 = sin(uT * 2.7 + fase * 1.7 + position.x * 0.8 + position.z * 0.6);
        transformed.x += viento * (w1 * 0.16 + w2 * 0.045) * ${fuerza.toFixed(2)};
        transformed.z += viento * (w1 * 0.09 - w2 * 0.04) * ${fuerza.toFixed(2)};
        transformed.y += viento * w2 * 0.03 * ${fuerza.toFixed(2)};`);
  };
  m.customProgramCacheKey = () => 'viento' + fuerza;
  return m;
}
const hojaMat = (map, extra = {}) => conViento(new THREE.MeshStandardMaterial({ map, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.7, vertexColors: true, ...extra }));

let M = null;
function materiales() {
  if (M) return M;
  M = {
    fronda: hojaMat(texFronda()),
    follaje: hojaMat(texFollaje(false)),
    flores: ['#e0248a', '#f6f1e6', '#ff6a2a', '#d81e2c', '#ffc23a'].map(c => hojaMat(texFollaje(c))),
    platano: hojaMat(texPlatano()),
    tronco: conViento(new THREE.MeshStandardMaterial({ map: texCorteza(true), roughness: 0.95, vertexColors: true }), 1),
    corteza: new THREE.MeshStandardMaterial({ map: texCorteza(false), roughness: 0.95, vertexColors: true }),
    copa: new THREE.MeshStandardMaterial({ map: texCopa(), roughness: 0.85, vertexColors: true }),
    frondaLejos: new THREE.MeshStandardMaterial({ map: texFronda(), alphaTest: 0.35, side: THREE.DoubleSide, roughness: 0.75, vertexColors: true }),
  };
  M.tronco.map.repeat.set(1, 1); M.corteza.map.repeat.set(1, 0.5);
  return M;
}

// ── Especies ────────────────────────────────────────────────────────────────────────────────
function fronda(Mh, ox, oy, oz, rumbo, elev0, largo, ancho, segs, r, dosAlas = true, caida = 1.5) {
  const cr = Math.cos(rumbo), sr = Math.sin(rumbo);
  let x = 0, y = 0, e = elev0;
  const filas = [];
  for (let k = 0; k <= segs; k++) {
    const s = k / segs;
    const w = ancho * Math.pow(Math.sin(Math.PI * (0.06 + 0.90 * s)), 0.6);
    const cae = dosAlas ? w * 0.45 : 0;
    const col = 0.72 + 0.28 * s;
    // normal: hacia arriba de la hoja, abierta hacia afuera
    const nx = -Math.sin(e) * 0.6, ny = Math.cos(e) * 0.8 + 0.3;
    const px = ox + cr * x, pz = oz + sr * x, py = oy + y;
    const lx = -sr, lz = cr;                                           // lateral
    const viento = s * s * 1.6;
    const us = 0.085 + 0.915 * s;
    const c = Mh.vert(px, py, pz, cr * nx, ny, sr * nx, us, 0.5, col, viento);
    const a = Mh.vert(px + lx * w, py - cae, pz + lz * w, cr * nx + lx * 0.5, ny, sr * nx + lz * 0.5, us, 0.0, col * 0.92, viento);
    const b = Mh.vert(px - lx * w, py - cae, pz - lz * w, cr * nx - lx * 0.5, ny, sr * nx - lz * 0.5, us, 1.0, col * 0.92, viento);
    filas.push([a, c, b]);
    const paso = largo / segs;
    x += Math.cos(e) * paso; y += Math.sin(e) * paso;
    e -= (caida / segs) * (0.5 + s * 1.3) * (0.85 + r() * 0.3);
  }
  for (let k = 0; k < segs; k++) { Mh.cuad(filas[k][0], filas[k + 1][0], filas[k + 1][1], filas[k][1]); Mh.cuad(filas[k][1], filas[k + 1][1], filas[k + 1][2], filas[k][2]); }
}

function cocotero(semilla) {
  const r = azarDe(semilla), mat = materiales();
  const T = new Malla(), H = new Malla(), alto = 8.5 + r() * 2.5, inclina = (r() - 0.3) * 2.6, giro = r() * 6.28;
  const pts = [];
  for (let k = 0; k <= 8; k++) {
    const t = k / 8, d = inclina * t * t;
    pts.push({ x: Math.cos(giro) * d, y: alto * t, z: Math.sin(giro) * d, r: 0.14 + 0.13 * Math.pow(1 - t, 2.2) + (k === 0 ? 0.10 : 0), w: t * t * 0.55 });
  }
  tubo(T, pts, 7, 1.2);
  const c = pts[8];
  const n = 17;
  for (let i = 0; i < n; i++) {
    const t = i / (n - 1);
    fronda(H, c.x, c.y + 0.1, c.z, i * 2.39996 + r() * 0.4, THREE.MathUtils.lerp(1.25, -0.35, t) + (r() - 0.5) * 0.25, 3.6 + r() * 1.1, 0.62, 6, r, true, 1.35 + t * 0.5);
  }
  for (let i = 0; i < 4; i++) {                                         // cocos
    const a = i * 1.7 + r(), b = new THREE.IcosahedronGeometry(0.16, 0).translate(c.x + Math.cos(a) * 0.3, c.y - 0.22, c.z + Math.sin(a) * 0.3);
    const p = b.getAttribute('position'), base = T.p.length / 3;
    for (let k = 0; k < p.count; k++) T.vert(p.getX(k), p.getY(k), p.getZ(k), 0, 1, 0, 0.5, 0.5, 0.45, 0.5);
    for (let k = 0; k < p.count; k += 3) T.tri(base + k, base + k + 1, base + k + 2);
  }
  // Lejos: tronco de 4 lados y 8 frondas simples
  const HL = new Malla();
  tubo(HL, [pts[0], pts[4], pts[8]], 3, 1.2, [0.02, 0.5], 0.8);
  for (let i = 0; i < 7; i++) fronda(HL, c.x, c.y + 0.1, c.z, i * 0.9 + r() * 0.3, 0.9 - (i % 3) * 0.55, 4.0, 0.8, 2, r, false, 1.5);
  return {
    cerca: [{ geo: T.geo(), mat: mat.tronco }, { geo: H.geo(), mat: mat.fronda }],
    lejos: [{ geo: HL.geo(), mat: mat.frondaLejos }],
    radio: 0.3,
  };
}

function tarjetas(Mh, r, n, cx, cy, cz, rx, ry, rz, tam, vientoK = 1) {
  for (let i = 0; i < n; i++) {
    // punto sobre el elipsoide (más arriba que abajo)
    const u = r() * 2 - 1, a = r() * Math.PI * 2, uy = 0.15 + 0.85 * Math.abs(u) * (u < -0.3 ? -0.35 : 1), q = Math.sqrt(Math.max(0, 1 - uy * uy));
    const dx = Math.cos(a) * q, dz = Math.sin(a) * q, dy = uy;
    const k = 0.72 + r() * 0.28;
    const px = cx + dx * rx * k, py = cy + dy * ry * k, pz = cz + dz * rz * k;
    // base de la tarjeta: perpendicular a una dirección entre «afuera» y un giro al azar
    const ex = dx + (r() - 0.5) * 1.2, ey = dy + (r() - 0.5) * 1.2, ez = dz + (r() - 0.5) * 1.2, el = Math.hypot(ex, ey, ez) || 1;
    const N = new THREE.Vector3(ex / el, ey / el, ez / el), U = new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).cross(N).normalize(), V = new THREE.Vector3().crossVectors(N, U);
    const s = tam * (0.75 + r() * 0.5), col = 0.50 + 0.5 * Math.max(0, dy) * k + r() * 0.08, w = vientoK * (0.25 + 0.35 * Math.max(0, dy));
    const nn = new THREE.Vector3(dx, dy + 0.55, dz).normalize();
    const v = [[-1, -1, 0, 0], [1, -1, 1, 0], [1, 1, 1, 1], [-1, 1, 0, 1]].map(([a1, b1, tu, tv]) =>
      Mh.vert(px + (U.x * a1 + V.x * b1) * s, py + (U.y * a1 + V.y * b1) * s, pz + (U.z * a1 + V.z * b1) * s, nn.x, nn.y, nn.z, tu, tv, col, w));
    Mh.cuad(v[0], v[1], v[2], v[3]);
  }
}

function copaLejos(r, cx, cy, cz, rx, ry, rz, detalle = 1) {
  const g = new THREE.IcosahedronGeometry(1, detalle), p = g.getAttribute('position'), Mm = new Malla();
  const cacheo = new Map();
  for (let k = 0; k < p.count; k++) {
    let x = p.getX(k), y = p.getY(k), z = p.getZ(k);
    const clave = `${x.toFixed(3)},${y.toFixed(3)},${z.toFixed(3)}`;
    if (!cacheo.has(clave)) cacheo.set(clave, 0.78 + r() * 0.36);
    const d = cacheo.get(clave);
    const yy = y < 0 ? y * 0.45 : y;
    Mm.vert(cx + x * rx * d, cy + yy * ry * d, cz + z * rz * d, x, y * 0.8 + 0.35, z, (x * 0.5 + 0.5) * 1.5 + z * 0.3, (y * 0.5 + 0.5) * 1.2 + z * 0.4, 0.42 + 0.58 * Math.max(0, y * 0.5 + 0.5), 0);
  }
  for (let k = 0; k < p.count; k += 3) Mm.tri(k, k + 1, k + 2);
  return Mm;
}

function arbol(semilla) {
  const r = azarDe(semilla), mat = materiales();
  const T = new Malla(), H = new Malla();
  const alto = 4.2 + r() * 2.4, rc = 3.6 + r() * 1.6, hy = 2.4 + r() * 1.0;
  tubo(T, [{ x: 0, y: 0, z: 0, r: 0.42 }, { x: 0.05, y: 0.6, z: 0, r: 0.27 }, { x: 0.15, y: alto * 0.6, z: 0.1, r: 0.22 }, { x: 0.2, y: alto, z: 0.1, r: 0.15 }], 6, 2);
  const ramas = 5;
  for (let i = 0; i < ramas; i++) {
    const a = i / ramas * 6.28 + r(), l = rc * (0.55 + r() * 0.3);
    tubo(T, [{ x: 0.15, y: alto * (0.55 + r() * 0.3), z: 0.1, r: 0.12 }, { x: Math.cos(a) * l * 0.55, y: alto + hy * 0.2, z: Math.sin(a) * l * 0.55, r: 0.08 }, { x: Math.cos(a) * l, y: alto + hy * (0.3 + r() * 0.4), z: Math.sin(a) * l, r: 0.03 }], 4, 2);
  }
  tarjetas(H, r, 34, 0.2, alto + hy * 0.35, 0.1, rc, hy, rc, 1.55);
  const L = copaLejos(r, 0.2, alto + hy * 0.3, 0.1, rc * 1.05, hy * 1.1, rc * 1.05, 0);
  tubo(L, [{ x: 0, y: 0, z: 0, r: 0.36 }, { x: 0.2, y: alto, z: 0.1, r: 0.2 }], 3, 2, [0.5, 0.5], [0.42, 0.24, 0.16]);
  return {
    cerca: [{ geo: T.geo(), mat: mat.corteza }, { geo: H.geo(), mat: mat.follaje }, { geo: copaLejos(azarDe(semilla + 5), 0.2, alto + hy * 0.28, 0.1, rc * 0.72, hy * 0.7, rc * 0.72).geo(), mat: mat.copa }],
    lejos: [{ geo: L.geo(), mat: mat.copa }],
    radio: 0.4,
  };
}

function platanera(semilla) {
  const r = azarDe(semilla), mat = materiales(), H = new Malla(), T = new Malla();
  tubo(T, [{ x: 0, y: 0, z: 0, r: 0.16 }, { x: 0, y: 1.6, z: 0, r: 0.10 }], 5, 1);
  for (let i = 0; i < 9; i++) {
    const rumbo = i * 2.4 + r(), cr = Math.cos(rumbo), sr = Math.sin(rumbo), largo = 2.0 + r() * 1.0, ancho = 0.42;
    let x = 0.05, y = 1.2 + r() * 0.5, e = 1.25 - (i / 9) * 0.9;
    let ant = null;
    for (let k = 0; k <= 4; k++) {
      const s = k / 4, lx = -sr, lz = cr, px = cr * x, pz = sr * x;
      const a = H.vert(px + lx * ancho, y, pz + lz * ancho, 0, 1, 0, 0, 1 - s, 0.7 + 0.3 * s, s * s);
      const b = H.vert(px - lx * ancho, y, pz - lz * ancho, 0, 1, 0, 1, 1 - s, 0.7 + 0.3 * s, s * s);
      if (ant) H.cuad(ant[0], a, b, ant[1]);
      ant = [a, b];
      x += Math.cos(e) * largo / 4; y += Math.sin(e) * largo / 4; e -= 0.42 + r() * 0.15;
    }
  }
  return { cerca: [{ geo: T.geo(), mat: mat.corteza }, { geo: H.geo(), mat: mat.platano }], lejos: [], radio: 0 };
}

function arbusto(semilla, flor = -1) {
  const r = azarDe(semilla), mat = materiales(), H = new Malla();
  tarjetas(H, r, 11, 0, 0.45, 0, 0.75, 0.65, 0.75, 0.62, 0.5);
  return { cerca: [{ geo: H.geo(), mat: flor >= 0 ? mat.flores[flor] : mat.follaje }], lejos: [], radio: 0 };
}

/** Catálogo de especies. `variantes` formas distintas por especie para que no se vean clonadas. */
export function especies() {
  return {
    cocotero: [cocotero(101), cocotero(102), cocotero(103)],
    arbol: [arbol(201), arbol(202), arbol(203)],
    platanera: [platanera(301), platanera(302)],
    arbusto: [arbusto(401), arbusto(402)],
    flor: [0, 1, 2, 3, 4].map(k => arbusto(501 + k, k)),
  };
}
