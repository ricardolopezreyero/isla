// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de servicios: lo que está vivo en los patios y cuartos de máquinas. Las máquinas, sus tubos y sus celosías ya están puestas (son
// objetos y modelos: herramientas/estudio/servicios_redes.py y azoteas.py); aquí sólo giran los ventiladores, zumba lo que zumba (de cerca) y las
// puertas cerradas no se dejan atravesar. Todos los ventiladores son UN dibujo, y sólo se dibujan los que están a menos de 16 m.
// Las anclas `aspas`, `zumba` y `puerta_servicio` vienen en modelos/indice.json. Prueba: herramientas/pruebas/servicios.cjs
import * as THREE from 'three';
import { anclasMundo } from '../nucleo/anclas.js';
import { material } from '../materiales/materiales.js';

const RADIO = 16, RITMO = 13, PUERTAS = 4;                      // m · radianes por segundo · puertas con choque a la vez

/** Rotor de siete palas curvas, de radio 1, en el plano XZ (eje +Y). */
function rotor() {
  const p = [], n = 7, s = 5;
  const punto = (k, i, orilla) => { const r = 0.16 + 0.80 * i / s, a = k * Math.PI * 2 / n + 0.22 * i / s + orilla * (0.34 - 0.06 * i / s); return [Math.cos(a) * r, orilla * 0.13 - 0.06, Math.sin(a) * r]; };
  for (let k = 0; k < n; k++) for (let i = 0; i < s; i++) { const a = punto(k, i, 0), b = punto(k, i + 1, 0), c = punto(k, i + 1, 1), d = punto(k, i, 1); p.push(...a, ...b, ...c, ...a, ...c, ...d, ...a, ...c, ...b, ...a, ...d, ...c); }
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, b = a + Math.PI / 4; p.push(0, 0.08, 0, Math.cos(b) * 0.17, 0.05, Math.sin(b) * 0.17, Math.cos(a) * 0.17, 0.05, Math.sin(a) * 0.17); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(p.length / 3 * 2), 2)); g.computeVertexNormals(); return g;
}

export async function monta(mundo) {
  const aspas = await anclasMundo('aspas'), zumban = await anclasMundo('zumba'), puertas = await anclasMundo('puerta_servicio');
  const tope = { alta: 40, media: 24, baja: 10 }[mundo.calidad.nombre] ?? 24;
  const im = new THREE.InstancedMesh(rotor(), material('negro'), tope); im.count = 0; im.visible = false; im.frustumCulled = false; im.name = 'aspas'; mundo.escena.add(im);
  const m = new THREE.Matrix4(), giro = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), frentes = aspas.map(a => new THREE.Quaternion().setFromAxisAngle(Y, -THREE.MathUtils.degToRad(a.rumbo)).multiply(a.eje === 'z' ? new THREE.Quaternion() : new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -Math.PI / 2)));
  const tam = aspas.map(a => new THREE.Vector3(a.r * 0.96, a.r * 0.96, a.r * 0.96)), q = new THREE.Quaternion(), hondo = aspas.map((a, i) => a.pos.clone().addScaledVector(new THREE.Vector3(0, 1, 0).applyQuaternion(frentes[i]), -0.045));
  const cerca = new Int32Array(tope), lejos = new Float32Array(tope); let n = 0, espera = 0;

  // Puertas: una caja por hoja cerrada, sólo de las que se tienen enfrente
  const choques = [], abiertas = new Set(), mia = [], hojas = new Map(), abajo = new THREE.Matrix4().makeTranslation(0, -900, 0), uno = new THREE.Vector3(1, 1, 1);
  const medida = a => `${a.ancho}x${a.alto}`;
  for (const a of puertas) if (!hojas.has(medida(a))) {                              // un molde por medida: el choque no admite escalas disparejas
    const antes = mundo.colisiones.copias.length; mundo.colisiones.agregaModelo([new THREE.BoxGeometry(a.ancho, a.alto, 0.08).translate(0, a.alto / 2, 0)], [abajo], 'servicios'); hojas.set(medida(a), mundo.colisiones.copias[antes].bvh);
  }
  const moldes = mundo.colisiones.copias.filter(c => c.de === 'servicios');
  for (let i = 0; i < PUERTAS && moldes.length; i++) { const c = moldes[i] || { ...moldes[0], m: abajo.clone(), inv: abajo.clone().invert() }; if (!moldes[i]) mundo.colisiones.copias.push(c); choques.push(c); }
  function ponChoque(c, a) {
    if (!a) { c.r = 0; c.x = 1e9; return; }
    c.bvh = hojas.get(medida(a)); c.m.compose(a.pos, q.setFromAxisAngle(Y, -THREE.MathUtils.degToRad(a.rumbo)), uno); c.inv.copy(c.m).invert(); c.k = 1; c.x = a.pos.x; c.z = a.pos.z; c.r = 2.2;
  }
  for (const c of choques) { ponChoque(c, null); mia.push(-1); }

  return {
    aspas, puertas, im,
    fuentes: zumban.map(a => ({ pos: a.pos, tipo: a.tipo, vol: a.vol, radio: a.radio })),       // las recoge capa_sonido
    /** Una puerta de servicio se abrió o se cerró (lo avisa objetos/usos_obras.js con el lugar donde está). */
    puerta(pos, abierta) { puertas.forEach((a, i) => { if (a.pos.distanceToSquared(pos) < 2.2) { if (abierta) abiertas.add(i); else abiertas.delete(i); } }); espera = 0; },
    abierta: i => abiertas.has(i),
    actualiza(dt, t) {
      const cam = mundo.camara.position;
      if ((espera -= dt) <= 0) {
        espera = 0.35; n = 0;
        for (let i = 0; i < aspas.length; i++) {
          const d = aspas[i].pos.distanceToSquared(cam); if (d > RADIO * RADIO) continue;
          let j = n < tope ? n++ : lejos[tope - 1] > d ? tope - 1 : -1; if (j < 0) continue;
          for (; j > 0 && lejos[j - 1] > d; j--) { lejos[j] = lejos[j - 1]; cerca[j] = cerca[j - 1]; }
          lejos[j] = d; cerca[j] = i;
        }
        im.count = n; im.visible = n > 0;
        let k = 0;
        for (let i = 0; i < puertas.length && k < choques.length; i++) if (!abiertas.has(i) && puertas[i].pos.distanceToSquared(mundo.jugador.pos) < 64) { if (mia[k] !== i) { ponChoque(choques[k], puertas[i]); mia[k] = i; } k++; }
        for (; k < choques.length; k++) if (mia[k] !== -1) { ponChoque(choques[k], null); mia[k] = -1; }
      }
      if (!n) return;
      for (let k = 0; k < n; k++) { const i = cerca[k]; giro.setFromAxisAngle(Y, i * 2.4 + t * RITMO * (0.92 + (i * 7 % 5) * 0.04)); im.setMatrixAt(k, m.compose(hondo[i], q.copy(frentes[i]).multiply(giro), tam[i])); }
      im.instanceMatrix.needsUpdate = true;
    },
  };
}
