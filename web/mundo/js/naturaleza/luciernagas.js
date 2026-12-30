// RLR · Isla La Encantada — Ricardo López Reyero
// Las luciérnagas: sólo de noche, en racimos sobre el jardín y en los claros. Cada racimo vive siempre en el mismo sitio.
import * as THREE from 'three';
import { dado } from './habitat.js';

const POR = 10, RADIO = 58, PASO = 18;
export function luciernagas(mundo, H, k) {
  const N = Math.round(42 * k), g = new THREE.BufferGeometry(), P = new THREE.BufferAttribute(new Float32Array(N * POR * 3), 3), S = new THREE.BufferAttribute(new Float32Array(N * POR), 1), U = { uT: { value: 0 }, uNoche: { value: 0 }, uAlto: { value: 720 } }, puestas = new Map(), libres = [], sitios = []; for (let i = N - 1; i >= 0; i--) libres.push(i); g.setAttribute('position', P); g.setAttribute('aSem', S);
  const obj = new THREE.Points(g, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: U,
    vertexShader: `attribute float aSem; uniform float uT, uNoche, uAlto; varying float vB;
      void main() { float s = aSem; vec3 p = position + vec3( sin( uT * 0.31 + s * 40.0 ) + 0.4 * sin( uT * 0.83 + s * 71.0 ), 0.45 * sin( uT * 0.47 + s * 23.0 ), cos( uT * 0.27 + s * 55.0 ) + 0.4 * sin( uT * 0.71 + s * 13.0 ) ) * 0.9;
        float ciclo = fract( uT * ( 0.16 + 0.12 * fract( s * 7.0 ) ) + s * 13.0 ); vB = smoothstep( 0.0, 0.07, ciclo ) * ( 1.0 - smoothstep( 0.26, 0.55, ciclo ) ) * uNoche * step( 0.001, s );
        vec4 mv = modelViewMatrix * vec4( p, 1.0 ); gl_Position = projectionMatrix * mv; gl_PointSize = clamp( uAlto * 0.24 / -mv.z, 3.0, 30.0 ) * ( 0.6 + 0.4 * vB ); }`,
    fragmentShader: `varying float vB; void main() { float a = max( 0.0, 1.0 - length( gl_PointCoord - 0.5 ) * 2.0 ); gl_FragColor = vec4( vec3( 0.70, 1.0, 0.25 ) * ( pow( a, 2.4 ) * 0.9 + pow( a, 9.0 ) * 2.2 ) * vB + vec3( 1.0, 1.0, 0.75 ) * pow( a, 22.0 ) * 1.6 * vB, 1.0 );
      gl_FragColor.rgb = pow( max( gl_FragColor.rgb, 0.0 ), vec3( 2.0 ) );
      #include <colorspace_fragment>
    }`,
  })); Object.assign(obj, { name: 'luciernagas', frustumCulled: false, renderOrder: 5 }); let espera = 0; const cam = mundo.camara.position, cerca = (a, b) => a.d - b.d;
  function reparte() {
    sitios.length = 0; for (let i = Math.floor((cam.x - RADIO) / PASO); i <= (cam.x + RADIO) / PASO; i++) for (let j = Math.floor((cam.z - RADIO) / PASO); j <= (cam.z + RADIO) / PASO; j++) {
      const id = i * 4096 + j; if (dado(id, 29) > 0.75) continue; const x = (i + dado(id, 1)) * PASO, z = (j + dado(id, 2)) * PASO, d = (x - cam.x) ** 2 + (z - cam.z) ** 2; if (d > RADIO * RADIO) continue; const h = H.suelo(x, z), sv = H.selva(x, z); if (h < 1.5 || h > 345 || H.roca(x, z) > 0.55 || (H.jardin(x, z) < 0.35 && sv < 0.3)) continue; sitios.push({ id, x, y: h, z, d, alto: sv > 0.3 ? 3.2 : 2 });
    } sitios.sort(cerca); if (sitios.length > N) sitios.length = N; const van = new Set(sitios.map(s => s.id)); let cambio = false;
    for (const [id, i] of puestas) if (!van.has(id)) { puestas.delete(id); libres.push(i); for (let q = 0; q < POR; q++) S.setX(i * POR + q, 0); cambio = true; }
    for (const a of sitios) if (!puestas.has(a.id) && libres.length) { const i = libres.pop(); puestas.set(a.id, i); cambio = true; for (let q = 0; q < POR; q++) { P.setXYZ(i * POR + q, a.x + (dado(a.id, 30 + q) - 0.5) * 16, a.y + 0.35 + dado(a.id, 40 + q) * a.alto, a.z + (dado(a.id, 50 + q) - 0.5) * 16); S.setX(i * POR + q, 0.01 + dado(a.id, 60 + q) * 0.98); } } if (cambio) P.needsUpdate = S.needsUpdate = true;
  }
  return { obj, get n() { return puestas.size * POR; }, actualiza(dt, t, brillo) { U.uT.value = t; U.uNoche.value = brillo; U.uAlto.value = mundo.renderer.domElement.height; obj.visible = brillo > 0.01; if (obj.visible && (espera -= dt) <= 0) { espera = 0.9; reparte(); } } };
}
