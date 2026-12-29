// RLR · Isla La Encantada — Ricardo López Reyero
// El carácter que se ve: dos personas con la misma ropa no caminan igual, ni se paran igual, ni ven para el mismo lado.
// Sale de su ficha del censo (carácter, ánimo de hoy, edad, qué tan sociable es) y se nota en cuatro cosas:
//   1 · cómo camina: qué tanto mueve los brazos y la cadera, si rebota, si va encorvado o con la barbilla en alto, y a qué paso
//   2 · cómo está quieto: respira, se mece, ladea la cabeza, trae los hombros sueltos o apretados
//   3 · a dónde mira: voltea solo, ve a quien pasa, sostiene la mirada o la baja (los ojos llegan antes que la cabeza)
//   4 · sus manías: los gestos que repite, y cada cuánto (los usa vida.js)
// Para cambiar cómo es un carácter se toca un renglón de CARACTERES; nada más.
import * as THREE from 'three';
import { giraHueso } from './pose.js';
import { gesto as cara } from './molde_gente.js';

/*
  paso      qué tan rápido anda (1 = normal) · brazos  cuánto los mueve · cadera  cuánto la menea · bote  si rebota al andar
  torso     inclinación (+ encorvado, − erguido) · barba  (+ mira al piso, − barbilla en alto) · hombros (+ apretados, − sueltos)
  amplio    tamaño de sus gestos · prisa  rapidez de sus gestos · inquieto  cada cuánto cambia de idea · miron  cuánto voltea a ver
  sonrisa   la que trae puesta · manias  lo suyo
*/
const CARACTERES = {
  alegre:     { paso: 1.05, brazos: 1.35, cadera: 0.7, bote: 1.0, torso: -0.03, barba: -0.05, hombros: -0.02, amplio: 1.15, prisa: 1.08, inquieto: 1.2, miron: 1.1, sonrisa: 0.45, manias: ['tararea', 'saluda', 'rie', 'baila_poquito', 'saluda_dos', 'choca_puno'] },
  entusiasta: { paso: 1.14, brazos: 1.55, cadera: 0.5, bote: 1.5, torso: 0.02, barba: -0.06, hombros: 0.0, amplio: 1.3, prisa: 1.22, inquieto: 1.6, miron: 1.4, sonrisa: 0.5, manias: ['victoria', 'senala_alla', 'foto_celular', 'se_frota_manos', 'mira_alla', 'aplaude'] },
  bromista:   { paso: 1.02, brazos: 1.45, cadera: 0.8, bote: 0.9, torso: -0.02, barba: -0.03, hombros: -0.03, amplio: 1.3, prisa: 1.12, inquieto: 1.35, miron: 1.3, sonrisa: 0.4, manias: ['carcajada', 'baila_poquito', 'saludo_militar', 'susurra', 'rie_tapado', 'chifla'] },
  sereno:     { paso: 0.88, brazos: 0.75, cadera: 0.35, bote: 0.2, torso: -0.03, barba: 0.0, hombros: -0.05, amplio: 0.85, prisa: 0.8, inquieto: 0.6, miron: 0.7, sonrisa: 0.25, manias: ['respira_hondo', 'manos_atras', 'mira_arriba', 'se_acomoda_manga', 'siente_brisa'] },
  formal:     { paso: 0.98, brazos: 0.55, cadera: 0.15, bote: 0.1, torso: -0.05, barba: -0.04, hombros: 0.02, amplio: 0.75, prisa: 0.92, inquieto: 0.7, miron: 0.7, sonrisa: 0.12, manias: ['se_acomoda_manga', 've_reloj', 'se_sacude_ropa', 'se_ajusta_cuello', 'reverencia'] },
  curioso:    { paso: 0.94, brazos: 0.95, cadera: 0.35, bote: 0.5, torso: 0.04, barba: -0.02, hombros: 0.0, amplio: 1.0, prisa: 1.05, inquieto: 1.4, miron: 1.9, sonrisa: 0.25, manias: ['mira_alla', 'se_asoma', 'mira_arriba', 'piensa', 'foto_celular', 'en_cuclillas:6'] },
  reservado:  { paso: 0.97, brazos: 0.5, cadera: 0.15, bote: 0.15, torso: 0.05, barba: 0.10, hombros: 0.05, amplio: 0.6, prisa: 0.95, inquieto: 0.8, miron: 0.55, sonrisa: 0.05, manias: ['se_soba_brazo', 'se_acomoda_pelo', 've_celular:6', 'mira_piso', 'se_acomoda_manga'] },
  cansado:    { paso: 0.80, brazos: 0.6, cadera: 0.25, bote: 0.0, torso: 0.09, barba: 0.12, hombros: -0.07, amplio: 0.7, prisa: 0.75, inquieto: 0.7, miron: 0.45, sonrisa: 0.0, manias: ['bosteza', 'se_talla_ojos', 'estira_cuello', 'suspira', 'se_estira', 'se_seca_frente'] },
  soñador:    { paso: 0.85, brazos: 0.9, cadera: 0.5, bote: 0.4, torso: -0.01, barba: -0.10, hombros: -0.03, amplio: 1.0, prisa: 0.82, inquieto: 0.7, miron: 0.9, sonrisa: 0.3, manias: ['mira_arriba', 'siente_brisa', 'suspira', 'tararea', 'huele_flor'] },
  nostálgico: { paso: 0.84, brazos: 0.7, cadera: 0.25, bote: 0.1, torso: 0.04, barba: 0.06, hombros: -0.04, amplio: 0.8, prisa: 0.8, inquieto: 0.6, miron: 0.7, sonrisa: 0.05, manias: ['suspira', 'mano_corazon', 'a_ver_el_mar:7', 've_celular:7', 'mira_alla'] },
  gruñón:     { paso: 1.04, brazos: 0.7, cadera: 0.1, bote: 0.1, torso: 0.05, barba: 0.05, hombros: 0.06, amplio: 1.05, prisa: 1.05, inquieto: 1.0, miron: 0.8, sonrisa: -0.1, manias: ['niega', 've_reloj', 'desespera', 'manos_cintura:5', 'se_rasca_nuca', 'resopla'] },
  apasionado: { paso: 1.06, brazos: 1.3, cadera: 0.75, bote: 0.5, torso: -0.05, barba: -0.07, hombros: 0.0, amplio: 1.45, prisa: 1.1, inquieto: 1.2, miron: 1.1, sonrisa: 0.25, manias: ['mano_corazon', 'manda_beso', 'beso_chef', 'palmas_arriba', 'siente_brisa'] },
};
// El ánimo de hoy pesa encima del carácter: [cómo dice su ficha, qué cambia, qué manías agrega]
const ANIMOS = [
  [/de malas|molest|irritad|discuti/, { sonrisa: -0.3, hombros: 0.05, inquieto: 1.2, miron: 0.7 }, ['resopla', 'brazos_cruzados:9', 'niega', 'desespera']],
  [/cansad|sueño|turno largo|mucho trabajo/, { paso: 0.9, torso: 0.04, sonrisa: -0.1, bote: 0.4 }, ['bosteza', 'se_talla_ojos', 'suspira']],
  [/nost[aá]lg|melanc|pensativ/, { paso: 0.92, barba: 0.04, inquieto: 0.8 }, ['suspira', 'mira_alla', 'a_ver_el_mar:8']],
  [/celebrando|euf[oó]ric|radiante|gran noticia/, { paso: 1.05, bote: 1.5, amplio: 1.15, inquieto: 1.2, sonrisa: 0.25 }, ['victoria', 'baila_poquito', 'rie', 'manos_cara']],
  [/preocup/, { paso: 1.06, hombros: 0.05, sonrisa: -0.15, inquieto: 1.35 }, ['ve_celular:8', 'habla_telefono:10', 'se_rasca_nuca', 've_reloj', 'se_talla_ojos']],
  [/hambre/, { inquieto: 1.1 }, ['soba_panza', 've_reloj', 'huele_rico']],
  [/asolead|quem[oó]/, { torso: 0.02 }, ['se_abanica', 'se_seca_frente', 'se_tapa_sol', 'se_soba_brazo']],
  [/masaje|en paz|tranquil|liger|sin prisa/, { paso: 0.93, hombros: -0.04, prisa: 0.88, inquieto: 0.8 }, ['respira_hondo', 'siente_brisa', 'se_estira']],
  [/ganas de platicar|conocer gente/, { miron: 1.4, sonrisa: 0.12 }, ['saluda', 'mira_alrededor', 'saluda_dos']],
];
const SUMA = new Set(['torso', 'barba', 'hombros', 'sonrisa']), COMUN = CARACTERES.sereno;

/** Lee la ficha de alguien y arma su manera de moverse (una vez por persona). */
export function caracterDe(p, k) {
  const nombre = Object.keys(CARACTERES).find(n => n.slice(0, 4) === (p?.caracter || '').slice(0, 4)) || 'sereno', base = CARACTERES[nombre] || COMUN;
  const z = i => { const x = Math.sin((k + 1) * 127.1 + i * 311.7) * 43758.5453; return x - Math.floor(x); }, c = { ...base, nombre, manias: base.manias.slice() };      // z: su propia suerte, siempre la misma
  if (p) {
    for (const [re, cambia, mas] of ANIMOS) if (re.test(p.animo || '')) { for (const q in cambia) c[q] = SUMA.has(q) ? c[q] + cambia[q] : c[q] * cambia[q]; c.manias.push(...mas); break; }
    if (p.edad > 58) { const v = Math.min(1, (p.edad - 58) / 20); c.paso *= 1 - 0.16 * v; c.torso += 0.06 * v; c.bote *= 1 - 0.7 * v; c.prisa *= 1 - 0.12 * v; }
    if (p.edad < 28) { c.paso *= 1.03; c.brazos *= 1.1; }
    if (p.sexo === 'f') c.cadera *= 1.45; else c.brazos *= 1.05;
    c.amplio *= 0.88 + 0.24 * (p.entusiasmo ?? 0.5); c.social = p.sociable ?? 0.6;
    if (p.rol === 'equipo') { c.torso = Math.min(c.torso, 0.01) - 0.02; c.sonrisa = Math.max(0.15, c.sonrisa); c.bote *= 0.6; }              // de turno, más derechos
  } else c.social = 0.6;
  c.paso *= 0.96 + 0.08 * z(1); c.brazos *= 0.85 + 0.3 * z(2); c.ladea = (z(3) - 0.5) * 0.14; c.aire = 0.20 + 0.10 * z(4); c.fase = z(5) * 40; c.zurdo = z(6) < 0.12;       // uno de cada ocho es zurdo
  c.manias = c.manias.filter((_, i) => i < 3 || z(10 + i) < 0.7);
  return c;
}

const _ex = new THREE.Vector3(), _ey = new THREE.Vector3(0, 1, 0), _ez = new THREE.Vector3(), _a = new THREE.Vector3(), _b = new THREE.Vector3(), _q = new THREE.Quaternion();
const en = (h, v) => { h.updateWorldMatrix(true, false); return v.setFromMatrixPosition(h.matrixWorld); };

/** El cuerpo con su carácter. Va después del clip y antes de sentarse o gesticular. `anda` 0…1: qué tanto va caminando. */
export function encarna(o, t, anda) {
  const c = o.car, h = o.huesos, f = t + c.fase; o.obj.updateWorldMatrix(true, false); o.obj.getWorldQuaternion(_q); _ex.set(-1, 0, 0).applyQuaternion(_q); _ez.set(0, 0, 1).applyQuaternion(_q);
  let ladea = c.ladea, torso = c.torso, mece = 0;
  if (anda > 0.05) {
    const sep = (en(h.mano_d, _a).sub(en(h.mano_i, _b)).dot(_ez)) / 0.5, brazo = (c.brazos - 1) * sep * 0.42 * anda;      // los brazos: más o menos de lo que trae el clip
    giraHueso(h.brazo_d, _ex, brazo); giraHueso(h.brazo_i, _ex, -brazo);
    const pies = en(h.pie_d, _a).sub(en(h.pie_i, _b)), menea = THREE.MathUtils.clamp(pies.y * c.cadera * 0.62, -0.10, 0.10) * anda, junta = Math.max(0, 1 - Math.abs(pies.dot(_ez)) / 0.55);
    giraHueso(h.pelvis, _ez, menea); giraHueso(h.muslo_d, _ez, -menea); giraHueso(h.muslo_i, _ez, -menea); giraHueso(h.columna, _ez, -menea * 1.5);
    h.pelvis.position.y += c.bote * 0.016 * junta * anda; torso += (c.paso - 1) * 0.12 * anda; ladea *= 1 - 0.5 * anda;
  }
  const quieto = 1 - anda; mece = quieto * (Math.sin(f * 0.43) * 0.6 + Math.sin(f * 0.19 + 2) * 0.4);
  const aire = Math.sin(f * c.aire * 6.283);
  giraHueso(h.columna, _ex, -(torso * 0.6)); giraHueso(h.columna, _ez, mece * 0.016);
  giraHueso(h.columna2, _ex, -(torso * 0.4) + aire * 0.013);
  const hombro = c.hombros + aire * 0.012; giraHueso(h.clavicula_d, _ez, -hombro); giraHueso(h.clavicula_i, _ez, hombro);
  giraHueso(h.cabeza, _ex, torso * 0.7 - c.barba); giraHueso(h.cabeza, _ez, ladea - mece * 0.02);
}

// ── A dónde mira ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
const OJOS = { mira_x: 0, mira_y: 0 }, vuelta = a => Math.atan2(Math.sin(a), Math.cos(a));
const az = o => (o.az2 = (Math.imul(o.az2 ?? (o.k + 3) * 6151, 1664525) + 1013904223) >>> 0) / 4294967296;
/**
 * La mirada: el visitante si le habla, quien está hablando si platica, y si no, lo que se le antoje (alguien que pasa, el piso, el cielo).
 * `frente`: hacia dónde ve su cuerpo. `rumboA`: dónde está el visitante. `cerca`: quienes andan alrededor. Deja el giro en o.va y lo sube o baja en o.vb.
 */
export function mirada(o, frente, rumboA, dt, tope, max, cerca) {
  const m = o.ojos || (o.ojos = { t: 0, q: null, y: 0, p: 0, vy: 0, vp: 0, e: 0 }), c = o.car; let y = 0, p = 0;
  if ((m.t -= dt) < 0) {
    const r = az(o), w = c.miron; m.q = null;
    if (r < 0.34 * w && cerca.length) { let mejor = 64; const desde = (az(o) * cerca.length) | 0; for (let i = 0; i < cerca.length && i < 14; i++) { const x = cerca[(desde + i) % cerca.length]; if (x === o) continue; const d = x.pos.distanceToSquared(o.pos); if (d < mejor && Math.abs(vuelta(Math.atan2(x.pos.x - o.pos.x, x.pos.z - o.pos.z) - frente)) < 1.4) { mejor = d; m.q = x; } } }
    if (!m.q) { if (r > 0.78) { m.y = m.p = 0; } else { m.y = (az(o) - 0.5) * 1.7 * Math.min(1.3, w); m.p = (az(o) - 0.45) * 0.34 + c.barba * 0.5; } }      // al frente, o a donde caiga
    m.t = (m.q ? 1.6 + az(o) * 2.4 : 0.7 + az(o) * 4.2) / Math.min(1.5, 0.6 + 0.4 * c.inquieto); m.e = 0.24;
  }
  if (m.q) { const g = vuelta(Math.atan2(m.q.pos.x - o.pos.x, m.q.pos.z - o.pos.z) - frente); if (Math.abs(g) < 1.5 && m.q.visible) { y = g; p = 0; } else { m.q = null; m.t = 0; } } else { y = m.y; p = m.p; }
  y = THREE.MathUtils.clamp(y, -0.95, 0.95) * 0.8;
  const w = Math.max(0, (o.vm || 0) - o.ve); let x;                                                           // quien habla en su grupo, y encima, el visitante
  if (w > 0.02) { x = vuelta(o.rm - frente); y += ((Math.abs(x) < tope ? THREE.MathUtils.clamp(x, -max, max) : 0) - y) * w; p *= 1 - w; }
  if (o.ve > 0.02) { x = vuelta(rumboA - frente); x = Math.abs(x) < tope ? THREE.MathUtils.clamp(x, -max, max) : 0; if (o.atento && c.social < 0.45 && m.t % 3 < 0.8) { x *= 0.6; p = 0.16; } y += (x - y) * o.ve; p *= o.ve > 0.9 && c.social >= 0.45 ? 0 : 1; }      // el tímido de repente baja la mirada
  // la cabeza llega con peso (resorte sin rebote); los ojos llegan antes
  const h = Math.min(dt, 0.05), K = 90, F = 19; for (let r = dt; r > 0.001; r -= h) { m.vy += ((y - (o.va || 0)) * K - m.vy * F) * h; o.va = (o.va || 0) + m.vy * h; m.vp += ((p - (o.vb || 0)) * K - m.vp * F) * h; o.vb = (o.vb || 0) + m.vp * h; }
  if (o.completo && m.e > 0) { const antes = m.e; m.e -= dt; if (antes === 0.24) { OJOS.mira_x = THREE.MathUtils.clamp((y - o.va) * 2.6, -1, 1); OJOS.mira_y = THREE.MathUtils.clamp(-(p - o.vb) * 2.6, -0.7, 0.7); cara(o.obj, OJOS); } else if (m.e <= 0) { OJOS.mira_x = OJOS.mira_y = null; cara(o.obj, OJOS); } }
}
/** Pone la cabeza donde quedó la mirada. */
export function ponCabeza(o) {
  const h = o.huesos, a = o.va || 0, b = o.vb || 0; if (Math.abs(a) < 0.01 && Math.abs(b) < 0.01) return;
  giraHueso(h.columna2, _ey, a * 0.14); giraHueso(h.cuello, _ey, a * 0.32); giraHueso(h.cabeza, _ey, a * 0.54);
  if (Math.abs(b) > 0.01) { o.obj.getWorldQuaternion(_q); _ex.set(-1, 0, 0).applyQuaternion(_q); giraHueso(h.cuello, _ex, -b * 0.4); giraHueso(h.cabeza, _ex, -b * 0.6); }
}
/** Mira a alguien un momento (se cruzan, le llamó la atención). */
export function ve(o, quien, seg = 2) { if (!o.ojos) return; o.ojos.q = quien; o.ojos.t = seg; o.ojos.e = 0.24; }
