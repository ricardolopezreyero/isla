// RLR · Isla La Encantada — Ricardo López Reyero
// Flora de la isla: el JARDÍN BOTÁNICO. Cada especie es una función que arma su malla (tronco, ramas, hojas, flores y
// frutos) y devuelve dos versiones: «cerca» (todo el detalle, se mece con el viento) y «lejos» (silueta de pocos
// triángulos para ver la selva entera).
// Las HOJAS son de verdad: escaneos CC0 de Poly Haven horneados como ramas, frondas, hojas y flores en un atlas (color con
// alfa + normal + cuánta luz deja pasar) por herramientas/materiales/flora.py, y una segunda lámina dibujada con botánica y la piel de
// esos escaneos (flora_hojas.py). Las CORTEZAS, tiras escaneadas que se repiten en metros reales. Toda la flora comparte un material.
// Para cambiar una planta: su receta (palma, arbol, platanera, mata… aquí; las que llegaron después, en especies.js; las herramientas con
// que se arman, en malla.js). Para cambiar una hoja o agregar otra: flora_hojas.py. Para cambiar DÓNDE crece: capa_vegetacion.js.
// Cómo se dibujan todas en tres llamadas: enjambre.js. Créditos: tex/flora/CREDITOS.md.
import * as THREE from 'three';
import { imagenDe } from '../nucleo/red.js';
import { VERTICE_ENJAMBRE } from './enjambre.js';
import { Malla, TILES, azarDe, lerp, rango, mez, por, terna, tubo, hoja, tarjeta, rama, penacho, esfera, flor, colgante, posaderos } from './malla.js';
import { NUEVAS } from './especies.js';
import { FRUTALES } from './frutales.js';
export { azarDe };

// ── Texturas escaneadas ─────────────────────────────────────────────────────────────────────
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
  const [J, color, normal, color2, normal2, corteza, cortezaN] = await Promise.all([
    fetch(url('hojas.json')).then(r => r.json()), hoja(`hojas${suf}.webp`, THREE.SRGBColorSpace), hoja(`hojas_n${suf}.webp`, THREE.NoColorSpace),
    hoja(`hojas2${suf}.webp`, THREE.SRGBColorSpace), hoja(`hojas2_n${suf}.webp`, THREE.NoColorSpace),
    tira(`cortezas${suf}.webp`, THREE.SRGBColorSpace), tira(`cortezas_n${suf}.webp`, THREE.NoColorSpace)]);
  Object.assign(TILES, J);
  return { color, normal, color2, normal2, corteza, cortezaN, lado: color.image.width, lado2: [color2.image.width, color2.image.height] };
}

// ── Materiales: uno para toda la flora (viento, luz que atraviesa la hoja, recorte por alfa) ───────
export const uViento = { value: 0 };
function materialesFlora(tex) {
  const U = {
    uT: uViento, uSolV: { value: new THREE.Vector3(0, 1, 0) }, uSolC: { value: new THREE.Color(1, 1, 1) },
    uEnc: { value: new THREE.Vector2(30, 40) },           // plantas chicas: se encogen entre estas distancias
    uEncT: { value: new THREE.Vector2(20, 28) },          // tapiz (pasto, helechos del suelo)
    tHojaN: { value: tex.normal }, tHojas2: { value: tex.color2 }, tHojas2N: { value: tex.normal2 }, uLado2: { value: new THREE.Vector2(tex.lado2[0], tex.lado2[1]) }, tCorteza: { value: tex.corteza }, tCortezaN: { value: tex.cortezaN }, uLado: { value: tex.lado },
  };
  /** El material: lee cada hoja de la textura de mallas (enjambre.js). `propios`: las texturas y la lista de esa llamada. */
  const planta = propios => {
    const m = new THREE.MeshStandardMaterial({ map: tex.color, alphaTest: 0.5, alphaToCoverage: true, side: THREE.DoubleSide, roughness: 0.56, metalness: 0, vertexColors: true });
    m.onBeforeCompile = sh => {
      Object.assign(sh.uniforms, U, propios);
      sh.vertexShader = sh.vertexShader
        .replace('#include <common>', `#include <common>\nuniform float uT; uniform vec2 uEnc; uniform vec2 uEncT;\n${VERTICE_ENJAMBRE(false)}`)
        .replace('#include <uv_vertex>', 'leeEnjambre(); vMapUv = eUv;')
        .replace('#include <color_vertex>', 'vColor = vec4(eColor, 1.0);')
        .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = eNormal;')
        .replace('#include <begin_vertex>', 'vec3 transformed = eMundo;');
      sh.fragmentShader = sh.fragmentShader
        .replace('#include <common>', `#include <common>
        uniform vec3 uSolV, uSolC; uniform sampler2D tHojaN; uniform mediump sampler2DArray tCorteza, tCortezaN; uniform float uLado;
        uniform sampler2D tHojas2, tHojas2N; uniform vec2 uLado2; varying float vFunde;
        varying vec4 vCorteza;
        /** Marco tangente sacado de la pantalla: sirve para tarjetas, tubos y hojas sin guardar tangentes. */
        void marcoUV(vec3 P, vec2 uv, out vec3 T, out vec3 B, out vec3 N) {
          vec3 q0 = dFdx(P), q1 = dFdy(P); vec2 s0 = dFdx(uv), s1 = dFdy(uv); float d = s0.x * s1.y - s1.x * s0.y; d = d < 0.0 ? -1.0 : 1.0;
          T = (q0 * s1.y - q1 * s0.y) * d; B = (q0 * s1.x - q1 * s0.x) * d; N = cross(q0, q1);      // B hacia arriba de la imagen (v crece hacia abajo)
          T /= length(T) + 1e-9; B /= length(B) + 1e-9; N /= length(N) + 1e-12;
        }`)
        .replace('#include <map_pars_fragment>', `#include <map_pars_fragment>
        /** El atlas son dos láminas: de v = 1 en adelante, la segunda. */
        vec4 deAtlas(vec2 uv, vec2 dx, vec2 dy) { return uv.y > 1.0 ? textureGrad(tHojas2, vec2(uv.x, uv.y - 1.0), dx, dy) : textureGrad(map, uv, dx, dy); }
        vec3 deRelieve(vec2 uv, vec2 dx, vec2 dy) { return uv.y > 1.0 ? textureGrad(tHojas2N, vec2(uv.x, uv.y - 1.0), dx, dy).xyz : textureGrad(tHojaN, uv, dx, dy).xyz; }`)
        // Color: la hoja del atlas o, si el triángulo es tronco, su corteza repetida en metros
        .replace('#include <map_fragment>', `
        float trama = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))), ve = vFunde >= 1.0 ? 1.0 : floor(vFunde * 4.0 + trama) * 0.25; if (ve <= 0.0) discard;      // cambio de detalle: se disuelve en las muestras del suavizado, sin puntos a la vista
        vec2 hx = dFdx(vMapUv), hy = dFdy(vMapUv), ladoH = vMapUv.y > 1.0 ? uLado2 : vec2(uLado), px = hx * ladoH, py = hy * ladoH; float nivel = max(0.0, 0.5 * log2(max(dot(px, px), dot(py, py)) + 1e-9));
        float capaC = floor(vCorteza.z + 0.5); bool esCorteza = capaC > 0.5;
        float macizo = vCorteza.w;                                             // 1 rama de copa · 0 hoja suelta · 0.5 tronco o fruto
        vec2 cx = dFdx(vCorteza.xy), cy = dFdy(vCorteza.xy); vec4 texel;
        if (esCorteza) texel = vec4(textureGrad(tCorteza, vec3(vCorteza.xy, capaC - 1.0), cx, cy).rgb, 1.0);
        else { texel = deAtlas(vMapUv, hx, hy); texel.a = min(1.0, texel.a * (1.0 + nivel * (macizo < 0.25 ? 0.12 : 0.07))); }     // los folíolos, más delgados, pierden más cobertura en los niveles chicos
        diffuseColor *= texel;`)
        .replace('#include <alphatest_fragment>', '#include <alphatest_fragment>\ndiffuseColor.a *= ve;')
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
            vec3 nt = deRelieve(vMapUv, hx, hy); pasaLuz = nt.z; nt.xy = nt.xy * 2.0 - 1.0; float z = sqrt(max(0.05, 1.0 - dot(nt.xy, nt.xy)));
            if (nivel < 4.5 && (macizo > 0.75 || macizo < 0.25)) {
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
        reflectedLight.directSpecular *= esCorteza ? 0.5 : mix(macizo > 0.75 ? 0.26 : 0.5, 0.20, smoothstep(0.5, 3.0, nivel));      // una rama son muchas hojas: no brilla toda junta como un vidrio
        reflectedLight.indirectSpecular *= esCorteza ? 0.25 : mix(0.42, 0.10, smoothstep(0.5, 3.0, nivel)); reflectedLight.indirectDiffuse *= esCorteza ? 1.15 : 1.32;
        #if NUM_DIR_LIGHTS > 0
        if (pasaLuz > 0.02) {
          float atras = max(dot(-normal, directLight.direction), 0.0), halo = pow(max(dot(-geometryViewDir, directLight.direction), 0.0), 5.0);
          vec3 savia = diffuseColor.rgb * mix(vec3(1.0), vec3(0.94, 1.12, 0.48), step(diffuseColor.r, diffuseColor.g * 1.12) * step(diffuseColor.b, diffuseColor.g));   // verdes: pasa más amarillo; pétalos: su propio color
          reflectedLight.directDiffuse += savia * directLight.color * pasaLuz * (0.10 + 0.62 * atras + 0.85 * halo) * RECIPROCAL_PI;
          reflectedLight.directDiffuse += savia * uSolC * pasaLuz * (macizo > 0.75 ? 1.0 : 0.7) * (0.05 + 0.10 * pow(max(dot(-geometryViewDir, uSolV), 0.0), 3.0));             // dentro de la copa la luz rebota de hoja en hoja: ninguna queda negra
        }
        #endif`);
    };
    m.customProgramCacheKey = () => 'flora';
    return m;
  };
  // Sombras: la misma hoja, un nivel más nítida (si no, de tan chica se vuelve un cuadro) y mecida igual
  const recorta = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tHojas2;').replace('#include <map_fragment>', 'diffuseColor.a = (vMapUv.y > 1.0 ? texture2D(tHojas2, vMapUv - vec2(0.0, 1.0), -1.2) : texture2D(map, vMapUv, -1.2)).a * 1.25;'); };
  const sombra = propios => {
    const m = new THREE.MeshDepthMaterial({ map: tex.color, alphaTest: 0.5, side: THREE.DoubleSide });
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, U, propios); recorta(sh); sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\nuniform float uT; uniform vec2 uEnc; uniform vec2 uEncT;\n${VERTICE_ENJAMBRE(true)}`).replace('#include <uv_vertex>', 'leeEnjambre(); vMapUv = eUv;').replace('#include <begin_vertex>', 'vec3 transformed = eMundo;'); };
    m.customProgramCacheKey = () => 'flora-sombra'; return m;
  };
  return { U, planta, sombra };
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
  palmaAbanico: [0, 1].map(k => ({ alto: [4.6 + k * 2, 6.4 + k * 2.2], curva: [0, 0.4], onda: 0.1, rt: 0.19, corteza: 'palma', colTronco: [0.74, 0.68, 0.60], pie: 1.4, hoja: 'abanico', faldon: 0, frondas: 26, frondasLejos: 14, frondasLigera: 10, gorda: 1.05, largo: 2.9, ancho: 1.36, segs: 4, quilla: 0.24, caida: 0.85, elev: [1.42, -0.55], colHoja: [1.5, 1.48, 1.2], secas: 5, vientoT: 0.25 })),
  coquito: [{ alto: [4.5, 6.5], curva: [0, 0.3], onda: 0.06, rt: 0.25, corteza: 'palma', colTronco: [0.72, 0.68, 0.62], pie: 1.25, frondas: 19, frondasLejos: 15, frondasLigera: 11, largo: 6.4, ancho: 0.82, segs: 5, quilla: -0.12, faldon: 0.35, caida: 0.95, elev: [1.5, 0.12], colHoja: [0.88, 0.98, 0.95], secas: 1, datiles: 2, vientoT: 0.2 }],
  cica: [0, 1].map(k => ({ alto: [0.35 + k * 0.4, 0.55 + k * 0.6], curva: [0, 0.05], onda: 0, rt: 0.15, pie: 1.15, corteza: 'rugosa', colTronco: [0.62, 0.56, 0.52], hoja: 'frondaDatil', faldon: 0, frondas: 38, frondasLejos: 13, frondasLigera: 13, gorda: 1.5, largo: 1.15, ancho: 0.155, segs: 4, quilla: 0.40, caida: 0.75, elev: [1.38, -0.12], colHoja: [0.62, 0.80, 0.62], secas: 0, vientoT: 0.02 })),
  palmita: [{ alto: [1.1, 1.9], curva: [0, 0.3], rt: 0.05, corteza: 'tallo', frondas: 9, frondasLigera: 9, largo: 1.6, ancho: 0.30, segs: 4, faldon: 0, quilla: -0.3, caida: 1.2, elev: [1.2, 0.1], secas: 0, vientoT: 0.2 }],
};

// ── Árboles de hoja ancha (selva, frutales, de flor) ────────────────────────────────────────
const FRUTOS = {
  naranja: (M, rd, x, y, z, w) => esfera(M, x, y, z, 0.046, 0.045, 0.046, [0.92, 0.32 + rd() * 0.08, 0.02], w),
  limon: (M, rd, x, y, z, w) => esfera(M, x, y, z, 0.034, 0.045, 0.034, rd() < 0.6 ? [0.85, 0.66, 0.06] : [0.28, 0.40, 0.07], w),
  guayaba: (M, rd, x, y, z, w) => esfera(M, x, y, z, 0.036, 0.04, 0.036, [0.50, 0.56, 0.16], w),
  aguacate: (M, rd, x, y, z, w) => esfera(M, x, y, z, 0.048, 0.072, 0.048, [0.07, 0.15, 0.05], w, 0.45),
};
/**
 * Un árbol a partir de su ficha (ARBOLES, abajo). El tamaño de la hoja no se pone directo: cada tarjeta es una ramita entera de 1.75 × `tam` metros,
 * así que para una hoja más chica se baja `tam` y se suben `tarjetas` y `racimos`. `suelta`: orilla dispareja y ramas más repartidas (0 = copa redonda);
 * `curva`: cuánto se vence cada ramita (con ella se dibuja en dos tramos y no queda plana).
 */
function arbol(semilla, o, det) {
  const r = azarDe(semilla), rd = azarDe(semilla * 13 + 5), M = new Malla(); M.menuda = !!o.suelta;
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
  const ch = o.colHoja || [1, 1, 1], rk = azarDe(semilla * 7 + 1), K = o.racimos ?? nR * 2 + 4, rac = [], lob = (0.10 + rk() * 0.12) * (1 + (o.suelta || 0) * 0.5), fl = rk() * 6.283;
  for (let i = 0; i < K; i++) {
    const uy = 1 - 1.34 * (i + 0.5) / K, a = i * 2.39996 + rk() * 0.8, q = uy > 0 ? Math.sqrt(1 - uy * uy) : 1 + uy * 0.5, f = (0.60 + 0.24 * rk()) * (1 + lob * Math.sin(a * 2 + fl) + lob * 0.7 * Math.sin(a * 3 - fl));
    if (o.pisos) { const p = Math.floor((1 - uy) / 1.34 * o.pisos * 0.999), e = 1 - 0.16 * Math.abs(p - o.pisos + 1), g = Math.sqrt((i * 0.618034) % 1) * 0.86; rac.push({ x: C[0] + Math.cos(a) * rx * g * e, y: C[1] + ry * (0.85 - p * 1.7 / (o.pisos - 1)) * 0.9, z: C[2] + Math.sin(a) * rx * g * e, dx: Math.cos(a), dy: 0.05, dz: Math.sin(a), k: 0.85 + rk() * 0.35, t: rk() }); continue; }      // almendro: la copa va por pisos, como repisas
    rac.push({ x: C[0] + Math.cos(a) * q * rx * f, y: C[1] + uy * ry * (0.62 + 0.24 * rk()), z: C[2] + Math.sin(a) * q * rx * f, dx: Math.cos(a) * q, dy: uy, dz: Math.sin(a) * q, k: 0.78 + rk() * 0.44, t: rk() });
  }
  if (o.suelta) rac.forEach((p, i) => { const f = Math.min(1 + o.suelta * ([0.10, -0.16, 0.03, -0.24, 0.14][i % 5]), 0.90 * rx / (Math.hypot(p.x - C[0], p.z - C[2]) + 1e-3)); p.x = C[0] + (p.x - C[0]) * f; p.z = C[2] + (p.z - C[2]) * f; p.k *= 1 - o.suelta * 0.12 * ((i * 0.618) % 1); });      // copa de orilla dispareja: unos racimos se asoman y otros se quedan adentro
  const punta = p => { let m = rac[0], dm = 1e9; for (const c of rac) { const d = (c.x - p.x) ** 2 + (c.y - p.y) ** 2 + (c.z - p.z) ** 2; if (d < dm) { dm = d; m = c; } } return m; };   // las ramas maestras terminan dentro de un racimo, nunca peladas
  if (det) {
    const pts = [], fz = gi * 3, nc = 5;
    for (const t of [0, 0.4 / alto, 1.1 / alto, 1]) { const p = eje(t), y = p.y - (t ? 0 : 0.3), h = Math.max(0, y); pts.push({ ...p, y, r: rt * (1 - 0.42 * t) * (1 + 0.55 * Math.exp(-h / (rt * 1.6))), l: 0.75 * Math.exp(-h / (rt * 1.5)) }); }   // pie con costillas de raíz
    if (o.zancos) { pts[0].y = 0.5; pts[1].y = 0.75; pts[2].y = Math.max(1.1, alto * 0.5); for (const p of pts) p.l = 0; pts[0].r = rt * 0.7; }
    tubo(M.tile(corteza), pts, 9, { vm: 1.6, col: o.enrejado ? por(terna(ct), 0.55) : ct, costillas: nc, fase: fz });
    for (let i = 0; i < (o.zancos || 0); i++) {                         // mangle: raíces en arco que lo sostienen sobre el lodo
      const a = i * 2.39996 + r() * 0.5, ca = Math.cos(a), sa = Math.sin(a), y = 0.6 + 1.0 * r(), d = 0.55 + y * (0.55 + r() * 0.4);
      tubo(M, [0, 0.2, 0.42, 0.62, 0.8, 0.93, 1].map(q => ({ x: ca * d * (0.06 + 0.94 * q), y: -0.35 + (y + 0.35) * (1 - Math.pow(q, 2.6)), z: sa * d * (0.06 + 0.94 * q), r: 0.040 - 0.014 * q })), 5, { vm: 1.2, col: por(terna(ct), 0.86) });
    }
    for (let i = 0; i < (o.enrejado || 0); i++) {                       // matapalo: la reja de raíces que ya se comió al árbol que abrazaba
      const s = i % 2 ? 1 : -1, a0 = i / o.enrejado * 6.283 + r() * 0.4, vuelta = s * (0.5 + r() * 1.1), g = rt * (0.16 + r() * 0.12), en = t => { const p = eje(t), a = a0 + vuelta * t + Math.sin(t * 9 + i) * 0.16, R = rt * (1.0 + 1.0 * Math.exp(-t * alto / 0.9) - 0.32 * t); return { x: p.x + Math.cos(a) * R, y: p.y - (t ? 0 : 0.3), z: p.z + Math.sin(a) * R, r: g * (1 + 0.8 * Math.exp(-t * 7)) * (1 - 0.35 * t) }; };
      tubo(M, [0, 0.07, 0.2, 0.38, 0.56, 0.76, 0.98].map(en), 5, { vm: 1.3, col: por(terna(ct), 0.86 + r() * 0.24) });
    }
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
  if (!det) {                                                             // silueta: una rama grande por cada par de racimos; las copas menudas, a media distancia, con el doble de ramas más chicas
    const nL = o.lejos ?? 9, tronco = M.i.length, silueta = (n, ancho) => {
      for (let i = 0; i < n; i++) {
        const p = rac[Math.floor((i + 0.5) * K / n)], tam = Math.max(o.tam * 1.3, rx * ancho) * (0.4 + 0.6 * p.k), esFlor = o.flor && rk() < o.flor.frac * 1.1;
        M.tile(esFlor ? 'florMasa' : o.hojas);
        tarjeta(M, lerp(C[0], p.x, 0.98), lerp(C[1], p.y, 0.95), lerp(C[2], p.z, 0.98), p.dx + (rk() - 0.5) * 0.5, p.dy + 0.4, p.dz + (rk() - 0.5) * 0.5, tam * (esFlor ? 0.66 + p.t * 0.2 : 1), rk() * 6.283, esFlor ? por(o.flor.col, 0.66 + p.t * 0.14) : por(tono(ch, p.t), 0.62 + 0.24 * Math.max(0, p.dy) + p.t * 0.1), 0, base);
      }
    };
    silueta(nL, 0.61); if (o.suelta && !M.minima) { M.ligera = M.i; M.i = M.i.slice(0, tronco); silueta(nL * 2, 0.40); }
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
        const s = o.tam * 1.75 * p.k * (0.8 + rd() * 0.4), ab = o.suelta ? 0.42 : 0.22, x = p.x + vx * s * ab, y = p.y + vy * s * ab * 0.72, z = p.z + vz * s * ab;
        const tx = (x + dx * s * 0.75 - C[0]) / rx, ty = (y + dy * s * 0.75 - C[1]) / ry, tz = (z + dz * s * 0.75 - C[2]) / rx, h = Math.min(1.1, Math.hypot(tx, ty, tz));
        const luz = (0.40 + 0.56 * h * h) * (0.80 + 0.20 * Math.max(-0.5, Math.min(1, ty + 0.3))) * (0.88 + rd() * 0.24);
        if (florido && h > 0.62 && ty > -0.35 && rd() < 0.85) { M.tile('florMasa'); tarjeta(M, x + dx * s * 0.6, y + dy * s * 0.55 + 0.06, z + dz * s * 0.6, dx * 0.9 + (rd() - 0.5) * 0.9, dy + 0.35, dz * 0.9 + (rd() - 0.5) * 0.9, o.tam * 0.66 * (0.7 + rd() * 0.5), rd() * 6.283, por(fr.col, 0.62 + 0.42 * luz), 0.35, cn2); if (rd() < 0.45) continue; }
        const br = o.brote && rd() < o.brote.frac ? o.brote.col : [1, 1, 1];
        M.tile(o.hojas); rama(M, x, y, z, dx, dy, dz, s, (rd() + rd() - 1) * 1.1, [cc[0] * luz * br[0], cc[1] * luz * br[1], cc[2] * luz * br[2]], 0.34, cn2, { hondo: 0.55, vence: o.curva ?? 0.14, segs: o.curva ? 2 : 1 });
      }
    }
  }
  const frutas = [];
  for (let i = 0; i < (o.racimosOro ? (det ? o.racimosOro : 5) : 0); i++) {      // lluvia de oro: racimos que cuelgan de toda la copa
    const p = rac[(i * 5 + 1) % K], a = rd() * 6.283, d = o.tam * rd() * 0.8, L = (det ? 0.62 : 1.3) * (0.7 + rd() * 0.6); M.tile('racimoOro');
    for (let q = 0; q < (det ? 2 : 1); q++) colgante(M, p.x + Math.cos(a) * d, p.y - 0.1 - rd() * 0.2, p.z + Math.sin(a) * d, a + q * 1.571, L * 0.42, L, por([1.05, 1.0, 0.8], 0.85 + rd() * 0.3), 0.55);
  }
  for (let i = 0; i < (det && o.enTronco ? o.enTronco.n : 0); i++) {             // frutos pegados al tronco y al arranque de las ramas
    const t = 0.26 + 0.70 * i / o.enTronco.n, p = eje(t), a = i * 2.39996 + r(), R = rt * (1 - 0.42 * t), ca = Math.cos(a), sa = Math.sin(a); frutas.push(EN_TRONCO[o.enTronco.tipo](M, rd, p.x + ca * R, p.y, p.z + sa * R, ca, sa));
  }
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
  // Selva: dosel alto de tronco limpio (se camina por debajo). Cada especie con su corteza, su porte y su hoja.
  caoba: [{ alto: [7, 10], rx: [4.6, 6.0], ry: [2.6, 3.4], rt: 0.34, ramas: 6, tarjetas: 32, tam: 0.82, hojas: 'ramaAncha', racimos: 30, suelta: 0.7 }],
  ramon: [{ alto: [8.5, 12], rx: [5.0, 6.6], ry: [2.4, 3.0], rt: 0.38, ramas: 6, tarjetas: 34, tam: 0.8, hojas: 'ramaCafe', corteza: 'lisa', colTronco: [0.72, 0.70, 0.64], racimos: 32, suelta: 0.7, colHoja: [1.2, 1.2, 1.0] }],
  laurel: [{ alto: [5.5, 7.5], rx: [3.8, 4.8], ry: [2.8, 3.6], rt: 0.28, ramas: 5, tarjetas: 32, tam: 0.78, hojas: 'ramaChica', corteza: 'liquen', colHoja: [1.24, 1.20, 0.96], racimos: 26, suelta: 0.7 }],
  chicozapote: [{ alto: [9.5, 13], rx: [4.4, 5.4], ry: [3.2, 4.2], rt: 0.36, ramas: 6, tarjetas: 30, tam: 0.86, hojas: 'ramaMangle', corteza: 'oscura', colTronco: [1.0, 1.12, 1.35], colHoja: [1.1, 1.14, 0.98], centro: 0.7, racimos: 28, suelta: 0.7 }],
  paloMulato: [{ alto: [5, 7.5], rx: [3.6, 4.6], ry: [2.2, 2.8], rt: 0.30, ramas: 5, tarjetas: 24, tam: 0.76, hojas: 'ramaAncha', corteza: 'lisa', colTronco: [1.35, 0.56, 0.30], colHoja: [1.18, 1.16, 0.92], inclina: 1.6, horquilla: 0.7, racimos: 24, suelta: 0.7 }],
  parota: [{ alto: [5, 6.8], rx: [8, 10], ry: [2.0, 2.5], rt: 0.62, ramas: 8, tarjetas: 26, tam: 1.08, hojas: 'ramaFina', corteza: 'liquen', colTronco: [0.86, 0.82, 0.76], penacho: 0.4, inclina: 0.5, horquilla: 0.75, colHoja: [0.72, 0.86, 0.72], lejos: 11, racimos: 34, suelta: 0.7 }],
  matapalo: [{ alto: [8, 11], rx: [5.5, 7], ry: [3.0, 3.8], rt: 0.46, ramas: 7, tarjetas: 30, tam: 1.0, hojas: 'ramaChica', corteza: 'lisa', colTronco: [0.92, 0.87, 0.78], enrejado: 11, colHoja: [0.86, 0.95, 0.86], racimos: 30, suelta: 0.7 }],
  ceiba: [0, 1].map(k => ({ alto: [13 + k * 2, 16 + k * 2], rx: [9.5, 11.5], ry: [3.6, 4.4], rt: 0.85 + k * 0.15, ramas: 9, tarjetas: 30, tam: 1.25, hojas: 'ramaGrande', corteza: 'lisa', colTronco: [0.78, 0.77, 0.71], contrafuertes: 6, penacho: 0.36, horquilla: 1, inclina: 0.3, colHoja: [1.0, 1, 0.96], racimos: 36, suelta: 0.7 })),
  higuera: [{ alto: [7.5, 9.5], rx: [8, 10], ry: [3.4, 4.2], rt: 0.7, ramas: 9, tarjetas: 28, tam: 1.12, hojas: 'ramaChica', corteza: 'lisa', colTronco: [0.68, 0.66, 0.62], raices: 7, penacho: 0.38, colHoja: [0.82, 0.92, 0.84], racimos: 36, suelta: 0.7 }],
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
  rosaMorada: [{ alto: [4.4, 5.8], rx: [3.6, 4.6], ry: [2.2, 2.8], rt: 0.25, ramas: 6, tarjetas: 18, tam: 0.86, hojas: 'ramaAncha', corteza: 'liquen', colTronco: [0.9, 0.86, 0.8], flor: { col: [0.90, 0.36, 0.60], frac: 0.95 }, centro: 0.55, penacho: 0.4, racimos: 22 }],
  lluviaOro: [{ alto: [2.8, 3.6], rx: [2.8, 3.6], ry: [1.9, 2.4], rt: 0.17, ramas: 5, tarjetas: 13, tam: 0.95, hojas: 'ramaAncha', corteza: 'lisa', colTronco: [0.95, 0.92, 0.84], colHoja: [1.2, 1.2, 0.9], racimosOro: 46, centro: 0.6 }],
  // De traspatio y de huerto
  yaca: [{ alto: [2.8, 3.8], rx: [2.6, 3.2], ry: [2.8, 3.4], rt: 0.20, ramas: 5, tarjetas: 22, tam: 0.72, hojas: 'ramaGrande', colHoja: [0.80, 0.92, 0.80], enTronco: { tipo: 'yaca', n: 7 }, centro: 0.68, racimos: 20 }],
  cacao: [{ alto: [1.4, 2.0], rx: [1.9, 2.5], ry: [1.2, 1.6], rt: 0.09, ramas: 5, tarjetas: 24, tam: 0.56, hojas: 'ramaLarga', corteza: 'liquen', colHoja: [1.0, 1.02, 0.95], brote: { frac: 0.10, col: [1.42, 0.86, 0.66] }, enTronco: { tipo: 'cacao', n: 15 }, centro: 0.6, inclina: 0.8, racimos: 24, curva: 0.34 }],
  // Costa
  almendro: [{ alto: [3.6, 5.0], rx: [3.8, 4.8], ry: [1.7, 2.1], rt: 0.20, ramas: 7, tarjetas: 13, tam: 0.95, hojas: 'ramaAlmendro', corteza: 'rugosa', colTronco: [0.92, 0.86, 0.80], pisos: 3, centro: 0.25, colHoja: [1.05, 1.08, 0.95], racimos: 24 }],
  uvaMar: [{ alto: [0.9, 1.5], rx: [2.1, 2.9], ry: [1.2, 1.6], rt: 0.13, ramas: 7, tarjetas: 14, tam: 0.52, hojas: 'ramaUva', corteza: 'lisa', colTronco: [0.98, 0.88, 0.76], inclina: 1.7, horquilla: 0.45, centro: 0.5, colHoja: [1.0, 1.06, 0.98], fruto: { tipo: 'uva', n: 12, tallo: 0.05 }, racimos: 24, suelta: 0.9, curva: 0.24 }],
  mangle: [{ alto: [2.3, 3.2], rx: [2.2, 3.0], ry: [1.6, 2.2], rt: 0.10, ramas: 6, tarjetas: 14, tam: 0.82, hojas: 'ramaMangle', corteza: 'lisa', colTronco: [0.92, 0.66, 0.52], zancos: 13, colHoja: [1.02, 1.08, 0.92], inclina: 0.8, centro: 0.55 }],
};
FRUTOS.uva = (M, rd, x, y, z, w) => { for (let i = 0; i < 9; i++) { const a = i * 2.4, d = 0.028 * (1 - i / 14); esfera(M, x + Math.cos(a) * d, y - i * 0.021, z + Math.sin(a) * d, 0.016, 0.018, 0.016, rd() < 0.55 ? [0.30, 0.05, 0.13] : [0.36, 0.44, 0.10], w, 0, 5, 2); } };
/** Los que nacen pegados al tronco: yaca (enorme, de piel picuda) y cacao (mazorca de costillas, del verde al vino). */
const EN_TRONCO = {
  yaca: (M, rd, x, y, z, ca, sa) => { const g = 0.13 + rd() * 0.05, X = x + ca * (g + 0.05), Z = z + sa * (g + 0.05); esfera(M, X, y - g, Z, g, g * 1.55, g, b => mez([0.62, 0.78, 0.22], [0.92, 0.80, 0.24], b * 0.5 + 0.5), 0, 0, 10, 7, 'espinas'); return [X, y - g, Z]; },
  cacao: (M, rd, x, y, z, ca, sa) => { const X = x + ca * 0.055, Z = z + sa * 0.055, q = rd(), c = q < 0.4 ? [0.62, 0.11, 0.05] : q < 0.75 ? [0.90, 0.52, 0.06] : [0.38, 0.46, 0.10], p = [0, 0.18, 0.5, 0.8, 1].map((t, k) => ({ x: X, y: y - t * 0.19, z: Z, r: [0.012, 0.036, 0.044, 0.027, 0.004][k], l: 0.16 })); tubo(M.tile('liso'), p, 10, { col: c, costillas: 5, fase: q * 6 }); return [X, y - 0.1, Z]; },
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
  return { M, alto: 0.6, copa: 2.4 };
}
/** Renuevo: árbol joven de la selva, vara delgada con dos o tres pisos de hojas. */
function renuevo(semilla) {
  const r = azarDe(semilla), M = new Malla(), H = 1.7 + r() * 1.4, ix = (r() - 0.5) * 0.4, iz = (r() - 0.5) * 0.4, hojas = ['ramaGrande', 'ramaAncha', 'ramaChica'][semilla % 3];
  tubo(M.tile('lisa'), [{ x: 0, y: -0.1, z: 0, r: 0.026 }, { x: ix * 0.4, y: H * 0.5, z: iz * 0.4, r: 0.018 }, { x: ix, y: H, z: iz, r: 0.007, w: 0.3 }], 5, { col: [0.56, 0.55, 0.38] });
  for (let i = 0; i < 15; i++) { const t = 0.38 + 0.62 * (i + r() * 0.6) / 15, a = i * 2.39996 + r() * 0.5, s = lerp(0.75, 0.36, t) * (0.8 + r() * 0.4), k = t < 0.5 ? t * 0.8 : lerp(0.4, 1, (t - 0.5) * 2); rama(M.tile(hojas), ix * k, H * t, iz * k, Math.cos(a), 0.35 + t * 0.5, Math.sin(a), s, (r() - 0.5) * 0.7, mez([0.78, 0.86, 0.72], [1.15, 1.2, 0.9], t), 0.35 + 0.3 * t, [ix * k, H * t - 0.7, iz * k], { hondo: 0.62, vence: 0.24, segs: 2 }); }
  return { M, alto: H + 0.4, copa: 0.9 };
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
 * `tex` es lo que devuelve `cargaFlora`. Devuelve { mat, cat, lista, tapiz, matorral }. `lista[id]` = { nombre, clase, mallas (los cinco detalles, ver enjambre.js),
 * tronco, alto, copa, flores, frutas }; `cat[nombre]` = ids de sus variantes; `tapiz` y `matorral`, los ids de lo que se siembra solo al caminar.
 * Clases: 'arbol' (se ve desde toda la isla y da sombra), 'mata' (arbustos: silueta lejana hasta ~450 m) y 'chica' (sólo cerca del caminante).
 */
export function especies(tex) {
  const mat = materialesFlora(tex), cat = {}, lista = [], quieta = M => { M.v.fill(0); return M; };
  /** Una receta, sus detalles: la misma `gen(v, det)` se corre a varios niveles (ver Malla.nivel). */
  const detalles = (gen, v, clase) => {
    const a = (nivel, det) => { Malla.nivel = nivel; const c = gen(v, det); Malla.nivel = 1; return c; };
    const c = a(1, 1), mallas = [c.M, a(0.5, 1).M]; if (mallas[1].i.length > c.M.i.length * 0.85) mallas[1] = null;      // lo que ya es sencillo no necesita versión media
    if (clase === 'arbol' || clase === 'mata') { const l = quieta(a(0, 0).M); mallas.push(l, l.aligerada(), clase === 'arbol' ? quieta(a(-2, 0).M) : null); }
    return { c, mallas };
  };
  const forma = (nombre, clase, { c, mallas }, extra) => {
    const alto = c.alto || 1, e = { id: lista.length, nombre, clase, mallas, tronco: c.tronco || 0, alto, copa: c.copa || 1, flores: c.flores || [], frutas: c.frutas || [], cambia: Math.min(28, Math.max(9, 7 + alto * 2.2)), sombra: clase === 'arbol' || (clase === 'mata' && alto > 2.2), posan: mallas[0] && clase !== 'tapiz' ? posaderos(mallas[0]) : null, ...extra };      // posan: dónde se paran mariposas y aves
    lista.push(e); return e.id;
  };
  const pon = (nombre, clase, variantes, gen) => { cat[nombre] = []; for (let v = 0; v < variantes; v++) cat[nombre].push(forma(nombre, clase, detalles(gen, v, clase))); };
  let s = 100;
  for (const [nombre, vs] of Object.entries(PALMAS)) { const base = s += 10; pon(nombre, /^(palmita|cica)$/.test(nombre) ? 'mata' : 'arbol', nombre === 'palmita' ? 2 : vs.length * (nombre === 'cocotero' ? 2 : 1), (v, d) => palma(base + v, vs[v % vs.length], d)); }
  for (const [nombre, vs] of Object.entries(ARBOLES)) { const base = s += 10, n = Math.max(2, vs.length); pon(nombre, 'arbol', n, (v, d) => arbol(base + v, vs[v % vs.length], d)); }
  pon('plumeria', 'arbol', 3, (v, d) => plumeria(400 + v, v === 2, d));
  pon('papaya', 'arbol', 2, (v, d) => papaya(410 + v, d));
  pon('platanera', 'mata', 3, (v, d) => platanera(420 + v, v !== 1, d));
  pon('croton', 'mata', 2, (v, d) => mata(436 + v, { cy: 0.6, rx: 0.6, ry: 0.55, n: 18, tam: 0.36, hojas: 'ramaCroton', col: v ? [1.05, 0.9, 0.9] : [0.95, 1.05, 0.95] }, d));
  [ROJO, ROSA, AMARILLO, CORAL].forEach((c, k) => pon('hibisco' + k, 'mata', 1, (v, d) => mata(440 + k, HIBISCO(c), d)));
  [MAGENTA, MORADO, NARANJA, BLANCO].forEach((c, k) => { pon('buganvilia' + k, 'mata', 1, (v, d) => mata(450 + k, BUGAN(c, 'mata'), d)); pon('buganviliaTrepa' + k, 'mata', 1, (v, d) => mata(460 + k, BUGAN(c, 'trepa'), d)); });
  [MAGENTA, MORADO].forEach((c, k) => pon('buganviliaTecho' + k, 'mata', 1, (v, d) => mata(470 + k, BUGAN(c, 'techo'), d)));
  pon('seto', 'mata', 2, (v, d) => seto(480 + v, d));
  pon('heliconia', 'mata', 2, (v, d) => macolla(490 + v, 'heliconia', d));
  pon('ave', 'mata', 2, (v, d) => macolla(500 + v, 'ave', d));
  pon('jengibre', 'mata', 2, (v, d) => macolla(510 + v, 'jengibre', d));
  pon('helecho', 'chica', 2, v => helecho(520 + v, 1));
  pon('oreja', 'chica', 2, v => monstera(530 + v * 2, 1)); pon('calatea', 'chica', 2, v => monstera(531 + v * 2, 1));
  pon('pastoAlto', 'chica', 2, v => pastoAlto(540 + v, 1));
  [['vinca0', BLANCO], ['gazania', [1, 1, 1], 'gazania', 0.036], ['vinca1', [1, 1, 1], 'vinca'], ['vinca2', [0.52, 0.36, 0.9]]].forEach(([nombre, ...c], k) => pon(nombre, 'chica', 1, () => floresBajas(550 + k, ...c)));
  [[1, 1, 1], [1.0, 0.8, 1.0], [1.0, 0.9, 0.5]].forEach((c, k) => pon('orquidea' + k, 'chica', 1, () => orquidea(560 + k, c)));
  for (const e of [...NUEVAS, ...FRUTALES]) pon(...e);
  // Tapiz: pasto corto de jardín, pasto silvestre, y los helechos/monsteras del sotobosque
  const suelto = (clase, gen, extra) => forma('_', clase, detalles(gen, 0, clase), extra), tapiz = {
    cesped: suelto('tapiz', () => ({ M: mataPasto(0.13, 0.26, [1.25, 1.45, 1.15]) })), silvestre: suelto('tapiz', () => ({ M: mataPasto(0.5, 0.42, [1.15, 1.25, 1.0]) })),
    helecho: suelto('tapiz', () => helecho(521, 0)), monstera: suelto('tapiz', () => monstera(531, 0)), flores: suelto('tapiz', () => floresBajas(551, [1, 1, 1], 'ursinia', 0.03)),
    hojarasca: suelto('tapiz', () => hojarasca(701)), hojarasca2: suelto('tapiz', () => hojarasca(702, 18)),
  };
  // Matorral: lo que llena la selva entre tronco y tronco, por manchones (capa_vegetacion elige cuál y dónde)
  const da = { sombraSuelta: true }, prestada = (id, extra) => { const { mallas, ...e } = lista[id]; return forma('_', 'suelta', { c: e, mallas: mallas.slice(0, 2) }, extra); }, matorral = {
    helecho: suelto('suelta', () => helecho(521, 1)), helecho2: suelto('suelta', () => helecho(524, 1)), oreja: suelto('suelta', () => monstera(530, 1)), calatea: suelto('suelta', () => monstera(533, 1)), cafeto: prestada(cat.cafeto[0]), costilla: prestada(cat.costilla[0]), costilla2: prestada(cat.costilla[1]), filodendro: prestada(cat.filodendro[0]), anturio: prestada(cat.anturio[0]), nido: prestada(cat.nido[0]), costus: prestada(cat.costus[0]), helechoArbor: prestada(cat.helechoArbor[0], da),
    renuevo0: suelto('suelta', () => renuevo(711), da), renuevo1: suelto('suelta', () => renuevo(712), da), renuevo2: suelto('suelta', () => renuevo(713), da), palmita: prestada(cat.palmita[0], da), platanera: prestada(cat.platanera[1], da), heliconia: prestada(cat.heliconia[0]), jengibre: prestada(cat.jengibre[1]), tronco: suelto('suelta', () => troncoCaido(721), da), tronco2: suelto('suelta', () => troncoCaido(724), da),
  };
  return { mat, cat, lista, tapiz, matorral };
}
