// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de BEBIDAS: lo que hay servido en la isla, cómo se va acabando y quién lo recoge.
//   data/bebidas.json   las bebidas, una por renglón         bebidas_lote.js   cómo se dibujan (dos llamadas para todas)
//   consumo.js          la cuenta de sorbos, vacíos y repuestos        modelos/objetos/usos.json   en qué punto de cada conjunto va un vaso
// Los conjuntos (mesas puestas, barras, camastros) sólo apartan el LUGAR del vaso. Aquí se decide qué lleva: algo que se sirva en esa zona y a esa
// hora —café en la mañana, espumoso al atardecer—, siempre lo mismo para el mismo lugar. No cambia mientras alguien lo tenga enfrente.
//   · El visitante le toma de su mesa; pide otro igual o abre la carta (tecla B). Quien está sentado se toma lo suyo, y los demás ven bajar el nivel.
//   · Al acabarse, el mesero, bartender o mayordomo más cercano que tenga el paso libre va, lo levanta en su charola, limpia y ofrece otro. Si dices que
//     sí, lo trae. No se crea gente nueva: es quien ya trabaja ahí, y regresa a su puesto. Lejos, o si nadie puede llegar, manda el reloj de consumo.js.
// Para otras capas:  sirve(id, matriz, cual)  pone un vaso suelto (la cafetera, la jarra)     carta()  abre la carta     sitios, consumos, lote  para pruebas
import * as THREE from 'three';
import { tabla } from '../nucleo/carga.js';
import { sorteo } from '../nucleo/sorteo.js';
import { haz, suelta as sueltaGesto, haciendo } from '../gente/gestos.js';
import { agarre } from '../gente/utileria.js';
import { creaAtajo } from '../gente/atajo.js';
import { creaCartaBebidas } from '../interfaz/carta_bebidas.js';
import { LoteBebidas } from './bebidas_lote.js';
import { VASOS } from './bebidas_vasos.js';
import { Consumos, aSuPaso, ritmoDe, azarDe } from './consumo.js';

/** Qué se sirve en cada conjunto. `zona` de la tabla; `hora` fija el momento (un desayuno es un desayuno); `clases` limita lo que puede tocar. */
const SITIOS = [
  { es: /^puesto_desayuno/, zona: 'restaurante', hora: 'm' },
  { es: /^puesto_postre/, zona: 'restaurante', clases: ['cafe', 'te', 'espumoso', 'vino'] },
  { es: /^villa_cama_desayuno/, zona: 'villa', hora: 'm', clases: ['cafe', 'te', 'jugo', 'licuado'] },
  { es: /^puesto_servido_casual|^barra_puesto_playa|^resort_mesita_palapa/, zona: 'playa' },
  { es: /^villa_mesita_sol|^villa_jacuzzi/, zona: 'alberca' },
  { es: /^puesto_|^estacion_/, zona: 'restaurante', no: ['shot', 'licuado', 'ninos'] },
  { es: /^barra_|^resort_mesa_sala/, zona: 'bar' },
  { es: /^villa_/, zona: 'villa' }, { es: /^yate_/, zona: 'yate' }, { es: /^tina_/, zona: 'cuarto', clases: ['vino', 'espumoso', 'te', 'fresca'] },
  { es: /./, zona: 'cuarto' },
];
const ATIENDE = /meser|barten|sobrecargo|mayordom|barista|ayudante|sommelier|anfitri/, CHAROLA = [[0.075, 0.006, 0.055], [-0.085, 0.006, 0.035], [0, 0.006, -0.095]];
const DE_MANO = { copa: ['vino', 'espumoso'], coctel: ['coctel', 'fresca', 'soda', 'cerveza', 'jugo', 'sin_alcohol'], taza: ['cafe', 'te'] };
const ALCANCE = 3.4, CADA = 0.35, CERCA_VE = 24, PASO = 1.45, MANDADOS = 2, VACIO = [];
const momentoDe = h => (h >= 5 && h < 11.5 ? 'm' : h >= 11.5 && h < 17 ? 'd' : h >= 17 && h < 20.4 ? 'a' : 'n');
const suave = x => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x)), tramo = (t, a, b) => suave((t - a) / (b - a));
const _m = new THREE.Matrix4(), _m2 = new THREE.Matrix4(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _qm = new THREE.Quaternion(), _e = new THREE.Euler(0, 0, 0, 'YXZ'), _p = new THREE.Vector3(), _v = new THREE.Vector3(), _w = new THREE.Vector3(), _s = new THREE.Vector3(), X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), _uno = new THREE.Vector3(1, 1, 1);

export async function monta(mundo) {
  const { capas, jugador } = mundo, objetos = capas.objetos, gente = capas.gente?.personas ? capas.gente : null, N = mundo.calidad.bebidas;
  const [{ bebidas: lista }, { puestos }] = await Promise.all([tabla('./datos/bebidas.json'), tabla('./modelos/objetos/usos.json')]);
  const de = new Map(lista.map(b => [b.id, b])), lote = new LoteBebidas(lista, N), consumos = new Consumos(() => mundo.reloj.t), r = sorteo(131);
  mundo.escena.add(lote.grupo);
  // Uno de muestra, bajo tierra: así `estrena` compila los dos materiales antes de que aparezca el primero de verdad
  const muestra = lote.pon(lista[0].id, _m.makeTranslation(0, -400, 0));

  // ── Dónde va un vaso: se saca una vez por conjunto ───────────────────────────────────────────
  const anchos = new Map(lista.map(b => [b.id, Math.max(...VASOS[b.vaso].fuera.map(q => q[0])) / 100]));
  /** De la distancia al vaso de junto, lo que le toca a éste: la copa de agua no cambia, así que se le deja lo suyo; con las demás, mitad y mitad. */
  const separa = (a, b, junto) => { const d = Math.hypot(a[12] - b[12], a[14] - b[14]); return junto?.clase === 'agua' ? d - anchos.get(junto.id) : d / 2; };
  const lugares = new Map();                                             // «id.variante» → [{ ob, matriz }] o null
  function lugaresDe(clave) {
    const k = clave.indexOf('~'); if (k > 0) clave = clave.slice(0, k); let l = lugares.get(clave); if (l !== undefined) return l;
    l = null; for (const [ob, x, y, z, rz, s] of puestos[clave] || VACIO) { const carta = ob === 'carta'; if (!carta && !de.has(ob)) continue; (l ??= []).push({ ob, carta, m: new THREE.Matrix4().compose(new THREE.Vector3(x, z, -y), new THREE.Quaternion().setFromAxisAngle(Y, THREE.MathUtils.degToRad(rz || 0)), new THREE.Vector3(s, s, s)) }); }
    // hueco: cuánto puede medir de radio un vaso ahí sin tocar al de junto (dos lugares gemelos comparten el menor, para que sigan siendo gemelos)
    if (l) { for (const a of l) { a.hueco = 1; for (const b of l) if (a !== b) a.hueco = Math.min(a.hueco, separa(a.m.elements, b.m.elements, de.get(b.ob)) + 0.003); } for (const a of l) for (const b of l) if (a.ob === b.ob) a.hueco = Math.min(a.hueco, b.hueco); }
    lugares.set(clave, l); return l;
  }

  // ── Qué toca en cada lugar ───────────────────────────────────────────────────────────────────
  const surtidos = new Map();
  const surtido = (zona, hora, clases, no) => {
    const k = `${zona}${hora}${clases || ''}/${no || ''}`; let l = surtidos.get(k); if (l) return l;
    const va = (b, h) => b.zonas.includes(zona) && b.clase !== 'agua' && b.base !== 'tabla' && (!h || b.horas.includes(hora)) && !(clases && !clases.includes(b.clase)) && !(no && no.includes(b.clase));
    l = lista.filter(b => va(b, true)); if (l.length < 3) l = lista.filter(b => va(b, false)); if (!l.length) l = lista.filter(b => (!clases || clases.includes(b.clase)) && b.horas.includes(hora) && b.clase !== 'agua'); if (!l.length) l = lista.filter(b => !clases || clases.includes(b.clase)); surtidos.set(k, l); return l;
  };
  const queCaben = (s, l) => (s.hueco < 0.09 ? l.filter(b => anchos.get(b.id) <= s.hueco) : l);
  function elige(s, hora) {
    const o = de.get(s.ob); if (o.clase === 'agua') return o.id;                                    // la copa de agua de la mesa es la copa de agua
    const h = s.va.hora || hora, l = queCaben(s, surtido(s.zona, h, s.va.clases, s.va.no)); r.en(`${s.par}${s.ob}${h}`);                     // dos copas iguales en un conjunto siguen siendo iguales
    if (r() < 0.3 && l.includes(o)) return o.id; return l[r() * l.length | 0]?.id || o.id;
  }

  // ── Los sitios: cada lugar que alguien ha tenido cerca (así se acuerda de cómo quedó) ─────────
  const sitios = new Map(), sueltos = [], puestas = new Set(), pendientes = new Set(), tareas = [];
  let turno = 0, momento = momentoDe(mundo.amb.hora);
  const altoDe = s => { const b = lote.ligeras.get(lote.num.get(s.que)); return Math.min(0.2, b ? b.alto : 0.12) * 0.62; };
  function sitio(id, par, q, m, zona, va) {
    let s = sitios.get(id); if (s) return s;
    s = { id, par, ob: q.ob, carta: !!q.carta, hueco: q.hueco ?? 1, zona, va, m, pos: new THREE.Vector3().setFromMatrixPosition(m), que: null, momento: '', h: null, base: null, c: null, gente: null, proximo: 0, turno: 0, d2: 0, mano: null, mia: false, tarea: null, busca: null, ofrece: null, cambia: false, sin: 0, libre: false, vierte: 1, it: null };
    s.it = { pos: s.pos.clone(), radio: q.carta ? 1.5 : 1.45, punto: true, trago: s, texto: () => textoDe(s), accion: () => usa(s) }; s.it.pos.y += q.carta ? 0.03 : 0.07; sitios.set(id, s); return s;
  }
  function escoge(s) {
    s.momento = momento; s.que = elige(s, momento); const clase = de.get(s.que).clase === 'shot' ? 'shot' : 'bebida';
    if (!s.c) { s.c = consumos.abre('b:' + s.id, { clase, que: s.que, pos: s.pos, zona: s.zona }); s.c.sitio = s; } else { s.c.que = s.que; }
  }
  function pon(s) { s.h = lote.pon(s.que, s.m); if (!s.h) return false; puestas.add(s); lote.nivel(s.h, s.c.queda * s.vierte); if (s.c.va) lote.toma(s.h, s.boca || 1.57, s.c.va); s.it.pos.y = s.pos.y + altoDe(s); return true; }
  function quita(s) { if (s.base) { lote.quita(s.base); s.base = null; } if (s.h) { lote.quita(s.h); s.h = null; } puestas.delete(s); s.mia = false; s.mano = null; }
  /** Deja en la mesa la servilleta, el portavasos o el plato mientras el vaso anda en una mano. */
  function alza(s) { if (!s.base && s.h) { s.base = lote.pon(s.que, s.m); if (s.base) { lote.nivel(s.base, 0); lote.ladea(s.base, 0, 0, 2); } } }
  function baja(s) { if (s.base) { lote.quita(s.base); s.base = null; } if (s.h) { lote.mueve(s.h, s.m); lote.ladea(s.h, 0, 0, 0); } }

  // ── Lo que pasa con cada uno ─────────────────────────────────────────────────────────────────
  consumos.al('acabar', c => { const s = c.sitio; if (s) { pendientes.add(s); if (s.gente) consumos.pide(c, sigueCon(s)); } });
  consumos.al('retirar', c => { const s = c.sitio; if (s) { if (s.tarea?.h !== s.h) quita(s); else { s.h = null; if (s.base) { lote.quita(s.base); s.base = null; } puestas.delete(s); } s.cambia = false; if (c.otro === undefined) pendientes.delete(s); } else if (c.persona) c.persona.sinVaso = true; });
  consumos.al('servir', c => { const s = c.sitio; if (!s) return; s.que = c.que; s.momento = momento; pendientes.delete(s); s.sin = 0; if (s.turno === turno && !s.h) pon(s); toca('copa_mesa', s.pos, 0.4); });
  const sigueCon = s => { const l = queCaben(s, surtido(s.zona, s.va.hora || momento, s.va.clases, s.va.no)); r.en(`${s.id}v${s.c.vez}`); return r() < 0.6 || !l.length ? s.que : l[r() * l.length | 0].id; };
  const toca = (n, pos, vol = 0.5) => capas.sonido?.toca?.(n, pos, { vol }), dice = f => capas.usos?.dice?.(f);

  // ── El visitante ─────────────────────────────────────────────────────────────────────────────
  const mias = [], nombre = s => de.get(s.que).nombre;
  /** Su precio (interfaz/contrata.js): lo que ya está servido es cortesía; pedir otro se contrata. */
  const cuesta = s => mundo.contrata?.letrero('b_' + s.que) || '';
  function textoDe(s) {
    if (s.carta) return 'Ver la carta de bebidas'; const c = s.c; if (!c || s.gente || s.mia || s.vierte < 1) return '';
    if (s.ofrece) return 'Sí, otro igual' + cuesta(s); if (c.otro !== undefined) return '';
    return c.estado === 'servido' ? (c.va ? 'Tomarle otro sorbo' : `Tomarle un sorbo · ${nombre(s)}`) : c.estado === 'acabado' ? 'Pedir otro igual' + cuesta(s) : 'Pedir algo de tomar';
  }
  function usa(s) {
    if (s.carta) return api.carta(cercano() || s); if (s.gente || s.mia) return false; const c = s.c;
    if (c.estado === 'servido') { if (!s.h || !consumos.toma(c)) return false; s.mia = true; s.boca = Math.PI / 2; s.sono = false; mias.push(s); alza(s); if (de.get(s.que).hielo) toca('hielos', s.pos, 0.12); return true; }
    if (c.estado === 'acabado' || s.ofrece) { mundo.contrata?.pide('b_' + s.que); consumos.pide(c, s.que); pendientes.add(s); dice(['«Con gusto, enseguida se lo traen».', '«Otro igual, claro que sí».']); return true; }
    return api.carta(s);
  }
  /** De la mesa a la boca y de regreso, con el líquido siempre horizontal. `u` = avance del sorbo (0 a 1). */
  function enMano(s, u) {
    const arriba = tramo(u, 0, 0.24) * (1 - tramo(u, 0.76, 1)), inc = tramo(u, 0.27, 0.42) * (1 - tramo(u, 0.60, 0.74)), sentado = capas.yo?.sentado, lleno = 1 - s.c.queda;
    _w.set(jugador.pos.x, jugador.pos.y + (sentado ? 1.16 : jugador.ojos), jugador.pos.z); s.m.decompose(_p, _q, _s); _p.y += Math.sin(Math.PI * arriba) * 0.06;
    _e.set(jugador.incl, -jugador.rumbo, 0); _q2.setFromEuler(_e); _v.set(0.13 - 0.12 * inc, -0.115 + 0.022 * inc, -0.42 + 0.17 * inc).applyQuaternion(_q2).add(_w);
    _e.set(0, -jugador.rumbo, 0); _q2.setFromEuler(_e).multiply(_qm.setFromAxisAngle(X, (0.62 + 0.62 * lleno) * inc)); _v.sub(_w.set(0, Math.min(0.2, altoDe(s) / 0.62), 0).applyQuaternion(_q2));
    _p.lerp(_v, arriba); _q.slerp(_q2, arriba); lote.mueve(s.h, _m.compose(_p, _q, _s)); horizontal(s.h, _m);
    if (!s.sono && u > 0.36) { s.sono = true; toca('sorbo', _p, 0.7); }
  }
  /** La superficie del líquido no se inclina con el vaso. */
  function horizontal(h, m) { const e = m.elements, y = Math.max(0.35, e[5]); lote.ladea(h, Math.max(-1.2, Math.min(1.2, e[1] / y)), Math.max(-1.2, Math.min(1.2, e[9] / y)), 1); }

  // ── La gente ─────────────────────────────────────────────────────────────────────────────────
  // Utileria.lleva pregunta aquí por cada copa, vaso, taza o charola que alguien trae: si está cerca, se la dibuja esta capa (y su cuenta es la misma).
  const lejos2 = N.lejos * N.lejos;
  function vasoDe(o, que) {
    if (o.suSitio?.h && !o.suSitio.mia && !o.suSitio.tarea && o.suSitio.c.estado === 'servido') { const s = o.suSitio; s.mano = o; alza(s); return s; }
    let v = o.suVaso; const clases = o.persona?.edad < 14 && que !== 'taza' ? ['ninos', 'jugo', 'fresca'] : DE_MANO[que];
    if (!v || !clases.includes(de.get(v.que).clase)) {
      const l = surtido('bar', momento, clases, null); if (!l.length) return null; const id = `p${o.persona?.id ?? o.k}${que}`; r.en(id + momento); const b = l[r() * l.length | 0];
      const c = consumos.abre('b:' + id, { clase: 'bebida', que: b.id }); c.persona = o; if (!c.va) { const p = aSuPaso(id, mundo.reloj.t); if (p.va < c.porciones) consumos.alcanza(c, p.va); } v = o.suVaso = { que: b.id, c, h: null, mano: o, m: null };
    }
    if (v.c.estado !== 'servido') { if (v.c.estado === 'acabado') consumos.retira(v.c); consumos.repone(v.c, v.que); o.sinVaso = false; }          // vuelve a traer vaso en la mano: es otro, lleno
    v.h = lote.pon(v.que, _m2.identity()); if (!v.h) return null; lote.nivel(v.h, v.c.queda); lote.toma(v.h, 4.71, v.c.va); return v;
  }
  function trae(o, que, m, boca) {
    if (que === 'charola') { enCharola(o, m); return false; }
    if (!DE_MANO[que] || o.g?.mano === 'i') return false;                                             // en la izquierda: la copa que está secando el bartender
    let v = o.vaso; if (!v) { if (_p.setFromMatrixPosition(m).distanceToSquared(mundo.camara.position) > lejos2 || !(v = vasoDe(o, que))) return false; o.vaso = v; }
    if (o.sinVaso) { o.sinVaso = false; if (v.h && !v.m) { lote.quita(v.h); v.h = null; } if (o.g) sueltaGesto(o); return true; }
    if (!v.h) return true; lote.mueve(v.h, m); horizontal(v.h, m);
    if (boca > 0.3 && v.c.t < 0 && v.c.estado === 'servido') { if (!o.trago) { o.trago = true; consumos.toma(v.c); v.boca = 4.71; } } else if (boca < 0.05) o.trago = false;
    return true;
  }
  function deja(o) {                                                    // ya no trae nada en la mano (o se alejó)
    const v = o.vaso; o.vaso = null; o.trago = false; if (v) { if (v.m) { v.mano = null; baja(v); } else if (v.h) { lote.quita(v.h); v.h = null; } }
    const b = o.bandeja; if (b) for (let i = 0; i < 3; i++) if (b.h[i]) { lote.quita(b.h[i]); b.h[i] = null; }
  }
  /** Lo que lleva un mesero en la charola: dos tragos de su zona; si anda en un mandado, lo del mandado. */
  function enCharola(o, m) {
    const T = o.mandado; if (T) { T.vista = mundo.cuadro; T.charola.copy(m); if (T.h && T.puesto) sobreCharola(T); return; }
    const b = o.bandeja ??= { h: [null, null, null], que: null }, cerca = _p.setFromMatrixPosition(m).distanceToSquared(mundo.camara.position) < lejos2;
    if (!cerca) { for (let i = 0; i < 3; i++) if (b.h[i]) { lote.quita(b.h[i]); b.h[i] = null; } return; }
    if (!b.que) { const l = surtido(/yate/.test(o.oficio || '') ? 'yate' : /playa|club/.test(o.zona || '') ? 'playa' : 'bar', momento, ['coctel', 'espumoso', 'fresca', 'soda', 'vino'], null).filter(b => !b.popote); r.en(`charola${o.k}`); b.que = l.length ? [l[r() * l.length | 0].id, l[r() * l.length | 0].id] : VACIO; }
    for (let i = 0; i < b.que.length; i++) { b.h[i] ??= lote.pon(b.que[i], m); if (b.h[i]) { lote.mueve(b.h[i], _m2.makeTranslation(...CHAROLA[i]).premultiply(m)); horizontal(b.h[i], _m2); } }
  }
  if (gente?.util) { gente.util.sirve = trae; gente.util.guarda = deja; }

  /** Quién está sentado frente a cada vaso: ése es suyo. */
  const sentados = [];
  function reparte() {
    if (!gente) return; sentados.length = 0; const cam = mundo.camara.position;
    for (const o of gente.personas) { if (o.modo !== 'sentado') { if (o.suSitio && !o.vaso) { if (o.suSitio.gente === o) o.suSitio.gente = null; o.suSitio = null; } continue; } if (o.pos.distanceToSquared(cam) < 900) sentados.push(o); }
    for (const s of puestas) {
      if (s.gente) { if (s.gente.modo !== 'sentado') { s.gente.suSitio = null; s.gente = null; } continue; }
      if (s.libre || s.mia || de.get(s.que).clase === 'agua') continue; let m = null, dm = 1.15 * 1.15;
      for (const o of sentados) { if (o.suSitio || Math.abs(o.pos.y - s.pos.y) > 0.9) continue; const x = s.pos.x - o.pos.x, z = s.pos.z - o.pos.z, d = x * x + z * z; if (d < dm && x * o.frente.x + z * o.frente.z > 0) { dm = d; m = o; } }
      if (!m) continue; s.gente = m; m.suSitio = s; const c = s.c, p = aSuPaso(s.id, mundo.reloj.t), t = mundo.reloj.t; if (!c.va && c.vez === 0 && p.estado === 'servido') { consumos.alcanza(c, p.va); lote.toma(s.h, s.boca = 4.71, c.va); } s.proximo = t + ritmoDe(s.id) * azarDe(s.id, 9);
    }
    const t = mundo.reloj.t; for (const s of puestas) { const o = s.gente; if (!o || t < s.proximo || s.c.estado !== 'servido' || s.c.t >= 0) continue; s.proximo = t + ritmoDe(s.id); if (o.g && o.visible && o.pos.distanceToSquared(cam) < 1600 && !o.atento) { if (!haciendo(o)) haz(o, 'bebe'); } else consumos.toma(s.c); }
  }

  // ── El servicio ──────────────────────────────────────────────────────────────────────────────
  // Un mandado: { o, s, fase, t… }. va → levanta → (ofrece) → regresa → prepara → lleva → pone → casa
  const atajo = creaAtajo(mundo), oficio = o => o.oficio || o.persona?.oficio || '';
  /** El más cercano que pueda ir. Si hay algo en medio (la barra, un muro) primero se le busca por dónde pasar: `quien.directo` lo dice. */
  let directo = true;
  function quienVa(s) {
    let n = 0; for (const T of tareas) if (T.fase !== 'casa') n++; if (!gente || n >= MANDADOS) return null; let m = null, dm = 40; _w.copy(s.pos); _w.y += 0.35;
    for (const o of gente.personas) {
      if (!o.staff || !o.visible || o.mandado || o.atento || o.actua || o.horario || (o.modo !== 'pie' && o.modo !== 'camina') || !ATIENDE.test(oficio(o)) || s.noLlega?.includes(o.k)) continue;
      let d = Math.hypot(o.pos.x - s.pos.x, o.pos.z - s.pos.z); const dy = s.pos.y - o.pos.y; if (d > dm || dy < 0.2 || dy > 1.7) continue;
      _v.copy(o.pos).setY(o.pos.y + 1.15); let libre = !mundo.colisiones.tapado(_v, _w, 1.0); if (libre) { _v.y = o.pos.y + 0.55; _p.set(s.pos.x, _v.y, s.pos.z); libre = !mundo.colisiones.tapado(_v, _p, 1.25); }
      if (!libre) { if (d > 11 || o.modo !== 'pie' || (d += 9) > dm) continue; } dm = d; m = o; directo = libre;
    }
    return m;
  }
  /** Manda a alguien: derecho si tiene el paso libre; si no, cuando se sepa por dónde. */
  function busca(s, o, fase) {
    if (directo) return manda(o, s, fase, null); if (atajo.ocupado) return false; s.busca = o;
    return atajo.busca(o.pos, s.pos, pts => { s.busca = null; const c = s.c; if (!pts || pts.length < 4) { s.noLlega = (s.noLlega || []).concat(o.k); return; }
      if (o.mandado || o.atento || o.actua || o.modo !== 'pie' || c.quien || s.tarea || s.mano || c.t >= 0 || (c.estado === 'servido' && !s.cambia) || (c.estado === 'retirado' && c.otro === undefined)) return; manda(o, s, c.estado === 'retirado' ? 'prepara' : 'va', pts); });
  }
  function manda(o, s, fase, pts) {
    const T = { o, s, fase, t: 0, h: null, puesto: false, dejo: false, vista: -1, charola: new THREE.Matrix4(), casa: o.pos.clone(), giro: o.giro0 ?? o.giro, modo: o.modo, ruta: o.ruta, ss: o.s, dir: o.dir, lado: o.lado, atorado: 0, desvio: 0, tDesvio: 0, fallas: 0, falta: 1e9, sin: 0, pts, i: 0, paso: new THREE.Vector3(), meta: new THREE.Vector3(), total: 0 };
    if (!gente.acompana(o)) return false; if (o.bandeja || o.vaso) deja(o); o.mandado = T; s.tarea = T; consumos.recoge(s.c, o); haz(o, 'charola'); acerca(T); tareas.push(T); return true;
  }
  /** Del lado de la mesa por donde viene, a un paso del vaso. */
  function acerca(T) { T.meta.subVectors(T.o.pos, T.s.pos).setY(0); const l = T.meta.length() || 1; T.meta.multiplyScalar(0.62 / l).add(T.s.pos); T.meta.y = T.o.pos.y; }
  function anda(T, meta, dt, cerca) {
    const o = T.o; let dx = meta.x - o.pos.x, dz = meta.z - o.pos.z; const d = Math.hypot(dx, dz); if (d <= cerca) { o.anda = false; return true; } dx /= d; dz /= d;
    if (d < T.falta - 0.3) { T.falta = d; T.sin = 0; } else if ((T.sin += dt) > 3.5) { T.sin = 0; T.falta = d; T.fallas += 2; }                      // da vueltas y no se acerca
    if ((T.tDesvio -= dt) > 0) { const a = Math.sin(T.desvio), b = Math.cos(T.desvio), x = dx * b - dz * a; dz = dx * a + dz * b; dx = x; }
    const paso = Math.min(d, PASO * dt), c = mundo.colisiones.empuja(o.pos.x + dx * paso, o.pos.y, o.pos.z + dz * paso, 0.26, 1.7), y = jugador._suelo(c.x, c.z, o.pos.y + 0.55), hx = c.x - o.pos.x, hz = c.z - o.pos.z, hizo = hx * dx + hz * dz;
    if (hizo < paso * 0.35 || Math.abs(y - o.pos.y) > 0.6) { if ((T.atorado += dt) > 0.45) { T.atorado = 0; T.fallas++; T.desvio = (T.fallas & 1 ? 1 : -1) * (0.9 + 0.25 * T.fallas); T.tDesvio = 0.9; } if (Math.abs(y - o.pos.y) > 0.6) { o.anda = false; return false; } } else T.atorado = Math.max(0, T.atorado - dt);
    o.pos.set(c.x, o.pos.y + (y - o.pos.y) * Math.min(1, dt * 10), c.z); o.vel = PASO; o.anda = true; if (Math.hypot(hx, hz) > 1e-4) o.giro = Math.atan2(hx, hz); return false;
  }
  /** Hacia la mesa (sentido 1) o de regreso (−1), por los puntos que se hayan encontrado. */
  function recorre(T, sentido, dt) {
    const p = T.pts; if (!p) return anda(T, sentido > 0 ? T.meta : T.casa, dt, 0.25);
    const k = sentido > 0 ? T.i : T.i - 1; if (sentido > 0 ? k * 2 >= p.length : k < 0) return sentido > 0 || anda(T, T.casa, dt, 0.25);
    T.paso.set(p[k * 2], T.o.pos.y, p[k * 2 + 1]); if (anda(T, T.paso, dt, 0.18)) { T.i += sentido; T.falta = 1e9; T.fallas = 0; } return false;
  }
  function pasa(T, fase) { T.fase = fase; T.t = 0; T.fallas = 0; T.dejo = false; T.falta = 1e9; T.sin = 0; }
  /** Ya está a la mano: junto al vaso o, si la barra o la mesa no lo dejan pasar, a un brazo de distancia. */
  const llego = T => { const d = Math.hypot(T.o.pos.x - T.s.pos.x, T.o.pos.z - T.s.pos.z); return (d < 0.66 && !T.pts) || (d < 1.3 && (T.fallas > 0 || T.atorado > 0.25)); };
  const mira = (T, p) => { T.o.giro = Math.atan2(p.x - T.o.pos.x, p.z - T.o.pos.z); T.o.anda = false; T.o.giro0 = T.o.giro; };
  function sobreCharola(T) { lote.mueve(T.h, _m2.makeTranslation(0.02, 0.006, 0.02).premultiply(T.charola)); horizontal(T.h, _m2); }
  /** En qué segundo va el gesto con el que lo levanta o lo pone (si no lo tiene cerca nadie, corre el del mandado). */
  const vaEn = (T, nombre) => { const c = T.o.g?.gesto; return c?.g?.nombre === nombre && !c.sigue ? c.t : c?.sigue?.nombre === nombre ? 0 : T.t; };
  /** El vaso entre la mesa y la charola, llevado por la mano izquierda: `u` 0 en la mesa → 1 en la mano; `v` 0 en la mano → 1 en la charola. */
  function entre(T, u, v) {
    T.s.m.decompose(_p, _q, _s); _v.set(0.02, 0.006, 0.02).applyMatrix4(T.charola);
    if (T.o.g && T.o.huesos && T.o.obj?.visible !== false) { agarre(T.o, 'i', _w); _w.y -= altoDe(T.s) * 0.75; } else { _w.copy(_p).lerp(_v, 0.5); _w.y += 0.1; }
    _p.lerp(_w, u).lerp(_v, v); lote.mueve(T.h, _m2.compose(_p, _q, _s)); lote.ladea(T.h, 0, 0, u > 0.02 ? 1 : 0);
  }
  function tira(T) { if (!T.h) return; if (T.s.h === T.h) quita(T.s); else lote.quita(T.h); T.h = null; T.puesto = false; }          // si aún era el de la mesa, el sitio se entera y lo vuelve a poner
  function suelta(T) {                                                  // se acabó el mandado: cada quien a lo suyo y el reloj vuelve a mandar
    const { o, s } = T; tira(T); if (s.tarea === T) { s.tarea = null; s.ofrece = null; if (s.c.quien === o) consumos.recoge(s.c, null); } o.mandado = null;
    if (o.modo === 'acompana') { o.anda = false; if (T.modo === 'camina' && T.ruta && gente.alPaseo(o, T.ruta, T.ss, T.dir, T.lado)) return; gente.mueve(o, T.casa, 180 - THREE.MathUtils.radToDeg(T.giro), 'pie'); }
  }
  function mandado(T, dt) {
    const { o, s } = T, c = s.c; T.t += dt; T.total += dt; if (s.pos.distanceToSquared(mundo.camara.position) > 3600 && !seVe(o.pos)) { suelta(T); return false; }                      // el visitante ya se fue: lo termina el reloj
    if (o.modo !== 'acompana' || o.mandado !== T) { suelta(T); return false; }                      // alguien se lo llevó a otra cosa
    if (o.atento && T.fase !== 'ofrece') { o.anda = false; return true; }                            // le están hablando
    if (T.vista !== mundo.cuadro) { _q.setFromAxisAngle(Y, o.giro); _v.set(-0.16, 1.12, 0.30).applyQuaternion(_q).add(o.pos); T.charola.compose(_v, _q, _uno); }        // sin gesto que le lleve la mano
    if (T.h && T.puesto) sobreCharola(T);
    if (T.fallas > 7 || T.total > 80) { if (T.fase !== 'casa') { if (T.fase === 'va') s.noLlega = (s.noLlega || []).concat(o.k); tira(T); if (s.tarea === T) { s.tarea = null; s.ofrece = null; consumos.recoge(c, null); } pasa(T, 'casa'); T.total = 40; } else if (!o.visible || !seVe(o.pos) || T.total > 110) { suelta(T); return false; } }
    switch (T.fase) {
      case 'va': case 'lleva': if (recorre(T, 1, dt) || llego(T)) { mira(T, s.pos); pasa(T, T.fase === 'va' ? 'levanta' : 'pone'); _w.copy(s.pos); _w.y += altoDe(s) * 0.8; haz(o, 'charola'); haz(o, T.fase === 'levanta' ? 'levanta_vaso' : 'pone_vaso', { punto: _w, espejo: false }); } break;
      case 'levanta':
        if (!T.dejo && vaEn(T, 'levanta_vaso') > 0.75) { T.dejo = true; if (s.h && !s.mia) { T.h = s.h; if (!s.base && de.get(s.que).base) alza(s); } else { suelta(T); return false; } }
        if (T.h && !T.puesto) { const g = vaEn(T, 'levanta_vaso'); entre(T, tramo(g, 0.75, 1.0), tramo(g, 1.7, 2.05)); if (g > 2.05) { T.puesto = true; const otro = c.otro; consumos.retira(c); consumos.recoge(c, o); if (otro !== undefined) pendientes.add(s); toca('hielos', s.pos, 0.2); } }
        if (T.t > 2.9 && T.t - dt <= 2.9) { _w.copy(s.pos); _w.y += 0.03; haz(o, 'limpia_mesa', { punto: _w, espejo: false }); }
        if (T.t > 5.3) { if (c.otro !== undefined || s.gente) { if (c.otro === undefined) consumos.pide(c, sigueCon(s)); consumos.recoge(c, o); pasa(T, 'regresa'); } else if (jugador.pos.distanceToSquared(s.pos) < 36) { pasa(T, 'ofrece'); s.ofrece = T; T.o.giro0 = T.o.giro = Math.atan2(jugador.pos.x - o.pos.x, jugador.pos.z - o.pos.z); haz(o, 'asiente_poco'); dice(['«¿Le traigo otro?»', '«¿Le preparo otro igual?»', '«¿Se le antoja otro?»']); } else pasa(T, 'casa'); }
        break;
      case 'ofrece': if (c.otro !== undefined) { s.ofrece = null; consumos.recoge(c, o); pasa(T, 'regresa'); } else if (T.t > 9) { s.ofrece = null; consumos.recoge(c, null); s.tarea = null; pendientes.delete(s); pasa(T, 'casa'); } break;
      case 'regresa': if (recorre(T, -1, dt) || T.t > 14) { o.anda = false; if (T.h) { lote.quita(T.h); T.h = null; T.puesto = false; } pasa(T, 'prepara'); } break;
      case 'prepara': if (T.t > 2.4) { s.que = c.otro || s.que; T.h = lote.pon(s.que, T.charola); T.puesto = true; acerca(T); pasa(T, 'lleva'); } break;
      case 'pone':
        { const g = vaEn(T, 'pone_vaso'); if (T.h && g > 0.5) { T.puesto = false; entre(T, 1 - tramo(g, 1.5, 1.8), 1 - tramo(g, 0.5, 0.8)); }
        if (!T.dejo && g > 1.82) { T.dejo = true; if (T.h) { lote.quita(T.h); T.h = null; } s.tarea = null; consumos.repone(c, c.otro); if (!s.gente) dice(['«Que lo disfrute».', '«Aquí tiene. Con permiso».', '«Recién hecho».']); } }
        if (T.t > 3.2) { haz(o, 'reverencia'); pasa(T, 'casa'); } break;
      case 'casa': if (recorre(T, -1, dt)) { suelta(T); return false; } break;
    }
    return true;
  }
  /** ¿Lo tiene enfrente el visitante? Lo que se cambia por reloj espera a que voltee a otro lado. */
  const seVe = p => { _v.copy(p).sub(mundo.camara.position); const d = _v.length(); if (d > CERCA_VE) return false; mundo.camara.getWorldDirection(_w); return d < 1 || _v.dot(_w) / d > 0.35; };
  function atiende() {
    const t = mundo.reloj.t;
    for (const s of pendientes) {
      const c = s.c; if (s.busca) { c.vence = Math.max(c.vence, t + CADA * 2); c.llega = Math.max(c.llega, t + CADA * 2); continue; } if (c.quien || s.tarea || c.t >= 0 || s.mano) continue; if (c.estado === 'servido' && !s.cambia) { pendientes.delete(s); continue; }
      if (c.estado === 'acabado' && t - c.fin < 1.6) continue; s.sin += CADA;
      if (s.pos.distanceToSquared(mundo.camara.position) < CERCA_VE * CERCA_VE) { const o = s.c.estado === 'retirado' || s.h ? quienVa(s) : null; if (o && busca(s, o, c.estado === 'retirado' ? 'prepara' : 'va')) continue; }
      if (s.sin < 30 && seVe(s.pos)) { c.vence = Math.max(c.vence, t + CADA * 2); c.llega = Math.max(c.llega, t + CADA * 2); } else if (s.cambia && c.estado === 'servido' && s.sin > 6) consumos.retira(c);
    }
  }

  // ── Qué hay cerca ────────────────────────────────────────────────────────────────────────────
  const cerca = [], porPoner = [], orden = (a, b) => a.d2 - b.d2; let espera = 0, junto = null;
  function anota(s, cam) { s.d2 = s.pos.distanceToSquared(cam); if (s.d2 > lejos2 * (s.h ? 1.3 : 1)) return; s.turno = turno; if (s.carta) return; if (!s.que || (s.momento !== momento && !s.libre && !s.c.va && s.c.vez === 0 && s.c.estado === 'servido' && !s.gente && !s.mano && (!s.h || s.d2 > 196))) { if (s.h) quita(s); escoge(s); } cerca.push(s); }
  function revisa() {
    const cam = mundo.camara.position; turno++; momento = momentoDe(mundo.amb.hora); cerca.length = 0;
    if (objetos) for (const it of objetos.activos) {
      let l = it.tragos; if (l === undefined || it.base !== it.tragosDe) {
        const q = lugaresDe(it.base); it.tragosDe = it.base; if (!q) { it.tragos = null; continue; }
        const yate = /^yate/.test(it.par?.p.tipo || ''), id = objetos.refDeIt(it).id, va = SITIOS.find(x => x.es.test(it.base)); l = it.tragos = q.map((x, i) => sitio(`${id}:${i}`, id, x, new THREE.Matrix4().multiplyMatrices(it.m, x.m), yate ? 'yate' : va.zona, va));
      }
      if (l) for (const s of l) anota(s, cam);
    }
    for (let i = sueltos.length - 1; i >= 0; i--) { const s = sueltos[i]; if (s.c.estado === 'retirado' && s.c.otro === undefined && !s.tarea) { quita(s); sueltos.splice(i, 1); continue; } anota(s, cam); }
    cerca.sort(orden); const cupo = lote.cuantas - 26; for (let i = cupo; i < cerca.length; i++) cerca[i].turno = -1;                // lo que no cabe es lo más lejano
    for (const s of puestas) if (s.turno !== turno && !s.mia && !s.mano && !s.tarea) { if (s.gente) { s.gente.suSitio = null; s.gente = null; } quita(s); }
    porPoner.length = 0; for (let i = Math.min(cupo, cerca.length) - 1; i >= 0; i--) { const s = cerca[i]; if (!s.h && s.c.estado !== 'retirado') porPoner.push(s); }         // al revés: se van sacando del final, que es lo más cercano
    reparte(); atiende(); ofrece();
  }
  /** La lista general de lo que se puede usar lleva sólo lo que está a la mano. */
  function ofrece() {
    const g = mundo.interacciones; let n = 0; for (let i = 0; i < g.length; i++) if (!g[i].trago) g[n++] = g[i]; g.length = n; junto = null; if (jugador.libre) return;
    const pon1 = s => { if (Math.abs(s.pos.x - jugador.pos.x) > ALCANCE || Math.abs(s.pos.z - jugador.pos.z) > ALCANCE || Math.abs(s.pos.y - jugador.pos.y) > 2.2 || mundo.colisiones.tapado(mundo.camara.position, s.it.pos, 0.5)) return; if (!s.carta && !s.gente && (!junto || s.d2 < junto.d2)) junto = s; if (s.carta) junto ??= s; if (textoDe(s)) g.push(s.it); };
    for (let i = 0; i < cerca.length && cerca[i].d2 < 30; i++) pon1(cerca[i]); if (objetos) for (const it of objetos.activos) if (it.tragos) for (const s of it.tragos) if (s.carta && s.turno === turno && s.d2 < 30) pon1(s);
  }
  const cercano = () => (junto && !junto.carta ? junto : null);

  // ── La carta ─────────────────────────────────────────────────────────────────────────────────
  const carta = creaCartaBebidas(mundo, lista, { pide: (s, id) => api.pide(s, id), zonaDe: s => s?.zona, hora: () => momento });

  const api = {
    lista, de, lote, consumos, sitios, puestas, pendientes, tareas, atajo, usa, revisa, lugaresDe,
    /** El vaso que está a la mano (para la ayuda y las pruebas). */
    get junto() { return junto; },
    /** Abre la carta para pedir algo a ese lugar (o al más cercano). */
    carta(s = cercano()) { return carta?.abre(s && !s.carta ? s : cercano()); },
    /** Pide una bebida para un lugar: si hay un vaso, se llevan ése y traen el nuevo. */
    pide(s, id) {
      s ??= cercano(); if (!s?.c || s.carta || s.gente || !de.has(id)) return false; consumos.pide(s.c, id); if (s.c.estado === 'servido') s.cambia = true; pendientes.add(s); s.sin = 0; s.ofrece = null;
      dice([`«${de.get(id).nombre}, enseguida».`, `«Muy buena elección. Ya viene».`]); return true;
    },
    /** Un vaso suelto donde se diga (lo que sirve la cafetera, la jarra…). Se llena con `llena(s, 0…1)`. Si ahí ya hay uno sin acabar, devuelve null. */
    sirve(id, m, cual) {
      const b = de.get(id); if (!b) return null; let s = sitios.get(cual); if (s?.h || (s && sueltos.includes(s))) return null;
      s ??= sitio(cual, cual, { ob: id }, m.clone(), b.zonas[0], { clases: [b.clase] }); s.libre = true; s.que = id; s.momento = momento;
      if (!s.c) { s.c = consumos.abre('b:' + cual, { clase: b.clase === 'shot' ? 'shot' : 'bebida', que: id, pos: s.pos, zona: s.zona }); s.c.sitio = s; } else consumos.repone(s.c, id);
      s.vierte = 0; s.turno = turno; s.d2 = s.pos.distanceToSquared(mundo.camara.position); sueltos.push(s); if (!s.h) pon(s); return s;
    },
    llena(s, u) { s.vierte = u; if (s.h) lote.nivel(s.h, Math.max(0.001, s.c.queda * u)); },
    /** ¿Sigue ahí, sin levantar? */
    ocupado(cual) { const s = sitios.get(cual); return !!s && sueltos.includes(s); },
    estado: () => ({ puestas: puestas.size, copias: lote.n, tope: lote.cuantas, sitios: sitios.size, finas: lote.dondeFina.size, mandados: tareas.length, llamadas: lote.n ? 2 : 0, tipos: lote.ligeras.size }),
    actualiza(dt, t) {
      if (muestra.ver) lote.muestra(muestra, false);
      if ((espera -= dt) <= 0) { espera = CADA; revisa(); }
      let nuevas = 1; for (let n = 8; n > 0 && porPoner.length; n--) { const s = porPoner[porPoner.length - 1]; if (!lote.ligeras.has(lote.num.get(s.que)) && nuevas-- <= 0) break; porPoner.pop(); if (!s.h && s.turno === turno && s.c.estado !== 'retirado') pon(s); }        // un modelo nuevo por cuadro, para no dar tirones
      consumos.avanza(dt);
      for (let i = mias.length - 1; i >= 0; i--) { const s = mias[i]; if (s.h && s.mia && s.c.t >= 0) { enMano(s, s.c.t / s.c.K.dura); continue; } mias.splice(i, 1); s.mia = false; if (s.h) { baja(s); toca('copa_mesa', s.pos, 0.5); } }
      atajo.actualiza(); for (let i = tareas.length - 1; i >= 0; i--) if (!mandado(tareas[i], dt)) tareas.splice(i, 1);
      for (const s of puestas) if (s.h) { const q = s.c.queda * s.vierte; if (s.vierte === 1 && s.h.queda !== q) lote.nivel(s.h, q); if (s.h.sorbos !== s.c.va) lote.toma(s.h, s.boca || 4.71, s.c.va); }
      if (gente) for (const c of consumos.vivos) { const v = c.persona?.suVaso; if (v?.h && v.h.queda !== c.queda) { lote.nivel(v.h, c.queda); if (v.h.sorbos !== c.va) lote.toma(v.h, 4.71, c.va); } }
      lote.actualiza(t, mundo.camara.position, N.cerca); carta?.actualiza(dt, junto && !junto.carta || junto ? junto : null);
    },
    desmonta() {
      if (gente?.util) { gente.util.sirve = gente.util.guarda = null; for (const o of gente.personas) { o.vaso = o.suVaso = o.suSitio = o.bandeja = null; } } for (const T of tareas) suelta(T);
      if (objetos) for (const it of objetos.activos) it.tragos = undefined; const g = mundo.interacciones; for (let i = g.length - 1; i >= 0; i--) if (g[i].trago) g.splice(i, 1); carta?.quita(); lote.suelta();
    },
  };
  return api;
}
