// RLR · Isla La Encantada — Ricardo López Reyero
// Todo lo que nada. Los peces de especies.js comparten UNA malla que toma la silueta de cada especie de una tablita en la tarjeta
// gráfica: por eso cincuenta especies se dibujan en dos pasadas (la fina de cerca, la sencilla de lejos). Las rayas son otra malla,
// las tortugas otra y los lobos marinos otra. El nado, la ruta, el susto y el sueño se calculan en la tarjeta: aquí sólo se reparten
// los bancos que están cerca y a la vista.
//   creaPeces(mundo, ajuste) → { pon(bancos, camara), total, grupo, laminas }
//   un banco = { esp, modo, x, y, z, n, radio, alto, vel, … }   (modos explicados en especies.js)
import * as THREE from 'three';
import { AGUA, GLSL_AGUA } from './mar.js';
import { sorteo } from '../nucleo/sorteo.js';
import { PECES, PLANOS, TORTUGAS, MAMIFEROS } from './especies.js';
import { COLS, FILS, GRANDES, perfil, encuadre, laminaPeces, laminaGrandes } from './dibujo_peces.js';

const TAU = Math.PI * 2, _RLR = 'Ricardo López Reyero', NP = 16;
const FAMILIA = {}; Object.keys(PECES).forEach((k, i) => { FAMILIA[k] = { tipo: 'pez', i, e: PECES[k] }; });
GRANDES.forEach((k, i) => { const e = PLANOS[k] || TORTUGAS[k] || MAMIFEROS[k]; FAMILIA[k] = { tipo: PLANOS[k] ? 'plano' : TORTUGAS[k] ? 'tortuga' : 'lobo', i, e }; });
export const especie = id => FAMILIA[id]?.e;

// ── Las tablitas ────────────────────────────────────────────────────────────────────────────────────────────
function tabla(ancho, filas, llena) {
  const d = new Float32Array(ancho * filas.length * 4); filas.forEach((e, f) => llena(e, (c, ...v) => d.set(v, (f * ancho + c) * 4)));
  const t = new THREE.DataTexture(d, ancho, filas.length, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t;
}
const tablaPeces = () => tabla(NP + 3, Object.values(PECES), (e, pon) => {
  for (let k = 0; k < NP; k++) { const q = perfil(e, k / (NP - 1)); pon(k, q.x, q.sup, q.inf, 0); }
  const { U, oy } = encuadre(e), p = e.pect || [0, 0];
  pon(NP, U, oy, e.grueso, e.plata); pon(NP + 1, e.nado[0], e.nado[1], e.nado[2], e.timido); pon(NP + 2, p[0] / 100, p[1], e.vida.reduce((a, v) => v.noche || a, 0), 0);
});
/** Dónde empieza y acaba el disco de cada raya, medido en su propio dibujo: ahí va el lomo abultado; la cola y las orillas, delgadas. */
function discos(lamina) {
  const cv = lamina.image, L = cv.width / 4, H = cv.height / 4, g = cv.getContext('2d');
  return GRANDES.map((k, c) => {
    if (!PLANOS[k]) return [0, 1, 1]; const d = g.getImageData((c % 4) * L, Math.floor(c / 4) * H, L, H).data; let a = L, b = 0, ancho = 0;
    for (let x = 0; x < L; x += 4) { let n = 0; for (let y = 0; y < H; y += 4) if (d[(y * L + x) * 4 + 3] > 120) n++; n /= H / 4; if (n > 0.24) { a = Math.min(a, x); b = x; ancho = Math.max(ancho, n); } }
    return [(a + b) / L - 1, Math.max(0.1, (b - a) / L), ancho];
  });
}
const tablaGrandes = disco => tabla(4, GRANDES.map(k => FAMILIA[k].e), (e, pon) => {
  const c = new THREE.Color(e.color?.[2] || '#dddddd');
  pon(3, ...disco[GRANDES.findIndex(k => FAMILIA[k].e === e)], 0); pon(0, e.largo || 1, e.ancho || 1, e.alto || 0.1, e.aleteo || 2); pon(1, e.vuela ?? 0, e.onda ?? 0, e.timido || 1, e.colea || 0); pon(2, c.r, c.g, c.b, e.fino || 0);
});

// ── Mallas ──────────────────────────────────────────────────────────────────────────────────────────────────
/** El pez que se vuelve cualquiera. «gen» = (0 cuerpo: corte, coseno, seno) · (1 aletas de en medio: x, y) · (2 aleta del pecho: largo, cuerda, lado) */
function mallaPez(cortes, lados, tiras, pecho = true) {
  const v = [], idx = [], p = (...a) => { v.push(...a); return v.length / 4 - 1; }, cuad = (a, b, c, d) => idx.push(a, b, c, a, c, d);
  const an = cortes.map(t => Array.from({ length: lados + 1 }, (_, k) => p(0, t, Math.cos(k / lados * TAU), Math.sin(k / lados * TAU))));
  for (let i = 0; i < an.length - 1; i++) for (let k = 0; k < lados; k++) cuad(an[i][k], an[i][k + 1], an[i + 1][k + 1], an[i + 1][k]);
  const col = []; for (let i = 0; i <= tiras; i++) { const x = -0.985 + 1.797 * i / tiras; col.push([p(1, x, -0.985, 0), p(1, x, 0.985, 0)]); }
  for (let i = 0; i < tiras; i++) cuad(col[i][0], col[i + 1][0], col[i + 1][1], col[i][1]);
  const a = p(1, 0.812, -0.63, 0), b = p(1, 0.985, -0.63, 0), c = p(1, 0.985, 0.985, 0), d = p(1, 0.812, 0.985, 0); cuad(a, b, c, d);      // la punta del hocico, sin la esquina
  if (pecho) for (const s of [-1, 1]) cuad(p(2, 0, 0, s), p(2, 1, 0, s), p(2, 1, 1, s), p(2, 0, 1, s));
  return instanciada({ gen: [v, 4] }, idx);
}
/** La raya: dos sábanas (lomo y vientre) cuyo contorno recorta el dibujo. «gen» = (a lo largo −1…1, a lo ancho −1…1, cara) */
function mallaPlano(nx = 10, nz = 12) {
  const v = [], idx = [];
  for (const cara of [1, -1]) { const b = v.length / 4; for (let i = 0; i <= nx; i++) for (let j = 0; j <= nz; j++) v.push(-1 + 2 * i / nx, -1 + 2 * j / nz, cara, 0);
    for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) { const a = b + i * (nz + 1) + j, c = a + nz + 1; cara > 0 ? idx.push(a, a + 1, c + 1, a, c + 1, c) : idx.push(a, c + 1, a + 1, a, c, c + 1); } }
  return instanciada({ gen: [v, 4] }, idx);
}
function instanciada(at, idx) {
  const g = new THREE.InstancedBufferGeometry(); for (const k in at) g.setAttribute(k, new THREE.Float32BufferAttribute(...at[k]));
  if (!at.position) g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(at.gen[0].length / 4 * 3), 3));
  g.setIndex(idx); g.instanceCount = 0; return g;
}
// Animales con malla propia. «anim» = (ondeo de lado, aleteo hacia arriba en metros, desfase)
class Bicho {
  constructor() { this.p = []; this.n = []; this.u = []; this.a = []; this.i = []; }
  /** cu, cv: posición dentro del dibujo (0…1, v hacia arriba). */
  v(x, y, z, nx, ny, nz, cu, cv, a0 = 0, a1 = 0, a2 = 0) { this.p.push(x, y, z); const l = Math.hypot(nx, ny, nz) || 1; this.n.push(nx / l, ny / l, nz / l); this.u.push(cu, cv); this.a.push(a0, a1, a2); return this.p.length / 3 - 1; }
  cuad(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  tri(a, b, c) { this.i.push(a, b, c); }
  geo() { return instanciada({ position: [this.p, 3], normal: [this.n, 3], uv: [this.u, 2], anim: [this.a, 3] }, this.i); }
}
function geoTortuga() {
  const B = new Bicho(), AN = 6, SEG = 18, filas = [];
  for (let i = 0; i <= AN; i++) { const phi = i / AN * Math.PI / 2, fila = []; for (let j = 0; j <= SEG; j++) {
    const th = (j % SEG) / SEG * TAU, dx = Math.sin(phi) * Math.cos(th), dy = Math.cos(phi), dz = Math.sin(phi) * Math.sin(th), q = 1 - 0.55 * Math.pow(Math.max(0, -dx), 2.2);      // más angosto atrás
    fila.push(B.v(dx * 0.44, 0.015 + dy * 0.155 + (Math.abs(dz) < 0.05 ? 0.008 : 0), dz * 0.36 * q, dx / 0.44, dy / 0.155, dz / 0.36, 0.25 + dx * 0.235, 0.5 + dz * 0.47)); } filas.push(fila); }
  for (let i = 0; i < AN; i++) for (let j = 0; j < SEG; j++) B.cuad(filas[i][j], filas[i][j + 1], filas[i + 1][j + 1], filas[i + 1][j]);
  const c = B.v(0, -0.045, 0, 0, -1, 0, 0.75, 0.25);                                     // vientre
  for (let j = 0; j < SEG; j++) { const P = k => B.v(B.p[k * 3] * 0.985, -0.002, B.p[k * 3 + 2] * 0.985, 0, -1, 0, 0.75 + B.p[k * 3] * 0.5, 0.25 + B.p[k * 3 + 2] * 0.6); B.tri(c, P(filas[AN][j]), P(filas[AN][j + 1])); }
  const cab = [];                                                                       // cuello, cabeza y pico
  for (const [x, y, q, k] of [[0.38, 0.03, 0.075, 0.8], [0.46, 0.045, 0.066, 0.85], [0.54, 0.06, 0.082, 0.9], [0.61, 0.062, 0.075, 0.95], [0.67, 0.05, 0.045, 0.9], [0.70, 0.038, 0.012, 1]]) { const fila = []; for (let j = 0; j <= 9; j++) { const th = (j % 9) / 9 * TAU; fila.push(B.v(x, y + Math.cos(th) * q * k, Math.sin(th) * q, 0.15, Math.cos(th), Math.sin(th), 0.56 + (x - 0.38) * 1.2, 0.58 + Math.cos(th) * 0.03 + j / 9 * 0.34)); } cab.push(fila); }
  for (let i = 0; i < cab.length - 1; i++) for (let j = 0; j < 9; j++) B.cuad(cab[i][j], cab[i][j + 1], cab[i + 1][j + 1], cab[i + 1][j]);
  for (const s of [-1, 1]) {
    const del = [[0.27, 0.02, 0.25, 0.19], [0.245, 0.024, 0.40, 0.19], [0.18, 0.024, 0.56, 0.155], [0.06, 0.02, 0.71, 0.11], [-0.09, 0.014, 0.83, 0.03]], bo = [];      // las de adelante reman: el aleteo crece hacia la punta
    del.forEach(([x, y, z, cuerda], k) => { const t = k / 4, w = Math.pow(t, 1.3) * 0.36; bo.push([B.v(x + cuerda / 2, y, z * s, 0, 1, 0, 0.55 + t * 0.42, 0.97, 0, w, t * 1.4), B.v(x, y + 0.016 * (1 - t), z * s, 0, 1, 0, 0.55 + t * 0.42, 0.80, 0, w, t * 1.4 + 0.15), B.v(x - cuerda / 2, y, z * s, 0, 1, 0, 0.55 + t * 0.42, 0.62, 0, w, t * 1.4 + 0.35)]); });
    for (let k = 0; k < 4; k++) for (const j of [0, 1]) B.cuad(bo[k][j], bo[k + 1][j], bo[k + 1][j + 1], bo[k][j + 1]);
    const a = B.v(-0.30, 0.015, 0.20 * s, 0, 1, 0, 0.6, 0.92), b = B.v(-0.41, 0.015, 0.10 * s, 0, 1, 0, 0.72, 0.92), d = B.v(-0.62, 0.01, 0.24 * s, 0, 1, 0, 0.72, 0.64, 0, 0.06, 2.0), e = B.v(-0.55, 0.01, 0.36 * s, 0, 1, 0, 0.6, 0.64, 0, 0.06, 2.0);
    B.cuad(a, b, d, e);
  }
  return B.geo();
}
/** Cuerpo de huso por estaciones [x, radio, y, ancho] y sus aletas: delfín y lobo marino. */
function geoHuso(est, aletas, ondeo, NR = 10) {
  const B = new Bicho(), filas = [], x0 = est[0][0], x1 = est.at(-1)[0];
  for (const [x, q, cy, w = 0.92] of est) { const fila = []; for (let k = 0; k <= NR; k++) { const a = k / NR * TAU, ca = Math.cos(a), sa = Math.sin(a); fila.push(B.v(x, cy + ca * q, sa * q * w, 0, ca, sa, 0.02 + 0.96 * (x - x1) / (x0 - x1), 0.5 + ca * 0.47, 0, ondeo(x), -x * 1.5)); } filas.push(fila); }
  for (let i = 0; i < est.length - 1; i++) for (let k = 0; k < NR; k++) B.cuad(filas[i][k], filas[i][k + 1], filas[i + 1][k + 1], filas[i + 1][k]);
  for (const [pts, cvv, rema = 0] of aletas) { const v = pts.map(([x, y, z], k) => B.v(x, y, z, 0, y > 0.2 ? 0 : 1, y > 0.2 ? 1 : 0, 0.5, cvv, 0, ondeo(x) + (k > 1 ? rema : 0), -x * 1.5)); B.tri(v[0], v[1], v[2]); if (v[3] !== undefined) B.tri(v[0], v[2], v[3]); }
  return B.geo();
}
export function geoDelfin() {
  const al = [[[[0.10, 0.26, 0], [-0.30, 0.255, 0], [-0.36, 0.56, 0], [-0.22, 0.50, 0]], 0.93]];
  for (const s of [-1, 1]) al.push([[[0.58, -0.16, 0.19 * s], [0.36, -0.19, 0.21 * s], [0.20, -0.36, 0.54 * s]], 0.75], [[[-1.14, 0.02, 0], [-1.46, 0.02, 0.37 * s], [-1.50, 0.02, 0.26 * s], [-1.34, 0.02, 0]], 0.85]);
  return geoHuso([[1.30, 0.015, -0.03], [1.14, 0.05, -0.03], [0.98, 0.07, -0.02], [0.86, 0.17, 0.02], [0.60, 0.25, 0.01], [0.20, 0.285, 0], [-0.20, 0.265, 0], [-0.60, 0.185, 0.01], [-0.95, 0.095, 0.02], [-1.22, 0.045, 0.02]], al, x => Math.pow(Math.min(1, Math.max(0, (0.15 - x) / 1.5)), 2) * 0.40);
}
function geoLobo() {
  const al = [];
  for (const s of [-1, 1]) al.push([[[0.36, -0.12, 0.13 * s], [0.10, -0.13, 0.15 * s], [-0.10, -0.30, 0.52 * s], [0.12, -0.24, 0.44 * s]], 0.12, 0.10], [[[-0.74, 0.0, 0.03 * s], [-0.78, 0.0, 0.0], [-1.08, -0.02, 0.10 * s], [-1.02, 0.0, 0.17 * s]], 0.12]);
  for (const s of [-1, 1]) al.push([[[0.80, 0.115, 0.075 * s], [0.76, 0.115, 0.08 * s], [0.74, 0.085, 0.11 * s]], 0.3]);      // orejitas: por eso es lobo y no foca
  return geoHuso([[1.02, 0.012, 0.02, 1], [0.98, 0.045, 0.025, 1], [0.92, 0.06, 0.035, 1], [0.84, 0.09, 0.055, 0.95], [0.74, 0.10, 0.05, 0.95], [0.60, 0.115, 0.02, 0.95], [0.40, 0.18, -0.01, 1], [0.14, 0.225, -0.02, 1], [-0.14, 0.215, -0.02, 1], [-0.42, 0.155, -0.01, 1], [-0.66, 0.085, 0, 1], [-0.82, 0.03, 0, 1.4]], al, x => Math.pow(Math.min(1, Math.max(0, (0.2 - x) / 1.2)), 2) * 0.22);
}

// ── Material ────────────────────────────────────────────────────────────────────────────────────────────────
const RUTA = /* glsl */`
  sem = aLocal.w; escala = aVar.x; float tipo = aVar.y, R = aRuta.x;
  vec3 local = aLocal.xyz * (abs(noche) < 0.5 ? 1.0 : noche > 0.0 ? mix(0.55, 1.7, uNocheA) : mix(1.0, 0.45, uNocheA));      // de noche unos salen y otros se recogen a dormir
  if (tipo < 0.5) {                               // da su ronda: una elipse alrededor del ancla
    float ang = aRuta.y + aRuta.z * uT, ca = cos(ang), sa = sin(ang), sub = ang * 2.0 + sem * 6.283;
    o = aAncla + vec3(ca * R, sin(sub) * aVar.z, sa * R * aRuta.w);
    tang = normalize(vec3(-sa * R, cos(sub) * 2.0 * aVar.z, ca * R * aRuta.w)) * sign(aRuta.z);
  } else {                                        // en su sitio, de cara a la corriente
    float rb = aRuta.y + (tipo > 2.5 ? 0.0 : (fract(sem * 13.7) - 0.5) * 1.3 + sin(uT * 0.33 + sem * 20.0) * 0.45);
    tang = vec3(cos(rb), 0.0, sin(rb)); o = aAncla;
  }
  lado = normalize(cross(vec3(0.0, 1.0, 0.0), tang)); arr = cross(tang, lado);
  o += lado * local.x + vec3(0.0, local.y, 0.0) + tang * local.z + vec3(sin(uT * 0.70 + sem * 31.0), sin(uT * 0.53 + sem * 17.0) * 0.6, cos(uT * 0.61 + sem * 23.0)) * aVar.w;
  // El nadador: el banco se abre a su paso; los tímidos se meten en su coral; el que cuida su casa sale a encararlo
  vec3 dn = o - uNadador; float dl = length(dn) + 1e-4, alcance = abs(timido) * (tipo > 3.5 ? 0.7 : 1.0); susto = 1.0 - smoothstep(0.0, alcance, dl);
  if (tipo > 2.5) { dn.y = max(dn.y, 0.0); }
  if (tipo < 2.5 || tipo > 3.5) { if (tipo < 4.5) o += dn / dl * (timido < 0.0 ? -susto * (1.0 - susto) * 1.6 : susto * susto * alcance * 0.75); }
  if (tipo > 1.5 && tipo < 2.5) o.y -= local.y * 0.85 * (1.0 - smoothstep(0.9, 3.2, dl));
  o.y = min(o.y, -0.16 - 0.12 * min(escala, 2.0));
`;
/** cual: PEZ (la malla que cambia de forma) · PLANO (rayas) · PROPIA (tortugas y lobos) · MATRIZ (delfines: la posición viene de fuera). */
export function materialNada(cual, lamina, datos) {
  return new THREE.ShaderMaterial({
    uniforms: { tLam: { value: lamina }, tDat: { value: datos }, uVer: { value: 62 }, ...AGUA, ...THREE.UniformsLib.fog },
    defines: { [cual]: 1 }, fog: true, side: THREE.DoubleSide,
    vertexShader: /* glsl */`
      precision highp float; precision highp sampler2D;
      attribute float aEsp;
      #ifndef MATRIZ
        attribute vec3 aAncla; attribute vec4 aRuta, aLocal, aVar;
      #endif
      #if defined(PEZ) || defined(PLANO)
        attribute vec4 gen;
      #else
        attribute vec3 anim;
      #endif
      uniform sampler2D tDat; uniform float uT, uVer, uNocheA; uniform vec3 uNadador;
      varying vec3 vW, vN; varying vec4 vUvP; varying float vPanza; varying vec3 vPan;
      #include <fog_pars_vertex>
      vec4 dato(int c){ return texelFetch(tDat, ivec2(c, int(aEsp + 0.5)), 0); }
      vec2 cuadro(vec2 q, vec2 n){ float c = mod(aEsp, n.x), f = floor(aEsp / n.x + 0.001); return vec2((c + q.x) / n.x, 1.0 - (f + 1.0 - q.y) / n.y); }      // q: 0…1 dentro de su cuadro
      void main(){
        vec3 o, tang, lado, arr, p, n; float escala, sem, susto = 0.0, noche = 0.0, timido = 0.0, plata = 0.1; vec2 q; vPanza = 0.0; vPan = vec3(0.0);
        #ifdef PEZ
          vec4 d0 = dato(${NP}), d1 = dato(${NP + 1}), d2 = dato(${NP + 2}); timido = d1.w; noche = d2.z; plata = d0.w;
        #elif !defined(MATRIZ)
          vec4 d0 = dato(0), d1 = dato(1), d2 = dato(2); timido = d1.z;
        #endif
        #ifdef MATRIZ
          o = instanceMatrix[3].xyz; tang = normalize(instanceMatrix[0].xyz); arr = normalize(instanceMatrix[1].xyz); lado = normalize(instanceMatrix[2].xyz);
          escala = length(instanceMatrix[0].xyz); sem = fract(o.x * 0.013); float ritmo = 5.5; plata = 0.5;
        #else
          ${RUTA}
          float quieto = tipo > 2.5 ? 1.0 : 0.0;
        #endif

        #ifdef PEZ
          float U = d0.x, oy = d0.y, lat = uT * d1.x * (0.8 + 0.4 * fract(sem * 7.0)) + sem * 40.0; vec2 px;
          if (gen.x < 1.5) {
            float x, y, z = 0.0;
            if (gen.x < 0.5) {                    // cuerpo: un huso con la silueta de su especie
              float c = gen.y * ${(NP - 1).toFixed(1)}; int i = int(min(floor(c), ${(NP - 2).toFixed(1)})); vec4 a = mix(dato(i), dato(i + 1), c - float(i));
              float hh = (a.y - a.z) * 0.5, w = hh * d0.z * (1.0 - 0.4 * gen.y);
              x = a.x; y = (a.y + a.z) * 0.5 + gen.z * hh; z = gen.w * w; n = normalize(vec3(0.12 * (0.5 - gen.y), gen.z / hh, gen.w / max(w, 1e-4))); y = mix(y, y, 1.0);
              px = vec2(256.0 + x * U, 128.0 + ((a.y + a.z) * 0.5 + gen.z * hh * 0.93 - oy) * U);
            } else { x = gen.y * 256.0 / U; y = oy + gen.z * 128.0 / U; n = vec3(0.0, 0.25, 1.0); px = vec2(256.0 + x * U, 128.0 + (y - oy) * U); }
            p = vec3(x, y, z);
          } else {                                // aletas del pecho: reman despacio
            vec4 a = dato(5); float hh = (a.y - a.z) * 0.5, tib = step(1.0, d2.y), ab = d2.y * 0.95 + (1.0 - tib) * sin(lat * 0.55 + gen.w) * 0.35, L = d2.x;
            vec3 raiz = vec3(a.x, (a.y + a.z) * 0.5 - hh * mix(0.18, 0.55, tib), gen.w * hh * d0.z * 0.86);
            vec3 dir = vec3(-cos(ab), mix(-0.25, -0.30, tib), gen.w * sin(ab)), cuerda = mix(vec3(0.0, -1.0, 0.0), vec3(-1.0, 0.0, 0.0), tib);
            p = raiz + dir * L * gen.y + cuerda * L * 0.85 * (gen.z - 0.5); n = vec3(0.1, tib, gen.w); px = vec2(511.0 - gen.y * 42.0, 43.0 - gen.z * 42.0);
          }
          float on = pow(clamp((0.32 - p.x) / 0.82, 0.0, 1.0), 1.5);
          p.z += sin(p.x * d1.z - lat) * on * 0.085 * d1.y * (tipo > 3.5 && tipo < 4.5 ? 0.15 : 1.0);
          q = px / vec2(512.0, 256.0); vUvP.xy = cuadro(q, vec2(${COLS}.0, ${FILS}.0)); vUvP.w = plata;
          if (tipo > 2.5 && tipo < 3.5) {         // anguila jardín: medio cuerpo fuera de la arena, encorvada hacia la corriente; si te acercas, se mete
            float h = (p.x + 0.5) - susto * 0.98 - 0.25 - 0.12 * sin(uT * 0.5 + sem * 40.0), cu = max(h, 0.0);
            vec3 w = o + (vec3(0.0, h, 0.0) + tang * (cu * cu * 0.9 + p.y) + lado * (p.z + sin(uT * 1.1 + sem * 30.0 + h * 4.0) * 0.05 * cu)) * escala;
            tang = vec3(0.0, 1.0, 0.0); vW = w; vN = normalize(lado * n.z + tang * 0.2 + arr * n.y);
          } else {
            p *= escala; vW = o + tang * p.x + arr * p.y + lado * p.z; vN = normalize(tang * n.x + arr * n.y + lado * n.z);
          }
        #endif
        #ifdef PLANO
          float lat = uT * d0.w * (0.85 + 0.3 * fract(sem * 7.0)) + sem * 40.0, as = abs(gen.y), viva = 1.0 - quieto * 0.88;
          vec4 d3 = dato(3); vec2 qc = vec2((gen.x - d3.x) / (d3.y * 0.86), as / (d3.z * 0.62)); float cuerpo = pow(max(1.0 - dot(qc, qc), 0.0), 1.15);
          p = vec3(gen.x * 0.5 * d0.x * 1.02, gen.z * d0.z * (cuerpo * (gen.z > 0.0 ? 1.0 : 0.45) + 0.02), gen.y * 0.5 * d0.y * 1.05);
          float ala = pow(as, 1.7) * smoothstep(-0.8, -0.1, gen.x);
          p.y += sin(lat - as * 1.6 + gen.x * 0.7) * ala * d1.x * 0.22 * d0.y * viva - ala * d1.x * 0.03 * d0.y;                     // vuelo: baten las alas
          p.y += sin(lat * 2.0 + gen.x * 9.0) * pow(as, 3.0) * d1.y * 0.075 * d0.y * viva;                                         // holán: ondula la orilla
          p.z += sin(lat + gen.x * 3.0) * pow(max(-gen.x, 0.0), 1.6) * (0.03 + d1.w * 0.16) * d0.x * viva; p.y += quieto < 0.5 ? 0.0 : -0.004;
          p *= escala; n = vec3(0.25 * gen.x, gen.z, gen.y * 0.7 * gen.z); vPanza = gen.z < 0.0 ? 1.0 : 0.0; vPan = d2.rgb;
          vUvP.xy = cuadro(gen.xy * 0.5 * vec2(0.99, 0.985) + 0.5, vec2(4.0, 4.0)); vUvP.w = plata;
          vW = o + tang * p.x + arr * p.y + lado * p.z; vN = normalize(tang * n.x + arr * n.y + lado * n.z);
        #endif
        #if defined(PROPIA) || defined(MATRIZ)
          #ifdef PROPIA
            float ritmo = d0.w;
          #endif
          float lat = uT * ritmo * (0.8 + 0.4 * fract(sem * 7.0)) + sem * 40.0;
          p = position * escala; p.y += sin(anim.z - lat) * anim.y * escala; n = normal;
          #ifdef PROPIA
            float giro = d1.w * sin(uT * 0.45 + sem * 20.0) * 1.7, cg = cos(giro), sg = sin(giro); p.yz = mat2(cg, sg, -sg, cg) * p.yz; n.yz = mat2(cg, sg, -sg, cg) * n.yz;      // el lobo marino gira sobre sí mismo: juega
          #endif
          vUvP.xy = cuadro(clamp(uv, 0.006, 0.994), vec2(4.0, 4.0)); vUvP.w = plata;
          vW = o + tang * p.x + arr * p.y + lado * p.z; vN = normalize(tang * n.x + arr * n.y + lado * n.z);
        #endif
        vUvP.z = 0.86 + 0.28 * fract(sem * 91.7);
        vec4 mvPosition = viewMatrix * vec4(vW, 1.0);
        gl_Position = projectionMatrix * mvPosition;
        if (distance(o, cameraPosition) > uVer + escala * 4.0) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      precision highp float;
      uniform sampler2D tLam;
      varying vec3 vW, vN; varying vec4 vUvP; varying float vPanza; varying vec3 vPan;
      #include <common>
      #include <fog_pars_fragment>
      ${GLSL_AGUA}
      void main(){
        vec4 t = texture2D(tLam, vUvP.xy);
        if (t.a < 0.45) discard;
        t.rgb = mix(t.rgb, vPan, vPanza);
        vec3 N = normalize(vN), V = normalize(cameraPosition - vW);
        if (dot(N, V) < 0.0) N = -N;
        float prof = max(-vW.y, 0.0), piel = vUvP.w, arriba = N.y;
        #ifdef PEZ
          // Escamas: hileras traslapadas en el costado. Se distinguen a un par de metros y se funden antes de que parpadeen
          vec2 s = vUvP.xy * vec2(${COLS * 512}.0, ${FILS * 256}.0) / vec2(9.0, 7.0); s.x += 0.5 * mod(floor(s.y), 2.0);
          float ancho = max(fwidth(vUvP.x) * ${COLS * 512}.0 / 9.0, fwidth(vUvP.y) * ${FILS * 256}.0 / 7.0), ve = 1.0 - smoothstep(0.22, 0.60, ancho);
          vec2 fe = fract(s) - 0.5; float esc = smoothstep(0.30, 0.52, length(fe * vec2(1.0, 0.9) + vec2(0.10, 0.0))) * ve, una = fract(sin(dot(floor(s), vec2(12.99, 78.23))) * 43758.5) - 0.5;
          t.rgb *= 1.0 - esc * 0.20 + una * 0.035 * ve;
          N = normalize(N + (una * 0.07 * ve + esc * 0.12) * vec3(0.3, 1.0, 0.3));
        #endif
        float dif = pow(max(dot(N, uLuzDir) * 0.5 + 0.5, 0.0), 1.4), c = causticas(vW) * smoothstep(-0.2, 0.6, N.y);
        vec3 at = atenua(prof), amb = uAmbCol * atenua(prof * 0.6), luz = uLuzCol * dif * (0.62 + 1.4 * c) * at + amb * (0.70 + 0.30 * N.y);
        t.rgb = mix(vec3(dot(t.rgb, vec3(0.3, 0.55, 0.15))), t.rgb, 0.76) * mix(1.0, 0.86, smoothstep(0.55, 0.95, t.g));      // que lo claro no se queme
        // Contraluz de verdad: el lomo es oscuro y la panza clara, para borrarse contra el fondo visto de arriba y contra el cielo visto de abajo
        t.rgb *= mix(1.14, 0.58, smoothstep(-0.30, 0.80, arriba));
        vec3 col = max(t.rgb, 0.0) * vUvP.z * luz;
        // Plata: la escama es un espejo; refleja el agua oscura de abajo o la luz de arriba según cómo venga el pez
        vec3 R = reflect(-V, N); float roce = pow(1.0 - max(dot(N, V), 0.0), 3.0), espejo = clamp(piel, 0.0, 1.2) * smoothstep(0.12, 0.60, t.g) * (0.34 + 0.40 * roce);
        vec3 agua = mix(amb * 0.35, amb * 1.05 + uLuzCol * at * 0.38, smoothstep(-0.55, 0.75, R.y));
        col = mix(col, agua * mix(vec3(1.0), t.rgb * 1.5, 0.35), min(espejo, 0.75));
        col += uLuzCol * at * pow(max(dot(R, uLuzDir), 0.0), 22.0) * piel * (0.25 + t.g) * 0.75;                    // el destello al girar
        col += t.rgb * uLuzCol * at * 0.06 * roce;                                                                    // orilla que la luz atraviesa
        gl_FragColor = vec4(traga(col, vW), 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  });
}

// ── Los bancos ──────────────────────────────────────────────────────────────────────────────────────────────
const MODO = { ronda: 0, pareja: 0, banco: 0, tornado: 0, nube: 1, abrigo: 2, jardin: 3, posado: 4, grieta: 5 }, entre = (r, a, b) => a + r() * (b - a), azar = sorteo(5151);
/** Reparte los animales de un banco: ancla, ruta, lugar dentro del banco y carácter de cada uno. Se arma una vez y se guarda. */
function armaBanco(b, kq) {
  if (b._d) return b._d;
  const { e, i: id } = FAMILIA[b.esp], r = azar.en(b.x, b.z, b.esp), n = b.n > 5 ? Math.max(4, Math.round(b.n * kq)) : b.n, N = 16, d = new Float32Array(n * N);
  const sentido = b.sentido || (r() < 0.5 ? -1 : 1), fase0 = r() * TAU, exc = b.exc ?? entre(r, 0.7, 1), rumbo = b.rumbo ?? r() * TAU, largoB = Math.sqrt(n) * e.talla[1] * (e.largo || 1) * 1.5;
  for (let i = 0; i < n; i++) {
    const largo = entre(r, e.talla[0], e.talla[1]) * (b.talla || 1); let ay = b.y, R = 0, fase = rumbo, om = 0, ex = 1, ox = 0, oy = 0, oz = 0, amp = 0, der = 0, ax = b.x, az = b.z;
    if (b.modo === 'nube' || b.modo === 'abrigo') { const a = r() * TAU, q = Math.sqrt(r()) * b.radio; ox = Math.cos(a) * q; oz = Math.sin(a) * q; oy = (r() * 0.9 - 0.1) * b.alto; der = 0.06 + r() * 0.13; }
    else if (b.modo === 'jardin') { const a = r() * TAU, q = Math.sqrt(r()) * b.radio; ax += Math.cos(a) * q; az += Math.sin(a) * q; ay = b.suelo ? b.suelo(ax, az) : b.y; fase = rumbo + (r() - 0.5) * 0.5; }
    else if (b.modo === 'posado' || b.modo === 'grieta') { fase = b.modo === 'grieta' ? rumbo : r() * TAU; if (i) { const a = r() * TAU, q = 0.05 + r() * (b.radio || 0.2); ax += Math.cos(a) * q; az += Math.sin(a) * q; ay = b.suelo ? b.suelo(ax, az) + b.y - b.suelo(b.x, b.z) : b.y; } }
    else if (b.modo === 'tornado') { const u = r(), ancho = b.r0 + (b.r1 - b.r0) * Math.pow(u, 1.15); ay = b.y + u * b.alto; R = ancho * (0.42 + 0.66 * Math.sqrt(r())); fase = r() * TAU; om = sentido * b.vel / R * (0.85 + r() * 0.3); amp = 0.22; der = 0.16; }      // cada jurel gira a su radio; el embudo se abre hacia arriba
    else if (b.modo === 'banco') { R = b.radio; ex = exc; fase = fase0 + (r() + r() - 1) * largoB / R; om = sentido * b.vel / R; ox = (r() + r() - 1) * (b.ancho || 1.2); oy = (r() + r() - 1) * (b.ancho || 1.2) * 0.45; amp = b.amp ?? 0.25; der = 0.12; }
    else { const par = b.modo === 'pareja'; R = b.radio * (par ? 1 + i * 0.06 : 0.8 + r() * 0.4); ex = exc; fase = fase0 + i * (par ? 0.28 / b.radio : 0.5 + r() * 1.2); om = sentido * b.vel / R * (par ? 1 : 0.85 + r() * 0.3); oy = par ? 0.03 : (r() - 0.5) * 0.3; amp = b.amp ?? 0.18; der = 0.06; }
    d.set([ax, ay, az, R, fase, om, ex, ox, oy, oz, r(), largo, MODO[b.modo], amp, der, id], i * N);
  }
  return (b._d = { n, d });
}

export function creaPeces(mundo, ajuste) {
  const grupo = new THREE.Group(); grupo.name = 'Peces';
  const laminas = { peces: laminaPeces(ajuste.lamina), grandes: laminaGrandes(Math.max(0.5, ajuste.lamina)) }, datP = tablaPeces(), datG = tablaGrandes(discos(laminas.grandes));
  const mPez = materialNada('PEZ', laminas.peces, datP), mPla = materialNada('PLANO', laminas.grandes, datG), mPro = materialNada('PROPIA', laminas.grandes, datG), k = ajuste.peces;
  const fondos = {};
  for (const [nombre, g, m, cap] of [
    ['cerca', mallaPez([0, 0.03, 0.09, 0.18, 0.3, 0.45, 0.62, 0.8, 1], 8, 9), mPez, Math.ceil(300 * k)], ['lejos', mallaPez([0, 0.18, 0.58, 1], 3, 3, false), mPez, Math.ceil(4200 * k)],
    ['plano', mallaPlano(), mPla, 60], ['tortuga', geoTortuga(), mPro, 16], ['lobo', geoLobo(), mPro, 6]]) {
    const buf = new THREE.InstancedInterleavedBuffer(new Float32Array(cap * 16), 16); buf.setUsage(THREE.DynamicDrawUsage);
    [['aAncla', 3, 0], ['aRuta', 4, 3], ['aLocal', 4, 7], ['aVar', 4, 11], ['aEsp', 1, 15]].forEach(([n, t, o]) => g.setAttribute(n, new THREE.InterleavedBufferAttribute(buf, t, o)));
    const malla = new THREE.Mesh(g, m); malla.frustumCulled = false; malla.visible = false; malla.name = 'peces:' + nombre; grupo.add(malla);
    fondos[nombre] = { malla, g, buf, cap, n: 0, tramo: { start: 0, count: 0 }, tris: g.index.count / 3 };
  }
  mundo.escena.add(grupo);
  return {
    grupo, laminas, fondos, total: 0, tris: 0,
    desmonta() { laminas.peces.dispose(); laminas.grandes.dispose(); datP.dispose(); datG.dispose(); },
    /** Pone en escena los bancos dados, los más cercanos primero; lo que no cabe se queda fuera. */
    pon(bancos, cam) {
      for (const n in fondos) fondos[n].n = 0;
      for (const b of bancos) {
        const fam = FAMILIA[b.esp], e = fam.e; let f = fondos[fam.tipo];
        if (fam.tipo === 'pez') { const d = Math.hypot(b.x - cam.x, b.z - cam.z) - (b.radio || 0) * (MODO[b.modo] ? 1 : 1.1); f = d < 6 + e.talla[1] * 16 && fondos.cerca.n + Math.min(b.n * k, 60) < fondos.cerca.cap && b.n < 120 ? fondos.cerca : fondos.lejos; }
        const d = armaBanco(b, k), libre = Math.min(b.d > 20 && d.n > 12 ? Math.ceil(d.n * 0.6) : d.n, f.cap - f.n);      // entre la bruma no hacen falta todos
        if (libre <= 0) continue;
        f.buf.array.set(libre === d.n ? d.d : d.d.subarray(0, libre * 16), f.n * 16); f.n += libre;
      }
      this.total = this.tris = 0;
      for (const n in fondos) { const f = fondos[n]; f.g.instanceCount = f.n; f.malla.visible = f.n > 0; f.tramo.count = f.n * 16; if (f.n) { f.buf.updateRanges.length = 0; f.buf.updateRanges.push(f.tramo); f.buf.needsUpdate = true; } this.total += f.n; this.tris += f.n * f.tris; }
      return this.total;
    },
  };
}
export { _RLR };
