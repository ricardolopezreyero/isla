// RLR · Isla La Encantada — Ricardo López Reyero
// Pasto de verdad: cada hoja es una hoja (geometría, no una foto recortada). Dos familias —césped de resort y pasto
// silvestre con espigas— en losetas que se siembran solas alrededor del caminante, con tres anillos de detalle.
//   · la hoja nace ancha, se dobla, se afina en la punta y tiene su nervio; el color sale del mismo suelo que la sostiene;
//   · las rachas de viento cruzan el jardín en olas y las hojas se abren al paso de quien camina;
//   · la luz atraviesa la hoja a contraluz y la base queda en penumbra;
//   · de lejos nunca baja de un pixel de ancho: no parpadea.
// Dónde crece lo decide capa_vegetacion (`suelo`): nunca sobre calles, casas, piedras ni despejes duros.
// Cómo se dibuja: las matas sembradas viven en una textura por anillo (un renglón por loseta) y en cada vista se arma la lista de las que de
// verdad se ven; con eso todo el pasto son seis llamadas (tres anillos × dos familias) y no se dibuja ni una hoja a espaldas de quien mira.
import * as THREE from 'three';
import { Lista, ANCHO_L } from './enjambre.js';

const h2 = (i, j, k) => { let x = Math.imul(i | 0, 374761393) ^ Math.imul(j | 0, 668265263) ^ Math.imul(k | 0, 2147483629); x = Math.imul(x ^ (x >>> 13), 1274126177); return ((x ^ (x >>> 16)) >>> 0) / 4294967296; };
const azarDe = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

/** Mata: `n` hojas alrededor de un punto. Medidas en «altos de hoja»; el ancho va aparte para poder engrosarlo de lejos. */
function mata(semilla, { n, radio, segs, ancho, caida, abre, espigas = 0 }) {
  const r = azarDe(semilla), P = [], N = [], raiz = [], lado = [], dato = [], idx = [];
  const vert = (c, nn, rz, l, t, id, tipo) => { P.push(...c); N.push(...nn); raiz.push(...rz); lado.push(...l); dato.push(t, id, tipo); return P.length / 3 - 1; };
  for (let b = 0; b < n; b++) {
    const a = r() * 6.283, d = Math.sqrt(r()) * radio, rz = [Math.cos(a) * d, Math.sin(a) * d], g = r() * 6.283, cg = Math.cos(g), sg = Math.sin(g);
    const id = r(), largo = 0.55 + 0.45 * Math.sqrt(r()), w = ancho * (0.7 + r() * 0.6), cae = caida * (0.4 + r() * 1.2), esp = b < espigas;
    const giroL = (r() - 0.5) * 0.9, lx = -Math.sin(g + giroL), lz = Math.cos(g + giroL);
    let e = 1.5708 - abre * r() * (esp ? 0.4 : 1), x = 0, y = 0, ant = null;
    for (let s = 0; s <= segs; s++) {
      const t = s / segs, ce = Math.cos(e), se = Math.sin(e), c = [cg * x, y, sg * x], L = largo * (esp ? 1.45 : 1);
      const nn = [-se * cg * 0.5, ce * 0.5 + 0.62, -se * sg * 0.5], ll = Math.hypot(...nn);
      const perfil = esp ? (t < 0.68 ? 0.28 : 1.1 * Math.sin((t - 0.68) / 0.32 * 3.1416) + 0.05) : (0.72 + 0.28 * Math.sin(Math.min(1, t * 2.4) * 1.5708)) * (1 - Math.pow(t, 2.2));
      const nv = nn.map(v => v / ll), medio = w * perfil;
      if (s === segs) { const p = vert(c, nv, rz, [0, 0, 0], 1, id, esp ? 1 : 0); idx.push(ant[0], ant[1], p); }
      else {
        const i0 = vert(c, nv, rz, [lx * medio, 0.0, lz * medio], t, id, esp ? 1 : 0), i1 = vert(c, nv, rz, [-lx * medio, 0.0, -lz * medio], t, id, esp ? 1 : 0);
        if (ant) idx.push(ant[0], ant[1], i0, ant[1], i1, i0);
        ant = [i0, i1];
      }
      x += Math.max(ce, -0.2) * L / segs; y += se * L / segs; e -= cae / segs * (0.4 + t * 1.3);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  g.setAttribute('raiz', new THREE.Float32BufferAttribute(raiz, 2)); g.setAttribute('lado', new THREE.Float32BufferAttribute(lado, 3));
  g.setAttribute('dato', new THREE.Float32BufferAttribute(dato, 3)); g.setIndex(idx);
  return g;
}

function material(U, clave, silvestre, propios) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.5, metalness: 0, side: THREE.DoubleSide });
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U.comun, U[clave], propios);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        attribute vec2 raiz; attribute vec3 lado; attribute vec3 dato;
        uniform highp sampler2D tMatas; uniform highp usampler2D tQuien;
        vec4 iA, iB; vec2 iG;                                          // iA: x, y, z, giro · iB: alto, escala, tono, seco · iG: pendiente
        void leeMata() {
          int c = gl_InstanceID >> 2; uint q = texelFetch(tQuien, ivec2(c & ${ANCHO_L - 1}, c / ${ANCHO_L}), 0)[gl_InstanceID & 3];
          ivec2 o = ivec2(int(q & 2047u) * 2, int(q >> 11u)); iA = texelFetch(tMatas, o, 0); vec4 b = texelFetch(tMatas, o + ivec2(1, 0), 0);
          iB = vec4(b.x, b.y, fract(b.z), floor(b.z) / 255.0); iG = vec2(floor(b.w / 1024.0), mod(b.w, 1024.0)) / 1023.0 * 6.0 - 3.0;
        }
        uniform float uT, uPix; uniform vec4 uAnillo; uniform vec3 uPie; uniform vec2 uRumboViento; uniform float uViento; uniform sampler2D tPasto;
        varying vec4 vHoja; varying vec3 vSuelo; varying float vCruz, vLejos;
        float gh(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
        float gn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(gh(i), gh(i+vec2(1,0)), f.x), mix(gh(i+vec2(0,1)), gh(i+vec2(1,1)), f.x), f.y); }`)
      .replace('#include <beginnormal_vertex>', `
        leeMata(); float cg = cos(iA.w), sg = sin(iA.w);
        vec3 objectNormal = vec3(normal.x * cg - normal.z * sg, normal.y, normal.x * sg + normal.z * cg);
        objectNormal = normalize(objectNormal + vec3(-iG.x, 0.0, -iG.y) * 0.8);`)
      .replace('#include <begin_vertex>', `
        vec3 suelo = iA.xyz + modelMatrix[3].xyz;
        float dist = distance(cameraPosition, suelo);
        float vida = smoothstep(uAnillo.x, uAnillo.y, dist) * (1.0 - smoothstep(uAnillo.z, uAnillo.w, dist));
        float t = dato.x, alto = iB.x * (0.75 + 0.5 * dato.y) * vida;
        vec2 rz = vec2(raiz.x * cg - raiz.y * sg, raiz.x * sg + raiz.y * cg) * iB.y;
        vec3 q = vec3(position.x * cg - position.z * sg, position.y, position.x * sg + position.z * cg) * alto;
        // Viento: rachas que cruzan el jardín y un temblor propio de cada hoja
        vec2 pw = suelo.xz + rz;
        float racha = gn(pw * 0.11 - uRumboViento * uT * 0.55) ; racha = racha * racha * 1.6;
        float tiembla = sin(uT * (3.0 + dato.y * 2.5) + dato.y * 40.0 + pw.x * 1.3) * 0.5;
        float dobla = t * t * alto * uViento * (0.12 + 0.75 * racha + 0.13 * tiembla);
        q.xz += uRumboViento * dobla + vec2(-uRumboViento.y, uRumboViento.x) * dobla * 0.25 * tiembla;
        q.y -= dobla * (0.25 + 0.5 * racha);
        // Se abre al paso de quien camina
        vec2 huye = pw - uPie.xz; float lp = length(huye) + 1e-3;
        float pisa = (1.0 - smoothstep(0.10, 0.46, lp)) * step(abs(suelo.y - uPie.y), 0.8);
        q.xz += huye / lp * pisa * t * alto * 0.75; q.y *= 1.0 - 0.72 * pisa;
        // Ancho: el suyo de cerca y nunca menos de un pixel de lejos
        vec3 la = vec3(lado.x * cg - lado.z * sg, 0.0, lado.x * sg + lado.z * cg) * iB.y;
        float w = length(la), minimo = dist * uPix * 0.62 * (1.0 - t * 0.75);
        la *= w > 1e-6 ? max(w, minimo) / w * step(0.001, vida) : 0.0;
        vec3 transformed = iA.xyz + vec3(rz.x, dot(iG, rz + q.xz * 0.6), rz.y) + q + la;
        vHoja = vec4(t, dato.y, iB.z, max(iB.w, dato.z)); vCruz = sign(lado.x + lado.z * 0.37) * (w > 1e-6 ? 1.0 : 0.0); vLejos = dist;
        // El color sale del suelo que lo sostiene: mismo mapa y mismas manchas que el terreno
        vec2 gUv = vec2(pw.x, -pw.y);
        vSuelo = textureLod(tPasto, gUv / 4.3, 5.0).rgb;`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec4 vHoja; varying vec3 vSuelo; varying float vCruz, vLejos; uniform vec3 uSolV, uSolC;`)
      .replace('#include <map_fragment>', `
        float t = vHoja.x, id = vHoja.y, tono = vHoja.z, seco = vHoja.w;
        vec3 verde = vSuelo * ${silvestre ? 'vec3(0.60, 1.02, 0.34)' : 'vec3(0.48, 1.08, 0.36)'} * 1.55;
        verde = mix(verde * vec3(0.78, 0.92, 0.72), verde * vec3(1.20, 1.10, 0.82), fract(id * 7.31) * 0.65 + tono * 0.35);
        vec3 paja = vec3(0.33, 0.265, 0.135) * (0.7 + 0.5 * fract(id * 3.7));
        float punta = smoothstep(0.72, 1.0, t) * step(0.55, fract(id * 13.7));
        verde = mix(verde, paja, clamp(punta * 0.6 + step(1.0 - seco * 0.42, fract(id * 5.13)) * 0.8 + step(0.999, seco) * smoothstep(0.35, 0.7, t), 0.0, 1.0));
        verde = mix(vec3(dot(verde, vec3(0.45, 0.45, 0.1))) * vec3(0.80, 0.86, 0.50), verde, smoothstep(0.0, 0.28, t));    // la vaina es más pálida
        float cercaH = 1.0 - smoothstep(1.5, 5.0, vLejos);
        verde *= 1.0 + cercaH * (0.20 * smoothstep(0.35, 0.0, abs(vCruz)) + 0.07 * sin(vCruz * 22.0));           // nervio y estrías
        float hondo = mix(${silvestre ? '0.34' : '0.30'}, 1.0, smoothstep(0.0, ${silvestre ? '0.55' : '0.85'}, t));                          // penumbra de la base
        diffuseColor.rgb = verde * mix(hondo, 0.80, smoothstep(14.0, 34.0, vLejos));`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(0.42, 0.75, smoothstep(2.0, 12.0, vLejos));')
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n#ifdef DOUBLE_SIDED\n normal *= faceDirection;\n#endif')
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        reflectedLight.directSpecular *= 0.55 * smoothstep(0.1, 0.8, vHoja.x); reflectedLight.indirectSpecular *= 0.35 * smoothstep(0.1, 0.8, vHoja.x);
        reflectedLight.indirectDiffuse *= 1.25;
        #if NUM_DIR_LIGHTS > 0
        { float contra = pow(max(dot(normalize(vViewPosition), -uSolV), 0.0), 3.0), paso = 0.35 + 0.65 * smoothstep(0.0, 1.0, length(reflectedLight.directDiffuse) / (length(uSolC * diffuseColor.rgb) * 0.16 + 1e-4));
          reflectedLight.directDiffuse += diffuseColor.rgb * vec3(0.86, 1.05, 0.40) * uSolC * (0.10 + 0.75 * contra) * paso * 0.3183 * smoothstep(0.05, 0.7, vHoja.x); }
        #endif`);
  };
  m.customProgramCacheKey = () => 'pasto-' + clave + silvestre;
  return m;
}

export async function monta(mundo) {
  const cal = mundo.calidad, S = mundo.capas.vegetacion?.suelo, terreno = mundo.capas.terreno?.terreno;
  if (!S || cal.nombre === 'baja') return {};
  const alta = cal.nombre === 'alta', RL = alta ? 42 : 28;
  // Anillos de detalle: de r0 a r1 metros, con losetas de L metros y una mata cada `paso`
  const ANILLOS = {
    pies: { r0: 0, r1: alta ? 4.8 : 3.6, L: 2, paso: alta ? 0.135 : 0.17, max: 90 },
    cerca: { r0: alta ? 3.4 : 2.5, r1: alta ? 13 : 9, L: 4, paso: alta ? 0.185 : 0.24, max: 150 },
    lejos: { r0: alta ? 9 : 6.3, r1: RL, L: 8, paso: alta ? 0.33 : 0.42, max: 240 },
  };
  const U = {
    comun: { uT: { value: 0 }, uPix: { value: 0.001 }, uPie: { value: new THREE.Vector3(0, -999, 0) }, uRumboViento: { value: new THREE.Vector2(0.83, 0.56) }, uViento: { value: 1 }, tPasto: terreno?.u?.tPasto || { value: null }, uSolV: { value: new THREE.Vector3(0, 1, 0) }, uSolC: { value: new THREE.Color(1, 1, 1) } },
    pies: { uAnillo: { value: new THREE.Vector4(-2, -1, ANILLOS.cerca.r0, ANILLOS.pies.r1) } },
    cerca: { uAnillo: { value: new THREE.Vector4(ANILLOS.cerca.r0, ANILLOS.pies.r1, ANILLOS.lejos.r0, ANILLOS.cerca.r1) } },
    lejos: { uAnillo: { value: new THREE.Vector4(ANILLOS.lejos.r0, ANILLOS.cerca.r1, RL * 0.68, RL) } },
  };
  // Césped tropical de resort (San Agustín: hoja ancha, tupido) y silvestre (hoja larga que cae, con espigas)
  const G = {
    pies: { cesped: mata(11, { n: alta ? 40 : 24, radio: 0.12, segs: 3, ancho: 0.0046, caida: 1.5, abre: 1.15 }), silvestre: mata(12, { n: alta ? 26 : 16, radio: 0.13, segs: 5, ancho: 0.0036, caida: 1.7, abre: 0.7, espigas: 1 }) },
    cerca: { cesped: mata(15, { n: alta ? 24 : 16, radio: 0.16, segs: 2, ancho: 0.0072, caida: 1.2, abre: 1.15 }), silvestre: mata(16, { n: 18, radio: 0.16, segs: 2, ancho: 0.0052, caida: 1.6, abre: 0.7, espigas: 1 }) },
    lejos: { cesped: mata(13, { n: 14, radio: 0.24, segs: 1, ancho: 0.017, caida: 0.3, abre: 1.2 }), silvestre: mata(14, { n: 11, radio: 0.24, segs: 2, ancho: 0.010, caida: 1.2, abre: 0.7, espigas: 1 }) },
  };
  const TIPOS = ['cesped', 'silvestre'], grupo = new THREE.Group(); grupo.name = 'pasto'; mundo.escena.add(grupo);
  // Por anillo: la textura de sus matas (dos puntos por mata, un renglón por loseta) y dos mallas, una por familia
  const campo = {}, tramas = [];
  for (const [a, A] of Object.entries(ANILLOS)) {
    const k = Math.round(A.L / A.paso), cabe = k * k, ancho = cabe * 2, filas = A.max + 8, d = new Float32Array(ancho * filas * 4), tex = new THREE.DataTexture(d, ancho, filas, THREE.RGBAFormat, THREE.FloatType);
    tex.needsUpdate = true; const c = campo[a] = { cabe, ancho, d, tex, puesta: false, libres: Array.from({ length: filas }, (_, f) => filas - 1 - f), avisos: Array.from({ length: filas }, (_, f) => ({ start: f * ancho * 4, count: ancho * 4 })), A };
    tex.onUpdate = () => { c.puesta = true; };
    for (const tipo of TIPOS) {
      const lista = new Lista(a === 'lejos' ? 10 : 6), g = new THREE.InstancedBufferGeometry(), base = G[a][tipo]; g.index = base.index; for (const [nombre, at] of Object.entries(base.attributes)) g.setAttribute(nombre, at);
      g.instanceCount = 0; const malla = new THREE.Mesh(g, material(U, a, tipo === 'silvestre', { tMatas: { value: tex }, tQuien: { value: lista.tex } }));
      malla.frustumCulled = false; malla.matrixAutoUpdate = false; malla.receiveShadow = true; malla.castShadow = false; malla.name = 'pasto:' + a + ':' + tipo; malla.raycast = () => {};
      const t = { malla, g, lista, campo: c, anillo: a, cual: tipo === 'silvestre' ? 1 : 0, vp: new Float32Array(16), version: -1 }; tramas.push(t);
      malla.onBeforeRender = (r, e, camara) => cuenta(t, camara); grupo.add(malla);
    }
  }
  let version = 0;
  /** Escoge las matas que se ven desde esa cámara: loseta por loseta y luego mata por mata, sin las que su anillo ya dejó en cero. */
  function cuenta(t, camara) {
    const e = _m.multiplyMatrices(camara.projectionMatrix, camara.matrixWorldInverse).elements; let igual = t.version === version;
    for (let k = 0; k < 16; k++) { const v = Math.fround(e[k]); if (t.vp[k] !== v) { igual = false; t.vp[k] = v; } }
    if (igual) return; t.version = version;
    _f.setFromProjectionMatrix(_m, camara.coordinateSystem, camara.reversedDepth);
    const { d, ancho, A } = t.campo, L = t.lista.d, tope = L.length, pl = _f.planes, o = camara.matrixWorld.elements, cx = o[12], cy = o[13], cz = o[14], r0 = A.r0 * A.r0, r1 = A.r1 * A.r1; let n = 0;
    for (const l of vivas[t.anillo]) {
      const m = t.cual ? l.ns : l.nc; if (!m) continue; let fuera = false, entera = true;
      for (let q = 0; q < 4; q++) { const N = pl[q].normal, s = N.x * l.x + N.y * l.y + N.z * l.z + pl[q].constant; if (s < -l.r) { fuera = true; break; } if (s < l.r) entera = false; }
      if (fuera) continue; const de = t.cual ? t.campo.cabe - m : 0;
      for (let k = de; k < de + m && n < tope; k++) {
        const p = (l.fila * ancho + k * 2) * 4, x = d[p], y = d[p + 1], z = d[p + 2], d2 = (x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2; if (d2 < r0 || d2 > r1) continue;
        if (!entera) { let ve = true; for (let q = 0; q < 4; q++) { const N = pl[q].normal; if (N.x * x + N.y * y + N.z * z + pl[q].constant < -0.75) { ve = false; break; } } if (!ve) continue; }
        L[n++] = (k | l.fila << 11) >>> 0;
      }
    }
    t.lista.n = Math.ceil(n / 2); t.g.instanceCount = n; t.lista.sube();
  }

  /** Siembra una loseta: decide mata por mata si ahí crece pasto, cuál y de qué alto. */
  function siembra(anillo, i, j) {
    const { L, paso } = ANILLOS[anillo], e0 = i * L, n0 = j * L, k = Math.round(L / paso), p = L / k;
    const cercanas = S.huellasCerca(e0 + L / 2, n0 + L / 2, L), datos = { cesped: [], silvestre: [] };
    const y0 = mundo.altura(e0 + L / 2, n0 + L / 2);
    for (let a = 0; a < k; a++) for (let b = 0; b < k; b++) {
      const gi = i * k + a, gj = j * k + b, e = e0 + (a + h2(gi, gj, 1)) * p, n = n0 + (b + h2(gi, gj, 2)) * p, h = mundo.altura(e, n);
      if (h < 1.2) continue;
      const ar = S.arena(e, n), ro = S.roca(e, n), azar = h2(gi, gj, 3);
      if (ar > 0.12 + azar * 0.35 || ro > 0.15 + azar * 0.4) continue;                    // hacia la arena y la roca se va ralo
      const dc = S.distCalle(e, n);
      if (dc < 0.10 || S.enHuellas(cercanas, e, n, 0.22) || S.despejado(e, n) === 2) continue;
      const ja = S.jardin(e, n), mancha = h2(Math.floor(e / 2.7), Math.floor(n / 2.7), 5), ped = S.despejado(e, n) === 1;
      const gx = (mundo.altura(e + 0.4, n) - mundo.altura(e - 0.4, n)) / 0.8, gz = -(mundo.altura(e, n + 0.4) - mundo.altura(e, n - 0.4)) / 0.8, az2 = h2(gi, gj, 4);
      if (ja > 0.32 + azar * 0.12 || ped) {
        const orilla = dc < 0.5 ? 0.85 : 1;                                             // recortado junto a la calle
        datos.cesped.push([e - e0, h - y0 - 0.008, -(n - n0), az2 * 6.283, (0.064 + 0.036 * az2 + 0.014 * mancha) * orilla, 0.9 + azar * 0.3, mancha, 0.06, gx, gz]);
      } else {
        const se = S.selva(e, n); if (azar < 0.12 + se * 0.55) continue;
        if (anillo !== 'lejos' && az2 < 0.35) { datos.cesped.push([e - e0, h - y0 - 0.008, -(n - n0), az2 * 6.283, 0.10 + 0.09 * azar, 1.15, mancha, 0.3, gx, gz]); continue; }
        const orilla = Math.min(1, 0.35 + dc * 0.5);
        datos.silvestre.push([e - e0, h - y0 - 0.012, -(n - n0), az2 * 6.283, (0.20 + 0.34 * azar * (0.5 + mancha)) * orilla * (1 - se * 0.35), 1 + azar * 0.6, mancha, 0.22 + 0.3 * mancha * (1 - se), gx, gz]);
      }
    }
    // A su renglón: el césped desde el principio, el silvestre desde el final
    const c = campo[anillo], fila = c.libres.pop(); let min = 1e9, max = -1e9;
    for (let t = 0; t < 2; t++) { const l = datos[TIPOS[t]]; l.forEach((v, q) => {
      const p = (fila * c.ancho + (t ? c.cabe - l.length + q : q) * 2) * 4, pend = x => Math.round(Math.min(1, Math.max(0, (x + 3) / 6)) * 1023), y = y0 + v[1]; min = Math.min(min, y); max = Math.max(max, y + v[4] * 1.6);
      c.d[p] = e0 + v[0]; c.d[p + 1] = y; c.d[p + 2] = -n0 + v[2]; c.d[p + 3] = v[3]; c.d[p + 4] = v[4]; c.d[p + 5] = v[5]; c.d[p + 6] = Math.floor(Math.min(1, v[7]) * 255) + Math.min(0.998, v[6]); c.d[p + 7] = pend(v[8]) * 1024 + pend(v[9]);
    }); }
    if (c.puesta && !c.tex.updateRanges.includes(c.avisos[fila])) c.tex.updateRanges.push(c.avisos[fila]); c.tex.needsUpdate = true;
    return { fila, nc: datos.cesped.length, ns: datos.silvestre.length, x: e0 + L / 2, y: min > max ? y0 : (min + max) / 2, z: -(n0 + L / 2), r: Math.hypot(L * 0.72 + 0.4, min > max ? 0 : (max - min) / 2), uso: 0 };
  }

  const losetas = { pies: new Map(), cerca: new Map(), lejos: new Map() }, vivas = { pies: [], cerca: [], lejos: [] };
  const _m = new THREE.Matrix4(), _f = new THREE.Frustum();
  let cuadro = 0, pendientes = 1; const ultimo = new THREE.Vector3(1e9, 0, 0), faltan = [];
  /** Elige qué losetas se ven y siembra las que faltan, de la más cercana a la más lejana, sin pasarse de `ms`. */
  function tiende(cam, ms) {
    const ce = cam.x, cn = -cam.z, alt = cam.y - mundo.altura(ce, cn), visible = alt < 26 && alt > -3; grupo.visible = visible; if (!visible) return;
    if (!pendientes && ultimo.distanceToSquared(cam) < 0.2) return;                      // parado o casi: lo sembrado sirve
    const t0 = performance.now(); cuadro++; ultimo.copy(cam); faltan.length = 0; let hechas = 0;
    version++;
    for (const [anillo, { L, r0, r1, max }] of Object.entries(ANILLOS)) {
      const mapa = losetas[anillo], d2 = L * 0.72, V = vivas[anillo]; V.length = 0;
      for (let i = Math.floor((ce - r1) / L); i <= Math.floor((ce + r1) / L); i++) for (let j = Math.floor((cn - r1) / L); j <= Math.floor((cn + r1) / L); j++) {
        const d = Math.hypot((i + 0.5) * L - ce, (j + 0.5) * L - cn); if (d > r1 + d2 || Math.hypot(d, alt) + d2 < r0) continue;
        const k = i * 8192 + j, l = mapa.get(k);
        if (l) { l.uso = cuadro; V.push(l); } else faltan.push([d, anillo, i, j, k]);
      }
    }
    faltan.sort((a, b) => a[0] - b[0]);
    for (const [, anillo, i, j, k] of faltan) {
      const mapa = losetas[anillo], c = campo[anillo];
      if (!c.libres.length) { let vieja = null, clave; for (const [q, l] of mapa) if (l.uso < cuadro && (!vieja || l.uso < vieja.uso)) { vieja = l; clave = q; } if (!vieja) continue; mapa.delete(clave); c.libres.push(vieja.fila); }      // se reusa el renglón de la que lleva más sin verse
      const l = siembra(anillo, i, j); l.uso = cuadro; mapa.set(k, l); vivas[anillo].push(l); hechas++; if (performance.now() - t0 > ms) break;
    }
    pendientes = faltan.length - hechas;
  }
  tiende(mundo.camara.position, 1500);
  console.info(`[pasto] ${Object.values(losetas).reduce((s, m) => s + m.size, 0)} losetas sembradas`);
  return {
    /** Las texturas de datos no las suelta three solo. */
    desmonta() { for (const c of Object.values(campo)) c.tex.dispose(); for (const t of tramas) t.lista.tex.dispose(); },
    actualiza(dt, t) {
      const c = U.comun, cam = mundo.camara, amb = mundo.amb;
      c.uT.value = t; c.uPix.value = 2 * Math.tan(cam.fov * Math.PI / 360) / mundo.renderer.domElement.height;
      c.uSolV.value.copy(amb.dirSol).transformDirection(cam.matrixWorldInverse); c.uSolC.value.copy(amb.sol.color).multiplyScalar(amb.sol.intensity);
      const pie = mundo.capas.yo?.pos || mundo.jugador.pos; if (pie && !mundo.jugador.libre) c.uPie.value.copy(pie); else c.uPie.value.y = -999;
      c.uViento.value = 0.75 + 0.25 * Math.sin(t * 0.13);
      tiende(cam.position, mundo.q.has('captura') ? 500 : 2.5);
      if (terreno?.u?.uPasto) terreno.u.uPasto.value.set(cam.position.x, -cam.position.z, RL * (grupo.visible ? 1 : 0), 1);
    },
  };
}
