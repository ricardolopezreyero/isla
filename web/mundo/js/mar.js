// RLR · Isla La Encantada — Ricardo López Reyero
// El mar: color por profundidad real (laguna turquesa → azul profundo), reflejo del cielo con Fresnel,
// brillo del sol, oleaje con dos mapas de normales en movimiento y espuma que lame la orilla.
import * as THREE from 'three';
import { D } from './datos.js';

export class Mar {
  constructor(escena, amb) {
    const n = new THREE.TextureLoader().load('./tex/agua_n.jpg');
    n.wrapS = n.wrapT = THREE.RepeatWrapping;
    n.anisotropy = 8;
    this.u = {
      tAlt: { value: D.texAlturas }, tNor: { value: n }, uLado: { value: 2 * D.meta.media + D.meta.paso },
      uT: { value: 0 }, uSol: { value: new THREE.Vector3(0, 1, 0) }, uColSol: { value: new THREE.Color(1, 1, 1) },
      uCenit: { value: new THREE.Color(0.2, 0.4, 0.8) }, uHoriz: { value: new THREE.Color(0.7, 0.8, 0.9) },
      uLuz: { value: new THREE.Color(1, 1, 1) }, uNoche: { value: 0 },
      ...THREE.UniformsLib.fog,
    };
    const mat = new THREE.ShaderMaterial({
      uniforms: this.u, transparent: true, premultipliedAlpha: true, fog: true, depthWrite: false,
      vertexShader: `
        varying vec3 vW;
        #include <fog_pars_vertex>
        void main(){
          vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz;
          vec4 mvPosition = viewMatrix * w;
          gl_Position = projectionMatrix * mvPosition;
          #include <fog_vertex>
        }`,
      fragmentShader: `
        precision highp float;
        varying vec3 vW;
        uniform sampler2D tAlt, tNor;
        uniform float uLado, uT, uNoche;
        uniform vec3 uSol, uColSol, uCenit, uHoriz, uLuz;
        #include <common>
        #include <fog_pars_fragment>
        float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
        float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
          return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
        float fbm(vec2 p){ float s = 0.0, a = 0.5; for(int i=0;i<4;i++){ s += a*vnoise(p); p = p*2.03 + 7.1; a *= 0.5; } return s; }
        vec3 cielo(vec3 d){
          float y = clamp(d.y, 0.0, 1.0);
          vec3 c = mix(uHoriz, uCenit, pow(y, 0.45));
          float s = max(dot(d, uSol), 0.0);
          c += uColSol * (pow(s, 12.0) * 0.10 + pow(s, 90.0) * 0.5);
          return c;
        }
        void main(){
          vec2 uvM = vec2(vW.x, -vW.z);
          vec2 uvA = uvM / uLado + 0.5;
          float fuera = step(0.5, max(abs(uvA.x - 0.5), abs(uvA.y - 0.5)));
          float prof = mix(max(-texture2D(tAlt, uvA).r, 0.0), 42.0, fuera);
          vec3 V = normalize(cameraPosition - vW);
          float dist = length(cameraPosition - vW);

          // Oleaje: normales en tres escalas; más calmado en la laguna y a lo lejos
          vec2 p = uvM;
          vec3 n1 = texture2D(tNor, p / 9.0 + vec2(uT * 0.020, uT * 0.012)).xyz * 2.0 - 1.0;
          vec3 n2 = texture2D(tNor, p / 31.0 - vec2(uT * 0.011, -uT * 0.017)).xyz * 2.0 - 1.0;
          vec3 n3 = texture2D(tNor, p / 140.0 + vec2(-uT * 0.006, uT * 0.004)).xyz * 2.0 - 1.0;
          float calma = mix(0.35, 1.0, smoothstep(0.3, 5.0, prof));
          float lejos = 1.0 / (1.0 + dist * 0.0022);
          float lejos2 = 1.0 / (1.0 + dist * 0.00045);
          vec2 nn = (n1.xy * 0.55 * lejos + n2.xy * 0.5 * mix(lejos, 1.0, 0.25) * lejos2 + n3.xy * 0.45 * lejos2 + (vec2(fbm(p * 0.004 + uT * 0.01), fbm(p * 0.004 + 9.0)) - 0.5) * 0.35) * calma;
          vec3 N = normalize(vec3(nn.x * 0.42, 1.0, nn.y * 0.42));

          // Fresnel de mar rizado: a ras de agua el oleaje nunca refleja todo el cielo, así la laguna conserva su turquesa
          float F = 0.02 + 0.60 * pow(1.0 - max(dot(N, V), 0.0), 4.0);
          vec3 R = reflect(-V, N); R.y = abs(R.y) + 0.10; R = normalize(R);
          vec3 refl = cielo(R);
          float sol = pow(max(dot(R, uSol), 0.0), 520.0) * 26.0 + pow(max(dot(R, uSol), 0.0), 60.0) * 0.35;
          refl += uColSol * sol * (1.0 - uNoche);

          // Cuerpo del agua: turquesa lechoso en lo somero, azul profundo en lo hondo
          vec3 somero = vec3(0.10, 0.78, 0.74), medio = vec3(0.02, 0.42, 0.56), hondo = vec3(0.006, 0.075, 0.20);
          vec3 cuerpo = mix(somero, medio, smoothstep(0.6, 6.0, prof));
          cuerpo = mix(cuerpo, hondo, smoothstep(5.0, 24.0, prof));
          float difusa = 0.55 + 0.45 * max(dot(N, uSol), 0.0);
          cuerpo *= uLuz * difusa;
          float opaco = 1.0 - exp(-prof * 1.9);

          // Espuma: lavado que entra y sale + líneas de rompiente que avanzan a la orilla
          float ne = fbm(p * 0.9 + vec2(uT * 0.05, 0.0));
          float vaiven = 0.14 + 0.10 * sin(uT * 0.7 + fbm(p * 0.03) * 6.283);
          float lav = (1.0 - smoothstep(vaiven * 0.5, vaiven + 0.16, prof)) * smoothstep(0.30, 0.52, ne + 0.25);
          float fase = (prof + fbm(p * 0.05) * 0.8) * 6.5 + uT * 0.55;
          float banda = smoothstep(0.86, 1.0, sin(fase)) * smoothstep(0.22, 0.5, prof) * (1.0 - smoothstep(0.9, 1.8, prof));
          banda *= smoothstep(0.35, 0.6, ne);
          float espuma = clamp(max(lav, banda * 0.8), 0.0, 1.0) * step(0.001, prof + 0.4);
          vec3 colEsp = vec3(0.95, 0.97, 0.97) * (uLuz * 0.9 + 0.1);

          float a = clamp(F + (1.0 - F) * opaco, 0.0, 1.0);
          vec3 rgb = refl * F + cuerpo * (1.0 - F) * opaco;          // premultiplicado
          rgb = mix(rgb, colEsp, espuma);
          a = mix(a, 1.0, espuma);
          // En la orilla el agua se vuelve lámina transparente
          float orilla = smoothstep(0.0, 0.06, prof + 0.02);
          rgb *= orilla; a *= orilla;
          gl_FragColor = vec4(rgb, a);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #ifdef USE_FOG
            float ff = 1.0 - exp(-fogDensity * fogDensity * vFogDepth * vFogDepth);
            gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor * gl_FragColor.a, ff);
          #endif
        }`,
    });
    const g = new THREE.PlaneGeometry(120000, 120000, 1, 1);
    g.rotateX(-Math.PI / 2);
    this.malla = new THREE.Mesh(g, mat);
    this.malla.renderOrder = 2;
    this.malla.frustumCulled = false;
    this.malla.name = 'Mar';
    escena.add(this.malla);
    this.amb = amb;
  }

  actualiza(t) {
    const a = this.amb, u = this.u;
    u.uT.value = t;
    u.uSol.value.copy(a.dirSol);
    u.uColSol.value.copy(a.colSol);
    u.uCenit.value.copy(a.cenit);
    u.uHoriz.value.copy(a.horizonte);
    u.uLuz.value.copy(a.luzAgua);
    u.uNoche.value = a.noche;
  }
}
