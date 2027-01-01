// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de PLATILLOS: la comida servida en la isla, cómo se va acabando y quién recoge el plato.
//   modelos/platillos/   49 platos con sus cinco estados (los amasa herramientas/platillos/)     platillos_lote.js   cómo se dibujan (una llamada para todos)
//   consumo.js           la cuenta de mordidas, vacíos y repuestos      modelos/objetos/usos.json   en qué punto de cada conjunto va un plato
// Los conjuntos (mesas puestas, barras, mesitas) sólo apartan el LUGAR. Aquí se decide qué lleva: algo de la carta que se sirva en ese sitio y a esa
// hora —chilaquiles en la mañana, rib eye en la noche—, siempre lo mismo para el mismo lugar. No cambia mientras alguien lo tenga enfrente.
//   · El visitante le da una mordida (o lo prueba con el cubierto) y el plato pasa por sus estados. Quien está sentado se come lo suyo a su paso.
//   · Al acabarse, el mesero o mayordomo más cercano con el paso libre va, se lleva el plato y ofrece otra cosa de la carta. Si dices que sí, la trae.
//     No se crea gente: es quien ya trabaja ahí. Lejos, o si nadie puede llegar, manda el reloj de consumo.js.
// Para otras capas:  sirve(id, matriz, cual)  pone un plato suelto (el que va bajo la campana, el picnic)      levanta(cual)  lo quita
// Agregar un plato = una función en herramientas/platillos/cocina_*.py. Que se sirva en otro lado = un renglón de SITIOS.
import * as THREE from 'three';
import { tabla } from '../nucleo/carga.js';
import { D } from '../nucleo/datos.js';
import { sorteo } from '../nucleo/sorteo.js';
import { haz, haciendo, suelta as baja } from '../gente/gestos.js';
import { material } from '../materiales/materiales.js';
import { SITIO } from '../materiales/comida_tabla.js';
import { LotePlatillos } from './platillos_lote.js';
import { Consumos, aSuPaso, ritmoDe, azarDe } from './consumo.js';

/** Lo que se antoja con los pies en la arena, y lo que se pide al cuarto. */
const PLAYA = ['burger_wagyu', 'tacos_camaron_pastor', 'tacos_al_pastor', 'tostadas_atun', 'ceviche_acapulco', 'ceviche_corvina', 'coctel_camaron', 'club_sandwich', 'lobster_roll', 'pulpo_olivo', 'pizza_lena', 'ensalada_griega', 'langosta', 'costillas_bbq', 'plato_fruta', 'hot_cakes_elote', 'chilaquiles', 'desayuno_isla', 'huevos_rancheros'];
const CUARTO = ['club_sandwich', 'burger_wagyu', 'pasta_tartufo', 'ensalada_griega', 'sopa_tortilla', 'plato_fruta', 'desayuno_isla', 'hot_cakes_elote', 'huevos_rancheros'];
/** Qué se sirve en cada conjunto. `lista`: de ahí se escoge · `hora`: fija el momento · `fijo`: el plato que dice el conjunto y no se toca · `aSuHora`: sólo está a la hora de comer. */
const SITIOS = [
  { es: /^cocina_pase/, fijo: true },
  { es: /^villa_cama_desayuno/, hora: 'desayuno' },
  { es: /^puesto_postre/, postre: true },
  { es: /^(puesto_servido_casual|barra_puesto_playa|resort_mesita_palapa)/, lista: PLAYA },
  { es: /^puesto_casual/, lista: PLAYA, aSuHora: true },
  { es: /^mesita/, lista: CUARTO, aSuHora: true },
  { es: /./ },
];
/** Lo del centro de la mesa no se cambia por un plato fuerte: cada uno tiene los suyos. */
const CENTROS = {
  guacamole: { desayuno: ['plato_fruta'], comida: ['guacamole'], cena: ['guacamole'] },
  canasta_totopos: { desayuno: ['panera'], comida: ['canasta_totopos'], cena: ['canasta_totopos'] },
  paella: { aSuHora: true, desayuno: ['desayuno_isla', 'shakshuka'], comida: ['paella', 'pesca_talla', 'langosta'], cena: ['paella', 'pizza_lena', 'langosta'] },
  pizza_lena: { aSuHora: true, desayuno: ['shakshuka', 'plato_fruta'], comida: ['pizza_lena', 'paella', 'costillas_bbq'], cena: ['pizza_lena', 'rib_eye', 'costillas_bbq'] },
  pesca_talla: { aSuHora: true, desayuno: ['plato_fruta', 'desayuno_isla'], comida: ['pesca_talla', 'paella', 'langosta'], cena: ['pesca_talla', 'langosta', 'paella'] },
};
const POSTRES = { desayuno: ['plato_fruta', 'churros', 'hot_cakes_elote'], comida: ['pastel_chocolate', 'tres_leches', 'flan', 'helado', 'churros'], cena: ['pastel_chocolate', 'tres_leches', 'flan', 'helado', 'churros'] };
const ATIENDE = /meser|barten|sobrecargo|mayordom|capit[aá]na? de meseros|ayudante/, PORCIONES = 4;       // cuatro porciones: la cuarta deja el plato limpio
const ALCANCE = 3.2, CADA = 0.35, CERCA_VE = 24, PASO = 1.4, MANDADOS = 2, SOLO = 100, VACIO = [];
const momentoDe = h => (h >= 5 && h < 11.75 ? 'desayuno' : h >= 11.75 && h < 18 ? 'comida' : 'cena');
const deComer = h => (h >= 7 && h < 11) || (h >= 12.5 && h < 17) || (h >= 19 && h < 23);
const suave = x => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x)), tramo = (t, a, b) => suave((t - a) / (b - a));
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _e = new THREE.Euler(0, 0, 0, 'YXZ'), _p = new THREE.Vector3(), _v = new THREE.Vector3(), _w = new THREE.Vector3(), _s = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0);

/** El tenedor con su bocado (o el bocado solo, si eso se come con la mano): una malla, y sólo mientras le das la mordida. */
function creaBocado() {
  const P = [], N = [], U = [], C = [], I = [], a = SITIO.acero, l = SITIO.miga;
  const caja = (x, y, z, w, h, d, uv, gira = 0) => { const g = new THREE.BoxGeometry(w, h, d).rotateX(gira).translate(x, y, z), n = P.length / 3; P.push(...g.attributes.position.array); N.push(...g.attributes.normal.array); for (let i = 0; i < 24; i++) { U.push(...uv); C.push(1, 1, 1, 0.1); } for (const i of g.index.array) I.push(i + n); };
  caja(0, 0.013, 0.145, 0.009, 0.0026, 0.115, a, 0.05); caja(0, 0.009, 0.072, 0.006, 0.0026, 0.05, a, 0.12); caja(0, 0.0035, 0.040, 0.021, 0.0022, 0.020, a, 0.22); for (const x of [-0.0085, -0.0028, 0.0028, 0.0085]) caja(x, 0.002, 0.012, 0.0024, 0.0020, 0.042, a, -0.06);
  const cubierto = I.length, b = new THREE.IcosahedronGeometry(0.0145, 4), q = b.attributes.position, n0 = P.length / 3;
  for (let i = 0; i < q.count; i++) { const x = q.getX(i), y = q.getY(i), z = q.getZ(i), k = 1 + 0.13 * Math.sin(x * 420 + 1) * Math.cos(z * 380) + 0.09 * Math.sin(y * 610 + z * 300) + 0.05 * Math.sin(x * 1100 + z * 900); P.push(x * 1.15 * k, y * 0.72 * k + 0.006, z * k + 0.004); N.push(x / 0.0145, y / 0.0145, z / 0.0145); U.push(l[0] + x * 3, l[1] + (z + y) * 2.4); const s = 0.80 + 0.20 * Math.sin(x * 700 + y * 500); C.push(s, s, s, 0.22); I.push(n0 + i); }
  const g = new THREE.BufferGeometry().setIndex(I); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('color', new THREE.Uint8BufferAttribute(C.map(v => v * 255), 4, true));
  const base = g.attributes.color.array.slice(), m = new THREE.Mesh(g, material('platillo')); Object.assign(m, { name: 'platillos:bocado', visible: false, frustumCulled: false, castShadow: false, matrixAutoUpdate: false }); m.raycast = () => {};
  m.userData.pinta = c => { const k = g.attributes.color; for (let i = n0; i < k.count; i++) { k.array[i * 4] = base[i * 4] * c.r; k.array[i * 4 + 1] = base[i * 4 + 1] * c.g; k.array[i * 4 + 2] = base[i * 4 + 2] * c.b; } k.needsUpdate = true; };
  m.userData.trozos = (tenedor, comida) => g.setDrawRange(tenedor ? 0 : cubierto, (tenedor ? cubierto : 0) + (comida ? I.length - cubierto : 0)); return m;
}

export async function monta(mundo) {
  const { capas, jugador } = mundo, objetos = capas.objetos, gente = capas.gente?.personas ? capas.gente : null, N = mundo.calidad.platillos, r = sorteo(173);
  const [carta, { puestos }] = await Promise.all([tabla('./modelos/platillos/platillos.json'), tabla('./modelos/objetos/usos.json')]);
  const ids = Object.keys(carta), lote = new LotePlatillos(mundo, carta, N), consumos = new Consumos(() => mundo.reloj.t), bocado = creaBocado();
  let armado = 0;                                                        // 0 todavía no · 1 bajando · 2 listo. No se baja nada hasta que haya un plato a la vista
  async function arma() {
    armado = 1;
    try { await lote.arma(); if (armado < 0) return; lote.grupo.add(bocado); const muestra = lote.pon(ids[0], 0, _m.makeTranslation(0, -400, 0)); bocado.visible = true; await mundo.estrena(lote.grupo); bocado.visible = false; lote.quita(muestra); if (armado < 0) return; mundo.escena.add(lote.grupo); armado = 2; }
    catch (err) { console.error('[platillos]', err); armado = 0; espera = 8; }
  }

  // ── Dónde va un plato: se saca una vez por conjunto ──────────────────────────────────────────
  const lugares = new Map(), radioDe = id => { const c = carta[id].caja; return Math.max(-c[0], -c[1], c[3], c[4]); };
  function lugaresDe(clave) {
    const k = clave.indexOf('~'); if (k > 0) clave = clave.slice(0, k); let l = lugares.get(clave); if (l !== undefined) return l;
    l = null; for (const [ob, x, y, z, rz, s] of puestos[clave] || VACIO) { if (!carta[ob]) continue; const T = g => new THREE.Matrix4().compose(new THREE.Vector3(x, z, -y), new THREE.Quaternion().setFromAxisAngle(Y, THREE.MathUtils.degToRad(g)), new THREE.Vector3(s, s, s)); (l ??= []).push({ ob, s, m: T(rz || 0), recta: T(/^(puesto|barra)/.test(clave) ? 0 : rz || 0) }); }
    lugares.set(clave, l); return l;
  }

  // ── Qué toca en cada lugar ───────────────────────────────────────────────────────────────────
  const surtidos = new Map(), FUERTES = new Set(['fuerte', 'entrada', 'crudo', 'sopa', 'desayuno']);
  /** Lo que puede ir ahí a esa hora. */
  function surtido(s, hora) {
    const k = `${s.ob}/${s.va.es}/${hora}/${s.esc}`; let l = surtidos.get(k); if (l) return l; const c = CENTROS[s.ob], a = carta[s.ob].clase;
    if (s.va.postre) l = POSTRES[hora]; else if (c && !s.va.lista) l = c[hora]; else if (a === 'botana' || a === 'centro') l = s.va.lista && s.ob === 'guacamole' && hora === 'desayuno' ? ['plato_fruta'] : [s.ob];
    else l = (s.va.lista || ids).filter(id => FUERTES.has(carta[id].clase) && carta[id].sirve.includes(hora));
    if (s.esc < 0.85) { const R = radioDe(s.ob) * 1.13; const q = l.filter(id => radioDe(id) <= R); if (q.length) l = q; }                   // en una mesita chica, lo que quepa
    if (!l.length) l = [s.ob]; surtidos.set(k, l); return l;
  }
  function elige(s, hora) { if (s.va.fijo) return s.ob; const h = s.va.hora || hora, l = surtido(s, h); r.en(s.id + h); if (r() < 0.34 && l.includes(s.ob)) return s.ob; return l[r() * l.length | 0]; }
  /** Lo que sigue en esa mesa: a veces otro plato, a veces el postre. */
  function sigueCon(s) { const h = s.va.hora || momento; r.en(`${s.id}v${s.c.vez}`); const l = !s.va.postre && FUERTES.has(carta[s.que].clase) && r() < 0.5 && s.esc >= 0.85 ? POSTRES[h] : surtido(s, h); let id = l[r() * l.length | 0]; if (id === s.que) id = l[(l.indexOf(id) + 1) % l.length]; return id; }

  // ── Los sitios: cada lugar que alguien ha tenido cerca (así se acuerda de cómo quedó) ─────────
  const sitios = new Map(), sueltos = [], puestas = new Set(), pendientes = new Set(), tareas = [];
  let turno = 0, momento = momentoDe(mundo.amb.hora), aLaMesa = true, espera = 0;
  function sitio(id, q, m, recta, va) {
    let s = sitios.get(id); if (s) return s;
    s = { id, ob: q.ob, esc: q.s, va, m, recta, pos: new THREE.Vector3().setFromMatrixPosition(m), aSuHora: !!(va.aSuHora || CENTROS[q.ob]?.aSuHora && !/^centro/.test(q.conjunto || '')), que: null, momento: '', h: null, c: null, d2: 0, gente: null, proximo: 0, turno: 0, mia: false, tarea: null, ofrece: null, sug: null, cambia: false, sin: 0, libre: false, humo: 0, it: null };
    s.it = { pos: s.pos.clone(), radio: 1.4, punto: true, plato: s, texto: () => textoDe(s), accion: () => usa(s) }; s.it.pos.y += 0.05; sitios.set(id, s); return s;
  }
  function escoge(s) { s.momento = momento; s.que = elige(s, momento); if (!s.c) { s.c = consumos.abre('p:' + s.id, { clase: 'comida', que: s.que, pos: s.pos, porciones: PORCIONES }); s.c.sitio = s; } else s.c.que = s.que; }
  const estadoDe = c => (c.estado === 'servido' ? Math.min(3, Math.round(Consumos.etapa(c))) + (c.t >= 0 && Consumos.etapa(c) > 3.5 ? 1 : 0) : 4);
  const matriz = s => { const c = carta[s.que].caja; return (c[3] - c[0]) / (c[4] - c[1]) > 1.2 || carta[s.que].mano ? s.recta : s.m; };        // tablas, tacos y lo que se toma con la mano van derechos frente a quien come
  function pon(s) { s.h = lote.pon(s.que, estadoDe(s.c), matriz(s)); if (!s.h) return false; puestas.add(s); s.it.pos.y = s.pos.y + Math.min(0.09, carta[s.que].caja[5] * s.esc) * 0.7; return true; }
  function quita(s) { if (s.h) { lote.quita(s.h); s.h = null; } puestas.delete(s); s.mia = false; }

  // ── Lo que pasa con cada uno ─────────────────────────────────────────────────────────────────
  consumos.al('acabar', c => { const s = c.sitio; pendientes.add(s); if (s.gente) consumos.pide(c, sigueCon(s)); });
  consumos.al('retirar', c => { const s = c.sitio; if (s.tarea && s.tarea.h === s.h) { s.h = null; puestas.delete(s); } else quita(s); s.cambia = false; s.sug = null; if (c.otro === undefined && !s.libre) pendientes.add(s); });
  consumos.al('servir', c => { const s = c.sitio; s.que = c.que; s.momento = momento; pendientes.delete(s); s.sin = 0; s.sug = null; if (s.turno === turno && !s.h && armado === 2) pon(s); toca('copa_mesa', s.pos, 0.35); });
  const toca = (n, pos, vol = 0.5) => capas.sonido?.toca?.(n, pos, { vol }), dice = f => capas.usos?.dice?.(f), nombre = id => carta[id].nombre;

  // ── El visitante ─────────────────────────────────────────────────────────────────────────────
  let mia = null, sono = 0; const _c = new THREE.Color();
  function textoDe(s) {
    const c = s.c; if (!c || s.gente || s.va.fijo || mia || c.otro !== undefined || s.libre && c.estado !== 'servido') return '';
    if (c.estado === 'servido') return s.h ? (carta[s.que].mano ? (c.va ? 'Otra mordida' : `Darle una mordida · ${nombre(s.que)}`) : c.va ? 'Otro bocado' : `Probar · ${nombre(s.que)}`) : '';
    s.sug ??= sigueCon(s); return `Pedir otra cosa · ${nombre(s.sug)}${mundo.contrata?.letrero('c_' + s.sug) || ''}`;
  }
  function usa(s) {
    const c = s.c; if (s.gente || mia || s.va.fijo) return false;
    if (c.estado === 'servido') { if (!s.h || !consumos.toma(c)) return false; mia = s; s.mia = true; sono = 0; bocado.userData.pinta(lote.color(s.que, _c)); return true; }
    if (c.otro !== undefined) return false; const que = s.sug || sigueCon(s); mundo.contrata?.pide('c_' + que); return api.pide(s, que);
  }
  /** Del plato a la boca: baja, pica (justo cuando cambia el plato), sube y desaparece. `u` = avance de la mordida (0 a 1). */
  function enMano(s, u) {
    const tenedor = !carta[s.que].mano, sentado = capas.yo?.sentado, pica = tramo(u, 0, 0.30), sube = tramo(u, 0.50, 0.72), va = tramo(u, 0.84, 1), lleva = u > 0.47 && u < 0.80;
    _w.set(jugador.pos.x, jugador.pos.y + (jugador.libre ? 0 : sentado ? 1.16 : jugador.ojos), jugador.pos.z); _e.set(jugador.incl, -jugador.rumbo, 0); _q.setFromEuler(_e);          // los ojos en este mismo cuadro: la cámara se acomoda después que las capas
    _v.set(0.17, -0.20, -0.34).applyQuaternion(_q).add(_w); _p.copy(s.pos); _p.y += Math.min(0.08, carta[s.que].caja[5] * s.esc * 0.8); _s.subVectors(_w, s.pos).setY(0).setLength(0.05); _p.add(_s);
    _v.lerp(_p, pica); _v.y += 0.06 * Math.sin(Math.PI * pica); _s.set(0.015, -0.115, -0.25).applyQuaternion(_q).add(_w); _v.lerp(_s, sube); _v.y -= 0.35 * va;
    _e.set(-0.75 + 0.55 * sube, -jugador.rumbo + 0.35 * (1 - sube), 0.12); _q2.setFromEuler(_e); const k = tenedor ? 0.85 : 0.95;
    bocado.visible = tenedor ? u > 0.02 && u < 0.98 : lleva; bocado.userData.trozos(tenedor, lleva); bocado.matrix.compose(_v, _q2, _s.set(k, k, k)); bocado.matrixWorldNeedsUpdate = true;
    if (sono < 1 && u > 0.40) { sono = 1; if (tenedor) toca('cubierto', s.pos, 0.3); } if (sono < 2 && u > 0.76) { sono = 2; toca('mordida', _w, 0.45); }
  }

  // ── La gente: quién está sentado frente a cada plato; ése es suyo ─────────────────────────────
  const sentados = [];
  function reparte() {
    if (!gente) return; sentados.length = 0; const cam = mundo.camara.position, t = mundo.reloj.t;
    for (const o of gente.personas) { if (o.modo !== 'sentado') { if (o.suPlato) { if (o.suPlato.gente === o) o.suPlato.gente = null; o.suPlato = null; } continue; } if (!o.suPlato && o.pos.distanceToSquared(cam) < 900) sentados.push(o); }
    for (const s of puestas) {
      if (s.gente) { if (s.gente.suPlato !== s) s.gente = null; continue; } if (s.libre || s.mia || s.va.fijo || carta[s.que].clase === 'botana' || carta[s.que].clase === 'centro') continue; let m = null, dm = 0.95 * 0.95;
      for (const o of sentados) { if (o.suPlato || Math.abs(o.pos.y - s.pos.y) > 0.9) continue; const x = s.pos.x - o.pos.x, z = s.pos.z - o.pos.z, d = x * x + z * z; if (d < dm && x * o.frente.x + z * o.frente.z > 0.6 * Math.sqrt(d)) { dm = d; m = o; } }
      if (!m) continue; s.gente = m; m.suPlato = s; const c = s.c; if (!c.va && c.vez === 0) { const p = aSuPaso(s.id, t, 'comida'); if (p.estado === 'servido') consumos.alcanza(c, p.va); } s.proximo = t + ritmoDe(s.id, 'comida') * azarDe(s.id, 9);
    }
    for (const s of puestas) { const o = s.gente; if (!o || t < s.proximo || s.c.estado !== 'servido' || s.c.t >= 0) continue; if (o.g && o.visible && !o.atento && o.pos.distanceToSquared(cam) < 1600) { if (haciendo(o)) { s.proximo = t + 3; continue; } haz(o, 'come'); } s.proximo = t + ritmoDe(s.id, 'comida'); consumos.toma(s.c); }
  }

  // ── El servicio: { o, s, fase, t… }.  va → levanta → (ofrece) → regresa → prepara → lleva → pone → casa ──
  function quienVa(s) {
    if (!gente || tareas.length >= MANDADOS) return null; let m = null, dm = 32; _w.copy(s.pos); _w.y += 0.35;
    for (const o of gente.personas) {
      if (!o.staff || !o.visible || o.mandado || o.atento || o.actua || o.horario || (o.modo !== 'pie' && o.modo !== 'camina') || !ATIENDE.test(o.oficio || o.persona?.oficio || '')) continue;
      const d = Math.hypot(o.pos.x - s.pos.x, o.pos.z - s.pos.z), dy = s.pos.y - o.pos.y; if (d > dm || dy < 0.2 || dy > 1.7) continue; _v.copy(o.pos).setY(o.pos.y + 1.15); if (mundo.colisiones.tapado(_v, _w, 1.0)) continue; dm = d; m = o;
    }
    return m;
  }
  function manda(o, s, fase) {
    const T = { o, s, fase, t: 0, h: null, lleva: false, dejo: false, casa: o.pos.clone(), giro: o.giro0 ?? o.giro, modo: o.modo, ruta: o.ruta, ss: o.s, dir: o.dir, lado: o.lado, atorado: 0, desvio: 0, tDesvio: 0, fallas: 0, meta: new THREE.Vector3(), total: 0 };
    if (!gente.acompana(o)) return false; o.mandado = T; s.tarea = T; consumos.recoge(s.c, o); T.meta.subVectors(o.pos, s.pos).setY(0); T.meta.multiplyScalar(0.62 / (T.meta.length() || 1)).add(s.pos); T.meta.y = o.pos.y; tareas.push(T); return true;
  }
  function anda(T, meta, dt, cerca) {
    const o = T.o; let dx = meta.x - o.pos.x, dz = meta.z - o.pos.z; const d = Math.hypot(dx, dz); if (d <= cerca) { o.anda = false; return true; } dx /= d; dz /= d;
    if ((T.tDesvio -= dt) > 0) { const a = Math.sin(T.desvio), b = Math.cos(T.desvio), x = dx * b - dz * a; dz = dx * a + dz * b; dx = x; }
    const paso = Math.min(d, PASO * dt), c = mundo.colisiones.empuja(o.pos.x + dx * paso, o.pos.y, o.pos.z + dz * paso, 0.26, 1.7), y = jugador._suelo(c.x, c.z, o.pos.y + 0.55), hx = c.x - o.pos.x, hz = c.z - o.pos.z;
    if (Math.abs(y - o.pos.y) > 0.6) { T.fallas = 9; o.anda = false; return false; }
    if (hx * dx + hz * dz < paso * 0.35) { if ((T.atorado += dt) > 0.45) { T.atorado = 0; T.fallas++; T.desvio = (T.fallas & 1 ? 1 : -1) * (0.9 + 0.25 * T.fallas); T.tDesvio = 0.9; } } else T.atorado = Math.max(0, T.atorado - dt);
    o.pos.set(c.x, o.pos.y + (y - o.pos.y) * Math.min(1, dt * 10), c.z); o.vel = PASO; o.anda = true; if (Math.hypot(hx, hz) > 1e-4) o.giro = Math.atan2(hx, hz); return false;
  }
  const pasa = (T, fase) => { T.fase = fase; T.t = 0; T.fallas = 0; T.dejo = false; }, mira = (T, p) => { T.o.giro = T.o.giro0 = Math.atan2(p.x - T.o.pos.x, p.z - T.o.pos.z); T.o.anda = false; };
  /** El plato entre la mesa (0) y las manos de quien lo lleva (1). */
  function entre(T, u) { const { o, s } = T; matriz(s).decompose(_p, _q, _s); _q2.setFromAxisAngle(Y, o.obj?.rotation.y ?? o.giro); _v.set(0.02, 1.11, 0.36).applyQuaternion(_q2).add(o.pos); _p.lerp(_v, u); _p.y += 0.08 * Math.sin(Math.PI * u); _q.slerp(_q2, u); lote.mueve(T.h, _m.compose(_p, _q, _s)); }
  function suelta(T) {
    const { o, s } = T; if (T.h) { lote.quita(T.h); T.h = null; } baja(o); if (s.tarea === T) { s.tarea = null; s.ofrece = null; if (s.c.quien === o) consumos.recoge(s.c, null); } o.mandado = null;
    if (o.modo === 'acompana') { o.anda = false; if (T.modo === 'camina' && T.ruta && gente.alPaseo(o, T.ruta, T.ss, T.dir, T.lado)) return; gente.mueve(o, T.casa, 180 - THREE.MathUtils.radToDeg(T.giro), 'pie'); }
  }
  function mandado(T, dt) {
    const { o, s } = T, c = s.c; T.t += dt; T.total += dt; if (o.modo !== 'acompana' || o.mandado !== T) { suelta(T); return false; } if (o.atento && T.fase !== 'ofrece') { o.anda = false; return true; }
    if (T.h && T.lleva) entre(T, 1);
    if (T.fallas > 7 || T.total > 80) { if (T.fase !== 'casa') { if (T.h) { lote.quita(T.h); T.h = null; } baja(o); if (s.tarea === T) { s.tarea = null; s.ofrece = null; consumos.recoge(c, null); } pasa(T, 'casa'); T.total = 40; } else if (!o.visible || !seVe(o.pos) || T.total > 110) { suelta(T); return false; } }
    switch (T.fase) {
      case 'va': case 'lleva': if (anda(T, T.meta, dt, 0.2) || Math.hypot(o.pos.x - s.pos.x, o.pos.z - s.pos.z) < 0.68) { mira(T, s.pos); pasa(T, T.fase === 'va' ? 'levanta' : 'pone'); haz(o, 'lleva_pieza'); } break;
      case 'levanta':
        if (!T.dejo && T.t > 0.9) { T.dejo = true; if (!s.h || s.mia) { suelta(T); return false; } T.h = s.h; toca('cubierto', s.pos, 0.25); }
        if (T.h && !T.lleva) { entre(T, tramo(T.t, 0.9, 1.7)); if (T.t > 1.7) { T.lleva = true; consumos.retira(c); consumos.recoge(c, o); } }
        if (T.t > 2.4) { if (c.otro !== undefined || s.gente) { if (c.otro === undefined) consumos.pide(c, sigueCon(s)); consumos.recoge(c, o); pasa(T, 'regresa'); } else if (jugador.pos.distanceToSquared(s.pos) < 36) { s.sug ??= sigueCon(s); s.ofrece = T; pasa(T, 'ofrece'); o.giro = o.giro0 = Math.atan2(jugador.pos.x - o.pos.x, jugador.pos.z - o.pos.z); dice([`«¿Le traigo algo más? Hoy está muy bueno: ${nombre(s.sug)}».`, `«¿Se le antoja otra cosa? Le recomiendo: ${nombre(s.sug)}».`]); } else pasa(T, 'regresa'); }
        break;
      case 'ofrece': if (c.otro !== undefined || T.t > 9) { s.ofrece = null; consumos.recoge(c, c.otro !== undefined ? o : null); pasa(T, 'regresa'); } break;
      case 'regresa': if (anda(T, T.casa, dt, 0.35)) { if (T.h) { lote.quita(T.h); T.h = null; T.lleva = false; } baja(o); if (c.otro !== undefined && c.quien === o) pasa(T, 'prepara'); else { s.tarea = null; pasa(T, 'casa'); } } break;
      case 'prepara': if (T.t > 5) { s.que = c.otro; T.h = lote.pon(s.que, 0, s.m); T.lleva = true; haz(o, 'lleva_pieza'); pasa(T, 'lleva'); } break;
      case 'pone':
        if (T.h && T.t > 0.9) { T.lleva = false; entre(T, 1 - tramo(T.t, 0.9, 1.8)); }
        if (!T.dejo && T.t > 1.8) { T.dejo = true; baja(o); if (T.h) { lote.quita(T.h); T.h = null; } s.tarea = null; consumos.repone(c, c.otro); if (!s.gente) dice([`«${nombre(s.que)}. Buen provecho».`, '«Con cuidado, el plato viene caliente».', '«Que lo disfrute».']); }
        if (T.t > 3) { if (!s.gente) haz(o, 'reverencia'); pasa(T, 'casa'); } break;
      case 'casa': if (anda(T, T.casa, dt, 0.25)) { suelta(T); return false; } break;
    }
    return true;
  }
  /** ¿Lo tiene enfrente el visitante? Lo que se cambia por reloj espera a que voltee a otro lado. */
  const seVe = p => { _v.copy(p).sub(mundo.camara.position); const d = _v.length(); if (d > CERCA_VE) return false; mundo.camara.getWorldDirection(_w); return d < 1 || _v.dot(_w) / d > 0.35; };
  function atiende() {
    const t = mundo.reloj.t;
    for (const s of pendientes) {
      const c = s.c; if (c.quien || s.tarea || c.t >= 0 || s.mia) continue; if (c.estado === 'servido' && !s.cambia) { pendientes.delete(s); continue; } if (c.estado === 'acabado' && t - c.fin < 2.4) continue; s.sin += CADA;
      if (c.estado === 'retirado' && c.otro === undefined) { if (t - c.fin > SOLO && !seVe(s.pos)) consumos.repone(c, elige(s, momento)); continue; }                          // nadie pidió nada: la mesa se vuelve a poner cuando no la ven
      if (s.pos.distanceToSquared(mundo.camara.position) < CERCA_VE * CERCA_VE) { const o = c.estado === 'retirado' || s.h ? quienVa(s) : null; if (o && manda(o, s, 'va')) { if (c.estado === 'retirado') pasa(o.mandado, 'prepara'); continue; } }
      if (s.cambia && c.estado === 'servido') { if (s.sin > 8) consumos.retira(c); } else if (s.sin < 30 && seVe(s.pos)) { c.vence = Math.max(c.vence, t + CADA * 2); c.llega = Math.max(c.llega, t + CADA * 2); }
    }
  }

  // ── Qué hay cerca ────────────────────────────────────────────────────────────────────────────
  const cerca = [], vistos = [], porPoner = [], lejos2 = N.lejos * N.lejos, orden = (a, b) => a.d2 - b.d2;
  function anota(s, cam) {
    s.d2 = s.pos.distanceToSquared(cam); if (s.d2 > lejos2 * (s.h ? 1.25 : 1)) return;
    if (s.aSuHora && !aLaMesa && !s.mia && !s.tarea && (!s.h || s.d2 > 64)) return;                                                             // fuera de hora no hay plato (y no se esfuma si lo estás viendo)
    s.turno = turno; const c = s.c; if (!s.que || (s.momento !== momento && !s.libre && !s.gente && !s.mia && c.va === 0 && c.t < 0 && c.vez === 0 && c.estado === 'servido' && (!s.h || s.d2 > 196))) { if (s.h) quita(s); escoge(s); } cerca.push(s);
  }
  function revisa() {
    const cam = mundo.camara.position, hora = mundo.amb.hora; turno++; momento = momentoDe(hora); aLaMesa = deComer(hora); cerca.length = 0;
    if (objetos) for (const it of objetos.activos) {
      let l = it.platos; if (l === undefined || it.base !== it.platosDe) {
        const q = lugaresDe(it.base); it.platosDe = it.base; if (!q) { it.platos = null; continue; } const id = objetos.refDeIt(it).id, va = SITIOS.find(x => x.es.test(it.base)); q.conjunto = it.base;
        l = it.platos = q.map((x, i) => { x.conjunto = it.base; return sitio(`${id}:${i}`, x, new THREE.Matrix4().multiplyMatrices(it.m, x.m), new THREE.Matrix4().multiplyMatrices(it.m, x.recta), va); });
      }
      if (l) for (const s of l) anota(s, cam);
    }
    picnics(cam, hora); for (const s of sueltos) anota(s, cam); if (cerca.length && !armado) arma(); if (armado !== 2) return;
    cerca.sort(orden); const cupo = N.cuantos - 4; for (let i = cupo; i < cerca.length; i++) cerca[i].turno = -1;                              // lo que no cabe es lo más lejano
    for (const s of puestas) if (s.turno !== turno && !s.mia && !s.tarea) { if (s.gente) { s.gente.suPlato = null; s.gente = null; } quita(s); }
    porPoner.length = 0; for (let i = Math.min(cupo, cerca.length) - 1; i >= 0; i--) { const s = cerca[i]; if (!s.h && s.c.estado !== 'retirado' && !s.tarea) porPoner.push(s); }      // al revés: se van sacando del final, que es lo más cercano
    reparte(); atiende(); ofrece();
    vistos.length = 0; for (const T of tareas) if (T.h) { T.d2 = T.o.pos.distanceToSquared(cam); vistos.push(T); } for (const s of cerca) if (s.h) vistos.push(s); if (tareas.length) vistos.sort(orden); lote.reparte(vistos);      // lo que va en las manos también se ve fino
  }
  /** La lista general de lo que se puede usar lleva sólo lo que está a la mano. */
  function ofrece() {
    const g = mundo.interacciones; let n = 0; for (let i = 0; i < g.length; i++) if (!g[i].plato) g[n++] = g[i]; g.length = n; if (jugador.libre) return;
    for (let i = 0; i < cerca.length && cerca[i].d2 < 24; i++) { const s = cerca[i]; if (Math.abs(s.pos.x - jugador.pos.x) > ALCANCE || Math.abs(s.pos.z - jugador.pos.z) > ALCANCE || Math.abs(s.pos.y - jugador.pos.y) > 2.2 || !textoDe(s) || mundo.colisiones.tapado(mundo.camara.position, s.it.pos, 0.5)) continue; g.push(s.it); }
  }
  /** El picnic de la playa (data/mundo.json → actividades) también trae comida, a su hora. */
  const comidas = (D.actividades || []).filter(d => d.tipo === 'picnic').map(d => { const p = d.en ? D.piezas.find(x => x.id === d.en) : null, g = p ? THREE.MathUtils.degToRad(p.mira) : 0; return { d, e: p ? p.e + d.e * Math.cos(g) + d.n * Math.sin(g) : d.e, n: p ? p.n - d.e * Math.sin(g) + d.n * Math.cos(g) : d.n, giro: THREE.MathUtils.degToRad((p?.mira || 0) + (d.mira || 0)), puesto: false }; });
  function picnics(cam, hora) {
    for (const q of comidas) {
      const hay = hora >= q.d.hora[0] && hora < q.d.hora[1] && Math.hypot(cam.x - q.e, cam.z + q.n) < N.lejos + 6; if (hay === q.puesto) continue; q.puesto = hay;
      ['tabla_quesos', 'club_sandwich'].forEach((id, i) => { const cual = `picnic:${q.d.id}:${i}`; if (!hay) return api.levanta(cual); const x = i ? -0.08 : 0.02, y = i ? 0.52 : -0.55, a = q.giro, e = q.e + x * Math.cos(a) + y * Math.sin(a), n = q.n - x * Math.sin(a) + y * Math.cos(a); api.sirve(id, new THREE.Matrix4().makeRotationY(-a + (i ? 0.3 : 0)).setPosition(e, mundo.altura(e, n) + 0.072, -n), cual, true); });
    }
  }

  const api = {
    carta, lote, consumos, sitios, puestas, pendientes, tareas, cerca, usa, textoDe, revisa, estadoDe, lugaresDe, bocado, momentoDe,
    /** Pide un plato para un lugar: si hay uno acabado se lo llevan y traen el nuevo. */
    /** El lugar de la mesa que el visitante tiene a la mano, para llevarle lo que contrató: primero uno ya vacío. */
    cercano() { let m = null, dm = 1e9; for (let i = 0; i < cerca.length && cerca[i].d2 < 24; i++) { const s = cerca[i]; if (!s.c || s.gente || s.va.fijo || s.libre || s.mia || s.tarea || s.c.otro !== undefined || Math.abs(s.pos.x - jugador.pos.x) > 2.4 || Math.abs(s.pos.z - jugador.pos.z) > 2.4 || Math.abs(s.pos.y - jugador.pos.y) > 2.2) continue; const d = s.d2 + (s.c.estado === 'servido' ? 4 + s.c.va : 0); if (d < dm) { dm = d; m = s; } } return m; },
    pide(s, id) { if (!s?.c || s.gente || !carta[id]) return false; consumos.pide(s.c, id); if (s.c.estado === 'servido') s.cambia = true; pendientes.add(s); s.sin = 0; s.ofrece = null; dice([`«${nombre(id)}, enseguida».`, '«Muy buena elección. Ya viene».']); return true; },
    /** Un plato suelto donde se diga. Con `comer`, el visitante lo puede probar; sin él, sólo se ve. */
    sirve(id, m, cual, comer = false) {
      let s = sitios.get(cual); if (!s) { s = sitio(cual, { ob: id, s: 1 }, m.clone(), m.clone(), comer ? SITIOS[SITIOS.length - 1] : SITIOS[0]); s.libre = true; s.aSuHora = false; s.que = id; s.momento = momento; s.c = consumos.abre('p:' + cual, { clase: 'comida', que: id, pos: s.pos, porciones: PORCIONES }); s.c.sitio = s; }
      if (!sueltos.includes(s)) sueltos.push(s); espera = 0; return s;
    },
    levanta(cual) { const s = sitios.get(cual), i = sueltos.indexOf(s); if (i < 0) return; sueltos.splice(i, 1); if (mia === s) { mia = null; bocado.visible = false; } quita(s); if (s.c.estado !== 'servido' || s.c.va) sitios.delete(cual), consumos.fichas.delete('p:' + cual); },
    estado: () => ({ armado, puestas: puestas.size, copias: lote.n, tope: N.cuantos, sitios: sitios.size, cerca: lote.niveles.cerca.de.size, medio: lote.niveles.medio.de.size, bajados: lote.bajo, mandados: tareas.length }),
    actualiza(dt, t) {
      if ((espera -= dt) <= 0) { espera = CADA; revisa(); } if (armado !== 2) return;
      for (let n = 10; n > 0 && porPoner.length; n--) { const s = porPoner.pop(); if (!s.h && s.turno === turno && s.c.estado !== 'retirado' && !s.tarea) pon(s); }
      consumos.avanza(dt);
      if (mia) { if (mia.h && mia.c.t >= 0) enMano(mia, mia.c.t / mia.c.K.dura); else { mia.mia = false; mia = null; bocado.visible = false; } }
      for (let i = tareas.length - 1; i >= 0; i--) if (!mandado(tareas[i], dt)) tareas.splice(i, 1);
      const soplos = capas.usos?.soplos;
      for (const s of puestas) {
        const e = estadoDe(s.c); if (s.h.e !== e) lote.estado(s.h, e);
        if (soplos && e < 3 && s.d2 < 9 && carta[s.que].vapor && (s.humo -= dt) <= 0) { s.humo = 0.11; const a = Math.floor(t / 2.6) * 2.4 + s.pos.x; soplos.sopla('humo', s.pos.x + 0.035 * Math.cos(a), s.pos.y + carta[s.que].caja[5] * s.esc * 0.8, s.pos.z + 0.035 * Math.sin(a), 0, 0.09, 0, 1.3, 0.016, 0); }      // una hebra delgada que cambia de lugar, no nubecitas
      }
      lote.actualiza(t);
    },
    desmonta() {
      armado = -1; if (gente) for (const o of gente.personas) o.suPlato = null; for (const T of tareas) suelta(T); if (objetos) for (const it of objetos.activos) it.platos = undefined;
      const g = mundo.interacciones; for (let i = g.length - 1; i >= 0; i--) if (g[i].plato) g.splice(i, 1); bocado.geometry.dispose(); lote.suelta();
    },
  };
  return api;
}
