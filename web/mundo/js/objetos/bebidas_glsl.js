// RLR · Isla La Encantada — Ricardo López Reyero
// CÓMO SE VEN las bebidas: los dos sombreadores (lo opaco y lo transparente). Se montan sobre el material de siempre, así que reciben la misma luz,
// las mismas sombras, la luz horneada de adentro y la niebla. Lo que cambia con el nivel se calcula aquí a partir de dos tablas chiquitas:
//   uEstado  por bebida puesta: altura del líquido, cuánto queda, qué bebida es, semilla · inclinación del líquido, por dónde se le tomó, sorbos dados
//   uTipos   por tipo de bebida: radio del vaso y color del líquido a 64 alturas, y sus números (opaco, turbio, burbujas, frío, espuma…)
const COMUN = /* glsl */`
uniform highp sampler2D uEstado; uniform highp sampler2D uTipos; uniform float uHora;
vec4 deTipo( int k, float t ) { return texelFetch( uTipos, ivec2( k, int( t + 0.5 ) ), 0 ); }
float hueco( float y, float t, vec4 m ) { float x = clamp( ( y - m.x ) / ( m.y - m.x ), 0.0, 1.0 ) * 62.999; int i = int( x ); return mix( deTipo( i, t ).x, deTipo( i + 1, t ).x, fract( x ) ); }
vec3 capa( float y, float t, vec4 m ) { float x = clamp( ( y - m.x ) / ( m.z - m.x ), 0.0, 1.0 ) * 62.999; int i = int( x ); return mix( deTipo( i, t ).yzw, deTipo( i + 1, t ).yzw, fract( x ) ); }
`;
export const PUNTO_PARS = /* glsl */`
attribute vec4 aCol; attribute vec4 aTono; attribute vec4 aParte; attribute vec4 aAncla;
varying vec3 vL; varying vec3 vNl; varying vec2 vU; varying vec4 vC; varying vec3 vT; varying vec3 vHielo;
flat varying vec4 vP; flat varying vec4 vS; flat varying vec4 vS2; flat varying vec3 vOjo; flat varying vec4 vM; flat varying vec4 vQ;
${COMUN}`;
/** Va en lugar de beginnormal_vertex: acomoda cada punto según el nivel y deja `nP` (posición) y `objectNormal`. */
export const PUNTO = /* glsl */`
int bI = int( getIndirectIndex( gl_DrawID ) + 0.5 ) * 2; ivec2 bT = ivec2( bI % 256, bI / 256 );
vec4 bE = texelFetch( uEstado, bT, 0 ), bF = texelFetch( uEstado, bT + ivec2( 1, 0 ), 0 ), bM = deTipo( 64, bE.z ), bQ = deTipo( 67, bE.z );
mat4 bW = modelMatrix * batchingMatrix; vec3 bOjo = inverse( mat3( bW ) ) * ( cameraPosition - bW[ 3 ].xyz ); bOjo.y -= bQ.y;
vec3 nP = position, objectNormal = normalize( normal ); nP.y -= bQ.y; vHielo = vec3( 0.0 );
float bYs = bE.x, modo = aParte.y; vec2 bN = bF.xy;
if ( modo > 0.5 && modo < 1.5 ) {                                        // flota: baja con el líquido y se asienta en su lugar del fondo
  vec3 c = aAncla.xyz; float y = c.y - ( bM.z - bYs ), yy = max( y, aAncla.w ), baja = c.y - aAncla.w > 1e-4 ? clamp( ( c.y - yy ) / ( c.y - aAncla.w ), 0.0, 1.0 ) : 0.0, esc = 1.0;
  vec2 xz = c.xz * min( 1.0, hueco( yy, bE.z, bM ) / max( 1e-3, hueco( c.y, bE.z, bM ) ) );
  #ifdef CLARA
    xz = mix( c.xz, aParte.zw, baja ); esc = mix( 0.84, 1.0, bE.y );
  #endif
  if ( y > aAncla.w ) yy -= dot( bN, xz ) * smoothstep( 0.0, 0.01, y - aAncla.w );
  vHielo = nP - c; nP = vec3( xz.x, yy, xz.y ) + vHielo * esc;
} else if ( modo > 1.5 && modo < 2.5 ) {                                 // espuma: encima del líquido; se va adelgazando
  float g = aAncla.w * mix( aParte.z > 3.5 && aParte.z < 4.5 ? 0.3 : 0.22, 1.0, bE.y ), y = bYs + g, r = min( hueco( y, bE.z, bM ), hueco( bYs, bE.z, bM ) * 1.25 ) * aAncla.y * bQ.w;
  y += aParte.w * ( 1.0 - aAncla.y * aAncla.y ) * min( 1.0, aAncla.w * 400.0 ) * mix( 0.2, 1.0, bE.y ); vec2 p = aAncla.xz * r; nP = vec3( p.x, y - dot( bN, p ), p.y );
} else if ( modo > 2.5 && modo < 3.5 ) {                                 // líquido: su forma sale del hueco del vaso y de la altura de la superficie, siempre horizontal
  float r = hueco( bYs, bE.z, bM ), k = dot( bN, aAncla.xz ), y = clamp( bYs - k * r, bM.x, bM.y ); r = hueco( y, bE.z, bM ); y = clamp( bYs - k * r, bM.x, bM.y ); r = hueco( y, bE.z, bM );
  if ( aParte.x < 2.5 ) { float yy = mix( bM.x, y, aAncla.y ), q = hueco( yy, bE.z, bM ), d = ( hueco( yy + 0.002, bE.z, bM ) - hueco( yy - 0.002, bE.z, bM ) ) / 0.004; nP = vec3( aAncla.x * q * bQ.w, yy, aAncla.z * q * bQ.w ); objectNormal = normalize( vec3( aAncla.x, - d, aAncla.z ) ); }
  else { float q = aAncla.y * r * bQ.w, men = exp( - ( 1.0 - aAncla.y ) * r / 0.0018 ); vec2 p = aAncla.xz * q; nP = vec3( p.x, bYs - dot( bN, p ) + 0.0012 * men, p.y ); objectNormal = normalize( vec3( bN.x, 1.0, bN.y ) - vec3( aAncla.x, 0.0, aAncla.z ) * men * 0.75 ); if ( aParte.z > 0.5 ) objectNormal = - objectNormal; }
} else if ( modo > 4.5 && modo < 5.5 && bQ.x > 0.5 ) {                                 // popote: dentro del líquido se ve corrido, como en un vaso de verdad
  float s = smoothstep( 0.0008, - 0.0008, nP.y - ( bYs - dot( bN, nP.xz ) ) ); vec3 v = normalize( bOjo - nP ); vec2 h = normalize( bOjo.xz - nP.xz + 1e-5 ), pe = vec2( - h.y, h.x ); float u = dot( nP.xz, pe ), l = hueco( nP.y, bE.z, bM ) * 0.92, lado = 1.0 - smoothstep( 0.45, 0.9, abs( v.y ) );
  nP.xz += pe * ( clamp( u * 1.34, - l, l ) - u ) * s * lado; nP.y += ( bYs - nP.y ) * 0.22 * s * ( 1.0 - lado );
}
{ float en = floor( bF.w * 0.1 + 0.01 ); if ( en > 0.5 && ( en < 1.5 ) == ( modo > 5.5 ) ) nP = vec3( 0.0 ); }      // en la mano: sólo el vaso (1); en la mesa quedó sólo su plato, servilleta o portavasos (2)
#ifdef CLARA
  if ( aParte.x > 6.5 ) { vec2 h = normalize( bOjo.xz - vec2( 0.0 ) + 1e-5 ); nP = vec3( - h.y * nP.x + h.x * nP.z, nP.y - bM.z + bYs, h.x * nP.x + h.y * nP.z ); }
#endif
vL = nP; vNl = objectNormal; vU = uv; vC = aCol; vT = aTono.rgb; vP = aParte; vS = bE; vS2 = bF; vOjo = bOjo; vM = bM; vQ = bQ; nP.y += bQ.y;
`;

const PINTA_PARS = /* glsl */`
varying vec3 vL; varying vec3 vNl; varying vec2 vU; varying vec4 vC; varying vec3 vT; varying vec3 vHielo;
flat varying vec4 vP; flat varying vec4 vS; flat varying vec4 vS2; flat varying vec3 vOjo; flat varying vec4 vM; flat varying vec4 vQ;
${COMUN}
float az1( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * 0.1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
vec2 az2( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * vec3( 0.1031, 0.1030, 0.0973 ) ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.xx + q.yz ) * q.zy ); }
float az3( vec3 p ) { p = fract( p * 0.1031 ); p += dot( p, p.zyx + 31.32 ); return fract( ( p.x + p.y ) * p.z ); }
float ru( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( az1( i ), az1( i + vec2( 1, 0 ) ), f.x ), mix( az1( i + vec2( 0, 1 ) ), az1( i + vec2( 1, 1 ) ), f.x ), f.y ); }
float ru3( vec3 p ) { vec3 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( mix( az3( i ), az3( i + vec3( 1, 0, 0 ) ), f.x ), mix( az3( i + vec3( 0, 1, 0 ) ), az3( i + vec3( 1, 1, 0 ) ), f.x ), f.y ), mix( mix( az3( i + vec3( 0, 0, 1 ) ), az3( i + vec3( 1, 0, 1 ) ), f.x ), mix( az3( i + vec3( 0, 1, 1 ) ), az3( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }
/** Celdas: x = distancia al centro más cercano, y = azar de esa celda, z = distancia al borde. */
vec3 celdas( vec2 p ) { vec2 i = floor( p ), f = fract( p ); float a = 9.0, b = 9.0, c = 0.0; for ( int y = - 1; y <= 1; y ++ ) for ( int x = - 1; x <= 1; x ++ ) { vec2 g = vec2( x, y ), h = az2( i + g ), d = g + h - f; float l = dot( d, d ); if ( l < a ) { b = a; a = l; c = h.x; } else b = min( b, l ); } return vec3( sqrt( a ), c, sqrt( b ) - sqrt( a ) ); }
vec3 aLineal( vec3 c ) { return mix( pow( c * 0.9478672986 + 0.0521327014, vec3( 2.4 ) ), c * 0.0773993808, vec3( lessThanEqual( c, vec3( 0.04045 ) ) ) ); }
float suavo( float a, float b, float x ) { return smoothstep( a, b, x ); }
/** Gotas de lo que está helado: relieve (x) y cuánto moja (y). Van más tupidas abajo del nivel. */
vec2 gotas( vec2 p, float frio ) {
  float r = 0.0, m = 0.0; for ( int k = 0; k < 2; k ++ ) { float e = k == 0 ? 230.0 : 620.0; vec2 q = p * e; vec2 i = floor( q ), f = fract( q ) - 0.5; vec2 h = az2( i + float( k ) * 37.0 ); float hay = step( 1.0 - ( k == 0 ? 0.34 : 0.55 ) * min( frio, 1.4 ), az1( i + 11.0 * float( k + 1 ) ) ), t = mix( 0.12, 0.42, h.y * h.y ); vec2 d = ( f - ( h - 0.5 ) * 2.0 * ( 0.46 - t ) ) * vec2( 1.0, 0.92 ); float l = length( d ) / t; float g = hay * sqrt( max( 0.0, 1.0 - l * l ) ); r = max( r, g * t / e ); m = max( m, step( 0.01, g ) ); }
  float x = floor( p.x * 90.0 ), c = az1( vec2( x, 3.0 ) ); if ( c > 0.86 ) { float w = abs( fract( p.x * 90.0 ) - 0.5 + 0.16 * sin( p.y * 260.0 + c * 40.0 ) ), y0 = 0.02 + 0.09 * fract( c * 91.0 ); float g = suavo( 0.17, 0.05, w ) * suavo( y0 - 0.003, y0, p.y ); r = max( r, g * 0.0006 ); m = max( m, g ); }
  return vec2( r, m );
}
vec3 inclina( vec3 n, vec3 pos, float h, float lado ) { vec3 sx = dFdx( pos ), sy = dFdy( pos ); vec3 a = cross( sy, n ), b = cross( n, sx ); float d = dot( sx, a ) * lado; vec3 g = sign( d ) * ( dFdx( h ) * a + dFdy( h ) * b ); return normalize( abs( d ) * n - g ); }
float gB = 0.0, gRug = 0.5, gMet = 0.0, gA = 1.0; vec3 gLuz = vec3( 0.0 );
`;

/** Lo opaco: un dibujo distinto por cada cosa. Deja color (sRGB) en `c`, rugosidad, metal, relieve en metros y luz que se cuela. */
export const PINTA_A_PARS = PINTA_PARS + /* glsl */`
#define TAU 6.2831853
vec3 pinta() {
  vec3 c = vC.rgb, t = vT; vec2 u = vU; int k = int( vP.x + 0.5 ); float p = vP.z, q = vP.w; gRug = vC.a;
  if ( k == 1 ) {                                                        // cítrico: gajos, membranas, vesículas, lo blanco y la cáscara
    float r = length( u ), a = atan( u.y, u.x ); vec3 blanco = mix( c, vec3( 1.0, 0.985, 0.93 ), 0.80 ); float g, m;
    if ( q < 0.5 ) { float s = a / TAU * p + 0.13 * sin( a * 2.0 ), f = abs( fract( s ) - 0.5 ); m = ( 0.5 - f ) * TAU / p * r; g = 1.0 - suavo( 0.010, 0.032, m ); g = max( g, suavo( 0.13, 0.07, r ) ); float esq = suavo( 0.05, 0.0, 0.5 - f ) * suavo( 0.74, 0.86, r ); g = max( g, esq ); }
    else { g = suavo( 0.09, 0.03, u.x ); a = atan( u.y, u.x + 0.10 ); }
    float ves = ru( vec2( a * 30.0, r * 7.0 + 3.0 * ru( vec2( a * 9.0, r * 3.0 ) ) ) ), fina = ru( vec2( a * 95.0, r * 16.0 ) );
    vec3 pulpa = c * mix( 0.90, 1.16, ves ) * mix( 0.95, 1.07, fina ); pulpa = mix( pulpa, blanco, suavo( 0.66, 0.99, ves ) * 0.22 ); gRug = mix( 0.12, 0.34, fina );
    vec3 x = mix( pulpa, blanco, g ); float al = q < 0.5 ? suavo( 0.835, 0.865, r + 0.012 * ru( vec2( a * 14.0, 1.0 ) ) ) : suavo( 0.86, 0.90, r ); x = mix( x, blanco * 1.0, al ); x = mix( x, t, suavo( 0.935, 0.955, r ) ); gRug = mix( gRug, 0.55, max( g, al ) );
    gB = ( 1.0 - max( g, al ) ) * ( ves * 0.00022 + fina * 0.00007 ); gLuz = x * ( 1.0 - 0.6 * max( g, al ) ) * 0.52; return x;
  }
  if ( k == 2 ) {                                                        // cáscara: poros y brillo; en el listón, la cara de adentro es blanca
    if ( p < 1.5 ) { vec3 s = celdas( vL.xy * 900.0 + vL.zx * 700.0 ); gB = - 0.00010 * suavo( 0.35, 0.0, s.x ); vec3 x = c * ( 0.94 + 0.10 * s.y ); if ( p > 0.5 && ! gl_FrontFacing ) { gRug = 0.8; gB = 0.0; return mix( t, c, 0.18 + 0.2 * ru( vL.xy * 800.0 ) ); } return x; }
    float n = ru( u * vec2( 3.0, 7.0 ) ); gB = 0.00004 * ru( vL.xy * 3000.0 ); return mix( c, t, 0.55 * suavo( 0.3, 0.9, n ) );
  }
  if ( k == 3 ) {                                                        // piña: fibras hacia el corazón y ojos cerca de la cáscara
    float r = q > 0.5 ? 3.0 : length( u ), a = q > 0.5 ? vL.y * 160.0 : atan( u.x, u.y ); float f = ru( vec2( a * 44.0, r * 1.4 ) ), g = ru( vec2( a * 120.0, r * 3.0 ) ), ojo = suavo( 0.34, 0.12, length( vec2( ( fract( a * 5.2 ) - 0.5 ) * 0.9, ( r - p * 0.80 ) * 0.55 ) ) );
    vec3 x = mix( c * 0.90, t, f * 0.75 ); x = mix( x, c * vec3( 0.93, 0.80, 0.55 ), ojo * 0.5 * step( q, 0.5 ) ); x = mix( x, mix( t, vec3( 1.0, 0.97, 0.80 ), 0.5 ), suavo( 1.55, 1.15, r ) * step( q, 0.5 ) ); x *= 0.93 + 0.12 * g; gB = f * 0.0003 + g * 0.0001; gRug = mix( 0.2, 0.42, g ); gLuz = x * 0.5; return x;
  }
  if ( k == 4 ) {                                                        // cáscara de piña: cada ojo con su escama
    float s; vec2 e; if ( p > 0.5 ) { float o = atan( vL.z, vL.x ) / TAU * 13.0, w = vL.y * 57.0; vec2 d = vec2( fract( o + w ), fract( o - w ) ); d = min( d, 1.0 - d ); s = min( d.x, d.y ) * 2.0; s = suavo( 0.0, 1.0, s ); } else { e = vec2( fract( u.x ) - 0.5, u.y - 0.5 ) * 2.0; s = clamp( 1.0 - max( abs( e.x ), abs( e.y ) ), 0.0, 1.0 ); }
    float n = ru( vL.xy * 900.0 ), m = ru( vL.zy * 260.0 ); vec3 x = mix( t * 0.55, c, suavo( 0.08, 0.36, s ) ); x = mix( x, vec3( 0.84, 0.60, 0.16 ), suavo( 0.42, 0.72, s ) * 0.72 * m ); x = mix( x, vec3( 0.30, 0.17, 0.08 ), suavo( 0.84, 0.97, s ) * 0.85 ); gB = n * 0.0004 + ( p > 0.5 ? 0.0016 * suavo( 0.0, 0.5, s ) + 0.0014 * suavo( 0.8, 1.0, s ) : 0.0 ); return x * ( 0.86 + 0.24 * n );
  }
  if ( k == 5 ) {                                                        // hojas: nervadura, dos tonos y revés más pálido
    float v = abs( u.y ), n = ru( vL.xz * 700.0 ); vec3 x = c; float ner;
    if ( p > 2.5 ) { ner = suavo( 0.3, 0.0, abs( fract( v * 5.0 ) - 0.5 ) ) * 0.35; x = mix( c, t, ner + 0.5 * suavo( 0.75, 1.0, v ) ); }
    else { float w = fract( u.x * ( p > 1.5 ? 5.0 : 7.0 ) - v * 1.1 ), d = min( w, 1.0 - w ); ner = max( suavo( 0.07, 0.015, d ) * ( 1.0 - v * 0.6 ), suavo( 0.075, 0.03, v ) ); x = mix( c * ( 0.92 + 0.16 * n ), t, ner * 0.62 ); gB = - ner * 0.0002 + ( p > 0.5 && p < 1.5 ? 0.00035 * suavo( 0.0, 0.5, d ) : 0.0 ); }
    if ( ! gl_FrontFacing ) x = mix( x, vec3( 0.72, 0.80, 0.58 ), 0.25 ); gLuz = x * vec3( 0.8, 1.0, 0.4 ) * 0.16; return x;
  }
  if ( k == 6 ) {                                                        // papel de la sombrilla: varillas, cenefa y flores estampadas
    float a = u.x * p, s = fract( a ), v = u.y, d = min( s, 1.0 - s ); vec3 x = c * ( 0.94 + 0.08 * ru( vL.xz * 1500.0 ) ); float cen = suavo( 0.015, 0.0, abs( v - 0.90 ) - 0.022 ) + suavo( 0.01, 0.0, abs( v - 0.82 ) - 0.006 );
    vec2 f = vec2( ( s - 0.5 ) * v * 3.4, ( v - 0.60 ) * 4.3 ); float ang = atan( f.y, f.x ), rf = length( f ), pet = 0.40 + 0.20 * cos( ang * 5.0 + 1.57 ); float flor = suavo( 0.03, - 0.03, rf - pet ), cen2 = suavo( 0.02, - 0.02, rf - 0.13 ); float hoj = suavo( 0.03, - 0.03, length( ( f - vec2( 0.0, - 0.85 ) ) * vec2( 1.9, 1.0 ) ) - 0.30 );
    x = mix( x, t, clamp( cen, 0.0, 1.0 ) ); x = mix( x, mix( t, vec3( 1.0 ), 0.35 ), flor ); x = mix( x, c * 0.55 + vec3( 0.25, 0.14, 0.0 ), cen2 ); x = mix( x, t * vec3( 0.55, 0.78, 0.42 ), hoj * 0.8 ); x = mix( x, vec3( 0.98, 0.93, 0.80 ), suavo( 0.13, 0.10, v ) ); x *= 1.0 - 0.14 * suavo( 0.035, 0.0, d ); x *= mix( 0.93, 1.03, suavo( 0.0, 0.5, d ) );
    gLuz = x * 0.30; if ( ! gl_FrontFacing ) x *= 0.86; return x;
  }
  if ( k == 7 ) {                                                        // popote de papel: listón en espiral
    float e = fract( u.x * 1.0 - u.y * 0.52 ), s = p > 1.5 ? 1.0 : suavo( 0.0, 0.05, e ) * suavo( 0.42, 0.37, e ); vec3 x = mix( c, t, s ); if ( p > 1.5 ) { float h = fract( u.x - u.y * 0.26 ) * 5.999; int i = int( h ); x = i == 0 ? vec3( 0.91, 0.25, 0.27 ) : i == 1 ? vec3( 0.97, 0.60, 0.16 ) : i == 2 ? vec3( 0.98, 0.84, 0.28 ) : i == 3 ? vec3( 0.38, 0.72, 0.36 ) : i == 4 ? vec3( 0.18, 0.58, 0.82 ) : vec3( 0.52, 0.34, 0.72 ); }
    gB = 0.00005 * suavo( 0.03, 0.0, min( abs( e - 0.40 ), abs( e ) ) ); return x * ( 0.96 + 0.06 * ru( vL.xy * 2400.0 ) );
  }
  if ( k == 8 ) {                                                        // sal, azúcar o chile, grano por grano; se despega por donde uno toma
    float a = atan( vL.z, vL.x ); vec2 g = p > 0.5 ? vL.xy * 900.0 + vL.z * 500.0 : vec2( a * length( vL.xz ), vL.y + length( vL.xz ) * 0.7 ) * 1050.0; vec3 s = celdas( g ), s2 = celdas( g * 2.3 + 7.0 );
    if ( vP.y > 3.5 && vP.y < 4.5 ) { float sorb = mod( vS2.w, 10.0 ), d = abs( mod( a - vS2.z + 3.14159, TAU ) - 3.14159 ), come = suavo( 0.62, 0.30, d ) * clamp( sorb * 0.55, 0.0, 1.0 ); if ( s.y < come * 1.08 ) discard; }
    vec3 x = mix( c, t, step( 0.62, s.y ) * 0.75 ); x *= 0.80 + 0.32 * s.y; x *= mix( 0.66, 1.0, suavo( 0.0, 0.16, s.z ) ); gB = 0.00055 * suavo( 0.6, 0.0, s.x ) + 0.0002 * suavo( 0.6, 0.0, s2.x ); gRug = mix( 0.12, 0.65, s2.y ); return x;
  }
  if ( k == 9 ) {                                                        // espuma, crema, hielo molido, helado
    vec2 g = vL.xz * 1000.0 + vL.y * 900.0 * vec2( 0.7, 1.0 ); vec3 x = c; int e = int( p + 0.5 ); float lado = 1.0 - abs( vNl.y );
    if ( e == 0 ) { vec3 a = celdas( g * 0.55 ), b = celdas( g * 0.17 + 5.0 ); float gr = step( 0.70, b.y ) * suavo( 0.42, 0.34, b.x ); x *= mix( 0.90, 1.02, a.x ); x = mix( x, x * 0.88, gr * suavo( 0.18, 0.40, b.x ) ); gB = 0.00022 * ( 1.0 - a.x ) + gr * 0.0006 * sqrt( max( 0.0, 1.0 - b.x * b.x * 6.0 ) ); }
    else if ( e == 1 ) { vec3 a = celdas( g * 0.9 ); x *= 0.95 + 0.07 * a.x; float bo = length( u ); x = mix( x, x * vec3( 0.86, 0.74, 0.60 ), suavo( 0.90, 1.0, bo ) * 0.35 ); gB = 0.00007 * a.x; }
    else if ( e == 2 ) { vec3 a = celdas( g * 0.30 ), b = celdas( g * 0.75 ); float ar = suavo( 0.0, 0.07, a.z ); x = mix( x * 0.82, x * 1.04, ar ); gB = 0.0007 * sqrt( max( 0.0, 1.0 - a.x * a.x * 1.7 ) ) + 0.00015 * ( 1.0 - b.x ); gRug = 0.28; }
    else if ( e == 3 ) { x *= 0.97 + 0.04 * ru( g * 0.12 ); gB = 0.00006 * ru( g * 0.4 ); }
    else if ( e == 4 ) { vec3 a = celdas( g * 0.62 ); float n = ru( g * 0.10 ); x = mix( x, vec3( 1.0 ), 0.20 * step( 0.72, a.y ) + 0.10 * n ); x *= 0.93 + 0.12 * a.y; gB = 0.00055 * ( 1.0 - a.x ) + 0.0012 * n; gRug = mix( 0.10, 0.5, a.y ); gLuz = x * 0.10; }
    else if ( e == 7 ) { float r = length( u ), n = ru( u * 9.0 ), aro = suavo( 0.80, 0.985, r + 0.07 * n ); vec3 osc = vec3( 0.13, 0.055, 0.022 ); x = mix( osc, c, aro * 0.9 ); vec3 b = celdas( u * 26.0 ); x = mix( x, c * 1.15, step( 0.92, b.y ) * suavo( 0.3, 0.2, b.x ) * suavo( 0.6, 0.9, r ) ); gRug = 0.07; }
    else { vec3 a = celdas( g * 0.24 ); x = mix( x, t, 0.35 * ru( g * 0.14 ) ); x = mix( x, vec3( 0.16, 0.09, 0.05 ), step( 0.988, az1( floor( g * 0.9 ) ) ) * 0.7 ); gB = 0.0005 * ( 1.0 - a.x ) + 0.0004 * ru( g * 0.5 ); }
    return x;
  }
  if ( k == 10 ) {                                                       // arte de leche: hoja o corazón
    float r = length( u ), n = ru( u * 7.0 ) - 0.5; vec3 cafe = mix( vec3( 0.60, 0.35, 0.17 ), vec3( 0.40, 0.20, 0.085 ), suavo( 0.55, 1.0, r ) ); cafe *= 0.92 + 0.16 * ru( u * 24.0 ); float w; vec2 z = u + n * 0.025;
    if ( p < 5.5 ) { float s = z.y * 1.0 + 0.08, ax = abs( z.x ), borde = 0.62 * sqrt( max( 0.0, 1.0 - pow( ( s - 0.02 ) / 0.74, 2.0 ) ) ); float ch = fract( ( s + ax * 0.82 ) * 6.2 + 0.1 ); w = suavo( 0.10, 0.20, ch ) * suavo( 0.78, 0.66, ch ) * suavo( 0.03, - 0.03, ax - borde ); w = max( w, suavo( 0.030, 0.012, ax ) * step( abs( s ), 0.74 ) ); w = max( w, suavo( 0.02, - 0.02, length( vec2( ax - 0.09, ( s - 0.62 ) * 0.9 ) ) - 0.13 ) ); }
    else { vec2 h = vec2( abs( z.x ), z.y + 0.10 ) * 1.55; float f = pow( h.x * h.x + h.y * h.y - 0.36, 3.0 ) - h.x * h.x * h.y * h.y * h.y * 1.9; w = suavo( 0.012, - 0.012, f ); float an = suavo( 0.05, 0.0, abs( length( z ) - 0.80 ) - 0.012 ); w = max( w, an * 0.55 ); }
    gRug = 0.26; vec3 b = celdas( u * 40.0 ); gB = 0.00004 * b.x; return mix( cafe, c, w );
  }
  if ( k == 11 ) { float f = ru( vec2( u.x * 60.0, u.y * 0.9 ) ), g = ru( vec2( u.x * 170.0, u.y * 2.0 ) ); gB = f * 0.00025 + g * 0.0001; return mix( t, c, 0.25 + 0.75 * f ) * ( 0.84 + 0.28 * g ); }
  if ( k == 12 ) {                                                       // barro: poroso, con su cenefa pintada
    float n = ru( vL.xy * 500.0 + vL.z * 300.0 ), m = ru3( vL * 70.0 ), a = atan( vL.z, vL.x ); vec3 x = mix( t, c, 0.45 + 0.55 * m ) * ( 0.88 + 0.22 * n ); if ( q < 0.5 ) { float y = u.y - 4.6, on = abs( y - 0.28 * sin( a * 9.0 ) ); float d = suavo( 0.10, 0.06, on ) + suavo( 0.17, 0.13, length( vec2( ( fract( a * 9.0 / TAU + 0.25 ) - 0.5 ) * 2.7, y ) ) ) + suavo( 0.05, 0.03, abs( abs( y ) - 0.62 ) ); x = mix( x, vec3( 0.95, 0.89, 0.76 ), clamp( d, 0.0, 1.0 ) * ( 0.75 + 0.25 * n ) * step( 7.0, vM.y * 100.0 ) ); } gB = n * 0.00012; return x;
  }
  if ( k == 13 ) { gMet = 1.0; vec2 g = vec2( atan( vL.z, vL.x ) * length( vL.xz ), vL.y ); if ( p > 0.5 && q < 0.5 ) { vec3 s = celdas( g * 170.0 ); gB = 0.0008 * s.x * s.x * suavo( 0.0, 0.25, s.z ); } vec3 x = c * ( 0.95 + 0.07 * ru( g * vec2( 90.0, 2200.0 ) ) ); vec4 par = deTipo( 65, vS.z ); if ( par.w > 0.5 && q < 0.5 && vL.y < vM.z + 0.004 ) { vec2 d = gotas( g, par.w * 0.5 ); gB += d.x * 0.6; x = mix( x, x * 0.86 + 0.08, 1.0 - d.y ); gRug = mix( 0.46, 0.2, d.y ); gMet = mix( 0.75, 0.55, d.y ); } return x; }
  if ( k == 14 ) {                                                       // coco tierno (verde, con la tapa rebanada) o jícara labrada
    float a = atan( vL.z, vL.x ), y = u.y, n = ru( vec2( a * 22.0, y * 0.5 ) ), g = ru( vL.xy * 700.0 );
    if ( p > 0.5 ) { float s = abs( sin( a * 12.0 ) ) , f = suavo( 0.12, 0.05, abs( y - 1.9 - 0.42 * s ) ) + suavo( 0.05, 0.02, abs( y - 1.35 ) ) + suavo( 0.05, 0.02, abs( y - 3.0 ) ); return mix( c * ( 0.8 + 0.4 * n ), t, clamp( f, 0.0, 1.0 ) * 0.85 ); }
    float corte = suavo( 9.1, 9.5, y + 0.7 * abs( sin( a * 4.0 + 0.6 ) ) ); vec3 x = mix( c, c * vec3( 0.72, 0.82, 0.7 ), n ); x = mix( x, vec3( 0.70, 0.62, 0.30 ), 0.3 * suavo( 0.6, 0.9, ru( vec2( a * 3.0, y * 0.4 ) ) ) ); x = mix( x, t * ( 0.90 + 0.13 * ru( vec2( a * 70.0, y * 1.2 ) ) ), corte ); gRug = mix( 0.42, 0.82, corte ); gB = corte * 0.0003 * ru( vec2( a * 70.0, y * 1.2 ) ) + 0.00006 * g; return x;
  }
  if ( k == 15 ) {                                                       // fresa: semillas hundidas
    vec2 g = vec2( u.x * 13.0, u.y * 10.0 ); g.x += 0.5 * mod( floor( g.y ), 2.0 ); vec2 f = fract( g ) - 0.5; float d = length( f * vec2( 1.0, 0.62 ) ), s = suavo( 0.11, 0.07, d ), h = suavo( 0.26, 0.10, d ); vec3 x = mix( c, vec3( 0.97, 0.72, 0.55 ), suavo( 0.86, 1.0, u.y ) * 0.7 ); x *= 0.88 + 0.2 * ru( g * 2.0 ); x = mix( x, x * 0.72, h * ( 1.0 - s ) ); x = mix( x, t, s ); gB = - 0.0007 * h + 0.0004 * s; gLuz = c * 0.10; return x;
  }
  if ( k == 16 ) { float r = length( u ), n = ru( u * 34.0 ) * 0.55 + ru( u * 90.0 ) * 0.45, g = ru( u * 4.0 ); if ( n + 0.35 * ( g - 0.5 ) - 0.75 * r * r * r < p ) discard; return mix( c, t, ru( u * 60.0 ) ); }
  if ( k == 17 ) {                                                       // servilleta de lino con su deshilado
    vec2 w = u * 150.0; float te = 0.5 + 0.5 * sin( w.x * 3.14 ) * sin( w.y * 3.14 ), m = max( abs( u.x ), abs( u.y ) ); vec3 x = c * ( 0.93 + 0.08 * te ) * ( 0.96 + 0.06 * ru( u * vec2( 60.0, 4.0 ) ) ); x = mix( x, t, suavo( 0.012, 0.004, abs( m - 0.86 ) ) ); vec2 e = u - vec2( 0.60 ); float r = length( e ), a = atan( e.y, e.x ), pa = suavo( 0.012, 0.0, abs( r - 0.17 * abs( cos( a * 2.5 ) ) - 0.02 ) - 0.008 ); x = mix( x, t, pa * 0.9 ); gB = te * 0.00006; return x;
  }
  if ( k == 18 ) {                                                       // portavasos de corcho con el sol grabado
    float r = length( u ), a = atan( u.y, u.x ), n = ru( u * 26.0 ), m = ru( u * 70.0 ); vec3 x = c * ( 0.80 + 0.32 * n ); x = mix( x, c * 0.5, step( 0.80, m ) * 0.5 ); float d = suavo( 0.012, 0.004, abs( r - 0.90 ) ) + suavo( 0.010, 0.003, abs( r - 0.84 ) ) + suavo( 0.02, 0.0, r - 0.52 - 0.20 * pow( abs( cos( a * 6.0 ) ), 3.0 ) ) * suavo( 0.42, 0.45, r ) + suavo( 0.012, 0.004, abs( r - 0.38 ) ); x = mix( x, t, clamp( d, 0.0, 1.0 ) * 0.86 ); gB = - 0.0002 * clamp( d, 0.0, 1.0 ) + n * 0.00012; return x;
  }
  if ( k == 19 ) { float v = abs( u.y ), ve = ru( vec2( u.y * 16.0, u.x * 1.4 ) ); vec3 x = mix( t, c, suavo( 0.0, 0.55, u.x + 0.25 * ( 1.0 - v ) - 0.12 + 0.25 * ( ve - 0.5 ) ) ); x = mix( x, t, suavo( 0.55, 0.9, ve ) * 0.30 * ( 1.0 - u.x * 0.6 ) ); gB = ve * 0.00016; gLuz = x * 0.26; return x; }
  if ( k == 20 ) {                                                       // rodajas y rebanadas
    float r = length( u ), a = atan( u.y, u.x ), n = ru( vL.xy * 1300.0 + vL.z * 700.0 ); vec3 x = c * ( 0.92 + 0.14 * n ); int e = int( p + 0.5 ); gRug = 0.2 + 0.25 * n; gB = n * 0.00008;
    if ( e == 1 ) { float s = suavo( 0.55, 0.40, r ); x = mix( x, vec3( 0.90, 0.94, 0.70 ), s * 0.6 ); vec2 g = vec2( a / TAU * 15.0, ( r - 0.36 ) * 5.0 ); vec2 f = vec2( fract( g.x ) - 0.5, g.y ); x = mix( x, vec3( 0.96, 0.95, 0.80 ), suavo( 0.34, 0.22, length( f * vec2( 1.0, 1.3 ) ) ) * 0.9 ); x = mix( x, t, suavo( 0.90, 0.95, r ) ); }
    else if ( e == 2 ) { float v = abs( u.y ); vec2 f = vec2( fract( u.x * 2.3 + step( 0.0, u.y ) * 0.5 ) - 0.5, ( v - 0.17 ) * 2.2 ); x = mix( x, vec3( 0.93, 0.95, 0.76 ), suavo( 0.42, 0.2, v ) * 0.6 ); x = mix( x, vec3( 0.98, 0.96, 0.84 ), suavo( 0.24, 0.14, length( f * vec2( 0.7, 1.2 ) ) ) ); x = mix( x, vec3( 0.56, 0.72, 0.30 ), suavo( 0.74, 0.86, v ) ); x = mix( x, t, suavo( 0.88, 0.93, v ) ); gLuz = x * 0.2; }
    else if ( e == 3 ) { float f = ru( vec2( u.x * 3.0, u.y * 28.0 ) ); x *= 0.92 + 0.14 * f; gB += f * 0.0002; gLuz = x * 0.2; }
    else if ( e == 4 ) { float f = ru( vec2( u.x * 5.0, u.y * 20.0 ) ); x = mix( vec3( 0.78, 0.20, 0.14 ), x, suavo( 0.02, 0.36, u.x + 0.16 * ( f - 0.5 ) ) ); gLuz = x * 0.18; }
    else if ( e == 5 ) { vec3 s = celdas( u * 8.5 ); float an = suavo( 0.68, 0.60, r ); x = mix( mix( c, vec3( 0.98, 0.82, 0.70 ), 0.55 ), x, an ); x = mix( x, vec3( 0.95, 0.85, 0.62 ), suavo( 0.24, 0.16, s.x ) * step( 0.25, s.y ) * an * suavo( 0.10, 0.2, r ) ); x = mix( x, t, suavo( 0.93, 0.97, r ) ); }
    else { float s = 0.5 + 0.5 * cos( a * 3.0 ); x = mix( x, vec3( 0.93, 0.80, 0.50 ), suavo( 0.42, 0.30, r + 0.10 * s ) ); vec2 f = vec2( ( fract( a / TAU * 3.0 ) - 0.5 ) * 2.0 * r * 2.4, r - 0.20 ); x = mix( x, vec3( 0.18, 0.12, 0.07 ), suavo( 0.05, 0.03, length( vec2( fract( a / TAU * 9.0 ) - 0.5, ( r - 0.22 ) * 6.0 ) * 0.25 ) ) * 0.9 ); }
    return x;
  }
  if ( k == 21 ) { float r = q > 0.5 ? ( u.x < p ? u.x : u.x < p * 2.012 ? p : p * 3.012 - u.x ) : length( u ), n = ru( vL.xy * 900.0 ), g = ru( vL.xy * 220.0 ); float z = r / p; vec3 x = c * ( 0.86 + 0.22 * n ) * ( 0.92 + 0.14 * g ); x = mix( x, vec3( 0.97, 0.60, 0.56 ), suavo( 0.74, 0.84, z ) ); x = mix( x, vec3( 0.93, 0.96, 0.82 ), suavo( 0.84, 0.88, z ) ); x = mix( x, vec3( 0.68, 0.82, 0.44 ), suavo( 0.915, 0.94, z ) ); x = mix( x, t, suavo( 0.95, 0.965, z ) );
    if ( q > 0.5 && z > 0.99 ) { float f = suavo( 0.35, 0.6, ru( vec2( u.x * 2.2 + 0.6 * ru( vec2( u.y * 4.0, u.x ) ), 1.0 ) ) ); x = mix( t * 0.55, vec3( 0.55, 0.74, 0.36 ), f ); gRug = 0.3; } else if ( q < 0.5 ) { vec2 f = vec2( atan( u.x, - u.y ) * 9.0, r * 1.35 ); vec2 i = floor( f ), d = fract( f ) - 0.5; float s = step( 0.55, az1( i ) ) * suavo( 0.26, 0.20, length( d * vec2( 1.0 + 0.5, 0.95 ) ) ) * step( 0.36, z ) * step( z, 0.72 ); x = mix( x, vec3( 0.07, 0.04, 0.03 ), s ); gB = s * 0.0005; } gB += n * 0.0002; gLuz = x * 0.14; return x; }
  if ( k == 22 ) { float r = length( u ); vec3 s = celdas( u * 5.0 ); vec3 x = mix( c * 0.72, c * 1.12, s.x ); x = mix( x, vec3( 0.96, 0.86, 0.80 ), suavo( 0.84, 0.90, r ) ); gRug = r > 0.86 ? 0.7 : 0.06; gB = r < 0.86 ? 0.0012 * ( 1.0 - s.x ) : 0.0; gLuz = r < 0.86 ? x * 0.22 : vec3( 0.0 ); return x; }
  if ( k == 23 ) { vec3 x = c; float y = vL.y + vQ.y * 0.0; if ( q < 0.5 && ( abs( u.y - vM.y * 100.0 + 0.10 ) < 0.07 || abs( u.y - 1.34 ) < 0.03 && length( vL.xz ) > 0.052 ) ) { gMet = 1.0; gRug = 0.22; x = vec3( 0.86, 0.68, 0.36 ); } return x; }
  if ( k == 24 ) { float h = u.x, n = ru3( vL * 260.0 ), v = ru( vec2( atan( vL.z, vL.x ) * 9.0, vL.y * 30.0 ) ); vec3 x = mix( t, c, suavo( - 0.35, 0.22, h ) ); x = mix( x, c * 1.25 + 0.08, suavo( 0.35, 0.8, h ) * 0.55 ); x = mix( x, mix( c, vec3( 0.72, 0.60, 0.36 ), 0.45 ), suavo( 0.62, 0.9, v ) * 0.4 ); return x * ( 0.92 + 0.12 * n ); }
  if ( k == 25 ) { bool pop = vP.y > 4.5; float a = pop ? u.x * TAU : atan( vL.z, vL.x ), y = pop ? u.y : u.y, f = ru( vec2( a * 26.0, y * 0.35 ) ), g = ru( vec2( a * 5.0, y * 0.25 ) ); vec3 x = mix( c, c * 0.80, f ); x = mix( x, t, g * 0.45 ); float nu = pop ? abs( fract( y / 8.4 + 0.35 ) - 0.5 ) * 8.4 : abs( y - 2.0 ); x = mix( x, vec3( 0.42, 0.30, 0.14 ), suavo( 0.22, 0.04, nu ) * 0.6 ); if ( ! pop ) x = mix( x, vec3( 0.86, 0.80, 0.52 ), suavo( 0.9, 0.35, nu ) * 0.35 ); gB = f * 0.00005; return x; }
  if ( k == 26 ) { vec2 g = p > 0.5 ? u * vec2( 0.22, 3.0 ) : vec2( vL.y * 40.0, vL.x * 2500.0 ); float f = ru( g + 1.6 * ru( g * 0.4 ) ), h = ru( g * vec2( 1.0, 5.0 ) ); gB = f * 0.00005; return mix( t, c, 0.2 + 0.8 * f ) * ( 0.90 + 0.18 * h ); }
  gLuz = c * 0.02; return c;
}`;
export const PINTA_A = /* glsl */`vec3 gC = pinta(); diffuseColor.rgb = aLineal( clamp( gC, 0.0, 1.0 ) ); gLuz = aLineal( clamp( gLuz, 0.0, 1.0 ) );`;
export const RUGOSO = 'float roughnessFactor = gRug;', METALICO = 'float metalnessFactor = gMet;';
export const RELIEVE_A = 'if ( vP.x > 0.5 && ( vP.x < 1.5 || vP.x > 2.5 && vP.x < 3.5 || vP.x > 4.5 && vP.x < 6.5 || vP.x > 18.5 && vP.x < 22.5 ) ) normal = normalize( normal + 0.75 * ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz );   // lo delgado se ilumina parejo por los dos lados\nnormal = inclina( normal, - vViewPosition, gB, faceDirection );';
/** Lo delgado (gajos, pétalos, papel) deja pasar un poco de la luz que le llega. */
export const FINAL_A = 'outgoingLight += gLuz * ( reflectedLight.directDiffuse + reflectedLight.indirectDiffuse ) / max( diffuseColor.rgb, vec3( 0.03 ) );\n#include <opaque_fragment>';

/** Lo transparente. Sale con el color ya multiplicado por su opacidad: así el brillo del vidrio se suma entero aunque el vidrio casi no tape. */
export const PINTA_B_PARS = PINTA_PARS + /* glsl */`
int gK; vec3 gV, gTinte = vec3( 1.0 ), gMas = vec3( 0.0 ); float gFres = 0.0, gRefr = 0.0, gEsp = 1.0; vec4 gPar, gPar2;
vec3 alrededor( vec3 d, float r ) {
  #ifdef ENVMAP_TYPE_PMREM
    vec3 c = textureLod( envMap, envMapRotation * transformDirectionByInverseViewMatrix( d, viewMatrix ), roughnessToMip( r ) ).rgb * envMapIntensity;
    #ifdef CON_TECHO
      c *= techoLuz * techoLuz;
    #endif
    return c;
  #else
    return vec3( 0.0 );
  #endif
}
/** Color del líquido cuando la luz cruza la fracción f del vaso. */
vec3 tinte( vec3 c, float f, float turbio ) { return mix( pow( c, vec3( 0.72 + 0.66 * f ) ), c, turbio ); }
void prepara() {
  gK = int( vP.x + 0.5 ); gV = normalize( vOjo - vL ); gPar = deTipo( 65, vS.z ); gPar2 = deTipo( 66, vS.z ); float r = length( vL.xz ), ang = atan( vL.z, vL.x ), Rm = vQ.z, sup = vS.x - dot( vS2.xy, vL.xz ), hor = max( length( gV.xz ), 0.001 ); vec3 col; gRug = vC.a;
  if ( gK == 0 ) {                                                        // sombra de contacto y la luz de color que el vaso deja en la mesa
    if ( vS2.w > 9.5 ) discard; float d = length( vU ); gA = 0.46 * suavo( 1.0, 0.0, max( d - vP.z, 0.0 ) / ( 1.0 - vP.z ) ) * suavo( 1.0, 0.86, d ); gA *= gA * 1.7; vec2 o = vU - vec2( - 0.30, 0.20 ); float m = exp( - dot( o, o ) * 13.0 ) + 0.5 * exp( - dot( vU, vU ) * 26.0 ); m *= 0.75 + 0.5 * ru( vU * 7.0 + vS.w * 9.0 ); gMas = vP.w * m * mix( vec3( 0.30 ), pow( capa( mix( vM.x, vS.x, 0.4 ), vS.z, vM ), vec3( 0.7 ) ), sqrt( gPar.x ) ) * ( 1.0 - 0.75 * gPar.y ) * 0.36 * suavo( 0.0, 0.25, vS.y + 0.1 ); gTinte = vec3( 1.0 ); gEsp = 0.0; return;
  }
  if ( gK == 2 || gK == 3 ) {
    float y = clamp( vL.y, vM.x, vM.y ), Rr = hueco( y, vS.z, vM ), vel = 0.0030 * ( ru( vec2( ang * 2.4, y * 190.0 ) ) - 0.5 ) + 0.0022 * ( ru( vec2( ang * 6.0 + 4.0, y * 90.0 ) ) - 0.5 ), f; float cu;
    if ( gK == 2 ) { cu = max( dot( gV.xz / hor, normalize( vL.xz + 1e-6 ) ), 0.0 ); float cruza = 2.0 * Rr * cu / hor, baja = gV.y > 0.02 ? ( y - vM.x + 0.004 ) / gV.y : 1.0; f = min( cruza, baja + 0.01 ) / ( 2.0 * Rm ); f = mix( f, sqrt( clamp( f, 0.0, 1.0 ) ), 0.7 ); }
    else { cu = 1.0; f = vP.z > 0.5 ? 0.25 : min( ( vS.x - vM.x ) / max( gV.y, 0.05 ), 2.0 * Rr / hor ) / ( 2.0 * Rm ); f = mix( clamp( f, 0.0, 1.6 ), 1.0, 0.25 * gPar.y ); }
    if ( gPar.y < 0.6 ) y -= vel * 0.0; col = capa( y + vel * ( 1.0 - gPar.y * 0.4 ) - ( gK == 3 && vP.z < 0.5 ? min( 0.004, ( vS.x - vM.x ) * 0.2 ) : 0.0 ), vS.z, vM ); gA = 1.0 - pow( 1.0 - min( gPar.x, 0.9985 ), f * mix( 1.0, 1.9, gPar.y ) ); gTinte = tinte( col, f, gPar.y ); float claro = 1.0 - gPar.y;
    if ( gK == 2 ) {
      float fondo = exp( - ( y - vM.x ) / 0.007 ); gTinte = mix( gTinte, pow( col, vec3( 0.55 ) ) * 1.25, fondo * claro * 0.65 ); gTinte *= mix( 1.0, 0.78, claro * suavo( 0.42, 0.05, cu ) ); gA = min( 1.0, gA + 0.10 * claro * suavo( 0.35, 0.0, cu ) );
      vec2 g = vec2( ang * Rr, y );
      if ( gPar.y > 0.4 ) { vec3 s = celdas( g * 420.0 ); gTinte *= 0.965 + 0.06 * s.y; gTinte = mix( gTinte, gTinte * 1.12, ( gPar.y - 0.4 ) * suavo( 0.5, 0.9, ru( g * 120.0 ) ) * 0.5 ); }
      if ( gPar.z > 0.01 ) {                                               // burbujas: hilos que suben y las que se quedan pegadas al vidrio
        vec2 p = g * vec2( 330.0, 210.0 ); float hilo = az1( vec2( floor( p.x ), 5.0 ) ); p.y -= uHora * ( 3.0 + 4.0 * hilo ); vec2 i = floor( p ), h = az2( i ); float hay = step( 1.0 - 0.62 * gPar.z * step( 0.45, hilo ), h.y ), t = mix( 0.10, 0.22, h.x ) * mix( 0.6, 1.4, ( y - vM.x ) / max( 0.001, vS.x - vM.x ) ); float d = length( ( fract( p ) - 0.5 - ( h - 0.5 ) * 0.4 ) * vec2( 1.0, 1.5 ) ) / t, b = hay * suavo( 1.0, 0.72, d ); gMas += b * ( 0.10 + 0.55 * suavo( 0.55, 0.9, d ) ) * mix( vec3( 1.0 ), sqrt( col ), 0.5 ) * 0.55;
        vec2 e = g * 380.0; vec2 j = floor( e ), k = az2( j + 9.0 ); float dd = length( fract( e ) - 0.5 - ( k - 0.5 ) * 0.5 ) / 0.17, bb = step( 1.0 - 0.24 * gPar.z, k.y ) * suavo( 1.0, 0.75, dd ); gMas += bb * ( 0.08 + 0.5 * suavo( 0.5, 0.95, dd ) ) * sqrt( col ) * 0.5;
      }
      if ( gPar2.w > 1.5 ) { vec2 e = g * 300.0; vec2 k = az2( floor( e ) ); float d = length( ( fract( e ) - 0.5 - ( k - 0.5 ) * 0.4 ) * vec2( 1.0, 1.5 ) ); float s = step( 0.72, k.y ); gTinte = mix( gTinte, vec3( 0.03, 0.025, 0.022 ), s * suavo( 0.24, 0.18, d ) ); gA = max( gA, s * suavo( 0.24, 0.18, d ) * 0.95 ); }
      else if ( gPar2.w > 0.5 ) { vec2 e = g * 900.0; vec2 k = az2( floor( e ) ); float s = step( 0.90, k.x ) * pow( 0.5 + 0.5 * sin( uHora * ( 1.0 + 3.0 * k.y ) + k.y * 60.0 + dot( gV, vec3( 40.0 ) ) ), 6.0 ) * suavo( 0.42, 0.2, length( fract( e ) - 0.5 ) ); gMas += s * vec3( 0.95, 0.93, 1.0 ) * 0.9; }
      gRefr = 0.24 * claro * ( 0.35 + 0.65 * gA ); gEsp = 0.12;
    } else {
      float orilla = suavo( 0.90, 1.0, r / max( Rr, 1e-4 ) ); if ( vP.z > 0.5 ) { gA = mix( 0.16, 0.40, gPar.x ) + 0.3 * orilla; gTinte = pow( col, vec3( 0.6 ) ); gRefr = 0.3; gEsp = 0.6; } else { gTinte = mix( gTinte, pow( col, vec3( 0.55 ) ) * 1.1, orilla * claro * 0.8 ); gRefr = 0.12 * claro; if ( gPar2.z > 0.5 && gPar2.z < 1.5 ) gB = 0.0; if ( gPar2.y > 90.0 ) { vec3 s = celdas( vL.xz * 420.0 ); gMas += suavo( 0.6, 0.95, r / Rr ) * step( 0.5, s.y ) * suavo( 0.36, 0.28, s.x ) * suavo( 0.16, 0.26, s.x ) * 0.35; } }
      gB = 0.00010 * ru( vL.xz * 160.0 + uHora * 0.35 ); gRug = mix( 0.05, 0.14, gPar.y ); gEsp = vP.z > 0.5 ? 0.3 : 0.55;
    }
    return;
  }
  if ( gK == 4 ) {                                                        // hielo: canto blanco, centro limpio, grietas y burbujitas congeladas
    float d = sup - vL.y, hun = suavo( - 0.0006, 0.0012, d ), e = max( abs( vU.x ), abs( vU.y ) ); vec3 p = vHielo * 100.0, semi = vT * 7.0; float canto = suavo( 0.72, 0.97, e ); float fr = pow( 1.0 - abs( dot( normalize( vNl ), gV ) ), 2.2 );
    vec3 n1 = normalize( vT - 0.45 ), n2 = normalize( vT.zxy - 0.55 ); float on = ru3( p * 1.7 + semi ) - 0.5, g1 = abs( dot( p, n1 ) + on * 0.8 + 0.2 ), g2 = abs( dot( p, n2 ) + on * 0.6 - 0.35 ); float gr = suavo( 0.05, 0.0, g1 ) * suavo( 0.45, 0.75, ru3( p * 1.1 + semi.yzx ) ) + suavo( 0.035, 0.0, g2 ) * suavo( 0.5, 0.8, ru3( p * 1.4 + semi ) ); float nub = suavo( 1.0, 0.1, length( p ) * 0.95 ) * suavo( 0.42, 0.8, ru3( p * 3.2 + semi ) ); vec2 bu = az2( floor( p.xy * 7.0 + semi.xy ) ); float bur = step( 0.90, bu.x ) * suavo( 0.34, 0.2, length( fract( p.xy * 7.0 + semi.xy ) - 0.5 ) ) * suavo( 1.25, 0.6, length( p ) );
    float bl = clamp( canto * 0.46 + gr * 0.55 + nub * 0.40 + bur * 0.5, 0.0, 1.0 ); float y = clamp( vL.y, vM.x, vS.x ); col = capa( y, vS.z, vM ); float tapa = 1.0 - pow( 1.0 - min( gPar.x, 0.9985 ), clamp( d / max( abs( gV.y ), 0.12 ), 0.0, 0.6 * Rm ) / ( 2.0 * Rm ) * mix( 0.9, 2.6, gPar.y ) );
    gTinte = mix( vec3( 0.90, 0.95, 0.97 ), vec3( 1.0 ), bl ); vec3 mo = mix( gTinte, pow( col, vec3( 0.6 ) ), 0.35 + 0.45 * sqrt( gPar.x ) ); gTinte = mix( gTinte, mo, hun ); gA = mix( 0.10 + 0.32 * fr, 0.92, bl ); gA = mix( gA, ( 0.07 + 0.34 * fr + 0.78 * bl ) * ( 1.0 - tapa ), hun ); gRefr = mix( 0.26, 0.20 * ( 1.0 - tapa ), hun ); gEsp = mix( 0.9, 0.40 * ( 1.0 - tapa ), hun ); gB = 0.00035 * ru3( p * 1.3 + semi ); gRug = mix( 0.04, 0.35, gr ); return;
  }
  if ( gK == 7 ) { float cu = floor( vU.x / 2.9 ), x = vU.x - cu * 3.0, y = vU.y; vec2 g = vec2( x * 2.2 + 0.5 * sin( y * 5.0 - uHora * 0.9 + cu ), y * 2.1 - uHora * 0.42 ); float n = ru( g * 1.6 + cu * 9.0 ) * 0.6 + ru( g * 3.7 ) * 0.4; float s = suavo( 0.48, 0.86, n ) * suavo( 0.0, 0.16, y ) * suavo( 1.0, 0.2, y ) * suavo( 0.5, 0.12, abs( x - 0.5 + 0.10 * sin( y * 6.0 - uHora * 0.7 ) ) ); gA = s * 0.30 * suavo( 0.0, 0.3, vS.y ); gTinte = vec3( 0.96 ); gEsp = 0.0; return; }
  // vidrio: casi nada de frente, brillante de canto; con gotas si está helado y con las huellas de lo que ya se tomó
  vec3 n = normalize( vNl ); float nv = abs( dot( n, gV ) ); gFres = pow( 1.0 - nv, 3.0 ); bool copa = vL.y > vM.x - 0.002, lleno = vL.y < sup && copa && r > 0.004; vec3 tin = vec3( 0.93, 0.97, 0.965 ); gA = 0.022 + 0.46 * gFres; tin = mix( tin, vec3( 0.20, 0.25, 0.25 ), suavo( 0.18, 0.75, gFres ) * 0.8 ); gRefr = 0.05 + 0.25 * gFres; gRug = 0.03; gEsp = ( lleno ? 0.22 : 0.45 ) + 0.6 * gFres;
  if ( gK == 5 ) { col = capa( vM.x, vS.z, vM ); tin = mix( vec3( 0.95 ), pow( col, vec3( 0.55 ) ), 0.6 * sqrt( gPar.x ) ); tin = pow( col, vec3( 0.75 ) ) * 1.15; gA = 0.10 + 0.22 * sqrt( gPar.x ) * suavo( 0.0, 0.2, vS.y ); gRefr = 0.15; gEsp = 0.10; gTinte = tin; return; }
  if ( gK == 6 ) { gA = 0.30 + 0.4 * gFres; gRefr = 0.45; gEsp = 1.5; gTinte = tin; return; }
  if ( vP.z > 0.5 && vL.y > vT.x * 0.25 && vL.y < vT.y * 0.25 ) { float a = ang * vP.z / 6.2831853, s = abs( fract( a ) - 0.5 ) * 2.0; gB = 0.0016 * sqrt( max( 0.0, 1.0 - s * s * 0.96 ) ) * suavo( 0.0, 0.004, vL.y - vT.x * 0.25 ) * suavo( 0.0, 0.004, vT.y * 0.25 - vL.y ); float ar = suavo( 0.86, 1.0, s ); gA += ar * 0.10; gRefr += ar * 0.25; }
  if ( vP.w > 1.5 ) { gA += 0.10; gRefr = 0.35; }
  if ( vP.w < 0.5 && vL.y < vM.x ) { col = capa( vM.x, vS.z, vM ); tin = mix( tin, pow( col, vec3( 0.55 ) ), 0.5 * sqrt( gPar.x ) * vS.y ); gA += 0.10; gRefr += 0.40; float an = suavo( 0.0012, 0.0, abs( vL.y - vM.x * 0.55 ) ); gMas += an * 0.05; }
  vec2 g = vec2( ang * r, vL.y );
  if ( gPar.w > 0.4 && copa && vL.y < vM.z + 0.006 && vP.w < 1.5 ) { float ba = suavo( vM.z + 0.006, vM.z - 0.004, vL.y ) * mix( 0.45, 1.0, suavo( 0.02, - 0.004, vL.y - sup ) ); vec2 d = gotas( g, gPar.w * ba ); gB += d.x; float vaho = ba * ( 0.010 + 0.030 * ru( g * 60.0 ) ) * min( gPar.w, 2.0 ) * ( gPar.w > 1.5 ? 2.6 : 1.0 ); gA += vaho * ( 1.0 - d.y ); gA += d.y * 0.05; gRug = mix( 0.03 + vaho, 0.16, d.y ); gEsp *= mix( 0.8, 0.55, d.y ); if ( gPar.w > 1.5 ) { float es = suavo( 0.35, 0.75, ru( g * 300.0 ) + 0.5 * ru( g * 60.0 ) - 0.25 ) * suavo( 0.0, 0.03, vL.y ) ; gA += es * 0.30; gRug = 0.3; } }
  if ( copa && ! lleno && vL.y < vM.z + 0.004 && vS.y < 0.995 && vP.w < 1.5 ) {                                                  // lo que quedó pegado por dentro
    float al = ( vL.y - sup ), v = 1.0 - suavo( vM.z - 0.002, vM.z + 0.004, vL.y ); col = capa( min( vL.y, vM.z ), vS.z, vM );
    if ( gPar2.x > 0.003 ) { vec3 fo = deTipo( 68, vS.z ).rgb; vec3 s = celdas( g * vec2( 120.0, 150.0 ) + vS.w * 11.0 ); float an = ru( vec2( ang * 3.0, vL.y * 95.0 + vS.w * 5.0 ) ), e = suavo( 0.50, 0.64, an + 0.16 * ru( g * 330.0 ) - 0.06 * gPar.y ) * suavo( 0.05, 0.14, s.z + 0.5 * ( an - 0.5 ) ) * v; gTinte = mix( tin, fo, e ); tin = gTinte; gA = mix( gA, 0.72, e * mix( 0.9, 0.45, clamp( al * 9.0, 0.0, 1.0 ) ) ); }
    else { float x = ang * r * 260.0, c0 = az1( vec2( floor( x ), vS.w * 7.0 ) ), hi = suavo( 0.5, 0.1, abs( fract( x ) - 0.5 + 0.2 * sin( vL.y * 200.0 + c0 * 9.0 ) ) ) * step( 0.55, c0 ) * suavo( 0.0, 0.03, vM.z - vL.y ) * suavo( 0.0, 0.004, al ); float pe = ( 0.10 + 0.5 * gPar.y ) * sqrt( gPar.x ) * suavo( 0.022 + 0.03 * gPar.y, 0.0, al + 0.006 * ru( g * 140.0 ) ); tin = mix( tin, pow( col, vec3( 0.7 ) ), clamp( pe * 2.0 + hi, 0.0, 1.0 ) ); gA += ( pe * 0.55 + hi * 0.10 * sqrt( gPar.x ) ) * v; gB += hi * 0.00012; }
  }
  gTinte = tin;
}`;
export const PINTA_B = 'prepara(); diffuseColor.rgb = gTinte;';
export const RELIEVE_B = /* glsl */`
if ( gK == 2 ) normal = normalize( mix( normal, normalize( ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz * 0.55 + normalize( vViewPosition ) * 0.75 ), 0.72 ) );
else if ( gK == 7 || gK == 0 ) normal = normalize( ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz );
if ( gK == 1 && dot( normal, vViewPosition ) < 0.0 ) normal = - normal;
if ( gB != 0.0 || gK == 1 || gK == 4 ) normal = inclina( normal, - vViewPosition, gB, 1.0 );`;
export const FINAL_B = /* glsl */`
{ vec3 luz = ( reflectedLight.directDiffuse + reflectedLight.indirectDiffuse ) / max( gTinte, vec3( 0.02 ) ); vec3 v = normalize( vViewPosition ), rf = refract( - v, normal, gK == 4 ? 0.90 : 0.78 ); vec3 cr = gRefr > 0.0 ? alrededor( rf, gK == 4 ? 0.10 : gK == 2 ? 0.55 : 0.2 ) : vec3( 0.0 );
  vec3 cuerpo = gTinte * luz; cuerpo = mix( cuerpo, gTinte * cr * 0.9 + cuerpo * 0.35, clamp( gRefr, 0.0, 0.85 ) );
  if ( gK == 0 ) {
    #ifdef TONE_MAPPING
      gl_FragColor = vec4( gMas * luz / max( gA, 0.05 ), gA );
    #else
      gl_FragColor = vec4( gMas * luz, gA );
    #endif
  }
  else { float a = clamp( gA, 0.0, 1.0 ); vec3 es = totalSpecular * gEsp; if ( gK == 1 || gK == 6 || gK == 5 ) es += cr * gTinte * gFres * 0.18; vec3 su = es + gMas * luz;
    #ifdef TONE_MAPPING
      float lu = max( su.r, max( su.g, su.b ) ), a2 = 1.0 - ( 1.0 - a ) * ( 1.0 - lu / ( lu + 0.8 ) ); gl_FragColor = vec4( ( cuerpo * a + su ) / max( a2, 0.004 ), a2 );      // directo a la pantalla (calidad baja): ahí los colores ya van comprimidos y sumar brillo lo velaría todo
    #else
      gl_FragColor = vec4( cuerpo * a + su, clamp( a + max( es.r, max( es.g, es.b ) ) * 0.15, 0.0, 1.0 ) );
    #endif
  }
}`;
export const CIERRA_B = '#ifdef TONE_MAPPING\ngl_FragColor.rgb *= gl_FragColor.a;\n#endif';
