// RLR · Isla La Encantada — Ricardo López Reyero
// Tesoro: UN material para todo lo que hay en un cajón. Treinta cosas de seda, oro, piel, papel y nogal salen en una sola llamada de dibujo,
// porque lo que las distingue (qué tan pulido, si es metal, qué trama lleva) va escrito en cada vértice y no en materiales aparte.
//   piezasDe(gltf, id)          un modelo de la fábrica (materiales por nombre) → { fijo, partes } listo para juntar
//   junta(lista)                junta geometrías [{ v, m, sombra, de }] en una de tesoro y otra de cristal; devuelve también qué tramo es de quién
//   material de tesoro          `tesoro()`   ·   del cristal: `tesoroCristal()`
// Cómo se ve cada material de la fábrica cuando está en un cajón: la tabla COMO (rugosidad, metal, trama, color propio).
import * as THREE from 'three';
import { textura } from '../nucleo/carga.js';
import { TRAMAS, lienzoTrama } from '../materiales/materiales.js';

// trama: 0 lisa y, de ahí en adelante, el orden de TRAMAS en materiales.js
const N = Object.fromEntries(['lisa', ...TRAMAS.map(t => t.nombre)].map((n, i) => [n, i]));
const COMO = {
  porcelana: [0.18, 0, 0, '#f0efe8'], loza: [0.32, 0, 0], acero_pulido: [0.17, 0.95, 0, '#d2d2d0'], acero_cepillado: [0.36, 0.95, 0, '#c4c5c6'], plata: [0.20, 0.95, 0, '#e4e0d6'], cobre: [0.24, 0.95, 0, '#d98a62'],
  hierro: [0.60, 0.5, 0, '#26262a'], laton: [0.26, 0.95, 0, '#e6c07c'], bronce: [0.34, 0.95, 0, '#d2aa74'], negro: [0.42, 0.6, 0, '#26262a'], espejo: [0.03, 1, 0, '#eceeee'], vidrio_oscuro: [0.06, 0, 0, '#101316'], metal: [0.24, 0.80, 0],
  textil: [0.94, 0, N.tejido], lino_cama: [0.93, 0, N.tejido], rizo: [1, 0, N.rizo], seda: [0.34, 0, N.seda], terciopelo: [0.96, 0, N.terciopelo], cuero: [0.46, 0, N.cuero], mimbre: [0.85, 0, N.mimbre], madera_obj: [0.42, 0, N.veta], piedra_obj: [0.80, 0, N.poros],
  papel: [0.88, 0, 0], mate: [0.85, 0, 0], satinado: [0.38, 0, 0], brillo: [0.10, 0, 0], comida: [0.72, 0, 0], comida_brillo: [0.36, 0, 0], cera: [0.45, 0, 0], liquido: [0.08, 0, 0], nogal: [0.45, 0, N.veta, '#5a3721'], luz_pantalla: [0.3, 0, 0],
};
const VIDRIO = { cristal: [0.03, 0.9, 0.06, 0.72, '#f0f8fa'], vidrio_color: [0.05, 0.30, 0.42, 0.90] };       // rugosidad, metal, opacidad de frente y de canto, color
const IMPRESO = 1, LUZ = 2, AFUERA = 3;
/** La tira de luz cálida de los cajones finos: se prende sola al abrir. Mismo número para todos. */
export const TIRA = { value: 0.085 }, TIRA_MANO = { value: 0.065 };              // en la mano, menos: ya está cerca de los ojos
const _c = new THREE.Color(), _v = new THREE.Vector3(), _n = new THREE.Matrix3();

const hechos = {}; let tramas = null, impresos = null;
/** El material de las cosas. `mano` = el mismo para la que se trae en la mano (va con huesos: material aparte para que ninguno cambie de programa a media imagen). */
export function tesoro(mano = false) {
  if (hechos['t' + mano]) return hechos['t' + mano];
  const capas = TRAMAS.length + 1; if (!tramas) {
  const L = 256, D = new Uint8Array(L * L * capas).fill(255);
  TRAMAS.forEach((t, k) => { const p = lienzoTrama(t.f, L); for (let i = 0; i < L * L; i++) D[(k + 1) * L * L + i] = p[i * 4]; });
  tramas = new THREE.DataArrayTexture(D, L, L, capas); Object.assign(tramas, { format: THREE.RedFormat, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, anisotropy: 8, needsUpdate: true });
  impresos = textura(new URL('../../modelos/objetos/impreso_cajon.webp', import.meta.url).href, { volteada: false, repite: false });
  }
  const mat = hechos['t' + mano] = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 1, metalness: 1, envMapIntensity: 1.0 }); mat.name = 'tesoro';
  mat.tramas = tramas; mat.impresos = impresos;       // colgadas del material: así `estrena` también las sube
  const datos = { uTramas: { value: tramas }, uImpreso: { value: mat.impresos }, uTira: mano ? TIRA_MANO : TIRA, uTrama: { value: [[1, 0, 1], ...TRAMAS.map(t => [1 / t.m, t.relieve, t.tinta])].map(a => new THREE.Vector3(...a)) } };
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, datos);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 tes; varying vec4 vTes; varying vec2 vUvT;').replace('#include <begin_vertex>', '#include <begin_vertex>\n  vTes = tes * 255.0; vUvT = uv;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      precision mediump sampler2DArray; varying vec4 vTes; varying vec2 vUvT; uniform sampler2DArray uTramas; uniform sampler2D uImpreso; uniform vec3 uTrama[ ${capas} ]; uniform float uTira; float hT;`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        int kT = int( vTes.z + 0.5 ), modo = int( vTes.w + 0.5 ); vec3 tr = uTrama[ kT ]; hT = 1.0;
        if ( kT > 0 ) { hT = texture( uTramas, vec3( vUvT * tr.x, float( kT ) ) ).r; diffuseColor.rgb *= mix( 1.0, hT, tr.z ); }
        if ( modo == ${IMPRESO} ) diffuseColor.rgb *= texture2D( uImpreso, vUvT ).rgb;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vTes.x / 255.0;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vTes.y / 255.0;')
      .replace('#include <normal_fragment_maps>', `
        if ( tr.y > 0.0 ) { vec3 sx = dFdx( vViewPosition ), sy = dFdy( vViewPosition ), rx = cross( sy, normal ), ry = cross( normal, sx ); float det = dot( sx, rx ), lejos = 1.0 - smoothstep( 0.5, 1.6, length( vViewPosition ) );
          if ( abs( det ) > 1e-12 ) normal = normalize( abs( det ) * normal + sign( det ) * tr.y * lejos * ( dFdx( hT ) * rx + dFdy( hT ) * ry ) ); }`)
      .replace('#include <emissivemap_fragment>', `
        if ( modo == ${LUZ} ) { totalEmissiveRadiance = diffuseColor.rgb * 1.6; diffuseColor.rgb *= 0.1; }
        else if ( modo == ${AFUERA} ) totalEmissiveRadiance = vec3( 0.0 );          // la jaladera no la alumbra la tira de adentro
        else {                                                                     // el reflejo de una ventana y de la tira de luz, que corre al girar la cosa (con el cielo solo, el oro y el esmalte se ven pintados)
          vec3 rV = reflect( - normalize( vViewPosition ), normal ); float ancho = 0.10 + 0.55 * roughnessFactor, tira = smoothstep( ancho + 0.10, 0.04, abs( rV.x * 0.8 + rV.y * 0.45 - 0.22 ) ) * smoothstep( -0.7, 0.3, rV.z );
          if ( vTes.y > 127.0 ) { totalEmissiveRadiance = diffuseColor.rgb * vec3( 1.0, 0.95, 0.88 ) * uTira * ( 0.35 + 1.6 * smoothstep( 0.45 - ancho, 0.55 + ancho, rV.y ) + 3.2 * tira ); diffuseColor.rgb *= 0.78; }
          else totalEmissiveRadiance = ( diffuseColor.rgb + tira * smoothstep( 0.42, 0.10, roughnessFactor ) * 0.9 ) * vec3( 1.0, 0.92, 0.82 ) * uTira;
        }
        if ( kT == ${N.terciopelo} ) diffuseColor.rgb *= 0.72 + 1.5 * pow( 1.0 - abs( dot( normal, normalize( vViewPosition ) ) ), 2.2 );`);
  };
  mat.customProgramCacheKey = () => 'tesoro';
  return mat;
}
export function tesoroCristal(mano = false) {
  if (hechos['c' + mano]) return hechos['c' + mano];
  const vidrio = hechos['c' + mano] = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, forceSinglePass: true, transparent: true, depthWrite: false, roughness: 1, metalness: 1, envMapIntensity: 1.0 }); vidrio.name = 'tesoro_cristal';
  vidrio.onBeforeCompile = sh => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 tes; varying vec4 vTes;').replace('#include <begin_vertex>', '#include <begin_vertex>\n  vTes = tes;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vTes;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vTes.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vTes.y;')
      .replace('#include <opaque_fragment>', 'float canto = pow( 1.0 - clamp( abs( dot( normalize( normal ), normalize( vViewPosition ) ) ), 0.0, 1.0 ), 2.6 ); float claro = vTes.z > 0.3 ? 1.0 - smoothstep( 0.05, 0.30, max( vColor.r, max( vColor.g, vColor.b ) ) - min( vColor.r, min( vColor.g, vColor.b ) ) ) : 0.0; diffuseColor.a = mix( vTes.z, vTes.w, canto ) * ( 1.0 - 0.50 * claro ); outgoingLight += canto * 0.08;\n  #include <opaque_fragment>');
  };
  vidrio.customProgramCacheKey = () => 'tesoro_cristal';
  return vidrio;
}

/** Una geometría de la fábrica, con el material por nombre, vestida de tesoro. `color` manda sobre el suyo (frentes, forros). */
export function viste(g, nombre, color = null) {
  const n = g.attributes.position.count, V = VIDRIO[nombre], imp = nombre.startsWith('impreso_'), K = V || COMO[nombre] || (imp ? [0.62, 0, 0, '#ffffff'] : null);
  if (!K) throw new Error(`[tesoro] falta «${nombre}» en la tabla COMO`);
  const tes = new Uint8Array(n * 4), rgb = new Float32Array(n * 3), suyo = !color && !(V ? K[4] : K[3]) && g.attributes.color, fijo = suyo ? null : _c.set(color || (V ? K[4] : K[3]) || '#ffffff');
  for (let i = 0; i < n; i++) {
    tes[i * 4] = K[0] * 255; tes[i * 4 + 1] = K[1] * 255; if (V) { tes[i * 4 + 2] = K[2] * 255; tes[i * 4 + 3] = K[3] * 255; } else { tes[i * 4 + 2] = K[2]; tes[i * 4 + 3] = imp ? IMPRESO : nombre === 'luz_pantalla' ? LUZ : 0; }
    if (suyo) { rgb[i * 3] = suyo.getX(i); rgb[i * 3 + 1] = suyo.getY(i); rgb[i * 3 + 2] = suyo.getZ(i); } else { rgb[i * 3] = fijo.r; rgb[i * 3 + 1] = fijo.g; rgb[i * 3 + 2] = fijo.b; }
  }
  return { pos: g.attributes.position, nor: g.attributes.normal, uv: g.attributes.uv, idx: g.index, rgb, tes, vidrio: !!V, n };
}
/** Lo que queda por fuera del cajón (su jaladera): sin la luz de la tira. */
export function porFuera(v) { for (let i = 3; i < v.tes.length; i += 4) v.tes[i] = AFUERA; return v; }
/** Un modelo de la fábrica de cajones: lo que no se mueve y, aparte, cada parte que sí (tapa, manecillas…), en su orden. */
export function piezasDe(gltf, id) {
  const sal = { fijo: [], partes: [] };
  gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse(o => { if (!o.isMesh) return; let q = o; while (q && !q.name.startsWith(id)) q = q.parent; const k = q?.name.slice(id.length).match(/^~(\d+)/), l = k ? (sal.partes[+k[1]] ??= []) : sal.fijo; const v = viste(o.geometry, o.material.name); v.m = o.matrixWorld; l.push(v); });
  return sal;
}
/** Junta piezas vestidas en, cuando mucho, dos geometrías. Con `respira`, cede el cuadro cada 4 ms: juntar un cajón lleno no se siente. `lista` = [{ v, m, sombra(x, y, z) → 0..1, de }]; `de` marca de quién es el tramo. */
export async function junta(lista, respira = null) {
  const sal = { tesoro: null, cristal: null, tramos: new Map() };
  for (const cual of ['tesoro', 'cristal']) {
    const l = lista.filter(x => x.v.vidrio === (cual === 'cristal')); if (!l.length) continue;
    let nv = 0, ni = 0; for (const { v } of l) { nv += v.n; ni += v.idx ? v.idx.count : v.n; }
    const P = new Float32Array(nv * 3), Q = new Int8Array(nv * 4), UV = new Float32Array(nv * 2), C = new Uint8Array(nv * 4), T = new Uint8Array(nv * 4), I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let a = 0, b = 0, t0 = performance.now();
    for (const { v, m, sombra, de } of l) {
      if (respira && performance.now() - t0 > 4) { await respira(); t0 = performance.now(); }
      _n.getNormalMatrix(m); const gira = m.determinant() < 0;
      for (let i = 0; i < v.n; i++) {
        _v.fromBufferAttribute(v.pos, i).applyMatrix4(m); P[(a + i) * 3] = _v.x; P[(a + i) * 3 + 1] = _v.y; P[(a + i) * 3 + 2] = _v.z; const s = sombra ? sombra(_v.x, _v.y, _v.z) : 1;
        C[(a + i) * 4] = Math.min(255, v.rgb[i * 3] * s * 255 + 0.5); C[(a + i) * 4 + 1] = Math.min(255, v.rgb[i * 3 + 1] * s * 255 + 0.5); C[(a + i) * 4 + 2] = Math.min(255, v.rgb[i * 3 + 2] * s * 255 + 0.5); C[(a + i) * 4 + 3] = 255;
        _v.fromBufferAttribute(v.nor, i).applyMatrix3(_n).normalize(); Q[(a + i) * 4] = _v.x * 127; Q[(a + i) * 4 + 1] = _v.y * 127; Q[(a + i) * 4 + 2] = _v.z * 127;
        if (v.uv) { UV[(a + i) * 2] = v.uv.getX(i); UV[(a + i) * 2 + 1] = v.uv.getY(i); }
      }
      T.set(v.tes, a * 4); const k = v.idx ? v.idx.count : v.n, b0 = b;
      for (let i = 0; i < k; i += 3) { const x = v.idx ? v.idx.getX(i) : i, y = v.idx ? v.idx.getX(i + 1) : i + 1, z = v.idx ? v.idx.getX(i + 2) : i + 2; I[b++] = a + x; I[b++] = a + (gira ? z : y); I[b++] = a + (gira ? y : z); }
      if (de !== undefined) { if (!sal.tramos.has(de)) sal.tramos.set(de, []); sal.tramos.get(de).push([cual, b0, k]); }
      a += v.n;
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Q, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(UV, 2)); g.setAttribute('color', new THREE.BufferAttribute(C, 4, true)); g.setAttribute('tes', new THREE.BufferAttribute(T, 4, true)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere(); g.computeBoundingBox();
    sal[cual] = g;
  }
  return sal;
}
