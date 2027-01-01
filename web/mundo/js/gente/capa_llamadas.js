// RLR · Isla La Encantada — Ricardo López Reyero
// LLAMAR A ALGUIEN: un mesero, alguien de limpieza o alguien de actividades llega caminando hasta donde estés, hace lo suyo y se despide.
//   llamadas.js        la tabla: quién acude, qué dice y qué ofrece        interfaz/llama.js   la hoja «Llamar», el aviso de que ya viene y su globo con botones
//   atiende.js         el equipo también se acerca a los demás huéspedes   senda.js · paso.js  por dónde se camina y cómo
// · Acude quien ya trabaja en la isla: el más cercano de ese oficio que esté libre. Si está a la vista, se le ve venir desde su lugar. Si está lejos, entra por
//   donde no se le ve aparecer (detrás de ti, tras un muro), siempre por piso al que se llega caminando. En un cuarto cerrado, toca a la puerta.
// · Si te mueves, te sigue; si te vas lejos, se despide. Al terminar regresa a su lugar y a lo que estaba haciendo. Uno a la vez: dos atendiéndote estorban.
// · Lo que pides llega de verdad: a tu mesa si tienes una junto (capa_bebidas.js, capa_platillos.js) o a una mesita plegable que te ponen al lado. Cuando te vas, la recogen.
// · Sin que llames: si llevas un rato en el mismo lugar y alguien del equipo está cerca, se acerca UNA vez. Si dices que no, tarda el doble en volver a hacerlo,
//   y en la hoja se puede pedir que nadie se acerque.
// Para otras capas y para las pruebas:  llama('mesero' | 'limpieza' | 'actividades')   trae('b_mojito')   cancela()   elige(id)   estado()
import * as THREE from 'three';
import { D } from '../nucleo/datos.js';
import { materialSuelto } from '../materiales/materiales.js';
import { creaLlama } from '../interfaz/llama.js';
import { haz, suelta, postura } from './gestos.js';
import { gesto as cara } from './molde_gente.js';
import { AVISA, DICE, HACER, SERVICIOS, enHora, frase } from './llamadas.js';
import { creaAtiende } from './atiende.js';
import { creaPaso } from './paso.js';
import { creaSenda } from './senda.js';

const _RLR = 'Ricardo López Reyero', G = Math.PI / 180;
const CERCA = 16, LLEGO = 1.55, SE_MOVIO = 2.2, LEJOS = 30;            // metros: a quién se ve venir · a qué distancia se para · cuánto te mueves para que corrija el rumbo · cuándo se despide
const APRISA = 2.1, TRANQUILO = 1.4, PACIENCIA = 45, RATO = 26, ENTRE = 420;     // m/s al venir y al llegar · segundos que espera tu respuesta · quieto antes de que alguien se acerque solo · entre una y otra
const MESITAS = 3, SILENCIO = 'isla-nadie-se-acerque', CAMAS = { cama: 1.25, balinesa: 1.2, camastro: 0.8 };
const BANDEJA = [[0.02, 0.006, 0.02], [-0.085, 0.006, -0.045], [0.075, 0.006, -0.085]];      // dónde va cada cosa sobre la charola
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _w = new THREE.Vector3(), _q = new THREE.Quaternion(), _m = new THREE.Matrix4(), _m2 = new THREE.Matrix4(), _uno = new THREE.Vector3(1, 1, 1), Y = new THREE.Vector3(0, 1, 0);
const suave = u => (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u));
const plano = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);

/** La mesita de servicio: cubierta de teca con borde y patas en tijera. Una sola malla de 130 caras; origen en el piso. */
export const ALTO = 0.5;
const TECA = [0.40, 0.235, 0.125];      // el tono de la teca de la isla (materiales.js)
function formaMesita() {
  const P = [], N = [], U = [], I = [];
  const barra = (x, y, z, w, h, d, gira = 0) => { const g = new THREE.BoxGeometry(w, h, d).rotateX(gira).translate(x, y, z), n = P.length / 3, p = g.attributes.position; P.push(...p.array); N.push(...g.attributes.normal.array); for (let i = 0; i < p.count; i++) U.push(w > d ? p.getX(i) * 1.6 : p.getZ(i) * 1.6, (w > d ? p.getZ(i) : p.getX(i)) * 1.6 + p.getY(i)); for (const i of g.index.array) I.push(i + n); };
  for (let i = 0; i < 5; i++) barra(0, ALTO - 0.009, -0.152 + i * 0.076, 0.52, 0.018, 0.071);                                     // tablillas
  for (const s of [-1, 1]) { barra(0, ALTO + 0.006, s * 0.196, 0.55, 0.034, 0.014); barra(s * 0.268, ALTO + 0.006, 0, 0.014, 0.034, 0.40); barra(s * 0.20, ALTO / 2 - 0.012, 0, 0.022, 0.56, 0.022, 0.52); barra(s * 0.172, ALTO / 2 - 0.012, 0, 0.022, 0.56, 0.022, -0.52); }
  for (const z of [-0.13, 0.13]) barra(0, 0.045, z, 0.36, 0.02, 0.02);
  const g = new THREE.BufferGeometry().setIndex(I); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(P.map((_, i) => TECA[i % 3]), 3)); return g;
}

export async function monta(mundo) {
  const { capas, jugador } = mundo, gente = capas.gente, paso = creaPaso(mundo), senda = creaSenda(mundo);
  let V = null, tVisto = 0, quieto = 0, tSolo = 90, veces = 0, callados = false, velo = 0, alVelo = null; const seVan = [], ultimo = new THREE.Vector3();
  try { callados = localStorage.getItem(SILENCIO) === '1'; } catch { /* sin memoria */ }
  const pantalla = creaLlama(mundo, { llama: id => llama(id), cancela: () => cancela(), elige: id => elige(id), carrito: () => enCarrito(), callados: () => callados, calla(si) { callados = si; try { localStorage.setItem(SILENCIO, si ? '1' : '0'); } catch { /* sin memoria */ } } });

  // ── Quién puede venir ────────────────────────────────────────────────────────────────────────
  const libre = o => o.staff && o.persona && (o.modo === 'pie' || o.modo === 'camina') && !o.horario && !o.atento && !o.con && !o.actua && !o.mandado && !o.anfitrion && !o.visitante && !o.pareja && !seVan.some(v => v.o === o);
  /** ¿Lo tiene a la vista? En la pantalla (con margen) y sin un muro en medio. */
  function seVe(x, y, z) { _a.set(x, y, z).sub(mundo.camara.position); const d = _a.length(); if (d < 1) return true; mundo.camara.getWorldDirection(_b); if (_a.dot(_b) / d < 0.30) return false; return d < 70 && !mundo.colisiones.tapado(mundo.camara.position, _a.set(x, y, z), 0.3); }
  const seVeA = o => o.visible && seVe(o.pos.x, o.pos.y + 1.2, o.pos.z);
  function quien(S, cerca, no) {
    let m = null, dm = 1e9;
    for (const o of gente.personas) {
      if (!libre(o) || no?.includes(o)) continue; const of = (o.persona.oficio || '').toLowerCase(), nota = S.quien.test(of) ? 0 : S.suple.test(of) ? (cerca ? 9 : 150) : -1; if (nota < 0) continue;
      const d = plano(o.pos, jugador.pos); if (cerca && (d > CERCA || !o.visible || Math.abs(o.pos.y - jugador.pos.y) > 1.3)) continue; if (d + nota >= dm || (!cerca && seVeA(o))) continue; dm = d + nota; m = o;
    }
    return m;
  }
  /** Por qué ahorita no se puede, o '' si sí. */
  function porQueNo() {
    if (!gente?.listas) return 'pronto'; if (jugador.libre) return 'libre'; if (capas.buceo?.dentro || capas.cuevas?.dentro) return 'lejos'; if (jugador.nadando) return 'agua';
    return capas.charla?.compania?.paseo && V?.fase !== 'guia' ? 'paseo' : '';
  }

  // ── Llamar ───────────────────────────────────────────────────────────────────────────────────
  function llama(id, { solo = null, encargo = null } = {}) {
    const S = SERVICIOS[id], no = porQueNo(); if (!S) return false; if (no) { pantalla.avisa(AVISA[no]); return false; }
    if (V) { if (V.id === id && !V.solo) { if (encargo) V.encargos.push(encargo); return true; } despide(null); }
    V = { id, S, o: null, solo: !!solo, cand: solo, fase: 'busca', modo: '', t: 0, total: 0, no: [], encargos: encargo ? [encargo] : [], puntos: null, i: 0, antes: 1e9, quietoT: 0, lado: 1, choques: 0, meta: new THREE.Vector3(), casa: null, cerca: false, T: null, lleva: [], voz: 0, pedidos: 0, vez: veces++, act: null, tareas: null, k: 0 };
    if (!solo) { pantalla.avisa(AVISA.busca, true); capas.sonido?.toca?.('timbre', jugador.pos, { vol: 0.25 }); } return true;
  }
  /** Lo que pediste en la hoja y no tienes mesa junto: te lo llevan hasta donde estás. */
  function trae(art) { if (V && V.id === 'mesero' && V.fase !== 'guia') { V.encargos.push(art); return true; } if (porQueNo() || !/^[bc]_/.test(art)) return false; return llama('mesero', { encargo: art }); }
  const devuelve = v => { for (const a of v.encargos) mundo.contrata?.guarda?.(a); v.encargos.length = 0; };
  /** No se pudo: se despide y se te dice por qué (lo pedido queda guardado). */
  const rinde = (v, aviso) => { devuelve(v); despide(null); pantalla.avisa(aviso); };
  function cancela() { if (!V) return false; if (V.fase === 'guia') capas.charla.compania.para(); devuelve(V); despide(V.o && V.fase !== 'busca' ? 'nada' : null); return true; }

  /** Busca por dónde: primero el que está a la vista; si no hay o no hay paso, alguien que entre por donde no se le ve. */
  function busca(v) {
    if (!v.modo) {
      if (senda.ocupada) return; const o = v.cand || quien(v.S, true, v.no);
      if (o) { v.cand = o; v.modo = 'cerca'; if (!senda.explora(jugador.pos, o.pos)) v.modo = 'lejos?'; } else v.modo = 'lejos?'; v.meta.copy(jugador.pos);
    } else if (v.modo === 'lejos?') {
      if (v.solo) return deja(v); mundo.camara.getWorldDirection(_b); _w.copy(jugador.pos).addScaledVector(_b.setY(0).normalize(), -14); v.cand = null; v.modo = 'lejos'; v.meta.copy(jugador.pos);
      senda.explora(jugador.pos, null, { min: 11, hacia: _w, vale: (x, y, z) => !seVe(x, y + 1.2, z) });
    } else if (v.modo === 'puerta') {                                    // no hay de dónde salir sin que lo veas: toca y espera a que voltees, o pasa un parpadeo
      const p = v.puntos; if (!seVe(p[0], p[1] + 1.2, p[2])) return entra(v); if (v.t > 3.2 && !alVelo) aOscuras(() => { if (V === v && v.fase === 'busca') entra(v); });
    } else {
      const p = senda.piensa(); if (p === undefined) return;
      if (v.modo === 'cerca') { if (p && p.length >= 3 && libre(v.cand)) { v.puntos = p; v.cerca = true; return empieza(v, v.cand); } v.no.push(v.cand); v.cand = null; if (v.solo) return deja(v); v.modo = v.no.length > 1 ? 'lejos?' : ''; return; }
      if (!p || p.length < 6) { devuelve(v); deja(v); return pantalla.avisa(AVISA.lejos); }
      v.puntos = p; if (!seVe(p[0], p[1] + 1.2, p[2])) return entra(v); v.modo = 'puerta'; v.t = 0; pantalla.avisa(AVISA.puerta, true); capas.sonido?.toca?.('toca_puerta', jugador.pos, { vol: 0.5 });
    }
  }
  function entra(v) { const o = quien(v.S, false, v.no); if (!o) { devuelve(v); deja(v); return pantalla.avisa(AVISA.pronto); } empieza(v, o, v.puntos); }
  const deja = v => { if (V === v) V = null; senda.olvida(); pantalla.calla(); };
  function empieza(v, o, desde = null) {
    Object.assign(v, { casa: o.pos.clone(), giro: 180 - THREE.MathUtils.radToDeg(o.giro), quieto: o.quieto, antesModo: o.modo, ruta: o.ruta, s: o.s, dir: o.dir, ladoR: o.lado });
    gente.util?.guarda?.(o); if (!gente.acompana(o)) { v.no.push(o); v.modo = ''; if (v.no.length > 6) { devuelve(v); deja(v); pantalla.avisa(AVISA.pronto); } return; }
    v.o = o; if (desde) { o.pos.set(desde[0], desde[1], desde[2]); if (desde.length > 5) o.giro = Math.atan2(desde[3] - desde[0], desde[5] - desde[2]); } else v.desdeAhi = true;
    if (v.id === 'mesero') o.mandado = v.T = { vista: -1, charola: new THREE.Matrix4(), h: null, puesto: false }; o.llamado = true; if (v.S.postura) haz(o, v.S.postura); v.i = 1; fase(v, 'viene');
  }
  function fase(v, f) { v.fase = f; v.t = 0; v.antes = 1e9; v.quietoT = 0; v.rodea = 0; v.choques = 0; if (f !== 'ofrece') pantalla.callaGlobo(); }
  const nombre = v => v.o?.persona?.nombre || '';

  // ── Hablar ───────────────────────────────────────────────────────────────────────────────────
  function habla(v, texto, g = null, botones = null) { const o = v.o; gente.vida.dice(o, texto, { g }); cara(o.obj, { habla: true, sonrisa: 0.6 }); v.voz = 0.9 + texto.length * 0.045; pantalla.globo(o, texto, botones, botones ? 0 : 2.2 + texto.length * 0.05); }
  const di = (v, que, g, botones) => habla(v, frase(DICE[que], v.vez + v.pedidos, mundo.amb.hora, nombre(v)), g, botones);
  /** Lo que hay a esta hora, de lo más cercano a lo más lejano. */
  function hoy() { const h = mundo.amb.hora, yo = jugador.mapa; return (D.actividades || []).filter(a => HACER[a.id] && enHora(h, a.hora)).map(a => ({ a, d: a.en ? 1500 : Math.hypot(a.e - yo.e, a.n - yo.n) })).filter(x => x.d > 9).sort((x, y) => x.d - y.d).slice(0, 3).map(x => x.a); }
  const terminados = (r = 3.2) => { const l = []; for (const c of [capas.bebidas, capas.platillos]) if (c?.puestas || c?.sitios) for (const s of c.sitios.values()) if (s.h && s.c && !s.gente && !s.mia && !s.tarea && !s.carta && s.c.t < 0 && (s.c.estado === 'acabado' || (s.c.estado === 'servido' && s.c.va > 0)) && plano(s.pos, jugador.pos) < r && Math.abs(s.pos.y - jugador.pos.y) < 1.8) l.push({ c, s }); return l; };
  function opciones(v) {
    const l = []; for (const [id, texto, cuando] of v.S.ofrece) {
      if (cuando === 'mesa' && !terminados().length) continue; if (id !== 'hoy') { l.push([id, v.pedidos && id === 'nada' ? 'Es todo, gracias' : texto]); continue; }
      for (const a of hoy()) l.push(['hoy:' + a.id, HACER[a.id][0]]);
    }
    return l;
  }
  function ofrece(v, texto, g = 'reverencia') { fase(v, 'ofrece'); v.o.anda = false; habla(v, texto, g, opciones(v)); }
  const otraCosa = v => ofrece(v, frase(DICE.mas, v.vez + v.pedidos), 'asiente_poco');

  // ── Lo que escoges ───────────────────────────────────────────────────────────────────────────
  function elige(id) {
    const v = V; if (!v || v.fase !== 'ofrece') return false; const o = v.o; v.solo = false; tSolo = Math.max(tSolo, ENTRE);
    if (id === 'nada') { if (!v.pedidos) tSolo = ENTRE * 2; despide('nada'); }
    else if (id === 'carta' || id === 'experiencias') { fase(v, 'espera'); v.cierra = 0; di(v, 'espero', 'asiente'); if (id === 'carta') haz(o, 'toma_nota'); mundo.contrata?.abre(id === 'carta' ? 'alimentos' : 'experiencias'); }
    else if (id === 'agua') { v.pedidos++; v.encargos.push('b_copa_agua_servida'); porElla(v); }
    else if (id === 'toalla' || id === 'almohada' || id === 'cobija') { v.pedidos++; fase(v, 'da'); v.da = id; di(v, 'da', 'pase_usted'); }
    else if (id === 'recoge' || id === 'ordena') { v.pedidos++; ordena(v, id === 'recoge'); }
    else if (id.startsWith('hoy:')) { const a = D.actividades.find(x => x.id === id.slice(4)); pregunta(v, a); }
    else if (id === 'caminando' || id === 'carrito') guia(v, id === 'carrito');
    else if (id === 'luego') otraCosa(v); else return false; return true;
  }

  // ── Traer algo ───────────────────────────────────────────────────────────────────────────────
  const conMesa = a => (a[0] === 'b' ? capas.bebidas?.junto && !capas.bebidas.junto.carta && !capas.bebidas.junto.libre : capas.platillos?.cercano?.());
  /** Con mesa junto, el pedido va a la mesa con las mismas manos de siempre; si no, va por ello y trae además la mesita. */
  function porElla(v) { if (v.encargos.every(conMesa)) { const o = v.o; suelta(o, true); o.mandado = null; v.T = null; gente.mueve(o, _w.copy(o.pos), 180 - THREE.MathUtils.radToDeg(o.giro), 'pie'); o.anda = false; fase(v, 'mesa'); v.tomo = false; for (const a of v.encargos) (a[0] === 'b' ? capas.bebidas : capas.platillos).pide(a[0] === 'b' ? null : capas.platillos.cercano(), a.slice(2)); v.encargos.length = 0; } else { di(v, 'voy', 'asiente'); fase(v, 'va'); v.i = v.puntos ? Math.max(0, v.puntos.length / 3 - 2) : -1; } }
  function carga(v) { for (const a of v.encargos.slice(0, 3)) { const c = a[0] === 'b' ? capas.bebidas : capas.platillos, que = a.slice(2), L = c?.lote; if (!L || v.lleva.length > 2) continue; const h = a[0] === 'b' ? (c.de.has(que) ? L.pon(que, v.T.charola) : null) : L.pon(que, 0, v.T.charola); v.lleva.push({ a, que, L, h, puesto: false }); } }
  const descarga = v => { for (const x of v.lleva) if (x.h) { x.L.quita(x.h); x.h = null; } v.lleva.length = 0; };
  /** Lo que trae en la charola la sigue a cada cuadro; lo que está dejando va de la charola a la mesita. */
  function enCharola(v) {
    const T = v.T, o = v.o; if (!T || !v.lleva.length) return; if (T.vista !== mundo.cuadro) { _q.setFromAxisAngle(Y, o.giro); _w.set(-0.16, 1.12, 0.30).applyQuaternion(_q).add(o.pos); T.charola.compose(_w, _q, _uno); }
    for (let i = 0; i < v.lleva.length; i++) { const x = v.lleva[i]; if (!x.h) continue; _m.makeTranslation(...BANDEJA[i]).premultiply(T.charola); if (v.fase === 'pone' && i === v.k && v.mesa) { _a.setFromMatrixPosition(_m); lugarEn(v.mesa, x.a[0] === 'b' ? 0 : 1, _m2); _b.setFromMatrixPosition(_m2); const u = suave((v.t - 0.5) / 0.9); _a.lerp(_b, u); _a.y += 0.05 * Math.sin(Math.PI * u); _m.copy(_m2).setPosition(_a); } x.L.mueve(x.h, _m); }
  }

  // ── La mesita ────────────────────────────────────────────────────────────────────────────────
  const mesitas = []; let forma = null;
  function lugarEn(M, cual, m) { const s = cual ? 0.115 : -0.155, c = Math.cos(M.g.rotation.y), n = Math.sin(M.g.rotation.y); return m.makeRotationY(M.g.rotation.y).setPosition(M.pos.x + s * c, M.pos.y + ALTO, M.pos.z - s * n); }
  const ocupa = (M, cual) => { const x = M.cosas[cual]; return !!x && (x.c === 'b' ? capas.bebidas.ocupado(x.cual) : !!capas.platillos.sitios.get(x.cual)?.h); };
  /** Un pedacito de piso libre a tu lado: a la derecha, a la izquierda o enfrente, sin taparte el paso. */
  function juntoAti(v) {
    const r = capas.yo?.sentado ? (capas.yo.asiento?.rumbo ?? 0) : jugador.rumbo, j = jugador.pos, sentado = capas.yo?.sentado;
    for (const d of [0.82, 1.02, 1.25]) for (const a of sentado ? [70, -70, 95, -95, 40, -40] : [50, -50, 80, -80, 25]) { const g = r + a * G, x = j.x + Math.sin(g) * d, z = j.z - Math.cos(g) * d, y = jugador._suelo(x, z, j.y + 0.5), c = mundo.colisiones.empuja(x, y - 0.3, z, 0.25, 1.1); if (Math.abs(y - j.y) > 0.5 || Math.abs(c.x - x) + Math.abs(c.z - z) > 0.02 || mesitas.some(M => plano(M.pos, { x, z }) < 0.7)) continue; v.pon = { x, y, z, r: -r }; return true; }
    return false;
  }
  async function mesita(v) {
    let M = mesitas.find(m => !m.g.visible); if (!M) { if (mesitas.length >= MESITAS) { M = mesitas.reduce((a, b) => (plano(a.pos, jugador.pos) > plano(b.pos, jugador.pos) ? a : b)); guardaMesita(M); } else { forma ||= formaMesita(); M = { g: new THREE.Mesh(forma, materialSuelto('madera_obj')), pos: new THREE.Vector3(), cosas: [null, null], t: 0, n: mesitas.length, vez: 0 }; M.g.name = 'llamadas:mesita'; M.g.castShadow = false; M.g.receiveShadow = true; M.g.visible = false; mesitas.push(M); await mundo.estrena(M.g); mundo.escena.add(M.g); } }
    const p = v.pon; M.vez++; M.t = 0; M.pos.set(p.x, p.y, p.z); M.g.position.copy(M.pos); M.g.rotation.y = p.r; M.g.scale.set(1, 0.06, 1); M.g.visible = true; return M;
  }
  function guardaMesita(M) { M.g.visible = false; for (let i = 0; i < 2; i++) { const x = M.cosas[i]; if (!x) continue; if (x.c === 'b') { const s = capas.bebidas.sitios.get(x.cual); if (s?.c && s.c.estado !== 'retirado') capas.bebidas.consumos.retira(s.c); } else capas.platillos.levanta(x.cual); M.cosas[i] = null; } }
  function sirve(M, x) {
    const i = x.a[0] === 'b' ? 0 : 1, cual = `mesita:${M.n}:${M.vez}:${i}:${veces++}`; lugarEn(M, i, _m2);
    if (i) capas.platillos.sirve(x.que, _m2, cual, true); else { const s = capas.bebidas.sirve(x.que, _m2, cual); if (s) capas.bebidas.llena(s, 1); } M.cosas[i] = { c: x.a[0], cual }; capas.sonido?.toca?.('copa_mesa', M.pos, { vol: 0.4 });
  }

  // ── Dejar en orden ───────────────────────────────────────────────────────────────────────────
  /** Qué hay que hacer a tu alrededor: recoger lo terminado, tender lo que nadie usa y repasar el piso. Cada cosa se hace donde está. */
  function ordena(v, sinPiso) {
    const l = [], j = jugador.pos; for (const { c, s } of terminados(4.2)) l.push({ que: 'recoge', c, s, p: s.pos });
    if (!sinPiso) {
      const camas = (capas.usos?.sillas || []).filter(a => CAMAS[a.tipo] && a.rumbo !== undefined && !a.ficha?.ocupado && a !== capas.yo?.asiento?.asiento && plano(a.pos, j) < 6 && plano(a.pos, j) > 0.9 && Math.abs(a.pos.y - j.y) < 1.2).sort((a, b) => plano(a.pos, j) - plano(b.pos, j)).slice(0, 2);
      for (const a of camas) { const d = CAMAS[a.tipo], g = a.rumbo * G; for (const s of [1, -1]) { const x = a.pos.x + Math.cos(g) * d * s, z = a.pos.z + Math.sin(g) * d * s; if (cabe(x, z)) { l.push({ que: 'tiende', x, z, p: a.pos.clone() }); break; } } }
      for (const a of [40, -60, 130]) { if (l.length > 4) break; const g = jugador.rumbo + a * G, x = j.x + Math.sin(g) * 2.2, z = j.z - Math.cos(g) * 2.2; if (cabe(x, z)) l.push({ que: Math.abs(jugador._suelo(x, z, j.y + 0.5) - mundo.altura(x, -z)) < 0.05 ? 'levanta' : 'barre', x, z }); }
    }
    v.tareas = l.slice(0, 5); v.k = -1; if (!l.length) return otraCosa(v); di(v, 'ordeno', 'asiente'); suelta(v.o, false); siguiente(v);
  }
  function cabe(x, z) { const y = jugador._suelo(x, z, jugador.pos.y + 0.5), c = mundo.colisiones.empuja(x, y, z, 0.26, 1.7); return Math.abs(y - jugador.pos.y) < 0.5 && Math.abs(c.x - x) + Math.abs(c.z - z) < 0.05; }
  function siguiente(v) { if (++v.k >= v.tareas.length) { if (v.S.postura) haz(v.o, v.S.postura); return ofrece(v, frase(DICE.listo, v.vez + v.pedidos), 'asiente_poco'); } v.haciendo = false; const voz = v.voz; fase(v, 'ordena'); v.voz = voz; }
  const DURA = { recoge: 2.6, tiende: 5, barre: 5, levanta: 3.4 };
  function ordenando(v, dt) {
    const q = v.tareas[v.k], o = v.o;
    if (!v.haciendo) {
      const x = q.que === 'recoge' ? q.p.x : q.x, z = q.que === 'recoge' ? q.p.z : q.z; v.paso = TRANQUILO; const llego = paso.camina(v, x, z, dt, q.que === 'recoge' ? 0.72 : 0.25);
      if (!llego && v.t < 7 && v.choques < 3) return; o.anda = false; if (!llego && plano(o.pos, { x, z }) > 1.5) return siguiente(v); v.haciendo = true; v.t = 0; v.hecho = false; if (q.p) _w.copy(q.p);
      if (q.que === 'recoge') { _w.y += 0.04; haz(o, 'limpia_mesa', { punto: _w, espejo: false }); } else haz(o, { tiende: 'tiende', barre: 'barre', levanta: 'recoge' }[q.que], { dura: DURA[q.que] - 0.5 }); return;
    }
    if (q.p) paso.voltea(o, q.p.x, q.p.z, dt); if (q.que === 'recoge' && !v.hecho && v.t > 1.1) { v.hecho = true; const c = q.s.c; if (c && !q.s.tarea && c.estado !== 'retirado') { c.otro = undefined; q.c.consumos.retira(c); capas.sonido?.toca?.('copa_mesa', q.s.pos, { vol: 0.3 }); } } if (v.t > DURA[q.que]) siguiente(v);
  }

  // ── Llevarte ─────────────────────────────────────────────────────────────────────────────────
  function pregunta(v, a) {
    const C = capas.charla?.compania, pl = C?.plan(a.en ? 'mirador' : { id: 'actividad', e: a.e, n: a.n - 5 }); if (!pl) return otraCosa(v); v.act = a; v.plan = pl; fase(v, 'ofrece'); const lejos = pl.largo > 170;
    habla(v, `${lejos ? `${HACER[a.id][1].replace(/^./, c => c.toUpperCase())} queda a ${pl.minutos} minutos caminando` : `${HACER[a.id][1].replace(/^./, c => c.toUpperCase())} queda aquí cerca`}. ¿Lo llevo?`, 'senala_alla', lejos ? [['caminando', 'Vamos caminando'], ['carrito', 'Mejor en carrito'], ['luego', 'Ahorita no']] : [['caminando', 'Sí, vamos'], ['luego', 'Ahorita no']]);
  }
  function guia(v, enCarro) {
    const C = capas.charla.compania, o = v.o; fase(v, 'guia'); v.pedidos++; di(v, 'vamos', 'ven_aca'); pantalla.calla();
    if (!C.ir(o, v.plan, { alLlegar() { C.para(); if (V !== v) return; if (!gente.acompana(o)) return suelto(v); v.puntos = null; fase(v, 'llegamos'); v.cerca = false; di(v, 'llegamos', 'pase_usted'); }, alAtorarse: aOscuras })) return suelto(v); if (enCarro) enCarrito();
  }
  function enCarrito() { const C = capas.charla?.compania; if (V?.fase === 'guia' && C.paseo) aOscuras(() => C.adelanta()); }
  function aOscuras(f) { if (alVelo) return; alVelo = f; velo = 0.45; document.querySelector('.ch-velo')?.classList.add('on'); }

  // ── Irse ─────────────────────────────────────────────────────────────────────────────────────
  function despide(que) {
    const v = V; if (!v) return; V = null; senda.olvida(); pantalla.calla(); pantalla.callaGlobo(); descarga(v); if (v.encargos.length) devuelve(v); if (!v.o) return;
    if (v.o.modo !== 'acompana') return suelto(v); if (que) di(v, que, 'reverencia'); v.fase = 'vuelve'; v.t = 0; v.antes = 1e9; v.choques = 0; v.espera = que ? 1.6 : 0; v.i = v.puntos ? Math.max(0, v.puntos.length / 3 - 2) : -1; v.tVuelve = 0; seVan.push(v);
  }
  /** Otra cosa se lo llevó (empezó a platicar contigo) o no hay camino de regreso: se queda ahí y vuelve a su lugar cuando no lo veas. */
  function suelto(v) { if (V === v) { V = null; senda.olvida(); pantalla.calla(); pantalla.callaGlobo(); } descarga(v); if (v.encargos.length) devuelve(v); if (v.o) { if (v.o.mandado === v.T) v.o.mandado = null; v.o.llamado = false; if (v.o.modo === 'acompana') { v.o.anda = false; gente.mueve(v.o, _w.copy(v.o.pos), 180 - THREE.MathUtils.radToDeg(v.o.giro), 'pie'); } v.fase = 'suelto'; v.t = 0; if (!seVan.includes(v)) seVan.push(v); } }
  function enCasa(v) { const o = v.o; if (o.mandado === v.T) o.mandado = null; o.llamado = false; o.anda = false; suelta(o, true); cara(o.obj, { habla: false, sonrisa: null }); if (v.antesModo === 'camina' && v.ruta) { o.pos.copy(v.casa); if (gente.alPaseo(o, v.ruta, v.s, v.dir, v.ladoR)) return; } gente.mueve(o, v.casa, v.giro, 'pie'); o.quieto = v.quieto; }
  /** true = ya quedó en su lugar. */
  function yendose(v, dt) {
    const o = v.o; v.t += dt; if (v.fase === 'suelto') { if (o.modo !== 'pie' && o.modo !== 'camina') return o.modo !== 'acompana' || v.t > 300; if (o.atento || o.con || o.mandado || v.t < 6 || seVeA(o) || plano(o.pos, jugador.pos) < 12) return false; enCasa(v); return true; }
    if (o.modo !== 'acompana') { suelto(v); return false; } if ((v.espera -= dt) > 0) { o.anda = false; paso.voltea(o, jugador.pos.x, jugador.pos.z, dt); return false; } if (v.S.postura && !postura(o)) haz(o, v.S.postura);
    const llego = v.i < 0 || !v.puntos || paso.sigue(v, dt, -1); if (llego) o.anda = false; if (plano(o.pos, v.casa) < 1.2 && Math.abs(o.pos.y - v.casa.y) < 1) { if (llego || v.i < 1) { if (v.antesModo === 'camina') { enCasa(v); return true; } if (!paso.camina(v, v.casa.x, v.casa.z, dt, 0.2) && v.t < 40) return false; enCasa(v); return true; } }
    if (!seVeA(o) && (v.t > 3 || llego) && !v.cerca) { enCasa(v); return true; } if (llego && !seVeA(o)) { enCasa(v); return true; } if (v.t > 34 || (llego && v.t > 12)) { suelto(v); } return false;
  }

  // ── Cada cuadro ──────────────────────────────────────────────────────────────────────────────
  function camino(v) {                                                   // se movió: otro camino, sin que deje de caminar
    if (v.pidio) { const p = senda.piensa(); if (p === undefined) return; v.pidio = false; v.falla = p ? 0 : (v.falla || 0) + 1; if (p) { v.puntos = p; v.i = 1; v.antes = 1e9; v.cerca = false; } return; }
    if (plano(v.meta, jugador.pos) > SE_MOVIO || v.rehaz) { if (senda.ocupada) return; v.rehaz = false; v.meta.copy(jugador.pos); v.pidio = senda.explora(jugador.pos, v.o.pos); if (!v.pidio) v.falla = (v.falla || 0) + 1; }
  }
  const largoQueFalta = v => { const p = v.puntos; if (!p || v.i >= p.length / 3) return plano(v.o.pos, jugador.pos); let x = v.o.pos.x, z = v.o.pos.z, l = 0; for (let i = Math.max(0, v.i); i < p.length / 3; i++) { l += Math.hypot(p[i * 3] - x, p[i * 3 + 2] - z); x = p[i * 3]; z = p[i * 3 + 2]; } return l; };
  function avanza(v, dt) {                                                // camina hasta quedar a un paso de ti. true = ya llegó
    const o = v.o, d = plano(o.pos, jugador.pos), junto = Math.abs(o.pos.y - jugador.pos.y) < 1.3; v.paso = d > 5.5 ? APRISA : TRANQUILO; if (d < LLEGO && junto) { o.anda = false; return true; } camino(v);
    const fin = v.puntos ? paso.sigue(v, dt, 1) : paso.camina(v, jugador.pos.x, jugador.pos.z, dt, 1.2); if (fin) { o.anda = false; if (d < 2.6 && junto) return true; if (!v.pidio) v.rehaz = true; } if (v.choques > 5) { v.choques = 0; if (d < 3.2 && junto) return true; v.rehaz = true; } return false;
  }
  function cuadro(v, dt) {
    v.t += dt; v.total += dt; if (v.fase === 'busca') { if (porQueNo()) { const n = porQueNo(); devuelve(v); deja(v); if (!v.solo) pantalla.avisa(AVISA[n]); return; } return busca(v); }
    const o = v.o, d = plano(o.pos, jugador.pos); if (v.voz > 0 && (v.voz -= dt) <= 0) cara(o.obj, { habla: false });
    if (v.fase === 'guia') { const C = capas.charla.compania; if (C.paseo?.o !== o && V === v) return suelto(v); return; }
    if (v.fase === 'mesa') { if (o.mandado) v.tomo = true; if (v.tomo ? !o.mandado && v.t > 2 : v.t > 7) { if (o.modo === 'pie' && !o.atento && gente.acompana(o)) { v.puntos = null; despide(null); } else suelto(v); } return; }
    if (o.modo !== 'acompana') return suelto(v); if (capas.charla?.abierta?.o === o) { o.anda = false; pantalla.callaGlobo(); v.t = 0; v.platico = true; return; } if (v.platico) { v.platico = false; o.atento = false; return otraCosa(v); } if (jugador.libre || jugador.nadando || d > LEJOS || v.falla > 2 || v.total > 600) { const a = v.falla > 2 && !v.solo ? AVISA.lejos : null; v.falla = 0; despide(d < 9 ? 'perdi' : null); if (a) pantalla.avisa(a); return; }
    if (v.S.postura && !postura(o) && v.fase !== 'ordena' && v.fase !== 'espera') haz(o, v.S.postura); enCharola(v);
    switch (v.fase) {
      case 'viene': if (!avanza(v, dt)) { if (v.t > 60) { rinde(v, AVISA.lejos); } break; } pantalla.calla(); if (v.encargos.length) return porElla(v); ofrece(v, frase(v.solo ? v.S.pasa : v.S.hola, v.vez, mundo.amb.hora, nombre(v))); if (v.id === 'actividades' && !hoy().length) pantalla.globo(o, 'A esta hora ya todo descansa. Le enseño lo que hay mañana:', opciones(v), 0); break;
      case 'ofrece': paso.voltea(o, jugador.pos.x, jugador.pos.z, dt); if (d > 4.6) { if (v.solo) return despide(null); fase(v, 'viene'); v.rehaz = true; } else if (v.t > (v.solo ? 17 : PACIENCIA)) { if (v.solo) tSolo = ENTRE * 1.5; despide('sinPrisa'); } break;
      case 'espera': paso.voltea(o, jugador.pos.x, jugador.pos.z, dt); v.cierra = mundo.contrata?.abierta ? 0 : v.cierra + dt; if (v.cierra > 0.5) { suelta(o); if (v.S.postura) haz(o, v.S.postura); if (v.encargos.length) { v.pedidos++; porElla(v); } else otraCosa(v); } else if (v.t > 240) despide('sinPrisa'); break;
      case 'va': v.paso = TRANQUILO; if (v.t > 1 && (v.i < 0 || !v.puntos || paso.sigue(v, dt, -1) || d > 7.5 || (d > 4 && !seVeA(o)) || v.t > 11)) { o.anda = false; fase(v, 'prepara'); haz(o, 'toma_nota', { dura: 1.8 }); } break;
      case 'prepara': if (v.t > 2.3) { haz(o, 'charola'); carga(v); fase(v, 'trae'); v.rehaz = true; v.meta.copy(jugador.pos); v.i = v.puntos ? Math.min(v.puntos.length / 3 - 1, Math.max(1, v.i + 1)) : 0; } break;
      case 'trae': if (avanza(v, dt)) { v.mesa = mesitas.find(M => M.g.visible && plano(M.pos, jugador.pos) < 1.7 && !v.lleva.some(x => ocupa(M, x.a[0] === 'b' ? 0 : 1))); v.k = 0; if (v.mesa) fase(v, 'arrima'); else if (juntoAti(v)) { v.mesa = null; fase(v, 'arrima'); } else { rinde(v, 'Aquí no cabe la mesita. Muévete un poco y vuelve a llamar.'); } } else if (v.t > 60) { rinde(v, AVISA.lejos); } break;
      case 'arrima': { const p = v.mesa?.pos || v.pon; v.paso = TRANQUILO; if (paso.camina(v, p.x, p.z, dt, 0.72) || v.t > 4 || v.choques > 1) { o.anda = false; if (v.mesa) { fase(v, 'pone'); dejaUno(v); } else { fase(v, 'despliega'); haz(o, 'recoge', { dura: 1.9 }); mesita(v).then(M => { v.mesa = M; }); } } break; }
      case 'despliega': paso.voltea(o, v.pon.x, v.pon.z, dt); if (v.mesa && v.t > 2) { fase(v, 'pone'); haz(o, 'charola'); dejaUno(v); } else if (v.t > 20) { devuelve(v); despide(null); } break;
      case 'pone': paso.voltea(o, v.mesa.pos.x, v.mesa.pos.z, dt); if (v.t > 1.5) { const x = v.lleva[v.k]; if (x && !x.puesto) { x.puesto = true; if (x.h) { x.L.quita(x.h); x.h = null; } const i = x.a[0] === 'b' ? 0 : 1; if (ocupa(v.mesa, i)) break; sirve(v.mesa, x); v.encargos.splice(v.encargos.indexOf(x.a), 1); } } if (v.t > 2.3) { const k = v.lleva.findIndex(x => !x.puesto); if (k >= 0) { v.k = k; v.t = 0; dejaUno(v); } else { v.lleva.length = 0; if (v.encargos.length) { v.mesa = null; v.puntos = null; porElla(v); } else despide('toma'); } } break;
      case 'da': paso.voltea(o, jugador.pos.x, jugador.pos.z, dt); if (v.da && v.t > 0.7) { const que = v.da; v.da = null; _w.copy(o.pos); _w.y += 1.12; capas.usos?.servicio?.da(que, _w, 'ABC'[v.pedidos % 3]); } if (v.t > 3.4) otraCosa(v); break;
      case 'ordena': ordenando(v, dt); break;
      case 'llegamos': paso.voltea(o, jugador.pos.x, jugador.pos.z, dt); if (v.t > 3.2) despide(null); break;
    }
  }
  function dejaUno(v) { const x = v.lleva[v.k]; if (!x) return; lugarEn(v.mesa, x.a[0] === 'b' ? 0 : 1, _m2); _w.setFromMatrixPosition(_m2); _w.y += 0.06; haz(v.o, 'pone_vaso', { punto: _w, espejo: false }); }

  // ── Sin que llames ───────────────────────────────────────────────────────────────────────────
  /** Llevas un rato a gusto en el mismo lugar y alguien del equipo está a unos pasos: se acerca una vez. */
  function seAcerca(dt) {
    tSolo -= dt; quieto = plano(ultimo, jugador.pos) < 0.6 ? quieto + dt : 0; if (!quieto) ultimo.copy(jugador.pos);
    if (callados || V || tSolo > 0 || quieto < (capas.yo?.sentado ? RATO : RATO * 1.8) || porQueNo() || capas.charla?.abierta || capas.charla?.propuesta || document.querySelector('#ui > .mapa:not(.oculto), .pl-panel:not(.oculto), #ui > .ayuda:not(.oculto)')) return;
    let m = null, id = '', dm = 15; for (const o of gente.personas) { if (!libre(o) || !o.visible || Math.abs(o.pos.y - jugador.pos.y) > 1.2) continue; const d = plano(o.pos, jugador.pos); if (d >= dm || d < 2.5) continue; const of = (o.persona.oficio || '').toLowerCase(); for (const k in SERVICIOS) if (SERVICIOS[k].quien.test(of)) { m = o; dm = d; id = k; } }
    tSolo = m ? ENTRE : 20; if (m) llama(id, { solo: m });
  }
  const demas = creaAtiende(mundo, { paso, senda, libre, ocupado: () => !!V && (V.fase === 'busca' || V.pidio) });

  return {
    SERVICIOS, llama, trae, cancela, elige, porQueNo, mesitas, demas, seVan, pantalla, hoy,
    /** ¿Hay un mesero contigo? Lo que pidas lo trae él (interfaz/contrata.js). */
    get mesero() { return V?.id === 'mesero' && V.fase !== 'busca' && V.fase !== 'mesa'; },
    /** Abre la hoja «Llamar», o la cierra. */
    alterna: () => pantalla.alterna(), abre: dice => pantalla.abre(dice),
    /** El timbre de la mesita, la campanilla de la villa y el teléfono del cuarto: llaman de verdad. */
    deMueble(que) { if (que !== 'hoja') return llama(que); if (porQueNo()) return false; setTimeout(() => pantalla.abre('Recepción: «¿En qué le ayudo?»'), 1400); return true; },
    estado: () => V && { id: V.id, fase: V.fase, modo: V.modo, quien: V.o?.persona?.nombre, oficio: V.o?.persona?.oficio, d: V.o ? +plano(V.o.pos, jugador.pos).toFixed(2) : null, solo: V.solo, opciones: V.fase === 'ofrece' ? pantalla.botones : [], o: V.o },
    /** Para pruebas: que no haya que esperar a que alguien se anime. */
    prisa() { tSolo = 0; quieto = 99; demas.prisa(); },
    actualiza(dt) {
      if (!gente) return; const p = Math.min(dt, 0.1); if (alVelo && (velo -= dt) <= 0) { const f = alVelo; alVelo = null; f(); setTimeout(() => document.querySelector('.ch-velo')?.classList.remove('on'), 260); }
      if (V) cuadro(V, p); for (let i = seVan.length - 1; i >= 0; i--) { const v = seVan[i]; if (v.voz > 0 && (v.voz -= dt) <= 0 && v.o.obj) cara(v.o.obj, { habla: false }); if (yendose(v, p)) seVan.splice(i, 1); }
      for (const M of mesitas) if (M.g.visible) { if (M.t < 1) { M.t += dt * 1.6; M.g.scale.y = 0.06 + 0.94 * suave(M.t); } else if (plano(M.pos, jugador.pos) > 22 && !seVe(M.pos.x, M.pos.y + 0.4, M.pos.z)) guardaMesita(M); }
      seAcerca(dt); demas.actualiza(p); pantalla.actualiza(dt);
      if ((tVisto -= dt) > 0) return; tVisto = 0.3; if (V?.fase === 'viene' && !V.solo) pantalla.viene(nombre(V), V.o.persona.oficio, Math.max(1, Math.round(largoQueFalta(V) / 1.8))); else if (V?.fase === 'guia' && V.act) pantalla.van(HACER[V.act.id][0], capas.charla.compania.falta);
    },
    desmonta() { despide(null); for (const v of seVan) enCasa(v); seVan.length = 0; demas.desmonta(); for (const M of mesitas) M.g.removeFromParent(); pantalla.desmonta(); },
  };
}
