// RLR · Isla La Encantada — Ricardo López Reyero
// La luz del arrecife: coral, piedra viva y todo lo que está sembrado comparten este material (se azula al bajar, con la red de luz
// del sol moviéndose encima, relieve propio y vaivén de la corriente). `firme` = el relieve de piedra; si no, piezas repetidas.
import * as THREE from 'three';
import { AGUA, GLSL_AGUA } from './mar.js';

const _RLR = 'Ricardo López Reyero';
export function materialArrecife(atlas, uRadio, firme = false) {
  return new THREE.ShaderMaterial({
    uniforms: { tAtlas: { value: atlas }, uRadio, ...AGUA, ...THREE.UniformsLib.fog },
    defines: firme ? { FIRME: 1 } : {}, fog: true, side: THREE.DoubleSide,
    vertexShader: /* glsl */`
      attribute vec3 tinte, aux;
      #ifndef FIRME
        attribute vec4 iCol;                      // color de la pieza y hasta cuántos metros se ve
      #endif
      uniform float uT, uRadio;
      varying vec3 vW, vN, vCol, vAux, vObj; varying vec2 vUv;
      #include <fog_pars_vertex>
      void main(){
        #ifdef FIRME
          // El relieve: ya viene en su lugar; aux.x guarda la altura de la arena, y de ahí brota al acercarse
          vec3 origen = position; float ap = 1.0 - smoothstep(uRadio * 0.84, uRadio * 0.99, distance(cameraPosition.xz, origen.xz)), esc = 1.0, m = 0.0;
          vec4 w = vec4(position, 1.0); w.y = mix(aux.x - 0.25, position.y, ap);
          vN = normal; vCol = tinte; vAux = vec3(0.0, 0.0, 1.0); vObj = position;
        #else
          vec3 origen = instanceMatrix[3].xyz;
          float ap = 1.0 - smoothstep(iCol.w * 0.80, iCol.w * 0.98, distance(cameraPosition.xz, origen.xz));   // nace al acercarse
          vec4 w = instanceMatrix * vec4(position * ap, 1.0);
          float esc = length(instanceMatrix[0].xyz), m = aux.x * esc;
          vN = normalize(mat3(instanceMatrix) * normal); vCol = tinte * iCol.rgb; vAux = aux; vObj = position * esc + origen * 0.37;
        #endif
        // La corriente mece lo blando (abanicos, plumas, pastos, tentáculos)
        float fase = uT * 1.1 + origen.x * 0.31 + origen.z * 0.27;
        w.x += (sin(fase + w.y * 0.9) + 0.35 * sin(fase * 2.3 + w.x * 1.7)) * m;
        w.z += cos(fase * 0.83 + w.y * 0.7) * 0.7 * m;
        w.y -= smoothstep(-0.15, -1.2, origen.y) * distance(cameraPosition, origen) * 0.004;                 // como el terreno
        vW = w.xyz; vUv = uv;
        vec4 mvPosition = viewMatrix * w;
        gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      precision highp float;
      uniform sampler2D tAtlas;
      varying vec3 vW, vN, vCol, vAux, vObj; varying vec2 vUv;
      #include <common>
      #include <fog_pars_fragment>
      ${GLSL_AGUA}
      float h31(vec3 p){ p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
      float vn3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
        return mix(mix(mix(h31(i), h31(i + vec3(1,0,0)), f.x), mix(h31(i + vec3(0,1,0)), h31(i + vec3(1,1,0)), f.x), f.y),
                   mix(mix(h31(i + vec3(0,0,1)), h31(i + vec3(1,0,1)), f.x), mix(h31(i + vec3(0,1,1)), h31(i + vec3(1,1,1)), f.x), f.y), f.z); }
      void main(){
        vec3 N = normalize(vN), V = normalize(cameraPosition - vW), alb;
        float blando = step(0.0004, vAux.x), alt;
        float lejos = smoothstep(3.0, 14.0, distance(cameraPosition, vW));
        float grano = mix(vn3(vObj * 46.0) * 0.6 + vn3(vObj * 150.0) * 0.4, 0.5, lejos);          // el detalle fino sólo de cerca
        if (vAux.z > 0.5) {
          // Roca viva: caliza vieja cubierta de costras (alga coralina rosada, césped de algas, esponjas ocres)
          vec3 q = vObj;
          float g1 = vn3(q * 1.7), g2 = vn3(q * 7.3), g3 = mix(vn3(q * 29.0), 0.5, lejos * 0.6), g4 = mix(vn3(q * 83.0), 0.5, lejos);
          alb = mix(vec3(0.075, 0.066, 0.048), vec3(0.225, 0.185, 0.125), g1 * 0.6 + g2 * 0.4) * (0.45 + 0.7 * g3 + 0.45 * g4);
          float cesped = smoothstep(0.42, 0.62, vn3(q * 2.9 + 19.0) + (g3 - 0.5) * 0.5) * (0.35 + 0.65 * max(N.y, 0.0));
          alb = mix(alb, vec3(0.135, 0.135, 0.055) * (0.35 + 0.8 * g3 + 0.6 * g4), cesped * 0.75);
          float rosa = smoothstep(0.56, 0.66, vn3(q * 5.2 + 7.0) + (g3 - 0.5) * 0.34);                      // costras de alga coralina
          alb = mix(alb, vec3(0.23, 0.135, 0.145) * (0.6 + 0.7 * g4), rosa * 0.6);
          float esponja = smoothstep(0.76, 0.82, vn3(q * 8.7 + 41.0) + (g3 - 0.5) * 0.22);
          alb = mix(alb, mix(vec3(0.30, 0.14, 0.055), vec3(0.20, 0.17, 0.06), step(0.5, g1)) * (0.6 + 0.6 * g3), esponja * 0.6);
          alb *= vCol * (0.85 + 0.3 * grano);
          alt = (g2 * 0.55 + g3 * 0.30 + g4 * 0.10) * 0.075;
        } else {
          vec4 t = texture2D(tAtlas, vUv);
          if (t.a < 0.42) discard;
          alb = t.rgb * vCol * mix(1.35, 1.12, blando) * (0.78 + 0.44 * grano);
          alb = mix(vec3(dot(alb, vec3(0.3, 0.5, 0.2))), alb, 0.88);
          alt = (t.r * 0.014 + grano * 0.005) * (1.0 - blando);
        }
        if (dot(N, V) < 0.0) N = -N;
        { // Relieve: surcos del coral cerebro, verrugas, poros y costras, a partir de su propia altura
          vec3 dpx = dFdx(vW), dpy = dFdy(vW); float hx = dFdx(alt), hy = dFdy(alt);
          vec3 r1 = cross(dpy, N), r2 = cross(N, dpx); float det = dot(dpx, r1);
          N = normalize(abs(det) * N - sign(det) * (hx * r1 + hy * r2));
        }
        float prof = max(-vW.y, 0.0), ndl = dot(N, uLuzDir);
        // Bajo el agua la luz llega muy difusa: media sombra suave; lo blando (abanicos, pastos) se deja atravesar
        float dif = mix(pow(max(ndl * 0.5 + 0.5, 0.0), 1.6), 0.50 + 0.50 * abs(ndl), blando);
        float c = causticas(vW) * smoothstep(0.0, 0.75, N.y);
        vec3 luz = uLuzCol * dif * (0.60 + 1.7 * c) * atenua(prof) + uAmbCol * atenua(prof * 0.6) * (0.60 + 0.40 * N.y)
          + uLuzCol * atenua(prof) * 0.15 * max(-N.y, 0.0);                  // la arena clara devuelve luz hacia arriba
        vec3 col = alb * luz;
        col += alb * vAux.y * uNocheA * vec3(0.20, 1.0, 0.70) * 0.12;        // de noche los pólipos fluorescen apenas
        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  });
}
export { _RLR };
