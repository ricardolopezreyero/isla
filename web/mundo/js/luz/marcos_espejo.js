// RLR · Isla La Encantada — Ricardo López Reyero
// Los espejos que se cuelgan o se paran donde dice data/mundo.json, sección «espejos» (al cambiarla: python3 herramientas/mundo.py espejos).
// Cada uno: { en, x, y, z, rz, ancho, alto, forma, marco, luz, pie }
//   en     a qué se cuelga: el tipo de pieza ("yate": en todos los yates de ese modelo), el id de una sola, "casa1"…"casa6", "casas" (las seis) o "mundo" (x = este, y = norte). Puede ser una lista.
//   x y z  el centro de la luna en el marco de la pieza (x derecha, y frente, z arriba), pegado al muro · rz: hacia dónde ve, como las anclas de los modelos
//   forma  recto | arco | redondo · marco: un material (laton, bronce, negro, teca…) · luz: resplandor en el muro · pie: se sostiene solo (trae respaldo y base, y no se atraviesa)
// Dónde cabe uno lo dice herramientas/estudio/espejos.py. Aquí se hace la pieza; que refleje lo lleva luz/capa_espejos.js.
import * as THREE from 'three';
import { D, altura } from '../nucleo/datos.js';
import { modeloDe } from '../nucleo/anclas.js';
import { matrizDe } from '../nucleo/modelos.js';
import { Lotes } from '../nucleo/lotes.js';
import { material } from '../materiales/materiales.js';
import { CASAS } from '../edificios/capa_casas.js';
import { FORMA } from './espejo.js';

const PERFIL = [[-0.004, 0.004], [0, 0.020], [0.007, 0.027], [0.026, 0.027], [0.034, 0.019], [0.034, 0]];      // el marco, cortado: [hacia afuera, hacia el frente] (m)
const LUNA = 0.012, GRUESO = 0.055;

/** El contorno de la luna: puntos con su salida (hacia afuera); en las esquinas vivas, un punto por lado. */
function contorno({ ancho, alto, forma }) {
  const w = ancho / 2, h = alto / 2, l = [];
  if (forma === 'redondo') { for (let i = 0; i < 48; i++) { const a = i / 48 * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), n = Math.hypot(c / w, s / h); l.push([c * w, s * h, c / w / n, s / h / n, true]); } return l; }
  l.push([-w, -h, -1, -1], [w, -h, 1, -1]);
  if (forma === 'arco') for (let i = 0; i <= 24; i++) { const a = i / 24 * Math.PI; l.push([Math.cos(a) * w, h - w + Math.sin(a) * w, Math.cos(a), Math.sin(a), true]); }
  else l.push([w, h, 1, 1], [-w, h, -1, 1]);
  return l;
}
function geo(p, n, u, i) {
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex(i); return g;
}
/** Un perfil que da la vuelta al contorno. */
function barrido(l, perfil) {
  const p = [], n = [], u = [], ix = []; let corre = 0;
  for (let k = 0; k < l.length; k++) {
    const a = l[k], b = l[(k + 1) % l.length], dx = b[0] - a[0], dy = b[1] - a[1], largo = Math.hypot(dx, dy), ox = dy / largo, oy = -dx / largo;      // salida del tramo (el contorno va en contra del reloj)
    for (let j = 0; j < perfil.length - 1; j++) {
      const [o0, d0] = perfil[j], [o1, d1] = perfil[j + 1], t = Math.hypot(o1 - o0, d1 - d0), no = -(d1 - d0) / t, nd = (o1 - o0) / t, v = p.length / 3;
      for (const [q, o, d] of [[a, o0, d0], [b, o0, d0], [b, o1, d1], [a, o1, d1]]) { const sx = q[4] ? q[2] : ox, sy = q[4] ? q[3] : oy; p.push(q[0] + q[2] * o, q[1] + q[3] * o, d); n.push(sx * no, sy * no, nd); u.push(corre + (q === b ? largo : 0), o + d); }
      ix.push(v, v + 2, v + 1, v, v + 3, v + 2);
    }
    corre += largo;
  }
  return geo(p, n, u, ix);
}
/** El contorno relleno, a una profundidad; `s` = 1 de frente, −1 de espaldas; `mas` = cuánto crece. */
function lamina(l, d, s = 1, mas = 0) {
  const p = [0, 0, d], n = [0, 0, s], u = [0, 0], ix = [];
  l.forEach((q, k) => { const x = q[0] + q[2] * mas, y = q[1] + q[3] * mas, a = k + 1, b = (k + 1) % l.length + 1; p.push(x, y, d); n.push(0, 0, s); u.push(x, y); s > 0 ? ix.push(0, a, b) : ix.push(0, b, a); });
  return geo(p, n, u, ix);
}
const caja = (x, y, z, px, py, pz) => { const g = new THREE.BoxGeometry(x, y, z); g.translate(px, py, pz); return g; };

/** Las partes de un espejo, con la luna viendo a +z y el centro en el origen. */
function piezas(e) {
  const l = contorno(e), marco = material(e.marco || 'laton'), sal = [{ geo: lamina(l, LUNA), mat: material('espejo') }, { geo: barrido(l, PERFIL), mat: marco }];
  if (e.luz && !e.pie) sal.push({ geo: barrido(l, [[0.040, 0.005], [0.064, 0.005]]), mat: material('luz_indirecta') });
  if (e.pie) {
    const m = 0.034; sal.push({ geo: barrido(l, [[m, 0], [m, -GRUESO]]), mat: marco }, { geo: lamina(l, -GRUESO, -1, m), mat: marco });
    sal.push({ geo: caja(e.ancho + 0.20, 0.05, 0.34, 0, -e.alto / 2 - 0.055, -GRUESO / 2), mat: material(e.base || 'piedra_oscura') });
  }
  return sal;
}

/** A qué piezas del mundo se cuelga: matrices del marco de cada una. */
function lugares(en) {
  const sal = [];
  for (const q of [en].flat()) {
    if (q === 'mundo') sal.push({ id: q, m: new THREE.Matrix4(), mira: 0, suelo: true });
    else if (/^casa/.test(q)) for (const c of CASAS) { if (q === 'casas' || q === c.id) sal.push({ id: c.id, m: matrizDe(c.e, c.n, altura(c.e, c.n), c.mira), mira: c.mira }); }
    else for (const p of D.piezas) if (p.id === q || modeloDe(p) === q) sal.push({ id: p.id, m: matrizDe(p.e, p.n, p.h, p.mira), mira: p.mira, s: modeloDe(p) === 'villa_b' ? -1 : 1 });      // la villa B está al revés que la A
  }
  return sal;
}

/** Los hace y los cuelga. Devuelve los espejos, listos para el vigía. */
export function cuelga(mundo) {
  const lotes = Lotes.de(mundo), sal = [], uno = new THREE.Vector3(1, 1, 1), Y = new THREE.Vector3(0, 1, 0);
  for (const e of D.espejos) {
    const ms = [];
    for (const { id, m, mira, s = 1, suelo } of lugares(e.en)) {
      const r = (mira - (e.rz || 0) * s) * Math.PI / 180, pos = new THREE.Vector3(e.x * s, e.z, -e.y).applyMatrix4(m), frente = new THREE.Vector3(Math.sin(r), 0, -Math.cos(r));
      if (suelo) pos.y += altura(e.x, e.y);
      ms.push(new THREE.Matrix4().compose(pos, new THREE.Quaternion().setFromAxisAngle(Y, Math.atan2(frente.x, frente.z)), uno));
      sal.push({ pos: pos.clone().addScaledVector(frente, LUNA), frente, ancho: e.ancho, alto: e.alto, forma: FORMA[e.forma] || 0, de: id, nuevo: true });
    }
    if (!ms.length) { console.warn('[espejos] no hay dónde colgar', e.en); continue; }
    lotes.agrega(piezas(e), ms, { sombra: !!e.pie });
    if (e.pie) { const g = caja(e.ancho + 0.1, e.alto + 0.1, GRUESO + 0.06, 0, 0, -GRUESO / 2); mundo.colisiones.agregaModelo([g], ms, 'espejos'); g.dispose(); }
  }
  return sal;
}
