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
// En este archivo viven también `recortes` (abrir el frente de un mueble) y `ventanas` (correr una cortina): la misma idea, cambiar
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

// ── Cortinas ────────────────────────────────────────────────────────────────────────────────────────────
// Las cortinas de los cuartos vienen recogidas a los lados, pegadas a la malla del edificio. Correrlas es estirar esa misma tela
// a lo largo de su riel, desde el sombreador: `ventanas.pon(clave, centro, eje, mitad, izq, der)` declara un ventanal (centro del
// riel, hacia dónde corre, medio largo y cuánto mide recogida cada hoja) y su `nivel` va de 0 (recogida) a 1 (cerrada).
const VENTANAS = 3, uVentana = { value: Array.from({ length: VENTANAS * 2 }, () => new THREE.Vector4(0, -9999, 0, 0)) }, uHojas = { value: Array.from({ length: VENTANAS }, () => new THREE.Vector2(0.6, 0.36)) };
const deVentanas = new Map(), lista = [];
export const ventanas = {
  pon(clave, centro, eje, mitad, izq, der) {
    let v = deVentanas.get(clave);
    if (!v) { v = { centro: centro.clone(), eje: eje.clone(), mitad, izq, der, nivel: 0, lejos: 0 }; deVentanas.set(clave, v); }
    return v;
  },
  quita(clave) { deVentanas.delete(clave); },
  limpia() { deVentanas.clear(); lista.length = 0; for (const v of uVentana.value) v.set(0, -9999, 0, 0); },
  acomoda(camara) {
    lista.length = 0;
    for (const v of deVentanas.values()) { v.lejos = v.centro.distanceToSquared(camara); lista.push(v); }
    if (lista.length > VENTANAS) { lista.sort((a, b) => a.lejos - b.lejos); lista.length = VENTANAS; }
    for (let i = 0; i < VENTANAS; i++) {
      const v = lista[i], a = uVentana.value[i * 2]; if (!v) { a.set(0, -9999, 0, 0); continue; }
      a.set(v.centro.x, v.centro.y, v.centro.z, v.nivel); uVentana.value[i * 2 + 1].set(v.eje.x, v.eje.z, v.mitad, 0); uHojas.value[i].set(v.izq, v.der);
    }
  },
  pulsa() { for (let i = 0; i < lista.length; i++) uVentana.value[i * 2].w = lista[i].nivel; },
};
export const UNIFORMES_CORTINA = { uVentana, uHojas };
export const CORTINA_PARS = `uniform vec4 uVentana[ ${VENTANAS * 2} ]; uniform vec2 uHojas[ ${VENTANAS} ];`;
/** Va después de mecer la tela: `transformed` es el punto local ya mecido. */
export const CORTINA_VERTICE = `{ mat4 mV = modelMatrix;
  #ifdef USE_BATCHING
    mV = modelMatrix * batchingMatrix;
  #endif
  #ifdef USE_INSTANCING
    mV = modelMatrix * instanceMatrix;
  #endif
  vec3 wV = ( mV * vec4( transformed, 1.0 ) ).xyz;
  for ( int i = 0; i < ${VENTANAS}; i ++ ) {
    vec4 a = uVentana[ i * 2 ], b = uVentana[ i * 2 + 1 ]; vec3 d = wV - a.xyz; float u = dot( d.xz, b.xy ), n = dot( d.xz, vec2( - b.y, b.x ) );
    if ( a.w > 0.0 && abs( d.y ) < 1.9 && abs( n ) < 0.16 && abs( u ) < b.z + 0.12 ) {
      float lado = sign( u ), ancho = u < 0.0 ? uHojas[ i ].x : uHojas[ i ].y, t = ( b.z - abs( u ) ) / ancho, k = mix( 1.0, ( b.z + 0.04 ) / ancho, a.w );
      float nueva = lado * ( b.z - t * ancho * k );
      transformed += transpose( mat3( mV ) ) * vec3( b.x, 0.0, b.y ) * ( nueva - u );
      #ifdef USE_MAP
        vMapUv.x *= k;
      #endif
      #ifdef USE_NORMALMAP
        vNormalMapUv.x *= k;
      #endif
    }
  } }`;
