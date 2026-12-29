// RLR · Isla La Encantada — Ricardo López Reyero
// Las nubes de la isla: cúmulos blancos de base plana, torres lejanas sobre el mar, cirros muy altos y la corona que abraza el volcán.
// TODO lo que se ve se cambia en la tabla NUBES, aquí abajo; cuánto pesan, en nucleo/ajustes.js (nubes). ?nubes=0 las quita, 1 = las ligeras, 2 = las finas.
//
// Cómo se dibujan sin frenar nada: el cielo entero se guarda en una «bóveda» (una imagen de 180°) que se calcula por dentro de las nubes, rayo por rayo,
// UN PEDAZO POR CUADRO. Cuando queda completa se funde despacio sobre la anterior, y entre tanto las dos se corren con el viento y con tus pasos: por eso
// nada salta ni tiembla al girar la cámara, y pintar el cielo cuesta sólo dos lecturas por punto. La bóveda guarda cuánta luz recibe la nube, no su color:
// el color lo pone la hora al momento. De ella salen también el reflejo en el mar y la sombra que pasea por la isla.
import * as THREE from 'three';
import { D } from '../nucleo/datos.js';
import { RUIDO, TIEMPO, BOVEDA, SOMBRA, SOMBRA_VIVA, REFLEJO, LEE, CIMA } from './nubes_glsl.js';

export const NUBES = {
  base: 880,                    // altura de la panza plana (m); la cima del volcán está a 420
  celda: 2500,                  // cada cuántos metros hay lugar para un cúmulo: más chico = más nubes y más pequeñas
  alto: [260, 1500],            // lo que crece un cúmulo, de su base a la punta (m): el más chico y el más grande
  torres: [11000, 2300, 4700],  // desde qué distancia de la isla se levantan las torres, y su altura mínima y máxima (m)
  viento: [7.5, 3.0],           // hacia dónde y qué tan rápido van (m/s: este, sur)
  forma: 1.0,                   // qué tan rápido cambian de figura
  coliflor: [2050, 560, 0.51, 0.92],   // tamaño de los bultos grandes y de los finos (m) · qué tanto se llena la nube (menos = más llena) · qué tan rizada la orilla
  densidad: 0.019,              // cuánta luz tapa cada metro de nube
  sombra: 0.46,                 // qué tan oscura es su sombra en el suelo (0 = nada)
  hora: 5200,                   // cuántos metros de cielo pasan por cada hora del reloj: así cada hora tiene sus propias nubes
  isla: 0.10,                   // cuánto se abre el cielo justo encima de la isla, para que mande el sol
  multiplica: { cumulos: 1, torres: 1, cirros: 1, corona: 1 },      // más o menos de cada cosa, a todas horas
  // Por hora: cúmulos y torres (0 nada … 1 cielo lleno) · cirros · corona del volcán. Entre renglón y renglón se pasa poco a poco.
  horas: [
    // hora cúmulos torres cirros corona
    [0,    0.36,   0.45,  0.18,  0.45],
    [5,    0.40,   0.55,  0.55,  0.80],
    [7,    0.46,   0.62,  0.60,  0.95],
    [10,   0.52,   0.60,  0.30,  0.35],
    [13,   0.58,   0.66,  0.25,  0.12],
    [15.5, 0.62,   0.80,  0.35,  0.45],
    [18,   0.56,   0.85,  0.50,  0.70],
    [20,   0.50,   0.85,  0.60,  0.60],
    [22,   0.38,   0.55,  0.22,  0.45],
    [24,   0.36,   0.45,  0.18,  0.45],
  ],
};

// ── La sombra de las nubes, para todos los materiales estándar y para el mar. Una sola textura chica, ya corrida por el viento.
const blanca = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); blanca.needsUpdate = true;
/** datos: [sol.x/sol.y, sol.z/sol.y, fuerza, 1/lado] · los comparten todos los materiales, por referencia */
export const SOMBRA_NUBES = { uNubeS: { value: new Float32Array([0, 0, 0, 1 / 16000]) }, tNubeS: { value: blanca } };
export const GLSL_SOMBRA_NUBES = /* glsl */`
uniform float uNubeS[ 4 ]; uniform sampler2D tNubeS;
float sombraNube( vec3 p ) { return 1.0 - uNubeS[ 2 ] * ( 1.0 - texture2D( tNubeS, ( p.xz - vec2( uNubeS[ 0 ], uNubeS[ 1 ] ) * p.y ) * uNubeS[ 3 ] + 0.5 ).r ); }`;
/** El cielo con nubes que ve el mar: se le da el color del cielo despejado y la dirección, y devuelve lo que se refleja. */
export const REFLEJO_NUBES = { tNubeR: { value: blanca }, uNubeR: { value: 0 } };
export const GLSL_REFLEJO_NUBES = /* glsl */`
uniform sampler2D tNubeR; uniform float uNubeR;
vec3 conNubes( vec3 c, vec3 d, float cuanto ) { if ( uNubeR < 0.5 ) return c; float t = length( d.xz ) / ( 1.0 + max( d.y, 0.0 ) ); vec2 p = d.xz / max( abs( d.x ) + abs( d.z ), 1e-5 ) * min( t, 0.995 );
  vec4 n = texture2D( tNubeR, vec2( p.x - p.y, p.x + p.y ) * 0.5 + 0.5 ); return mix( c, c * ( 1.0 - n.a ) + n.rgb, cuanto ); }`;

const VERT = 'in vec3 position; out vec2 v; void main(){ v = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }';
const pasada = (uniforms, frag) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms, vertexShader: VERT, fragmentShader: 'precision highp float; precision highp int; precision highp sampler3D; in vec2 v; out vec4 sal;\n' + frag, depthTest: false, depthWrite: false, toneMapped: false, blending: THREE.NoBlending });
const u = value => ({ value }), suave = (a, b, x) => { const t = THREE.MathUtils.clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const LADO_SOMBRA = 16000, ALCANCE = 64000, TECHO = 5900, H_CORRE = 1500;      // m: cuadro de sombra · hasta dónde hay mapa del tiempo · techo de todo · altura a la que se mide el corrimiento
const _c = new THREE.Color(), _v2 = new THREE.Vector2();

export class Nubes {
  /** a = CALIDADES[…].nubes · deUna: calcula la bóveda completa en el mismo cuadro (capturas repetibles) */
  constructor(escena, renderer, a, deUna = false) {
    this.r = renderer; this.a = a; this.deUna = deUna;
    this.esc = new THREE.Scene(); this.lente = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
    this.tri = new THREE.Mesh(g); this.tri.frustumCulled = false; this.esc.add(this.tri);
    const blanco = (w, h, extra) => new THREE.WebGLRenderTarget(w, h, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, generateMipmaps: false, ...extra });
    // Dos bóvedas a la vista y una en obra. Cada una recuerda desde dónde y cuándo se calculó
    this.bov = [0, 1, 2].map(() => ({ rt: blanco(a.lado, a.lado), sombra: blanco(256, 256, { format: THREE.RedFormat }), ojo: new THREE.Vector3(), t: 0, s: 0, hora: -99, cb: new THREE.Vector2(1.02, 1) }));
    this.tiempo = blanco(a.mapa, a.mapa, { type: THREE.HalfFloatType });
    this.ruido = new THREE.WebGL3DRenderTarget(a.ruido, a.ruido, a.ruido, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, generateMipmaps: false });
    for (const k of ['wrapS', 'wrapT', 'wrapR']) this.ruido.texture[k] = THREE.RepeatWrapping;
    this.reflejo = blanco(a.reflejo, a.reflejo, { type: THREE.HalfFloatType }); this.sombraViva = blanco(256, 256, { format: THREE.RedFormat });
    this.sombraViva.texture.isRenderTargetTexture = false; this.sombraViva.texture.clone = () => this.sombraViva.texture;      // una sola para todos los materiales (three copia los uniformes de cada uno)
    REFLEJO_NUBES.tNubeR.value = this.reflejo.texture; REFLEJO_NUBES.uNubeR.value = 1; SOMBRA_NUBES.tNubeS.value = this.sombraViva.texture; SOMBRA_NUBES.uNubeS.value[3] = 1 / LADO_SOMBRA;
    const forma = { tRuido: u(this.ruido.texture), tTiempo: u(this.tiempo.texture), uCel: u(new THREE.Vector4()), uEsc: u(new THREE.Vector4()), uVaF: u(new THREE.Vector2()), uBase: u(0), uSube: u(0), uDens: u(0), uLuz: u(new THREE.Vector3(0, 1, 0)) };
    this.mR = pasada({ uCapa: u(0) }, RUIDO);
    this.mT = pasada({ uCob: u(new THREE.Vector4()), uCel: forma.uCel, uTorre: u(new THREE.Vector3()), uVa: u(new THREE.Vector2()), uReloj: u(0) }, TIEMPO);
    this.mB = pasada({ ...forma, uCB: u(new THREE.Vector2(1.02, 1)), uOjo: u(new THREE.Vector3()), uTecho: u(TECHO), uCiclo: u(0), uCirros: u(0), uVaC: u(0), uMemoria: u(0), uCorreM: u(new THREE.Vector3()), uCajaM: u(new THREE.Vector2(1.02, 1)), tAntes: u(null) }, BOVEDA({ pasos: a.pasos, luz: a.pasosSol, fino: a.paso, largo: a.zancada }));
    this.mS = pasada({ ...forma, uLado: u(LADO_SOMBRA) }, SOMBRA);
    this.lee = { tVieja: u(this.bov[0].rt.texture), tNueva: u(this.bov[1].rt.texture), uCorreV: u(new THREE.Vector4()), uCorreN: u(new THREE.Vector4()), uCaja: u(new THREE.Vector4(1.02, 1, 1.02, 1)), uColSol: u(new THREE.Color()), uColCie: u(new THREE.Color()), uBruma: u(new THREE.Color()), uHaciaSol: u(new THREE.Vector3(0, 1, 0)), uMezcla: u(1), uAlturaN: u(H_CORRE), uSuave: u(0), uPlata: u(2.4) };
    this.mRef = pasada(this.lee, REFLEJO);
    this.mSV = pasada({ tVieja: u(this.bov[0].sombra.texture), tNueva: u(this.bov[1].sombra.texture), uCorre: u(new THREE.Vector4()), uMezcla: this.lee.uMezcla }, SOMBRA_VIVA);
    this._cielo(escena); this._cima(escena);
    this.vieja = 0; this.nueva = 1; this.obra = 2; this.vivo = 0; this.hora = 0; this.k = 0; this.ciclo = 0; this.prisa = 0; this.sucio = true; this.nacio = false; this.mezcla = 1; this.pasoMezcla = 0;
    // Los programas se compilan desde ya, mientras se baja lo demás: al abrir no se espera por ellos
    const antes = renderer.getRenderTarget(), lista = new THREE.Scene(); for (const m of [this.mR, this.mT, this.mB, this.mS, this.mRef, this.mSV]) { const x = new THREE.Mesh(g, m); x.frustumCulled = false; lista.add(x); }
    renderer.setRenderTarget(this.tiempo); renderer.compileAsync(lista, this.lente).catch(() => {}); renderer.setRenderTarget(antes);
  }

  /** Lo que se ve: una esfera que lee la bóveda. */
  _cielo(escena) {
    const m = this.mC = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.BackSide, transparent: true, premultipliedAlpha: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: this.lee,
      vertexShader: /* glsl */`out vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * viewMatrix * vec4(cameraPosition + position, 1.0); }`,
      fragmentShader: /* glsl */`in vec3 vD; out vec4 sal; ${LEE}
        void main(){ vec3 d = normalize(vD); vec4 x = bovedaEn(d); if (x.b < 0.004) discard; vec4 c = colorNube(x, d); c.rgb /= max(c.a, 0.004);
          #if defined( TONE_MAPPING )
            c.rgb = toneMapping(c.rgb);       // sin revelado (calidad baja) el tono va aquí
          #endif
          sal = vec4(linearToOutputTexel(vec4(c.rgb, 1.0)).rgb * c.a, c.a); }` });
    this.malla = new THREE.Mesh(new THREE.SphereGeometry(50000, 32, 24), m); this.malla.frustumCulled = false; this.malla.renderOrder = -1; this.malla.name = 'Nubes'; escena.add(this.malla);
  }

  /** La corona del volcán: jirones que abrazan la cima. Se dibujan todos de una vez y se abren cuando te acercas. */
  _cima(escena) {
    const [e, n] = D.meta.volcan, N = this.a.cima, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    const p = new Float32Array(N * 4), q = new Float32Array(N); let s = 9173; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < N; i++) {                                         // más apretadas a sotavento: el viento las empuja contra la ladera y las arrastra del otro lado
      const cola = i > N * 0.72, a = cola ? Math.atan2(NUBES.viento[1], NUBES.viento[0]) + (r() - 0.5) * 0.9 : i / (N * 0.72) * Math.PI * 2 + r() * 0.3, d = cola ? 430 + r() * 620 : 300 + r() * 170;
      p.set([e + Math.cos(a) * d, cola ? 395 + r() * 90 : 345 + r() * 85, -n + Math.sin(a) * d, 95 + r() * 95], i * 4); q[i] = r();
    }
    g.setAttribute('aP', new THREE.InstancedBufferAttribute(p, 4)); g.setAttribute('aQ', new THREE.InstancedBufferAttribute(q, 1)); g.instanceCount = N;
    this.uCima = { tRuido: u(this.ruido.texture), tAlt: u(D.texAlturas), uLadoT: u(2 * D.meta.media + D.meta.paso), uT: u(0), uCorona: u(0), uVaCima: u(new THREE.Vector2(...NUBES.viento)), uColSol: this.lee.uColSol, uColCie: this.lee.uColCie, uBruma: this.lee.uBruma, uHaciaSol: this.lee.uHaciaSol };
    const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, premultipliedAlpha: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: this.uCima, vertexShader: CIMA.vert, fragmentShader: CIMA.frag });
    this.cima = new THREE.Mesh(g, m); this.cima.frustumCulled = false; this.cima.renderOrder = 3; this.cima.name = 'Nubes de la cima'; escena.add(this.cima);
  }

  _pasa(mat, destino, capa = 0) { this.tri.material = mat; this.r.setRenderTarget(destino, capa); this.r.render(this.esc, this.lente); }

  /** Al cambiar la hora: cuántas hay, de qué color les pega la luz, y a rehacer la bóveda. */
  fija(amb) {
    const B = this.mB.uniforms, Q = NUBES; B.uCel.value.set(Q.celda, Q.alto[0], Q.alto[1], ALCANCE); B.uEsc.value.set(...Q.coliflor); B.uBase.value = Q.base; B.uDens.value = Q.densidad; this.mT.uniforms.uTorre.value.set(...Q.torres);      // la tabla se puede mover en vivo (panel)
    const H = NUBES.horas, h = amb.hora; let i = 0; while (i < H.length - 2 && h >= H[i + 1][0]) i++; const f = (h - H[i][0]) / (H[i + 1][0] - H[i][0]), de = k => H[i][k] + (H[i + 1][k] - H[i][k]) * f;
    this.hay = { cumulos: de(1), torres: de(2), cirros: de(3), corona: de(4), pasado: h * NUBES.hora / Math.hypot(...NUBES.viento) }; const M = Q.multiplica; this.hay.cumulos *= M.cumulos; this.hay.torres *= M.torres; this.hay.cirros *= M.cirros; this.hay.corona = Math.min(1, this.hay.corona * M.corona);
    const L = this.lee, el = amb.elev, noche = suave(0.55, 0.95, amb.noche), luna = amb.noche > 0.6;
    // Luz directa: blanca de día, dorada con el sol bajo, naranja al tocar el mar y rosa cuando ya se metió y sólo la ven las nubes
    const s = L.uColSol.value.setRGB(1.0, 0.30, 0.30).lerp(_c.setRGB(1.0, 0.30, 0.09), suave(-2.5, 1.5, el)).lerp(_c.setRGB(1.0, 0.50, 0.21), suave(2, 11, el)).lerp(_c.setRGB(1.0, 0.985, 0.955), suave(9, 27, el));
    s.multiplyScalar(0.9 * suave(-5.5, -1, el) + 1.5 * suave(-1, 8, el) + 2.4 * suave(8, 26, el)); if (luna) s.setRGB(0.092, 0.118, 0.178).multiplyScalar(suave(0.6, 1, amb.noche));
    L.uColCie.value.setRGB(0.40, 0.31, 0.50).lerp(_c.copy(amb.cenit).lerp(amb.horizonte, 0.6).multiplyScalar(1.75), suave(4, 24, el)).multiplyScalar(0.35 + 0.65 * suave(-5, 6, el)); if (noche > 0) L.uColCie.value.lerp(_c.setRGB(0.010, 0.0145, 0.026), noche);
    L.uBruma.value.copy(amb.horizonte).multiplyScalar(THREE.MathUtils.lerp(0.9, 0.45, noche)); L.uHaciaSol.value.copy(amb.dirSol); L.uPlata.value = luna ? 3.2 : THREE.MathUtils.lerp(4.5, 2.4, suave(6, 24, el));
    const l = this.mB.uniforms.uLuz.value.copy(amb.dirSol); l.y = Math.max(l.y, -0.03); l.normalize();
    const S = SOMBRA_NUBES.uNubeS.value, y = Math.max(amb.dirSol.y, 0.2); S[0] = amb.dirSol.x / y; S[1] = amb.dirSol.z / y; S[2] = NUBES.sombra * suave(3, 16, luna ? 42 : el) * (luna ? 0.7 : 1);
    this.uCima.uCorona.value = this.hay.corona; this.cima.visible = this.hay.corona > 0.02;
    // Si la hora corre poquito a poco, las nubes viajan con ella y la bóveda sólo se renueva más seguido; si brinca, se rehace completa (y aprisa)
    const de0 = Math.abs(h - this.bov[this.nueva].hora); if (this.nacio && !this.deUna && de0 < 0.3) this.vivo = 40;
    else { for (const b of this.bov) { b.s = b.t + this.hay.pasado; b.hora = h; } this.sucio = true; } this.hora = h;
  }

  /** Empieza una bóveda nueva: congela el tiempo, el viento y dónde está el visitante, y calcula su mapa y su sombra. */
  _empieza(ojo, t, salto = false) {
    const b = this.bov[this.obra], vx = NUBES.viento[0], vz = NUBES.viento[1], T = this.mT.uniforms, B = this.mB.uniforms, h = this.hay; this.k = 0; this.ciclo = (this.ciclo + 1) % 64;
    const s = t + h.pasado; b.t = t; b.s = s; b.hora = this.hora; b.ojo.copy(ojo);        // s: el cielo de esta hora, corrido por el viento desde la medianoche
    const arriba = ojo.y > NUBES.base + 250; b.cb.set(arriba ? 1.43 : ojo.y > 300 ? 1.10 : 1.02, arriba ? -1 : 1);
    const ola = Math.sin(t / 340) * 0.05 + Math.sin(t / 127 + 1.7) * 0.03;                  // el cielo nunca se queda igual: se carga y se despeja un poco
    T.uCob.value.set(h.cumulos + ola, h.torres + ola, 0.80, NUBES.isla); T.uVa.value.set(vx * s, vz * s); T.uReloj.value = 5400 + s * NUBES.forma;
    B.uVaF.value.set(vx * s, vz * s); B.uSube.value = t * 0.9 * NUBES.forma; B.uCB.value.copy(b.cb); B.uOjo.value.copy(b.ojo); B.uCiclo.value = this.ciclo; B.uCirros.value = h.cirros; B.uVaC.value = vx * 5.4 * s / 1000;
    const a = this.bov[this.nueva]; B.uMemoria.value = salto || a.cb.y !== b.cb.y ? 0 : 0.5; B.tAntes.value = a.rt.texture; B.uCajaM.value.copy(a.cb); B.uCorreM.value.set(ojo.x - a.ojo.x - vx * (s - a.s), ojo.y - a.ojo.y, ojo.z - a.ojo.z - vz * (s - a.s));
    this._pasa(this.mT, this.tiempo); this._pasa(this.mS, b.sombra);
  }

  /** Calcula `n` pedazos. Devuelve true cuando la bóveda quedó completa. */
  _labra(n) {
    const g = this.a.trozos, L = this.a.lado / g, rt = this.bov[this.obra].rt; rt.scissorTest = true;
    if (n >= g * g) { rt.scissorTest = false; this._pasa(this.mB, rt); this.k = g * g; return true; }
    for (; n > 0 && this.k < g * g; n--, this.k++) { rt.scissor.set((this.k % g) * L, (this.k / g | 0) * L, L, L); this._pasa(this.mB, rt); }
    return this.k >= g * g;
  }

  actualiza(ojo, t) {
    const r = this.r, antes = r.getRenderTarget(), sombra = r.shadowMap.autoUpdate, todos = this.a.trozos ** 2, L = this.lee; r.shadowMap.autoUpdate = false;
    if (!this.nacio) this._ruido();
    const salto = this.sucio, lejos = this.nacio && ojo.distanceToSquared(this.bov[this.nueva].ojo) > 1.6e5;           // cambió la hora o brincó de lugar: se rehace aprisa
    if (!this.nacio || (salto && this.deUna)) { this.sucio = false; this._empieza(ojo, t, true); this._labra(todos); this._entrega(0); this.nacio = true; }
    else {
      if (this.k < 0 || ((salto || lejos) && !this.prisa)) { this.prisa = salto || lejos ? 1 : 0; this.sucio = false; this._empieza(ojo, t, salto || lejos); }
      this.mezcla = Math.min(1, this.mezcla + (this.pasoMezcla || 1));
      const n = this.prisa ? Math.ceil(todos / this.a.prisa) : this.vivo > 0 ? 4 : 1; if (this.vivo > 0) this.vivo--;
      if (this._labra(n)) { this._entrega(this.prisa ? 1 / 20 : n / todos); this.prisa = 0; }
    }
    // Las dos bóvedas a la vista, corridas a este instante
    const vx = NUBES.viento[0], vz = NUBES.viento[1], V = this.bov[this.vieja], N = this.bov[this.nueva], m = this.mezcla, suaveM = m * m * (3 - 2 * m);
    L.tVieja.value = V.rt.texture; L.tNueva.value = N.rt.texture; L.uCaja.value.set(V.cb.x, V.cb.y, N.cb.x, N.cb.y); L.uMezcla.value = suaveM; L.uAlturaN.value = Math.max(500, Math.abs(H_CORRE - ojo.y));
    const dV = t + this.hay.pasado - V.s, dN = t + this.hay.pasado - N.s; L.uCorreV.value.set(ojo.x - V.ojo.x - vx * dV, ojo.y - V.ojo.y, ojo.z - V.ojo.z - vz * dV, 0); L.uCorreN.value.set(ojo.x - N.ojo.x - vx * dN, ojo.y - N.ojo.y, ojo.z - N.ojo.z - vz * dN, 0);
    const S = this.mSV.uniforms, k = 1 / LADO_SOMBRA; S.tVieja.value = V.sombra.texture; S.tNueva.value = N.sombra.texture; S.uCorre.value.set(-vx * dV * k, -vz * dV * k, -vx * dN * k, -vz * dN * k);
    this._pasa(this.mSV, this.sombraViva); this._pasa(this.mRef, this.reflejo);
    r.setRenderTarget(antes); r.shadowMap.autoUpdate = sombra;
    const encima = ojo.y > NUBES.base - 40; L.uSuave.value = encima ? 1 : 0; this.mC.depthTest = !encima; this.malla.renderOrder = encima ? 4 : -1;          // volando sobre ellas, tapan el mar
    this.uCima.uT.value = t;
  }

  /** La bóveda en obra pasa a la vista; la más vieja queda libre para la siguiente. */
  _entrega(paso) { const libre = this.vieja; this.vieja = this.nueva; this.nueva = this.obra; this.obra = libre; this.k = -1; this.pasoMezcla = paso; this.mezcla = paso ? 0 : 1; }

  _ruido() { const n = this.a.ruido; for (let z = 0; z < n; z++) { this.mR.uniforms.uCapa.value = (z + 0.5) / n; this._pasa(this.mR, this.ruido, z); } }
}

/** Mete la sombra de las nubes en la luz del sol de todo material estándar. Va antes de crear materiales, junto a los techos. */
export function instalaSombraNubes() {
  const k = 'lights_fragment_begin', c = THREE.ShaderChunk[k]; if (c.includes('sombraNube')) return;
  for (const n of ['physical', 'standard']) if (THREE.ShaderLib[n]) Object.assign(THREE.ShaderLib[n].uniforms, SOMBRA_NUBES);
  THREE.ShaderChunk.envmap_physical_pars_fragment += `\n#ifdef STANDARD${GLSL_SOMBRA_NUBES}\n#endif\n`;
  const s = c.replace(/(getDirectionalLightInfo\( directionalLight, directLight \);)/, `$1
  #ifdef STANDARD
    if ( UNROLLED_LOOP_INDEX == 0 && uNubeS[ 2 ] > 0.0 ) directLight.color *= sombraNube( transpose( mat3( viewMatrix ) ) * - vViewPosition + cameraPosition );
  #endif`);
  if (!s.includes('sombraNube')) console.error('[nubes] three cambió', k); THREE.ShaderChunk[k] = s;
}
