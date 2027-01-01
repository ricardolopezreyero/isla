// RLR · Isla La Encantada — Ricardo López Reyero
// El mar, por arriba y por abajo.
//   Mar        la superficie: color por profundidad real (laguna turquesa → azul profundo), reflejo del cielo con
//              Fresnel, brillo del sol, oleaje y espuma de orilla; los arrecifes se intuyen como manchas oscuras.
//              Vista desde abajo es la «ventana de Snell»: el cielo en un círculo que tiembla y, alrededor, espejo.
//   Submarino  el mundo bajo el agua: niebla azul-turquesa que se oscurece al bajar, fondo abisal, rayos de luz,
//              cáusticas que bailan sobre la arena, partículas en suspensión, burbujas y, de noche, bioluminiscencia.
//   AGUA / GLSL_AGUA  luz submarina compartida (dirección ya refractada, color, cáusticas, y cuánto rojo se come el agua) para
//              las capas que pintan cosas bajo el agua (arrecife, peces).   FONDO / GLSL_FONDO  la arena, para quien se junte con ella.
import * as THREE from 'three';
import { textura } from '../nucleo/carga.js';
import { D, alturaXZ } from '../nucleo/datos.js';
import { GLSL_AZUL } from '../suelo/terreno.js';
import { SOMBRA_NUBES, GLSL_SOMBRA_NUBES, REFLEJO_NUBES, GLSL_REFLEJO_NUBES } from '../luz/nubes.js';

const TAU = Math.PI * 2;

// ── Luz submarina compartida ────────────────────────────────────────────────────────────────
export const AGUA = {
  uT: { value: 0 },
  uLuzDir: { value: new THREE.Vector3(0.2, 0.95, 0.1).normalize() },   // hacia la luz, ya refractada por la superficie
  uLuzCol: { value: new THREE.Color(1, 1, 1) },                        // luz directa justo bajo la superficie
  uAmbCol: { value: new THREE.Color(0.2, 0.3, 0.35) },                 // luz ambiente del agua
  tCaust: { value: null },
  uNocheA: { value: 0 },                                               // 0 día … 1 noche
  uNadador: { value: new THREE.Vector3(0, -9999, 0) },                 // ojos del nadador (los peces lo esquivan)
  uAgita: { value: 0 },                                                // cuánto se mueve el nadador (enciende el plancton)
};

/** Para sombreadores de fragmento de lo que vive bajo el agua. */
export const GLSL_AGUA = /* glsl */`
uniform float uT, uNocheA;
uniform vec3 uLuzDir, uLuzCol, uAmbCol;
uniform sampler2D tCaust;
// Red de luz que baila sobre el fondo: dos capas de la misma textura que se cruzan y se deshacen
float causticas(vec3 p){
  float prof = max(-p.y, 0.0);
  vec2 q = p.xz + uLuzDir.xz * (prof / max(uLuzDir.y, 0.3));
  float lod = 0.7 + min(prof * 0.14, 2.2);
  const float esc = 0.36;                                     // fijo: si cambiara con la hondura, en las pendientes la red se estiraría en rayas
  vec2 a = q * esc + vec2(uT * 0.045, uT * 0.026);
  vec2 b = mat2(0.80, -0.60, 0.60, 0.80) * q * esc * 1.23 + vec2(-uT * 0.034, uT * 0.040);
  float c = min(texture2D(tCaust, a, lod).r, texture2D(tCaust, b, lod).r);
  c = mix(c, 0.14, smoothstep(6.0, 26.0, distance(cameraPosition, p)));     // de lejos la red se funde en luz pareja
  return c * smoothstep(0.0, 0.45, prof) * exp(-prof * 0.075);
}
// ── Lo que el agua se come ── El rojo se va primero, luego el naranja y el amarillo; el azul casi no. Es el ÚNICO lugar donde se
// decide: lo usan la arena, la piedra, el coral, los animales de fondo, las medusas y los peces.
vec3 atenua(float prof){ return exp(-max(prof, 0.0) * vec3(0.110, 0.036, 0.021)); }        // la luz, al bajar desde la superficie
// …y otra vez el color, en el camino de la cosa al ojo (sólo el tramo bajo el agua): por eso un coral rojo es rojo a un metro y pardo a diez
vec3 traga(vec3 col, vec3 p){
  float d = distance(cameraPosition, p) * (cameraPosition.y > 0.0 ? clamp(-p.y / max(cameraPosition.y - p.y, 0.01), 0.0, 1.0) : 1.0);
  return col * exp(-min(d, 60.0) * vec3(0.078, 0.021, 0.010));
}
`;

// ── El fondo de arena, compartido: la sábana del mar y la piedra del arrecife lo pintan igual, y así la arena que se le sube a la
// piedra es la misma que la de al lado y no se ve dónde se juntan. GLSL_FONDO va después de GLSL_AGUA.
export const FONDO = { tArr: { value: null }, tArena: { value: null }, tArenaN: { value: null }, uLado: { value: 1 } };

/** Textura de cáusticas, repetible, calculada una vez (la clásica red de luz por iteración de senos). */
function texturaCausticas(n = 256) {
  const d = new Uint8Array(n * n * 4), T = 3.7, P = 250, K = 0.005;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const px = x / n * TAU - P, py = y / n * TAU - P;
    let ix = px, iy = py, c = 1;
    for (let k = 0; k < 5; k++) {
      const t = T * (1 - 3.5 / (k + 1));
      const jx = px + Math.cos(t - ix) + Math.sin(t + iy), jy = py + Math.sin(t - iy) + Math.cos(t + ix);
      ix = jx; iy = jy;
      c += 1 / Math.hypot(P / (Math.sin(ix + t) / K), P / (Math.cos(iy + t) / K));
    }
    c = 1.17 - Math.pow(c / 5, 1.4);
    const v = Math.min(1, Math.pow(Math.abs(c), 8));
    const i = (y * n + x) * 4;
    d[i] = d[i + 1] = d[i + 2] = Math.round(v * 255); d[i + 3] = 255;
  }
  const t = new THREE.DataTexture(d, n, n, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true; t.anisotropy = 4;
  t.needsUpdate = true;
  return t;
}

const RUIDO = /* glsl */`
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
float fbm(vec2 p){ float s = 0.0, a = 0.5; for(int i=0;i<4;i++){ s += a*vnoise(p); p = p*2.03 + 7.1; a *= 0.5; } return s; }
`;
export const GLSL_FONDO = /* glsl */`${RUIDO}
uniform sampler2D tArr, tArena, tArenaN; uniform float uLado;
void granoArena(vec3 p, out vec3 tx, out vec3 nt){
  vec2 uv = vec2(p.x, -p.z);
  tx = mix(texture2D(tArena, uv / 2.3).rgb, texture2D(tArena, uv / 19.0).rgb, 0.18);
  nt = texture2D(tArenaN, uv / 3.1).xyz * 2.0 - 1.0;
}
/** Arena ya iluminada en el punto p; n = inclinación del fondo, d = metros al ojo. */
vec3 fondoMar(vec3 p, vec3 n, vec3 tx, vec3 nt, float d){
  vec2 uv = vec2(p.x, -p.z);
  float prof = -p.y;
  // Arena de coral: clara, con grano y rizaduras de fondo
  float tono = 0.55 + 0.9 * dot(tx, vec3(0.3333)), mo0 = fbm(uv * 0.23 + 2.0);
  float g1 = fbm(uv * 0.03);
  vec3 arena = tono * mix(vec3(0.95, 0.88, 0.74), vec3(0.88, 0.82, 0.70), g1);
  float fz = (uv.x * 0.83 + uv.y * 0.56) * 15.0 + fbm(uv * 0.30) * 12.0;
  float cerca = 1.0 - smoothstep(5.0, 20.0, d);
  float riz = sin(fz);
  // Manchas de arrecife: pavimento de coral viejo y césped de algas
  float m = texture2D(tArr, uv / uLado + 0.5).r;
  m = smoothstep(0.22, 0.62, m + (fbm(uv * 0.11) - 0.5) * 0.55);
  m *= 0.30 + 0.70 * smoothstep(0.38, 0.62, fbm(uv * 0.33 + 5.0));      // entre los corales quedan canales de arena blanca
  float empina = smoothstep(0.07, 0.20, 1.0 - n.y + (mo0 - 0.47) * 0.10); m = max(m, empina);      // en la pared la arena no se sostiene: roca con costra viva
  float mo = fbm(uv * 1.7);
  vec3 pav = mix(vec3(0.30, 0.27, 0.18), vec3(0.56, 0.47, 0.34), mo) * (0.55 + 0.55 * tono);
  pav = mix(pav, vec3(0.52, 0.30, 0.36) * tono, smoothstep(0.60, 0.72, fbm(uv * 0.9 + 31.0)) * 0.6);     // alga coralina rosada
  pav *= 1.0 - empina * (0.42 + 0.30 * smoothstep(0.40, 0.60, fbm(vec2(p.y * 0.9, mo0 * 4.0))));
  vec3 alb = mix(arena * (0.97 + 0.03 * riz * cerca), pav, m * (0.8 + 0.2 * empina));
  // Relieve: grano de la arena y rizaduras (más planas donde hay pavimento)
  float kr = 0.10 * (1.0 - m) * cerca;
  vec3 N = normalize(n + vec3(nt.x * 0.22 + cos(fz) * 0.83 * kr, 0.0, -nt.y * 0.22 - cos(fz) * 0.56 * kr));
  float ndl = max(dot(N, uLuzDir), 0.0);
  float c = causticas(p);
  return alb * (uLuzCol * ndl * (0.55 + 1.6 * c) * atenua(prof) + uAmbCol * atenua(prof * 0.6) * (0.75 + 0.25 * N.y));
}
`;

// ── La superficie ───────────────────────────────────────────────────────────────────────────
const SIN_ARRECIFE = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1, THREE.RGBAFormat); SIN_ARRECIFE.needsUpdate = true;      // una sola: si el mar se vuelve a montar, no se acumulan
export class Mar {
  constructor(escena, amb) {
    const n = textura('./tex/agua_n.jpg', { color: false });
    n.wrapS = n.wrapT = THREE.RepeatWrapping;
    n.anisotropy = 8;
    this.u = {
      tAlt: { value: D.texAlturas }, tNor: { value: n }, tArr: { value: SIN_ARRECIFE }, uLado: { value: 2 * D.meta.media + D.meta.paso },
      uT: { value: 0 }, uSol: { value: new THREE.Vector3(0, 1, 0) }, uColSol: { value: new THREE.Color(1, 1, 1) },
      uCenit: { value: new THREE.Color(0.2, 0.4, 0.8) }, uHoriz: { value: new THREE.Color(0.7, 0.8, 0.9) },
      uLuz: { value: new THREE.Color(1, 1, 1) }, uNoche: { value: 0 }, uSeco: { value: new THREE.Vector4() }, uSecoEje: { value: new THREE.Vector2(1, 0) }, ...SOMBRA_NUBES, ...REFLEJO_NUBES,
      ...THREE.UniformsLib.fog,
    };
    const mat = new THREE.ShaderMaterial({
      uniforms: this.u, transparent: true, premultipliedAlpha: true, fog: true, depthWrite: false, side: THREE.DoubleSide,
      vertexShader: /* glsl */`
        varying vec3 vW;
        #include <fog_pars_vertex>
        void main(){
          vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz;
          vec4 mvPosition = viewMatrix * w;
          gl_Position = projectionMatrix * mvPosition;
          #include <fog_vertex>
        }`,
      fragmentShader: /* glsl */`
        precision highp float;
        varying vec3 vW;
        uniform sampler2D tAlt, tNor, tArr;
        uniform float uLado, uT, uNoche;
        uniform vec3 uSol, uColSol, uCenit, uHoriz, uLuz; uniform vec4 uSeco; uniform vec2 uSecoEje;
        #include <common>
        #include <fog_pars_fragment>
        ${RUIDO}
        ${GLSL_SOMBRA_NUBES}${GLSL_REFLEJO_NUBES}
        vec3 cielo(vec3 d){
          float y = clamp(d.y, 0.0, 1.0);
          vec3 c = mix(uHoriz, uCenit, pow(y, 0.45));
          float s = max(dot(d, uSol), 0.0);
          c += uColSol * (pow(s, 12.0) * 0.10 + pow(s, 90.0) * 0.5);
          return c;
        }
        void main(){
          vec2 dS = vW.xz - uSeco.xy;                               // un cuarto bajo el nivel del mar: ahí adentro no hay agua
          if (abs(dot(dS, uSecoEje)) < uSeco.z && abs(dS.x * uSecoEje.y - dS.y * uSecoEje.x) < uSeco.w) discard;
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

          if (cameraPosition.y < 0.0) {
            // ── Desde abajo: la ventana de Snell. Dentro del cono se ve el cielo, temblando; fuera, el agua se refleja
            vec3 I = -V;                                             // del ojo a la superficie (hacia arriba)
            vec2 n0 = texture2D(tNor, p / 2.6 + vec2(uT * 0.045, -uT * 0.03)).xy * 2.0 - 1.0;   // rizo fino: de cerca se ve
            vec2 nb = nn * 1.5 + n0 * 0.22 / (1.0 + dist * 0.05);
            vec3 Nb = normalize(vec3(nb.x, -1.0, nb.y));             // normal de la cara de abajo
            vec3 T = refract(I, Nb, 1.333);
            float ci = dot(-I, Nb);
            float pasa = smoothstep(0.0, 0.10, 1.0 - 1.777 * (1.0 - ci * ci));   // 0 = reflexión total; borde tembloroso, no recortado
            float ct = max(T.y, 0.0);
            float Fb = mix(1.0, 0.02 + 0.98 * pow(1.0 - ct, 5.0), pasa);
            vec3 Tc = normalize(vec3(T.x, max(T.y, 0.02), T.z));
            vec3 arriba = conNubes(cielo(Tc), Tc, 1.0);
            float s = max(dot(Tc, uSol), 0.0);
            arriba += uColSol * (pow(s, 700.0) * 30.0 + pow(s, 40.0) * 0.6) * (1.0 - uNoche);
            arriba *= vec3(0.80, 0.97, 1.0) * 1.25;                  // lo que pasa el agua, y el contraste del círculo
            gl_FragColor = vec4(arriba, 1.0);
            #include <tonemapping_fragment>
            #include <colorspace_fragment>
            // El espejo de abajo devuelve el color del agua (con el rizo dibujado), más claro donde el fondo está cerca
            float rizo = 0.5 + 0.5 * clamp(nb.x * 2.2 + nb.y * 1.4, -1.0, 1.0);
            vec3 espejo = fogColor * (0.84 + 0.20 * exp(-prof * 0.30)) * (0.90 + 0.22 * rizo);
            vec3 col = mix(gl_FragColor.rgb, espejo, Fb);
            float ffb = 1.0 - exp(-fogDensity * fogDensity * dist * dist);
            gl_FragColor = vec4(mix(col, fogColor, ffb), 1.0);
            return;
          }

          vec3 N = normalize(vec3(nn.x * 0.42, 1.0, nn.y * 0.42));

          // Fresnel de mar rizado: a ras de agua el oleaje nunca refleja todo el cielo, así la laguna conserva su turquesa
          float F = 0.02 + 0.60 * pow(1.0 - max(dot(N, V), 0.0), 4.0);
          vec3 R = reflect(-V, N); R.y = abs(R.y) + 0.10; R = normalize(R);
          vec3 refl = nubesEnMar(cielo(R), V, nn, dist);
          float sol = pow(max(dot(R, uSol), 0.0), 520.0) * 26.0 + pow(max(dot(R, uSol), 0.0), 60.0) * 0.35;
          float claro = sombraNube(vW); refl += uColSol * sol * claro * claro * (1.0 - uNoche);

          // Cuerpo del agua: turquesa lechoso en lo somero, azul profundo en lo hondo
          vec3 somero = vec3(0.10, 0.78, 0.74), medio = vec3(0.02, 0.42, 0.56), hondo = vec3(0.006, 0.075, 0.20);
          vec3 cuerpo = mix(somero, medio, smoothstep(0.6, 6.0, prof));
          cuerpo = mix(cuerpo, hondo, smoothstep(5.0, 24.0, prof));
          // Arrecifes: desde arriba son manchas oscuras, verde-pardo, de borde irregular
          float arr = texture2D(tArr, uvA).r;
          arr = smoothstep(0.22, 0.62, arr + (fbm(p * 0.11) - 0.5) * 0.55) * smoothstep(0.5, 1.5, prof) * (1.0 - smoothstep(10.0, 22.0, prof));
          cuerpo = mix(cuerpo, cuerpo * vec3(0.30, 0.40, 0.42) + vec3(0.012, 0.022, 0.012), arr * 0.82);
          float difusa = 0.55 + 0.45 * max(dot(N, uSol), 0.0);
          // El agua conserva su color aunque la luz venga cálida (atardecer): sólo toma una parte del tinte
          vec3 luzC = mix(vec3(dot(uLuz, vec3(0.30, 0.50, 0.20))), uLuz, 0.5);
          cuerpo *= luzC * difusa * mix(1.0, claro, 0.8);
          float opaco = 1.0 - exp(-prof * 3.4);

          // Espuma: encaje que entra y sale en el filo de la orilla + líneas de rompiente que avanzan
          float ne = fbm(p * 0.9 + vec2(uT * 0.05, 0.0));
          float encaje = fbm(p * 2.7 - vec2(0.0, uT * 0.08));
          float vaiven = 0.035 + 0.03 * sin(uT * 0.7 + fbm(p * 0.03) * 6.283);
          float filo = 1.0 - smoothstep(vaiven * 0.3, vaiven + 0.03, prof);
          float lav = max(filo * smoothstep(0.30, 0.55, ne + encaje * 0.5), (1.0 - smoothstep(0.03, 0.17, prof)) * smoothstep(0.57, 0.66, encaje) * 0.6);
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
    // Malla polar centrada en la cámara: triángulos pequeños cerca (la interpolación no pierde precisión a ras de
    // agua) y enormes hacia el horizonte. Es plana, así que moverla con la cámara no se nota.
    const SECT = 72, radios = [0];
    for (let r = 2.5; r < 90000; r *= 1.2) radios.push(r);
    const pos = [], idx = [];
    pos.push(0, 0, 0);
    for (let k = 1; k < radios.length; k++) for (let s = 0; s < SECT; s++) { const a = s / SECT * TAU; pos.push(Math.cos(a) * radios[k], 0, Math.sin(a) * radios[k]); }
    for (let s = 0; s < SECT; s++) idx.push(0, 1 + (s + 1) % SECT, 1 + s);
    for (let k = 1; k < radios.length - 1; k++) for (let s = 0; s < SECT; s++) {
      const a = 1 + (k - 1) * SECT + s, b = 1 + (k - 1) * SECT + (s + 1) % SECT, c = a + SECT, d = b + SECT;
      idx.push(a, b, c, b, d, c);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setIndex(idx);
    this.malla = new THREE.Mesh(g, mat);
    this.malla.renderOrder = 2;
    this.malla.frustumCulled = false;
    this.malla.name = 'Mar';
    escena.add(this.malla);
    this.amb = amb;
  }

  /** La capa del arrecife entrega su mapa (rojo = cuánto arrecife hay) para oscurecer el agua encima. */
  ponArrecife(tex) { this.u.tArr.value = tex; }
  get texArrecife() { return this.u.tArr.value; }

  actualiza(t, camPos) {
    const a = this.amb, u = this.u;
    u.uT.value = t;
    u.uSol.value.copy(a.dirSol);
    u.uColSol.value.copy(a.colSol);
    u.uCenit.value.copy(a.cenit);
    u.uHoriz.value.copy(a.horizonte);
    u.uLuz.value.copy(a.luzAgua);
    u.uNoche.value = a.noche;
    // El centro de la malla nunca queda justo bajo los ojos: un vértice en la vertical de la cámara degenera al flotar a ras de agua
    if (camPos) this.malla.position.set(camPos.x + 0.37, 0, camPos.z + 0.21);
  }
}

// ── El mundo bajo el agua ───────────────────────────────────────────────────────────────────
const suave = (a, b, x) => { const t = THREE.MathUtils.clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

export class Submarino {
  constructor(mundo) {
    this.mundo = mundo;
    const { escena, amb, calidad } = mundo;
    this.amb = amb;
    this.niebla = mundo.raiz.fog;
    this.aire = { color: this.niebla.color.clone(), dens: this.niebla.density };
    this.dentro = false;
    this._col = new THREE.Color();
    this._v = new THREE.Vector3();
    this.colorAgua = new THREE.Color(0.05, 0.4, 0.5);
    this.densAgua = 0.024;
    AGUA.tCaust.value ||= texturaCausticas(calidad.nombre === 'baja' ? 128 : 256);
    // Si cambia la hora estando sumergido, cielo.js repone la niebla del aire: se guarda y se vuelve a poner la del agua
    amb.alCambiar.push(() => { this.aire.color.copy(this.niebla.color); this.aire.dens = this.niebla.density; if (this.dentro) this._nieblaAgua(); });

    this._cupula(escena);
    this._velo(escena);
    this._particulas(escena, calidad);
    this._burbujas(escena);
    this._causticas(escena);
    this._soplo = { t0: -99, prox: 4 };
    this._prevDentro = false;
    this._velPrev = new THREE.Vector3();
  }

  // Fondo: donde no hay nada, el azul del agua; más claro hacia arriba y hacia la luz, casi negro hacia el abismo
  _cupula(escena) {
    this.uCup = { uCol: { value: new THREE.Color() }, uLuzDir: AGUA.uLuzDir, uLuzCol: AGUA.uLuzCol, uProf: { value: 0 } };
    const m = new THREE.ShaderMaterial({
      uniforms: this.uCup, side: THREE.BackSide, transparent: true, depthWrite: false, fog: false,
      vertexShader: `varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: /* glsl */`
        uniform vec3 uCol, uLuzDir, uLuzCol; uniform float uProf; varying vec3 vD;
        ${GLSL_AZUL}
        void main(){
          vec3 d = normalize(vD);
          float arriba = pow(max(d.y, 0.0), 1.3), abajo = azulHondo(d.y);
          vec3 c = uCol * (1.0 + 0.55 * arriba) * abajo;
          float s = max(dot(d, uLuzDir), 0.0);
          c += min(uLuzCol, vec3(1.2)) * uCol * (pow(s, 5.0) * 0.30 + pow(s, 40.0) * 0.30) * exp(-uProf * 0.06);
          gl_FragColor = vec4(c, 1.0);
        }`,
    });
    this.cupula = new THREE.Mesh(new THREE.SphereGeometry(3000, 24, 14), m);
    this.cupula.renderOrder = -0.5;      // después del firmamento y las nubes (que no se ven desde abajo), antes del fondo y la superficie
     this.cupula.frustumCulled = false; this.cupula.visible = false;
    this.cupula.name = 'Fondo submarino';
    escena.add(this.cupula);
  }

  // Velo a pantalla completa: rayos de luz que bajan de la superficie + la lámina de agua que pasa por la careta al cruzar
  _velo(escena) {
    this.uVelo = {
      uProyInv: { value: new THREE.Matrix4() }, uCamMundo: { value: new THREE.Matrix4() }, uCamY: { value: 1 },
      uLuzDir: AGUA.uLuzDir, uLuzCol: AGUA.uLuzCol, uT: AGUA.uT, uAgua: { value: new THREE.Color() }, uRayos: { value: 1 },
      uCamXZ: { value: new THREE.Vector2() }, uLamina: { value: new THREE.Color(0.5, 0.8, 0.8) },
    };
    const m = new THREE.ShaderMaterial({
      uniforms: this.uVelo, transparent: true, depthTest: false, depthWrite: false, fog: false,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      vertexShader: /* glsl */`
        uniform mat4 uProyInv, uCamMundo; varying vec3 vD; varying vec2 vP;
        void main(){
          vP = position.xy;
          vec4 v = uProyInv * vec4(position.xy, 0.5, 1.0);
          vD = mat3(uCamMundo) * (v.xyz / v.w);
          gl_Position = vec4(position.xy, 0.0, 1.0);
        }`,
      fragmentShader: /* glsl */`
        precision highp float;
        uniform vec3 uLuzDir, uLuzCol, uAgua, uLamina; uniform float uCamY, uT, uRayos; uniform vec2 uCamXZ;
        varying vec3 vD; varying vec2 vP;
        ${RUIDO}
        void main(){
          vec3 d = normalize(vD);
          vec3 rgb = vec3(0.0); float a = 0.0;
          if (uCamY < 0.0) {
            // Rayos: haces paralelos a la luz; en pantalla convergen hacia donde está el sol
            vec3 ea = normalize(cross(uLuzDir, vec3(0.0, 0.0, 1.0))), eb = cross(uLuzDir, ea);
            vec2 q = vec2(dot(d, ea), dot(d, eb));
            float rho = length(q);
            vec2 dirq = q / max(rho, 1e-4);
            vec2 des = vec2(dot(vec3(uCamXZ.x, 0.0, uCamXZ.y), ea), dot(vec3(uCamXZ.x, 0.0, uCamXZ.y), eb)) * 0.18;
            float r1 = vnoise(dirq * 11.0 + des + vec2(uT * 0.05, 0.0));
            float r2 = vnoise(dirq * 29.0 - des * 1.7 + vec2(0.0, uT * 0.09));
            float r3 = vnoise(dirq * 3.0 + des * 0.4 - vec2(uT * 0.02));
            float haz = max(pow(r1, 2.6) * (0.35 + 1.3 * r2 * r2) * (0.4 + 1.2 * r3) - 0.03, 0.0);
            float hacia = dot(d, uLuzDir);
            float cono = smoothstep(0.05, 0.75, hacia) * smoothstep(0.02, 0.30, rho);
            float prof = -uCamY;
            float fuerza = haz * cono * exp(-prof * 0.055) * smoothstep(0.0, 0.5, prof) * uRayos;
            rgb += min(uLuzCol, vec3(1.3)) * mix(vec3(1.0), uAgua * 1.5, 0.45) * fuerza * 0.24;
          }
          // Lámina de agua en la careta al cruzar la superficie: tapa el cambio de mundo
          float yl = uCamY + 0.06 * d.y;
          float lam = 1.0 - smoothstep(0.065, 0.135, abs(yl));
          if (lam > 0.0) {
            float n = fbm(vec2(vP.x * 5.0, vP.y * 2.0 + uCamY * 22.0 + uT * 0.3));
            float borde = smoothstep(0.02, 0.5, lam) * (1.0 - smoothstep(0.5, 1.0, lam));
            vec3 c = mix(uAgua * 1.15, uLamina, 0.25 + 0.5 * n) + uLamina * borde * 0.6;
            // colores ya en espacio de pantalla (este velo no pasa por el mapeo de tonos)
            c = clamp(c, 0.0, 1.0);
            rgb = rgb * (1.0 - lam) + c * lam; a = lam;
          }
          gl_FragColor = vec4(rgb, a);
        }`,
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
    this.velo = new THREE.Mesh(g, m);
    this.velo.frustumCulled = false; this.velo.renderOrder = 60; this.velo.visible = false;
    this.velo.name = 'Velo submarino';
    this.velo.onBeforeRender = (r, e, cam) => { this.uVelo.uProyInv.value.copy(cam.projectionMatrixInverse); this.uVelo.uCamMundo.value.copy(cam.matrixWorld); };
    escena.add(this.velo);
  }

  // Partículas en suspensión: un cubo de puntos que se repite alrededor de la cámara
  _particulas(escena, calidad) {
    const n = { alta: 900, media: 600, baja: 320 }[calidad.nombre] || 600, L = 22;
    const pos = new Float32Array(n * 3), sem = new Float32Array(n);
    for (let i = 0; i < n; i++) { pos[i * 3] = Math.random() * L; pos[i * 3 + 1] = Math.random() * L; pos[i * 3 + 2] = Math.random() * L; sem[i] = Math.random(); }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('sem', new THREE.BufferAttribute(sem, 1));
    this.uPart = { uT: AGUA.uT, uL: { value: L }, uEsc: { value: 300 }, uCol: { value: new THREE.Color(1, 1, 1) }, uNocheA: AGUA.uNocheA, uAgita: AGUA.uAgita, uCam: { value: new THREE.Vector3() } };
    const m = new THREE.ShaderMaterial({
      uniforms: this.uPart, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false,
      vertexShader: /* glsl */`
        attribute float sem; uniform float uT, uL, uEsc, uNocheA, uAgita; uniform vec3 uCam;
        varying float vA; varying float vBio;
        void main(){
          vec3 p = position + vec3(sin(uT * 0.21 + sem * 40.0) * 0.5 + uT * 0.035, sin(uT * 0.17 + sem * 17.0) * 0.35 - uT * 0.012, cos(uT * 0.19 + sem * 29.0) * 0.5);
          vec3 rel = mod(p - uCam + uL * 0.5, uL) - uL * 0.5;
          vec3 w = uCam + rel;
          float d = length(rel);
          vec4 mv = viewMatrix * vec4(w, 1.0);
          gl_Position = projectionMatrix * mv;
          float tam = (0.006 + sem * 0.012);
          // De noche el plancton se enciende alrededor de quien se mueve
          float chispa = pow(max(sin(uT * (1.5 + sem * 3.0) + sem * 90.0), 0.0), 6.0);
          vBio = uNocheA * (0.10 + 0.9 * uAgita) * (1.0 - smoothstep(1.0, 7.0, d)) * (0.35 + 0.65 * chispa);
          gl_PointSize = clamp(uEsc * tam * (1.0 + vBio * 2.5) / max(-mv.z, 0.05), 1.0, 14.0);
          vA = smoothstep(0.25, 0.9, d) * (1.0 - smoothstep(uL * 0.30, uL * 0.48, d)) * step(w.y, -0.03);
        }`,
      fragmentShader: /* glsl */`
        uniform vec3 uCol; varying float vA; varying float vBio;
        void main(){
          float r = length(gl_PointCoord - 0.5);
          float f = 1.0 - smoothstep(0.12, 0.5, r);
          vec3 c = uCol * 0.30 * vA + vec3(0.10, 0.95, 0.85) * vBio * 1.6 * step(0.001, vA);
          gl_FragColor = vec4(c * f, 1.0);
          #include <colorspace_fragment>
        }`,
    });
    this.particulas = new THREE.Points(g, m);
    this.particulas.frustumCulled = false; this.particulas.renderOrder = 6; this.particulas.visible = false;
    this.particulas.name = 'Partículas en suspensión';
    escena.add(this.particulas);
  }

  // Burbujas: columnas que suben del arrecife (las pone la capa del arrecife) y el soplo del buzo al sumergirse
  _burbujas(escena) {
    const COL = 14, POR = 9, SOP = 46, n = COL * POR + SOP;
    this.nCol = COL; this.porCol = POR;
    const ori = new Float32Array(n * 3), par = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      ori[i * 3 + 1] = 1e4;                                  // apagada hasta que alguien la coloque
      par[i * 3] = Math.random(); par[i * 3 + 1] = 0.5 + Math.random(); par[i * 3 + 2] = i >= COL * POR ? 1 : 0;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(ori, 3));
    g.setAttribute('par', new THREE.BufferAttribute(par, 3));
    this.geoBurb = g;
    this.uBurb = { uT: AGUA.uT, uEsc: { value: 300 }, uSoplo: { value: new THREE.Vector4(0, 1e4, 0, -99) }, uLuz: AGUA.uLuzCol, uAmb: AGUA.uAmbCol, ...THREE.UniformsLib.fog };
    const m = new THREE.ShaderMaterial({
      uniforms: this.uBurb, transparent: true, depthWrite: false, fog: true,
      vertexShader: /* glsl */`
        attribute vec3 par; uniform float uT, uEsc; uniform vec4 uSoplo; varying float vA;
        #include <fog_pars_vertex>
        void main(){
          vec3 o = position; float vida, alto, tam;
          if (par.z > 0.5) {                                  // soplo del buzo
            float e = uT - uSoplo.w - par.x * 0.9;
            o = uSoplo.xyz + vec3(sin(par.x * 60.0) * 0.16, -0.25, cos(par.x * 47.0) * 0.16);
            alto = max(e, 0.0) * (0.55 + par.y * 0.5);
            vida = clamp(e / 3.2, 0.0, 1.0);
            vA = step(0.0, e) * (1.0 - smoothstep(0.7, 1.0, vida));
            tam = 0.012 + par.y * 0.016;
          } else {                                            // columna
            float H = max(-o.y, 0.5);
            vida = fract(uT * (0.28 + par.y * 0.10) / max(H * 0.2, 1.0) + par.x);
            alto = vida * H;
            vA = smoothstep(0.0, 0.06, vida) * (1.0 - smoothstep(0.90, 1.0, vida));
            tam = 0.010 + par.y * 0.022 * (0.6 + vida);
          }
          vec3 w = o + vec3(sin(uT * 2.3 + par.x * 50.0 + alto * 1.7) * 0.07 * (0.3 + alto * 0.2), alto, cos(uT * 1.9 + par.x * 33.0 + alto * 1.3) * 0.07 * (0.3 + alto * 0.2));
          if (w.y > -0.02) vA = 0.0;
          vec4 mvPosition = viewMatrix * vec4(w, 1.0);
          gl_Position = projectionMatrix * mvPosition;
          gl_PointSize = clamp(uEsc * tam / max(-mvPosition.z, 0.05), 1.0, 40.0);
          #include <fog_vertex>
        }`,
      fragmentShader: /* glsl */`
        uniform vec3 uLuz, uAmb; varying float vA;
        #include <common>
        #include <fog_pars_fragment>
        void main(){
          if (vA <= 0.001) discard;
          vec2 q = gl_PointCoord - 0.5; float r = length(q) * 2.0;
          if (r > 1.0) discard;
          float aro = smoothstep(0.55, 0.95, r);                               // borde brillante de la burbuja
          float brillo = smoothstep(0.30, 0.0, length(q - vec2(-0.16, -0.18)));   // destello arriba a la izquierda
          vec3 c = (uAmb * 1.6 + uLuz * 0.5) * (0.25 + 0.75 * aro) + uLuz * brillo * 0.9;
          float a = (0.10 + 0.55 * aro + 0.6 * brillo) * vA;
          gl_FragColor = vec4(c, a);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #include <fog_fragment>
        }`,
    });
    this.burbujas = new THREE.Points(g, m);
    this.burbujas.frustumCulled = false; this.burbujas.renderOrder = 7; this.burbujas.visible = false;
    this.burbujas.name = 'Burbujas';
    escena.add(this.burbujas);
  }

  /** Coloca las columnas de burbujas (lista de Vector3 en el fondo; las que sobren se apagan). */
  ponBurbujas(puntos) {
    const a = this.geoBurb.getAttribute('position');
    for (let c = 0; c < this.nCol; c++) {
      const p = puntos[c];
      for (let i = 0; i < this.porCol; i++) { const k = c * this.porCol + i; if (p) a.setXYZ(k, p.x, p.y, p.z); else a.setXYZ(k, 0, 1e4, 0); }
    }
    a.needsUpdate = true;
  }

  // El fondo marino se repinta con una sábana que copia el terreno (misma retícula de 4 m y misma diagonal):
  // arena de coral con rizaduras, manchas de pavimento donde hay arrecife, luz que se apaga y se azula al bajar
  // y la red de cáusticas. Sigue a la cámara por celdas enteras; en la orilla se funde con la arena del terreno.
  _causticas(escena) {
    const N = 72, pos = new Float32Array((N + 1) * (N + 1) * 3), idx = [];
    for (let i = 0; i <= N; i++) for (let j = 0; j <= N; j++) { const k = (i * (N + 1) + j) * 3; pos[k] = j - N / 2; pos[k + 1] = 0; pos[k + 2] = i - N / 2; }
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) { const v = i * (N + 1) + j; idx.push(v, v + 1, v + N + 1, v + 1, v + N + 2, v + N + 1); }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setIndex(idx);
    const { media, paso } = D.meta;
    const tex = (ruta, srgb) => textura(ruta, { color: !!srgb });
    FONDO.tArena.value = tex('./tex/arena.jpg', true); FONDO.tArenaN.value = tex('./tex/arena_n.jpg', false); FONDO.uLado.value = 2 * media + paso;
    this.uCau = {
      tAlt: { value: D.texAlturas }, uCelda: { value: new THREE.Vector2() }, uMedia: { value: media }, uPaso: { value: paso },
      uRadio: { value: N / 2 * paso }, uPozos: this.mundo.capas.terreno?.terreno?.u.uPozos || { value: [new THREE.Vector3(), new THREE.Vector3()] }, ...FONDO, ...AGUA, ...THREE.UniformsLib.fog,
    };
    const m = new THREE.ShaderMaterial({
      uniforms: this.uCau, transparent: true, depthWrite: false, fog: true, side: THREE.DoubleSide,
      vertexShader: /* glsl */`
        uniform sampler2D tAlt; uniform vec2 uCelda; uniform float uMedia, uPaso, uLado;
        varying vec3 vW; varying float vH; varying vec3 vN;
        #include <fog_pars_vertex>
        float alt(float e, float n){ return texture2D(tAlt, vec2(e, n) / uLado + 0.5).r; }
        void main(){
          vec2 celda = uCelda + position.xz;                   // (j, i) de la retícula de alturas
          float e = -uMedia + celda.x * uPaso, n = -uMedia + celda.y * uPaso;
          float h = alt(e, n);
          float dx = (alt(e + uPaso, n) - alt(e - uPaso, n)) / (2.0 * uPaso), dn = (alt(e, n + uPaso) - alt(e, n - uPaso)) / (2.0 * uPaso);
          vN = normalize(vec3(-dx, 1.0, dn));
          vec3 w = vec3(e, h, -n);
          float dist = distance(cameraPosition, w);
          w.y -= smoothstep(-0.15, -1.2, h) * dist * 0.004;    // igual que el terreno: el fondo se hunde con la distancia
          vH = h; vW = w;
          w.y += 0.015 + dist * 0.0010;                        // un pelo encima, para no pelear con la arena del terreno
          vec4 mvPosition = viewMatrix * vec4(w, 1.0);
          gl_Position = projectionMatrix * mvPosition;
          #include <fog_vertex>
        }`,
      fragmentShader: /* glsl */`
        precision highp float;
        varying vec3 vW; varying float vH; varying vec3 vN;
        uniform float uRadio; uniform vec3 uPozos[2];
        #include <common>
        #include <fog_pars_fragment>
        ${GLSL_AGUA}
        ${GLSL_FONDO}
        ${GLSL_AZUL}
        void main(){
          for (int i = 0; i < 2; i++) if (uPozos[i].z > 0.0 && distance(vW.xz, uPozos[i].xy) + 0.6 * sin(vW.x * 1.3 + vW.z * 0.7) * sin(vW.z * 1.9) < uPozos[i].z) discard;      // los mismos huecos del terreno
          float entra = smoothstep(-0.22, -0.75, vH);            // en la orilla manda la arena del terreno
          float borde = 1.0 - smoothstep(uRadio * 0.80, uRadio * 0.98, distance(cameraPosition.xz, vW.xz));
          float a = entra * borde;
          if (a < 0.004) discard;
          vec3 p = vec3(vW.x, vH, vW.z), tx, nt;
          granoArena(p, tx, nt);
          gl_FragColor = vec4(traga(fondoMar(p, vN, tx, nt, distance(cameraPosition, vW)), vW), a);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor * azulHondo(normalize(vW - cameraPosition).y), 1.0 - exp(-fogDensity * fogDensity * vFogDepth * vFogDepth));
        }`,
    });
    this.sabana = new THREE.Mesh(g, m);
    this.sabana.frustumCulled = false; this.sabana.renderOrder = 1; this.sabana.visible = false;
    this.sabana.name = 'Fondo marino';
    escena.add(this.sabana);
  }

  /** La capa del arrecife entrega su mapa: el fondo se oscurece donde hay coral. */
  ponArrecife(tex) { this.uCau.tArr.value = tex; }

  /** Color y densidad del agua según la hondura de la cámara y la luz del momento. */
  _nieblaAgua() {
    const a = this.amb, prof = Math.max(0, -this.mundo.camara.position.y);
    const lum = a.luzAgua.r * 0.30 + a.luzAgua.g * 0.50 + a.luzAgua.b * 0.20;
    // Sobre arena clara y poco fondo el agua es luminosa; sobre el abismo o muy abajo, azul profundo
    const cam = this.mundo.camara.position, fondo = Math.max(0, -alturaXZ(cam.x, cam.z));
    this._fondo = this._fondo === undefined ? fondo : this._fondo + (fondo - this._fondo) * 0.06;
    const c = this.colorAgua.setRGB(0.15, 0.74, 0.80).lerp(this._col.setRGB(0.010, 0.135, 0.33), suave(0.5, 26, prof * 0.9 + this._fondo * 0.5));
    // el agua toma un poco del tinte de la luz (dorado al atardecer) sin dejar de ser azul
    c.r *= 0.55 * lum + 0.45 * a.luzAgua.r; c.g *= 0.75 * lum + 0.25 * a.luzAgua.g; c.b *= 0.80 * lum + 0.20 * a.luzAgua.b;
    c.multiplyScalar(0.92 * (a.noche > 0.5 ? 1 : (this.brillo ?? 1)));
    c.r += 0.0015 * a.noche; c.g += 0.006 * a.noche; c.b += 0.013 * a.noche;      // la luna nunca deja el agua en negro
    this.densAgua = THREE.MathUtils.lerp(0.023, 0.030, a.noche);
    this.niebla.color.copy(c);
    this.niebla.density = this.densAgua;
  }

  actualiza(dt, t) {
    const { camara, jugador, renderer } = this.mundo, a = this.amb, cy = camara.position.y;
    const dentro = cy < 0;
    AGUA.uT.value = t;
    AGUA.uNocheA.value = a.noche;

    // Luz bajo el agua: la dirección del sol (o la luna) refractada al entrar, y lo que la superficie deja pasar
    const L = this._v.copy(a.dirSol); if (L.y < 0.06) { L.y = 0.06; L.normalize(); }
    const eta = 1 / 1.333, ci = L.y, k = 1 - eta * eta * (1 - ci * ci);
    AGUA.uLuzDir.value.set(L.x * eta, Math.sqrt(k) - eta * ci + eta * L.y, L.z * eta).normalize();   // = −refract(−L, arriba)
    const pasa = 1 - (0.02 + 0.98 * Math.pow(1 - ci, 5));
    // con el sol bajo entra menos luz por metro de superficie (el haz se abre): ci / cos(refractado)
    const abre = THREE.MathUtils.clamp(ci / Math.sqrt(k), 0.22, 1);
    this.brillo = 0.34 + 0.66 * suave(0.0, 0.62, a.dirSol.y) * (1 - a.noche) + 0.0;
    AGUA.uLuzCol.value.copy(a.sol.color).multiplyScalar(a.sol.intensity / Math.PI * 1.75 * pasa * abre);
    AGUA.uAmbCol.value.copy(a.hemi.color).multiplyScalar(a.hemi.intensity / Math.PI * 1.5 * (a.noche > 0.5 ? 0.5 : this.brillo + 0.15));
    AGUA.uAmbCol.value.r *= 0.62; AGUA.uAmbCol.value.g *= 0.95;
    // …y la que el propio mar dispersa: bajo el agua casi no hay sombras duras
    { const lc = AGUA.uLuzCol.value, k = 0.21 * (lc.r * 0.3 + lc.g * 0.5 + lc.b * 0.2) + 0.05 * (1 - a.noche); const am = AGUA.uAmbCol.value; am.r += 0.50 * k; am.g += 0.92 * k; am.b += k; }
    AGUA.uNadador.value.copy(camara.position);
    if (!jugador.libre && jugador.nadando) AGUA.uNadador.value.y -= 0.25;
    // Agitación: velocidad del nadador, suavizada
    const vel = this._velPrev.sub(camara.position).length() / Math.max(dt, 1e-3);
    this._velPrev.copy(camara.position);
    AGUA.uAgita.value += (Math.min(1, vel / 2.2) - AGUA.uAgita.value) * Math.min(1, dt * 2.5);

    // Niebla: la del agua mientras la cámara esté abajo; al salir se devuelve la del aire
    if (a.revelado) a.revelado.agua = dentro ? 1 : 0;
    if (dentro) this._nieblaAgua();
    else if (this.dentro) { this.niebla.color.copy(this.aire.color); this.niebla.density = this.aire.dens; }
    this.dentro = dentro;

    const px = renderer.getPixelRatio() * renderer.domElement.clientHeight / (2 * Math.tan(THREE.MathUtils.degToRad(camara.fov) / 2));
    // Fondo y velo
    this.cupula.visible = dentro; { const q = a.nubes; if (q?.cima) q.cima.visible = !dentro && q.hay.corona > 0.02; }      // la corona del volcán se pinta al último: desde abajo del agua se veía a través del mar
    if (dentro) { this.cupula.position.copy(camara.position); this.uCup.uCol.value.copy(this.niebla.color); if (!this.mundo.revelado) this.uCup.uCol.value.convertLinearToSRGB(); this.uCup.uProf.value = -cy; }
    this.velo.visible = cy < 0.2;
    if (this.velo.visible) {
      const u = this.uVelo;
      u.uCamY.value = cy; u.uCamXZ.value.set(camara.position.x, camara.position.z);
      u.uAgua.value.copy(dentro ? this.niebla.color : this._col.copy(this.colorAguaSuperficie())); if (!this.mundo.revelado) u.uAgua.value.convertLinearToSRGB();
      u.uLamina.value.copy(a.luzAgua).multiplyScalar(0.6).addScalar(0.04).convertLinearToSRGB();
      u.uRayos.value = 1 - 0.75 * a.noche;
    }
    // Partículas y burbujas
    this.particulas.visible = dentro;
    if (dentro) {
      const u = this.uPart;
      u.uCam.value.copy(camara.position); u.uEsc.value = px;
      u.uCol.value.copy(AGUA.uLuzCol.value).multiplyScalar(0.6).add(AGUA.uAmbCol.value);
    }
    this.burbujas.visible = dentro;
    if (dentro) {
      this.uBurb.uEsc.value = px;
      // Soplo: al sumergirse y luego cada tanto mientras bucea
      const s = this._soplo;
      const bucea = !jugador.libre && jugador.buceo;
      if ((!this._prevDentro && cy < -0.05 && !jugador.libre) || (bucea && t > s.prox)) {
        s.prox = t + 5 + Math.random() * 5;
        camara.getWorldDirection(this._v);
        this.uBurb.uSoplo.value.set(camara.position.x + this._v.x * 0.35, cy, camara.position.z + this._v.z * 0.35, t);
      }
    }
    this._prevDentro = dentro;
    // Cáusticas: sólo cerca del agua (desde muy alto no se distinguen)
    this.sabana.visible = cy < 40;
    if (this.sabana.visible) {
      const { media, paso } = D.meta;
      this.uCau.uCelda.value.set(Math.round((camara.position.x + media) / paso), Math.round((-camara.position.z + media) / paso));
    }
  }

  /** Color del agua somera a la luz del momento (para la lámina al cruzar desde arriba). */
  colorAguaSuperficie() {
    const a = this.amb, lum = a.luzAgua.r * 0.30 + a.luzAgua.g * 0.50 + a.luzAgua.b * 0.20;
    return this.colorAgua.setRGB(0.085 * lum, 0.60 * lum, 0.66 * lum);
  }
}
