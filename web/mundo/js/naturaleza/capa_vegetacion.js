// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de vegetación: el PAISAJISMO de la isla. Las especies viven en flora.js; aquí se decide dónde va cada una,
// como lo haría un paisajista de resort:
//   · calles con su hilera de palmas, árboles de flor como acento y arriates con ritmo (macizo, respiro de césped, macizo);
//   · cada edificio con su jardín (buganvilias en las esquinas, setos de hibisco, plumerias, cocoteros que enmarcan la vista);
//   · huertos de frutales junto al restaurante, las villas y las casas del personal, y los frutales de los que se arranca y se come (huerta.js);
//   · la selva por estratos (dosel, medio, sotobosque), con ceibas e higueras gigantes, claros y orquídeas en los troncos;
//   · rincones para sentarse a platicar (bancas, sillones, hamacas, cojines, pérgolas con buganvilia) y su linterna.
// Dibujo: todo va por el «enjambre» (enjambre.js), tres llamadas para la isla entera: por eso una especie más no cuesta más.
// El sotobosque se recicla alrededor del caminante («tapiz» y «matorral»). Los troncos estorban el paso; lo demás se atraviesa.
//   ?vivero=1  planta una fila con todas las especies junto al punto de llegada (para revisarlas de cerca)
import { DESPEJES as DESPEJES_CASAS, CASAS } from '../edificios/capa_casas.js';
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { D, altura } from '../nucleo/datos.js';
import { pixeles } from '../nucleo/red.js';
import { tabla } from '../nucleo/carga.js';
import { especies, cargaFlora, uViento } from './flora.js';
import { Enjambre, NORMAL, CHICA, TAPIZ } from './enjambre.js';
import { sorteo } from '../nucleo/sorteo.js';
import { acomoda } from './huerta.js';
import { TIPOS as FRUTAS_DE } from './frutales.js';
import { material } from '../materiales/materiales.js';

const CELDA = 32;
const lerp = (a, b, t) => a + (b - a) * t;


// Azar por celda (para el tapiz y la composición): mismo resultado cada vez
function h2(i, j, s = 0) { let x = Math.imul(i, 374761393) ^ Math.imul(j, 668265263) ^ Math.imul(s + 1, 1274126177); x = Math.imul(x ^ (x >>> 13), 1274126177); x ^= x >>> 16; return (x >>> 0) / 4294967296; }
function ruido(e, n, esc, s = 0) { const x = e / esc, y = n / esc, i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy); return lerp(lerp(h2(i, j, s), h2(i + 1, j, s), u), lerp(h2(i, j + 1, s), h2(i + 1, j + 1, s), u), v); }

/** Mobiliario hecho con código: junta primitivas por material y entrega una malla por material. */
class Obra {
  constructor() { this.porMat = new Map(); this.m = new THREE.Matrix4(); this.pila = []; this._l = new THREE.Matrix4(); this._q = new THREE.Quaternion(); this._e = new THREE.Euler(); }
  /** Marco de un sitio: posición de mapa, altura y hacia dónde mira (grados); el frente del mueble es −Z. */
  marco(e, n, h, mira = 0) { this.m.compose(new THREE.Vector3(e, h, -n), this._q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), -mira * Math.PI / 180), new THREE.Vector3(1, 1, 1)); this.mira = mira; return this; }
  con(x, z, giro, f) { const g = this.m.clone(), mi = this.mira; this.m.multiply(this._l.compose(new THREE.Vector3(x, 0, z), this._q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), -giro * Math.PI / 180), new THREE.Vector3(1, 1, 1))); this.mira = mi + giro; f(); this.m = g; this.mira = mi; }
  pon(mat, geo, x, y, z, rx = 0, ry = 0, rz = 0, uv = 1) {
    const u = geo.getAttribute('uv'); if (uv !== 1) for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * uv, u.getY(i) * uv);
    geo.applyMatrix4(this._l.compose(new THREE.Vector3(x, y, z), this._q.setFromEuler(this._e.set(rx, ry, rz, 'YXZ')), new THREE.Vector3(1, 1, 1))).applyMatrix4(this.m);
    if (!this.porMat.has(mat)) this.porMat.set(mat, []);
    this.porMat.get(mat).push(geo);
    return geo;
  }
  caja(mat, x, y, z, sx, sy, sz, ry = 0, rx = 0, rz = 0) { return this.pon(mat, new THREE.BoxGeometry(sx, sy, sz), x, y, z, rx, ry, rz, Math.max(sx, sy, sz)); }
  cil(mat, x, y, z, r1, r2, h, seg = 12, rx = 0, ry = 0, rz = 0) { return this.pon(mat, new THREE.CylinderGeometry(r1, r2, h, seg), x, y, z, rx, ry, rz, Math.max(2 * r2, h)); }
  punto(x, y, z) { return new THREE.Vector3(x, y, z).applyMatrix4(this.m); }
  mallas(grupo) {
    for (const [mat, geos] of this.porMat) {
      const g = mergeGeometries(geos, false); geos.forEach(x => x.dispose());
      const malla = new THREE.Mesh(g, material(mat));
      malla.castShadow = /^(teca|deck|piedra_muro|lino|tela_blanca)$/.test(mat); malla.receiveShadow = true; malla.name = 'rincones:' + mat;
      grupo.add(malla);
    }
  }
}


/** Charcos de luz cálida en el piso (linternas, fogatas): una sola malla aditiva. items = [Vector3, radio, fuerza]… */
function charcosDeLuz(items) {
  const n = items.length / 3, P = new Float32Array(n * 12), U = new Float32Array(n * 12), I = [];
  for (let i = 0; i < n; i++) {
    const p = items[i * 3], r = items[i * 3 + 1], f = items[i * 3 + 2];
    [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([a, b], k) => { P.set([p.x + a * r, p.y, p.z + b * r], i * 12 + k * 3); U.set([a, b, f], i * 12 + k * 3); });
    I.push(i * 4, i * 4 + 2, i * 4 + 1, i * 4, i * 4 + 3, i * 4 + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('dato', new THREE.BufferAttribute(U, 3)); g.setIndex(I);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, uniforms: { uF: { value: 0 }, uT: { value: 0 } },
    vertexShader: 'attribute vec3 dato; varying vec3 vD; void main(){ vD = dato; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform float uF, uT; varying vec3 vD; void main(){ float a = pow(max(0.0, 1.0 - length(vD.xy)), 2.2); float fuego = step(1.5, vD.z); float k = mix(uF, 0.12 + 0.88 * uF, fuego) * (1.0 + fuego * 0.12 * sin(uT * 8.0) * sin(uT * 5.1 + 1.3)); gl_FragColor = vec4(vec3(1.0, 0.52, 0.2) * a * k * min(vD.z, 1.4) * 0.5, 1.0); }',
  }));
  m.frustumCulled = false; m.renderOrder = 3; m.name = 'charcos_de_luz';
  return m;
}

export async function monta(mundo) {
  const [mk, sv, indice, escaneo] = await Promise.all([
    pixeles('./datos/mascaras.png'), pixeles('./datos/selva.png'),
    tabla('./modelos/indice.json').catch(() => ({})),
    cargaFlora(mundo.calidad),                           // hojas, flores y cortezas escaneadas
  ]);
  const { media } = D.meta, lado = 2 * media, cal = mundo.calidad, dens = cal.veg ?? 1;
  const px = (im, e, n, canal) => {
    const x = Math.min(im.w - 1, Math.max(0, Math.round((e + media) / lado * (im.w - 1))));
    const y = Math.min(im.h - 1, Math.max(0, Math.round((media - n) / lado * (im.h - 1))));
    return im.d[(y * im.w + x) * 4 + canal] / 255;
  };
  const arena = (e, n) => px(mk, e, n, 0), roca = (e, n) => px(mk, e, n, 1), jardin = (e, n) => px(mk, e, n, 2), selva = (e, n) => px(sv, e, n, 0);
  const pend = (e, n) => Math.hypot(altura(e + 3, n) - altura(e - 3, n), altura(e, n + 3) - altura(e, n - 3)) / 6;
  /** Giro (rad) que apunta el +x de una planta hacia la dirección de mapa (de, dn). */
  const giroHacia = (de, dn) => Math.atan2(dn, de);

  // ── Dónde NO se siembra: edificios, calles y despejes (rincones, bocas de cueva, muebles de playa…) ──
  const VARIANTES = ['villa', 'villa_b', 'villa_c'];
  const cajaDe = p => (indice[p.tipo === 'villa' ? VARIANTES[p.variante || 0] : p.tipo] || {}).caja || [-10, -10, 0, 10, 10, 0];
  const huellas = D.piezas.map(p => {
    const c = cajaDe(p), a = p.mira * Math.PI / 180;
    return { p, e: p.e, n: p.n, s: Math.sin(a), c: Math.cos(a), x0: c[0], x1: c[3], y0: c[1], y1: c[4], r: Math.hypot(Math.max(-c[0], c[3]), Math.max(-c[1], c[4])) + 6 };
  });
  const enHuellas = (lista, e, n, m) => {
    for (const h of lista) {
      const dx = e - h.e, dn = n - h.n;
      if (dx * dx + dn * dn > h.r * h.r) continue;
      const x = dx * h.c - dn * h.s, y = dx * h.s + dn * h.c;
      if (x > h.x0 - m && x < h.x1 + m && y > h.y0 - m && y < h.y1 + m) return true;
    }
    return false;
  };
  const enEdificio = (e, n, m = 2.2) => enHuellas(huellas, e, n, m);
  /** Punto del marco de una pieza (x derecha, y frente, en metros) → [e, n] del mapa. */
  const local = (p, x, y) => { const a = p.mira * Math.PI / 180, s = Math.sin(a), c = Math.cos(a); return [p.e + x * c + y * s, p.n - x * s + y * c]; };

  const rutas = mundo.capas.caminos?.rutas || [];
  const calles = new Map(), CC = 8;
  for (const r of rutas) for (const [e, n] of r.pts) {
    const k = Math.floor(e / CC) * 4096 + Math.floor(n / CC);
    let l = calles.get(k); if (!l) calles.set(k, l = []);
    l.push(e, n, r.ancho / 2);
  }
  /** Distancia a la orilla de la calle más cercana (negativa = dentro); 99 si no hay calle cerca. */
  const distCalle = (e, n) => {
    const i = Math.floor(e / CC), j = Math.floor(n / CC); let m = 99;
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
      const l = calles.get((i + a) * 4096 + (j + b)); if (!l) continue;
      for (let q = 0; q < l.length; q += 3) { const d = Math.hypot(e - l[q], n - l[q + 1]) - l[q + 2]; if (d < m) m = d; }
    }
    return m;
  };
  const enCalle = (e, n, m = 1.4) => distCalle(e, n) < m;

  const despejes = new Map(), CD = 24;
  function despeja(e, n, r, duro = false) {
    for (let i = Math.floor((e - r) / CD); i <= Math.floor((e + r) / CD); i++) for (let j = Math.floor((n - r) / CD); j <= Math.floor((n + r) / CD); j++) {
      const k = i * 4096 + j; let l = despejes.get(k); if (!l) despejes.set(k, l = []);
      l.push(e, n, r, duro ? 1 : 0);
    }
  }
  /** 0 = libre, 1 = despeje blando (sólo pasto y flores bajas), 2 = duro (piso: nada). */
  function despejado(e, n, extra = 0) {
    const l = despejes.get(Math.floor(e / CD) * 4096 + Math.floor(n / CD)); if (!l) return 0;
    let m = 0;
    for (let q = 0; q < l.length; q += 4) { const r = l[q + 2] + extra; if ((e - l[q]) ** 2 + (n - l[q + 1]) ** 2 < r * r) m = Math.max(m, 1 + l[q + 3]); }
    return m;
  }

  // Lo que otras capas piden dejar libre
  const bocas = (mundo.capas.cuevas?.bocas || []).map(b => ({ e: b.e, n: b.n, r: b.r || 4 }));
  const senderos = (mundo.capas.cuevas?.senderos || []).map(s => (s.pts || s).map(p => Array.isArray(p) ? p : [p.e, p.n]));
  for (const b of bocas) despeja(b.e, b.n, b.r + 0.5);
  for (const s of senderos) for (let i = 0; i < s.length - 1; i++) { const [a, b] = [s[i], s[i + 1]], l = Math.hypot(b[0] - a[0], b[1] - a[1]); for (let d = 0; d <= l; d += 1.2) despeja(lerp(a[0], b[0], d / l), lerp(a[1], b[1], d / l), 1.25); }
  for (const c of mundo.capas.rocas?.piedras || []) despeja(c.e, c.n, c.r * 0.85, true);
  for (const c of mundo.capas.playa?.despejes || []) despeja(c.e, c.n, c.r);
  for (const c of mundo.capas.arte?.despejes || []) despeja(c.e, c.n, c.r);
  for (const c of DESPEJES_CASAS) despeja(c.e, c.n, c.r, !!c.duro);
  for (const c of D.actividades) if (!c.en) despeja(c.e, c.n, c.claro || 3.2);      // donde la gente juega no nace nada (data/mundo.json)

  // ── Almacén de plantas ──────────────────────────────────────────────────────────────────
  const F = especies(escaneo), V = F.lista, FIJAS = V.filter(sp => sp.nombre !== '_');
  const PX = [], PY = [], PZ = [], PG = [], PS = [], PT = [], PV = [];
  const ocupado = new Map(), CO = 6;
  const libre = (e, n, r) => {
    const i = Math.floor(e / CO), j = Math.floor(n / CO);
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const l = ocupado.get((i + a) * 4096 + (j + b)); if (!l) continue; for (let q = 0; q < l.length; q += 3) { const d = r + l[q + 2]; if ((e - l[q]) ** 2 + (n - l[q + 1]) ** 2 < d * d) return false; } }
    return true;
  };
  const ocupa = (e, n, r) => { const k = Math.floor(e / CO) * 4096 + Math.floor(n / CO); let l = ocupado.get(k); if (!l) ocupado.set(k, l = []); l.push(e, n, r); };
  const r = sorteo(20260);                                // antes de cada grupo se llama r.en(lugar): ver nucleo/sorteo.js
  const flores = [], frutales = [], claros = [];
  const verdeAzar = () => { const k = 0.84 + r() * 0.3; return [k * (0.93 + r() * 0.14), k, k * (0.86 + r() * 0.2)]; };
  const RADIO_OCUPA = { arbol: 1.5, mata: 0.55, chica: 0 };
  const FLORIDAS = /^(hibisco|buganvilia|heliconia|ave|jengibre|vinca|gazania|orquidea|bromelia|plumeria|flamboyan|jacaranda|primavera|rosaMorada|lluviaOro|adelfa|ixora|copaOro|floripondio|baston|costus|lirio|rinonina)/, FRUTALES = /^(mango|naranjo|limonero|guayabo|aguacate|papaya|platanera|cocotero|datilera|yaca|cacao|cafeto|pina|uvaMar)/;
  let total = 0;
  const VIV = mundo.q.has('vivero') ? (mundo.q.get('vivero').includes(',') ? mundo.q.get('vivero').split(',').map(Number) : [118, -1030]) : null;
  /**
   * Siembra una planta. opciones: s (escala), giro, tinte, v (variante), h (altura forzada), libre (radio que exige vacío;
   * false = no revisa), fijo (no revisa despejes).
   */
  function pon(nombre, e, n, o = {}) {
    const ids = F.cat[nombre]; if (!ids) return -1;
    const h = o.h ?? altura(e, n);
    if (h < 0.9 && o.h === undefined) return -1;
    if (VIV && e > VIV[0] - 8 && e < VIV[0] + 116 && n < VIV[1] + 12 && n > VIV[1] - 100) return -1;
    const id = ids[o.v !== undefined ? o.v % ids.length : Math.floor(r() * ids.length)], sp = V[id], s = o.s ?? 1;
    const ro = o.libre === false ? 0 : (o.libre ?? RADIO_OCUPA[sp.clase] * (sp.clase === 'arbol' ? Math.max(1, sp.copa * 0.3) : 1));
    if (ro > 0 && !libre(e, n, ro)) return -1;
    if (!o.fijo && sp.clase !== 'chica' && despejado(e, n)) return -1;
    if (sp.clase !== 'chica') ocupa(e, n, o.ocupa ?? ro);
    PX.push(e); PY.push(h - (sp.clase === 'arbol' ? 0.05 : 0)); PZ.push(-n); PG.push(o.giro ?? r() * 6.283); PS.push(s); PT.push(o.tinte || verdeAzar()); PV.push(id);
    if (FLORIDAS.test(nombre) && flores.length < 9000 && (sp.clase !== 'chica' || r() < 0.3)) flores.push(new THREE.Vector3(e, h + sp.alto * s * (sp.clase === 'arbol' ? 0.8 : 0.7), -n));
    if (FRUTALES.test(nombre) && frutales.length < 4000 && (!/^cocotero/.test(nombre) || r() < 0.15)) frutales.push(new THREE.Vector3(e, h + sp.alto * s * 0.75, -n));
    total++;
    return PX.length - 1;
  }
  const buenSuelo = (e, n, { arenaMax = 0.35, margen = 2.2, calle = 1.2 } = {}) => altura(e, n) > 1.4 && arena(e, n) <= arenaMax && roca(e, n) < 0.5 && !enEdificio(e, n, margen) && !enCalle(e, n, calle);
  const BLANCO = [1, 1, 1];

  // ── Quién crece dónde ───────────────────────────────────────────────────────────────────
  // Cada lista es un ambiente de la isla; quien aparece más veces, abunda más. En el monte las plantas viven en familia: `delGrupo` escoge por
  // manchas del terreno (unos metros de lo mismo, luego otra cosa) y no planta por planta. Para que algo crezca en otro lado: cámbialo de lista.
  const MONTE = {
    dosel: ['ramon', 'caoba', 'ramon', 'laurel', 'chicozapote', 'paloMulato', 'laurel', 'guarumo', 'caoba', 'chicozapote'],      // copas altas de la selva
    ladera: ['paloMulato', 'laurel', 'paloMulato', 'chicozapote', 'rosaMorada', 'laurel'],                                   // arriba, junto al cráter: más chaparros
    enFlor: ['primavera', 'jacaranda', 'flamboyan', 'rosaMorada'],
    palmas: ['cocotero', 'coquito', 'cocotero', 'palmaAbanico', 'cocoteroJoven', 'palmaAbanico'],
    fruta: ['mango', 'cacao', 'aguacate', 'guayabo', 'papaya', 'yaca', 'cacao', 'naranjo'],
    medio: ['platanera', 'palmita', 'helechoArbor', 'heliconia', 'cafeto', 'costilla', 'platanera', 'jengibre', 'baston', 'filodendro', 'areca', 'helechoArbor', 'costus', 'palmita'],
    arboleda: ['plumeria', 'palmaReal', 'palmaAbanico', 'areca', 'lluviaOro', 'coquito', 'guayabo', 'viajero', 'almendro', 'naranjo'],     // jardines del hotel, a la sombra
    parque: ['flamboyan', 'parota', 'jacaranda', 'rosaMorada', 'lluviaOro', 'primavera', 'mango', 'parota'],                    // solos, en medio del césped
    macizos: ['croton', 'adelfa0', 'heliconia', 'cordilina', 'ixora', 'platanera', 'floripondio', 'hibisco', 'copaOro', 'areca', 'cica', 'palmita', 'jengibre', 'ave', 'adelfa1', 'costilla', 'baston', 'filodendro', 'papiro'],
    seco: ['agave', 'nopal', 'agave', 'pastoAlto', 'biznaga', 'organo', 'pastoAlto', 'nopal', 'lirio'],                            // llano de sol y viento
    playa: ['rinonina', 'uvaMar', 'rinonina', 'lirio', 'uvaMar', 'rinonina', 'pandano', 'agave'],                                // lo que aguanta sal
  };
  const DOSEL = new Set([...MONTE.dosel, 'parota']), COLORES = { hibisco: 4, buganvilia: 4 };
  const delGrupo = (lista, e, n, esc, semilla) => { const x = lista[(ruido(e, n, esc, semilla) * lista.length * 1.9 + r() * 1.7 | 0) % lista.length]; return COLORES[x] ? x + (r() * COLORES[x] | 0) : x; };
  const FLOR_BAJA = ['vinca0', 'gazania', 'vinca1', 'vinca2'], florBaja = k => FLOR_BAJA[((k % 4) + 4) % 4];

  /** Macizo de flor: un ejemplar al centro, un anillo de arbustos en flor y una orla de flores bajas. */
  function macizo(e, n, radio = 2.2, estilo = 0) {
    if (!buenSuelo(e, n, { margen: 1.2, calle: 0.8 }) || despejado(e, n) || !libre(e, n, 1.2)) return false;
    r.en('macizo', e, n);
    const centro = ['ave', 'heliconia', 'cica', 'croton', 'cordilina', 'baston', 'papiro'][estilo % 7], anillo = ['hibisco' + (estilo % 4), 'ixora', 'croton', 'buganvilia' + (estilo % 4), 'costus', 'copaOro'][(estilo >> 1) % 6], orla = florBaja(estilo);
    for (let i = 0; i < (centro === 'cica' ? 1 : 3); i++) { const a = i * 2.094 + r(); pon(centro, e + Math.cos(a) * 0.45, n + Math.sin(a) * 0.45, { s: 0.9 + r() * 0.3, libre: false, tinte: BLANCO }); }
    const k = Math.round(radio * 2.6);
    for (let i = 0; i < k; i++) { const a = i / k * 6.283 + r() * 0.3, d = radio * 0.58; const pe = e + Math.cos(a) * d, pn = n + Math.sin(a) * d; if (!enCalle(pe, pn, 0.5) && !enEdificio(pe, pn, 0.8)) pon(anillo, pe, pn, { s: 0.7 + r() * 0.25, libre: false, tinte: BLANCO }); }
    const q = Math.round(radio * 6);
    for (let i = 0; i < q; i++) { const a = i / q * 6.283 + r() * 0.3, d = radio * (0.92 + r() * 0.12); const pe = e + Math.cos(a) * d, pn = n + Math.sin(a) * d; if (!enCalle(pe, pn, 0.35) && !enEdificio(pe, pn, 0.6)) pon(i % 3 ? orla : 'helecho', pe, pn, { s: 0.8 + r() * 0.4, tinte: BLANCO }); }
    ocupa(e, n, radio);
    return true;
  }

  // ── 0) Rincones para platicar: se eligen primero para que el jardín se acomode a su alrededor ──────────
  const obra = new Obra(), asientos = [], linternas = [], rincones = [], plataformas = [], charcos = [];
  let grupoAsiento = 0;
  const asiento = (x, y, z, giro, tipo = 'banco') => { asientos.push({ pos: obra.punto(x, y, z), rumbo: ((obra.mira + giro) % 360 + 360) % 360, grupo: grupoAsiento, tipo }); };
  const linterna = (x, y, z) => {
    obra.cil('negro', x, y + 0.015, z, 0.075, 0.085, 0.03, 8); obra.caja('luz_farol', x, y + 0.17, z, 0.13, 0.26, 0.13);
    for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) obra.caja('negro', x + a * 0.07, y + 0.17, z + b * 0.07, 0.014, 0.28, 0.014);
    obra.cil('negro', x, y + 0.335, z, 0.02, 0.11, 0.06, 4, 0, Math.PI / 4);
    linternas.push(obra.punto(x, y + 0.2, z)); charcos.push(obra.punto(x, 0.085, z), y > 0.2 ? 2.4 : 1.7, 1);
  };
  const mesita = (x, z, alto = 0.36, piedra = false) => { if (piedra) obra.cil('piedra_volcanica', x, alto / 2, z, 0.36, 0.4, alto, 9); else { obra.cil('teca', x, alto, z, 0.34, 0.34, 0.04, 18); obra.cil('negro', x, alto / 2, z, 0.03, 0.2, alto, 8); } };
  const sillon = (x, z, giro, cojin = 'tela_turquesa') => obra.con(x, z, giro, () => {
    obra.caja('teca', 0, 0.13, 0, 0.84, 0.07, 0.8);
    for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) obra.caja('teca', a * 0.38, 0.05, b * 0.36, 0.06, 0.1, 0.06);
    for (const a of [-1, 1]) obra.caja('teca', a * 0.39, 0.34, 0.02, 0.06, 0.36, 0.78);
    for (let q = -2; q <= 2; q++) obra.caja('teca', q * 0.17, 0.46, 0.385, 0.09, 0.5, 0.03, 0, -0.14);
    obra.caja('tela_blanca', 0, 0.26, -0.03, 0.70, 0.17, 0.70); obra.caja('tela_blanca', 0, 0.53, 0.27, 0.68, 0.38, 0.15, 0, -0.2);
    obra.caja(cojin, 0.15, 0.46, 0.13, 0.34, 0.30, 0.1, 0.3, -0.3);
    asiento(0, 0.37, -0.06, 0, 'sillon');
  });
  const sofa = (x, z, giro, cojin = 'tela_coral') => obra.con(x, z, giro, () => {
    obra.caja('teca', 0, 0.22, 0, 1.76, 0.07, 0.84);
    for (const a of [-1, 1]) for (const b of [-1, 1]) obra.caja('teca', a * 0.83, 0.09, b * 0.37, 0.07, 0.19, 0.07);
    for (const a of [-1, 1]) { obra.caja('teca', a * 0.86, 0.4, 0, 0.08, 0.34, 0.84); obra.caja('tela_blanca', a * 0.42, 0.36, -0.03, 0.8, 0.18, 0.72); obra.caja('tela_blanca', a * 0.42, 0.62, 0.28, 0.78, 0.38, 0.15, 0, -0.2); asiento(a * 0.42, 0.47, -0.06, 0, 'sofa'); }
    for (let q = -4; q <= 4; q++) obra.caja('teca', q * 0.19, 0.52, 0.4, 0.11, 0.5, 0.03, 0, -0.14);
    obra.caja('teca', 0, 0.78, 0.435, 1.76, 0.05, 0.05);
    obra.caja(cojin, -0.62, 0.56, 0.14, 0.34, 0.3, 0.1, -0.3, -0.3); obra.caja('tela_arena', 0.6, 0.56, 0.14, 0.34, 0.3, 0.1, 0.25, -0.3);
  });
  /** Losa redonda a nivel (piedra o deck) sobre terreno desigual: se puede pisar. */
  const losa = (mat, radio, lados = 26) => { const g = obra.cil(mat, 0, -0.55, 0, radio, radio + 0.06, 1.2, lados); plataformas.push(g); };

  const TIPOS = {
    sillones(o) {                                    // dos o tres sillones bajos alrededor de una mesita
      losa('caliza', 2.5);
      sillon(-0.95, 0.75, -28); sillon(0.95, 0.75, 28, 'tela_coral'); if (o.k % 2) sillon(0, -1.35, 180, 'tela_arena');
      mesita(0, -0.1); linterna(0, 0.38, -0.1); linterna(-2.05, 0.05, -0.6);
    },
    banca(o) {                                       // banca curva de piedra con cojines, mesa de roca y linterna
      losa('travertino', 2.7);
      for (let k = -3; k <= 3; k++) obra.con(Math.sin(k * 0.245) * 1.95, Math.cos(k * 0.245) * 1.95, -k * 14.04, () => {
        obra.caja('piedra_muro', 0, 0.26, 0, 0.5, 0.42, 0.52); obra.caja('teca', 0, 0.49, 0, 0.5, 0.045, 0.54);
        if (k % 2 === 0) { obra.caja(['lino', 'tela_turquesa', 'tela_blanca', 'tela_coral'][(k + 4) / 2 % 4], 0, 0.55, 0, 0.46, 0.08, 0.46); asiento(0, 0.59, -0.04, 0, 'banco'); }
      });
      mesita(0, 0.25, 0.34, true); linterna(0, 0.39, 0.25);
    },
    cojines(o) {                                     // tarima redonda con cojines de piso: para un grupo
      losa('deck', 2.1, 22);
      const telas = ['tela_blanca', 'tela_arena', 'tela_turquesa', 'tela_coral', 'lino'];
      for (let k = 0; k < 5; k++) { const a = k * 72 + 36; obra.con(Math.sin(a * Math.PI / 180) * 1.3, -Math.cos(a * Math.PI / 180) * 1.3, a + 180, () => { obra.caja(telas[k], 0, 0.14, 0, 0.66, 0.17, 0.66); obra.cil(telas[(k + 2) % 5], 0, 0.27, 0.3, 0.1, 0.1, 0.6, 8, 0, 0, Math.PI / 2); asiento(0, 0.24, -0.04, 0, 'cojin'); }); }
      obra.cil('teca', 0, 0.09, 0, 0.34, 0.34, 0.05, 16); linterna(0, 0.115, 0);
    },
    hamaca(o) {                                      // hamaca entre dos palmas, con su mesita
      for (const a of [-1, 1]) { obra.cil('teca', a * 1.78, 0.85, 0, 0.045, 0.06, 1.9, 8, 0, 0, a * -0.1); obra.caja('lino', a * 1.6, 1.38, 0, 0.36, 0.015, 0.015, 0, 0, a * 0.75); }
      const pos = [], uv = [], idx = [], NU = 12, NV = 4;
      for (let i = 0; i <= NU; i++) for (let j = 0; j <= NV; j++) { const u = i / NU * 2 - 1, v = j / NV * 2 - 1, w = 0.44 * Math.pow(1 - u * u, 0.6) + 0.03; pos.push(u * 1.46, 0.52 + 0.72 * u * u - 0.16 * (1 - v * v) * (1 - u * u), v * w); uv.push(i / NU * 3, j / NV); }
      for (let i = 0; i < NU; i++) for (let j = 0; j < NV; j++) { const a = i * (NV + 1) + j; idx.push(a, a + 1, a + NV + 1, a + 1, a + NV + 2, a + NV + 1); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
      obra.pon('lino', g, 0, 0, 0);
      obra.caja('tela_blanca', -0.95, 0.72, 0, 0.4, 0.1, 0.3, 0, 0, -0.5);
      asiento(0, 0.42, 0, 90, 'hamaca');
      mesita(0.5, -1.0, 0.36, o.selva); linterna(0.5, o.selva ? 0.41 : 0.38, -1.0);
    },
    pergola(o) {                                     // pérgola de teca cubierta de buganvilia, con dos sofás: para un grupo
      obra.caja('deck', 0, 0.0, 0, 5.0, 0.12, 4.0); plataformas.push(obra.caja('deck', 0, -0.55, 0, 5.0, 1.0, 4.0));
      for (const a of [-1, 1]) { for (const b of [-1, 1]) obra.caja('teca', a * 2.1, 1.33, b * 1.6, 0.14, 2.55, 0.14); obra.caja('teca', 0, 2.63, a * 1.6, 4.7, 0.16, 0.1); }
      for (let k = 0; k < 9; k++) obra.caja('teca', -2.2 + k * 0.55, 2.76, 0, 0.07, 0.11, 3.7);
      sofa(0, 1.15, 0); sofa(0, -1.15, 180, 'tela_turquesa');
      obra.caja('teca', 0, 0.3, 0, 1.0, 0.05, 0.55); obra.caja('negro', 0, 0.17, 0, 0.7, 0.24, 0.3); linterna(0, 0.325, 0); linterna(-2.0, 0.06, -1.5); linterna(2.0, 0.06, 1.5);
    },
    troncos(o) {                                     // rueda de troncos en un claro de la selva
      for (let k = 0; k < 4; k++) { const a = k * 90 + 45; obra.con(Math.sin(a * Math.PI / 180) * 1.5, -Math.cos(a * Math.PI / 180) * 1.5, a + 180, () => { obra.cil('madera_oscura', 0, 0.2, 0, 0.21, 0.23, 1.25, 9, 0, 0, Math.PI / 2); obra.caja('lino', 0, 0.43, 0, 0.7, 0.05, 0.34); asiento(0, 0.45, -0.02, 0, 'banco'); }); }
      mesita(0, 0, 0.3, true); linterna(0, 0.35, 0);
    },
  };
  function rincon(tipo, e, n, mira, extra = {}) {
    if (rincones.length >= 40) return false;
    // nivel: lo más alto del terreno bajo el mueble
    let h = altura(e, n); for (let a = 0; a < 8; a++) h = Math.max(h, altura(e + Math.cos(a * 0.785) * 2.2, n + Math.sin(a * 0.785) * 2.2));
    const o = { tipo, e, n, h, mira, k: rincones.length, ...extra };
    obra.marco(e, n, h + (tipo === 'troncos' || tipo === 'hamaca' ? 0 : 0.05), mira);
    grupoAsiento = 'r' + o.k;
    TIPOS[tipo](o);
    rincones.push(o);
    const rad = tipo === 'pergola' ? 3.6 : tipo === 'hamaca' ? 2.2 : 2.9;
    despeja(e, n, rad, tipo !== 'troncos' && tipo !== 'hamaca'); if (tipo === 'troncos' || tipo === 'hamaca') despeja(e, n, 2.4);
    claros.push({ e, n, r: rad + 2 });
    return o;
  }
  const sitioLibre = (e, n, rad, { arenaMax = 0.15, pendMax = 0.14 } = {}) => {
    if (despejado(e, n, rad + 3) || pend(e, n) > pendMax) return false;
    for (let a = 0; a < 8; a++) { const pe = e + Math.cos(a * 0.785) * rad, pn = n + Math.sin(a * 0.785) * rad; if (altura(pe, pn) < 2 || arena(pe, pn) > arenaMax || roca(pe, pn) > 0.4 || enEdificio(pe, pn, 3) || enCalle(pe, pn, 1.5)) return false; }
    return true;
  };
  /** Hacia dónde queda el mar (cuesta abajo), en grados de mapa: los rincones miran a la vista. */
  const haciaElMar = (e, n) => { const gx = altura(e + 12, n) - altura(e - 12, n), gn = altura(e, n + 12) - altura(e, n - 12); return (Math.hypot(gx, gn) < 0.05 ? Math.atan2(e, n) : Math.atan2(-gx, -gn)) * 180 / Math.PI; };

  /** Matorral que abriga un rincón por detrás y a los lados; el frente (la vista) y el caminito quedan abiertos. */
  function abriga(o, rad) {
    r.en('abrigo', o.e, o.n);
    const ABRIGO = o.selva ? ['costilla', 'cafeto', 'heliconia', 'helechoArbor', 'filodendro', 'costus', 'baston', 'cafeto'] : ['hibisco' + o.k % 4, 'adelfa' + o.k % 2, 'heliconia', 'croton', 'ave', 'buganvilia' + (o.k + 1) % 4, 'ixora', 'costilla'];
    for (let a = 55; a <= 305; a += 13 + r() * 6) {
      const an = (o.mira + a) * Math.PI / 180, d = rad + r() * 1.3, pe = o.e + Math.sin(an) * d, pn = o.n + Math.cos(an) * d;
      if (despejado(pe, pn, 0.6) || !buenSuelo(pe, pn, { margen: 1, calle: 0.8 })) continue;
      pon(ABRIGO[(a | 0) % ABRIGO.length], pe, pn, { s: 0.85 + r() * 0.35, libre: false, fijo: true, tinte: BLANCO });
      if (r() < 0.5) pon(r() < 0.75 ? 'helecho' : 'anturio', pe + Math.sin(an) * -0.9, pn + Math.cos(an) * -0.9, { s: 0.8 + r() * 0.4, fijo: true });
    }
  }
  // a) Junto a los edificios principales: pérgolas con buganvilia (grupos)
  for (const [tipo, dist] of [['alberca', 34], ['restaurante', 62], ['spa', 30], ['horizonte', 52], ['lobby', 36]]) {
    const p = D.piezas.find(q => q.tipo === tipo); if (!p) continue;
    for (const ang of [90, 270, 120, 240, 60, 300, 180, 150, 210]) {
      const a = (p.mira + ang) * Math.PI / 180, e = p.e + Math.sin(a) * dist, n = p.n + Math.cos(a) * dist;
      if (!sitioLibre(e, n, 3.6, { pendMax: 0.1 })) continue;
      const o = rincon('pergola', e, n, haciaElMar(e, n) + 90);
      if (o) {
        const col = rincones.length % 2;
        pon('buganviliaTecho' + col, e, n, { h: o.h + 2.85, giro: giroHacia(Math.cos(-o.mira * Math.PI / 180), Math.sin(-o.mira * Math.PI / 180)), libre: false, fijo: true, tinte: BLANCO });
        for (const [x, z] of [[-2.35, -1.75], [2.35, 1.75]]) { const q = obra.punto(x, 0, z); pon('buganviliaTrepa' + col, q.x, -q.z, { s: 0.8, libre: false, fijo: true, tinte: BLANCO }); }
        for (const [x, z] of [[-3.7, 2.5], [3.7, -2.5]]) { const q = obra.punto(x, 0, z); macizo(q.x, -q.z, 1.5, o.k); }
        abriga(o, 4.4);
      }
      break;
    }
  }
  // b) A lo largo de las calles con luz: rincones de jardín cada ~260 m, retirados de la calle con un caminito de lajas
  const TIPOS_JARDIN = ['sillones', 'banca', 'cojines', 'hamaca', 'sillones', 'banca'];
  for (const [cual, ruta] of rutas.entries()) {
    let turno = cual;                                    // cada calle lleva su propia cuenta: cambiar una no mueve los rincones de las demás
    if (ruta.puente || /Camino norte|Llegada|Eje del lobby/.test(ruta.nombre)) continue;
    for (let i = 40 + (turno * 17) % 30; i < ruta.pts.length - 12; i += 104) {
      for (const paso of [0, 6, -6, 12, -12, 18]) {
        const j = i + paso; if (j < 6 || j > ruta.pts.length - 6) continue;
        const [e0, n0] = ruta.pts[j], [ea, na] = ruta.pts[j - 1], [eb, nb] = ruta.pts[j + 1], tl = Math.hypot(eb - ea, nb - na) || 1, nx = -(nb - na) / tl, nn = (eb - ea) / tl;
        const ladoR = turno % 2 ? 1 : -1, d = ruta.ancho / 2 + 7.5 + (turno % 3) * 1.5, e = e0 + nx * ladoR * d, n = n0 + nn * ladoR * d;
        const tipo = TIPOS_JARDIN[turno % TIPOS_JARDIN.length];
        if (rincones.length >= 31 || !sitioLibre(e, n, 3.0)) continue;
        const o = rincon(tipo, e, n, tipo === 'hamaca' ? haciaElMar(e, n) + 90 : haciaElMar(e, n));
        if (!o) break;
        // caminito de lajas desde la calle
        r.en('lajas', e, n);
        for (let q = ruta.ancho / 2 + 0.6; q < d - (tipo === 'hamaca' ? 1.2 : 2.6); q += 0.78) { const le = e0 + nx * ladoR * q + (r() - 0.5) * 0.16, ln = n0 + nn * ladoR * q + (r() - 0.5) * 0.16; obra.marco(le, ln, altura(le, ln), r() * 360); obra.cil('caliza', 0, 0.02, 0, 0.27 + r() * 0.06, 0.3, 0.07, 7); despeja(le, ln, 0.45, true); }
        abriga(o, tipo === 'hamaca' ? 3.4 : 3.5);
        turno++;
        break;
      }
    }
  }
  // c) Claros de la selva (algunos con asientos: hay que salirse del camino para hallarlos)
  {
    const rc = sorteo(4107);
    for (let k = 0, intentos = 0; k < 34 && intentos < 6000; intentos++) {
      rc.en(intentos);
      const e = (rc() * 2 - 1) * (media - 300), n = (rc() * 2 - 1) * (media - 300), h = altura(e, n);
      if (h < 6 || h > 240 || selva(e, n) < 0.45 || jardin(e, n) > 0.2 || pend(e, n) > 0.2 || enEdificio(e, n, 14) || enCalle(e, n, 9)) continue;
      if (claros.some(c => (c.e - e) ** 2 + (c.n - n) ** 2 < 130 * 130) || bocas.some(b => (b.e - e) ** 2 + (b.n - n) ** 2 < 60 * 60)) continue;
      const rad = 6 + rc() * 5, conAsiento = k % 3 === 0 && pend(e, n) < 0.13;
      if (conAsiento && rincones.length < 40) { const t = ['troncos', 'hamaca', 'troncos', 'cojines'][(k / 3 | 0) % 4]; rincon(t, e, n, haciaElMar(e, n) + (t === 'hamaca' ? 90 : 0), { selva: true }); claros[claros.length - 1].r = rad; }
      else claros.push({ e, n, r: rad });
      despeja(e, n, rad * 0.8);
      k++;
    }
  }
  // Las hamacas cuelgan «entre dos palmas»
  for (const o of rincones) if (o.tipo === 'hamaca') { obra.marco(o.e, o.n, o.h, o.mira); for (const a of [-1, 1]) { const q = obra.punto(a * 2.45, 0, 0.25 * a); pon(o.selva ? 'cocotero' : 'cocoteroJoven', q.x, -q.z, { v: 1, s: 1.0 + r() * 0.2, libre: false, fijo: true, giro: giroHacia(-a * Math.cos(o.mira * Math.PI / 180), a * Math.sin(o.mira * Math.PI / 180)) }); } }

  // ── 1) Calles: hilera de palmas, acentos de flor, arriates con ritmo y macizos en las esquinas ─────────
  const ESTILOS = [
    [/Paseo del hotel/, { hilera: 'palmaReal', cada: 12, acento: ['flamboyan', 'rosaMorada'], camas: ['hibisco', 'ave', 'tropical', 'buganvilia', 'ixora'] }],
    [/Calle de las alas/, { hilera: 'cocotero', cada: 13, acento: ['jacaranda', 'plumeria'], camas: ['tropical', 'croton', 'hibisco', 'cordilina'] }],
    [/Llegada|Eje del lobby/, { hilera: 'datilera', cada: 9, ambos: true, camas: ['formal'], lleno: 1 }],
    [/Andador/, { hilera: 'cocotero', cada: 12, acento: ['plumeria', 'almendro'], camas: ['tropical', 'ave', 'hibisco', 'adelfa'] }],
    [/spa/, { hilera: 'plumeria', cada: 10, camas: ['tropical', 'sombra', 'jengibre', 'zen'] }],
    [/marina/, { hilera: 'palmaAbanico', cada: 9, camas: ['buganvilia', 'ave', 'adelfa', 'seco'] }],
    [/restaurante/, { hilera: 'flamboyan', cada: 17, acento: ['lluviaOro'], camas: ['buganvilia', 'hibisco', 'ave', 'ixora'] }],
    [/Horizonte/, { hilera: 'palmaReal', cada: 13, ambos: true, camas: ['ave', 'hibisco', 'tropical'] }],
    [/Camino norte/, { camas: ['sombra', 'silvestre'], lleno: 0.35 }],
    [/Villas/, { hilera: 'cocotero', cada: 14, acento: ['flamboyan', 'lluviaOro', 'jacaranda', 'rosaMorada', 'plumeria', 'primavera'], camas: ['hibisco', 'tropical', 'adelfa', 'buganvilia', 'croton', 'cordilina', 'ave', 'ixora'] }],
    [/./, { hilera: 'cocotero', cada: 14, acento: ['plumeria'], camas: ['tropical', 'hibisco'] }],
  ];
  const farolCerca = (() => { const s = new Set(); for (const f of mundo.capas.caminos?.faroles || []) s.add(Math.round(f.x / 2) * 4096 + Math.round(-f.z / 2)); return (e, n) => s.has(Math.round(e / 2) * 4096 + Math.round(n / 2)); })();
  let nRuta = 0;
  for (const ruta of rutas) {
    nRuta++;
    if (ruta.puente) continue;
    const est = ESTILOS.find(([re]) => re.test(ruta.nombre))[1], pts = ruta.pts, N = pts.length, hw = ruta.ancho / 2;
    const marco = i => { const [e, n] = pts[i], [ea, na] = pts[Math.max(0, i - 1)], [eb, nb] = pts[Math.min(N - 1, i + 1)], l = Math.hypot(eb - ea, nb - na) || 1; return { e, n, tx: (eb - ea) / l, tn: (nb - na) / l, nx: -(nb - na) / l, nn: (eb - ea) / l }; };
    // Hilera
    if (est.hilera) {
      const cada = Math.max(2, Math.round(est.cada / 2.5));
      for (let i = 3, k = 0; i < N - 3; i += cada, k++) for (const lado2 of est.ambos ? [-1, 1] : [k % 2 ? 1 : -1]) {
        r.en('hilera', pts[i][0], pts[i][1], lado2);
        const m = marco(i), esAcento = est.acento && k % 5 === 3, d = hw + (esAcento ? 4.6 : 2.7) + r() * 0.5, pe = m.e + m.nx * lado2 * d, pn = m.n + m.nn * lado2 * d;
        if (!buenSuelo(pe, pn, { arenaMax: 0.6, calle: 1.5 }) || farolCerca(pe, pn)) continue;
        const nombre = esAcento ? est.acento[(k / 5 | 0) % est.acento.length] : est.hilera;
        const palma = /cocotero|palma|datilera/.test(nombre);
        pon(nombre, pe, pn, { s: palma ? 0.9 + r() * 0.25 : 0.85 + r() * 0.3, tinte: palma ? verdeAzar() : BLANCO, giro: /cocotero/.test(nombre) ? giroHacia(-m.nx * lado2 + (r() - 0.5), -m.nn * lado2 + (r() - 0.5)) : undefined });
      }
    }
    // Arriates
    for (const lado2 of [-1, 1]) {
      let resto = 0, cama = null, k = nRuta * 3 + (lado2 > 0 ? 1 : 0), color = 0;
      for (let i = 4; i < N - 4; i++) {
        r.en('arriate', pts[i][0], pts[i][1], lado2);
        if (resto <= 0) {
          if (cama) { cama = null; resto = (5 + r() * 9) / (est.lleno ?? dens) / 2.5; }          // respiro de césped
          else { cama = est.camas[k++ % est.camas.length]; color = k; resto = (9 + r() * 9) / 2.5; }
        }
        resto--;
        if (!cama) continue;
        const m = marco(i), en = (d, t = 0) => [m.e + m.nx * lado2 * (hw + d) + m.tx * t, m.n + m.nn * lado2 * (hw + d) + m.tn * t];
        const bien = ([e, n]) => buenSuelo(e, n, { arenaMax: 0.3, margen: 1.0, calle: 0.45 }) && !farolCerca(e, n) && !despejado(e, n);
        const siembra = (nombre, d, t, o) => { const q = en(d + (r() - 0.5) * 0.3, t + (r() - 0.5) * 0.3); if (bien(q)) pon(nombre, q[0], q[1], { tinte: BLANCO, libre: false, ...o }); };
        if (cama === 'hibisco') { for (const t of [-0.6, 0.65]) siembra('hibisco' + color % 4, 1.9, t, { s: 0.75 + r() * 0.25 }); for (const t of [-0.8, 0, 0.8]) siembra(florBaja(color + 1), 0.85, t, { s: 0.8 + r() * 0.4 }); }
        else if (cama === 'tropical') { siembra(i % 2 ? 'heliconia' : 'jengibre', 2.0, 0, { s: 0.85 + r() * 0.3 }); siembra('helecho', 1.0, -0.6, { s: 0.8 + r() * 0.4 }); siembra(i % 3 ? florBaja(color) : i % 2 ? 'anturio' : 'oreja', 1.0, 0.6, { s: 0.8 + r() * 0.3 }); }
        else if (cama === 'ave') { siembra('ave', 1.7, 0, { s: 0.9 + r() * 0.3 }); siembra('pastoAlto', 1.0, 1.1, { s: 0.7 + r() * 0.3 }); siembra(florBaja(color), 0.8, -0.3, {}); }
        else if (cama === 'buganvilia') { if (i % 2) siembra('buganvilia' + color % 4, 2.1, 0, { s: 0.8 + r() * 0.3 }); siembra('vinca0', 0.85, 0.5, {}); siembra('helecho', 0.9, -0.7, { s: 0.7 }); }
        else if (cama === 'croton') { for (const t of [-0.6, 0.6]) siembra('croton', 1.6, t, { s: 0.8 + r() * 0.3 }); siembra(florBaja(color), 0.8, 0, {}); }
        else if (cama === 'jengibre') { siembra('jengibre', 1.8, 0, { s: 0.9 + r() * 0.3 }); siembra('helecho', 0.95, 0.7, {}); siembra('helecho', 0.95, -0.6, { s: 0.8 }); }
        else if (cama === 'sombra') { siembra(i % 5 < 2 ? 'costilla' : 'oreja', 1.7, 0, { s: 0.9 + r() * 0.4 }); siembra(i % 4 ? 'helecho' : 'nido', 0.95, 0.7, {}); if (i % 3 === 0) siembra('palmita', 2.6, 0, {}); }
        else if (cama === 'silvestre') { siembra(i % 2 ? 'heliconia' : 'pastoAlto', 1.6, 0, { s: 0.9 + r() * 0.4 }); siembra('helecho', 0.9, 0.5, {}); }
        else if (cama === 'formal') { const g = giroHacia(m.tx, m.tn); for (const t of [-0.62, 0.62]) { const q = en(1.05, t); if (bien(q)) pon('seto', q[0], q[1], { giro: g, tinte: BLANCO, libre: false }); } siembra(florBaja(i >> 3), 1.9, 0.4, {}); if (i % 4 === 0) siembra(i % 8 ? 'ave' : 'cica', 2.7, 0, {}); }
        else if (cama === 'ixora') { for (const t of [-0.6, 0.6]) siembra('ixora', 1.5, t, { s: 0.75 + r() * 0.2, v: color }); siembra(florBaja(color + 2), 0.75, 0, {}); if (i % 4 === 0) siembra('copaOro', 2.6, 0, {}); }
        else if (cama === 'adelfa') { if (i % 2) siembra('adelfa' + color % 2, 2.2, 0, { s: 0.85 + r() * 0.25 }); siembra('lirio', 1.0, 0.6, { s: 0.8 + r() * 0.25 }); siembra(florBaja(color), 0.8, -0.6, {}); }
        else if (cama === 'cordilina') { siembra('cordilina', 1.8, 0, { s: 0.8 + r() * 0.4, v: color }); siembra('helecho', 1.0, -0.7, { s: 0.8 }); siembra(florBaja(color + 3), 0.85, 0.5, {}); if (i % 5 === 0) siembra('areca', 3.0, 0, {}); }
        else if (cama === 'zen') { siembra(['costus', 'baston', 'papiro'][(i >> 2) % 3], 1.9, 0, { s: 0.9 + r() * 0.3 }); siembra(i % 2 ? 'anturio' : 'nido', 0.95, 0.4, { s: 0.9 + r() * 0.3 }); siembra('calatea', 1.0, -0.7, {}); }
        else if (cama === 'seco') { siembra(['agave', 'nopal', 'agave', 'cica'][(i >> 1) % 4], 1.7, 0, { s: 0.8 + r() * 0.3, v: r() * 2 | 0 }); if (i % 2) siembra('biznaga', 0.9, 0.7, {}); siembra('lirio', 0.95, -0.6, { s: 0.8 }); }
      }
    }
    // Macizos en los extremos de la calle (entradas y esquinas)
    for (const i of [3, N - 4]) { const m = marco(i); r.en('esquina', m.e, m.n); for (const lado2 of [-1, 1]) macizo(m.e + m.nx * lado2 * (hw + 3.6), m.n + m.nn * lado2 * (hw + 3.6), 2.0 + r() * 0.8, nRuta + i + (lado2 > 0 ? 1 : 0)); }
  }

  // ── 2) Jardín de cada edificio ───────────────────────────────────────────────────────────
  let nVilla = 0;
  const siBien = (nombre, q, o = {}, s = {}) => (buenSuelo(q[0], q[1], { margen: 0.9, calle: 0.8, arenaMax: 0.45, ...s }) ? pon(nombre, q[0], q[1], o) : -1);
  for (const p of D.piezas) {
    const c = cajaDe(p), [x0, y0, , x1, y1] = c, k = nVilla;
    r.en(p.id);                                          // el jardín es del edificio: si se mueve, se lo lleva
    if (p.tipo === 'villa') {
      nVilla++;
      const col = k % 4, lado2 = k % 2 ? 1 : -1;
      // esquinas de atrás: buganvilia que trepa el muro
      siBien('buganviliaTrepa' + col, local(p, x0 - 0.9, y0 + 1.2), { giro: giroHacia(...dir(p, 0, 1)), tinte: BLANCO, libre: false, s: 0.95 });
      if (k % 3 === 0) siBien('buganviliaTrepa' + (col + 1) % 4, local(p, x1 + 0.9, y0 + 1.2), { giro: giroHacia(...dir(p, 0, 1)), tinte: BLANCO, libre: false, s: 0.85 });
      // setos de privacidad a los lados: hibisco, cróton o tropical según la villa
      const seto2 = [['hibisco' + col, 1.3], ['croton', 1.0], ['heliconia', 1.5], ['adelfa' + (k >> 2) % 2, 1.6], ['ixora', 1.1], ['cordilina', 1.2]][k % 6], fondo = ['copaOro', 'costilla', 'cafeto', 'areca'][(k >> 1) % 4];
      for (const lx of [x0 - 2.6, x1 + 2.6]) for (let y = y0 + 1; y < y1 - 3; y += fondo === 'areca' ? 1.8 : Math.max(1.25, seto2[1])) siBien(lx < 0 === (k % 2 === 0) ? seto2[0] : fondo, local(p, lx + (r() - 0.5) * 0.5, y), { s: 0.8 + r() * 0.3, tinte: lx < 0 === (k % 2 === 0) ? BLANCO : verdeAzar(), libre: false });
      // la entrada: plumerias y un macizo; al frente, cocoteros que enmarcan la vista y aves del paraíso a sus pies
      siBien(['plumeria', 'floripondio', 'plumeria', 'lluviaOro'][k % 4], local(p, lado2 * 5.5, y0 - 2.6), { s: 0.9 + r() * 0.3, tinte: BLANCO });
      macizo(...local(p, -lado2 * 5, y0 - 3.2), 1.7, k);
      for (const s of [-1, 1]) { const q = local(p, s * (x1 + 3.2), y1 + 1.5 + r() * 2); if (siBien('cocotero', q, { s: 0.9 + r() * 0.3, giro: giroHacia(...dir(p, s * 0.5, 1)) }, { arenaMax: 0.8 }) >= 0) for (let j = 0; j < 3; j++) siBien('ave', [q[0] + Math.cos(j * 2.1) * 1.3, q[1] + Math.sin(j * 2.1) * 1.3], { tinte: BLANCO, libre: false }); }
      // un frutal de traspatio
      siBien(['naranjo', 'yaca', 'limonero', 'guayabo', 'viajero', 'mango', 'papaya', 'aguacate', 'cacao'][k % 9], local(p, -lado2 * (x1 + 5.5), y0 + 4), { s: 0.9 + r() * 0.2, tinte: BLANCO });
    } else if (p.tipo === 'ala') {
      for (const s of [-1, 1]) { siBien('palmaReal', local(p, s * (x1 + 3.5), 0), { s: 0.9 + r() * 0.15 }); siBien('buganviliaTrepa' + (nVilla + (s > 0)) % 4, local(p, s * (x1 + 1.0), y0 + 1.5), { tinte: BLANCO, libre: false, giro: giroHacia(...dir(p, s, 0)) }); }
      for (let x = x0 + 2; x < x1 - 1; x += 1.5) siBien('seto', local(p, x, y0 - 1.6), { giro: giroHacia(...dir(p, 1, 0)), tinte: BLANCO, libre: false });
      for (let x = x0 + 6; x < x1 - 4; x += 9) { siBien(['hibisco0', 'ave', 'cordilina', 'ixora', 'jengibre'][(x | 0) % 5], local(p, x, y1 + 2.2), { tinte: BLANCO }); siBien('helecho', local(p, x + 1.2, y1 + 1.8), {}); }
      nVilla++;
    } else if (p.tipo === 'alberca' || p.tipo === 'lobby' || p.tipo === 'horizonte') {
      const palma = p.tipo === 'horizonte' ? 'palmaReal' : 'datilera';
      for (let x = x0; x <= x1 + 0.1; x += (x1 - x0) / Math.round((x1 - x0) / 9.5)) for (const y of [y0 - 3, y1 + 3]) siBien(palma, local(p, x, y), { s: 0.9 + r() * 0.2 });
      for (const sx of [-1, 1]) for (const sy of [-1, 1]) macizo(...local(p, sx * (x1 + 3.4), sy > 0 ? y1 + 3.4 : y0 - 3.4), 2.4, sx + sy + 3);
      for (let y = y0 + 4; y < y1 - 2; y += 8) for (const sx of [-1, 1]) { siBien('buganvilia' + ((y | 0) & 3), local(p, sx * (x1 + 2.4), y), { tinte: BLANCO }); siBien((y | 0) % 3 ? 'ave' : 'viajero', local(p, sx * (x1 + 2.2), y + 3.6), { tinte: BLANCO }); }
    } else if (p.tipo === 'restaurante') {
      for (let a = 0; a < 7; a++) { const an = a / 7 * 6.283, R = 1.12; siBien('flamboyan', local(p, Math.cos(an) * (x1 + 9) * R, Math.sin(an) * (y1 + 4) * R), { s: 0.9 + r() * 0.3, tinte: BLANCO }); }
      for (const sx of [-1, 1]) for (const sy of [-1, 1]) { siBien('buganviliaTrepa' + (sx + sy + 2) % 4, local(p, sx * (x1 + 1), sy > 0 ? y1 + 1 : y0 - 1), { tinte: BLANCO, libre: false }); macizo(...local(p, sx * (x1 + 4.5), sy > 0 ? y1 + 4.5 : y0 - 4.5), 2.2, sx + sy + 2); }
    } else if (p.tipo === 'spa' || p.tipo === 'cabina_spa' || p.tipo === 'suite' || p.tipo === 'tienda' || p.tipo === 'club_playa' || p.tipo === 'club_nautico' || p.tipo === 'staff') {
      const zen = p.tipo === 'spa' || p.tipo === 'cabina_spa';
      for (const sx of [-1, 1]) for (const sy of [-1, 1]) {
        const q = local(p, sx * (x1 + 1.6), sy > 0 ? y1 + 1.6 : y0 - 1.6);
        if (zen) { siBien(['jengibre', 'baston', 'papiro', 'costus'][(sx + 1) + (sy > 0 ? 1 : 0)], q, { tinte: BLANCO }); siBien(sx > 0 ? 'nido' : 'helecho', [q[0] + 0.9, q[1] + 0.5], {}); siBien(sy > 0 ? 'anturio' : 'costilla', [q[0] - 0.7, q[1] + 0.8], {}); }
        else if (p.tipo === 'staff') siBien(sx > 0 ? 'platanera' : sy > 0 ? 'papaya' : 'pina', q, {});
        else siBien(sx * sy > 0 ? 'buganvilia' + (nVilla + sx + 1) % 4 : 'hibisco' + (nVilla + sy + 1) % 4, q, { tinte: BLANCO });
      }
      if (zen) { siBien('plumeria', local(p, x1 + 3.5, 0), { tinte: BLANCO }); siBien('bambu', local(p, -x1 - 4.5, y0 - 2), {}); }
      nVilla++;
    }
  }
  function dir(p, x, y) { const a = p.mira * Math.PI / 180, s = Math.sin(a), c = Math.cos(a); return [x * c + y * s, -x * s + y * c]; }

  // ── 3) Huertos: retículas pequeñas de frutales cerca del restaurante, de las villas y del personal ─────
  const huertos = [];
  function huerto(e, n, mira, tipos, filas = 3, cols = 4, paso = 5.2) {
    const a = mira * Math.PI / 180, s = Math.sin(a), c = Math.cos(a), w = (cols - 1) * paso / 2, l = (filas - 1) * paso / 2;
    for (const [x, y] of [[0, 0], [-w - 2, -l - 2], [w + 2, -l - 2], [w + 2, l + 2], [-w - 2, l + 2], [0, l + 2], [0, -l - 2], [w + 2, 0], [-w - 2, 0]]) { const pe = e + x * c + y * s, pn = n - x * s + y * c; if (altura(pe, pn) < 2.2 || arena(pe, pn) > 0.2 || roca(pe, pn) > 0.3 || selva(pe, pn) > 0.75 || enEdificio(pe, pn, 3) || enCalle(pe, pn, 1.5) || despejado(pe, pn, 2)) return false; }
    if (Math.abs(altura(e + w * c, n - w * s) - altura(e - w * c, n + w * s)) > 2.8 || huertos.some(h => (h.e - e) ** 2 + (h.n - n) ** 2 < 60 * 60)) return false;
    r.en('huerto', e, n);
    for (let i = 0; i < filas; i++) for (let j = 0; j < cols; j++) {
      const x = j * paso - w + (r() - 0.5) * 0.5, y = i * paso - l + (r() - 0.5) * 0.5, pe = e + x * c + y * s, pn = n - x * s + y * c;
      pon(tipos[(i * cols + j) % tipos.length], pe, pn, { s: 0.9 + r() * 0.25, tinte: BLANCO, libre: 1.2, fijo: true });
    }
    huertos.push({ e, n, r: Math.hypot(w, l) + 3 });
    despeja(e, n, Math.hypot(w, l) + 2);
    return true;
  }
  const buscaHuerto = (p, tipos, dists, filas, cols) => { for (const d of dists) for (let k = 0; k < 10; k++) { const a = (p.mira + 100 + k * 36) * Math.PI / 180; if (huerto(p.e + Math.sin(a) * d, p.n + Math.cos(a) * d, p.mira + k * 36, tipos, filas, cols)) return true; } return false; };
  {
    const rest = D.piezas.find(q => q.tipo === 'restaurante');
    if (rest) { buscaHuerto(rest, ['mango'], [80, 95, 110], 2, 4); buscaHuerto(rest, ['naranjo', 'limonero'], [70, 90, 115, 130], 3, 4); buscaHuerto(rest, ['aguacate', 'guayabo'], [85, 105, 125, 150], 2, 3); }
    const TIPOS_H = [['naranjo', 'limonero'], ['mango'], ['guayabo', 'papaya'], ['cacao'], ['papaya', 'platanera'], ['yaca', 'aguacate'], ['limonero']];
    D.piezas.filter(q => q.tipo === 'villa').forEach((p, k) => { if (k % 7 === 3) buscaHuerto(p, TIPOS_H[(k / 7 | 0) % TIPOS_H.length], [34, 44, 56], 2 + (k % 2), 3); });
    D.piezas.filter(q => q.tipo === 'staff').forEach((p, k) => { if (k % 3 === 0) buscaHuerto(p, k % 2 ? ['pina', 'pina', 'papaya'] : ['papaya', 'platanera', 'platanera'], [26, 34, 44], 3, 3); });
    const lobby = D.piezas.find(q => q.tipo === 'lobby'); if (lobby) { buscaHuerto(lobby, ['naranjo', 'limonero'], [58, 72, 90], 2, 4); buscaHuerto(lobby, ['cacao', 'cafeto'], [80, 95, 110, 130], 3, 5); }
  }

  // ── 4) Los gigantes de la selva: ceibas, higueras y matapalos con raíces (antes que el resto, para que les dejen sitio) ──
  for (let n = -media + 100; n < media - 100; n += 78) for (let e = -media + 100; e < media - 100; e += 78) {
    r.en('gigante', e, n);
    const pe = e + (r() - 0.5) * 60, pn = n + (r() - 0.5) * 60, h = altura(pe, pn);
    if (h < 5 || h > 250 || selva(pe, pn) < 0.5 || jardin(pe, pn) > 0.2 || pend(pe, pn) > 0.42 || enEdificio(pe, pn, 14) || enCalle(pe, pn, 6) || despejado(pe, pn, 6)) continue;
    const q = r(); pon(q < 0.46 ? 'ceiba' : q < 0.74 ? 'matapalo' : 'higuera', pe, pn, { s: 0.9 + r() * 0.3, libre: 5, ocupa: 3.2 });
  }
  // Bocas de cueva: quedan libres, pero la selva se cierra alrededor para esconderlas
  for (const b of bocas) for (let k = 0; k < 44; k++) {
    r.en('orla', b.e, b.n, k);
    const a = r() * 6.283, d = b.r + 1.2 + r() * 6, pe = b.e + Math.cos(a) * d, pn = b.n + Math.sin(a) * d;
    if (despejado(pe, pn) || altura(pe, pn) < 1.3) continue;
    pon(['platanera', 'costilla', 'helecho', 'cafeto', 'heliconia', 'palmita', 'filodendro', 'oreja', 'helechoArbor', 'nido'][k % 10], pe, pn, { s: 1.0 + r() * 0.5, libre: false, fijo: true });
  }
  // Orla de los claros: flor y hoja grande en el borde, flores bajas adentro
  for (const c of claros) {
    if (selva(c.e, c.n) < 0.3) continue;
    r.en('claro', c.e, c.n);
    for (let k = 0; k < 16; k++) { const a = k / 16 * 6.283 + r() * 0.3, d = c.r * (0.82 + r() * 0.3), pe = c.e + Math.cos(a) * d, pn = c.n + Math.sin(a) * d; if (despejado(pe, pn) < 2 && altura(pe, pn) > 1.4) pon(['heliconia', 'jengibre', 'costilla', 'helecho', 'baston', 'helechoArbor', 'helecho', 'costus', 'filodendro', 'anturio'][k % 10], pe, pn, { s: 0.9 + r() * 0.4, libre: false, fijo: true, tinte: BLANCO }); }
    for (let k = 0; k < 10; k++) { const a = r() * 6.283, d = c.r * 0.75 * Math.sqrt(r()), pe = c.e + Math.cos(a) * d, pn = c.n + Math.sin(a) * d; if (despejado(pe, pn) < 2) pon(florBaja(k + (c.e | 0)), pe, pn, { s: 0.8 + r() * 0.5, tinte: BLANCO }); }
  }

  // ── 5) Relleno por zonas: playa, jardines (arboledas y claros de césped), llano y selva por estratos ───
  const P = 6.6;
  for (let n = -media + 60; n < media - 60; n += P) for (let e = -media + 60; e < media - 60; e += P) {
    r.en(e, n);
    const pe = e + (r() - 0.5) * P, pn = n + (r() - 0.5) * P, k = r();
    const h = altura(pe, pn);
    if (h < 1.3 || h > 335) continue;
    const ar = arena(pe, pn), ro = roca(pe, pn);
    if (ro > 0.55) continue;
    const ja = jardin(pe, pn), se = selva(pe, pn);
    let nombre = null, s = 1, o = {};
    if (ar > 0.12) {                                   // fondo de playa: cocoteros en grupos, inclinados hacia el mar; a sus pies, lo que aguanta la sal
      const grupo = ruido(pe, pn, 46, 3), atras = ar < 0.93;
      if ((atras || h > 2.05) && h > 1.7 && k < (atras ? 0.34 : 0.2) * grupo * grupo + (atras ? 0.015 : 0)) {
        const q = r(); nombre = q < 0.42 ? 'cocoteroPlaya' : q < 0.72 ? 'cocotero' : q < 0.88 ? 'cocoteroJoven' : atras ? 'almendro' : 'cocotero'; s = 0.85 + r() * 0.4;
        const gx = altura(pe + 6, pn) - altura(pe - 6, pn), gn = altura(pe, pn + 6) - altura(pe, pn - 6);
        o.giro = giroHacia(-gx + (r() - 0.5) * 0.25, -gn + (r() - 0.5) * 0.25);
      } else if (h > 1.9 && k > 1 - (atras ? 0.30 : 0.16) * ruido(pe, pn, 19, 12)) { nombre = delGrupo(MONTE.playa, pe, pn, 24, 13); s = 0.8 + r() * 0.4; o.tinte = BLANCO; }
    } else if (ja > 0.35) {                            // jardines del resort: arboledas y césped abierto
      const g = ruido(pe, pn, 42, 1);
      if (g > 0.6) {
        if (k < 0.11) { nombre = r() < 0.7 ? 'cocotero' : 'cocoteroJoven'; s = 0.85 + r() * 0.4; }
        else if (k < 0.19) { nombre = delGrupo(MONTE.arboleda, pe, pn, 30, 14); s = 0.9 + r() * 0.25; o.tinte = BLANCO; }
        else if (k < 0.19 + 0.2 * dens) { nombre = delGrupo(MONTE.macizos, pe, pn, 15, 15); s = 0.8 + r() * 0.4; o.tinte = BLANCO; }
      } else if (g < 0.4) { if (k < 0.012) { nombre = MONTE.parque[r() * MONTE.parque.length | 0]; s = 0.95 + r() * 0.3; o.tinte = BLANCO; } }
      else if (k < 0.045) { nombre = r() < 0.6 ? 'cocotero' : 'palmaAbanico'; s = 0.85 + r() * 0.4; }
      else if (k < 0.07 * dens + 0.045) { nombre = ['buganvilia', 'hibisco', 'buganvilia', 'copaOro', 'adelfa'][r() * 5 | 0]; if (nombre !== 'copaOro') nombre += r() * (nombre === 'adelfa' ? 2 : 4) | 0; o.tinte = BLANCO; s = 0.8 + r() * 0.4; }
    } else if (se > 0.25) {                            // selva: dosel, estrato medio (el sotobosque lo pone el tapiz)
      const alto = h > 240, alt = alto ? 0.6 : 1;
      if (k < se * 0.312 * alt) {
        const q = r();
        if (q < 0.80) { nombre = delGrupo(alto ? MONTE.ladera : MONTE.dosel, pe, pn, 34, 16); s = (0.85 + r() * 0.6) * (alto ? 0.75 : 1); if (nombre === 'guarumo') s = 0.8 + r() * 0.4; }
        else if (q < 0.92) { nombre = delGrupo(MONTE.palmas, pe, pn, 40, 17); s = 0.9 + r() * 0.4; }
        else if (q < 0.955) { nombre = MONTE.enFlor[r() * 4 | 0]; s = 1.1 + r() * 0.4; o.tinte = BLANCO; }
        else { nombre = delGrupo(MONTE.fruta, pe, pn, 50, 18); s = 0.95 + r() * 0.3; o.tinte = BLANCO; }
      } else if (k < se * 0.312 * alt + 0.187 * dens) {
        nombre = h < 110 && ruido(pe, pn, 31, 19) > 0.80 ? 'bambu' : delGrupo(MONTE.medio, pe, pn, 20, 8); s = 0.95 + r() * (/^(platanera|palmita|heliconia|jengibre)/.test(nombre) ? 0.75 : 0.4);
      }
    } else if (k < 0.05) { const q = r(); nombre = q < 0.30 ? 'paloMulato' : q < 0.44 ? 'parota' : q < 0.58 ? 'rosaMorada' : q < 0.70 ? 'primavera' : q < 0.86 ? 'palmaAbanico' : 'cocotero'; s = 0.7 + r() * 0.4; }   // llano: manchones
    else if (k < 0.05 + 0.05 * dens) { nombre = delGrupo(MONTE.seco, pe, pn, 28, 20); s = 0.85 + r() * 0.5; }
    if (!nombre || enCalle(pe, pn, 2.2) || enEdificio(pe, pn, 3)) continue;
    const i = pon(nombre, pe, pn, { s, ...o });
    if (i < 0 || se < 0.25) continue;
    // Lo que vive prendido de los troncos: orquídeas y bromelias, cuernos de alce, nidos de ave, el teléfono que trepa y los bejucos que cuelgan de la copa
    const sp = V[PV[i]]; if (!DOSEL.has(nombre) || nombre === 'guarumo') continue;
    const q = r(), a = r() * 6.283, x = Math.cos(a), y = Math.sin(a), pega = (que, alto, talla, hondo = 0.92) => pon(que, pe + x * sp.tronco * s * hondo, pn + y * sp.tronco * s * hondo, { h: h + alto, giro: giroHacia(x, y), tinte: BLANCO, s: talla });
    if (q < 0.05) pega('orquidea' + (r() * 3 | 0), 1.2 + r() * 1.1, 0.9 + r() * 0.5);
    else if (q < 0.085) pega('bromelia' + (r() * 3 | 0), 1.3 + r() * 1.6, 0.8 + r() * 0.5);
    else if (q < 0.10) pega('cuerno', 1.5 + r() * 1.2, 0.9 + r() * 0.4);
    else if (q < 0.112) pega('nido', 1.8 + r() * 1.4, 0.6 + r() * 0.3);
    else if (q < 0.145) pon('telefono', pe, pn, { h: h - 0.1, tinte: BLANCO, s: sp.tronco * s / 0.34 });
    else if (q < 0.18) pon('bejuco', pe + x * 1.7, pn + y * 1.7, { h: h + sp.alto * s * 0.55 - 3.6, s: 0.9 + r() * 0.3 });
  }
  // Manglar: en los tramos de orilla quieta y sin nadie, con las raíces en el agua. Va en franjas, nunca un árbol suelto en la playa.
  const banistas = mundo.capas.playa?.despejes || [], lejosDeTodo = (e, n) => !D.piezas.some(p => (p.e - e) ** 2 + (p.n - n) ** 2 < 110 * 110) && !banistas.some(c => (c.e - e) ** 2 + (c.n - n) ** 2 < 70 * 70);      // donde hay camastros, la playa queda abierta al mar
  for (let n = -media + 60, pm = 4.6; n < media - 60; n += pm) for (let e = -media + 60; e < media - 60; e += pm) {
    const h = altura(e, n); if (h < -0.75 || h > 0.75 || ruido(e, n, 150, 22) < 0.70) continue;
    r.en('mangle', e, n);
    const pe = e + (r() - 0.5) * pm, pn = n + (r() - 0.5) * pm, hp = altura(pe, pn);
    if (hp < -0.7 || hp > 0.7 || r() > 0.6 || despejado(pe, pn, 6) || enCalle(pe, pn, 9) || !lejosDeTodo(pe, pn)) continue;
    pon('mangle', pe, pn, { h: hp, s: 0.7 + r() * 0.5, tinte: verdeAzar(), libre: 1.4 });
  }

  // ── 6) Frutales: al final, entre lo que ya creció, para que nada se mueva. Dónde y cuántos: `frutales` en data/mundo.json; cómo se acomodan: huerta.js ──
  const huerta = [];                                       // [{ planta, tipo, zona }]: lo lee capa_frutales.js
  for (const f of acomoda({
    zonas: mundo.q.has('sinfrutales') ? [] : D.frutales, piezas: D.piezas, casas: CASAS, rutas, cajaDe, local, altura, pend, distCalle, libre, copa: t => V[F.cat[FRUTAS_DE[t].planta][0]].copa,
    suelo: (e, n, muro) => altura(e, n) > 2 && arena(e, n) < 0.12 && roca(e, n) < 0.35 && !enEdificio(e, n, muro) && !despejado(e, n, 1.6) && !farolCerca(e, n),
    apartado: (e, n) => !bocas.some(b => (b.e - e) ** 2 + (b.n - n) ** 2 < 50 * 50) && !senderos.some(s => s.some(p => (p[0] - e) ** 2 + (p[1] - n) ** 2 < 14 * 14)),      // lejos de lo que otras capas pidieron dejar en paz
  })) { const i = pon(FRUTAS_DE[f.tipo].planta, f.e, f.n, { s: f.s, giro: f.giro, v: f.v, tinte: BLANCO, libre: false, fijo: true, ocupa: 1.5 }); if (i >= 0) huerta.push({ planta: i, tipo: f.tipo, zona: f.zona }); }

  // Vivero de prueba: filas con todas las especies (?vivero=e,n)
  if (VIV) {
    let x = 0, fila = 0;
    for (const sp of FIJAS) { const paso = Math.max(1.5, sp.copa * 1.15); x += paso; if (x > 104) { x = paso; fila++; } const e = VIV[0] + x, n = VIV[1] - fila * 15; PX.push(e); PY.push(altura(e, n)); PZ.push(-n); PG.push(0.6); PS.push(1); PT.push(BLANCO); PV.push(sp.id); x += paso; }
  }

  // ── Dibujo ──────────────────────────────────────────────────────────────────────────────
  // Todo pasa por el enjambre (enjambre.js): una lista de lo que se ve, tres llamadas. Aquí sólo se le dice qué hay y quién queda cerca.
  const NP = PX.length, baja = cal.nombre === 'baja', media_ = cal.nombre === 'media';
  const R = baja ? 55 : media_ ? 70 : 80, RC = R * 0.53, RT = baja ? 18 : media_ ? 24 : 30;           // hasta dónde: con detalle, las chicas y el tapiz
  const enj = new Enjambre({ formas: V, fijas: NP, sueltas: baja ? 8000 : 9000, material: F.mat.planta, sombra: F.mat.sombra, uniformes: F.mat.U, camara: mundo.camara, lejos: baja ? [90, 330] : [130, 460], escalaD: baja ? 0.62 : media_ ? 0.8 : 1 });
  mundo.escena.add(enj.grupo);
  enj.radio = R; enj.enc = [RC - 7, RT - 2.6]; F.mat.U.uEnc.value.set(RC - 16, RC - 7); F.mat.U.uEncT.value.set(RT - 9, RT - 2.6);
  // Talla propia de cada árbol (ancho y alto): dos vecinos de la misma forma no salen iguales. Los frutales no, que su fruta se corta donde está.
  for (let i = 0; i < NP; i++) {
    const sp = V[PV[i]], t = PT[i], s = PS[i]; let kx = 1, ky = 1;
    if (sp.clase === 'arbol' && !sp.frutas.length) { const h = Math.sin(PX[i] * 12.9898 + PZ[i] * 78.233) * 43758.5453, a = h - Math.floor(h), b = a * 57.31 % 1; if (DOSEL.has(sp.nombre)) { kx = 1.02 + a * 0.40; ky = 0.84 + b * 0.42; } else { kx = 0.93 + a * 0.18; ky = 0.91 + b * 0.20; } }      // en la selva las copas se tocan
    enj.pon(i, PV[i], PX[i], PY[i], PZ[i], PG[i], s * kx, s * ky, t[0], t[1], t[2], sp.clase === 'chica' ? CHICA : NORMAL);
  }
  enj.reparte(i => V[PV[i]].clase === 'mata');
  // Rejilla para saber al paso quién rodea al caminante
  const rejilla = new Map();
  for (let i = 0; i < NP; i++) { const k = Math.floor(PX[i] / CELDA) * 4096 + Math.floor(PZ[i] / CELDA); let l = rejilla.get(k); if (!l) rejilla.set(k, l = []); l.push(i); }
  const centro = new THREE.Vector3(1e9, 0, 1e9), centroM = new THREE.Vector3(1e9, 0, 1e9), MARGEN = 7;
  /** Quién rodea al caminante (con un margen: se vuelve a preguntar cada 6 m) y hasta dónde llega el detalle según la altura a la que vuela. */
  function rellena(cam) {
    const alt = cam.y - altura(cam.x, -cam.z), Re = alt > R * 0.9 ? 0 : Math.sqrt(R * R - alt * alt * 0.6), Rce = alt > RC * 0.9 ? 0 : RC, m = Re + MARGEN, mc = Rce + MARGEN;
    centro.set(cam.x, alt, cam.z); F.mat.U.uFunde.value.x = Re ? Re - 6 : -2; F.mat.U.uFunde.value.y = Re ? Re - 0.5 : -1; enj.radio = Re; enj.nc = 0; enj.version++;
    if (Re > 0) for (let i = Math.floor((cam.x - m) / CELDA); i <= Math.floor((cam.x + m) / CELDA); i++) for (let j = Math.floor((cam.z - m) / CELDA); j <= Math.floor((cam.z + m) / CELDA); j++) {
      const l = rejilla.get(i * 4096 + j); if (!l) continue;
      for (const p of l) { const d2 = (PX[p] - cam.x) ** 2 + (PZ[p] - cam.z) ** 2; if (d2 < (V[PV[p]].clase === 'chica' ? (Rce ? mc * mc : 0) : m * m) && enj.nc < enj.cercanas.length) enj.cercanas[enj.nc++] = p; }
    }
  }

  // c) Tapiz vivo: matitas de pasto (cortas en el jardín, altas y silvestres fuera) y sotobosque, recicladas al caminar
  const pasoT = cal.nombre === 'baja' ? 0.85 : cal.nombre === 'media' ? 0.62 : 0.48, pasoS = 2.3;
  // Matorral de la selva: manchones de una misma especie, renuevos y troncos caídos, sembrados por celda (siempre los mismos)
  const pasoM = cal.nombre === 'baja' ? 4.2 : cal.nombre === 'media' ? 3.0 : 2.2, RM = RC - 4;
  const MANCHONES = [['helecho', 'helecho2', 'helecho'], ['oreja', 'filodendro', 'helecho2'], ['calatea', 'anturio', 'calatea'], ['cafeto', 'cafeto', 'helecho'], ['palmita', 'nido', 'palmita'], ['heliconia', 'platanera', 'costilla'], ['costus', 'jengibre', 'helecho'], ['helecho2', 'calatea', 'costilla2'], ['costilla', 'oreja', 'nido'], ['helechoArbor', 'helecho', 'helechoArbor'], ['filodendro', 'helecho2', 'costus']];
  // Bajo las casas del árbol también crece lo bajo: se libra sólo el pie, el sendero y las ventanas a la vista quedan con mata baja
  const bajoCasa = (e, n) => { for (const c of DESPEJES_CASAS) if (!c.duro && (e - c.e) ** 2 + (n - c.n) ** 2 < c.r * c.r) return true; return false; };
  function siembraMatorral(ce, cn, cercanas) {
    enj.empieza(0);
    const pon1 = (f, e, n, h, s, giro, k) => enj.suelta(0, f, e, h - 0.02, -n, giro, s, s * (0.88 + k * 0.3), 0.78 + k * 0.34, 0.82 + k * 0.28, 0.76 + k * 0.3, CHICA);
    for (let i = Math.floor((ce - RM) / pasoM); i <= Math.floor((ce + RM) / pasoM); i++) for (let j = Math.floor((cn - RM) / pasoM); j <= Math.floor((cn + RM) / pasoM); j++) {
      const e = (i + h2(i, j, 21)) * pasoM, n = (j + h2(i, j, 22)) * pasoM, d2 = (e - ce) ** 2 + (n - cn) ** 2; if (d2 > RM * RM) continue;
      const se = selva(e, n), k = h2(i, j, 23), denso = ruido(e, n, 17, 5); if (se < 0.12 || k > (0.22 + 0.95 * denso) * Math.min(1, se * 1.6)) continue;     // claros y espesuras
      const h = altura(e, n); if (h < 1.6 || arena(e, n) > 0.08 || roca(e, n) > 0.42) continue;
      const q = h2(i, j, 24), dc = distCalle(e, n), des = despejado(e, n), bajo = des === 1 && bajoCasa(e, n); if ((des && !bajo) || dc < 1.3 || enHuellas(cercanas, e, n, 1.8)) continue;
      const M = MANCHONES[(ruido(e, n, 11, 6) * 1.9 * MANCHONES.length | 0) % MANCHONES.length], g = h2(i, j, 25) * 6.283, z = h2(i, j, 26);
      let nombre = M[q * 3 | 0], s = 0.8 + z * 0.65;
      if (bajo) { nombre = ['helecho', 'calatea', 'helecho2', 'oreja'][q * 4 | 0]; s = 0.65 + z * 0.4; }
      else if (z > 0.80) nombre = 'renuevo' + (q * 3 | 0); else if (z < 0.022 && dc > 3) nombre = q < 0.5 ? 'tronco' : 'tronco2';
      if (/^tronco/.test(nombre)) { const ga = Math.atan2(altura(e + 1, n) - altura(e - 1, n), altura(e, n + 1) - altura(e, n - 1)); pon1(F.matorral[nombre], e, n, h, 0.85 + q * 0.5, -ga + 3.14 * (q > 0.5), 0.4); continue; }   // atravesado en la pendiente: queda a nivel
      pon1(F.matorral[nombre], e, n, h, /^(platanera|helechoArbor)/.test(nombre) ? s * 0.72 : s, g, h2(i, j, 27));
    }
    enj.listo(0);
  }
  const centroT = new THREE.Vector3(1e9, 0, 1e9), hojas = cal.nombre !== 'baja' && !mundo.q.has('sinpasto');
  function tiende(cam) {
    centroT.copy(cam);
    enj.empieza(1);
    const alt = cam.y - altura(cam.x, -cam.z);
    if (alt < 22 && alt > -3) {
      const ce = cam.x, cn = -cam.z, cercanas = huellas.filter(h => (h.e - ce) ** 2 + (h.n - cn) ** 2 < (h.r + RT + 4) ** 2);
      const tapiz = F.tapiz, ponT = (f, e, n, h, s, giro, k) => enj.suelta(1, f, e, h, -n, giro, s, s * (0.8 + k * 0.5), 0.82 + k * 0.3, 0.86 + k * 0.24, 0.8 + k * 0.3, TAPIZ);
      for (let i = Math.floor((ce - RT) / pasoT); i <= Math.floor((ce + RT) / pasoT); i++) for (let j = Math.floor((cn - RT) / pasoT); j <= Math.floor((cn + RT) / pasoT); j++) {
        const e = (i + h2(i, j, 1)) * pasoT, n = (j + h2(i, j, 2)) * pasoT;
        if ((e - ce) ** 2 + (n - cn) ** 2 > RT * RT) continue;
        const h = altura(e, n); if (h < 1.25) continue;
        if (arena(e, n) > 0.2 || roca(e, n) > 0.45) continue;
        const k = h2(i, j, 3), ja = jardin(e, n);
        if (enHuellas(cercanas, e, n, 0.4) || distCalle(e, n) < 0.25 || despejado(e, n) === 2) continue;
        if (hojas) continue;                             // el pasto lo siembra capa_pasto, hoja por hoja
        if (ja > 0.4) ponT(tapiz.cesped, e, n, h, 0.75 + k * 0.7, k * 6.283, h2(i, j, 4));
        else { const se = selva(e, n); if (k > 0.25 + se * 0.5) ponT(tapiz.silvestre, e, n, h, 0.6 + h2(i, j, 4) * 0.9, k * 40, h2(i, j, 5) * (1 - se * 0.5)); else if (ja > 0.15) ponT(tapiz.cesped, e, n, h, 0.9 + k, k * 40, 0.5); }
      }
      for (let i = Math.floor((ce - RT) / pasoS); i <= Math.floor((ce + RT) / pasoS); i++) for (let j = Math.floor((cn - RT) / pasoS); j <= Math.floor((cn + RT) / pasoS); j++) {
        const k = h2(i, j, 7), eh = (i + h2(i, j, 13)) * pasoS, nh = (j + h2(i, j, 14)) * pasoS;
        if (k < 0.92 && selva(eh, nh) > 0.2 && distCalle(eh, nh) > 0.2 && despejado(eh, nh) !== 2 && !enHuellas(cercanas, eh, nh, 1) && roca(eh, nh) < 0.4) { const a = altura(eh, nh); if (a > 1.6) ponT(k < 0.5 ? tapiz.hojarasca : tapiz.hojarasca2, eh, nh, a, 0.8 + k * 0.6, k * 90, h2(i, j, 15)); }
        if (k > 0.62 * dens) continue;
        const e = (i + h2(i, j, 8)) * pasoS, n = (j + h2(i, j, 9)) * pasoS;
        if ((e - ce) ** 2 + (n - cn) ** 2 > RT * RT) continue;
        const h = altura(e, n); if (h < 1.5 || arena(e, n) > 0.1 || roca(e, n) > 0.4 || jardin(e, n) > 0.3) continue;
        const se = selva(e, n); if (k > 0.62 * dens * (0.25 + 0.75 * se)) continue;
        if (enHuellas(cercanas, e, n, 1.5) || distCalle(e, n) < 0.8 || despejado(e, n)) continue;
        const q = h2(i, j, 10);
        ponT(q < 0.62 ? tapiz.helecho : q < 0.9 ? tapiz.monstera : tapiz.flores, e, n, h, 0.8 + h2(i, j, 11) * 0.7, q * 50, h2(i, j, 12) * 0.6);
      }
    }
    enj.listo(1);
  }

  // d) Rincones: muebles, losas que se pisan, y el resplandor de cada linterna
  const gR = new THREE.Group(); gR.name = 'rincones';
  for (const g of plataformas) mundo.colisiones.agrega(g);
  obra.mallas(gR);
  let brillo = null;
  if (linternas.length) {
    const gp = new THREE.BufferGeometry();
    gp.setAttribute('position', new THREE.Float32BufferAttribute(linternas.flatMap(p => [p.x, p.y, p.z]), 3));
    brillo = new THREE.Points(gp, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uF: { value: 0 }, uAlto: { value: 720 } },
      vertexShader: 'uniform float uAlto; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = clamp(uAlto * 1.5 / -mv.z, 2.0, 160.0); }',
      fragmentShader: 'uniform float uF; void main(){ float d = length(gl_PointCoord - 0.5) * 2.0; float a = pow(max(0.0, 1.0 - d), 2.6); gl_FragColor = vec4(vec3(1.0, 0.62, 0.28) * a * uF, 1.0); }',
    }));
    brillo.frustumCulled = false; brillo.renderOrder = 4;
    gR.add(brillo);
  }
  const charco = charcos.length ? charcosDeLuz(charcos) : null; if (charco) gR.add(charco);
  mundo.escena.add(gR);
  for (const a of asientos) mundo.interacciones.push({ pos: a.pos, radio: 1.6, texto: a.tipo === 'hamaca' ? 'Recostarse' : 'Sentarse', accion: () => mundo.capas.yo?.sienta(a.pos, a.rumbo, a.tipo === 'hamaca' ? 1 : 0) });

  // e) Troncos: estorban el paso (cilindros; no engordan el árbol de colisiones de los edificios)
  const troncos = new Map(), CT = 8;
  let nTroncos = 0;
  for (let i = 0; i < NP; i++) { const rt = V[PV[i]].tronco * PS[i]; if (rt < 0.13) continue; const k = Math.floor(PX[i] / CT) * 4096 + Math.floor(PZ[i] / CT); let l = troncos.get(k); if (!l) troncos.set(k, l = []); l.push(PX[i], PZ[i], rt, PY[i]); nTroncos++; }
  const col = mundo.colisiones;
  if (col && !col._conTroncos) {
    const base = col.empuja.bind(col);
    col._conTroncos = true;
    col.empuja = (x, y, z, rad, alto) => {
      const res = base(x, y, z, rad, alto), i = Math.floor(res.x / CT), j = Math.floor(res.z / CT);
      for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
        const l = troncos.get((i + a) * 4096 + (j + b)); if (!l) continue;
        for (let q = 0; q < l.length; q += 4) { if (Math.abs(l[q + 3] - y) > 3) continue; const dx = res.x - l[q], dz = res.z - l[q + 1], d = Math.hypot(dx, dz), m = rad + l[q + 2]; if (d < m && d > 1e-4) { res.x = l[q] + dx / d * m; res.z = l[q + 1] + dz / d * m; } }
      }
      return res;
    };
  }

  F.mat.U.uOjo.value.copy(mundo.camara.position); rellena(mundo.camara.position); tiende(mundo.camara.position);
  const cuenta = {}; for (let i = 0; i < NP; i++) { const n = V[PV[i]].nombre.replace(/\d+$/, ''); cuenta[n] = (cuenta[n] || 0) + 1; }
  if (mundo.q.has('vegdatos')) console.info('[vegetación] ' + JSON.stringify(cuenta));
  console.info(`[vegetación] ${NP} plantas de ${Object.keys(cuenta).length} especies (${FIJAS.length} formas) · ${Math.round(enj.memoria / 1048576)} MB en la gráfica · ${rincones.length} rincones, ${asientos.length} asientos, ${huertos.length} huertos, ${claros.length} claros, ${nTroncos} troncos`);

  let espera = 0;
  const _sv = new THREE.Vector3();
  return {
    // Dónde crece qué: lo usa capa_pasto para sembrar hoja por hoja
    suelo: { arena, roca, jardin, selva, distCalle, despejado, enHuellas, huellasCerca: (e, n, r) => huellas.filter(h => (h.e - e) ** 2 + (h.n - n) ** 2 < (h.r + r + 4) ** 2) },
    total: NP, cuenta, siembra: { x: PX, z: PZ, cual: PV }, asientos, rincones, huertos, huerta, formas: V, planta: { x: PX, y: PY, z: PZ, giro: PG, s: PS },
    puntos: { flores, frutales, claros },
    get cerca() { return enj.vistas; }, enjambre: enj, desmonta: () => enj.desmonta(),
    actualiza(dt, t) {
      uViento.value = t;
      const amb = mundo.amb, cam = mundo.camara.position, U = F.mat.U;
      U.uSolV.value.copy(amb.dirSol).transformDirection(mundo.camara.matrixWorldInverse);
      U.uSolC.value.copy(amb.sol.color).multiplyScalar(amb.sol.intensity);
      if (brillo) { const k = amb.luces; brillo.visible = k > 0.02; brillo.material.uniforms.uF.value = k * 0.85; brillo.material.uniforms.uAlto.value = mundo.renderer.domElement.height; }
      if (charco) { charco.visible = amb.luces > 0.02; charco.material.uniforms.uF.value = amb.luces; }
      espera -= dt; U.uOjo.value.copy(cam);
      if (espera <= 0) {
        espera = 0.2;
        const alt = cam.y - altura(cam.x, -cam.z);
        if ((cam.x - centro.x) ** 2 + (cam.z - centro.z) ** 2 > 36 || Math.abs(alt - centro.y) > 6) rellena(cam);
        if (_sv.copy(cam).sub(centroT).lengthSq() > 6.5) tiende(cam);
        if ((cam.x - centroM.x) ** 2 + (cam.z - centroM.z) ** 2 + ((alt < 40) !== (centroM.y < 40) ? 99 : 0) > 16) { centroM.set(cam.x, alt, cam.z); if (alt < 40) siembraMatorral(cam.x, -cam.z, huellas.filter(h => (h.e - cam.x) ** 2 + (h.n + cam.z) ** 2 < (h.r + RM + 4) ** 2)); else { enj.empieza(0); enj.listo(0); } }
      }
    },
  };
}
