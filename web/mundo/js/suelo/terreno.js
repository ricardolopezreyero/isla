// RLR · Isla La Encantada — Ricardo López Reyero
// Terreno por bloques de 200 m con 4 niveles de detalle (4, 8, 20 y 40 m) y faldones para tapar uniones.
// El color sale de una máscara (arena, roca, jardín) que mezcla texturas fotográficas en mosaico.
import * as THREE from 'three';
import { textura } from '../nucleo/carga.js';
import { D } from '../nucleo/datos.js';

const CELDAS = 50;                 // celdas de 4 m por bloque
const PASOS = [1, 2, 5, 10];       // salto de vértices por nivel
const DIST = [420, 900, 1900];     // hasta qué distancia vale cada nivel
/** Cuánto se oscurece el azul del agua al mirar hacia abajo (y = altura de la mirada, −1 a 1). La usan el terreno, el fondo y la cúpula de mar.js: si no son iguales, el borde del fondo se ve como una raya. */
export const GLSL_AZUL = 'float azulHondo(float y){ return 1.0 - 0.72 * pow(max(-y - 0.10, 0.0), 0.75); }';
const VE_HONDO = 430;                     // buceando, hasta aquí (m) se dibujan los bloques del mar profundo: más allá los tapa el agua

function tex(ruta, srgb = true) {
  return textura(ruta, { color: srgb });
}

function texturaSinHuecos() {
  const t = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1, THREE.RGBAFormat);
  t.needsUpdate = true;
  return t;
}

// Lo que comparten el material del terreno y el de su sombra: leer el atlas de huecos y descartar el fragmento.
const GLSL_HUECOS = `
  uniform sampler2D uHuecos;
  uniform vec4 uHuecoCaja[3];
  uniform vec3 uPozos[2];                                     // huecos redondos (x, z, radio) que abre otra capa: capa_buceo.js
  /** Descarta el fragmento si cae en un hueco; devuelve 1 en el borde del hueco y 0 a unos metros. */
  float huecoTerreno(vec3 p){
    float b = 0.0;
    for (int i = 0; i < 2; i++) if (uPozos[i].z > 0.0 && distance(p.xz, uPozos[i].xy) + 0.6 * sin(p.x * 1.3 + p.z * 0.7) * sin(p.z * 1.9) < uPozos[i].z) discard;
    for (int i = 0; i < 3; i++) {
      vec4 c = uHuecoCaja[i];
      vec2 q = (p.xz - c.xy) * c.zw;
      if (c.z > 0.0 && q.x > 0.0 && q.x < 1.0 && q.y > 0.0 && q.y < 1.0) {
        float v = texture2D(uHuecos, vec2((clamp(q.x, 0.004, 0.996) + float(i)) / 3.0, q.y)).r;
        if (v < 0.492) discard;
        b = max(b, 1.0 - smoothstep(0.492, 0.74, v));
      }
    }
    return b;
  }`;

function material() {
  const u = {
    uMask: { value: (() => { const t = textura('./datos/mascaras.png', { color: false, repite: false }); t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; return t; })() },
    tArena: { value: tex('./tex/arena.jpg') }, tPasto: { value: tex('./tex/pasto.jpg') },
    tRoca: { value: tex('./tex/roca.jpg') }, tVolc: { value: tex('./tex/roca_volcanica.jpg') },
    nArena: { value: tex('./tex/arena_n.jpg', false) }, nPasto: { value: tex('./tex/pasto_n.jpg', false) }, nRoca: { value: tex('./tex/roca_n.jpg', false) },
    // Escaneados neutros (promedio 0.5): roca viva y hojarasca. tRoca, tVolc y nRoca quedan para quien los pide desde aquí
    tPena: { value: tex('./tex/escaneo/roca.webp') }, nPena: { value: tex('./tex/escaneo/roca_n.webp', false) },
    tHoja: { value: tex('./tex/escaneo/hojarasca.webp') }, nHoja: { value: tex('./tex/escaneo/hojarasca_n.webp', false) },
    uPasto: { value: new THREE.Vector4(0, 0, 0, 0) },      // zona con pasto hoja por hoja (e, n, radio): ahí el suelo es tierra y penumbra
    uLado: { value: 2 * D.meta.media + D.meta.paso },
    // Huecos del terreno (bocas y tragaluces de las cuevas): un atlas de hasta 3 mosaicos lado a lado con la
    // distancia al hueco (0.5 = borde, < 0.5 = hueco) y la caja (x0, z0, 1/ancho, 1/fondo) que cubre cada uno.
    uHuecos: { value: texturaSinHuecos() },
    uHuecoCaja: { value: [new THREE.Vector4(), new THREE.Vector4(), new THREE.Vector4()] },
    uPozos: { value: [new THREE.Vector3(), new THREE.Vector3()] },
  };
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.95, metalness: 0 });
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vPosM;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
vPosM = position;
// El fondo marino se hunde con la distancia: así el mar nunca «pelea» con él a lo lejos
transformed.y -= smoothstep(-0.15, -1.2, position.y) * distance(cameraPosition, position) * 0.004;`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec3 vPosM;
        uniform sampler2D uMask, tArena, tPasto, nArena, nPasto, tPena, nPena, tHoja, nHoja;
        uniform float uLado; uniform vec4 uPasto; float gParada, gFondo;
        float h21(vec2 p){ uvec2 q = uvec2(ivec2(floor(p))) * uvec2(1597334673u, 3812015801u); return float((q.x ^ q.y) * 1597334673u) * (1.0 / 4294967295.0); }
        float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
          return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
        float fbm(vec2 p){ float s = 0.0, a = 0.5; for(int i=0;i<4;i++){ s += a*vnoise(p); p = p*2.03 + 7.1; a *= 0.5; } return s; }
        vec3 dosEscalas(sampler2D t, vec2 uv, float a, float b){ return mix(texture2D(t, uv / a).rgb, texture2D(t, uv / b).rgb, 0.45); }
        // Repetir sin que se note: dos lecturas corridas al azar por zonas, mezcladas donde el detalle ayuda a esconder la costura
        vec3 suelto(sampler2D t, vec2 p, float m){
          vec2 uv = p / m, dx = dFdx(uv), dy = dFdy(uv); float k = vnoise(p * 0.47 / m) * 8.0, i = floor(k), f = k - i;
          vec2 a = sin(vec2(3.0, 7.0) * i), b = sin(vec2(3.0, 7.0) * (i + 1.0));
          vec3 ca = textureGrad(t, uv + a, dx, dy).rgb, cb = textureGrad(t, uv + b, dx, dy).rgb;
          return mix(ca, cb, smoothstep(0.2, 0.8, f - 0.1 * dot(ca - cb, vec3(1.0)))); }
        vec3 gMk; vec2 gUv; float gSeco, gLejos;
        ${GLSL_AZUL}
        ${GLSL_HUECOS}`)
      .replace('#include <map_fragment>', `
        gUv = vec2(vPosM.x, -vPosM.z);
        gMk = texture2D(uMask, gUv / uLado + 0.5).rgb;
        float alt = vPosM.y;
        float g1 = fbm(gUv * 0.004), g2 = fbm(gUv * 0.035);
        // Bocas de cueva: el suelo se abre y el borde se vuelve roca viva, más oscura hacia adentro
        float gHueco = huecoTerreno(vPosM);
        float gLabio = smoothstep(0.25, 0.7, gHueco + (fbm(gUv * 0.9) - 0.5) * 0.7 * step(0.001, gHueco));
        gMk.g = max(gMk.g, gLabio); gMk.r *= 1.0 - gLabio;
        // Donde la tierra está muy parada no se sostiene ni pasto ni arena: asoma la roca, con orilla quebrada
        gFondo = smoothstep(-1.0, -2.2, alt);
        gParada = 1.0 - inverseTransformDirection(normalize(vNormal), viewMatrix).y;
        float asoma = smoothstep(0.17, 0.30, gParada + (g2 - 0.47) * 0.22) * (1.0 - gMk.b); gMk.g = max(gMk.g, asoma); gMk.r *= 1.0 - asoma;
        // Arena blanca de coral; mojada junto al agua; arrecife y pasto marino en el fondo
        vec3 ar = dosEscalas(tArena, gUv, 3.1, 19.0);
        ar = (0.74 + 0.52 * dot(ar, vec3(0.3333))) * vec3(0.76, 0.655, 0.49);     // arena de coral, clara y tibia (albedo real ≈ 0.6)
        ar = mix(ar, ar * vec3(0.93, 0.89, 0.82), g1 * 0.4);
        // De cerca: granos claros y oscuros, pedacitos de concha y ondas de viento sobre la arena seca
        float cerca = 1.0 - smoothstep(2.0, 14.0, distance(cameraPosition, vPosM));
        float gr = h21(floor(gUv * 420.0)), co = h21(floor(gUv * 61.0) + 9.0);
        vec2 cU = fract(gUv * 61.0) - 0.5, cR = vec2(h21(floor(gUv * 61.0) + 21.0), h21(floor(gUv * 61.0) + 33.0)); cU -= (cR - 0.5) * 0.4; cU = mat2(cos(cR.x * 6.28), -sin(cR.x * 6.28), sin(cR.x * 6.28), cos(cR.x * 6.28)) * cU;
        float cA = atan(cU.y, cU.x), concha = 1.0 - smoothstep(0.7, 1.0, length(cU * vec2(1.0, 1.5 + cR.y)) / ((0.10 + 0.17 * cR.y * cR.y) * (1.0 + 0.22 * sin(cA * 3.0 + cR.x * 9.0) + 0.12 * sin(cA * 5.0 + cR.y * 7.0))));     // astillas de concha, ninguna cuadrada
        ar *= 1.0 + cerca * ((gr - 0.5) * 0.34 + concha * (step(0.990, co) * 0.62 - step(co, 0.007) * 0.42));
        float moj = 1.0 - smoothstep(0.08, 0.7, alt);
        ar = mix(ar, ar * vec3(0.62, 0.56, 0.48), moj * 0.8);
        float arrecife = smoothstep(0.52, 0.62, fbm(gUv * 0.016 + 3.0)) * smoothstep(-1.2, -2.6, alt);
        ar = mix(ar, mix(vec3(0.05, 0.11, 0.08), vec3(0.20, 0.22, 0.12), g2), arrecife * 0.85);
        gLejos = smoothstep(60.0, 420.0, distance(cameraPosition, vPosM));
        // Césped de resort
        vec3 ce = dosEscalas(tPasto, gUv, 4.3, 27.0) * vec3(0.62, 1.05, 0.50) * 1.35;
        ce = mix(ce, ce * vec3(0.72, 0.86, 0.6), g2);
        // Suelo de selva: hojarasca escaneada, tierra oscura y musgo; de lejos se vuelve sotobosque (el hueco entre copas nunca es liso)
        vec3 ho = suelto(tHoja, gUv, 2.3);
        vec3 su = ho * mix(vec3(0.165, 0.112, 0.062), vec3(0.085, 0.064, 0.040), g2) * 2.0;
        float musgo = smoothstep(0.42, 0.72, fbm(gUv * 0.21 + 11.0));
        su = mix(su, ho * vec3(0.060, 0.098, 0.028) * 2.0, musgo * 0.75);
        float mata = fbm(gUv * 0.16), mata2 = fbm(gUv * 0.55 + 5.0);
        vec3 sotobosque = mix(vec3(0.012, 0.026, 0.008), vec3(0.075, 0.125, 0.034), smoothstep(0.25, 0.75, mata * 0.55 + mata2 * 0.45)) * (0.75 + 0.5 * g1);
        su = mix(su, sotobosque, smoothstep(30.0, 105.0, distance(cameraPosition, vPosM)) * 0.92);
        // Roca: caliza clara en la costa, basalto con óxido de ahí para arriba (coladas, repisas y volcán)
        vec3 pe = suelto(tPena, gUv, 5.2), pg = texture2D(tPena, gUv / 43.0).rgb; pe *= 0.45 + 1.1 * pg;
        float oxido = smoothstep(0.45, 0.7, fbm(gUv * 0.012 + 2.0) + (pg.r - 0.5) * 0.3);
        vec3 ro = pe * vec3(0.34, 0.30, 0.245) * 2.0;
        vec3 vo = pe * mix(vec3(0.105, 0.092, 0.088), vec3(0.215, 0.105, 0.068), oxido * 0.8) * 2.0;
        ro = mix(ro, vo, smoothstep(20.0, 75.0, alt + (g2 - 0.47) * 30.0));
        // Capas de la roca: franjas casi a nivel, onduladas, que sólo se ven en la pared. Bajo el agua, costra viva
        float capa = fbm(vec2(alt * 0.55 + g1 * 5.0, g2 * 1.7)); ro *= 1.0 + (capa - 0.47) * 1.5 * smoothstep(0.12, 0.34, gParada);
        ro = mix(ro, pe * mix(vec3(0.20, 0.17, 0.13), vec3(0.17, 0.20, 0.11), smoothstep(0.3, 0.6, fbm(gUv * 0.13 + 3.0))) * 2.0, gFondo);
        ro = mix(ro, ro * 0.6, g1 * 0.5);
        vec3 col = mix(su, ce, gMk.b);
        // Bajo el pasto vivo: tierra y hojarasca; en el césped, verde hondo entre las hojas. A lo lejos vuelve el color de las hojas
        float bajoPasto = uPasto.z > 0.0 ? 1.0 - smoothstep(uPasto.z * 0.45, uPasto.z * 0.95, distance(gUv, uPasto.xy)) : 0.0;
        gSeco = bajoPasto;
        if (bajoPasto > 0.0) {
          float prado = smoothstep(0.25, 0.5, gMk.b);
          vec3 tapete = texture2D(tPasto, gUv / 0.55).rgb * vec3(0.40, 0.86, 0.24);
          col = mix(col, mix(mix(col, su, 0.7), tapete, 0.10 + 0.80 * prado), bajoPasto * smoothstep(1.1, 1.5, alt));
        }
        float dRoca = clamp((gMk.g - 0.5) * 2.2 + (pe.g - 0.5) * 1.3 + 0.5, 0.0, 1.0); dRoca = mix(gMk.g, dRoca, step(0.02, gMk.g));
        col = mix(col, ro, dRoca);
        col = mix(col, ar, gMk.r);
        col *= 1.0 - 0.5 * gHueco * gHueco;
        diffuseColor.rgb = col;`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor = roughness - 0.6 * gMk.r * (1.0 - smoothstep(0.08, 0.7, vPosM.y));`)
      .replace('#include <normal_fragment_maps>', `
        vec3 nA = texture2D(nArena, gUv / 3.1).xyz, nP = texture2D(nPasto, gUv / 4.3).xyz, nR = suelto(nPena, gUv, 5.2), nH = suelto(nHoja, gUv, 2.3);
        nP = mix(mix(nH, vec3(0.5, 0.5, 1.0), gLejos), nP, gMk.b);
        vec3 mapN = mix(mix(nP, nR, gMk.g), nA, gMk.r) * 2.0 - 1.0;
        { // ondas de viento (6–9 cm), quebradas y a manchones; no llegan a la arena mojada
          float d = distance(cameraPosition, vPosM), k = gMk.r * (1.0 - smoothstep(9.0, 38.0, d)) * smoothstep(0.55, 1.1, vPosM.y);
          if (k > 0.01) { vec2 r = vec2(0.821, 0.571); float f = dot(gUv, r) * 58.0 + fbm(gUv * 0.33) * 34.0 + fbm(gUv * 1.3) * 7.0;      // dirección fija: se curva la fase, nunca el eje (lejos del origen se volvía curvas de nivel)
            mapN.xy += r * (cos(f) + 0.35 * cos(2.0 * f + 0.7)) * 0.13 * k * smoothstep(0.35, 0.62, fbm(gUv * 0.19 + 4.0)) + (vec2(h21(floor(gUv * 420.0)), h21(floor(gUv * 420.0) + 3.0)) - 0.5) * 0.30 * k * (1.0 - smoothstep(1.5, 6.0, d));
            vec2 hu = vec2(fbm(gUv * 2.1), fbm(gUv * 2.1 + 17.0)) - 0.5; mapN.xy += hu * 0.35 * k; }
        }
        mapN.xy *= mix(mix(1.15, 0.8, gMk.b), 1.7, gMk.g);
        mapN.xy += (texture2D(nPena, gUv / 19.0).xy - 0.5) * 2.0 * mix(0.45, 1.25, gMk.g) * (1.0 - gMk.b) * (1.0 - gMk.r);      // bultos de 2 a 8 m que la retícula no alcanza a dibujar
        { vec3 nW = inverseTransformDirection(normal, viewMatrix), tE = normalize(vec3(1.0, 0.0, 0.0) - nW * nW.x), tN = normalize(vec3(0.0, 0.0, -1.0) + nW * nW.z);
          normal = normalize((viewMatrix * vec4(normalize(tE * mapN.x + tN * mapN.y + nW * mapN.z), 0.0)).xyz); }`)
      .replace('#include <fog_fragment>', `#ifdef USE_FOG
          // Buceando, el azul se oscurece hacia abajo igual que la cúpula de mar.js: el borde del fondo no se dibuja como una raya
          gl_FragColor.rgb = mix(gl_FragColor.rgb, cameraPosition.y < 0.0 ? fogColor * azulHondo(normalize(vPosM - cameraPosition).y) : fogColor, 1.0 - exp(-fogDensity * fogDensity * vFogDepth * vFogDepth));
        #endif`);
  };
  m.customProgramCacheKey = () => 'terreno-isla';
  m.userData.u = u;
  return m;
}

/** Material de sombra del terreno: igual al de fábrica, pero con los mismos huecos (el sol entra por las bocas). */
function materialSombra(u) {
  const m = new THREE.MeshDepthMaterial();
  m.onBeforeCompile = sh => {
    sh.uniforms.uHuecos = u.uHuecos; sh.uniforms.uHuecoCaja = u.uHuecoCaja; sh.uniforms.uPozos = u.uPozos;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vPosM;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvPosM = position;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vPosM;${GLSL_HUECOS}`)
      .replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nhuecoTerreno(vPosM);');
  };
  m.customProgramCacheKey = () => 'terreno-isla-sombra';
  return m;
}

export class Terreno {
  constructor(escena) {
    this.grupo = new THREE.Group();
    this.grupo.name = 'Terreno';
    escena.add(this.grupo);
    this.mat = material();
    this.u = this.mat.userData.u;               // uniformes y texturas, por si otra capa quiere reutilizarlas (roca, arena…)
    this.matSombra = materialSombra(this.u);
    this.bloques = [];
    const nb = Math.floor((D.k - 1) / CELDAS);
    for (let bi = 0; bi < nb; bi++) for (let bj = 0; bj < nb; bj++) {
      const info = this._rango(bi, bj);
      const { media, paso } = D.meta;
      const cx = -media + (bj + 0.5) * CELDAS * paso, cn = -media + (bi + 0.5) * CELDAS * paso;
      this.bloques.push({ bi, bj, cx, cz: -cn, cy: (info.min + info.max) / 2, nivel: -1, mallas: [null, null, null, null], visible: null, hondo: info.max < -16, risco: info.min < 0 && info.max > 14 });      // hondo: desde arriba no se ve; sólo se dibuja buceando cerca · risco: pared junto al mar, de lejos conserva más detalle o sale con almenas
    }
    this.actualiza(new THREE.Vector3(0, 0, 0), true);
  }

  _rango(bi, bj) {
    let min = 1e9, max = -1e9; const k = D.k, H = D.H;
    for (let i = bi * CELDAS; i <= (bi + 1) * CELDAS; i += 5) for (let j = bj * CELDAS; j <= (bj + 1) * CELDAS; j += 5) {
      const h = H[i * k + j]; if (h < min) min = h; if (h > max) max = h;
    }
    return { min, max };
  }

  _geometria(bi, bj, nivel) {
    const s = PASOS[nivel], n = CELDAS / s + 1, k = D.k, H = D.H, { media, paso } = D.meta;
    const nv = n * n + 4 * n;
    const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3);
    const alt = (i, j) => H[Math.min(k - 1, Math.max(0, i)) * k + Math.min(k - 1, Math.max(0, j))];
    let p = 0;
    for (let a = 0; a < n; a++) for (let b = 0; b < n; b++) {
      const i = bi * CELDAS + a * s, j = bj * CELDAS + b * s;
      pos[p] = -media + j * paso; pos[p + 1] = alt(i, j); pos[p + 2] = media - i * paso;
      const dx = (alt(i, j + 1) - alt(i, j - 1)) / (2 * paso), dn = (alt(i + 1, j) - alt(i - 1, j)) / (2 * paso);
      const l = Math.hypot(dx, 1, dn);
      nor[p] = -dx / l; nor[p + 1] = 1 / l; nor[p + 2] = dn / l;
      p += 3;
    }
    const idx = [];
    for (let a = 0; a < n - 1; a++) for (let b = 0; b < n - 1; b++) {
      const v = a * n + b;
      idx.push(v, v + 1, v + n, v + 1, v + n + 1, v + n);
    }
    // Faldón: copia del borde hundida, para tapar grietas entre niveles
    const caida = 3 + s * 2.5;
    const bordes = [
      Array.from({ length: n }, (_, b) => b),                       // sur (a = 0)
      Array.from({ length: n }, (_, b) => (n - 1) * n + (n - 1 - b)), // norte
      Array.from({ length: n }, (_, a) => (n - 1 - a) * n),         // oeste
      Array.from({ length: n }, (_, a) => a * n + (n - 1)),         // este
    ];
    let base = n * n;
    for (const borde of bordes) {
      for (let q = 0; q < n; q++) {
        const v = borde[q];
        pos[(base + q) * 3] = pos[v * 3]; pos[(base + q) * 3 + 1] = pos[v * 3 + 1] - caida; pos[(base + q) * 3 + 2] = pos[v * 3 + 2];
        nor[(base + q) * 3] = nor[v * 3]; nor[(base + q) * 3 + 1] = nor[v * 3 + 1]; nor[(base + q) * 3 + 2] = nor[v * 3 + 2];
        if (q < n - 1) idx.push(v, base + q, borde[q + 1], borde[q + 1], base + q, base + q + 1);
      }
      base += n;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
    g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(nv * 2), 2));
    g.setIndex(nv > 65535 ? new THREE.BufferAttribute(new Uint32Array(idx), 1) : new THREE.BufferAttribute(new Uint16Array(idx), 1));
    g.computeBoundingSphere();
    return g;
  }

  /**
   * Abre huecos en el terreno (bocas y tragaluces de cuevas). `textura`: atlas de 3 mosaicos lado a lado, canal
   * rojo = 0.5 + distancia/16 m (menos de 0.492 → hueco). `cajas`: hasta 3 de { x0, z0, ancho, fondo } en metros.
   */
  fijaHuecos(textura, cajas) {
    this.u.uHuecos.value = textura;
    this.u.uHuecoCaja.value.forEach((v, i) => { const c = cajas[i]; if (c) v.set(c.x0, c.z0, 1 / c.ancho, 1 / c.fondo); else v.set(0, 0, 0, 0); });
  }

  /** Elige el nivel de detalle de cada bloque según la distancia a la cámara. */
  actualiza(camPos, forzar = false) {
    for (const b of this.bloques) {
      if (b.hondo) {
        const cerca = camPos.y < 0.5 && Math.max(Math.abs(camPos.x - b.cx), Math.abs(camPos.z - b.cz)) < VE_HONDO;
        if (!cerca) { if (b.visible) { b.visible.visible = false; b.visible = null; b.nivel = -1; } continue; }
      }
      const d = Math.hypot(camPos.x - b.cx, camPos.z - b.cz, (camPos.y - b.cy) * 0.6);
      let nivel = d < DIST[0] ? 0 : d < DIST[1] ? 1 : d < DIST[2] ? 2 : 3; if (nivel > 1 && b.risco && (camPos.x - b.cx) * b.cx + (camPos.z - b.cz) * b.cz > 0) nivel = 1;      // sólo si la pared se ve de frente (desde el mar)
      if (!forzar && nivel > b.nivel && d < (DIST[b.nivel] || 1e9) * 1.12) nivel = b.nivel;   // histéresis
      if (nivel === b.nivel) continue;
      if (b.visible) b.visible.visible = false;
      if (!b.mallas[nivel]) {
        const malla = new THREE.Mesh(this._geometria(b.bi, b.bj, nivel), this.mat);
        malla.receiveShadow = true;
        malla.castShadow = nivel === 0;
        malla.customDepthMaterial = this.matSombra;
        malla.matrixAutoUpdate = false;
        b.mallas[nivel] = malla;
        this.grupo.add(malla);
      }
      b.visible = b.mallas[nivel];
      b.visible.visible = true;
      b.nivel = nivel;
    }
  }
}
