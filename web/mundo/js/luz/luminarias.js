// RLR · Isla La Encantada — Ricardo López Reyero
// La familia de luminarias de «cielo oscuro»: una sola mano para toda la isla. Bronce envejecido por fuera, latón en el filo, y la fuente
// hundida dentro de una copa opaca: no se ve de lado ni desde arriba, y ninguna alumbra hacia el cielo. Aquí vive lo que TODAS comparten:
//   TIPOS       la tabla: a qué altura cuelga la boca, qué tanto abre el cono y cuánta luz deja en el piso. Cambiar una luz = cambiar su renglón
//   forma()     el dibujo de cada una (metal y luz por separado), con el origen en su base y el frente hacia −Z
//   instalaCopas()  enseña a los materiales a recibir esa luz: un cono de verdad, que cae sobre piso, pasto, plantas, muros y gente
// Quién las pone: cada capa entrega su lista `luminarias` y cada edificio sus anclas `luminaria` (kit.py). Quién las dibuja: capa_luminarias.js.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

// boca: metros de la base a la orilla de la copa · sale: cuánto vuela hacia el frente · abre: grados del centro a la orilla del cono (nunca 90)
// piso: cuánta luz deja justo debajo · fuego: parpadea y es más roja · copa: lleva tapa opaca arriba (todas menos la fogata)
// posa: dónde se para un pájaro: metros de alto y hacia el frente
export const TIPOS = {
  poste:    { boca: 3.40, sale: 0.62, abre: 58, piso: 3.3, copa: true,  posa: [3.95, 0.33], nombre: 'Poste de báculo con campana' },
  baculo:   { boca: 2.40, sale: 0.42, abre: 56, piso: 2.3, copa: true,  posa: [2.785, 0.24], nombre: 'Báculo de jardín' },
  bolardo:  { boca: 0.90, sale: 0.00, abre: 73, piso: 2.6, copa: true,  posa: [1.01, 0], nombre: 'Bolardo con capuchón' },
  aplique:  { boca: 0.00, sale: 0.17, abre: 46, piso: 1.9, copa: true,  nombre: 'Aplique que baña hacia abajo' },
  copa:     { boca: 0.00, sale: 0.00, abre: 55, piso: 2.1, copa: true,  nombre: 'Colgante de copa cerrada' },
  luna:     { boca: 0.00, sale: 0.00, abre: 44, piso: 1.7, copa: true,  nombre: 'Luz de luna (en rama o pérgola)' },
  banador:  { boca: 0.00, sale: 0.00, abre: 48, piso: 1.5, copa: true,  nombre: 'Bañador desde el alero' },
  escalon:  { boca: 0.00, sale: 0.05, abre: 70, piso: 1.5, copa: true,  nombre: 'Luz de escalón con párpado' },
  senal:    { boca: 0.41, sale: 0.00, abre: 80, piso: 11, copa: true,  nombre: 'Señal con visera (pista y muelle)' },
  capelo:   { boca: 0.20, sale: 0.00, abre: 72, piso: 1.3, copa: true,  fuego: true, nombre: 'Vela con capelo' },
  farolillo:{ boca: 0.34, sale: 0.00, abre: 72, piso: 1.4, copa: true,  fuego: true, nombre: 'Farol de piso con capelo' },
  antorcha: { boca: 0.42, sale: 0.00, abre: 62, piso: 1.5, copa: true,  fuego: true, nombre: 'Antorcha con sombrerete' },
  fogata:   { boca: 1.10, sale: 0.00, abre: 78, piso: 3.2, copa: false, fuego: true, nombre: 'Fogata' },
  oculta:   { boca: 0.00, sale: 0.00, abre: 55, piso: 2.0, copa: true,  nombre: 'Sólo su luz: la lámpara la trae el edificio' },
};
export const NOMBRES = Object.keys(TIPOS), CUANTOS = NOMBRES.length;
const R = Math.PI / 180;

// ── La luz ──────────────────────────────────────────────────────────────────────
// Un plano chico alrededor del visitante dice, en cada cuadrito, cuáles son las DOS lámparas que más lo alumbran (una en cada mitad de la
// textura): [x, z, piso, clave]. El material lee ese punto y hace la cuenta del cono. Cuesta lo mismo con diez lámparas que con mil, y arriba
// de la boca no llega nada: ni copas de árboles, ni aleros, ni cielo.
export const ALTO_MAX = 20, RUMBOS = 64;
/** La clave de una lámpara en un solo número: tipo, hacia dónde mira (las de muro no alumbran del otro lado), fuerza en décimas y altura de la boca. */
export const claveDe = (tipo, giro, fuerza, alto) => { const T = Math.PI * 2, d = giro == null ? 0 : 1 + Math.round(((giro % T + T) % T) / T * RUMBOS) % RUMBOS;
  return tipo + 16 * (d + (RUMBOS + 1) * Math.max(0, Math.min(15, Math.round(fuerza * 10)))) + Math.min(0.999, alto / ALTO_MAX); };
const plano = new THREE.DataTexture(new Float32Array(4), 1, 1, THREE.RGBAFormat, THREE.FloatType); plano.needsUpdate = true; plano.clone = () => plano;
export const COPAS = {
  uCopas: { value: new Float32Array([0, 0, 0, 0]) },                          // centro x, z · 1/lado · nivel (0 = de día: ni se calcula)
  uCopaP: { value: new Float32Array(CUANTOS * 4) },                           // por tipo: coseno donde se acaba, coseno donde está plena, luz en el piso, fuego
  uCopaC: { value: new Float32Array([1.0, 0.60, 0.30, 1.0, 0.44, 0.15, 1]) }, // color de lámpara (2 400 K), color de fuego, parpadeo
  tCopas: { value: plano },
};
NOMBRES.forEach((n, i) => { const t = TIPOS[n]; COPAS.uCopaP.value.set([Math.cos(t.abre * R), Math.cos(t.abre * R * 0.35), t.piso, t.fuego ? 1 : 0], i * 4); });

/** Cuánta luz da una lámpara a un punto: la misma cuenta para el mundo de cerca (materiales) y para los charcos de lejos. */
export const CONO = /* glsl */`
  float conoDe( vec4 q, float alto, float dy, float d2 ) { return smoothstep( q.x, q.y, dy * inversesqrt( d2 ) ) * q.z * 1.35 * alto * alto / ( d2 + 0.35 * alto * alto ); }`;
const GLSL = /* glsl */`
  uniform float uCopas[ 4 ]; uniform vec4 uCopaP[ ${CUANTOS} ]; uniform float uCopaC[ 7 ]; uniform highp sampler2D tCopas;
  ${CONO}
  vec3 unaCopa( vec4 t, vec3 P, vec3 N ) {
    if ( t.w < 0.0 ) return vec3( 0.0 );
    int k = int( t.w ), r = ( k / 16 ) % ${RUMBOS + 1}; vec4 q = uCopaP[ k % 16 ]; float alto = fract( t.w ) * ${ALTO_MAX.toFixed(1)}, fuerza = float( k / ${16 * (RUMBOS + 1)} ) * 0.1;
    vec3 v = vec3( t.x - P.x, t.z + alto - P.y, t.y - P.z );
    if ( v.y < 0.01 || v.y > alto + 1.9 ) return vec3( 0.0 );                    // arriba de la boca no hay luz; dos metros abajo de su piso, tampoco (es otra terraza)
    if ( r > 0 ) { float a = float( r - 1 ) * ${(Math.PI * 2 / RUMBOS).toFixed(6)}; if ( v.x * sin( a ) + v.z * cos( a ) < - 0.24 ) return vec3( 0.0 ); }   // atrás del muro
    float d2 = dot( v, v ), e = fuerza * conoDe( q, alto, v.y, d2 ) * max( 0.0, 0.86 * dot( N, v ) * inversesqrt( d2 ) + 0.14 );
    return e * ( q.w > 0.5 ? vec3( uCopaC[ 3 ], uCopaC[ 4 ], uCopaC[ 5 ] ) * uCopaC[ 6 ] : vec3( uCopaC[ 0 ], uCopaC[ 1 ], uCopaC[ 2 ] ) );
  }
  vec3 copaDe( vec3 P, vec3 N ) {
    vec2 u = ( P.xz - vec2( uCopas[ 0 ], uCopas[ 1 ] ) ) * uCopas[ 2 ]; float orilla = max( abs( u.x ), abs( u.y ) ); if ( orilla > 0.499 ) return vec3( 0.0 );
    u = vec2( u.x + 0.5, u.y * 0.5 + 0.25 );
    return ( unaCopa( textureLod( tCopas, u, 0.0 ), P, N ) + unaCopa( textureLod( tCopas, u + vec2( 0.0, 0.5 ), 0.0 ), P, N ) ) * ( 1.0 - smoothstep( 0.40, 0.49, orilla ) ) * uCopas[ 3 ];
  }`;

/** Mete la luz de las copas en todo material estándar. Va antes de crear materiales, después de los techos. */
export function instalaCopas() {
  const k = 'lights_fragment_maps', c = THREE.ShaderChunk[k]; if (c.includes('copaDe')) return;
  for (const n of ['physical', 'standard']) if (THREE.ShaderLib[n]) Object.assign(THREE.ShaderLib[n].uniforms, COPAS);
  THREE.ShaderChunk.envmap_physical_pars_fragment += `\n#ifdef STANDARD${GLSL}\n#endif\n`;
  THREE.ShaderChunk[k] = `${c}
#if defined( STANDARD ) && defined( RE_IndirectDiffuse )
  if ( uCopas[ 3 ] > 0.0 ) { mat3 aM = transpose( mat3( viewMatrix ) ); irradiance += copaDe( aM * - vViewPosition + cameraPosition, aM * geometryNormal ); }
#endif`;
}

// ── El dibujo ───────────────────────────────────────────────────────────────────
const BRONCE = [0.17, 0.115, 0.070], OSCURO = [0.075, 0.058, 0.045], LATON = [0.66, 0.44, 0.19];
/** Pieza torneada: perfil [[radio, altura, color]…] de abajo hacia arriba por fuera (y de regreso por dentro). */
function torno(perfil, seg = 14) {
  const g = new THREE.LatheGeometry(perfil.map(p => new THREE.Vector2(Math.max(p[0], 0.0005), p[1])), seg), n = perfil.length, c = new Float32Array((seg + 1) * n * 3);
  for (let s = 0; s <= seg; s++) for (let i = 0; i < n; i++) c.set(perfil[i][2], (s * n + i) * 3);
  g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g;
}
const tinta = (g, col) => { const n = g.attributes.position.count, c = new Float32Array(n * 3); for (let i = 0; i < n; i++) c.set(col, i * 3); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g; };
const caja = (x, y, z, sx, sy, sz, col = BRONCE, rx = 0) => tinta(new THREE.BoxGeometry(sx, sy, sz).rotateX(rx).translate(x, y, z), col);
const vara = (pts, r, col = BRONCE, tramos = 12, lados = 7) => tinta(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p))), tramos, r, lados), col);
const gris = v => [v, v, v];
/** Campana cerrada: corona, hombro, falda, labio de latón y, por dentro, el hueco con la fuente al fondo. `r` radio, `h` alto, `hunde` qué tan adentro va la fuente. */
function campana(r, h, hunde, seg = 16) {
  const metal = torno([[r * 0.93, 0.004, OSCURO], [r, 0, LATON], [r * 1.02, h * 0.05, LATON], [r * 0.98, h * 0.10, BRONCE], [r * 0.80, h * 0.34, BRONCE], [r * 0.60, h * 0.62, BRONCE], [r * 0.42, h * 0.84, BRONCE], [r * 0.20, h * 0.96, BRONCE], [r * 0.17, h * 1.06, LATON], [r * 0.10, h * 1.14, BRONCE], [0, h * 1.17, BRONCE]], seg);
  const q = r * 0.42, luz = torno([[0, hunde, gris(1)], [q, hunde, gris(1)], [q * 1.04, hunde, gris(0.10)], [r * 0.70, hunde * 0.62, gris(0.055)], [r * 0.93, 0.004, gris(0.012)]].reverse(), seg);   // el disco brilla; la pared de adentro apenas recoge
  return { metal, luz };
}
const llama = (y, a = 0.05) => torno([[0, y, gris(0.5)], [a * 0.20, y + a * 0.22, gris(0.9)], [a * 0.15, y + a * 0.55, gris(0.7)], [0, y + a, gris(0.35)]], 7);
const mueve = (o, x, y, z) => { o.metal.translate(x, y, z); o.luz.translate(x, y, z); return o; };

const FORMAS = {
  poste: () => {                                             // fuste esbelto que nace de una base torneada y se dobla como báculo sobre el camino
    const c = mueve(campana(0.20, 0.23, 0.125), 0, 3.40, -0.62);
    return { metal: [torno([[0.115, 0, OSCURO], [0.115, 0.03, BRONCE], [0.085, 0.06, BRONCE], [0.058, 0.16, BRONCE], [0.046, 0.30, LATON], [0.046, 0.33, LATON], [0.040, 0.35, BRONCE], [0.030, 2.35, BRONCE], [0.036, 2.36, LATON], [0.036, 2.41, LATON], [0.024, 2.42, BRONCE], [0.0, 2.42, BRONCE]], 10),
      vara([[0, 2.40, 0], [0, 3.05, 0], [0, 3.62, -0.07], [0, 3.92, -0.30], [0, 3.88, -0.54], [0, 3.66, -0.62]], 0.0165), c.metal], luz: [c.luz] };
  },
  baculo: () => {
    const c = mueve(campana(0.135, 0.165, 0.085, 14), 0, 2.40, -0.42);
    return { metal: [torno([[0.075, 0, OSCURO], [0.070, 0.03, BRONCE], [0.034, 0.09, BRONCE], [0.030, 0.16, LATON], [0.030, 0.18, LATON], [0.022, 0.19, BRONCE], [0.016, 1.70, BRONCE], [0, 1.70, BRONCE]], 9),
      vara([[0, 1.68, 0], [0, 2.15, 0], [0, 2.56, -0.05], [0, 2.77, -0.21], [0, 2.74, -0.36], [0, 2.585, -0.42]], 0.0115), c.metal], luz: [c.luz] };
  },
  bolardo: () => ({                                          // cuerpo de bronce, cintura de luz y un capuchón ancho que la esconde
    metal: [torno([[0.10, 0, OSCURO], [0.10, 0.025, BRONCE], [0.062, 0.05, BRONCE], [0.055, 0.74, BRONCE], [0.060, 0.75, LATON], [0.060, 0.765, LATON], [0.030, 0.79, BRONCE], [0.028, 0.95, OSCURO]], 12),
      torno([[0.150, 0.905, OSCURO], [0.158, 0.90, LATON], [0.160, 0.915, LATON], [0.152, 0.935, BRONCE], [0.118, 0.972, BRONCE], [0.060, 0.998, BRONCE], [0, 1.005, BRONCE]], 16)],
    luz: [torno([[0.150, 0.905, gris(0.02)], [0.108, 0.948, gris(0.08)], [0.104, 0.950, gris(0.8)], [0.050, 0.950, gris(0.8)], [0.030, 0.948, gris(0.1)]], 16)] }),
  aplique: () => { const c = mueve(campana(0.095, 0.15, 0.080, 14), 0, 0, -0.17);
    return { metal: [caja(0, 0.13, -0.008, 0.10, 0.24, 0.016), caja(0, 0.13, -0.018, 0.012, 0.20, 0.006, LATON), vara([[0, 0.20, -0.012], [0, 0.235, -0.07], [0, 0.22, -0.15], [0, 0.165, -0.17]], 0.0085, BRONCE, 8, 6), c.metal], luz: [c.luz] }; },
  copa: () => { const c = campana(0.15, 0.20, 0.105, 16); return { metal: [c.metal, torno([[0.010, 0.22, LATON], [0.010, 0.30, LATON], [0, 0.31, LATON]], 6)], luz: [c.luz] }; },
  luna: () => ({                                             // cañón corto con párpado largo, colgado de una abrazadera
    metal: [torno([[0.040, 0, LATON], [0.044, 0.004, LATON], [0.044, 0.15, BRONCE], [0.030, 0.168, BRONCE], [0, 0.172, BRONCE]], 12), caja(0, 0.20, 0, 0.012, 0.07, 0.03, OSCURO)],
    luz: [torno([[0.040, 0.0, gris(0.01)], [0.034, 0.085, gris(0.07)], [0.030, 0.090, gris(0.9)], [0, 0.090, gris(0.9)]], 12)] }),
  banador: () => ({                                          // riel metido bajo el alero: se ve una ranura, no un foco
    metal: [caja(0, 0.028, 0, 0.62, 0.012, 0.075, OSCURO), caja(0, 0.012, -0.034, 0.62, 0.044, 0.007), caja(0, 0.012, 0.034, 0.62, 0.044, 0.007), caja(-0.307, 0.012, 0, 0.007, 0.044, 0.075), caja(0.307, 0.012, 0, 0.007, 0.044, 0.075)],
    luz: [tinta(new THREE.PlaneGeometry(0.58, 0.028).rotateX(Math.PI / 2).translate(0, 0.020, 0), gris(0.5))] }),
  escalon: () => ({
    metal: [caja(0, 0.035, -0.006, 0.15, 0.075, 0.012), caja(0, 0.066, -0.030, 0.15, 0.010, 0.055, LATON, -0.30), caja(-0.072, 0.045, -0.024, 0.006, 0.050, 0.036), caja(0.072, 0.045, -0.024, 0.006, 0.050, 0.036)],
    luz: [tinta(new THREE.PlaneGeometry(0.12, 0.024).rotateX(Math.PI / 2 - 0.3).translate(0, 0.057, -0.026), gris(0.7))] }),
  senal: () => { const f = {                                            // baliza de piso: techo ancho, cuatro patas y la luz pegada al techo
    metal: [caja(0, 0.02, 0, 0.26, 0.04, 0.26, OSCURO), torno([[0.055, 0.04, BRONCE], [0.045, 0.24, BRONCE]], 8), torno([[0.165, 0.235, OSCURO], [0.172, 0.225, LATON], [0.172, 0.25, LATON], [0.14, 0.285, BRONCE], [0, 0.305, BRONCE]], 12)],
    luz: [torno([[0.160, 0.238, gris(0.03)], [0.140, 0.262, gris(0.8)], [0.060, 0.262, gris(0.8)], [0.046, 0.250, gris(0.1)]], 12)] }; for (const g of [...f.metal, ...f.luz]) g.scale(1.7, 1.7, 1.7); return f; },
  capelo: () => {                                            // plato, tres varillas, vela y un capelo de latón más ancho que el plato
    const patas = [0, 1, 2].map(k => { const a = k * 2.0944 + 0.5; return tinta(new THREE.CylinderGeometry(0.0032, 0.0032, 0.20, 5).translate(Math.cos(a) * 0.066, 0.108, Math.sin(a) * 0.066), LATON); });
    return { metal: [torno([[0.074, 0, OSCURO], [0.080, 0.006, BRONCE], [0.080, 0.014, LATON], [0.070, 0.016, BRONCE], [0.028, 0.018, BRONCE], [0.027, 0.085, [0.80, 0.70, 0.52]], [0, 0.087, [0.80, 0.70, 0.52]]], 14), ...patas,
      torno([[0.112, 0.202, OSCURO], [0.118, 0.198, LATON], [0.116, 0.208, LATON], [0.090, 0.232, BRONCE], [0.050, 0.262, BRONCE], [0.016, 0.276, BRONCE], [0.010, 0.295, LATON], [0, 0.300, LATON]], 16)],
    luz: [llama(0.088, 0.058), torno([[0.112, 0.202, gris(0.02)], [0.060, 0.236, gris(0.10)], [0, 0.246, gris(0.16)]], 14)] }; },
  farolillo: () => { const f = FORMAS.capelo(); for (const g of [...f.metal, ...f.luz]) g.scale(1.7, 1.7, 1.7); return f; },
  antorcha: () => ({                                         // sombrerete de cobre sobre la flama: el fuego se ve, el cielo no lo recibe
    metal: [...[0, 1, 2].map(k => { const a = k * 2.0944; return vara([[Math.cos(a) * 0.05, -0.06, Math.sin(a) * 0.05], [Math.cos(a) * 0.17, 0.12, Math.sin(a) * 0.17], [Math.cos(a) * 0.14, 0.44, Math.sin(a) * 0.14]], 0.006, OSCURO, 6, 5); }),
      torno([[0.200, 0.428, OSCURO], [0.208, 0.42, LATON], [0.205, 0.435, LATON], [0.15, 0.485, BRONCE], [0.07, 0.525, BRONCE], [0.02, 0.542, LATON], [0, 0.57, LATON]], 14)],
    luz: [torno([[0.200, 0.428, gris(0.02)], [0.10, 0.480, gris(0.13)], [0, 0.500, gris(0.17)]], 12)] }),
};
/** { metal, luz } de un tipo, listos para el lote; null si sólo es luz (fogata, oculta). */
export function forma(tipo) {
  const f = FORMAS[tipo]?.(); if (!f) return null;
  const une = l => { const g = mergeGeometries(l, false); l.forEach(x => x.dispose()); return g; };
  return { metal: une(f.metal), luz: une(f.luz) };
}
