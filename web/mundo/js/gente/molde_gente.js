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
//   pelo_cabellos    los cabellos sueltos del grado fino (pelo_fino.js): cada uno se ensancha en la gráfica para mirar siempre a la cámara.
// `fina` (prendeFina) = se ve de frente: ojos con fondo y agua, pestañas de su grosor, piel con dos brillos. Lo llevan tú y quien tengas enfrente.
// Todo es MeshStandardMaterial con onBeforeCompile: respeta sombras, niebla, tonemapping, reversedDepthBuffer
// y mallas con esqueleto; un programa por tipo de material (se comparte entre todas las personas).
import * as THREE from 'three';
import { dotaCara, escribeCara } from './fino.js';

export const VERSION = 8;

// ─────────────────────────────────────────── Ajustes del molde ───────────────────────────────────────────
// Tocar un número aquí cambia a TODOS los personajes.
export const AJUSTES = {
  piel: { poro: 0.40, rugosidad: 1.0, vuelta: 0.35, rojo: [1.0, 0.46, 0.34], entorno: 0.9, color: 0.85, tono: [1.0, 0.995, 1.04] },     // color: cuánto color conserva; tono: hacia dónde se va (sin esto, con el sol cálido todos salían amarillos)
  ojo: { rugosidad: 0.08, destello: 0.8, esclerotica: [0.86, 0.84, 0.82] },
  pelo: { banda: 0.10, banda2: 0.22, relieve: 0.0010, traspasa: 0.45, corte: 0.42, suave: 9.0 },   // suave: metros hasta los que se dibuja la pasada de puntas finas
  tela: { trama: 0.55, pelusa: 0.12, pliegue: 0.85 },
  arruga: { lino: 0.27, algodon: 0.17, punto: 0.07, mosaico: 2.6 },     // arruga suave de la tela y cuántas veces se repite en el UV
  sombra: { directa: 0.38, ambiente: 1.0 },                             // cuánto pesa la sombra propia horneada (z de _ZONA)
  // repeticiones del mosaico de detalle sobre el UV de cada material (≈ tamaño real del poro y del hilo)
  mosaico: { cabeza: 38, cuerpo: 96, tela: 54 },
  cerca: [2.2, 7.0],            // metros: el microdetalle se apaga entre estas dos distancias
  gesto: { activo: true, contacto: 5.5, lejos: 12, sonrisa: 0.35 },      // metros a los que ve a los ojos y a los que deja de mover la cara; sonrisa al cruzar la mirada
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

const TELAS = { camisa: 'lino', vestido: 'lino', pantalon: 'lino', falda: 'lino', vivo: 'algodon' };
const TIPO_TELA = { lino: 0, algodon: 1, punto: 2 };
const TIPOS = { cuerpo: 'piel', cabeza: 'piel', pelo: 'pelo', camisa: 'tela', pantalon: 'tela', falda: 'tela', vestido: 'tela', vivo: 'tela', bordado: 'bordado', placa: 'placa', armazon: 'armazon', cristal: 'cristal' };
const SIN_SOMBRA = new Set(['bordado', 'placa', 'armazon', 'cristal', 'vivo']);
const ROPA_ARRIBA = new Set(['camisa', 'vestido']), ROPA_ABAJO = new Set(['pantalon', 'falda']), DEL_VIVO = new Set(['vivo', 'bordado']);
export const OSCUROS = ['#f3f0e8', '#e6dcc8', '#d2bc98', '#2b3a55', '#26262b', '#2f5f6c'];

// ─────────────────────────────────────────── Texturas de detalle (por código) ───────────────────────────────────────────
let _detalle = null;
/** Dos mosaicos de 256 px generados una sola vez y compartidos por todos: `micro` (RG normal de poro, B mechones, A grano) y `trama` (RG tejido plano, BA punto). */
function detalle() { while (!_detalle) (_obra ||= hazDetalle()).next(); return _detalle; }
/** Lo mismo, pero en pedacitos y sin detener el cuadro (son unos 80 ms de cuentas). Quien pueda esperar, que lo pida antes por aquí. */
export async function adelantaDetalle() {
  while (!_detalle) { const t = performance.now(); while (!_detalle && performance.now() - t < 4) (_obra ||= hazDetalle()).next(); await new Promise(r => setTimeout(r, 8)); }
}
let _obra = null;
function* hazDetalle() {                                      // cada `yield` es un lugar donde se puede descansar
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
  const piel = campo(), n1 = ruido(48, 5); yield; const n2 = ruido(96, 9), n3 = ruido(14, 13); yield;
  for (let k = 0; k < 1500; k++) {
    const cx = r() * N, cy = r() * N, rad = 1.6 + r() * 2.2, hondo = 0.5 + r() * 0.5, R = Math.ceil(rad * 2);
    for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) {
      const d2 = (i * i + j * j) / (rad * rad); if (d2 > 4) continue;
      piel[(((cy | 0) + j) & M) * N + (((cx | 0) + i) & M)] -= hondo * Math.exp(-d2 * 1.6);
    }
  }
  yield;
  for (let i = 0; i < N * N; i++) piel[i] = piel[i] * 0.75 - Math.abs(n1[i] - 0.5) * 1.3 + (n2[i] - 0.5) * 0.5 + (n3[i] - 0.5) * 0.8;
  const np = normalDe(piel, 1.5); yield;
  // Mechones: vetas a lo largo de V (se muestrea estirado), con hebras claras y oscuras
  const veta = campo(), v1 = ruido(128, 21), v2 = ruido(64, 23); yield;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const yy = (y >> 4) << 4; veta[y * N + x] = 0.55 * v1[yy * N + x] + 0.45 * v2[(yy >> 1) * N + x]; }
  const micro = new Uint8Array(N * N * 4);
  for (let i = 0; i < N * N; i++) { micro[i * 4] = 127.5 + np[i * 2] * 127.5; micro[i * 4 + 1] = 127.5 + np[i * 2 + 1] * 127.5; micro[i * 4 + 2] = veta[i] * 255; micro[i * 4 + 3] = (0.6 * n2[i] + 0.4 * n1[i]) * 255; }
  yield;
  // Tejido plano (lino / algodón): hilos de urdimbre y trama que pasan uno arriba y uno abajo, con hilo irregular
  const P = 8, tej = campo(), pun = campo(), irr = ruido(32, 31), irr2 = ruido(8, 33);
  for (let y = 0; y < N; y++) { if (!(y & 63)) yield; for (let x = 0; x < N; x++) {
    const ix = (x / P) | 0, iy = (y / P) | 0, fx = (x % P + 0.5) / P - 0.5, fy = (y % P + 0.5) / P - 0.5, arriba = (ix + iy) & 1;
    const urd = Math.cos(fx * Math.PI) * (arriba ? 1 : 0.45) * (0.8 + 0.4 * Math.cos(fy * Math.PI * 2 + (arriba ? 0 : Math.PI)));
    const tra = Math.cos(fy * Math.PI) * (arriba ? 0.45 : 1) * (0.8 + 0.4 * Math.cos(fx * Math.PI * 2 + (arriba ? Math.PI : 0)));
    tej[y * N + x] = Math.max(urd, tra) * (0.75 + 0.5 * irr[iy * P * N + x]) + (irr2[y * N + x] - 0.5) * 0.25;
    // punto: columnas de «V» encadenadas
    const c = (x % 16) / 16 - 0.5, f = ((y + (Math.abs(c) * 16 | 0)) % 8) / 8;
    pun[y * N + x] = Math.cos(c * Math.PI * 2) * 0.5 + Math.sin(f * Math.PI) * 0.6;
  } }
  yield; const nt = normalDe(tej, 1.6); yield; const nk = normalDe(pun, 1.2); yield;
  const trama = new Uint8Array(N * N * 4);
  for (let i = 0; i < N * N; i++) { trama[i * 4] = 127.5 + nt[i * 2] * 127.5; trama[i * 4 + 1] = 127.5 + nt[i * 2 + 1] * 127.5; trama[i * 4 + 2] = 127.5 + nk[i * 2] * 127.5; trama[i * 4 + 3] = 127.5 + nk[i * 2 + 1] * 127.5; }
  // Arrugas de lino: dobleces cortos y curvos en todas direcciones, sobre ondas anchas (RG normal, B altura, A hilo irregular)
  const arr = campo(), ro = azar(303), a1 = ruido(5, 51), a2 = ruido(9, 57);
  for (let k = 0; k < 120; k++) {
    if (k % 12 === 0) yield;
    let x = ro() * N, y = ro() * N, ang = ro() * Math.PI * 2; const largo = 26 + ro() * 90, ancho = 2.2 + ro() * 4.6, alto = (0.35 + ro() * 0.65) * (ro() < 0.72 ? 1 : -0.8), giro = (ro() - 0.5) * 0.05, R = Math.ceil(ancho * 2.6);
    for (let t = 0; t < largo; t += 1.5) {
      const punta = Math.sin(Math.PI * t / largo) ** 0.8; x += Math.cos(ang) * 1.5; y += Math.sin(ang) * 1.5; ang += giro + (ro() - 0.5) * 0.10;
      for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) {
        const px = Math.floor(x) + i, py = Math.floor(y) + j, d2 = ((px - x) ** 2 + (py - y) ** 2) / (ancho * ancho), q = alto * punta * Math.exp(-d2), m = (py & M) * N + (px & M);
        if (Math.abs(q) > Math.abs(arr[m]) || arr[m] * q < 0) arr[m] += (q - arr[m]) * 0.5;
      }
    }
  }
  yield;
  for (let i = 0; i < N * N; i++) arr[i] = arr[i] * 3.4 + (a1[i] - 0.5) * 8 + (a2[i] - 0.5) * 3.5;
  yield; const na = normalDe(arr, 0.42), arrugas = new Uint8Array(N * N * 4); yield;
  for (let i = 0; i < N * N; i++) { arrugas[i * 4] = 127.5 + na[i * 2] * 127.5; arrugas[i * 4 + 1] = 127.5 + na[i * 2 + 1] * 127.5; arrugas[i * 4 + 2] = Math.max(0, Math.min(255, 127.5 + arr[i] * 14)); arrugas[i * 4 + 3] = micro[i * 4 + 3]; }
  const tex = d => { const t = new THREE.DataTexture(d, N, N, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.colorSpace = THREE.NoColorSpace; t.needsUpdate = true; return t; };
  const plana = new THREE.DataTexture(new Uint8Array([128, 128, 255, 255]), 1, 1, THREE.RGBAFormat); plana.needsUpdate = true;
  const blanca = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1, THREE.RGBAFormat); blanca.colorSpace = THREE.SRGBColorSpace; blanca.needsUpdate = true;
  _detalle = { micro: tex(micro), trama: tex(trama), arrugas: tex(arrugas), plana, blanca };
}
function azar(s) { let a = s >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// ─────────────────────────────────────────── Sombreadores ───────────────────────────────────────────
const U = { cerca: { value: new THREE.Vector2(...AJUSTES.cerca) } };       // uniformes comunes a todos
// Luz de tocador: pareja, tibia y de frente, como la de un espejo de camerino. No es una lámpara más de la escena (costaría en todo lo
// que se dibuja): sólo la reciben la piel, el pelo y la ropa. xyz = hacia dónde está (mundo), w = fuerza. La prende gente/capa_yo.js.
export const TOCADOR = { value: new THREE.Vector4(0, 1, 0, 0) };
export const TOCADOR_F = /* glsl */`
    if ( uTocador.w > 0.001 ) {
      vec3 haciaL = normalize( ( viewMatrix * vec4( uTocador.xyz, 0.0 ) ).xyz );
      reflectedLight.directDiffuse += vec3( 1.0, 0.94, 0.86 ) * uTocador.w * ( 0.30 + 0.70 * saturate( dot( normal, haciaL ) * 0.75 + 0.25 ) ) * BRDF_Lambert( material.diffuseContribution );
    }`;

const CABECERA_V = /* glsl */`
#ifdef MOLDE_ZONA
  attribute vec3 _zona;
#endif
#ifdef MOLDE_HEBRA
  attribute vec3 _hebra;
#endif
#ifdef MOLDE_PELO
  varying vec3 vHebra;
#endif
#ifdef MOLDE_FIBRA
  attribute vec4 _tono, _dato; uniform vec4 uMolde; varying vec4 vTono; varying vec2 vFibra;
#endif
#ifdef MOLDE_CASCO
  attribute vec4 _casco; varying float vCasco;
#endif
varying vec3 vZona;`;
const CUERPO_V = /* glsl */`
#ifdef MOLDE_CASCO
  vCasco = _casco.x;
#endif
#ifdef MOLDE_ZONA
  vZona = _zona;
#elif defined( MOLDE_FIBRA )
  vZona = vec3( 0.0, 0.0, _dato.z ); vTono = vec4( _tono.rgb * _tono.rgb, _tono.a ); vFibra = vec2( _dato.x * 2.0 - 1.0, _dato.w );
#else
  vZona = vec3( 0.0, 0.0, 1.0 );
  #ifdef MOLDE_PIEL
    vZona.x = 1.0;
  #endif
#endif
#ifdef MOLDE_PELO
  {
    #ifdef MOLDE_HEBRA
      vec3 heb = _hebra;
    #else
      vec3 heb = vec3( 0.0, -1.0, 0.0 );
    #endif
    #ifdef USE_SKINNING
      heb = ( skinMatrix * vec4( heb, 0.0 ) ).xyz;            // skinMatrix ya existe: lo declara skinnormal_vertex
    #endif
    vHebra = normalize( normalMatrix * heb + vec3( 1e-5 ) );
  }
#endif`;
// La pasada de puntas finas (pelo que se difumina) sólo vale de cerca: de lejos el vértice se recoge y no se pinta nada
const LEJOS_V = /* glsl */`
#ifdef MOLDE_SUAVE
  if ( - mvPosition.z > ${AJUSTES.pelo.suave.toFixed(1)} ) gl_Position = vec4( 0.0, 0.0, 2.0, 1.0 );
#endif`;

// Cada cabello es una cinta delgadísima que voltea a verte. Nunca mide menos de un punto de la pantalla (si no, titila); a cambio, de lejos quedan menos.
const FIBRA_V = /* glsl */`
  {
    vec3 rumbo = normalize( ( modelViewMatrix * vec4( ( skinMatrix * vec4( _hebra, 0.0 ) ).xyz, 0.0 ) ).xyz + 1e-6 ), lado = normalize( cross( rumbo, mvPosition.xyz ) );
    float punto = - mvPosition.z * 2.0 / ( projectionMatrix[ 1 ][ 1 ] * uMolde.y ), ancho = uMolde.x * _dato.y, real = max( ancho, punto * mix( 1.25, 0.85, _dato.w * _dato.w ) );
    if ( _tono.a > 0.25 + 0.8 * uMolde.x / max( uMolde.x, punto ) || - mvPosition.z > ${AJUSTES.pelo.suave.toFixed(1)} ) real = 0.0;      // de lejos sobran cabellos: ése se queda sin ancho, de la raíz a la punta (moverlo de lugar estiraría a los que a medias sí se ven)
    mvPosition.xyz += lado * ( _dato.x - 0.5 ) * real + normalize( - mvPosition.xyz ) * 0.0004;
    gl_Position = projectionMatrix * mvPosition;
  }`;

const CABECERA_F = /* glsl */`
uniform sampler2D uMicro;
uniform sampler2D uTrama;
uniform vec4 uMolde;        // x: repeticiones del mosaico · y: fuerza del relieve fino · z: tipo de tela · w: fuerza de la dispersión / pelusa
uniform vec4 uMolde2;       // piel: rgb del terminador, a: destello del ojo · pelo: x banda, y banda2, z relieve, w traspasa · tela: x pliegue
uniform vec2 uCerca;
uniform vec4 uTocador;
varying vec3 vZona;
#ifdef MOLDE_PELO
  varying vec3 vHebra;
#endif
#ifdef MOLDE_FIBRA
  varying vec4 vTono; varying vec2 vFibra;
#endif
#ifdef MOLDE_CASCO
  uniform vec3 uCasco; varying float vCasco;
#endif
float gPiel = 0.0, gPelo = 0.0, gOjo = 0.0, gCerca = 1.0, gDesvio = 0.0, gSombra = 1.0;
vec3 gHebra = vec3( 0.0, 1.0, 0.0 ), gTinte = vec3( 0.0 );
// La cara ocupa más lugar en su textura (herramientas/estudio/rostro.py, LUGAR): aquí se deshace para que el poro mida lo mismo en toda la cabeza
vec2 caraUv( vec2 p ) { vec2 d = p - vec2( 0.5, 0.40 ); return vec2( 0.5, 0.335 ) + d * ( 0.55 + vec2( 1.8, d.y < 0.0 ? 1.796875 : 1.550926 ) * d * d ); }
float moldeLuma( vec3 c ) { return dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ); }`;

// La luz directa pasa por aquí: primero la de siempre y luego lo propio de piel, pelo y tela
const LUZ_F = /* glsl */`
void RE_Direct_Molde( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
  RE_Direct_Physical( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
  float ndl = dot( geometryNormal, directLight.direction );
  vec3 medio = normalize( directLight.direction + geometryViewDir );
  #ifdef MOLDE_PIEL
    // dispersión falsa: la luz da la vuelta un poco más allá del terminador y sale rojiza
    // (cada color se mete a distinta profundidad: el rojo viaja más que el verde y el azul)
    vec3 w = uMolde.w * mix( uMolde2.rgb, vec3( 1.0 ), 0.12 );
    vec3 vuelta = max( vec3( 0.0 ), ( ndl + w ) / ( 1.0 + w ) ) - max( 0.0, ndl );
    reflectedLight.directDiffuse += directLight.color * BRDF_Lambert( material.diffuseContribution ) * vuelta * mix( uMolde2.rgb, vec3( 1.0 ), 0.35 ) * 0.9 * gPiel;
    // vello finísimo: un borde de luz suave a contraluz
    float vello = pow( 1.0 - saturate( dot( geometryNormal, geometryViewDir ) ), 4.0 );
    reflectedLight.directDiffuse += directLight.color * material.diffuseContribution * vello * saturate( ndl * 0.7 + 0.3 ) * 0.10 * gPiel;
    #ifdef MOLDE_FINA
    { // la piel brilla dos veces: el velo ancho de siempre y otro más apretado, de su grasita natural
      float nh2 = saturate( dot( geometryNormal, medio ) ), fr = 0.028 + 0.972 * pow( 1.0 - saturate( dot( geometryViewDir, medio ) ), 5.0 );
      reflectedLight.directSpecular += directLight.color * saturate( ndl ) * fr * ( pow( nh2, 34.0 ) * 1.5 + pow( nh2, 9.0 ) * 0.35 ) * gPiel * gSombra;
    }
    #endif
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
        vec4 kp = vec4( 0.015, 0.03, 0.0, 0.25 );      // el pintado en la piel casi no brilla: se veía gris
      #endif
      vec3 t1 = normalize( gHebra + geometryNormal * ( gDesvio - 0.10 ) );
      vec3 t2 = normalize( gHebra + geometryNormal * ( gDesvio * 1.6 + 0.20 ) );
      float a1 = dot( t1, medio ), a2 = dot( t2, medio );
      float b1 = pow( sqrt( max( 0.0, 1.0 - a1 * a1 ) ), 90.0 ), b2 = pow( sqrt( max( 0.0, 1.0 - a2 * a2 ) ), 18.0 );
      float luzp = saturate( ndl * 0.8 + 0.30 ) * gSombra;
      float claro = moldeLuma( gTinte );
      float hilo = saturate( claro * 9.0 + 0.12 ) * ( 1.0 - 0.72 * saturate( claro * 1.8 ) );            // sólo brillan las hebras, no los huecos; el rubio brilla por su propio color
      reflectedLight.directSpecular += directLight.color * luzp * gPelo * hilo * ( kp.x * b1 * ( vec3( 0.30 ) + gTinte * 3.4 ) + kp.y * b2 * ( gTinte * 2.6 + vec3( 0.030, 0.024, 0.020 ) ) );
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
    gOjo = vZona.y; gSombra = vZona.z;
    #ifdef MOLDE_FINA
    if ( gOjo > 0.5 ) {
      // El iris está hundido tras la córnea: se ve corrido según desde dónde mires. Y el fondo del ojo es claro, no gris.
      vec2 c = vMapUv - 0.5; float d = length( c );
      vec3 mira = normalize( vViewPosition ), n = normalize( vNormal ), ras = mira - n * dot( mira, n ), px = dFdx( - vViewPosition ), py = dFdy( - vViewPosition );
      vec2 ux = dFdx( vMapUv ), uy = dFdy( vMapUv ); float a = dot( px, px ), b = dot( px, py ), e = dot( py, py ), k = max( a * e - b * b, 1e-20 ), rx = dot( ras, px ), ry = dot( ras, py );
      vec2 corre = ( ux * ( rx * e - ry * b ) + uy * ( ry * a - rx * b ) ) / k * 0.0019;
      vec2 q = c - corre * ( 1.0 - smoothstep( 0.10, 0.175, d ) ); float r = length( q );
      vec3 t = texture2D( map, 0.5 + q ).rgb; float iris = 1.0 - smoothstep( 0.140, 0.158, r ), pupila = 1.0 - smoothstep( 0.040, 0.050, r ), gris = moldeLuma( t );
      vec3 blanco = mix( vec3( gris ), t, 0.55 ) * vec3( 1.20, 1.13, 1.08 ) * ( 1.0 - 0.34 * smoothstep( 0.17, 0.36, d ) );      // cálido, y más apagado hacia las esquinas: el blanco parejo se ve de muñeco
      vec3 color = mix( vec3( gris ), t, 0.96 ) * ( 0.92 + 0.60 * smoothstep( 0.05, 0.10, r ) * ( 1.0 - smoothstep( 0.10, 0.145, r ) ) ) * ( 1.0 + 3.2 * clamp( q.y, -0.12, 0.12 ) );      // un iris de verdad es apagado y se aclara del lado contrario a la luz
      diffuseColor.rgb = mix( blanco, color * ( 1.0 - 0.96 * pupila ), iris ) * ( 1.0 - 0.55 * smoothstep( 0.118, 0.150, r ) * ( 1.0 - smoothstep( 0.150, 0.180, r ) ) );
      gSombra = mix( gSombra, 1.0, 0.45 );
    }
    #else
    if ( gOjo > 0.5 ) { float gris = moldeLuma( diffuseColor.rgb ); diffuseColor.rgb = mix( vec3( gris ), diffuseColor.rgb, 0.70 ); }
    #endif
    #ifdef MOLDE_CASCO
      diffuseColor.rgb = mix( diffuseColor.rgb, uCasco, 0.86 * smoothstep( 0.10, 0.80, vCasco + ( texture2D( uMicro, vMapUv * 61.0 ).a - 0.5 ) * 0.55 ) );
    #endif
    {
      float hondo = max( gOjo, step( vZona.x + vZona.y, 0.5 ) );                           // ojo y boca: la sombra pinta directo
      diffuseColor.rgb *= mix( vec3( 1.0 ), vec3( 0.90, 0.89, 0.88 ), gOjo ) * mix( vec3( 1.0 ), vec3( mix( vZona.z, gSombra, gOjo ) ), hondo );
      // sombra propia de la piel: se va al rojo, no al gris
      diffuseColor.rgb *= mix( vec3( 1.0 ), pow( vec3( max( gSombra, 0.02 ) ), vec3( 0.80, 1.0, 1.06 ) ), ( 1.0 - hondo ) * ${AJUSTES.sombra.directa.toFixed(2)} );
    }`,
  pelo: /* glsl */`
    gCerca = 1.0 - smoothstep( uCerca.x, uCerca.y, length( vViewPosition ) );
    gSombra = vZona.z; gPelo = 1.0 - vZona.x;                                   // x marca las pestañas: ni brillo ni volumen
    diffuseColor.rgb *= mix( 1.0, 0.25, vZona.x ) * mix( 1.0, gSombra, 0.62 );   // lo hondo de la melena, más oscuro
    gTinte = diffuseColor.rgb;
    { // cobertura constante: al alejarse el alfa crece con el nivel de mipmap y las puntas no se adelgazan
      vec2 px = vMapUv * vec2( textureSize( map, 0 ) ); float lod = max( 0.0, 0.5 * log2( max( dot( dFdx( px ), dFdx( px ) ), dot( dFdy( px ), dFdy( px ) ) ) ) );
      diffuseColor.a = saturate( diffuseColor.a * ( 1.35 + 0.28 * lod ) );
      #ifdef MOLDE_FINA
        #ifdef MOLDE_HEBRA
          diffuseColor.a *= smoothstep( 0.0, 0.75, vZona.y - 0.55 * texture2D( uMicro, vMapUv * vec2( 23.0, 1.5 ) ).b );      // la cinta nace de a poco: la orilla la hacen los cabellos
        #else
        if ( vZona.x > 0.5 ) { diffuseColor.a = saturate( ( sampledDiffuseColor.a - 0.10 - 0.06 * uMolde.y - 0.08 * vZona.y ) * 1.55 ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.050, 0.032, 0.022 ), 0.35 + 0.45 * max( uMolde.y, vZona.y ) ); }      // de su grosor; las de abajo, y en los hombres, apenas
        #endif
      #endif
      #ifdef MOLDE_SUAVE
        diffuseColor.a = smoothstep( 0.03, 0.72, diffuseColor.a );
        if ( diffuseColor.a > 0.985 ) discard;                                  // eso ya lo pintó la pasada sólida
      #endif
    }`,
  fibra: /* glsl */`
    gSombra = vZona.z; gPelo = 1.0; diffuseColor.rgb = vTono.rgb * mix( 0.70, 1.0, gSombra ) * mix( 0.82, 1.0, smoothstep( 0.0, 0.2, vFibra.y ) ); gTinte = diffuseColor.rgb;`,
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
    }
    #ifdef MOLDE_JUNTA
    { // la ligera trae toda su ropa en una sola pieza (se dibuja de una vez): vZona.y dice si es blusa, pantalón (.33), placa (.66) o tenis (1)
      vec3 de = vZona.y < 0.16 ? diffuse : vZona.y < 0.5 ? uAbajo : vZona.y < 0.83 ? vec3( 0.50, 0.33, 0.11 ) : vec3( 0.80, 0.78, 0.73 );
      diffuseColor.rgb = de * diffuseColor.rgb / max( diffuse, vec3( 0.004 ) );
    }
    #endif
    #ifdef MOLDE_VIVO
    { // uniforme: franja del segundo tono en cuello, mangas y ruedo (vZona.x vale .5 en la raya), con su costura
      float raya = vZona.x - 0.5, orilla = max( fwidth( raya ), 0.0005 );
      diffuseColor.rgb = mix( diffuseColor.rgb, uVivo * diffuseColor.rgb / max( diffuse, vec3( 0.004 ) ), smoothstep( - orilla, orilla, raya ) );
      diffuseColor.rgb *= 1.0 - 0.30 * gCerca * ( 1.0 - smoothstep( 0.02, 0.05 + orilla, abs( raya ) ) );
    }
    #endif
    gSombra = vZona.z;
    diffuseColor.rgb *= mix( vec3( 1.0 ), pow( vec3( max( gSombra, 0.02 ) ), vec3( 0.92, 1.0, 1.04 ) ), ${AJUSTES.sombra.directa.toFixed(2)} );`,
  bordado: /* glsl */`
    gCerca = 1.0;`,
};
const TRAS_RUGOSIDAD = {
  piel: /* glsl */`
    #ifdef USE_ROUGHNESSMAP
      gPelo = texelRoughness.r * ( 1.0 - gOjo );
    #endif
    gPiel = vZona.x * ( 1.0 - gPelo );
    diffuseColor.rgb = mix( diffuseColor.rgb, mix( vec3( moldeLuma( diffuseColor.rgb ) ), diffuseColor.rgb, ${AJUSTES.piel.color.toFixed(2)} ) * vec3( ${AJUSTES.piel.tono.map(v => v.toFixed(3)).join(', ')} ), gPiel );
    vec2 uvP = uMolde.z > 0.5 ? caraUv( vMapUv ) : vMapUv;
    vec4 micro = texture2D( uMicro, uvP * uMolde.x );
    vec4 micro2 = texture2D( uMicro, uvP * uMolde.x * 0.23 );
    roughnessFactor *= mix( 1.0, 0.80 + 0.40 * micro.a, gPiel * gCerca );
    { // piel viva: manchas muy suaves, unas más sonrosadas y otras más doradas
      float m3 = texture2D( uMicro, uvP * uMolde.x * 0.055 ).a - 0.5, m4 = texture2D( uMicro, uvP.yx * uMolde.x * 0.13 + 0.37 ).a - 0.5;
      diffuseColor.rgb *= 1.0 + gPiel * ( m3 * vec3( 0.02, -0.13, -0.10 ) + m4 * vec3( 0.03, 0.05, -0.05 ) );
    }
    roughnessFactor = max( roughnessFactor, 0.40 );                     // la piel nunca es espejo (ojeras y nariz grasosas)
    #ifdef USE_ROUGHNESSMAP
      roughnessFactor = mix( roughnessFactor, 0.27, texelRoughness.b * gPiel );    // salvo donde va brillo de verdad: labios
    #endif
    roughnessFactor = mix( roughnessFactor, 0.62, gPelo * 0.8 );
    roughnessFactor = mix( roughnessFactor, ${AJUSTES.ojo.rugosidad.toFixed(3)}, gOjo );`,
  pelo: /* glsl */`
    roughnessFactor = 0.82;`,
  fibra: /* glsl */`
    roughnessFactor = 0.7;`,
  tela: '',
  bordado: /* glsl */`
    roughnessFactor = 0.42;`,
};
const TRAS_NORMAL = {
  piel: /* glsl */`
    #ifdef USE_NORMALMAP_TANGENTSPACE
    {
      vec2 dn = ( ( micro.rg * 2.0 - 1.0 ) + ( micro2.rg * 2.0 - 1.0 ) * 0.3 ) * uMolde.y * gCerca * gPiel;
      #ifdef MOLDE_FINA
      { // de frente: poro del tamaño del poro, y cada uno con su puntito de sombra; el relieve grande, apenas (parecía papel arrugado)
        vec4 poro = texture2D( uMicro, uvP * uMolde.x * 2.7 + 0.13 ), poro2 = texture2D( uMicro, uvP.yx * uMolde.x * 1.9 + 0.41 );
        dn = ( ( poro.rg * 2.0 - 1.0 ) * 0.75 + ( poro2.rg * 2.0 - 1.0 ) * 0.45 + ( micro.rg * 2.0 - 1.0 ) * 0.22 ) * uMolde.y * gCerca * gPiel;
        float hoyo = saturate( 0.55 - poro.a ) * 1.1 + saturate( 0.5 - poro2.a ) * 0.7;
        diffuseColor.rgb *= 1.0 - hoyo * vec3( 0.16, 0.24, 0.26 ) * gPiel * gCerca;
      }
      #endif
      // pelo pintado (cabello, cejas, barba): hebras en relieve a lo ancho y vetas claras y oscuras
      float hebra = texture2D( uMicro, uvP * vec2( uMolde.x * 1.3, uMolde.x * 0.16 ) ).b;
      float hebra2 = texture2D( uMicro, uvP * vec2( uMolde.x * 3.1, uMolde.x * 0.37 ) ).b;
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
      normal = normalize( vNormal );                                            // normal de volumen horneada: no se voltea en la cara de atrás (adiós parches)
      gHebra = normalize( vHebra - normal * dot( vHebra, normal ) * 0.85 );
      vec3 ancho = normalize( cross( normal, gHebra ) );
      float veta = texture2D( uMicro, vMapUv * vec2( 23.0, 23.0 ) ).a - 0.5;
      normal = normalize( moldeRelieve( normal, min( lum, 0.45 ), uMolde2.z * gCerca, 1.0 ) + ancho * veta * 0.30 );
      gDesvio = ( lum - 0.25 ) * 0.45 + veta * 0.22;
    }`,
  fibra: /* glsl */`
    {
      normal = normalize( vNormal ); gHebra = normalize( vHebra );
      normal = normalize( normal - gHebra * dot( normal, gHebra ) * 0.8 + normalize( cross( gHebra, normal ) ) * vFibra.x * 0.55 * ( 1.0 - smoothstep( 0.35, 1.3, fwidth( vFibra.x ) ) ) );      // redondo a lo ancho, si se ve ancho: en uno de un solo punto saldría salpicado
      gDesvio = ( vTono.a - 0.5 ) * 0.22;
    }`,
  tela: /* glsl */`
    #ifdef USE_NORMALMAP_TANGENTSPACE
    {
      vec4 tr = texture2D( uTrama, vMapUv * uMolde.x * ( uMolde.z > 1.5 ? 0.55 : ( uMolde.z > 0.5 ? 1.25 : 1.0 ) ) );
      vec2 dn = ( ( uMolde.z > 1.5 ? tr.ba : tr.rg ) * 2.0 - 1.0 ) * uMolde.y * gCerca;
      diffuseColor.rgb *= 1.0 - 0.16 * gCerca * min( 1.0, dot( abs( dn ), vec2( 1.0 ) ) );        // entre hilo e hilo hay sombra: el tejido se ve de cerca
      if ( uMolde2.w > 0.5 ) { // falda cosida aquí (sin textura propia): dobladillo con su puntada a 2 cm de la orilla (v = 0)
        float ds = abs( vMapUv.y - 0.0125 ), fw = max( fwidth( vMapUv.y ), 0.0006 ), pt = step( 0.32, fract( vMapUv.x * 330.0 ) );
        diffuseColor.rgb *= 1.0 - 0.22 * ( 1.0 - smoothstep( 0.0006, 0.0006 + fw, ds ) ) * mix( 0.6, pt, gCerca ) * min( 1.0, 0.0012 / fw );
      }
      // arruga suave: dos escalas del mismo mosaico, giradas entre sí para que no se note la repetición
      vec2 u1 = vMapUv * uMolde2.z, u2 = mat2( 0.8, -0.6, 0.6, 0.8 ) * vMapUv * uMolde2.z * 2.37 + 0.31;
      vec4 r1 = texture2D( uMicro, u1 ), r2 = texture2D( uMicro, u2 );
      dn += ( ( r1.rg * 2.0 - 1.0 ) + mat2( 0.8, 0.6, -0.6, 0.8 ) * ( r2.rg * 2.0 - 1.0 ) * 0.55 ) * uMolde2.y;
      normal = normalize( normal + tbn[ 0 ] * dn.x + tbn[ 1 ] * dn.y );
    }
    #endif`,
  bordado: /* glsl */`
    normal = moldeRelieve( normal, sampledDiffuseColor.a * ( 0.6 + 0.4 * sampledDiffuseColor.g ), 0.0016, faceDirection );`,
};

// Sombra propia horneada sobre la luz de ambiente (cielo e interiores)
const SOMBRA_F = /* glsl */`
    {
      float luzA = mix( 1.0, gSombra, ${AJUSTES.sombra.ambiente.toFixed(2)} * ( 1.0 - gOjo ) );
      reflectedLight.indirectDiffuse *= luzA;
      reflectedLight.indirectSpecular *= luzA * luzA * ( 1.0 - 0.65 * gPelo );     // el cabello pintado no refleja el cielo (salía azul)
    }`;

function reemplaza(fuente, marca, texto, despues = true) {
  if (!fuente.includes(marca)) { console.warn('[molde] no encuentro', marca); return fuente; }
  return fuente.replace(marca, despues ? marca + '\n' + texto : texto + '\n' + marca);
}

/** Compila un material del molde. `this` es el material; lo propio de cada uno viaja en material.userData.molde. */
function alCompilar(sh) {
  const m = this.userData.molde, d = detalle();
  sh.uniforms.uMicro = { value: m.tipo === 'tela' ? d.arrugas : d.micro };       // la tela no necesita poro: en su lugar, arrugas
  sh.uniforms.uTrama = { value: d.trama };
  sh.uniforms.uCerca = U.cerca; sh.uniforms.uTocador = TOCADOR;
  sh.uniforms.uMolde = { value: m.u1 };
  sh.uniforms.uMolde2 = { value: m.u2 };
  if (m.vivo) sh.uniforms.uVivo = { value: new THREE.Color(m.vivo) };
  if (m.casco) sh.uniforms.uCasco = { value: new THREE.Color(m.casco) };
  if (m.abajo) sh.uniforms.uAbajo = { value: new THREE.Color(m.abajo) };
  sh.defines = sh.defines || {};
  const T = m.tipo;
  let v = sh.vertexShader, f = sh.fragmentShader;
  const def = `#define MOLDE_${T.toUpperCase()}\n` + (T === 'fibra' ? '#define MOLDE_PELO\n' : '') + (m.fina ? '#define MOLDE_FINA\n' : '') + (m.casco ? '#define MOLDE_CASCO\n' : '') + (m.zona ? '#define MOLDE_ZONA\n' : '') + (m.hebra ? '#define MOLDE_HEBRA\n' : '') + (m.suave ? '#define MOLDE_SUAVE\n' : '') + (m.vivo ? '#define MOLDE_VIVO\nuniform vec3 uVivo;\n' : '') + (m.abajo ? '#define MOLDE_JUNTA\nuniform vec3 uAbajo;\n' : '');
  v = reemplaza(v, '#include <common>', def + CABECERA_V);
  if (m.suave) v = reemplaza(v, '#include <project_vertex>', LEJOS_V);
  if (T === 'fibra') v = reemplaza(v, '#include <project_vertex>', FIBRA_V);
  v = reemplaza(v, '#include <begin_vertex>', CUERPO_V);
  f = reemplaza(f, '#include <common>', def + CABECERA_F + RELIEVE_F);
  f = reemplaza(f, '#include <aomap_fragment>', SOMBRA_F + TOCADOR_F);
  f = reemplaza(f, '#include <lights_physical_pars_fragment>', LUZ_F);
  f = reemplaza(f, '#include <map_fragment>', TRAS_MAPA[T] || '');
  f = reemplaza(f, '#include <roughnessmap_fragment>', TRAS_RUGOSIDAD[T] || '');
  f = reemplaza(f, '#include <normal_fragment_maps>', TRAS_NORMAL[T] || '');
  sh.vertexShader = v; sh.fragmentShader = f;
}
const claveDe = function () { const m = this.userData.molde; return 'molde' + VERSION + m.tipo + (m.zona ? 'z' : '') + (m.hebra ? 'h' : '') + (m.suave ? 's' : '') + (m.fina ? 'f' : '') + (m.casco ? 'c' : '') + (m.vivo ? 'v' : '') + (m.abajo ? 'j' : ''); };

/** Pone (o repone, tras clonar) el sombreador del molde en un material. */
function arma(mat) {
  const m = mat.userData.molde;
  if (!m || !['piel', 'pelo', 'fibra', 'tela', 'bordado'].includes(m.tipo)) return mat;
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

// ─────────────────────────────────────────── El grado fino ───────────────────────────────────────────
/** El material de los cabellos sueltos (pelo_fino.js), hermano del de su melena. `grosor`: metros del más ancho. */
export function materialFibra(melena, grosor) {
  const P = AJUSTES.pelo, m = new THREE.MeshStandardMaterial({ name: 'pelo', color: melena.color, roughness: 0.7, metalness: 0, envMapIntensity: 0.25, side: THREE.DoubleSide });
  m.userData.molde = { tipo: 'fibra', zona: false, hebra: true, a1: [grosor, 900, 0, 0], a2: [P.banda * 0.85, P.banda2 * 0.8, 0, P.traspasa * 0.4] };
  m.onBeforeRender = r => { m.userData.molde.u1.y = (r.getRenderTarget() || r.domElement).height; };           // cuántos puntos mide de alto lo que se está dibujando
  return arma(m);
}
/** Prende el detalle de cerca en la piel, los ojos y las pestañas de una persona (una vez por molde). Los mechones van aparte: hasta que ya nacieron sus cabellos (pelo_fino.js). */
export function prendeFina(raiz) {
  const hombre = raiz.userData.molde?.ficha?.sexo === 'm';
  const ya = new Set(); raiz.traverse(o => { const m = o.isMesh && o.material, d = m?.userData.molde; if (!d || ya.has(m) || d.hebra || !['piel', 'pelo'].includes(d.tipo)) return; ya.add(m); d.fina = true; m.needsUpdate = true;
    if (d.tipo === 'pelo' && d.zona) { d.u1.y = d.a1[1] = hombre ? 1 : 0; deAbajo(o.geometry); } });
}
/** Señala cuáles pestañas son las de abajo (y de su zona, que en el pelo no se usa). */
function deAbajo(g) {
  const p = g.attributes.position, z = g.attributes._zona, lado = [[0, 0], [0, 0]]; if (g.userData.abajo) return; g.userData.abajo = true;
  for (let i = 0; i < p.count; i++) { const l = lado[p.getX(i) > 0 ? 1 : 0]; l[0] += p.getY(i); l[1]++; }
  const u = g.attributes.uv, I = g.index, n = p.count, jefe = new Int32Array(n).map((_, i) => i), de = i => { while (jefe[i] !== i) i = jefe[i] = jefe[jefe[i]]; return i; };
  for (let i = 0; i < I.count; i += 3) { jefe[de(I.getX(i))] = de(I.getX(i + 1)); jefe[de(I.getX(i + 1))] = de(I.getX(i + 2)); }
  const alto = new Map(); for (let i = 0; i < n; i++) { const k = de(i), a = alto.get(k) || [Infinity, 0, -Infinity, 0]; if (u.getY(i) < a[0]) { a[0] = u.getY(i); a[1] = p.getY(i); } if (u.getY(i) > a[2]) { a[2] = u.getY(i); a[3] = p.getY(i); } alto.set(k, a); }
  for (let i = 0; i < n; i++) { const a = alto.get(de(i)); z.setY(i, a[3] < a[1] - 0.0004 && a[1] < lado[p.getX(i) > 0 ? 1 : 0][0] / lado[p.getX(i) > 0 ? 1 : 0][1] ? 1 : 0); } z.needsUpdate = true;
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
  const hechos = new Map(), melenas = [];
  raiz.traverse(o => {
    if (o.name === 'lentes') o.userData.lentes = ficha.lentes ?? (o.userData.lentes || (o.scale.x > 0 ? 'vista' : null));   // de fábrica
    if (!o.isMesh) return;
    const mat = o.material, nombre = mat.name, tipo = TIPOS[nombre];
    if (o.geometry.morphAttributes.position && nombre !== 'cabeza' && nombre !== 'pelo') o.geometry.morphAttributes = {};   // los gestos sólo mueven la cara y las pestañas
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
      mat.userData.molde = { tipo, zona, a1: [A.mosaico[nombre] || 60, A.piel.poro, nombre === 'cabeza' ? 1 : 0, A.piel.vuelta], a2: [...A.piel.rojo, A.ojo.destello] };
    } else if (tipo === 'pelo') {
      mat.alphaTest = A.pelo.corte; mat.alphaToCoverage = msaa; mat.transparent = false; mat.side = THREE.DoubleSide;
      // el alfa de la cobertura no debe llegar a la imagen (salían puntitos brillantes en las orillas): se queda el mayor
      Object.assign(mat, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.ZeroFactor, blendEquationAlpha: THREE.MaxEquation });
      mat.normalMap = null;
      mat.envMapIntensity = 0.2;
      melenas.push(o);
      mat.userData.molde = { tipo, zona, hebra: !!o.geometry.attributes._hebra, a1: [1, 0, 0, 0], a2: [A.pelo.banda, A.pelo.banda2, A.pelo.relieve, A.pelo.traspasa] };
    } else if (tipo === 'tela') {
      const sinTextura = !mat.map || mat.map === d.blanca;
      const tela = op.tela?.[nombre] || ficha.tela?.[nombre] || TELAS[nombre] || 'algodon';
      mat.envMapIntensity = 0.7;
      mat.metalnessMap = null; mat.metalness = 0;
      if (!mat.normalMap) mat.normalMap = d.plana;
      mat.userData.molde = { tipo, zona, tela, a1: [A.mosaico.tela, A.tela.trama, TIPO_TELA[tela] ?? 1, A.tela.pelusa], a2: [A.tela.pliegue, A.arruga[tela] ?? 0.3, A.arruga.mosaico, sinTextura ? 1 : 0] };
      if (nombre === 'camisa' && ficha.uniforme && zona) mat.userData.molde.vivo = '#a8834a';      // la franja del uniforme; vistePersona le pone el tono de su área
      if (mat.userData.junta) mat.userData.molde.abajo = '#26262b';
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
  // Pelo en dos pasadas: la sólida (recorte + MSAA, escribe profundidad) y otra de puntas finas, mezclada, encima
  for (const o of melenas) {
    if (!o.isSkinnedMesh || (op.peloFino ?? true) === false) continue;
    const fino = clonaMaterial(o.material);
    Object.assign(fino, { blending: THREE.NormalBlending, blendEquationAlpha: null, transparent: true, depthWrite: false, alphaTest: 0.02, alphaToCoverage: false, forceSinglePass: true });
    fino.userData.molde.suave = true;
    const s = new THREE.SkinnedMesh(o.geometry, fino);
    s.name = o.name + '_fino'; s.castShadow = false; s.frustumCulled = false; s.renderOrder = -0.5;   // después del cielo y antes de vidrios y agua: así el reflejo de una ventana también cubre las puntas
   
    s.position.copy(o.position); s.quaternion.copy(o.quaternion); s.scale.copy(o.scale);
    s.bind(o.skeleton, o.bindMatrix);
    if (o.morphTargetInfluences) { s.morphTargetInfluences = o.morphTargetInfluences.slice(); s.morphTargetDictionary = { ...o.morphTargetDictionary }; }
    o.parent.add(s);
  }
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
  const escena = mundo?.raiz;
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
    o.material = clonaMaterial(o.material); o.material.map = tex; o.material.needsUpdate = true; o.material.userData.suya = true; hecho = true;
  });
  return hecho;
}

// ─────────────────────────────────────────── Gestos y mirada ───────────────────────────────────────────
// Cada GLB trae seis gestos (morph targets, sólo en la cara): parpadeo, sonrisa, cejas, boca, mira_x y mira_y.
// Aquí se mueven solos: parpadea cada pocos segundos, los ojos dan saltitos y, si alguien se acerca de frente, lo ve a
// los ojos y le sonríe un poco más. El motor va colgado de onBeforeRender: quien no se dibuja no cuesta nada.
// (La idea del parpadeo, los saltos de ojos y el contacto visual sigue a Avatar Studio, (c) 2026 Rohit Biradar, MIT.)
const _mv = new THREE.Matrix4(), _pv = new THREE.Vector3();
const sigue = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
function avivaCara(cara, camara) {
  const c = cara, t = performance.now() / 1000, dt = Math.min(0.1, t - c.t);
  if (dt <= 0) return;
  c.t = t;
  const G = AJUSTES.gesto, v = c.v, r = Math.random;
  _mv.multiplyMatrices(c.hueso.matrixWorld, c.inversa).invert();
  _pv.setFromMatrixPosition(camara.matrixWorld).applyMatrix4(_mv).sub(c.ojos);      // la cámara vista desde la cara en reposo (mira a +Z)
  const lejos = _pv.length();
  if (lejos > G.lejos) { if (c.vivo) { c.vivo = false; for (const k in v) v[k] = 0; escribe(c); } return; }
  c.vivo = true;
  const yaw = Math.atan2(_pv.x, _pv.z), cab = Math.atan2(_pv.y, Math.hypot(_pv.x, _pv.z));
  // contacto visual: a ratos, como la gente; con `fija` (mientras se escoge la ropa o se diseña a la persona) no quita la vista de la cámara
  if (c.fija) c.ve = true; else if (t > c.cambia) { c.ve = r() < 0.72; c.cambia = t + (c.ve ? 2.5 + r() * 4 : 0.8 + r() * 1.6); if (!c.ve) { c.lx = (r() - 0.5) * 0.5; c.ly = (r() - 0.45) * 0.16; } }
  const defrente = lejos < G.contacto && Math.abs(yaw) < (c.fija ? 1.05 : 0.75) && Math.abs(cab) < 0.5 && _pv.z > 0;
  let px = 0, py = 0;
  if (defrente && c.ve) { px = THREE.MathUtils.clamp(yaw, c.fija ? -0.55 : -0.38, c.fija ? 0.55 : 0.38); py = THREE.MathUtils.clamp(cab, -0.10, 0.18); } else { px = c.lx; py = c.ly; }
  if (t > c.salto) { c.salto = t + 0.35 + r() * 1.5; const k = c.fija ? 0.008 : defrente && c.ve ? 0.022 : 0.06; c.sx = (r() - 0.5) * k; c.sy = (r() - 0.5) * k * 0.7; }
  const U12 = 12 * Math.PI / 180;
  v.mira_x = sigue(v.mira_x, (px + c.sx) / U12, 26, dt); v.mira_y = sigue(v.mira_y, (py + c.sy) / U12, 26, dt);
  // parpadeo: baja rápido, sube más lento; a veces doble
  if (t > c.parpadea + 0.24) c.parpadea = t + (r() < 0.14 ? 0.12 : 2.0 + r() * 4.2);
  const f = (t - c.parpadea) / 0.24, cierra = f > 0 && f < 1 ? (f < 0.35 ? f / 0.35 : 1 - (f - 0.35) / 0.65) : 0;
  v.parpadeo = Math.max(cierra * cierra * (3 - 2 * cierra), THREE.MathUtils.clamp(-v.mira_y * 0.4, 0, 0.3));   // el párpado acompaña a la mirada hacia abajo
  const q = c.pide;
  v.sonrisa = sigue(v.sonrisa, q.sonrisa ?? (defrente && c.ve ? G.sonrisa : 0), 2.2, dt);
  v.cejas = sigue(v.cejas, q.cejas ?? (defrente && c.ve ? 0.12 : 0), 3, dt);
  // hablar: sílabas irregulares mientras `habla` esté encendido
  if (q.habla) { if (t > c.silaba) { c.silaba = t + 0.07 + r() * 0.11; c.abre = r() < 0.22 ? 0 : 0.10 + r() * 0.26; } } else c.abre = q.boca ?? 0;
  v.boca = sigue(v.boca, c.abre, 18, dt);
  escribe(c, dt);
}
function escribe(c, dt = 1) {
  if (c.fina) { escribeCara(c.fina, c.v, !!c.pide.habla, c.t, dt); for (const m of c.mallas) { const I = m.morphTargetInfluences, W = c.fina.W; for (let i = 0; i < W.length; i++) I[i] = W[i]; } return; }
  for (const m of c.mallas) { const I = m.morphTargetInfluences; for (let i = 0; i < c.orden.length; i++) I[i] = c.v[c.orden[i]]; } }
const _ojosDe = new WeakMap();
/** Centro de los ojos en la pose de reposo (se mide una vez por geometría). */
function ojosDe(geo) {
  let c = _ojosDe.get(geo);
  if (!c) {
    c = new THREE.Vector3(0, 1.65, 0.1); const z = geo.attributes._zona, p = geo.attributes.position; let n = 0;
    if (z) { const s = new THREE.Vector3(); for (let i = 0; i < z.count; i++) if (z.getY(i) > 0.5) { s.x += p.getX(i); s.y += p.getY(i); s.z += p.getZ(i); n++; } if (n) c.copy(s.divideScalar(n)); }
    _ojosDe.set(geo, c);
  }
  return c;
}
function daVida(obj) {
  const mallas = [];
  obj.traverse(o => { if (o.isSkinnedMesh && o.geometry.morphAttributes.position && o.morphTargetDictionary && ('parpadeo' in o.morphTargetDictionary || 'EyeBlinkLeft' in o.morphTargetDictionary)) { o.morphTargetInfluences = o.morphTargetInfluences.slice(); mallas.push(o); } });
  const cabeza = mallas.find(m => m.material.name === 'cabeza');
  if (!cabeza) return; let deOjos = cabeza; obj.traverse(o => { if (o.isSkinnedMesh && o.material.name === 'cabeza' && o !== cabeza && !mallas.includes(o) && o.geometry.attributes._zona?.getY(0) > 0.5) deOjos = o; });   // en el cuerpo completo los ojos van aparte: giran con su hueso
  const i = cabeza.skeleton.bones.findIndex(b => b.name === 'cabeza');
  if (i < 0) return;
  const t = performance.now() / 1000, r = Math.random;
  const c = { mallas, hueso: cabeza.skeleton.bones[i], inversa: cabeza.skeleton.boneInverses[i], ojos: ojosDe(deOjos.geometry), fina: 'EyeBlinkLeft' in cabeza.morphTargetDictionary ? dotaCara(cabeza.morphTargetDictionary, cabeza.skeleton) : null, orden: Object.keys(cabeza.morphTargetDictionary).sort((a, b) => cabeza.morphTargetDictionary[a] - cabeza.morphTargetDictionary[b]),
    t, vivo: true, ve: true, cambia: t + 1 + r() * 4, salto: 0, sx: 0, sy: 0, lx: 0, ly: 0, parpadea: t + 0.8 + r() * 4, silaba: 0, abre: 0, pide: {}, v: { parpadeo: 0, sonrisa: 0, cejas: 0, boca: 0, mira_x: 0, mira_y: 0 } };
  obj.userData.cara = null; Object.defineProperty(obj, 'cara', { value: c, enumerable: false, configurable: true });   // fuera de userData: no se clona por JSON
  delete obj.userData.cara;
  if (AJUSTES.gesto.activo) cabeza.onBeforeRender = (_r, _e, camara) => avivaCara(c, camara);
}
/**
 * Pide un gesto a una persona ya vestida: gesto(obj, { sonrisa: 0…1, cejas: 0…1, boca: 0…1, habla: true|false }).
 * Lo que no se menciona sigue solo; null lo devuelve a su vida normal. Devuelve false si el cuerpo no trae gestos.
 */
export function gesto(obj, pide = {}) {
  if (!obj?.cara) return false;
  Object.assign(obj.cara.pide, pide);
  if (!AJUSTES.gesto.activo) { const c = obj.cara; for (const k of ['sonrisa', 'cejas', 'boca', 'parpadeo', 'mira_x', 'mira_y']) if (pide[k] != null) c.v[k] = pide[k]; escribe(c); }
  return true;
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
    if (color != null) { o.material = clonaMaterial(o.material); o.material.color.set(color); o.material.userData.suya = true; if (op.vivo && o.material.userData.molde?.vivo) o.material.userData.molde.vivo = op.vivo; if (op.abajo && o.material.userData.molde?.abajo) o.material.userData.molde.abajo = op.abajo; }
  });
  if (op.nombre) ponNombre(obj, op.nombre);
  if (lentes) ponLentes(obj, op.lentes === undefined ? (lentes.userData.lentes ?? ficha.lentes ?? false) : op.lentes, op.mundo);
  if (op.talla) obj.scale.setScalar(op.talla);
  daVida(obj);
  return obj;
}

/** Atajo para un GLB de una sola persona (el cuerpo del visitante): prepara y viste gltf.scene sin clonar. */
export function moldea(gltf, ficha = {}, op = {}) { preparaModelo(gltf, ficha, op); return vistePersona(gltf.scene, { ficha, ...op }); }
