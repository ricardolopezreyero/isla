// RLR · Isla La Encantada — Ricardo López Reyero
// Techos: la luz del cielo no atraviesa losas. Cada edificio declara aquí sus volúmenes techados (marco del modelo:
// x derecha, y frente, z arriba) y por dónde les entra luz. El sombreador de TODOS los materiales estándar:
//   · apaga el cielo hacia el fondo del cuarto (entra por el ventanal y se va perdiendo) y lo entibia, como luz rebotada;
//   · oscurece suavemente esquinas, zoclos y juntas con el plafón (oclusión de contacto), sin texturas ni geometría.
// Es una aproximación: donde el edificio ya tiene su luz horneada (horneada.js), manda ésa y de aquí quedan las esquinas y los reflejos.
// Sólo viajan a la tarjeta los volúmenes más cercanos. `instala()` va ANTES de crear cualquier material.
import * as THREE from 'three';
import { D } from '../nucleo/datos.js';
import { TAPA, TAPAN } from '../materiales/mando.js';
import { HORNO, SOMBREADO } from './horneada.js';

const TOPE = 8;                                              // volúmenes simultáneos en el sombreador
const datos = new Float32Array(TOPE * 16), cuenta = new Float32Array(1), rebote = new Float32Array(6).fill(1);     // compartidos por referencia con todos los materiales

// [x0, x1, y0, y1, z0, z1, luz por: +x, −x, frente, atrás]  · `ao`: 1 cuarto cerrado, 0 sólo luz · `luz: false` sólo esquinas
const V = (x0, x1, y0, y1, z0, z1, px = 0, nx = 0, fr = 0, at = 0, ao = 1, luz = true) => ({ x0, x1, y0, y1, z0, z1, px, nx, fr, at, ao, luz });
const villa = [V(-9.5, 9.5, -7.7, 0.5, 0.45, 3.55, 0, 0, 0.9, 0.15), V(-5.8, 1.95, -7.7, -1.5, 3.89, 6.95, 0, 0, 1), V(-9.5, -5.8, -7.7, -1.5, 3.89, 6.95, 0, 0, 0.6)];
const espejoX = l => l.map(v => ({ ...v, x0: -v.x1, x1: -v.x0, px: v.nx, nx: v.px }));
const ala = [];
for (let p = 0; p < 4; p++) {
  const z = 0.5 + p * 3.3;
  ala.push(V(-25, 25, -6.8, 3, z, z + 3, 0, 0, 1, 0, 0));
  for (let i = 0; i < 10; i++) ala.push(V(-24.89 + i * 5, -20.11 + i * 5, -6.8, 3, z, z + 3, 0, 0, 0, 0, 1, false));
}
const VOLUMENES = {
  villa, villa_b: espejoX(villa), villa_c: villa, ala,
  suite: [V(-6.25, 1.46, -5, 3, 0.45, 3.5, 0, 0, 1, 0.1), V(1.46, 6.25, -1.26, 3, 0.45, 3.5, 0, 0, 1), V(1.46, 6.25, -5, -1.26, 0.45, 3.5, 0, 0.35)],
  tienda: [V(-6, 6, -4, 3, 0.3, 3.6, 0, 0, 1)],
  restaurante: [V(-24, 24, -20, -2, 2.4, 8.4, 0.5, 0.5, 1, 0)],
  lobby: [V(-19, 19, -14, 14, 0.6, 9.5, 1, 1, 1, 1, 0), V(19.5, 31, -11.7, 4, 0.6, 4.2, 0, 0.9, 0.9), V(-31, -19.5, -11.7, 4, 0.6, 4.2, 0.9, 0, 0.9)],
  spa: [V(8, 19.8, -10.8, 10.8, 0.5, 3.8, 0, 0.9), V(-19.8, -8, -10.8, 10.8, 0.5, 3.8, 0.9, 0), V(-8, 8, -11, -1, 0.5, 6.5, 1, 1, 1, 0.6, 0)],
  club_playa: [V(-8.2, 8.2, -8.2, 8.2, 0.35, 5, 1, 1, 1, 1, 0)],
  cabina_spa: [V(-3.2, 3.2, -2.7, 2.7, 0.4, 4, 1, 1, 1, 0.5, 0)],
  club_nautico: [V(-12, 12, -7.8, 2, 0.35, 8.2, 0, 0, 1, 0.1)],
  patio_servicio: [V(-20, -7.1, -14, -5, 0.3, 4.2, 0, 0, 0.8), V(14, 30, -14, -5, 0.3, 4.2, 0, 0, 0.8), V(-32, -21.5, -14, -5, 0.3, 4.2, 0, 0, 0.8)],       // las naves de herramientas/estudio/servicios_redes.py
  alberca: [V(-34, -24, -29.3, -23.8, 0.5, 3.4, 0, 0, 0.6)],                                                                                          // su cuarto de bombas
  horizonte: [V(-16, 16, -22, -2, 0.6, 8.2, 0.4, 0.4, 0.75, 0.15), V(-11, 11, -19.7, -6, 8.7, 12.4, 0, 0, 1)],
};

// Las dos alas de suites de Horizonte: cajas giradas 24° respecto al pabellón, tres niveles de cuatro suites
{
  const C = Math.cos(24 * Math.PI / 180), S = Math.sin(24 * Math.PI / 180);
  const gira = (x0, x1, z, ao, luz, lado) => {
    const mx = (x0 + x1) / 2, my = -1.9, cx = 19.9 + mx * C + my * S, cy = -14 - mx * S + my * C, h = (x1 - x0) / 2;
    return { ...V(lado * cx - h, lado * cx + h, cy - 4.9, cy + 4.9, z, z + 3.3, 0, 0, luz ? 1 : 0, 0, ao, luz), gira: 24 * lado };
  };
  for (const lado of [1, -1]) for (let p = 0; p < 3; p++) {
    const z = 0.6 + p * 3.6;
    VOLUMENES.horizonte.push(gira(0, 26.4, z, 0, true, lado));
    for (let i = 0; i < 4; i++) VOLUMENES.horizonte.push(gira(i * 6.6 + 0.11, i * 6.6 + 6.49, z, 1, false, lado));
  }
}

export function instala() {
  if (THREE.ShaderChunk.envmap_physical_pars_fragment.includes('uTechos')) return;
  const u = { uTechos: { value: datos }, uTechosN: { value: cuenta }, uTapa: { value: TAPA.datos }, uTapaN: { value: TAPA.cuantas }, uRebote: { value: rebote }, uHorno: { value: HORNO.cajas }, uHornoG: { value: HORNO.celdas }, uHornoA: { value: HORNO.ajuste }, uHornoT: { value: HORNO.textura } };
  for (const k of ['physical', 'standard']) if (THREE.ShaderLib[k]) Object.assign(THREE.ShaderLib[k].uniforms, u);
  THREE.ShaderChunk.envmap_physical_pars_fragment += `
#ifdef STANDARD
  uniform vec4 uTechos[ ${TOPE * 4} ];
  uniform float uTechosN[ 1 ];
  uniform float uRebote[ 6 ];                     // luz de las lámparas que ya rebotó en muros y plafón (la pone capa_luces.js)
  uniform vec4 uTapa[ ${TAPAN * 3} ];                  // cortinas y persianas cerradas (materiales/mando.js)
  uniform float uTapaN[ 1 ];
  float techoLuz = 1.0, techoAO = 1.0, techoSol = 1.0; vec3 techoVentana = vec3( 0.0 );   // hacia dónde queda el ventanal (y qué tan abierto)
${SOMBREADO}
  void bajoTecho( vec3 pVista, vec3 nVista, vec3 sVista ) {
    // (sin techos cerca no se sale de aquí: un yate lejos del muelle no tiene techo aproximado, pero sí su luz horneada)
    mat3 aMundo = transpose( mat3( viewMatrix ) );
    vec3 P = aMundo * pVista + cameraPosition, N = aMundo * nVista, S = aMundo * sVista;
    for ( int i = 0; i < ${TOPE}; i ++ ) {
      if ( float( i ) >= uTechosN[ 0 ] ) break;
      vec4 A = uTechos[ i * 4 ], B = uTechos[ i * 4 + 1 ], C = uTechos[ i * 4 + 2 ], M = uTechos[ i * 4 + 3 ];
      vec3 d = P - A.xyz;
      vec3 l = vec3( d.x * B.w + d.z * A.w, d.y, d.x * A.w - d.z * B.w );             // x derecha · y arriba · z al frente
      vec3 a = B.xyz - l, b = B.xyz + l;                                             // distancia a las caras + y −
      float dentro = min( min( min( a.x, a.y ), min( a.z, b.x ) ), min( b.y, b.z ) );
      if ( dentro < -0.03 ) continue;
      vec3 n = vec3( N.x * B.w + N.z * A.w, N.y, N.x * A.w - N.z * B.w );
      if ( M.x > 0.5 && M.y > 0.5 && S.y > 0.0 ) {      // rayo hacia el sol: si sale por la losa y no por un claro, ahí no da el sol (tapa las fugas del mapa de sombras)
        vec3 s = vec3( S.x * B.w + S.z * A.w, S.y, S.x * A.w - S.z * B.w );
        vec2 c = vec2( s.x > 0.0 ? a.x : b.x, s.z > 0.0 ? a.z : b.z ) / max( abs( s.xz ), vec2( 1e-4 ) );
        techoSol = min( techoSol, smoothstep( - 0.10, 0.02, max( a.y, 0.0 ) / s.y - max( min( c.x, c.y ), 0.0 ) ) );
      }
      if ( M.x > 0.5 ) {
        float alcance = 1.25 * B.y + 0.8;
        vec4 e = C * exp( - max( vec4( a.x, b.x, a.z, b.z ), 0.0 ) / alcance );
        e *= 0.62 + 0.48 * vec4( n.x, - n.x, n.z, - n.z );                            // lo que mira al ventanal recibe más
        techoVentana = vec3( A.w, 0.0, - B.w ) * C.z;
        techoLuz = min( techoLuz, ( 0.33 + 0.67 * min( 1.0, e.x + e.y + e.z + e.w ) ) * ( 0.92 + 0.12 * n.y + 0.13 * n.z * C.z ) );            // y las formas se modelan: la cara que ve al ventanal, clara; la de atrás, en penumbra
      }
      if ( M.y > 0.5 ) {
        vec3 oa = exp( - max( a, 0.0 ) / 0.42 ) * ( 1.0 - smoothstep( 0.2, 0.9, - n ) );
        vec3 ob = exp( - max( b, 0.0 ) / 0.42 ) * ( 1.0 - smoothstep( 0.2, 0.9, n ) );
        oa.z *= 1.0 - 0.8 * step( 0.5, C.z );
        vec3 q = ( 1.0 - 0.36 * oa ) * ( 1.0 - 0.36 * ob );
        techoAO = min( techoAO, q.x * q.y * q.z );
      }
    }
    #ifndef SIN_HORNO
      luzHorneada( P, N, techoLuz );
    #endif
    for ( int i = 0; i < ${TAPAN}; i ++ ) {
      if ( float( i ) >= uTapaN[ 0 ] ) break;
      vec4 A = uTapa[ i * 3 ], B = uTapa[ i * 3 + 1 ], C = uTapa[ i * 3 + 2 ]; vec3 d = P - A.xyz;
      float u = dot( d.xz, B.xy ), fondo = dot( d.xz, vec2( - B.y, B.x ) );        // fondo = metros hacia adentro del cuarto
      if ( fondo < 0.07 || fondo > C.z || abs( u ) > B.w + 1.6 || d.y < - 0.25 || d.y > C.x + 0.7 ) continue;
      float s = dot( S.xz, vec2( B.y, - B.x ) );
      if ( s > 0.01 ) { float t = fondo / s, us = abs( u + dot( S.xz, B.xy ) * t ), ys = d.y + S.y * t;      // el rayo hacia el sol, ¿cruza la tela?
        if ( ys < C.x && us < B.w + 0.1 ) techoSol *= 1.0 - ( B.z > 3.5 && B.z < 4.5 ? 0.97 : C.y ) * ( B.z < 3.5 || B.z > 4.5 ? smoothstep( B.w - A.w - 0.02, B.w - A.w + 0.02, us ) : smoothstep( C.w - 0.02, C.w + 0.02, ys ) ); }
      float cubre = B.z < 3.5 || B.z > 4.5 ? min( 1.0, A.w / B.w ) : 1.0 - clamp( C.w / C.x, 0.0, 1.0 );
      techoLuz *= 1.0 - 0.80 * C.y * cubre * smoothstep( C.z, C.z * 0.7, fondo ) * ( B.z > 3.5 && B.z < 4.5 && B.w > 4.0 ? smoothstep( B.w + 1.6, B.w - 1.0, abs( u ) ) : smoothstep( B.w + 0.35, B.w, abs( u ) ) );      // en los salones grandes la penumbra no tiene orilla
    }
  }
#endif
`;
  const l = THREE.ShaderChunk.lights_fragment_begin, corte = 'IncidentLight directLight;';
  const sol = l.replace(corte, `${corte}
#ifdef STANDARD
  #if NUM_DIR_LIGHTS > 0
    bajoTecho( - vViewPosition, geometryNormal, directionalLights[ 0 ].direction );
  #else
    bajoTecho( - vViewPosition, geometryNormal, vec3( 0.0, - 1.0, 0.0 ) );
  #endif
#endif`).replace(/(getDirectionalLightInfo\( directionalLight, directLight \);)/, `$1
  #ifdef STANDARD
    if ( UNROLLED_LOOP_INDEX == 0 ) directLight.color *= techoSol;
  #endif`);
  if (!sol.includes('techoSol') || !sol.includes('bajoTecho')) console.error('[techos] three cambió lights_fragment_begin');
  THREE.ShaderChunk.lights_fragment_begin = sol;
  const m = THREE.ShaderChunk.lights_fragment_maps;
  THREE.ShaderChunk.lights_fragment_maps = `
#ifdef STANDARD
  vec3 _dif0 = irradiance;
#endif
${m}
#ifdef STANDARD
  #if defined( RE_IndirectDiffuse )
    { // adentro la luz ya rebotó en muros y pisos: pierde el azul del cielo y el pardo del suelo, y se reparte pareja
      float tl = dot( irradiance, vec3( 0.2126, 0.7152, 0.0722 ) );
      irradiance = mix( tl * vec3( 1.035, 1.0, 0.945 ), irradiance, smoothstep( 0.35, 1.0, techoLuz ) ) * techoLuz * techoAO;
      irradiance += vec3( uRebote[ 0 ], uRebote[ 1 ], uRebote[ 2 ] ) * ( 1.0 - techoLuz ) * techoAO * ( 1.0 - hornoPeso ) + vec3( uRebote[ 3 ], uRebote[ 4 ], uRebote[ 5 ] ) * hornoLampara * techoAO; }
  #endif
  #if defined( RE_IndirectSpecular )
    { // el cuarto se refleja en lo pulido: plafón claro arriba, piso oscuro abajo y el ventanal como una mancha de luz al frente (no el cielo de afuera)
      vec3 rM = inverseTransformDirection( reflect( - geometryViewDir, geometryNormal ), viewMatrix );
      float cielo0 = dot( radiance, vec3( 0.2126, 0.7152, 0.0722 ) ), dv = length( techoVentana ), liso = 1.0 - material.roughness, aV = dv > 0.01 ? dot( rM, techoVentana ) / dv : 0.0;
      vec3 cuarto = irradiance * RECIPROCAL_PI * mix( 0.80, mix( 0.34, 1.25, smoothstep( - 0.45, 0.35, rM.y ) ), liso );
      float bV = 0.45 - 0.33 * liso, vano = smoothstep( 0.80 - bV, 0.80 + bV, aV ) * smoothstep( - 0.22 - bV, - 0.06, rM.y ) * smoothstep( 0.42 + bV, 0.30, rM.y );
      cuarto += cielo0 * vano * dv * ( 0.16 + 0.42 * liso ) * smoothstep( 0.0, 0.5, techoLuz );
      radiance = mix( cuarto * techoAO, radiance * techoLuz * techoLuz, smoothstep( 0.55, 0.98, techoLuz ) ); }
  #endif
  totalEmissiveRadiance *= mix( techoAO, 1.0, smoothstep( 0.45, 0.9, max( totalEmissiveRadiance.r, totalEmissiveRadiance.g ) ) );
#endif
`.replace('  vec3 _dif0 = irradiance;\n', '');
}

/** Luz rebotada bajo techo (color lineal × nivel): rellena las caras que ninguna lámpara mira, para que no se vayan a negro. */
export function ponRebote(r, g, b) { rebote[0] = r; rebote[1] = g; rebote[2] = b; }
/** Color de las lámparas horneadas (su nivel va por edificio). */
export function ponLampara(c) { rebote[3] = c.r; rebote[4] = c.g; rebote[5] = c.b; }

/** Lista de volúmenes en el mundo y refresco de los cercanos a la cámara. */
export function techos(calidad = 'alta') {
  const tope = { alta: TOPE, media: 6, baja: 3 }[calidad] ?? 6, lista = [], VAR = ['villa', 'villa_b', 'villa_c'];
  const agrega = (v, e, n, h, mira) => {
    const s = Math.sin(mira * Math.PI / 180), c = Math.cos(mira * Math.PI / 180), x = (v.x0 + v.x1) / 2, y = (v.y0 + v.y1) / 2;
    lista.push({ x: e + x * c + y * s, y: h + (v.z0 + v.z1) / 2, z: -(n - x * s + y * c), hx: (v.x1 - v.x0) / 2, hy: (v.z1 - v.z0) / 2, hz: (v.y1 - v.y0) / 2, s: Math.sin((mira + (v.gira || 0)) * Math.PI / 180), c: Math.cos((mira + (v.gira || 0)) * Math.PI / 180), v });
  };
  for (const p of D.piezas) for (const v of VOLUMENES[p.tipo === 'villa' ? VAR[p.variante || 0] : p.tipo] || []) agrega(v, p.e, p.n, p.h, p.mira);
  let espera = 0;
  return {
    lista, agrega,
    /** Cuánto cielo llega a un punto (1 = a la intemperie). La misma cuenta del sombreador: sirve para abrir el «ojo» sin revelado. */
    claridad(cam) {
      const h = this.horno?.claridad(cam); if (h != null) return h;
      let c = 1;
      for (const t of lista) {
        if (!t.v.luz) continue;
        const dx = cam.x - t.x, dy = cam.y - t.y, dz = cam.z - t.z, x = dx * t.c + dz * t.s, z = dx * t.s - dz * t.c;
        if (Math.abs(x) > t.hx || Math.abs(dy) > t.hy || Math.abs(z) > t.hz) continue;
        const k = 1.25 * t.hy + 0.8, e = (f, d) => f * Math.exp(-Math.max(d, 0) / k), v = t.v;
        c = Math.min(c, 0.33 + 0.67 * Math.min(1, 0.86 * (e(v.px, t.hx - x) + e(v.nx, t.hx + x) + e(v.fr, t.hz - z) + e(v.at, t.hz + z))));
      }
      return c;
    },
    actualiza(dt, cam) {
      this.horno?.actualiza(dt, cam);
      if ((espera -= dt) > 0) return;
      espera = 0.25;
      const cerca = [];
      for (const t of lista) {
        const dx = cam.x - t.x, dy = cam.y - t.y, dz = cam.z - t.z, r = t.hx + t.hz + (t.v.luz ? 140 : 9);
        if (dx * dx + dz * dz > r * r) continue;
        const lx = Math.max(Math.abs(dx * t.c + dz * t.s) - t.hx, 0), ly = Math.max(Math.abs(dy) - t.hy, 0), lz = Math.max(Math.abs(dx * t.s - dz * t.c) - t.hz, 0);
        const d = Math.hypot(lx, ly * 1.5, lz) + (t.v.luz ? 0 : 0.5);
        if (d < (t.v.luz ? 120 : 6)) cerca.push([d, t]);
      }
      cerca.sort((a, b) => a[0] - b[0]);
      const n = Math.min(tope, cerca.length);
      for (let i = 0; i < n; i++) {
        const t = cerca[i][1], v = t.v;
        datos.set([t.x, t.y, t.z, t.s, t.hx, t.hy, t.hz, t.c, v.px, v.nx, v.fr, v.at, v.luz ? 1 : 0, v.ao, 0, 0], i * 16);
      }
      cuenta[0] = n;
    },
  };
}
