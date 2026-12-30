// RLR · Isla La Encantada — Ricardo López Reyero
// El mando de las luces: prende o apaga UNA lámpara, vela, tele o fogata sin tocar a sus gemelas.
// Las 900 lámparas de buró comparten un material y se dibujan juntas; por eso su brillo lo decide la hora, para todas igual.
// Aquí se corrige sólo alrededor de un punto: el sombreador pregunta «¿este pedacito está a menos de `radio` metros de algo que
// alguien movió?» y, si sí, usa el brillo que le toca. No agrega objetos, ni luces, ni llamadas de dibujo, y mientras nadie ha
// movido nada cuesta una sola comparación.
//   mando.pon(clave, pos, radio, nivel)   0 = apagado, 1 = pleno. Devuelve la ficha; su `nivel` se puede animar cuadro a cuadro
//   mando.quita(clave)                    vuelve a mandar la hora
//   mando.acomoda(camara)                 elige las más cercanas (caben 8 a la vez); lo llama capa_usos.js al caminar
//   mando.pulsa()                         cada cuadro: pasa los niveles a la gráfica
// Y `zonas` hace lo mismo con un cuarto entero: la caja que abarca un apagador (luz/capa_luces.js). La lámpara que alguien tocó manda sobre su cuarto.
// En este archivo viven también `recortes` (abrir el frente de un mueble) y `vanos` (correr una cortina, una persiana o un ventanal): la misma idea, cambiar
// UNA copia de algo repetido desde el sombreador.
import * as THREE from 'three';

const CUPO = 8, fichas = new Map(), puestas = [];
const uMando = { value: Array.from({ length: CUPO }, () => new THREE.Vector4(0, -9999, 0, 0)) }, uNivel = { value: new Float32Array(CUPO) }, uCuantas = { value: 0 };
const ZONAS = 4, uZonas = { value: Array.from({ length: ZONAS * 3 }, () => new THREE.Vector4()) }, uCuantasZ = { value: 0 };
export const UNIFORMES = { uMando, uNivel, uCuantas, uZonas, uCuantasZ };
/** Cuartos cuyo apagador pide algo distinto a lo que dice la hora. `lista` = [{ centro, medio: Vector3, sin, cos, nivel }], de la más cercana a la más lejana. */
export const zonas = {
  CUPO: ZONAS,
  pon(lista) {
    const n = Math.min(ZONAS, lista.length), U = uZonas.value; uCuantasZ.value = n;
    for (let i = 0; i < n; i++) { const z = lista[i]; U[i * 3].set(z.centro.x, z.centro.y, z.centro.z, z.nivel); U[i * 3 + 1].set(z.medio.x, z.medio.y, z.medio.z, 0); U[i * 3 + 2].set(z.sin, z.cos, 0, 0); }
  },
};

/** GLSL: `mandoDe(punto)` da el nivel que alguien pidió para ese punto, o −1 si ahí sigue mandando la hora. */
export const GLSL = `
  uniform vec4 uMando[ ${CUPO} ]; uniform float uNivel[ ${CUPO} ]; uniform int uCuantas; uniform vec4 uZonas[ ${ZONAS * 3} ]; uniform int uCuantasZ;
  float mandoDe( vec3 p ) {
    for ( int i = 0; i < ${CUPO}; i ++ ) { if ( i >= uCuantas ) break; vec3 d = p - uMando[ i ].xyz; if ( dot( d, d ) < uMando[ i ].w ) return uNivel[ i ]; }
    for ( int i = 0; i < ${ZONAS}; i ++ ) { if ( i >= uCuantasZ ) break; vec4 a = uZonas[ i * 3 ], c = uZonas[ i * 3 + 2 ]; vec3 d = p - a.xyz, h = uZonas[ i * 3 + 1 ].xyz;
      if ( abs( d.x * c.y - d.z * c.x ) < h.x && abs( d.y ) < h.y && abs( d.x * c.x + d.z * c.y ) < h.z ) return a.w; }
    return - 1.0;
  }`;
const VERTICE = `#include <project_vertex>
  { vec4 pM = vec4( transformed, 1.0 );
  #ifdef USE_BATCHING
    pM = batchingMatrix * pM;
  #endif
  #ifdef USE_INSTANCING
    pM = instanceMatrix * pM;
  #endif
    vMando = ( modelMatrix * pM ).xyz; }`;

// Qué materiales obedecen. `llama`: apagada desaparece (una vela sin flama). Los demás se quedan, sin brillo.
const OBEDECEN = { pantalla_lino: {}, pantalla_luz: {}, halo_lampara: {}, halo_foco: {}, luz_foco: {}, luz_brasa: {}, linterna: {}, pantalla_mar: {}, cera: {}, luz_pantalla: {}, luz_vela: { llama: true },
  // éstos no tienen quien los toque uno por uno: sólo obedecen al apagador de su cuarto
  foco: {}, luz_indirecta: {}, luz_calida: {}, interior: {}, plafon: {}, nicho: {} };

// ── Recortes ────────────────────────────────────────────────────────────────────────────────────────────
// Los cajones y puertas de los muebles vienen pegados a la malla del edificio. Para abrir uno, su frente pintado se borra (sólo ése:
// una caja en el mundo) y en su lugar se ponen el hueco y el cajón de verdad. Al cerrar se quita el recorte y vuelve el original.
const ABIERTOS = 6, CORTES = 8, uCorte = { value: Array.from({ length: CORTES }, () => new THREE.Matrix4()) }, uCortes = { value: 0 }, NINGUNO = { value: 0 }, uHondos = { value: new Array(CORTES).fill(1) }, SOMEROS = { value: new Array(CORTES).fill(1) }, deCortes = new Map();
const SE_RECORTAN = new Set(['nogal', 'vidrio_oscuro', 'bronce', 'laton', 'teca', 'lambrin', 'negro', 'acero']);
export const recortes = {
  /** `matriz` = marco del mueble en el mundo; `caja` = [x0, y0, z0, x1, y1, z1] en ese marco (x derecha, y frente, z arriba). `hondo` (m) =
   *  lo que hay libre tras el frente: hasta ahí se borra también el bulto liso de teca que los muebles de villa llevan adentro para chocar. */
  pon(clave, matriz, caja, hondo = 0) {
    if (deCortes.has(clave)) return;
    const [x0, y0, z0, x1, y1, z1] = caja, m = new THREE.Matrix4().makeScale((x1 - x0) / 2, (z1 - z0) / 2, (y1 - y0) / 2).setPosition((x0 + x1) / 2, (z0 + z1) / 2, -(y0 + y1) / 2).premultiply(matriz);
    m.invert(); m.hondo = 1 + hondo * 2 / (y1 - y0); deCortes.set(clave, m); reparteCortes();
  },
  quita(clave) { if (deCortes.delete(clave)) reparteCortes(); },
  limpia() { deCortes.clear(); reparteCortes(); },
  get cuantos() { return deCortes.size; }, CUPO: ABIERTOS,                  // los demás lugares son para los que se están cerrando
};
function reparteCortes() { let i = 0; for (const m of deCortes.values()) { if (i >= CORTES) break; uHondos.value[i] = m.hondo; uCorte.value[i++].copy(m); } uCortes.value = i; }

/** Enseña a un material a recortarse. `entero` = el mismo material para las piezas sueltas, que nunca se recortan. */
export function recortable(m, entero = false, bulto = false) {
  const antes = m.onBeforeCompile, clave = m.customProgramCacheKey;
  m.onBeforeCompile = function (sh, r) {
    antes?.call(this, sh, r);
    sh.uniforms.uCorte = uCorte; sh.uniforms.uCortes = entero ? NINGUNO : uCortes; sh.uniforms.uHondos = bulto ? uHondos : SOMEROS;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vMando;').replace('#include <project_vertex>', VERTICE);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vMando; uniform mat4 uCorte[ ${CORTES} ]; uniform int uCortes; uniform float uHondos[ ${CORTES} ];`)
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
      for ( int i = 0; i < ${CORTES}; i ++ ) { if ( i >= uCortes ) break; vec3 qC = ( uCorte[ i ] * vec4( vMando, 1.0 ) ).xyz; if ( max( abs( qC.x ), abs( qC.y ) ) < 1.0 && qC.z > - 1.0 && qC.z < uHondos[ i ] ) discard; }`);
  };
  m.customProgramCacheKey = function () { return (clave ? clave.call(this) : '') + '|corte'; };
  return m;
}
export const seRecorta = nombre => SE_RECORTAN.has(nombre);

/** Enseña a un material de la biblioteca a obedecer el mando (lo llama materiales.js al crearlo). */
export function obedece(m, nombre) {
  if (SE_RECORTAN.has(nombre)) return recortable(m, false, nombre === 'teca');
  const como = OBEDECEN[nombre]; if (!como) return m;
  const antes = m.onBeforeCompile, clave = m.customProgramCacheKey, l = m.userData.luz, plena = m.emissive && l ? m.emissive.clone().multiplyScalar(l.noche) : null;
  m.onBeforeCompile = function (sh, r) {
    antes?.call(this, sh, r);
    Object.assign(sh.uniforms, UNIFORMES); if (plena) sh.uniforms.uPlena = { value: plena };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vMando;').replace('#include <project_vertex>', VERTICE);
    let f = sh.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vMando; ${plena ? 'uniform vec3 uPlena;' : ''} ${GLSL}`);
    if (plena) f = f.replace('vec3 totalEmissiveRadiance = emissive;', `vec3 totalEmissiveRadiance = emissive; { float nM = mandoDe( vMando ); if ( nM >= 0.0 ) { ${como.llama ? 'if ( nM < 0.04 ) discard;' : ''} totalEmissiveRadiance = uPlena * nM; } }`);
    else f = f.replace('#include <color_fragment>', '#include <color_fragment>\n  { float nM = mandoDe( vMando ); if ( nM >= 0.0 ) diffuseColor.rgb *= 0.03 + 0.97 * nM; }');
    sh.fragmentShader = f;
  };
  m.customProgramCacheKey = function () { return (clave ? clave.call(this) : '') + '|mando' + (como.llama ? 'L' : '') + (plena ? 'E' : 'C'); };
  return m;
}

export const mando = {
  pon(clave, pos, radio, nivel) {
    let f = fichas.get(clave);
    if (!f) { f = { pos: pos.clone(), r2: radio * radio, nivel, lejos: 0 }; fichas.set(clave, f); }
    f.nivel = nivel; return f;
  },
  quita(clave) { fichas.delete(clave); },
  limpia() { fichas.clear(); puestas.length = 0; uCuantas.value = uCuantasZ.value = 0; },
  get cuantas() { return fichas.size; },
  acomoda(camara) {
    puestas.length = 0;
    for (const f of fichas.values()) { f.lejos = f.pos.distanceToSquared(camara); puestas.push(f); }
    if (puestas.length > CUPO) { puestas.sort((a, b) => a.lejos - b.lejos); puestas.length = CUPO; }
    uCuantas.value = puestas.length;
    for (let i = 0; i < puestas.length; i++) uMando.value[i].set(puestas[i].pos.x, puestas[i].pos.y, puestas[i].pos.z, puestas[i].r2);
  },
  pulsa() { for (let i = 0; i < puestas.length; i++) uNivel.value[i] = puestas[i].nivel; },
};

// ── Cortinas, persianas y ventanales ────────────────────────────────────────────────────────────────────
// Vienen en la malla de su edificio, quietas: la cortina recogida, el velo a medias, la persiana enrollada y la hoja de cristal guardada. Moverlas es
// correr esos mismos vértices desde el sombreador, así que no agregan ni una llamada de dibujo. Sólo obedecen los materiales de CORREN.
// `vanos.pon([ficha…])` (lo llama objetos/capa_vanos.js): ficha = { pos (centro del vano, en el piso), ex, ez (hacia dónde crece u), tipo, alto, c: [4], valor }
//   tipo 1 ventanal   c = [a, b, –, par]   la hoja va de u = a a u = b; `valor` = metros que ya corrió (par: las dos, cada una a su lado)
//   tipo 3 cortina · 5 velo   c = [h, w, n, –]   medio riel, ancho de cada hoja como viene en la malla y sus pliegues; `valor` = cuántas veces más ancha está
//   tipo 4 persiana   c = [h, zc, a, –]   medio ancho, altura del tubo y tela a la vista como viene; `valor` = metros que bajó
const VANOS = 12, uVano = { value: Array.from({ length: VANOS * 3 }, () => new THREE.Vector4()) }, uVanos = { value: 0 };
const CORREN = { cortina: 3, velo: 5, persiana: 4, vidrio_corre: 1, bronce_corre: 0 };           // 0 = todos: los herrajes de cada uno
let puestos = [];
/** Lo que tapa la luz del día (lo lee luz/techos.js): hasta 3 telas cerradas cerca de ti. Con la cortina corrida el sol ya no entra y el cuarto queda en penumbra.
 *  Por tela, 12 números: x, y, z, tela (m que cubre cada hoja) · ex, ez, tipo, h · alto, opaca (0–1), fondo del cuarto (m), orilla de abajo (m). */
export const TAPAN = 3, TAPA = { datos: new Float32Array(TAPAN * 12), cuantas: new Float32Array(1) };
export const vanos = {
  CUPO: VANOS,
  /** Los que están distintos de como vienen, del más cercano al más lejano. */
  pon(lista) {
    puestos = lista; const n = uVanos.value = Math.min(VANOS, lista.length), U = uVano.value;
    for (let i = 0; i < n; i++) { const v = lista[i], k = i * 3; U[k].set(v.pos.x, v.pos.y, v.pos.z, v.valor); U[k + 1].set(v.ex, v.ez, v.tipo, v.alto); U[k + 2].set(v.c[0], v.c[1], v.c[2], v.c[3]); }
  },
  pulsa() { for (let i = 0; i < uVanos.value; i++) uVano.value[i * 3].w = puestos[i].valor; },
  limpia() { puestos = []; uVanos.value = 0; },
};
export const UNIFORMES_VANO = { uVano, uVanos };
export const VANO_PARS = `uniform vec4 uVano[ ${VANOS * 3} ]; uniform int uVanos;`;
/** Va al final de begin_vertex: `transformed` es el punto local (ya mecido, si es tela). `cual` = tipo que mueve este material (0 = los herrajes de todos). */
export const vanoVertice = cual => { const tela = cual === 3 || cual === 5; return `if ( uVanos > 0 ) { mat4 mV = modelMatrix;
  #ifdef USE_BATCHING
    mV = modelMatrix * batchingMatrix;
  #endif
  #ifdef USE_INSTANCING
    mV = modelMatrix * instanceMatrix;
  #endif
  vec3 wV = ( mV * vec4( transformed, 1.0 ) ).xyz;
  for ( int i = 0; i < ${VANOS}; i ++ ) { if ( i >= uVanos ) break;
    vec4 a = uVano[ i * 3 ], b = uVano[ i * 3 + 1 ], c = uVano[ i * 3 + 2 ]; ${cual ? `if ( abs( b.z - ${cual}.0 ) > 0.5 ) continue;` : ''}
    vec3 d = wV - a.xyz; if ( d.y < - 0.03 || d.y > b.w + 0.01 ) continue;
    float u = dot( d.xz, b.xy ), n = dot( d.xz, vec2( - b.y, b.x ) ); vec3 va = vec3( 0.0 );
    ${cual === 0 || cual === 1 ? `if ( b.z < 1.5 ) {
      float q = c.w > 0.5 ? abs( u ) : u; if ( abs( n ) < 0.058 && q > c.x && q < c.y ) va.xz = b.xy * a.w * ( c.w > 0.5 ? sign( u ) : 1.0 );
    }` : ''} ${cual === 0 || cual === 4 ? `if ( abs( b.z - 4.0 ) < 0.5 ) {
      if ( abs( u ) < c.x && abs( n ) < 0.02 ) { va.y = - a.w * clamp( ( c.y - d.y ) / c.z, 0.0, 1.0 );
        ${cual === 4 ? `
        #ifdef USE_MAP
          vMapUv.y *= 1.0 + a.w / c.z;
        #endif
` : ''} }
    }` : ''} ${cual === 0 || tela ? `if ( abs( b.z - 3.0 ) < 0.5 || b.z > 4.5 ) {
      float t = ( c.x - abs( u ) ) / c.y; if ( abs( n ) < ${tela ? (cual === 3 ? '0.09' : '0.075') : '0.030'} && t > - 0.03 && t < 1.03 ) {
        ${tela ? '' : 't = ( floor( clamp( t, 0.0, 0.999 ) * c.z ) + 0.5 ) / c.z;               // un carrito no se estira: viaja con su pliegue'}
        va.xz = - b.xy * sign( u ) * t * c.y * ( a.w - 1.0 );
        ${tela ? `float plano = clamp( 1.13 - 0.13 * a.w, 0.42, 1.12 ); va.xz += vec2( - b.y, b.x ) * n * ( plano - 1.0 );      // al estirarse, la onda se aplana
        vec3 nM = normalize( mat3( mV ) * objectNormal ); float nU = dot( nM.xz, b.xy ) / a.w, nN = dot( nM.xz, vec2( - b.y, b.x ) ) / plano;
        vNormal = normalize( mat3( viewMatrix ) * vec3( b.x * nU - b.y * nN, nM.y, b.y * nU + b.x * nN ) );` : ''} }
    }` : ''}
    if ( dot( va, va ) > 0.0 ) { transformed += transpose( mat3( mV ) ) * va; break; }
  } }`; };
/** Enseña a un material a correr con su vano (lo llama materiales.js al crearlo). La tela que además se mece ya lo trae puesto. */
export function corredizo(m, nombre) {
  const cual = CORREN[nombre], antes = m.onBeforeCompile, llave = m.customProgramCacheKey?.bind(m);
  m.onBeforeCompile = (sh, r) => { antes?.call(m, sh, r); Object.assign(sh.uniforms, UNIFORMES_VANO); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + VANO_PARS).replace('#include <begin_vertex>', `#include <begin_vertex>\n${vanoVertice(cual)}`); };
  m.customProgramCacheKey = () => `${llave ? llave() : ''}|vano${cual}`; return m;
}
