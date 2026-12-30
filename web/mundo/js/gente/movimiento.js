// RLR · Isla La Encantada — Ricardo López Reyero
// Que nadie parezca estatua ni trenecito: aquí la gente cambia de lugar.
//   · Quien camina no lleva paso de robot: acelera y afloja, se hace a un lado, rebasa, saluda a quien se cruza, y se detiene a ver
//     el mar, a amarrarse la sandalia, a contestar el teléfono, a sacarse una foto… o se acuerda de algo y se regresa (PAUSAS).
//   · Quien está de pie da sus vueltas: va a ver una planta o el mar, y vuelve a su sitio. El equipo hace su ronda corta.
//   · Quien está sentado cruza la pierna, se inclina a platicar, se recarga, y de repente se levanta a estirarse.
//   · Quien está recostado dobla una rodilla, la otra, o las estira.
// Todo se decide con el azar de cada persona, y se frena si el visitante le habla. Las reglas del cuerpo están en pose.js y gestos.js.
import * as THREE from 'three';
import { haz, suelta, postura } from './gestos.js';
import { ve } from './caracter.js';

const CERCA2 = 45 * 45, RADIO = 0.32, ALTO = 1.7;
/*
  Las paradas de quien camina: [qué tan seguido, segundos, hacia dónde voltea, qué hace, qué hace su pareja, extras]
  Hacia dónde: mar · volcan · lado (a la orilla) · par (a su pareja) · igual. Lo que hace: gestos en orden; «gesto@3» empieza a los 3 segundos.
*/
const SOLO = [
  [3, 9, 'mar', ['a_ver_el_mar:8', 'foto_celular@2.5']], [2, 8, 'volcan', ['mira_arriba', 'foto_celular@3.5']], [2, 7, 'mar', ['siente_brisa', 'respira_hondo@3']],
  [2, 6, 'lado', ['amarra_sandalia']], [2, 7, 'lado', ['huele_flor']], [2, 11, 'igual', ['habla_telefono:10', 'explica@6']], [2, 7, 'igual', ['escribe_celular:6.5']],
  [2, 5, 'igual', ['selfie']], [1.5, 6, 'lado', ['se_quita_arena']], [1.5, 5, 'igual', ['se_seca_frente', 'respira_hondo@2.4']], [1.5, 5, 'igual', ['revisa_bolsas', 'se_rasca_nuca@2.6'], null, 'regresa'],
  [1, 4, 'igual', ['ve_reloj', 'desespera@2']], [1, 7, 'lado', ['se_asoma']], [1, 6, 'igual', ['estira_pierna:5.5']], [1, 6, 'igual', ['se_estira', 'estira_cuello@3.4']],
];
const PAREJA = [
  [3, 10, 'mar', ['brazo_hombro:9', 'senala_alla@4'], ['respira_hondo', 'mira_alla@4.4']], [3, 7, 'par', ['explica', 'rie@3'], ['asiente', 'carcajada@2.6']], [2, 6, 'par', ['abraza'], ['abraza']],
  [2, 7, 'igual', ['selfie@0.6'], ['brazo_hombro:6']], [2, 8, 'volcan', ['senala_alla', 'explica_ambas@3'], ['mira_arriba', 'no_me_digas@4']], [1.5, 7, 'par', ['susurra'], ['ladea', 'rie_tapado@2.4']],
  [1.5, 8, 'par', ['toma_foto@1'], ['saluda_dos@1.2', 'corazon@3.6']], [1.5, 6, 'par', ['choca_mano'], ['choca_mano']], [1, 6, 'par', ['no_se', 'da_vueltas@2.4'], ['piensa', 'mas_o_menos@3.6'], 'regresa'],
];
const EQUIPO = [[3, 6, 'igual', ['radio']], [2, 7, 'lado', ['toma_nota:6.5']], [2, 4, 'igual', ['saluda']], [2, 5, 'mar', ['se_tapa_sol']], [1, 4, 'igual', ['ve_reloj']], [1, 6, 'lado', ['en_cuclillas:5']], [1, 4, 'igual', ['se_seca_frente']]];
// Las vueltas de quien está de pie: a dónde llega y qué hace ahí
const VUELTA = ['foto_celular', 'huele_flor', 'a_ver_el_mar:8', 'mira_alrededor', 'se_asoma', 've_celular:7', 'siente_brisa', 'mira_arriba', 'se_estira', 'habla_telefono:9'];
const VUELTA_EQUIPO = [[/jardiner/, ['regadera:9', 'poda:8', 'siembra:9', 'recoge']], [/barten/, ['seca_copa:6', 'coctelera', 'sirve', 'limpia_barra:5']], [/meser|capit.*meser/, ['sirve', 'recoge', 'reverencia']], [/salvavidas|guardia|marin|capit/, ['binoculares:7', 'radio', 'mira_alrededor']],
  [/camarista|lavander|ama de/, ['se_sacude_ropa', 'recoge', 'toma_nota:5']], [/mozo|moza|limpi/, ['recoge', 'barre:8', 'mira_alrededor']], [/chef|cociner|pastel/, ['prueba', 'toma_nota:5', 'se_frota_manos']], [/./, ['mira_alrededor', 'recoge', 'toma_nota:5', 'se_acomoda_manga']]];
// Cómo se sienta uno: [recargado (− inclinado al frente), pierna cruzada (− la izquierda), qué tan abiertas, pies hacia atrás]
const ASIENTO = [[0.15, 0, 0.16, 0], [0.32, 0, 0.22, 0], [0.12, 1, 0.12, 0], [0.22, -1, 0.12, 0], [-0.16, 0, 0.24, 0.1], [0.05, 0, 0.06, 0.24], [0.4, 0, 0.12, -0.3], [-0.05, 1, 0.14, 0.1]];

const parte = new Map(), op = { dura: undefined, con: null };
/** «gesto:dura@cuándo» → sus partes (se lee una vez). */
const lee = n => { let v = parte.get(n); if (!v) { const m = /^([a-z_]+)(?::([\d.]+))?(?:@([\d.]+))?$/.exec(n); parte.set(n, v = { n: m[1], dura: m[2] ? +m[2] : undefined, a: m[3] ? +m[3] : 0 }); } return v; };
const azar = o => (o.az3 = (Math.imul(o.az3 ?? (o.k + 11) * 5791, 1664525) + 1013904223) >>> 0) / 4294967296;
const sorteo = (o, l) => { let s = 0; for (const x of l) s += x[0]; let k = azar(o) * s; for (const x of l) if ((k -= x[0]) <= 0) return x; return l[0]; };
const suave = x => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x)), acerca = (a, b, v) => (a < b ? Math.min(b, a + v) : Math.max(b, a - v));

export function creaMovimiento(mundo, { personas }) {
  const cerca = [], ahora = new THREE.Vector3(), tmp = new THREE.Vector3(); let espera = 0, turnoVuelta = 0, reloj = 0;
  const pide = (o, n, con) => { const v = lee(n); op.dura = v.dura; op.con = con || null; haz(o, v.n, op); };
  const lider = o => (o.pareja && o.pareja.modo === 'camina' && o.pareja.k < o.k ? o.pareja : o);
  const libre = (x, y, z) => { const c = mundo.colisiones.empuja?.(x, y, z, RADIO, ALTO); return !c || (Math.abs(c.x - x) < 0.02 && Math.abs(c.z - z) < 0.02); };

  // ── En la calle ──
  function detente(o) {
    const p = o.pareja?.modo === 'camina' ? o.pareja : null, x = sorteo(o, o.staff ? EQUIPO : p ? PAREJA : SOLO); let a = o.giro;
    if (x[2] === 'mar') a = Math.atan2(o.pos.x, o.pos.z); else if (x[2] === 'volcan') a = Math.atan2(-o.pos.x, -o.pos.z); else if (x[2] === 'lado') a = o.giro - 1.35;
    pon(o, x, x[3], a, p); if (p) pon(p, x, x[4], x[2] === 'par' ? null : a, o); if (x[2] === 'par' && p) o.vuelta = null;
  }
  function pon(o, x, hace, a, par) { o.pausa = x[1]; o.pausaT = 0; o.pausaI = 0; o.pausaHace = hace; o.vuelta = a; o.pausaCon = par; o.pausaExtra = x[4] === undefined && x[5] === undefined ? null : x[5] || (typeof x[4] === 'string' ? x[4] : null); suelta(o); }
  function enPausa(o, dt) {
    o.pausa -= dt; o.pausaT += dt; const l = o.pausaHace;
    if (l && o.pausaI < l.length) { const v = lee(l[o.pausaI]); if (o.pausaT >= v.a + 0.35) { op.dura = v.dura; op.con = o.pausaCon; haz(o, v.n, op); o.pausaI++; } }
    if (o.vuelta === null && o.pausaCon) o.giroPausa = Math.atan2(o.pausaCon.pos.x - o.pos.x, o.pausaCon.pos.z - o.pos.z); else o.giroPausa = o.vuelta ?? o.giro;
    if (o.pausa <= 0) { o.pausa = 0; suelta(o, true); o.falta = 2; if (o.pausaExtra === 'regresa' && lider(o) === o) { regresa(o); if (o.pareja) regresa(o.pareja); } }
  }
  function regresa(o) { o.desvio = -2 * o.lado; o.dir = -o.dir; }                            // cruza la calle caminando, no de un brinco
  function calle(o, dt) {
    const L = lider(o);
    if (L !== o) { o.desvio = L.desvio || 0; return; }
    o.desvio = acerca(o.desvio || 0, o.meDesvio || 0, dt * (Math.abs(o.desvio) > 0.9 ? 0.9 : 0.55));
    if ((o.mira2 = (o.mira2 ?? azar(o) * 0.3) - dt) > 0) return; o.mira2 = 0.3; o.meDesvio = 0;
    const mio = (o.lado + (o.desvio || 0)) * o.dir;
    for (let i = 0; i < cerca.length; i++) {
      const q = cerca[i]; if (q === o || q === o.pareja || q.ruta !== o.ruta || q.modo !== 'camina') continue;
      const ds = (q.s - o.s) * o.dir; if (ds < 0.2 || ds > 5) continue;
      const lat = Math.abs((q.lado + (q.desvio || 0)) * q.dir - mio);
      if (q.dir !== o.dir) { if (lat < 0.8) o.meDesvio = 0.45; if (o.saludoA !== q && ds < 4.2) { o.saludoA = q; cruza(o, q); } }
      else if (lat < 0.7 && ds < 2.6) o.meDesvio = -0.75;                                                                                    // rebasa por la izquierda
    }
    const yo = mundo.jugador; if (!yo.libre) { const dx = yo.pos.x - o.pos.x, dz = yo.pos.z - o.pos.z, fx = Math.sin(o.giro), fz = Math.cos(o.giro), al = dx * fx + dz * fz, de = -dx * fz + dz * fx; if (al > 0.2 && al < 3.4 && Math.abs(de) < 0.75) { o.meDesvio = de > 0 ? -0.8 : 0.7; ve(o, yo2(yo), 1.2); } }      // le cede el paso al visitante
  }
  const visitante = { pos: null, visible: true }, yo2 = yo => { visitante.pos = yo.pos; return visitante; };
  /** Dos que se cruzan: se ven, y según qué tan sociables son, se saludan. */
  function cruza(a, b) { const r = azar(a), s = (a.car.social + b.car.social) / 2; if (r > 0.35 + s * 0.6) return; ve(a, b, 2.2); ve(b, a, 2.2); if (r < s * 0.75) { pide(a, a.car.social > 0.62 ? 'saluda' : 'asiente_poco'); pide(b, b.car.social > 0.62 ? 'saluda' : 'asiente_poco'); } }
  function camina(o, dt) {
    if (o.pausa > 0) { enPausa(o, dt); return; }
    calle(o, dt); if (o.d2 > CERCA2 || lider(o) !== o || o.salto) return;
    if ((o.sigPausa = (o.sigPausa ?? 4 + azar(o) * 38) - dt) < 0) { o.sigPausa = (24 + azar(o) * 46) / o.car.inquieto; if (!o.grupo?.tomado && !(o.meDesvio)) { if (o.grupo) o.grupo.q = -1; detente(o); } }
  }

  // ── De pie ──
  /** Busca un sitio libre a unos pasos, sin muebles ni escalones de por medio. */
  function busca(o, casa) {
    const a = azar(o) * 6.283, d = o.staff ? 1 + azar(o) * 2.2 : 1.4 + azar(o) * 3.6, x = casa.x + Math.sin(a) * d, z = casa.z + Math.cos(a) * d; let y = casa.y;
    const n = Math.ceil(d / 0.45); for (let i = 1; i <= n; i++) { const u = i / n, px = casa.x + (x - casa.x) * u, pz = casa.z + (z - casa.z) * u, p = mundo.jugador._suelo(px, pz, y + 0.45); if (Math.abs(p - y) > 0.10 || !libre(px, p, pz)) return false; y = p; }
    for (let i = 0; i < cerca.length; i++) { const q = cerca[i]; if (q !== o && (q.pos.x - x) ** 2 + (q.pos.z - z) ** 2 < 1.1) return false; }
    o.destino.set(x, y, z); return true;
  }
  function anda(o, meta, dt) {
    const dx = meta.x - o.pos.x, dz = meta.z - o.pos.z, d = Math.hypot(dx, dz); if (d < 0.05) { o.pos.copy(meta); o.anda = false; return true; }
    const g = Math.atan2(dx, dz); let dg = g - o.obj.rotation.y; dg = Math.abs(Math.atan2(Math.sin(dg), Math.cos(dg))); o.giro = g; o.anda = true;
    const v = 1.02 * o.car.paso * Math.min(1, 0.3 + d * 1.4) * (dg > 1 ? 0.15 : 1), p = Math.min(d, v * dt); o.pos.x += dx / d * p; o.pos.z += dz / d * p; o.pos.y += (meta.y - o.pos.y) * Math.min(1, p / d); o.vel = v; o.ritmo = Math.max(0.45, v / o.velClip); return false;
  }
  function vueltas(o, dt) {
    if (o.atento || o.con) { o.anda = false; return; }
    if (o.fase2) {
      if (o.fase2 === 1) { if (anda(o, o.destino, dt)) { o.fase2 = 2; o.tV = 4 + azar(o) * 7; const l = o.staff ? VUELTA_EQUIPO.find(([re]) => re.test(o.persona?.oficio || ''))[1] : VUELTA; o.giro0 = o.staff ? o.giro : azar(o) < 0.6 ? Math.atan2(o.pos.x, o.pos.z) : o.giro; pide(o, l[(azar(o) * l.length) | 0]); o.falta = o.tV; } }
      else if (o.fase2 === 2) { if ((o.tV -= dt) < 0) { if (!o.staff && azar(o) < 0.35 && busca(o, o.pos)) o.fase2 = 1; else o.fase2 = 3; suelta(o, true); } }
      else if (anda(o, o.casa, dt)) { o.fase2 = 0; o.giro0 = o.giroCasa; o.falta = 1.5; }
      return;
    }
    if (o.d2 > CERCA2 || o.anfitrion || o.tarea || !o.accAnda || turnoVuelta > 0) return;
    if ((o.sigVuelta = (o.sigVuelta ?? 3 + azar(o) * 26) - dt) > 0) return; o.sigVuelta = (16 + azar(o) * 30) / o.car.inquieto;
    if (o.grupo && (o.grupo.q >= 0 || o.grupo.tomado)) return;
    turnoVuelta = 0.12; o.casa ||= o.pos.clone(); o.giroCasa ??= o.giro0 ?? o.giro; o.destino ||= new THREE.Vector3();                 // uno a la vez: buscar sitio cuesta
    if (busca(o, o.casa)) { o.fase2 = 1; o.dejaPostura = 0; if (!/charola|toallas|maleta|copa|vaso/.test(postura(o) || '')) suelta(o); } else o.sigVuelta = 5;
  }

  // ── Sentado y recostado ──
  /** Se para de su asiento por `seg` segundos, si enfrente hay dónde. */
  function alza(o, seg) {
    const x = o.pos.x + o.frente.x * 0.62, z = o.pos.z + o.frente.z * 0.62, y = mundo.jugador._suelo(x, z, o.pos.y + 0.1), h = o.pos.y - y;
    if (h < 0.25 || h > 0.62 || !libre(x, y, z)) return false;
    (o.pieSit ||= new THREE.Vector3()).set(x, y, z); o.alzaMeta = 1; o.tV = seg; suelta(o, true); return true;
  }
  function asiento(o, dt) {
    const a = o.sit || (o.sit = { r: 0.15, c: 0, b: 0.16, p: 0, i: 0 }), m = ASIENTO[a.i]; let r = m[0];
    if (o.grupo?.q >= 0 && o.mirando) r = Math.min(r, 0.02);                                                          // si platican, se arrima
    a.r = acerca(a.r, r, dt * 0.35); a.c = acerca(a.c, m[1], dt * 1.1); a.b = acerca(a.b, m[2], dt * 0.3); a.p = acerca(a.p, m[3], dt * 0.4);
    o.alza = acerca(o.alza || 0, o.alzaMeta || 0, dt * (o.alzaMeta ? 0.75 : 0.62));
    if (o.alzaMeta) { if ((o.tV -= dt) < 0 || (o.atento && !o.deGusto)) { o.deGusto = false; o.alzaMeta = 0; suelta(o, true); } return; }
    if (o.d2 > CERCA2 || o.actua || (o.sigAsiento = (o.sigAsiento ?? azar(o) * 12) - dt) > 0) return; o.sigAsiento = (8 + azar(o) * 18) / o.car.inquieto;
    a.i = (azar(o) * ASIENTO.length) | 0; if (o.persona?.sexo === 'm' && a.i === 5) a.i = 0;
    if (azar(o) < 0.16 && !o.atento && !(o.grupo?.tomado) && turnoVuelta <= 0) {                                                  // se levanta a estirarse, si hay por dónde
      turnoVuelta = 0.12;
      if (alza(o, 6 + azar(o) * 7)) { const l = ['se_estira', 'mira_alrededor', 'estira_cuello', 'foto_celular', 'siente_brisa']; pide(o, l[(azar(o) * l.length) | 0]); if (o.g.gesto) o.g.gesto.t = -1.6; o.falta = 9; }
    }
  }
  function camastro(o, dt) {
    const a = o.sit || (o.sit = { d: 1, z: 0, D: 1, Z: 0 }); a.d = acerca(a.d, a.D, dt * 0.5); a.z = acerca(a.z, a.Z, dt * 0.5);
    if ((o.sigAsiento = (o.sigAsiento ?? azar(o) * 14) - dt) > 0) return; o.sigAsiento = (10 + azar(o) * 22) / o.car.inquieto; const x = azar(o); a.D = x < 0.7 ? 1 : 0; a.Z = x > 0.55 ? 1 : 0;
  }

  return {
    cerca, suave,
    /** Se levanta a hacer algo con el visitante (bailar, un abrazo) y luego se vuelve a sentar. */
    levanta(o, seg) { if (o.modo !== 'sentado' || o.actua) return o.modo !== 'recostado'; return (o.deGusto = alza(o, seg)); },
    /** Qué tan rápido va hoy (el que camina en pareja lleva el paso del otro). */
    brio(o, t) { const l = lider(o); return l.car ? l.car.paso * (1 + 0.06 * Math.sin(t * 0.21 + l.k) + 0.03 * Math.sin(t * 0.53 + l.k * 2)) : 1; },
    /** Una vez por cuadro: quiénes andan por aquí. */
    cuadro(dt, t) { reloj = t; turnoVuelta -= dt; if ((espera -= dt) > 0) return; espera = 0.25; cerca.length = 0; for (const o of personas) if (o.visible && o.d2 < CERCA2 && o.car && cerca.length < 70) cerca.push(o); },
    /** Lo de cada quien, antes de poner su pose. */
    paso(o, dt) { if (o.actua) { if (o.modo === 'sentado') asiento(o, dt); return; } switch (o.modo) { case 'camina': return camina(o, dt); case 'pie': return vueltas(o, dt); case 'sentado': return asiento(o, dt); case 'recostado': return camastro(o, dt); } },
    /** Deja todo como si acabara de llegar (va a caminar con el visitante, o a jugar). */
    olvida(o) { o.pausa = 0; o.fase2 = 0; o.alza = o.alzaMeta = 0; o.desvio = o.meDesvio = 0; o.casa = null; o.giroCasa = undefined; o.anda = false; },
  };
}
