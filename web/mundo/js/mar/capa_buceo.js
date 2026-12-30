// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de buceo: las tres estaciones con su equipo, lo que se siente al llevarlo puesto (visor, respiración, burbujas, lámpara, propulsor)
// y el paso inundado que va de un mar al otro. Aquí se junta todo; las piezas están aparte:
//   fondo_traza.js     por dónde va, dónde hay roca y dónde hay aire (pura matemática)      buzo.js            cómo se mueve uno
//   fondo_obrero.js    esculpe cada pedazo en otro hilo, sin detener la imagen               fondo_material.js  cómo se ve
// Sólo existe lo de junto: unos pedazos de 48 m adelante y atrás. Lejos de las bocas no hay nada en la escena y esto cuesta casi cero.
// Adentro se apaga lo de arriba (selva, edificios, mar): no se ve desde ahí y así todo el equipo es para la roca.
// Nada se enseña sin que la gráfica ya lo haya dibujado una vez en un blanco de 4 pixeles (calienta()): se hace al acercarse a una estación.
//   ?buceo=1  empieza con el equipo puesto     Prueba: node herramientas/pruebas/buceo.cjs
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { altura } from '../nucleo/datos.js';
import { modelo as cargaGLB } from '../nucleo/carga.js';
import { campo, fijaAltura, deBoca, BOCAS, CAMARAS, GRUTA, TRAMOS, RUTA, N, LADO, K0, K1, PUERTA, indiceDe, fija, suave, azarDe } from './fondo_traza.js';
import { prepara, pide, despide } from './fondo_obrero.js';
import { U, ESTELA, materiales, materialCosa } from './fondo_material.js';
import { Buzo } from './buzo.js';

const _RLR = 'Ricardo López Reyero', RUTA_OBJ = new URL('../../modelos/objetos/', import.meta.url).href;
// malla: lado del cuadrito de roca (m) · dens: cuánto se le siembra · ve: pedazos hacia cada lado · peces: parte de cada banco
const AJUSTE = { alta: { h: 0.5, dens: 1, ve: 2, peces: 1 }, media: { h: 0.6, dens: 0.8, ve: 2, peces: 0.7 }, baja: { h: 0.8, dens: 0.4, ve: 1, peces: 0.45 } };
// Las estaciones: dónde está la tarima y hacia dónde mira su frente (grados). `sube` = cuánto se levanta sobre el piso.
const ESTACIONES = [
  { id: 'sur', e: -172, n: -1398, mira: 188, var: 'A' },
  { id: 'norte', e: -122, n: 1766, mira: 330, var: 'A' },
  { id: 'medio', e: 43.6, n: -517.6, mira: 262, var: 'B', h: 1.27, abajo: true },
];
// Qué muebles lleva cada tarima, en su propio plano (x a la derecha, y al frente)
const MUEBLES = [['buceo_equipos', -2.05, -1.02], ['buceo_trajes', 0.02, -1.05], ['buceo_repisas', 2.05, -1.05], ['buceo_propulsores', 2.0, 0.55]];

export async function monta(mundo) {
  const { jugador, camara: cam, amb, renderer } = mundo, cal = AJUSTE[mundo.calidad.nombre] || AJUSTE.alta, grupo = mundo.escena, baja = mundo.calidad.nombre === 'baja';
  fijaAltura(altura);
  const tu = mundo.capas.terreno?.terreno?.u, sub = mundo.capas.mar?.submarino, mar = mundo.capas.mar?.mar, pozos = tu?.uPozos.value;
  if (tu) { U.tRoca.value = tu.tPena.value; U.tRocaN.value = tu.nPena.value; U.tArena.value = tu.tArena.value; }
  const M = materiales(baja), buzo = new Buzo(mundo); jugador.medio = buzo; jugador.suelos.push((x, z, y) => buzo.suelo(x, z, y));
  const v = new THREE.Vector3(), col = new THREE.Color(), col2 = new THREE.Color();

  // ── Las tres estaciones ──
  const enTarima = (s, x, y, z = 0.16) => { const a = THREE.MathUtils.degToRad(s.mira), se = Math.sin(a), c = Math.cos(a); return new THREE.Vector3(s.e + x * c + y * se, s.h + z, -(s.n - x * se + y * c)); };
  const conjuntos = [], secas = [];
  for (const s of ESTACIONES) {
    if (s.h === undefined) { let h = -9; for (const x of [-3.2, 0, 3.2]) for (const y of [-1.5, 0, 1.5]) { const a = THREE.MathUtils.degToRad(s.mira), e = s.e + x * Math.cos(a) + y * Math.sin(a), n = s.n - x * Math.sin(a) + y * Math.cos(a); h = Math.max(h, altura(e, n)); } s.h = h - 0.03; }
    s.pos = enTarima(s, 0, 0.3, 0.16); s.piezas = [{ id: 'buceo_piso', var: s.var, pos: enTarima(s, 0, 0, 0), rumbo: s.mira }, ...MUEBLES.map(([id, x, y]) => ({ id, var: 'A', pos: enTarima(s, x, y), rumbo: s.mira }))];
    if (!s.abajo) { conjuntos.push(...s.piezas); secas.push(s); }
    // la tarima se pisa y los muebles no se atraviesan
    const G = (dx, dy, dz, x, y, z) => { const g = new THREE.BoxGeometry(dx, dy, dz); g.translate(x, z + dy / 2, -y); return g; };
    const m = new THREE.Matrix4().makeRotationY(-THREE.MathUtils.degToRad(s.mira)).setPosition(s.e, s.h, -s.n), cajas = [G(6.4, 0.16, 3.0, 0, 0, 0), G(1.9, 1.3, 0.46, -2.05, -1.02, 0.16), G(1.9, 1.9, 0.4, 0.02, -1.05, 0.16), G(1.6, 1.24, 0.4, 2.05, -1.05, 0.16), G(1.2, 0.8, 0.66, 2.0, 0.55, 0.16)];
    if (s.var === 'A') for (const x of [-3.05, 3.05]) for (const y of [-1.32, 1.32]) cajas.push(G(0.09, 2.5, 0.09, x, y, 0.12));
    mundo.colisiones.agregaModelo(cajas, [m], 'buceo');
  }
  const puestas = mundo.capas.objetos?.agrega(conjuntos) || [];

  // Lo de la gruta se arma aquí, con luz de adentro: todo lo del mismo material, en una sola malla
  const Q = new THREE.Quaternion(), UNO = new THREE.Vector3(1, 1, 1), EJE = new THREE.Vector3(0, 1, 0);
  const planas = g => { const s = new THREE.BufferGeometry(); for (const [a, n] of [['position', 3], ['normal', 3], ['color', 3]]) { const o = g.getAttribute(a); if (!o) { if (a === 'color') s.setAttribute(a, new THREE.BufferAttribute(new Float32Array(g.getAttribute('position').count * 3).fill(1), 3)); continue; } const d = new Float32Array(o.count * n); for (let i = 0; i < o.count; i++) { d[i * n] = o.getX(i); d[i * n + 1] = o.getY(i); d[i * n + 2] = o.getZ(i); } s.setAttribute(a, new THREE.BufferAttribute(d, n)); } s.setIndex(g.index); return s; };
  async function arma(piezas, enMano) {
    const por = new Map(), g = new THREE.Group();
    for (const p of piezas) {
      const gltf = await cargaGLB(`${RUTA_OBJ}${p.id}.${p.var}.glb`), m = new THREE.Matrix4().compose(p.pos, Q.setFromAxisAngle(EJE, -THREE.MathUtils.degToRad(p.rumbo || 0)), UNO); gltf.scene.updateMatrixWorld(true);
      gltf.scene.traverse(o => { if (!o.isMesh) return; const q = planas(o.geometry); q.applyMatrix4(new THREE.Matrix4().multiplyMatrices(m, o.matrixWorld)); const n = o.material.name; if (!por.has(n)) por.set(n, []); por.get(n).push(q); });
    }
    for (const [n, l] of por) { const a = new THREE.Mesh(l.length > 1 ? mergeGeometries(l.map(q => q.toNonIndexed()), false) : l[0], materialCosa(n, undefined, enMano)); a.name = 'buceo:' + n; g.add(a); }
    return g;
  }
  let enGruta = null, pidio = false; const medio = ESTACIONES[2];
  function traeEstacion() { if (pidio) return; pidio = true; arma(medio.piezas, false).then(async g => { await mundo.estrena(g); enGruta = g; g.visible = false; grupo.add(g); }).catch(err => { pidio = false; console.error('[buceo] estación', err); }); }

  // ── Las manos y el propulsor ──
  let manos = null, pidioManos = false; const giro = new THREE.Quaternion(), giroMeta = new THREE.Quaternion(), eul = new THREE.Euler(0, 0, 0, 'YXZ'); let alto = 0, ladeo = 0, rumboAntes = 0, tiembla = 0;
  function traeManos() { if (pidioManos) return; pidioManos = true; arma([{ id: 'buceo_mano', var: 'A', pos: new THREE.Vector3(), rumbo: 0 }], true).then(async g => { await mundo.estrena(g); g.visible = false; g.traverse(o => { o.frustumCulled = false; }); grupo.add(g); manos = g; }).catch(err => { pidioManos = false; console.error('[buceo] manos', err); }); }

  // ── Equipo: ponerse, tomar, dejar ──
  let lampara = true; const suena = (que, pos, o) => mundo.capas.sonido?.toca?.(que, pos, o);
  function equipa(si) { if (buzo.equipo === si) return; buzo.equipo = si; if (si) lampara = true; else { buzo.propulsor = false; } respira.t = 0; pinta(); suena(si ? 'buceo_broche' : 'buceo_suelta', cam.position, { vol: 0.6 }); }
  function toma(si) { if (si) { equipa(true); traeManos(); } buzo.propulsor = si; pinta(); suena(si ? 'buceo_prende' : 'buceo_broche', cam.position, { vol: 0.6 }); }
  for (const s of ESTACIONES) for (const x of [-2.05, 0.02]) mundo.interacciones.push({ pos: enTarima(s, x, -0.8, 0.95), radio: 1.7, texto: () => buzo.equipo ? 'Dejar el equipo' : 'Ponerse el equipo', accion: () => { ultima = s; equipa(!buzo.equipo); } });
  for (const s of ESTACIONES) mundo.interacciones.push({ pos: enTarima(s, 2.0, 0.55, 0.75), radio: 1.7, texto: () => buzo.propulsor ? 'Dejar el propulsor' : 'Tomar el propulsor', accion: () => { ultima = s; toma(!buzo.propulsor); } });
  let ultima = ESTACIONES[0];

  // Visor, profundidad y botones
  const ui = document.getElementById('ui'), conUI = ui && mundo.q.get('ui') !== '0' && !mundo.q.has('captura'), tactil = matchMedia('(pointer: coarse)').matches;
  let visor = null, dato = null, bLuz = null, bSale = null, bSube = null, telon = null, tDato = 0, dijo = '';
  if (conUI) {
    const h = (t, c, x = '') => { const e = document.createElement(t); e.className = c; e.innerHTML = x; ui.append(e); return e; };
    visor = h('div', 'visor'); dato = h('div', 'hondura oculto'); const caja = h('div', 'buceo oculto'); telon = h('div', 'telon');
    const b = (t, f) => { const e = document.createElement('button'); e.innerHTML = t; e.onclick = q => { q.stopPropagation(); f(); e.blur(); }; caja.append(e); return e; };
    bLuz = b(`Lámpara${tactil ? '' : ' <kbd>L</kbd>'}`, prendeLuz); bSube = b('Subir', () => {}); bSale = b('Volver a la orilla', vuelve); visor.caja = caja; bSube.classList.toggle('oculto', !tactil);
    const pulsa = si => e => { e.preventDefault(); e.stopPropagation(); jugador.teclas[si ? 'add' : 'delete']('Space'); }; bSube.addEventListener('touchstart', pulsa(true), { passive: false }); bSube.addEventListener('touchend', pulsa(false), { passive: false }); bSube.addEventListener('touchcancel', pulsa(false), { passive: false });
  }
  function prendeLuz() { if (!buzo.equipo) return; lampara = !lampara; suena('buceo_broche', cam.position, { vol: 0.3 }); pinta(); }
  function pinta() { if (!visor) return; visor.caja.classList.toggle('oculto', !buzo.equipo && !dentro); bLuz.classList.toggle('oculto', !buzo.equipo); bLuz.classList.toggle('on', lampara); bSale.classList.toggle('oculto', !dentro); }
  window.addEventListener('keydown', e => { if (e.code === 'KeyL' && !e.repeat && e.target.tagName !== 'INPUT' && e.target.tagName !== 'TEXTAREA' && e.target.tagName !== 'SELECT') prendeLuz(); });
  /** Salida segura: la imagen se va a negro un momento y uno queda de pie en la última estación donde tomó equipo. */
  function vuelve() {
    const s = ultima, ir = () => { const p = enTarima(s, -0.6, 0.6, 0.2); buzo.rescate = null; Object.assign(jugador, { nadando: false, buceo: false, caraDentro: false, nado: 0, _sale: null, velY: 0, libre: false }); jugador.ojos = 1.68; jugador.vel.set(0, 0); jugador.pos.copy(p); jugador.rumbo = THREE.MathUtils.degToRad(s.mira); jugador.incl = -0.05; buzo.enPaso = false; buzo.bien.hay = false; jugador._camara(); };
    if (!telon) return ir(); telon.classList.add('ve'); setTimeout(() => { ir(); setTimeout(() => telon.classList.remove('ve'), 450); }, 550);
  }

  // ── Los pedazos del paso ──
  const vivos = new Map(), pedidos = new Set(); let centro = null, tVentana = 0;
  const FORMA_PEZ = (() => {                                   // un pez de 26 triángulos: cuerpo de gota, cola y dos aletas
    const p = [], n = [], ix = [], E = [[-0.42, 0.012, 0.045], [-0.24, 0.045, 0.085], [0.0, 0.075, 0.15], [0.24, 0.07, 0.13], [0.42, 0.035, 0.06], [0.5, 0.006, 0.01]];
    for (const [z, a, b] of E) for (const [u, w] of [[0, 1], [1, 0.15], [0, -1], [-1, 0.15]]) { p.push(a * u, b * w, z); const l = Math.hypot(u / a, w / b) || 1; n.push(u / a / l, w / b / l, 0); }
    for (let e = 0; e < E.length - 1; e++) for (let q = 0; q < 4; q++) { const a = e * 4 + q, b = e * 4 + (q + 1) % 4; ix.push(a, b, a + 4, b, b + 4, a + 4); }
    const tri = (...q) => { const i = p.length / 3; for (const t of q) { p.push(...t); n.push(1, 0, 0); } ix.push(i, i + 1, i + 2); };
    tri([0, 0.0, -0.36], [0, 0.17, -0.62], [0, 0.0, -0.50]); tri([0, 0.0, -0.36], [0, 0.0, -0.50], [0, -0.17, -0.62]); tri([0, 0.12, 0.12], [0, 0.23, -0.10], [0, 0.10, -0.18]); tri([0, -0.12, 0.05], [0, -0.20, -0.12], [0, -0.09, -0.18]);
    return { p: new THREE.Float32BufferAttribute(p, 3), n: new THREE.Float32BufferAttribute(n, 3), ix };
  })();
  const BANCOS = { plata: { n: 46, talla: [0.20, 0.34], col: [0.62, 0.74, 0.80] }, ciego: { n: 11, talla: [0.16, 0.30], col: [0.92, 0.74, 0.68] }, faro: { n: 9, talla: [0.13, 0.24], col: [0.08, 0.10, 0.12] } };
  function banco(peces, k) {
    let t = 0; for (const b of peces) t += Math.max(3, Math.round(BANCOS[b.que].n * cal.peces)); if (!t) return null;
    const g = new THREE.InstancedBufferGeometry(), a = new Float32Array(t * 4), c = new Float32Array(t * 4), d = new Float32Array(t * 4); let i = 0;
    for (const b of peces) { const f = BANCOS[b.que], r = azarDe(90000 + k * 131 + Math.round(b.x * 7)), m = Math.max(3, Math.round(f.n * cal.peces)); for (let q = 0; q < m; q++, i++) { a.set([r(), r(), r() < 0.86 ? b.s > 0.5 ? 1 : 0 : r(), r()], i * 4); c.set([b.x, b.y, b.z, b.r], i * 4); const s = 0.85 + r() * 0.3; d.set([f.col[0] * s, f.col[1] * s, f.col[2] * s, f.talla[0] + (f.talla[1] - f.talla[0]) * r()], i * 4); } }
    g.setAttribute('position', FORMA_PEZ.p); g.setAttribute('normal', FORMA_PEZ.n); g.setIndex(FORMA_PEZ.ix); g.setAttribute('aSem', new THREE.InstancedBufferAttribute(a, 4)); g.setAttribute('aCentro', new THREE.InstancedBufferAttribute(c, 4)); g.setAttribute('aColor', new THREE.InstancedBufferAttribute(d, 4)); g.instanceCount = t;
    const s = new THREE.Box3(); for (const b of peces) s.expandByPoint(v.set(b.x, b.y, b.z)); g.boundingSphere = s.getBoundingSphere(new THREE.Sphere()); g.boundingSphere.radius += 9; const m = new THREE.Mesh(g, M.pez); m.name = 'peces'; return m;
  }
  function malla(d, mat, nombre) {
    if (!d) return null; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(d.pos, 3)); for (const [a, x] of [['aN', d.n8], ['aLuz', d.l8], ['aTipo', d.t8], ['aTinte', d.c8]]) g.setAttribute(a, new THREE.BufferAttribute(x, 4, true));
    g.setIndex(new THREE.BufferAttribute(d.ix, 1)); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.name = 'fondo:' + nombre; m.matrixAutoUpdate = false; return m;
  }
  const laminas = []; {                                         // todas con el mismo material: el color de cada una va en sus vértices
    const pon = (x, z, r, y, tono, cielo) => {
      const g = new THREE.CircleGeometry(r, 40), m = g.getAttribute('position').count, de = q => new THREE.BufferAttribute(new Float32Array(m * 3).map((_, i) => q[i % 3]), 3); g.rotateX(-Math.PI / 2); g.deleteAttribute('uv'); g.deleteAttribute('normal'); g.setAttribute('aTono', de(tono)); g.setAttribute('aCielo', de(cielo));
      const o = new THREE.Mesh(g, M.lamina); o.position.set(x, y, z); o.renderOrder = 3; o.name = 'agua quieta'; o.k = [Math.floor((z - r) / LADO), Math.floor((z + r) / LADO)]; laminas.push(o);
    };
    pon(GRUTA.x, GRUTA.z, GRUTA.r + 1.5, 0, [0.02, 0.42, 0.46], [0.62, 0.40, 0.20]); for (const c of CAMARAS) pon(c.x, c.z, c.r, c.nivel, c.x === 121 ? [0.10, 0.055, 0.045] : [0.03, 0.34, 0.42], c.x === 121 ? [0.34, 0.095, 0.030] : [0.44, 0.40, 0.30]);
  }

  // ── Calentar ── Preparar un programa (estrena) no basta: hay gráficas que terminan de armarlo la primera vez que se dibuja, y eso detenía la
  // imagen. Aquí cada material se dibuja una vez, uno cada tantos cuadros, en un blanco de 4 pixeles igual por dentro al del cuadro de verdad.
  const olla = new THREE.Scene(), porHervir = []; olla.fog = mundo.raiz.fog; let caliente = null, chico = null, turno = 0, hirvio = null;
  function calienta() {
    return caliente ||= (async () => {
      prepara(altura); const R = await pide('ruidos'), T3 = (d, f) => { const t = new THREE.Data3DTexture(d, 64, 64, 64); t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.minFilter = t.magFilter = f; t.unpackAlignment = 4; t.needsUpdate = true; return t; };
      U.tRuido.value = T3(R.suelto, THREE.LinearFilter); U.tOnda.value = T3(R.onda, THREE.LinearFilter); U.tGrieta.value = T3(R.grieta, THREE.NearestFilter);
      for (const t of [U.tRuido.value, U.tOnda.value, U.tGrieta.value]) { renderer.initTexture(t); await new Promise(q => setTimeout(q, 30)); }
      const uno = { pos: new Float32Array(9), n8: new Int8Array(12), l8: new Uint8Array(12), t8: new Uint8Array(12), c8: new Uint8Array(12), ix: new Uint16Array([0, 1, 2]) }, c = new THREE.BufferGeometry(); for (const a of ['position', 'normal', 'color']) c.setAttribute(a, new THREE.BufferAttribute(new Float32Array(9), 3)); c.setIndex([0, 1, 2]);
      const L = [malla(uno, M.roca, 'roca'), laminas[0], malla(uno, M.cristal, 'cristal'), malla(uno, M.haz, 'haz'), banco([{ que: 'plata', x: 0, y: 0, z: 0, r: 1, s: 1 }], 0), new THREE.Mesh(c, materialCosa('laton')), boveda]; for (const o of L) { o.frustumCulled = false; o.visible = true; olla.add(o); }
      await mundo.estrena(olla); if (muerta) return; porHervir.push(...L); await new Promise(q => { hirvio = q; });
      for (const l of laminas) { l.visible = false; l.frustumCulled = true; grupo.add(l); } boveda.visible = false; grupo.add(boveda);      // los demás se quedan en la olla: mientras alguien los tenga, su programa no se tira
      conLaminas = true;
    })().catch(err => { caliente = null; console.error('[buceo] calentar', err); throw err; });
  }
  /** Un material por turno; se llama antes de dibujar el cuadro. */
  function hierve() {
    if (!porHervir.length || ++turno % 5) return; const o = porHervir.shift(), V = mundo.revelado; if (V && !chico) { const fondo = new THREE.DepthTexture(4, 4, THREE.FloatType); fondo.minFilter = fondo.magFilter = THREE.NearestFilter; chico = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: true, depthTexture: fondo, samples: V.luz.samples, generateMipmaps: false }); }
    for (const q of olla.children) q.visible = q === o; const antes = renderer.getRenderTarget(); renderer.setRenderTarget(chico); renderer.render(olla, cam); renderer.setRenderTarget(antes);
    if (!porHervir.length) { chico?.depthTexture.dispose(); chico?.dispose(); chico = null; hirvio(); }
  }
  let conLaminas = false;
  /** Pide, uno por uno, los pedazos que hacen falta alrededor de k, y suelta los que quedaron atrás. */
  function ventana(k) {
    if (k === null) { if (centro === null) return; centro = null; for (const [q, g] of vivos) tira(q, g); if (conLaminas) for (const l of laminas) l.visible = false; return; }
    centro = k; calienta().catch(() => {});
    for (const [q, g] of vivos) if (Math.abs(q - k) > cal.ve + 1) tira(q, g);
    if (pedidos.size) return;                                    // de uno en uno, primero el de aquí
    for (let d = 0; d <= cal.ve; d++) for (const s of d ? [adelante, -adelante] : [0]) { const q = k + d * s; if (q < K0 || q > K1 || vivos.has(q)) continue; return trae(q); }
  }
  let adelante = -1;                                             // −1 hacia el norte, +1 hacia el sur: lo de enfrente se arma primero
  async function trae(q) {
    pedidos.add(q); let r; try { r = (await Promise.all([pide(q, { h: cal.h, dens: cal.dens }), calienta()]))[0]; } catch { pedidos.delete(q); return; } if (muerta) return;
    const g = new THREE.Group(); g.name = 'fondo ' + q; g.tris = r.tris; g.add(...[malla(r.roca, M.roca, 'roca'), malla(r.cristal, M.cristal, 'cristal'), malla(r.haz, M.haz, 'haz'), banco(r.peces, q)].filter(Boolean)); g.children.forEach(m => { if (m.material === M.haz) m.renderOrder = 5; });
    await mundo.estrena(g); pedidos.delete(q); if (muerta || centro === null || Math.abs(q - centro) > cal.ve + 1) return suelta(g); vivos.set(q, g); grupo.add(g); tVentana = 0;
  }
  const suelta = g => { for (const m of g.children) m.geometry.dispose(); };
  function tira(q, g) { vivos.delete(q); g.removeFromParent(); suelta(g); }
  const KB = BOCAS.map(b => [Math.floor((b.z - b.r - 1) / LADO), Math.floor((b.z + b.r + 1) / LADO)]), KGRUTA = [Math.floor(520 / LADO), Math.floor(552 / LADO)];
  const listos = ks => vivos.has(ks[0]) && vivos.has(ks[1]);

  // Adentro, al fondo de todo hay una bóveda del color del agua: si algo falta por armarse se ve lejanía, no el cielo
  const boveda = new THREE.Mesh(new THREE.SphereGeometry(300, 12, 8), new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, uniforms: { uCol: { value: new THREE.Color() } }, vertexShader: 'void main(){ gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: `uniform vec3 uCol; void main(){ gl_FragColor = vec4(uCol, 1.0);
    #include <colorspace_fragment>
    }` })); boveda.frustumCulled = false; boveda.renderOrder = -0.45; boveda.visible = false;

  // ── Adentro se apaga lo de arriba ── (las luces no: si cambia cuántas hay, three rehace los programas de todo lo que se ilumina)
  const QUEDAN = new Set(['mar', 'luces', 'sonido', 'yo', 'usos', 'buceo', 'charla', 'cuevas']), apagadas = []; let hondo = false, nivelApaga = 0, nubes = null;
  /** 0 todo · 1 a más de seis metros de hondo junto a una boca, o ya entre la piedra con la boca a la vista: quedan el fondo, el mar y el arrecife (la
   *  superficie, vista desde abajo, no deja ver nada de lo que hay en tierra) · 2 sólo el paso. */
  function apaga(n) {
    if (n === nivelApaga) return; const si = n > 0; if (si && nivelApaga) apaga(0); nivelApaga = n; hondo = n === 2;
    if (si) { apagadas.length = 0; for (const q of mundo.montador.vivas.values()) if (q.grupo.visible && !QUEDAN.has(q.nombre) && !(n === 1 && (q.nombre === 'terreno' || q.nombre === 'arrecife'))) { q.grupo.visible = false; apagadas.push(q.grupo); } renderer.shadowMap.autoUpdate = false; nubes = amb.nubes || nubes; if (nubes) { nubes.cima.visible = false; amb.nubes = null; } }      // desde aquí no hay cielo que ver: que la gráfica no siga calculando nubes
    else { for (const g of apagadas) g.visible = true; apagadas.length = 0; if (nubes) { amb.nubes = nubes; nubes = null; amb.nubes.fija(amb); } renderer.shadowMap.autoUpdate = true; mundo.sombras?.marca(); if (mar?.malla) mar.malla.visible = true; const c = mundo.montador.vivas.get('cuevas'); if (c) c.grupo.visible = true; }
  }

  // ── Respiración: entra el aire, sale en burbujas ──
  const respira = { t: 0, fase: 0 }, estela = { x: 0, y: 0, z: 0, k: 0 }; let dentro = false, muerta = false, luz = 0, afuera = 1, zumba = null, anterior = null, puerta = false;
  const zumbido = { pos: new THREE.Vector3(), tipo: 'propulsor', radio: 18, vol: 0.5, movil: true, bajoRoca: true, activa: () => jugador.sumergido && buzo.empuje > 0.04 ? 0.3 + 0.7 * buzo.empuje : 0 };
  const gotas = [[34, 1, 528], [44, 3, 516], [58, 10, 527]].map(p => ({ pos: new THREE.Vector3(...p), tipo: 'gotas', radio: 26, vol: 0.55, bajoRoca: true, activa: () => dentro }));

  const api = {
    buzo, estaciones: ESTACIONES, vivos, fuentes: [zumbido, ...gotas], despejes: secas.map(s => ({ e: s.e, n: s.n, r: 5 })),
    /** ¿Está uno bajo la piedra? */
    get dentro() { return dentro; },
    get lampara() { return lampara && buzo.equipo; },
    equipa, toma, prendeLuz, vuelve,
    /** De aquí en adelante (y abajo) el piso y las paredes los pone esta capa, no la de al lado. */
    manda: (x, y, z) => z > 500 && z < 560 && (y < 12 || x >= PUERTA) && buzo.es(x, y + 0.9, z),
    desmonta() { muerta = true; apaga(0); if (zumba) zumba = null; jugador.medio = null; jugador.nadando && (jugador.buceo = false); if (pozos) for (const p of pozos) p.z = 0; mundo.capas.cuevas?.nicho?.(false); mundo.capas.objetos?.quita?.(puestas); despide(); ventana(null); visor?.caja.remove(); visor?.remove(); dato?.remove(); telon?.remove(); if (amb.revelado) amb.revelado.encierro = 0; },

    actualiza(dt, t) {
      buzo.contiene();
      const p = cam.position, x = p.x, y = p.y, z = p.z, d = deBoca(x, z), antes = dentro, libre = jugador.libre;
      dentro = !libre && buzo.enPaso; const enRoca = dentro || (libre && buzo.es(x, y, z) && d > 3);

      // Qué pedazos hacen falta: cerca de una boca bajo el agua, adentro, o llegando por la escalera de arriba
      tVentana -= dt; if (tVentana <= 0) {
        tVentana = 0.25; let k = null;
        if (enRoca) k = Math.floor(z / LADO); else if (d < 95 && y < 2.5) k = z > 0 ? KB[0][d < 20 && z < BOCAS[0].z ? 0 : 1] : KB[1][d < 20 && z > BOCAS[1].z ? 1 : 0];
        else if (z > 495 && z < 580 && x > 4 && x < 75 && y > 15 && y < 32 && mundo.capas.cuevas?.dentro === 'lago') k = KGRUTA[1];
        if (k !== null && centro !== null && k !== centro) adelante = Math.sign(k - centro) || adelante;
        if (!caliente && (buzo.equipo || y < 8 && d < 260 || mundo.capas.cuevas?.dentro === 'lago' || secas.some(s => Math.hypot(x - s.pos.x, z - s.pos.z) < 60))) calienta().catch(() => {});
        ventana(k === null ? null : fija(k, K0, K1)); if (k !== null && Math.abs(k - KGRUTA[1]) <= cal.ve + 1) traeEstacion();
      }
      for (let i = 0; i < 2; i++) if (pozos) { const b = BOCAS[i], si = listos(KB[i]) && y < 3; pozos[i].set(b.x, b.z, si ? b.r + 0.9 : 0); for (const q of KB[i]) { const g = vivos.get(q); if (g) g.visible = listos(KB[i]) || enRoca; } }
      const abre = listos(KGRUTA); if (abre !== puerta) { puerta = abre; mundo.capas.cuevas?.nicho?.(abre); }
      hierve(); if (enGruta) enGruta.visible = enRoca && z > 470 && z < 600;
      for (const l of laminas) l.visible = conLaminas && (vivos.has(l.k[0]) || vivos.has(l.k[1])) && Math.abs(l.position.z - z) < 70 && l.position.distanceTo(p) < 90;

      // Apagar lo de arriba a unos metros de la boca, cuando ya no se alcanza a ver afuera
      apaga(!enRoca ? d < 110 && y < (nivelApaga ? -4.5 : -6) ? 1 : 0 : d > (nivelApaga === 2 ? 16 : 19) ? 2 : y > -6 && nivelApaga === 0 ? 0 : 1);
      if (hondo) { if (mar?.malla) mar.malla.visible = false; if (sub) sub.sabana.visible = false; const c = mundo.montador.vivas.get('cuevas'); if (c) c.grupo.visible = z > 505 && z < 562 && y > 8; }
      if (dentro !== antes) { pinta(); if (dentro) buzo.equipo || pinta(); }

      // Exposición, agua y lejanía
      const L = enRoca ? buzo.nivel : 0, i = fija(indiceDe(z), 0, N - 2), a = TRAMOS[RUTA.TR[i]], rev = mundo.revelado ? amb.revelado : null, exp = (renderer.toneMappingExposure || 1) * (rev ? rev.exposicion / 1.25 : 1);
      const meta = enRoca ? 1 - suave(26, 4, d) : 0; afuera += (1 - meta - afuera) * Math.min(1, dt * (enRoca || d < 25 ? 1.6 : 8)); const aqui = 1 - afuera; U.uAfuera.value = afuera; U.uF.value = (rev ? 1 : 0.6) / exp; U.uAlto.value = renderer.domElement.height;
      if (sub?.niebla && (aqui > 0.002 || enRoca)) {
        const seco = enRoca && y > (L < 1e8 ? L : 0) && L < 1e8, f = sub.niebla;
        col.setRGB(a.agua[0], a.agua[1], a.agua[2]).multiplyScalar(seco ? 0.22 : 0.85); col2.lerp(col, Math.min(1, dt * 1.4)); if (!antes && !anterior) col2.copy(col);
        if (y < 0) { sub.niebla.color.copy(sub.colorAgua); } f.color.lerp(col.copy(col2).multiplyScalar(rev ? 1 / exp : 1), aqui); f.density = THREE.MathUtils.lerp(y < 0 ? sub.densAgua || 0.025 : sub.aire.dens, seco ? 0.006 : a.turbia, aqui);
        sub.dentro = y < 0 || aqui > 0.02;                          // para que al salir el agua devuelva la niebla del aire
        if (hondo) {
          sub.cupula.visible = false; sub.velo.visible = false; boveda.visible = true; boveda.position.copy(p); boveda.material.uniforms.uCol.value.copy(f.color);
          const bajo = jugador.sumergido || libre; sub.particulas.visible = sub.burbujas.visible = bajo; if (rev) rev.agua = 0;
          sub.uPart.uCol.value.setRGB(0.55, 0.75, 0.78).multiplyScalar((0.10 + 0.5 * luz) / exp);
        } else { boveda.visible = false; if (sub.velo.visible) sub.uVelo.uRayos.value *= afuera; sub.uPart.uCol.value.multiplyScalar(0.25 + 0.75 * afuera); }
        anterior = a;
      } else { boveda.visible = false; anterior = null; }
      if (rev && aqui > 0.01) rev.encierro = Math.max(rev.encierro || 0, aqui); else if (rev && !mundo.capas.cuevas) rev.encierro = 0;

      // Claridad mínima del tramo, y la lámpara
      const q = RUTA.TR[Math.min(N - 1, i + 8)], b = TRAMOS[q]; U.uBase.value.r += ((a.luz[0] + b.luz[0]) * 0.5 - U.uBase.value.r) * Math.min(1, dt); U.uBase.value.g += ((a.luz[1] + b.luz[1]) * 0.5 - U.uBase.value.g) * Math.min(1, dt); U.uBase.value.b += ((a.luz[2] + b.luz[2]) * 0.5 - U.uBase.value.b) * Math.min(1, dt);
      luz += ((buzo.equipo && lampara ? 1 : 0) - luz) * Math.min(1, dt * 7); U.uLamp.value = luz * 2.6 * (0.05 + 0.95 * aqui) + (enRoca ? 0.10 : 0);
      cam.getWorldDirection(v); U.uLampDir.value.lerp(v, 1 - Math.exp(-dt * 9)).normalize(); U.uLampPos.value.set(x + v.x * 0.3 + v.z * -0.22, y + 0.10, z + v.z * 0.3 + v.x * 0.22);
      U.uNivelC.value = enRoca && L < 1e8 ? L : 1e4;

      // Lo que se despierta a su paso
      const E = U.uEstela.value; for (let k = 0; k < ESTELA; k++) E[k].w *= Math.exp(-dt * 0.30);
      if (enRoca && Math.hypot(x - estela.x, y - estela.y, z - estela.z) > 3.2) { estela.x = x; estela.y = y; estela.z = z; estela.k = (estela.k + 1) % ESTELA; E[estela.k].set(x, y - 0.4, z, 1); }

      // Respirar
      const abajo = jugador.sumergido && !libre;
      if (buzo.equipo && sub) {
        sub._soplo.prox = t + 9; if (abajo) {
          respira.t -= dt; const prisa = 1 + 0.35 * Math.min(1, buzo.rapidez / 9);
          if (respira.t <= 0) { respira.fase ^= 1; if (respira.fase) { respira.t = 2.0 / prisa; suena('buceo_inhala', p, { vol: 0.42, tono: 0.96 + 0.08 * Math.sin(t * 3.1) }); } else { respira.t = 2.9 / prisa; suena('buceo_exhala', p, { vol: 0.5, tono: 0.95 + 0.1 * Math.sin(t * 2.3) }); sub.uBurb.uSoplo.value.set(x + v.x * 0.3 + v.z * 0.24, y - 0.12, z + v.z * 0.3 - v.x * 0.24, t); } }
        }
      }
      zumbido.pos.copy(p); zumbido.pos.y -= 0.4;

      // Manos y propulsor: siguen a la mirada con un poco de retraso y se ladean en las vueltas
      if (buzo.propulsor && !manos) traeManos();
      if (manos) {
        const ve = buzo.propulsor && !libre && !(mundo.capas.yo?.sentado), nada = jugador.nadando ? 1 : 0; manos.visible = ve;
        if (ve) {
          let g = jugador.rumbo - rumboAntes; g = Math.atan2(Math.sin(g), Math.cos(g)); rumboAntes = jugador.rumbo; ladeo += (fija(-g / Math.max(dt, 0.004) * 0.16, -0.38, 0.38) - ladeo) * Math.min(1, dt * 4); alto += ((nada ? -0.43 : -0.90) - alto) * Math.min(1, dt * 3); tiembla = buzo.empuje * 0.0022;
          eul.set(jugador.incl * (nada ? 1 : 0.35), -jugador.rumbo, ladeo); giroMeta.setFromEuler(eul); giro.slerp(giroMeta, 1 - Math.exp(-dt * 11)); manos.quaternion.copy(giro);
          manos.position.set(Math.sin(t * 97) * tiembla, alto + Math.sin(t * 1.1) * 0.010 + Math.cos(t * 83) * tiembla, -0.74 - 0.05 * buzo.empuje).applyQuaternion(giro); manos.position.x += jugador.pos.x; manos.position.y += jugador.pos.y + jugador.ojos; manos.position.z += jugador.pos.z;
        }
      }

      // Visor y hondura
      if (visor) {
        const ve = buzo.equipo && abajo; if (visor.ve !== ve) { visor.ve = ve; visor.classList.toggle('ve', ve); dato.classList.toggle('oculto', !ve); }
        tDato -= dt; if (ve && tDato <= 0) { tDato = 0.3; const s = `${Math.max(0, (L < 1e8 ? L : 0) - y).toFixed(1).replace('.', ',')} m`; if (s !== dijo) dato.textContent = dijo = s; }
      }
    },
  };
  if (mundo.q.get('buceo') === '1') { buzo.equipo = true; toma(true); }
  return api;
}
export { _RLR };
