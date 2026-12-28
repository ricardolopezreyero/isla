// RLR · Isla La Encantada — Ricardo López Reyero
// Datos del mundo: alturas del terreno (retícula de 4 m), plano de piezas y caminos.
// Convención: mapa (e = este, n = norte, h = altura) ↔ three.js (x = e, y = h, z = −n).
import * as THREE from 'three';

export const D = { meta: null, H: null, k: 0, piezas: [], caminos: [], texAlturas: null };

export async function cargaDatos(base = './datos/') {
  const [plano, buf] = await Promise.all([
    fetch(base + 'plano.json').then(r => r.json()),
    fetch(base + 'alturas.bin').then(r => r.arrayBuffer()),
  ]);
  D.meta = plano.meta;
  D.piezas = plano.piezas;
  D.caminos = plano.caminos;
  D.k = plano.meta.k;
  const u16 = new Uint16Array(buf);
  const H = new Float32Array(u16.length);
  const { hmin, hrango } = plano.meta;
  for (let i = 0; i < u16.length; i++) H[i] = hmin + (u16[i] / 65535) * hrango;
  D.H = H;
  // Textura de alturas para el mar (profundidad) — medio flotante, filtrable en WebGL2
  const hf = new Uint16Array(u16.length);
  for (let i = 0; i < H.length; i++) hf[i] = THREE.DataUtils.toHalfFloat(H[i]);
  const t = new THREE.DataTexture(hf, D.k, D.k, THREE.RedFormat, THREE.HalfFloatType);
  t.magFilter = t.minFilter = THREE.LinearFilter;
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  t.needsUpdate = true;
  D.texAlturas = t;
  return D;
}

/** Altura del terreno (m) en coordenadas de mapa, bilineal. */
export function altura(e, n) {
  const { media, paso } = D.meta, k = D.k;
  let fe = (e + media) / paso, fn = (n + media) / paso;
  if (fe < 0) fe = 0; else if (fe > k - 1.001) fe = k - 1.001;
  if (fn < 0) fn = 0; else if (fn > k - 1.001) fn = k - 1.001;
  const j = fe | 0, i = fn | 0, te = fe - j, tn = fn - i, H = D.H, a = i * k + j;
  return H[a] * (1 - te) * (1 - tn) + H[a + 1] * te * (1 - tn) + H[a + k] * (1 - te) * tn + H[a + k + 1] * te * tn;
}

/** Altura en coordenadas de three.js (x, z). */
export const alturaXZ = (x, z) => altura(x, -z);

/** Punto de mapa → Vector3 de three.js. */
export const aMundo = (e, n, h, v = new THREE.Vector3()) => v.set(e, h === undefined ? altura(e, n) : h, -n);

/** Dirección «mira» (grados desde el norte hacia el este) → giro Y de three.js para modelos con frente en −Z. */
export const giroY = mira => -THREE.MathUtils.degToRad(mira);

/** Polar del mapa (θ desde el norte hacia el este, r) → [e, n]. */
export const pol = (theta, r) => { const t = THREE.MathUtils.degToRad(theta); return [r * Math.sin(t), r * Math.cos(t)]; };

export const piezasDe = tipo => D.piezas.filter(p => p.tipo === tipo);
