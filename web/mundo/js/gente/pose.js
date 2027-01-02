// RLR · Isla La Encantada — Ricardo López Reyero
// Poses por código para los personajes (sirven para cualquier esqueleto con los huesos de gente.json):
// se le dice a cada hueso hacia dónde debe apuntar en el mundo y se calcula su giro. Se aplican DESPUÉS
// de la animación de cada cuadro, así se suman al respirar del clip «quieto».
import * as THREE from 'three';

const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _d = new THREE.Vector3(), _q = new THREE.Quaternion(), _qp = new THREE.Quaternion(), _qw = new THREE.Quaternion();

/** Busca por nombre los huesos que usan las poses. */
export function huesosDe(obj) {
  const h = {};
  obj.traverse(o => { if (o.isBone) h[o.name] = o; });
  return h;
}

/** Gira `hueso` para que apunte de sí mismo a `hijo` en la dirección `dir` (mundo, unitaria). `peso` 0…1. */
function apunta(hueso, hijo, dir, peso = 1) {
  if (!hueso || !hijo) return;
  hueso.updateWorldMatrix(true, false); hijo.updateWorldMatrix(true, false);
  _a.setFromMatrixPosition(hueso.matrixWorld); _b.setFromMatrixPosition(hijo.matrixWorld);
  _d.subVectors(_b, _a).normalize();
  _q.setFromUnitVectors(_d, dir);
  if (peso < 1) _q.slerp(_qw.identity(), 1 - peso);
  hueso.getWorldQuaternion(_qw);
  _qw.premultiply(_q);
  hueso.parent.getWorldQuaternion(_qp).invert();
  hueso.quaternion.copy(_qp.multiply(_qw));
  hueso.updateWorldMatrix(false, true);
}

const LADOS = [['i', -1], ['d', 1]];
const _f = new THREE.Vector3(), _l = new THREE.Vector3(), _v = new THREE.Vector3(), _m1 = new THREE.Vector3(), _m2 = new THREE.Vector3();

/**
 * Sentado: muslos al frente (un poco abiertos), piernas hacia abajo, manos sobre los muslos.
 * `frente` es hacia dónde mira la persona (mundo, horizontal, unitario). `relajado` recuesta el torso (negativo: se inclina al frente).
 * `cruza`: 1 la derecha sobre la izquierda, −1 al revés · `abre`: qué tan separadas las rodillas · `atras`: los pies metidos bajo la silla.
 */
export function posaSentado(h, frente, peso = 1, relajado = 0, cruza = 0, abre = 0.16, atras = 0) {
  _f.copy(frente); _l.set(-_f.z, 0, _f.x); if (h.falda) abre *= 0.25;                     // derecha de la persona; con falda, las rodillas juntas
  for (const [lado, s] of LADOS) {
    const c = Math.max(0, cruza * s), ot = Math.max(0, -cruza * s);                        // c: esta pierna va encima · ot: es la de abajo
    apunta(h['muslo_' + lado], h['pierna_' + lado], _v.copy(_f).addScaledVector(_l, (abre * (1 - c) - 0.17 * c - (abre - 0.02) * ot) * s).setY(-0.06 + 0.21 * c).normalize(), peso);
    apunta(h['pierna_' + lado], h['pie_' + lado], _v.copy(_f).multiplyScalar(0.12 + 0.5 * Math.max(0, relajado) * (1 - c) - atras + 0.30 * c).addScaledVector(_l, (0.05 - 0.16 * c) * s).setY(-1).normalize(), peso);
    apunta(h['brazo_' + lado], h['antebrazo_' + lado], _v.copy(_f).multiplyScalar(0.30).addScaledVector(_l, 0.20 * s).setY(-1).normalize(), peso);
    apunta(h['antebrazo_' + lado], h['mano_' + lado], _v.copy(_f).addScaledVector(_l, -0.17 * s).setY(-0.47).normalize(), peso);
  }
  if (relajado && h.columna && h.columna1) apunta(h.columna, h.columna1, _v.copy(_f).multiplyScalar((relajado > 0 ? -0.35 : -1.1) * relajado).setY(1).normalize(), peso);
  // quien trae `apoyo` (metros de la mitad del muslo a la palma; lo mide fabrica/web/isla.py del Avatar) descansa la mano justo encima
  if (h.apoyo) for (const [lado, s] of LADOS) {
    _m1.setFromMatrixPosition(h['muslo_' + lado].matrixWorld); _m2.setFromMatrixPosition(h['pierna_' + lado].matrixWorld); _m1.lerp(_m2, 0.58).addScaledVector(_l, -0.015 * s); _m1.y += h.apoyo + (h.falda ? 0.032 : 0);
    alcanza(h['brazo_' + lado], h['antebrazo_' + lado], h['mano_' + lado], _m1, _m2.copy(_l).multiplyScalar(0.7 * s).addScaledVector(_f, -0.7).setY(-0.35), peso);
  }
}

/** Nadando boca abajo: se usa junto con el clip de caminar (patada) y el cuerpo acostado; estira los brazos al frente. */
export function posaNado(h, frente, t, peso = 1) {
  _f.copy(frente); _l.set(-_f.z, 0, _f.x);
  for (const [lado, s] of LADOS) {
    const br = Math.sin(t * 2.4 + (s > 0 ? Math.PI : 0));     // brazada alternada
    apunta(h['brazo_' + lado], h['antebrazo_' + lado], _v.copy(_f).addScaledVector(_l, 0.25 * s + 0.5 * s * Math.max(0, -br)).setY(-0.15 - 0.6 * Math.max(0, br)).normalize(), peso);
    apunta(h['antebrazo_' + lado], h['mano_' + lado], _v.copy(_f).addScaledVector(_l, 0.1 * s).setY(-0.1 - 0.5 * Math.max(0, br)).normalize(), peso);
  }
  if (h.cuello && h.cabeza) apunta(h.cuello, h.cabeza, _v.copy(_f).setY(0.55).normalize(), peso);
}

/**
 * Recostado en un camastro o una cama balinesa. El llamador inclina el cuerpo entero hacia atrás
 * (INCLINA_RECOSTADO); aquí se estiran las piernas, se dejan caer los brazos y se levanta la cabeza.
 */
export const INCLINA_RECOSTADO = -0.82;
export function posaRecostado(h, frente, peso = 1, rodD = 1, rodI = 0) {              // rodD, rodI: qué tan doblada trae cada rodilla
  _f.copy(frente); _l.set(-_f.z, 0, _f.x);
  for (const [lado, s] of LADOS) {
    apunta(h['muslo_' + lado], h['pierna_' + lado], _v.copy(_f).addScaledVector(_l, 0.10 * s).setY(0.04 + 0.30 * (s > 0 ? rodD : rodI)).normalize(), peso);
    apunta(h['pierna_' + lado], h['pie_' + lado], _v.copy(_f).addScaledVector(_l, 0.03 * s).setY(-0.10 - 0.62 * (s > 0 ? rodD : rodI)).normalize(), peso);
    apunta(h['brazo_' + lado], h['antebrazo_' + lado], _v.copy(_f).multiplyScalar(0.80).addScaledVector(_l, 0.26 * s).setY(-0.50).normalize(), peso);
    apunta(h['antebrazo_' + lado], h['mano_' + lado], _v.copy(_f).addScaledVector(_l, -0.22 * s).setY(0.02).normalize(), peso);
  }
  if (h.cuello && h.cabeza) apunta(h.cuello, h.cabeza, _v.copy(_f).multiplyScalar(0.10).setY(1).normalize(), peso);
}

/** Altura de la pelvis sobre el origen del personaje (para saber cuánto bajarlo al sentarse). */
export function altoPelvis(obj, h) {
  if (!h.pelvis) return 0.95;
  obj.updateWorldMatrix(true, true);
  return _a.setFromMatrixPosition(h.pelvis.matrixWorld).y - _b.setFromMatrixPosition(obj.matrixWorld).y;
}

/**
 * La pose limpia: lo que dejó el clip antes de que las poses por código movieran nada. El animador sólo reescribe un hueso cuando su
 * clip cambia; si no se devuelve la pose limpia antes del siguiente cuadro, los giros se van sumando. `limpia`: Float32Array(huesos × 4 + 3).
 */
export function guardaPose(lista, limpia) {
  let k = 0; for (const b of lista) { const q = b.quaternion; limpia[k++] = q.x; limpia[k++] = q.y; limpia[k++] = q.z; limpia[k++] = q.w; }
  const p = lista[0].position; limpia[k++] = p.x; limpia[k++] = p.y; limpia[k] = p.z;
}
export function devuelvePose(lista, limpia) {
  let k = 0; for (const b of lista) { b.quaternion.set(limpia[k], limpia[k + 1], limpia[k + 2], limpia[k + 3]); k += 4; }
  lista[0].position.set(limpia[k], limpia[k + 1], limpia[k + 2]);
}

const _s = new THREE.Vector3(), _u = new THREE.Vector3(), _p = new THREE.Vector3(), _e = new THREE.Vector3(), _qs = new THREE.Quaternion();
/**
 * Lleva la punta de un brazo o una pierna (tres huesos en cadena) hasta `meta` (mundo), doblando el codo o la rodilla hacia `polo`.
 * Si no alcanza, se estira hacia allá sin separarse del cuerpo. `peso` 0…1 lo mezcla con la pose que ya traía.
 */
export function alcanza(raiz, medio, punta, meta, polo, peso = 1) {
  if (!raiz || !medio || !punta || peso <= 0.001) return;
  punta.updateWorldMatrix(true, false);
  _s.setFromMatrixPosition(raiz.matrixWorld); _e.setFromMatrixPosition(medio.matrixWorld); _p.setFromMatrixPosition(punta.matrixWorld);
  const a = _s.distanceTo(_e), b = _e.distanceTo(_p);
  _u.subVectors(meta, _s); const d = Math.min(Math.max(_u.length(), Math.abs(a - b) + 0.03), (a + b) * 0.995); _u.normalize();
  _p.copy(polo).addScaledVector(_u, -polo.dot(_u)); if (_p.lengthSq() < 1e-5) _p.set(0, -1, 0).addScaledVector(_u, _u.y); _p.normalize();
  const c = Math.min(1, Math.max(-1, (a * a + d * d - b * b) / (2 * a * d))), n = Math.sqrt(1 - c * c);
  _e.copy(_u).multiplyScalar(c).addScaledVector(_p, n);                                  // hacia dónde queda el codo (unitario)
  _s.copy(_u).multiplyScalar(d).addScaledVector(_e, -a).normalize();                     // y de ahí, hacia la meta
  apunta(raiz, medio, _e, peso); apunta(medio, punta, _s, peso);
}
/** Gira un hueso alrededor de un eje del mundo, encima de como ya estaba. */
export function giraHueso(hueso, eje, angulo) {
  if (!hueso || !angulo) return;
  hueso.updateWorldMatrix(true, false); hueso.getWorldQuaternion(_qw); _qw.premultiply(_q.setFromAxisAngle(eje, angulo));
  hueso.parent.getWorldQuaternion(_qp).invert(); hueso.quaternion.copy(_qp.multiply(_qw));
}
const _inv = new THREE.Matrix4(), _w = new THREE.Vector3(), _w2 = new THREE.Vector3(), _ej = new THREE.Vector3();
/**
 * Abre los brazos lo justo para que las manos queden por fuera de la ropa que trae: con falda amplia, más; con pantalón, casi nada.
 * `anchos`: lo que midió medida.js. Va después del clip y antes de sentarse o gesticular; quien la usa devuelve la pose limpia en el siguiente cuadro.
 */
export function separaBrazos(obj, h, anchos) {
  h.falda = anchos?.falda; if (!anchos || !h.mano_i || !h.mano_d) return; obj.updateWorldMatrix(true, false); _inv.copy(obj.matrixWorld).invert(); _ej.set(0, 0, 1).transformDirection(obj.matrixWorld);
  for (const [l, s] of LADOS) {
    const mano = h['mano_' + l]; mano.updateWorldMatrix(true, false); _w.setFromMatrixPosition(mano.matrixWorld).applyMatrix4(_inv); if (_w.y > 1.02) continue;
    _w2.setFromMatrixPosition(h['antebrazo_' + l].matrixWorld).applyMatrix4(_inv); _w2.sub(_w).multiplyScalar(-0.5).add(_w); let falta = 0;      // _w: la muñeca · _w2: la punta de los dedos
    for (let n = 0; n < 2; n++) { const p = n ? _w2 : _w, f = Math.min(8, Math.max(0, (p.y - 0.66) / 0.04)), k = Math.min(7, f | 0), a = anchos[k] + (anchos[k + 1] - anchos[k]) * (f - k), z = Math.min(1, Math.abs(p.z) / 0.34); if (a) falta = Math.max(falta, a * Math.sqrt(1 - z * z) + 0.032 - Math.abs(p.x)); }
    if (falta > 0) giraHueso(h['brazo_' + l], _ej, -s * Math.min(0.42, falta / 0.58));
  }
}
/** Pone un hueso con esta orientación del mundo (con `peso`). */
export function orienta(hueso, q, peso = 1) {
  hueso.updateWorldMatrix(true, false); hueso.getWorldQuaternion(_qs); _qs.slerp(q, peso);
  hueso.parent.getWorldQuaternion(_qp).invert(); hueso.quaternion.copy(_qp.multiply(_qs));
}

const _Y = new THREE.Vector3(0, 1, 0);
/**
 * Voltea la cabeza `angulo` radianes alrededor de la vertical (positivo = hacia su izquierda), repartido entre cuello y cabeza.
 */
export function giraCabeza(h, angulo) { giraHueso(h.cuello, _Y, angulo * 0.4); giraHueso(h.cabeza, _Y, angulo * 0.6); }
