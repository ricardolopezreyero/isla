// RLR · Isla La Encantada — Ricardo López Reyero
// Anclas: puntos con significado que cada modelo declara en modelos/indice.json (los escribe la fábrica desde
// arquitectura.py): espejos, apagadores, asientos y luces. Aquí se pasan del marco del modelo (x derecha,
// y frente, z arriba; rz en grados, antihorario visto desde arriba, 0 = hacia el frente) al mundo, pieza por pieza.
import * as THREE from 'three';
import { D } from './datos.js';
import { matrizDe } from './modelos.js';

const VARIANTES_VILLA = ['villa', 'villa_b', 'villa_c'];
let indice = null;

/** Todas las anclas de una clase ('espejo' | 'apagador' | 'asiento' | 'luz'), ya en coordenadas de mundo. */
export async function anclasMundo(clase) {
  indice ??= fetch('./modelos/indice.json').then(r => r.json()).catch(() => ({}));
  const idx = await indice, sal = [], m = new THREE.Matrix4();
  D.piezas.forEach((p, k) => {
    const modelo = p.tipo === 'villa' ? VARIANTES_VILLA[p.variante || 0] : p.tipo;
    const lista = idx[modelo]?.anclas?.[clase];
    if (!lista?.length) return;
    matrizDe(p.e, p.n, p.h, p.mira, 1, m);
    for (const a of lista) {
      const rumbo = p.mira - (a.rz || 0), r = THREE.MathUtils.degToRad(rumbo);
      sal.push({ ...a, pos: new THREE.Vector3(a.x, a.z, -a.y).applyMatrix4(m), rumbo, frente: new THREE.Vector3(Math.sin(r), 0, -Math.cos(r)), pieza: p, lugar: `${k}:${a.zona || ''}`, modelo });
    }
  });
  return sal;
}
