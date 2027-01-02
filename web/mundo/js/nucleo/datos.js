// RLR · Isla La Encantada — Ricardo López Reyero
// Datos del mundo: alturas del terreno (retícula de 4 m), plano de piezas y caminos.
// Convención: mapa (e = este, n = norte, h = altura) ↔ three.js (x = e, y = h, z = −n).
import * as THREE from 'three';

export const D = { meta: null, H: null, k: 0, piezas: [], caminos: [], actividades: [], frutales: [], espejos: [], texAlturas: null };

export async function cargaDatos(base = './datos/') {
  const [plano, buf] = await Promise.all([
    fetch(base + 'plano.json').then(r => r.json()),
    fetch(base + 'alturas.bin').then(r => new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()),
  ]);
  D.meta = plano.meta;
  D.piezas = plano.piezas;
  D.caminos = plano.caminos;
  D.actividades = plano.actividades || [];
  D.frutales = plano.frutales || [];
  D.espejos = plano.espejos || [];
  D.k = plano.meta.k;
  const u16 = despliega(new Uint8Array(buf), D.k);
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

/** Deshace la compresión de alturas.bin (la hace herramientas/estudio/alturas.py): bytes bajos y altos por separado, y cada altura como diferencia con sus vecinas. */
function despliega(b, k) {
  const n = k * k, a = new Uint16Array(n);
  for (let i = 0, p = 0; i < k; i++) for (let j = 0, izq = 0; j < k; j++, p++) { const z = b[p] | b[p + n] << 8; izq += (z >>> 1) ^ -(z & 1); a[p] = izq + (i ? a[p - k] : 0); }
  return a;
}

/** Altura del terreno (m) en coordenadas de mapa: sobre los mismos dos triángulos con que se dibuja cada celda (terreno.js), así nada flota ni se hunde donde hay relieve. */
export function altura(e, n) {
  const { media, paso } = D.meta, k = D.k;
  let fe = (e + media) / paso, fn = (n + media) / paso;
  if (fe < 0) fe = 0; else if (fe > k - 1.001) fe = k - 1.001;
  if (fn < 0) fn = 0; else if (fn > k - 1.001) fn = k - 1.001;
  const j = fe | 0, i = fn | 0, te = fe - j, tn = fn - i, H = D.H, a = i * k + j;
  const b = H[a + 1], c = H[a + k];
  if (te + tn <= 1) return H[a] + te * (b - H[a]) + tn * (c - H[a]);
  const d = H[a + k + 1]; return d + (1 - te) * (c - d) + (1 - tn) * (b - d);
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
