// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de agua de casa: regaderas, lavabos, tarjas y tinas. Se abren con botones y palanquitas (objetos/capa_botones.js), nunca dando vuelta:
//   regadera   a la IZQUIERDA la presión (cerrada, 1, 2, 3), a la DERECHA la temperatura (3 de fría, templada, 3 de caliente)
//   lavabo, tarja y tina   dos palanquitas de tres escalones: caliente a la izquierda, fría a la derecha; lo que sale es la mezcla
// Cómo quedó cada llave lo guarda nucleo/estados.js: se queda abierta aunque te alejes o recargues, hasta que alguien la cierre.
// Las anclas `regadera`, `lavabo`, `tarja` y `tina` las declara la fábrica (herramientas/estudio/kit.py); otra capa puede sumar las suyas con
// `llaves` = [{ clase, ...ancla ya en el mundo }] (así lo hace capa_casas.js).
// Sólo se dibuja lo que se ve de cerca (VISTA) y pocas regaderas a la vez (TOPE); cada mueble arma sus mallas al abrirse y las suelta al secarse.
// Para cambiar cuánta agua sale en cada nivel: CAUDAL, SALE y VAPOR, aquí abajo.
import * as THREE from 'three';
import { anclasMundo } from '../nucleo/anclas.js';
import { estados, idDe } from '../nucleo/estados.js';

const _RLR = 'Ricardo López Reyero';
/** Por nivel de presión (0 cerrada … 3): cuánta agua, a qué velocidad sale (m/s) y qué tan fuerte suena. */
const CAUDAL = [0, 0.34, 0.68, 1], SALE = [0.8, 0.9, 1.9, 3.1], SUENA = [0, 0.38, 0.72, 1];
/** Por temperatura (0 más fría … 3 templada … 6 más caliente): cuánto vapor levanta. */
const VAPOR = [0, 0, 0, 0.10, 0.38, 0.68, 1];
export const NIVELES = { CAUDAL, SALE, SUENA, VAPOR };

const G = 9.81, TAU = Math.PI * 2;
const lim = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const hacia = (v, meta, dt, sube, baja) => meta > v ? Math.min(meta, v + dt / sube) : Math.max(meta, v - dt / baja);
const azarDe = s => () => { s = Math.imul(s ^ (s >>> 15), 2246822519) + 0x6d2b79f5 | 0; return ((s ^ (s >>> 13)) >>> 0) / 4294967296; };

// ── Sombreadores ─────────────────────────────────────────────────────────────────────────────────────────────
const RUIDO = /* glsl */`
  float hA( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * 0.1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
  vec2 hB( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * vec3( 0.1031, 0.1030, 0.0973 ) ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.xx + q.yz ) * q.zy ); }
  float ruA( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( hA( i ), hA( i + vec2( 1.0, 0.0 ) ), f.x ), mix( hA( i + vec2( 0.0, 1.0 ) ), hA( i + vec2( 1.0, 1.0 ) ), f.x ), f.y ); }
  // Anillos que deja cada gota al caer (pendiente de la superficie)
  vec2 anillos( vec2 p, float t, float celda ) {
    vec2 g = vec2( 0.0 );
    for ( int l = 0; l < 3; l ++ ) {
      float fl = float( l ); vec2 q = p / celda + fl * vec2( 0.37, 0.71 ) + 40.0, id = floor( q ); float ph = hA( id + fl * 17.0 ), tt = t * 3.1 + ph; vec2 az = hB( id + floor( tt ) * 1.7 + fl * 9.0 );
      float u = fract( tt ); vec2 d = ( fract( q ) - 0.32 - 0.36 * az ) * celda; float r = length( d ) + 1e-5, R = u * celda * 0.34, x = ( r - R ) / ( celda * 0.055 );
      g += d / r * cos( x * 2.2 ) * exp( - x * x ) * ( 1.0 - u ) * ( 1.0 - u );
    }
    return g;
  }
  // Hilos que escurren por una superficie parada: xy = pendiente, z = agua, w = lente (arriba oscuro, abajo claro)
  vec4 escurre( vec2 p, float t, float cuanto ) {
    vec4 s = vec4( 0.0 );
    for ( int l = 0; l < 2; l ++ ) {
      float an = l == 0 ? 0.052 : 0.031, id = floor( p.x / an ) + 60.0 + float( l ) * 91.0, h = hA( vec2( id, 3.7 ) );
      if ( h > 0.15 + 0.75 * cuanto ) continue;
      float vel = 0.10 + 0.30 * hA( vec2( id, 9.1 ) ), alto = 2.4, cab = alto - mod( t * vel + h * 31.0, alto + 0.6 );
      float cx = ( floor( p.x / an ) + 0.5 ) * an + ( ruA( vec2( id, p.y * 9.0 ) ) - 0.5 ) * an * 0.62, x = p.x - cx, dy = p.y - cab;
      float gota = smoothstep( 1.0, 0.55, length( vec2( x / 0.0036, ( dy - 0.003 ) / 0.0068 ) ) ), cola = smoothstep( 0.0021, 0.0008, abs( x ) ) * step( 0.0, dy ) * exp( - dy * 3.2 ) * ( 0.45 + 0.55 * ruA( vec2( id, p.y * 42.0 ) ) );
      s.xy += vec2( x / 0.003, dy / 0.006 ) * gota + vec2( x / 0.002, 0.0 ) * cola * 0.6; s.z = max( s.z, max( gota, cola * 0.75 ) ); s.w += ( 0.5 - ( dy - 0.003 ) / 0.013 ) * gota;
    }
    return s;
  }
  // Gotas quietas pegadas al cristal
  vec4 perlas( vec2 p, float cuanto, float celda ) {
    vec2 q = p / celda, id = floor( q ), a = hB( id + 5.0 ), d = fract( q ) - 0.5 - ( a - 0.5 ) * 0.5; float h = hA( id + 11.0 ), r = 0.10 + 0.26 * h * h; d.y *= 0.85;
    float hay = step( hA( id + 29.0 ), cuanto ), k = smoothstep( r, r * 0.72, length( d ) ) * hay;
    return vec4( d / r * k, k, ( 0.5 - d.y / r * 0.5 ) * k );
  }
`;
// Sin revelado (calidad baja) se mezcla ya codificado en la pantalla: ahí la película va como capa de color normal, no como luz sumada
const DIRECTO = /* glsl */`
  #ifdef TONE_MAPPING
    { float aD = clamp( diffuseColor.a + dot( outgoingLight, vec3( 0.2126, 0.7152, 0.0722 ) ) * 0.8, 0.0, 0.97 ); outgoingLight /= max( aD, 0.03 ); diffuseColor.a = aD; }
  #endif
  #include <opaque_fragment>`;
const CODIFICA = '#include <colorspace_fragment>\n#ifdef TONE_MAPPING\n  gl_FragColor.rgb *= gl_FragColor.a;\n#endif';
const VERT = s => s.replace('#include <common>', '#include <common>\nvarying float vMuro; varying vec3 vLoc; varying vec3 vEx; varying vec3 vEy; varying vec3 vEz;')
  .replace('#include <begin_vertex>', '#include <begin_vertex>\n  vMuro = 1.0 - step( 0.5, abs( normal.y ) ); vLoc = position; vEx = normalMatrix * vec3( 1.0, 0.0, 0.0 ); vEy = normalMatrix * vec3( 0.0, 1.0, 0.0 ); vEz = normalMatrix * vec3( 0.0, 0.0, 1.0 );');

/** Película de agua sobre azulejo, mármol, porcelana o cristal: oscurece, abrillanta y se mueve. `tipo`: cuarto (piso y muros) | vidrio | pila */
function pelicula(tipo, u) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.05, envMapIntensity: tipo === 'vidrio' ? 1.2 : 1.7, transparent: true, depthWrite: false, side: tipo === 'vidrio' ? THREE.DoubleSide : THREE.FrontSide, forceSinglePass: true,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
  m.name = 'agua_' + tipo;
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = VERT(sh.vertexShader);
    let cuerpo; const suelo = /* glsl */`
      vec2 pA = vec2( vLoc.x, - vLoc.z ), dA = pA - uDes; float rA = length( dA ), cA = length( pA - uCae ), nA = ruA( pA * ${tipo === 'pila' ? '40.0' : '9.0'} ) * 0.6 + ruA( pA * ${tipo === 'pila' ? '110.0' : '34.0'} + 7.0 ) * 0.4;
      agua = smoothstep( 0.0, 0.16, uMoj * 1.9 - ${tipo === 'pila' ? 'rA * 3.2 - nA * 0.5' : 'min( cA * 0.62, rA * 0.95 ) / uTam - nA * 0.62'} );
      const float E = ${tipo === 'pila' ? '0.0012' : '0.0035'}; float a0 = altA( pA ); gA = vec2( altA( pA + vec2( E, 0.0 ) ) - a0, altA( pA + vec2( 0.0, E ) ) - a0 ) / E;
      ${tipo === 'pila' ? `float salto = ( cA - 0.030 - 0.004 * nA ) / 0.0045; gA += ( pA - uCae ) / max( cA, 1e-4 ) * exp( - salto * salto ) * 0.9 * uFlujo; gA += anillos( pA, uT * 1.3, 0.035 ) * 0.35 * uFlujo * smoothstep( 0.03, 0.05, cA );
      float espuma = uFlujo * ( exp( - salto * salto ) * 0.35 + smoothstep( 0.010, 0.0, cA ) * 0.4 ); oscuro = 0.07;`
    : `gA += anillos( pA, uT, 0.085 ) * 1.15 * uFlujo * exp( - cA * cA * 9.0 ) + anillos( pA + 3.0, uT * 0.8, 0.16 ) * 0.5 * uFlujo * exp( - cA * cA * 2.2 );
      float espuma = uFlujo * exp( - cA * cA * 26.0 ) * smoothstep( 0.60, 0.92, ruA( pA * 80.0 + uT * vec2( 9.0, - 7.0 ) ) ) * 0.55; oscuro = 0.50;`}
      espuma += uCorre * smoothstep( 0.86, 1.0, sin( 2.0 * atan( dA.y, dA.x ) + 9.0 * log( rA + 0.012 ) + uT * 9.0 ) ) * exp( - pow( ( rA - ${tipo === 'pila' ? '0.032 ) / 0.018' : '0.095 ) / 0.045'}, 2.0 ) ) * 0.30 * ruA( pA * 60.0 + uT );
      nLoc = vec3( - gA.x, 1.0, gA.y ); blanco = espuma; borde = agua * ( 1.0 - agua ) * 4.0;`;
    const pared = /* glsl */`
      vec2 pA = vec2( vLoc.x + vLoc.z, vLoc.y ); float nA = ruA( pA * 6.0 ) * 0.55 + ruA( pA * vec2( 26.0, 9.0 ) ) * 0.45, cA = abs( length( vLoc.xz - vec2( uCae.x, - uCae.y ) ) - 0.42 );
      agua = smoothstep( 0.0, 0.14, uPared * 1.7 - max( 0.0, pA.y - 0.05 ) * 0.62 - cA * 0.55 - nA * 0.62 );
      vec4 eA = escurre( pA, uT, uPared ); gA = eA.xy * 0.42 + ( vec2( ruA( pA * vec2( 48.0, 10.0 ) + vec2( 0.0, uT * 2.4 ) ), ruA( pA * vec2( 48.0, 10.0 ) + vec2( 0.4, uT * 2.4 ) ) ) - 0.5 ) * 0.22 * uCorre * agua;
      agua = max( agua, eA.z * smoothstep( 0.02, 0.2, uPared ) * 0.8 ); oscuro = 0.26; blanco = eA.w * 0.05;`;
    if (tipo !== 'vidrio') cuerpo = tipo === 'pila' ? suelo : `if ( vMuro < 0.5 ) { ${suelo} } else { ${pared} }`;      // el piso y los muros van en la misma malla: una sola llamada
    else cuerpo = /* glsl */`
      vec2 pA = vec2( vLoc.x + vLoc.z, vLoc.y ); float nA = ruA( pA * 5.0 );
      float zona = smoothstep( 0.0, 0.5, uVidrio * 1.9 - pA.y * 0.48 - nA * 0.5 );
      vec4 eA = escurre( pA, uT, uVidrio ) * smoothstep( 0.05, 0.4, uVidrio ), b1 = perlas( pA, 0.55 * zona, 0.0135 ), b2 = perlas( pA + 1.7, 0.75 * zona, 0.0062 );
      agua = max( eA.z, max( b1.z, b2.z * 0.8 ) ); gA = ( eA.xy + b1.xy + b2.xy ) * 0.8; float lente = clamp( max( eA.w, max( b1.w, b2.w ) ), 0.0, 1.0 );
      float vaho = uVaho * ( 0.10 + 0.13 * nA ) * smoothstep( 0.1, 0.9, pA.y ) * ( 1.0 - 0.9 * eA.z ); oscuro = 0.30 * ( 1.0 - lente ); blanco = lente * lente * 0.42; vahoA = vaho;`;
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      varying float vMuro; varying vec3 vLoc; varying vec3 vEx; varying vec3 vEy; varying vec3 vEz;
      uniform float uT, uFlujo, uCorre, uMoj, uPared, uVidrio, uVaho, uTam; uniform vec2 uDes, uCae;
      ${RUIDO}
      float altA( vec2 p ) { vec2 d = p - uDes; float r = length( d ) + 1e-4; vec2 e = d / r;
        return uCorre * ( ${tipo === 'pila' ? '0.0009 * ruA( e * 7.0 + vec2( r * 70.0 + uT * 7.0 ) )' : '0.0032 * ruA( e * 9.0 + vec2( r * 15.0 + uT * 3.4 ) ) + 0.0012 * ruA( e * 21.0 + vec2( r * 34.0 + uT * 6.0 ) )'}
          + ${tipo === 'pila' ? '0.0011' : '0.0034'} * sin( 2.0 * atan( d.y, d.x ) + 9.0 * log( r + 0.012 ) + uT * 9.0 ) * exp( - r / ${tipo === 'pila' ? '0.022' : '0.085'} ) ); }`)
      .replace('#include <map_fragment>', `
      float agua = 0.0, oscuro = 0.3, blanco = 0.0, borde = 0.0, vahoA = 0.0; vec2 gA = vec2( 0.0 ); vec3 nLoc = vec3( 0.0, 0.0, 1.0 );
      ${cuerpo}
      if ( agua + vahoA < 0.004 ) discard;
      diffuseColor.rgb = vec3( 0.010 + blanco * agua + vahoA ); diffuseColor.a = clamp( agua * oscuro + ( blanco * agua + vahoA ) * 0.9, 0.0, 0.96 );`)
      .replace('#include <normal_fragment_maps>', `if ( ${tipo === 'pila' ? 'true' : tipo === 'vidrio' ? 'false' : 'vMuro < 0.5'} ) normal = normalize( mat3( vEx, vEy, vEz ) * normalize( nLoc ) );
        else { vec3 lado = normalize( cross( normalize( vEy ), normal ) ); normal = normalize( normal - lado * gA.x * faceDirection * 0.5 - normalize( vEy ) * gA.y * 0.5 ); }`)
      .replace('#include <opaque_fragment>', `{ // espejo rasante: el agua devuelve el cuarto (muros y plafón) más mientras más de lado se le mira, roto por las ondas
        float cosA = clamp( dot( normal, normalize( vViewPosition ) ), 0.0, 1.0 ), fA = 0.035 + 0.965 * pow( 1.0 - cosA, 4.0 );
        vec3 focoA = normalize( mat3( vEx, vEy, vEz ) * ( vec3( 0.12, 2.35, - 0.62 ) - vLoc ) ), medioA = normalize( focoA + normalize( vViewPosition ) );      // el foco del plafón, roto en destellos por las ondas
        outgoingLight += irradiance * RECIPROCAL_PI * agua * ( 2.6 * pow( clamp( dot( normal, medioA ), 0.0, 1.0 ), 620.0 ) + 0.35 * pow( clamp( dot( normal, medioA ), 0.0, 1.0 ), 40.0 ) ) * ${tipo === 'vidrio' ? '0.0' : tipo === 'pila' ? '1.0' : '( 1.0 - 0.5 * vMuro )'};
        outgoingLight += irradiance * RECIPROCAL_PI * fA * ${tipo === 'vidrio' ? '0.5' : '1.7'} * agua; }
      outgoingLight = mix( outgoingLight * agua, outgoingLight, vahoA / max( agua + vahoA, 1e-3 ) * 0.6 );${DIRECTO}`).replace('#include <colorspace_fragment>', CODIFICA);
  };
  m.customProgramCacheKey = () => 'pelicula_' + tipo;
  return m;
}

/** Agua en el aire, TODO en una sola llamada de dibujo: un hilo largo por cada salida de la placa (corre, se adelgaza y se rompe al caer), gotas
 *  gruesas entre los hilos, la salpicadura del piso y del cuerpo que se mete debajo, y el vapor. Cuántos se ven lo dice `uCaudal`. */
function aire(u, boquillas, porBoquilla, brincos, radio, nubes = 0, alto = 1.7, ancho = 0.8) {
  const r = azarDe(4177), b = [], a = [], tipo = [];
  for (const [x, y] of boquillas) {
    b.push(x, y); a.push(r(), r(), r(), r()); tipo.push(0);
    const f = r();
    for (let k = 0; k < porBoquilla; k++) { b.push(x, y); a.push((k + f + (r() - 0.5) * 0.5) / porBoquilla, r(), r(), r()); tipo.push(1); }
  }
  for (let k = 0; k < brincos; k++) { const t = r() * TAU, d = Math.sqrt(r()) * radio; b.push(Math.cos(t) * d, Math.sin(t) * d); a.push(r(), r(), r(), r()); tipo.push(2); }
  for (let k = 0; k < nubes; k++) { b.push(0, 0); a.push(k / nubes, r(), r(), r()); tipo.push(3); }
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0], 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1], 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  g.setAttribute('aBoq', new THREE.InstancedBufferAttribute(new Float32Array(b), 2));
  g.setAttribute('aAz', new THREE.InstancedBufferAttribute(new Float32Array(a), 4));
  g.setAttribute('aTipo', new THREE.InstancedBufferAttribute(new Float32Array(tipo), 1));
  g.instanceCount = tipo.length;
  const m = new THREE.MeshStandardMaterial({ color: 0xe2ebee, roughness: 0.06, envMapIntensity: 1.9, transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true });
  m.name = 'agua_aire';
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
      attribute vec2 aBoq; attribute vec4 aAz; attribute float aTipo; varying vec4 vGota; varying vec4 vHilo;
      uniform float uT, uFase, uCaudal, uAbre, uCierra, uTc, uV0, uAlto, uPixel, uVaho; uniform vec2 uCae, uTiro; uniform vec4 uCuerpo;
      vec3 sitio( float t, out vec3 vel ) {                                       // dónde va el agua t segundos después de salir de la placa
        vec2 abre = aBoq * 0.05 + ( aAz.yz - 0.5 ) * ( aTipo < 0.5 ? 0.02 : 0.10 ) + uTiro;
        vec3 p = vec3( aBoq + abre * t, 0.0 ).xzy; p.y = uAlto - uV0 * t - 4.905 * t * t; vel = vec3( abre.x, - uV0 - 9.81 * t, abre.y ); p.xz += vec2( uCae.x, - uCae.y ); return p;
      }`).replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3( 0.0, 0.0, 1.0 );').replace('#include <begin_vertex>', `
      vec3 velA = vec3( 0.0, -1.0, 0.0 ), pG = vec3( 0.0 ), vista, ladoO; vec4 ojo; float hay = 0.0, grueso = 0.002, fina = 1.0; vHilo = vec4( 0.0 );
      // ¿hay alguien debajo? uCuerpo = centro (x, z), altura de los hombros y radio (0 = nadie): lo que le cae encima no llega al piso
      vec2 bocaA = aBoq + vec2( uCae.x, - uCae.y ); float tapa = uCuerpo.w > 0.0 ? 1.0 - step( uCuerpo.w, length( bocaA - uCuerpo.xy ) ) : 0.0, caeH = uAlto - mix( 0.0, uCuerpo.z, tapa ), tFin = tapa > 0.5 ? ( - uV0 + sqrt( uV0 * uV0 + 19.62 * max( caeH, 0.0 ) ) ) / 9.81 : uTc;
      if ( aTipo < 2.5 ) {
        if ( aTipo < 0.5 ) { pG = sitio( position.y * tFin, velA ); hay = step( aAz.w * 0.93, 0.30 + uCaudal ); grueso = 0.0014 + 0.0026 * uCaudal * ( 0.7 + 0.6 * aAz.z ); vHilo = vec4( position.y * caeH, aAz.x * 91.0, uV0, 1.0 ); }
        else if ( aTipo < 1.5 ) {
          float c = uFase + aAz.x, tG = fract( c ) * uTc, sale = tG; tG = min( tG + position.y * ( 0.012 + 0.014 * aAz.z ), tFin ); pG = sitio( tG, velA );
          hay = step( aAz.w, 0.08 + 0.92 * uCaudal ) * step( sale, uAbre ) * step( uCierra, sale ) * step( sale, tFin ); grueso = 0.0017 + 0.0016 * aAz.w;
          if ( uCierra > uTc ) hay = step( fract( sin( floor( c ) * 12.9898 + aAz.y * 78.233 ) * 43758.5453 ), 0.010 * exp( - uCierra * 0.22 ) );      // ya cerrada, todavía gotea un rato
        } else {
          float an = aAz.y * 6.2832, fuerte = aAz.z * aAz.z, vs = 0.45 + 1.15 * fuerte, vl = 0.14 + 0.62 * aAz.w * aAz.y, encima = uCuerpo.w > 0.0 ? step( aAz.x, 0.45 ) : 0.0, dura = 2.0 * vs / 9.81 * ( 1.0 + encima ), tG = fract( uT / dura + aAz.x ) * dura, t1 = tG + position.y * 0.012;
          vec3 p0 = mix( vec3( aBoq.x + uCae.x + uTiro.x * uTc, 0.004, aBoq.y - uCae.y ), vec3( uCuerpo.x + cos( an ) * uCuerpo.w * 0.72, uCuerpo.z - 0.22 * aAz.w, uCuerpo.y + sin( an ) * uCuerpo.w * 0.72 ), encima );
          velA = vec3( cos( an ) * vl, vs - 9.81 * t1, sin( an ) * vl ); pG = p0 + vec3( velA.x * t1, vs * t1 - 4.905 * t1 * t1, velA.z * t1 );
          hay = step( aAz.w, uCaudal * ( 0.55 + 0.6 * uCaudal ) ) * step( uTc + tG, uAbre ) * step( uCierra, uTc + tG ); grueso = 0.0013 + 0.0016 * aAz.w;
        }
        ojo = modelViewMatrix * vec4( pG, 1.0 ); vec3 dirO = normalize( ( modelViewMatrix * vec4( velA, 0.0 ) ).xyz + 1e-5 ); vista = normalize( - ojo.xyz ); ladoO = normalize( cross( dirO, vista ) + 1e-5 );
        float minimo = max( - ojo.z, 0.05 ) * uPixel, w = max( grueso, minimo ); fina = min( 1.0, grueso / minimo );
        vGota = vec4( position.x * 2.0, position.y, fina * hay, aTipo ); ojo.xyz += ladoO * position.x * w * hay; vNormal = normalize( vista + ladoO * position.x * 1.7 );
      } else {                                                                    // vapor: nubes que suben, se abren y se deshacen
        float vV = fract( uT * ( 0.07 + 0.05 * aAz.y ) + aAz.x ), anV = aAz.z * 6.2832 + uT * 0.12; pG = vec3( uCae.x + cos( anV ) * ${(ancho * 0.5).toFixed(3)} * aAz.w, ${(alto * 0.10).toFixed(3)} + vV * ${alto.toFixed(3)}, - uCae.y + sin( anV ) * ${(ancho * 0.5).toFixed(3)} * aAz.w );
        ojo = modelViewMatrix * vec4( pG, 1.0 ); vista = normalize( - ojo.xyz ); vGota = vec4( position.x * 2.0, position.y * 2.0 - 1.0, uVaho * sin( vV * 3.1416 ) * smoothstep( 0.35, 0.9, - ojo.z ), aTipo );
        ojo.xy += vec2( position.x, position.y - 0.5 ) * ${ancho.toFixed(3)} * ( 0.7 + 0.9 * vV ) * step( 0.004, uVaho ); vNormal = normalize( mat3( viewMatrix ) * vec3( 0.0, 1.0, 0.0 ) );
      }
      vec3 transformed = pG;`).replace('#include <project_vertex>', 'vec4 mvPosition = ojo; gl_Position = projectionMatrix * mvPosition;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vGota; varying vec4 vHilo; uniform float uT, uAbre, uCierra, uOpaca, uCaudal;\n' + RUIDO).replace('#include <map_fragment>', `
      if ( vGota.w > 2.5 ) { float rN = length( vGota.xy ); diffuseColor.rgb = vec3( 1.0 ); diffuseColor.a = vGota.z * ${alto > 1 ? '0.68' : '0.26'} * smoothstep( 1.0, 0.0, rN ) * ( 0.25 + 0.95 * ruA( vGota.xy * 2.6 + vec2( uT * 0.12, - uT * 0.25 ) ) ); }
      else {
        float orA = 1.0 - vGota.x * vGota.x, puA = smoothstep( 0.0, 0.18, vGota.y ) * smoothstep( 1.0, 0.75, vGota.y ), onda = vViewPosition.y * 160.0;
        if ( vHilo.w > 0.5 ) {                                                    // el hilo: su dibujo es de cuándo salió cada pedacito de agua, así que corre solo y se estira al caer
          float tC = ( - vHilo.z + sqrt( vHilo.z * vHilo.z + 19.62 * vHilo.x ) ) / 9.81, sal = uT - tC; if ( tC > uAbre || tC < uCierra ) discard;
          float nH = ruA( vec2( sal * 46.0, vHilo.y ) ) * 0.65 + ruA( vec2( sal * 118.0, vHilo.y + 7.0 ) ) * 0.35; onda = sal * 210.0 + vHilo.y;
          puA = mix( 1.0, smoothstep( 0.30, 0.52, nH ), smoothstep( 0.03, 0.30, tC ) * ( 1.0 - 0.35 * uCaudal ) ); orA *= 0.62 + 0.38 * nH;
        } else puA = mix( puA, 1.0, 0.35 );
        diffuseColor.rgb *= mix( 0.34, 1.30, smoothstep( - 0.7, 0.5, vGota.x + 0.45 * sin( vGota.y * 9.0 + onda ) ) );      // cada gota es una lente: un lado oscuro y otro encendido
        diffuseColor.a = vGota.z * orA * puA * uOpaca;
      }
      if ( diffuseColor.a < 0.004 ) discard;`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vGota.w > 2.5 ? 1.0 : roughness;');
  };
  m.customProgramCacheKey = () => `agua_aire${alto}_${ancho}`;
  const malla = new THREE.Mesh(g, m); malla.frustumCulled = false; malla.receiveShadow = true; malla.renderOrder = 6;
  return malla;
}

/** Chorro macizo (lavabo y tina): se adelgaza al acelerar, tiembla y brilla como vidrio. Va de la boca (y = 0) a −largo. */
function chorro(u, r0, lados = 12, tramos = 22) {
  const g = new THREE.CylinderGeometry(1, 1, 1, lados, tramos, true); g.translate(0, -0.5, 0);
  const m = new THREE.MeshStandardMaterial({ color: 0xe6f2f5, roughness: 0.03, metalness: 0, envMapIntensity: 2.0, transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true });
  m.name = 'agua_chorro';
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
      uniform float uT, uAbre, uCierra, uV0, uLargo, uCaudal; uniform vec2 uTiro; varying vec2 vCh;`).replace('#include <begin_vertex>', `
      float hC = - position.y * uLargo, tC = ( - uV0 + sqrt( uV0 * uV0 + 19.62 * hC ) ) / 9.81, rC = ${r0.toFixed(5)} * pow( uV0 * uV0 / ( uV0 * uV0 + 19.62 * hC ), 0.25 ) * ( 0.42 + 0.78 * uCaudal );
      float anC = atan( position.z, position.x ), pie = smoothstep( uLargo - 0.012, uLargo, hC );
      rC *= 1.0 + 0.07 * sin( hC * 190.0 - uT * 46.0 + 2.0 * anC ) * smoothstep( 0.02, 0.12, hC ) + 0.05 * sin( 3.0 * anC + hC * 60.0 - uT * 20.0 ) + pie * 0.9;
      vec3 transformed = vec3( cos( anC ) * rC, - hC, sin( anC ) * rC ); transformed.xz += uTiro * tC + vec2( sin( uT * 5.0 + hC * 9.0 ), cos( uT * 4.3 + hC * 8.0 ) ) * 0.0012 * hC / max( uLargo, 0.01 );
      vCh = vec2( hC, step( tC, uAbre ) * step( uCierra, tC ) );`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vCh; uniform float uT;\n' + RUIDO).replace('#include <map_fragment>', 'if ( vCh.y < 0.5 ) discard;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize( normal + vec3( ruA( vec2( vViewPosition.x * 900.0, vCh.x * 130.0 - uT * 38.0 ) ) - 0.5, ( ruA( vec2( vViewPosition.x * 400.0 + 9.0, vCh.x * 90.0 - uT * 30.0 ) ) - 0.5 ) * 0.8, 0.0 ) * 0.7 );')
      .replace('#include <opaque_fragment>', 'float caC = pow( 1.0 - clamp( abs( dot( normal, normalize( vViewPosition ) ) ), 0.0, 1.0 ), 1.6 ); diffuseColor.a = mix( 0.13, 0.62, caC ); outgoingLight *= mix( 1.0, 0.62, caC );\n#include <opaque_fragment>');
  };
  m.customProgramCacheKey = () => 'agua_chorro' + r0;
  const malla = new THREE.Mesh(g, m); malla.frustumCulled = false; malla.receiveShadow = true; malla.renderOrder = 3;
  return malla;
}

/** Vapor: unas cuantas nubes que suben, se abren y se deshacen. */
function vapor(u, n, alto, ancho) {
  const r = azarDe(911), a = [];
  for (let i = 0; i < n; i++) a.push(i / n, r(), r(), r());
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-0.5, -0.5, 0, 0.5, -0.5, 0, 0.5, 0.5, 0, -0.5, 0.5, 0], 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
  g.setAttribute('aAz', new THREE.InstancedBufferAttribute(new Float32Array(a), 4)); g.instanceCount = n;
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, envMapIntensity: 0.6, transparent: true, depthWrite: false }); m.name = 'agua_vapor';
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aAz; uniform float uT; uniform vec2 uCae; varying vec3 vNu;').replace('#include <begin_vertex>', `
      float vV = fract( uT * ( 0.07 + 0.04 * aAz.y ) + aAz.x ), anV = aAz.z * 6.2832 + uT * 0.12; vec3 transformed = vec3( uCae.x + cos( anV ) * ${(ancho * 0.5).toFixed(3)} * aAz.w, ${(alto * 0.12).toFixed(3)} + vV * ${alto.toFixed(3)}, - uCae.y + sin( anV ) * ${(ancho * 0.5).toFixed(3)} * aAz.w );
      vNu = vec3( position.xy * 2.0, sin( vV * 3.1416 ) ); vec2 esqV = position.xy * ${ancho.toFixed(3)} * ( 0.7 + 0.8 * vV );`).replace('#include <project_vertex>', 'vec4 mvPosition = modelViewMatrix * vec4( transformed, 1.0 ); mvPosition.xy += esqV; gl_Position = projectionMatrix * mvPosition;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vNu; uniform float uT, uVaho;\n' + RUIDO).replace('#include <map_fragment>', `
      float rN = length( vNu.xy ); diffuseColor.a = uVaho * 0.20 * vNu.z * smoothstep( 1.0, 0.1, rN ) * ( 0.25 + 0.95 * ruA( vNu.xy * 2.6 + vec2( uT * 0.12, - uT * 0.25 ) ) ); if ( diffuseColor.a < 0.002 ) discard;`);
  };
  m.customProgramCacheKey = () => `agua_vapor${alto}_${ancho}`;
  const malla = new THREE.Mesh(g, m); malla.frustumCulled = false; malla.receiveShadow = true; malla.renderOrder = 6;
  return malla;
}

/** Espejo de agua de la tina: olitas desde donde cae el chorro, remolino al vaciarse y fondo que tiembla. */
function espejoTina(u, sectores, anillos) {
  const pos = [0, 0, 0], idx = [];
  for (let j = 1; j <= anillos; j++) for (let i = 0; i < sectores; i++) { const a = i / sectores * TAU, r = j / anillos; pos.push(Math.cos(a) * r, 0, Math.sin(a) * r); }
  for (let i = 0; i < sectores; i++) { const s = (i + 1) % sectores; idx.push(0, 1 + s, 1 + i); for (let j = 0; j < anillos - 1; j++) { const a = 1 + j * sectores + i, b = 1 + j * sectores + s, c = a + sectores, d = b + sectores; idx.push(a, b, d, a, d, c); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.03, envMapIntensity: 1.8, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor }); m.name = 'agua_espejo';
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vA; varying vec3 vEx; varying vec3 vEy; varying vec3 vEz; uniform vec2 uSemi, uDes; uniform float uVacia, uNivel;').replace('#include <begin_vertex>', `
      vec3 transformed = position; vA = position.xz * uSemi; float rV = length( vA - vec2( uDes.x, - uDes.y ) );
      transformed.y -= uVacia * min( uNivel * 0.55, 0.085 ) * 0.0009 / ( rV * rV + 0.0011 );
      vEx = normalize( ( viewMatrix * vec4( normalize( modelMatrix[ 0 ].xyz ), 0.0 ) ).xyz ); vEy = normalize( ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz ); vEz = normalize( ( viewMatrix * vec4( normalize( modelMatrix[ 2 ].xyz ), 0.0 ) ).xyz );`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      varying vec2 vA; varying vec3 vEx; varying vec3 vEy; varying vec3 vEz; uniform float uT, uFlujo, uVacia, uNivel, uCalma; uniform vec2 uCae, uDes, uSemi;
      ${RUIDO}
      float olaT( vec2 p ) { float c = length( p - vec2( uCae.x, - uCae.y ) ), d = length( p - vec2( uDes.x, - uDes.y ) );
        return uCalma * ( 0.0024 * sin( c * 62.0 - uT * 13.0 ) * exp( - c * 2.6 ) + 0.0022 * ruA( p * 13.0 + uT * vec2( 0.8, - 0.6 ) ) + 0.0012 * ruA( p * 31.0 - uT * vec2( 1.3, 0.9 ) ) ) + 0.0011 * ruA( p * 6.0 + uT * vec2( 0.16, 0.11 ) )
          + uVacia * 0.0045 * sin( 2.0 * atan( p.y + uDes.y, p.x - uDes.x ) + 8.0 * log( d + 0.012 ) + uT * 7.0 ) * exp( - d / 0.13 ); }`)
      .replace('#include <map_fragment>', `
      const float ET = 0.004; float oT = olaT( vA ); vec2 gT = vec2( olaT( vA + vec2( ET, 0.0 ) ) - oT, olaT( vA + vec2( 0.0, ET ) ) - oT ) / ET;
      float cT = length( vA - vec2( uCae.x, - uCae.y ) ), dT = length( vA - vec2( uDes.x, - uDes.y ) ), orT = 1.0 - length( vA / uSemi );
      float espT = uFlujo * smoothstep( 0.13, 0.02, cT + 0.05 * ruA( vA * 40.0 + uT * 2.0 ) ) * smoothstep( 0.35, 0.75, ruA( vA * 95.0 + vec2( uT * 5.0, - uT * 4.0 ) ) ) * 0.75;
      vec2 kT = vA * 9.0 + gT * 5.0; float cauT = pow( 1.0 - abs( 2.0 * ruA( kT + uT * 0.33 ) - 1.0 ), 3.5 ) * 0.6 + pow( 1.0 - abs( 2.0 * ruA( kT * 1.7 - uT * 0.27 + 4.0 ) - 1.0 ), 4.0 ) * 0.6;
      float honT = uNivel * smoothstep( 0.0, 0.42, orT ), tapaT = 1.0 - exp( - honT * 1.5 );
      diffuseColor.rgb = vec3( 0.30, 0.66, 0.68 ) * tapaT * 0.72 + vec3( 0.07, 0.09, 0.085 ) * min( cauT, 1.0 ) * ( 0.45 + 0.55 * uCalma ) * smoothstep( 0.02, 0.2, uNivel ) + espT; diffuseColor.a = clamp( tapaT * 0.86 + espT, 0.0, 0.95 );`)
      .replace('#include <normal_fragment_maps>', 'normal = normalize( mat3( vEx, vEy, vEz ) * normalize( vec3( - gT.x, 1.0, - gT.y ) ) );')
      .replace('#include <opaque_fragment>', DIRECTO).replace('#include <colorspace_fragment>', CODIFICA);
  };
  m.customProgramCacheKey = () => 'agua_espejo';
  const malla = new THREE.Mesh(g, m); malla.renderOrder = 2; malla.frustumCulled = false;
  return malla;
}

// ── Mallas sueltas ───────────────────────────────────────────────────────────────────────────────────────────
/** Caras de 4 puntos [x derecha, y frente, z arriba] → geometría de three en el marco del mueble. */
function caras(lista) {
  const p = [], n = [], i = [], a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  lista.forEach((q, k) => {
    const v = q.map(([x, y, z]) => new THREE.Vector3(x, z, -y)); a.subVectors(v[1], v[0]); b.subVectors(v[3], v[0]); c.crossVectors(a, b).normalize();
    for (const w of v) { p.push(w.x, w.y, w.z); n.push(c.x, c.y, c.z); }
    i.push(4 * k, 4 * k + 1, 4 * k + 2, 4 * k, 4 * k + 2, 4 * k + 3);
  });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(p.length / 3 * 2), 2)); g.setIndex(i);
  return g;
}
const volteada = q => [q[0], q[3], q[2], q[1]];

const AZUL = 0x3f9bff, AMBAR = 0xff9a35, ROJO = 0xff5a36, BLANCO = 0xfff2dc, BRONCE = 0xb08a5a, PLACA = 0x2a2724, BOTON = 0xf1ece1, APAGADO = 0x46413b;
const NOMBRE = { regadera: 'r', lavabo: 'l', tarja: 'k', tina: 't' };

export async function monta(mundo) {
  // boquillas por lado de la placa · gotas por boquilla · salpicaduras · nubes de vapor; y cuántas regaderas se dibujan a la vez
  const nivel = mundo.calidad.nombre, Q = { alta: [15, 4, 360, 12], media: [12, 3, 220, 9], baja: [9, 3, 80, 5] }[nivel] ?? [12, 3, 220, 9], TOPE = { alta: 3, media: 2, baja: 1 }[nivel] ?? 2;
  const VISTA = 15, SUELTA = 30, TINA_LLENA = 38, TINA_VACIA = 45;              // metros a los que se deja de dibujar y se suelta de la memoria · segundos en llenarse y vaciarse
  const comun = { uT: { value: 0 }, uPixel: { value: 0.003 } }, B = mundo.capas.botones;
  const V = (x = 0, y = 0) => ({ value: new THREE.Vector2(x, y) }), F = (x = 0) => ({ value: x }), EJE = new THREE.Vector3(0, 1, 0);
  const cuerpo = new THREE.Vector4();                              // quien se mete bajo el agua: por ahora, el visitante

  class Mueble {
    constructor(a, clase) {
      this.a = a; this.clase = clase; this.id = idDe(NOMBRE[clase], a); this.giro = -THREE.MathUtils.degToRad(a.rumbo); this.lado = a.lado || 1;
      this.p = 0; this.temp = 3; this.c = 0; this.f = 0; this.vacia = false; this.nivel = 0; this.cree = this.corria = false;                         // lo que dicen los botones
      this.flujo = this.corre = this.moj = this.pared = this.vidrio = this.vaho = this.calma = this.caudal = this.fase = this.abre = this.cierra = 0; this.v0 = SALE[1]; this.calor = VAPOR[3];      // lo que se va viendo
      this.grupo = null; this.lista = false; this.son = null; this.sonTipo = null;
      const L = this.punto = (x, y, z) => new THREE.Vector3(x, z, -y).applyAxisAngle(EJE, this.giro).add(a.pos), s = this.lado;
      if (clase === 'regadera') { this.py = a.py ?? 0.42; this.pos = L(0, 0.1, a.pz ?? 1.15); this.centro = L(0, a.f * 0.45, 1); }
      else if (clase === 'tina') { this.pos = L((a.px ?? a.cx + 0.19) * s, 0, 0.84); this.centro = L(0, 0, 0.4); }
      else { this.pos = L(0, a.py ?? -0.16, 0.05); this.centro = L(0, a.by, 0.1); }
      this.tableros = this.botones();
    }
    get abierto() { return this.clase === 'regadera' ? this.p > 0 : this.c + this.f > 0; }
    get valor() { return this.clase === 'regadera' ? this.p * 7 + this.temp : this.c * 4 + this.f + (this.clase === 'tina' ? (this.vacia ? 16 : 0) + Math.round(this.nivel * 7) * 32 : 0); }

    // ── Lo que se pica ──
    botones() {
      if (!B) return []; const a = this.a, L = this.punto, s = this.lado;
      if (this.clase === 'regadera') { const x = a.px ?? 0.41, y = a.pm ?? (a.afuera ? 0.03 : 0.0125), z = a.pz ?? 1.15; return [1, -1].map(k => { const t = B.pon({ pos: L(k * x, y, z), giro: this.giro, arma: t => this.placaLluvia(t, k) }); t.lado = k; return t; }); }
      const t = this.clase === 'tina' ? B.pon({ pos: this.pos, giro: this.giro - s * Math.PI / 2, arma: t => this.palancas(t, 0.10, 0.0, true) })
        : B.pon({ pos: L(0, a.py ?? -0.16, 0), giro: this.giro, arma: t => this.palancas(t, this.clase === 'tarja' ? a.px ?? 0.115 : 0.10, this.clase === 'tarja' ? 0.035 : 0.125, false) });
      t.todos = true; return [t];
    }
    /** Regadera: una placa con dos botones grandes y tres luces en medio. k = 1 presión (izquierda de quien mira el muro), −1 temperatura. */
    placaLluvia(t, k) {
      t.piezas.push({ x: 0, y: 0.006, z: 0, w: 0.122, h: 0.300, d: 0.012, color: PLACA, metal: 0.55, rug: 0.38 }, { x: 0, y: 0.018, z: 0.086, w: 0.100, h: 0.106, d: 0.016, color: BOTON, rug: 0.32, icono: k > 0 ? 0 : 2 }, { x: 0, y: 0.018, z: -0.086, w: 0.100, h: 0.106, d: 0.016, color: BOTON, rug: 0.32, icono: k > 0 ? 1 : 3 });
      for (const i of [1, 0, -1]) t.piezas.push({ x: i * 0.031, y: 0.0135, z: 0, w: 0.022, h: 0.012, d: 0.005, color: APAGADO, rug: 0.4 });
      for (const [i, m] of [[1, 1], [2, -1]]) t.teclas.push({ x: 0, y: 0.028, z: m * 0.086, r: 0.062, pieza: i, luz: 0.18, texto: () => this.dice(k > 0 ? 'p' : 't', m), accion: () => this.pica(k > 0 ? 'p' : 't', m) });
      this.luces(t);
    }
    /** Dos palanquitas que suben y bajan, con sus tres luces atrás; en la tina, además, el tapón. */
    palancas(t, x, alto, tina) {
      for (const k of [1, -1]) t.piezas.push({ x: k * x, y: 0, z: alto / 2 + 0.012, w: 0.030, h: alto + 0.024, d: 0.030, color: BRONCE, metal: 0.9, rug: 0.3 }, { x: k * x, y: 0.012, z: alto + 0.030, w: 0.034, h: 0.013, d: 0.092, color: BRONCE, metal: 0.9, rug: 0.24, largo: true },
        { x: k * x, y: -0.013, z: alto + 0.046, w: 0.042, h: 0.056, d: 0.008, color: PLACA, metal: 0.5, rug: 0.4 }, ...[0, 1, 2].map(i => ({ x: k * x, y: -0.0075, z: alto + 0.030 + i * 0.016, w: 0.024, h: 0.007, d: 0.004, color: APAGADO, rug: 0.4 })));
      for (const [k, q, i] of [[1, 'c', 1], [-1, 'f', 7]]) for (const m of [1, -1]) t.teclas.push({ x: k * x, y: 0.085, z: alto + 0.030 + m * 0.045, r: 0.05, pieza: i, luz: 0.10, texto: () => this.dice(q, m), accion: () => this.pica(q, m) });
      if (tina) { t.piezas.push({ x: 0, y: 0.036, z: 0.008, w: 0.044, h: 0.016, d: 0.030, color: BRONCE, metal: 0.9, rug: 0.24, icono: -1 }); t.teclas.push({ x: 0, y: 0.05, z: 0.02, r: 0.03, pieza: 12, luz: 0.2, texto: () => this.vacia ? 'Poner el tapón' : 'Vaciar la tina', accion: () => { this.vacia = !this.vacia; this.guarda(); mundo.capas.sonido?.toca?.('clic', this.pos, { vol: 0.5, tono: 0.7 }); } }); }
      this.luces(t);
    }
    luces(t) {
      if (!t.piezas?.length) return; const P = t.piezas, led = (p, color, si) => { p.color = si ? color : APAGADO; p.brillo = si ? 2.0 : 0.02; };
      if (this.clase === 'regadera') {
        if (t.lado > 0) for (let i = 0; i < 3; i++) led(P[3 + i], BLANCO, this.p > i);
        else { const d = this.temp - 3; for (let i = 0; i < 3; i++) led(P[3 + i], d ? (d > 0 ? AMBAR : AZUL) : BLANCO, d ? Math.abs(d) > i : i === 1); }
      } else for (const [q, j, color] of [[this.c, 0, ROJO], [this.f, 6, AZUL]]) { P[1 + j].rx = -0.36 + q * 0.27; for (let i = 0; i < 3; i++) led(P[3 + j + i], color, q > i); }
      t.cambia();
    }
    dice(que, m) {
      if (que === 'p') return m > 0 ? ['Abrir el agua', 'Más presión', 'Más presión', 'Presión al máximo'][this.p] : ['Agua cerrada', 'Cerrar el agua', 'Menos presión', 'Menos presión'][this.p];
      if (que === 't') return m > 0 ? (this.temp === 6 ? 'Calor al máximo' : this.temp < 3 ? 'Menos fría' : 'Más caliente') : this.temp === 0 ? 'Frío al máximo' : this.temp > 3 ? 'Menos caliente' : 'Más fría';
      const n = this[que], agua = que === 'c' ? 'caliente' : 'fría';
      return m > 0 ? (n === 0 ? `Abrir agua ${agua}` : n === 3 ? 'Llave al máximo' : `Más agua ${agua}`) : n === 0 ? `Agua ${agua} cerrada` : n === 1 ? `Cerrar agua ${agua}` : `Menos agua ${agua}`;
    }
    /** Un toque = un escalón. que: 'p' presión · 't' temperatura · 'c' caliente · 'f' fría */
    pica(que, m) {
      const [k, tope] = { p: ['p', 3], t: ['temp', 6], c: ['c', 3], f: ['f', 3] }[que], v = lim(this[k] + m, 0, tope), sube = v / tope;
      mundo.capas.sonido?.toca?.('clic', this.pos, { vol: v === this[k] ? 0.22 : 0.5, tono: 0.85 + 0.35 * sube }); if (v === this[k]) return;
      this[k] = v; this.guarda();
    }
    guarda(quien = 'yo') { estados.pon(this.id, this.valor, quien, { p: [+this.pos.x.toFixed(1), +this.pos.y.toFixed(1), +this.pos.z.toFixed(1)] }); }

    // ── Lo que quedó guardado ──
    /** Toma su estado de nucleo/estados.js. `ya` = así estaba cuando llegaste: aparece corriendo, no se abre frente a ti. */
    lee(ya = false) {
      const f = estados.ficha(this.id), v = f?.v, antes = this.corria;      // al picar, los números ya cambiaron: se compara con cómo venía el agua
      if (this.clase === 'regadera') { this.p = v == null ? 0 : Math.floor(v / 7); this.temp = v == null ? 3 : v % 7; }
      else {
        const q = v == null ? 0 : v & 15; this.c = q >> 2; this.f = q & 3;
        if (this.clase === 'tina') {
          this.vacia = v != null && !!(v & 16); const n = v == null ? 0 : (v >> 5) / 7;
          if (ya) { const s = f ? (Date.now() - f.t) / 1000 : 0; this.nivel = this.vacia && !this.abierto ? Math.max(0, n - s / TINA_VACIA) : this.abierto && !this.vacia ? Math.min(1, n + s / TINA_LLENA * CAUDAL[Math.ceil((this.c + this.f) / 2)]) : n; }
        }
      }
      this.corria = this.abierto; if (this.corria && !antes) { this.abre = 0; this.cierra = 0; } else if (!this.corria && antes) this.cierra = 1e-4;
      if (ya) {
        const si = this.abierto; this.abre = si ? 99 : 0; this.cierra = 0; this.flujo = si ? 1 : 0; this.corre = this.moj = this.pared = this.vidrio = si ? 1 : 0; this.caudal = this.meta(); this.calor = this.templa(); this.vaho = si ? this.calor : 0; if (this.clase === 'regadera') this.v0 = SALE[this.p || 1];
      }
      for (const t of this.tableros) this.luces(t);
      if (this.abierto) this.arma(); this.suena();
    }
    meta() { return this.clase === 'regadera' ? CAUDAL[this.p] : Math.min(1, (this.c + this.f) / 6 * 0.9 + (this.c + this.f ? 0.1 : 0)); }
    templa() { if (this.clase === 'regadera') return VAPOR[this.temp]; const q = this.c + this.f; return q ? lim((this.c / q - 0.45) * 1.6) * (0.5 + this.c / 6) : 0; }
    /** Sonido en su lugar y con la fuerza de su nivel: el agua suena donde cae y el desagüe donde se va. */
    suena() {
      const s = mundo.capas.sonido, quiere = !this.cree ? null : this.abierto ? { regadera: 'regadera', lavabo: 'llave', tarja: 'llave', tina: 'llenado' }[this.clase] : (this.vacia && this.nivel > 0) || (this.clase !== 'tina' && this.corre > 0.25) ? 'desague' : null;
      if (this.sonTipo === quiere) return; if (quiere && !s?.agrega) return;
      this.son?.quita(); this.son = null; this.sonTipo = quiere;
      if (quiere) { const agua = quiere !== 'desague'; this.son = s.agrega({ pos: this.centro, tipo: quiere, radio: this.clase === 'regadera' ? 16 : 9, vol: { regadera: 1, llave: 0.7, llenado: 0.8, desague: 0.5 }[quiere], activa: () => agua ? (this.clase === 'regadera' ? SUENA[this.p] : 0.35 + 0.65 * this.caudal) : 1 }); }
    }

    // ── Lo que se ve ──
    arma() {
      if (this.grupo || !this.cree) return;
      const a = this.a, s = this.lado, g = this.grupo = new THREE.Group(); g.position.copy(a.pos); g.rotation.y = this.giro; g.name = 'agua_' + this.clase; this.lista = false;
      const u = this.u = { ...comun, uFase: F(), uCaudal: F(), uFlujo: F(), uCorre: F(), uMoj: F(), uPared: F(), uVidrio: F(), uVaho: F(), uAbre: F(), uCierra: F(), uTam: F(1), uDes: V(), uCae: V(), uTiro: V(), uTc: F(0.5), uV0: F(1), uAlto: F(1), uOpaca: F(0.9), uLargo: F(0.2), uNivel: F(), uVacia: F(), uCalma: F(), uSemi: V(1, 1), uCuerpo: { value: new THREE.Vector4() } };
      const pon = (geo, mat, orden = 1) => { const m = new THREE.Mesh(geo, mat); m.renderOrder = orden; m.receiveShadow = true; g.add(m); return m; };
      if (this.clase === 'regadera') {
        const { h, f, yd, zb, zd } = a, q = 0.078, e = 0.0011, alto = a.bz ?? a.alto - 0.139, R = (a.pa ?? 0.2) - 0.022;
        u.uDes.value.set(0, yd); u.uTam.value = Math.hypot(h, f * 0.5);
        const A = [[-h, 0], [h, 0], [h, f - 0.045], [-h, f - 0.045]], C = [[-q, yd - q], [q, yd - q], [q, yd + q], [-q, yd + q]], suelo = [];
        if (a.afuera) suelo.push([[-h + 0.04, 0.09, zb + e], [h - 0.04, 0.09, zb + e], [h - 0.04, f - 0.08, zb + e], [-h + 0.04, f - 0.08, zb + e]]);
        else {
          for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; suelo.push([[...A[i], zb + e], [...A[j], zb + e], [...C[j], zd + e], [...C[i], zd + e]]); } suelo.push(C.map(b => [...b, zd + e]));
          const y1 = 2.25; suelo.push(volteada([[-h, 0.0158, zb], [h, 0.0158, zb], [h, 0.0158, y1], [-h, 0.0158, y1]]));
          if (a.muro) { const x = -h + 0.0158; suelo.push(s > 0 ? [[x, 0, zb], [x, f, zb], [x, f, y1], [x, 0, y1]] : [[-x, f, zb], [-x, 0, zb], [-x, 0, y1], [-x, f, y1]]); }
          const v = [[[-h * s, f - 0.003, 0.068], [h * 0.1 * s, f - 0.003, 0.068], [h * 0.1 * s, f - 0.003, a.alto], [-h * s, f - 0.003, a.alto]], [[(h - 0.003) * s, 0, 0.068], [(h - 0.003) * s, f * 0.62, 0.068], [(h - 0.003) * s, f * 0.62, a.alto], [(h - 0.003) * s, 0, a.alto]]];
          if (!a.muro) v.push([[-(h - 0.003) * s, 0, 0.068], [-(h - 0.003) * s, f, 0.068], [-(h - 0.003) * s, f, a.alto], [-(h - 0.003) * s, 0, a.alto]]);
          pon(caras(v), pelicula('vidrio', u), 5);
        }
        pon(caras(suelo), pelicula('cuarto', u), 1);
        const boq = [], n = Q[0]; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) boq.push([((i + 0.5) / n * 2 - 1) * R, ((j + 0.5) / n * 2 - 1) * R]);
        this.cae = alto - zb; u.uAlto.value = alto; u.uTiro.value.set(0, 0); u.uCae.value.set(0, this.py);
        g.add(this.aire = aire(u, boq, Q[1], Q[2], R * 1.35, Q[3]));
      } else if (this.clase === 'tina') {
        const k = a.largo / a.ancho; this.k = k; u.uDes.value.set(0, a.yd); u.uV0.value = 0.9; u.uOpaca.value = 0.6; u.uTiro.value.set(-0.10 * s, 0);
        g.add(this.espejo = espejoTina(u, 48, 10));
        this.caño = chorro(u, 0.0125, 14, 24); this.caño.position.set(a.cx * s, a.cz, 0); g.add(this.caño);
        g.add(this.aire = aire(u, [], 0, nivel === 'baja' ? 14 : 46, 0.03));
        this.nube = vapor({ ...u, uCae: V(0, 0) }, nivel === 'baja' ? 4 : 7, 0.8, 0.6); this.nube.position.y = 0.42; g.add(this.nube);
      } else {
        const tarja = this.clase === 'tarja', zf = tarja ? a.zf + 0.003 : 0.0405, H = a.bz - zf, v0 = 0.75, cy = tarja ? (a.y0 + a.y1) / 2 : 0; u.uDes.value.set(0, cy); u.uTam.value = tarja ? a.an : a.r * 0.70;
        const geo = tarja ? new THREE.PlaneGeometry(a.an * 2 - 0.02, a.y1 - a.y0 - 0.02).rotateX(-Math.PI / 2).translate(0, zf, -cy) : new THREE.CircleGeometry(1, 30).rotateX(-Math.PI / 2).scale(a.r * 0.7, 1, a.r * 0.7 * a.k).translate(0, zf, 0); pon(geo, pelicula('pila', u), 1);
        u.uV0.value = v0; u.uLargo.value = H; u.uTc.value = this.tc = (-v0 + Math.sqrt(v0 * v0 + 2 * G * H)) / G; u.uCae.value.set(0, a.by); u.uAlto.value = -1; u.uOpaca.value = 0.5;
        this.caño = chorro(u, 0.0092); this.caño.position.set(0, a.bz, -a.by); g.add(this.caño);
        this.aire = aire(u, [], 0, nivel === 'baja' ? 10 : 30, 0.014, nivel === 'baja' ? 3 : 5, 0.34, 0.24); this.aire.position.y = zf; g.add(this.aire);
      }
      mundo.estrena(g).catch(() => {}).then(() => { if (this.grupo !== g) return; mundo.escena.add(g); this.lista = true; });       // nada entra en frío: primero se compila, luego se ve
    }
    suelta() {
      if (!this.grupo) return;
      this.grupo.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); });
      this.grupo.removeFromParent(); this.grupo = null; this.lista = false; this.u = null; this.espejo = null;
    }
    actualiza(dt, d, ve) {
      const c = this.clase, si = this.abierto, regadera = c === 'regadera';
      if (si && this.lista) this.abre += dt; else if (this.cierra) { this.abre += dt; this.cierra += dt; }
      const tc = this.tc || 0.3, cae = this.abre > tc, k = Math.min(1, dt * 4);                      // ¿ya tocó el piso?
      if (si) this.caudal += (this.meta() - this.caudal) * k; this.calor += (this.templa() - this.calor) * Math.min(1, dt * 0.9);
      this.flujo = si && cae ? Math.min(1, this.flujo + dt * 2.5) : !si && this.cierra > tc ? Math.max(0, this.flujo - dt * 3) : this.flujo; const mojando = this.flujo > 0.3 ? 1 : 0, q = this.caudal;
      if (regadera) {
        if (si) this.v0 += (SALE[this.p] - this.v0) * k; this.tc = (-this.v0 + Math.sqrt(this.v0 * this.v0 + 2 * G * (this.cae || 2.1))) / G; this.fase = (this.fase + dt / this.tc) % 1024;
        this.corre = hacia(this.corre, this.flujo * (0.45 + 0.55 * q), dt, 1.6, 9); this.moj = hacia(this.moj, mojando, dt, 4, 95); this.pared = hacia(this.pared, mojando * (0.35 + 0.65 * q), dt, 8, 60);
        this.vidrio = hacia(this.vidrio, mojando * (0.4 + 0.6 * q), dt, 11, 75); this.vaho = hacia(this.vaho, mojando * this.calor * (0.55 + 0.45 * q), dt, 9, 16);
      } else if (c === 'tina') {
        if (si && this.flujo > 0 && !this.vacia) this.nivel = Math.min(1, this.nivel + dt / TINA_LLENA * CAUDAL[Math.ceil((this.c + this.f) / 2)]);      // llena, se queda corriendo por el rebosadero hasta que alguien la cierre
        else if (this.vacia) this.nivel = Math.max(0, this.nivel - dt / TINA_VACIA * (0.5 + 0.9 * Math.sqrt(this.nivel)) * (si ? 0.4 : 1));
        if (this.nivel !== this.ultimo && (this.nivel === 0 || this.nivel === 1)) { this.ultimo = this.nivel; const f = estados.ficha(this.id); if (f) estados.pon(this.id, this.valor, f.q); this.suena(); }
        this.calma = hacia(this.calma, this.flujo > 0 ? 0.4 + 0.6 * q : this.vacia ? 0.5 : 0.06, dt, 2, 9); this.corre = this.vacia ? 1 : 0; this.vaho = hacia(this.vaho, this.nivel > 0.2 && si ? 0.15 + 0.85 * this.calor : 0, dt, 8, 40);
      } else { this.corre = hacia(this.corre, this.flujo * (0.4 + 0.6 * q), dt, 0.5, 3.5); this.moj = hacia(this.moj, mojando, dt, 0.9, 40); this.vaho = hacia(this.vaho, mojando * this.calor, dt, 3, 5); }
      if (this.sonTipo === 'desague' && !this.vacia && this.corre < 0.12) this.suena(); else if (this.sonTipo === null && si) this.suena();
      if (c === 'tina') { if (this.nivel > 0 || si) this.arma(); else if (this.grupo && this.vaho <= 0) { this.suelta(); return; } }
      else if (si) this.arma(); else if (this.grupo && this.moj <= 0 && this.pared <= 0 && this.vidrio <= 0) { this.suelta(); this.cierra = 0; return; }
      if (!this.grupo) return;
      this.grupo.visible = d < VISTA && ve && !this.sobra; if (!this.grupo.visible) return;
      const u = this.u, a = this.a;
      u.uCaudal.value = q; u.uFlujo.value = this.flujo * (regadera ? 0.35 + 0.65 * q : 1); u.uCorre.value = this.corre; u.uMoj.value = this.moj; u.uPared.value = this.pared; u.uVidrio.value = this.vidrio; u.uVaho.value = this.vaho; u.uAbre.value = this.abre; u.uCierra.value = this.cierra;
      if (regadera) {
        u.uV0.value = this.v0; u.uTc.value = this.tc; u.uFase.value = this.fase; this.aire.visible = si || this.cierra < 16;
        const yo = mundo.jugador.pos, dx = yo.x - a.pos.x, dz = yo.z - a.pos.z, sn = Math.sin(this.giro), cs = Math.cos(this.giro), lx = dx * cs - dz * sn, lz = dx * sn + dz * cs;
        if (Math.abs(lx) < 0.6 && Math.abs(lz + this.py) < 0.6 && Math.abs(yo.y - a.pos.y) < 1) cuerpo.set(lx, lz, yo.y - a.pos.y + 1.52, 0.23); else cuerpo.w = 0; u.uCuerpo.value.copy(cuerpo);
      } else if (c !== 'tina') { this.aire.visible = this.flujo > 0.02 || this.vaho > 0.01; this.caño.visible = si || this.cierra < 1; }
      else {
        const n = this.nivel, z = 0.143 + 0.352 * n, sx = a.ancho * (0.35 + 0.095 * (z - 0.14) / 0.425) - 0.004, cx = a.cx * this.lado, H = a.cz - z, v0 = 0.9, t = this.tc = (-v0 + Math.sqrt(v0 * v0 + 2 * G * H)) / G;
        this.espejo.visible = n > 0.004; this.espejo.position.y = z; this.espejo.scale.set(sx, 1, sx * this.k); u.uSemi.value.set(sx, sx * this.k); u.uNivel.value = n * 0.42; u.uVacia.value = this.vacia ? Math.min(1, u.uVacia.value + dt) : Math.max(0, u.uVacia.value - dt * 1.4); u.uCalma.value = this.calma;
        u.uLargo.value = H; u.uTc.value = t; u.uCae.value.set(cx - 0.10 * this.lado * t, 0); this.caño.visible = si || this.cierra < 1; this.aire.visible = this.flujo > 0.02; this.aire.position.set(0, z, 0); this.nube.visible = this.vaho > 0.01; this.nube.position.y = z - 0.05;
      }
    }
  }

  const muebles = [], porId = new Map();
  for (const clase of Object.keys(NOMBRE)) for (const a of await anclasMundo(clase)) muebles.push(new Mueble(a, clase));
  for (const capa of Object.values(mundo.capas)) for (const a of capa?.llaves || []) muebles.push(new Mueble(a, a.clase));
  for (const m of muebles) porId.set(m.id, m);
  // Rejilla para no recorrer cientos de llaves en cada paso
  const CEL = 32, rej = new Map(), clave = (x, z) => Math.floor(x / CEL) * 100003 + Math.floor(z / CEL);
  for (const m of muebles) { const k = clave(m.pos.x, m.pos.z); if (!rej.has(k)) rej.set(k, []); rej.get(k).push(m); }
  const vivos = new Set(), abiertas = [], _k = new THREE.Vector3(); let espera = 0;
  const callate = estados.oye(id => { const m = porId.get(id); if (m?.cree) { m.lee(); if (m.abierto || m.grupo || m.vacia) vivos.add(m); } });
  /** Quién está cerca: al llegar, cada llave lee cómo la dejaron. Al irse, suelta su dibujo y su sonido; su estado se queda guardado. */
  function busca() {
    const p = mundo.camara.position, cx = Math.floor(p.x / CEL), cz = Math.floor(p.z / CEL);
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const l = rej.get((cx + i) * 100003 + cz + j); if (l) for (const m of l) if (!m.cree && m.pos.distanceToSquared(p) < 22 * 22) { m.cree = true; m.lee(true); vivos.add(m); } }
    abiertas.length = 0;
    for (const m of vivos) {
      m.lejos = m.centro.distanceTo(p); if (m.lejos > SUELTA) { m.suelta(); m.cree = false; m.suena(); vivos.delete(m); continue; }
      m.ve = Math.abs(m.centro.y - p.y) < 2.7; m.sobra = false; if (m.clase === 'regadera' && m.grupo && m.ve && m.lejos < VISTA) abiertas.push(m);
    }
    if (abiertas.length > TOPE) { abiertas.sort((a, b) => a.lejos - b.lejos); for (let i = TOPE; i < abiertas.length; i++) abiertas[i].sobra = true; }
  }

  return {
    muebles: muebles.length, lista: muebles, NIVELES, deId: id => porId.get(id),
    /** La llave de una clase más cercana a un punto (para guiones y pruebas): 'regadera' | 'lavabo' | 'tarja' | 'tina'. */
    cercana(clase, donde = mundo.camara.position) { let mejor = null, d0 = 1e9; for (const m of muebles) if (m.clase === clase) { const d = m.centro.distanceToSquared(donde); if (d < d0) { d0 = d; mejor = m; } } return mejor; },
    /** Deja la llave más cercana en `v` (true = abierta a media fuerza; false = cerrada; número = valor de nucleo/estados.js). */
    llave(clase, v = true, donde = mundo.camara.position) {
      const m = this.cercana(clase, donde); if (!m) return null; if (typeof v === 'boolean') v = clase === 'regadera' ? (v ? 2 * 7 + 4 : m.temp) : (m.valor & ~15) | (v ? 2 * 4 + 2 : 0);
      estados.pon(m.id, v, 'yo'); busca(); return m;
    },
    busca,
    actualiza(dt, t) {
      comun.uT.value = t % 3600; const cam = mundo.camara; dt = Math.min(dt, 0.1);
      comun.uPixel.value = 2 * Math.tan(cam.fov * Math.PI / 360) / mundo.renderer.domElement.height * 1.05;
      if ((espera -= dt) <= 0) { espera = 0.4; busca(); }
      for (const m of vivos) if (m.grupo || m.abierto || m.vacia || m.sonTipo || m.nivel > 0) m.actualiza(dt, m.lejos ?? 0, m.ve !== false);
    },
    desmonta() { callate(); for (const m of vivos) { m.son?.quita(); m.suelta(); } },
  };
}
