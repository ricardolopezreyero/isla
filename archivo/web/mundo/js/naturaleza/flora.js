// RLR · Isla La Encantada — Ricardo López Reyero
// ARCHIVADO el 29-dic-2026: así se dibujaban plantas y pasto antes del enjambre (una llamada por especie, una por loseta). No se usa; se guarda de referencia.
// Flora de la isla: el JARDÍN BOTÁNICO. Cada especie es una función que arma su malla (tronco, ramas, hojas, flores y
// frutos) y devuelve dos versiones: «cerca» (todo el detalle, se mece con el viento) y «lejos» (silueta de pocos
// triángulos para ver la selva entera).
// Las HOJAS son de verdad: escaneos CC0 de Poly Haven horneados como ramas, frondas, hojas y flores en un atlas (color con
// alfa + normal + cuánta luz deja pasar) por herramientas/materiales/flora.py; las CORTEZAS, tiras escaneadas que se
// repiten en metros reales. Toda la flora comparte un material: cada especie cuesta una sola llamada de dibujo.
// Para cambiar una planta: su función (palma, arbol, platanera, mata…) más abajo. Para cambiar una hoja o agregar otra:
// la receta en flora.py. Para cambiar DÓNDE crece: capa_vegetacion.js. Créditos: tex/flora/CREDITOS.md.
import * as THREE from 'three';
import { imagenDe } from '../nucleo/red.js';

// ── Azar determinista ───────────────────────────────────────────────────────────────────────
export function azarDe(semilla) {
  let s = semilla >>> 0 || 1;
  return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const lerp = (a, b, t) => a + (b - a) * t;
const rango = (r, [a, b]) => a + r() * (b - a);
const mez = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
const por = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const terna = c => c.length ? c : [c, c, c];

// ── Texturas escaneadas ─────────────────────────────────────────────────────────────────────
const TILES = {};                                            // azulejo → [u, v, ancho, alto] en el atlas (hojas.json)
const CAPAS = { palma: 1, rugosa: 2, lisa: 3, liquen: 4, tallo: 5, oscura: 6 };                       // corteza → capa de la tira (en el orden de flora.py)
const METROS = { palma: [0.52, 1.05], rugosa: [1.0, 1.0], lisa: [0.65, 1.3], liquen: [1.2, 1.2], tallo: [0.55, 0.55], oscura: [0.9, 0.9] };   // lo que mide cada corteza de verdad

/** Descarga el atlas y las cortezas. Se espera antes de llamar a `especies`. */
let enCamino = null;
export const cargaFlora = calidad => (enCamino ??= descarga(calidad));                       // una sola vez: la comparten la selva y los árboles de las casas
export const AZULEJOS = TILES;
async function descarga(calidad) {
  const baja = calidad?.nombre === 'baja', suf = baja ? '_baja' : '', url = n => new URL(`../../tex/flora/${n}`, import.meta.url).href;
  const hoja = (n, espacio) => imagenDe(url(n)).then(i => { const t = new THREE.Texture(i); t.needsUpdate = true; t.flipY = false; t.premultiplyAlpha = false; t.colorSpace = espacio; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = baja ? 2 : 6; return t; });
  const tira = async (n, espacio) => {                       // tira horizontal de cortezas cuadradas → textura por capas
    const img = await imagenDe(url(n));
    const L = img.height, K = Math.round(img.width / L), cv = document.createElement('canvas'), datos = new Uint8Array(L * L * 4 * K); cv.width = cv.height = L;
    const g = cv.getContext('2d', { willReadFrequently: true });
    for (let k = 0; k < K; k++) { g.drawImage(img, -k * L, 0); datos.set(g.getImageData(0, 0, L, L).data, k * L * L * 4); }
    const t = new THREE.DataArrayTexture(datos, L, L, K);
    t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.colorSpace = espacio; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = baja ? 2 : 6; t.needsUpdate = true;
    return t;
  };
  const [J, color, normal, corteza, cortezaN] = await Promise.all([
    fetch(url('hojas.json')).then(r => r.json()), hoja(`hojas${suf}.webp`, THREE.SRGBColorSpace), hoja(`hojas_n${suf}.webp`, THREE.NoColorSpace),
    tira(`cortezas${suf}.webp`, THREE.SRGBColorSpace), tira(`cortezas_n${suf}.webp`, THREE.NoColorSpace)]);
  Object.assign(TILES, J);
  return { color, normal, corteza, cortezaN, lado: color.image.width };
}

// ── Materiales: uno para toda la flora (viento, luz que atraviesa la hoja, recorte por alfa) ───────
export const uViento = { value: 0 };
const MECE = `
          vec3 ip = instanceMatrix[3].xyz;
          float fase = ip.x * 0.11 + ip.z * 0.13;
          float w1 = sin(uT * 1.1 + fase + position.y * 0.15), w2 = sin(uT * 2.7 + fase * 1.7 + position.x * 0.8 + position.z * 0.6), w3 = sin(uT * 6.1 + position.x * 3.7 + position.y * 2.9 + fase);
          transformed.x += viento * (w1 * 0.15 + w2 * 0.045 + w3 * 0.010);
          transformed.z += viento * (w1 * 0.085 - w2 * 0.04 + w3 * 0.008);
          transformed.y += viento * (w2 * 0.03 + w3 * 0.010);`;
function materialesFlora(tex) {
  const U = {
    uT: uViento, uSolV: { value: new THREE.Vector3(0, 1, 0) }, uSolC: { value: new THREE.Color(1, 1, 1) },
    uCerca: { value: new THREE.Vector3(0, 0, 0) },        // x, z del centro de la zona «cerca» y su radio
    uEnc: { value: new THREE.Vector2(30, 40) },           // plantas chicas: se encogen entre estas distancias
    uEncT: { value: new THREE.Vector2(20, 28) },          // tapiz (pasto, helechos del suelo)
    tHojaN: { value: tex.normal }, tCorteza: { value: tex.corteza }, tCortezaN: { value: tex.cortezaN }, uLado: { value: tex.lado },
  };
  const crea = (clave, { instancias = true, encoge = null, origen = false } = {}) => {
    const m = new THREE.MeshStandardMaterial({ map: tex.color, alphaTest: 0.5, alphaToCoverage: true, side: THREE.DoubleSide, roughness: 0.56, metalness: 0, vertexColors: true });
    m.onBeforeCompile = sh => {
      Object.assign(sh.uniforms, U);
      sh.vertexShader = sh.vertexShader
        .replace('#include <common>', `#include <common>\n${instancias ? 'attribute float viento; attribute vec4 corteza; varying vec4 vCorteza;' : ''}\n${origen ? 'attribute vec2 origen;' : ''}\nuniform float uT; uniform vec3 uCerca; uniform vec2 uEnc; uniform vec2 uEncT;`)
        .replace('#include <begin_vertex>', `#include <begin_vertex>
        ${instancias ? `vCorteza = corteza;
        #ifdef USE_INSTANCING
          ${MECE}
          ${encoge ? `transformed *= 1.0 - smoothstep(${encoge}.x, ${encoge}.y, distance(cameraPosition.xz, ip.xz));` : ''}
        #endif` : ''}
        ${origen ? 'if (distance(origen * 0.01 + modelMatrix[3].xz, uCerca.xy) < uCerca.z) transformed = vec3(0.0);' : ''}`);
      sh.fragmentShader = sh.fragmentShader
        .replace('#include <common>', `#include <common>
        uniform vec3 uSolV, uSolC; uniform sampler2D tHojaN; uniform mediump sampler2DArray tCorteza, tCortezaN; uniform float uLado;
        ${instancias ? 'varying vec4 vCorteza;' : 'const vec4 vCorteza = vec4(0.0, 0.0, 0.0, 1.0);'}
        /** Marco tangente sacado de la pantalla: sirve para tarjetas, tubos y hojas sin guardar tangentes. */
        void marcoUV(vec3 P, vec2 uv, out vec3 T, out vec3 B, out vec3 N) {
          vec3 q0 = dFdx(P), q1 = dFdy(P); vec2 s0 = dFdx(uv), s1 = dFdy(uv); float d = s0.x * s1.y - s1.x * s0.y; d = d < 0.0 ? -1.0 : 1.0;
          T = (q0 * s1.y - q1 * s0.y) * d; B = (q0 * s1.x - q1 * s0.x) * d; N = cross(q0, q1);      // B hacia arriba de la imagen (v crece hacia abajo)
          T /= length(T) + 1e-9; B /= length(B) + 1e-9; N /= length(N) + 1e-12;
        }`)
        // Color: la hoja del atlas o, si el triángulo es tronco, su corteza repetida en metros
        .replace('#include <map_fragment>', `
        vec2 hx = dFdx(vMapUv), hy = dFdy(vMapUv); float nivel = max(0.0, 0.5 * log2(max(dot(hx, hx), dot(hy, hy)) * uLado * uLado + 1e-9));
        float capaC = floor(vCorteza.z + 0.5); bool esCorteza = capaC > 0.5;
        ${instancias ? 'float macizo = vCorteza.w;' : 'float macizo = vMapUv.y < 0.5 ? 1.0 : vMapUv.y < 0.93 ? 0.0 : 0.5;     // de lejos: ramas de copa en la mitad alta del atlas, frondas y hojas sueltas abajo, cortezas al fondo'}
        vec2 cx = dFdx(vCorteza.xy), cy = dFdy(vCorteza.xy); vec4 texel;
        if (esCorteza) texel = vec4(textureGrad(tCorteza, vec3(vCorteza.xy, capaC - 1.0), cx, cy).rgb, 1.0);
        else { texel = textureGrad(map, vMapUv, hx, hy); texel.a = min(1.0, texel.a * (1.0 + nivel * (macizo < 0.25 ? 0.12 : 0.07))); }     // los folíolos, más delgados, pierden más cobertura en los niveles chicos
        diffuseColor *= texel;`)
        .replace('#include <color_fragment>', `#include <color_fragment>
        float sinSol = 1.0 - smoothstep(0.7, 1.6, max(uSolC.r, max(uSolC.g, uSolC.b)));      // de noche el ojo casi no ve color, y el rojo es lo primero que se apaga
        vec3 deNoche = mix(diffuseColor.rgb, vec3(dot(diffuseColor.rgb, vec3(0.06, 0.62, 0.32))), 0.55);
        deNoche.r -= 0.65 * max(0.0, deNoche.r - max(deNoche.g, deNoche.b)); deNoche.b -= 0.45 * max(0.0, deNoche.b - max(deNoche.g, deNoche.r));
        diffuseColor.rgb = mix(diffuseColor.rgb, deNoche, sinSol);`)       // va después del color por vértice: ahí vive el rojo de las flores
        .replace('#include <alphatest_fragment>', `
        {                                                   // orilla: nítida de cerca; de lejos, tantas muestras del píxel como hoja haya en él (no se engorda ni se deslava)
          vec3 plano = cross(dFdx(vViewPosition), dFdy(vViewPosition)); float canto = abs(dot(plano, normalize(vViewPosition))) / (length(plano) + 1e-12);
          float a = diffuseColor.a, duro = clamp((a - 0.5) / max(fwidth(a), 1e-4) + 0.5, 0.0, 1.0);
          float grano = fract(52.9829189 * fract(dot(gl_FragCoord.xy + floor(vViewPosition.z * 7.0) * 5.588, vec2(0.06711056, 0.00583715)))) - 0.5;
          diffuseColor.a = mix(duro, clamp(a * 1.12 + grano * 0.30 * smoothstep(0.2, 0.5, a), 0.0, 1.0), smoothstep(1.0, 2.6, nivel) * step(a, 0.985));
          if (macizo > 0.75) diffuseColor.a *= smoothstep(0.11, 0.23, canto);                       // una rama vista de canto no se dibuja como raya
          if (diffuseColor.a < 0.2) discard;
        }`)
        .replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>
        #ifdef DOUBLE_SIDED
          normal *= faceDirection;
        #endif
        float pasaLuz = 0.0;
        {
          vec3 T, B, N, red = normal;
          if (esCorteza) {
            vec3 nt = textureGrad(tCortezaN, vec3(vCorteza.xy, capaC - 1.0), cx, cy).xyz * 2.0 - 1.0;
            marcoUV(-vViewPosition, vCorteza.xy, T, B, N); normal = normalize(red * max(nt.z, 0.2) + (T * nt.x + B * nt.y) * 1.5);
          } else {
            vec3 nt = textureGrad(tHojaN, vMapUv, hx, hy).xyz; pasaLuz = nt.z; nt.xy = nt.xy * 2.0 - 1.0; float z = sqrt(max(0.05, 1.0 - dot(nt.xy, nt.xy)));
            ${instancias ? '' : 'if (nivel < 4.5)'} if (macizo > 0.75 || macizo < 0.25) {
              marcoUV(-vViewPosition, vMapUv, T, B, N);
              if (macizo > 0.5) normal = normalize(mix(red, normalize(T * nt.x + B * nt.y + N * z), 0.52 * (1.0 - smoothstep(2.2, 4.5, nivel))));    // copa redonda + cada hoja
              else normal = normalize(red * faceDirection * z + (T * nt.x + B * nt.y) * 0.9);                                                      // hoja suelta: haz y envés
            }
          }
        }`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = esCorteza ? 0.88 : mix(roughness, 0.92, smoothstep(0.5, 3.5, nivel));')
        // de lejos las hojas brillan cada una a su lado: la copa se ve mate
        // Luz que atraviesa la hoja (sólo donde de verdad le da el sol: usa la sombra ya calculada)
        .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        reflectedLight.directSpecular *= esCorteza ? 0.5 : mix(0.62, 0.22, smoothstep(0.5, 3.0, nivel)); reflectedLight.indirectSpecular *= esCorteza ? 0.25 : mix(0.42, 0.10, smoothstep(0.5, 3.0, nivel)); reflectedLight.indirectDiffuse *= esCorteza ? 1.15 : 1.32;
        #if NUM_DIR_LIGHTS > 0
        if (pasaLuz > 0.02) {
          float atras = max(dot(-normal, directLight.direction), 0.0), halo = pow(max(dot(-geometryViewDir, directLight.direction), 0.0), 5.0);
          vec3 savia = diffuseColor.rgb * mix(vec3(1.0), vec3(0.94, 1.12, 0.48), step(diffuseColor.r, diffuseColor.g * 1.12) * step(diffuseColor.b, diffuseColor.g));   // verdes: pasa más amarillo; pétalos: su propio color
          reflectedLight.directDiffuse += savia * directLight.color * pasaLuz * (0.10 + 0.62 * atras + 0.85 * halo) * RECIPROCAL_PI;
          reflectedLight.directDiffuse += savia * uSolC * pasaLuz * (macizo > 0.75 ? 1.0 : 0.7) * (0.05 + 0.10 * pow(max(dot(-geometryViewDir, uSolV), 0.0), 3.0));             // dentro de la copa la luz rebota de hoja en hoja: ninguna queda negra
        }
        #endif`);
    };
    m.customProgramCacheKey = () => 'flora-' + clave;
    return m;
  };
  // Sombras: la misma hoja, un nivel más nítida (si no, de tan chica se vuelve un cuadro) y mecida igual
  const sombra = new THREE.MeshDepthMaterial({ map: tex.color, alphaTest: 0.5, side: THREE.DoubleSide });
  const recorta = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', 'diffuseColor.a = texture2D(map, vMapUv, -1.2).a * 1.25;'); };
  sombra.onBeforeCompile = sh => { Object.assign(sh.uniforms, U); recorta(sh); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float viento; uniform float uT;').replace('#include <begin_vertex>', `#include <begin_vertex>\n#ifdef USE_INSTANCING${MECE}\n#endif`); };
  sombra.customProgramCacheKey = () => 'flora-sombra';
  return {
    U, mapa: tex.color, recorta, sombra,
    cerca: crea('cerca'),
    chico: crea('chico', { encoge: 'uEnc' }),
    tapiz: crea('tapiz', { encoge: 'uEncT' }),
    lejos: crea('lejos', { instancias: false, origen: true }),
  };
}

// ── Constructor de mallas ───────────────────────────────────────────────────────────────────
const COPA = /^(rama|flor(Bugan|Masa)|racimo|pasto)/, SOLIDO = /^liso$/;
class Malla {
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.v = []; this.k = []; this.i = []; this.tile('liso'); }
  /** Azulejo activo. Guarda también si es corteza (capa) y si su normal es de copa (1), sólida (0.5) o de hoja suelta (0). */
  tile(nombre) { this.t = TILES[nombre] || [0, 0, 1, 1]; this.capa = CAPAS[nombre] || 0; this.nombre = nombre; this.mac = COPA.test(nombre) ? 1 : SOLIDO.test(nombre) || this.capa ? 0.5 : 0; return this; }
  vert(x, y, z, nx, ny, nz, u, v, col = 1, viento = 0, cu = 0, cv = 0) {
    const t = this.t, l = Math.hypot(nx, ny, nz) || 1;
    this.p.push(x, y, z); this.n.push(nx / l, ny / l, nz / l); this.u.push(t[0] + u * t[2], t[1] + v * t[3]);
    if (col.length) this.c.push(col[0], col[1], col[2]); else this.c.push(col, col, col);
    this.v.push(viento); this.k.push(cu, cv, this.capa, this.mac);
    return this.p.length / 3 - 1;
  }
  cuad(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  tri(a, b, c) { this.i.push(a, b, c); }
  geo() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    g.setAttribute('viento', new THREE.Float32BufferAttribute(this.v, 1));
    g.setAttribute('corteza', new THREE.Float32BufferAttribute(this.k, 4));
    g.setIndex(this.i);
    g.computeBoundingSphere();
    return g;
  }
  /** Datos crudos para hornear la versión lejana en la malla de su bloque. */
  datos() { return { p: new Float32Array(this.p), n: new Float32Array(this.n), u: new Float32Array(this.u), c: new Float32Array(this.c), i: new Uint16Array(this.i), ligera: this.ligera ? new Uint16Array(this.ligera) : null }; }
  /** Segunda lista de triángulos, más barata, sobre los MISMOS vértices (palmas muy lejanas). */
  cuadLigero(a, b, c, d) { (this.ligera ||= []).push(a, b, c, a, c, d); }
}

/**
 * Tubo que sigue una lista de puntos {x, y, z, r, w (viento), c (color), l (lóbulos)}; los anillos van perpendiculares al
 * recorrido. `l` > 0 abre costillas de raíz en ese anillo. La corteza se repite en metros reales.
 */
function tubo(M, pts, lados, { vm = 1.3, col = 1, costillas = 5, fase = 0 } = {}) {
  const filas = [], me = METROS[M.nombre] || [1, 1], rm = pts[Math.min(1, pts.length - 1)].r, rep = Math.max(1, Math.round(6.283 * rm / me[0]));
  let largo = 0;
  for (let k = 0; k < pts.length; k++) {
    const p = pts[k], a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)];
    if (k) largo += Math.hypot(p.x - a.x, p.y - a.y, p.z - a.z);
    let tx = b.x - a.x, ty = b.y - a.y, tz = b.z - a.z; const tl = Math.hypot(tx, ty, tz) || 1; tx /= tl; ty /= tl; tz /= tl;
    // marco: N1 = T × ref, N2 = T × N1
    let rx = 0, ry = 0, rz = 1; if (Math.abs(tz) > 0.9) { rx = 1; rz = 0; }
    let ax = ty * rz - tz * ry, ay = tz * rx - tx * rz, az = tx * ry - ty * rx; const al = Math.hypot(ax, ay, az) || 1; ax /= al; ay /= al; az /= al;
    const bx = ty * az - tz * ay, by = tz * ax - tx * az, bz = tx * ay - ty * ax;
    const fila = [], x2 = largo / vm % 2, vv = x2 > 1 ? 2 - x2 : x2;
    for (let s = 0; s <= lados; s++) {
      const an = s / lados * 6.2832, ca = Math.cos(an), sa = Math.sin(an), nx = ax * ca + bx * sa, ny = ay * ca + by * sa, nz = az * ca + bz * sa;
      const R = p.r * (p.l ? 1 + p.l * Math.pow(0.5 + 0.5 * Math.cos(an * costillas + fase), 2) : 1);
      fila.push(M.vert(p.x + nx * R, p.y + ny * R, p.z + nz * R, nx, ny + 0.1 + (p.l || 0) * 0.5, nz, s / lados, vv, p.c ?? col, p.w || 0, s / lados * rep, -largo / me[1]));
    }
    filas.push(fila);
  }
  for (let k = 0; k < filas.length - 1; k++) for (let s = 0; s < lados; s++) M.cuad(filas[k][s], filas[k + 1][s], filas[k + 1][s + 1], filas[k][s + 1]);
}

/**
 * Hoja en tira que se arquea: nace en (x, y, z) con rumbo y elevación, y va cayendo. `quilla` > 0 pliega las
 * alas hacia arriba (V), < 0 las deja colgar. `plano`: sin vértice central (versión barata). `faldon`: la mitad de
 * afuera de cada ala cae ese ángulo de más (folíolos de palma). `tuerce`: gira la hoja sobre su eje hacia la punta.
 */
function hoja(M, o) {
  const { x, y, z, rumbo, elev, largo, ancho, segs = 4, caida = 1, quilla = 0, col = 1, colPunta = null, viento = 1, vientoBase = 0, plano = false, rd = null, perfil = null, u0 = 0, u1 = 1, faldon = 0, tuerce = 0, ladeo = 0 } = o;
  const cr = Math.cos(rumbo), sr = Math.sin(rumbo);
  let d = 0, h = 0, e = elev, ant = null;
  for (let k = 0; k <= segs; k++) {
    const s = k / segs, w = ancho * (perfil ? perfil(s) : 1), ce = Math.cos(e), se = Math.sin(e), tw = ladeo + tuerce * s * s, ct = Math.cos(tw), st = Math.sin(tw);
    const px = x + cr * d, py = y + h, pz = z + sr * d;
    let nx = -se * cr, ny = ce, nz = -se * sr, lx = -sr, ly = 0, lz = cr;
    if (tw) { const ax = lx * ct + nx * st, ay = ny * st, az = lz * ct + nz * st; nx = nx * ct - lx * st; ny = ny * ct; nz = nz * ct - lz * st; lx = ax; ly = ay; lz = az; }
    const c = colPunta ? mez(col, colPunta, s) : col, wv = vientoBase + viento * s * s, uu = u0 + (u1 - u0) * s;
    /** Punto del ala `lado` (±1) a la fracción f del ancho, con la quilla q acumulada. */
    const ala = (lado, f, q, ox, on, F = 1) => { const cq = Math.cos(q), sq = Math.sin(q), a = ox + cq * w * f, b = on + sq * w * f; return [a, b, M.vert(px + lx * a * lado + nx * b, py + ly * a * lado + ny * b, pz + lz * a * lado + nz * b, nx * cq - lx * sq * lado, ny * cq - ly * sq * lado + 0.12, nz * cq - lz * sq * lado, uu, 0.5 - 0.5 * lado * F, c, wv)]; };
    let fila;
    if (faldon) { const A = ala(1, 0.5, quilla, 0, 0, 0.5), B = ala(-1, 0.5, quilla, 0, 0, 0.5); fila = [ala(1, 0.5, quilla - faldon, A[0], A[1])[2], A[2], M.vert(px, py, pz, nx, ny + 0.12, nz, uu, 0.5, c, wv), B[2], ala(-1, 0.5, quilla - faldon, B[0], B[1])[2]]; }
    else { const a = ala(1, 1, quilla, 0, 0)[2], b = ala(-1, 1, quilla, 0, 0)[2]; fila = plano ? [a, b] : [a, M.vert(px, py, pz, nx, ny + 0.12, nz, uu, 0.5, c, wv), b]; }
    if (ant) for (let q = 0; q < fila.length - 1; q++) M.cuad(ant[q], fila[q], fila[q + 1], ant[q + 1]);
    ant = fila;
    const paso = largo / segs;
    d += ce * paso; h += se * paso;
    e -= caida / segs * (0.5 + s * 1.2) * (rd ? 0.85 + rd() * 0.3 : 1);
  }
  return { x: x + cr * d, y: y + h, z: z + sr * d, e };
}

const _N = new THREE.Vector3(), _U = new THREE.Vector3(), _V = new THREE.Vector3(), _Y = new THREE.Vector3(0, 1, 0), _X = new THREE.Vector3(1, 0, 0);
/** Tarjeta de follaje centrada en (px, py, pz), perpendicular a (nx, ny, nz); la normal de luz sale del centro `cn` (copa redonda). */
function tarjeta(M, px, py, pz, nx, ny, nz, tam, giro, col, viento, cn) {
  _N.set(nx, ny, nz).normalize();
  _U.crossVectors(_N, Math.abs(_N.y) > 0.92 ? _X : _Y).normalize(); _V.crossVectors(_N, _U);
  const cg = Math.cos(giro) * tam, sg = Math.sin(giro) * tam;
  const ux = _U.x * cg + _V.x * sg, uy = _U.y * cg + _V.y * sg, uz = _U.z * cg + _V.z * sg, vx = _V.x * cg - _U.x * sg, vy = _V.y * cg - _U.y * sg, vz = _V.z * cg - _U.z * sg;
  const q = [[-1, -1, 0, 0], [1, -1, 1, 0], [1, 1, 1, 1], [-1, 1, 0, 1]].map(([a, b, tu, tv]) => {
    const x = px + ux * a + vx * b, y = py + uy * a + vy * b, z = pz + uz * a + vz * b;
    return M.vert(x, y, z, x - cn[0] + _N.x * tam * 0.4, y - cn[1] + _N.y * tam * 0.4, z - cn[2] + _N.z * tam * 0.4, tu, tv, col, viento);
  });
  M.cuad(q[0], q[1], q[2], q[3]);
}

/**
 * Rama: tarjeta que NACE en (x, y, z) y crece `tam` metros hacia d, girada sobre su eje y vencida por su peso. Adentro de
 * la copa va en penumbra (`hondo`) y se aclara hacia la punta.
 */
function rama(M, x, y, z, dx, dy, dz, tam, giro, col, viento, cn, { hondo = 0.55, vence = 0.16, segs = 2, ancho = 1 } = {}) {
  _N.set(dx, dy, dz).normalize(); const D = [_N.x, _N.y, _N.z];
  _U.crossVectors(_N, Math.abs(_N.y) > 0.96 ? _X : _Y).normalize(); _V.crossVectors(_U, _N);            // U: lado · V: arriba
  const c = Math.cos(giro), s = Math.sin(giro), lx = _U.x * c + _V.x * s, ly = _U.y * c + _V.y * s, lz = _U.z * c + _V.z * s, nx = _V.x * c - _U.x * s, ny = _V.y * c - _U.y * s, nz = _V.z * c - _U.z * s, w = tam * 0.5 * ancho;
  let ant = null;
  for (let k = 0; k <= segs; k++) {
    const t = k / segs, a = t * tam, b = -vence * tam * t * t, px = x + D[0] * a, py = y + D[1] * a + b, pz = z + D[2] * a, q = por(terna(col), hondo + (1 - hondo) * Math.min(1, t * 1.3)), wv = viento * (0.35 + 0.65 * t);
    const f = l => { const X = px + lx * w * l, Y = py + ly * w * l, Z = pz + lz * w * l; return M.vert(X, Y, Z, (X - cn[0]) + nx * tam * 0.45 + D[0] * tam * 0.2, (Y - cn[1]) + ny * tam * 0.45, (Z - cn[2]) + nz * tam * 0.45 + D[2] * tam * 0.2, t, 0.5 + 0.5 * l, q, wv); };
    const fila = [f(-1), f(1)];
    if (ant) M.cuad(ant[0], fila[0], fila[1], ant[1]);
    ant = fila;
  }
}

/** Penacho de follaje: ramas que salen del centro de un elipsoide hacia su orilla; las de adentro y de abajo, más oscuras. */
function penacho(M, rd, o) {
  const { cx, cy, cz, rx, ry, rz = rx, n, tam, hojas, col = [1, 1, 1], cn, flor = null, viento = 0.3, bajo = -0.35, brote = null, segs = 2, hondo = 0.5, lleno = 0.66 } = o;
  for (let i = 0; i < n; i++) {
    const uy = Math.min(1, bajo + (i + rd()) / n * (1.12 - bajo)), a = i * 2.39996 + rd() * 0.9, q = Math.sqrt(Math.max(0, 1 - uy * uy)), dx = Math.cos(a) * q, dz = Math.sin(a) * q;
    const k = lleno + (1.06 - lleno) * Math.sqrt(rd());
    const px = cx + dx * rx * k, py = cy + uy * ry * k, pz = cz + dz * rz * k;                    // hasta aquí llega la punta
    const luz = (0.62 + 0.38 * Math.min(1, k * k)) * (0.70 + 0.30 * Math.max(0, uy * 0.6 + 0.4)) * (0.86 + rd() * 0.28);
    const esFlor = flor && (flor.todo ? uy > -0.75 : k > 0.72 && uy > -0.25) && rd() < flor.frac;
    let c = esFlor ? por(flor.col, 0.72 + 0.4 * luz) : por(col, luz);
    if (!esFlor) { const v = rd() - 0.5; c = [c[0] * (1 + v * 0.22), c[1], c[2] * (1 - v * 0.3)]; }  // unas ramas más tiernas que otras
    if (!esFlor && brote && rd() < brote.frac) c = [c[0] * brote.col[0], c[1] * brote.col[1], c[2] * brote.col[2]];
    const tile = esFlor ? flor.tile || 'florMasa' : hojas; M.tile(tile);
    if (tile === 'florMasa') { const s = tam * (0.75 + rd() * 0.4) * (flor.tam || 0.9), f = 1.05; tarjeta(M, cx + (px - cx) * f, cy + (py - cy) * f, cz + (pz - cz) * f, dx + (rd() - 0.5) * 0.9, uy + 0.35 + (rd() - 0.5) * 0.9, dz + (rd() - 0.5) * 0.9, s, rd() * 6.2832, c, viento * (0.6 + 0.6 * Math.max(0, uy)), cn); continue; }
    const s = Math.min(tam * 2.05 * (0.82 + rd() * 0.36), Math.max(rx, ry, rz) * 1.7) * (esFlor ? (flor.tam || 1) : 1);
    let ex = dx * rx + (rd() - 0.5) * rx * 0.75, ey = uy * ry * 0.75 + (rd() - 0.35) * ry * 0.5, ez = dz * rz + (rd() - 0.5) * rz * 0.75; const el = Math.hypot(ex, ey, ez) || 1; ex /= el; ey /= el; ez /= el;
    rama(M, px - ex * s * 0.92, py - ey * s * 0.92 + s * 0.12, pz - ez * s * 0.92, ex, ey, ez, s, (rd() + rd() - 1) * (esFlor ? 3 : 1.25), c, viento * (0.6 + 0.6 * Math.max(0, uy)), cn, { segs, hondo });
  }
}

/** Fruto: elipsoide de `la` gajos y `an` anillos. `col` puede ser un color o una función de la altura relativa (−1 abajo … 1 arriba). */
function esfera(M, x, y, z, rx, ry, rz, col, viento = 0, pera = 0, la = 6, an = 3, tile = 'liso') {
  M.tile(tile);
  const filas = [];
  for (let i = 0; i <= an; i++) {
    const f = i / an * Math.PI, b = Math.cos(f), q = Math.sin(f), e = 1 - pera * Math.max(0, b), c = typeof col === 'function' ? col(b) : col, fila = [];
    if (i === 0 || i === an) fila.push(M.vert(x, y + b * ry, z, 0, b, 0, 0.5, 0.5, c, viento));
    else for (let s = 0; s < la; s++) { const a = (s + i * 0.5) / la * 6.2832, ca = Math.cos(a) * q, sa = Math.sin(a) * q; fila.push(M.vert(x + ca * rx * e, y + b * ry, z + sa * rz * e, ca, b, sa, 0.5, 0.5, c, viento)); }
    filas.push(fila);
  }
  for (let i = 0; i < an; i++) for (let s = 0; s < la; s++) {
    const A = filas[i], B = filas[i + 1], n = (s + 1) % la;
    if (A.length === 1) M.tri(A[0], B[n], B[s]); else if (B.length === 1) M.tri(A[s], A[n], B[0]); else { M.tri(A[s], A[n], B[s]); M.tri(A[n], B[n], B[s]); }
  }
}

/** Flor con forma: `np` pétalos en copa alrededor del eje D, y estambre opcional. */
function flor(M, x, y, z, dx, dy, dz, R, col, colBase, apertura = 0.55, np = 5, estambre = null, viento = 0.3, anchoP = 0.5, tile = 'petalo') {
  _N.set(dx, dy, dz).normalize();
  _U.crossVectors(_N, Math.abs(_N.y) > 0.92 ? _X : _Y).normalize(); _V.crossVectors(_N, _U);
  const ca = Math.cos(apertura), sa = Math.sin(apertura);
  M.tile(tile);
  for (let i = 0; i < np; i++) {
    const a = i / np * 6.2832, c = Math.cos(a), s = Math.sin(a);
    const rx = _U.x * c + _V.x * s, ry = _U.y * c + _V.y * s, rz = _U.z * c + _V.z * s, tx = -_U.x * s + _V.x * c, ty = -_U.y * s + _V.y * c, tz = -_U.z * s + _V.z * c;
    const ex = (rx * ca + _N.x * sa) * R, ey = (ry * ca + _N.y * sa) * R, ez = (rz * ca + _N.z * sa) * R, w = R * anchoP, w0 = w * 0.8;
    const nx = _N.x * ca - rx * sa + _N.x * 0.6, ny = _N.y * ca - ry * sa + _N.y * 0.6, nz = _N.z * ca - rz * sa + _N.z * 0.6;
    const v0 = M.vert(x - tx * w0, y - ty * w0, z - tz * w0, nx, ny, nz, 0.02, 0, colBase, viento), v1 = M.vert(x + tx * w0, y + ty * w0, z + tz * w0, nx, ny, nz, 0.02, 1, colBase, viento);
    const v2 = M.vert(x + ex + tx * w, y + ey + ty * w, z + ez + tz * w, nx, ny, nz, 1, 1, col, viento), v3 = M.vert(x + ex - tx * w, y + ey - ty * w, z + ez - tz * w, nx, ny, nz, 1, 0, col, viento);
    M.cuad(v0, v1, v2, v3);
  }
  if (estambre) {
    M.tile('liso');
    const L = R * 0.95, w = R * 0.07;
    const a = M.vert(x - _U.x * w, y - _U.y * w, z - _U.z * w, _V.x, _V.y, _V.z, 0.2, 0.2, colBase, viento), b = M.vert(x + _U.x * w, y + _U.y * w, z + _U.z * w, _V.x, _V.y, _V.z, 0.8, 0.2, colBase, viento);
    const c = M.vert(x + _N.x * L + _U.x * w * 1.6, y + _N.y * L + _U.y * w * 1.6, z + _N.z * L + _U.z * w * 1.6, _V.x, _V.y, _V.z, 0.8, 0.8, estambre, viento), d = M.vert(x + _N.x * L - _U.x * w * 1.6, y + _N.y * L - _U.y * w * 1.6, z + _N.z * L - _U.z * w * 1.6, _V.x, _V.y, _V.z, 0.2, 0.8, estambre, viento);
    M.cuad(a, b, c, d);
  }
}

/** Tarjeta vertical que cuelga de (x, y, z): racimos de dátiles, lianas. */
function colgante(M, x, y, z, rumbo, ancho, alto, col, viento) {
  const cx = Math.cos(rumbo) * ancho / 2, cz = Math.sin(rumbo) * ancho / 2, nx = -Math.sin(rumbo), nz = Math.cos(rumbo);
  const a = M.vert(x - cx, y, z - cz, nx, 0.6, nz, 0, 0, col, viento * 0.3), b = M.vert(x + cx, y, z + cz, nx, 0.6, nz, 1, 0, col, viento * 0.3);
  const c = M.vert(x + cx, y - alto, z + cz, nx, 0.6, nz, 1, 1, col, viento), d = M.vert(x - cx, y - alto, z - cz, nx, 0.6, nz, 0, 1, col, viento);
  M.cuad(a, b, c, d);
}

// ── Palmas ──────────────────────────────────────────────────────────────────────────────────
function palma(semilla, o, det) {
  const r = azarDe(semilla), rd = azarDe(semilla * 31 + 7), M = new Malla();
  const alto = rango(r, o.alto), curva = rango(r, o.curva || [0, 0]), onda = (r() - 0.5) * (o.onda ?? 0.3), wT = o.vientoT ?? 0.45;
  const eje = t => ({ x: curva * Math.pow(t, 1.7) + Math.sin(t * 3.1) * onda, y: alto * t, z: Math.sin(t * 2.3 + 1) * onda * 0.6 });
  const ns = det ? 7 : 4, pts = [];
  for (let k = 0; k <= ns; k++) {
    const t = k / ns, p = eje(t);
    let rr = o.rt * (o.panza ? 0.82 + o.panza * Math.sin(Math.PI * Math.min(1, t * 1.5)) : 1 - 0.35 * t);
    if (k === 0) rr *= o.pie ?? 1.75;                                       // pie ensanchado, como el bulbo de raíces del cocotero
    pts.push({ ...p, y: p.y - (k === 0 ? 0.25 : 0), r: rr, w: t * t * wT });
    if (det && k === 0) { const q = eje(0.045); pts.push({ ...q, r: o.rt * 1.12, w: 0 }); }
  }
  tubo(M.tile(o.corteza || 'palma'), pts, det ? 8 : 3, { vm: 1.3, col: o.colTronco || [0.84, 0.82, 0.77] });
  if (!det) for (const k of [0, 2]) for (let s = 0; s < 3; s++) M.cuadLigero(k * 4 + s, k * 4 + s + 8, k * 4 + s + 9, k * 4 + s + 1);      // versión ligera: se salta los anillos de en medio
  const compartido = M.i.length;
  let c = eje(1);
  if (o.capitel) {                                                        // capitel verde y liso (palma real)
    const L = o.capitel;
    tubo(M.tile('tallo'), [{ x: c.x, y: c.y - 0.05, z: c.z, r: o.rt * 0.80, w: wT }, ...(det ? [{ x: c.x, y: c.y + L * 0.55, z: c.z, r: o.rt * 0.72, w: wT }] : []), { x: c.x, y: c.y + L, z: c.z, r: o.rt * 0.34, w: wT }], det ? 7 : 3, { vm: 4, col: [0.86, 1.0, 0.62] });
    c = { x: c.x, y: c.y + L, z: c.z };
  }
  if (!det) M.ligera.push(...M.i.slice(compartido));
  // Corona: de lejos se dibujan menos frondas, pero son LAS MISMAS (rumbo, elevación, largo): la silueta no cambia al acercarse
  const N = o.frondas, n = det ? N : Math.min(N, o.frondasLejos || 18), nl = o.frondasLigera || 14, ch = o.colHoja || [1, 1, 1], gorda = det ? 1 : o.gorda || 1.1;
  for (let k = 0; k < n; k++) {
    const i = det ? k : Math.round(k * (N - 1) / (n - 1)), rf = azarDe(semilla * 97 + i * 7 + 3), t = i / (N - 1), rumbo = i * 2.39996 + rf() * 0.5, seca = i >= N - (o.secas || 0);
    const elev = seca ? -1.0 - rf() * 0.3 : lerp(o.elev[0], o.elev[1], Math.pow(t, 0.85)) + (rf() - 0.5) * 0.22;
    const largo = o.largo * (0.72 + 0.28 * Math.sin(Math.PI * Math.min(1, t * 0.8 + 0.3))) * (0.92 + rf() * 0.16), tuerce = (rf() - 0.5) * 1.3, faldon = o.faldon ?? 0.55;
    const col = seca ? por([2.3, 1.18, 0.9], 0.75 + rf() * 0.4) : t < 0.18 ? [ch[0] * 1.18, ch[1] * 1.12, ch[2] * 0.9] : mez(ch, [ch[0] * 0.98, ch[1] * 0.72, ch[2] * 0.62], t);
    const v0 = M.p.length / 3, cae = seca ? 0.5 : o.caida * (0.65 + 0.7 * t);
    hoja(M.tile(o.hoja || 'fronda'), { x: c.x + Math.cos(rumbo) * 0.12, y: c.y + 0.05 - t * 0.22, z: c.z + Math.sin(rumbo) * 0.12, rumbo, elev: det ? elev : elev - cae * 0.06, largo, ancho: o.ancho * gorda, segs: det ? (o.segs || 4) : 2, faldon: det ? faldon : 0, tuerce, ladeo: det ? 0 : (i % 2 ? 1 : -1) * (0.35 + 0.2 * t), plano: !det, colPunta: seca ? null : [col[0] * 1.16, col[1] * 1.04, col[2] * 0.9], caida: det ? cae : cae * 1.6, quilla: det ? o.quilla : 0, col, viento: 1.5, vientoBase: wT, rd: det ? rf : null });
    if (!det && Math.floor((k + 1) * nl / n) > Math.floor(k * nl / n)) M.cuadLigero(v0, v0 + 4, v0 + 5, v0 + 1);                              // ligera: la fronda en un solo tramo, de la base a la punta
  }
  if (det && o.cocos) for (let i = 0; i < o.cocos; i++) {
    const a = (i % 2 ? 0.6 : 3.6) + (rd() - 0.5) * 1.7, d = 0.20 + rd() * 0.16;
    esfera(M, c.x + Math.cos(a) * d, c.y - 0.34 - rd() * 0.3, c.z + Math.sin(a) * d, 0.112, 0.14, 0.112, o.colCoco[i % o.colCoco.length], wT);
  }
  const antes = M.i.length;
  if (o.datiles) for (let i = 0; i < (det ? o.datiles : 3); i++) {
    const a = i * 2.1 + r() * 0.8, d = 0.55 + rd() * 0.25, bx = c.x + Math.cos(a) * d, bz = c.z + Math.sin(a) * d;
    if (det) hoja(M.tile('liso'), { x: c.x, y: c.y - 0.1, z: c.z, rumbo: a, elev: 0.5, largo: d * 1.2, ancho: 0.022, segs: 3, caida: 1.7, plano: true, col: [0.95, 0.5, 0.1], viento: 0.3, vientoBase: wT });
    M.tile('racimoDatil');
    for (let q = 0; q < (det ? 2 : 1); q++) colgante(M, bx, c.y - 0.05, bz, a + 1.571 + q * 1.571, 0.62, 1.15, [1.1, 1.0, 0.9], wT + 0.3);
  }
  if (!det) M.ligera.push(...M.i.slice(antes));
  return { M, alto: alto + (o.capitel || 0) + 1, copa: o.largo * 0.8, tronco: o.rt * 1.1 };
}
const COCOS_VERDES = [[0.16, 0.27, 0.05], [0.22, 0.30, 0.06], [0.42, 0.34, 0.09], [0.18, 0.27, 0.06]], COCOS_ORO = [[0.60, 0.36, 0.07], [0.52, 0.38, 0.09], [0.24, 0.30, 0.07], [0.20, 0.13, 0.07]];
const COCO = { alto: [8.5, 11.5], curva: [0.6, 2.4], rt: 0.165, frondas: 22, largo: 4.6, ancho: 0.78, quilla: -0.22, caida: 1.35, elev: [1.35, -0.62], secas: 2, cocos: 8, colCoco: COCOS_VERDES };
const PALMAS = {
  cocotero: [COCO, { ...COCO, alto: [10.5, 13.5], curva: [1.4, 3.6], rt: 0.155, frondas: 17, largo: 4.3, secas: 3, cocos: 6, colCoco: COCOS_ORO }, { ...COCO, alto: [6.5, 8.5], curva: [0.2, 1.4], frondas: 18, cocos: 7, colCoco: COCOS_ORO }],
  cocoteroJoven: [{ ...COCO, alto: [2.6, 3.8], curva: [0.05, 0.5], rt: 0.18, frondas: 13, largo: 3.7, elev: [1.38, 0.05], secas: 0, cocos: 0, frondasLejos: 15, frondasLigera: 12 }, { ...COCO, alto: [4.2, 5.6], curva: [0.2, 1.0], rt: 0.17, frondas: 15, largo: 4.1, elev: [1.35, -0.1], secas: 1, cocos: 4, frondasLejos: 15, frondasLigera: 12 }],
  cocoteroPlaya: [{ ...COCO, alto: [7.5, 9.5], curva: [3.4, 4.8], onda: 0.5 }, { ...COCO, alto: [9.5, 12], curva: [4.6, 6.2], onda: 0.6, frondas: 18, colCoco: COCOS_ORO }],
  datilera: [0, 1].map(k => ({ alto: [5.2 + k * 1.6, 6.6 + k * 1.8], curva: [0, 0.35], onda: 0.08, rt: 0.31, corteza: 'rugosa', colTronco: [1.12, 1.1, 1.14], pie: 1.35, hoja: 'frondaDatil', faldon: 0, frondas: 34, frondasLejos: 24, frondasLigera: 17, gorda: 1.3, largo: 3.3, ancho: 0.42, segs: 5, quilla: 0.42, caida: 0.75, elev: [1.42, -0.62], colHoja: [0.98, 1.0, 1.06], secas: 0, datiles: 5, vientoT: 0.2 })),
  palmaReal: [0, 1].map(k => ({ alto: [10.5 + k * 2, 12.5 + k * 2.2], curva: [0, 0.3], onda: 0.06, rt: 0.27, panza: 0.34, corteza: 'palma', colTronco: [0.98, 0.98, 0.95], pie: 1.5, capitel: 1.7, frondas: 15, largo: 4.3, ancho: 0.72, quilla: -0.22, caida: 1.5, elev: [1.3, -0.3], secas: 0, vientoT: 0.2 })),
  palmita: [{ alto: [1.1, 1.9], curva: [0, 0.3], rt: 0.05, corteza: 'tallo', frondas: 9, frondasLigera: 9, largo: 1.6, ancho: 0.30, segs: 4, faldon: 0, quilla: -0.3, caida: 1.2, elev: [1.2, 0.1], secas: 0, vientoT: 0.2 }],
};

// ── Árboles de hoja ancha (selva, frutales, de flor) ────────────────────────────────────────
const FRUTOS = {
  naranja: (M, rd, x, y, z, w) => esfera(M, x, y, z, 0.046, 0.045, 0.046, [0.92, 0.32 + rd() * 0.08, 0.02], w),
  limon: (M, rd, x, y, z, w) => esfera(M, x, y, z, 0.034, 0.045, 0.034, rd() < 0.6 ? [0.85, 0.66, 0.06] : [0.28, 0.40, 0.07], w),
  guayaba: (M, rd, x, y, z, w) => esfera(M, x, y, z, 0.036, 0.04, 0.036, [0.50, 0.56, 0.16], w),
  aguacate: (M, rd, x, y, z, w) => esfera(M, x, y, z, 0.048, 0.072, 0.048, [0.07, 0.15, 0.05], w, 0.45),
};
function arbol(semilla, o, det) {
  const r = azarDe(semilla), rd = azarDe(semilla * 13 + 5), M = new Malla();
  const alto = rango(r, o.alto), rx = rango(r, o.rx), ry = rango(r, o.ry), rt = o.rt * (0.9 + r() * 0.25);
  const inc = (r() - 0.5) * (o.inclina ?? 0.6), gi = r() * 6.283, ex = Math.cos(gi) * inc, ez = Math.sin(gi) * inc;
  const eje = t => ({ x: ex * t * t, y: alto * t, z: ez * t * t }), top = eje(1);
  const corteza = o.corteza || 'rugosa', ct = o.colTronco || 1;
  // Estructura (igual de cerca que de lejos): centro de la copa, ramas maestras y sus penachos
  const C = [top.x, alto + ry * (o.centro ?? 0.55), top.z], cn = [C[0], C[1] - ry * 0.75, C[2]];
  const nR = o.ramas, pen = [];
  for (let i = 0; i < nR; i++) {
    const a = i / nR * 6.283 + r() * 0.9, f = 0.48 + r() * 0.24;
    pen.push({ x: C[0] + Math.cos(a) * rx * f, y: C[1] + ry * (-0.28 + r() * 0.5), z: C[2] + Math.sin(a) * rx * f, de: 0.62 + r() * 0.34 });
  }
  pen.push({ x: C[0] + (r() - 0.5) * rx * 0.2, y: C[1] + ry * 0.42, z: C[2] + (r() - 0.5) * rx * 0.2, de: 1 });
  const prx = rx * (o.penacho ?? 0.50), pry = ry * 0.62, codos = [];
  // Copa: racimos de ramas repartidos en un domo irregular (los mismos centros de cerca que de lejos: la masa coincide)
  const ch = o.colHoja || [1, 1, 1], rk = azarDe(semilla * 7 + 1), K = o.racimos ?? nR * 2 + 4, rac = [], lob = 0.10 + rk() * 0.12, fl = rk() * 6.283;
  for (let i = 0; i < K; i++) {
    const uy = 1 - 1.34 * (i + 0.5) / K, a = i * 2.39996 + rk() * 0.8, q = uy > 0 ? Math.sqrt(1 - uy * uy) : 1 + uy * 0.5, f = (0.60 + 0.24 * rk()) * (1 + lob * Math.sin(a * 2 + fl) + lob * 0.7 * Math.sin(a * 3 - fl));
    rac.push({ x: C[0] + Math.cos(a) * q * rx * f, y: C[1] + uy * ry * (0.62 + 0.24 * rk()), z: C[2] + Math.sin(a) * q * rx * f, dx: Math.cos(a) * q, dy: uy, dz: Math.sin(a) * q, k: 0.78 + rk() * 0.44, t: rk() });
  }
  const punta = p => { let m = rac[0], dm = 1e9; for (const c of rac) { const d = (c.x - p.x) ** 2 + (c.y - p.y) ** 2 + (c.z - p.z) ** 2; if (d < dm) { dm = d; m = c; } } return m; };   // las ramas maestras terminan dentro de un racimo, nunca peladas
  if (det) {
    const pts = [], fz = gi * 3, nc = 5;
    for (const t of [0, 0.4 / alto, 1.1 / alto, 1]) { const p = eje(t), y = p.y - (t ? 0 : 0.3), h = Math.max(0, y); pts.push({ ...p, y, r: rt * (1 - 0.42 * t) * (1 + 0.55 * Math.exp(-h / (rt * 1.6))), l: 0.75 * Math.exp(-h / (rt * 1.5)) }); }   // pie con costillas de raíz
    tubo(M.tile(corteza), pts, 9, { vm: 1.6, col: ct, costillas: nc, fase: fz });
    for (let i = 0; i < (o.contrafuertes || 0); i++) {                    // contrafuertes: aletas de raíz (ceiba)
      const a = i / o.contrafuertes * 6.283 + r() * 0.5, ca = Math.cos(a), sa = Math.sin(a), hb = alto * (0.16 + r() * 0.1), rb = rt * (2.6 + r() * 1.6), g = rt * 0.34;
      const A = M.vert(ca * rt * 0.75, hb, sa * rt * 0.75, ca, 0.5, sa, 0.5, 0, ct, 0, 0, hb / 1.3), B = M.vert(ca * rb, -0.3, sa * rb, ca, 0.6, sa, 0.5, 1, ct, 0, rb, -0.2);
      const L = M.vert(ca * rt * 0.5 - sa * g, -0.3, sa * rt * 0.5 + ca * g, -sa, 0.3, ca, 0, 1, por(terna(ct), 0.7), 0, 0, -0.2), R = M.vert(ca * rt * 0.5 + sa * g, -0.3, sa * rt * 0.5 - ca * g, sa, 0.3, -ca, 1, 1, por(terna(ct), 0.7), 0, 0, -0.2);
      M.tri(A, B, L); M.tri(A, R, B);
    }
    for (let i = 0; i < (o.raices || 0); i++) {                           // raíces aéreas y de superficie (higuera)
      const a = i / o.raices * 6.283 + r(), d = rx * (0.18 + r() * 0.3), ca = Math.cos(a), sa = Math.sin(a), g = 0.07 + r() * 0.08;
      tubo(M, [{ x: ca * d * 0.8, y: alto * (0.9 + r() * 0.2), z: sa * d * 0.8, r: g * 0.6 }, { x: ca * d + (r() - 0.5) * 0.3, y: alto * 0.45, z: sa * d + (r() - 0.5) * 0.3, r: g * 0.8 }, { x: ca * d, y: -0.2, z: sa * d, r: g * 1.5 }], 5, { vm: 1.6, col: ct });
      const l = rt * (3 + r() * 3);
      tubo(M, [{ x: ca * rt * 0.6, y: 0.35, z: sa * rt * 0.6, r: rt * 0.32 }, { x: ca * l * 0.5, y: 0.08, z: sa * l * 0.5, r: rt * 0.2 }, { x: ca * l + sa * 0.4, y: -0.12, z: sa * l - ca * 0.4, r: rt * 0.06 }], 5, { vm: 1.6, col: ct });
    }
    for (let i = 0; i < pen.length; i++) {                                // ramas maestras, con sus codos
      const de = pen[i].de, p = punta(pen[i]), y0 = alto * (i === nR ? 0.98 : de * (o.horquilla ?? 0.9)), b = eje(Math.min(1, y0 / alto)), g = rt * (0.36 + rd() * 0.14), jx = () => (rd() - 0.5) * rx * 0.16;
      const m1 = { x: lerp(b.x, p.x, 0.36) + jx(), y: lerp(b.y, p.y, 0.30) + jx() * 0.5, z: lerp(b.z, p.z, 0.36) + jx() }, m2 = { x: lerp(b.x, p.x, 0.70) + jx(), y: lerp(b.y, p.y, 0.74) + jx() * 0.5, z: lerp(b.z, p.z, 0.70) + jx() };
      codos.push(m1, m2, p);
      tubo(M, [{ x: b.x, y: b.y - 0.15, z: b.z, r: g * 1.15 }, { ...m1, r: g * 0.72 }, { ...m2, r: g * 0.45, w: 0.05 }, { ...p, r: g * 0.16, w: 0.15 }], rt < 0.32 ? 3 : 4, { vm: 1.6, col: ct });
    }
  } else tubo(M.tile(corteza), [{ x: 0, y: -0.3, z: 0, r: rt * 1.25 }, { ...top, r: rt * 0.62 }], 3, { vm: 1.6, col: ct.length ? por(ct, 0.9) : ct * 0.9 });
  const tono = (c, t) => [c[0] * (0.90 + t * 0.26), c[1] * (0.95 + t * 0.10), c[2] * (1.06 - t * 0.2)], base = [C[0], C[1] - ry * 0.7, C[2]];
  if (!det) {                                                             // silueta: una rama grande por cada par de racimos
    const nL = o.lejos ?? 9;
    for (let i = 0; i < nL; i++) {
      const p = rac[Math.floor((i + 0.5) * K / nL)], tam = Math.max(o.tam * 1.3, rx * 0.61) * (0.4 + 0.6 * p.k), esFlor = o.flor && rk() < o.flor.frac * 1.1;
      M.tile(esFlor ? 'florMasa' : o.hojas);
      tarjeta(M, lerp(C[0], p.x, 0.98), lerp(C[1], p.y, 0.95), lerp(C[2], p.z, 0.98), p.dx + (rk() - 0.5) * 0.5, p.dy + 0.4, p.dz + (rk() - 0.5) * 0.5, tam * (esFlor ? 0.66 + p.t * 0.2 : 1), rk() * 6.283, esFlor ? por(o.flor.col, 0.66 + p.t * 0.14) : por(tono(ch, p.t), 0.62 + 0.24 * Math.max(0, p.dy) + p.t * 0.1), 0, base);
    }
  } else {
    const total = o.tarjetas * (nR + 1), nc = Math.round(total / K), fr = o.flor;
    for (const p of rac) {
      if (codos.length) {                                                 // ramita que sale del codo más cercano y sube hasta el racimo
        let m = codos[0], dm = 1e9; for (const c of codos) { const d = (c.x - p.x) ** 2 + (c.y - p.y) ** 2 * 1.6 + (c.z - p.z) ** 2 + (c.y > p.y ? 1.5 : 0); if (d < dm) { dm = d; m = c; } }
        tubo(M.tile(corteza), [{ x: m.x, y: m.y - 0.04, z: m.z, r: rt * 0.13 }, { x: p.x, y: p.y, z: p.z, r: rt * 0.03, w: 0.2 }], 3, { vm: 1.6, col: ct });
      }
      const florido = fr && rd() < fr.frac + 0.2, cc = tono(ch, p.t), cn2 = [lerp(base[0], p.x, 0.5), lerp(base[1], p.y - ry * 0.25, 0.5), lerp(base[2], p.z, 0.5)];
      for (let i = 0; i < nc; i++) {
        let vx = rd() * 2 - 1, vy = rd() * 2 - 1, vz = rd() * 2 - 1; const vl = Math.hypot(vx, vy, vz) || 1; vx /= vl; vy /= vl; vz /= vl;
        let dx = p.dx * 0.8 + vx, dy = p.dy * 0.6 + vy * 0.7 + 0.22, dz = p.dz * 0.8 + vz; const dl = Math.hypot(dx, dy, dz) || 1; dx /= dl; dy /= dl; dz /= dl;
        const s = o.tam * 1.75 * p.k * (0.8 + rd() * 0.4), x = p.x + vx * s * 0.22, y = p.y + vy * s * 0.16, z = p.z + vz * s * 0.22;
        const tx = (x + dx * s * 0.75 - C[0]) / rx, ty = (y + dy * s * 0.75 - C[1]) / ry, tz = (z + dz * s * 0.75 - C[2]) / rx, h = Math.min(1.1, Math.hypot(tx, ty, tz));
        const luz = (0.40 + 0.56 * h * h) * (0.80 + 0.20 * Math.max(-0.5, Math.min(1, ty + 0.3))) * (0.88 + rd() * 0.24);
        if (florido && h > 0.62 && ty > -0.35 && rd() < 0.85) { M.tile('florMasa'); tarjeta(M, x + dx * s * 0.6, y + dy * s * 0.55 + 0.06, z + dz * s * 0.6, dx * 0.9 + (rd() - 0.5) * 0.9, dy + 0.35, dz * 0.9 + (rd() - 0.5) * 0.9, o.tam * 0.66 * (0.7 + rd() * 0.5), rd() * 6.283, por(fr.col, 0.62 + 0.42 * luz), 0.35, cn2); if (rd() < 0.45) continue; }
        const br = o.brote && rd() < o.brote.frac ? o.brote.col : [1, 1, 1];
        M.tile(o.hojas); rama(M, x, y, z, dx, dy, dz, s, (rd() + rd() - 1) * 1.1, [cc[0] * luz * br[0], cc[1] * luz * br[1], cc[2] * luz * br[2]], 0.34, cn2, { hondo: 0.55, vence: 0.14, segs: 1 });
      }
    }
  }
  const frutas = [];
  if (det && o.fruto) for (let i = 0; i < o.fruto.n; i++) {
    const p = rac[(i * 5 + 3) % K], a = Math.atan2(p.dz, p.dx) + (rd() - 0.5) * 1.6, d = o.tam * (0.5 + rd() * 0.6), tallo = o.fruto.tallo ?? 0.12;
    const x = p.x + Math.cos(a) * d, z = p.z + Math.sin(a) * d, y = p.y - o.tam * (0.15 + rd() * 0.45);
    if (tallo > 0.05) { M.tile('liso'); const q0 = M.vert(x - 0.006, y + tallo, z, 0, 0.3, 1, 0.5, 0.5, [0.3, 0.32, 0.12], 0.3), q1 = M.vert(x + 0.006, y + tallo, z, 0, 0.3, 1, 0.5, 0.5, [0.3, 0.32, 0.12], 0.3), q2 = M.vert(x + 0.006, y, z, 0, 0.3, 1, 0.5, 0.5, [0.3, 0.32, 0.12], 0.4), q3 = M.vert(x - 0.006, y, z, 0, 0.3, 1, 0.5, 0.5, [0.3, 0.32, 0.12], 0.4); M.cuad(q0, q1, q2, q3); }
    FRUTOS[o.fruto.tipo](M, rd, x, y - 0.04, z, 0.4);
    frutas.push([x, y, z]);
  }
  return { M, alto: C[1] + ry, copa: rx, tronco: rt, frutas };
}
FRUTOS.mango = (M, rd, x, y, z, w) => { const q = rd(); esfera(M, x, y, z, 0.056, 0.074, 0.05, b => mez([0.20, 0.32, 0.03], q < 0.5 ? [0.72, 0.09, 0.02] : [0.86, 0.36, 0.03], Math.max(0, Math.min(1, b * 0.6 + 0.45))), w); };

const ARBOLES = {
  // Selva: dosel alto de tronco limpio (se camina por debajo)
  selva: [
    { alto: [7, 10], rx: [4.6, 6.0], ry: [2.6, 3.4], rt: 0.34, ramas: 6, tarjetas: 17, tam: 1.3, hojas: 'ramaAncha' },
    { alto: [8.5, 12], rx: [5.0, 6.6], ry: [2.4, 3.0], rt: 0.38, ramas: 6, tarjetas: 17, tam: 1.4, hojas: 'ramaGrande', corteza: 'lisa', colTronco: [0.72, 0.70, 0.64], colHoja: [1.0, 1.0, 1.0] },
    { alto: [5.5, 7.5], rx: [3.8, 4.8], ry: [2.8, 3.6], rt: 0.28, ramas: 5, tarjetas: 18, tam: 1.15, hojas: 'ramaAncha', corteza: 'liquen', colHoja: [1.08, 1.04, 0.86] },
    { alto: [9.5, 13], rx: [4.4, 5.4], ry: [3.2, 4.2], rt: 0.36, ramas: 6, tarjetas: 17, tam: 1.25, hojas: 'ramaChica', corteza: 'oscura', colTronco: [1.0, 1.12, 1.35], colHoja: [0.94, 1.0, 0.94], centro: 0.7 },
  ],
  ceiba: [0, 1].map(k => ({ alto: [13 + k * 2, 16 + k * 2], rx: [9.5, 11.5], ry: [3.6, 4.4], rt: 0.85 + k * 0.15, ramas: 9, tarjetas: 17, tam: 1.75, hojas: 'ramaGrande', corteza: 'lisa', colTronco: [0.78, 0.77, 0.71], contrafuertes: 6, penacho: 0.36, horquilla: 1, inclina: 0.3, colHoja: [1.0, 1, 0.96] })),
  higuera: [{ alto: [7.5, 9.5], rx: [8, 10], ry: [3.4, 4.2], rt: 0.7, ramas: 9, tarjetas: 17, tam: 1.5, hojas: 'ramaChica', corteza: 'lisa', colTronco: [0.68, 0.66, 0.62], raices: 7, penacho: 0.38, colHoja: [0.82, 0.92, 0.84] }],
  // Frutales
  mango: [0, 1].map(k => ({ alto: [2.4, 3.2], rx: [3.4, 4.2], ry: [2.6, 3.2], rt: 0.26, ramas: 5, tarjetas: 17, tam: 0.95, hojas: 'ramaAncha', colHoja: [0.84, 0.94, 0.86], brote: { frac: 0.09, col: [1.7, 0.95, 0.7] }, fruto: { tipo: 'mango', n: 16 - k * 16, tallo: 0.34 }, centro: 0.62 })),
  naranjo: [{ alto: [1.1, 1.5], rx: [1.6, 2.0], ry: [1.5, 1.8], rt: 0.10, ramas: 4, tarjetas: 14, tam: 0.52, hojas: 'ramaChica', colHoja: [0.92, 1.0, 0.9], fruto: { tipo: 'naranja', n: 26, tallo: 0 }, centro: 0.7, penacho: 0.56 }],
  limonero: [{ alto: [1.0, 1.4], rx: [1.4, 1.8], ry: [1.4, 1.7], rt: 0.09, ramas: 4, tarjetas: 14, tam: 0.5, hojas: 'ramaChica', colHoja: [1.08, 1.08, 0.9], fruto: { tipo: 'limon', n: 26, tallo: 0 }, centro: 0.7, penacho: 0.56 }],
  guayabo: [{ alto: [1.5, 2.1], rx: [2.2, 2.8], ry: [1.6, 2.0], rt: 0.12, ramas: 5, tarjetas: 13, tam: 0.66, hojas: 'ramaChica', corteza: 'lisa', colTronco: [1.05, 0.88, 0.72], colHoja: [1.12, 1.08, 0.98], fruto: { tipo: 'guayaba', n: 20, tallo: 0.05 }, inclina: 1.2 }],
  aguacate: [{ alto: [2.2, 3.0], rx: [2.8, 3.4], ry: [3.0, 3.8], rt: 0.22, ramas: 5, tarjetas: 17, tam: 0.92, hojas: 'ramaAncha', colHoja: [0.78, 0.9, 0.8], fruto: { tipo: 'aguacate', n: 14, tallo: 0.22 }, centro: 0.72 }],
  // De flor: los acentos de color del paisaje
  flamboyan: [0, 1].map(k => ({ alto: [2.6, 3.4], rx: [5.6, 7.0], ry: [1.7, 2.1], rt: 0.30, ramas: 7, tarjetas: 13, tam: 1.2, hojas: 'ramaFina', corteza: 'lisa', colTronco: [0.70, 0.67, 0.61], flor: { col: k ? [0.92, 0.13, 0.015] : [0.80, 0.035, 0.012], frac: 0.62 }, centro: 0.5, penacho: 0.44, inclina: 0.9 })),
  jacaranda: [{ alto: [3.2, 4.2], rx: [4.0, 5.0], ry: [3.0, 3.6], rt: 0.24, ramas: 6, tarjetas: 14, tam: 1.1, hojas: 'ramaFina', colHoja: [1, 1, 1], flor: { col: [0.40, 0.27, 0.68], frac: 0.85 }, centro: 0.62 }],
  primavera: [{ alto: [3.0, 4.0], rx: [3.2, 4.0], ry: [2.8, 3.4], rt: 0.22, ramas: 5, tarjetas: 15, tam: 1.0, hojas: 'ramaAncha', corteza: 'lisa', colTronco: [0.70, 0.68, 0.62], flor: { col: [0.95, 0.60, 0.02], frac: 0.85 }, centro: 0.64 }],
};

/** Plumeria (frangipani): tronco grueso que se abre en candelabro, rosetas de hoja en las puntas y flores con forma. */
function plumeria(semilla, rosa, det) {
  const r = azarDe(semilla), rd = azarDe(semilla * 17 + 3), M = new Malla(), puntas = [], gris = [0.74, 0.72, 0.68];
  const rama = (x, y, z, rumbo, elev, largo, g, nivel) => {
    const x1 = x + Math.cos(rumbo) * Math.cos(elev) * largo, y1 = y + Math.sin(elev) * largo, z1 = z + Math.sin(rumbo) * Math.cos(elev) * largo;
    if (det) tubo(M.tile('lisa'), [{ x, y: y - (nivel ? 0 : 0.25), z, r: g * (nivel ? 1 : 1.45) }, { x: x1, y: y1, z: z1, r: g * 0.78, w: nivel * 0.05 }], nivel > 1 ? 4 : 7, { vm: 1.2, col: gris });
    if (nivel >= 3) { puntas.push([x1, y1, z1]); return; }
    const n = nivel === 0 ? 3 : 2;
    for (let i = 0; i < n; i++) rama(x1, y1, z1, rumbo + (nivel === 0 ? i * 2.094 + r() : (i ? 1 : -1) * (0.7 + r() * 0.5)), 0.55 + r() * 0.45, largo * (0.72 + r() * 0.15), g * 0.7, nivel + 1);
  };
  rama(0, 0, 0, r() * 6.283, 1.5, 0.9 + r() * 0.3, 0.13, 0);
  if (!det) tubo(M.tile('lisa'), [{ x: 0, y: -0.2, z: 0, r: 0.16 }, { x: 0, y: 1.3, z: 0, r: 0.1 }], 3, { col: gris });
  const cn = [0, 1.2, 0];
  puntas.forEach((p, i) => {
    if (!det && i % 3) return;
    if (det) for (let k = 0; k < 8; k++) hoja(M.tile(k % 2 ? 'anturio' : 'anturioB'), { x: p[0], y: p[1] - 0.03, z: p[2], rumbo: k * 1.05 + rd() * 0.5, elev: 0.8 - rd() * 0.8, largo: 0.42 + rd() * 0.1, ancho: 0.074, segs: 2, caida: 0.7, quilla: 0.25, col: por([1.25, 1.25, 1.0], 0.85 + rd() * 0.35), viento: 0.25, u0: 0.06 });
    else penacho(M, rd, { cx: p[0], cy: p[1] + 0.1, cz: p[2], rx: 0.8, ry: 0.5, n: 2, tam: 0.6, hojas: 'ramaAncha', col: [1.05, 1.1, 1.0], cn, viento: 0.2, bajo: 0.1, segs: 1 });
    if (det) { M.tile('plumeria'); for (let k = 0; k < 5; k++) { const a = k * 1.3 + rd(), e = 0.4 + rd() * 0.9, q = Math.cos(e); tarjeta(M, p[0] + Math.cos(a) * 0.09 * q, p[1] + 0.10 + Math.sin(e) * 0.08 + rd() * 0.03, p[2] + Math.sin(a) * 0.09 * q, Math.cos(a) * q, Math.sin(e), Math.sin(a) * q, 0.045, rd() * 6, rosa ? [1.0, 0.42, 0.50] : [1, 1, 1], 0.2, [p[0], p[1], p[2]]); } }
    else { M.tile('florMasa'); tarjeta(M, p[0], p[1] + 0.35, p[2], 0, 1, 0.2, 0.45, i, rosa ? [0.85, 0.35, 0.42] : [0.95, 0.95, 0.86], 0, cn); }
  });
  return { M, alto: 3.2, copa: 2.2, tronco: 0.16 };
}

/** Papaya: tronco delgado con cicatrices, corona de hojas palmeadas y frutos pegados al tronco. */
function papaya(semilla, det) {
  const r = azarDe(semilla), rd = azarDe(semilla * 19 + 1), M = new Malla(), alto = 3.0 + r() * 1.6, inc = (r() - 0.5) * 0.5;
  tubo(M.tile('palma'), [{ x: 0, y: -0.2, z: 0, r: 0.13 }, { x: inc * 0.3, y: alto * 0.5, z: 0, r: 0.09 }, { x: inc, y: alto, z: 0, r: 0.065, w: 0.1 }], det ? 7 : 3, { vm: 0.7, col: [0.8, 0.82, 0.68] });
  const n = det ? 13 : 6;
  for (let i = 0; i < n; i++) {
    const a = i * 2.39996 + r(), t = i / (n - 1), e = lerp(1.2, -0.25, t), L = 0.75 + r() * 0.35, ca = Math.cos(a), sa = Math.sin(a);
    const px = inc + ca * Math.cos(e) * L, py = alto - 0.1 - t * 0.35 + Math.sin(e) * L, pz = sa * Math.cos(e) * L;
    if (det) { M.tile('liso'); hoja(M, { x: inc, y: alto - 0.1 - t * 0.35, z: 0, rumbo: a, elev: e, largo: L, ancho: 0.014, segs: 1, caida: 0, plano: true, col: [0.26, 0.32, 0.12], viento: 0.25, vientoBase: 0.1 }); }
    hoja(M.tile('hojaPapaya'), { x: px - ca * 0.16, y: py, z: pz - sa * 0.16, rumbo: a, elev: e - 0.35, largo: det ? 0.78 : 1.3, ancho: det ? 0.39 : 0.6, segs: det ? 2 : 1, caida: 0.7, quilla: 0.12, plano: !det, col: por([1.05, 1.05, 1.0], 1.05 - 0.2 * t), viento: 0.5, vientoBase: 0.3 });
  }
  if (det) for (let i = 0; i < 9; i++) { const a = i * 2.2 + rd(), y = alto - 0.5 - i * 0.07, q = rd(); esfera(M, inc * (y / alto) + Math.cos(a) * 0.13, y, Math.sin(a) * 0.13, 0.065, 0.12, 0.065, b => mez([0.16, 0.26, 0.06], [0.80, 0.42, 0.05], q > 0.6 ? Math.max(0, 0.5 - b * 0.5) : 0), 0.08, 0.3); }
  return { M, alto: alto + 1, copa: 1.2, tronco: 0.12 };
}

/** Platanera: mata de 1 a 3 tallos, hojas rasgadas y, a veces, racimo con su flor morada. */
function platanera(semilla, racimo, det) {
  const r = azarDe(semilla), rd = azarDe(semilla * 23 + 9), M = new Malla(), tallos = det ? 1 + (semilla % 3) : 1;
  let altoMax = 0;
  for (let q = 0; q < tallos; q++) {
    const k = q ? 0.5 + r() * 0.3 : 1, ox = q ? Math.cos(q * 2.6) * 0.5 : 0, oz = q ? Math.sin(q * 2.6) * 0.5 : 0, alto = (1.9 + r() * 0.7) * k;
    altoMax = Math.max(altoMax, alto);
    tubo(M.tile('tallo'), det ? [{ x: ox, y: -0.15, z: oz, r: 0.15 * k }, { x: ox, y: alto * 0.6, z: oz, r: 0.11 * k }, { x: ox, y: alto, z: oz, r: 0.07 * k, w: 0.1 }] : [{ x: ox, y: -0.15, z: oz, r: 0.17 * k }, { x: ox, y: alto, z: oz, r: 0.1 * k }], det ? 9 : 3, { vm: 2.4, col: [1.0, 0.98, 0.86] });
    const n = 8;
    for (let i = 0; i < n; i++) {
      if (!det && (i === 3 || i === 6)) continue;
      const t = i / (n - 1), rf = azarDe(semilla * 53 + q * 11 + i), rumbo = i * 2.4 + rf() * 0.8;
      hoja(M.tile('platano'), { x: ox, y: alto - 0.15, z: oz, rumbo, elev: lerp(1.32, 0.25, t) + (rf() - 0.5) * 0.2, largo: (2.0 + rf() * 0.8) * k, ancho: (det ? 0.34 : 0.38) * k, segs: det ? 5 : 2, caida: 1.2 + t * 0.7, quilla: 0.16, tuerce: (rf() - 0.5) * 0.9, plano: !det, col: por([0.84, 0.94, 0.94], 1.05 - 0.22 * t), viento: 1.0, vientoBase: 0.1, rd: det ? rf : null });
    }
    if (det && racimo && q === 0) {                                       // racimo: raquis que cuelga, manos de plátanos y la bellota morada
      const a = r() * 6.283, ca = Math.cos(a), sa = Math.sin(a), pt = [];
      for (let s = 0; s <= 4; s++) { const t = s / 4; pt.push({ x: ox + ca * (0.12 + 0.55 * Math.sin(t * 1.5)), y: alto - 0.2 + 0.35 * Math.sin(t * 3.0) - t * 0.95, z: oz + sa * (0.12 + 0.55 * Math.sin(t * 1.5)), r: 0.026, w: 0.15 + t * 0.3 }); }
      tubo(M.tile('liso'), pt, 4, { col: [0.18, 0.25, 0.07] });
      for (let m = 0; m < 5; m++) {
        const b = pt[1 + (m > 2 ? 1 : 0)], c2 = pt[2 + (m > 2 ? 1 : 0)], f = (m % 3) / 3 + 0.15, bx = lerp(b.x, c2.x, f), by = lerp(b.y, c2.y, f), bz = lerp(b.z, c2.z, f), maduro = rd() * 0.5;
        for (let d = 0; d < 7; d++) {
          const an = d / 7 * 6.283 + m, cx = Math.cos(an), cz = Math.sin(an), col = mez([0.22, 0.36, 0.07], [0.85, 0.60, 0.08], maduro);
          tubo(M, [{ x: bx + cx * 0.03, y: by, z: bz + cz * 0.03, r: 0.016, w: 0.3 }, { x: bx + cx * 0.09, y: by + 0.02, z: bz + cz * 0.09, r: 0.021, w: 0.3 }, { x: bx + cx * 0.105, y: by + 0.11, z: bz + cz * 0.105, r: 0.011, w: 0.3 }], 3, { col });
        }
      }
      const f = pt[4]; esfera(M, f.x, f.y - 0.1, f.z, 0.055, 0.11, 0.055, [0.30, 0.05, 0.14], 0.5, -0.4);
    }
  }
  return { M, alto: altoMax + 1.2, copa: 1.8, tronco: 0 };
}

// ── Arbustos, flores con forma y plantas de sombra ──────────────────────────────────────────
function mata(semilla, o, det) {
  const rd = azarDe(semilla), M = new Malla(), cn = [0, o.cy - o.ry * 0.9, 0];
  if (det && o.ramas !== false) for (let i = 0; i < 3; i++) { const a = i * 2.1 + rd(); tubo(M.tile('rugosa'), [{ x: 0, y: -0.1, z: 0, r: 0.03 }, { x: Math.cos(a) * o.rx * 0.4, y: o.cy * 0.9, z: Math.sin(a) * (o.rz || o.rx) * 0.4, r: 0.012 }], 4, { col: 0.8 }); }
  penacho(M, rd, { cx: 0, cy: o.cy, cz: 0, rx: o.rx, ry: o.ry, rz: o.rz, n: det ? o.n : (o.nLejos || 3), tam: det ? o.tam : Math.max(o.rx, o.ry) * 0.95, hojas: o.hojas || 'ramaArbusto', segs: det ? 2 : 1, hondo: 0.36, lleno: det ? 0.30 : 0.66, col: o.col || [1, 1, 1], cn, flor: o.masa ? { ...o.masa, frac: det ? o.masa.frac : Math.min(0.8, o.masa.frac * 1.4) } : null, viento: o.viento ?? 0.22, bajo: -0.98, brote: o.brote });
  const flores = [];
  if (det && o.flores) for (let i = 0; i < o.flores.n; i++) {
    const uy = -0.1 + rd() * 1.0, a = rd() * 6.283, q = Math.sqrt(Math.max(0, 1 - uy * uy)), dx = Math.cos(a) * q, dz = Math.sin(a) * q;
    const x = dx * o.rx * 0.93, y = o.cy + uy * o.ry * 0.90, z = dz * (o.rz || o.rx) * 0.93, c = o.flores.col[i % o.flores.col.length];
    flor(M, x, y, z, dx, uy + 0.25, dz, o.flores.r, c, por(c, 0.45), o.flores.apertura ?? 0.42, 5, o.flores.estambre, 0.25, 0.54);
    flores.push([x, y, z]);
  }
  if (!det && o.flores) { M.tile('florMasa'); for (let i = 0; i < 2; i++) tarjeta(M, (i - 0.5) * o.rx, o.cy + o.ry * 0.5, (0.5 - i) * o.rx * 0.6, i - 0.5, 1, 0.3, o.rx * 0.5, i, o.flores.col[0], 0, cn); }
  return { M, alto: o.cy + o.ry, copa: o.rx, flores };
}
const ROJO = [0.72, 0.012, 0.018], ROSA = [0.88, 0.17, 0.30], NARANJA = [0.90, 0.24, 0.05], AMARILLO = [0.95, 0.60, 0.03], BLANCO = [0.96, 0.94, 0.86], MAGENTA = [0.70, 0.025, 0.24], MORADO = [0.40, 0.06, 0.42], CORAL = [0.92, 0.19, 0.12];
const HIBISCO = c => ({ cy: 0.85, rx: 0.78, ry: 0.72, n: 24, tam: 0.38, hojas: 'ramaArbusto', flores: { n: 9, col: [c], r: 0.085, estambre: [1.0, 0.8, 0.1] }, col: [0.9, 1.0, 0.9] });
const BUGAN = (c, forma) => ({
  mata: { cy: 0.8, rx: 1.15, ry: 0.85, n: 58, tam: 0.29, hojas: 'ramaArbusto', masa: { tile: 'florBugan', tam: 1, todo: true, col: c, frac: 0.74 }, col: [0.92, 1.0, 0.9], nLejos: 4, viento: 0.3 },
  trepa: { cy: 1.7, rx: 1.7, ry: 1.75, rz: 0.55, n: 84, tam: 0.34, hojas: 'ramaArbusto', masa: { tile: 'florBugan', tam: 1, todo: true, col: c, frac: 0.72 }, col: [0.92, 1.0, 0.9], nLejos: 6, viento: 0.3 },
  techo: { cy: 0.1, rx: 2.3, ry: 0.5, rz: 1.8, n: 88, tam: 0.36, hojas: 'ramaArbusto', masa: { tile: 'florBugan', tam: 1, todo: true, col: c, frac: 0.7 }, col: [0.92, 1.0, 0.9], nLejos: 6, viento: 0.3, ramas: false },
}[forma]);

/** Macolla de hojas largas (heliconia, ave del paraíso, jengibre) con sus flores con forma. */
function macolla(semilla, tipo, det) {
  const r = azarDe(semilla), rd = azarDe(semilla * 29 + 11), M = new Malla(), flores = [];
  if (tipo === 'heliconia') {
    const n = det ? 7 : 4;
    for (let i = 0; i < n; i++) { const a = i * 2.4 + r(), d = 0.12 + r() * 0.2; hoja(M.tile('platano'), { x: Math.cos(a) * d, y: 0, z: Math.sin(a) * d, rumbo: a, elev: 1.42 - r() * 0.25 - (det ? 0 : 0.25), largo: 1.5 + r() * 0.7, ancho: det ? 0.19 : 0.24, segs: det ? 4 : 1, caida: 0.75 + r() * 0.5, quilla: 0.26, tuerce: det ? (r() - 0.5) * 1.1 : 0, plano: !det, col: [0.84, 0.96, 0.92], viento: 0.7 }); }
    for (let k = 0; k < (det ? 3 : 2); k++) {                             // inflorescencia: brácteas rojas con borde amarillo, en zigzag
      const a = k * 2.2 + r() * 2, d = 0.2 + r() * 0.15, x = Math.cos(a) * d, z = Math.sin(a) * d, h = 1.0 + r() * 0.5, cuelga = semilla % 2 === 1;
      if (det) { M.tile('liso'); hoja(M, { x, y: 0, z, rumbo: a, elev: 1.5, largo: h, ancho: 0.012, segs: 1, caida: 0, plano: true, col: [0.21, 0.28, 0.09], viento: 0.3 }); }
      const xt = x + Math.cos(a) * Math.cos(1.5) * h, zt = z + Math.sin(a) * Math.cos(1.5) * h;
      for (let b = 0; b < (det ? 7 : 1); b++) {
        const lado = b % 2 ? 1 : -1, y = cuelga ? h - b * 0.085 : h + b * 0.075;
        hoja(M.tile('petalo'), { x: xt, y, z: zt, rumbo: a + (lado > 0 ? 0 : Math.PI), elev: cuelga ? -0.35 : 0.5, largo: det ? 0.15 : 0.3, ancho: det ? 0.03 : 0.07, segs: 1, caida: 0, quilla: 0.9, plano: true, col: [0.72, 0.02, 0.018], colPunta: cuelga ? [0.95, 0.62, 0.06] : [0.92, 0.30, 0.03], viento: 0.3 });
      }
      flores.push([xt, h + 0.2, zt]);
    }
  } else if (tipo === 'ave') {
    const n = det ? 9 : 4;
    for (let i = 0; i < n; i++) {
      const a = i * 2.4 + r(), d = 0.08 + r() * 0.14, e = 1.45 - r() * 0.3, L = 0.6 + r() * 0.3, x = Math.cos(a) * d, z = Math.sin(a) * d;
      if (det) { M.tile('liso'); hoja(M, { x, y: 0, z, rumbo: a, elev: e, largo: L, ancho: 0.013, segs: 1, caida: 0, plano: true, col: [0.21, 0.26, 0.12], viento: 0.2 }); }
      hoja(M.tile('anturioB'), { x: x + Math.cos(a) * Math.cos(e) * L * (det ? 0.92 : 0), y: det ? Math.sin(e) * L * 0.92 : 0, z: z + Math.sin(a) * Math.cos(e) * L * (det ? 0.92 : 0), rumbo: a, elev: e - 0.1, largo: det ? 0.6 : 1.3, ancho: 0.13, segs: det ? 3 : 1, caida: 0.5, quilla: 0.35, plano: !det, col: [1.05, 1.1, 1.25], viento: 0.5, u0: 0.06 });
    }
    for (let k = 0; k < (det ? 4 : 2); k++) {                             // la flor: pico horizontal, cresta naranja y lengua azul
      const a = k * 1.7 + r() * 2, d = 0.1 + r() * 0.1, h = 1.05 + r() * 0.35, x = Math.cos(a) * d, z = Math.sin(a) * d;
      if (det) { M.tile('liso'); hoja(M, { x, y: 0, z, rumbo: a, elev: 1.52, largo: h, ancho: 0.011, segs: 1, caida: 0, plano: true, col: [0.19, 0.25, 0.11], viento: 0.25 }); }
      const xt = x + Math.cos(a) * 0.05 * h, zt = z + Math.sin(a) * 0.05 * h;
      M.tile('petalo');
      hoja(M, { x: xt, y: h, z: zt, rumbo: a, elev: 0.12, largo: 0.19, ancho: 0.028, segs: 1, caida: 0, quilla: 1.0, plano: true, col: [0.36, 0.5, 0.3], colPunta: [0.6, 0.25, 0.3], viento: 0.3 });
      const ks = det ? [1.25, 0.95, 0.62] : [1.0];
      for (const e of ks) hoja(M, { x: xt + Math.cos(a) * 0.04, y: h + 0.01, z: zt + Math.sin(a) * 0.04, rumbo: a, elev: e, largo: det ? 0.15 : 0.3, ancho: det ? 0.022 : 0.07, segs: 1, caida: 0, quilla: 0.5, plano: true, col: [1.0, 0.36, 0.02], colPunta: [1.0, 0.62, 0.05], viento: 0.3 });
      if (det) hoja(M, { x: xt + Math.cos(a) * 0.06, y: h + 0.01, z: zt + Math.sin(a) * 0.06, rumbo: a, elev: 0.36, largo: 0.12, ancho: 0.012, segs: 1, caida: 0, quilla: 0.4, plano: true, col: [0.10, 0.14, 0.75], viento: 0.3 });
      flores.push([xt, h + 0.1, zt]);
    }
  } else {                                                                // jengibre rojo: cañas con hojas alternas y cono de brácteas
    const n = det ? 6 : 3;
    for (let i = 0; i < n; i++) {
      const a = i * 2.4 + r(), e = 1.3 - r() * 0.35, L = 1.1 + r() * 0.6, d = 0.1 + r() * 0.12, x = Math.cos(a) * d, z = Math.sin(a) * d, ca = Math.cos(a) * Math.cos(e), sa = Math.sin(a) * Math.cos(e), se = Math.sin(e);
      if (det) { M.tile('liso'); hoja(M, { x, y: 0, z, rumbo: a, elev: e, largo: L, ancho: 0.011, segs: 1, caida: 0, plano: true, col: [0.18, 0.24, 0.08], viento: 0.3 }); }
      for (let q = det ? 2 : 4; q < 9; q += det ? 1 : 3) { const t = q / 9; hoja(M.tile('anturioB'), { x: x + ca * L * t, y: se * L * t, z: z + sa * L * t, rumbo: a + (q % 2 ? 1.3 : -1.3), elev: 0.35, largo: det ? 0.36 : 0.7, ancho: det ? 0.055 : 0.11, segs: det ? 2 : 1, caida: 0.6, quilla: 0.25, plano: true, col: [1.3, 1.35, 1.05], viento: 0.2 + t * 0.4, u0: 0.1 }); }
      if (i % 2 === 0) {
        const xt = x + ca * L, yt = se * L, zt = z + sa * L;
        M.tile('petalo');
        for (let f = 0; f < (det ? 4 : 1); f++) for (let b = 0; b < (det ? 4 : 2); b++) hoja(M, { x: xt + ca * f * 0.04, y: yt + se * f * 0.05, z: zt + sa * f * 0.04, rumbo: b * (det ? 1.571 : 3.14) + f * 0.8, elev: 0.75 + f * 0.12, largo: det ? 0.085 - f * 0.012 : 0.16, ancho: det ? 0.024 : 0.05, segs: 1, caida: 0, quilla: 0.6, plano: true, col: [0.66, 0.02, 0.05], colPunta: [1.0, 0.10, 0.10], viento: 0.5 });
        flores.push([xt, yt + 0.1, zt]);
      }
    }
  }
  return { M, alto: 1.8, copa: 0.9, flores };
}

/** Helecho espada: frondas escaneadas que suben y se vencen. */
function helecho(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), n = det ? 13 : 8;
  for (let i = 0; i < n; i++) { const t = i / (n - 1), a = i * 2.39996 + r(); hoja(M.tile(i % 3 === 1 ? 'helechoB' : 'helecho'), { x: Math.cos(a) * 0.04, y: 0.0, z: Math.sin(a) * 0.04, rumbo: a, elev: lerp(1.35, 0.35, t) + (r() - 0.5) * 0.2, largo: 0.75 + r() * 0.45, ancho: 0.085 + r() * 0.015, segs: det ? 4 : 2, caida: 1.4 + t * 0.6, quilla: 0.15, tuerce: det ? (r() - 0.5) * 1.2 : 0, plano: true, col: mez([1.12, 1.16, 0.92], [0.80, 0.80, 0.80], t), viento: 0.35 }); }
  return { M, alto: 0.9, copa: 0.9 };
}
/** Hojas grandes de sombra: oreja de elefante (semilla par) y calatea (impar), cada una con su peciolo. */
function monstera(semilla, det) {
  const r = azarDe(semilla), M = new Malla(), n = det ? 9 : 4, calatea = semilla % 2 === 1;
  for (let i = 0; i < n; i++) {
    const a = i * 2.39996 + r(), e = 1.3 - r() * 0.65, L = (0.42 + r() * 0.45) * (calatea ? 0.85 : 1), ca = Math.cos(a), sa = Math.sin(a), x = ca * Math.cos(e) * L, y = Math.sin(e) * L, z = sa * Math.cos(e) * L, g = r();
    if (det) tubo(M.tile('tallo'), [{ x: ca * 0.02, y: -0.03, z: sa * 0.02, r: 0.013 }, { x: x * 0.98, y, z: z * 0.98, r: 0.006, w: 0.1 }], 3, { col: calatea ? [0.7, 0.62, 0.5] : [0.8, 1.0, 0.6] });
    const largo = (calatea ? 0.36 : 0.52) + g * 0.16, atras = calatea ? 0.02 : 0.24;                  // la oreja se prende por dentro de la hoja; la calatea, por la orilla
    hoja(M.tile(calatea ? 'calatea' : i % 2 ? 'monstera' : 'orejaB'), { x: x - ca * largo * atras * 0.8, y: y + largo * atras * 0.25, z: z - sa * largo * atras * 0.8, rumbo: a, elev: e - 0.95, largo, ancho: largo * (calatea ? 0.42 : 0.46), segs: det ? 3 : 1, caida: 0.75, quilla: 0.2, tuerce: (r() - 0.5) * 0.6, plano: !det, col: por([1, 1, 1], 0.82 + r() * 0.32), viento: 0.3, vientoBase: 0.1 });
  }
  return { M, alto: 1.1, copa: 0.8 };
}
function pastoAlto(semilla, det) {
  const r = azarDe(semilla), M = new Malla().tile('pastoAlto'), n = det ? 5 : 2;
  for (let i = 0; i < n; i++) { const a = i * 3.1416 / n + r() * 0.4, alto = 1.2 + r() * 0.5, an = alto * 0.25, cx = Math.cos(a) * an, cz = Math.sin(a) * an, ox = (r() - 0.5) * 0.3, oz = (r() - 0.5) * 0.3, ix = (r() - 0.5) * 0.35, iz = (r() - 0.5) * 0.35;
    const q = [M.vert(ox - cx, -0.04, oz - cz, 0, 1, 0, 0, 1, 0.65, 0), M.vert(ox + cx, -0.04, oz + cz, 0, 1, 0, 1, 1, 0.65, 0), M.vert(ox + cx + ix, alto, oz + cz + iz, 0, 1, 0, 1, 0, 1.05, 0.5), M.vert(ox - cx + ix, alto, oz - cz + iz, 0, 1, 0, 0, 0, 1.05, 0.5)]; M.cuad(q[0], q[1], q[2], q[3]); }
  return { M, alto: 1.6, copa: 0.7 };
}
/** Cubresuelo en flor: vinca (blanca, rosa, lila) o gazania, con la flor escaneada. */
function floresBajas(semilla, col, tile = 'florChica', tam = 0.024) {
  const r = azarDe(semilla), M = new Malla(), cn = [0, -0.2, 0], flores = [];
  penacho(M, r, { cx: 0, cy: 0.12, cz: 0, rx: 0.36, ry: 0.17, n: 11, tam: 0.15, segs: 1, hojas: 'ramaChica', col: [1.05, 1.1, 0.95], cn, viento: 0.12, bajo: 0.2 });
  M.tile(tile);
  for (let i = 0; i < 11; i++) { const a = r() * 6.283, d = Math.sqrt(r()) * 0.34, x = Math.cos(a) * d, z = Math.sin(a) * d, y = 0.13 + 0.15 * (1 - d * d / 0.116) + r() * 0.03; tarjeta(M, x, y, z, Math.cos(a) * 0.5, 1, Math.sin(a) * 0.5, tam * (0.9 + r() * 0.3), r() * 6, por(col, 0.85 + r() * 0.2), 0.15, [x, y - 0.3, z]); flores.push([x, y, z]); }
  return { M, alto: 0.35, copa: 0.4, flores };
}
/** Orquídea: vara arqueada con flores, pegada a un tronco (crece hacia +x). */
function orquidea(semilla, col) {
  const r = azarDe(semilla), M = new Malla(), flores = [];
  for (let i = 0; i < 4; i++) hoja(M.tile('anturio'), { x: 0, y: 0, z: 0, rumbo: (i - 1.5) * 0.7, elev: 0.5 + r() * 0.5, largo: 0.3 + r() * 0.1, ancho: 0.035, segs: 2, caida: 1.2, quilla: 0.4, plano: true, col: [0.7, 0.9, 0.7], viento: 0.1, u0: 0.12 });
  for (let v = 0; v < 2; v++) {
    const rumbo = (v - 0.5) * 0.9 + (r() - 0.5) * 0.3; let x = 0, y = 0, z = 0, e = 0.9;
    for (let k = 0; k < 8; k++) {
      const x1 = x + Math.cos(rumbo) * Math.cos(e) * 0.085, y1 = y + Math.sin(e) * 0.085, z1 = z + Math.sin(rumbo) * Math.cos(e) * 0.085;
      M.tile('liso'); const a = M.vert(x, y - 0.004, z, 0, 0, 1, 0.5, 0.5, [0.3, 0.45, 0.2], 0.1), b = M.vert(x, y + 0.004, z, 0, 0, 1, 0.5, 0.5, [0.3, 0.45, 0.2], 0.1), c = M.vert(x1, y1 + 0.004, z1, 0, 0, 1, 0.5, 0.5, [0.3, 0.45, 0.2], 0.15), d = M.vert(x1, y1 - 0.004, z1, 0, 0, 1, 0.5, 0.5, [0.3, 0.45, 0.2], 0.15); M.cuad(a, b, c, d);
      x = x1; y = y1; z = z1; e -= 0.2;
      if (k > 1) { M.tile('orquidea'); tarjeta(M, x, y - 0.02, z, Math.cos(rumbo) * 0.8 + (r() - 0.5) * 0.6, 0.35, Math.sin(rumbo) * 0.8 + (r() - 0.5) * 0.9, 0.05, Math.PI + (r() - 0.5) * 0.4, col, 0.15, [x - 0.3, y - 0.3, z]); flores.push([x, y, z]); }
    }
  }
  return { M, alto: 0.5, copa: 0.4, flores };
}
/** Seto recortado: tramo de 1.5 m (se alinea con la calle). */
function seto(semilla, det) {
  const rd = azarDe(semilla), M = new Malla(), cn = [0, -0.4, 0], n = det ? 40 : 7;
  M.tile('ramaChica');
  if (det) for (let i = 0; i < 12; i++) {                                 // capa de adentro, en penumbra: por los claros se ven hojas, no se transparenta
    const lado = i % 2 ? 1 : -1, x = ((i >> 1) + 0.5) / 3 - 1; tarjeta(M, x * 0.72, 0.36 + (i % 4 < 2 ? 0.05 : -0.05), lado * 0.13, 0.12 * lado, 0.25, lado, 0.33, i * 1.9, [0.40, 0.46, 0.38], 0.03, cn);
  }
  for (let i = 0; i < n; i++) {                                           // ramas al ras de la cara recortada: dos costados, el lomo y las puntas
    const q = (i + 0.5) / n, m = i % 12, a = (m % 5 + rd()) / 2.5 - 1, b = ((m / 5 | 0) + rd()) / 2.5, k = 0.72 + rd() * 0.4, cara = q < 0.30 ? 1 : q < 0.60 ? -1 : 0, j = () => (rd() - 0.5) * 0.7, s = (det ? 0.235 : 0.44) * (0.85 + rd() * 0.35);
    const [x, y, z, nx, ny, nz] = cara ? [a * 0.76, 0.10 + b * 0.70, cara * (0.30 - b * 0.04), j() * 0.6, 0.25 + j() * 0.5, cara] : q < 0.86 ? [a * 0.76, 0.72, ((i & 1) - 0.5) * 0.30 + j() * 0.2, j(), 1, j()] : [(i % 2 ? 1 : -1) * 0.70, 0.12 + (i % 8 >> 1) * 0.19, j() * 0.4, i % 2 ? 1 : -1, 0.25, j() * 0.6];
    tarjeta(M, x, y, z, nx, ny, nz, s, rd() * 6.283, mez([0.62, 0.68, 0.62], [0.94, 1.0, 0.90], Math.min(1, y) * k), 0.06, cn);
  }
  return { M, alto: 0.9, copa: 0.8 };
}
/** Hojarasca: hojas secas sueltas sobre la tierra, cada una acostada a su manera. */
function hojarasca(semilla, n = 26) {
  const r = azarDe(semilla), M = new Malla(), SECOS = [[1.9, 0.86, 0.34], [1.5, 0.62, 0.26], [2.2, 1.16, 0.42], [1.1, 0.48, 0.24], [1.7, 1.02, 0.40]];
  for (let i = 0; i < n; i++) { const a = r() * 6.283, d = Math.sqrt(r()) * 0.95, x = Math.cos(a) * d, z = Math.sin(a) * d, L = 0.10 + r() * 0.13; hoja(M.tile(['calatea', 'anturio', 'anturioB', 'anturio'][i & 3]), { x, y: 0.012 + r() * 0.02, z, rumbo: r() * 6.283, elev: 0.05 + r() * 0.45, largo: L, ancho: L * (0.17 + r() * 0.10), segs: 2, caida: 0.5 + r() * 0.9, quilla: 0.2 + r() * 0.5, plano: false, col: por(SECOS[i % 5], 0.55 + r() * 0.5), viento: 0.02 }); }
  return { M };
}
/** Tronco caído: corteza vieja, musgo en el lomo, ramas rotas, helechos y repisas de hongos. */
function troncoCaido(semilla) {
  const r = azarDe(semilla), M = new Malla(), L = 3.2 + r() * 1.6, pts = [], R0 = 0.19 + r() * 0.08;
  for (let k = 0; k <= 7; k++) { const t = k / 7; pts.push({ x: (t - 0.5) * L, y: R0 * 0.62 + Math.sin(t * 5 + semilla) * 0.03, z: Math.sin(t * 2.6) * 0.16, r: R0 * (1 - 0.42 * t) * (1 + 0.06 * Math.sin(k * 2.7)) }); }
  tubo(M.tile('liquen'), pts, 11, { col: [0.62, 0.60, 0.46] });
  for (let k = 0; k < 3; k++) { const q = pts[2 + k * 2], a = 0.5 + r() * 1.6; tubo(M.tile('rugosa'), [{ x: q.x, y: q.y, z: q.z, r: 0.05 }, { x: q.x + 0.2, y: q.y + Math.sin(a) * 0.4, z: q.z + Math.cos(a) * 0.4, r: 0.022 }], 6, { col: 0.62 }); }
  for (let i = 0; i < 26; i++) { const t = r(), q = pts[Math.min(6, t * 7 | 0)], a = 0.5 + r() * 2.1, x = (t - 0.5) * L, y = q.y + Math.sin(a) * q.r, z = q.z + Math.cos(a) * q.r; tarjeta(M.tile('ramaFina'), x, y + 0.01, z, 0, Math.sin(a), Math.cos(a), 0.08 + r() * 0.05, r() * 6, [0.62, 0.92, 0.30], 0, [x, y - 0.4, z]); }
  for (let i = 0; i < 9; i++) { const t = 0.15 + r() * 0.5, q = pts[t * 7 | 0], s = r() < 0.5 ? 1 : -1; for (let k = 0; k < 3; k++) hoja(M.tile('liso'), { x: (t - 0.5) * L + k * 0.03, y: q.y + 0.02 + r() * 0.08, z: q.z + s * q.r * 0.93, rumbo: s * 1.57 + (k - 1) * 0.5, elev: 0.1, largo: 0.07 + r() * 0.04, ancho: 0.04, segs: 2, caida: 0.3, quilla: -0.15, plano: false, col: [0.78, 0.56, 0.32], colPunta: [0.95, 0.86, 0.66], viento: 0 }); }
  for (let i = 0; i < 9; i++) { const a = i * 2.4 + r(), c = i < 5 ? -0.3 : 0.9; hoja(M.tile('helecho'), { x: c * L * 0.4, y: R0 * 0.9, z: 0.1, rumbo: a, elev: 1.0 - r() * 0.6, largo: 0.35 + r() * 0.3, ancho: 0.06, segs: 3, caida: 1.5, quilla: 0.15, plano: true, col: [0.95, 1.05, 0.85], viento: 0.3 }); }
  return { M };
}
/** Renuevo: árbol joven de la selva, vara delgada con dos o tres pisos de hojas. */
function renuevo(semilla) {
  const r = azarDe(semilla), M = new Malla(), H = 1.7 + r() * 1.4, ix = (r() - 0.5) * 0.4, iz = (r() - 0.5) * 0.4, hojas = ['ramaGrande', 'ramaAncha', 'ramaChica'][semilla % 3];
  tubo(M.tile('lisa'), [{ x: 0, y: -0.1, z: 0, r: 0.026 }, { x: ix * 0.4, y: H * 0.5, z: iz * 0.4, r: 0.018 }, { x: ix, y: H, z: iz, r: 0.007, w: 0.3 }], 5, { col: 0.9 });
  for (let i = 0; i < 15; i++) { const t = 0.38 + 0.62 * (i + r() * 0.6) / 15, a = i * 2.39996 + r() * 0.5, s = lerp(0.75, 0.36, t) * (0.8 + r() * 0.4), k = t < 0.5 ? t * 0.8 : lerp(0.4, 1, (t - 0.5) * 2); rama(M.tile(hojas), ix * k, H * t, iz * k, Math.cos(a), 0.35 + t * 0.5, Math.sin(a), s, (r() - 0.5) * 0.7, mez([0.78, 0.86, 0.72], [1.15, 1.2, 0.9], t), 0.35 + 0.3 * t, [ix * k, H * t - 0.7, iz * k], { hondo: 0.62, vence: 0.24, segs: 2 }); }
  return { M };
}
/** Matas de pasto para el tapiz vivo que acompaña al caminante. */
function mataPasto(alto, ancho, col) {
  const M = new Malla().tile('pasto');
  for (let i = 0; i < 3; i++) {
    const a = i * 1.047 + 0.3, cx = Math.cos(a) * ancho, cz = Math.sin(a) * ancho;
    const k = (i === 1 ? -1 : 1) * alto * 0.75, tx = -Math.sin(a) * k, tz = Math.cos(a) * k;       // cada plano se tiende hacia un lado: desde arriba cubre el suelo
    const q = [M.vert(-cx, -0.03, -cz, 0, 1, 0, 0, 1, por(col, 0.8), 0), M.vert(cx, -0.03, cz, 0, 1, 0, 1, 1, por(col, 0.8), 0), M.vert(cx * 1.15 + tx, alto, cz * 1.15 + tz, 0, 1, 0, 1, 0, col, alto * 0.6), M.vert(-cx * 1.15 + tx, alto, -cz * 1.15 + tz, 0, 1, 0, 0, 0, col, alto * 0.6)];
    M.cuad(q[0], q[1], q[2], q[3]);
  }
  return M;
}

// ── Catálogo ────────────────────────────────────────────────────────────────────────────────
/**
 * `tex` es lo que devuelve `cargaFlora`. Devuelve { mat, cat, lista }. `lista[id]` = { nombre, clase, cerca (geometría), lejos (datos crudos o null), tronco, alto, copa,
 * flores, frutas }; `cat[nombre]` = ids de sus variantes. Clases: 'arbol' (se ve desde toda la isla y da sombra),
 * 'mata' (arbustos: silueta lejana hasta ~450 m) y 'chica' (sólo cerca del caminante).
 */
export function especies(tex) {
  const mat = materialesFlora(tex), cat = {}, lista = [];
  const pon = (nombre, clase, variantes, gen) => {
    cat[nombre] = [];
    for (let v = 0; v < variantes; v++) {
      const c = gen(v, 1), l = clase === 'chica' ? null : gen(v, 0);
      const e = { id: lista.length, nombre, clase, cerca: c.M.geo(), lejos: l ? l.M.datos() : null, tronco: c.tronco || 0, alto: c.alto || 1, copa: c.copa || 1, flores: c.flores || [], frutas: c.frutas || [], tris: c.M.i.length / 3, trisLejos: l ? l.M.i.length / 3 : 0 };
      lista.push(e); cat[nombre].push(e.id);
    }
  };
  let s = 100;
  for (const [nombre, vs] of Object.entries(PALMAS)) { const base = s += 10; pon(nombre, nombre === 'palmita' ? 'mata' : 'arbol', nombre === 'palmita' ? 2 : vs.length * (nombre === 'cocotero' ? 2 : 1), (v, d) => palma(base + v, vs[v % vs.length], d)); }
  for (const [nombre, vs] of Object.entries(ARBOLES)) { const base = s += 10, n = nombre === 'selva' ? 8 : nombre === 'ceiba' || nombre === 'mango' || nombre === 'flamboyan' ? 2 : vs.length * 2; pon(nombre, 'arbol', n, (v, d) => arbol(base + v, vs[v % vs.length], d)); }
  pon('plumeria', 'arbol', 3, (v, d) => plumeria(400 + v, v === 2, d));
  pon('papaya', 'arbol', 2, (v, d) => papaya(410 + v, d));
  pon('platanera', 'mata', 3, (v, d) => platanera(420 + v, v !== 1, d));
  pon('arbusto', 'mata', 2, (v, d) => mata(430 + v, { cy: 0.7, rx: 0.8 + v * 0.2, ry: 0.65, n: 18, tam: 0.42, hojas: v ? 'ramaArbusto' : 'ramaChica', col: [0.95, 1.0, 0.92] }, d));
  pon('croton', 'mata', 2, (v, d) => mata(436 + v, { cy: 0.6, rx: 0.6, ry: 0.55, n: 18, tam: 0.36, hojas: 'ramaCroton', col: v ? [1.05, 0.9, 0.9] : [0.95, 1.05, 0.95] }, d));
  [ROJO, ROSA, AMARILLO, CORAL].forEach((c, k) => pon('hibisco' + k, 'mata', 1, (v, d) => mata(440 + k, HIBISCO(c), d)));
  [MAGENTA, MORADO, NARANJA, BLANCO].forEach((c, k) => { pon('buganvilia' + k, 'mata', 1, (v, d) => mata(450 + k, BUGAN(c, 'mata'), d)); pon('buganviliaTrepa' + k, 'mata', 1, (v, d) => mata(460 + k, BUGAN(c, 'trepa'), d)); });
  [MAGENTA, MORADO].forEach((c, k) => pon('buganviliaTecho' + k, 'mata', 1, (v, d) => mata(470 + k, BUGAN(c, 'techo'), d)));
  pon('seto', 'mata', 2, (v, d) => seto(480 + v, d));
  pon('heliconia', 'mata', 2, (v, d) => macolla(490 + v, 'heliconia', d));
  pon('ave', 'mata', 2, (v, d) => macolla(500 + v, 'ave', d));
  pon('jengibre', 'mata', 2, (v, d) => macolla(510 + v, 'jengibre', d));
  pon('helecho', 'chica', 2, v => helecho(520 + v, 1));
  pon('monstera', 'chica', 2, v => monstera(530 + v, 1));
  pon('pastoAlto', 'chica', 2, v => pastoAlto(540 + v, 1));
  [[BLANCO], [[1, 1, 1], 'gazania', 0.036], [[1, 1, 1], 'vinca'], [[0.52, 0.36, 0.9]]].forEach((c, k) => pon('flores' + k, 'chica', 1, () => floresBajas(550 + k, ...c)));
  [[1, 1, 1], [1.0, 0.8, 1.0], [1.0, 0.9, 0.5]].forEach((c, k) => pon('orquidea' + k, 'chica', 1, () => orquidea(560 + k, c)));
  // Tapiz: pasto corto de jardín, pasto silvestre, y los helechos/monsteras del sotobosque
  const tapiz = {
    cesped: mataPasto(0.13, 0.26, [1.25, 1.45, 1.15]).geo(), silvestre: mataPasto(0.5, 0.42, [1.15, 1.25, 1.0]).geo(),
    helecho: helecho(521, 0).M.geo(), monstera: monstera(531, 0).M.geo(), flores: floresBajas(551, [1, 1, 1], 'ursinia', 0.03).M.geo(),
    hojarasca: hojarasca(701).M.geo(), hojarasca2: hojarasca(702, 18).M.geo(),
  };
  // Matorral: lo que llena la selva entre tronco y tronco, por manchones (capa_vegetacion elige cuál y dónde)
  const g = c => c.M.geo(), matorral = {
    helecho: g(helecho(521, 1)), helecho2: g(helecho(524, 1)), oreja: g(monstera(530, 1)), calatea: g(monstera(533, 1)), arbusto: g(mata(434, { cy: 0.62, rx: 0.85, ry: 0.6, n: 17, tam: 0.42, hojas: 'ramaGrande', col: [0.86, 0.95, 0.82] }, 1)),
    renuevo0: g(renuevo(711)), renuevo1: g(renuevo(712)), renuevo2: g(renuevo(713)), palmita: lista[cat.palmita[0]].cerca, platanera: lista[cat.platanera[1]].cerca, heliconia: lista[cat.heliconia[0]].cerca, jengibre: lista[cat.jengibre[1]].cerca, tronco: g(troncoCaido(721)), tronco2: g(troncoCaido(724)),
  };
  return { mat, cat, lista, tapiz, matorral, TILES };
}
