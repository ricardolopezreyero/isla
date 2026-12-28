// RLR · Isla La Encantada — Ricardo López Reyero
// Revelado: lo que hace una cámara de verdad después de que la luz entra. El mundo se dibuja en luz lineal de alto rango y aquí se le da
//   1. oclusión: donde dos superficies se juntan llega menos cielo (rincones, bajo muebles, entre hojas, al pie de los muros),
//   2. halo óptico: un velo suave alrededor de lo muy brillante (sol en el mar, velas, faroles),
//   3. exposición automática: el ojo se abre al entrar a un cuarto y se cierra al salir al sol, poco a poco,
//   4. curva de película, balance de blancos, viñeta y grano finísimo.
// Todo cabe en ocho pasadas chicas. ?sinrevelado lo apaga; ?ver=oclusion muestra sólo la oclusión. En calidad baja no se usa.
import * as THREE from 'three';
import { instalaTono } from './tono.js';

const VERT = 'in vec3 position; out vec2 v; void main(){ v = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }';
const pasada = (uniforms, frag) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms, vertexShader: VERT, fragmentShader: 'precision highp float; precision highp int; in vec2 v; out vec4 sal;\n' + frag, depthTest: false, depthWrite: false, toneMapped: false });

// z de vista (negativa) a partir de la profundidad; sirve igual con profundidad invertida (0..1) o normal (-1..1)
const FONDO = /* glsl */`
  uniform sampler2D tFondo; uniform vec4 uP; uniform vec2 uLente; uniform float uInv;
  float zDe(float d){ float n = uInv > .5 ? d : d * 2. - 1.; return -uP.w / (n + uP.z); }
  float z0(vec2 p){ return zDe(textureLod(tFondo, p, 0.).r); }
  vec3 punto(vec2 p, float z){ return vec3((p * 2. - 1.) * uLente * -z, z); }`;

const OCLUSION = /* glsl */`${FONDO}
  uniform vec2 uPx; uniform float uRadio, uTope;
  vec2 centro(vec2 p){ return (floor(p / uPx) + .5) * uPx; }              // siempre al centro del píxel leído: si no, los planos se ocluyen solos en bandas
  void main(){
    vec2 c0 = centro(v + uPx * .25); float d = textureLod(tFondo, c0, 0.).r, z = zDe(d);
    if (z < -170. || !(z < 0.)) { sal = vec4(1., -z, 0., 1.); return; }
    vec3 P = punto(c0, z);
    // Normal por el vecino más parecido de cada lado: no se ensucia en las orillas
    vec2 dx = vec2(uPx.x, 0.), dy = vec2(0., uPx.y);
    vec3 r = punto(c0 + dx, z0(c0 + dx)) - P, l = P - punto(c0 - dx, z0(c0 - dx)), u = punto(c0 + dy, z0(c0 + dy)) - P, b = P - punto(c0 - dy, z0(c0 - dy));
    vec3 N = normalize(cross(abs(r.z) < abs(l.z) ? r : l, abs(u.z) < abs(b.z) ? u : b)), V = normalize(-P);
    float radPant = uRadio / (-z * uLente.y * 2.);                       // radio en fracción de la altura
    radPant = min(radPant, uTope); float R = radPant * (-z * uLente.y * 2.);
    ivec2 c = ivec2(gl_FragCoord.xy) & 3; float ru = float((c.x * 4 + c.y * 7 + ((c.x ^ c.y) & 1) * 5) & 15) / 16., rp = fract(float(c.x * 5 + c.y * 3) * .3125 + .13);
    float suma = 0.; const int D = 3, S = 5;
    for (int i = 0; i < D; i++) {
      float a = (float(i) + ru) * 3.14159265 / float(D); vec2 w = vec2(cos(a), sin(a));
      vec3 dir = vec3(w, 0.), od = dir - dot(dir, V) * V, eje = normalize(cross(dir, V)), pN = N - eje * dot(N, eje);
      float lp = length(pN) + 1e-5, n = sign(dot(od, pN)) * acos(clamp(dot(pN, V) / lp, -1., 1.));
      float h1 = -1., h2 = -1.;
      for (int s = 0; s < S; s++) {
        float t = (float(s) + rp) / float(S); t = t * t + .02; vec2 o = w * t * radPant * vec2(uLente.y / uLente.x, 1.);
        vec2 q1 = centro(c0 + o), q2 = centro(c0 - o); vec3 A = punto(q1, z0(q1)) - P, B = punto(q2, z0(q2)) - P;
        float la = length(A), lb = length(B), fa = clamp(1. - la * la / (R * R), 0., 1.), fb = clamp(1. - lb * lb / (R * R), 0., 1.);
        h1 = max(h1, mix(-1., dot(A, V) / max(la, 1e-4), fa)); h2 = max(h2, mix(-1., dot(B, V) / max(lb, 1e-4), fb));
      }
      float a1 = n + clamp(acos(clamp(h1, -1., 1.)) - n, -1.5707963, 1.5707963), a2 = n + clamp(-acos(clamp(h2, -1., 1.)) - n, -1.5707963, 1.5707963);
      suma += lp * .25 * ((-cos(2. * a1 - n) + cos(n) + 2. * a1 * sin(n)) + (-cos(2. * a2 - n) + cos(n) + 2. * a2 * sin(n)));
    }
    float ao = clamp(suma / float(D), 0., 1.);
    sal = vec4(isnan(ao) ? 1. : ao, -z, 0., 1.);
  }`;

const SUAVIZA = /* glsl */`uniform sampler2D tAO; uniform vec2 uPx;
  void main(){ vec2 c = texture(tAO, v).rg; float s = 0., w = 0.;
    for (int j = -2; j < 2; j++) for (int i = -2; i < 2; i++) { vec2 q = textureLod(tAO, v + (vec2(i, j) + .5) * uPx, 0.).rg; float k = max(0., 1. - abs(q.g - c.g) / (.03 * c.g + .02)) + 1e-4; s += q.r * k; w += k; }
    sal = vec4(s / w, c.g, 0., 1.); }`;

const REDUCE = /* glsl */`uniform sampler2D tA; uniform vec2 uPx; uniform float uPrimera;
  vec3 m(vec2 o){ vec3 c = min(textureLod(tA, v + o * uPx, 0.).rgb, vec3(24.)); return uPrimera > .5 ? c / (1. + max(c.r, max(c.g, c.b))) : c; }
  void main(){ vec3 c = m(vec2(0.)) * .125 + (m(vec2(-1., 1.)) + m(vec2(1.)) + m(vec2(-1.)) + m(vec2(1., -1.))) * .125
      + (m(vec2(-2., 2.)) + m(vec2(2.)) + m(vec2(-2.)) + m(vec2(2., -2.))) * .03125 + (m(vec2(0., 2.)) + m(vec2(2., 0.)) + m(vec2(-2., 0.)) + m(vec2(0., -2.))) * .0625;
    if (uPrimera > .5) c /= max(1e-3, 1. - max(c.r, max(c.g, c.b))); sal = vec4(max(c, vec3(0.)), 1.); }`;
const CRECE = /* glsl */`uniform sampler2D tA, tB; uniform vec2 uPx;
  void main(){ vec3 c = vec3(0.); for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) c += textureLod(tB, v + vec2(i, j) * uPx, 0.).rgb * (i == 0 ? 2. : 1.) * (j == 0 ? 2. : 1.);
    sal = vec4(mix(textureLod(tA, v, 0.).rgb, c / 16., .62), 1.); }`;

// Fotómetro: promedio logarítmico de la imagen (pesa más el centro), que persigue a su valor con calma
const MIDE = /* glsl */`uniform sampler2D tA, tAntes; uniform float uBase, uPaso, uMax;
  void main(){ float s = 0., w = 0.;
    for (int j = 0; j < 9; j++) for (int i = 0; i < 12; i++) { vec2 q = (vec2(i, j) + .5) / vec2(12., 9.); float l = dot(textureLod(tA, q, 0.).rgb, vec3(.2126, .7152, .0722)) * uBase, k = 1.25 - length((q - vec2(.5, .42)) * vec2(1.2, 1.)); s += log2(clamp(l, .004, 1.6)) * k; w += k; }
    float f = clamp(pow(.40 / exp2(s / w), .72), .8, uMax), a = texelFetch(tAntes, ivec2(0), 0).r;
    sal = vec4(a > .01 ? mix(a, f, uPaso) : f, 0., 0., 1.); }`;

const FINAL = /* glsl */`${FONDO}
  uniform sampler2D tLuz, tAO, tHalo, tFoto; uniform vec2 uPxAO; uniform float uAO, uHalo, uVer, uT, uSat, uPunch, uVivo; uniform vec3 uBalance;
  #include <tonemapping_pars_fragment>
  vec3 srgb(vec3 c){ return mix(c * 12.92, 1.055 * pow(max(c, vec3(1e-5)), vec3(1. / 2.4)) - .055, step(.0031308, c)); }
  float azar(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
  void main(){
    vec3 c = textureLod(tLuz, v, 0.).rgb; float z = -z0(v);
    // la oclusión viene a media resolución: se toma del vecino que esté a la misma distancia
    float s = 0., w = 0.;
    for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) { vec2 q = textureLod(tAO, v + (vec2(i, j) - .5) * uPxAO, 0.).rg; float k = 1. / (.004 + abs(q.g - z) / max(z, .1)); s += q.r * k; w += k; }
    float ao = mix(1., s / w, smoothstep(95., 22., z) * uAO);
    if (uVer > .5) { sal = vec4(vec3(ao), 1.); return; }
    c *= texelFetch(tFoto, ivec2(0), 0).r; float brillo = dot(c, vec3(.2126, .7152, .0722)) * toneMappingExposure;
    ao = mix(ao, 1., smoothstep(.35, 1.6, brillo) * .75);                   // la luz directa casi no se ocluye
    vec3 rebote = clamp(c / max(brillo / toneMappingExposure, 1e-4), 0., 2.);  // en el rincón queda el color del rebote, no gris
    c *= mix(vec3(ao), pow(vec3(ao), 1.6 - .6 * rebote), .5);
    c = mix(c, textureLod(tHalo, v, 0.).rgb * texelFetch(tFoto, ivec2(0), 0).r, uHalo);
    vec2 o = v - .5; c *= 1. - dot(o, o) * .28;
    c = tonoIsla(c, uBalance, uVivo, uPunch, uSat); float l = dot(c, vec3(.2126, .7152, .0722));
    c = srgb(c); float g = azar(gl_FragCoord.xy + fract(uT) * 61.) - .5; c += g * (.010 * (1. - l) + 1. / 255.);
    sal = vec4(c, 1.);
  }`;

export class Revelado {
  constructor(renderer, camara, q) {
    instalaTono();                                              // tonoIsla() vive en tono.js
    this.r = renderer; this.cam = camara;
    this.escena = new THREE.Scene(); this.lente = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
    this.tri = new THREE.Mesh(g); this.tri.frustumCulled = false; this.escena.add(this.tri);
    const u = v => ({ value: v }), par = () => ({ tFondo: u(null), uP: u(new THREE.Vector4()), uLente: u(new THREE.Vector2()), uInv: u(0) });
    this.ao = pasada({ ...par(), uPx: u(new THREE.Vector2()), uRadio: u(1.1), uTope: u(0.16) }, OCLUSION);
    this.suaviza = pasada({ tAO: u(null), uPx: u(new THREE.Vector2()) }, SUAVIZA);
    this.reduce = pasada({ tA: u(null), uPx: u(new THREE.Vector2()), uPrimera: u(0) }, REDUCE);
    this.crece = pasada({ tA: u(null), tB: u(null), uPx: u(new THREE.Vector2()) }, CRECE);
    this.foto = pasada({ tA: u(null), tAntes: u(null), uBase: u(1), uPaso: u(1), uMax: u(3) }, MIDE); this.rapido = q.has('captura');
    const pto = () => new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false });
    this.f1 = pto(); this.f2 = pto();
    this.final = pasada({ ...par(), tLuz: u(null), tAO: u(null), tHalo: u(null), tFoto: u(null), uPxAO: u(new THREE.Vector2()), uAO: u(1), uHalo: u(0.045), uVer: u(q.get('ver') === 'oclusion' ? 1 : 0), uT: u(0), uSat: u(1.22), uPunch: u(1.18), uVivo: u(1.15), uBalance: u(new THREE.Vector3(1, 1, 1)), toneMappingExposure: u(1) }, FINAL);
    this.tam = new THREE.Vector2(); this.mide();
  }

  mide() {
    const t = this.r.getDrawingBufferSize(new THREE.Vector2());
    if (t.equals(this.tam) || !t.x || !t.y) return;
    this.tam.copy(t); this.suelta();
    const blanco = (w, h, extra) => new THREE.WebGLRenderTarget(Math.max(1, w | 0), Math.max(1, h | 0), { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, generateMipmaps: false, ...extra });
    const fondo = new THREE.DepthTexture(t.x, t.y, THREE.FloatType); fondo.minFilter = fondo.magFilter = THREE.NearestFilter;
    this.luz = blanco(t.x, t.y, { depthBuffer: true, depthTexture: fondo, samples: this.r.getPixelRatio() > 1.4 ? 2 : 4 });
    this.a1 = blanco(t.x / 2, t.y / 2, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); this.a2 = this.a1.clone();
    this.baja = []; this.sube = [];
    for (let k = 1; k <= 6; k++) { const w = t.x >> k, h = t.y >> k; if (Math.min(w, h) < 6) break; this.baja.push(blanco(w, h)); this.sube.push(blanco(w, h)); }
  }
  suelta() { if (!this.luz) return; this.luz.depthTexture.dispose(); for (const x of [this.luz, this.a1, this.a2, ...this.baja, ...this.sube]) x.dispose(); }

  /** Compila los programas de `que` (sin detener el cuadro) tal como los pedirá dibuja(): con el mismo destino. */
  compila(que, camara, escena) { const r = this.r, antes = r.getRenderTarget(); r.setRenderTarget(this.luz); const p = r.compileAsync(que, camara, escena); r.setRenderTarget(antes); return p; }

  pasa(mat, destino) { this.tri.material = mat; this.r.setRenderTarget(destino); this.r.render(this.escena, this.lente); }

  /** Dibuja el mundo y lo revela en pantalla. */
  dibuja(escena, camara, amb, t, dt = 1 / 60) {
    const r = this.r; this.mide();
    const sombra = r.shadowMap.autoUpdate;
    r.setRenderTarget(this.luz); r.clear(); r.render(escena, camara);
    r.shadowMap.autoUpdate = false;
    const P = camara.projectionMatrix.elements, inv = camara.reversedDepth ? 1 : 0;
    for (const m of [this.ao, this.final]) { const U = m.uniforms; U.tFondo.value = this.luz.depthTexture; U.uP.value.set(P[0], P[5], P[10], P[14]); U.uLente.value.set(1 / P[0], 1 / P[5]); U.uInv.value = inv; }
    this.ao.uniforms.uPx.value.set(1 / this.tam.x, 1 / this.tam.y); this.pasa(this.ao, this.a1);
    this.suaviza.uniforms.tAO.value = this.a1.texture; this.suaviza.uniforms.uPx.value.set(1 / this.a1.width, 1 / this.a1.height); this.pasa(this.suaviza, this.a2);
    let previo = this.luz;
    this.baja.forEach((b, k) => { const U = this.reduce.uniforms; U.tA.value = previo.texture; U.uPx.value.set(1 / previo.width, 1 / previo.height); U.uPrimera.value = k === 0 ? 1 : 0; this.pasa(this.reduce, b); previo = b; });
    for (let k = this.baja.length - 2; k >= 0; k--) { const U = this.crece.uniforms; U.tA.value = this.baja[k].texture; U.tB.value = previo.texture; U.uPx.value.set(1 / previo.width, 1 / previo.height); this.pasa(this.crece, this.sube[k]); previo = this.sube[k]; }
    const base = r.toneMappingExposure * (amb.revelado?.exposicion ?? 1.5) * (amb.revelado?.agua ? 0.62 : 1), M = this.foto.uniforms;
    M.tA.value = this.baja[Math.min(4, this.baja.length - 1)].texture; M.tAntes.value = this.f1.texture; M.uBase.value = base; M.uMax.value = THREE.MathUtils.lerp(amb.revelado?.abre ?? 2.5, 1, amb.revelado?.encierro || 0); M.uPaso.value = this.rapido ? 0.7 : 1 - Math.exp(-dt * 1.5);
    this.pasa(this.foto, this.f2); [this.f1, this.f2] = [this.f2, this.f1];
    const F = this.final.uniforms; F.tFoto.value = this.f1.texture;
    F.tLuz.value = this.luz.texture; F.tAO.value = this.a2.texture; F.uPxAO.value.set(1 / this.a2.width, 1 / this.a2.height); F.tHalo.value = previo.texture;
    F.toneMappingExposure.value = base * (1 + 0.42 * (amb.bajoTecho || 0)); F.uT.value = t;
    if (amb.revelado) { F.uBalance.value.copy(amb.revelado.balance); F.uHalo.value = amb.revelado.halo; F.uSat.value = amb.revelado.sat; F.uPunch.value = amb.revelado.punch; F.uVivo.value = amb.revelado.vivo ?? 1.15; }
    this.pasa(this.final, null);
    r.shadowMap.autoUpdate = sombra;
  }
}
