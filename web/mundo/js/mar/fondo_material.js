// RLR · Isla La Encantada — Ricardo López Reyero
// Cómo se ve el paso inundado: la roca y lo que crece en ella, los cristales, los haces de luz, el agua quieta de las cámaras de aire,
// los bancos de peces y las cosas de buceo cuando están bajo la piedra. Un solo juego de uniformes (`U`) que mueve capa_buceo.js.
// Adentro no hay sol: la luz viene horneada en los vértices (fondo_obrero.js), de la lámpara del buzo y de lo que se despierta a su paso.
// Barato a propósito: ningún ruido se calcula por pixel (sale de tres texturas chicas que arma el obrero: ruidos()), lo que cambia despacio va
// en el vértice, y las lecturas que no pesan no se hacen. Sin `discard` en la roca: con él, la gráfica pinta también lo que queda tapado.
import * as THREE from 'three';
import { AGUA, GLSL_AGUA } from './mar.js';

export const ESTELA = 6;
export const U = {
  tRoca: { value: null }, tRocaN: { value: null }, tArena: { value: null },
  uF: { value: 1 },                                   // lo de adentro se mide para la misma exposición a cualquier hora
  uLamp: { value: 0 }, uLampDir: { value: new THREE.Vector3(0, 0, -1) }, uLampPos: { value: new THREE.Vector3() },
  uBase: { value: new THREE.Color(0.03, 0.06, 0.07) },   // claridad mínima del tramo: sin lámpara también se ve por dónde
  uAfuera: { value: 0 },                              // 1 = la cámara está en el mar abierto
  uEstela: { value: Array.from({ length: ESTELA }, () => new THREE.Vector4(0, -999, 0, 0)) }, uAlto: { value: 800 },
  tRuido: { value: null }, tOnda: { value: null }, tGrieta: { value: null },     // ruido suelto · agua quieta (altura y pendiente) · las juntas de la costra
  uNivelC: { value: 1e4 },       // superficie del aire de la cámara donde está uno (1e4 = no hay)
  ...AGUA,
};

const RUIDO = /* glsl */`
  uniform sampler3D tRuido;
  /** Cuatro ruidos suaves de una sola lectura: cuatro valores al azar en cada esquina de una rejilla de 1 m, que se repite cada 64. */
  vec4 rd(vec3 p){ vec3 i = floor(p), f = p - i; return textureLod(tRuido, (i + 0.5 + f * f * (3.0 - 2.0 * f)) / 64.0, 0.0); }`;
const LUZ = /* glsl */`
  uniform float uF, uLamp, uAfuera, uNivelC; uniform vec3 uLampDir, uLampPos, uBase;
  // La lámpara del buzo: un haz tibio con su corona. El agua se come el rojo de ida y de vuelta, como en el mar. (a: hacia la lámpara)
  vec3 faro(vec3 p, out vec3 a){
    a = uLampPos - p; float d = length(a); a /= d; float c = dot(-a, uLampDir);
    float haz = smoothstep(0.80, 0.965, c) + 0.10 * smoothstep(0.35, 0.9, c);
    return vec3(1.0, 0.93, 0.82) * uLamp * haz * (0.30 + 0.70 * smoothstep(0.3, 3.2, d)) / (1.0 + d * d * 0.010) * exp(-min(d, 60.0) * vec3(0.060, 0.018, 0.014));
  }
  float roce(vec3 n, vec3 a){ return 0.18 + 0.82 * max(dot(n, a), 0.0); }`;
const V_COMUN = /* glsl */`
  attribute vec4 aN, aLuz, aTipo, aTinte; varying vec3 vP; varying vec4 vN, vLuz, vTipo, vTinte;
  uniform float uT; uniform vec4 uEstela[${ESTELA}];
  #include <fog_pars_vertex>
  void pasaTodo(){ vP = position; vN = aN; vLuz = vec4(aLuz.rgb * aLuz.rgb * 4.0, aLuz.a); vTipo = aTipo; vTinte = vec4(aTinte.rgb * 1.6, aTinte.a); }
  /** Cuánto se despertó esto con el paso del buzo (0 dormido … 1 encendido). */
  float despierta(vec3 p){ float s = 0.0; for (int i = 0; i < ${ESTELA}; i++) { vec3 q = p - uEstela[i].xyz; s = max(s, uEstela[i].w * exp(-dot(q, q) / 42.0)); } return s; }`;

export function materiales(baja) {
  const D = { ABIERTO: baja ? "0.80" : "0.10", ...(baja && { BAJA: 1 }) }, u = m => ({ ...U, ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), ...m });
  // ── Roca, madera, raíces y pólipos: todo en una sola malla por rebanada ──
  const roca = new THREE.ShaderMaterial({
    name: 'fondo:roca', uniforms: u(), defines: { ...D }, fog: true, side: THREE.DoubleSide,
    vertexShader: /* glsl */`${V_COMUN}${RUIDO}
      varying vec4 vLento; varying vec2 vLento2;                       // lo que cambia cada varios metros: manchas, humedad, dónde se abre la costra, qué tan despierto · de qué color brilla
      void main(){
        pasaTodo(); vec3 p = position;
        if (aTipo.w > 0.75 && aTipo.z > 0.02) p += vec3(sin(uT * 1.1 + p.x * 2.0 + p.y), 0.0, cos(uT * 0.9 + p.z * 2.0)) * 0.035 * aTipo.z;   // los pólipos se mecen
        vP = p; vLento = vec4(rd(p * 0.13).x * 0.6 + rd(p * 0.41).x * 0.4, rd(p * 0.23 + 4.0).x, rd(p * 0.21 + 60.0).x, aTipo.z > 0.02 ? despierta(p) : 0.0); vLento2 = aTipo.z > 0.02 ? vec2(rd(p * 0.06 + 3.0).x, rd(p * 0.045).x) : vec2(0.0);
        vec4 mvPosition = modelViewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      precision highp float; precision highp int; uniform sampler2D tRoca, tRocaN, tArena; uniform highp sampler3D tGrieta;
      varying vec3 vP; varying vec4 vN, vLuz, vTipo, vTinte, vLento; varying vec2 vLento2;
      #include <common>
      #include <fog_pars_fragment>
      ${GLSL_AGUA}${RUIDO}${LUZ}
      // La peña en tres proyecciones: sólo se leen las que de veras pesan en este punto (casi siempre una o dos)
      vec3 tres(vec3 p, vec3 w){ vec3 c = vec3(0.0); if (w.x > 0.0) c += texture2D(tRoca, p.zy).rgb * w.x; if (w.y > 0.0) c += texture2D(tRoca, p.xz).rgb * w.y; if (w.z > 0.0) c += texture2D(tRoca, p.xy).rgb * w.z; return c; }
      vec3 tresN(vec3 p, vec3 w){
        vec3 c = vec3(0.0), n; if (w.x > 0.0) { n = texture2D(tRocaN, p.zy).xyz * 2.0 - 1.0; c += vec3(0.0, n.y, n.x) * w.x; } if (w.y > 0.0) { n = texture2D(tRocaN, p.xz).xyz * 2.0 - 1.0; c += vec3(n.x, 0.0, n.y) * w.y; }
        if (w.z > 0.0) { n = texture2D(tRocaN, p.xy).xyz * 2.0 - 1.0; c += vec3(n.x, n.y, 0.0) * w.z; } return c;
      }
      /** Qué tan lejos está la junta más cercana entre dos placas: la textura dice cuáles son las cuatro más próximas y aquí se miden. */
      float junta(vec3 q){
        ivec3 t = ivec3(floor(q * 4.0)), ci = t >> 2; vec4 id = floor(texelFetch(tGrieta, t & 63, 0) * 255.0 + 0.5); float f1 = 9.0, f2 = 9.0;
        for (int k = 0; k < 4; k++) { float m = id[k], z = floor(m / 9.0), y = floor((m - z * 9.0) / 3.0); ivec3 c = ci + ivec3(int(m - z * 9.0 - y * 3.0), int(y), int(z)) - 1; vec3 j = texelFetch(tRuido, c & 15, 0).rgb; j = j * j * (3.0 - 2.0 * j); vec3 e = vec3(c) + 0.08 + 0.84 * j - q; float d = dot(e, e); if (d < f1) { f2 = f1; f1 = d; } else f2 = min(f2, d); }
        return sqrt(f2) - sqrt(f1);
      }
      void main(){
        vec3 N = normalize(vN.xyz), aC = cameraPosition - vP; float dist = length(aC); vec3 V = aC / dist; if (dot(N, V) < -0.35) N = -N;
        vec3 w = N * N; w = w * w * abs(N); w /= w.x + w.y + w.z; w = max(w - 0.04, 0.0); w /= w.x + w.y + w.z;
        float calcita = vTipo.x, brasa = vTipo.y, vivo = vTipo.z, cerca = 1.0 - smoothstep(4.0, 20.0, dist), gran = vLento.x;
        vec3 Np = N, alb, brillo = vec3(0.0); float moj = 0.25;
        if (vTipo.w > 0.75) {                                  // liso: conchas, pólipos, cobre
          alb = vTinte.rgb * (0.82 + 0.3 * rd(vP * 9.0).x) * 0.8; moj = 1.0 - vTinte.a;
          if (vivo > 0.02) brillo += vTinte.rgb * vivo * vivo * (0.85 + 0.15 * sin(uT * 1.4 + vP.x * 1.7 + vP.z) + 2.2 * vLento.w);
        } else if (vTipo.w > 0.25) {                           // madera vieja o raíz: la piedra estirada a lo largo se lee como fibra
          float f = texture2D(tRoca, vec2((vP.x + vP.z) * 1.9, vP.y * 0.30 + vP.z * 0.05)).g; vec4 g2 = rd(vP * vec3(9.0, 2.0, 9.0));
          alb = vTinte.rgb * (0.40 + 1.0 * f + 0.45 * g2.x) * (0.7 + 0.5 * gran); if (N.y > 0.0) alb = mix(alb, vec3(0.20, 0.25, 0.17) * (0.6 + f), smoothstep(0.45, 0.8, rd(vP * 1.7).x) * N.y * 0.75);
          Np = normalize(N + 0.5 * vec3(g2.x - 0.5, 0.0, g2.y - 0.5));
        } else {
          // la misma peña escaneada de toda la isla, en tres proyecciones y dos tamaños
          alb = tres(vP / 4.6, w) * vTinte.rgb * (0.66 + 0.60 * gran) * (0.92 + 0.08 * sin(vP.y * 2.6 + gran * 9.0));
          Np = normalize(N + tresN(vP / 4.6, w) * 1.15);
          #ifndef BAJA
            if (cerca > 0.0) {
              alb *= mix(1.0, clamp(dot(tres(vP / 1.07, w), vec3(0.333)) * 1.75 + 0.12, 0.35, 1.8), 0.75 * cerca);
              Np = normalize(Np + tresN(vP / 1.07, w) * 0.8 * cerca * (1.0 - 0.7 * calcita));
            }
          #endif
          calcita *= 1.0 - smoothstep(0.55, 0.9, N.y);
          if (calcita > 0.0) {
            float pliegue = rd(vec3(vP.x * 2.1, vP.y * 0.18, vP.z * 2.1) + gran * 1.2).x, hilo = rd(vec3(vP.x * 7.0, vP.y * 0.5, vP.z * 7.0)).x;
            alb = mix(alb, mix(vec3(0.52, 0.39, 0.25), vec3(0.88, 0.80, 0.66), smoothstep(0.2, 0.8, pliegue * 0.7 + hilo * 0.3)) * vTinte.rgb * 0.98, calcita * 0.82);
          }
          // sedimento fino en lo que mira hacia arriba; negro y con chispas donde la piedra es de volcán
          float piso = smoothstep(0.60, 0.88, N.y) * smoothstep(0.15, 0.5, gran + 0.12);
          if (piso > 0.0) {
            vec3 ar = texture2D(tArena, vP.xz / 2.7).rgb; float riz = 0.5 + 0.5 * sin(vP.x * 5.2 + vP.z * 7.4 + rd(vP * 0.5).x * 9.0);
            ar = (0.55 + 0.9 * dot(ar, vec3(0.3333))) * mix(vec3(0.95, 0.88, 0.74), vec3(0.88, 0.82, 0.70), gran) * (0.94 + 0.06 * riz * cerca) * mix(vTinte.rgb * 0.85, vec3(1.0), smoothstep(0.3, 0.9, vLuz.a));      // la misma arena clara del mar (GLSL_FONDO)
            float cesped = smoothstep(0.5, 0.2, vTinte.a); if (cesped > 0.0) ar = mix(ar, mix(vec3(0.24, 0.23, 0.13), vec3(0.52, 0.36, 0.34), smoothstep(0.35, 0.7, rd(vP * 1.3).x)) * (0.6 + 0.8 * rd(vP * 7.0).x), cesped);      // arriba de los montículos, césped de algas y coralina
            alb = mix(alb, ar, piso);
          }
          moj = max(calcita * 0.9, 0.22 + 0.4 * smoothstep(0.5, 0.75, vLento.y));
          if (brasa > 0.02) {                                  // la costra se abre donde la roca aún quema
            float abre = smoothstep(0.36, 0.74, vLento.z + 0.30 * brasa - 0.15), halo = 0.0;
            if (abre > 0.0) {                                  // placas de costra: arden sus juntas, unas sí y otras no
              float g1 = junta(vP * 0.52 + 0.55 * rd(vP * 0.8).xyz), an = (0.018 + 0.085 * abre) * (0.6 + 0.8 * rd(vP * 2.7).x), g = smoothstep(an, an * 0.10, g1) * abre, late = 0.74 + 0.26 * sin(uT * 0.8 + vLento.y * 12.0);
              halo = smoothstep(0.55, 0.0, g1) * brasa * abre;
              brillo += (vec3(1.0, 0.17, 0.018) * g * 3.4 + vec3(1.0, 0.50, 0.12) * g * g * g * brasa * abre * 3.2 + vec3(0.95, 0.13, 0.02) * halo * 0.55) * brasa * late;
            }
            alb *= 1.0 - 0.45 * brasa * (1.0 - halo);
          }
          if (vivo > 0.02) {                                   // alfombra viva: puntos y filamentos que se prenden al pasar
            float pt = smoothstep(0.74, 0.90, rd(vP * 3.1).x) + 0.45 * smoothstep(0.045, 0.0, abs(rd(vP * 0.9).x - 0.5)); vec3 c = mix(vec3(0.05, 0.55, 1.0), mix(vec3(0.05, 1.0, 0.62), vec3(0.65, 0.18, 1.0), smoothstep(0.45, 0.6, vLento2.x)), smoothstep(0.35, 0.65, vLento2.y));
            brillo += c * pt * vivo * (0.45 + 0.20 * sin(uT * 1.3 + vP.x * 0.6 + vP.z * 0.4) + 4.2 * vLento.w);
          }
        }
        float ao = clamp(vN.w, 0.0, 1.0); vec3 aL, fa = faro(vP, aL);
        vec3 luz = vLuz.rgb * (0.70 + 0.55 * dot(Np, N)) * 2.9 + 3.1 * uBase * ao * ao * (0.75 + 0.45 * Np.y) + fa * roce(Np, aL) * (0.4 + 0.6 * ao);
        luz *= uF * (1.0 - ABIERTO * smoothstep(0.90, 1.0, vLuz.a));      // a cielo abierto manda el día
        // Claridad del mar: sólo cerca de las bocas
        float cl = vLuz.a; if (cl > 0.01) {
          float prof = max(-vP.y, 0.0), sol = smoothstep(0.55, 1.0, cl) * max(dot(Np, uLuzDir), 0.0); vec3 dia = uAmbCol * atenua(prof * 0.6) * (0.75 + 0.25 * Np.y);
          if (sol > 0.0) dia += uLuzCol * sol * (0.55 + 1.6 * causticas(vP)) * atenua(prof); luz += dia * cl * mix(ao, 1.0, 0.5 * step(0.98, cl));
        }
        float esp = pow(max(dot(reflect(-V, Np), aL), 0.0), 40.0) * moj, ras = 1.0 - max(dot(Np, V), 0.0); ras *= ras; ras *= ras * moj;
        vec3 col = alb * luz + (fa * roce(V, aL) * esp * 0.5 + vLuz.rgb * ras * 0.35) * uF + brillo * uF;
        col *= exp(-min(dist, 60.0) * mix(vec3(mix(0.045, 0.010, vTipo.y * step(0.02, vTipo.y)), 0.012, 0.007), vec3(0.078, 0.021, 0.010), smoothstep(0.90, 1.0, vLuz.a)) * step(vP.y, uNivelC));      // afuera, lo mismo que traga() en mar.js
        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  });
  // ── Cristales: caras planas, filo que brilla y luz guardada adentro ──
  const cristal = new THREE.ShaderMaterial({
    name: 'fondo:cristal', uniforms: u(), fog: true, side: THREE.DoubleSide,
    vertexShader: /* glsl */`${V_COMUN} varying float vDesp; void main(){ pasaTodo(); vDesp = despierta(position); vec4 mvPosition = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mvPosition;
      #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      precision highp float; varying vec3 vP; varying vec4 vN, vLuz, vTipo, vTinte; varying float vDesp;
      #include <common>
      #include <fog_pars_fragment>
      ${RUIDO}${LUZ}
      void main(){
        vec3 N = normalize(vN.xyz), aC = cameraPosition - vP; float dist = length(aC); vec3 V = aC / dist; if (dot(N, V) < 0.0) N = -N;
        float nv = max(dot(N, V), 0.0), fr = pow(1.0 - nv, 3.0); vec3 T = refract(-V, N, 0.70);
        float ad = rd((vP + T * 0.35) * 5.0).x * 0.6 + rd((vP + T * 0.9) * 2.1).x * 0.6, velo = smoothstep(0.52, 0.80, ad), estria = 0.5 + 0.5 * sin(dot(vP, vec3(17.0, 23.0, 13.0)) + ad * 9.0);
        vec3 c = vTinte.rgb, dentro = mix(c * c, c, velo) * (0.30 + 0.9 * velo + 0.22 * (1.0 - vTipo.y));
        vec3 col = dentro * (vLuz.rgb * 0.75 + c * 0.28 + 0.5 * vDesp * c) + mix(c, vec3(1.0), 0.6) * fr * (0.45 + dot(vLuz.rgb, vec3(0.33)) * 0.9);
        vec3 L, lz = faro(vP, L); lz *= roce(N, L); col += lz * (c * (0.35 + 0.5 * velo) + vec3(pow(max(dot(reflect(-V, N), L), 0.0), 60.0) * 5.0 + 0.10 * estria));
        // destellos que cambian de cara al moverse
        float ch = pow(max(dot(reflect(-V, N), normalize(vec3(0.3, 0.8, 0.5))), 0.0), 30.0); col += mix(c, vec3(1.0), 0.7) * ch * 1.1;
        gl_FragColor = vec4(col * uF * exp(-min(dist, 60.0) * vec3(0.030, 0.012, 0.007)), 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  });
  // ── Haces: conos abiertos que se suman a la imagen; se apagan en el filo para que no se les vea la forma ──
  const haz = new THREE.ShaderMaterial({
    name: 'fondo:haz', uniforms: u(), fog: true, side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: /* glsl */`attribute vec4 aN, aTipo, aTinte; varying vec3 vP, vN, vC; varying vec4 vD;
      #include <fog_pars_vertex>
      void main(){ vP = position; vN = aN.xyz; vD = aTipo; vC = aTinte.rgb * 1.6; vec4 mvPosition = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mvPosition;
      #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      precision highp float; varying vec3 vP, vN, vC; varying vec4 vD; uniform float uF, uT;
      #include <common>
      #include <fog_pars_fragment>
      ${RUIDO}
      void main(){
        vec3 V = normalize(cameraPosition - vP); float nv = abs(dot(normalize(vN), V)), a = 6.2832 * vD.y;
        float f = pow(nv, 1.9) * smoothstep(0.0, 0.06, vD.x) * (1.0 - smoothstep(0.55, 1.0, vD.x)) * (1.0 - 0.45 * vD.x);
        float r = rd(vec3(cos(a) * 2.2, sin(a) * 2.2, uT * 0.16 + vP.y * 0.02)).x * rd(vec3(cos(a) * 6.0, sin(a) * 6.0, uT * 0.22 + 4.0)).x * 2.4;
        float d = distance(cameraPosition, vP);
        vec3 c = vC * f * (0.35 + 0.9 * r) * vD.z * 0.34 * smoothstep(0.4, 3.5, d) * exp(-fogDensity * fogDensity * d * d) * vec3(0.58, 0.96, 1.0) * exp(-min(d, 60.0) * vec3(0.045, 0.012, 0.007));
        gl_FragColor = vec4(c * uF, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
  // ── El agua quieta de las cámaras de aire (se ve por arriba y por abajo). Un solo material para todas: el color de cada una va en sus vértices ──
  const lamina = new THREE.ShaderMaterial({
    name: 'fondo:lamina', uniforms: u(), fog: true, side: THREE.DoubleSide, transparent: true, depthWrite: false,
    vertexShader: /* glsl */`attribute vec3 aTono, aCielo; varying vec3 vP, vTono, vCielo;
      #include <fog_pars_vertex>
      void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz; vTono = aTono; vCielo = aCielo; vec4 mvPosition = viewMatrix * w; gl_Position = projectionMatrix * mvPosition;
      #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      precision highp float; varying vec3 vP, vTono, vCielo; uniform float uT; uniform sampler3D tOnda;
      #include <common>
      #include <fog_pars_fragment>
      ${RUIDO}${LUZ}
      // La textura ya trae altura (r) y pendiente (g, b): una lectura por tamaño de onda. Se repite cada 16
      vec3 onda(vec2 p, float t){ vec3 q = textureLod(tOnda, vec3(p, t) / 16.0, 0.0).rgb; return vec3(q.r, (q.gb - 0.5) * 3.2); }
      void main(){
        vec3 aC = cameraPosition - vP; float d = length(aC); vec3 V = aC / d; vec2 p = vP.xz;
        vec3 o1 = onda(p * 0.9, uT * 0.30), o2 = onda(p * 2.3 + 7.0, uT * 0.42), o3 = onda(p * 6.0, uT * 0.6); float h = o1.x + 0.5 * o2.x + 0.22 * o3.x; vec2 g = o1.yz * 0.9 + o2.yz * 1.15 + o3.yz * 1.32;
        vec3 N = normalize(vec3(-g.x * 0.0786, 1.0, -g.y * 0.0786)); float q = distance(p, uLampPos.xz); N.xz += sin(q * 5.0 - uT * 5.0) * exp(-q * 0.7) * 0.05; N = normalize(N);      // anillos alrededor del buzo
        bool abajo = cameraPosition.y < vP.y; if (abajo) N = -N;
        float nv = max(dot(N, V), 0.0), F = 0.03 + 0.97 * pow(1.0 - nv, abajo ? 2.2 : 4.5); vec3 R = reflect(-V, N), col; float a;
        if (!abajo) {
          float bov = 0.55 + 0.45 * rd(vec3(R.xz * 2.6 + p * 0.22 + N.xz * 5.0, 3.5)).x;
          col = vCielo * bov * bov * 1.84 * F + vTono * (0.10 + 0.16 * h) * (1.0 - F) + vCielo * pow(max(dot(R, vec3(0.5571, 0.7428, -0.3714)), 0.0), 120.0) * 3.0; a = clamp(0.30 + F * 0.8 + 0.018 * d, 0.0, 0.94);
        } else { float vent = smoothstep(0.60, 0.72, nv); col = mix(vTono * (0.30 + 0.45 * h), vCielo * (0.7 + 0.6 * h) + 0.04, vent); a = mix(0.94, 0.62, vent); }
        vec3 L, lz = faro(vP, L); col += lz * roce(N, L) * pow(max(dot(R, normalize(uLampPos - vP + vec3(0.0, 0.3, 0.0))), 0.0), 30.0) * 1.2;
        gl_FragColor = vec4(col * uF, a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  });
  // ── Bancos: todo el nado va en el sombreador; se abren al paso del buzo ──
  const pez = new THREE.ShaderMaterial({
    name: 'fondo:pez', uniforms: u(), fog: true, side: THREE.DoubleSide,
    vertexShader: /* glsl */`
      attribute vec4 aSem; attribute vec4 aCentro; attribute vec4 aColor; varying vec3 vN, vP; varying vec4 vC; varying float vX; uniform float uT; uniform vec3 uNadador;
      #include <fog_pars_vertex>
      vec3 lugar(float t){
        float R = aCentro.w, w = (0.20 + 0.16 * aSem.y) * (aSem.z > 0.5 ? 1.0 : -1.0) * (3.0 / max(R, 1.5)), a = aSem.x * 6.2832 + t * w; float r = R * (0.40 + 0.60 * aSem.y);
        return aCentro.xyz + vec3(cos(a) * r, (aSem.w - 0.5) * R * 0.9 + sin(t * 0.5 + aSem.x * 20.0) * 0.25, sin(a) * r * 1.3) + vec3(sin(t * 0.31 + aSem.y * 9.0), 0.0, cos(t * 0.27 + aSem.x * 7.0)) * 0.5;
      }
      vec3 aparta(vec3 p){ vec3 q = p - uNadador; float d = length(q); return p + normalize(q + vec3(0.001)) * 2.6 * smoothstep(4.6, 0.6, d); }
      void main(){
        vec3 p0 = aparta(lugar(uT)), p1 = aparta(lugar(uT + 0.12)); vec3 f = normalize(p1 - p0 + vec3(1e-4)), s = normalize(cross(vec3(0.0, 1.0, 0.0), f)), up = cross(f, s);
        vec3 q = position * aColor.w; q.x += sin(uT * 9.0 + aSem.x * 40.0 + position.z * 4.5) * 0.10 * aColor.w * (0.5 - position.z);
        vX = position.z; vec3 p = p0 + s * q.x + up * q.y + f * q.z; vN = normalize(s * normal.x + up * normal.y + f * normal.z); vP = p; vC = aColor; vec4 mvPosition = viewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      precision highp float; varying vec3 vN, vP; varying vec4 vC; varying float vX;
      #include <common>
      #include <fog_pars_fragment>
      ${LUZ}
      void main(){
        vec3 V = normalize(cameraPosition - vP), N = normalize(vN); if (dot(N, V) < 0.0) N = -N; float luce = step(vC.r + vC.g + vC.b, 0.3);
        vec3 alb = mix(vC.rgb, vec3(0.05, 0.07, 0.10), luce), L, lz = faro(vP, L); float pl = pow(max(dot(reflect(-V, N), L), 0.0), 8.0);
        vec3 col = alb * (uBase * 3.0 + 0.01 + lz * roce(N, L) * 0.40) + lz * roce(V, L) * pl * 0.45; col *= exp(-min(distance(cameraPosition, vP), 60.0) * vec3(0.045, 0.012, 0.007));
        col += luce * mix(vec3(0.05, 0.75, 1.0), vec3(0.35, 1.0, 0.7), step(0.0, vX)) * smoothstep(0.10, 0.0, abs(fract(vX * 5.0) - 0.5) * 0.4) * 1.1;
        gl_FragColor = vec4(col * uF, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  });
  return { roca, cristal, haz, lamina, pez };
}

/** Las cosas de buceo (y las manos) bajo la piedra: el mismo modelo, con luz de adentro. `m` = color, brillo, metal, luz propia. */
const COSAS = { teca: [[0.42, 0.25, 0.13], 0.35, 0], acero_pulido: [[0.62, 0.64, 0.66], 1, 1], acero_cepillado: [[0.50, 0.52, 0.54], 0.6, 1], laton: [[0.78, 0.55, 0.25], 0.8, 1], cristal: [[0.55, 0.72, 0.75], 1.2, 0], vidrio_oscuro: [[0.02, 0.03, 0.035], 1.4, 0], luz_pantalla: [[1, 1, 1], 0, 0, 2.2] };
const hechas = new Map();
export function materialCosa(nombre, luz = [0.55, 0.36, 0.20], enMano = false) {
  const clave = nombre + enMano; if (hechas.has(clave)) return hechas.get(clave);
  const [c, br, me, pr = 0] = COSAS[nombre] || [[1, 1, 1], nombre === 'brillo' ? 0.9 : nombre === 'satinado' ? 0.45 : 0.12, 0], conColor = !COSAS[nombre] || nombre === 'luz_pantalla';
  const m = new THREE.ShaderMaterial({                         // el mismo programa para todas: en qué se distinguen lo dicen sus uniformes
    name: 'buceo:' + clave, fog: true, side: THREE.DoubleSide, vertexColors: true, uniforms: { ...U, ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uCol: { value: new THREE.Color(...c) }, uTibia: { value: new THREE.Color(...luz) }, uBr: { value: br }, uMe: { value: me }, uPropia: { value: pr }, uMano: { value: enMano ? 1 : 0 }, uConColor: { value: conColor ? 1 : 0 }, uTeca: { value: nombre === 'teca' ? 1 : 0 } },
    vertexShader: /* glsl */`varying vec3 vP, vN, vC, vL; uniform float uConColor;
      #include <common>
      #include <fog_pars_vertex>
      void main(){ vec4 w = vec4(position, 1.0); vL = position; w = modelMatrix * w; vN = mat3(modelMatrix) * normal; vP = w.xyz; vC = mix(vec3(1.0), color, uConColor);
        vec4 mvPosition = viewMatrix * w; gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      precision highp float; varying vec3 vP, vN, vC, vL; uniform vec3 uCol, uTibia; uniform float uBr, uMe, uPropia, uMano, uTeca;
      #include <common>
      #include <fog_pars_fragment>
      ${GLSL_AGUA}${LUZ}
      void main(){
        vec3 N = normalize(vN), V = normalize(cameraPosition - vP); if (dot(N, V) < 0.0) N = -N; vec3 alb = uCol * vC; if (uTeca > 0.5) alb *= 0.72 + 0.5 * fract(sin(floor(vL.x * 9.0) * 12.9 + floor(vL.y * 60.0 + sin(vL.x * 3.0)) * 0.7) * 43.7);
        vec3 K = normalize(vec3(0.35, 0.86, 0.30)), R = reflect(-V, N); float dif = 0.35 + 0.65 * max(dot(N, K), 0.0), am = 0.5 + 0.5 * N.y;
        vec3 adentro = uTibia * dif * 1.5 * (1.0 - uMano) + uBase * (1.2 + 1.8 * am) + uMano * (uBase * 2.5 + (0.10 + uLamp) * vec3(1.0, 0.95, 0.88) * (0.10 + 0.30 * max(N.y, 0.0) + 0.12 * max(dot(N, V), 0.0)));
        vec3 luz = adentro * uF * (1.0 - uAfuera); if (uAfuera > 0.0) luz += (uAmbCol * (0.45 + 0.55 * am) + uLuzCol * max(dot(N, uLuzDir), 0.0) * (0.4 + 1.6 * causticas(vP) * step(vP.y, 0.0))) * atenua(-vP.y) * uAfuera;
        float esp = pow(max(dot(R, K), 0.0), mix(8.0, 60.0, min(uBr, 1.0))) * uBr, bo = pow(1.0 - max(dot(N, V), 0.0), 4.0) * uBr;
        vec3 col = alb * luz * (1.0 - 0.6 * uMe) + mix(vec3(1.0), alb, uMe) * (luz * (esp * 1.1 + bo * 0.35) + uMe * luz * (0.25 + 0.75 * smoothstep(-0.2, 0.6, R.y)) * 0.9) + alb * uPropia * uF;
        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        vec3 limpio = gl_FragColor.rgb;
        #include <fog_fragment>
        gl_FragColor.rgb = mix(gl_FragColor.rgb, limpio, uMano);      // lo que se lleva en la mano no tiene bruma de por medio
      }`,
  });
  hechas.set(clave, m); return m;
}
