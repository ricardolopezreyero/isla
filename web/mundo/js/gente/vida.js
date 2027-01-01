// RLR · Isla La Encantada — Ricardo López Reyero
// Qué hace cada quien cuando nadie le pide nada: el mesero lleva su charola, quien lee pasa la hoja, la mesa platica y brinda, la pareja
// va de la mano. Aquí sólo se escoge QUÉ gesto toca y CUÁNDO; cómo se ve cada gesto está en gestos.js y lo que traen en la mano, en utileria.js.
//   · OFICIOS y RATOS son las tablas: `postura` es lo que sostienen un rato; `hace`, lo que hacen de vez en cuando.
//   · GRUPOS: los que están juntos (una mesa, una pareja, un juego) se turnan para hablar, y los demás voltean a ver a quien habla.
// Cuando el visitante platica con alguien, su vida propia se detiene y manda la plática (capa_charla.js: habla y calla).
import { haz, suelta, haciendo, postura } from './gestos.js';
import { gesto as cara } from './molde_gente.js';
import { gestoDe } from './platicas.js';
import { LUGARES } from '../nucleo/lugares.js';
import { altura } from '../nucleo/datos.js';
import * as THREE from 'three';

const CERCA2 = 45 * 45, GRUPO2 = 34 * 34;       // más lejos no se alcanza a notar

// ── El equipo de la isla, por oficio. Un gesto con número detrás dura esos segundos («regadera:12») ──
const OFICIOS = [
  [/barten/, { hace: ['coctelera', 'seca_copa:9', 'sirve', 'coctelera', 'mira_alrededor', 'saluda'] }],
  [/meser|ayudante|capit.*meser/, { postura: ['charola', 'charola', 'manos_atras'], hace: ['mira_alrededor', 'asiente_poco', 'toma_nota:8'] }],
  [/chef|cociner|pasteler|steward/, { postura: ['manos_cintura', 'brazos_cruzados'], hace: ['toma_nota:7', 'piensa', 'seca_copa:7', 'se_frota_manos', 'pulgar_arriba'] }],
  [/jardiner/, { hace: ['regadera:14', 'poda:12', 'siembra:14', 'regadera:14', 'se_tapa_sol', 'estira_cuello'] }],
  [/camarista|lavander|ama de llaves/, { postura: ['lleva_toallas', 'lleva_toallas', null], hace: ['pule:7', 'recoge', 'barre:10', 'saluda', 'pule:7', 'reverencia', 'mira_alrededor'] }],
  [/sobrecargo/, { postura: ['charola', 'manos_atras'], hace: ['reverencia', 'pase_usted', 'saluda'] }],
  [/salvavidas/, { postura: ['brazos_cruzados', 'manos_cintura', 'manos_atras'], hace: ['binoculares:8', 'se_tapa_sol', 'binoculares:8', 'radio', 'mira_alrededor'] }],
  [/guardia/, { postura: ['manos_atras', 'manos_juntas'], hace: ['radio', 'mira_alrededor', 'binoculares:6', 've_reloj'] }],
  [/mozo|moza/, { postura: ['lleva_toallas', 'manos_atras'], hace: ['mira_alrededor', 'saluda', 'barre:12', 'recoge', 'reverencia'] }],
  [/botones|chofer/, { postura: ['carga_maleta', 'manos_atras'], hace: ['mira_alrededor', 've_reloj', 'reverencia'] }],
  [/gu[ií]a|bi[oó]log/, { postura: ['manos_cintura', 'manos_atras'], hace: ['binoculares:8', 'saluda', 'toma_nota:8', 'mira_arriba', 'senala_alla', 'ven_aca', 'se_tapa_sol'] }],
  [/capit|marin|buceo|deportes|piloto/, { postura: ['manos_cintura', 'brazos_cruzados'], hace: ['binoculares:7', 'radio', 'se_tapa_sol', 'mira_alrededor', 'toma_nota:7'] }],
  [/fot[oó]graf/, { postura: ['manos_juntas'], hace: ['toma_foto', 'toma_foto', 'mira_alrededor', 'piensa'] }],
  [/\bdj\b/, { postura: ['audifono_dj', 'baila_dj'], hace: ['pulgar_arriba'] }], [/m[uú]sic/, { postura: ['guitarra'], hace: ['asiente', 'mira_alrededor'] }],
  [/sommelier/, { postura: ['trae_copa', 'manos_atras'], hace: ['bebe', 'sirve', 'piensa'] }], [/t[eé]cnic/, { postura: ['manos_cintura'], hace: ['toma_nota:9', 'radio', 'mira_arriba', 'se_rasca_nuca'] }],
  [/terapeuta|spa|yoga|instruct/, { postura: ['manos_juntas', 'lleva_toallas'], hace: ['namaste', 'respira_hondo', 'asiente_poco', 'saluda', 'pase_usted'] }],
  [/limpi/, { hace: ['barre:14', 'limpia_agua:14', 'estira_cuello'] }],
  [/./, { postura: ['manos_atras', 'manos_juntas'], hace: ['reverencia', 'mira_alrededor', 've_reloj', 'toma_nota:7', 'saluda', 'asiente_poco'] }],      // mayordomía, recepción, concierge, anfitriones
];
const RECIBE = { postura: ['manos_juntas', 'manos_atras'], hace: ['reverencia', 'mira_alrededor', 'pase_usted', 'saluda', 'asiente_poco'] };      // quien entrega o recibe (trae `frase`): ni barre ni se distrae
// ── Los huéspedes, según cómo están ──
const RATOS = {
  pie: { postura: ['manos_cintura', 'brazos_cruzados', 'trae_copa', 'manos_bolsillos', 'manos_atras', 'mano_cintura', 'trae_vaso', 'cambia_peso', 'a_ver_el_mar'], hace: ['mira_alrededor', 'se_acomoda_pelo', 'foto_celular', 'respira_hondo', 'selfie', 've_celular:7', 'estira_cuello', 'cambia_peso', 'mira_arriba', 'se_estira', 'habla_telefono:12'] },
  camina: { postura: [null, null, 'trae_vaso', null, 'manos_bolsillos'], hace: ['mira_alrededor', 'se_acomoda_pelo', 've_celular:6', 'senala_alla', 'se_tapa_sol', 'mira_arriba', 'foto_celular', 'respira_hondo'] },
  sentado: { postura: [null, null, 've_celular', 'lee', null, 'trae_vaso', 'apoya_barba', 'se_abraza_rodilla', 'manos_nuca'], hace: ['mira_alrededor', 'estira_cuello', 'bebe', 'escribe_celular:9', 'se_acomoda_pelo', 'respira_hondo', 'pasa_hoja', 'tamborilea', 'se_ve_unas', 'mira_alla'] },
  mesa: { postura: [null, null, 'codos_mesa', 'apoya_barba'], hace: ['come', 'come', 'bebe', 'come', 'toma_cafe', 'mira_alrededor', 'revuelve_taza', 'huele_rico', 'tamborilea', 'beso_chef'] },
  recostado: { postura: ['manos_nuca', 'dormido', 'lee', 'manos_nuca', 've_celular', 'dormido'], hace: ['se_tapa_sol', 'respira_hondo', 'mira_alrededor'] },
};
// Lo que a cada quien le gusta se le nota
const GUSTOS = [[/fotograf/, 'toma_foto'], [/leer|novela|crucigram|diario/, 'lee:18'], [/relojes/, 've_reloj'], [/plantas|jardiner/, 'en_cuclillas:7'], [/ver estrellas|astronom/, 'mira_arriba'], [/correr|yoga|tenis|p[aá]del|surf|futbol|escalar/, 'estira_pierna'], [/bailar|karaoke|m[uú]sica|boleros|jazz|rock/, 'baila_palmas:6'], [/moda/, 'selfie'], [/caf[eé]/, 'trae_vaso:12'], [/p[oó]dcast/, 'habla_telefono:8'], [/caminar por la selva|snorkel|velear|pescar/, 'binoculares:7']];
// Lo que da la hora: [de, a, qué, qué tan seguido]
const HORAS = [[5, 8.5, ['bosteza', 'se_estira', 'respira_hondo', 'se_talla_ojos'], 0.3], [11.5, 16, ['se_abanica', 'se_tapa_sol', 'se_seca_frente'], 0.22], [18, 19.8, ['foto_celular', 'siente_brisa', 'mira_alla', 'suspira'], 0.25], [22.5, 24, ['bosteza', 'mira_arriba', 'se_soba_brazo'], 0.25], [0, 5, ['bosteza', 'mira_arriba', 'se_talla_ojos'], 0.35]];
const SE_PEGA = { bosteza: ['bosteza', 'se_talla_ojos'], carcajada: ['rie', 'rie_tapado'], aplaude: ['aplaude'], victoria: ['aplaude', 'rie'], mira_arriba: ['mira_arriba'], tararea: ['baila_poquito'] };      // bostezas tú, bosteza el de al lado
const CON_LAS_PIERNAS = new Set(['en_cuclillas', 'estira_pierna', 'baila_palmas', 'cambia_peso', 'a_ver_el_mar', 'siembra', 'huele_flor', 'recoge', 'desespera', 'se_asoma', 'se_quita_arena', 'amarra_sandalia', 'baila_poquito']);
const OYE = ['asiente', 'asiente_poco', 'ladea', 'asiente', 'rie', 'no_me_digas', 'asiente_poco', 'piensa', 'se_inclina', 'se_echa_atras', 'incredulo', 'rie_tapado', 'carcajada', 'apoya_barba:4'], HABLA = ['explica', 'explica_ambas', 'recalca', 'mano_pecho', 'da_vueltas', 'palmas_arriba', 'enumera', 'explica', 'asi_de_grande', 'tu', 'mas_o_menos', 'poquito', 'no_se', 'idea', 'olas', 'asi_fue', 'promesa', 'shh', 'ven_aca', 'senala_atras'];
const parte = new Map(); const separa = n => { let v = parte.get(n); if (!v) { const [a, b] = n.split(':'); parte.set(n, v = { n: a, op: { dura: b ? +b : undefined, con: null, punto: null } }); } return v; };
const LUGAR = [[/restaurante/i, 'restaurante'], [/alberca/i, 'alberca'], [/playa|mar\b|bar\b/i, 'playa'], [/spa\b/i, 'spa'], [/marina|barco|velero/i, 'marina'], [/lobby|recepci/i, 'lobby'], [/mirador|cr[aá]ter|volc[aá]n/i, 'mirador'], [/villa/i, 'villa'], [/pista|avi[oó]n/i, 'pista']];

export function creaVida(mundo) {
  const grupos = [], op = { dura: undefined, con: null, punto: null }, punto = new THREE.Vector3();
  let vez = 0, hora = 12, contagio = null, tContagio = 0;
  /** Cada quien trae su propio azar: lo que hace uno no cambia lo que hace otro. */
  const azar = o => { o.az = (Math.imul(o.az ?? (o.k + 1) * 7919, 1664525) + 1013904223) >>> 0; return o.az / 4294967296; };
  const uno = (o, l) => l[(azar(o) * l.length) | 0];
  const pide = (o, n, con = null) => { if (!n) return; const v = separa(n); op.dura = v.op.dura; op.con = con; op.punto = null; haz(o, v.n, op); };

  /** Le toca su tabla según quién es y cómo está. */
  function tabla(o) {
    if (o.tarea) return o.tarea;                                                                         // su puesto le dice qué hace (ancla «puesto» del modelo)
    if (o.frase) return RECIBE;
    if (o.staff) { const f = o.persona?.oficio || ''; for (const [re, t] of OFICIOS) if (re.test(f)) return t; }
    return o.modo === 'sentado' && (o.lugar === 'restaurante' || o.lugar === 'club_playa') ? RATOS.mesa : RATOS[o.modo] || RATOS.pie;
  }
  /** Cada cuánto cambia de idea. */
  function sigue(o, dt) {
    if ((o.falta = (o.falta ?? azar(o) * 4) - dt) > 0) return;
    const t = o.vive || (o.vive = tabla(o)), anda = o.modo === 'camina';
    if (o.grupo && o.grupo.q >= 0) { o.falta = 3 + azar(o) * 4; return; }                                   // está en la plática
    if (!(o.dejaPostura > 0)) {                                                                          // de vez en cuando cambia de postura
      o.dejaPostura = 2 + azar(o) * 4;
      if (o.pareja && anda && !o.staff) { const n = Math.min(o.k, o.pareja.k) % 5; pide(o, n < 3 ? 'de_la_mano' : n === 3 ? (o.k < o.pareja.k ? 'brazo_hombro' : 'de_la_mano') : 'manos_atras', o.pareja); }
      else { const p = t.postura ? uno(o, t.postura) : null; if (p) pide(o, p); else suelta(o); }
    } else o.dejaPostura--;
    let n = uno(o, t.hace); const g = o.persona?.gustos;
    if (!o.staff && g && azar(o) < 0.35) for (const [re, x] of GUSTOS) if (re.test(g[0]) || re.test(g[1])) { n = x; break; }
    const car = o.car, x = azar(o); let suyo = false;                                                    // casi la mitad de las veces sale su manía; y a veces, lo que da la hora
    if (car && x < (o.staff ? 0.28 : 0.46)) { n = uno(o, car.manias); suyo = true; } else if (x > 0.8) for (const [a, b, l, p] of HORAS) if (hora >= a && hora < b && azar(o) < p * 3) { n = uno(o, l); suyo = true; break; }
    if ((o.modo !== 'pie' || o.anda) && CON_LAS_PIERNAS.has(separa(n).n)) n = suyo ? 'mira_alrededor' : CON_LAS_PIERNAS.has(separa(t.hace[0]).n) ? 'mira_alrededor' : t.hace[0];
    if (o.modo === 'recostado' && suyo && !/bosteza|respira|suspira|ojos|sol|celular|arriba|tararea|abanica/.test(n)) n = uno(o, t.hace);
    if (n === 'pasa_hoja' && postura(o) !== 'lee') n = 'mira_alrededor';
    if (o.pareja && anda && n !== 'mira_alrededor' && n !== 'mira_arriba') n = 'mira_alrededor';                    // no suelta la mano
    pide(o, n); o.falta = (4 + azar(o) * 7) / (car?.inquieto || 1) + (separa(n).op.dura || 0);
    if (SE_PEGA[separa(n).n]) { contagio = o; tContagio = 1.6; }
  }

  // ── Los que están juntos se platican ──
  function grupo(gente, extra) { const G = { gente, q: -1, t: 1 + (grupos.length % 5), sigue: 0, tomado: false, ...extra }; for (const o of gente) o.grupo = G; grupos.push(G); return G; }
  function turno(G) {
    const n = G.gente.length, r = azar(G.gente[0]);
    if (G.q >= 0) callan(G);
    if (r < 0.22) { G.q = -1; G.t = 3 + r * 30; return; }                                                // un silencio cómodo
    G.q = (G.q + 1 + ((r * 97) | 0) % Math.max(1, n - 1) + n) % n; const o = G.gente[G.q]; if (!puede(o)) { G.q = -1; G.t = 1; return; }
    if (r > 0.93 && G.brinda) { G.q = -1; G.t = 5; for (const x of G.gente) if (puede(x)) pide(x, 'brinda_todos'); return; }
    G.t = 2.4 + r * 3.6; habla(o); pide(o, uno(o, HABLA)); for (const x of G.gente) if (x !== o && puede(x)) { x.mirando = o; if (azar(x) < 0.6) pide(x, uno(x, OYE)); }
    o.mirando = G.gente[(G.q + 1) % n];
  }
  const puede = o => o.obj && o.visible && !o.atento && o.modo !== 'acompana';
  function habla(o) { if (o.completo) cara(o.obj, { habla: true, sonrisa: 0.3 }); }
  function callan(G) { for (const o of G.gente) { o.mirando = null; if (o.completo) cara(o.obj, { habla: false, sonrisa: null }); } G.q = -1; }

  return {
    grupos, grupo, callan,
    /** Lo de cada quien. Se llama por persona, sólo si está cerca y nadie le habla. */
    sigue(o, dt) { if (o.d2 < CERCA2 && !o.actua && !o.con) sigue(o, dt); },
    actualiza(dt, h = 12) {
      hora = h;
      if (contagio && (tContagio -= dt) < 0) { const de = contagio, l = SE_PEGA[haciendo(de)]; contagio = null; if (l) for (const q of mundo.capas.gente?.movimiento.cerca || []) if (q !== de && !q.actua && !q.atento && q.pos.distanceToSquared(de.pos) < 16 && azar(q) < 0.4) pide(q, uno(q, l)); }
      for (let i = 0; i < grupos.length; i++) {
        const G = grupos[i], a = G.gente[0]; if (G.tomado || (a.d2 ?? 1e9) > GRUPO2 || !a.visible) { if (G.q >= 0 && !G.tomado) callan(G); continue; }
        if ((G.t -= dt) <= 0) turno(G);
      }
    },
    /** Alguien dice algo (con el visitante o con otra persona): las manos acompañan lo que dice. `g`: un gesto ya escogido. */
    dice(o, texto, { con = null, g = null } = {}) {
      const n = g || gestoDe(texto, vez++); op.dura = undefined; op.con = con; op.punto = null;
      if (n === 'senala_alla') { const l = LUGAR.find(([re]) => re.test(texto)), p = l && LUGARES.find(x => x.id === l[1])?.punto(); op.punto = p ? punto.set(p.e, altura(p.e, p.n) + 6, -p.n) : punto.set(120, 380, -180); }
      haz(o, n, op);
    },
    /** El visitante lo está viendo de cerca: cada quien reacciona a su manera. */
    notado(o) { if (!o.car || o.actua || haciendo(o) || o.pausa > 0) return; const s = o.car.social, x = azar(o); pide(o, s > 0.68 ? (x < 0.5 ? 'saluda' : x < 0.7 ? 'saluda_dos' : 'asiente') : s > 0.45 ? (x < 0.6 ? 'asiente_poco' : 'saluda') : x < 0.5 ? 'mira_piso' : o.persona?.sexo === 'f' ? 'se_acomoda_pelo' : 'asiente_poco'); },
    oye(o) { if (azar(o) < 0.75) pide(o, uno(o, OYE)); },
    pide,
    /** Suelta lo que traía entre manos, para atender a quien llegó. */
    atiende(o) { if (o.actua) return; const p = postura(o); if (p && /lee|celular|dormido|nuca|binoc/.test(p)) suelta(o); o.falta = 3; },
    libre: o => !haciendo(o),
  };
}
