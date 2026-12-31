// RLR · Isla La Encantada — Ricardo López Reyero
// Qué tanto puede el aparato del visitante (celular o computadora), para darle la mejor calidad que corra fluida.
//   · mideGrafica()   le pone a la gráfica una tarea corta y pesada, y cuenta cuánto hizo por milisegundo (≈ 0.1 s, una vez al mes).
//   · nivelDe()       'alta' | 'media' | 'baja': la más alta que quepa con holgura en 30 cuadros por segundo o más.
//   · tropezo()       la visita anterior se cayó o corrió lenta con esa calidad: la próxima vez, una menos.
// Se queda en este navegador (localStorage «isla-aparato»); nada de esto se le manda a nadie.
// Con ?calidad=, con la calidad elegida a mano o en las pruebas automáticas no se mide: manda lo que se pidió (nucleo/ajustes.js).
// Se revisa con:   ISLA_GPU=1 node herramientas/pruebas/aparato.cjs
const _RLR = 'Ricardo López Reyero', CLAVE = 'isla-aparato', DIAS = 30, NIVELES = ['baja', 'media', 'alta'];
// Lo medido en la MacBook Air de Ricardo (M5) el 31 de diciembre de 2026, a 1280 × 720: sus puntos y los milisegundos que le toma cada cuadro en la vista más pesada. Lo demás es regla de tres.
export const REFERENCIA = { puntos: 57, pixeles: 1280 * 720, ms: { alta: 15.6, media: 8.2, baja: 5 } };
const HOLGURA = 26, NITIDEZ = { alta: 1.6, media: 1.3, baja: 1 };        // ms por cuadro que se aceptan · tope de nitidez de cada calidad (dpr en ajustes.js)

const TAREA = `#version 300 es
precision highp float; out vec4 c; uniform float k;
void main() { vec3 p = vec3( gl_FragCoord.xy * 0.013, k ); float s = 0.0; for ( int i = 0; i < 96; i++ ) { p = fract( p * vec3( 1.13, 1.27, 1.41 ) + p.yzx * 0.37 ); p += dot( p, p.zxy + 19.19 ); s += sin( p.x + p.y ) * 0.01; } c = vec4( fract( s ), p.xy * 0.001, 1.0 ); }`;

/** Puntos de la gráfica: millones de vueltas por milisegundo. 0 = no hay WebGL2. */
export function mideGrafica() {
  const lienzo = document.createElement('canvas'), lado = lienzo.width = lienzo.height = 512, g = lienzo.getContext('webgl2', { antialias: false, depth: false, powerPreference: 'high-performance' }); if (!g) return { puntos: 0, nombre: '' };
  const parte = (tipo, texto) => { const s = g.createShader(tipo); g.shaderSource(s, texto); g.compileShader(s); return s; }, p = g.createProgram(), una = new Uint8Array(4);
  g.attachShader(p, parte(g.VERTEX_SHADER, '#version 300 es\nvoid main() { gl_Position = vec4( vec2( gl_VertexID % 2, gl_VertexID / 2 ) * 4.0 - 1.0, 0.0, 1.0 ); }')); g.attachShader(p, parte(g.FRAGMENT_SHADER, TAREA)); g.linkProgram(p); g.useProgram(p); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE);      // sumando una sobre otra: si no, las gráficas de Apple y de celular sólo pintan la última
  const k = g.getUniformLocation(p, 'k'), corre = n => { const t = performance.now(); for (let i = 0; i < n; i++) { g.uniform1f(k, i * 0.1); g.drawArrays(g.TRIANGLES, 0, 3); } g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, una); return performance.now() - t; };
  let mejor = 0; corre(1);                                                   // la primera vuelta es para que despierte
  for (let n = 1, t0 = performance.now(); performance.now() - t0 < 110 && n < 1024;) { const t = corre(n); if (t > 6) mejor = Math.max(mejor, n * lado * lado * 96 / 1e6 / t); if (t < 22) n *= t < 8 ? 3 : 2; }
  const x = g.getExtension('WEBGL_debug_renderer_info'), nombre = String(g.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : g.RENDERER) || ''); g.deleteProgram(p); lienzo.width = lienzo.height = 1;                        // (soltar el contexto a la fuerza deja sin gráfica al siguiente)
  return { puntos: Math.round(mejor * 100) / 100, nombre };
}

/** Los milisegundos que le tomaría cada cuadro a un aparato con esos puntos y esa pantalla. */
export function calcula(calidad, { puntos, ancho, alto, dpr }) {
  const n = Math.min(dpr, NITIDEZ[calidad]), R = REFERENCIA; return puntos ? R.ms[calidad] * (R.puntos / puntos) * (0.35 + 0.65 * ancho * alto * n * n / R.pixeles) : Infinity;
}

const lee = () => { try { return JSON.parse(localStorage.getItem(CLAVE)) || null; } catch { return null; } }, pon = a => { try { localStorage.setItem(CLAVE, JSON.stringify(a)); } catch { /* sin memoria */ } };

/** La calidad que le toca, con lo que se midió: `a` = { puntos, memoria, dedo, ancho, alto, dpr, menos } */
export function escoge(a) {
  let n = NIVELES.length - 1; while (n > 0 && calcula(NIVELES[n], a) > HOLGURA) n--;
  if (a.dedo) n = Math.min(n, 1);                                             // en celular y tableta, a lo más media: la alta pide más memoria de la que su navegador presta
  if (a.memoria && a.memoria < 4) n = 0; else if (a.memoria && a.memoria < 6 && a.dedo) n = 0;
  return NIVELES[Math.max(0, n - (a.menos || 0))];
}

let hoy = null;
/** Lo que se sabe de este aparato; si nunca se ha medido (o ya pasó un mes), se mide ahora. */
export function aparato() {
  if (hoy) return hoy; const ya = lee(), dia = Math.floor(Date.now() / 864e5), aqui = { ancho: Math.max(screen.width, screen.height), alto: Math.min(screen.width, screen.height), dpr: devicePixelRatio || 1 };
  if (ya?.dia > dia - DIAS && ya.puntos) hoy = { ...ya, ...aqui };
  else {
    let m; try { m = mideGrafica(); } catch { m = { puntos: 0, nombre: '' }; }
    hoy = { ...m, dia, memoria: navigator.deviceMemory || 0, nucleos: navigator.hardwareConcurrency || 0, dedo: matchMedia('(pointer: coarse)').matches, menos: ya && ya.nombre === m.nombre ? ya.menos || 0 : 0, ...aqui };
  }
  if (ya?.abierta && Date.now() - ya.abierta > 15000 && Date.now() - ya.abierta < 6 * 36e5) { hoy.menos = Math.min(2, (hoy.menos || 0) + 1); hoy.cayo = dia; }      // la última vez no alcanzó a despedirse: el navegador la cerró a media visita
  hoy.abierta = 0; pon(hoy); return hoy;
}
export const nivelDe = () => { try { return escoge(aparato()); } catch { return matchMedia('(pointer: coarse)').matches ? 'baja' : 'alta'; } };

/** El mundo avisa que abrió; al irse o esconderse, que se despidió. Si la próxima vez no hay despedida, es que se cayó. */
export function entraAlMundo() {
  if (!hoy) return; const abre = () => { hoy.abierta = Date.now(); pon(hoy); }, cierra = () => { hoy.abierta = 0; pon(hoy); };
  abre(); addEventListener('pagehide', cierra); document.addEventListener('visibilitychange', () => document.hidden ? cierra() : abre());
}
/** Ni con la nitidez más baja corre bien: la próxima visita, una calidad menos. */
export function tropezo() { if (!hoy || hoy.lenta) return; hoy.lenta = true; hoy.menos = Math.min(2, (hoy.menos || 0) + 1); pon(hoy); }
