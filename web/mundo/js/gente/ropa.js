// RLR · Isla La Encantada — Ricardo López Reyero
// La ropa que se pone y se quita: baja el corte, le pone su tela y su color, y viste con él a cualquier cuerpo de la isla.
//   const c = await catalogo()                      las prendas (datos/ropa.json, sale de data/ropa.json con herramientas/ropa/catalogo.py)
//   await viste(raiz, ficha, { arriba: 'f_lino_mar', abajo: null, pies: null }, { ligera })      null = la ropa con la que llegó
//   brazosCaidos(geometría, sexo) · fajada(geometría, y)      para exhibirla sin cuerpo (la tienda) y retratarla
//   materialRopa(prenda, { relieve, varias })       la tela de una prenda; con `varias`, la misma para muchas a la vez (la tienda)
// Los cortes (ropa/<sexo>/<corte>.glb) los hace herramientas/ropa/cose.py: traen la prenda completa, la ligera, su relieve y qué piel tapan.
// La piel que la prenda deja ver (ropa/<sexo>/piel.glb) se recorta cada vez: donde hay tela no hay piel.  Menos las piernas que una falda deja ver al moverse: cerca de su orilla, y en su abertura si trae (`abre` en data/ropa.json: dónde, qué tan ancha y cuánto sube de la rodilla; la corva no).
// No hay tallas: cada prenda se acomoda a la figura de quien se la pone (medida.js), y entre dos prendas la de adentro siempre va por dentro.
import * as THREE from 'three';
import { modelo, respira, tabla } from '../nucleo/carga.js';
import { alCuello as cierraCuello, entrepierna, porDentro, solapa } from './costura.js';
import { esFalda, FALDA_CUERPO, FALDA_PARS, pareja, piernas, sinForro } from './falda.js';
import { cuerpoBase } from './generador.js';
import { aLaMedida, altoEn, campo, orilla, talle } from './medida.js';
import { preparaModelo, TOCADOR, TOCADOR_F } from './molde_gente.js';

export const CATEGORIAS = { interior: 'Ropa interior', casual: 'Casual', bano: 'Traje de baño', elegante: 'Elegante' };
export const LUGARES = ['arriba', 'abajo', 'pies'];
const PIEL = { f: new THREE.Color('#b78b70'), m: new THREE.Color('#a36a52') }, BLANCO = [1, 1, 1], _c = new THREE.Color();
const cortes = new Map(), pieles = new Map();
let listas = null, mosaicos = null;

/** El catálogo, ya ordenado: { prendas: Map id → prenda, telas, suya }. */
export const catalogo = () => listas ||= tabla('./datos/ropa.json').then(d => ({ ...d, prendas: new Map(d.prendas.map(p => [p.id, p])) })).catch(e => { listas = null; throw e; });

// ─────────────────────────────────────────── Telas ───────────────────────────────────────────
/** Estampados y tramas: dos pilas de mosaicos que comparte toda la ropa. Se cortan en pedazos para no detener la imagen. */
export function telas() {
  return mosaicos ||= (async () => {
    const { telas: t } = await catalogo();
    const pila = async (archivo, cuantos) => {
      const foto = await createImageBitmap(await (await fetch('./ropa/' + archivo)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), n = foto.width, todo = new Uint8Array(n * n * 4 * cuantos), c = document.createElement('canvas'); c.width = c.height = n;
      const x = c.getContext('2d', { willReadFrequently: true });
      for (let i = 0; i < cuantos; i++) { x.drawImage(foto, 0, -i * (n + 32) - 16); todo.set(x.getImageData(0, 0, n, n).data, i * n * n * 4); if (i % 6 === 5) await respira(); } foto.close();
      const r = new THREE.DataArrayTexture(todo, n, n, cuantos); Object.assign(r, { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, magFilter: THREE.LinearFilter, minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: true, anisotropy: 8, needsUpdate: true }); r.userData.comun = true; return r;
    };
    const [e, h] = await Promise.all([pila('estampados.webp', Object.keys(t.estampados).length), pila('tramas.webp', Object.keys(t.tramas).length)]);
    return { e: { value: e }, h: { value: h }, estampados: Object.entries(t.estampados), tramas: Object.entries(t.tramas) };
  })().catch(err => { mosaicos = null; throw err; });
}
// cómo se porta cada tela: [rugosidad, cuánto metal parece, cuánto se le ve el hilo, pelusa a contraluz]
const TACTO = { lino: [0.88, 0, 0.78, 0.18], algodon: [0.86, 0, 0.58, 0.16], punto: [0.90, 0, 0.72, 0.24], mezclilla: [0.84, 0, 0.82, 0.10], saten: [0.62, 0, 0.30, 0.34], lycra: [0.64, 0, 0.40, 0.24], lana: [0.92, 0, 0.62, 0.22], encaje: [0.70, 0, 0.9, 0.12], pique: [0.88, 0, 0.66, 0.16], terciopelo: [0.95, 0, 0.3, 1.1], cuero: [0.44, 0, 0.35, 0.06] };
// las que llevan algo cosido que brilla: lentejuelas y cristales (arriba de .3 de metal, cada piecita voltea para su lado)
const BRILLO = { lentejuela: [0.26, 0.55, 0.1, 0.1], pedreria: [0.34, 0.42, 0.2, 0.2] };
const metrosDe = (lista, n) => { const i = lista.findIndex(x => x[0] === n); return i < 0 ? [0, 0.3] : [i, lista[i][1]]; };

/** Los números de la tela de una prenda, listos para la gráfica. `p`: su renglón del catálogo. */
export function numeros(p, M) {
  const [e, em] = metrosDe(M.estampados, p.e || 'liso'), [h, hm] = metrosDe(M.tramas, p.t || 'algodon'), t = TACTO[p.t] || TACTO.algodon, lin = (c, d) => c ? _c.set(c).toArray() : d;
  return { a: lin(p.A, BLANCO), b: lin(p.B, lin(p.A, BLANCO)), c: lin(p.C, lin(p.B, BLANCO)), v: lin(p.V, lin(p.A, BLANCO)), f: lin(p.F, [0.86, 0.85, 0.82]), m: lin(p.M, [0.60, 0.50, 0.33]), l: lin(p.L, [0.10, 0.055, 0.030]), tela: [e, 1 / (em * (p.x || 1)), h, 1 / hm], tacto: BRILLO[p.e] ? BRILLO[p.e] : p.brilla ? [t[0] * 0.8, 0.35, t[2], t[3]] : t, botonMetal: p.M ? 1 : 0.15 };
}

const CAB_V = /* glsl */`
attribute vec2 _metro; attribute vec4 _dato; varying vec2 vMetro; varying vec4 vDato;
#ifdef ROPA_VARIAS
  attribute vec3 iA, iB, iC, iV; attribute vec4 iTela, iTacto; varying vec3 vA, vB, vC, vV; flat varying vec4 vTela, vTacto;
#endif`;
const CUE_V = /* glsl */`
vMetro = _metro; vDato = _dato;
#ifdef ROPA_VARIAS
  vA = iA; vB = iB; vC = iC; vV = iV; vTela = iTela; vTacto = iTacto;
#endif`;
const CAB_F = /* glsl */`
precision highp sampler2DArray; uniform sampler2DArray uEst, uHilo; varying vec2 vMetro; varying vec4 vDato;
uniform vec3 uF, uM, uL; uniform float uMetal;
#ifdef ROPA_VARIAS
  varying vec3 vA, vB, vC, vV; flat varying vec4 vTela, vTacto;
  #define uA vA
  #define uB vB
  #define uC vC
  #define uV vV
  #define uTela vTela
  #define uTacto vTacto
#else
  uniform vec3 uA, uB, uC, uV; uniform vec4 uTela, uTacto;
#endif
float gTela = 1.0, gHilo = 0.0; vec3 gRel = vec3( 0.0, 0.0, 1.0 ); vec4 gTrama = vec4( 0.5 );`;
const MAPA_F = /* glsl */`
{
  float parte = floor( vDato.g * 6.375 + 0.5 );                            // de qué es: 0 tela · 1 segundo color · 2 camisa de abajo · 3 botón · 4 cuero
  #ifdef USE_NORMALMAP
    gRel = texture2D( normalMap, vNormalMapUv ).xyz;
  #else
    gRel = vec3( 0.5, 0.5, 0.4 );
  #endif
  gRel = mix( gRel, vec3( 0.502, 0.502, 0.344 + 0.6 * step( 0.5, gRel.z ) ), vDato.b );      // vDato.b: aquí va liso (la cara de adentro del muslo, costura.js)
  float vivo = step( 0.5, gRel.z ), q = clamp( ( gRel.z - 0.6 * vivo ) / 0.4, 0.0, 1.0 ), costura = min( 1.0, q / 0.82 ), hilo = smoothstep( 0.90, 0.97, q );      // abajo de .82, sombra de la costura; arriba, el hilo de la puntada
  vec3 est = texture( uEst, vec3( vMetro.x * uTela.y, - vMetro.y * uTela.y, uTela.x ) ).rgb;
  gHilo = 1.0 - smoothstep( 1.4, 4.5, length( vViewPosition ) ); gTrama = texture( uHilo, vec3( vMetro.x * uTela.w, - vMetro.y * uTela.w, uTela.z ) );
  vec3 tela = mix( mix( uA, uB, clamp( est.r, 0.0, 1.0 ) ), uC, clamp( est.g, 0.0, 1.0 ) ) * ( 0.5 + est.b );
  if ( parte < 0.5 ) tela = mix( tela, uV, vivo ); else if ( parte < 1.5 ) tela = uV; else if ( parte < 2.5 ) tela = uF; else { gTela = 0.0; tela = parte < 3.5 ? uM : uL; }
  if ( gTela > 0.5 ) tela *= mix( 1.0, 0.62 + 0.76 * gTrama.b, uTacto.z * gHilo );
  if ( gTela > 0.5 && parte < 1.5 ) {
    float es = step( abs( uTela.z - 3.0 ), 0.5 ), cl = dot( tela, vec3( 0.3, 0.6, 0.1 ) );                                     // la mezclilla se deslava donde se talla: muslos, asiento, rodillas y el canto de cada costura
    float talla = exp( - pow( vMetro.x / 0.055, 2.0 ) ) * ( exp( - pow( ( vMetro.y - 0.70 ) / 0.13, 2.0 ) ) + 0.6 * exp( - pow( ( vMetro.y - 0.47 ) / 0.06, 2.0 ) ) ) * ( 0.75 + 0.5 * gTrama.b );
    tela = mix( tela, tela * 1.45 + 0.055, es * ( 0.55 * talla + 0.55 * smoothstep( 0.02, 0.14, 1.0 - costura ) * ( 0.35 + 0.65 * sin( ( vMetro.x + vMetro.y ) * 420.0 ) * sin( ( vMetro.x + vMetro.y ) * 173.0 ) ) ) );
    vec3 punta = mix( cl > 0.22 ? tela * 0.74 : tela * 1.55 + 0.022, vec3( 0.52, 0.27, 0.075 ), es * step( 0.02, tela.b - tela.r ) ); tela = mix( tela, punta, hilo * ( 1.0 - smoothstep( 3.0, 7.0, length( vViewPosition ) ) ) );
  }
  tela *= mix( 0.55, 1.0, costura ) * mix( 0.72, 1.0, vDato.r );
  if ( ! gl_FrontFacing ) tela *= 0.62;
  diffuseColor.rgb = tela;
}`;
const RUGO_F = /* glsl */`
float boton = step( 2.5, vDato.g * 6.375 ) * ( 1.0 - step( 3.5, vDato.g * 6.375 ) ); roughnessFactor = gTela > 0.5 ? uTacto.x : mix( 0.48, 0.30, boton );`;
const METAL_F = /* glsl */`
metalnessFactor = gTela > 0.5 ? uTacto.y : boton * uMetal;`;
const NORMAL_F = /* glsl */`
#ifdef USE_NORMALMAP_TANGENTSPACE
{
  vec2 r = gRel.xy * 2.0 - 1.0 - 0.0039; r += ( gTrama.rg * 2.0 - 1.0 ) * uTacto.z * gHilo * gTela;
  if ( uTacto.y > 0.3 ) { vec2 c = vMetro * 200.0; c.x += 0.5 * mod( floor( c.y ), 2.0 ); c = floor( c ); vec2 h = fract( sin( vec2( dot( c, vec2( 12.99, 78.23 ) ), dot( c, vec2( 39.35, 11.14 ) ) ) ) * vec2( 4375.5, 2319.7 ) ) - 0.5; r += h * 0.62 * gTela * ( 1.0 - smoothstep( 2.5, 8.0, length( vViewPosition ) ) ); } r *= normalScale;
  normal = normalize( tbn * vec3( r, sqrt( max( 0.05, 1.0 - dot( r, r ) ) ) ) );
}
#endif
{ float canto = pow( 1.0 - saturate( dot( normal, normalize( vViewPosition ) ) ), 2.5 ); diffuseColor.rgb *= 1.0 + gTela * uTacto.w * canto * 2.2; diffuseColor.rgb += gTela * uTacto.w * canto * 0.02; }`;
const SOMBRA_F = /* glsl */`
reflectedLight.indirectDiffuse *= mix( 0.45, 1.0, vDato.r ); reflectedLight.indirectSpecular *= vDato.r * vDato.r;`;

/** La tela de una prenda. `varias`: el mismo material sirve para muchas prendas distintas a la vez (cada una trae sus colores). */
export function materialRopa(p, M, { relieve = null, varias = false, falda = null } = {}) {
  const m = new THREE.MeshStandardMaterial({ name: 'ropa', side: THREE.DoubleSide, roughness: 1, metalness: 1, envMapIntensity: 0.8, normalMap: relieve }), n = p ? numeros(p, M) : null, u = { uEst: M.e, uHilo: M.h, uF: { value: n?.f || [0.86, 0.85, 0.82] }, uM: { value: n?.m || [0.60, 0.50, 0.33] }, uL: { value: n?.l || [0.10, 0.055, 0.030] }, uMetal: { value: n?.botonMetal ?? 0.6 } };
  if (!varias) Object.assign(u, { uA: { value: n.a }, uB: { value: n.b }, uC: { value: n.c }, uV: { value: n.v }, uTela: { value: new THREE.Vector4(...n.tela) }, uTacto: { value: new THREE.Vector4(...n.tacto) } });
  m.userData.ropa = true; m.userData.falda = !!falda; m.userData.numeros = u;
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u); if (!varias) sh.uniforms.uTocador = TOCADOR; const d = varias ? '#define ROPA_VARIAS\n' : 'uniform vec4 uTocador;\n', cambia = (s, k, t, antes) => { if (!s.includes(k)) console.warn('[ropa] no encuentro', k); return s.replace(k, antes === null ? t : k + '\n' + t); };
    sh.vertexShader = cambia(cambia(sh.vertexShader, '#include <common>', d + CAB_V), '#include <begin_vertex>', CUE_V); if (falda) { Object.assign(sh.uniforms, falda); sh.vertexShader = cambia(cambia(sh.vertexShader, '#include <skinning_pars_vertex>', FALDA_PARS), '#include <skinning_vertex>', FALDA_CUERPO); }
    let f = cambia(sh.fragmentShader, '#include <common>', d + CAB_F); f = cambia(f, '#include <map_fragment>', MAPA_F); f = cambia(f, '#include <roughnessmap_fragment>', RUGO_F); f = cambia(f, '#include <metalnessmap_fragment>', METAL_F); f = cambia(f, '#include <normal_fragment_maps>', NORMAL_F, null); sh.fragmentShader = cambia(f, '#include <aomap_fragment>', SOMBRA_F + (varias ? '' : TOCADOR_F));
  };
  m.customProgramCacheKey = () => 'ropa' + (varias ? 'V' : '') + (relieve ? 'r' : '') + (falda ? 'f' : ''); return m;
}

/** La sombra de una falda también rodea las piernas: si no, caería donde la tela ya no está. */
function sombraFalda(falda) {
  const m = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide }); m.onBeforeCompile = sh => { Object.assign(sh.uniforms, falda); sh.vertexShader = sh.vertexShader.replace('#include <skinning_pars_vertex>', '#include <skinning_pars_vertex>\n' + FALDA_PARS).replace('#include <skinning_vertex>', '#include <skinning_vertex>\n' + FALDA_CUERPO); };
  m.customProgramCacheKey = () => 'ropaS'; return m;
}

// ─────────────────────────────────────────── Cortes ───────────────────────────────────────────
const bits = s => { const b = atob(s), r = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) r[i] = b.charCodeAt(i); return r; };
function arregla(m) {                                                              // los nombres que entiende la tela: metros del patrón y datos (sombra, de qué es)
  const g = m.geometry; for (const [de, a] of [['uv1', '_metro'], ['color', '_dato']]) { g.setAttribute(a, g.attributes[de]); g.deleteAttribute(de); } g.userData.comun = true; return g;
}
/** Un corte: { alta, baja, relieve, tapa: [completa, ligera], manga }. Se baja una vez. */
export function corte(sexo, k) {
  const clave = sexo + '/' + k;
  if (!cortes.has(clave)) cortes.set(clave, modelo(`./ropa/${clave}.glb`).then(g => {
    const de = n => { let r = null; g.scene.traverse(o => { if (o.isMesh && o.name === n) r = o; }); return r; }, a = de('alta'), b = de('baja'), h = de('percha'), d = (a || h).userData, rel = (a || h).material.normalMap; if (rel) { rel.userData.comun = true; rel.colorSpace = THREE.NoColorSpace; rel.anisotropy = 4; }
    return { alta: a && arregla(a), baja: b && arregla(b), percha: h && arregla(h), relieve: rel, tapa: d.tapa?.map(bits), manga: d.manga || 0 };
  }).catch(e => { cortes.delete(clave); throw e; }));
  return cortes.get(clave);
}
function piel(sexo) {
  if (!pieles.has(sexo)) pieles.set(sexo, modelo(`./ropa/${sexo}/piel.glb`).then(g => {
    const r = {}; g.scene.traverse(o => { if (!o.isMesh) return; const q = o.geometry, c = q.attributes.color, n = c.count, z = new Float32Array(n * 3), t = new Float32Array(n * 3); for (let i = 0; i < n; i++) { z[i * 3] = 0.55; z[i * 3 + 2] = c.getW(i); t[i * 3] = c.getX(i); t[i * 3 + 1] = c.getY(i); t[i * 3 + 2] = c.getZ(i); } q.setAttribute('_zona', new THREE.BufferAttribute(z, 3)); q.setAttribute('color', new THREE.BufferAttribute(t, 3)); q.deleteAttribute('uv1'); q.userData.comun = true; r[o.name] = q; if (o.userData.brazo) r.brazo = o.userData.brazo; }); return r;
  }).catch(e => { pieles.delete(sexo); throw e; }));
  return pieles.get(sexo);
}
const HOMBRO = { f: [0.143, 1.403], m: [0.175, 1.463] };
/** Los brazos de la prenda, caídos, para exhibirla o retratarla sin nadie adentro. `s`: 'f' | 'm' */
export function brazosCaidos(g, s) {
  const r = g.clone(), q = r.attributes.position, n = r.attributes.normal, [hx, hy] = HOMBRO[s], cae = 0.44, C = Math.cos(0.617), S = Math.sin(0.617);
  for (let i = 0; i < q.count; i++) { const l = Math.sign(q.getX(i)), dx = Math.abs(q.getX(i)) - hx, dy = q.getY(i) - hy, t = dx * C - dy * S; if (t < -0.03 || Math.abs(dx * S + dy * C) > 0.13) continue; const u = Math.min(1, Math.max(0, (t + 0.03) / 0.17)), a = -cae * u * u * (3 - 2 * u), co = Math.cos(a), se = Math.sin(a); q.setXY(i, l * (hx + dx * co - dy * se), hy + dx * se + dy * co); const nx = n.getX(i) * l, ny = n.getY(i); n.setXY(i, l * (nx * co - ny * se), nx * se + ny * co); } return r;
}
/** La blusa por dentro de la falda: de la cintura para abajo no se dibuja, y antes de llegar se pega al cuerpo. `y`: a qué altura empieza la falda. */
export function fajada(g, y, es = () => true) {
  const p = g.attributes.position, q = new Float32Array(p.array); let zc = 0, m = 0; const manga = i => Math.abs(p.getX(i)) > 0.27 || !es(i);
  for (let i = 0; i < p.count; i++) if (Math.abs(p.getY(i) - y) < 0.05 && !manga(i)) { zc += p.getZ(i); m++; } zc /= m || 1;
  for (let i = 0; i < p.count; i++) { const u = manga(i) ? 0 : Math.min(1, Math.max(0, (y + 0.085 - p.getY(i)) / 0.085)); if (!u) continue; const x = p.getX(i), z = p.getZ(i) - zc, k = u * u * (3 - 2 * u) * 0.032 / (Math.hypot(x, z) + 0.01); q[i * 3] = x - x * k; q[i * 3 + 2] = zc + z - z * k; }      // hacia el centro del cuerpo: así los botones también se meten
  const r = recorta(g, v => p.getY(v) < y - 0.012 && Math.abs(p.getX(v)) < 0.27 && es(v)); r.setAttribute('position', new THREE.BufferAttribute(q, 3)); return r;
}
/** Un pantalón o una falda debajo de algo que va por fuera: de la orilla `y` para arriba se pega al cuerpo, para no asomarse. */
function recogida(g, y, es = () => true) {
  const p = g.attributes.position, q = new Float32Array(p.array), r = new THREE.BufferGeometry(); let zc = 0, m = 0; for (let i = 0; i < p.count; i++) if (p.getY(i) > y && es(i)) { zc += p.getZ(i); m++; } zc /= m || 1;
  for (let i = 0; i < p.count; i++) { const u = Math.min(1, Math.max(0, (p.getY(i) - y) / 0.06)); if (!u || !es(i)) continue; const x = p.getX(i), z = p.getZ(i) - zc, k = u * u * (3 - 2 * u) * 0.028 / (Math.hypot(x, z) + 0.01); q[i * 3] = x - x * k; q[i * 3 + 2] = zc + z - z * k; }      // hacia el centro del cuerpo: la pretina doblada mira hacia adentro
  for (const a in g.attributes) r.setAttribute(a, g.attributes[a]); r.setAttribute('position', new THREE.BufferAttribute(q, 3)); r.setIndex(g.index); r.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.95, 0), 1.35); return r;
}
/** Hasta dónde baja una falda. */
const bajo = g => { if (g.userData.bajo === undefined) { const p = g.attributes.position; let y = 9; for (let i = 0; i < p.count; i++) y = Math.min(y, p.getY(i)); g.userData.bajo = y; } return g.userData.bajo; };
/** La misma malla con sólo los triángulos que se ven: los que tienen sus tres puntos tapados se van. */
function recorta(g, tapados) {
  const i = g.index.array, s = []; for (let k = 0; k < i.length; k += 3) { const a = i[k], b = i[k + 1], c = i[k + 2]; if (!(tapados(a) && tapados(b) && tapados(c))) s.push(a, b, c); }
  const r = new THREE.BufferGeometry(); for (const n in g.attributes) r.setAttribute(n, g.attributes[n]); r.setIndex(s); r.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.95, 0), 1.35); return r;
}

/**
 * Viste un cuerpo. `raiz`: el objeto con sus mallas de piel y huesos (gltf.scene de cuerpoDe); `puesto`: { arriba, abajo, pies } con ids del catálogo,
 * null para dejarle lo suyo y 'nada' para pies descalzos. Devuelve { mallas, quita() }; no toca lo que no cambia. Un vestido o un traje van en `arriba` y ocupan también abajo.
 */
export async function viste(raiz, ficha, puesto, { ligera = false, capa = null, sombra = true } = {}) {
  const c = await catalogo(), M = await telas(), s = ficha.sexo, cual = ligera ? 'baja' : 'alta', ids = [...new Set(LUGARES.map(l => puesto[l]).filter(x => x && x !== 'nada'))], van = ids.map(id => c.prendas.get(id)).filter(p => p && p.s === s && !c.cortes[s][p.k].sola), quedan = new Set(LUGARES);
  for (const p of van) for (const l of c.cortes[s][p.k].ocupa) quedan.delete(l); if (puesto.pies === 'nada') quedan.delete('pies');
  const suyas = [], de = []; raiz.traverse(m => { if (m.isSkinnedMesh && m.name !== 'ropa' && m.name !== 'piel_ropa') suyas.push(m); }); const cu = suyas.find(m => m.material.name === 'cuerpo' && m.userData.piel), sk = (cu || suyas[0]).skeleton;
  const mallas = [], geos = [], pone = (g, mat, n) => { const m = new THREE.SkinnedMesh(g, mat); m.name = n; m.bind(sk, (cu || suyas[0]).bindMatrix); m.frustumCulled = false; m.castShadow = sombra; m.receiveShadow = true; if (capa !== null) m.layers.set(capa); mallas.push(m); return m; };
  const cs = await Promise.all(van.map(p => corte(s, p.k))), tapas = cs.map(k => k.tapa?.[ligera ? 1 : 0]), K = van.map(p => c.cortes[s][p.k]), fuera = Math.min(...K.map(k => k.fuera || 9)), faja = fuera < 9 ? 9 : Math.min(...K.map(k => k.mete || 9));      // una sudadera o un saco no se fajan, ni con falda alta
  // A la medida de quien se la pone. Primero el orden de las capas: lo que se faja va por dentro del pantalón; si no, el pantalón se recoge debajo de la orilla de lo de arriba
  const base = await cuerpoBase(s, ligera), cam = await campo(suyas, base), iA = K.findIndex(k => k.ocupa[0] === 'arriba'), iB = K.findIndex(k => k.ocupa[0] === 'abajo'), dos = iA >= 0 && K[iA].ocupa.includes('abajo'), pegada = base.find(m => m.material.name === 'camisa').geometry;
  const P = van.length || puesto.pies === 'nada' ? await piel(s) : null; if (P) entrepierna(P[cual], sk); const entero = P && aLaMedida(P[cual], cam), falda = entero && K.some(k => k.ocupa.includes('abajo')) ? piernas(entero, sk, (cu || suyas[0]).bindMatrix) : null; if (entero && entero !== P[cual]) geos.push(entero);
  const borde = dos || faja < 9 ? 0 : iA >= 0 ? (fuera < 9 ? fuera : orilla(cs[iA][cual])) : iB >= 0 ? orilla(pegada) : 0;
  let cuello = null;                                                                        // lo que tapa un cuello cerrado (costura.js)
  for (let i = 0; i < van.length; i++) {
    const p = van[i], k = K[i], o = cs[i][cual], esF = falda && esFalda(cs[i].alta, sk); if (esF) { pareja(o, sk); if (k.vuelo) sinForro(o); } else if (k.ocupa.includes('abajo')) entrepierna(o, sk); if (k.ocupa.includes('arriba')) { porDentro(o, sk, k.solapa); if (k.solapa && !k.cuello) solapa(o, sk); } let g = o; if (i === iB && borde) geos.push(g = recogida(g, borde - 0.01)); else if (i === iA && faja < 9 && !k.mete) geos.push(g = fajada(g, faja));
    const t = i === iA && !k.suelto ? talle(o, base, dos ? 0.98 : 0) : null, h0 = aLaMedida(g, cam, t), h = k.cuello ? cierraCuello(h0, suyas, entero, sk, k.cuello) : h0, _s = k.solapa && k.cuello && h !== h0 && solapa(h, sk); for (const x of new Set([h0, h])) if (x !== g) geos.push(x); const q = pone(h, materialRopa(p, M, { relieve: cs[i].relieve, falda: esF ? k.vuelo ? { ...falda, uVuelo: { value: k.vuelo } } : falda : null }), 'ropa'); cuello ||= h.userData.bajoCuello; if (esF && sombra) q.customDepthMaterial = sombraFalda(falda); await respira();
  }
  for (const l of quedan) { const t = c.suya[s][l]; if (t) tapas.push(bits(t[ligera ? 1 : 0])); }
  if (van.length || !quedan.has('pies')) {
    const y = entero.attributes.position, iF = ligera || !falda ? -1 : K.findIndex((k, i) => k.ocupa.includes('abajo') && cs[i][cual].userData.pareja), hasta = iF < 0 ? -1 : bajo(cs[iF][cual]) + 0.14, ab = iF < 0 ? null : K[iF].abre, sube = ab ? falda.uRodilla.value + ab[2] + 0.07 : 0, iC = falda ? K.findIndex((k, i) => k.ocupa.includes('abajo') && !cs[i][cual].userData.pareja) : -1, orilla = iC < 0 ? 9 : bajo(cs[iC][cual]),
      g = recorta(entero, v => { if (cuello?.(y.getX(v), y.getY(v), y.getZ(v))) return true; if (orilla > 0.5 && orilla < 0.7 && y.getY(v) > orilla - 0.005 && y.getY(v) < 0.8 && Math.abs(y.getX(v)) < 0.055) return true;      // short largo: la cara de adentro del muslo, tapada hasta la orilla
       if (y.getY(v) < hasta && (y.getY(v) < hasta - 0.14 || Math.abs(y.getX(v)) > 0.07) || ab && y.getY(v) < sube && Math.abs(y.getX(v) - ab[0]) < ab[1] + 0.05 && (y.getY(v) < falda.uRodilla.value - 0.13 || y.getZ(v) > falda.uOvalo.value[Math.min(23, Math.round(y.getY(v) / 0.04))].y)) return false; for (const t of tapas) if (t && t[v >> 3] >> (v & 7) & 1) return true; return false; }), mat = new THREE.MeshStandardMaterial({ name: 'cuerpo', vertexColors: true, roughness: 0.62 }); mat.color.copy(PIEL[s]); const f = ficha.piel || BLANCO; mat.color.r *= f[0]; mat.color.g *= f[1]; mat.color.b *= f[2];
    geos.push(g); alCuello(g, raiz, mat.color); const m = pone(g, mat, 'piel_ropa'), caja = new THREE.Group(); caja.add(m); preparaModelo({ scene: caja }, ficha, { sombras: sombra }); caja.remove(m);
  }
  /** Lo suyo que se queda puesto también entra en orden: su blusa se faja en la falda nueva, su pantalón se recoge debajo de la playera nueva. `todo`: el cuerpo ligero, con su ropa en una pieza. */
  const porCapas = (g, todo, l) => {
    const z = g.attributes._zona, de = (a, b) => todo ? v => { const y = z.getY(v); return y >= a && y < b; } : undefined;
    if (iB >= 0 && faja < 9 && quedan.has('arriba') && (todo || l === 'arriba')) return fajada(g, altoEn(cam, faja), de(-1, 0.16)); if (iA >= 0 && borde && quedan.has('abajo') && (todo || l === 'abajo')) return recogida(g, altoEn(cam, borde - 0.01), de(0.16, 0.5)); return g;
  };
  const manga = Math.max(0, ...cs.map(k => k.manga)), cambia = (m, g) => { if (g === m.geometry) return; geos.push(g); de.push(m); m.userData.entera = m.geometry; m.geometry = g; };
  return {
    mallas, quedan,
    /** Ya preparadas las mallas (mundo.estrena), se enseñan y se guarda lo que traía. */
    pon() { for (const m of suyas) { const l = m.userData.lugar; if (l === 'todo' && quedan.size < 3) cambia(m, porCapas(deLoSuyo(m.geometry, quedan), true)); else if (l && l !== 'todo' && !quedan.has(l)) { m.visible = false; de.push(m); } else if (m.material.name === 'camisa' || m.material.name === 'pantalon') cambia(m, porCapas(m.geometry, false, l)); else if (cuello && m.material.name === 'cabeza') { const q = m.geometry.attributes.position; cambia(m, recorta(m.geometry, v => cuello(q.getX(v), q.getY(v), q.getZ(v)))); } } for (const m of mallas) raiz.add(m); if (cu && (manga || !quedan.has('pies'))) cambia(cu, sinManga(cu.geometry, sk, manga, !quedan.has('pies'))); },
    quita() { for (const m of mallas) { m.removeFromParent(); m.material.dispose(); m.customDepthMaterial?.dispose(); } for (const g of geos) g.dispose(); for (const m of de) { m.visible = true; if (m.userData.entera) { m.geometry = m.userData.entera; delete m.userData.entera; } } },
  };
}
/** El escote es de la cabeza, que trae su propia foto de piel: la nuestra empieza de ese mismo tono y se va haciendo el del cuerpo en once centímetros. */
function alCuello(g, raiz, nuestra) {
  let ca = null; raiz.traverse(m => { if (m.isSkinnedMesh && m.material.name === 'cabeza' && m.geometry.attributes.uv && (!ca || m.geometry.attributes.position.count > ca.geometry.attributes.position.count)) ca = m; }); const foto = ca?.material.map?.image; if (!foto) return;
  if (!ca.userData.tonoCuello) {
    const n = 128, c = document.createElement('canvas'), x = c.getContext('2d', { willReadFrequently: true }); c.width = c.height = n; x.drawImage(foto, 0, 0, n, n); const d = x.getImageData(0, 0, n, n).data, p = ca.geometry.attributes.position, uv = ca.geometry.attributes.uv, s = [0, 0, 0]; let y0 = 9, k = 0; for (let i = 0; i < p.count; i++) y0 = Math.min(y0, p.getY(i));
    for (let i = 0; i < p.count; i++) if (p.getY(i) < y0 + 0.035) { const j = (Math.min(n - 1, Math.max(0, uv.getY(i) * n | 0)) * n + Math.min(n - 1, Math.max(0, uv.getX(i) * n | 0))) * 4; _c.setRGB(d[j] / 255, d[j + 1] / 255, d[j + 2] / 255, THREE.SRGBColorSpace); s[0] += _c.r; s[1] += _c.g; s[2] += _c.b; k++; }
    const t = ca.material.color; ca.userData.tonoCuello = [s[0] / k * t.r, s[1] / k * t.g, s[2] / k * t.b];
  }
  const q = ca.userData.tonoCuello, r = [q[0] / nuestra.r, q[1] / nuestra.g, q[2] / nuestra.b], v = g.attributes.color, a = new Float32Array(v.count * 3);
  for (let i = 0; i < v.count; i++) { const w = 1 - v.getX(i); a[i * 3] = 1 + (r[0] - 1) * w; a[i * 3 + 1] = v.getY(i) * (1 + (r[1] - 1) * w); a[i * 3 + 2] = v.getZ(i) * (1 + (r[2] - 1) * w); } g.setAttribute('color', new THREE.BufferAttribute(a, 3));
}
/** Con manga larga, el brazo de adentro sobra (y se asomaría al doblar el codo); y los pies que traía dentro de los tenis, también si se los quitó. */
function sinManga(g, sk, manga, sinPies) {
  const p = g.attributes.position, de = n => { const i = sk.bones.findIndex(b => b.name === n), v = new THREE.Vector3(); return i < 0 ? null : v.setFromMatrixPosition(new THREE.Matrix4().copy(sk.boneInverses[i]).invert()); }, A = de('brazo_i'), B = de('antebrazo_i'), C = de('mano_i'); if (!A || !B || !C) return g;
  const L = A.distanceTo(B), u = B.clone().sub(A).normalize(), w = C.clone().sub(B).normalize(), q = new THREE.Vector3(), d = new THREE.Vector3(), tapado = new Uint8Array(p.count);
  for (let i = 0; i < p.count; i++) { q.set(Math.abs(p.getX(i)), p.getY(i), p.getZ(i)); if (q.y < 0.3) tapado[i] = +sinPies; if (q.x < A.x) continue; const t = Math.max(d.copy(q).sub(A).dot(u), d.copy(q).sub(B).dot(w) > 0 ? L + d.dot(w) : -1); tapado[i] = t > 0.0 && t < manga - 0.03 ? 1 : 0; }
  return recorta(g, v => tapado[v]);
}
/** El cuerpo ligero trae toda su ropa en una pieza: se le deja sólo lo que no se cambió (_zona.y: 0 blusa · .33 pantalón · .66 placa · 1 tenis). */
function deLoSuyo(g, quedan) { const z = g.attributes._zona; return recorta(g, v => { const y = z.getY(v); return !quedan.has(y < 0.16 ? 'arriba' : y < 0.5 ? 'abajo' : y < 0.83 ? 'arriba' : 'pies'); }); }
