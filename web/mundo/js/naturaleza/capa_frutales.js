// RLR · Isla La Encantada — Ricardo López Reyero
// Los FRUTALES, para verse, arrancarse y comerse. Cada árbol tiene siempre 33 lugares para fruta (la regla y los tiempos: frutales.js; dónde va cada
// árbol: huerta.js; cómo se ve la fruta: fruta_glsl.js). Los árboles son plantas como las demás y los dibuja el enjambre; esta capa pone la fruta:
//   · todas las de alrededor en UNA llamada, con cinco detalles según lo lejos (de ahí en adelante la fruta ya es parte de la silueta del árbol);
//   · miras una y la arrancas: es ESA, y su lugar queda vacío con su rabito. A los 3:33 ahí mismo brota otra, que tarda 33 segundos en crecer. Cada
//     lugar lleva su propia cuenta con reloj de verdad: si te alejas o la pestaña se duerme, al volver está donde debe;
//   · en la mano se muerde, se pela o se parte y se come (la cuenta de porciones es la de objetos/consumo.js); mirando al piso, se suelta.
// Para otras capas: `al('arrancar', f)` avisa { arbol, fruta, tipo, hora, fecha } y `arranca(arbol, fruta, hora)` aplica el de alguien más: con eso
// se comparte entre visitantes cuando haya con quién. `reloj` se puede adelantar o fijar (lo usa herramientas/pruebas/frutales.cjs).
// Costo: una llamada; otra con algo en la mano y otra con algo en el piso. Nada nuevo por cuadro.
import * as THREE from 'three';
import { TIPOS, FRUTAS, ESPERA, CRECE, NUNCA, Reloj, estado, crecida } from './frutales.js';
import { materialFruta, materialMano, tablaLugares, texturaPerfiles, PAQUETES, TALLO, HOJA, FLOR, MODOS } from './fruta_glsl.js';
import { Consumos } from '../objetos/consumo.js';

const _RLR = 'Ricardo López Reyero', G = Math.PI / 180;
// Hasta cuántos metros llega cada detalle (el último llega hasta donde el árbol se vuelve silueta) y cuántos paquetes caben
const CERCA = { alta: [2.4, 5, 11, 26], media: [2.0, 4, 8.5, 18], baja: [1.3, 2.4, 4.4, 7.5] }, CABEN = { alta: 9000, media: 6500, baja: 4200 };
const BRAZO = 2.05;                                          // metros de los ojos a la fruta que se alcanza
const TIRADA = 70;                                           // segundos que dura en el piso lo que se suelta
// Cómo se come cada una: porciones · primero se abre (texto, sonido, modo) · luego cada bocado
const COMER = {
  limon: { n: 2, abre: ['Partir el limón', 'corta_fruta', MODOS.partida], come: 'Chupar el limón', son: 'muerde_jugosa', fin: ['¡Ay, qué ácido!', 'Se te frunció toda la cara.'] },
  manzanaVerde: { n: 4, come: 'Morder la manzana', son: 'muerde_manzana', modo: MODOS.muerde, fin: ['Crujiente y ácida.', 'Quedó el puro corazón.'] },
  manzanaRoja: { n: 4, come: 'Morder la manzana', son: 'muerde_manzana', modo: MODOS.muerde, fin: ['Dulce y jugosa.', 'Quedó el puro corazón.'] },
  mandarina: { n: 3, abre: ['Pelar la mandarina', 'pela_fruta', MODOS.gajos], come: 'Comer unos gajos', son: 'muerde_jugosa', fin: ['Dulcecita, y las manos te huelen a mandarina.'] },
  toronja: { n: 4, abre: ['Partir la toronja', 'corta_fruta', MODOS.partida], come: 'Comer toronja', son: 'muerde_jugosa', fin: ['Fresca y tantito amarga.'] },
  aguacate: { n: 3, abre: ['Partir el aguacate', 'corta_fruta', MODOS.mitad], come: 'Comer aguacate', son: 'muerde_suave', fin: ['Pura mantequilla. Sólo faltó la tortilla.'] },
};
const ESTE = ['Aquí mismo va a salir otro limón', 'Aquí mismo va a salir otra manzana', 'Aquí mismo va a salir otra manzana', 'Aquí mismo va a salir otra mandarina', 'Aquí mismo va a salir otra toronja', 'Aquí mismo va a salir otro aguacate'];
const suave = u => (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u)), tramo = (t, a, b) => suave((t - a) / (b - a));

export async function monta(mundo) {
  const veg = mundo.capas.vegetacion, huerta = veg?.huerta || [], NA = huerta.length, cal = mundo.calidad.nombre, enj = veg?.enjambre, reloj = new Reloj();
  if (!NA) return { arboles: [], reloj };
  const L = CERCA[cal] || CERCA.alta, CABE = CABEN[cal] || CABEN.alta, P = veg.planta;

  // ── Los árboles: dónde está cada uno y qué forma tiene (de ahí salen sus 33 lugares) ──
  const formas = [], deForma = new Map(), X = new Float32Array(NA), Y = new Float32Array(NA), Z = new Float32Array(NA), C = new Float32Array(NA), S = new Float32Array(NA), E = new Float32Array(NA), FO = new Uint8Array(NA), TI = new Uint8Array(NA), PL = new Uint32Array(NA);
  huerta.forEach((h, a) => {
    const id = veg.siembra.cual[h.planta]; if (!deForma.has(id)) { deForma.set(id, formas.length); formas.push({ frutas: veg.formas[id].frutas, tipo: h.tipo }); }
    FO[a] = deForma.get(id); TI[a] = h.tipo; PL[a] = h.planta; X[a] = P.x[h.planta]; Y[a] = P.y[h.planta]; Z[a] = P.z[h.planta]; C[a] = Math.cos(P.giro[h.planta]); S[a] = Math.sin(P.giro[h.planta]); E[a] = P.s[h.planta];
  });
  const lugares = formas.map(f => f.frutas);
  /** El centro de la fruta `k` del árbol `a`, en el mundo y sin viento: no cambia nunca. */
  function donde(a, k, v) { const f = lugares[FO[a]][k], t = TIPOS[TI[a]], e = E[a], x = f[0] * e, z = f[2] * e; return v.set(X[a] + x * C[a] + z * S[a], Y[a] + (f[1] - t.tallo + (t.arriba + t.abajo) / 2) * e, Z[a] - x * S[a] + z * C[a]); }

  // ── La cuenta de cada lugar ──
  const corte = new Float64Array(NA * FRUTAS).fill(NUNCA), vivos = new Int32Array(NA * FRUTAS), oyen = []; let nv = 0, proximo = Infinity, cambio = 0;
  /** Lo que ya creció sale de la cuenta, y se apunta a qué hora hay que volver a ver. */
  function repasa(ahora) {
    proximo = Infinity; cambio++;
    for (let i = nv - 1; i >= 0; i--) {
      const s = vivos[i], e = ahora - corte[s];
      if (estado(ahora, corte[s]) === 'lista') { corte[s] = NUNCA; vivos[i] = vivos[--nv]; continue; }
      for (const m of MOMENTOS) if (e < m) { if (corte[s] + m < proximo) proximo = corte[s] + m; break; }
    }
  }
  const como = (a, k) => estado(reloj.ahora(), corte[a * FRUTAS + k]);
  /** Arranca UNA fruta: esa. Devuelve false si ese lugar está vacío o creciendo. `hora`: la del reloj (sin ella, ahora). */
  function arranca(a, k, hora = reloj.ahora()) {
    const i = a * FRUTAS + k; if (!(a >= 0 && a < NA && k >= 0 && k < FRUTAS) || estado(reloj.ahora(), corte[i]) !== 'lista') return false;
    if (corte[i] <= NUNCA) vivos[nv++] = i; corte[i] = hora; repasa(reloj.ahora());
    const aviso = { arbol: a, fruta: k, tipo: TIPOS[TI[a]].id, hora, fecha: Date.now() }; for (const f of oyen) f(aviso); return true;
  }

  // ── El dibujo de las del árbol ──
  const perfiles = texturaPerfiles(), tLugar = tablaLugares(formas), sol = enj.U.uSolC, fino = { value: cal === 'baja' ? 0 : 1 }, uAhora = { value: 0 };
  const g = new THREE.InstancedBufferGeometry(), idx = new Uint16Array(48), vacio = new THREE.BufferAttribute(new Float32Array(96), 3);
  for (let q = 0; q < 8; q++) idx.set([q * 4, q * 4 + 1, q * 4 + 2, q * 4, q * 4 + 2, q * 4 + 3], q * 6);
  g.setIndex(new THREE.BufferAttribute(idx, 1)); g.setAttribute('position', vacio); g.setAttribute('normal', vacio); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
  const Q = new Float32Array(CABE * 4), aQue = new THREE.InstancedBufferAttribute(Q, 4).setUsage(THREE.DynamicDrawUsage), viaja = { start: 0, count: 0 }; g.setAttribute('aQue', aQue); g.instanceCount = 0;
  const frutas = new THREE.Mesh(g, materialFruta({ tPerfil: { value: perfiles }, tLugar: { value: tLugar }, tPlanta: { value: enj.texP }, uAhora, uT: enj.U.uT, uFunde: enj.U.uFunde, uOjo: enj.U.uOjo, uSolC: sol, uFino: fino }));
  frutas.name = 'frutas'; frutas.frustumCulled = false; frutas.receiveShadow = true; frutas.raycast = () => {}; frutas.matrixAutoUpdate = false; mundo.escena.add(frutas);

  const cerca = new Uint16Array(NA), ojo = new THREE.Vector3(1e9, 0, 0), vista = new THREE.Vector3(), centro = new THREE.Vector3(1e9, 0, 0), _v = new THREE.Vector3(), _w = new THREE.Vector3(), _f = new THREE.Frustum(), _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _e = new THREE.Euler(0, 0, 0, 'YXZ');
  let nc = 0, visto = -1, n = 0, radio = 0;
  function mete(a, lu, h, clase, paquetes) { for (let q = 0; q < paquetes && n < CABE; q++) { const o = n++ * 4; Q[o] = PL[a]; Q[o + 1] = lu; Q[o + 2] = h; Q[o + 3] = clase * 64 + q; } }
  /** Qué frutas se ven y con cuánto detalle. Sólo se rehace al avanzar unos centímetros, al girar tantito o si alguna cambió. */
  function arma(cam) {
    const pos = cam.position, dir = cam.getWorldDirection(_v), R = enj.radio;
    if (visto === cambio && radio === R && ojo.distanceToSquared(pos) < 0.09 && vista.dot(dir) > 0.9986) return;
    if ((pos.x - centro.x) ** 2 + (pos.z - centro.z) ** 2 > 9 || radio !== R) { centro.copy(pos); nc = 0; const r2 = (R + 3) ** 2; for (let a = 0; a < NA; a++) if ((X[a] - pos.x) ** 2 + (Z[a] - pos.z) ** 2 < r2) cerca[nc++] = a; }
    visto = cambio; radio = R; ojo.copy(pos); vista.copy(dir); n = 0;
    _f.setFromProjectionMatrix(_m.multiplyMatrices(cam.projectionMatrix, _m.copy(cam.matrixWorld).invert()), cam.coordinateSystem, cam.reversedDepth); const pl = _f.planes, ahora = reloj.ahora();
    for (let tanda = 0; tanda < 2; tanda++) for (let c = 0; c < nc; c++) {                   // primero los árboles que se tienen a un lado: si algún día no cupieran todas, que falten las de lejos
      const a = cerca[c], dx = X[a] - pos.x, dy = Y[a] + 1.6 - pos.y, dz = Z[a] - pos.z, d = Math.sqrt(dx * dx + dz * dz); if (d > R || (d < 14) !== (tanda === 0)) continue;
      let ve = true; const holgura = 2.6 + d * 0.10; for (let q = 0; q < 4; q++) { const N = pl[q].normal; if (N.x * X[a] + N.y * (Y[a] + 1.6) + N.z * Z[a] + pl[q].constant < -holgura) { ve = false; break; } } if (!ve) continue;
      const base = FO[a] * FRUTAS, i0 = a * FRUTAS, lejos = d - 2 > L[3], dt = Math.sqrt(d * d + dy * dy);
      for (let k = 0; k < FRUTAS; k++) {
        const h = corte[i0 + k]; let l = 4, df = dt; if (!lejos) { df = donde(a, k, _w).distanceTo(pos); l = df < L[0] ? 0 : df < L[1] ? 1 : df < L[2] ? 2 : df < L[3] ? 3 : 4; }
        let fruta = true; if (h > NUNCA) { fruta = ahora - h >= ESPERA; if (fruta && l < 4 && crecida(ahora, h) < 0.36) mete(a, base + k, h, FLOR, 1); }
        if (fruta) mete(a, base + k, h, l, PAQUETES[l]); if (l < 3) mete(a, base + k, h, TALLO, 1); if (l < 2) mete(a, base + k, h, HOJA, l ? 1 : 2);
      }
    }
    g.instanceCount = n; if (n) { viaja.count = n * 4; aQue.updateRanges.length = 0; aQue.updateRanges.push(viaja); aQue.needsUpdate = true; }
  }

  // ── En la mano y en el piso: la misma malla fina, dos copias ──
  const A = cal === 'baja' ? 40 : 64, B = cal === 'baja' ? 32 : 48, fina = new THREE.BufferGeometry(), pt = [], id = [];
  const reja = (a, b, z) => { const v0 = pt.length / 3; for (let i = 0; i <= b; i++) for (let j = 0; j <= a; j++) pt.push(j / a, i / b, z); for (let i = 0; i < b; i++) for (let j = 0; j < a; j++) { const q = v0 + i * (a + 1) + j; id.push(q, q + 1, q + a + 2, q, q + a + 2, q + a + 1); } };
  reja(A, B, 0); reja(8, 5, 1); fina.setAttribute('position', new THREE.Float32BufferAttribute(pt, 3)); fina.setAttribute('normal', new THREE.Float32BufferAttribute(new Float32Array(pt.length), 3)); fina.setIndex(id); fina.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 0.2);
  function pieza(nombre) {
    const U = { tPerfil: { value: perfiles }, uSolC: sol, uFino: { value: 1 }, uTipo: { value: 0 }, uModo: { value: 0 }, uLleva: { value: 0 }, uSem: { value: 0.3 }, uMord: { value: [0, 1, 2, 3].map(() => new THREE.Vector4()) } };
    const m = new THREE.Mesh(fina, materialMano(U)); m.name = nombre; m.receiveShadow = true; m.castShadow = false; m.visible = false; m.raycast = () => {}; m.frustumCulled = false; m.userData.U = U; mundo.escena.add(m); return m;
  }
  const enMano = pieza('fruta en la mano'), tirada = pieza('fruta en el piso');
  enMano.onBeforeRender = r => { if (mano && mano.k > 0.6) { const c = r.getContext(); mundo.camara.reversedDepth ? c.depthRange(0.90, 1) : c.depthRange(0, 0.10); } }; enMano.onAfterRender = r => r.getContext().depthRange(0, 1);      // de cerca no se encaja en el muro de enfrente
  const consumos = new Consumos(() => reloj.ahora()), piso = { hay: false, tipo: 0, modo: 0, t: 0, vy: 0, suelo: 0, va: 0, gx: 0 }; let mano = null, folio = 0;
  consumos.al('acabar', c => { if (mano?.c !== c) return; mano.fin = 1.5; dice(COMER[TIPOS[mano.tipo].id].fin); });
  const toca = (nombre, v, vol) => mundo.capas.sonido?.toca?.(nombre, v, { vol, tono: 0.95 + Math.random() * 0.1 });
  let letrero = null, tLetrero = 0; const ui = document.getElementById('ui'), callado = mundo.q.get('ui') === '0' || !ui;
  function dice(frases) { if (callado) return; if (!letrero) { letrero = document.createElement('div'); letrero.className = 'dicho'; letrero.setAttribute('role', 'status'); ui.append(letrero); } letrero.textContent = frases[folio % frases.length]; letrero.classList.add('ve'); tLetrero = 3.6; }
  /** Los ojos (_w) y hacia dónde ven (_q2) en este mismo cuadro: la cámara se acomoda después que las capas. */
  function mirada() { const j = mundo.jugador; mundo.capas.yo?.sentado ? _w.set(j.pos.x, j.pos.y + 1.16, j.pos.z) : _w.set(j.pos.x, j.pos.y + j.ojos, j.pos.z); _q2.setFromEuler(_e.set(j.incl, -j.rumbo, 0)); }
  const otraMano = () => mundo.capas.usos?.servicio?.mano || mundo.capas.usos?.cajones?.mano;      // si ya trae la toalla o la pluma, la fruta va en la izquierda
  function toma(tipo, desde, modo = 0, lleva = 0) {
    const t = TIPOS[tipo], K = COMER[t.id]; mano = { tipo, c: consumos.abre('fruta:' + ++folio, { clase: 'comida', que: t.id, porciones: K.n, va: lleva }), modo, abre: -1, t: 0, k: 0, fin: -1, sono: -1, sale: desde.clone(), sem: (folio * 0.37) % 1, gira: 0 };
    ponMordidas(enMano, 0); enMano.userData.U.uTipo.value = tipo; enMano.userData.U.uSem.value = mano.sem; enMano.visible = true;
  }
  /** Mordidas de manzana: cuatro, dándole la vuelta. `lleva`: cuántas, con decimales. */
  function ponMordidas(m, lleva) { const U = m.userData.U, R = TIPOS[U.uTipo.value].radio; for (let k = 0; k < 4; k++) { const an = 1.5708 + k * 1.62, h = [0.10, -0.12, 0.06, -0.04][k]; U.uMord.value[k].set(Math.cos(an) * R * 1.10, R * h, Math.sin(an) * R * 1.10, R * 0.86 * Math.pow(Math.min(1, Math.max(0, lleva - k)), 0.6)); } }
  function viste(m, tipo, modo, lleva, n) { const U = m.userData.U; U.uTipo.value = tipo; U.uModo.value = modo; U.uLleva.value = lleva / n; if (modo === MODOS.muerde) ponMordidas(m, lleva); }

  function suelta() {
    if (!mano) return; const m = mano, t = TIPOS[m.tipo]; consumos.fichas.delete(m.c.id); mano = null; enMano.visible = false;
    if (m.modo === MODOS.gajos && m.c.queda < 0.05) return;                                  // de la mandarina no queda nada
    viste(tirada, m.tipo, m.modo, Consumos.etapa(m.c), m.c.porciones); tirada.userData.U.uSem.value = m.sem; tirada.position.copy(enMano.position); tirada.quaternion.copy(enMano.quaternion); tirada.scale.setScalar(1); tirada.visible = true;
    const j = mundo.jugador, p = tirada.position, alto = mundo.altura(p.x, -p.z), s = mundo.colisiones?.piso?.(p.x, j.pos.y + 0.3, p.z);
    Object.assign(piso, { hay: true, tipo: m.tipo, modo: m.modo, va: m.c.va, sobra: m.c.queda, t: 0, vy: 0, suelo: Math.max(alto, s ?? -1e9) + (m.modo >= MODOS.partida ? 0.55 : 0.92) * t.radio, sono: false });
  }

  // ── Un solo aviso para todo: se muda a la fruta que miras, a la que traes o a la que está en el piso ──
  const mira = { que: '', a: -1, k: -1 }, aviso = { pos: new THREE.Vector3(), radio: 0, punto: true, texto: () => textoAviso(), accion: () => usaAviso() }; mundo.interacciones.push(aviso);
  function textoAviso() {
    if (mira.que === 'fruta') { const e = como(mira.a, mira.k), t = TI[mira.a]; if (mano) return ''; return e === 'lista' ? 'Arrancar ' + TIPOS[t].la : e === 'vacia' ? ESTE[t] : crecida(reloj.ahora(), corte[mira.a * FRUTAS + mira.k]) < 0.34 ? 'Está en flor: dale un ratito' : 'Está creciendo: dale un ratito'; }
    if (mira.que === 'piso') return 'Recoger ' + TIPOS[piso.tipo].la; if (!mano || mano.k < 1 || mano.fin >= 0 || mano.abre >= 0 || mano.c.t >= 0) return '';
    if (mira.que === 'suelta') return 'Soltar ' + TIPOS[mano.tipo].la; const K = COMER[TIPOS[mano.tipo].id]; return K.abre && !mano.modo ? K.abre[0] : K.come;
  }
  function usaAviso() {
    if (mira.que === 'fruta') { const { a, k } = mira; if (mano) return; if (!arranca(a, k)) { dice([ESTE[TI[a]] + '.']); return; } donde(a, k, _v); toca('arranca_fruta', _v, 0.6); toma(TI[a], _v); mira.que = ''; aviso.radio = 0; return; }
    if (mira.que === 'piso') { if (mano || !piso.hay) return; piso.hay = false; tirada.visible = false; toca('tela_mano', tirada.position, 0.3); toma(piso.tipo, tirada.position, piso.modo, piso.va); mira.que = ''; aviso.radio = 0; return; }
    if (!mano || mano.k < 1 || mano.fin >= 0 || mano.abre >= 0 || mano.c.t >= 0) return; if (mira.que === 'suelta') { suelta(); return; }
    const K = COMER[TIPOS[mano.tipo].id]; if (K.abre && !mano.modo) { mano.abre = 0; mano.sono = -1; } else consumos.toma(mano.c);
  }
  /** A qué se le está poniendo el ojo. Diez veces por segundo. */
  function busca() {
    mira.que = ''; aviso.radio = 0; const j = mundo.jugador; if (j.libre || j.nadando) return; mirada(); const dir = _v.set(0, 0, -1).applyQuaternion(_q2), ox = _w.x, oy = _w.y, oz = _w.z, vx = dir.x, vy = dir.y, vz = dir.z;
    if (mano) {
      if (j.incl > -0.75) for (const it of mundo.interacciones) {                             // si lo que hay enfrente es una silla o una puerta, primero eso
        if (it === aviso || it.punto || it.manda) continue; const dx = it.pos.x - ox, dz = it.pos.z - oz, d2 = dx * dx + dz * dz; if (d2 > 1.7 || Math.abs(it.pos.y - oy) > 2.4) continue; const d = Math.sqrt(d2) || 1; if (d < 0.6 || (dx * Math.sin(j.rumbo) - dz * Math.cos(j.rumbo)) / d > 0.6) { if (mundo.capas.yo?.sentado) break; return; }
      }
      mira.que = j.incl < -0.75 ? 'suelta' : 'come'; aviso.pos.set(ox + vx, oy + vy - 0.17, oz + vz); aviso.radio = 1.6; return;
    }
    let mejor = 0.50;
    for (let c = 0; c < nc; c++) {
      const a = cerca[c]; if ((X[a] - ox) ** 2 + (Z[a] - oz) ** 2 > 18) continue;
      for (let k = 0; k < FRUTAS; k++) {
        donde(a, k, _w); const dx = _w.x - ox, dy = _w.y - oy, dz = _w.z - oz, d = Math.sqrt(dx * dx + dy * dy + dz * dz); if (d > BRAZO || d < 0.05) continue;
        const lejosDeLaMira = Math.acos(Math.min(1, (dx * vx + dy * vy + dz * vz) / d)); if (lejosDeLaMira > 0.42) continue;
        const nota = 0.10 * d + lejosDeLaMira + (corte[a * FRUTAS + k] > NUNCA && como(a, k) !== 'lista' ? 0.10 : 0) - (mira.a === a && mira.k === k ? 0.015 : 0); if (nota < mejor) { mejor = nota; mira.que = 'fruta'; mira.a = a; mira.k = k; aviso.pos.copy(_w); }
      }
    }
    if (piso.hay && piso.t > 0.8 && piso.sobra > 0.02) { const p = tirada.position, dx = p.x - ox, dy = p.y - oy, dz = p.z - oz, d = Math.sqrt(dx * dx + dy * dy + dz * dz); if (d < 2.6 && Math.acos(Math.min(1, (dx * vx + dy * vy + dz * vz) / d)) + 0.1 * d < mejor) { mira.que = 'piso'; aviso.pos.copy(p); } }
    if (mira.que) aviso.radio = 2.4;
  }

  /** Mueve lo que se trae: del árbol a la mano, de la mano a la boca. */
  function mueveMano(dt, t) {
    const m = mano, T = TIPOS[m.tipo], K = COMER[T.id]; m.t += dt; m.k = Math.min(1, m.t / 0.5); mirada();
    if (m.abre >= 0) { m.abre += dt; if (m.sono < 0 && m.abre > 0.15) { m.sono = 0; toca(K.abre[1], enMano.position, 0.55); } if (m.abre > 0.42 && !m.modo) { m.modo = K.abre[2]; jugo(5); } if (m.abre > 0.9) { m.abre = -1; m.sono = -1; } }
    const c = m.c, x = c.t >= 0 ? c.t / c.K.dura : -1, boca = x < 0 ? 0 : tramo(x, 0.14, 0.38) - tramo(x, 0.58, 0.80), lleva = Consumos.etapa(c); if (x >= 0.40 && m.sono !== c.va) { m.sono = c.va; if (!m.modo) m.modo = K.modo || 0; toca(K.son, enMano.position, 0.6); jugo(3); }
    if (K.modo && c.va > 0) m.modo = K.modo; const manzana = m.modo === MODOS.muerde || K.modo === MODOS.muerde; viste(enMano, m.tipo, m.modo, lleva, K.n);
    const lado = otraMano() ? -1 : 1, junta_ = m.abre >= 0 ? Math.sin(Math.min(1, m.abre / 0.9) * Math.PI) : 0, vaiven = Math.sin(t * 1.7) * 0.003, chica = T.radio < 0.04 ? 0 : (T.radio - 0.04) * 1.4;
    _v.set(lado * (0.155 + chica) * (1 - boca * 0.85) - lado * 0.06 * junta_, -0.165 - chica * 0.4 + vaiven + 0.045 * boca + 0.02 * junta_ + 0.006 * junta_ * Math.sin(t * 24), -0.40 - chica + 0.20 * boca).applyQuaternion(_q2).add(_w);
    // Qué cara enseña: la manzana, la mordida que sigue; las partidas, su rueda hacia ti
    m.gira += ((!manzana ? 0 : c.t >= 0 ? Math.min(c.va, K.n - 1) * 1.62 : c.va ? c.va * 1.62 - 1.05 : 0) - m.gira) * Math.min(1, dt * 5); const cara = m.modo === MODOS.partida ? 1 : 0;
    _q.setFromEuler(_e.set((cara ? 62 : m.modo === MODOS.mitad ? -14 : 16) * G - boca * 0.25, (m.modo === MODOS.gajos ? 0.35 : 0) * lado + (cara ? 0 : m.gira), -lado * 0.10)).premultiply(_q2);
    const u = suave(m.k); if (u < 1) { enMano.position.copy(m.sale).lerp(_v, u); enMano.position.y += 0.08 * Math.sin(Math.PI * u); } else enMano.position.copy(_v); enMano.quaternion.copy(_q);
    if (m.fin >= 0 && (m.fin -= dt) <= 0) suelta();
  }
  const JUGO = { limon: 1, mandarina: 1, toronja: 1 };
  function jugo(cuantas) { if (!JUGO[TIPOS[mano.tipo].id]) return; const s = mundo.capas.usos?.soplos, p = enMano.position; if (s) for (let i = 0; i < cuantas; i++) s.sopla('gota', p.x, p.y, p.z, (Math.random() - 0.5) * 0.5, 0.25 + Math.random() * 0.4, (Math.random() - 0.5) * 0.5, 0.5, 0.008, i * 0.03); }
  function muevePiso(dt) {
    const p = tirada.position; piso.t += dt;
    if (p.y > piso.suelo || piso.vy > 0) { piso.vy -= 9.8 * dt; p.y += piso.vy * dt; tirada.rotateX(dt * 3 * Math.min(1, Math.abs(piso.vy))); if (p.y <= piso.suelo) { p.y = piso.suelo; if (!piso.sono) { piso.sono = true; toca('cojin', p, 0.35); } piso.vy = piso.vy < -1.2 ? -piso.vy * 0.24 : 0; } }
    const s = 1 - tramo(piso.t, TIRADA - 3, TIRADA); tirada.scale.setScalar(Math.max(0.001, s)); if (piso.t > TIRADA) { piso.hay = false; tirada.visible = false; }
  }

  let espera = 0; repasa(0); uAhora.value = reloj.ahora(); arma(mundo.camara);
  for (const s of ['arranca_fruta', 'muerde_manzana', 'muerde_jugosa', 'muerde_suave', 'pela_fruta', 'corta_fruta']) mundo.capas.sonido?.prepara?.(s);
  console.info(`[frutales] ${NA} árboles, ${NA * FRUTAS} lugares de fruta`);
  return {
    TIPOS, FRUTAS, ESPERA, CRECE, reloj, arranca, donde, como, consumos,
    arboles: huerta.map((h, a) => ({ tipo: TIPOS[h.tipo].id, zona: h.zona, x: X[a], y: Y[a], z: Z[a], planta: h.planta })),
    /** Qué tan crecida está (0 a 1) y cuántos lugares tiene ese árbol, llenos o no: siempre 33. */
    crecida: (a, k) => crecida(reloj.ahora(), corte[a * FRUTAS + k]), lugares: a => lugares[FO[a]].length,
    /** Avisa cada vez que se arranca una: f({ arbol, fruta, tipo, hora, fecha }). Devuelve cómo dejar de oír. */
    al(que, f) { if (que !== 'arrancar') return () => {}; oyen.push(f); return () => { const i = oyen.indexOf(f); if (i >= 0) oyen.splice(i, 1); }; },
    get mano() { return mano; }, get piso() { return piso; }, get mira() { return mira; }, get aviso() { return aviso; }, get dibujadas() { return n; }, busca, suelta, frutas, enMano, tirada,
    actualiza(dt, t) {
      const ahora = reloj.ahora(); uAhora.value = ahora; if (ahora >= proximo) repasa(ahora); arma(mundo.camara);
      if (mano) { consumos.avanza(dt); mueveMano(dt, t); } if (piso.hay) muevePiso(dt);
      if (tLetrero > 0 && (tLetrero -= dt) <= 0) letrero.classList.remove('ve');
      if ((espera -= dt) <= 0) { espera = 0.1; busca(); }
    },
    desmonta() { g.dispose(); fina.dispose(); perfiles.dispose(); tLugar.dispose(); const i = mundo.interacciones.indexOf(aviso); if (i >= 0) mundo.interacciones.splice(i, 1); letrero?.remove(); },
  };
}
const MOMENTOS = [ESPERA, ESPERA + CRECE * 0.36, ESPERA + CRECE];      // cuándo hay que rehacer la lista: brota, se le caen los pétalos, ya está
