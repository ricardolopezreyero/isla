// RLR · Isla La Encantada — Ricardo López Reyero
// Los sombreadores de las nubes. Qué se ve y cuánto hay se decide en nubes.js (tabla NUBES); aquí sólo está la cuenta:
//   RUIDO     hace una vez el ruido 3D (bolas de coliflor) que esculpe las nubes · TIEMPO  el mapa del tiempo: qué cúmulo hay en cada lugar
//   BOVEDA    recorre cada rayo del cielo por dentro de las nubes y guarda su luz en la bóveda, pedazo por pedazo
//   SOMBRA    cuánto sol dejan pasar las nubes hacia el suelo · CIELO  pinta la bóveda en la pantalla · CIMA  las nubes que abrazan el volcán

/** La bóveda es un cuadrado con el cenit en el centro y el horizonte en la orilla: ahí, donde se ven las nubes, es donde hay más puntos.
 *  uCB = (hasta dónde llega: tangente del medio ángulo, 1 si el centro es el cenit o −1 si es el suelo). */
export const PLEGADO = /* glsl */`
  vec3 rumboDe(vec2 uv, vec2 cb){ vec2 q = uv * 2.0 - 1.0, p = vec2(q.x + q.y, q.y - q.x) * 0.5; float r = abs(p.x) + abs(p.y), t = r * cb.x, k = 1.0 / (1.0 + t * t);
    p = r > 1e-6 ? p / length(p) : vec2(1.0, 0.0); return vec3(p.x * 2.0 * t * k, (1.0 - t * t) * k * cb.y, p.y * 2.0 * t * k); }
  vec2 lugarDe(vec3 d, vec2 cb){ float t = length(d.xz) / max(1.0 + d.y * cb.y, 1e-4); vec2 p = d.xz / max(abs(d.x) + abs(d.z), 1e-6) * min(t / cb.x, 1.0); return vec2(p.x - p.y, p.x + p.y) * 0.5 + 0.5; }`;

const AZAR = /* glsl */`
  uvec3 revuelve(uvec3 v){ v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; return v; }
  vec3 azar3(ivec3 c){ return vec3(revuelve(uvec3(c + 32768)) >> 8u) / 16777216.0; }`;

// ── Ruido 3D que se repite sin costura. Rojo: Perlin con bolas (la forma) · verde: bolas finas (el detalle de coliflor) · azul: Perlin suelto
export const RUIDO = /* glsl */`uniform float uCapa; ${AZAR}
  float perlin(vec3 p, int f){ vec3 i = floor(p), q = p - i, u = q * q * q * (q * (q * 6.0 - 15.0) + 10.0); float s = 0.0;
    for (int k = 0; k < 8; k++) { ivec3 o = ivec3(k & 1, (k >> 1) & 1, k >> 2), c = (ivec3(i) + o + f) % f; vec3 g = azar3(c + f * 57) * 2.0 - 1.0, w = mix(1.0 - u, u, vec3(o)); s += dot(g, q - vec3(o)) * w.x * w.y * w.z; }
    return s; }
  float bolas(vec3 p, int f){ ivec3 i = ivec3(floor(p)); vec3 q = fract(p); float m = 1.0;
    for (int z = -1; z < 2; z++) for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { ivec3 o = ivec3(x, y, z); vec3 d = vec3(o) + azar3((i + o + f) % f + f * 131) - q; m = min(m, dot(d, d)); }
    return 1.0 - sqrt(m); }
  void main(){ vec3 p = vec3(v, uCapa); float a = 0.0, e = 0.6; int f = 4;
    for (int k = 0; k < 4; k++) { a += perlin(p * float(f), f) * e; e *= 0.5; f *= 2; }
    float grande = bolas(p * 4.0, 4) * 0.50 + bolas(p * 8.0, 8) * 0.31 + bolas(p * 16.0, 16) * 0.19, fino = bolas(p * 6.0, 6) * 0.55 + bolas(p * 12.0, 12) * 0.30 + bolas(p * 24.0, 24) * 0.15;
    sal = vec4(clamp(mix(0.5 + a, grande, 0.72), 0.0, 1.0), clamp(fino, 0.0, 1.0), clamp(0.5 + a * 0.9, 0.0, 1.0), 1.0); }`;

// ── El mapa del tiempo: cada cúmulo es una celda con su lugar, su tamaño y su vida (nace, crece y se deshace). Rojo: qué tan adentro
// del cúmulo se está (0.5 = la orilla) · verde: qué tan alto llega. Más fino cerca de la isla que en el horizonte.
export const TIEMPO = /* glsl */`uniform vec4 uCob, uCel; uniform vec3 uTorre; uniform vec2 uVa; uniform float uReloj; ${AZAR}
  float vr(vec2 p, int s){ vec2 i = floor(p), f = p - i; f = f * f * (3.0 - 2.0 * f); ivec2 c = ivec2(i);
    return mix(mix(azar3(ivec3(c, s)).x, azar3(ivec3(c + ivec2(1, 0), s)).x, f.x), mix(azar3(ivec3(c + ivec2(0, 1), s)).x, azar3(ivec3(c + 1, s)).x, f.x), f.y); }
  void suma(vec2 P, float lado, float vida, int serie, float cob, bool torre, inout float sw, inout float sh, inout float mx){
    vec2 q = (P - uVa) / lado; ivec2 i = ivec2(floor(q));
    for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) {
      ivec2 c = i + ivec2(x, y); vec3 h = azar3(ivec3(c, serie)); float fase = uReloj / (vida * (0.7 + 0.6 * h.x)) + h.y * 7.0; vec3 g = azar3(ivec3(c, serie + 7 + int(floor(fase)) * 13)), g2 = azar3(ivec3(c, serie + 11 + int(floor(fase)) * 13));
      vec2 centro = (vec2(c) + 0.12 + 0.76 * g.xy) * lado + uVa; float lejos = length(centro), brio = sin(3.14159265 * fract(fase));
      float hay = cob + (vr(centro / 9000.0 + 40.0, serie) - 0.5) * (torre ? 0.5 : 1.25) - g.z * 0.8;
      if (torre) hay *= smoothstep(uTorre.x, uTorre.x * 1.5, lejos); else hay -= uCob.w * smoothstep(5200.0, 1800.0, lejos);
      brio = pow(brio, 0.5) * smoothstep(0.0, 0.30, hay); if (brio < 0.08) continue; float flaca = torre ? 0.0 : (1.0 - smoothstep(0.10, 0.70, brio)) * 0.75; if (!torre) brio = max(brio, 0.72);      // al nacer y al irse es un jirón, no una bolita
      float r = lado * (torre ? 0.20 + 0.14 * g2.x : 0.22 + 0.48 * g2.x * g2.x * g2.x) * brio, alto = torre ? mix(uTorre.y, uTorre.z, g2.y) * brio : clamp(r * (0.34 + 0.66 * g2.y), uCel.y, uCel.z);
      float a = g2.z * 3.14159265; vec2 d = mat2(cos(a), -sin(a), sin(a), cos(a)) * (P - centro) / (r * (torre ? vec2(1.22, 0.86) : vec2(1.42, 0.80)));
      float p = 1.0 - dot(d, d) - flaca; if (p < -1.6) continue;
      if (torre) p = max(p, -1.6);
      float w = exp(p * 7.0); sw += w; sh += w * alto; mx = max(mx, p);
    } }
  void main(){ vec2 q = v * 2.0 - 1.0, P = q * length(q) * uCel.w; float sw = 1e-5, sh = 1e-5 * uCel.y, mx = -1.0;
    vec2 M = P - uVa; P += (vec2(vr(M / 620.0, 3), vr(M / 620.0, 4)) - 0.5) * 520.0 + (vec2(vr(M / 1900.0, 5), vr(M / 1900.0, 6)) - 0.5) * 1100.0 + (vec2(vr(M / 270.0, 8), vr(M / 270.0, 9)) - 0.5) * 300.0;
    suma(P, uCel.x, 900.0, 101, uCob.x, false, sw, sh, mx); suma(P + 731.0, uCel.x * 0.52, 520.0, 401, uCob.x * uCob.z, false, sw, sh, mx); suma(P, 11500.0, 2600.0, 701, uCob.y, true, sw, sh, mx);
    sal = vec4(mx * 0.5 + 0.5, sh / sw / 6000.0, 0.0, 1.0); }`;

// ── La nube en un punto: el cúmulo del mapa, abultado por el ruido. Base plana y tapa redonda.
const FORMA = /* glsl */`
  uniform sampler3D tRuido; uniform sampler2D tTiempo; uniform vec4 uCel, uEsc; uniform vec2 uVaF; uniform float uBase, uSube, uDens;
  // nivel: 0 a 9 km; de cerca es negativo y deja pasar el detalle más chico
  vec4 tiempoEn(vec2 p){ vec2 q = p / uCel.w; return textureLod(tTiempo, q / sqrt(max(length(q), 1e-5)) * 0.5 + 0.5, 0.0); }
  // devuelve qué tan adentro de la nube está el punto (>0 adentro). gruesa: lo mismo antes de rizarle la orilla
  float nubeEn(vec3 p, float alt, float nivel, int fina, out float hf, out float gruesa, out float rizo){ rizo = 0.6;
    vec4 m = tiempoEn(p.xz); float per = m.r * 2.0 - 1.0; hf = (alt - uBase) / (m.g * 6000.0);
    if (per < -0.70 || hf < 0.0 || hf > 1.7) return gruesa = min(per, -0.05);
    vec3 q = vec3(p.x - uVaF.x, alt - uSube, p.z - uVaF.y); float libre = smoothstep(0.0, 0.30, hf), n = textureLod(tRuido, q / uEsc.x, nivel).r, torre = smoothstep(0.26, 0.46, m.g);
    if (torre > 0.0) n = mix(n, textureLod(tRuido, q / (uEsc.x * 5.0), max(nivel - 1.6, 0.0)).r * 0.72 + n * 0.28, torre);          // las torres tienen bultos de su tamaño
    float bulto = (n - uEsc.z) * 3.5 * mix(0.30, 1.0, libre); if (bulto > 0.0) bulto *= smoothstep(-0.50, 0.12, per) * (1.0 - 0.60 * smoothstep(0.50, 1.10, hf));          // los bultos salen de la nube: no flotan sueltos arriba ni a un lado
    float s = per * 0.85 + 0.16 - pow(hf, 1.35) * 0.95 + bulto, panza = smoothstep(0.0, 0.07 + 0.03 * max(nivel, 0.0), hf); gruesa = max(s * panza, -0.60);
    if (fina > 0 && s > -0.05 && s < 1.1) { vec3 w = q / uEsc.y + n * 0.15; float b = textureLod(tRuido, w, nivel + 1.6).g; float muy = 0.42 * (1.0 - smoothstep(-0.4, 0.7, nivel)); if (muy > 0.01) b = mix(b, textureLod(tRuido, w * 3.3 + 0.37, nivel + 3.3).g, muy);
      rizo = b; s -= max(0.80 - mix(1.0 - b, b, smoothstep(0.05, 0.32, hf)), 0.0) * uEsc.w * (1.0 - 0.55 * smoothstep(0.35, 1.2, s)); }          // arriba, coliflor; en la panza, hilachas
    return s * panza; }`;

// ── La bóveda. Guarda, ya multiplicado por la opacidad: luz de sol · luz de cielo · opacidad · qué tanto NO se la come la bruma
export const BOVEDA = lados => /* glsl */`${PLEGADO}${FORMA}
  uniform vec2 uCB; uniform vec3 uOjo, uLuz; uniform float uTecho, uCiclo, uCirros, uVaC, uMemoria; uniform vec3 uCorreM; uniform vec2 uCajaM; uniform sampler2D tAntes; const float CURVA = 1.0 / (2.0 * 6371000.0), LEJOS = 62000.0;
  float cruza(float b, float a, float c, float signo){ float e = b * b + 4.0 * a * c; return e < 0.0 ? -1.0 : 2.0 * c / (b + signo * sqrt(e)); }
  float haciaElSol(vec3 p, float alt, float nivel){ float t = 0.0, antes = 0.0, l = 45.0, hf, g, b;
    for (int k = 0; k < ${lados.luz}; k++) { float s = antes + l * 0.5; float n = nubeEn(p + uLuz * s, alt + uLuz.y * s, nivel, 0, hf, g, b); t += clamp(n * 2.6, 0.0, 1.0) * l; antes += l; l *= ${lados.luz > 4 ? '1.95' : '2.6'}; }
    return t * uDens; }
  void main(){
    vec3 d = rumboDe(v, uCB); float a = CURVA * (1.0 - d.y * d.y), y = uOjo.y, s0, s1;
    if (y < uBase) { s0 = cruza(d.y, a, uBase - y, 1.0); s1 = cruza(d.y, a, uTecho - y, 1.0); }
    else { float piso = d.y < 0.0 ? cruza(d.y, a, uBase - y, -1.0) : -1.0;
      if (y > uTecho) { s0 = d.y < 0.0 ? cruza(d.y, a, uTecho - y, -1.0) : -1.0; s1 = piso > 0.0 ? piso : LEJOS; } else { s0 = 60.0; s1 = piso > 0.0 ? piso : cruza(d.y, a, uTecho - y, 1.0); } }
    float sol = 0.0, cie = 0.0, pasa = 1.0, claro = 0.0, giro = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))) + uCiclo * 0.61803399);
    if (s0 >= 0.0 && s0 < LEJOS && s1 > s0) {
      s1 = min(s1, LEJOS); float fino = 0.0, s = s0 + giro * max(${lados.fino[0].toFixed(1)}, s0 * ${lados.fino[1].toFixed(5)}); float dio = 0.0, denA = 0.0; bool adentro = false; int vacios = 0;
      for (int k = 0; k < ${lados.pasos}; k++) {
        if (s > s1 || pasa < 0.015) break;
        vec3 p = uOjo + d * s; float alt = y + d.y * s + a * s * s, corto = max(${lados.fino[0].toFixed(1)}, s * ${lados.fino[1].toFixed(5)}) * (1.0 + float(k) * 0.011) * (y > uBase && s < 7000.0 ? 0.6 : 1.0), hf, g, b, nivel = clamp(log2(s / 9000.0) * 1.25 + giro, -3.3, 4.5);          // qué tan borroso se lee el ruido: según lo que mide un punto de la bóveda a esa distancia
        float n = nubeEn(p, alt, nivel, adentro ? 1 : 0, hf, g, b);
        if (g > -0.12 && !adentro) { adentro = true; vacios = 0; s -= max(dio - corto, 0.0); dio = 0.0; continue; }         // la encontró a zancadas: regresa y entra a pasitos
        if (n > 0.0) {
          float den = clamp(n * 7.0 / (1.0 + s / 22000.0), 0.0, 1.0), tau = (den + denA) * 0.5 * uDens * corto; denA = den; float op = 1.0 - exp(-tau), T = haciaElSol(p, alt, nivel + 0.5) / (1.0 + s / 18000.0);
          float pliegue = 0.62 + 0.52 * smoothstep(0.28, 0.86, b), luz = (0.50 * exp(-T) + 0.38 * exp(-T * 0.17) + 0.12 * exp(-T * 0.030)) * pliegue * mix(0.50, 1.0, smoothstep(0.0, 0.38, hf));      // la luz rebota muchas veces adentro: por eso un cúmulo es blanco y no gris
          float del = (0.70 + 0.30 * smoothstep(0.0, 0.6, hf)) * (0.72 + 0.28 * clamp(1.15 - g * 0.9, 0.0, 1.0)) * pliegue;
          float br = exp(-pow(s / 25000.0, 1.6)); op *= smoothstep(56000.0, 28000.0, s); sol += pasa * op * luz; cie += pasa * op * del; claro += pasa * op * br; pasa *= 1.0 - op;
        } else denA = 0.0;
        if (adentro) { if (g > -0.12) vacios = 0; else if (++vacios > 1) adentro = false; }
        dio = adentro ? (g > 0.0 ? corto : corto * 1.8) : max(${lados.largo[0].toFixed(1)}, s * ${lados.largo[1].toFixed(5)}) * (g < -0.70 ? 2.6 : g < -0.35 ? 1.0 : 0.6); s += dio;
      }
    }
    // Cirros: velos de hielo a nueve mil metros, peinados por el viento alto
    float op = 1.0 - pasa; pasa = clamp((pasa - 0.015) / 0.985, 0.0, 1.0);
    if (uCirros > 0.01 && d.y > 0.0 && y < 8000.0) {
      float sc = cruza(d.y, a, 9000.0 - y, 1.0); vec2 q = (uOjo.xz + d.xz * sc) / 1000.0 - vec2(uVaC, uVaC * 0.39); q = mat2(0.93, 0.37, -0.37, 0.93) * q;
      vec2 o = (textureLod(tRuido, vec3(q / 46.0, 0.31), 0.0).rb - 0.5) * 2.6; float g = textureLod(tRuido, vec3(q / 71.0, 0.77), 0.0).b, h = textureLod(tRuido, vec3((q + o) / vec2(38.0, 8.0), 0.13), 0.0).b * 0.72 + textureLod(tRuido, vec3((q + o * 1.4) / vec2(19.0, 2.6), 0.52), 1.0).b * 0.28;
      float c = smoothstep(0.40, 0.95, h + (g - 0.5) * 1.5 + (uCirros - 0.5) * 0.35) * uCirros * 0.46 * exp(-pow(sc / 60000.0, 2.0));
      sol += pasa * c * 0.8; cie += pasa * c; claro += pasa * c; op += pasa * c;
    }
    sal = vec4(clamp(sol, 0.0, 1.0), clamp(cie, 0.0, 1.0), clamp(op, 0.0, 1.0), clamp(claro, 0.0, 1.0));
    if (uMemoria > 0.0) { float sm = clamp(1500.0 / max(abs(d.y), 0.02), 0.0, 40000.0); sal = mix(sal, texture(tAntes, lugarDe(normalize(d * sm + uCorreM), uCajaM)), uMemoria); }        // se promedia con la anterior: el grano se borra solo
    sal += (giro - 0.5) / 255.0; }`;

// ── Cuánto sol llega al suelo: un mapa cuadrado alrededor de la isla (1 = todo)
export const SOMBRA = /* glsl */`${FORMA} uniform vec3 uLuz; uniform float uLado;
  void main(){ vec2 g = (v - 0.5) * uLado; float t = 0.0, hf, gr, b; const int N = 12; float alto = 2200.0, ds = alto / float(N);
    for (int k = 0; k < N; k++) { float alt = uBase + (float(k) + 0.5) * ds; vec3 p = vec3(g.x, alt, g.y); p.xz += uLuz.xz / max(uLuz.y, 0.2) * alt; t += clamp(nubeEn(p, alt, 1.0, 0, hf, gr, b) * 4.0, 0.0, 1.0) * ds; }
    sal = vec4(exp(-t * 0.0065)); }`;

/** Leer la bóveda: la anterior y la nueva, cada una corrida por el viento y por lo que haya caminado el visitante, y encimadas poco a poco. */
export const LEE = /* glsl */`${PLEGADO}
  uniform sampler2D tVieja, tNueva; uniform vec4 uCorreV, uCorreN, uCaja; uniform vec3 uColSol, uColCie, uBruma, uHaciaSol; uniform float uMezcla, uAlturaN, uPlata, uSuave;
  vec4 lee(sampler2D t, vec2 q, float ancho){ if (ancho < 0.05) return texture(t, q); vec2 h = ancho / vec2(textureSize(t, 0));      // cuatro lecturas donde hace falta borrar el grano: junto al horizonte, y volando entre ellas
    return (texture(t, q + h) + texture(t, q - h) + texture(t, q + vec2(h.x, -h.y)) + texture(t, q + vec2(-h.x, h.y))) * 0.25; }
  vec4 bovedaEn(vec3 d){ float s = clamp(uAlturaN / max(abs(d.y), 0.02), 0.0, 40000.0); vec3 p = d * s; float ancho = max(uSuave * 0.9, 1.25 * smoothstep(0.34, 0.06, abs(d.y)));
    vec4 x = lee(tVieja, lugarDe(normalize(p + uCorreV.xyz), uCaja.xy), ancho), z = lee(tNueva, lugarDe(normalize(p + uCorreN.xyz), uCaja.zw), ancho); return mix(x, z, uMezcla); }
  vec4 colorNube(vec4 x, vec3 d){ float a = x.b, mu = max(dot(d, uHaciaSol), 0.0), f = x.a / max(a, 0.004);
    vec3 c = uColSol * x.r * (0.82 + 0.55 * mu * mu * mu * mu + uPlata * pow(mu, 22.0) * (1.25 - a)) + uColCie * x.g;
    return vec4(mix(uBruma * a, c, clamp(f, 0.0, 1.0)), a); }`;

export const REFLEJO = /* glsl */`${LEE} void main(){ vec3 d = rumboDe(v, vec2(1.0)); sal = colorNube(bovedaEn(d), d); }`;
export const SOMBRA_VIVA = /* glsl */`uniform sampler2D tVieja, tNueva; uniform vec4 uCorre; uniform float uMezcla; void main(){ vec2 b = min(v, 1.0 - v); float k = smoothstep(0.0, 0.08, min(b.x, b.y)); sal = vec4(mix(1.0, mix(texture(tVieja, v + uCorre.xy).r, texture(tNueva, v + uCorre.zw).r, uMezcla), k)); }`;

// ── La corona del volcán. Jirones transparentes que pasan a los lados del cono, por debajo del filo: el cráter siempre se ve. Se deshacen contra la ladera y se abren si te acercas
export const CIMA = {
  vert: /* glsl */`in vec4 aP; in float aQ; uniform float uT, uCorona; uniform vec2 uVaCima, uCentro; out vec2 vU; out vec3 vW, vC; out float vR, vA;
    void main(){ bool cola = aQ > 1.5; float q = fract(aQ), r = aP.w, ve = length(uVaCima); vec2 w = uVaCima / ve, l = vec2(-w.y, w.x);
      float f = cola ? aP.x + 0.02 * sin(uT * 0.02 + q * 30.0) : fract(aP.x + uT * ve * 0.8 / 2300.0); vec3 c = vec3(uCentro.x, aP.z + 12.0 * sin(uT * 0.017 + q * 23.0), uCentro.y); c.xz += w * (f - 0.5) * 2300.0 + l * aP.y;
      vA = smoothstep(q * 0.62, q * 0.62 + 0.38, uCorona) * smoothstep(0.0, 0.22, f) * smoothstep(1.0, 0.78, f) * (cola ? 0.36 : 0.55); vec3 m = cameraPosition - c; float lejos = length(m); vA *= smoothstep(r * 2.0, r * 6.0, lejos); if (vA < 0.01) r = 0.0;
      vec3 z = m / max(lejos, 1.0), x = normalize(cross(vec3(0.0, 1.0, 0.0), z)), y = cross(z, x); vC = c; vR = r; vU = position.xy; vW = c + (x * position.x * 2.3 + y * position.y) * r;
      gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.0); }`,
  frag: /* glsl */`precision highp sampler3D; in vec2 vU; in vec3 vW, vC; in float vR, vA; out vec4 sal; uniform sampler3D tRuido; uniform sampler2D tAlt; uniform float uT, uLadoT; uniform vec2 uVaCima; uniform vec3 uColSol, uColCie, uBruma, uHaciaSol;
    void main(){ float r2 = dot(vU, vU); if (r2 > 1.0) discard; vec3 q = (vW - vec3(uVaCima.x, 0.0, uVaCima.y) * uT * 0.8) / 520.0; float n = texture(tRuido, q).r, f = texture(tRuido, q * 3.3 + n * 0.2).g;
      float s = 1.0 - r2 - (1.0 - n) * 0.95 - (1.0 - f) * 0.38 + 0.12; if (s <= 0.0) discard;
      float suelo = texture(tAlt, vec2(vW.x, -vW.z) / uLadoT + 0.5).r, a = smoothstep(0.0, 0.60, s) * smoothstep(-25.0, 45.0, vW.y - suelo) * vA; if (a < 0.004) discard;
      vec3 N = normalize(vec3(vW - vC) / vR + normalize(cameraPosition - vW) * sqrt(1.0 - r2) + vec3(0.0, 0.2, 0.0)); float luz = smoothstep(-0.55, 1.0, dot(N, uHaciaSol)) * mix(0.45, 1.0, f), mu = max(dot(normalize(vW - cameraPosition), uHaciaSol), 0.0);
      vec3 c = uColSol * (luz * 0.78 + pow(mu, 8.0) * (1.0 - a) * 0.8) + uColCie * (0.42 + 0.42 * N.y); c *= mix(0.74, 1.0, smoothstep(-0.9, 0.3, vU.y));
      #if defined( TONE_MAPPING )
        c = toneMapping(c);
      #endif
      sal = vec4(linearToOutputTexel(vec4(c, 1.0)).rgb * a, a); }`,
};
