// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de luces: de noche, unas pocas luces reales «siguen» al caminante — se colocan en los faroles e
// interiores más cercanos. Así una isla con cientos de lámparas se ilumina con el costo de cuatro.
import * as THREE from 'three';
import { D } from './datos.js';

// Puntos de luz de cada tipo de edificio, en su marco local (x derecha, y frente, z arriba)
const ANCLAS = {
  villa: [[-4, -3.5, 2.7], [5.5, -3.5, 2.7], [-4, -5, 6.2], [0, 6, 2.6]],
  suite: [[-2.5, -1, 2.8], [3.5, -2.5, 2.8]],
  lobby: [[0, 0, 5.2], [-11, -1, 4.6], [11, -1, 4.6], [0, -9, 3.5]],
  restaurante: [[-13, -11, 7.5], [0, -11, 7.5], [13, -11, 7.5], [0, 14, 4.5], [-22, 24, 3.5], [22, 24, 3.5]],
  horizonte: [[-9, -12, 6.5], [9, -12, 6.5], [0, -13, 11.5], [0, 10, 4], [-29, 22, 3], [29, 22, 3], [0, 34, 3.2]],
  alberca: [[-13, 0, 3.4], [-33, 0, 3.2], [10, -13, 3], [10, 15, 3]],
  club_playa: [[0, 0, 3.4]],
  club_nautico: [[0, -3, 3.2], [0, 9, 3]],
  spa: [[0, -6, 4.2], [-14, 0, 3.2], [14, 0, 3.2]],
  tienda: [[0, 0, 3.2]],
  ala: [[-15, 0, 2.8], [0, 0, 2.8], [15, 0, 2.8], [0, -1, 15.5]],
  cabina_spa: [[0, 0, 2.5]],
};

export async function monta(mundo) {
  const n = { alta: 4, media: 4, baja: 0 }[mundo.calidad.nombre] ?? 4;
  if (!n) return { actualiza() {} };
  const anclas = [];
  for (const p of D.piezas) {
    const a = p.mira * Math.PI / 180, s = Math.sin(a), c = Math.cos(a);
    const VAR = p.tipo === 'villa' && p.variante === 1 ? -1 : 1;                 // la villa en espejo
    for (const [x, y, z] of ANCLAS[p.tipo] || []) anclas.push(new THREE.Vector3(p.e + x * VAR * c + y * s, p.h + z, -(p.n - x * VAR * s + y * c)));
  }
  for (const f of mundo.capas.caminos?.faroles || []) { const a = new THREE.Vector3(f.x, f.y + 0.62, f.z); a.baja = true; anclas.push(a); }   // balizas: luz baja y corta
  const luces = [];
  for (let i = 0; i < n; i++) {
    const l = new THREE.PointLight(0xffb066, 0, 30, 1.7);
    l.userData.destino = new THREE.Vector3(0, -100, 0);
    l.position.set(0, -100, 0);
    mundo.escena.add(l);
    luces.push(l);
  }
  let espera = 0, cerca = [];
  return {
    anclas: anclas.length,
    actualiza(dt) {
      const k = mundo.amb.luces;
      espera -= dt;
      if (espera <= 0 && k > 0.01) {
        espera = 0.35;
        const cam = mundo.camara.position;
        cerca = anclas.map(a => [a.distanceToSquared(cam), a]).filter(x => x[0] < 90 * 90).sort((a, b) => a[0] - b[0]).slice(0, n).map(x => x[1]);
        // cada luz conserva su ancla si sigue entre las cercanas; las libres toman las nuevas
        const libres = cerca.filter(a => !luces.some(l => l.userData.ancla === a));
        for (const l of luces) if (!cerca.includes(l.userData.ancla)) { l.userData.ancla = libres.shift() || null; l.userData.sube = 0; if (l.userData.ancla) l.position.copy(l.userData.ancla); }
      }
      for (const l of luces) {
        l.userData.sube = Math.min(1, (l.userData.sube ?? 0) + dt * 1.5);
        const a = l.userData.ancla;
        l.intensity = a ? (a.baja ? 9 : 95) * k * l.userData.sube : 0;
        if (a) l.distance = a.baja ? 8 : 30;
      }
    },
  };
}
