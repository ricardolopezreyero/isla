// RLR · Isla La Encantada — Ricardo López Reyero
// EL MOLDE DE LA GENTE: el único lugar donde vive el ASPECTO de todos los avatares (huéspedes, personal y el
// cuerpo del visitante). Mejorar aquí = mejoran todos. Lo que se hornea dentro de cada GLB (mallas, texturas,
// mapas de relieve y rugosidad, zonas por vértice, bordado, placa, anteojos) lo hace
// herramientas/estudio/gente.py; lo que se resuelve al vuelo (cómo responde cada material a la luz, teñidos,
// uniforme, nombre de la placa, anteojos) vive en este archivo. Nada se retoca personaje por personaje.
//
// USO (dos llamadas):
//   import { preparaModelo, vistePersona } from './molde_gente.js';
//   const gltf = await cargador.loadAsync(url);
//   preparaModelo(gltf, ficha, { mundo });          // UNA vez por GLB cargado (ficha = su entrada en gente.json)
//   const obj = clona(gltf.scene);                  // SkeletonUtils.clone, o gltf.scene tal cual
//   vistePersona(obj, { ficha, camisa, abajo, vivo, nombre, lentes, talla, azar, paleta });   // una vez por persona
//
// QUÉ HACE CON CADA MATERIAL (por su nombre dentro del GLB):
//   cuerpo, cabeza   PIEL: poro fino y arruga leve (normal de detalle en mosaico, sólo de cerca), rugosidad del
//                    propio mapa con variación de poro, luz que «da la vuelta» rojiza en el terminador
//                    (dispersión falsa, sin pases extra), ojos con córnea brillante y destello, esclerótica
//                    apagada y sombreada bajo el párpado; el pelo pintado en la cabeza (cabello, cejas, barba)
//                    se trata como pelo: mechones en relieve y brillo anisótropo en banda.
//   pelo             tarjetas de pelo: borde con alfa a cobertura (MSAA), relieve derivado de su propio dibujo,
//                    brillo en banda de dos lóbulos, luz que atraviesa (doble cara sin caras negras).
//   camisa, pantalon, falda, vestido, vivo   TELA: trama en relieve (lino / algodón / punto), pelusa en el
//                    contraluz y un teñido que conserva los pliegues aun con colores oscuros.
//   bordado          hilo con relieve sobre el pecho (dice «Isla La Encantada»); su color es el tono «vivo».
//   placa            metal cepillado con el nombre grabado (se dibuja en un lienzo: ver ponNombre).
//   armazon, cristal anteojos: cristal MeshPhysicalMaterial que refleja el cielo (scene.environment).
// Todo es MeshStandardMaterial con onBeforeCompile: respeta sombras, niebla, tonemapping, reversedDepthBuffer
// y mallas con esqueleto; un programa por tipo de material (se comparte entre todas las personas).
import * as THREE from 'three';

export const VERSION = 4;

// ─────────────────────────────────────────── Ajustes del molde ───────────────────────────────────────────
// Tocar un número aquí cambia a TODOS los personajes.
export const AJUSTES = {
  piel: { poro: 0.40, rugosidad: 1.0, vuelta: 0.34, rojo: [1.0, 0.44, 0.30], entorno: 0.9 },
  ojo: { rugosidad: 0.08, destello: 0.8, esclerotica: [0.86, 0.84, 0.82] },
  pelo: { banda: 0.07, banda2: 0.10, relieve: 0.0015, traspasa: 0.45, corte: 0.36 },
  tela: { trama: 0.45, pelusa: 0.12, pliegue: 0.85 },
  // repeticiones del mosaico de detalle sobre el UV de cada material (≈ tamaño real del poro y del hilo)
  mosaico: { cabeza: 38, cuerpo: 96, tela: 54 },
  cerca: [2.2, 7.0],            // metros: el microdetalle se apaga entre estas dos distancias
  cristal: { vista: { color: 0xe8f1f5, opacidad: 0.06, ior: 1.6, metal: 0, entorno: 4.5 }, sol: { color: 0x33383d, opacidad: 0.93, ior: 2.0, metal: 0.55, entorno: 3.0 } },
  armazon: { vista: { color: 0x2a211b, metal: 0.0, rugosidad: 0.30 }, sol: { color: 0x0b0a09, metal: 0.0, rugosidad: 0.22 } },
};
/** Paleta sugerida del uniforme por área: prenda principal (camisa o vestido), pantalón y tono «vivo» (bordado, cinturón). */
export const UNIFORMES = {
  recepcion: { prenda: '#efe9dc', abajo: '#2b3a55', vivo: '#a8834a' },
  mayordomia: { prenda: '#f3f0e8', abajo: '#26262b', vivo: '#b08d57' },
  villas: { prenda: '#f3f0e8', abajo: '#26262b', vivo: '#b08d57' },
  pisos: { prenda: '#e9e2d2', abajo: '#4a4338', vivo: '#8c6a3c' },
  comedor: { prenda: '#efe9dc', abajo: '#26262b', vivo: '#7a2e2a' },
  cocina: { prenda: '#f6f4ee', abajo: '#3a3d42', vivo: '#3a3d42' },
  bar: { prenda: '#2c2f36', abajo: '#26262b', vivo: '#b08d57' },
  spa: { prenda: '#dfe6dc', abajo: '#e6dcc8', vivo: '#6f8f7a' },
  jardin: { prenda: '#5f7359', abajo: '#4a4338', vivo: '#d2bc98' },
  mantenimiento: { prenda: '#7d8791', abajo: '#2b3a55', vivo: '#d2bc98' },
  seguridad: { prenda: '#2b3a55', abajo: '#20242c', vivo: '#c9ccd1' },
  nautico: { prenda: '#f3f0e8', abajo: '#2b3a55', vivo: '#2f5f6c' },
  playa: { prenda: '#f3f0e8', abajo: '#d2bc98', vivo: '#2f5f6c' },
  salud: { prenda: '#f6f4ee', abajo: '#e6dcc8', vivo: '#4f8a8b' },
};

const TELAS = { camisa: 'lino', vestido: 'lino', pantalon: 'algodon', falda: 'algodon', vivo: 'algodon' };
const TIPO_TELA = { lino: 0, algodon: 1, punto: 2 };
const TIPOS = { cuerpo: 'piel', cabeza: 'piel', pelo: 'pelo', camisa: 'tela', pantalon: 'tela', falda: 'tela', vestido: 'tela', vivo: 'tela', bordado: 'bordado', placa: 'placa', armazon: 'armazon', cristal: 'cristal' };
const SIN_SOMBRA = new Set(['bordado', 'placa', 'armazon', 'cristal', 'vivo']);
const ROPA_ARRIBA = new Set(['camisa', 'vestido']), ROPA_ABAJO = new Set(['pantalon', 'falda']), DEL_VIVO = new Set(['vivo', 'bordado']);
const OSCUROS = ['#f3f0e8', '#e6dcc8', '#d2bc98', '#2b3a55', '#26262b', '#2f5f6c'];

// ─────────────────────────────────────────── Texturas de detalle (por código) ───────────────────────────────────────────
let _detalle = null;
/** Dos mosaicos de 256 px generados una sola vez y compartidos por todos: `micro` (RG normal de poro, B mechones, A grano) y `trama` (RG tejido plano, BA punto). */
function detalle() {
  if (_detalle) return _detalle;
  const N = 256, r = azar(71), M = N - 1;
  const campo = () => new Float32Array(N * N);
  const ruido = (celdas, semilla) => {                       // ruido de valor en mosaico, interpolado suave
    const g = new Float32Array(celdas * celdas), rr = azar(semilla), o = campo();
    for (let i = 0; i < g.length; i++) g[i] = rr();
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const fx = x / N * celdas, fy = y / N * celdas, x0 = fx | 0, y0 = fy | 0, tx = fx - x0, ty = fy - y0, sx = tx * tx * (3 - 2 * tx), sy = ty * ty * (3 - 2 * ty);
      const a = g[y0 % celdas * celdas + x0 % celdas], b = g[y0 % celdas * celdas + (x0 + 1) % celdas], c = g[(y0 + 1) % celdas * celdas + x0 % celdas], d = g[(y0 + 1) % celdas * celdas + (x0 + 1) % celdas];
      o[y * N + x] = a + (b - a) * sx + (c - a) * sy + (a - b - c + d) * sx * sy;
    }
    return o;
  };
  const normalDe = (h, fuerza) => {                          // alturas → normal (xy), con vuelta en los bordes
    const o = new Float32Array(N * N * 2);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const dx = (h[y * N + ((x + 1) & M)] - h[y * N + ((x - 1) & M)]) * fuerza, dy = (h[((y + 1) & M) * N + x] - h[((y - 1) & M) * N + x]) * fuerza, l = Math.hypot(dx, dy, 1);
      o[(y * N + x) * 2] = -dx / l; o[(y * N + x) * 2 + 1] = -dy / l;
    }
    return o;
  };
  // Poro: hoyuelos redondos repartidos + surcos finos que los unen (la retícula de la piel) + grano
  const piel = campo(), n1 = ruido(48, 5), n2 = ruido(96, 9), n3 = ruido(14, 13);
  for (let k = 0; k < 1500; k++) {
    const cx = r() * N, cy = r() * N, rad = 1.6 + r() * 2.2, hondo = 0.5 + r() * 0.5, R = Math.ceil(rad * 2);
    for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) {
      const d2 = (i * i + j * j) / (rad * rad); if (d2 > 4) continue;
      piel[(((cy | 0) + j) & M) * N + (((cx | 0) + i) & M)] -= hondo * Math.exp(-d2 * 1.6);
    }
  }
  for (let i = 0; i < N * N; i++) piel[i] = piel[i] * 0.75 - Math.abs(n1[i] - 0.5) * 1.3 + (n2[i] - 0.5) * 0.5 + (n3[i] - 0.5) * 0.8;
  const np = normalDe(piel, 1.5);
  // Mechones: vetas a lo largo de V (se muestrea estirado), con hebras claras y oscuras
  const veta = campo(), v1 = ruido(128, 21), v2 = ruido(64, 23);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const yy = (y >> 4) << 4; veta[y * N + x] = 0.55 * v1[yy * N + x] + 0.45 * v2[(yy >> 1) * N + x]; }
  const micro = new Uint8Array(N * N * 4);
  for (let i = 0; i < N * N; i++) { micro[i * 4] = 127.5 + np[i * 2] * 127.5; micro[i * 4 + 1] = 127.5 + np[i * 2 + 1] * 127.5; micro[i * 4 + 2] = veta[i] * 255; micro[i * 4 + 3] = (0.6 * n2[i] + 0.4 * n1[i]) * 255; }
  // Tejido plano (lino / algodón): hilos de urdimbre y trama que pasan uno arriba y uno abajo, con hilo irregular
  const P = 8, tej = campo(), pun = campo(), irr = ruido(32, 31), irr2 = ruido(8, 33);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const ix = (x / P) | 0, iy = (y / P) | 0, fx = (x % P + 0.5) / P - 0.5, fy = (y % P + 0.5) / P - 0.5, arriba = (ix + iy) & 1;
    const urd = Math.cos(fx * Math.PI) * (arriba ? 1 : 0.45) * (0.8 + 0.4 * Math.cos(fy * Math.PI * 2 + (arriba ? 0 : Math.PI)));
    const tra = Math.cos(fy * Math.PI) * (arriba ? 0.45 : 1) * (0.8 + 0.4 * Math.cos(fx * Math.PI * 2 + (arriba ? Math.PI : 0)));
    tej[y * N + x] = Math.max(urd, tra) * (0.75 + 0.5 * irr[iy * P * N + x]) + (irr2[y * N + x] - 0.5) * 0.25;
    // punto: columnas de «V» encadenadas
    const c = (x % 16) / 16 - 0.5, f = ((y + (Math.abs(c) * 16 | 0)) % 8) / 8;
    pun[y * N + x] = Math.cos(c * Math.PI * 2) * 0.5 + Math.sin(f * Math.PI) * 0.6;
  }
  const nt = normalDe(tej, 1.6), nk = normalDe(pun, 1.2);
  const trama = new Uint8Array(N * N * 4);
  for (let i = 0; i < N * N; i++) { trama[i * 4] = 127.5 + nt[i * 2] * 127.5; trama[i * 4 + 1] = 127.5 + nt[i * 2 + 1] * 127.5; trama[i * 4 + 2] = 127.5 + nk[i * 2] * 127.5; trama[i * 4 + 3] = 127.5 + nk[i * 2 + 1] * 127.5; }
  const tex = d => { const t = new THREE.DataTexture(d, N, N, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.colorSpace = THREE.NoColorSpace; t.needsUpdate = true; return t; };
  const plana = new THREE.DataTexture(new Uint8Array([128, 128, 255, 255]), 1, 1, THREE.RGBAFormat); plana.needsUpdate = true;
  const blanca = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1, THREE.RGBAFormat); blanca.colorSpace = THREE.SRGBColorSpace; blanca.needsUpdate = true;
  _detalle = { micro: tex(micro), trama: tex(trama), plana, blanca };
  return _detalle;
}
function azar(s) { let a = s >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// ─────────────────────────────────────────── Sombreadores ───────────────────────────────────────────
const U = { cerca: { value: new THREE.Vector2(...AJUSTES.cerca) } };       // uniformes comunes a todos

const CABECERA_V = /* glsl */`
#ifdef MOLDE_ZONA
  attribute vec3 _zona;
#endif
varying vec3 vZona;`;
const CUERPO_V = /* glsl */`
#ifdef MOLDE_ZONA
  vZona = _zona;
#else
  vZona = vec3( 1.0, 0.0, 1.0 );
#endif`;

const CABECERA_F = /* glsl */`
uniform sampler2D uMicro;
uniform sampler2D uTrama;
uniform vec4 uMolde;        // x: repeticiones del mosaico · y: fuerza del relieve fino · z: tipo de tela · w: fuerza de la dispersión / pelusa
uniform vec4 uMolde2;       // piel: rgb del terminador, a: destello del ojo · pelo: x banda, y banda2, z relieve, w traspasa · tela: x pliegue
uniform vec2 uCerca;
varying vec3 vZona;
float gPiel = 0.0, gPelo = 0.0, gOjo = 0.0, gCerca = 1.0, gDesvio = 0.0;
vec3 gHebra = vec3( 0.0, 1.0, 0.0 ), gTinte = vec3( 0.0 );
float moldeLuma( vec3 c ) { return dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ); }`;

// La luz directa pasa por aquí: primero la de siempre y luego lo propio de piel, pelo y tela
const LUZ_F = /* glsl */`
void RE_Direct_Molde( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
  RE_Direct_Physical( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
  float ndl = dot( geometryNormal, directLight.direction );
  vec3 medio = normalize( directLight.direction + geometryViewDir );
  #ifdef MOLDE_PIEL
    // dispersión falsa: la luz da la vuelta un poco más allá del terminador y sale rojiza
    float w = uMolde.w;
    float vuelta = max( 0.0, ( ndl + w ) / ( 1.0 + w ) ) - max( 0.0, ndl );
    reflectedLight.directDiffuse += directLight.color * BRDF_Lambert( material.diffuseContribution ) * vuelta * uMolde2.rgb * 0.85 * gPiel;
    // córnea: un destello nítido además del brillo ancho
    float nh = saturate( dot( geometryNormal, medio ) );
    reflectedLight.directSpecular += directLight.color * ( pow( nh, 420.0 ) * 2.2 + pow( nh, 40.0 ) * 0.08 ) * uMolde2.a * gOjo * saturate( ndl * 4.0 + 0.6 );
  #endif
  #if defined( MOLDE_PIEL ) || defined( MOLDE_PELO )
    if ( gPelo > 0.01 ) {
      // brillo en banda a lo largo de la hebra (Kajiya-Kay): un lóbulo blanco y otro, corrido, del color del pelo
      #ifdef MOLDE_PELO
        vec4 kp = uMolde2;
      #else
        vec4 kp = vec4( 0.05, 0.08, 0.0, 0.25 );
      #endif
      vec3 t1 = normalize( gHebra + geometryNormal * ( gDesvio - 0.08 ) );
      vec3 t2 = normalize( gHebra + geometryNormal * ( gDesvio + 0.22 ) );
      float a1 = dot( t1, medio ), a2 = dot( t2, medio );
      float b1 = pow( sqrt( max( 0.0, 1.0 - a1 * a1 ) ), 120.0 ), b2 = pow( sqrt( max( 0.0, 1.0 - a2 * a2 ) ), 28.0 );
      float luzp = saturate( ndl * 0.7 + 0.45 );
      float hilo = saturate( moldeLuma( gTinte ) * 5.0 ) * ( 1.0 - 0.65 * saturate( moldeLuma( gTinte ) * 1.6 ) );            // sólo brillan las hebras, no los huecos
      reflectedLight.directSpecular += directLight.color * luzp * gPelo * hilo * ( kp.x * b1 * vec3( 1.0 ) + kp.y * b2 * ( gTinte * 2.4 + 0.04 ) );
      // el pelo deja pasar luz: sin caras negras a contraluz
      float pasa = max( 0.0, ( ndl + 0.7 ) / 1.7 ) - max( 0.0, ndl );
      reflectedLight.directDiffuse += directLight.color * BRDF_Lambert( material.diffuseContribution ) * pasa * kp.w * 2.0 * gPelo;
    }
  #endif
  #ifdef MOLDE_TELA
    // pelusa de la tela: se enciende en el contraluz y hace legibles los pliegues
    float borde = pow( 1.0 - saturate( dot( geometryNormal, geometryViewDir ) ), 3.0 );
    float envuelve = max( 0.0, ( ndl + 0.25 ) / 1.25 );
    reflectedLight.directDiffuse += directLight.color * envuelve * borde * uMolde.w * ( material.diffuseContribution * 0.6 + 0.4 * moldeLuma( material.diffuseContribution ) + 0.02 );
    reflectedLight.directDiffuse += directLight.color * BRDF_Lambert( material.diffuseContribution ) * ( envuelve - max( 0.0, ndl ) ) * 0.6;
  #endif
}
#undef RE_Direct
#define RE_Direct RE_Direct_Molde`;

// Relieve a partir de una altura h (derivadas de pantalla): sin texturas extra
const RELIEVE_F = /* glsl */`
vec3 moldeRelieve( vec3 n, float h, float escala, float cara ) {
  vec3 sx = dFdx( - vViewPosition ), sy = dFdy( - vViewPosition );
  vec3 r1 = cross( sy, n ), r2 = cross( n, sx );
  float det = dot( sx, r1 ) * cara;
  vec3 grad = sign( det ) * ( dFdx( h ) * r1 + dFdy( h ) * r2 ) * escala;
  return normalize( abs( det ) * n - grad );
}`;

const TRAS_MAPA = {
  piel: /* glsl */`
    gCerca = 1.0 - smoothstep( uCerca.x, uCerca.y, length( vViewPosition ) );
    gOjo = vZona.y;
    diffuseColor.rgb *= mix( vec3( 1.0 ), vec3( 0.95, 0.94, 0.93 ), gOjo ) * mix( 1.0, vZona.z, max( gOjo, step( vZona.x + vZona.y, 0.5 ) ) );`,
  pelo: /* glsl */`
    gCerca = 1.0 - smoothstep( uCerca.x, uCerca.y, length( vViewPosition ) );
    gPelo = 1.0; gTinte = diffuseColor.rgb;
    { // las puntas no se adelgazan al alejarse: el alfa crece con el nivel de mipmap
      vec2 px = vMapUv * 1024.0; float lod = max( 0.0, 0.5 * log2( max( dot( dFdx( px ), dFdx( px ) ), dot( dFdy( px ), dFdy( px ) ) ) ) );
      diffuseColor.a = saturate( diffuseColor.a * ( 1.3 + 0.28 * lod ) );      // melena llena: sin huecos en la coronilla
    }`,
  tela: /* glsl */`
    gCerca = 1.0 - smoothstep( uCerca.x, uCerca.y, length( vViewPosition ) );
    #ifdef USE_MAP
    { // teñido que no aplana: en colores oscuros los lomos de los pliegues se aclaran
      float gris = sampledDiffuseColor.g, osc = 1.0 - smoothstep( 0.02, 0.30, moldeLuma( diffuse ) );
      diffuseColor.rgb *= 1.0 + osc * uMolde2.x * smoothstep( 0.45, 1.0, gris );
    }
    #endif
    { // hilo irregular: manchas muy suaves de claridad (el lino más que el algodón)
      float irr = texture2D( uMicro, vMapUv * uMolde.x * 0.37 ).a;
      diffuseColor.rgb *= 1.0 + ( irr - 0.5 ) * ( uMolde.z < 0.5 ? 0.07 : 0.035 ) * gCerca;
    }`,
  bordado: /* glsl */`
    gCerca = 1.0;`,
};
const TRAS_RUGOSIDAD = {
  piel: /* glsl */`
    #ifdef USE_ROUGHNESSMAP
      gPelo = texelRoughness.r * ( 1.0 - gOjo );
    #endif
    gPiel = vZona.x * ( 1.0 - gPelo );
    vec4 micro = texture2D( uMicro, vMapUv * uMolde.x );
    vec4 micro2 = texture2D( uMicro, vMapUv * uMolde.x * 0.23 );
    roughnessFactor *= mix( 1.0, 0.80 + 0.40 * micro.a, gPiel * gCerca );
    roughnessFactor = max( roughnessFactor, 0.40 );                     // la piel nunca es espejo (ojeras y nariz grasosas)
    #ifdef USE_ROUGHNESSMAP
      roughnessFactor = mix( roughnessFactor, 0.27, texelRoughness.b * gPiel );    // salvo donde va brillo de verdad: labios
    #endif
    roughnessFactor = mix( roughnessFactor, 0.45, gPelo * 0.7 );
    roughnessFactor = mix( roughnessFactor, ${AJUSTES.ojo.rugosidad.toFixed(3)}, gOjo );`,
  pelo: /* glsl */`
    roughnessFactor = 0.78;`,
  tela: '',
  bordado: /* glsl */`
    roughnessFactor = 0.42;`,
};
const TRAS_NORMAL = {
  piel: /* glsl */`
    #ifdef USE_NORMALMAP_TANGENTSPACE
    {
      vec2 dn = ( ( micro.rg * 2.0 - 1.0 ) + ( micro2.rg * 2.0 - 1.0 ) * 0.3 ) * uMolde.y * gCerca * gPiel;
      // pelo pintado (cabello, cejas, barba): hebras en relieve a lo ancho y vetas claras y oscuras
      float hebra = texture2D( uMicro, vMapUv * vec2( uMolde.x * 1.3, uMolde.x * 0.16 ) ).b;
      float hebra2 = texture2D( uMicro, vMapUv * vec2( uMolde.x * 3.1, uMolde.x * 0.37 ) ).b;
      dn.x += ( hebra - 0.5 ) * 1.6 * gPelo * mix( 0.35, 1.0, gCerca ) + ( hebra2 - 0.5 ) * 1.4 * gPelo * gCerca;
      normal = normalize( normal + tbn[ 0 ] * dn.x + tbn[ 1 ] * dn.y );
      gHebra = normalize( tbn[ 1 ] );
      gDesvio = ( hebra - 0.5 ) * 0.5;
      diffuseColor.rgb *= 1.0 + ( ( hebra - 0.5 ) * 0.30 + ( hebra2 - 0.5 ) * 0.55 * gCerca ) * gPelo;
      gTinte = diffuseColor.rgb;
    }
    #endif`,
  pelo: /* glsl */`
    {
      float lum = moldeLuma( sampledDiffuseColor.rgb );
      normal = moldeRelieve( normal, min( lum, 0.45 ), uMolde2.z * gCerca, faceDirection );     // sin chispas en los rubios
      #ifdef USE_NORMALMAP_TANGENTSPACE
        gHebra = normalize( tbn[ 1 ] );
      #endif
      gDesvio = ( lum - 0.3 ) * 0.9;
    }`,
  tela: /* glsl */`
    #ifdef USE_NORMALMAP_TANGENTSPACE
    {
      vec4 tr = texture2D( uTrama, vMapUv * uMolde.x * ( uMolde.z > 1.5 ? 0.55 : ( uMolde.z > 0.5 ? 1.25 : 1.0 ) ) );
      vec2 dn = ( ( uMolde.z > 1.5 ? tr.ba : tr.rg ) * 2.0 - 1.0 ) * uMolde.y * gCerca;
      normal = normalize( normal + tbn[ 0 ] * dn.x + tbn[ 1 ] * dn.y );
    }
    #endif`,
  bordado: /* glsl */`
    normal = moldeRelieve( normal, sampledDiffuseColor.a * ( 0.6 + 0.4 * sampledDiffuseColor.g ), 0.0016, faceDirection );`,
};

function reemplaza(fuente, marca, texto, despues = true) {
  if (!fuente.includes(marca)) { console.warn('[molde] no encuentro', marca); return fuente; }
  return fuente.replace(marca, despues ? marca + '\n' + texto : texto + '\n' + marca);
}

/** Compila un material del molde. `this` es el material; lo propio de cada uno viaja en material.userData.molde. */
function alCompilar(sh) {
  const m = this.userData.molde, d = detalle();
  sh.uniforms.uMicro = { value: d.micro };
  sh.uniforms.uTrama = { value: d.trama };
  sh.uniforms.uCerca = U.cerca;
  sh.uniforms.uMolde = { value: m.u1 };
  sh.uniforms.uMolde2 = { value: m.u2 };
  sh.defines = sh.defines || {};
  const T = m.tipo;
  let v = sh.vertexShader, f = sh.fragmentShader;
  v = reemplaza(v, '#include <common>', (m.zona ? '#define MOLDE_ZONA\n' : '') + CABECERA_V);
  v = reemplaza(v, '#include <begin_vertex>', CUERPO_V);
  f = reemplaza(f, '#include <common>', `#define MOLDE_${T.toUpperCase()}\n` + CABECERA_F + RELIEVE_F);
  f = reemplaza(f, '#include <lights_physical_pars_fragment>', LUZ_F);
  f = reemplaza(f, '#include <map_fragment>', TRAS_MAPA[T] || '');
  f = reemplaza(f, '#include <roughnessmap_fragment>', TRAS_RUGOSIDAD[T] || '');
  f = reemplaza(f, '#include <normal_fragment_maps>', TRAS_NORMAL[T] || '');
  sh.vertexShader = v; sh.fragmentShader = f;
}
const claveDe = function () { const m = this.userData.molde; return 'molde' + VERSION + m.tipo + (m.zona ? 'z' : ''); };

/** Pone (o repone, tras clonar) el sombreador del molde en un material. */
function arma(mat) {
  const m = mat.userData.molde;
  if (!m || !['piel', 'pelo', 'tela', 'bordado'].includes(m.tipo)) return mat;
  if (!(m.u1 instanceof THREE.Vector4)) { m.u1 = new THREE.Vector4().fromArray(m.a1); m.u2 = new THREE.Vector4().fromArray(m.a2); }
  mat.onBeforeCompile = alCompilar;
  mat.customProgramCacheKey = claveDe;
  return mat;
}
/** Clona un material del molde conservando su sombreador (Material.clone no copia onBeforeCompile). */
export function clonaMaterial(mat) {
  const m = mat.userData.molde, u1 = m?.u1, u2 = m?.u2;
  if (m) { delete m.u1; delete m.u2; }                       // userData se copia por JSON: los vectores no deben ir
  const c = mat.clone();
  if (m) { m.u1 = u1; m.u2 = u2; c.userData.molde = { ...m, u1: undefined, u2: undefined }; arma(c); }
  return c;
}

// ─────────────────────────────────────────── preparaModelo ───────────────────────────────────────────
/**
 * Arregla y mejora los materiales de un GLB recién cargado (UNA vez por archivo; las personas que se clonen de
 * él los comparten). `ficha` es su entrada de gente.json (puede faltar: se deduce por los nombres de material).
 * opciones: { mundo, anisotropia = 4, sombras = true, tela: { camisa: 'lino'|'algodon'|'punto', … } }
 */
export function preparaModelo(gltf, ficha = {}, op = {}) {
  const raiz = gltf.scene || gltf, d = detalle(), A = AJUSTES;
  const an = op.anisotropia ?? 4;
  const gl = op.mundo?.renderer?.getContext?.(), msaa = gl ? !!gl.getContextAttributes()?.antialias : true;
  const hechos = new Map();
  raiz.traverse(o => {
    if (o.name === 'lentes') o.userData.lentes = ficha.lentes ?? (o.userData.lentes || (o.scale.x > 0 ? 'vista' : null));   // de fábrica
    if (!o.isMesh) return;
    const mat = o.material, nombre = mat.name, tipo = TIPOS[nombre];
    o.frustumCulled = false;
    o.castShadow = (op.sombras ?? true) && !SIN_SOMBRA.has(nombre);
    if (!tipo || (!o.geometry.attributes.uv && !['armazon', 'cristal'].includes(tipo))) return;
    if (hechos.has(mat)) { o.material = hechos.get(mat); return; }
    for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap']) if (mat[k]) mat[k].anisotropy = an;
    let nuevo = mat;
    if (['piel', 'pelo', 'tela'].includes(tipo) && !mat.map) mat.map = d.blanca;       // los sombreadores cuentan con el UV del mapa
    const zona = !!o.geometry.attributes._zona;
    if (tipo === 'piel') {
      mat.envMapIntensity = A.piel.entorno;
      mat.metalnessMap = null; mat.metalness = 0;                                 // el canal azul no es metal
      if (!mat.normalMap) mat.normalMap = d.plana;                                // GLB sin relieve propio: al menos el poro
      mat.userData.molde = { tipo, zona, a1: [A.mosaico[nombre] || 60, A.piel.poro, 0, A.piel.vuelta], a2: [...A.piel.rojo, A.ojo.destello] };
    } else if (tipo === 'pelo') {
      mat.alphaTest = A.pelo.corte; mat.alphaToCoverage = msaa; mat.transparent = false; mat.side = THREE.DoubleSide;
      mat.normalMap = mat.normalMap || d.plana;                                   // sólo para tener el marco tangente (dirección de la hebra)
      mat.envMapIntensity = 0.3;
      mat.userData.molde = { tipo, zona: false, a1: [1, 0, 0, 0], a2: [A.pelo.banda, A.pelo.banda2, A.pelo.relieve, A.pelo.traspasa] };
    } else if (tipo === 'tela') {
      const tela = op.tela?.[nombre] || ficha.tela?.[nombre] || TELAS[nombre] || 'algodon';
      mat.envMapIntensity = 0.7;
      mat.metalnessMap = null; mat.metalness = 0;
      if (!mat.normalMap) mat.normalMap = d.plana;
      mat.userData.molde = { tipo, zona: false, tela, a1: [A.mosaico.tela, A.tela.trama, TIPO_TELA[tela] ?? 1, A.tela.pelusa], a2: [A.tela.pliegue, 0, 0, 0] };
    } else if (tipo === 'bordado') {
      mat.transparent = true; mat.depthWrite = false; mat.polygonOffset = true; mat.polygonOffsetFactor = -2; mat.polygonOffsetUnits = -2;
      mat.alphaTest = 0.02; mat.envMapIntensity = 0.9;
      mat.userData.molde = { tipo, zona: false, a1: [1, 0, 0, 0], a2: [0, 0, 0, 0] };
    } else if (tipo === 'placa') {
      mat.metalness = 1; mat.roughness = 0.36; mat.envMapIntensity = 1.5; mat.color.set(0xffffff); mat.map = texturaPlaca('');
      mat.userData.molde = { tipo };
    } else if (tipo === 'armazon') {
      mat.userData.molde = { tipo }; mat.envMapIntensity = 1.4;
    } else if (tipo === 'cristal') {
      nuevo = cristal('vista', op.mundo);
    }
    arma(nuevo);
    hechos.set(mat, nuevo);
    o.material = nuevo;
    if (tipo === 'cristal') o.renderOrder = 2;
  });
  raiz.userData.molde = { version: VERSION, ficha };
  return gltf;
}

// ─────────────────────────────────────────── Anteojos ───────────────────────────────────────────
let _cieloBarato = null;
/** Reflejo de reserva cuando la escena no trae `environment`: un cielo analítico chiquito (cenit, horizonte, suelo). */
function cieloBarato() {
  if (_cieloBarato) return _cieloBarato;
  const w = 64, h = 32, d = new Uint8Array(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const v = y / (h - 1), i = (y * w + x) * 4;                                  // v = 0 abajo
    const c = v > 0.5 ? [150 + 105 * (1 - (v - 0.5) * 2) ** 3, 185 + 70 * (1 - (v - 0.5) * 2) ** 3, 235] : [70 + 110 * (v * 2) ** 2, 62 + 110 * (v * 2) ** 2, 50 + 110 * (v * 2) ** 2];
    d[i] = c[0]; d[i + 1] = c[1]; d[i + 2] = c[2]; d[i + 3] = 255;
  }
  const t = new THREE.DataTexture(d, w, h, THREE.RGBAFormat); t.mapping = THREE.EquirectangularReflectionMapping; t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true;
  return (_cieloBarato = t);
}
const _cristales = {};
/** Cristal de anteojos: refleja el cielo aunque sea casi transparente (el reflejo no se multiplica por la opacidad). */
function cristal(estilo, mundo) {
  if (_cristales[estilo]) return _cristales[estilo];
  const c = AJUSTES.cristal[estilo] || AJUSTES.cristal.vista;
  const m = new THREE.MeshPhysicalMaterial({ name: 'cristal', color: c.color, metalness: c.metal || 0, roughness: 0.04, ior: c.ior, clearcoat: 1, clearcoatRoughness: 0.03, transparent: true, opacity: c.opacidad, premultipliedAlpha: true, side: THREE.DoubleSide, depthWrite: false, envMapIntensity: c.entorno });
  const escena = mundo?.escena;
  if (escena ? !escena.environment : false) m.envMap = cieloBarato();
  m.userData.molde = { tipo: 'cristal', estilo };
  m.onBeforeCompile = sh => {
    sh.fragmentShader = reemplaza(sh.fragmentShader, '#include <opaque_fragment>', /* glsl */`
      { float aC = clamp( diffuseColor.a + dot( totalSpecular, vec3( 0.2126, 0.7152, 0.0722 ) ) * 1.3, 0.0, 1.0 );
        outgoingLight = ( totalDiffuse * diffuseColor.a + ( outgoingLight - totalDiffuse ) ) / max( aC, 0.001 );
        diffuseColor.a = aC; }`, false);
  };
  m.customProgramCacheKey = () => 'moldeCristal' + VERSION;
  return (_cristales[estilo] = m);
}
const _armazones = {};
function armazon(estilo, base) {
  if (_armazones[estilo]) return _armazones[estilo];
  const a = AJUSTES.armazon[estilo] || AJUSTES.armazon.vista, m = base.clone();
  m.color.set(a.color); m.metalness = a.metal; m.roughness = a.rugosidad; m.envMapIntensity = 1.4;
  return (_armazones[estilo] = m);
}
/** Muestra u oculta los anteojos de una persona. estilo: 'vista' | 'sol' | false. */
export function ponLentes(obj, estilo, mundo) {
  let nodo = null;
  obj.traverse(o => { if (o.name === 'lentes') nodo = o; });
  if (!nodo) return false;
  if (!estilo) { nodo.visible = false; nodo.scale.setScalar(0); return true; }
  if (estilo === true) estilo = 'vista';
  nodo.visible = true; nodo.scale.setScalar(1);
  nodo.traverse(o => {
    if (!o.isMesh) return;
    o.castShadow = false; o.frustumCulled = false;
    if (o.material.name === 'cristal') { o.material = cristal(estilo, mundo); o.renderOrder = 2; }
    else if (o.material.name === 'armazon') o.material = armazon(estilo, o.material);
  });
  return true;
}

// ─────────────────────────────────────────── Placa del nombre ───────────────────────────────────────────
const _placas = new Map();
/** Textura de la placa: metal cepillado dorado con el nombre grabado (una por nombre; se comparten). */
export function texturaPlaca(nombre = '') {
  const clave = String(nombre || '');
  if (_placas.has(clave)) return _placas.get(clave);
  if (typeof document === 'undefined') return null;
  const c = document.createElement('canvas'); c.width = 384; c.height = 120;
  const g = c.getContext('2d'), w = c.width, h = c.height;
  const fondo = g.createLinearGradient(0, 0, 0, h); fondo.addColorStop(0, '#f1dca6'); fondo.addColorStop(0.5, '#dcc084'); fondo.addColorStop(1, '#c9a865');
  g.fillStyle = fondo; g.fillRect(0, 0, w, h);
  const r = azar(9); g.globalAlpha = 0.10;                                       // cepillado horizontal
  for (let i = 0; i < 260; i++) { g.fillStyle = r() < 0.5 ? '#fff' : '#6b5227'; g.fillRect(r() * w, r() * h, 40 + r() * 160, 1); }
  g.globalAlpha = 1; g.strokeStyle = '#7d6230'; g.lineWidth = 3; g.strokeRect(5, 5, w - 10, h - 10);
  if (clave) {
    const t = clave.toLocaleUpperCase('es');
    let px = 62; g.textAlign = 'center'; g.textBaseline = 'middle';
    const fuente = p => `600 ${p}px "Cormorant Garamond", "Iowan Old Style", Georgia, "Times New Roman", serif`;
    g.font = fuente(px);
    try { g.letterSpacing = '5px'; } catch { /* navegadores viejos */ }
    while (g.measureText(t).width > w - 44 && px > 22) { px -= 2; g.font = fuente(px); }
    g.fillStyle = '#fff6da'; g.fillText(t, w / 2 + 1.5, h / 2 + 5.5);               // filo de luz del grabado
    g.fillStyle = '#2b1e0c'; g.fillText(t, w / 2, h / 2 + 4);
  }
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; tex.flipY = false;
  _placas.set(clave, tex);
  return tex;
}
/** Pone el nombre en la placa de una persona del personal (clona el material de la placa: una textura por nombre). */
export function ponNombre(obj, nombre) {
  let hecho = false;
  obj.traverse(o => {
    if (!o.isMesh || o.material.name !== 'placa') return;
    const tex = texturaPlaca(nombre); if (!tex) return;
    o.material = clonaMaterial(o.material); o.material.map = tex; o.material.needsUpdate = true; hecho = true;
  });
  return hecho;
}

// ─────────────────────────────────────────── vistePersona ───────────────────────────────────────────
/**
 * Viste a UNA persona (un clon de gltf.scene ya pasado por preparaModelo).
 * opciones:
 *   ficha     su entrada de gente.json (para saber qué prendas tiene, si es de uniforme y sus lentes de fábrica)
 *   camisa    color de la prenda de arriba (camisa o vestido)      abajo   color del pantalón o la falda
 *   vivo      segundo tono del uniforme (bordado y cinturón)       nombre  texto de la placa (personal)
 *   uniforme  false = sin bordado ni placa aunque el cuerpo los traiga; 'spa', 'recepcion'… = colores de UNIFORMES si no se dan
 *   lentes    'vista' | 'sol' | false (por omisión, los de fábrica de la ficha)
 *   talla     escala del cuerpo
 *   azar, paleta   si no se dan colores y hay `azar` (función 0..1), tres de cada cuatro reciben ropa de la paleta
 */
export function vistePersona(obj, op = {}) {
  const ficha = op.ficha || {}, esStaff = ficha.rol === 'staff' || ficha.uniforme;
  const area = esStaff && typeof op.uniforme === 'string' ? UNIFORMES[op.uniforme] : null;   // uniforme: 'spa' → su paleta
  let lentes = null;
  obj.traverse(o => {
    if (o.name === 'lentes') lentes = o;
    if (!o.isMesh) return;
    const n = o.material.name;
    if ((n === 'bordado' || n === 'placa') && op.uniforme === false) { o.visible = false; return; }
    let color = ROPA_ARRIBA.has(n) ? (op.camisa ?? area?.prenda) : ROPA_ABAJO.has(n) ? (op.abajo ?? area?.abajo) : DEL_VIVO.has(n) ? (op.vivo ?? area?.vivo) : null;
    if (color == null && op.azar && !esStaff && (ROPA_ARRIBA.has(n) || ROPA_ABAJO.has(n)) && op.azar() < 0.75) {
      const lista = ROPA_ABAJO.has(n) ? OSCUROS : (op.paleta || OSCUROS);
      color = lista[Math.floor(op.azar() * lista.length)];
    }
    if (color != null) { o.material = clonaMaterial(o.material); o.material.color.set(color); }
  });
  if (op.nombre) ponNombre(obj, op.nombre);
  if (lentes) ponLentes(obj, op.lentes === undefined ? (lentes.userData.lentes ?? ficha.lentes ?? false) : op.lentes, op.mundo);
  if (op.talla) obj.scale.setScalar(op.talla);
  return obj;
}

/** Atajo para un GLB de una sola persona (el cuerpo del visitante): prepara y viste gltf.scene sin clonar. */
export function moldea(gltf, ficha = {}, op = {}) { preparaModelo(gltf, ficha, op); return vistePersona(gltf.scene, { ficha, ...op }); }
