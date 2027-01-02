// RLR · Isla La Encantada — Ricardo López Reyero
// Carga de modelos (modelos/<nombre>.glb) y siembra en el mundo. Cada modelo trae dos mallas: «base» (siempre visible)
// y «det» (muebles y montantes), que sólo se dibuja cerca del caminante. Puede traer una tercera, «fino» (cocina,
// baños, sillería y herrajes de adentro), que sólo se dibuja en el edificio donde uno está o en el de junto. Y una cuarta,
// «choque» (pisos, muros y barandas de lo que se recorre por dentro, como los yates): no se dibuja; se toca en lugar de «base».
// En los edificios pesados, «det» y «fino» vienen en su propio archivo (villa.det.glb; cuáles, en modelos/indice.json → `partes`): así, para entrar
// sólo se baja lo que se alcanza a ver, y lo demás llega ya adentro. Los reparte herramientas/estudio/glb.py --parte.
import * as THREE from 'three';
import { modelo as cargaGLB } from './carga.js';
import { material, NO_CHOCA } from '../materiales/materiales.js';
import { Lotes } from './lotes.js';
import { indiceModelos } from './anclas.js';

const cache = new Map();

/** Devuelve { base: [{geo, mat, nombreMat}], det: [...], fino, choque } con las geometrías ya en el marco del modelo. `cuales`: de las partes que van en
 *  archivo aparte, cuáles se necesitan (sin decir nada, todas). */
export async function cargaModelo(nombre, cuales = null) {
  const aparte = ((await indiceModelos())[nombre]?.partes || []).filter(q => !cuales || cuales.includes(q));
  const [todo, ...mas] = await Promise.all([nombre, ...aparte.map(q => `${nombre}.${q}`)].map(cargaArchivo));
  return mas.length ? mas.reduce((a, b) => ({ base: a.base, choque: a.choque, det: a.det.concat(b.det), fino: a.fino.concat(b.fino) }), todo) : todo;
}

function cargaArchivo(nombre) {
  if (!cache.has(nombre)) {
    cache.set(nombre, cargaGLB(`./modelos/${nombre}.glb`).then(gltf => {
      const partes = { base: [], det: [], fino: [], choque: [] };
      gltf.scene.updateMatrixWorld(true);
      gltf.scene.traverse(o => {
        if (!o.isMesh) return;
        let n = o.name, p = o.parent;
        while (p && !/__(base|det|fino|choque)/.test(n)) { n = p.name; p = p.parent; }
        const geo = o.geometry.clone().applyMatrix4(o.matrixWorld);
        const nm = o.material.name;
        const piso = /__fino(\d)/.exec(n)?.[1];
        (/__choque/.test(n) ? partes.choque : /__fino/.test(n) ? partes.fino : /__det/.test(n) ? partes.det : partes.base).push({ geo, nombreMat: nm, mat: material(nm), piso });
      });
      return partes;
    }));
  }
  return cache.get(nombre);
}

const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Vector3(), _p = new THREE.Vector3(), _y = new THREE.Vector3(0, 1, 0), _c = new THREE.Vector3();

/** Matriz de mundo para una pieza del plano: posición de mapa (e, n, h), `mira` en grados y escala. */
export function matrizDe(e, n, h, mira = 0, escala = 1, m = new THREE.Matrix4()) {
  _q.setFromAxisAngle(_y, -THREE.MathUtils.degToRad(mira));
  return m.compose(_p.set(e, h, -n), _q, _e.setScalar(escala));
}

const MARGEN = 30;                        // metros de más que se adelantan al entrar, para que nada aparezca a los primeros pasos

/** Del punto donde se aparece a la copia más próxima (a su caja, si se da: [x0, y0, z0, x1, y1, z1] en el marco del modelo). */
function distanciaDe(p, matrices, caja) {
  let mejor = Infinity;
  for (const m of matrices) {
    _c.set(p.e, m.elements[13], -p.n).applyMatrix4(new THREE.Matrix4().copy(m).invert());
    const x = caja ? Math.max(caja[0] - _c.x, 0, _c.x - caja[3]) : _c.x, y = caja ? Math.max(caja[1] + _c.z, 0, -_c.z - caja[4]) : _c.z; mejor = Math.min(mejor, Math.hypot(x, y));
  }
  return mejor;
}

/**
 * Siembra un modelo en muchas posiciones. Todo cae en los lotes de la capa (nucleo/lotes.js): un material, una llamada de dibujo.
 *  matrices: Matrix4[] · opciones: { sombra, recibe, choca, det, radioDet, radioFino } (radios en metros)
 *  porCaja: los radios se miden a la caja del modelo y no a su centro (para lo muy largo: un yate se enciende igual por la proa que por la popa)
 *  asoma: en la escalera se ven también los otros pisos, pero sólo los que quedan a menos de estos metros hacia arriba o hacia abajo (sin él, todos)
 *  margen: metros que se adelantan al entrar; con 0, lo de adentro no retrasa la portada y se baja en cuanto el mundo abre
 * Lo de adentro puede venir por pisos («fino0», «fino1»…): de ésos sólo se dibuja aquel en que uno está; «fino» a secas (las escaleras) se ve
 * desde todos, y junto a ella se encienden todos, para que al subir nunca falte el cuarto de arriba.
 *  entra: el punto { e, n } donde se aparece. Con él, sólo se baja lo que desde ahí alcanza a encenderse; lo que se dejó para después lo trae otra
 *         llamada igual con `resto: true` (que no repite ni la base ni los choques).
 * Devuelve { actualiza(camPos) } — enciende el detalle sólo en las copias cercanas.
 */
export async function siembra(mundo, nombre, matrices, { sombra = true, recibe = true, choca = true, radioDet = 230, radioFino = matrices.length > 10 ? 50 : 100, det = true, porCaja = false, asoma = Infinity, margen = MARGEN, entra = null, resto = false } = {}) {
  const n = matrices.length, lotes = Lotes.de(mundo), ficha = (await indiceModelos())[nombre]; if (!n) return { actualiza() {} };
  let cuales = null;                                                                      // las partes que van en su archivo: ahora, o después de abrir
  if (entra && ficha?.partes) {
    const d = distanciaDe(entra, matrices, porCaja ? ficha.caja : null) - margen, ya = ficha.partes.filter(q => d < (q === 'det' ? radioDet : mundo.vuela ? -margen : Math.min(radioFino, radioDet)));      // quien llega volando no está adentro de nada: lo de adentro, después
    cuales = resto ? ficha.partes.filter(q => !ya.includes(q)) : ya;
  }
  if (resto && !cuales?.length) return { actualiza() {} };
  const todas = await cargaModelo(nombre, cuales), partes = resto ? { ...todas, det: cuales.includes('det') ? todas.det : [], fino: cuales.includes('fino') ? todas.fino : [] } : todas;
  if (!resto) lotes.agrega(partes.base, matrices, { sombra, recibe });
  if (!resto && choca && mundo.colisiones) {
    const tocan = partes.choque.length ? partes.choque : partes.base.filter(p => !NO_CHOCA.test(p.nombreMat));
    mundo.colisiones.agregaModelo(tocan.map(p => p.geo), matrices, undefined, tocan.map(p => /^vidrio(?!_oscuro)/.test(p.nombreMat)));
  }
  if (!det || !(partes.det.length || partes.fino.length)) return { actualiza() {} };
  // Detalle: cada copia se enciende al acercarse (la sombra del detalle, sólo en modelos que casi no se repiten)
  const centros = matrices.map(m => new THREE.Vector3().setFromMatrixPosition(m)), niveles = [];
  const caja = porCaja ? new THREE.Box3() : null, alReves = porCaja ? matrices.map(m => m.clone().invert()) : null;
  if (caja) for (const { geo } of partes.base) { geo.computeBoundingBox(); caja.union(geo.boundingBox); }
  const cajaDe = parte => { const c = new THREE.Box3(); for (const { geo } of parte) { geo.computeBoundingBox(); c.union(geo.boundingBox); } return c; };
  const pisos = [...new Set(partes.fino.map(p => p.piso))], paso = pisos.length > 1 ? cajaDe(partes.fino.filter(p => !p.piso)) : null;
  const grupos = [[partes.det, radioDet], ...pisos.map(q => [partes.fino.filter(p => p.piso === q), Math.min(radioFino, radioDet), q])];
  for (const [parte, radio, q] of grupos) if (parte.length) niveles.push({ uso: lotes.agrega(parte, matrices, { sombra: sombra && n < 12, recibe, visible: false }), r2: radio * radio, van: new Uint8Array(n), alto: q ? cajaDe(parte) : null });
  return {
    actualiza(camPos) {
      for (let i = 0; i < n; i++) {
        const d = caja ? caja.distanceToPoint(_c.copy(camPos).applyMatrix4(alReves[i])) ** 2 : centros[i].distanceToSquared(camPos);
        for (const v of niveles) { const si = d < v.r2 && (!v.alto || (_c.y > v.alto.min.y - 0.7 && _c.y < v.alto.max.y + 0.3) || (paso.distanceToPoint(_c) < 1.4 && _c.y > v.alto.min.y - asoma && _c.y < v.alto.max.y + asoma)); if (v.van[i] !== +si) { v.van[i] = +si; v.uso.ve(i, si); } }
      }
    },
  };
}
