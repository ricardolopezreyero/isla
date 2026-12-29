// RLR · Isla La Encantada — Ricardo López Reyero
// Enjambre: TODAS las plantas de la isla —más de setenta especies, unas noventa y cinco mil matas— en tres llamadas de dibujo.
// Antes cada forma de cada especie era una llamada (y otra para su sombra), se dibujaba completa aunque quedara a la espalda, y la
// selva de lejos era una malla horneada por cada bloque de 200 metros (una llamada y varios megas por bloque).
// Aquí las mallas de todas las especies viven juntas en una textura de la gráfica, partidas en paquetes de pocas hojas, y se arma
// una lista de «este paquete de esta planta». Con eso:
//   · agregar una especie NO agrega llamadas: sólo ocupa un lugar más en la textura;
//   · lo que no cae en la vista ni se manda;
//   · se dibuja de lo cercano a lo lejano: la hoja de adelante tapa a la de atrás antes de pintarla (es lo que más pesa en la selva);
//   · cada especie tiene cinco detalles —cerca, medio y tres siluetas— y de uno a otro se pasa disolviéndose, sin brinco.
// Quién crece dónde lo decide capa_vegetacion.js; cómo es cada especie, flora.js y especies.js; con qué se arman, malla.js.
import * as THREE from 'three';

export const ANCHO_L = 1024; const ANCHO = 2048, ANCHO_P = 1024;          // lados de las texturas: mallas, plantas y listas
const PISOS = 96;                                            // escalones de distancia para dibujar de cerca a lejos
const CELDA = 64;                                            // metros de cada parcela de la selva lejana: se ve o no se ve completa
export const NORMAL = 0, CHICA = 1, TAPIZ = 2;               // cómo se desvanece una planta: disuelta · encogida en su orilla · encogida en la del tapiz
export const DETALLES = ['cerca', 'medio', 'lejos', 'lejana', 'minima'];

/** Lo que el sombreador de vértices necesita para reconstruir una hoja. `sombra`: la versión del mapa de sombras. */
export const VERTICE_ENJAMBRE = sombra => `
  uniform highp usampler2D tVert, tCuad, tLista; uniform highp sampler2D tPlanta; uniform vec4 uFunde; uniform vec3 uOjo;
  ${sombra ? '' : 'varying vec4 vCorteza; varying float vFunde;'}
  vec3 eNormal, eColor, eMundo; vec2 eUv; vec4 eCorteza;
  void leeEnjambre() {
    int par = gl_InstanceID >> 1; uvec4 dos = texelFetch(tLista, ivec2(par % ${ANCHO_L}, par / ${ANCHO_L}), 0); uvec2 orden = (gl_InstanceID & 1) == 0 ? dos.xy : dos.zw;
    int cuantos = int(orden.x >> 26u) + 1, cual = gl_VertexID >> 2; bool hay = cual < cuantos;
    uint q = (orden.x & 0x3ffffffu) + uint(hay ? cual : 0); uvec4 c4 = texelFetch(tCuad, ivec2(int(q % ${ANCHO}u), int(q / ${ANCHO}u)), 0);
    int esq = gl_VertexID & 3; uint v = esq == 0 ? c4.x : esq == 1 ? c4.y : esq == 2 ? c4.z : c4.w;
    ivec2 pv = ivec2(int(v % ${ANCHO / 2}u) * 2, int(v / ${ANCHO / 2}u)); uvec4 A = texelFetch(tVert, pv, 0), B = texelFetch(tVert, pv + ivec2(1, 0), 0);
    int pl = int(orden.y & 0xfffffu), et = int(orden.y >> 28u); ivec2 pp = ivec2((pl % ${ANCHO_P / 2}) * 2, pl / ${ANCHO_P / 2}); vec4 P0 = texelFetch(tPlanta, pp, 0), P1 = texelFetch(tPlanta, pp + ivec2(1, 0), 0);
    vec3 p = uintBitsToFloat(A.xyz); float viento = float(A.w & 4095u) / 1023.0; uint clase = (A.w >> 12u) & 15u, mac = (A.w >> 16u) & 3u;
    eUv = unpackUnorm2x16(B.x) * 2.0; eCorteza = vec4(unpackHalf2x16(B.y), float(clase), float(mac) * 0.5);
    vec3 n = vec3(float(B.z & 1023u), float((B.z >> 10u) & 1023u), float((B.z >> 20u) & 1023u)) / 511.5 - 1.0;
    float tinte = P1.z; vec3 tn = vec3(mod(tinte, 256.0), mod(floor(tinte / 256.0), 256.0), floor(tinte / 65536.0)) / 128.0;
    eColor = vec3(float(B.w & 2047u) / 2047.0, float((B.w >> 11u) & 2047u) / 2047.0, float(B.w >> 22u) / 1023.0) * 4.0 * tn;
    float tipo = mod(P1.w, 4.0), D = floor(P1.w / 4.0), dist = distance(uOjo.xz, P0.xz);
    // Viento: el árbol se inclina con la racha, la rama se mece y cada hoja tiembla por su cuenta (la selva lejana no lo lleva)
    if (viento > 0.0) {
      float fase = P0.x * 0.11 + P0.z * 0.13, w1 = sin(uT * 1.1 + fase + p.y * 0.15), w2 = sin(uT * 2.7 + fase * 1.7 + p.x * 0.8 + p.z * 0.6), w3 = sin(uT * 6.1 + p.x * 3.7 + p.y * 2.9 + fase);
      p += viento * vec3(w1 * 0.15 + w2 * 0.045 + w3 * 0.010, w2 * 0.03 + w3 * 0.010, w1 * 0.085 - w2 * 0.04 + w3 * 0.008);
    }
    float s = tipo > 1.5 ? 1.0 - smoothstep(uEncT.x, uEncT.y, dist) : tipo > 0.5 ? 1.0 - smoothstep(uEnc.x, uEnc.y, dist) : 1.0;
    float orilla = smoothstep(uFunde.x, uFunde.y, dist); if (et == 3) s = orilla <= 0.0 ? 0.0 : 1.0;           // la silueta aparece justo donde se disuelve la planta de cerca
    float cg = cos(P0.w), sg = sin(P0.w); p *= vec3(P1.x, P1.y, P1.x) * s;
    eMundo = P0.xyz + (hay ? vec3(p.x * cg + p.z * sg, p.y, -p.x * sg + p.z * cg) : vec3(0.0));
    eNormal = vec3(n.x * cg + n.z * sg, n.y, -n.x * sg + n.z * cg);
    ${sombra ? '' : `float f = smoothstep(D * (1.0 - uFunde.z), D * (1.0 + uFunde.z), dist);
    // Cuánto se ve este detalle (0 a 1). Mientras uno se va, el otro ya está completo: la planta nunca queda a medias.
    float o2 = orilla * 2.0; vFunde = et == 1 ? min(1.0, 2.0 - 2.0 * f) : et == 2 ? min(1.0, 2.0 * f) : 1.0;
    if (et == 3) vFunde = min(1.0, o2); else if (tipo < 0.5) vFunde = min(vFunde, 2.0 - o2);
    vCorteza = eCorteza;`}
  }`;

const _m = new THREE.Matrix4(), _f = new THREE.Frustum(), _aHalf = new Float32Array(1), _comoInt = new Uint32Array(_aHalf.buffer);
const texEntera = (datos, ancho, alto) => { const t = new THREE.DataTexture(datos, ancho, alto, THREE.RGBAIntegerFormat, THREE.UnsignedIntType); t.internalFormat = 'RGBA32UI'; t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; return t; };
const bits = v => { _aHalf[0] = v; return _comoInt[0]; };
const lim = (v, a, b) => v < a ? a : v > b ? b : v;

/** Junta los triángulos de una malla de dos en dos: la gráfica recibe cuadros (un triángulo suelto es un cuadro con dos esquinas iguales). */
function enCuadros(i) {
  const q = [];
  for (let k = 0; k < i.length;) {
    const a = i[k], b = i[k + 1], c = i[k + 2];
    if (k + 5 < i.length && i[k + 3] === a && i[k + 4] === c) { q.push(a, b, c, i[k + 5]); k += 6; } else { q.push(a, b, c, c); k += 3; }
  }
  return q;
}

/** Una lista de paquetes en su textura. Sólo viajan a la gráfica los renglones que se usan; los avisos se reciclan para no crear nada por cuadro. */
export class Lista {
  constructor(filas) {
    this.d = new Uint32Array(ANCHO_L * filas * 4); this.n = 0; this.tope = ANCHO_L * filas * 2; this.tex = texEntera(this.d, ANCHO_L, filas); this.puesta = false; this.tex.onUpdate = () => { this.puesta = true; };
    this.avisos = Array.from({ length: filas }, (_, f) => ({ start: f * ANCHO_L * 4, count: ANCHO_L * 4 }));
  }
  sube() {
    if (this.puesta) { const l = this.tex.updateRanges; l.length = 0; for (let f = 0, k = Math.ceil(this.n / (ANCHO_L * 2)); f < k; f++) { this.avisos[f].count = ANCHO_L * 4; l.push(this.avisos[f]); } if (!l.length) return; }
    this.tex.needsUpdate = true;
  }
}

export class Enjambre {
  /**
   * `formas`: [{ mallas: [cerca, medio, lejos, lejana, minima], alto, copa, cambia, sombra, sombraSuelta }] — mallas crudas (ver Malla), medidas para saber
   * si se ven, a cuántos metros pasa de «cerca» a «medio» y si hace sombra sembrada o suelta. `fijas`: cuántas plantas no se mueven;
   * `sueltas`: lugares para las que se siembran al caminar. `camara`: la del visitante. `lejos`: metros de cada silueta [completa, ligera].
   */
  constructor({ formas, fijas, sueltas, material, sombra, uniformes, camara, lejos = [130, 460], escalaD = 1 }) {
    this.formas = formas; this.fijas = fijas; this.base = Math.ceil(fijas / (ANCHO_P / 2)) * (ANCHO_P / 2); this.mitad = Math.ceil(sueltas / ANCHO_P) * (ANCHO_P / 2); this.total = this.base + this.mitad * 2; this.camara = camara; this.lejos = lejos; this.escalaD = escalaD;
    // Mallas de todas las especies, una tras otra (la misma malla prestada a dos formas se guarda una vez)
    let nv = 0, nq = 0; const partes = [], ya = new Map();
    for (const f of formas) {
      f.tramos = f.mallas.map(M => { if (!M) return null; let t = ya.get(M); if (!t) { const q = enCuadros(M.i); ya.set(M, t = { q0: nq, n: q.length / 4 }); partes.push([M, q, nv, nq]); nv += M.p.length / 3; nq += q.length / 4; } return t; });
      f.tramos[1] ||= f.tramos[0]; f.mallas = null;
    }
    const V = new Uint32Array(ANCHO * Math.ceil(nv * 2 / ANCHO) * 4), C = new Uint32Array(ANCHO * Math.ceil(nq / ANCHO) * 4);
    for (const [M, q, v0, q0] of partes) {
      for (let v = 0, n = M.p.length / 3; v < n; v++) {
        const o = (v0 + v) * 8, a = v * 3, b = v * 4;
        V[o] = bits(M.p[a]); V[o + 1] = bits(M.p[a + 1]); V[o + 2] = bits(M.p[a + 2]);
        V[o + 3] = lim(Math.round(M.v[v] * 1023), 0, 4095) | M.k[b + 2] << 12 | Math.round(M.k[b + 3] * 2) << 16;
        V[o + 4] = (lim(Math.round(M.u[v * 2] * 32767.5), 0, 65535) | lim(Math.round(M.u[v * 2 + 1] * 32767.5), 0, 65535) << 16) >>> 0;
        V[o + 5] = (THREE.DataUtils.toHalfFloat(M.k[b]) | THREE.DataUtils.toHalfFloat(M.k[b + 1]) << 16) >>> 0;
        V[o + 6] = (Math.round(M.n[a] * 511 + 511.5) | Math.round(M.n[a + 1] * 511 + 511.5) << 10 | Math.round(M.n[a + 2] * 511 + 511.5) << 20) >>> 0;
        V[o + 7] = (lim(Math.round(M.c[a] / 4 * 2047), 0, 2047) | lim(Math.round(M.c[a + 1] / 4 * 2047), 0, 2047) << 11 | lim(Math.round(M.c[a + 2] / 4 * 1023), 0, 1023) << 22) >>> 0;
      }
      for (let k = 0; k < q.length; k++) C[q0 * 4 + k] = q[k] + v0;
    }
    this.cuadros = nq;
    // Plantas: dónde está cada una (para la gráfica) y lo que hace falta para decidir si se ve (para el procesador)
    const n = this.total; this.P = new Float32Array(ANCHO_P * Math.ceil(n * 2 / ANCHO_P) * 4);
    this.x = new Float32Array(n); this.y = new Float32Array(n); this.z = new Float32Array(n); this.r = new Float32Array(n); this.d = new Float32Array(n); this.f = new Uint16Array(n); this.t = new Uint8Array(n);
    this.texV = texEntera(V, ANCHO, V.length / 4 / ANCHO); this.texC = texEntera(C, ANCHO, C.length / 4 / ANCHO);
    this.texP = new THREE.DataTexture(this.P, ANCHO_P, this.P.length / 4 / ANCHO_P, THREE.RGBAFormat, THREE.FloatType); this.texP.needsUpdate = true; this.subida = false; this.texP.onUpdate = () => { this.subida = true; };
    this.memoria = V.byteLength + C.byteLength + this.P.byteLength;
    // Quiénes están cerca: las fijas las pone la capa cuando el caminante avanza; las sueltas, cada siembra
    this.cercanas = new Uint32Array(24000); this.nc = 0; this.tandas = [{ de: this.base, n: 0 }, { de: this.base + this.mitad, n: 0 }]; this.version = 0;
    this.avisosP = Array.from({ length: this.mitad * 4 / ANCHO_P }, () => ({ start: 0, count: 0 }));
    this.orden = new Uint32Array(40000); this.cual = new Uint32Array(40000); this.piso = new Uint8Array(40000); this.suma = new Uint32Array(PISOS + 1);
    this.radio = 80; this.enc = [30, 20]; this.funde = 0.09; this.vistas = 0; this.dibujadas = 0; this.celdas = [];
    Object.assign(uniformes, { uFunde: { value: new THREE.Vector4(74, 79, this.funde, 0) }, uOjo: { value: new THREE.Vector3() } }); this.U = uniformes;
    this.material = material; this.sombra = sombra; this.pases = {}; this.grupo = new THREE.Group(); this.grupo.name = 'enjambre'; this.mallas = [];
    this._malla('plantas', 64); this._malla('hojas', 8);
  }
  /** Cada quien que mira (el visitante, el sol, un espejo) lleva sus propias listas: así no se vuelven a armar si nada cambió. */
  _pase(quien) { return this.pases[quien] ||= { vp: new Float32Array(17), listas: [new Lista(4), new Lista(quien === 'espejo' ? 8 : 14), new Lista(this.filasLejos || 1)], ojo: new Float32Array(8), veces: -1 }; }
  _malla(nombre, lado) {
    const k = this.mallas.length, g = new THREE.InstancedBufferGeometry(), idx = new Uint16Array(lado * 6); for (let q = 0; q < lado; q++) idx.set([q * 4, q * 4 + 1, q * 4 + 2, q * 4, q * 4 + 2, q * 4 + 3], q * 6);
    const vacio = new THREE.BufferAttribute(new Float32Array(lado * 12), 3); g.setAttribute('position', vacio); g.setAttribute('normal', vacio); g.setIndex(new THREE.BufferAttribute(idx, 1));      // vacíos: la hoja se lee de la textura, pero sin «normal» three la pintaría facetada
    g.instanceCount = 0; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
    const u = () => ({ tVert: { value: this.texV }, tCuad: { value: this.texC }, tPlanta: { value: this.texP }, tLista: { value: this._pase('ojos').listas[k].tex } }), uC = u(), uS = u(), lejana = k === 2;
    const m = new THREE.Mesh(g, this.material(uC)); m.customDepthMaterial = this.sombra(uS); m.name = 'enjambre:' + nombre; m.frustumCulled = false; m.castShadow = m.receiveShadow = true; m.raycast = () => {}; m.matrixAutoUpdate = false; m.renderOrder = lejana ? 0 : -1;
    const arma = (quien, camara, color, uso) => { const p = this._pase(quien); if (lejana) this._armaLejos(p, camara, color); else this._arma(p, camara, color); uso.tLista.value = p.listas[k].tex; g.instanceCount = p.listas[k].n; };
    m.onBeforeRender = (r, e, camara) => arma(camara === this.camara ? 'ojos' : 'espejo', camara, true, uC);
    m.onBeforeShadow = (r, o, c, camara) => arma('sol', camara, false, uS);
    this.grupo.add(m); this.mallas.push(m);
  }

  /** Pone la planta `i`: su forma, dónde, su giro, su talla (ancho y alto) y su tinte. */
  pon(i, forma, x, y, z, giro, sx, sy, tr, tg, tb, tipo) {
    const F = this.formas[forma], o = i * 8, P = this.P, D = Math.max(1, Math.round((F.cambia ?? 26) * this.escalaD));
    P[o] = x; P[o + 1] = y; P[o + 2] = z; P[o + 3] = giro; P[o + 4] = sx; P[o + 5] = sy; P[o + 6] = lim(Math.round(tr * 128), 0, 255) + lim(Math.round(tg * 128), 0, 255) * 256 + lim(Math.round(tb * 128), 0, 255) * 65536; P[o + 7] = D * 4 + tipo;
    const h = F.alto * sy * 0.5; this.x[i] = x; this.y[i] = y + h; this.z[i] = z; this.r[i] = Math.hypot(h, F.copa * sx) + 0.4; this.d[i] = D; this.f[i] = forma; this.t[i] = tipo;
  }
  /** Las sueltas `k` (0 matorral, 1 tapiz) se vuelven a sembrar: empieza, suelta… y listo. */
  empieza(k) { this.tandas[k].n = 0; }
  suelta(k, forma, x, y, z, giro, sx, sy, r, g, b, tipo) { const t = this.tandas[k]; if (t.n >= this.mitad) return; this.pon(t.de + t.n++, forma, x, y, z, giro, sx, sy, r, g, b, tipo); }
  listo(k) {
    const t = this.tandas[k], filas = Math.ceil(t.n / (ANCHO_P / 2)), f0 = t.de / (ANCHO_P / 2), l = this.texP.updateRanges;
    if (this.subida) for (let j = 0; j < filas; j++) { const a = this.avisosP[k * this.mitad * 2 / ANCHO_P + j]; a.start = (f0 + j) * ANCHO_P * 4; a.count = ANCHO_P * 4; if (!l.includes(a)) l.push(a); }      // sólo viajan los renglones que cambiaron
    if (filas || !this.subida) this.texP.needsUpdate = true; this.version++;
  }

  /** La isla de lejos: reparte las plantas fijas en parcelas, cada una con sus paquetes ya listos en tres detalles. `mata(i)`: ¿se deja de ver a media distancia? */
  reparte(mata) {
    const mapa = new Map();
    for (let i = 0; i < this.fijas; i++) {
      const F = this.formas[this.f[i]]; if (!F.tramos[2]) continue;
      const a = Math.floor(this.x[i] / CELDA), b = Math.floor(this.z[i] / CELDA), k = a * 4096 + b; let c = mapa.get(k); if (!c) mapa.set(k, c = { x: (a + 0.5) * CELDA, z: (b + 0.5) * CELDA, y0: 1e9, y1: -1e9, l: [[], [], []], hacen: [] });
      c.y0 = Math.min(c.y0, this.y[i] - F.alto * 0.6); c.y1 = Math.max(c.y1, this.y[i] + F.alto * 0.6);
      for (let d = 0; d < 3; d++) { const T = F.tramos[2 + d]; if (!T || (d === 2 && mata(i))) continue; for (let q = T.q0, faltan = T.n; faltan > 0; q += 4, faltan -= 4) { const w = (q | Math.min(3, faltan - 1) << 26) >>> 0, y = (i | 3 << 28) >>> 0; c.l[d].push(w, y); if (d === 1 && F.sombra) c.hacen.push(w, y); } }
    }
    let max = 0; this.celdas = [...mapa.values()].map(c => { max += Math.max(c.l[1].length, c.l[2].length) / 2; return { x: c.x, z: c.z, y: (c.y0 + c.y1) / 2, r: Math.hypot(CELDA * 0.71 + 7, (c.y1 - c.y0) / 2 + 2), l: c.l.map(l => new Uint32Array(l)), hacen: new Uint32Array(c.hacen), d: 0 }; });
    this.memoria += this.celdas.reduce((s, c) => s + c.l[0].byteLength + c.l[1].byteLength + c.l[2].byteLength + c.hacen.byteLength, 0);
    this.filasLejos = Math.min(120, Math.ceil(max / (ANCHO_L * 2)) + 4); this.vistasLejos = []; for (const p of Object.values(this.pases)) p.listas[2] = new Lista(this.filasLejos);
    this._malla('lejos', 4);
  }

  /** Arma la lista de la selva lejana. Se arma con holgura (un poco más ancha que la vista), así que sirve para varios cuadros: sólo se rehace al girar 5° o avanzar 5 m. */
  _armaLejos(p, camara, color) {
    const e = camara.matrixWorld.elements, o = p.ojo, dx = -e[8], dy = -e[9], dz = -e[10], pr = camara.projectionMatrix.elements[0] + camara.projectionMatrix.elements[5], F = this.U.uFunde.value.x, L = p.listas[2];
    if (p.veces === 1 && dx * o[3] + dy * o[4] + dz * o[5] > 0.9962 && (e[12] - o[0]) ** 2 + (e[13] - o[1]) ** 2 + (e[14] - o[2]) ** 2 < 25 && Math.abs(pr - o[6]) < 1e-3 && Math.abs(F - o[7]) < 0.6) return;
    o[0] = e[12]; o[1] = e[13]; o[2] = e[14]; o[3] = dx; o[4] = dy; o[5] = dz; o[6] = pr; o[7] = F; p.veces = 1;
    _f.setFromProjectionMatrix(_m.multiplyMatrices(camara.projectionMatrix, camara.matrixWorldInverse), camara.coordinateSystem, camara.reversedDepth);
    const ojo = this.U.uOjo.value, pl = _f.planes, ven = this.vistasLejos; let n = 0;
    for (const c of this.celdas) {
      const d2 = (c.x - ojo.x) ** 2 + (c.z - ojo.z) ** 2, d = Math.sqrt(d2 + (c.y - ojo.y) ** 2); if (Math.sqrt(d2) + CELDA * 0.71 < F) continue;            // toda ella está dentro de lo que se dibuja de cerca
      if (!color && d > 200) continue; const holgura = c.r + (color ? 6 + d * 0.1 : 6); let ve = true;
      for (let q = 0; q < 4; q++) { const N = pl[q].normal; if (N.x * c.x + N.y * c.y + N.z * c.z + pl[q].constant < -holgura) { ve = false; break; } }
      if (ve) { c.d = d - CELDA * 0.7; c.dp = Math.sqrt(d2 + ((c.y - ojo.y) * 3) ** 2) - CELDA * 0.7; ven[n++] = c; }
    }
    ven.length = n; ven.sort(porDistancia); let k = 0;
    for (let i = 0; i < n; i++) { const c = ven[i], l = !color ? c.hacen : c.l[c.dp < this.lejos[0] ? 0 : c.d < this.lejos[1] ? 1 : 2]; if (k + l.length > L.d.length) break; L.d.set(l, k); k += l.length; }
    L.n = k / 2; L.sube();
  }

  /** Arma la lista de lo cercano: lo que se ve, con su detalle, de cerca a lejos. Si nada cambió desde la anterior, sirve la que hay. */
  _arma(p, camara, color) {
    const vp = _m.multiplyMatrices(camara.projectionMatrix, camara.matrixWorldInverse).elements, a = p.vp; let igual = a[16] === this.version;
    for (let k = 0; k < 16; k++) { const v = Math.fround(vp[k]); if (a[k] !== v) { igual = false; a[k] = v; } }
    if (igual) return; a[16] = this.version;
    _f.setFromProjectionMatrix(_m, camara.coordinateSystem, camara.reversedDepth);
    const ojo = this.U.uOjo.value, cx = ojo.x, cz = ojo.z, pl = _f.planes, { x, y, z, r, d, f, t, cual, piso, suma, orden } = this, R = this.radio, b = this.funde;
    let n = 0; suma.fill(0);
    for (let g = 0; g < 3; g++) {
      const cuantas = g ? this.tandas[g - 1].n : this.nc, de = g ? this.tandas[g - 1].de : 0;
      for (let k = 0; k < cuantas; k++) {
        const i = g ? de + k : this.cercanas[k], F = this.formas[f[i]]; if (!color && !(g ? F.sombraSuelta : F.sombra)) continue;
        const dx = x[i] - cx, dz = z[i] - cz, dist = Math.sqrt(dx * dx + dz * dz); if (dist > (t[i] ? this.enc[t[i] - 1] : R)) continue;
        let ve = true; for (let q = 0; q < 4; q++) { const N = pl[q].normal; if (N.x * x[i] + N.y * y[i] + N.z * z[i] + pl[q].constant < -r[i]) { ve = false; break; } }
        if (!ve || n > 39000) continue;
        const e = Math.min(PISOS - 1, dist / R * PISOS | 0), D = d[i];
        if (!color) { cual[n] = i | (1 << 30); piso[n++] = 0; suma[0]++; continue; }                         // la sombra se conforma con el detalle medio
        if (dist < D * (1 + b)) { cual[n] = i | (dist > D * (1 - b) ? 1 << 28 : 0); piso[n++] = e; suma[e]++; }
        if (dist > D * (1 - b)) { cual[n] = i | (1 << 30) | (dist < D * (1 + b) ? 2 << 28 : 0); piso[n++] = e; suma[e]++; }
      }
    }
    for (let k = 0, s = 0; k < PISOS; k++) { const c = suma[k]; suma[k] = s; s += c; }
    for (let k = 0; k < n; k++) orden[suma[piso[k]]++] = cual[k];
    const G = p.listas[0], H = p.listas[1]; let g = 0, h = 0;
    for (let k = 0; k < n; k++) {
      const c = orden[k], T = this.formas[f[c & 0xfffff]].tramos[c >>> 30 & 1], quien = ((c & 0xfffff) | (c >>> 28 & 3) << 28) >>> 0; let q = T.q0, faltan = T.n;
      while (faltan >= 40 && g < G.tope) { const m = Math.min(64, faltan); G.d[g * 2] = (q | (m - 1) << 26) >>> 0; G.d[g * 2 + 1] = quien; g++; q += m; faltan -= m; }
      while (faltan > 0 && h < H.tope) { const m = Math.min(8, faltan); H.d[h * 2] = (q | (m - 1) << 26) >>> 0; H.d[h * 2 + 1] = quien; h++; q += m; faltan -= m; }
    }
    G.n = g; H.n = h; G.sube(); H.sube();
    if (color) { this.vistas = n; this.dibujadas = g * 64 + h * 8; }
  }
  /** Las texturas de datos no las suelta three solo: se sueltan aquí al quitar la capa. */
  desmonta() { for (const t of [this.texV, this.texC, this.texP]) t.dispose(); for (const p of Object.values(this.pases)) for (const l of p.listas) l.tex.dispose(); for (const m of this.mallas) m.customDepthMaterial.dispose(); }
}
const porDistancia = (a, b) => a.d - b.d;
