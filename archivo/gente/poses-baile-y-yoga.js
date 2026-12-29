// RLR · Isla La Encantada — Ricardo López Reyero
// Archivado: el baile y el yoga de una sola pose. Desde diciembre de 2026 son gestos (web/mundo/js/gente/gestos.js: baila_*, yoga_*), con pasos de verdad.
// Usaban `apunta`, `_f`, `_l` y `_v` de web/mundo/js/gente/pose.js. No se carga en ninguna parte.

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

