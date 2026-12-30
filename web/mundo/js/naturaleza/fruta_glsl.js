// RLR · Isla La Encantada — Ricardo López Reyero
// Cómo se ve la FRUTA. No hay modelos ni fotos: la gráfica arma cada una con su perfil (TIPOS en frutales.js) y le pinta la piel con cuentas:
// poros del limón, la mandarina y la toronja; puntitos y vetas de la manzana; verrugas del aguacate. Por eso no se baja ni un byte.
//   materialFruta(comunes)   las del árbol: miles en UNA sola llamada. Cada copia es un paquete de 8 cuadros de una fruta, un tallo, una hoja o una flor
//   materialMano(comunes)    la que se trae en la mano: malla fina que además se muerde, se pela o se parte (`uModo`)
// El crecimiento también se calcula aquí, con la hora en que se arrancó: la capa sólo dice qué hora es (`uAhora`).
// La lista de qué se dibuja y con cuánto detalle la hace capa_frutales.js.
import * as THREE from 'three';
import { TIPOS, FRUTAS, ESPERA, CRECE, PASOS, LUGAR, tablaPerfiles } from './frutales.js';

/** Detalles de cada fruta: [gajos, anillos]. Los anillos × gajos se reparten en paquetes de 8 cuadros. */
export const MALLAS = [[16, 12], [12, 8], [8, 6], [6, 4], [4, 2]];
export const PAQUETES = MALLAS.map(([a, b]) => Math.ceil(a * b / 8));
export const TALLO = 5, HOJA = 6, FLOR = 7;                  // clases de paquete además de los cinco detalles
export const MODOS = { entera: 0, muerde: 1, gajos: 2, partida: 3, mitad: 4 };
const N = v => Number.isInteger(v) ? v + '.0' : String(v), lista = f => TIPOS.map(f).join(', ');

/** Los 33 lugares de cada forma en una tabla: [x, y, z, viento] [giro, ladeo, talla, tipo + luz / 2]. */
export function tablaLugares(formas) {
  const T = new Float32Array(FRUTAS * 2 * formas.length * 4);
  formas.forEach(({ frutas, tipo }, k) => frutas.forEach((f, i) => { const o = (k * FRUTAS + i) * 8; T.set([f[0], f[1], f[2], f[3], f[4], f[5], f[6], tipo + Math.min(0.99, f[7]) * 0.5], o); }));
  const t = new THREE.DataTexture(T, FRUTAS * 2, formas.length, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t;
}
export function texturaPerfiles() { const t = new THREE.DataTexture(tablaPerfiles(), PASOS, TIPOS.length, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; }

const FORMA = `
  uniform sampler2D tPerfil;
  varying vec3 vP; varying vec4 vF; varying vec3 vO; varying vec2 vS;      // vP: punto de la fruta (m, desde su centro) · vF: tipo, clase, madurez, luz · vO: el mismo punto antes de morderla · vS: vuelta y altura (0 a 1)
  const float RADIO[6] = float[6](${lista(t => t.radio.toFixed(5))}), ARRIBA[6] = float[6](${lista(t => t.arriba.toFixed(5))}), ABAJO[6] = float[6](${lista(t => t.abajo.toFixed(5))}), TALLO_L[6] = float[6](${lista(t => t.tallo.toFixed(4))});
  const float CALIZ[6] = float[6](.0052, .0016, .0016, .0044, .0060, .0040), GRUESO[6] = float[6](.0021, .0013, .0013, .0018, .0028, .0020);
  const vec2 HOJA_L[6] = vec2[6](${lista(t => `vec2(${t.hoja.map(N).join(', ')})`)});
  vec4 perfil(int k, float t) { float x = clamp(t, 0.0, 1.0) * ${N(PASOS - 1)}; int i = int(min(x, ${N(PASOS - 2)})); return mix(texelFetch(tPerfil, ivec2(i, k), 0), texelFetch(tPerfil, ivec2(i + 1, k), 0), x - float(i)); }
  float junta(float v) { return v - 0.11 * sin(6.28318 * v); }                                                // más anillos en los polos: ahí están el hoyito y la punta
  /** Punto de la piel: y = 0 donde entra el rabito, hacia abajo negativo. Ninguna sale igual: gajos marcados, un lado más lleno que otro. */
  vec3 piel(int k, float th, float t, float sem, out vec3 n) {
    vec4 f = perfil(k, t); float b = 0.5 - 0.5 * cos(3.14159 * t), ap = k == 1 || k == 2 ? 1.0 : 0.0;
    float r = f.x * (1.0 + ap * 0.030 * cos(th * 5.0 + sem * 6.0) * b * b + (k == 3 ? 0.016 * cos(th * 9.0) * (1.0 - b) : 0.0) + 0.030 * sin(th + sem * 40.0) + 0.018 * sin(th * 2.0 + sem * 90.0));
    float y = f.y + ap * 0.0024 * cos(th * 5.0 + sem * 6.0) * smoothstep(0.80, 0.97, t);
    n = vec3(cos(th) * f.z, f.w, sin(th) * f.z); n /= length(n) + 1e-6; return vec3(cos(th) * r, y + (k == 5 ? 0.0 : 0.05 * f.x * sin(th * 1.0 + sem * 17.0)), sin(th) * r);
  }`;

const VERTICE_ARBOL = `
  uniform highp sampler2D tLugar, tPlanta; uniform float uAhora, uT; uniform vec4 uFunde; uniform vec3 uOjo;
  attribute vec4 aQue;                                       // planta, lugar, hora en que se arrancó, clase × 64 + paquete
  ${FORMA}
  vec3 fMundo, fNormal;
  vec3 giraY(vec3 p, float a) { float c = cos(a), s = sin(a); return vec3(p.x * c + p.z * s, p.y, -p.x * s + p.z * c); }
  void armaFruta() {
    int pl = int(aQue.x), lu = int(aQue.y), orden = int(aQue.w + 0.5), clase = orden / 64, paq = orden - clase * 64, cuadro = gl_VertexID >> 2, esq = gl_VertexID & 3;
    ivec2 en = ivec2((lu % ${FRUTAS}) * 2, lu / ${FRUTAS}); vec4 A = texelFetch(tLugar, en, 0), B = texelFetch(tLugar, en + ivec2(1, 0), 0);
    ivec2 pp = ivec2((pl % 512) * 2, pl / 512); vec4 P0 = texelFetch(tPlanta, pp, 0), P1 = texelFetch(tPlanta, pp + ivec2(1, 0), 0);
    int k = int(B.w); float luz = fract(B.w) * 2.0, sem = fract(B.x * 3.71 + P0.x * 0.37);
    // De flor a fruta: brota, abre, caen los pétalos, y donde estuvo la flor engorda la fruta, primero verde
    float u = clamp((uAhora - aQue.z - ${N(ESPERA)}) / ${N(CRECE)}, 0.0, 1.0), abre = smoothstep(0.0, 0.12, u) * (1.0 - smoothstep(0.24, 0.34, u)), g = u <= 0.10 ? 0.0 : u >= 1.0 ? 1.0 : mix(0.10, 1.0, pow((u - 0.10) / 0.90, 1.15)), largo = TALLO_L[k] * mix(0.42, 1.0, min(1.0, u * 1.6));
    int j = 0, i = 0; float ej = esq == 1 || esq == 2 ? 1.0 : 0.0, ei = esq >= 2 ? 1.0 : 0.0;      // esquina del cuadro: a lo ancho y a lo largo
    vec3 q = vec3(0.0), n = vec3(0.0, 1.0, 0.0); vP = vO = vec3(0.0); vS = vec2(0.0);
    if (clase < ${TALLO}) {
      ivec2 m = clase == 0 ? ivec2(${MALLAS[0]}) : clase == 1 ? ivec2(${MALLAS[1]}) : clase == 2 ? ivec2(${MALLAS[2]}) : clase == 3 ? ivec2(${MALLAS[3]}) : ivec2(${MALLAS[4]});
      int c = paq * 8 + cuadro; j = c % m.x; i = c / m.x; float th = (float(j) + ej) / float(m.x) * 6.28318, t = clase > 2 ? (float(i) + ei) / float(m.y) : junta((float(i) + ei) / float(m.y));
      if (i >= m.y) t = 1.0; vec3 p = piel(k, th, t, sem, n); vS = vec2(th / 6.28318, t); vP = vO = p - vec3(0.0, 0.5 * (ARRIBA[k] + ABAJO[k]), 0.0);
      q = p * g * B.z; q.y -= largo;
    } else if (clase == ${TALLO}) {
      j = cuadro & 3; i = cuadro >> 2; float th = (float(j) + ej) * 1.5708, s = i == 0 ? ei * 0.84 : 0.84 + 0.16 * ei, r = mix(GRUESO[k], CALIZ[k], step(0.9, s)) * (s < 0.1 ? 1.5 : 1.0);
      n = vec3(cos(th), 0.15, sin(th)); q = vec3(cos(th) * r + sin(s * 3.14159) * largo * 0.10, -s * largo - (s > 0.9 ? 0.0008 : 0.0), sin(th) * r); vS = vec2(float(j) / 4.0, s);
    } else if (clase == ${HOJA}) {                           // la hojita que sale junto al rabito: doblada por su nervio y arqueada
      j = cuadro & 1; i = cuadro >> 1; float s = (float(i) + ei) * 0.25, w = float(j) + ej - 1.0, forma = pow(sin(3.14159 * pow(s, 0.86)), 0.80) + (s < 0.01 ? 0.05 : 0.0), a = float(paq) * (1.1 + 1.7 * sem) + 0.6; vec2 H = HOJA_L[k] * (0.86 + 0.28 * fract(sem * 7.0 + float(paq) * 0.37)) * (1.0 - 0.34 * float(paq));
      float cae = (k == 5 ? 1.35 : 0.55) + 0.4 * fract(sem * 13.0), e = 0.45 - cae * s; vec3 d = vec3(cos(e), sin(e), 0.0), p = vec3(H.x * s * cos(0.45 - cae * s * 0.5), H.x * s * sin(0.45 - cae * s * 0.5) + abs(w) * forma * H.y * 0.16, w * forma * H.y * 0.5);
      n = normalize(cross(vec3(0.0, 0.0, 1.0), d) + vec3(0.0, 0.0, -w * 0.34)); q = giraY(p, a); n = giraY(n, a); vS = vec2(s, w); vP = p;
    } else {                                                 // flor: cinco pétalos y su centro
      float R = (k == 1 || k == 2 ? 0.0230 : k == 5 ? 0.0090 : k == 4 ? 0.0240 : 0.0200) * abre; vec3 p;
      if (cuadro < 5) { float a = float(cuadro) * 1.25664 + sem * 6.0, l = esq == 0 ? 0.12 : esq == 2 ? 1.0 : 0.62, w = esq == 1 ? 0.34 : esq == 3 ? -0.34 : 0.0; p = vec3(l * R, -0.35 * R * (1.0 - l * l) - 0.25 * R * abre, w * R); p = giraY(p, a); n = vec3(0.0, -1.0, 0.0) + vec3(cos(a), 0.0, -sin(a)) * 0.35; vS = vec2(l, 0.0); }
      else { float a = float(cuadro - 5) * 2.0944; p = vec3((ej - 0.5) * 0.24 * R, -0.35 * R - ei * 0.34 * R, 0.0); p = giraY(p, a); n = vec3(0.0, -1.0, 0.0); vS = vec2(0.0, 1.0); }
      q = p; q.y -= largo;
    }
    // Colgada de su rama: el ladeo es suyo, y se columpia un poquito más que la rama
    float col = B.y + 0.045 * sin(uT * 1.9 + sem * 40.0) * smoothstep(0.0, 0.05, -q.y); if (clase == ${HOJA}) col = 0.0;
    float cc = cos(col), sc = sin(col); q = vec3(q.x * cc - q.y * sc, q.x * sc + q.y * cc, q.z); n = vec3(n.x * cc - n.y * sc, n.x * sc + n.y * cc, n.z);
    q = giraY(q, B.x); n = giraY(n, B.x);
    vec3 p = A.xyz; float fase = P0.x * 0.11 + P0.z * 0.13, w1 = sin(uT * 1.1 + fase + p.y * 0.15), w2 = sin(uT * 2.7 + fase * 1.7 + p.x * 0.8 + p.z * 0.6), w3 = sin(uT * 6.1 + p.x * 3.7 + p.y * 2.9 + fase);      // el mismo viento del enjambre: la fruta va con su rama
    p += A.w * vec3(w1 * 0.15 + w2 * 0.045 + w3 * 0.010, w2 * 0.03 + w3 * 0.010, w1 * 0.085 - w2 * 0.04 + w3 * 0.008);
    float dist = distance(uOjo.xz, P0.xz); q *= (1.0 - smoothstep(uFunde.x, uFunde.y, dist)) * mix(1.0, 1.6, smoothstep(9.0, 32.0, dist));      // de lejos, un poco más grande: si no, se pierde entre las hojas
    fMundo = P0.xyz + giraY((p + q) * vec3(P1.x, P1.y, P1.x), P0.w); fNormal = giraY(n, P0.w);
    vF = vec4(float(k), float(clase < ${TALLO} ? 0 : clase - ${TALLO - 1}), smoothstep(0.45, 1.0, u), luz);
  }`;

const VERTICE_MANO = `
  uniform float uTipo, uModo, uLleva, uSem;                  // uLleva: porciones que ya se comió (con decimales, va bajando)
  uniform vec4 uMord[4];                                     // las mordidas: centro y radio, en metros de la fruta
  varying float vCorte;                                      // 1 = cara partida
  ${FORMA}
  vec3 fMundo, fNormal;
  float hueco(vec2 p) { return smoothstep(0.0, 1.0, uLleva * 2.5 - 0.75 + p.y * 0.55 - abs(p.x) * 0.35); }
  void armaFruta() {
    int k = int(uTipo + 0.5), modo = int(uModo + 0.5); float u = position.x, v = position.y, cy = 0.5 * (ARRIBA[k] + ABAJO[k]), R = RADIO[k]; vec3 n, q, o; vCorte = 0.0; vS = vec2(u, v);
    if (position.z > 0.5) { float s = v < 0.4 ? v * 2.1 : 0.84 + (v - 0.4) * 0.2667, th = u * 6.28318, r = modo > 1 ? 0.0 : mix(GRUESO[k], CALIZ[k], smoothstep(0.86, 0.96, s)) * (s < 0.1 ? 1.3 : 1.0), l = min(0.022, TALLO_L[k] * 0.7); n = vec3(cos(th), 0.15, sin(th)); fMundo = vec3(cos(th) * r + (1.0 - s) * l * 0.28, ARRIBA[k] * 0.0 - cy + (1.0 - s) * l, sin(th) * r); fNormal = n; vP = vO = fMundo; vS = vec2(u, s); vF = vec4(uTipo, 1.0, 1.0, 1.0); return; }
    if (modo < 2) {
      float t = junta(v), th = u * 6.28318; q = piel(k, th, t, uSem, n); q.y -= cy; o = q;
      if (modo == 1) {                                         // cada mordida empuja la piel hacia adentro hasta donde llegó la boca, sin pasar del corazón
        float centro = R * (0.20 + 0.50 * pow(abs(t * 2.0 - 1.0), 2.2));
        for (int m = 0; m < 4; m++) { vec4 b = uMord[m]; if (b.w <= 0.0) continue; vec3 l = q - b.xyz; if (dot(l, l) >= b.w * b.w) continue; vec3 d = normalize(vec3(b.x, 0.0, b.z)); float x = dot(l, d), h2 = dot(l, l) - x * x, sale = -sqrt(b.w * b.w - h2), eje = dot(q - d * dot(q, d), q - d * dot(q, d)) - q.y * q.y, ya = dot(q, d), va = ya + min(0.0, sale - x), tope = sqrt(max(0.0, centro * centro - eje));
          va = min(ya, max(va, tope)); q += d * (va - ya); n = va > tope + 1e-5 ? normalize(b.xyz - q) : normalize(vec3(q.x, 0.0, q.z) + d * 1e-4); } }
      vS = vec2(u, t);
    } else if (modo == 2) {                                  // mandarina pelada: gajos; los que ya se comió no están
      float queda = 1.0 - floor(min(1.0, uLleva) * 10.0 + 0.5) / 10.0, t = junta(v), arco = 6.28318 * queda, s = clamp((u - 0.14) / 0.72, 0.0, 1.0), th = s * arco - arco * 0.5 + 1.5708, dentro = u < 0.14 ? u / 0.14 : u > 0.86 ? (1.0 - u) / 0.14 : 1.0;
      vec3 p = piel(k, th, t, 0.3, n); float gajo = pow(abs(cos(th * 5.0)), 10.0); p.xz *= 0.90 * (1.0 - 0.085 * gajo); p.y = (p.y - cy) * 0.93; float centro = 0.0022 / max(1e-4, length(p.xz));
      if (queda < 0.98) { if (dentro < 1.0) { p.xz *= max(centro, dentro); float a = u < 0.5 ? -1.0 : 1.0; n = vec3(-sin(th) * a, 0.0, cos(th) * a); vCorte = 0.5; } }
      n = normalize(n - 0.5 * vec3(-sin(th), 0.0, cos(th)) * sign(cos(th * 5.0) * -sin(th * 5.0)) * gajo * (vCorte > 0.0 ? 0.0 : 1.0)); q = o = queda < 0.02 ? vec3(0.0) : p; vS = vec2(th / 6.28318, t);
    } else if (modo == 3) {                                  // partida por la cintura: la cara mira hacia +Y
      float th = u * 6.28318; if (v < 0.5) { float f = v * 2.0; q = piel(k, th, 0.5, uSem, n) * vec3(f, 1.0, f); q.y = 0.0; n = vec3(0.0, 1.0, 0.0); vCorte = 1.0; vec2 a = q.xz / R; float h = hueco(a) * sqrt(max(0.0, 1.0 - pow(f / 0.86, 2.0))) * (k == 0 ? 0.35 : 0.85); q.y -= h * R * 0.9; vS = vec2(f, h); }
      else { float t = 0.5 + (v - 0.5) * 1.0; vec3 e = piel(k, th, 0.5, uSem, n); q = piel(k, th, t, uSem, n); q.y -= e.y; vS = vec2(u, t); } o = q;
    } else {                                                 // aguacate a lo largo: la cara mira hacia +Z y el hueso se queda en esta mitad
      float t = junta(v); if (u < 0.5) { float f = 1.0 - u * 4.0; vec4 a = perfil(k, t); q = vec3(f * a.x, a.y - cy, 0.0); n = vec3(0.0, 0.0, 1.0); vCorte = 1.0;
          float fondo = sqrt(max(0.0, a.x * a.x * 0.80 - q.x * q.x)) * 0.86, h = hueco(vec2(q.x, q.y + 0.006) / R); vec2 c = q.xy - vec2(0.0, -0.0165); float rh = 0.0158, dz = rh * rh - dot(c, c); q.z = -fondo * h; if (dz > 0.0) { float z = sqrt(dz) * 0.62; if (z > q.z) { q.z = z; n = normalize(vec3(c, sqrt(dz))); vCorte = 2.0; } } vS = vec2(abs(f), h); }
      else { float th = 3.14159 + (u - 0.5) * 6.28318; q = piel(k, th, t, uSem, n); q.y -= cy; q.z = min(0.0, q.z); vS = vec2(u, t); } o = q;
    }
    vP = q; vO = o; fMundo = q; fNormal = n; vF = vec4(uTipo, 0.0, 1.0, 1.0);
  }`;

const PIEL_GLSL = mano => `
  varying vec3 vP; varying vec4 vF; varying vec3 vO; varying vec2 vS; uniform vec3 uSolC; uniform float uFino;
  ${mano ? 'varying float vCorte; uniform vec4 uMord[4]; uniform float uModo;' : ''}
  const float R_DE[6] = float[6](${lista(t => t.radio.toFixed(5))});
  float az(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
  float rui(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(az(i), az(i + vec3(1, 0, 0)), f.x), mix(az(i + vec3(0, 1, 0)), az(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(az(i + vec3(0, 0, 1)), az(i + vec3(1, 0, 1)), f.x), mix(az(i + vec3(0, 1, 1)), az(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
  /** Granitos repartidos parejo en el volumen: distancia al más cercano (0 en su centro) y su número. */
  vec2 grano(vec3 p) { vec3 i = floor(p - 0.5); float d = 9.0, h = 0.0; for (int a = 0; a < 8; a++) { vec3 c = i + vec3(a & 1, (a >> 1) & 1, a >> 2); float z = az(c); vec3 o = c + 0.5 + (vec3(z, fract(z * 17.3), fract(z * 53.7)) - 0.5) * 0.72 - p; float e = dot(o, o); if (e < d) { d = e; h = fract(z * 91.7); } } return vec2(sqrt(d), h); }
  float alto_, aspera_, pelo_;                               // relieve, aspereza y lo que brilla
  float nitido(float porMetro) { vec3 w = fwidth(vO) * porMetro; return 1.0 - smoothstep(0.22, 0.75, max(w.x, max(w.y, w.z))); }
  vec3 pintaPiel(int k, float maduro, float sem) {
    vec3 p = vO, c; float R = R_DE[k], t = vS.y, m = rui(p * 34.0 + sem * 9.0), f = rui(p * 110.0 + sem * 5.0), polo = smoothstep(0.15, 0.02, t + (m - 0.5) * 0.06); alto_ = 0.0; aspera_ = 0.42;
    if (k == 0) {                                            // limón: amarillo de cáscara gruesa, verdoso hacia el rabito y la punta
      c = mix(vec3(0.60, 0.415, 0.004), vec3(0.70, 0.530, 0.014), m); c = mix(c, vec3(0.29, 0.31, 0.008), clamp(smoothstep(0.24, 0.0, t) * 0.75 + smoothstep(0.86, 1.0, t) * 0.55, 0.0, 1.0) * (0.45 + 0.8 * m)); aspera_ = 0.40;
      float n = nitido(560.0) * uFino; if (n > 0.01) { vec2 g = grano(p * 560.0); float h = smoothstep(0.42, 0.08, g.x) * step(0.22, g.y); alto_ = -h * 0.00050 * n; c *= 1.0 - 0.20 * h * n; } alto_ += (rui(p * 170.0) - 0.5) * 0.00055;
    } else if (k == 1) {                                     // manzana verde: un cachete más amarillo, puntitos claros, cera
      c = mix(vec3(0.185, 0.330, 0.010), vec3(0.310, 0.420, 0.018), smoothstep(0.25, 0.8, m)); c = mix(c, vec3(0.30, 0.25, 0.020), smoothstep(0.55, 1.0, sin(atan(p.z, p.x) + sem * 6.0)) * 0.45 * (1.0 - t)); aspera_ = 0.30;
      float n = nitido(210.0); vec2 g = grano(p * 210.0); c = mix(c, vec3(0.42, 0.47, 0.17), smoothstep(0.150, 0.075, g.x) * 0.75 * n); c = mix(c, vec3(0.13, 0.115, 0.020), polo * (0.5 + f * 0.5)); c *= 1.0 - 0.6 * smoothstep(0.955, 1.0, t);
    } else if (k == 2) {                                     // manzana roja: vetas de arriba a abajo sobre fondo amarillo, más roja donde le da el sol
      float th = atan(p.z, p.x), corre = th + 0.10 * (rui(p * 70.0 + 3.0) - 0.5), veta = 0.40 * m + 0.60 * (rui(vec3(corre * 9.0, t * 3.4, sem * 20.0)) * 0.40 + rui(vec3(corre * 27.0, t * 7.0, sem * 31.0)) * 0.35 + rui(vec3(corre * 61.0, t * 9.0, sem * 47.0)) * 0.25) + (f - 0.5) * 0.12, sol = 0.5 + 0.5 * sin(th + sem * 6.0), rojo = clamp(0.66 + 0.5 * sol - 0.80 * polo - 0.40 * smoothstep(0.84, 1.0, t) + (veta - 0.5) * 1.5, 0.0, 1.0);
      c = mix(vec3(0.42, 0.235, 0.020), vec3(0.250, 0.0070, 0.0050), smoothstep(0.25, 0.75, rojo)); c = mix(c, vec3(0.095, 0.0025, 0.0040), smoothstep(0.50, 0.80, veta) * 0.60 * rojo); aspera_ = 0.29;
      float n = nitido(200.0); vec2 g = grano(p * 200.0); c = mix(c, vec3(0.50, 0.23, 0.09), smoothstep(0.135, 0.06, g.x) * 0.62 * n); c = mix(c, vec3(0.17, 0.115, 0.022), polo * (0.35 + f * 0.6)); c *= 1.0 - 0.6 * smoothstep(0.955, 1.0, t);
    } else if (k == 3) {                                     // mandarina: naranja encendido, poros grandes, la piel floja junto al rabito
      c = mix(vec3(0.51, 0.098, 0.001), vec3(0.62, 0.160, 0.002), m); c = mix(c, vec3(0.34, 0.185, 0.004), smoothstep(0.16, 0.0, t) * (0.25 + 0.7 * f)); aspera_ = 0.38;
      float n = nitido(470.0) * uFino; if (n > 0.01) { vec2 g = grano(p * 470.0); float h = smoothstep(0.44, 0.08, g.x); alto_ = -h * 0.00055 * n; c *= 1.0 - 0.24 * h * n; } alto_ += (rui(p * 120.0) - 0.5) * 0.0009;
    } else if (k == 4) {                                     // toronja: amarilla con rubor rosado en un lado
      c = mix(vec3(0.47, 0.215, 0.006), vec3(0.56, 0.300, 0.014), m); c = mix(c, vec3(0.47, 0.080, 0.012), smoothstep(0.25, 0.95, 0.5 + 0.5 * sin(atan(p.z, p.x) + sem * 6.3) + (m - 0.5) * 0.8) * 0.72); c = mix(c, vec3(0.31, 0.28, 0.018), polo * 0.6); aspera_ = 0.40;
      float n = nitido(430.0) * uFino; if (n > 0.01) { vec2 g = grano(p * 430.0); float h = smoothstep(0.40, 0.08, g.x) * step(0.15, g.y); alto_ = -h * 0.00055 * n; c *= 1.0 - 0.20 * h * n; } alto_ += (rui(p * 95.0) - 0.5) * 0.0008;
    } else {                                                 // aguacate: piel de cocodrilo, del verde oscuro al morado casi negro
      float g0 = smoothstep(0.35, 0.75, rui(p * 26.0 + sem * 11.0) * 0.7 + sem * 0.35); c = mix(vec3(0.050, 0.094, 0.014), vec3(0.030, 0.026, 0.016), g0); aspera_ = 0.50;
      float n = nitido(300.0); vec2 g = grano(p * vec3(300.0, 260.0, 300.0)); float h = smoothstep(0.62, 0.10, g.x); alto_ = h * 0.00075 * max(0.25, n); c = mix(c * 0.72, c * 1.9 + vec3(0.012, 0.018, 0.004), h * n + (1.0 - n) * 0.35); c = mix(c, vec3(0.11, 0.14, 0.03), polo * 0.6);
    }
    vec3 tierna = k == 5 ? vec3(0.055, 0.110, 0.010) : k == 1 || k == 2 ? vec3(0.145, 0.225, 0.014) : vec3(0.060, 0.125, 0.008); float ya = smoothstep(0.0, 0.35, maduro * 1.35 - 0.35 * m); return maduro >= 1.0 ? c : mix(tierna * (0.85 + 0.3 * m), c, ya);
  }
  ${mano ? `
  /** Adentro: la carne de la manzana, los gajos, la pulpa del aguacate. */
  vec3 pintaCarne(int k, int modo) {
    vec3 p = vP, c; float R = R_DE[k]; alto_ = 0.0;
    if (modo == 1) { float r = length(p.xz) / R, s = rui(p * 420.0); c = mix(vec3(0.52, 0.38, 0.13), vec3(0.68, 0.565, 0.265), smoothstep(0.18, 0.42, r)) * (0.93 + 0.12 * s); alto_ = s * 0.0005 + rui(p * 160.0) * 0.0008; aspera_ = 0.36; return c; }
    if (modo == 2) { float th = atan(p.z, p.x), v = rui(vec3(th * 7.0, p.y * 260.0, p.x * 90.0)), hilo = smoothstep(0.80, 0.93, rui(vec3(th * 22.0, p.y * 90.0, 3.0))) + smoothstep(0.90, 0.995, abs(cos(th * 5.0))) * 0.7; vec2 g = grano(p * vec3(330.0, 150.0, 330.0));
      c = mix(vec3(0.52, 0.090, 0.001), vec3(0.66, 0.170, 0.004), v); c *= 0.86 + 0.3 * smoothstep(0.5, 0.1, g.x); c = mix(c, vec3(0.72, 0.50, 0.26), clamp(hilo, 0.0, 1.0) * (vCorte > 0.2 ? 0.25 : 0.72)); alto_ = -g.x * 0.0005 + hilo * 0.0003; aspera_ = 0.26; return c; }
    if (modo == 3) {                                         // la rueda: cáscara, lo blanco, los gajos con sus gotitas
      float r = length(p.xz) / R, th = atan(p.z, p.x), nG = k == 0 ? 9.0 : 12.0, a = th / 6.28318 * nG + 0.12 * sin(th * 2.0), b = abs(fract(a) - 0.5) * 2.0, anillo = k == 0 ? 0.865 : 0.845, esquina = 1.0 - 0.10 * pow(b, 5.0);
      float gota1 = grano(vec3(a * 5.5, r * 7.5, floor(a) * 3.0) * vec3(1.0, 1.0, 1.0)).x, pared = smoothstep(0.024, 0.008, (1.0 - b) * r * 3.14159 / nG), centro = smoothstep(0.085, 0.045, r);
      vec3 pulpa = k == 0 ? mix(vec3(0.48, 0.345, 0.020), vec3(0.62, 0.500, 0.085), rui(vec3(a * 14.0, r * 4.0, 1.0))) : mix(vec3(0.50, 0.032, 0.018), vec3(0.66, 0.110, 0.060), rui(vec3(a * 14.0, r * 4.0, 1.0)) * 0.7 + 0.3 * r); vec3 blanco = vec3(0.72, 0.60, 0.36);
      pulpa *= 0.80 + 0.35 * smoothstep(0.55, 0.12, gota1); float esPulpa = (1.0 - pared) * (1.0 - centro) * (1.0 - smoothstep(anillo * esquina - 0.012, anillo * esquina + 0.006, r)); c = mix(blanco, pulpa, esPulpa); c = mix(c, pintaPiel(k, 1.0, 0.3), smoothstep(0.955, 0.975, r));
      c = mix(c, blanco * 0.92 + pulpa * 0.10, smoothstep(0.10, 0.45, vS.y) * 0.80); alto_ = -gota1 * 0.0009 * esPulpa * (1.0 - vS.y); aspera_ = mix(0.60, 0.16, esPulpa * (1.0 - vS.y)); return c; }
    vec2 h_ = p.xy - vec2(0.0, -0.0165); float hr = length(h_ * vec2(1.0, 0.93)); if (hr < 0.0150 + 0.0006 * sin(atan(h_.y, h_.x) * 3.0)) { float s = rui(p * 240.0) * 0.6 + rui(vec3(p.x * 520.0, p.y * 90.0, 2.0)) * 0.4; c = mix(vec3(0.070, 0.024, 0.008), vec3(0.165, 0.068, 0.022), s) * mix(1.0, 0.45, smoothstep(0.0125, 0.0150, hr)); alto_ = s * 0.0004; aspera_ = 0.34; return c; }      // el hueso
    float orilla = smoothstep(0.42, 0.97, vS.x); c = mix(vec3(0.56, 0.450, 0.085), vec3(0.255, 0.340, 0.030), orilla) * (0.90 + 0.14 * rui(p * 300.0)) * mix(0.72, 1.0, smoothstep(0.0150, 0.0185, hr)); c = mix(c, vec3(0.030, 0.048, 0.010), smoothstep(0.935, 0.985, vS.x)); alto_ = rui(p * 260.0) * 0.0002 + vS.y * rui(p * 420.0) * 0.0007; aspera_ = 0.30; return c;
  }` : ''}`;

function material(mano, U) {
  const m = new THREE.MeshStandardMaterial({ roughness: 0.42, metalness: 0, side: THREE.DoubleSide, envMapIntensity: 0.62 });
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\n${mano ? VERTICE_MANO : VERTICE_ARBOL}`)
      .replace('#include <beginnormal_vertex>', 'armaFruta(); vec3 objectNormal = fNormal;').replace('#include <begin_vertex>', 'vec3 transformed = fMundo;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\n${PIEL_GLSL(mano)}`)
      .replace('#include <color_fragment>', `
        int tipoF = int(vF.x + 0.5), claseF = int(vF.y + 0.5); float semF = fract(vF.w * 37.0); pelo_ = 1.0;
        ${mano ? `bool carne = false; float filo = 0.0; int modoF = int(uModo + 0.5);
        if (modoF == 1) { for (int b = 0; b < 4; b++) if (uMord[b].w > 0.0) { float d = uMord[b].w - length(vO - uMord[b].xyz) + (rui(vO * 330.0) - 0.5) * 0.0022; if (d > 0.0) { carne = true; filo = max(filo, d); } } } else carne = modoF == 2 || vCorte > 0.5;
        if (claseF == 1) { carne = false; diffuseColor.rgb = tipoF == 1 || tipoF == 2 ? vec3(0.16, 0.105, 0.045) : mix(vec3(0.150, 0.190, 0.060), vec3(0.20, 0.27, 0.075), smoothstep(0.88, 0.96, vS.y)); aspera_ = 0.75; alto_ = 0.0; } else diffuseColor.rgb = carne ? pintaCarne(tipoF, modoF) : pintaPiel(tipoF, 1.0, 0.3);` : `
        if (claseF == 0) { diffuseColor.rgb = pintaPiel(tipoF, vF.z, semF) * mix(0.62, 1.0, vF.w); pelo_ = vF.w; }
        else if (claseF == 1) { diffuseColor.rgb = mix(tipoF == 1 || tipoF == 2 ? vec3(0.16, 0.105, 0.045) : vec3(0.150, 0.190, 0.060), vec3(0.20, 0.27, 0.075), smoothstep(0.88, 0.96, vS.y) * step(0.5, abs(float(tipoF) - 1.5) - 0.5)); aspera_ = 0.75; }
        else if (claseF == 2) { vec3 h = tipoF == 5 ? vec3(0.024, 0.056, 0.010) : tipoF == 1 || tipoF == 2 ? vec3(0.055, 0.098, 0.020) : vec3(0.030, 0.076, 0.008); float nervio = smoothstep(0.10, 0.02, abs(vS.y)) + 0.35 * smoothstep(0.80, 0.98, abs(sin((vS.x * 9.0 - abs(vS.y) * 1.6) * 3.14159))); diffuseColor.rgb = mix(h * (0.8 + 0.4 * semF), vec3(0.15, 0.20, 0.045), min(1.0, nervio) * 0.55); if (!gl_FrontFacing) diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.19, 0.24, 0.11), 0.5); aspera_ = tipoF == 1 || tipoF == 2 ? 0.62 : 0.40; }
        else { diffuseColor.rgb = vS.y > 0.5 ? vec3(0.80, 0.60, 0.12) : tipoF == 5 ? vec3(0.62, 0.68, 0.28) : tipoF == 1 || tipoF == 2 ? mix(vec3(0.90, 0.86, 0.84), vec3(0.86, 0.46, 0.52), smoothstep(0.55, 1.0, vS.x) * 0.7) : vec3(0.88, 0.87, 0.80); aspera_ = 0.55; }`}
        { float sinSol = 1.0 - smoothstep(0.7, 1.6, max(uSolC.r, max(uSolC.g, uSolC.b))); vec3 c = diffuseColor.rgb, o = mix(c, vec3(dot(c, vec3(0.06, 0.62, 0.32))), ${mano ? '0.25' : '0.55'}); o.r -= ${mano ? '0.15' : '0.55'} * max(0.0, o.r - max(o.g, o.b)); diffuseColor.rgb = mix(c, o, sinSol); }      // de noche el ojo casi no ve color`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = aspera_;')
      .replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>
        ${mano ? 'if ((modoF == 3 || modoF == 4) && carne && vCorte < 1.5 && vS.y > 0.02) { vec3 geo = normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition))); normal = normalize(mix(normal, geo * sign(dot(geo, normalize(vViewPosition)) + 1e-6), 0.6)); }' : ''}
        if (alto_ != 0.0) { vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition), r1 = cross(sy, normal), r2 = cross(normal, sx); float det = dot(sx, r1); vec3 gr = sign(det) * (dFdx(alto_) * r1 + dFdy(alto_) * r2); normal = normalize(abs(det) * normal - gr); }`)
      .replace('#include <lights_fragment_begin>', '#include <lights_fragment_begin>\n')
      .replace('#include <aomap_fragment>', `
        { float hueco_ = ${mano ? '1.0' : 'mix(0.50, 1.0, vF.w)'}; reflectedLight.indirectDiffuse *= hueco_; reflectedLight.indirectSpecular *= hueco_ * ${mano ? '1.0' : '0.75'}; }`);
  };
  m.customProgramCacheKey = () => mano ? 'fruta-mano' : 'fruta'; return m;
}
export const materialFruta = U => material(false, U), materialMano = U => material(true, U);
export { LUGAR };
