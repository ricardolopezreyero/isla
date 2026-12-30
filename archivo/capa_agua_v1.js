// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de agua de casa: las regaderas, los lavabos y las tinas funcionan. Se abren y se cierran igual que los apagadores
// (clic, tecla E o toque). El agua sale de cada boquilla con su caída balística, salpica, corre por el piso a cuatro aguas,
// remolinea y se va por la coladera; moja el azulejo, escurre por el cristal, empaña, y al cerrar todo se seca poco a poco.
// Las anclas `regadera`, `lavabo` y `tina` las declara la fábrica (herramientas/estudio/kit.py).
// Nada de esto existe hasta que alguien abre una llave cerca: cada mueble arma sus mallas al abrirse y las suelta al secarse.
import * as THREE from 'three';
import { anclasMundo } from '../nucleo/anclas.js';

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
const VERT = s => s.replace('#include <common>', '#include <common>\nvarying vec3 vLoc; varying vec3 vEx; varying vec3 vEy; varying vec3 vEz;')
  .replace('#include <begin_vertex>', '#include <begin_vertex>\n  vLoc = position; vEx = normalMatrix * vec3( 1.0, 0.0, 0.0 ); vEy = normalMatrix * vec3( 0.0, 1.0, 0.0 ); vEz = normalMatrix * vec3( 0.0, 0.0, 1.0 );');

/** Película de agua sobre azulejo, mármol, porcelana o cristal: oscurece, abrillanta y se mueve. `tipo`: piso | muro | vidrio | pila */
function pelicula(tipo, u) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.05, envMapIntensity: tipo === 'vidrio' ? 1.2 : 1.7, transparent: true, depthWrite: false, side: tipo === 'vidrio' ? THREE.DoubleSide : THREE.FrontSide,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
  m.name = 'agua_' + tipo;
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = VERT(sh.vertexShader);
    let cuerpo;
    if (tipo === 'piso' || tipo === 'pila') cuerpo = /* glsl */`
      vec2 pA = vec2( vLoc.x, - vLoc.z ), dA = pA - uDes; float rA = length( dA ), cA = length( pA - uCae ), nA = ruA( pA * ${tipo === 'pila' ? '40.0' : '9.0'} ) * 0.6 + ruA( pA * ${tipo === 'pila' ? '110.0' : '34.0'} + 7.0 ) * 0.4;
      agua = smoothstep( 0.0, 0.16, uMoj * 1.9 - ${tipo === 'pila' ? 'rA * 3.2 - nA * 0.5' : 'min( cA * 0.62, rA * 0.95 ) / uTam - nA * 0.62'} );
      const float E = ${tipo === 'pila' ? '0.0012' : '0.0035'}; float a0 = altA( pA ); gA = vec2( altA( pA + vec2( E, 0.0 ) ) - a0, altA( pA + vec2( 0.0, E ) ) - a0 ) / E;
      ${tipo === 'pila' ? `float salto = ( cA - 0.030 - 0.004 * nA ) / 0.0045; gA += ( pA - uCae ) / max( cA, 1e-4 ) * exp( - salto * salto ) * 0.9 * uFlujo; gA += anillos( pA, uT * 1.3, 0.035 ) * 0.35 * uFlujo * smoothstep( 0.03, 0.05, cA );
      float espuma = uFlujo * ( exp( - salto * salto ) * 0.35 + smoothstep( 0.010, 0.0, cA ) * 0.4 ); oscuro = 0.07;`
    : `gA += anillos( pA, uT, 0.085 ) * 1.15 * uFlujo * exp( - cA * cA * 9.0 ) + anillos( pA + 3.0, uT * 0.8, 0.16 ) * 0.5 * uFlujo * exp( - cA * cA * 2.2 );
      float espuma = uFlujo * exp( - cA * cA * 26.0 ) * smoothstep( 0.60, 0.92, ruA( pA * 80.0 + uT * vec2( 9.0, - 7.0 ) ) ) * 0.55; oscuro = 0.50;`}
      espuma += uCorre * smoothstep( 0.86, 1.0, sin( 2.0 * atan( dA.y, dA.x ) + 9.0 * log( rA + 0.012 ) + uT * 9.0 ) ) * exp( - pow( ( rA - ${tipo === 'pila' ? '0.032 ) / 0.018' : '0.095 ) / 0.045'}, 2.0 ) ) * 0.30 * ruA( pA * 60.0 + uT );
      nLoc = vec3( - gA.x, 1.0, gA.y ); blanco = espuma; borde = agua * ( 1.0 - agua ) * 4.0;`;
    else if (tipo === 'muro') cuerpo = /* glsl */`
      vec2 pA = vec2( vLoc.x + vLoc.z, vLoc.y ); float nA = ruA( pA * 6.0 ) * 0.55 + ruA( pA * vec2( 26.0, 9.0 ) ) * 0.45, cA = abs( length( vLoc.xz - vec2( uCae.x, - uCae.y ) ) - 0.42 );
      agua = smoothstep( 0.0, 0.14, uPared * 1.7 - max( 0.0, pA.y - 0.05 ) * 0.62 - cA * 0.55 - nA * 0.62 );
      vec4 eA = escurre( pA, uT, uPared ); gA = eA.xy * 0.42 + ( vec2( ruA( pA * vec2( 48.0, 10.0 ) + vec2( 0.0, uT * 2.4 ) ), ruA( pA * vec2( 48.0, 10.0 ) + vec2( 0.4, uT * 2.4 ) ) ) - 0.5 ) * 0.22 * uCorre * agua;
      agua = max( agua, eA.z * smoothstep( 0.02, 0.2, uPared ) * 0.8 ); oscuro = 0.26; blanco = eA.w * 0.05;`;
    else cuerpo = /* glsl */`
      vec2 pA = vec2( vLoc.x + vLoc.z, vLoc.y ); float nA = ruA( pA * 5.0 );
      float zona = smoothstep( 0.0, 0.5, uVidrio * 1.9 - pA.y * 0.48 - nA * 0.5 );
      vec4 eA = escurre( pA, uT, uVidrio ) * smoothstep( 0.05, 0.4, uVidrio ), b1 = perlas( pA, 0.55 * zona, 0.0135 ), b2 = perlas( pA + 1.7, 0.75 * zona, 0.0062 );
      agua = max( eA.z, max( b1.z, b2.z * 0.8 ) ); gA = ( eA.xy + b1.xy + b2.xy ) * 0.8; float lente = clamp( max( eA.w, max( b1.w, b2.w ) ), 0.0, 1.0 );
      float vaho = uVaho * ( 0.10 + 0.13 * nA ) * smoothstep( 0.1, 0.9, pA.y ) * ( 1.0 - 0.9 * eA.z ); oscuro = 0.30 * ( 1.0 - lente ); blanco = lente * lente * 0.42; vahoA = vaho;`;
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vLoc; varying vec3 vEx; varying vec3 vEy; varying vec3 vEz;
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
      .replace('#include <normal_fragment_maps>', tipo === 'piso' || tipo === 'pila'
        ? 'normal = normalize( mat3( vEx, vEy, vEz ) * normalize( nLoc ) );'
        : `{ vec3 lado = normalize( cross( normalize( vEy ), normal ) ); normal = normalize( normal - lado * gA.x * faceDirection * 0.5 - normalize( vEy ) * gA.y * 0.5 ); }`)
      .replace('#include <opaque_fragment>', `{ // espejo rasante: el agua devuelve el cuarto (muros y plafón) más mientras más de lado se le mira, roto por las ondas
        float cosA = clamp( dot( normal, normalize( vViewPosition ) ), 0.0, 1.0 ), fA = 0.035 + 0.965 * pow( 1.0 - cosA, 4.0 );
        vec3 focoA = normalize( mat3( vEx, vEy, vEz ) * ( vec3( 0.12, 2.35, - 0.62 ) - vLoc ) ), medioA = normalize( focoA + normalize( vViewPosition ) );      // el foco del plafón, roto en destellos por las ondas
        outgoingLight += irradiance * RECIPROCAL_PI * agua * ( 2.6 * pow( clamp( dot( normal, medioA ), 0.0, 1.0 ), 620.0 ) + 0.35 * pow( clamp( dot( normal, medioA ), 0.0, 1.0 ), 40.0 ) ) * ${tipo === 'vidrio' ? '0.0' : tipo === 'muro' ? '0.5' : '1.0'};
        outgoingLight += irradiance * RECIPROCAL_PI * fA * ${tipo === 'vidrio' ? '0.5' : '1.7'} * agua; }
      outgoingLight = mix( outgoingLight * agua, outgoingLight, vahoA / max( agua + vahoA, 1e-3 ) * 0.6 );${DIRECTO}`).replace('#include <colorspace_fragment>', CODIFICA);
  };
  m.customProgramCacheKey = () => 'pelicula_' + tipo;
  return m;
}

/** Agua en el aire (una sola llamada de dibujo): hilos que salen de cada boquilla, gotas que caen y salpicadura que brinca. */
function aire(u, boquillas, porBoquilla, brincos, radio) {
  const r = azarDe(4177), b = [], a = [], tipo = [];
  for (const [x, y] of boquillas) {
    b.push(x, y); a.push(r(), r(), r(), 0.8 + r() * 0.4); tipo.push(0);
    const f = r();
    for (let k = 0; k < porBoquilla; k++) { b.push(x, y); a.push((k + f + (r() - 0.5) * 0.5) / porBoquilla, r(), r(), 0.7 + r() * 0.6); tipo.push(1); }
  }
  for (let k = 0; k < brincos; k++) { const t = r() * TAU, d = Math.sqrt(r()) * radio; b.push(Math.cos(t) * d, Math.sin(t) * d); a.push(r(), r(), r(), 0.6 + r() * 0.9); tipo.push(2); }
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0], 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1], 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  g.setAttribute('aBoq', new THREE.InstancedBufferAttribute(new Float32Array(b), 2));
  g.setAttribute('aAz', new THREE.InstancedBufferAttribute(new Float32Array(a), 4));
  g.setAttribute('aTipo', new THREE.InstancedBufferAttribute(new Float32Array(tipo), 1));
  g.instanceCount = tipo.length;
  const m = new THREE.MeshStandardMaterial({ color: 0xe2ebee, roughness: 0.06, envMapIntensity: 1.9, transparent: true, depthWrite: false, side: THREE.DoubleSide });
  m.name = 'agua_aire';
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
      attribute vec2 aBoq; attribute vec4 aAz; attribute float aTipo; varying vec3 vGota;
      uniform float uT, uFlujo, uAbre, uCierra, uTc, uV0, uAlto, uPixel; uniform vec2 uCae, uTiro;
      vec3 sitio( float t, out vec3 vel, out float vive ) {                      // dónde va el agua t segundos después de salir
        vec3 p; vive = 1.0;
        if ( aTipo < 1.5 ) {
          vec2 abre = aBoq * 0.20 + ( aAz.yz - 0.5 ) * 0.055 * step( 0.5, aTipo ) + uTiro;
          p = vec3( aBoq + abre * t, 0.0 ).xzy; p.y = uAlto - uV0 * t - 4.905 * t * t; vel = vec3( abre.x, - uV0 - 9.81 * t, abre.y );
        } else {
          float an = aAz.y * 6.2832, vs = 0.5 + 0.9 * aAz.z * aAz.z, vl = 0.16 + 0.42 * aAz.w * aAz.y;
          vel = vec3( cos( an ) * vl, vs - 9.81 * t, sin( an ) * vl ); p = vec3( aBoq.x + cos( an ) * vl * t, 0.004 + vs * t - 4.905 * t * t, aBoq.y + sin( an ) * vl * t ); p.xz += uTiro * uTc;
        }
        p.xz += vec2( uCae.x, - uCae.y ); return p;
      }`).replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3( 0.0, 0.0, 1.0 );').replace('#include <begin_vertex>', `
      float dura = aTipo > 1.5 ? 2.0 * ( 0.5 + 0.9 * aAz.z * aAz.z ) / 9.81 : uTc, tG, largo, sale;
      if ( aTipo < 0.5 ) { tG = position.y * min( 0.11 + 0.05 * aAz.y, uTc ); largo = 0.0; sale = tG; }
      else { float c = uT / dura + aAz.x; tG = fract( c ) * dura; largo = aTipo > 1.5 ? 0.012 : 0.017 + 0.012 * aAz.z; sale = tG; tG += position.y * largo; }
      tG = min( tG, dura ); vec3 velA; float viveA; vec3 pG = sitio( tG, velA, viveA );
      float desde = aTipo > 1.5 ? uTc + sale : sale, hay = step( desde, uAbre ) * step( uCierra, desde );   // el frente del chorro cae al abrir; al cerrar, lo último que salió termina de caer
      if ( aTipo > 0.5 && aTipo < 1.5 && uCierra > uTc ) hay = max( hay, step( fract( sin( floor( uT / dura + aAz.x ) * 12.9898 + aAz.y * 78.233 ) * 43758.5453 ), 0.010 * exp( - uCierra * 0.22 ) ) );      // ya cerrada, todavía gotea un rato
      vec4 ojo = modelViewMatrix * vec4( pG, 1.0 ); vec3 dirO = normalize( ( modelViewMatrix * vec4( velA, 0.0 ) ).xyz + 1e-5 ), vista = normalize( - ojo.xyz ), ladoO = normalize( cross( dirO, vista ) + 1e-5 );
      float grueso = ( aTipo < 0.5 ? 0.0017 : aTipo > 1.5 ? 0.0022 * aAz.w : 0.0021 * aAz.w ), minimo = - ojo.z * uPixel, w = max( grueso, minimo );
      vGota = vec3( position.x * 2.0, position.y, min( 1.0, grueso / minimo ) * hay );
      ojo.xyz += ladoO * position.x * w * hay; vNormal = normalize( vista + ladoO * position.x * 1.7 );
      vec3 transformed = pG;`).replace('#include <project_vertex>', 'vec4 mvPosition = ojo; gl_Position = projectionMatrix * mvPosition;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vGota;').replace('#include <map_fragment>', `
      float orA = 1.0 - vGota.x * vGota.x, puA = smoothstep( 0.0, 0.18, vGota.y ) * smoothstep( 1.0, 0.75, vGota.y );
      diffuseColor.rgb *= mix( 0.34, 1.25, smoothstep( - 0.7, 0.5, vGota.x + 0.45 * sin( vGota.y * 9.0 + vViewPosition.y * 160.0 ) ) );      // cada gota es una lente: un lado oscuro y otro encendido
      diffuseColor.a = vGota.z * orA * mix( puA, 1.0, 0.35 ) * uOpaca; if ( diffuseColor.a < 0.004 ) discard;`).replace('void main() {', 'uniform float uOpaca;\nvoid main() {');
  };
  m.customProgramCacheKey = () => 'agua_aire';
  const malla = new THREE.Mesh(g, m); malla.frustumCulled = false; malla.receiveShadow = true; malla.renderOrder = 4;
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
      uniform float uT, uAbre, uCierra, uV0, uLargo, uFlujo; uniform vec2 uTiro; varying vec2 vCh;`).replace('#include <begin_vertex>', `
      float hC = - position.y * uLargo, tC = ( - uV0 + sqrt( uV0 * uV0 + 19.62 * hC ) ) / 9.81, rC = ${r0.toFixed(5)} * pow( uV0 * uV0 / ( uV0 * uV0 + 19.62 * hC ), 0.25 ) * ( 0.65 + 0.35 * uFlujo );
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
      float rN = length( vNu.xy ); diffuseColor.a = uVaho * 0.16 * vNu.z * smoothstep( 1.0, 0.1, rN ) * ( 0.25 + 0.95 * ruA( vNu.xy * 2.6 + vec2( uT * 0.12, - uT * 0.25 ) ) ); if ( diffuseColor.a < 0.002 ) discard;`);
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

export async function monta(mundo) {
  const nivel = mundo.calidad.nombre, Q = { alta: [1, 10, 200, 10], media: [1, 7, 120, 7], baja: [0.45, 7, 50, 0] }[nivel] ?? [1, 7, 120, 7];
  const VISTA = 15, SUELTA = 34;                                  // a partir de cuántos metros deja de dibujarse; a partir de cuántos se cierra sola
  const comun = { uT: { value: 0 }, uPixel: { value: 0.003 } };
  const V = (x = 0, y = 0) => ({ value: new THREE.Vector2(x, y) }), F = (x = 0) => ({ value: x });

  class Mueble {
    constructor(a, clase) {
      this.a = a; this.clase = clase; this.abierto = false; this.flujo = 0; this.corre = 0; this.moj = 0; this.pared = 0; this.vidrio = 0; this.vaho = 0;
      this.abre = 0; this.cierra = 0; this.grupo = null; this.son = null; this.lado = a.lado || 1; this.nivel = 0; this.vacia = false; this.calma = 0;
      const r = THREE.MathUtils.degToRad(a.rumbo); this.giro = -r;
      const L = (x, y, z) => new THREE.Vector3(x, z, -y).applyAxisAngle(new THREE.Vector3(0, 1, 0), this.giro).add(a.pos);
      this.punto = L;
      const s = this.lado;
      if (clase === 'regadera') { this.caeEn = [0, 0.42]; this.pos = L(a.afuera ? 0 : -0.36 * s, 0.10, 1.05); this.centro = L(0, a.f * 0.45, 1); }
      else if (clase === 'lavabo') { this.pos = L(0, a.by - 0.13, 0.2); this.centro = this.pos; }
      else { this.pos = L((a.cx + 0.19) * s, 0, 0.86); this.centro = L(0, 0, 0.4); this.nivel = 0.86; }
      this.toque = { pos: this.pos, radio: clase === 'regadera' ? 1.55 : clase === 'tina' ? 1.6 : 1.25, texto: () => this.texto(), accion: () => this.usa(), agua: true };
    }
    texto() {
      if (this.clase === 'regadera') return this.abierto ? 'Cerrar la regadera' : 'Abrir la regadera';
      if (this.clase === 'lavabo') return this.abierto ? 'Cerrar la llave' : 'Abrir la llave';
      return this.abierto ? 'Cerrar la llave de la tina' : this.vacia ? 'Poner el tapón' : this.nivel > 0.05 ? 'Vaciar la tina' : 'Llenar la tina';
    }
    usa() {
      if (this.clase === 'tina' && !this.abierto) {
        if (this.vacia) this.vacia = false;
        else if (this.nivel > 0.05) { this.vacia = true; this.arma(); this.suena(); return; }
        else return this.pon(true);
        this.suena(); return;
      }
      this.pon(!this.abierto);
    }
    pon(si) { this.abierto = si; if (si) { this.abre = 0; this.cierra = 0; this.arma(); } else this.cierra = 1e-4; this.suena(); }
    /** Sonido en su lugar: el agua suena donde cae y el desagüe donde se va. */
    suena() {
      const s = mundo.capas.sonido, quiere = this.abierto ? { regadera: 'regadera', lavabo: 'llave', tina: 'llenado' }[this.clase] : this.vacia || (this.clase !== 'tina' && this.corre > 0.25) ? 'desague' : null;
      if (this.sonTipo === quiere) return;
      this.son?.quita(); this.son = null; this.sonTipo = quiere;
      if (quiere && s?.agrega) this.son = s.agrega({ pos: this.centro, tipo: quiere, radio: this.clase === 'regadera' ? 14 : 9, vol: { regadera: 0.8, llave: 0.55, llenado: 0.7, desague: 0.5 }[quiere] });
    }
    arma() {
      if (this.grupo) return;
      const a = this.a, s = this.lado, g = this.grupo = new THREE.Group(); g.position.copy(a.pos); g.rotation.y = this.giro; g.name = 'agua_' + this.clase;
      const u = this.u = { ...comun, uFlujo: F(), uCorre: F(), uMoj: F(), uPared: F(), uVidrio: F(), uVaho: F(), uAbre: F(), uCierra: F(), uTam: F(1), uDes: V(), uCae: V(), uTiro: V(), uTc: F(0.5), uV0: F(1), uAlto: F(1), uOpaca: F(0.9), uLargo: F(0.2), uNivel: F(), uVacia: F(), uCalma: F(), uSemi: V(1, 1) };
      const pon = (geo, mat, orden = 1) => { const m = new THREE.Mesh(geo, mat); m.renderOrder = orden; m.receiveShadow = true; g.add(m); return m; };
      if (this.clase === 'regadera') {
        const { h, f, yd, zb, zd } = a, q = 0.078, e = 0.0011, alto = a.alto - 0.139;
        u.uDes.value.set(0, yd); u.uTam.value = Math.hypot(h, f * 0.5);
        const A = [[-h, 0], [h, 0], [h, f - 0.045], [-h, f - 0.045]], B = [[-q, yd - q], [q, yd - q], [q, yd + q], [-q, yd + q]], piso = [];
        if (a.afuera) piso.push([[-h + 0.04, 0.09, zb + e], [h - 0.04, 0.09, zb + e], [h - 0.04, f - 0.08, zb + e], [-h + 0.04, f - 0.08, zb + e]]);
        else { for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; piso.push([[...A[i], zb + e], [...A[j], zb + e], [...B[j], zd + e], [...B[i], zd + e]]); } piso.push(B.map(b => [...b, zd + e])); }
        pon(caras(piso), pelicula('piso', u), 1);
        if (!a.afuera) {
          const y1 = 2.25, muros = [volteada([[-h, 0.0158, zb], [h, 0.0158, zb], [h, 0.0158, y1], [-h, 0.0158, y1]])];
          if (a.muro) { const x = -h + 0.0158; muros.push(s > 0 ? [[x, 0, zb], [x, f, zb], [x, f, y1], [x, 0, y1]] : [[-x, f, zb], [-x, 0, zb], [-x, 0, y1], [-x, f, y1]]); }
          pon(caras(muros), pelicula('muro', u), 1);
          const v = [[[-h * s, f - 0.003, 0.068], [h * 0.1 * s, f - 0.003, 0.068], [h * 0.1 * s, f - 0.003, a.alto], [-h * s, f - 0.003, a.alto]], [[(h - 0.003) * s, 0, 0.068], [(h - 0.003) * s, f * 0.62, 0.068], [(h - 0.003) * s, f * 0.62, a.alto], [(h - 0.003) * s, 0, a.alto]]];
          if (!a.muro) v.push([[-(h - 0.003) * s, 0, 0.068], [-(h - 0.003) * s, f, 0.068], [-(h - 0.003) * s, f, a.alto], [-(h - 0.003) * s, 0, a.alto]]);
          pon(caras(v), pelicula('vidrio', u), 5);
        }
        const boq = [], R = a.afuera ? 0.13 : 0.15;
        for (let k = 1; k <= 6; k++) for (let i = 0, n = Math.max(4, Math.round(k * 7 * Q[0])); i < n; i++) { const t = i / n * TAU + k * 0.4; boq.push([Math.cos(t) * k * R * 0.144, Math.sin(t) * k * R * 0.144]); }
        const H = alto - zb, v0 = 1.25; u.uV0.value = v0; u.uAlto.value = alto; u.uTc.value = this.tc = (-v0 + Math.sqrt(v0 * v0 + 2 * G * H)) / G; u.uTiro.value.set(0.02 * s, 0.0);
        this.aire = aire(u, boq, Q[1], Q[2], R * 1.25); g.add(this.aire); this.pisoZ = zb;
        if (Q[3] && !a.afuera) g.add(vapor(u, Q[3], 1.7, 0.75));
      } else if (this.clase === 'lavabo') {
        const zf = 0.0405, caeY = a.by, rad = a.r * 0.70, H = a.bz - zf, v0 = 0.75; u.uDes.value.set(0, 0); u.uTam.value = rad;
        const geo = new THREE.CircleGeometry(1, 30).rotateX(-Math.PI / 2).scale(rad, 1, rad * a.k).translate(0, zf, 0); pon(geo, pelicula('pila', u), 1);
        u.uV0.value = v0; u.uLargo.value = H; u.uTiro.value.set(0, 0); u.uTc.value = this.tc = (-v0 + Math.sqrt(v0 * v0 + 2 * G * H)) / G;
        const c = chorro(u, 0.0062); c.position.set(0, a.bz, -caeY); g.add(c);
        u.uAlto.value = -1; u.uOpaca.value = 0.5; this.aire = aire(u, [], 0, nivel === 'baja' ? 10 : 26, 0.012); this.aire.position.y = zf; g.add(this.aire);
      } else {
        const k = a.largo / a.ancho; this.k = k; u.uDes.value.set(0, a.yd); u.uV0.value = 0.9; u.uOpaca.value = 0.6; u.uTiro.value.set(-0.10 * s, 0);
        this.espejo = espejoTina(u, 48, 10); g.add(this.espejo);
        this.caño = chorro(u, 0.0105, 14, 24); this.caño.position.set(a.cx * s, a.cz, 0); g.add(this.caño);
        this.aire = aire(u, [], 0, nivel === 'baja' ? 14 : 46, 0.03); g.add(this.aire);
        if (Q[3]) { this.nube = vapor({ ...u, uCae: V(0, 0) }, 7, 0.8, 0.6); this.nube.position.y = 0.42; g.add(this.nube); }
      }
      mundo.escena.add(g);
    }
    suelta() {
      if (!this.grupo) return;
      this.grupo.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); });
      mundo.escena.remove(this.grupo); this.grupo = null; this.u = null; this.espejo = null;
    }
    actualiza(dt, d, ve) {
      const c = this.clase, si = this.abierto;
      if (si && d > SUELTA) this.pon(false);
      if (si) this.abre += dt; else if (this.cierra) { this.abre += dt; this.cierra += dt; }
      const cae = this.abre > (this.tc || 0.3);                     // ¿ya tocó el piso?
      this.flujo = si && cae ? Math.min(1, this.flujo + dt * 2.5) : !si && this.cierra > (this.tc || 0.3) ? Math.max(0, this.flujo - dt * 3) : this.flujo;
      if (c === 'regadera') {
        this.corre = hacia(this.corre, this.flujo, dt, 1.6, 9); this.moj = hacia(this.moj, this.flujo > 0.3 ? 1 : 0, dt, 5, 95); this.pared = hacia(this.pared, this.flujo > 0.3 ? 1 : 0, dt, 11, 60);
        this.vidrio = hacia(this.vidrio, this.flujo > 0.3 ? 1 : 0, dt, 13, 75); this.vaho = hacia(this.vaho, this.flujo > 0.3 ? 1 : 0, dt, 16, 30);
      } else if (c === 'lavabo') { this.corre = hacia(this.corre, this.flujo, dt, 0.5, 3.5); this.moj = hacia(this.moj, this.flujo > 0.3 ? 1 : 0, dt, 0.9, 40); }
      else {
        if (si && this.flujo > 0) { this.nivel = Math.min(1, this.nivel + dt / 38 * this.flujo); if (this.nivel >= 1) this.pon(false); }        // rebosadero: se cierra sola al llenarse
        if (this.vacia) { this.nivel = Math.max(0, this.nivel - dt / 30 * (0.35 + 0.65 * Math.sqrt(this.nivel))); if (this.nivel <= 0) { this.vacia = false; this.suena(); } }
        this.calma = hacia(this.calma, this.flujo > 0 ? 1 : this.vacia ? 0.5 : 0.06, dt, 2, 9); this.corre = this.vacia ? 1 : 0;
        this.vaho = hacia(this.vaho, this.nivel > 0.3 ? (si ? 0.8 : 0.10) : 0, dt, 8, 12);
      }
      if (this.sonTipo === 'desague' && !this.vacia && this.corre < 0.12) this.suena();
      if (c === 'tina') { if (d < VISTA && ve && (this.nivel > 0 || si)) this.arma(); else if (this.grupo && (d > SUELTA || (!si && this.nivel <= 0 && !this.vacia))) { this.suelta(); return; } }
      else if (this.grupo && !si && this.moj <= 0 && this.pared <= 0 && this.vidrio <= 0) { this.suelta(); this.cierra = 0; return; }
      if (!this.grupo) return;
      this.grupo.visible = d < VISTA && ve; if (!this.grupo.visible) return;
      const u = this.u, a = this.a;
      u.uFlujo.value = this.flujo; u.uCorre.value = this.corre; u.uMoj.value = this.moj; u.uPared.value = this.pared; u.uVidrio.value = this.vidrio; u.uVaho.value = this.vaho; u.uAbre.value = this.abre; u.uCierra.value = this.cierra;
      if (c === 'regadera') { this.aire.visible = si || this.cierra < 16; u.uCae.value.set(0, 0.42); }
      else if (c === 'lavabo') { u.uCae.value.set(0, a.by); this.aire.visible = this.flujo > 0.02; this.aire.position.z = 0; }
      else {
        const n = this.nivel, z = 0.143 + 0.352 * n, sx = a.ancho * (0.35 + 0.095 * (z - 0.14) / 0.425) - 0.004, cx = a.cx * this.lado, H = a.cz - z, v0 = 0.9, t = this.tc = (-v0 + Math.sqrt(v0 * v0 + 2 * G * H)) / G;
        this.espejo.visible = n > 0.004; this.espejo.position.y = z; this.espejo.scale.set(sx, 1, sx * this.k); u.uSemi.value.set(sx, sx * this.k); u.uNivel.value = n * 0.42; u.uVacia.value = this.vacia ? Math.min(1, u.uVacia.value + dt) : Math.max(0, u.uVacia.value - dt * 1.4); u.uCalma.value = this.calma;
        u.uLargo.value = H; u.uTc.value = t; u.uCae.value.set(cx - 0.10 * this.lado * t, 0); this.caño.visible = si || this.cierra < 1; this.aire.visible = this.flujo > 0.02; this.aire.position.set(0, z, 0);
        if (this.nube) this.nube.position.y = z - 0.05;
      }
    }
  }

  const muebles = [];
  for (const clase of ['regadera', 'lavabo', 'tina']) for (const a of await anclasMundo(clase)) muebles.push(new Mueble(a, clase));
  // Rejilla para no recorrer dos mil llaves en cada paso
  const CEL = 24, rej = new Map(), clave = (x, z) => Math.floor(x / CEL) * 100003 + Math.floor(z / CEL);
  for (const m of muebles) { const k = clave(m.pos.x, m.pos.z); if (!rej.has(k)) rej.set(k, []); rej.get(k).push(m); }
  const vivos = new Set(); let espera = 0, cerca = [];

  return {
    muebles: muebles.length, lista: muebles,
    /** Abre o cierra la llave más cercana a un punto (para guiones y pruebas): clase = 'regadera' | 'lavabo' | 'tina'. */
    llave(clase, si = true, donde = mundo.camara.position) {
      let mejor = null, d0 = 1e9; for (const m of muebles) if (m.clase === clase) { const d = m.centro.distanceToSquared(donde); if (d < d0) { d0 = d; mejor = m; } }
      if (mejor) { if (clase === 'tina' && !si) { mejor.vacia = mejor.nivel > 0; mejor.suena(); } else if (mejor.abierto !== si) { if (clase === 'tina') mejor.nivel = Math.min(mejor.nivel, 0.02); mejor.pon(si); } vivos.add(mejor); }
      return mejor;
    },
    actualiza(dt, t) {
      comun.uT.value = t % 3600;
      const cam = mundo.camara; dt = Math.min(dt, 0.1);
      comun.uPixel.value = 2 * Math.tan(cam.fov * Math.PI / 360) / mundo.renderer.domElement.height * 1.05;
      if ((espera -= dt) <= 0) {
        espera = 0.35;
        const p = cam.position, cx = Math.floor(p.x / CEL), cz = Math.floor(p.z / CEL), nuevas = [];
        for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const m of rej.get((cx + i) * 100003 + cz + j) || []) if (Math.abs(m.pos.y - p.y) < 2.4 && m.pos.distanceToSquared(p) < 14 * 14) nuevas.push(m);
        // Sólo las llaves del cuarto donde uno anda se ofrecen al caminante (y al ratón)
        for (const m of cerca) if (!nuevas.includes(m)) { const i = mundo.interacciones.indexOf(m.toque); if (i >= 0) mundo.interacciones.splice(i, 1); }
        for (const m of nuevas) { if (!cerca.includes(m)) mundo.interacciones.push(m.toque); if (m.clase === 'tina') vivos.add(m); }
        cerca = nuevas;
      }
      for (const m of cerca) if (m.abierto || m.grupo) vivos.add(m);
      for (const m of vivos) {
        const p = cam.position, d = m.centro.distanceTo(p);
        m.actualiza(dt, d, Math.abs(m.centro.y - p.y) < 2.7);
        if (!m.grupo && !m.abierto && !(m.clase === 'tina' && (d < SUELTA || m.vacia))) vivos.delete(m);
      }
    },
  };
}
