// RLR · Isla La Encantada — Ricardo López Reyero
// Anclas: puntos con significado que cada modelo declara en modelos/indice.json (los escribe la fábrica desde
// arquitectura.py): espejos, apagadores, asientos y luces. Aquí se pasan del marco del modelo (x derecha,
// y frente, z arriba; rz en grados, antihorario visto desde arriba, 0 = hacia el frente) al mundo, pieza por pieza.
import * as THREE from 'three';
import { D } from './datos.js';
import { tabla } from './carga.js';
import { matrizDe } from './modelos.js';

const VARIANTES_VILLA = ['villa', 'villa_b', 'villa_c'];
let indice = null;

/** modelos/indice.json (una sola descarga para todas las capas). */
export const indiceModelos = () => (indice ??= tabla('./modelos/indice.json').catch(() => ({})));
/** Nombre del modelo que le toca a una pieza del plano. */
export const modeloDe = p => p.tipo === 'villa' ? VARIANTES_VILLA[p.variante || 0] : p.tipo;

/** Todo lo que se dibuja en el lugar de una pieza: su modelo y, si lo tiene, el de sus servicios (azotea, patio de máquinas, tuberías:
 *  `servicio_<modelo>`, de herramientas/estudio/azoteas.py). Van en el mismo marco; el segundo lleva otro número para que sus cosas no se confundan. */
export const APARTE = 1000;
export function modelosDe(p, k, idx) { const mo = modeloDe(p), s = 'servicio_' + mo; return idx[s] ? [[mo, k], [s, k + APARTE]] : [[mo, k]]; }

/** Punto del mundo (Vector3) → marco local de la pieza { x derecha, y frente, z alto }. */
export function aLocal(p, v, sal = {}) {
  const a = p.mira * Math.PI / 180, s = Math.sin(a), c = Math.cos(a), de = v.x - p.e, dn = -v.z - p.n;
  sal.x = de * c - dn * s; sal.y = de * s + dn * c; sal.z = v.y - p.h;
  return sal;
}

/** Índice del ancla `cuarto` que contiene el punto local (o −1). Un cuarto es una caja: ±an, de y0 a y1 (la terraza
 *  incluida) y de su piso a su plafón. Sirve para no dibujar lo que está del otro lado de un muro. */
export function cuartoEn(cuartos, l, margen = 0) {
  if (cuartos) for (let i = 0; i < cuartos.length; i++) {
    const q = cuartos[i], a = (q.rz || 0) * Math.PI / 180, dx = l.x - q.x, dy = l.y - q.y;
    const x = dx * Math.cos(a) + dy * Math.sin(a), y = -dx * Math.sin(a) + dy * Math.cos(a), z = l.z - q.z;
    if (Math.abs(x) < q.an + margen && y > q.y0 - margen && y < q.y1 + margen && z > -0.3 && z < q.alto + 0.15) return i;
  }
  return -1;
}

/** Todas las anclas de una clase ('espejo' | 'apagador' | 'asiento' | 'luz'), ya en coordenadas de mundo. `orden` = su número dentro del modelo:
 *  con el id de la pieza hace un nombre que no cambia de una visita a otra (nucleo/estados.js). */
export async function anclasMundo(clase) {
  const idx = await indiceModelos(), sal = [], m = new THREE.Matrix4();
  D.piezas.forEach((p, k0) => { for (const [modelo, k] of modelosDe(p, k0, idx)) {
    const lista = idx[modelo]?.anclas?.[clase];
    if (!lista?.length) continue;
    matrizDe(p.e, p.n, p.h, p.mira, 1, m);
    for (let i = 0; i < lista.length; i++) {
      const a = lista[i];
      const rumbo = p.mira - (a.rz || 0), r = THREE.MathUtils.degToRad(rumbo);
      sal.push({ ...a, pos: new THREE.Vector3(a.x, a.z, -a.y).applyMatrix4(m), rumbo, frente: new THREE.Vector3(Math.sin(r), 0, -Math.cos(r)), pieza: p, lugar: `${k}:${a.zona || ''}`, modelo, orden: i });
    }
  } });
  return sal;
}
