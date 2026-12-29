// RLR · Isla La Encantada — Ricardo López Reyero
// Los delfines: dos grupos que patrullan la laguna frente a la playa principal, marsopean y saltan salpicando.
// Van aparte de los demás animales porque salen del agua: su posición se calcula aquí, uno por uno (son ocho).
import * as THREE from 'three';
import { AGUA } from './mar.js';
import { sorteo } from '../nucleo/sorteo.js';
import { GRANDES } from './dibujo_peces.js';
import { materialNada, geoDelfin } from './peces.js';

const TAU = Math.PI * 2, _RLR = 'Ricardo López Reyero', entre = (r, a, b) => a + r() * (b - a);
// ── Delfines: dos grupos que patrullan la laguna frente a la playa principal y saltan ────────────────────────
export function creaDelfines(mundo, lamina) {
  const N = 8;
  const g = geoDelfin();
  g.setAttribute('aEsp', new THREE.InstancedBufferAttribute(new Float32Array(N).fill(GRANDES.indexOf('delfin')), 1));
  const im = new THREE.InstancedMesh(g, materialNada('MATRIZ', lamina, null), N); im.material.uniforms.uVer.value = 700;
  im.frustumCulled = false; im.name = 'Delfines';
  mundo.escena.add(im);
  const r = sorteo(606), CX = 70, CN = -1572, A = 240, Bn = 62, OM = 5.4 / 165;
  const ds = [];
  for (let i = 0; i < N; i++) ds.push({ grupo: i < 4 ? 0 : 1, atras: entre(r, -0.045, 0.045), lado: entre(r, -6, 6), per: entre(r, 7.5, 13), des: r() * 13, alto: entre(r, 1.5, 2.4), talla: entre(r, 0.9, 1.12), cab: 0, uPrev: 99, y: -1 });
  // Salpicaduras
  const NS = 96, so = new Float32Array(NS * 3), sv = new Float32Array(NS * 4);
  for (let i = 0; i < NS; i++) sv[i * 4 + 3] = -99;
  const gs = new THREE.BufferGeometry();
  gs.setAttribute('position', new THREE.BufferAttribute(so, 3)); gs.setAttribute('vel', new THREE.BufferAttribute(sv, 4));
  const us = { uT: AGUA.uT, uEsc: { value: 300 }, uLuz: { value: new THREE.Color(1, 1, 1) }, ...THREE.UniformsLib.fog };
  const ms = new THREE.ShaderMaterial({
    uniforms: us, transparent: true, depthWrite: false, fog: true,
    vertexShader: /* glsl */`
      attribute vec4 vel; uniform float uT, uEsc; varying float vA;
      #include <fog_pars_vertex>
      void main(){
        float e = uT - vel.w;
        vec3 w = position + vec3(vel.x, vel.y, vel.z) * e + vec3(0.0, -4.9 * e * e, 0.0);
        vA = (e > 0.0 && e < 1.6 && w.y > -0.05) ? 1.0 - e / 1.6 : 0.0;
        vec4 mvPosition = viewMatrix * vec4(w, 1.0);
        gl_Position = projectionMatrix * mvPosition;
        gl_PointSize = clamp(uEsc * 0.16 / max(-mvPosition.z, 0.1), 1.5, 30.0);
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      uniform vec3 uLuz; varying float vA;
      #include <common>
      #include <fog_pars_fragment>
      void main(){
        if (vA <= 0.0) discard;
        float q = length(gl_PointCoord - 0.5); if (q > 0.5) discard;
        gl_FragColor = vec4(uLuz, vA * (1.0 - q * 1.6) * 0.9);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  });
  const salp = new THREE.Points(gs, ms); salp.frustumCulled = false; salp.renderOrder = 3; salp.name = 'Salpicaduras';
  mundo.escena.add(salp);
  let iS = 0;
  const salpica = (x, z, vx, vz, t) => {
    for (let k = 0; k < 12; k++) {
      const a = r() * TAU, v = 0.8 + r() * 1.8;
      so[iS * 3] = x; so[iS * 3 + 1] = 0.02; so[iS * 3 + 2] = z;
      sv[iS * 4] = Math.cos(a) * v + vx * 0.25; sv[iS * 4 + 1] = 2.2 + r() * 2.6; sv[iS * 4 + 2] = Math.sin(a) * v + vz * 0.25; sv[iS * 4 + 3] = t;
      iS = (iS + 1) % NS;
    }
    gs.attributes.position.needsUpdate = true; gs.attributes.vel.needsUpdate = true;
  };
  const m4 = new THREE.Matrix4(), pos = new THREE.Vector3(), q = new THREE.Quaternion(), eu = new THREE.Euler(0, 0, 0, 'YZX'), esc = new THREE.Vector3();
  const centros = [new THREE.Vector3(), new THREE.Vector3()];
  const TJ = 1.25;
  return {
    centros,
    actualiza(dt, t) {
      const cam = mundo.camara.position; im.visible = salp.visible = Math.hypot(cam.x - CX, cam.z + CN) < 900; if (!im.visible) return;       // lejos de la playa principal no cuestan
      centros[0].set(0, 0, 0); centros[1].set(0, 0, 0);
      const px = mundo.renderer.getPixelRatio() * mundo.renderer.domElement.clientHeight / (2 * Math.tan(THREE.MathUtils.degToRad(mundo.camara.fov) / 2));
      us.uEsc.value = px;
      us.uLuz.value.copy(mundo.amb.luzAgua).multiplyScalar(1.1).addScalar(0.05);
      for (let i = 0; i < N; i++) {
        const d = ds[i], ang = t * OM + d.grupo * Math.PI + d.atras;
        const ca = Math.cos(ang), sa = Math.sin(ang);
        // elipse en el mapa (e, n); el desvío lateral va hacia fuera
        const ee = CX + ca * (A + d.lado), nn = CN + sa * (Bn + d.lado * 0.5);
        const ve = -sa * A, vn = ca * Bn, vl = Math.hypot(ve, vn);
        // ciclo: nada marsopeando y, cada tanto, salta
        const u = (t + d.des) % d.per;
        let y, vy;
        if (u < TJ) { const s = u / TJ; y = -0.05 + d.alto * 4 * s * (1 - s); vy = d.alto * 4 * (1 - 2 * s) / TJ; }
        else { const k = Math.max(1, Math.round((d.per - TJ) / 3.2)), f = Math.PI / 2 + TAU * k * (u - TJ) / (d.per - TJ); y = -0.75 + 0.70 * Math.sin(f); vy = 0.70 * Math.cos(f) * TAU * k / (d.per - TJ); }
        if ((d.uPrev > u) || (d.uPrev < TJ && u >= TJ)) salpica(ee, -nn, ve / vl * 5, -vn / vl * 5, t);
        d.uPrev = u;
        const cab = Math.atan2(vy, 5.4);
        d.cab += (cab - d.cab) * Math.min(1, dt * 7);
        pos.set(ee, y, -nn);
        eu.set(0, Math.atan2(vn, ve), d.cab);          // rumbo en el plano (x = e, z = −n) y cabeceo
        q.setFromEuler(eu); esc.setScalar(d.talla);
        m4.compose(pos, q, esc);
        im.setMatrixAt(i, m4);
        centros[d.grupo].add(pos);
      }
      centros[0].multiplyScalar(0.25); centros[1].multiplyScalar(0.25);
      im.instanceMatrix.needsUpdate = true;
    },
  };
}
export { _RLR };
