// RLR · Isla La Encantada — Ricardo López Reyero
// Un solo tono de color para toda la isla: AgX (la película) y encima el revelado propio, con contraste y color.
//   · alta y media lo aplica revelado.js al final, con los valores exactos de cada hora (luz/cielo.js → amb.revelado);
//   · baja no lleva revelado: lo aplica cada material al pintarse, con los valores del atardecer (la hora de fábrica).
import * as THREE from 'three';

/** GLSL: color ya expuesto → color final, todavía lineal. Pide AgXToneMapping (tonemapping_pars_fragment). */
export const TONO = /* glsl */`
  vec3 tonoIsla( vec3 c, vec3 balance, float vivo, float punch, float sat ) {
    c *= balance; float l0 = dot( c, vec3( .2126, .7152, .0722 ) ); c = max( mix( vec3( l0 ), c, vivo ), vec3( 0. ) );   // la película satura antes de comprimir: turquesas y flores vivos
    c = AgXToneMapping( c );
    c = pow( c, vec3( punch ) ); float l = dot( c, vec3( .2126, .7152, .0722 ) ); return max( mix( vec3( l ), c, sat ), vec3( 0. ) );   // AgX deja un negativo plano: aquí se revela
  }`;

export const EXPOSICION_BAJA = 3.0;                           // sin revelado no hay exposición automática: se iguala con ésta

/** Prepara el tono de la calidad baja. Va antes de crear materiales; después, renderer.toneMapping = THREE.CustomToneMapping. */
export function instalaTono() {
  const k = 'tonemapping_pars_fragment', fin = 'vec3 CustomToneMapping( vec3 color ) { return color; }', s = THREE.ShaderChunk[k];
  if (s.includes('tonoIsla')) return;
  if (!s.includes(fin)) return console.error('[tono] three cambió', k);
  THREE.ShaderChunk[k] = s.replace(fin, `${TONO}\nvec3 CustomToneMapping( vec3 color ) { return tonoIsla( color, vec3( 1.04, 1.0, 0.95 ), 1.26, 1.44, 1.14 ); }`);
}
