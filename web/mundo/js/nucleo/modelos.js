// RLR · Isla La Encantada — Ricardo López Reyero
// Carga de modelos (modelos/<nombre>.glb) y siembra en el mundo. Cada modelo trae dos mallas: «base» (siempre visible)
// y «det» (muebles y montantes), que sólo se dibuja cerca del caminante. Puede traer una tercera, «fino» (cocina,
// baños, sillería y herrajes de adentro), que sólo se dibuja en el edificio donde uno está o en el de junto.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { material, NO_CHOCA } from '../materiales/materiales.js';
import { Lotes } from './lotes.js';

const cargador = new GLTFLoader();
const cache = new Map();

/** Devuelve { base: [{geo, mat, nombreMat}], det: [...] } con las geometrías ya en el marco del modelo. */
export function cargaModelo(nombre, ruta = './modelos/') {
  if (!cache.has(nombre)) {
    cache.set(nombre, cargador.loadAsync(`${ruta}${nombre}.glb`).then(gltf => {
      const partes = { base: [], det: [], fino: [] };
      gltf.scene.updateMatrixWorld(true);
      gltf.scene.traverse(o => {
        if (!o.isMesh) return;
        let n = o.name, p = o.parent;
        while (p && !/__(base|det|fino)/.test(n)) { n = p.name; p = p.parent; }
        const geo = o.geometry.clone().applyMatrix4(o.matrixWorld);
        const nm = o.material.name;
        (/__fino/.test(n) ? partes.fino : /__det/.test(n) ? partes.det : partes.base).push({ geo, nombreMat: nm, mat: material(nm) });
      });
      return partes;
    }));
  }
  return cache.get(nombre);
}

const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Vector3(), _p = new THREE.Vector3(), _y = new THREE.Vector3(0, 1, 0);

/** Matriz de mundo para una pieza del plano: posición de mapa (e, n, h), `mira` en grados y escala. */
export function matrizDe(e, n, h, mira = 0, escala = 1, m = new THREE.Matrix4()) {
  _q.setFromAxisAngle(_y, -THREE.MathUtils.degToRad(mira));
  return m.compose(_p.set(e, h, -n), _q, _e.setScalar(escala));
}

/**
 * Siembra un modelo en muchas posiciones. Todo cae en los lotes de la capa (nucleo/lotes.js): un material, una llamada de dibujo.
 *  matrices: Matrix4[] · opciones: { sombra, recibe, choca, det, radioDet, radioFino } (radios en metros)
 * Devuelve { actualiza(camPos) } — enciende el detalle sólo en las copias cercanas.
 */
export async function siembra(mundo, nombre, matrices, { sombra = true, recibe = true, choca = true, radioDet = 230, radioFino = matrices.length > 10 ? 50 : 100, det = true } = {}) {
  const partes = await cargaModelo(nombre), n = matrices.length, lotes = Lotes.de(mundo);
  if (!n) return { actualiza() {} };
  lotes.agrega(partes.base, matrices, { sombra, recibe });
  if (choca && mundo.colisiones) {
    for (const { geo, nombreMat } of partes.base) {
      if (NO_CHOCA.test(nombreMat)) continue;
      for (let i = 0; i < n; i++) mundo.colisiones.agrega(geo.clone().applyMatrix4(matrices[i]));
    }
  }
  if (!det || !(partes.det.length || partes.fino.length)) return { actualiza() {} };
  // Detalle: cada copia se enciende al acercarse (la sombra del detalle, sólo en modelos que casi no se repiten)
  const centros = matrices.map(m => new THREE.Vector3().setFromMatrixPosition(m)), niveles = [];
  for (const [parte, radio] of [[partes.det, radioDet], [partes.fino, Math.min(radioFino, radioDet)]]) if (parte.length) niveles.push({ uso: lotes.agrega(parte, matrices, { sombra: sombra && n < 12, recibe, visible: false }), r2: radio * radio, van: new Uint8Array(n) });
  return {
    actualiza(camPos) {
      for (let i = 0; i < n; i++) {
        const d = centros[i].distanceToSquared(camPos);
        for (const v of niveles) { const si = d < v.r2; if (v.van[i] !== +si) { v.van[i] = +si; v.uso.ve(i, si); } }
      }
    },
  };
}
