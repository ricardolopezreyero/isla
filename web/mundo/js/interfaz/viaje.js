// RLR · Isla La Encantada — Ricardo López Reyero
// Ir de un lado a otro de la isla: todo salto pasa por aquí, para que siempre se sienta igual. Una ráfaga dorada, la vista se va a blanco,
// el visitante cambia de lugar y el blanco se abre con todo ya puesto.
//   mundo.viaja({ e, n, rumbo, h, alto })   lo usan el mapa de la pantalla (interfaz/ui.js) y los mapas gigantes (objetos/capa_portales.js)
//   mundo.viaje.pregunta = async destino => ¿se puede?      quien tenga algo pendiente antes de irse (la tienda: lo que no has pagado)
//   mundo.chispas(pos, fuerza)              polvo de oro que sube girando alrededor de un punto; también sale en la llegada (interfaz/llegada.js)
import * as THREE from 'three';
import { audio } from '../nucleo/audio.js';

const _RLR = 'Ricardo López Reyero', CUANTAS = 420, DURA = 3.4, espera = ms => new Promise(r => setTimeout(r, ms));
const ACORDE = [523.25, 659.25, 783.99, 987.77, 1174.66, 1567.98];        // do mayor con séptima y novena, subiendo

/** Una campanita que sube, sin bajar ningún archivo. Se calla si el visitante apagó el sonido. */
function campanitas(mundo) {
  const ctx = audio(), s = mundo.capas.sonido; if (!ctx || ctx.state !== 'running' || s?.silenciado) return;
  const sal = ctx.createGain(); sal.gain.value = 0.05 * (s?.volumen?.() ?? 1); sal.connect(ctx.destination);
  ACORDE.forEach((f, i) => { const o = ctx.createOscillator(), g = ctx.createGain(), t = ctx.currentTime + i * 0.075; o.frequency.value = f; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(1 - i * 0.1, t + 0.012); g.gain.exponentialRampToValueAtTime(0.001, t + 1.6); o.connect(g).connect(sal); o.start(t); o.stop(t + 1.7); });
}

function polvo() {
  const geo = new THREE.BufferGeometry(), a = new Float32Array(CUANTAS * 4), p = new Float32Array(CUANTAS * 3);
  for (let i = 0; i < CUANTAS; i++) { const u = (i + 0.5) / CUANTAS, v = (i * 0.61803) % 1, w = (i * 0.41421) % 1; a[i * 4] = v * Math.PI * 2; a[i * 4 + 1] = 0.7 + 3.2 * w; a[i * 4 + 2] = u; a[i * 4 + 3] = (i * 0.7549) % 1; }
  geo.setAttribute('position', new THREE.BufferAttribute(p, 3)); geo.setAttribute('aS', new THREE.BufferAttribute(a, 4));
  const mat = new THREE.ShaderMaterial({
    name: 'chispas', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uT: { value: 9 }, uF: { value: 1 }, uAlto: { value: 900 } },
    vertexShader: `attribute vec4 aS; uniform float uT, uF, uAlto; varying float vA;
      void main() { float t = uT * ( 0.55 + 0.6 * aS.w ) - aS.z * 0.55, v = clamp( t / 2.1, 0.0, 1.0 ); float g = aS.x + v * ( 2.4 + aS.w * 2.0 );
        vec3 p = vec3( cos( g ) * aS.y * ( 1.0 - 0.35 * v ), v * v * 4.2 + aS.w * 1.1, sin( g ) * aS.y * ( 1.0 - 0.35 * v ) ); vec4 q = modelViewMatrix * vec4( p, 1.0 );
        vA = step( 0.0, t ) * sin( 3.1416 * v ) * uF * ( 0.55 + 0.45 * sin( uT * 17.0 + aS.w * 90.0 ) ); gl_Position = projectionMatrix * q; gl_PointSize = min( 26.0, uAlto * ( 0.018 + 0.03 * aS.w ) / max( 0.4, - q.z ) ); }`,
    fragmentShader: `varying float vA; void main() { float d = length( gl_PointCoord - 0.5 ) * 2.0, k = exp( - d * d * 5.5 ) + 1.6 * exp( - d * d * 60.0 ); if ( d > 1.0 || vA <= 0.003 ) discard; gl_FragColor = vec4( vec3( 2.6, 1.65, 0.62 ) * k * vA, 1.0 ); }`,
  });
  const o = new THREE.Points(geo, mat); o.name = 'chispas'; o.frustumCulled = false; o.renderOrder = 20; return o;
}

export function instalaViaje(mundo) {
  const velo = document.createElement('div'), oro = polvo(); velo.className = 'velo-viaje'; document.body.append(velo); mundo.raiz.add(oro);
  let ocupado = false, t = DURA; const u = oro.material.uniforms;
  mundo.chispas = (pos, fuerza = 1) => { oro.position.copy(pos); u.uF.value = fuerza; t = 0; };
  /** Lo llama main.js cada cuadro. Sin chispas, sólo se esconde: la primera vez se dibuja una vez, vacía, para que la gráfica ya la tenga lista. */
  mundo.viaje = { pregunta: null, actualiza(dt) { if (t >= DURA) { oro.visible = false; return; } t += dt; oro.visible = true; u.uT.value = t; u.uAlto.value = mundo.renderer.domElement.height; }, get ocupado() { return ocupado; } };
  mundo.viaja = async p => {
    if (ocupado || (mundo.viaje.pregunta && !(await mundo.viaje.pregunta(p)))) return false; if (ocupado) return false; ocupado = true;
    const { jugador, capas } = mundo;
    try {
      campanitas(mundo); if (!jugador.libre) mundo.chispas(jugador.pos); velo.classList.add('va'); await espera(620);
      if (capas.yo?.sentado) capas.yo.levanta(); jugador.libre = false; jugador.coloca(p.e, p.n, p.rumbo, p.h, p.alto); mundo.chispas(jugador.pos, 0.8);
      const v0 = mundo.cuadro; for (let i = 0; i < 40 && mundo.cuadro < v0 + 10; i++) await espera(40);      // bajo el blanco se dibuja ya el lugar nuevo: pasto, gente y cosas de cerca
    } finally { velo.classList.remove('va'); ocupado = false; }
    return true;
  };
}
