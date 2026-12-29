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

const _f = new THREE.Vector3(), _l = new THREE.Vector3(), _v = new THREE.Vector3();

/**
 * Sentado: muslos al frente (un poco abiertos), piernas hacia abajo, manos sobre los muslos.
 * `frente` es hacia dónde mira la persona (mundo, horizontal, unitario). `relajado` 0…1 recuesta el torso.
 */
export function posaSentado(h, frente, peso = 1, relajado = 0) {
  _f.copy(frente); _l.set(-_f.z, 0, _f.x);                     // derecha de la persona
  for (const [lado, s] of [['i', -1], ['d', 1]]) {
    apunta(h['muslo_' + lado], h['pierna_' + lado], _v.copy(_f).addScaledVector(_l, 0.16 * s).setY(-0.06).normalize(), peso);
    apunta(h['pierna_' + lado], h['pie_' + lado], _v.copy(_f).multiplyScalar(0.12 + 0.5 * relajado).addScaledVector(_l, 0.05 * s).setY(-1).normalize(), peso);
    apunta(h['brazo_' + lado], h['antebrazo_' + lado], _v.copy(_f).multiplyScalar(0.30).addScaledVector(_l, 0.20 * s).setY(-1).normalize(), peso);
    apunta(h['antebrazo_' + lado], h['mano_' + lado], _v.copy(_f).addScaledVector(_l, -0.17 * s).setY(-0.47).normalize(), peso);
  }
  if (relajado > 0 && h.columna && h.columna1) apunta(h.columna, h.columna1, _v.copy(_f).multiplyScalar(-0.35 * relajado).setY(1).normalize(), peso);
}

/** Nadando boca abajo: se usa junto con el clip de caminar (patada) y el cuerpo acostado; estira los brazos al frente. */
export function posaNado(h, frente, t, peso = 1) {
  _f.copy(frente); _l.set(-_f.z, 0, _f.x);
  for (const [lado, s] of [['i', -1], ['d', 1]]) {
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
export function posaRecostado(h, frente, peso = 1) {
  _f.copy(frente); _l.set(-_f.z, 0, _f.x);
  for (const [lado, s] of [['i', -1], ['d', 1]]) {
    apunta(h['muslo_' + lado], h['pierna_' + lado], _v.copy(_f).addScaledVector(_l, 0.10 * s).setY(s > 0 ? 0.20 : 0.04).normalize(), peso);
    apunta(h['pierna_' + lado], h['pie_' + lado], _v.copy(_f).addScaledVector(_l, 0.03 * s).setY(s > 0 ? -0.42 : -0.10).normalize(), peso);
    apunta(h['brazo_' + lado], h['antebrazo_' + lado], _v.copy(_f).multiplyScalar(0.80).addScaledVector(_l, 0.26 * s).setY(-0.50).normalize(), peso);
    apunta(h['antebrazo_' + lado], h['mano_' + lado], _v.copy(_f).addScaledVector(_l, -0.22 * s).setY(0.02).normalize(), peso);
  }
  if (h.cuello && h.cabeza) apunta(h.cuello, h.cabeza, _v.copy(_f).multiplyScalar(0.10).setY(1).normalize(), peso);
}

/** Bailando: brazos arriba que suben y bajan a destiempo (el llamador mece y hace rebotar el cuerpo). */
export function posaBaile(h, frente, t, fase = 0) {
  _f.copy(frente); _l.set(-_f.z, 0, _f.x);
  for (const [lado, s] of [['i', -1], ['d', 1]]) {
    const a = Math.sin(t * 3.1 + fase + (s > 0 ? 1.9 : 0)), b = Math.sin(t * 6.2 + fase * 1.7 + s);
    apunta(h['brazo_' + lado], h['antebrazo_' + lado], _v.copy(_l).multiplyScalar(s * (0.9 - 0.25 * a)).addScaledVector(_f, 0.35).setY(0.15 + 0.55 * a).normalize());
    apunta(h['antebrazo_' + lado], h['mano_' + lado], _v.copy(_l).multiplyScalar(s * 0.2 * b).addScaledVector(_f, 0.3).setY(0.95 + 0.2 * a).normalize());
  }
}

/** Yoga al amanecer: brazos estirados sobre la cabeza, palmas juntas. */
export function posaYoga(h, frente, t = 0) {
  _f.copy(frente); _l.set(-_f.z, 0, _f.x);
  const resp = Math.sin(t * 0.7) * 0.03;
  for (const [lado, s] of [['i', -1], ['d', 1]]) {
    apunta(h['brazo_' + lado], h['antebrazo_' + lado], _v.copy(_l).multiplyScalar(s * (0.22 + resp)).setY(1).normalize());
    apunta(h['antebrazo_' + lado], h['mano_' + lado], _v.copy(_l).multiplyScalar(-s * 0.20).setY(1).normalize());
  }
}

/** Altura de la pelvis sobre el origen del personaje (para saber cuánto bajarlo al sentarse). */
export function altoPelvis(obj, h) {
  if (!h.pelvis) return 0.95;
  obj.updateWorldMatrix(true, true);
  return _a.setFromMatrixPosition(h.pelvis.matrixWorld).y - _b.setFromMatrixPosition(obj.matrixWorld).y;
}

const _Y = new THREE.Vector3(0, 1, 0);
/**
 * Voltea la cabeza `angulo` radianes alrededor de la vertical (positivo = hacia su izquierda), repartido entre cuello
 * y cabeza. `reposo` trae el giro de reposo de los huesos que el clip no anima, para no acumular giros cuadro a cuadro.
 */
export function giraCabeza(h, angulo, reposo) {
  for (const [n, k] of [['cuello', 0.4], ['cabeza', 0.6]]) {
    const b = h[n];
    if (!b) continue;
    if (reposo?.[n]) b.quaternion.copy(reposo[n]);
    b.updateWorldMatrix(true, false);
    b.getWorldQuaternion(_qw);
    _qw.premultiply(_q.setFromAxisAngle(_Y, angulo * k));
    b.parent.getWorldQuaternion(_qp).invert();
    b.quaternion.copy(_qp.multiply(_qw));
    b.updateWorldMatrix(false, true);
  }
}
