// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de ARTE: la colección de la isla. Todo es obra original (la pinta y la talla herramientas/arte/).
//   · CUADROS: datos/arte.json dice en qué paños de muro cabe cada uno (lo decide muros.py con rayos) y aquí se escoge la
//     obra, el marco, el paspartú y la luz. Cuatro llamadas de dibujo para todos: marcos+lienzos, sombra+resplandor en el
//     muro, lámparas de latón y su tubo de luz. De lejos salen de una hoja de miniaturas; al acercarse se baja la buena.
//   · ESCULTURAS: jardines y pedestales. Cuál va en cada sitio lo dice datos/arte.json (lo decide herramientas/arte/reparto.py;
//     aquí no se sortea nada). Materiales de piedra, bronce, vidrio… con la pátina, el canto gastado y la
//     sombra de los huecos que cada pieza trae medidos en sus vértices.
// Acercarse a una obra enseña su cédula; E (o el botón) la abre en grande.
import * as THREE from 'three';
import { modelo as cargaGLB, tabla, luego, respira } from '../nucleo/carga.js';
import { D } from '../nucleo/datos.js';
import { imagenDe } from '../nucleo/red.js';
import { indiceModelos, modeloDe, aLocal, cuartoEn } from '../nucleo/anclas.js';
import { matrizDe } from '../nucleo/modelos.js';
import { material, deriva } from '../materiales/materiales.js';

const RUTA = new URL('../../tex/arte/', import.meta.url).href, RUTA3D = new URL('../../modelos/arte/', import.meta.url).href;
const NIVELES = {                         // cuantos: cuadros a la vez · cerca: obras en buena resolución y su lado en píxeles · guardadas: esculturas que se quedan en memoria
  alta: { cuantos: 420, cerca: 18, lado: 1024, alcance: 1, bajas: 3, esculturas: 26, guardadas: 80 },
  media: { cuantos: 260, cerca: 12, lado: 768, alcance: 0.8, bajas: 2, esculturas: 18, guardadas: 50 },
  baja: { cuantos: 110, cerca: 7, lado: 512, alcance: 0.55, bajas: 1, esculturas: 10, guardadas: 28 },
};
const PAPEL = new Set(['tinta', 'botanica', 'cianotipo', 'geometria', 'acuarela', 'carbon', 'fotografia', 'topografia']);
const DORADAS = new Set(['hoja_oro', 'marmoleado', 'topografia']);
// Qué cuelga en cada lugar (los demás aceptan de todo)
const GUSTO = {
  ala: ['botanica', 'acuarela', 'cianotipo', 'marina', 'tinta', 'yeso', 'textil', 'campos', 'isla', 'flores', 'fotografia', 'selva', 'estratos', 'geometria', 'espatula', 'marmoleado'],
  spa: ['tinta', 'botanica', 'yeso', 'campos', 'estratos', 'acuarela', 'cianotipo', 'textil', 'marmoleado', 'fotografia'],
  cabina_spa: ['tinta', 'yeso', 'campos', 'botanica'],
  lobby: ['espatula', 'isla', 'marmoleado', 'hoja_oro', 'topografia', 'selva', 'campos', 'marina', 'cosmos', 'textil', 'estratos'],
  restaurante: ['espatula', 'flores', 'selva', 'marmoleado', 'hoja_oro', 'cosmos', 'marina', 'carbon', 'campos', 'fotografia', 'textil'],
  club_nautico: ['marina', 'topografia', 'acuarela', 'fotografia', 'cianotipo', 'carbon', 'geometria'],
};
// Marcos: color, veta (0 liso … 1 madera), metal, aspereza, ancho, fondo (m)
const MARCOS = {
  nogal: [[0.115, 0.058, 0.030], 1, 0, 0.42, 0.030, 0.038], roble: [[0.46, 0.31, 0.18], 1, 0, 0.55, 0.024, 0.032], negro: [[0.018, 0.017, 0.016], 0.35, 0, 0.38, 0.018, 0.034],
  laton: [[0.80, 0.58, 0.27], 0.12, 1, 0.30, 0.012, 0.034], blanco: [[0.80, 0.78, 0.73], 0.15, 0, 0.45, 0.026, 0.046], dorado: [[0.70, 0.46, 0.18], 0.45, 0.9, 0.40, 0.052, 0.050], teca: [[0.27, 0.145, 0.07], 1, 0, 0.48, 0.034, 0.044],
};
const NOMBRES = Object.keys(MARCOS);
const DE_SERIE = {
  marina: ['nogal', 'dorado', 'roble', 'teca'], isla: ['dorado', 'nogal', 'teca'], selva: ['negro', 'nogal', 'laton'], flores: ['dorado', 'nogal', 'negro'], espatula: ['negro', 'roble', 'laton'], campos: ['roble', 'negro', 'blanco'],
  tinta: ['negro', 'roble', 'nogal'], botanica: ['roble', 'nogal', 'laton'], cianotipo: ['roble', 'blanco', 'negro'], marmoleado: ['laton', 'negro'], topografia: ['nogal', 'laton', 'negro'], geometria: ['roble', 'negro', 'blanco'],
  hoja_oro: ['negro', 'nogal'], textil: ['teca', 'roble'], acuarela: ['roble', 'blanco', 'laton'], cosmos: ['negro', 'laton'], carbon: ['negro', 'nogal'], fotografia: ['negro'], estratos: ['blanco', 'roble'], yeso: ['blanco', 'roble'],
};
const azar = (...n) => { let h = 2166136261; for (const x of n) { h ^= x + 0x9e3779b9; h = Math.imul(h, 16777619); h ^= h >>> 13; } h = Math.imul(h ^ (h >>> 16), 2246822507); return ((h ^ (h >>> 15)) >>> 0) / 4294967296; };
const RUIDO = `
float h3( vec3 p ) { p = fract( p * 0.3183099 + vec3( 0.71, 0.113, 0.419 ) ); p *= 17.0; return fract( p.x * p.y * p.z * ( p.x + p.y + p.z ) ); }
float n3( vec3 x ) { vec3 i = floor( x ), f = fract( x ); f = f * f * ( 3.0 - 2.0 * f );
  return mix( mix( mix( h3( i ), h3( i + vec3( 1, 0, 0 ) ), f.x ), mix( h3( i + vec3( 0, 1, 0 ) ), h3( i + vec3( 1, 1, 0 ) ), f.x ), f.y ), mix( mix( h3( i + vec3( 0, 0, 1 ) ), h3( i + vec3( 1, 0, 1 ) ), f.x ), mix( h3( i + vec3( 0, 1, 1 ) ), h3( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }
float fbm( vec3 p ) { return 0.52 * n3( p ) + 0.27 * n3( p * 2.03 + 3.1 ) + 0.14 * n3( p * 4.1 + 7.7 ) + 0.07 * n3( p * 8.3 + 1.3 ); }
vec3 relieveDe( vec3 pos, vec3 n, float dx, float dy ) { vec3 sx = dFdx( pos ), sy = dFdy( pos ), r1 = cross( sy, n ), r2 = cross( n, sx ); float d = dot( sx, r1 ); vec3 g = sign( d ) * ( dx * r1 + dy * r2 ); return normalize( abs( d ) * n - g ); }
`;

/** Marco con moldura + lienzo, en una sola geometría que el sombreador estira al tamaño de cada obra. */
function geoMarco() {
  const pos = [], nor = [], ap = [], ind = [], PERF = [[1, 0], [1, 0.84], [0.84, 1], [0.36, 1], [0.14, 0.88], [0, 0.62], [0, 0.40]];
  const E = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  for (let l = 0; l < 4; l++) {
    const a = E[l], b = E[(l + 1) % 4], fx = (a[0] + b[0]) / 2, fy = (a[1] + b[1]) / 2;
    for (let s = 0; s < PERF.length - 1; s++) {
      const [o0, p0] = PERF[s], [o1, p1] = PERF[s + 1], nx = p1 - p0, nz = o0 - o1, L = Math.hypot(nx, nz), k = pos.length / 3;   // normal hacia afuera del perfil
      for (const [c, o, p] of [[a, o0, p0], [b, o0, p0], [b, o1, p1], [a, o1, p1]]) { pos.push(c[0], c[1], 0); nor.push(fx * nx / L, fy * nx / L, nz / L); ap.push(o, p, 0, l % 2); }
      ind.push(k, k + 1, k + 2, k, k + 2, k + 3);
    }
  }
  const k = pos.length / 3;
  for (const c of E) { pos.push(c[0], c[1], 0); nor.push(0, 0, 1); ap.push(0, 0.42, 1, 0); }
  ind.push(k, k + 1, k + 2, k, k + 2, k + 3);
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('aP', new THREE.Float32BufferAttribute(ap, 4)); g.setIndex(ind);
  return g;
}

function materialCuadro(u) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6, metalness: 0 }); m.customProgramCacheKey = () => 'arte:cuadro';
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
attribute vec4 aP, aT, aO, aL;   // aT: ancho, alto, ancho del marco, fondo · aO: miniatura, buena (−1 = no), paspartú, marco · aL: luz, relieve, oro, papel
varying vec2 vQ; varying vec3 vPz; flat varying vec4 vT, vO, vL; varying float vLienzo; flat varying float vLado;`)
      .replace('#include <begin_vertex>', `vec2 _s = position.xy * ( aT.xy * 0.5 + aP.x * aT.z );
vec3 transformed = vec3( _s, aP.y * aT.w + 0.002 );
vQ = position.xy * aT.xy * 0.5; vPz = vec3( _s, aP.y ); vT = aT; vO = aO; vL = aL; vLienzo = aP.z; vLado = aP.w;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
precision highp sampler2DArray;
uniform sampler2DArray uLejos, uCerca; uniform float uLuz; uniform vec4 uMarco[ ${NOMBRES.length} ]; uniform vec4 uMarco2[ ${NOMBRES.length} ];
varying vec2 vQ; varying vec3 vPz; flat varying vec4 vT, vO, vL; varying float vLienzo; flat varying float vLado;
float _rug = 0.6, _met = 0.0, _alt = 0.0, _amp = 0.0; vec3 _emi = vec3( 0.0 );
${RUIDO}`)
      .replace('#include <map_fragment>', `
if ( vLienzo > 0.5 ) {
  vec2 mitad = vT.xy * 0.5, art = mitad - vO.z, uv = vQ / art * 0.5 + 0.5; uv.y = 1.0 - uv.y;
  vec2 gx = dFdx( uv ), gy = dFdy( uv ); vec3 c; vec2 fuera = abs( vQ ) - art; float b = max( fuera.x, fuera.y );
  vec4 t = vO.y > -0.5 ? textureGrad( uCerca, vec3( clamp( uv, 0.0, 1.0 ), vO.y ), gx, gy ) : textureGrad( uLejos, vec3( clamp( uv, 0.004, 0.996 ), vO.x ), gx, gy );
  c = t.rgb; float al = vO.y > -0.5 ? clamp( ( t.a - 0.55 ) / 0.45, 0.0, 1.0 ) : 0.4;
  _alt = al; _amp = vL.y; _rug = mix( mix( 0.62, 0.38, al ), 0.92, vL.w );
  float oro = vL.z * smoothstep( 0.10, 0.26, c.r - c.b ) * smoothstep( 0.18, 0.40, c.r ); _met = 0.82 * oro; _rug = mix( _rug, 0.30 + 0.14 * n3( vec3( vQ * 240.0, 1.0 ) ), oro );
  if ( vO.z > 0.001 && b > 0.0 ) {                                        // paspartú de algodón con su bisel a 45°
    float bis = smoothstep( 0.0055, 0.0045, b ); vec3 car = vec3( 0.86, 0.84, 0.79 ) * ( 0.97 + 0.05 * n3( vec3( vQ * 900.0, 2.0 ) ) );
    float dir = fuera.x > fuera.y ? 0.90 : ( vQ.y > 0.0 ? 0.70 : 1.06 );
    c = mix( car, vec3( 0.93, 0.92, 0.89 ) * dir, bis ); _alt = 0.0; _amp = 0.0; _rug = 0.95; _met = 0.0;
  } else if ( vO.z > 0.001 ) c *= 1.0 - 0.30 * exp( b / 0.004 );
  vec2 q = mitad - abs( vQ ); float arriba = mitad.y - vQ.y;
  float som = 1.0 - 0.30 * exp( - min( q.x, q.y ) / ( 0.35 * vT.w ) ) - 0.30 * exp( - arriba / ( 1.1 * vT.w ) );
  c *= som; diffuseColor.rgb = c;
  float h = clamp( arriba / vT.y, 0.0, 1.0 ), cono = exp( - pow( vQ.x / ( vT.x * ( 0.36 + 0.40 * h ) ), 2.0 ) );
  _emi = c * vec3( 1.0, 0.84, 0.64 ) * uLuz * vL.x * mix( 1.0, 0.30, pow( h, 0.85 ) ) * ( 0.42 + 0.58 * cono );
} else {
  vec4 A = uMarco[ int( vO.w + 0.5 ) ], B = uMarco2[ int( vO.w + 0.5 ) ]; vec3 p = vLado > 0.5 ? vPz.yxz : vPz.xyz; float se = vO.x * 1.7;
  float v = fbm( vec3( p.x * 5.0, p.y * 95.0, p.z * 3.0 + se ) ), poro = smoothstep( 0.62, 0.80, n3( vec3( p.x * 26.0, p.y * 720.0, se ) ) );
  vec3 c = A.rgb * mix( 1.0, ( 0.58 + 0.86 * v ) * ( 1.0 - 0.38 * poro ), A.w );
  c *= 0.90 + 0.10 * smoothstep( 0.0, 0.5, vPz.z ); diffuseColor.rgb = c; _met = B.x; _rug = B.y * ( 0.85 + 0.3 * v ); _alt = v * A.w; _amp = 0.0002;
  _emi = c * vec3( 1.0, 0.84, 0.64 ) * uLuz * vL.x * 0.35 * smoothstep( - 0.2, 0.6, vPz.y / vT.y );
}`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = _rug;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = _met;')
      .replace('#include <normal_fragment_maps>', `{ float lod = length( fwidth( vPz.xy ) ); float k = _amp * smoothstep( 0.010, 0.0015, lod ); if ( k > 0.0 ) normal = relieveDe( - vViewPosition, normal, dFdx( _alt ) * k, dFdy( _alt ) * k ); }`)
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += _emi;');
  };
  return m;
}

/** Sombra que el cuadro echa sobre el muro y, encima, el resplandor tibio de su lámpara. */
function materialHalo(u) {
  return new THREE.ShaderMaterial({
    uniforms: u, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    vertexShader: `#include <common>
attribute vec4 aT, aL; varying vec2 vQ; varying vec4 vT; varying float vLz;
void main() { vec2 m = aT.xy * 0.5 + aT.z; vQ = position.xy * ( m + 0.30 ); vT = vec4( m, aT.w, 0.0 ); vLz = aL.x; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4( vQ, 0.0015, 1.0 ); }`,
    fragmentShader: `varying vec2 vQ; varying vec4 vT; varying float vLz; uniform float uLuz;
void main() { vec2 d = abs( vQ - vec2( 0.0, - 0.55 * vT.z ) ) - vT.xy; float f = length( max( d, 0.0 ) ) + min( max( d.x, d.y ), 0.0 );
  float borde = min( 1.0, min( vT.x + 0.30 - abs( vQ.x ), vT.y + 0.30 - abs( vQ.y ) ) / 0.10 );
  float som = 0.42 * exp( - max( f, 0.0 ) / ( 0.9 * vT.z ) ) * ( vQ.y > vT.y ? 0.35 : 1.0 ) * borde;
  vec2 e = abs( vQ ) - vT.xy; float g = length( max( e, 0.0 ) ), lz = uLuz * vLz * 0.16 * exp( - g / 0.13 ) * smoothstep( - 0.6, 1.0, vQ.y / vT.y ) * borde;
  gl_FragColor = vec4( vec3( 1.0, 0.80, 0.56 ) * lz, som );
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`,
  });
}

function geoLampara() {                                                      // barra (a lo largo de x, mide 1) y su brazo
  const barra = new THREE.CylinderGeometry(0.0125, 0.0125, 1, 12, 1).rotateZ(Math.PI / 2).translate(0, 0.115, 0.150), brazo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[0, 0.012, 0.004], [0, 0.075, 0.02], [0, 0.128, 0.075], [0, 0.120, 0.146]].map(v => new THREE.Vector3(...v))), 14, 0.0055, 8), base = new THREE.CylinderGeometry(0.021, 0.021, 0.008, 18).rotateX(Math.PI / 2).translate(0, 0.012, 0.004);
  const luz = new THREE.PlaneGeometry(0.94, 0.012).rotateX(Math.PI / 2 + 0.75).translate(0, 0.1035, 0.1415);
  return { barra, brazo, base, luz };
}

// ── Materias de escultura ─────────────────────────────────
// a, b: tonos · v: veta [color, fuerza, frecuencia] · k: fondo de los huecos [color, fuerza] · e: canto gastado [color, fuerza] · f: escala del moteado · g: grano · t: cuánta luz deja pasar
const MATERIAS = {
  marmol: { a: [0.86, 0.84, 0.80], b: [0.72, 0.71, 0.69], f: 2.2, v: [[0.36, 0.36, 0.38], 0.55, 2.6], k: [[0.42, 0.36, 0.28], 0.45], e: [[0.95, 0.94, 0.91], 0.3], r: 0.24, t: 0.10 },
  marmol_negro: { a: [0.020, 0.020, 0.023], b: [0.040, 0.040, 0.045], f: 3, v: [[0.72, 0.69, 0.62], 0.85, 1.9], k: [[0.006, 0.006, 0.006], 0.5], e: [[0.09, 0.09, 0.09], 0.4], r: 0.12 },
  travertino: { a: [0.66, 0.55, 0.42], b: [0.52, 0.41, 0.29], f: 3, capas: 1, v: [[0.36, 0.26, 0.17], 0.45, 7], k: [[0.24, 0.17, 0.11], 0.6], e: [[0.77, 0.68, 0.55], 0.4], r: 0.62, g: 0.6 },
  alabastro: { a: [0.88, 0.78, 0.63], b: [0.78, 0.60, 0.42], f: 2.4, v: [[0.56, 0.33, 0.17], 0.4, 3], k: [[0.50, 0.28, 0.13], 0.5], e: [[0.97, 0.91, 0.80], 0.3], r: 0.30, t: 0.55, l: [1.0, 0.60, 0.28] },
  onix: { a: [0.72, 0.42, 0.16], b: [0.90, 0.72, 0.44], f: 2, capas: 1, v: [[0.32, 0.12, 0.04], 0.8, 4.5], k: [[0.25, 0.10, 0.03], 0.5], e: [[0.95, 0.80, 0.55], 0.3], r: 0.10, t: 0.65, l: [1.0, 0.48, 0.14] },
  jade: { a: [0.13, 0.33, 0.21], b: [0.33, 0.52, 0.37], f: 3.2, v: [[0.70, 0.78, 0.66], 0.35, 2.4], k: [[0.03, 0.10, 0.06], 0.6], e: [[0.52, 0.70, 0.53], 0.4], r: 0.14, t: 0.35, l: [0.42, 0.95, 0.55] },
  obsidiana: { a: [0.010, 0.010, 0.012], b: [0.020, 0.018, 0.020], f: 2, v: [[0.16, 0.12, 0.08], 0.5, 3], k: [[0.004, 0.004, 0.004], 0.5], e: [[0.07, 0.07, 0.08], 0.3], r: 0.05 },
  basalto: { a: [0.105, 0.105, 0.110], b: [0.165, 0.160, 0.155], f: 12, k: [[0.035, 0.035, 0.036], 0.7], e: [[0.27, 0.265, 0.255], 0.7], r: 0.80, g: 1.0 },
  yeso: { a: [0.80, 0.77, 0.71], b: [0.73, 0.70, 0.64], f: 5, k: [[0.38, 0.33, 0.27], 0.45], e: [[0.88, 0.86, 0.81], 0.4], r: 0.90, g: 0.25 },
  terracota: { a: [0.50, 0.215, 0.115], b: [0.62, 0.30, 0.17], f: 5, k: [[0.20, 0.07, 0.035], 0.6], e: [[0.74, 0.43, 0.28], 0.6], r: 0.82, g: 0.45 },
  teca: { a: [0.27, 0.135, 0.060], b: [0.47, 0.265, 0.125], f: 2, madera: 1, k: [[0.08, 0.035, 0.015], 0.6], e: [[0.60, 0.37, 0.19], 0.4], r: 0.42, g: 0.15 },
  bronce: { a: [0.42, 0.245, 0.105], b: [0.28, 0.150, 0.065], f: 3.5, m: 1, k: [[0.055, 0.032, 0.018], 0.85], e: [[0.88, 0.62, 0.31], 0.85], r: 0.34 },
  bronce_patina: { a: [0.235, 0.140, 0.070], b: [0.150, 0.095, 0.052], f: 3.5, m: 1, patina: [0.165, 0.365, 0.315], k: [[0.10, 0.27, 0.235], 0.7], e: [[0.80, 0.53, 0.25], 0.8], r: 0.42 },
  corten: { a: [0.265, 0.098, 0.036], b: [0.40, 0.165, 0.058], f: 6, k: [[0.085, 0.030, 0.014], 0.7], e: [[0.50, 0.24, 0.10], 0.4], r: 0.86, g: 0.6, chorrea: 1 },
  cobre: { a: [0.80, 0.40, 0.245], b: [0.63, 0.29, 0.170], f: 4, m: 1, k: [[0.15, 0.065, 0.040], 0.7], e: [[0.97, 0.66, 0.50], 0.6], r: 0.28 },
  oro: { a: [0.90, 0.61, 0.24], b: [0.80, 0.50, 0.18], f: 5, m: 1, k: [[0.32, 0.14, 0.04], 0.6], e: [[1.0, 0.80, 0.45], 0.5], r: 0.22 },
  acero_espejo: { a: [0.80, 0.81, 0.82], b: [0.77, 0.78, 0.79], f: 2, m: 1, k: [[0.22, 0.23, 0.24], 0.4], e: [[0.92, 0.93, 0.94], 0.3], r: 0.045 },
  laca_coral: { a: [0.66, 0.085, 0.050], b: [0.60, 0.070, 0.045], f: 2, k: [[0.20, 0.015, 0.012], 0.6], e: [[0.85, 0.22, 0.14], 0.3], r: 0.13 },
  ceramica: { a: [0.84, 0.82, 0.77], b: [0.76, 0.72, 0.64], f: 7, v: [[0.22, 0.30, 0.38], 0.10, 9], k: [[0.40, 0.42, 0.40], 0.5], e: [[0.62, 0.45, 0.30], 0.35], r: 0.17 },
  ceramica_celadon: { a: [0.36, 0.52, 0.45], b: [0.49, 0.63, 0.54], f: 5, k: [[0.11, 0.24, 0.20], 0.75], e: [[0.76, 0.80, 0.68], 0.65], r: 0.13 },
  vidrio_mar: { a: [0.055, 0.36, 0.40], b: [0.11, 0.52, 0.52], f: 1.6, k: [[0.015, 0.15, 0.21], 0.6], e: [[0.60, 0.92, 0.90], 0.7], r: 0.045, t: 0.6, l: [0.16, 0.85, 0.85], o: 0.80 },
  vidrio_ambar: { a: [0.62, 0.23, 0.035], b: [0.80, 0.38, 0.075], f: 1.6, k: [[0.27, 0.06, 0.01], 0.6], e: [[1.0, 0.78, 0.42], 0.7], r: 0.045, t: 0.7, l: [1.0, 0.42, 0.08], o: 0.84 },
  vidrio_cobalto: { a: [0.020, 0.075, 0.42], b: [0.045, 0.17, 0.62], f: 1.6, k: [[0.006, 0.018, 0.15], 0.6], e: [[0.45, 0.68, 1.0], 0.7], r: 0.045, t: 0.6, l: [0.14, 0.36, 1.0], o: 0.84 },
  barro_negro: { a: [0.026, 0.025, 0.027], b: [0.046, 0.044, 0.045], f: 6, k: [[0.10, 0.095, 0.09], 0.55], e: [[0.075, 0.073, 0.075], 0.5], r: 0.30, g: 0.12 },      // bruñido: brilla lo que tocó la piedra; lo hondo queda mate y cenizo
  barro_claro: { a: [0.60, 0.42, 0.27], b: [0.70, 0.53, 0.36], f: 6, k: [[0.30, 0.16, 0.08], 0.6], e: [[0.80, 0.66, 0.49], 0.5], r: 0.86, g: 0.5 },
  cantera_rosa: { a: [0.60, 0.40, 0.33], b: [0.50, 0.315, 0.255], f: 9, v: [[0.70, 0.58, 0.50], 0.35, 5], k: [[0.24, 0.125, 0.095], 0.65], e: [[0.74, 0.56, 0.47], 0.5], r: 0.88, g: 0.9 },
  cedro: { a: [0.36, 0.135, 0.062], b: [0.52, 0.235, 0.115], f: 2, madera: 1, k: [[0.10, 0.030, 0.014], 0.65], e: [[0.66, 0.35, 0.19], 0.45], r: 0.46, g: 0.12 },
  parota: { a: [0.235, 0.135, 0.070], b: [0.48, 0.315, 0.170], f: 2.6, madera: 1, v: [[0.085, 0.045, 0.024], 0.5, 2.2], k: [[0.070, 0.035, 0.018], 0.6], e: [[0.60, 0.42, 0.25], 0.4], r: 0.40, g: 0.12 },
  laton: { a: [0.76, 0.56, 0.26], b: [0.64, 0.44, 0.18], f: 4, m: 1, k: [[0.14, 0.085, 0.030], 0.75], e: [[0.96, 0.80, 0.50], 0.6], r: 0.27 },
  aluminio: { a: [0.62, 0.63, 0.64], b: [0.52, 0.53, 0.545], f: 7, m: 1, k: [[0.12, 0.125, 0.135], 0.7], e: [[0.82, 0.83, 0.84], 0.6], r: 0.44, g: 0.2 },
  hierro: { a: [0.040, 0.038, 0.037], b: [0.070, 0.064, 0.060], f: 8, k: [[0.085, 0.040, 0.022], 0.5], e: [[0.17, 0.16, 0.155], 0.6], r: 0.52, g: 0.35 },
  esmalte_azul: { a: [0.018, 0.080, 0.255], b: [0.035, 0.180, 0.400], f: 5, k: [[0.006, 0.022, 0.100], 0.65], e: [[0.50, 0.62, 0.66], 0.55], r: 0.12 },
};
// El acento: una segunda materia dentro de la misma pieza («basalto+agua»). Va en el mismo dibujo: dónde sí y dónde no lo dice cada vértice.
const ACENTOS = {
  oro: { c: [0.90, 0.61, 0.24], m: 1, r: 0.22 }, laton: { c: [0.78, 0.57, 0.27], m: 1, r: 0.28 }, plata: { c: [0.80, 0.81, 0.82], m: 1, r: 0.16 }, hierro: { c: [0.045, 0.042, 0.040], m: 0.4, r: 0.45 },
  coral: { c: [0.66, 0.085, 0.050], m: 0, r: 0.14 }, negro: { c: [0.014, 0.014, 0.016], m: 0, r: 0.12 }, blanco: { c: [0.82, 0.79, 0.73], m: 0, r: 0.45 }, azul: { c: [0.022, 0.110, 0.310], m: 0, r: 0.12 }, verde: { c: [0.085, 0.255, 0.150], m: 0, r: 0.30 }, barro: { c: [0.52, 0.225, 0.12], m: 0, r: 0.8 },
  cuerda: { c: [0.58, 0.47, 0.32], m: 0, r: 0.9 }, madera: { c: [0.30, 0.155, 0.072], m: 0, r: 0.45 }, luz: { c: [1.0, 0.70, 0.34], m: 0, r: 0.3, luz: 1 }, agua: { c: [0.050, 0.130, 0.135], m: 0, r: 0.05, agua: 1 },
};
const TECNICA = { marmol: 'Mármol tallado', marmol_negro: 'Mármol negro', travertino: 'Travertino', alabastro: 'Alabastro', onix: 'Ónix miel', jade: 'Jade', obsidiana: 'Obsidiana pulida', basalto: 'Basalto de la isla', yeso: 'Yeso directo', terracota: 'Terracota', teca: 'Teca tallada', bronce: 'Bronce', bronce_patina: 'Bronce con pátina de mar', corten: 'Acero corten', cobre: 'Cobre', oro: 'Bronce dorado', acero_espejo: 'Acero pulido a espejo', laca_coral: 'Laca coral', ceramica: 'Cerámica de alta temperatura', ceramica_celadon: 'Cerámica celadón', vidrio_mar: 'Vidrio soplado', vidrio_ambar: 'Vidrio soplado',
  vidrio_cobalto: 'Vidrio soplado cobalto', barro_negro: 'Barro negro bruñido', barro_claro: 'Barro claro sin esmalte', cantera_rosa: 'Cantera rosa', cedro: 'Cedro rojo tallado', parota: 'Parota tallada', laton: 'Latón', aluminio: 'Aluminio fundido', hierro: 'Hierro forjado', esmalte_azul: 'Cerámica con esmalte azul',
  '+oro': 'hoja de oro', '+laton': 'latón', '+plata': 'plata', '+hierro': 'hierro', '+coral': 'laca coral', '+negro': 'laca negra', '+blanco': 'esmalte blanco', '+azul': 'esmalte azul', '+verde': 'esmalte verde', '+barro': 'barro', '+cuerda': 'henequén', '+madera': 'madera', '+luz': 'luz', '+agua': 'agua' };
/** «Basalto de la isla y agua»: la técnica que se lee en la cédula. */
export const tecnicaDe = m => { const [a, b] = m.split('+'); return (TECNICA[a] || '') + (b ? ` y ${TECNICA['+' + b]}` : ''); };
// Lo que se mueve con la brisa. Cada parte de una pieza trae en su color el número de su movimiento (los nombres están en herramientas/arte/taller.py):
// 0–5 giran sobre su eje a su propio paso · 6–8 buscan el viento, como veleta · 9–11 cuelgan y se mecen · 12–13 flexionan como junco · 15 quieto.
const MUEVE = `
vec3 _eje = vec3( 0.0, 1.0, 0.0 ); float _an = 0.0, _al = 0.0;
void mueveArte( inout vec3 p, float k ) {
  if ( k > 14.5 ) return; float t = uBrisa + dot( modelMatrix[ 3 ].xz, vec2( 0.37, 0.53 ) ), racha = 1.8 * sin( t * 0.23 ) + 0.7 * sin( t * 0.61 );
  if ( k < 5.5 ) _an = ( mod( k, 2.0 ) < 0.5 ? 1.0 : - 1.0 ) * ( 0.22 + 0.17 * mod( floor( k * 0.5 ) + 1.0, 3.0 ) ) * ( t + racha );
  else if ( k < 8.5 ) _an = ( 0.62 - 0.16 * ( k - 6.0 ) ) * ( sin( t * 0.31 + k ) * 0.7 + sin( t * 0.83 + k * 2.1 ) * 0.3 );
  else if ( k < 11.5 ) { _eje = vec3( 0.0, 0.0, 1.0 ); _al = 0.9; _an = 0.085 * sin( t * 1.45 + k * 2.4 ) * ( 0.7 + 0.3 * sin( t * 0.27 + k ) ); }
  else { p.x += 0.035 * p.y * p.y * ( sin( t * 0.9 + k * 2.0 ) + 0.4 * sin( t * 2.3 + k ) ); return; }
  float c = cos( _an ), s = sin( _an ); p.y -= _al; p = _eje.y > 0.5 ? vec3( p.x * c + p.z * s, p.y, p.z * c - p.x * s ) : vec3( p.x * c - p.y * s, p.x * s + p.y * c, p.z ); p.y += _al;
}
vec3 giraArte( vec3 n ) { float c = cos( _an ), s = sin( _an ); return _eje.y > 0.5 ? vec3( n.x * c + n.z * s, n.y, n.z * c - n.x * s ) : vec3( n.x * c - n.y * s, n.x * s + n.y * c, n.z ); }
`;
const v3 = c => `vec3( ${c.map(x => x.toFixed(4)).join(', ')} )`, f1 = (x = 0) => (+x).toFixed(4);

export function materiaDe(nombre, u) {
  const [base, segunda] = nombre.split('+'), d = { ...(MATERIAS[base] || MATERIAS.marmol) }, ac = ACENTOS[segunda];
  if (nombre === 'teca' || nombre === 'travertino') { const v = deriva(nombre), x = c => c.map((y, i) => y * v[i]); d.a = x(d.a); d.b = x(d.b); d.k = [x(d.k[0]), d.k[1]]; d.e = [x(d.e[0]), d.e[1]]; }   // sigue a la paleta de la isla
  const m = new THREE.MeshStandardMaterial({ roughness: d.r, metalness: d.m || 0, envMapIntensity: d.m ? 1.15 : 1 });
  if (d.o) { m.transparent = true; m.opacity = d.o; }
  m.name = 'arte:' + nombre; const programa = `arte:${base}${ac ? (ac.agua ? '+agua' : ac.luz ? '+luz' : '+') : ''}`; m.customProgramCacheKey = () => programa;      // un programa por materia; el color del acento va aparte
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u, ac && { uAcento: { value: new THREE.Vector3(...ac.c) }, uAcBrillo: { value: new THREE.Vector2(ac.r, ac.m) } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aMat; uniform float uBrisa; varying vec4 vMat; varying vec3 vOb; varying vec3 vNo; varying float vAl;' + MUEVE)
      .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nvec3 _pm = position; float _cl = floor( aMat.a * 255.0 + 0.5 ); mueveArte( _pm, floor( _cl / 16.0 ) ); objectNormal = giraArte( objectNormal );')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed = _pm; vMat = vec4( aMat.rgb, 1.0 - mod( _cl, 16.0 ) / 15.0 ); float _k = length( modelMatrix[ 1 ].xyz ); vec4 _o = vec4( position, 1.0 ); vOb = position; vNo = normalize( mat3( modelMatrix ) * objectNormal ); vAl = _k;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec4 vMat; varying vec3 vOb; varying vec3 vNo; varying float vAl; uniform float uNoche, uLuz, uBrisa; uniform vec3 uAcento; uniform vec2 uAcBrillo; float _ao = 1.0, _g = 0.0, _r = 0.0; vec3 _sss = vec3( 0.0 ); float _onda = 0.0;
${RUIDO}`)
      .replace('#include <map_fragment>', `{
  vec3 q = vOb * vEsc; _ao = vMat.r; float ca = vMat.g * 2.0 - 1.0, fino = 1.0 - vMat.b;
  vec3 qa = q; ${d.capas ? 'qa = vec3( q.x * 0.35 + 0.25 * fbm( q * 1.7 ), q.y * 3.4 + 0.5 * fbm( q * 1.1 ), q.z * 0.35 );' : ''}${d.madera ? 'qa = vec3( length( q.xz + 0.16 * fbm( q * vec3( 1.2, 0.35, 1.2 ) ) + 0.13 ) * 9.0, q.y * 0.35, 0.0 );' : ''}
  float n = fbm( qa * ${f1(d.f)} ); vec3 c = mix( ${v3(d.a)}, ${v3(d.b)}, ${d.madera ? 'smoothstep( 0.2, 0.8, 0.5 + 0.5 * sin( qa.x * 6.2832 + n * 2.5 ) )' : 'smoothstep( 0.30, 0.68, n )'} );
  ${d.madera ? 'c *= 0.80 + 0.36 * n3( q * vec3( 70.0, 3.5, 70.0 ) );' : ''}
  ${d.v ? `{ vec3 w = qa + 0.55 * vec3( fbm( q * 1.3 + 4.0 ), fbm( q * 1.3 + 9.0 ), fbm( q * 1.3 + 2.0 ) ); float x = 1.0 - abs( 2.0 * fbm( w * ${f1(d.v[2])} ) - 1.0 ); c = mix( c, ${v3(d.v[0])}, ${f1(d.v[1])} * ( 0.35 * smoothstep( 0.86, 1.0, x ) + 0.65 * smoothstep( 0.965, 1.0, x ) ) ); }` : ''}
  ${d.patina ? `{ float p = smoothstep( 0.42, 0.72, 0.55 * fbm( q * 3.0 ) + 0.40 * ( 1.0 - _ao ) + 0.16 * vNo.y + 0.12 * fbm( vec3( q.x * 9.0, q.y * 1.1, q.z * 9.0 ) ) ); c = mix( c, ${v3(d.patina)} * ( 0.75 + 0.5 * n3( q * 40.0 ) ), p * 0.92 ); _r += 0.40 * p; _g = p; }` : ''}
  ${d.chorrea ? 'c *= 0.70 + 0.55 * fbm( vec3( q.x * 14.0, q.y * 0.9, q.z * 14.0 ) );' : ''}
  c = mix( c, ${v3(d.k[0])}, ${f1(d.k[1])} * smoothstep( 0.78, 0.25, _ao ) );
  c = mix( c, ${v3(d.e[0])}, ${f1(d.e[1])} * smoothstep( 0.16, 0.62, ca + 0.25 * ( n - 0.5 ) ) );
  _r += 0.10 * ( n - 0.5 ) - ${d.m ? '0.10' : '0.04'} * smoothstep( 0.2, 0.7, ca );
  diffuseColor.rgb = c; _sss = ${d.t ? `${v3(d.l || [1, 0.9, 0.8])} * c * ${f1(d.t)} * ( 0.25 + 0.75 * fino * fino )` : 'vec3( 0.0 )'};
  ${ac ? `{ vec3 a = uAcento;${ac.agua ? `
    float cae = smoothstep( 0.75, 0.35, abs( vNo.y ) ), t = uBrisa, hilo = fbm( vec3( q.x * 26.0, q.y * 2.2 + t * 2.6, q.z * 26.0 ) ), onda = fbm( vec3( q.x * 7.0 + t * 0.35, t * 0.5, q.z * 7.0 - t * 0.27 ) );
    if ( vMat.a > 0.5 && cae * smoothstep( 0.46, 0.36, hilo ) > 0.5 ) discard;                    // el chorro se deshebra al caer
    a = mix( a, vec3( 0.62, 0.72, 0.72 ), cae * smoothstep( 0.42, 0.72, hilo ) * 0.85 + ( 1.0 - cae ) * 0.22 * smoothstep( 0.60, 0.78, onda ) ); _onda = onda * ( 1.0 - cae ) + hilo * cae * 0.4;` : ''}
    diffuseColor.rgb = mix( diffuseColor.rgb, a * mix( 0.45, 1.0, _ao ), vMat.a ); _sss = mix( _sss, ${ac.luz ? 'a * ( 0.55 + 1.6 * uNoche )' : ac.agua ? 'a * 0.10' : 'vec3( 0.0 )'}, vMat.a ); }` : ''}
}`.replace('vEsc', 'max( vAl, 0.35 )'))
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor = clamp( ${ac ? `mix( roughness + _r, uAcBrillo.x, vMat.a )` : 'roughness + _r'}, 0.03, 1.0 );`).replace('#include <metalnessmap_fragment>', `float metalnessFactor = metalness${d.patina ? ' * ( 1.0 - 0.85 * _g )' : ''};${ac ? ` metalnessFactor = mix( metalnessFactor, uAcBrillo.y, vMat.a );` : ''}`)
      .replace('#include <normal_fragment_maps>', (d.g ? `{ float lod = length( fwidth( vOb ) ) * vAl; float k = ${f1(d.g)} * 0.0022 * smoothstep( 0.012, 0.0015, lod ); if ( k > 0.0 ) { vec3 q = vOb * vAl; float b = fbm( q * 62.0 ) + 0.5 * n3( q * 260.0 ); normal = relieveDe( - vViewPosition, normal, dFdx( b ) * k, dFdy( b ) * k ); } }` : '')
        + (ac?.agua ? `if ( vMat.a > 0.5 ) { float k = 0.03 * smoothstep( 0.03, 0.004, length( fwidth( vOb ) ) * vAl ); normal = relieveDe( - vViewPosition, normalize( vNormal ), dFdx( _onda ) * k, dFdy( _onda ) * k ); }` : ''))
      .replace('#include <emissivemap_fragment>', `{ float y = vOb.y * vAl, foco = exp( ( y - vAl ) / ( 0.75 * vAl + 0.25 ) ) * ( 0.15 + 0.85 * max( 0.0, 0.35 + 0.65 * vNo.y ) );      // la luz le cae desde arriba
  totalEmissiveRadiance += _ao * ( diffuseColor.rgb * vec3( 1.0, 0.74, 0.46 ) * uNoche * foco * ${d.m ? '0.75' : '0.85'} + _sss * ( 0.10 + 1.1 * uNoche * ( 0.35 + foco ) ) ); }`)
      .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= _ao; reflectedLight.indirectSpecular *= mix( _ao, 1.0, 0.25 );');
  };
  return m;
}

const BASES = { G: ['basalto', 'travertino'], P: ['travertino', 'basalto', 'yeso', 'marmol_negro'] };

export async function monta(mundo) {
  const nivel = NIVELES[mundo.calidad?.nombre] || NIVELES.alta, pide = r => tabla(r).catch(() => null);
  const [datos, col, tallas, idx] = await Promise.all([pide('./datos/arte.json'), pide(RUTA + 'coleccion.json'), pide(RUTA3D + 'indice.json'), indiceModelos()]);
  if (!datos) return { actualiza() {} };
  const obras = col?.obras || [], tope = mundo.renderer.capabilities.maxArrayTextureLayers || mundo.renderer.getContext().getParameter(0x88FF), u = { uLuz: { value: 0.3 }, uNoche: { value: 0 }, uBrisa: { value: 0 } };
  const lienzo = (l, a = l) => { const c = document.createElement('canvas'); c.width = l; c.height = a; return c.getContext('2d', { willReadFrequently: true }); };
  const capas = (lado, n) => { const t = new THREE.DataArrayTexture(new Uint8Array(lado * lado * 4 * n), lado, lado, n); Object.assign(t, { colorSpace: THREE.SRGBColorSpace, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, anisotropy: Math.min(8, mundo.renderer.capabilities.getMaxAnisotropy()) }); return t; };

  // ── Cuadros ──
  const nL = Math.min(obras.length || 1, tope), CH = col?.chico || 128, lejos = capas(CH, nL), cerca = capas(nivel.lado, nivel.cerca), pintor = lienzo(nivel.lado);
  lejos.needsUpdate = true; mundo.renderer.initTexture(lejos);                       // el lugar, desde ahora; las miniaturas entran por renglones de la hoja, uno por cuadro
  if (obras.length) Promise.resolve(luego(RUTA + 'lejos.webp')).then(() => imagenDe(RUTA + 'lejos.webp')).then(async im => {
    const F = col.fila, g = lienzo(im.width, CH); lejos.generateMipmaps = false;
    for (let de = 0; de < nL; de += F) {
      await respira(); g.drawImage(im, 0, -de / F * CH); const px = g.getImageData(0, 0, im.width, CH).data, hasta = Math.min(nL, de + F); if (hasta === nL) lejos.generateMipmaps = true;
      for (let k = de; k < hasta; k++) { for (let y = 0; y < CH; y++) { const o = (y * im.width + (k - de) * CH) * 4; lejos.image.data.set(px.subarray(o, o + CH * 4), (k * CH + y) * CH * 4); } lejos.addLayerUpdate(k); }
      lejos.needsUpdate = true; mundo.renderer.initTexture(lejos);
    }
  }).catch(e => console.error('[arte] miniaturas', e));
  Object.assign(u, { uLejos: { value: lejos }, uCerca: { value: cerca }, uMarco: { value: NOMBRES.map(n => new THREE.Vector4(...MARCOS[n][0], MARCOS[n][1])) }, uMarco2: { value: NOMBRES.map(n => new THREE.Vector4(MARCOS[n][2], MARCOS[n][3], 0, 0)) } });
  const N = nivel.cuantos, attr = n => { const a = new THREE.InstancedBufferAttribute(new Float32Array(N * n), n); a.setUsage(THREE.DynamicDrawUsage); return a; };
  const aT = attr(4), aO = attr(4), aL = attr(4), aM = attr(16), gM = geoMarco(), gH = new THREE.InstancedBufferGeometry(), pl = new THREE.PlaneGeometry(2, 2);
  gH.setAttribute('position', pl.attributes.position); gH.setIndex(pl.index);
  for (const g of [gM, gH]) { g.setAttribute('aT', aT); g.setAttribute('aL', aL); g.setAttribute('aO', aO); }
  const inst = (g, m, nombre, orden = 0) => { const x = new THREE.InstancedMesh(g, m, N); x.instanceMatrix = aM; Object.assign(x, { frustumCulled: false, name: nombre, count: 0, renderOrder: orden, receiveShadow: false, castShadow: false }); mundo.escena.add(x); return x; };
  const mallas = obras.length ? [inst(gH, materialHalo(u), 'arte:halo', 1), inst(gM, materialCuadro(u), 'arte:cuadros')] : [], lam = geoLampara(), lamparas = obras.length && nivel !== NIVELES.baja ? [['barra', 'laton'], ['brazo', 'laton'], ['base', 'laton']].map(([k, m]) => new THREE.InstancedMesh(lam[k], material(m), 160)) : [], tubo = lamparas.length ? new THREE.InstancedMesh(lam.luz, new THREE.MeshBasicMaterial({ color: 0xffd7a0 }), 160) : null;
  if (tubo) lamparas.push(tubo); for (const l of lamparas) { Object.assign(l, { frustumCulled: false, count: 0, name: 'arte:lampara' }); mundo.escena.add(l); }

  const porSerie = new Map(); obras.forEach((o, k) => { o.k = k; if (!porSerie.has(o.s)) porSerie.set(o.s, []); porSerie.get(o.s).push(o); });
  const parcelas = [];
  D.piezas.forEach((p, k) => { const mo = modeloDe(p), l = datos.cuadros[mo]; if (l?.length && obras.length) { let R = 0; for (const s of l) R = Math.max(R, Math.hypot(s[0], s[1])); parcelas.push({ p, k, mo, l, cuartos: idx[mo]?.anclas?.cuarto, R: R + 48, m: matrizDe(p.e, p.n, p.h, p.mira), puestos: null }); } });
  const _e = new THREE.Vector3(), _q = new THREE.Quaternion(), _y = new THREE.Vector3(0, 1, 0), uno = new THREE.Vector3(1, 1, 1);

  /** Reparte la colección en un edificio: cada grupo (díptico, salón…) sale de una misma serie y nada se repite cerca. */
  function reparte(par) {
    const usadas = new Set(), gusto = GUSTO[par.mo], series = [...porSerie.keys()].filter(s => !gusto || gusto.includes(s)), deGrupo = new Map(), cuantos = new Map();
    for (const s of par.l) cuantos.set(s[6], (cuantos.get(s[6]) || 0) + 1);
    par.puestos = par.l.map(([x, y, z, rz, a, h, g], i) => {
      let q = deGrupo.get(g);
      if (!q) { const orden = series.map((s, j) => [azar(par.k, g, j, 7), s]).sort((A, B) => A[0] - B[0]).map(A => A[1]); q = { orden, marco: azar(par.k, g, 3) }; deGrupo.set(g, q); }
      let o = null; const son = cuantos.get(g), queda = s => porSerie.get(s).filter(w => Math.abs(w.a - a) < 0.02 && w.k < nL && !usadas.has(w.k)).length;
      if (son > 1 && !q.junta) { q.junta = true; q.orden.sort((A, B) => (queda(B) >= son) - (queda(A) >= son)); }     // que todo el grupo salga de una misma mano
      for (const s of [...q.orden, ...porSerie.keys()]) {
        const l = porSerie.get(s).filter(w => Math.abs(w.a - a) < 0.02 && w.k < nL); if (!l.length) continue;
        const l2 = l.filter(w => !usadas.has(w.k)); if (!l2.length) continue;
        o = l2[Math.floor(azar(par.k, i, g) * l2.length)]; break;
      }
      if (!o) { const l = obras.filter(w => Math.abs(w.a - a) < 0.02 && w.k < nL); o = l[Math.floor(azar(par.k, i, g) * l.length)] || obras[0]; }
      usadas.add(o.k);
      const papel = PAPEL.has(o.s), ms = DE_SERIE[o.s] || ['negro'], marco = son > 1 && q.cual ? q.cual : (q.cual = ms[Math.floor(q.marco * ms.length)]), M = MARCOS[marco], esc = Math.min(1.25, 0.72 + 0.36 * h), pa = papel ? Math.min(0.13, h * 0.11) : 0, alto = son > 1 ? h * 0.92 : h, ancho = (alto - 2 * pa) * o.a + 2 * pa;
      const m = new THREE.Matrix4().compose(_e.set(x, z, -y).clone(), _q.setFromAxisAngle(_y, (rz + 180) * Math.PI / 180), uno).premultiply(par.m), pos = new THREE.Vector3().setFromMatrixPosition(m);
      const f = new THREE.Vector3(0, 0, 1).transformDirection(m), foco = h >= 0.72 && azar(par.k, g, 11) < 0.8;
      return { i, o, m, pos, f, T: [ancho, alto, M[4] * esc, M[5] * esc], pa, marco: NOMBRES.indexOf(marco), L: [foco ? 1 : 0.42, papel ? 0.0006 : { yeso: 0.012, estratos: 0.007, textil: 0.004, espatula: 0.0045, campos: 0.0012 }[o.s] ?? 0.0028, DORADAS.has(o.s) ? 1 : 0, papel ? 1 : 0], foco, c: cuartoEn(par.cuartos, { x: x, y: y, z }, 0.12), z, r2: ((14 + 26 * h) * nivel.alcance) ** 2 };
    });
  }

  // Las buenas: un puñado de lugares que se van turnando (sale la que lleva más tiempo sin verse)
  const lugares = Array.from({ length: nivel.cerca }, () => ({ k: -1, listo: false, uso: 0 })), enCurso = new Set(); let turno = 0, sucio = true;
  async function baja(w, lu) {
    enCurso.add(w.k); lu.k = w.k; lu.listo = false;
    try {
      const im = await imagenDe(`${RUTA}${w.id}.webp`), l = nivel.lado;
      if (lu.k !== w.k) return;
      pintor.clearRect(0, 0, l, l); pintor.drawImage(im, 0, 0, l, l); cerca.image.data.set(pintor.getImageData(0, 0, l, l).data, lugares.indexOf(lu) * l * l * 4);
      cerca.addLayerUpdate(lugares.indexOf(lu)); cerca.needsUpdate = true; lu.listo = true; sucio = true;
    } catch (e) { console.warn('[arte] no bajó', w.id); lu.k = -1; } finally { enCurso.delete(w.k); }
  }
  cerca.needsUpdate = true;

  const cand = [], _l = {}, _v = new THREE.Vector3(), _mm = new THREE.Matrix4(); let mirada = null;
  function revisa(cam) {
    cand.length = 0; turno++;
    for (const par of parcelas) {
      const l = aLocal(par.p, cam, _l); if (l.x * l.x + l.y * l.y > par.R * par.R) continue;
      if (!par.puestos) reparte(par);
      const aqui = cuartoEn(par.cuartos, l);
      for (const c of par.puestos) {
        const d2 = c.pos.distanceToSquared(cam); if (d2 > c.r2) continue;
        if (aqui >= 0 ? c.c !== aqui : c.c >= 0 && (d2 > 81 || Math.abs(c.pos.y - cam.y) > 2.2)) continue;
        if (_v.subVectors(cam, c.pos).dot(c.f) < -0.05) continue;                // de espaldas
        c.d2 = d2; cand.push(c);
      }
    }
    cand.sort((a, b) => a.d2 - b.d2); const n = Math.min(N, cand.length); let nl = 0;
    let piden = 0;
    for (let i = 0; i < n; i++) { const c = cand[i]; let lu = lugares.find(x => x.k === c.o.k); if (lu) { lu.uso = turno; } else if (i < nivel.cerca && enCurso.size < nivel.bajas && c.d2 < 150) { lu = lugares.reduce((a, b) => (b.uso < a.uso ? b : a)); if (lu.uso < turno && !enCurso.has(lu.k)) { lu.uso = turno; baja(c.o, lu); } else lu = null; piden++; } c.cerca = lu?.listo ? lugares.indexOf(lu) : -1; }
    for (let i = 0; i < n; i++) {
      const c = cand[i]; aT.set(c.T, i * 4); aO.setXYZW(i, c.o.k, c.cerca, c.pa, c.marco); aL.set(c.L, i * 4); c.m.toArray(aM.array, i * 16);
      if (c.foco && nl < 160 && lamparas.length && c.d2 < 900) { _mm.copy(c.m).multiply(_tr.makeTranslation(0, c.T[1] / 2 + c.T[2], c.T[3] * 0.4)); for (const q of lamparas) q.setMatrixAt(nl, q === lamparas[0] || q === tubo ? _m2.copy(_mm).multiply(_sc.makeScale(Math.min(1.1, Math.max(0.24, c.T[0] * 0.46)), 1, 1)) : _mm); nl++; }
    }
    for (const a of [aT, aO, aL, aM]) a.needsUpdate = true; for (const m of mallas) m.count = n; for (const l of lamparas) { l.count = nl; l.instanceMatrix.needsUpdate = true; }
    return piden > 0;
  }
  const _tr = new THREE.Matrix4(), _sc = new THREE.Matrix4(), _m2 = new THREE.Matrix4();

  // ── Esculturas ──
  const sitios = [], despejes = [], luminarias = [], ficha = new Map((tallas || []).map(t => [t.id, t])), HUNDE = 0.6;      // HUNDE: cuánto baja la base bajo el jardín, para que en lo inclinado no quede en el aire
  const conoce = (id, donde) => ficha.get(id) || (ficha.size && console.warn(`[arte] «${id}» no está en la colección (${donde}): corre herramientas/arte/reparto.py`), null);
  for (const [e, n, , mira, via, id] of datos.jardin || []) {
    const t = conoce(id, via); if (!t) continue; const grande = t.talla === 'G', pie = t.rb * t.alto;
    sitios.push({ t, pos: new THREE.Vector3(e, mundo.altura(e, n) - 0.05, -n), giro: Math.PI - mira * Math.PI / 180, base: [grande ? Math.max(0.5, pie + 0.16) : Math.max(0.24, pie + 0.05), grande ? 0.16 : 0.62, grande ? 'G' : 'P'], tono: Math.floor(azar(e | 0, n | 0) * 4), fuera: true }); despejes.push({ e, n, r: grande ? Math.max(2.6, t.r * t.alto + 0.7) : 1.8 });
  }
  D.piezas.forEach((p, k) => (datos.pedestales[modeloDe(p)] || []).forEach(([x, y, z, rz], i) => {
    const t = conoce(datos.esculturas?.[p.id]?.[i], p.id), m = matrizDe(p.e, p.n, p.h, p.mira); if (!t) return;
    sitios.push({ t, pos: new THREE.Vector3(x, z, -y).applyMatrix4(m), giro: -p.mira * Math.PI / 180 + (rz + 180) * Math.PI / 180, base: [Math.max(t.talla === 'C' ? 0.15 : 0.21, t.rb * t.alto + 0.035), t.talla === 'C' ? 1.08 : 0.72, 'P'], tono: Math.floor(azar(k, i, 9) * 4), fuera: false, pieza: p });
  }));
  const materias = new Map(), dameMateria = n => { if (!materias.has(n)) materias.set(n, materiaDe(n, u)); return materias.get(n); };
  // Bases: un prisma con canto matado por cada piedra
  const geoBase = (() => { const s = new THREE.Shape(), a = 0.94; s.moveTo(-a, -1); s.lineTo(a, -1); s.quadraticCurveTo(1, -1, 1, -a); s.lineTo(1, a); s.quadraticCurveTo(1, 1, a, 1); s.lineTo(-a, 1); s.quadraticCurveTo(-1, 1, -1, a); s.lineTo(-1, -a); s.quadraticCurveTo(-1, -1, -a, -1); const g = new THREE.ExtrudeGeometry(s, { depth: 1, bevelEnabled: false, curveSegments: 3 }).rotateX(-Math.PI / 2); return g; })();
  const geoDisco = new THREE.CylinderGeometry(1, 1.02, 1, 48).translate(0, 0.5, 0); const lisa = g => { const n = g.attributes.position.count, a = new Float32Array(n * 4).fill(1); for (let i = 0; i < n; i++) { a[i * 4 + 1] = 0.5; a[i * 4] = 0.72 + 0.28 * Math.min(1, g.attributes.position.getY(i) * 2); } g.setAttribute('aMat', new THREE.BufferAttribute(a, 4)); }; lisa(geoBase); lisa(geoDisco);
  const grupos = new Map(), _s = new THREE.Vector3();
  for (const s of sitios) {
    const mat = BASES[s.base[2]][s.tono % BASES[s.base[2]].length], cl = s.base[2] + mat; if (!grupos.has(cl)) grupos.set(cl, { mat, g: s.base[2] === 'G' ? geoDisco : geoBase, l: [] });
    const hunde = s.fuera ? HUNDE : 0, m = new THREE.Matrix4().compose(_e.copy(s.pos).setY(s.pos.y - hunde), _q.setFromAxisAngle(_y, s.giro), _s.set(s.base[0], s.base[1] + hunde, s.base[0])); grupos.get(cl).l.push(m);
    s.m = new THREE.Matrix4().compose(_e.copy(s.pos).setY(s.pos.y + s.base[1] - 0.002), _q, _s.setScalar(s.t.alto)); s.centro = s.pos.clone().setY(s.pos.y + s.base[1] + s.t.alto * 0.5);
    const r = Math.max(s.base[0], Math.min(0.9, s.t.r * s.t.alto * 0.5)), caja = new THREE.CylinderGeometry(r, r, s.base[1] + s.t.alto, 8).translate(s.pos.x, s.pos.y + (s.base[1] + s.t.alto) / 2, s.pos.z); mundo.colisiones.agrega(caja);
    if (s.fuera) {                                             // afuera la ilumina un báculo a tres cuartos, desde arriba y volteado hacia la obra: nada alumbra desde el suelo
      const tipo = s.base[1] + s.t.alto > 1.9 ? 'poste' : 'baculo', a = s.giro + 0.75, d = s.base[0] + (tipo === 'poste' ? 1.35 : 0.95), x = s.pos.x + Math.sin(a) * d, z = s.pos.z + Math.cos(a) * d, y = mundo.altura(x, -z);
      luminarias.push({ tipo, x, y, z, giro: a, piso: y, zona: 'arte:jardin' });
    }
  }
  const bases = [...grupos.values()].map(({ mat, g, l }) => { const x = new THREE.InstancedMesh(g, dameMateria(mat), l.length); l.forEach((m, i) => x.setMatrixAt(i, m)); Object.assign(x, { receiveShadow: true, castShadow: true, name: 'arte:base' }); x.computeBoundingSphere(); mundo.escena.add(x); return x; });
  const tallada = new Map(); let pasada = 0;
  function trae(id, mat) {
    let q = tallada.get(id); if (q) { q.uso = pasada; return q; } q = { cerca: null, lejos: null, uso: pasada }; tallada.set(id, q);
    cargaGLB(`${RUTA3D}${id}.glb`).then(async g => { const nuevas = {}; g.scene.updateMatrixWorld(true); g.scene.traverse(o => { if (!o.isMesh) return; const src = o.geometry, geo = new THREE.BufferGeometry(); const P = src.attributes.position, pos = new Float32Array(P.count * 3), v = new THREE.Vector3(); for (let i = 0; i < P.count; i++) v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld).toArray(pos, i * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('normal', src.attributes.normal); geo.setAttribute('aMat', src.attributes.color); geo.setIndex(src.index); let R = 0; for (let i = 0; i < pos.length; i += 3) R = Math.max(R, pos[i] ** 2 + (pos[i + 1] - 0.5) ** 2 + pos[i + 2] ** 2); geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.5, 0), Math.sqrt(R) + 0.05);      // cabe también cuando gira
      nuevas[/lejos/.test(o.name) ? 'lejos' : 'cerca'] = geo; }); const muestra = new THREE.Mesh(nuevas.cerca, dameMateria(mat)); muestra.receiveShadow = true; await mundo.estrena(muestra); Object.assign(q, nuevas); sucio = true; }).catch(e => { console.error('[arte]', id, e); });
    return q;
  }
  /** Las que hace más que no se ven sueltan su memoria; si vuelves, el navegador las trae de su propia copia. */
  function suelta() {
    let vieja = null; for (const [id, q] of tallada) if (q.cerca && q.uso < pasada && (!vieja || q.uso < tallada.get(vieja).uso)) vieja = id;
    if (vieja) { const q = tallada.get(vieja); q.cerca.dispose(); q.lejos?.dispose(); tallada.delete(vieja); }
  }
  function esculturas(cam) {
    pasada++; const l = []; for (const s of sitios) { const d = s.centro.distanceTo(cam), R = (s.fuera ? (s.t.talla === 'G' ? 190 : 90) : 24) * nivel.alcance; s.d = d / s.t.alto; if (d < R) l.push(s); else if (s.malla) { mundo.escena.remove(s.malla); s.malla = null; } }
    l.sort((a, b) => a.d - b.d); l.forEach((s, i) => {
      if (i >= nivel.esculturas) { if (s.malla) { mundo.escena.remove(s.malla); s.malla = null; } return; }
      const q = trae(s.t.id, s.t.m); if (!q.cerca) return; const g = s.d > 16 && q.lejos ? q.lejos : q.cerca;
      if (!s.malla) { s.malla = new THREE.Mesh(g, dameMateria(s.t.m)); s.malla.matrixAutoUpdate = false; s.malla.matrix.copy(s.m); s.malla.matrixWorldNeedsUpdate = true; Object.assign(s.malla, { castShadow: s.fuera, receiveShadow: true, name: 'arte:' + s.t.id }); mundo.escena.add(s.malla); } else if (s.malla.geometry !== g) s.malla.geometry = g;
    });
    if (tallada.size > nivel.guardadas) suelta();
  }

  // ── Cédula y vista en grande: una sola interacción que se muda a la obra que se está mirando ──
  let hoja = null; const cierra = () => { hoja?.remove(); hoja = null; };
  const toque = { pos: new THREE.Vector3(0, -1e4, 0), radio: 3.2, texto: () => mirada ? `«${mirada.t}»` : '', accion() {
    if (hoja) return cierra(); if (!mirada) return; document.exitPointerLock?.(); hoja = document.createElement('div'); hoja.className = 'obra'; hoja.style.cssText = 'position:fixed;inset:0;z-index:60;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;padding:4vh 5vw;background:rgba(14,11,9,.93);color:#efe6d6;font-family:Georgia,serif;cursor:zoom-out;text-align:center';
    if (mirada.src) { const f = document.createElement('div'); f.style.cssText = `aspect-ratio:${mirada.a};max-width:88vw;max-height:74vh;${mirada.a > 1.2 ? 'width:88vw' : 'height:74vh'};background:url(${mirada.src}) center/100% 100%;box-shadow:0 20px 70px #000`; hoja.append(f); }
    const p = document.createElement('p'); p.style.cssText = 'margin:0;line-height:1.5'; const b = document.createElement('b'); b.style.cssText = 'font-size:1.35em;font-weight:500;font-style:italic'; b.textContent = mirada.t; p.append(b, document.createElement('br')); if (mirada.idea) { const i = document.createElement('span'); i.style.cssText = 'display:block;max-width:34em;margin:.5em auto .9em;font-size:1.1em'; i.textContent = mirada.idea; p.append(i); } p.append(mirada.pie); hoja.append(p); hoja.onclick = cierra; document.body.append(hoja);
  } };
  mundo.interacciones.push(toque); addEventListener('keydown', e => { if (e.key === 'Escape') cierra(); });
  const _f = new THREE.Vector3(), medida = v => `${Math.round(v * 100)}`;
  function mira(cam) {
    mundo.camara.getWorldDirection(_f); let mejor = null, pm = 0.80;
    for (const c of cand) { if (c.d2 > 12) break; _v.subVectors(c.pos, cam); const d = _v.length(), a = _v.dot(_f) / d - d * 0.02; if (a > pm) { pm = a; mejor = { t: c.o.t, a: c.o.a, src: `${RUTA}${c.o.id}.webp`, pos: c.pos, pie: `${c.o.tec} · ${medida(c.T[0])} × ${medida(c.T[1])} cm · Colección Isla La Encantada` }; } }
    for (const s of sitios) { if (!s.malla) continue; _v.subVectors(s.centro, cam); const d = _v.length(); if (d > 3 + s.t.alto) continue; const a = _v.dot(_f) / d - d * 0.02; if (a > pm) { pm = a; mejor = { t: s.t.t, pos: s.pos, idea: s.t.idea, pie: `${tecnicaDe(s.t.m)} · ${medida(s.t.alto)} cm de alto · Colección Isla La Encantada` }; } }
    mirada = mejor; if (mejor) toque.pos.set(mejor.pos.x, mundo.jugador.pos.y, mejor.pos.z); else toque.pos.y = -1e4;
  }

  const ultima = new THREE.Vector3(1e9, 0, 0); let espera = 0, luz = 0.3;
  return {
    despejes, luminarias, sitiosArte: sitios,
    actualiza(dt, t) {
      u.uBrisa.value = t;
      const amb = mundo.amb, k = amb.luces, el = amb.elev ?? 40, tarde = THREE.MathUtils.smoothstep(26 - el, 0, 19), quiere = amb.interior?.nivel ?? (0.22 + 0.24 * tarde + 0.36 * k);
      luz += (quiere - luz) * Math.min(1, dt * 5); u.uLuz.value = luz; u.uNoche.value = k * 0.55; if (tubo) tubo.material.color.setRGB(1.0, 0.80, 0.55).multiplyScalar(0.9 + 2.2 * luz);
      if ((espera -= dt) > 0) return; espera = 0.25; const cam = mundo.camara.position;
      if (sucio || cam.distanceToSquared(ultima) > 0.09) { ultima.copy(cam); sucio = false; if (mallas.length && revisa(cam)) sucio = true; if (sitios.length) esculturas(cam); }
      mira(cam);
    },
    estado: () => ({ obras: obras.length, colgadas: parcelas.reduce((s, p) => s + p.l.length, 0), alaVista: mallas[1]?.count || 0, buenas: lugares.filter(l => l.listo).length, esculturas: sitios.length, puestas: sitios.filter(s => s.malla).length, distintas: new Set(sitios.map(s => s.t.id)).size }),
  };
}
