// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de espejos: cada espejo que un modelo declara (ancla `espejo`: baños, lobby, restaurante, entradas) refleja
// de verdad cuando el visitante se acerca. Dibujar un reflejo es volver a dibujar el mundo, así que sólo los
// espejos más cercanos y de frente están «vivos»; los demás conservan su material de espejo normal. Los de otro piso no cuentan
// (hay losa en medio), y en los yates, con un baño junto al otro, sólo los del cuarto donde uno está o a cuya puerta se asoma.
// De dos, gana el que se está viendo, y en los de tres hojas (`triple`), el del centro.
// En la tienda de ropa verse es lo principal: ahí se prenden hasta tres (las tres hojas de un espejo de sastre) y uno en el celular.
// El cuerpo del visitante (capa de dibujo 1) sí sale en el reflejo aunque vaya en primera persona.
//   ?espejo=prueba  pone un espejo de cuerpo entero frente al punto de llegada (para revisar)
import * as THREE from 'three';
import { Espejo } from './espejo.js';
import { anclasMundo, indiceModelos, aLocal, cuartoEn } from '../nucleo/anclas.js';
import { CAPA_CUERPO } from '../gente/capa_yo.js';

const ALCANCE = 11;          // metros: más lejos, el espejo no gasta
const PUERTA = 2.6;          // metros: desde la puerta de un baño de yate ya se ve su espejo
const _l = {}, _p = new THREE.Vector3(), _v = new THREE.Vector3();

export async function monta(mundo) {
  const nivel = mundo.calidad.nombre, baja = nivel === 'baja', vivos = baja ? 0 : nivel === 'media' ? 1 : 2, enTienda = baja ? 1 : 3;      // cuántos se prenden a la vez: en la isla y en la tienda
  const idx = await indiceModelos();
  const espejos = (await anclasMundo('espejo')).map(a => {
    const e = { pos: a.pos, frente: a.frente, ancho: a.ancho || 0.9, alto: a.alto || 1.8, pieza: a.pieza, triple: !!a.triple, cuartos: null, cuarto: -1 };
    if (/^yate/.test(a.modelo)) { e.cuartos = idx[a.modelo].anclas.cuarto; e.cuarto = cuartoEn(e.cuartos, aLocal(a.pieza, _p.copy(a.pos).addScaledVector(a.frente, 0.4), _l), 0.15); }
    return e;
  });
  const cristales = [];
  for (let i = 0; i < Math.max(vivos, enTienda); i++) {
    const c = new Espejo({ tope: nivel === 'alta' ? 1800 : baja ? 900 : 1400, muestras: baja ? 0 : 4, capas: 1 << CAPA_CUERPO });
    c.visible = false; c.name = 'Espejo vivo';
    mundo.escena.add(c);
    cristales.push(c);
  }
  const api = {
    espejos,
    /** Otra capa puede declarar un espejo: pos (centro, Vector3), rumbo en grados (hacia dónde mira), ancho y alto. */
    agrega({ pos, rumbo = 0, ancho = 0.9, alto = 1.8 }) {
      const r = THREE.MathUtils.degToRad(rumbo);
      espejos.push({ pos: pos.clone(), frente: new THREE.Vector3(Math.sin(r), 0, -Math.cos(r)), ancho, alto });
    },
    actualiza(dt) {
      if (prueba && mundo.reloj.t > 0.5) {                            // espejo de cuerpo entero frente al visitante
        prueba = false;
        const j = mundo.jugador, r = j.rumbo;
        api.agrega({ pos: new THREE.Vector3(j.pos.x + Math.sin(r) * 2.6, j.pos.y + 1.1, j.pos.z - Math.cos(r) * 2.6), rumbo: THREE.MathUtils.radToDeg(r) + 180, ancho: 1.4, alto: 2.2 });
      }
      espera -= dt;
      if (espera > 0) return;
      espera = 0.2;
      const cam = mundo.camara.position, tienda = !!mundo.capas.tienda?.dentro, tope = tienda ? enTienda : vivos, alcance = tienda && baja ? 6 : ALCANCE;
      cerca.length = 0; mundo.camara.getWorldDirection(_v);
      if (tope) for (const e of espejos) {
        const dx = cam.x - e.pos.x, dy = cam.y - e.pos.y, dz = cam.z - e.pos.z, d2 = dx * dx + dy * dy + dz * dz;
        if (d2 > alcance * alcance || Math.abs(dy) > 1.9 + e.alto / 2) continue;
        if (e.cuartos && d2 > PUERTA * PUERTA && cuartoEn(e.cuartos, aLocal(e.pieza, cam, _l)) !== e.cuarto) continue;
        const delante = (dx * e.frente.x + dz * e.frente.z) / Math.sqrt(d2 + 1e-6);
        if (delante < 0.12) continue;
        const detras = dx * _v.x + dz * _v.z > 0.5;                       // queda a la espalda
        cerca.push([d2 / (0.3 + delante) * (e.triple ? 0.3 : 1) * (detras ? 6 : 1), e]);
      }
      cerca.sort((a, b) => a[0] - b[0]);
      cristales.forEach((c, i) => {
        const e = i < tope ? cerca[i]?.[1] : null;
        c.visible = !!e;
        if (!e || c.userData.de === e) return;
        c.userData.de = e;
        c.position.copy(e.pos).addScaledVector(e.frente, 0.02);
        c.rotation.set(0, Math.atan2(e.frente.x, e.frente.z), 0);
        c.scale.set(e.ancho, e.alto, 1);
      });
    },
  };
  let espera = 0; const cerca = [];
  let prueba = mundo.q.get('espejo') === 'prueba';
  return api;
}
