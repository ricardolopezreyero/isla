// RLR · Isla La Encantada — Ricardo López Reyero
// Las obras del SERVICIO: pedir algo y que te lo den. El anfitrión hace el gesto, la toalla (la almohada, el sombrero, la sombrilla, la
// cobija, la carta) llega a tu mano, la llevas contigo y la pones en el camastro, la hamaca o la silla de junto; o la devuelves.
// También lo que se prueba de un carro y la campana que se levanta. Los renglones están en usos_tabla.js (bloque «Servicio») y estas
// obras las suma capa_usos.js a las de usos_obras.js, que explica qué es una obra. Los modelos: herramientas/objetos/conjuntos/servicio*.py.
//   Para que se entregue algo nuevo: un renglón en COSAS (cómo se ve en la mano y dónde se puede dejar) y otro en la tabla con `da`.
// Costo: con las manos vacías y nada puesto no dibuja ni mueve nada; busca dónde poner las cosas cuatro veces por segundo.
import * as THREE from 'three';
import { haz } from '../gente/gestos.js';

const _RLR = 'Ricardo López Reyero', G = Math.PI / 180, TOPE = 8, SE_VE = 28;
const suave = u => (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u)), tramo = (t, a, b) => suave((t - a) / (b - a));
const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _e = new THREE.Euler(0, 0, 0, 'YXZ'), Y = new THREE.Vector3(0, 1, 0);

// Dónde se deja cada cosa: por tipo de asiento, [x derecha, y hacia la cabeza (camastro) o hacia el frente (silla), z arriba, inclinación°, giro°, variante]
const CAMA = 'toalla_tendida', ACOSTADOS = new Set(['camastro', 'hamaca', 'cama', 'balinesa']);
const TOALLA = { camastro: [0, 0.05, 0.008, 0, 0, 'A', CAMA], cama: [0, 0.05, 0.005, 0, 0, 'B', CAMA], hamaca: [0, -0.62, 0.115, -30, 4], silla: [0, 0, 0.005, 0, 3], sofa: [0, 0, 0.005, 0, 3], sillon: [0, 0, 0.005, 0, 3], banca: [0, 0, 0.005, 0, 3] };
const COJIN = { camastro: [0, 0.96, 0.44, 38, 0], hamaca: [0.02, 0.26, 0.05, 10, -5], cama: [0, 0.62, 0.02, 14, 3], silla: [0, -0.10, 0.15, 76, 0], sofa: [0, -0.14, 0.15, 74, 0], sillon: [0, -0.12, 0.15, 74, 0], banca: [0, -0.06, 0.02, 0, 4] };
const SOMBRERO = { camastro: [0.10, -0.42, 0.005, 0, 20], cama: [0.1, -0.45, 0.005, 0, 25], silla: [0, 0.01, 0.005, 0, 12], sofa: [0, 0.02, 0.005, 0, 12], sillon: [0, 0.02, 0.005, 0, 12], banca: [0, 0, 0.005, 0, 12] };
const COBIJA = { silla: [0, 0.0, 0.004, 0, 2], sofa: [0, 0, 0.004, 0, 2], sillon: [0, 0, 0.004, 0, 2], camastro: [0, -0.68, 0.004, 0, 2], cama: [0, -0.6, 0.004, 0, 4], hamaca: [0, -0.6, 0.11, -28, 3] };
/** Lo que se entrega. mano = [x, y, z, inclina°, gira°] frente a los ojos · deja = dónde se puede poner · el/la, para decirlo bien */
export const COSAS = {
  toalla: { que: 'toalla', la: 'la toalla', mano: [0.31, -0.41, -0.84, 24, -16], deja: TOALLA, pon: { camastro: 'Tender la toalla', cama: 'Tender la toalla' }, son: 'cojin' },
  almohada: { que: 'almohada', la: 'la almohadita', mano: [0.28, -0.35, -0.74, 34, -16], deja: COJIN, son: 'cojin' },
  sombrero: { que: 'sombrero', la: 'el sombrero', mano: [0.27, -0.33, -0.70, 30, -22], deja: SOMBRERO, son: 'cojin' },
  sombrilla: { que: 'sombrilla', la: 'la sombrilla', mano: [0.27, -0.42, -0.46, 0, 0], sobre: true, deja: null },
  cobija: { que: 'cobija', la: 'la cobija', mano: [0.27, -0.34, -0.72, 26, -14], deja: COBIJA, son: 'cojin', tapa: true },
  carta: { que: 'carta', la: 'la carta', mano: [0.07, -0.23, -0.55, 60, -4], deja: null },
};

const GRACIAS = ['«Gracias. Yo me encargo».', '«Aquí se la guardo por si la vuelve a querer».', '«Con todo gusto».'];

export function creaServicio(U) {
  const { mundo } = U, { capas } = mundo;
  let mano = null, espera = 0;                                         // lo que traes: { da, var, g, de: cosa que lo dio, t, sale: V3 }
  const puestas = [], libres = new Map(), sitio = { a: null, puesta: null };
  /** Un modelo del servicio, listo para moverse. Los devueltos se vuelven a usar: no se arma otro. */
  async function trae(que, v) {
    const k = `${que}.${v}`, l = libres.get(k); if (l?.length) return l.pop();
    const g = await U.conjunto('servicio_mano_' + que, k, v); g.name = 'servicio:' + k; g.userData.clave = k; g.visible = false; await U.estrena(g); return g;
  }
  const guarda = g => { g.visible = false; const k = g.userData.clave; if (!libres.has(k)) libres.set(k, []); libres.get(k).push(g); };

  // ── El anfitrión ──
  const _a = new THREE.Vector3();
  function anfitrion(pos) {                                            // quien atiende ahí: el más cercano del equipo que esté de pie
    let m = null, d = 4.6 * 4.6; const l = capas.gente?.personas; if (!l) return null;
    for (let i = 0; i < l.length; i++) { const o = l[i]; if (!o.staff || o.modo !== 'pie') continue; const q = o.pos.distanceToSquared(pos); if (q < d) { d = q; m = o; } }
    return m;
  }
  function gesto(pos, nombre, dura) { const o = anfitrion(pos); if (o?.obj) haz(o, nombre, { dura }); return o; }

  // ── En la mano ──
  /** Los ojos (_w) y hacia dónde ven (_q2), en este mismo cuadro: la cámara se acomoda después que las capas. */
  function mirada() { U.ojos(_w); _e.set(mundo.jugador.incl, -mundo.jugador.rumbo, 0); _q2.setFromEuler(_e); }
  function enMano(g, cosa, u, sale, t) {
    const m = cosa.mano, j = mundo.jugador; mirada();
    const vaiven = Math.sin(t * 1.7) * 0.004;
    if (cosa.sobre) { _e.set(j.incl * 0.12, -j.rumbo, -0.10); _q.setFromEuler(_e); _v.set(m[0], m[1] + vaiven, m[2]).applyAxisAngle(Y, -j.rumbo).add(_w); }      // la sombrilla va derecha, aunque voltees al piso
    else { _v.set(m[0], m[1] + vaiven, m[2]).applyQuaternion(_q2).add(_w); _e.set(m[3] * G, m[4] * G, 0); _q.setFromEuler(_e).premultiply(_q2); }
    if (u < 1) { _a.copy(sale).lerp(_v, u); _a.y += 0.16 * Math.sin(Math.PI * u); g.position.copy(_a); } else g.position.copy(_v);
    g.quaternion.copy(_q); g.scale.setScalar(u < 0.12 ? 0.3 + 0.7 * u / 0.12 : 1); g.updateMatrix();
  }
  /** Pone una cosa en un asiento: mismo marco para camastros (la cabeza en +Y) y sillas (el frente en +Y). */
  function acomoda(g, a, d) {
    const acostado = ACOSTADOS.has(a.tipo), y = -((a.rumbo || 0) + (acostado ? 180 : 0)) * G;
    _v.set(d[0], d[2], -d[1]).applyAxisAngle(Y, y).add(a.pos); g.position.copy(_v); _e.set((d[3] || 0) * G, y + (d[4] || 0) * G, 0); g.quaternion.setFromEuler(_e); g.scale.setScalar(1); g.visible = true; g.updateMatrix();
  }
  const lugarDe = (cosa, tipo) => cosa.deja?.[tipo] || (tipo === 'balinesa' ? cosa.deja?.cama : null);

  // ── Dejar y recoger: un solo aviso, que se muda a donde haga falta ──
  const aviso = { pos: new THREE.Vector3(), radio: 0, punto: true, texto: () => textoAviso(), accion: () => usaAviso() };
  mundo.interacciones.push(aviso);
  function textoAviso() {
    if (mano && sitio.a) { const c = COSAS[mano.da]; return capas.yo?.sentado && c.tapa ? 'Taparte con la cobija' : c.pon?.[sitio.a.tipo] || (sitio.a.tipo === 'hamaca' && mano.da === 'almohada' ? 'Poner la almohadita en la hamaca' : `Dejar ${c.la} aquí`); }
    return !mano && sitio.puesta ? `Recoger ${COSAS[sitio.puesta.da].la}` : '';
  }
  async function usaAviso() {
    if (mano && sitio.a && mano.t > 1) {
      const m = mano, a = sitio.a, c = COSAS[m.da]; let d = lugarDe(c, a.tipo), g = m.g; if (!d) return; mano = null; aviso.radio = 0;
      const sentado = c.tapa && capas.yo?.sentado && !ACOSTADOS.has(a.tipo), que = sentado ? 'cobija' : d[6];
      if (que) { const otra = await trae(que, sentado ? 'B' : d[5]); guarda(g); g = otra; if (sentado) d = [0, 0, 0.09, 0, 0]; }
      if (puestas.length >= TOPE) guarda(puestas.shift().g);
      acomoda(g, a, d); puestas.push({ g, da: m.da, var: m.var, de: m.de, a, pos: g.position.clone() }); U.toca(c.son, a.pos, 0.5);
    } else if (!mano && sitio.puesta) {
      const p = sitio.puesta; puestas.splice(puestas.indexOf(p), 1); aviso.radio = 0; sitio.puesta = null; guarda(p.g);
      const g = await trae(COSAS[p.da].que, p.var); mano = { da: p.da, var: p.var, g, de: p.de, t: 0.45, sale: p.pos }; g.visible = true; U.toca('cojin', p.pos, 0.4);
    }
  }
  function busca() {
    sitio.a = sitio.puesta = null; aviso.radio = 0; const yo = mundo.jugador.pos, cam = mundo.camara.position; if (mundo.jugador.libre) return;
    if (mano) {
      const c = COSAS[mano.da]; if (!c.deja || mano.t < 1) return; let m = 5.3;
      for (const a of U.asientos(yo, 2.3)) { if (!lugarDe(c, a.tipo) || a.rumbo === undefined || (a.ficha?.ocupado && !capas.yo?.sentado) || puestas.some(p => p.a === a && p.da === mano.da)) continue; const d = a.pos.distanceToSquared(yo); if (d < m) { m = d; sitio.a = a; } }
      if (sitio.a) { aviso.pos.copy(sitio.a.pos); aviso.pos.y += 0.06; aviso.radio = 2.3; }
    } else if (puestas.length) {
      let m = 4; for (const p of puestas) { const d = p.pos.distanceToSquared(yo); if (d < m) { m = d; sitio.puesta = p; } }
      if (sitio.puesta) { aviso.pos.copy(sitio.puesta.pos); aviso.pos.y += 0.08; aviso.radio = 2; }
    }
    for (const p of puestas) p.g.visible = p.pos.distanceToSquared(cam) < SE_VE * SE_VE;
  }

  // ── Las obras ──
  const entrega = {                                                    // fila: da = qué cosa de COSAS · vars = colores o modelos que va alternando · gesto del anfitrión
    texto: c => c.fila.texto[mano?.da === c.fila.da ? 1 : 0],
    usa(c) {
      const f = c.fila, o = gesto(c.pos, mano?.da === f.da ? 'reverencia' : f.gesto || 'lleva_toallas', 1.5), venia = mano;
      if (venia) { if (venia.t < 1 && venia.da === f.da) return false; guarda(venia.g); mano = null; U.toca('cojin', c.pos, 0.35); if (venia.da === f.da) { c.d.regresa = true; return 'mueve'; } }
      c.d.regresa = false; const vs = f.vars || 'A', v = vs[(c.d.n = (c.d.n ?? Math.floor(U.r.en(c.id)() * vs.length)) + 1) % vs.length];
      const sale = c.pos.clone(); if (o && o.pos.distanceToSquared(c.pos) < 9) sale.set(o.pos.x, o.pos.y + 1.12, o.pos.z);
      c.d.pide = trae(COSAS[f.da].que, v).then(g => { if (mano) return guarda(g); mano = { da: f.da, var: v, g, de: c, t: -0.55, sale }; if (o?.obj) haz(o, 'pase_usted', { dura: 1.3 }); });
      return 'mueve';
    },
    empieza(c) { if (c.d.regresa) { c.dira = 0; U.dice(GRACIAS); } },
    dice: 0.7,
  };
  const _o = new THREE.Matrix4(), _o2 = new THREE.Matrix4(), _p = new THREE.Vector3(), CAMPANA = ['rib_eye', 'langosta', 'mole_pato', 'pulpo_olivo', 'new_york'];
  const prueba = {                                                     // un bocado: va del carro a la boca en dos mordidas y no estorba después. fila: bocado = [conjunto, variante]
    texto: c => c.d.t >= 0 ? '' : c.fila.texto[0],
    async arma(c) { const [que, v] = c.fila.bocado[c.nombre] || c.fila.bocado; const g = U.grupo(c, true); g.add(...(await U.conjunto('servicio_mano_' + que, c.id, v)).children); c.d.t = -1; c.d.sale = c.pos.clone(); await U.estrena(g); },
    usa(c) { if (c.d.t >= 0) return false; gesto(c.pos, 'pase_usted', 1.3); c.d.t = 0; return 'mueve'; },
    empieza(c) { c.grupo.visible = true; c.d.sono = 0; },
    cuadro(c, u, dt) {
      const s = c.d; if (s.t < 0) return; s.t += dt; const T = c.fila.largo || 2.6, sube = tramo(s.t, 0, 0.6), boca = c.fila.seca ? 0 : tramo(s.t, 0.9, 1.25) - tramo(s.t, 1.5, 1.7) + tramo(s.t, 1.8, 2.05);
      mirada(); _p.set(0.10 - 0.08 * boca, -0.13 + 0.02 * boca, -0.40 + 0.14 * boca).applyQuaternion(_q2).add(_w); c.grupo.position.copy(s.sale).lerp(_p, sube); c.grupo.position.y += 0.08 * Math.sin(Math.PI * sube);
      _e.set((c.fila.seca ? 70 : 35) * G, 20 * G, 0); c.grupo.quaternion.setFromEuler(_e).premultiply(_q2); c.grupo.scale.setScalar(1 - 0.35 * tramo(s.t, 1.15, 1.3) * (c.fila.seca ? 0 : 1) - 0.65 * tramo(s.t, T - 0.35, T)); c.grupo.updateMatrix();
      if (c.fila.vapor && (s.humo = (s.humo || 0) - dt) <= 0 && s.t < T - 0.4) { s.humo = 0.12; U.sopla('vapor', c.grupo.position.x, c.grupo.position.y + 0.03, c.grupo.position.z, 0, 0.12, 0, 0.9, 0.04, 0); }
    },
    sigue(c) { if (c.d.t >= 0 && c.d.t < (c.fila.largo || 2.6)) return true; c.d.t = -1; return false; },
    fin(c) { c.grupo.visible = false; },
  };
  const levanta = {                                                    // la campana de plata: sube, se ladea y deja ver el platillo humeando
    async arma(c) {
      const s = await U.aparta(c, c.caja), g = U.grupo(c), h = new THREE.Group(); h.matrixAutoUpdate = false; h.add(...U.mallas(s.piezas)); const plato = await U.conjunto('servicio_bajo_campana', c.id); g.add(plato, h); c.d.h = h; c.d.suelto = s; await U.estrena(g);
    },
    empieza(c) { c.d.suelto.quita(); c.grupo.visible = true; capas.platillos?.sirve(CAMPANA[U.r.en(c.id)() * CAMPANA.length | 0], _o.makeScale(0.84, 0.84, 0.84).premultiply(c.m).multiply(_o2.makeTranslation(0, 0.012, 0)), 'campana' + c.id, true); gesto(c.pos, 'pase_usted', 1.6); },
    cuadro(c, u, dt) {
      const h = c.d.h; h.position.set(0.30 * suave(u * 1.4 - 0.4), 0.26 * suave(u * 1.6) - 0.10 * suave(u * 2 - 1), 0); h.rotation.set(0, 0, -0.55 * suave(u * 1.6 - 0.6)); h.updateMatrix();
      if (c.uso && u > 0.25 && (c.d.humo = (c.d.humo || 0) - dt) <= 0) { c.d.humo = 0.09; _p.setFromMatrixPosition(c.m); U.sopla('vapor', _p.x + (U.r() - 0.5) * 0.12, _p.y + 0.06, _p.z + (U.r() - 0.5) * 0.12, (U.r() - 0.5) * 0.05, 0.16, (U.r() - 0.5) * 0.05, 1.7, 0.07, 0); }
    },
    sigue: c => c.uso && U.cerca(c, 7),
    fin(c) { if (!c.uso) { c.d.suelto.pon(); c.grupo.visible = false; capas.platillos?.levanta('campana' + c.id); } },
  };
  const pica = {                                                       // un timbre chico: se hunde y alguien contesta
    async arma(c) { const s = await U.aparta(c, c.caja, ['laton']), g = U.grupo(c); g.add(...U.mallas(s.piezas)); c.d.suelto = s; await U.estrena(g); c.d.base = g.matrix.clone(); },
    usa(c) { gesto(c.pos, 'saluda', 1.6); return 'mueve'; },
    empieza(c) { c.d.suelto.quita(); c.grupo.visible = true; c.d.t = 0; },
    cuadro(c, u, dt) { c.d.t += dt; _o.makeTranslation(0, -0.004 * tramo(c.d.t, 0, 0.06) * (1 - tramo(c.d.t, 0.1, 0.25)), 0); c.grupo.matrix.multiplyMatrices(c.d.base, _o); c.grupo.matrixWorldNeedsUpdate = true; },
    sigue: c => c.d.t < 0.3, fin(c) { c.d.suelto.pon(); c.grupo.visible = false; },
  };
  const rocia = {                                                      // la bruma de agua mineral: una nube fina frente a ti
    usa: () => 'mueve', empieza(c) { c.d.t = 0; },
    cuadro(c, u, dt) {
      c.d.t += dt; if (c.d.t > 0.9) return; const r = U.r; mirada(); _p.set(0, -0.16, -0.45).applyQuaternion(_q2).add(_w);
      for (let n = 0; n < 2; n++) U.sopla('vapor', _p.x + (r() - 0.5) * 0.10, _p.y, _p.z + (r() - 0.5) * 0.10, (r() - 0.5) * 0.10, 0.20 + 0.1 * r(), (r() - 0.5) * 0.10, 0.9, 0.05, 0);
    },
    sigue: c => c.d.t < 1,
  };

  let t = 0;
  return {
    obras: { entrega, prueba, levanta, pica, rocia },
    get mano() { return mano; }, puestas, aviso, busca,
    /** Alguien te la da en la mano (gente/capa_llamadas.js): `sale` es de dónde viene. Si traías otra cosa, se la lleva. */
    async da(que, sale, v = 'A') {
      const c = COSAS[que]; if (!c || mano?.da === que) return false; if (mano) { guarda(mano.g); mano = null; } const de = sale.clone(), vs = mundo.capas.objetos?.indice?.['servicio_mano_' + c.que]?.variantes || ['A'], var_ = que !== 'cobija' && vs.includes(v) ? v : 'A', g = await trae(c.que, var_);
      if (mano) { guarda(g); return false; } mano = { da: que, var: var_, g, de: null, t: -0.2, sale: de }; U.toca('cojin', de, 0.35); return true;
    },
    actualiza(dt) {
      t += dt;
      if (mano) { mano.t += dt; const u = tramo(mano.t, 0, 0.75); mano.g.visible = mano.t > 0; if (mano.t > 0) enMano(mano.g, COSAS[mano.da], mano.t >= 1 ? 1 : u, mano.sale, t); if (mundo.jugador.libre) mano.g.visible = false; }
      if ((mano || puestas.length || aviso.radio) && (espera -= dt) <= 0) { espera = 0.25; busca(); }
    },
    desmonta() { const i = mundo.interacciones.indexOf(aviso); if (i >= 0) mundo.interacciones.splice(i, 1); for (const l of [mano ? [mano.g] : [], puestas.map(p => p.g), ...libres.values()]) for (const g of l) g.removeFromParent(); mano = null; puestas.length = 0; libres.clear(); },
  };
}
