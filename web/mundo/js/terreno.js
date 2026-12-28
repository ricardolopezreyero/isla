// RLR · Isla La Encantada — Ricardo López Reyero
// Terreno por bloques de 200 m con 4 niveles de detalle (4, 8, 20 y 40 m) y faldones para tapar uniones.
// El color sale de una máscara (arena, roca, jardín) que mezcla texturas fotográficas en mosaico.
import * as THREE from 'three';
import { D } from './datos.js';

const CELDAS = 50;                 // celdas de 4 m por bloque
const PASOS = [1, 2, 5, 10];       // salto de vértices por nivel
const DIST = [420, 900, 1900];     // hasta qué distancia vale cada nivel

function tex(ruta, srgb = true) {
  const t = new THREE.TextureLoader().load(ruta);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  return t;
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
  /** Descarta el fragmento si cae en un hueco; devuelve 1 en el borde del hueco y 0 a unos metros. */
  float huecoTerreno(vec3 p){
    float b = 0.0;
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
    uMask: { value: (() => { const t = new THREE.TextureLoader().load('./datos/mascaras.png'); t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; return t; })() },
    tArena: { value: tex('./tex/arena.jpg') }, tPasto: { value: tex('./tex/pasto.jpg') },
    tRoca: { value: tex('./tex/roca.jpg') }, tVolc: { value: tex('./tex/roca_volcanica.jpg') },
    nArena: { value: tex('./tex/arena_n.jpg', false) }, nPasto: { value: tex('./tex/pasto_n.jpg', false) }, nRoca: { value: tex('./tex/roca_n.jpg', false) },
    uPasto: { value: new THREE.Vector4(0, 0, 0, 0) },      // zona con pasto hoja por hoja (e, n, radio): ahí el suelo es tierra y penumbra
    uLado: { value: 2 * D.meta.media + D.meta.paso },
    // Huecos del terreno (bocas y tragaluces de las cuevas): un atlas de hasta 3 mosaicos lado a lado con la
    // distancia al hueco (0.5 = borde, < 0.5 = hueco) y la caja (x0, z0, 1/ancho, 1/fondo) que cubre cada uno.
    uHuecos: { value: texturaSinHuecos() },
    uHuecoCaja: { value: [new THREE.Vector4(), new THREE.Vector4(), new THREE.Vector4()] },
  };
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.95, metalness: 0, normalMap: u.nArena.value });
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
        uniform sampler2D uMask, tArena, tPasto, tRoca, tVolc, nArena, nPasto, nRoca;
        uniform float uLado; uniform vec4 uPasto;
        float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
        float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
          return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
        float fbm(vec2 p){ float s = 0.0, a = 0.5; for(int i=0;i<4;i++){ s += a*vnoise(p); p = p*2.03 + 7.1; a *= 0.5; } return s; }
        vec3 dosEscalas(sampler2D t, vec2 uv, float a, float b){ return mix(texture2D(t, uv / a).rgb, texture2D(t, uv / b).rgb, 0.45); }
        vec3 gMk; vec2 gUv;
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
        // Arena blanca de coral; mojada junto al agua; arrecife y pasto marino en el fondo
        vec3 ar = dosEscalas(tArena, gUv, 3.1, 19.0);
        ar = (0.55 + 0.9 * dot(ar, vec3(0.3333))) * vec3(0.66, 0.535, 0.37);      // arena dorada clara (albedo real ≈ 0.5: no se quema al sol)
        ar = mix(ar, ar * vec3(0.90, 0.84, 0.74), g1 * 0.5);
        float moj = 1.0 - smoothstep(0.08, 0.7, alt);
        ar = mix(ar, ar * vec3(0.62, 0.56, 0.48), moj * 0.8);
        float arrecife = smoothstep(0.52, 0.62, fbm(gUv * 0.016 + 3.0)) * smoothstep(-1.2, -2.6, alt);
        ar = mix(ar, mix(vec3(0.05, 0.11, 0.08), vec3(0.20, 0.22, 0.12), g2), arrecife * 0.85);
        // Césped de resort y suelo de selva
        vec3 ce = dosEscalas(tPasto, gUv, 4.3, 27.0) * vec3(0.62, 1.05, 0.50) * 1.35;
        ce = mix(ce, ce * vec3(0.72, 0.86, 0.6), g2);
        vec3 su = mix(vec3(0.05, 0.11, 0.03), vec3(0.14, 0.20, 0.07), g2);
        su = mix(su, texture2D(tPasto, gUv / 6.0).rgb * vec3(0.45, 0.7, 0.35), 0.5);
        // Roca clara en la costa, volcánica oscura arriba
        vec3 ro = dosEscalas(tRoca, gUv, 9.0, 47.0) * vec3(0.95, 0.88, 0.80);
        vec3 vo = dosEscalas(tVolc, gUv, 7.0, 41.0) * vec3(0.36, 0.31, 0.30);
        ro = mix(ro, vo, smoothstep(120.0, 300.0, alt));
        ro = mix(ro, ro * 0.6, g1 * 0.5);
        vec3 col = mix(su, ce, gMk.b);
        // Bajo el pasto vivo: tierra húmeda y hojarasca en sombra; a lo lejos vuelve el color de las hojas
        float bajoPasto = uPasto.z > 0.0 ? 1.0 - smoothstep(uPasto.z * 0.45, uPasto.z * 0.95, distance(gUv, uPasto.xy)) : 0.0;
        if (bajoPasto > 0.0) {
          vec3 tierra = texture2D(tRoca, gUv / 0.9).rgb * vec3(0.20, 0.155, 0.10) + texture2D(tPasto, gUv / 0.7).rgb * vec3(0.10, 0.12, 0.05);
          float prado = smoothstep(0.25, 0.5, gMk.b);
          vec3 tapete = texture2D(tPasto, gUv / 0.55).rgb * vec3(0.40, 0.86, 0.24);                 // césped tupido: verde hondo entre las hojas
          col = mix(col, mix(mix(col * 0.45, tierra, 0.6), tapete, 0.18 + 0.72 * prado), bajoPasto * smoothstep(1.1, 1.5, alt));
        }
        col = mix(col, ro, gMk.g);
        col = mix(col, ar, gMk.r);
        col *= 1.0 - 0.5 * gHueco * gHueco;
        diffuseColor.rgb = col;`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor = roughness - 0.6 * gMk.r * (1.0 - smoothstep(0.08, 0.7, vPosM.y));`)
      .replace('vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;', `
        vec3 nA = texture2D(nArena, gUv / 3.1).xyz, nP = texture2D(nPasto, gUv / 4.3).xyz, nR = texture2D(nRoca, gUv / 9.0).xyz;
        vec3 mapN = mix(mix(nP, nR, gMk.g), nA, gMk.r) * 2.0 - 1.0;
        mapN.xy *= mix(0.8, 1.6, gMk.g);`);
  };
  m.customProgramCacheKey = () => 'terreno-isla';
  m.userData.u = u;
  return m;
}

/** Material de sombra del terreno: igual al de fábrica, pero con los mismos huecos (el sol entra por las bocas). */
function materialSombra(u) {
  const m = new THREE.MeshDepthMaterial();
  m.onBeforeCompile = sh => {
    sh.uniforms.uHuecos = u.uHuecos; sh.uniforms.uHuecoCaja = u.uHuecoCaja;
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
      if (info.max < -16) continue;                       // mar profundo: no se ve el fondo
      const { media, paso } = D.meta;
      const cx = -media + (bj + 0.5) * CELDAS * paso, cn = -media + (bi + 0.5) * CELDAS * paso;
      this.bloques.push({ bi, bj, cx, cz: -cn, cy: (info.min + info.max) / 2, nivel: -1, mallas: [null, null, null, null], visible: null });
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
      const d = Math.hypot(camPos.x - b.cx, camPos.z - b.cz, (camPos.y - b.cy) * 0.6);
      let nivel = d < DIST[0] ? 0 : d < DIST[1] ? 1 : d < DIST[2] ? 2 : 3;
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
