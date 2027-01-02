// RLR · Isla La Encantada — Ricardo López Reyero
// La falda siente las piernas: al caminar o al sentarse, la tela rodea la pierna que avanza en lugar de que la pierna la atraviese.
//   esFalda(geometría, esqueleto)               ¿la tela es una sola entre las dos piernas? (una falda, un vestido, una túnica; un pantalón no)
//   const f = piernas(piel, esqueleto, liga)    cómo son las piernas de esa persona, listo para la gráfica
//   pareja(geometría, esqueleto)                la falda cae pareja entre las dos piernas
//   sinForro(geometría)                         a un vestido de volantes le quita el forro que no se ve
//   FALDA_PARS, FALDA_CUERPO                    lo que se le agrega al sombreador de la ropa (ropa.js, materialRopa con `falda`)
// Cómo funciona: cada punto de la tela se lleva al espacio de la pierna en reposo, donde la pierna es una pila de óvalos; si cayó adentro de uno, sale hasta su orilla.
// Lo hace la tarjeta gráfica y sólo en las faldas: aquí no hay nada por cuadro. Lo vigila herramientas/pruebas/faldas.cjs
import * as THREE from 'three';

const _RLR = 'Ricardo López Reyero';
const N = 24, ALTO = 0.04, AIRE = 0.011, ZAPATO = 0.022;                                // óvalos cada 4 cm desde el piso; cuánto aire queda entre la piel y la tela; lo que engorda el pie con zapato
const HUESOS = ['muslo_i', 'muslo_d', 'pierna_i', 'pierna_d', 'pie_i', 'pie_d', 'pelvis'], _m = new THREE.Matrix4(), _v = new THREE.Vector3();

export function esFalda(g, sk) {
  if (g.userData.falda !== undefined) return g.userData.falda; const de = n => sk.bones.findIndex(b => b.name === n), lado = [new Set([de('muslo_i'), de('pierna_i')]), new Set([de('muslo_d'), de('pierna_d')])], j = g.attributes.skinIndex, w = g.attributes.skinWeight, p = g.attributes.position; let n = 0, t = 0;
  for (let i = 0; i < p.count; i++) { if (p.getY(i) > 0.74 || p.getY(i) < 0.45) continue; t++; let a = 0, b = 0; for (let k = 0; k < 4; k++) { const h = j.getComponent(i, k), q = w.getComponent(i, k); if (lado[0].has(h)) a += q; else if (lado[1].has(h)) b += q; } if (Math.min(a, b) > 0.15) n++; }
  return g.userData.falda = n > 12 && n / t > 0.05;
}

const suave = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** La tela cae pareja: de la entrepierna para abajo el cambio de una pierna a la otra se abre, para que la falda se meza entera y no se parta en dos. Una vez por corte. */
export function pareja(g, sk) {
  if (g.userData.pareja) return; g.userData.pareja = true; const de = n => sk.bones.findIndex(b => b.name === n), mi = de('muslo_i'), md = de('muslo_d'), pi = de('pierna_i'), pd = de('pierna_d'), lado = Math.sign(_v.setFromMatrixPosition(_m.copy(sk.boneInverses[mi]).invert()).x) || 1;
  const p = g.attributes.position, j = g.attributes.skinIndex, w = g.attributes.skinWeight, J = j.array.slice(), W = new Float32Array(p.count * 4); for (let i = 0; i < p.count * 4; i++) W[i] = w.getComponent(i >> 2, i & 3);
  const R = new Float32Array(24); for (let i = 0; i < p.count; i++) { const k = Math.max(0, Math.round(p.getY(i) / 0.04)); if (k < 24) for (let q = Math.max(0, k - 1); q <= Math.min(23, k + 1); q++) R[q] = Math.max(R[q], Math.abs(p.getX(i))); }      // qué tan amplia es a cada altura
  for (let i = 0; i < p.count; i++) {
    const y = p.getY(i); if (y > 0.84) continue; let a = 0, b = 0, c = 0; for (let k = 0; k < 4; k++) { const h = J[i * 4 + k], q = W[i * 4 + k]; if (h === mi || h === md) a += q; else if (h === pi || h === pd) b += q; else c += q; } if (c > 0.5) continue;
    const t = a + b, an = 0.05 + Math.max(0.12, R[Math.max(0, Math.round(y / 0.04))] * 0.62 - 0.05) * suave(0.84, 0.50, y), s = suave(-an, an, p.getX(i) * lado), ro = Math.min(1, b / t * (1.35 - 0.65 * suave(-0.09, 0.05, p.getZ(i))));      // atrás acompaña a la pantorrilla; al frente cuelga de la rodilla
    J.set([mi, md, pi, pd], i * 4); W.set([s * (1 - ro), (1 - s) * (1 - ro), s * ro, (1 - s) * ro], i * 4);
  }
  g.setAttribute('skinIndex', new THREE.BufferAttribute(J, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(W, 4));
}

/** Un vestido de volantes (`vuelo` en data/ropa.json) no lleva forro debajo de ellos: no se ve, y al moverse se asomaría entre uno y otro. Una vez por corte. */
export function sinForro(g) {
  if (g.userData.forro) return; g.userData.forro = true; const p = g.attributes.position, n = p.count, de = new Int32Array(n), v = new Map(), raiz = a => { while (de[a] !== a) a = de[a] = de[de[a]]; return a; }, i = g.index.array; let alto = 0;
  for (let a = 0; a < n; a++) { const k = `${Math.round(p.getX(a) * 5e3)},${Math.round(p.getY(a) * 5e3)},${Math.round(p.getZ(a) * 5e3)}`; de[a] = v.has(k) ? v.get(k) : (v.set(k, a), a); if (p.getY(a) > p.getY(alto)) alto = a; }
  for (let k = 0; k < i.length; k += 3) { const a = raiz(i[k]); de[raiz(i[k + 1])] = a; de[raiz(i[k + 2])] = a; } const r = raiz(alto), s = [];      // la pieza de arriba es el cuerpo del vestido; los volantes son piezas aparte
  for (let k = 0; k < i.length; k += 3) if (raiz(i[k]) !== r || Math.max(p.getY(i[k]), p.getY(i[k + 1]), p.getY(i[k + 2])) > 0.86) s.push(i[k], i[k + 1], i[k + 2]); g.setIndex(s);
}

const guardadas = new WeakMap();
/** `piel`: la geometría completa del cuerpo de esa persona en reposo. Mide una pierna (la otra es su espejo). */
export function piernas(piel, sk, liga) {
  const de = n => sk.bones.findIndex(b => b.name === n), en = n => _v.setFromMatrixPosition(_m.copy(sk.boneInverses[de(n)]).invert()); if (HUESOS.some(n => de(n) < 0)) return null;
  const p = piel.attributes.position; let uOvalo = guardadas.get(p); const rodilla = en('pierna_i').y, tobillo = en('pie_i').y, xr = en('pierna_i').x, lado = Math.sign(xr) || 1;
  if (!uOvalo) {
    const c = new Float32Array(N * 4).fill(9); for (let k = 0; k < N; k++) c[k * 4 + 1] = c[k * 4 + 3] = -9;
    for (let i = 0; i < p.count; i++) { _v.fromBufferAttribute(p, i).applyMatrix4(liga); const x = _v.x * lado, k = Math.round(_v.y / ALTO); if (k < 0 || k >= N || x < 0.004 || x > 0.26) continue; for (let q = Math.max(0, k - 1); q <= Math.min(N - 1, k + 1); q++) { const o = q * 4; if (q !== k && Math.abs(_v.y / ALTO - q) > 0.75) continue; c[o] = Math.min(c[o], x); c[o + 1] = Math.max(c[o + 1], x); c[o + 2] = Math.min(c[o + 2], _v.z); c[o + 3] = Math.max(c[o + 3], _v.z); } }
    uOvalo = []; for (let k = 0; k < N; k++) { const o = k * 4, z = k * ALTO < tobillo + 0.02 ? ZAPATO : 0; uOvalo.push(c[o + 1] < 0 ? new THREE.Vector4(0, 0, 0.001, 0.001) : new THREE.Vector4((c[o] + c[o + 1]) / 2, (c[o + 2] + c[o + 3]) / 2, (c[o + 1] - c[o]) / 2 + AIRE + z, (c[o + 3] - c[o + 2]) / 2 + AIRE + z)); } guardadas.set(p, uOvalo);
  }
  const dobla = new Float32Array(N * 4), cuantos = new Float32Array(N * 4), ji = piel.attributes.skinIndex, wi = piel.attributes.skinWeight, los = r => sk.bones.flatMap((b, i) => r.test(b.name) ? [i] : []), baja = los(/^(pierna|pie)_/), alta = los(/^muslo_/), cadera = de('pelvis');      // a cada altura, qué tanto sigue la piel a la pantorrilla y qué tanto al muslo, al frente y atrás; y qué tanto se queda con la cadera
  for (let i = 0; i < p.count; i++) { _v.fromBufferAttribute(p, i).applyMatrix4(liga); let k = Math.round(_v.y / ALTO); if (k < 0 || k >= N || Math.abs(_v.x) > 0.26) continue; k = k * 4 + (_v.z < uOvalo[k].y ? 1 : 0); let a = 0, b = 0, c = 0; for (let q = 0; q < 4; q++) { const h = ji.getComponent(i, q), w = wi.getComponent(i, q); if (baja.includes(h)) b += w; else if (alta.includes(h)) a += w; else if (h === cadera) c += w; } if (a + b > 0) { dobla[k] += b / (a + b); cuantos[k]++; dobla[k + 2] += c / (a + b + c); cuantos[k + 2]++; } }
  for (let k = 0; k < N * 4; k++) dobla[k] = cuantos[k] ? dobla[k] / cuantos[k] : (k & 2) === 0 && (k >> 2) * ALTO < rodilla ? 1 : 0;
  let entre = 0.76; for (let k = N - 1; k > 8; k--) if (uOvalo[k].x - uOvalo[k].z + AIRE > 0.006) { entre = k * ALTO; break; }                       // hasta donde las piernas ya son dos
  return { uOvalo: { value: uOvalo }, uHuesoP: { value: HUESOS.map(de) }, uTramo: { value: [new THREE.Vector4(rodilla - 0.03, rodilla + 0.01, entre - 0.02, entre + 0.10), new THREE.Vector4(tobillo - 0.03, tobillo + 0.02, rodilla + 0.02, rodilla + 0.05), new THREE.Vector4(-0.2, -0.1, tobillo, tobillo + 0.04)] }, uLado: { value: lado }, uRodilla: { value: rodilla }, uVuelo: { value: 1 }, uDobla: { value: dobla } };
}

export const FALDA_PARS = /* glsl */`
uniform vec4 uOvalo[ ${N} ]; uniform int uHuesoP[ 7 ]; uniform vec4 uTramo[ 3 ]; uniform float uLado, uRodilla, uVuelo; uniform vec4 uDobla[ ${N} ];
vec4 ovaloEn( float y ) { float k = clamp( y / ${ALTO.toFixed(3)}, 0.0, ${(N - 1.001).toFixed(3)} ); int i = int( k ); return mix( uOvalo[ i ], uOvalo[ i + 1 ], k - float( i ) ); }
// p: la tela ya movida por los huesos; r: la misma tela en reposo
vec3 rodeaPierna( vec3 p, vec3 r, int cual, float pie ) {
  mat4 h = getBoneMatrix( float( uHuesoP[ cual ] ) ); mat3 g = mat3( h ); float e = dot( g[ 0 ], g[ 0 ] ); vec3 q = ( p - h[ 3 ].xyz ) * g / e;       // en el reposo de esa pierna
  vec4 t = uTramo[ cual / 2 ]; float w = smoothstep( t.x, t.y, q.y ) * ( 1.0 - smoothstep( t.z, t.w, q.y ) ); if ( w <= 0.0 ) return p;
  float s = uLado * ( cual % 2 == 0 ? 1.0 : -1.0 ); vec4 o = ovaloEn( q.y ), o0 = ovaloEn( r.y ); vec2 d = ( q.xz - vec2( s * o.x, o.y ) ) / o.zw, d0 = ( r.xz - vec2( s * o0.x, o0.y ) ) / o0.zw;
  float k0 = length( d0 ), tope = min( 1.0 + 0.20 * clamp( k0 - 1.0, 0.0, 8.0 ), k0 ) * w;      // lo que va más afuera (el olán de arriba) se queda más afuera
  float k = length( d ), suelta = pie * w * smoothstep( 0.0, 0.25, 1.0 - k / k0 ); if ( k >= k0 || suelta <= 0.0 && k >= tope ) return p;      // la tela que la pierna no ha tocado también cede un poco: así el cambio no se nota
  float va = max( mix( k, pow( k * k * k * k + tope * tope * tope * tope, 0.25 ), suelta ), tope );
  d += 0.5 * max( 0.0, 1.0 - k ) * normalize( d0 + vec2( 0.0, 1e-4 ) ); d *= min( va, k0 ) / max( length( d ), 1e-3 ); q.xz = vec2( s * o.x, o.y ) + d * o.zw; return ( h * vec4( q, 1.0 ) ).xyz;      // si llegó muy adentro, sale por el lado en el que estaba
}
/** Qué tan sentada está: 0 de pie o caminando, 1 con los muslos al frente. */
float sentada() { vec3 a = normalize( getBoneMatrix( float( uHuesoP[ 6 ] ) )[ 1 ].xyz ); return 1.0 - smoothstep( 0.30, 0.72, max( dot( a, normalize( getBoneMatrix( float( uHuesoP[ 0 ] ) )[ 1 ].xyz ) ), dot( a, normalize( getBoneMatrix( float( uHuesoP[ 1 ] ) )[ 1 ].xyz ) ) ) ); }
/** Sentada, la falda ya no lleva vuelo: se acuesta sobre los muslos y cuelga desde la rodilla, sin arrastrar. */
vec4 cae( vec3 r ) {
  vec4 o = ovaloEn( r.y ); vec2 c = vec2( clamp( r.x, - o.x, o.x ), o.y ), d = r.xz - c; float k = length( d / o.zw ), abajo = 1.0 - smoothstep( uRodilla - 0.10, uRodilla + 0.04, r.y );
  if ( k < 1.05 ) d *= ( 1.05 + 0.04 * ( k - 1.05 ) ) / max( k, 0.3 ); else d *= ( 1.05 + ( k - 1.05 ) * uVuelo * mix( 0.14, 0.24, abajo ) / ( 1.0 + 0.3 * ( k - 1.0 ) * ( 1.0 - abajo ) ) ) / k; d *= 1.0 + mix( 0.16, 0.05, smoothstep( -0.9, 0.9, d.y / o.w ) ) * smoothstep( 0.16, 0.04, abs( r.y - uRodilla ) );      // en la corva la tela hace bolsa
  return vec4( c.x + d.x, r.y + 0.07 * ( 1.0 - smoothstep( 0.0, 0.35, r.y ) ), c.y + d.y, 1.0 );
}
vec3 acuesta( vec3 r, mat4 suyo ) {
  vec4 q = cae( r ); float l = smoothstep( -0.5, 0.5, ( r.z - ovaloEn( r.y ).y ) / ovaloEn( r.y ).w ), m = smoothstep( - 0.05, 0.05, r.x * uLado ), u = clamp( r.y / 0.04, 0.0, 22.99 ), s, c; { vec4 b = mix( uDobla[ int( u ) ], uDobla[ int( u ) + 1 ], fract( u ) ); s = mix( b.y, b.x, l ); c = mix( b.w, b.z, l ); }      // la rodilla de la tela se dobla igual que la de la piel
  mat4 pe = getBoneMatrix( float( uHuesoP[ 6 ] ) ); return mix( suyo * q, mix( mix( mix( getBoneMatrix( float( uHuesoP[ 1 ] ) ) * q, getBoneMatrix( float( uHuesoP[ 0 ] ) ) * q, m ), mix( getBoneMatrix( float( uHuesoP[ 3 ] ) ) * q, getBoneMatrix( float( uHuesoP[ 2 ] ) ) * q, m ), s ), pe * q, c ), 1.0 - smoothstep( 0.82, 0.94, r.y ) ).xyz;
}`;
export const FALDA_CUERPO = /* glsl */`
{ vec3 r = ( bindMatrix * vec4( position, 1.0 ) ).xyz; if ( r.y < 1.02 ) { vec3 p = skinned.xyz; float se = sentada() * ( 1.0 - smoothstep( 0.92, 1.02, r.y ) ); if ( se > 0.0 ) p = mix( p, acuesta( r, boneMatX * skinWeight.x + boneMatY * skinWeight.y + boneMatZ * skinWeight.z + boneMatW * skinWeight.w ), se ); if ( se < 0.99 ) for ( int i = 0; i < 6; i ++ ) p = rodeaPierna( p, r, i, 1.0 - se ); transformed = ( bindMatrixInverse * vec4( p, 1.0 ) ).xyz; } }`;
// RLR · fin
