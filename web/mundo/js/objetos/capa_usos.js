// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de usos: las cosas de la isla se pueden usar. Te acercas, las miras, aparece un aviso discreto («Abrir el cajón») y con E, un clic
// o un toque se abren, se prenden, se sirven o te sientas en ellas; y así se quedan el resto de la visita.
// Es UN solo sistema y se apoya en el que ya había: todo entra por `mundo.interacciones`, que es lo que lee interfaz/ui.js.
//   usos_tabla.js   qué se usa y con qué palabras (un renglón por uso)      usos_obras.js   cómo se mueve cada cosa
//   capa_objetos.js dónde está cada objeto (`cercanos`) y cómo sacar uno de su lote (`aparta`)
//   materiales/mando.js   prender una lámpara, borrar el frente de un cajón o correr una cortina sin tocar a sus gemelas
//   cajones.js      los cajones y puertas de todos los muebles, y tomar en la mano lo que guardan
//   soplos.js       vapor, humo, gotas, burbujas      sonido/toques.js   los sonidos
// Costo: cada cuarto de segundo se pregunta sólo por lo que hay a 3 m (con la rejilla de capa_objetos). Si nadie ha usado nada no hay ni una
// llamada de dibujo de más; lo que se usa se arma en ese momento, pasa por `estrena` y se esconde al alejarse, pero no olvida cómo quedó.
//   ?capa=usos,objetos,…   para probar sola          node herramientas/pruebas/usos.cjs   usa cada cosa una vez y la deshace
import * as THREE from 'three';
import { modelo as cargaGLB, tabla, respira } from '../nucleo/carga.js';
import { anclasMundo, cuartoEn, aLocal } from '../nucleo/anclas.js';
import { sorteo } from '../nucleo/sorteo.js';
import { materialSuelto } from '../materiales/materiales.js';
import { mando, ventanas, recortes } from '../materiales/mando.js';
import { USOS, ASIENTOS, CAJONES } from './usos_tabla.js';
import { creaObras } from './usos_obras.js';
import { creaServicio } from './usos_servicio.js';
import { Soplos } from './soplos.js';
import { creaMemoria, lamparas } from './usos_memoria.js';

const RUTA = './modelos/objetos/', ALCANCE = 3.4, SE_VE = 15, CELDA = 8;
const _v = new THREE.Vector3(), _q = new THREE.Quaternion(), _y = new THREE.Vector3(0, 1, 0), _s = new THREE.Vector3();
const VACIO = [];

export async function monta(mundo) {
  const { capas } = mundo, objetos = capas.objetos, datos = await tabla(RUTA + 'usos.json').catch(() => ({ cajas: {}, puestos: {} })), r = sorteo(41);
  const soplos = new Soplos(mundo.escena), ui = document.getElementById('ui'), sinAvisos = mundo.q.has('captura') || !ui;

  // ── Lo que las obras pueden pedir ────────────────────────────────────────────────────────────
  const glb = new Map();                                               // conjunto de la familia «usos» → sus mallas
  const conjuntoDe = clave => { if (!glb.has(clave)) glb.set(clave, cargaGLB(`${RUTA}${clave}.glb`).then(x => { const l = []; x.scene.traverse(o => { if (o.isMesh) l.push({ geo: o.geometry, mat: o.material.name }); }); return l; })); return glb.get(clave); };
  const cajitas = new Map(); let negro = null, cambio = false;
  const U = {
    mundo, r, usa,
    grupo(c, libre = false) { const g = new THREE.Group(); g.name = 'uso:' + c.fila.id; g.matrixAutoUpdate = false; g.visible = false; if (!libre) g.matrix.copy(c.m); c.grupo = g; return g; },
    mallas: (piezas, bebida = false) => piezas.map(({ geo, mat }) => { const m = new THREE.Mesh(geo, materialSuelto(mat)); m.receiveShadow = true; m.matrixAutoUpdate = false; if (bebida && mat === 'liquido') { geo.computeBoundingBox(); m.userData.bebida = true; m.userData.piso = geo.boundingBox.min.y; } return m; }),
    /** Un conjunto de la familia «usos» como grupo. Si tiene variantes, cada mueble saca siempre la misma. */
    async conjunto(id, semilla, var_ = null, bebida = false) { const vs = objetos.indice[id].variantes, v = var_ || vs[r.en(semilla)() * vs.length | 0], g = new THREE.Group(); g.matrixAutoUpdate = false; for (const m of U.mallas(await conjuntoDe(`${id}.${v}`), bebida)) g.add(m); return g; },
    aparta: (c, caja, mats) => objetos.aparta(c.ref, c.marca, c.lugar, caja, { mats }),
    async estrena(g) { await mundo.estrena(g); mundo.escena.add(g); },
    toca: (nombre, pos, vol = 0.6, tono = 1, espera = 0) => capas.sonido?.toca?.(nombre, pos, { vol, tono, espera }),
    prepara: (...l) => { for (const s of l) capas.sonido?.prepara?.(s); },
    sopla: (...a) => soplos.sopla(...a),
    cerca: (c, d) => c.pos.distanceToSquared(mundo.camara.position) < d * d,
    ojos: v => v.set(mundo.jugador.pos.x, capas.yo?.sentado ? mundo.jugador.pos.y + 0.42 + 0.74 : mundo.jugador.pos.y + mundo.jugador.ojos, mundo.jugador.pos.z),
    reparte() { cambio = true; },
    asientos: (pos, d) => sillas.filter(a => a.pos.distanceToSquared(pos) < d * d),
    cajita(x, y, z) { const k = `${x},${y},${z}`; if (!cajitas.has(k)) cajitas.set(k, new THREE.BoxGeometry(x, y, z)); return cajitas.get(k); },
    sombraTecla: () => (negro ??= new THREE.MeshBasicMaterial({ color: 0x0a0806, transparent: true, opacity: 0.42, depthWrite: false })),
    lente(u) { if (sinAvisos) return; if (!lente) { lente = document.createElement('div'); lente.className = 'lente'; ui.prepend(lente); } lente.style.opacity = u; lente.style.display = u > 0.01 ? '' : 'none'; },
    dice(frases) { if (sinAvisos) return; if (!dicho) { dicho = document.createElement('div'); dicho.className = 'dicho'; dicho.setAttribute('role', 'status'); ui.append(dicho); } dicho.textContent = frases[r() * frases.length | 0]; dicho.classList.add('ve'); tDicho = 4.5; },
  };
  let lente = null, dicho = null, tDicho = 0;
  const servicio = creaServicio(U), obras = { ...creaObras(U), ...servicio.obras };      // las del servicio (pedir y que te entreguen) viven aparte
  // Los cajones (programa, tablas y cosas) no bajan al entrar: hasta que caminas junto a un edificio que tenga
  let cajones = null, bajan = null, quitada = false;
  const pideCajones = () => bajan ??= import('./cajones.js').then(m => (cajones ??= quitada ? null : m.creaCajones(U))).catch(e => { console.error('[cajones]', e); setTimeout(() => { bajan = null; }, 10000); return null; });
  const hayCajonesCerca = yo => { for (const p of mundo.D.piezas) { const R = CAJONES.hasta[p.tipo], dx = yo.x - p.e, dz = -yo.z - p.n; if (R && dx * dx + dz * dz < R * R && Math.abs(yo.y - p.h) < 24) return true; } return false; };

  // ── La tabla, lista para buscar ──────────────────────────────────────────────────────────────
  const porObjeto = new Map(), porConjunto = new Map(), porAncla = new Map(), suma = (m, k, f) => { if (!m.has(k)) m.set(k, []); m.get(k).push(f); };
  for (const f of USOS) { for (const o of f.objeto || []) suma(porObjeto, o, f); for (const c of f.conjunto || []) suma(porConjunto, c, f); if (f.ancla) suma(porAncla, f.ancla, f); }
  /** Qué se usa en un conjunto y dónde queda dentro de él. Se calcula una vez por conjunto. */
  const recetas = new Map();
  function recetaDe(clave) {
    if (recetas.has(clave)) return recetas.get(clave);
    const [id, v] = clave.split('.'), l = [], puestos = datos.puestos[clave] || VACIO, juntas = new Map();
    for (const f of porConjunto.get(id) || VACIO) if (!f.var || f.var.includes(v)) l.push({ f, nombre: id, lugar: new THREE.Matrix4(), caja: datos.cajas[f.pieza] || [-0.1, -0.1, 0, 0.1, 0.1, 0.1], escala: 1, marca: f.id });
    puestos.forEach(([ob, x, y, z, rz, s], i) => {
      for (const f of porObjeto.get(ob) || VACIO) {
        const lugar = new THREE.Matrix4().compose(new THREE.Vector3(x, z, -y), new THREE.Quaternion().setFromAxisAngle(_y, THREE.MathUtils.degToRad(rz)), new THREE.Vector3(s, s, s));
        const q = { f, nombre: ob, lugar, caja: datos.cajas[ob], escala: s, marca: `${ob}${i}` };
        if (f.juntas) { const j = juntas.get(f.id); if (j) { j.otras.push(q); continue; } q.otras = []; juntas.set(f.id, q); }
        l.push(q);
      }
    });
    recetas.set(clave, l); return l;
  }
  const centroDe = q => { const f = q.f, e = Array.isArray(f.en) ? f.en : f.en?.[q.nombre], k = q.caja; return e ? new THREE.Vector3(e[0], e[2], -e[1]) : new THREE.Vector3((k[0] + k[3]) / 2, k[2] + (k[5] - k[2]) * 0.62, -(k[1] + k[4]) / 2); };

  // ── Las cosas: una ficha por cada una que alguien ha tenido cerca ─────────────────────────────
  const cosas = new Map();                                             // clave estable → cosa (así se acuerda de cómo quedó)
  const vivas = [], memoria = creaMemoria({ objetos, cosas, obras, vivas, deConjunto });                  // cómo quedó cada lámpara (nucleo/estados.js)
  function cosa(id, q, ref, m, pos) {
    let c = cosas.get(id); if (c) return c;
    c = { id, fila: q.f, nombre: q.nombre, marca: q.marca, lugar: q.lugar, caja: q.caja, escala: q.escala, ref, m, pos, ancla: q.ancla || null, giro: new THREE.Quaternion().setFromRotationMatrix(m), uso: 0, k: 0, meta: 0, d: {}, obra: obras[q.f.hace], tocada: false, armada: null, ocupada: false, lejos: false, grupo: null, bucle: null, t0: 0, ancho: 0, centro: null };
    if (!c.obra) throw new Error(`[usos] «${q.f.id}» pide una obra que no existe: ${q.f.hace}`);
    if (q.otras?.length) {                                             // varias de lo mismo en la mesa: un solo punto en medio, que las abarca
      const l = [pos.clone(), ...q.otras.map(o => centroDe(o).applyMatrix4(o.lugar).applyMatrix4(ref.m))]; c.centro = l.reduce((a, b) => a.add(b), new THREE.Vector3()).divideScalar(l.length);
      if (q.f.hace === 'luz') { c.ancho = Math.max(...l.slice(1).map(p => p.distanceTo(c.centro)), pos.distanceTo(c.centro)); c.pos = c.centro; }
    }
    c.it = { pos: c.pos, radio: q.f.radio || 1.7, punto: true, uso: c, texto: () => textoDe(c), accion: () => usa(c) };
    cosas.set(id, c); memoria.nombra(c); return c;
  }
  const textoDe = c => c.ocupada ? '' : (c.obra.texto ? c.obra.texto(c) : c.fila.texto[c.uso] ?? (c.fila.texto.length === 1 ? c.fila.texto[0] : '')) || '';

  /** Hay muebles que en ciertos edificios son distintos (`salvo`), y en calidad baja hay objetos que no se dibujan: de ésos sólo se usa lo que es del mueble. */
  const sirveAhi = (q, ref) => !(q.f.salvo && ref.par && q.f.salvo.includes(ref.par.p.tipo)) && !(ref.oculto && (q.f.objeto || q.f.pieza));
  function deConjunto(ref, sal) {
    if (!ref.usos) {
      ref.usos = recetaDe(ref.clave).filter(q => sirveAhi(q, ref)).map(q => {
        const m = new THREE.Matrix4().multiplyMatrices(ref.m, q.lugar); return cosa(`${ref.id}:${q.f.id}:${q.marca}`, q, ref, m, centroDe(q).applyMatrix4(m));
      });
    }
    for (const c of ref.usos) sal.push(c);
  }
  // Anclas que no son conjuntos: ventiladores, fuegos y los ventanales de los cuartos del hotel
  const fijas = new Map();                                             // «cx,cz» → cosas
  const guarda = c => { const k = `${Math.floor(c.pos.x / CELDA)},${Math.floor(c.pos.z / CELDA)}`; if (!fijas.has(k)) fijas.set(k, []); fijas.get(k).push(c); };
  const deAncla = (tipo, i, pos, ancla) => { for (const f of porAncla.get(tipo) || VACIO) guarda(cosa(`${tipo}${i}`, { f, nombre: tipo, lugar: null, caja: [0, 0, 0, 0, 0, 0], escala: 1, marca: f.id, ancla }, null, new THREE.Matrix4().setPosition(pos), pos)); };
  (capas.brisa?.anclas || VACIO).forEach((a, i) => deAncla('ventilador', i, a.pos.clone(), { i }));
  (await anclasMundo('luz')).filter(a => a.tipo === 'fuego').forEach((a, i) => deAncla('fuego', i, new THREE.Vector3(a.pos.x, a.pos.y - 0.45, a.pos.z), { i }));
  (await lamparas()).forEach((a, i) => deAncla('lampara', i, a.pos.clone(), a));
  (capas.playa?.fogatas || VACIO).forEach((p, i) => deAncla('fuego', 'p' + i, p.clone(), { i }));
  for (const a of await anclasMundo('cuarto')) if (/^[hp]\d/.test(a.zona || '')) {
    const g = THREE.MathUtils.degToRad(a.rumbo), eje = new THREE.Vector3(Math.cos(g), 0, Math.sin(g)), adelante = new THREE.Vector3(Math.sin(g), 0, -Math.cos(g));
    const pos = a.pos.clone().addScaledVector(adelante, 2.84); pos.y += 1.35; deAncla('ventanal', `${a.lugar}`, pos, { pos, eje, mitad: a.an - 0.13, izq: 0.60, der: 0.36 });
  }

  // ── Asientos: ya se ofrecían (los ponen los edificios, la playa, el jardín…); aquí se les pone nombre, se respeta a quien ya está sentado
  //    y salen de la lista general, que así no se recorre entera a cada rato ──
  const sillas = [], rejilla = new Map(), conFicha = new Map(), llave = p => `${Math.round(p.x * 20)},${Math.round(p.y * 20)},${Math.round(p.z * 20)}`;
  const general = mundo.interacciones, porSitio = new Map(); let fichas = null;
  const esAsiento = it => it.texto === 'Sentarse' || it.texto === 'Recostarse';
  /** Pasa a la rejilla los asientos que estén en la lista general. También sirve si una capa se vuelve a montar y los ofrece otra vez: el del mismo lugar se cambia, no se repite. */
  const vistos = new WeakSet(), alDia = () => { if (fichas !== (capas.gente?.asientos || VACIO)) { fichas = capas.gente?.asientos || VACIO; conFicha.clear(); for (const a of fichas) conFicha.set(llave(a.pos), a); } };
  function pasa(it) {
    if (vistos.has(it)) return; vistos.add(it); const ficha = conFicha.get(llave(it.pos));
    ponSilla({ pos: it.pos, ficha, tipo: ficha?.tipo || (it.texto === 'Recostarse' ? 'camastro' : 'silla'), rumbo: ficha?.rumbo, radio: it.radio, antes: it });
  }
  function recogeAsientos() {
    alDia(); let n = 0;
    for (let i = 0; i < general.length; i++) { const it = general[i]; if (esAsiento(it)) pasa(it); else general[n++] = it; }
    general.length = n;
  }
  // La primera vez son casi trece mil: se pasan por partes para no detener la imagen; al final sólo falta quitarlos de la lista
  alDia(); for (let i = 0, k = 0; i < general.length; i++) if (esAsiento(general[i])) { pasa(general[i]); if (++k % 1500 === 0) await respira(); }
  recogeAsientos();
  if (!capas.gente) for (const a of await anclasMundo('asiento')) ponSilla({ pos: a.pos, tipo: a.tipo || 'silla', rumbo: a.rumbo, radio: 1.5 });
  function ponSilla(s) {
    const ya = porSitio.get(llave(s.pos)); if (ya) { Object.assign(ya, s); return; }
    porSitio.set(llave(s.pos), s);
    s.it = { pos: s.pos, radio: s.radio, silla: s, texto: () => (ASIENTOS[s.tipo] || ASIENTOS.silla).texto, accion: () => sienta(s) };
    const k = `${Math.floor(s.pos.x / CELDA)},${Math.floor(s.pos.z / CELDA)}`; if (!rejilla.has(k)) rejilla.set(k, []); rejilla.get(k).push(s); sillas.push(s);
  }
  function sienta(s) {
    if (s.ficha?.ocupado || !capas.yo) return false;
    const T = ASIENTOS[s.tipo] || ASIENTOS.silla;
    if (s.rumbo === undefined) { s.antes.accion(); U.toca('cojin', s.pos, 0.5); return true; }
    capas.yo.sienta(s.pos, s.rumbo, T.acostado ? 1 : 0, { asiento: s.ficha || null, mece: T.mece || 0 }); U.toca('cojin', s.pos, 0.5); usadas.asiento++; return true;
  }

  // ── Usar ─────────────────────────────────────────────────────────────────────────────────────
  const puestas = new Set(), usadas = { asiento: 0 };
  async function usa(c) {
    if (c.ocupada) return false;
    const o = c.obra, f = c.fila;
    if (!c.tocada && o.nivel) c.uso = c.k = c.meta = o.nivel(c);
    if (o.arma && !c.armada) { c.ocupada = true; try { await (c.armada = o.arma(c)); } catch (err) { c.armada = null; console.error(`[usos] ${f.id}`, err); return false; } finally { c.ocupada = false; } }
    const que = o.usa ? o.usa(c) : undefined; if (que === false) return false;
    c.tocada = true; c.lejos = false; usadas[f.id] = (usadas[f.id] || 0) + 1;
    if (que === 'quieto') return true;
    if (que !== 'mueve') { c.uso ^= 1; c.meta = c.uso; c.t0 = c.uso ? f.espera || 0 : 0; suenaBucle(c); }
    const son = f.suena?.[que === 'mueve' ? 0 : c.uso ? 0 : 1]; if (son && !(o === obras.toma || (o === obras.sirve && !c.uso) || que === 'mueve' && o === obras.sirve)) U.toca(son, c.pos, 0.7, 1, o.retraso || 0);
    if (f.dice) c.dira = o.dice || 0.9;
    memoria.guarda(c); o.empieza?.(c); if (c.grupo) puestas.add(c);
    if (!vivas.includes(c)) vivas.push(c);
    return true;
  }
  function suenaBucle(c) {
    const b = c.fila.bucle; if (!b) return;
    if (c.uso && !c.bucle) c.bucle = capas.sonido?.agrega?.({ pos: c.pos, tipo: b.tipo, radio: b.radio, vol: b.vol, movil: true });
    else if (!c.uso && c.bucle) { c.bucle.quita(); c.bucle = null; }
  }

  // ── Qué hay cerca ────────────────────────────────────────────────────────────────────────────
  let cerca = [], antes = [], espera = 0, sillasCerca = 0;
  const junta = ref => deConjunto(ref, cerca);
  function busca() {
    const cam = mundo.camara.position, yo = mundo.jugador.pos;
    [cerca, antes] = [antes, cerca]; cerca.length = 0;
    if (!mundo.jugador.libre) {
      objetos?.cercanos(yo, ALCANCE, junta);
      const cx = Math.floor(yo.x / CELDA), cz = Math.floor(yo.z / CELDA);
      for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const l = fijas.get(`${cx + i},${cz + j}`); if (l) for (const c of l) if (Math.abs(c.pos.x - yo.x) < ALCANCE && Math.abs(c.pos.z - yo.z) < ALCANCE && c.pos.y - yo.y > (c.nombre === 'ventilador' ? 1.7 : -1.2) && c.pos.y - yo.y < (c.nombre === 'ventilador' ? 4.2 : 2.2)) cerca.push(c); }
    }
    // La lista general sólo lleva lo de junto: se saca lo de antes y se mete lo de ahora
    let n = 0, nuevos = false; for (let i = 0; i < general.length; i++) { const it = general[i]; if (it.uso || it.silla || it.deCajon) continue; general[n++] = it; nuevos ||= esAsiento(it); } general.length = n;
    if (nuevos) recogeAsientos();
    for (const c of cerca) {
      if (!c.tocada && c.obra.nivel) c.uso = c.k = c.meta = c.obra.nivel(c);      // mientras nadie la toque, manda la hora
      if (!c.preparada) { c.preparada = true; for (const s of c.fila.suena || VACIO) capas.sonido?.prepara?.(s); for (const p of c.fila.piezas || VACIO) for (const v of objetos.indice[p.que]?.variantes || VACIO) if (v === 'A') conjuntoDe(`${p.que}.A`); }
      if (textoDe(c) && !(mundo.colisiones?.tapado(cam, c.pos, c.fila.tras || 0.5))) general.push(c.it);          // a través de un muro no se ofrece nada
    }
    if (cajones) cajones.busca(cam); else if (!bajan && mundo.reloj.t > 5 && !mundo.jugador.libre && hayCajonesCerca(yo)) pideCajones();
    sillasCerca = 0;
    if (!mundo.jugador.libre) { const cx = Math.floor(yo.x / CELDA), cz = Math.floor(yo.z / CELDA); for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const l = rejilla.get(`${cx + i},${cz + j}`); if (l) for (const s of l) if (!s.ficha?.ocupado && Math.abs(s.pos.x - yo.x) < 2 && Math.abs(s.pos.z - yo.z) < 2 && Math.abs(s.pos.y - yo.y) < 2) { general.push(s.it); sillasCerca++; } } }
    // Lo que alguien dejó abierto o fuera de su lugar: se esconde al alejarse y regresa igual
    for (const c of puestas) {
      const lejos = c.pos.distanceToSquared(cam) > SE_VE * SE_VE || Math.abs(c.pos.y - cam.y) > 5; if (lejos === c.lejos) continue;
      c.lejos = lejos; c.obra.asoma?.(c, !lejos && !!c.uso); if (lejos) { c.d.seVeia = c.grupo.visible; c.grupo.visible = false; } else { c.grupo.visible = c.d.seVeia ?? !!c.uso; if (c.obra.sigue?.(c) && !vivas.includes(c)) vivas.push(c); }
    }
    for (const c of cerca) if (c.uso && c.tocada && c.obra.sigue && !vivas.includes(c) && c.obra.sigue(c)) vivas.push(c);
    mando.acomoda(cam); ventanas.acomoda(cam);
  }

  memoria.empieza();
  return {
    USOS, ASIENTOS, cosas, sillas, usadas, usa, sienta, soplos, pideCajones,
    get cajones() { return cajones; },
    /** Lo usable a tu alrededor en este momento (para la ayuda, las pruebas y quien quiera señalarlo). */
    get cerca() { return cerca; },
    /** Todas las cosas de un uso que hay en el mundo, sin tener que ir (pruebas y conteos): recorre los edificios una vez. */
    cuenta() { const n = {}; for (const f of USOS) n[f.id] = 0; objetos?.todos?.(ref => { for (const q of recetaDe(ref.clave)) if (sirveAhi(q, ref)) n[q.f.id]++; }); for (const l of fijas.values()) for (const c of l) n[c.fila.id]++; for (const s of sillas) n['asiento:' + s.tipo] = (n['asiento:' + s.tipo] || 0) + 1; return n; },
    /** La cosa número `cual` de un uso, esté donde esté (para guiones y pruebas). */
    una(id, cual = 0) {
      let c = null, n = 0; for (const l of fijas.values()) for (const x of l) if (x.fila.id === id && n++ === cual) c = x;
      if (!c) { n = 0; const l = []; objetos?.todos?.(ref => { if (c) return; if (!recetaDe(ref.clave).some(q => q.f.id === id && sirveAhi(q, ref))) return; l.length = 0; deConjunto(ref, l); for (const x of l) if (x.fila.id === id && n++ === cual) c = x; }); }
      return c;
    },
    get moviendose() { return vivas.length + (cajones?.moviendose || 0); }, servicio,
    busca,
    actualiza(dt, t) {
      if (tDicho > 0 && (tDicho -= dt) <= 0) dicho.classList.remove('ve');
      if ((espera -= dt) <= 0) { espera = 0.25; busca(); }
      if (cambio) { cambio = false; mando.acomoda(mundo.camara.position); ventanas.acomoda(mundo.camara.position); }
      for (let i = vivas.length - 1; i >= 0; i--) {
        const c = vivas[i], o = c.obra;
        if (c.dira > 0 && (c.dira -= dt) <= 0) U.dice(c.fila.dice);
        if (c.t0 > 0) { c.t0 -= dt; continue; }
        if (c.k !== c.meta) { const p = dt / (c.fila.dura || 0.65); c.k = c.meta > c.k ? Math.min(c.meta, c.k + p) : Math.max(c.meta, c.k - p); }
        o.cuadro?.(c, c.k * c.k * (3 - 2 * c.k), dt, t);
        if (c.k === c.meta && !(c.dira > 0) && !o.sigue?.(c)) { o.fin?.(c); vivas[i] = vivas[vivas.length - 1]; vivas.length--; }
      }
      cajones?.actualiza(dt, t); servicio.actualiza(dt);
      mando.pulsa(); ventanas.pulsa();
      if (soplos.vivos || soplos.malla.visible) soplos.actualiza(dt, mundo.renderer.domElement.height, 0.35 + 0.65 * (1 - (mundo.amb.noche ?? 0))); else soplos.t += dt;
    },
    desmonta() {
      quitada = true; memoria.desmonta(); cajones?.desmonta(); servicio.desmonta(); mando.limpia(); ventanas.limpia(); recortes.limpia(); for (const c of cosas.values()) { c.bucle?.quita(); c.d.suelto?.pon(); if (c.ref) c.ref.usos = null; }
      for (let i = general.length - 1; i >= 0; i--) if (general[i].uso || general[i].silla || general[i].deCajon) general.splice(i, 1);
      for (const s of sillas) if (s.antes) general.push(s.antes);
      for (const l of glb.values()) l.then(x => x.forEach(p => p.geo.dispose())); for (const g of cajitas.values()) g.dispose(); negro?.dispose(); soplos.mat.dispose(); lente?.remove(); dicho?.remove();
    },
  };
}
