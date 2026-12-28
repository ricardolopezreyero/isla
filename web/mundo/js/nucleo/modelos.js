// RLR · Isla La Encantada — Ricardo López Reyero
// Carga de modelos (modelos/<nombre>.glb) y siembra por instancias. Un modelo se dibuja una sola vez por
// material aunque aparezca 80 veces (InstancedMesh). Cada modelo trae dos mallas: «base» (siempre visible)
// y «det» (muebles y montantes), que sólo se dibuja cerca del caminante. Puede traer una tercera, «fino» (cocina,
// baños, sillería y herrajes de adentro), que sólo se dibuja en el edificio donde uno está o en el de junto.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { material, NO_CHOCA } from '../materiales/materiales.js';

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
 * Siembra un modelo en muchas posiciones.
 *  matrices: Matrix4[] · opciones: { sombra, colisiones, radioDet, det }
 * Devuelve { grupo, actualiza(camPos) } — `actualiza` enciende el detalle sólo en las instancias cercanas.
 */
export async function siembra(mundo, nombre, matrices, { sombra = true, recibe = true, choca = true, radioDet = 230, radioFino = matrices.length > 10 ? 50 : 100, det = true } = {}) {
  const partes = await cargaModelo(nombre);
  const grupo = new THREE.Group();
  grupo.name = nombre;
  const n = matrices.length;
  if (!n) return { grupo, actualiza() {} };
  for (const { geo, mat } of partes.base) {
    const im = new THREE.InstancedMesh(geo, mat, n);
    for (let i = 0; i < n; i++) im.setMatrixAt(i, matrices[i]);
    im.instanceMatrix.needsUpdate = true;
    im.castShadow = sombra && !mat.transparent;
    im.receiveShadow = recibe;
    im.computeBoundingSphere();
    grupo.add(im);
  }
  if (choca && mundo.colisiones) {
    for (const { geo, nombreMat } of partes.base) {
      if (NO_CHOCA.test(nombreMat)) continue;
      for (let i = 0; i < n; i++) mundo.colisiones.agrega(geo.clone().applyMatrix4(matrices[i]));
    }
  }
  // Detalle: instancias dinámicas, sólo las cercanas
  const dets = [];
  if (det && (partes.det.length || partes.fino.length)) {
    const centros = matrices.map(m => new THREE.Vector3().setFromMatrixPosition(m));
    for (const [parte, radio] of [[partes.det, radioDet], [partes.fino, Math.min(radioFino, radioDet)]]) for (const { geo, mat } of parte) {
      const im = new THREE.InstancedMesh(geo, mat, n);
      im.count = 0; im.visible = false; im.userData.radio2 = radio * radio;
      im.castShadow = sombra && !mat.transparent && n < 12;
      im.receiveShadow = recibe;
      im.frustumCulled = false;
      grupo.add(im);
      dets.push(im);
    }
    let firma = '';
    const actualiza = camPos => {
      const cerca = [], d2 = [], r2 = radioDet * radioDet, f2 = Math.min(radioFino, radioDet) ** 2;
      for (let i = 0; i < n; i++) { const d = centros[i].distanceToSquared(camPos); if (d < r2) { cerca.push(i); d2.push(d); } }
      const finas = cerca.filter((_, k) => d2[k] < f2);
      const f = cerca.join(',') + '|' + finas.join(',');
      if (f === firma) return;
      firma = f;
      for (const im of dets) {
        const lista = im.userData.radio2 === f2 ? finas : cerca;
        for (let k = 0; k < lista.length; k++) im.setMatrixAt(k, matrices[lista[k]]);
        im.count = lista.length; im.visible = lista.length > 0;
        im.instanceMatrix.needsUpdate = true;
      }
    };
    mundo.escena.add(grupo);
    return { grupo, actualiza };
  }
  mundo.escena.add(grupo);
  return { grupo, actualiza() {} };
}
