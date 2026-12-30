// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de brisa: en la isla manda la brisa. El aire acondicionado existe, pero central, callado y escondido (docs/19): no se ve
// un solo aparato en los cuartos y sólo ayuda cuando el viento descansa. Lo que se ve son ventiladores de
// techo de teca que giran despacio (anclas `ventilador`), celosías sobre las puertas y visillos que se mecen (eso lo hace
// el material `velo`). Aquí se dibujan sólo los ventiladores cercanos: 800 cuartos cuestan lo que cuestan seis.
import * as THREE from 'three';
import { anclasMundo } from '../nucleo/anclas.js';
import { cargaModelo } from '../nucleo/modelos.js';

const RADIO = 26, RITMO = 1.9;                                 // m · radianes por segundo (18 vueltas por minuto)

export async function monta(mundo) {
  const anclas = await anclasMundo('ventilador');
  if (!anclas.length) return { ventiladores: 0, actualiza() {} };
  const partes = await cargaModelo('ventilador'), tope = { alta: 8, media: 6, baja: 4 }[mundo.calidad.nombre] ?? 6;
  const grupo = new THREE.Group(); grupo.name = 'ventiladores'; mundo.escena.add(grupo);
  const hace = ({ geo, mat }) => {
    const im = new THREE.InstancedMesh(geo, mat, tope);
    im.count = 0; im.frustumCulled = false; im.receiveShadow = true; im.visible = false; grupo.add(im);
    return im;
  };
  const fijas = partes.base.map(hace), giran = partes.det.map(hace);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), uno = new THREE.Vector3(1, 1, 1), Y = new THREE.Vector3(0, 1, 0);
  const fase = anclas.map((a, i) => (Math.imul(i + 1, 2654435761) >>> 0) / 4294967296 * 6.283);
  // Alguien puede apagar uno (capa_usos.js): ése lleva su propio ángulo y pierde vuelo poco a poco, como los de verdad.
  const propios = new Map();                                   // número de ventilador → { prendido, ritmo (0…1), angulo }
  const pasoDe = i => RITMO * (0.9 + 0.2 * (fase[i] % 1));
  let cerca = [], espera = 0, ahora = 0;
  return {
    ventiladores: anclas.length, anclas,
    /** ¿Está girando el ventilador `i`? */
    prendido: i => propios.get(i)?.prendido ?? true,
    /** Prende o apaga el ventilador `i`: arranca y se detiene con inercia. */
    pon(i, si) { let v = propios.get(i); if (!v) propios.set(i, v = { prendido: true, ritmo: 1, angulo: fase[i] + ahora * pasoDe(i) }); v.prendido = !!si; },
    actualiza(dt, t) {
      const cam = mundo.camara.position; ahora = t;
      for (const [i, v] of propios) { v.ritmo += ((v.prendido ? 1 : 0) - v.ritmo) * Math.min(1, dt * (v.prendido ? 0.9 : 0.55)); if (v.ritmo > 0.004) v.angulo += dt * pasoDe(i) * v.ritmo; }
      if ((espera -= dt) <= 0) {
        espera = 0.4;
        cerca = [];
        anclas.forEach((a, i) => {
          const dy = a.pos.y - cam.y;
          if (dy < -0.5 || dy > 4.5) return;                   // el de otro piso no se ve
          const d = a.pos.distanceToSquared(cam);
          if (d < RADIO * RADIO) cerca.push([d, i]);
        });
        cerca = cerca.sort((a, b) => a[0] - b[0]).slice(0, tope).map(x => x[1]);
        for (const im of fijas) {
          cerca.forEach((i, k) => im.setMatrixAt(k, m.makeTranslation(anclas[i].pos.x, anclas[i].pos.y, anclas[i].pos.z)));
          im.count = cerca.length; im.visible = cerca.length > 0; im.instanceMatrix.needsUpdate = true;
        }
      }
      for (const im of giran) {
        cerca.forEach((i, k) => im.setMatrixAt(k, m.compose(anclas[i].pos, q.setFromAxisAngle(Y, propios.get(i)?.angulo ?? fase[i] + t * pasoDe(i)), uno)));
        im.count = cerca.length; im.visible = cerca.length > 0; im.instanceMatrix.needsUpdate = true;
      }
    },
  };
}
