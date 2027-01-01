// RLR · Isla La Encantada — Ricardo López Reyero
// Saca de la isla, tal como se ve en este instante, todo lo que Unreal necesita para retratarla con luz de verdad:
//   mallas   cada cosa que se dibuja, con sus vértices ya movidos por su propio programa (viento, copias, gente en su pose), medidos desde la cámara
//   planos   cuatro fotos del doble de grandes, sin luz: color, relieve, brillo + metal + distancia, y lo que se ilumina solo
//   mar      lo que se ve del agua sin su reflejo (Unreal pone el reflejo de verdad)
//   sol, hora, cámara y recortes de las hojas
// Lo usa herramientas/estudio/galeria.cjs con UNREAL=<carpeta>. antes() corre antes que la página; exporta() ya con la vista puesta.
// Los vértices salen de la tarjeta con «transform feedback»: se dibuja cada cosa como puntos y se guarda a dónde fue a dar cada uno.
const _RLR = 'Ricardo López Reyero';

/** Antes de que la página arme sus programas: todos aprenden a decir su color, su relieve y su distancia, y a entregar sus vértices. */
function antes() {
  const G = WebGL2RenderingContext.prototype, fuente = G.shaderSource, une = G.linkProgram, PROG = window.__prog = new Map();
  const plano = std => `
  #if defined( USE_ALPHATEST ) || defined( ALPHA_TO_COVERAGE )
    if ( uPlano > 0.5 && diffuseColor.a < 0.45 ) discard;
  #endif
  if ( uPlano > 0.5 ) {
    float aP = 1.0;
    #ifndef OPAQUE
      aP = diffuseColor.a;
    #endif
    vec3 vP = ${std ? 'uPlano < 1.5 ? diffuseColor.rgb : uPlano < 2.5 ? inverseTransformDirection( normal, viewMatrix ) : uPlano < 3.5 ? vec3( roughnessFactor, metalnessFactor, log2( max( vViewPosition.z, 1e-3 ) ) + 12.0 ) : totalEmissiveRadiance' : 'uPlano > 3.5 ? outgoingLight : uPlano > 2.5 ? vec3( 0.9, 0.0, 0.0 ) : uPlano > 1.5 ? vec3( 0.0, 1.0, 0.0 ) : vec3( 0.0 )'};
    gl_FragColor = vec4( vP, aP ); return;
  }
`;
  G.shaderSource = function (s, t) {
    if (this.getShaderParameter(s, this.SHADER_TYPE) === this.FRAGMENT_SHADER) {
      const i = t.search(/gl_FragColor\s*=\s*vec4\(\s*outgoingLight/);
      if (i > 0) { const m = t.search(/void\s+main\s*\(/); t = t.slice(0, m) + 'uniform float uPlano;\n' + t.slice(m, i) + plano(/totalEmissiveRadiance/.test(t) && /roughnessFactor/.test(t) && /vViewPosition/.test(t)) + t.slice(i); }
      if (/float F = 0\.02 \+ 0\.60/.test(t)) { t = t.replace('float F = 0.02 + 0.60', 'if ( uPlano < -1.5 ) { gl_FragColor = vec4( N, 1.0 ); return; } float F = ( uPlano < -0.5 ? 0.0 : 1.0 ) * 0.02 + ( uPlano < -0.5 ? 0.0 : 1.0 ) * 0.60'); const m = t.search(/void\s+main\s*\(/); t = t.slice(0, m) + 'uniform float uPlano;\n' + t.slice(m); }
    }
    return fuente.call(this, s, t);
  };
  G.linkProgram = function (p) {
    let v = ''; for (const s of this.getAttachedShaders(p) || []) if (this.getShaderParameter(s, this.SHADER_TYPE) === this.VERTEX_SHADER) v = this.getShaderSource(s);
    const def = n => new RegExp('#define\\s+' + n + '\\b').test(v), L = [['gl_Position', 4]];
    if (def('STANDARD') && !def('FLAT_SHADED')) L.push(['vNormal', 3]);
    if (def('USE_MAP')) L.push(['vMapUv', 2]);
    if (/varying vec4 vCorteza;/.test(v)) L.push(['vCorteza', 4]);
    let lista = L; for (;;) { this.transformFeedbackVaryings(p, lista.map(x => x[0]), this.INTERLEAVED_ATTRIBS); une.call(this, p); if (lista.length === 1 || this.getProgramParameter(p, this.LINK_STATUS)) break; lista = [L[0]]; }
    PROG.set(p, { lista, tam: lista.reduce((s, x) => s + x[1], 0), gl: this });
  };
}

/** Ya con la vista puesta. `sube(nombre, bytes)` manda un archivo a la carpeta de la foto. */
async function exporta(id, W, H, puerto) {
  const T = await import('three'), r = mundo.renderer, gl = r.getContext(), c = mundo.camara, raiz = mundo.raiz, PROG = window.__prog;
  const sube = async (n, d, sigue = 0) => { const x = await fetch(`http://127.0.0.1:${puerto}/${id}/${n}?${sigue ? 1 : 0}`, { method: 'POST', body: d }); if (!x.ok) throw Error('no subió ' + n); };
  const pon = v => { const a = gl.getParameter(gl.CURRENT_PROGRAM); for (const [p, q] of PROG) if (q.gl === gl && gl.isProgram(p) && gl.getProgramParameter(p, gl.LINK_STATUS)) { const u = q.u ??= gl.getUniformLocation(p, 'uPlano'); if (u) { gl.useProgram(p); gl.uniform1f(u, v); } } gl.useProgram(a); };
  c.updateMatrixWorld(true); const auto = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
  const mats = [], nMat = new Map(), fotos = new Map();
  const deMat = m => { if (nMat.has(m)) return nMat.get(m); const e = m.emissive, u = r.properties.get(m).uniforms || {}, corte = m.alphaTest > 0 || m.alphaToCoverage, x = { n: m.name || '', t: m.type, tr: !!m.transparent, corte, lado: m.side, color: m.color?.toArray(), metal: m.metalness, rug: m.roughness, op: m.opacity, luz: e ? e.toArray().map(v => v * m.emissiveIntensity) : null, mapa: null, dos: null };
    if (corte && m.map?.isTexture) { x.mapa = foto(m.map); if (u.tHojas2?.value) x.dos = foto(u.tHojas2.value); } nMat.set(m, mats.length); mats.push(x); return mats.length - 1; };
  const foto = t => { if (!fotos.has(t.source.uuid)) fotos.set(t.source.uuid, { i: fotos.size, t }); return fotos.get(t.source.uuid).i; };

  // ── Las mallas: un lente bien abierto en el mismo lugar, para que también salga lo que apenas queda afuera de la foto (da sombra y se refleja)
  const abierta = new T.PerspectiveCamera(Math.min(128, c.fov + 50), Math.max(c.aspect, 1.6), c.near, c.far); abierta.position.copy(c.position); abierta.quaternion.copy(c.quaternion); abierta.layers.mask = c.layers.mask; abierta.reversedDepth = c.reversedDepth; abierta.updateProjectionMatrix(); abierta.updateMatrixWorld(true);
  const R3 = new T.Matrix4().extractRotation(abierta.matrixWorld).elements, lista = [], partes = [], vistos = new Set(), chico = new T.WebGLRenderTarget(16, 16), directo = r.renderBufferDirect, ext = gl.getExtension('WEBGL_multi_draw'); let toca = null, tam = 0, P00 = 1, P11 = 1;
  const buf = gl.createBuffer(); let cabe = 0;
  const cap = (modo, trozos, copias, multi) => {
    if (modo !== gl.TRIANGLES || !toca) return; const q = PROG.get(gl.getParameter(gl.CURRENT_PROGRAM)); if (!q) return;
    const { geo, mat, obj, grp } = toca, clave = [obj.id, mat.id, grp?.start ?? 0].join(); if (vistos.has(clave)) return; vistos.add(clave);
    const I = geo.index?.array, prim = [], cuant = []; let nv = 0, ni = 0;
    for (const [a, n] of trozos) { let lo = a, hi = a + n - 1; if (I) { lo = 1e9; hi = -1; for (let i = a; i < a + n; i++) { const x = I[i]; if (x < lo) lo = x; if (x > hi) hi = x; } } if (n < 3) { lo = 0; hi = -1; } prim.push(lo); cuant.push(Math.max(0, hi - lo + 1)); nv += cuant.at(-1); ni += n; }
    if (!nv || !copias) return; const bytes = nv * copias * q.tam * 4; gl.bindBuffer(gl.TRANSFORM_FEEDBACK_BUFFER, buf); if (bytes > cabe) { gl.bufferData(gl.TRANSFORM_FEEDBACK_BUFFER, bytes, gl.DYNAMIC_READ); cabe = bytes; }
    gl.bindBuffer(gl.TRANSFORM_FEEDBACK_BUFFER, null); gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER, 0, buf); gl.enable(gl.RASTERIZER_DISCARD); gl.beginTransformFeedback(gl.POINTS);
    if (multi) mda.call(ext, gl.POINTS, Int32Array.from(prim), 0, Int32Array.from(cuant), 0, prim.length); else dai.call(gl, gl.POINTS, prim[0], cuant[0], copias);
    gl.endTransformFeedback(); gl.disable(gl.RASTERIZER_DISCARD); const S = new Float32Array(nv * copias * q.tam); gl.getBufferSubData(gl.TRANSFORM_FEEDBACK_BUFFER, 0, S); gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER, 0, null);
    const N = nv * copias, pos = new Float32Array(N * 3), nor = new Float32Array(N * 3), uv = new Float32Array(N * 2), k = q.tam; let on = -1, ou = -1, oc = -1, o = 0; for (const [n, t] of q.lista) { if (n === 'vNormal') on = o; if (n === 'vMapUv') ou = o; if (n === 'vCorteza') oc = o; o += t; }
    const gira = (x, y, z, D, j) => { D[j] = R3[0] * x + R3[4] * y + R3[8] * z; D[j + 1] = R3[1] * x + R3[5] * y + R3[9] * z; D[j + 2] = R3[2] * x + R3[6] * y + R3[10] * z; };
    for (let i = 0; i < N; i++) { const s = i * k; gira(S[s] / P00, S[s + 1] / P11, -S[s + 3], pos, i * 3); if (on >= 0) gira(S[s + on], S[s + on + 1], S[s + on + 2], nor, i * 3); if (ou >= 0) { uv[i * 2] = S[s + ou]; uv[i * 2 + 1] = S[s + ou + 1]; } if (oc >= 0 && S[s + oc + 2] > 0.5) uv[i * 2] = uv[i * 2 + 1] = -9; }
    const idx = new Uint32Array(ni * copias); let w = 0; for (let h = 0; h < copias; h++) { let base = h * nv; trozos.forEach(([a, n], j) => { if (cuant[j]) for (let i = a; i < a + n; i++) idx[w++] = (I ? I[i] : i) - prim[j] + base; base += cuant[j]; }); }
    lista.push({ m: deMat(mat), n: obj.name || obj.parent?.name || '', nv: N, ni: w, uv: ou >= 0, nor: on >= 0 }); partes.push(pos, nor, uv, w < idx.length ? idx.subarray(0, w) : idx);
  };
  const dai = gl.drawArraysInstanced, mda = ext?.multiDrawArraysWEBGL, de = gl.drawElements, dei = gl.drawElementsInstanced, da = gl.drawArrays, mde = ext?.multiDrawElementsWEBGL, B = t => (t === gl.UNSIGNED_INT ? 4 : t === gl.UNSIGNED_SHORT ? 2 : 1);
  r.renderBufferDirect = (cam, esc, geo, mat, obj, grp) => { toca = cam === abierta ? { geo, mat, obj, grp } : null; /* lo que pinta un espejo no cuenta: saldría al revés */ directo.call(r, cam, esc, geo, mat, obj, grp); toca = null; };
  gl.drawElements = (m, n, t, o) => cap(m, [[o / B(t), n]], 1); gl.drawElementsInstanced = (m, n, t, o, k) => cap(m, [[o / B(t), n]], k); gl.drawArrays = (m, a, n) => cap(m, [[a, n]], 1); gl.drawArraysInstanced = (m, a, n, k) => cap(m, [[a, n]], k);
  if (ext) { ext.multiDrawElementsWEBGL = (m, C, co, t, O, oo, k) => cap(m, Array.from({ length: k }, (_, i) => [O[oo + i] / B(t), C[co + i]]), 1, true); ext.multiDrawArraysWEBGL = (m, F, fo, C, co, k) => cap(m, Array.from({ length: k }, (_, i) => [F[fo + i], C[co + i]]), 1, true); }
  r.setRenderTarget(chico); r.render(raiz, c); /* arma lo que falte */ vistos.clear(); lista.length = partes.length = 0;
  const quietas = []; raiz.traverse(o => { if (o.frustumCulled) { o.frustumCulled = false; quietas.push(o); } });
  P00 = abierta.projectionMatrix.elements[0]; P11 = abierta.projectionMatrix.elements[5]; r.render(raiz, abierta);
  quietas.forEach(o => { o.frustumCulled = true; }); delete gl.drawElements; delete gl.drawElementsInstanced; delete gl.drawArrays; delete gl.drawArraysInstanced; if (ext) { ext.multiDrawElementsWEBGL = mde; ext.multiDrawArraysWEBGL = mda; } r.renderBufferDirect = directo; gl.deleteBuffer(buf); chico.dispose();
  const total = partes.reduce((s, x) => s + x.byteLength, 0); let va = 0; while (partes.length) { let b = 0, k = 0; while (k < partes.length && (k === 0 || b < 3e7)) b += partes[k++].byteLength; await sube('mallas.bin', new Blob(partes.splice(0, k)), va++); }

  // ── Los planos sin luz. Lo transparente (vidrio, agua, velos) y el cielo no salen: Unreal los hace aparte
  const quita = m => m.type === 'ShaderMaterial' || m.type === 'RawShaderMaterial' || m.isShaderMaterial || /^(vidrio(?!_oscuro|_yate)|cristal|agua_|velo|gasa|halo_|sombra_suave|bebidas_claro|utileria_vidrio|luz_degradada|luz_submarina)/.test(m.name || ''), fuera = [];
  raiz.traverse(o => { for (const m of [o.material].flat()) if (m && m.visible && quita(m)) { m.visible = false; fuera.push(m); } });
  const fondo = raiz.background, esc = mundo.escena || raiz, bruma = raiz.fog; raiz.background = null; const cc = new T.Color(), ca = r.getClearAlpha(); r.getClearColor(cc); r.setClearColor(0, 0);
  const rt = new T.WebGLRenderTarget(W * 2, H * 2, { type: T.HalfFloatType, minFilter: T.NearestFilter, magFilter: T.NearestFilter });
  const lee = async (n, t) => { const F = 240, x = lee.x?.length === t.width * F * 4 ? lee.x : lee.x = new Uint16Array(t.width * F * 4); for (let y = 0; y < t.height; y += F) { r.readRenderTargetPixels(t, 0, y, t.width, F, x); await sube(n, x, y); } };      // por franjas: entera no cabe en el navegador
  for (const [k, n] of [[1, 'color'], [2, 'relieve'], [3, 'brillo'], [4, 'luz']]) { pon(k); r.setRenderTarget(rt); r.clear(); r.render(raiz, c); await lee(n + '.half', rt); }
  fuera.forEach(m => { m.visible = true; }); rt.dispose(); raiz.background = fondo; r.setClearColor(cc, ca);
  // ── El mar sin reflejo, y la vista completa como guía (con su luz, sin revelar)
  const rm = new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType }); pon(-1); r.setRenderTarget(rm); r.clear(); r.render(raiz, c); await lee('mar.half', rm); pon(-2); r.setRenderTarget(rm); r.clear(); r.render(raiz, c); await lee('olas.half', rm); pon(0); r.setRenderTarget(rm); r.clear(); r.render(raiz, c); await lee('guia.half', rm); rm.dispose();
  // ── Las flamas solas, sobre negro y tapadas por lo que tienen enfrente: se suman al revelar
  const callados = [], idos = []; raiz.traverse(o => { if (!o.material || !o.visible) return; const fuego = /fogata|flama/i.test(o.name || o.parent?.name) || [o.material].flat().some(m => /luz_fuego/.test(m?.name || '')); for (const m of [o.material].flat()) if (m && !fuego && m.visible) { if (m.transparent || m.isShaderMaterial) { m.visible = false; idos.push(m); } else if (m.colorWrite) { m.colorWrite = false; callados.push(m); } } });
  raiz.background = null; r.setClearColor(0, 0); const rf = new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType }); r.setRenderTarget(rf); r.clear(); r.render(raiz, c); await lee('fuego.half', rf); rf.dispose(); callados.forEach(m => { m.colorWrite = true; }); idos.forEach(m => { m.visible = true; }); raiz.background = fondo; r.setClearColor(cc, ca);
  // ── Los recortes de hojas y pelo
  const q = new T.Mesh(new T.PlaneGeometry(2, 2)), es = new T.Scene(), co = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), rec = []; es.add(q); q.frustumCulled = false;
  for (const { i, t } of fotos.values()) { const w = Math.min(2048, t.image?.width || 1024), h = Math.min(4096, t.image?.height || 1024), rr = new T.WebGLRenderTarget(w, h); q.material = new T.RawShaderMaterial({ glslVersion: T.GLSL3, uniforms: { t: { value: t } }, vertexShader: 'in vec3 position; out vec2 v; void main(){ v = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'precision highp float; uniform sampler2D t; in vec2 v; out vec4 s; void main(){ s = textureLod(t, v, 0.); }', depthTest: false, depthWrite: false });
    r.setRenderTarget(rr); r.render(es, co); const x = new Uint8Array(w * h * 4); r.readRenderTargetPixels(rr, 0, 0, w, h, x); await sube(`recorte_${i}.rgba`, x); rec.push([w, h]); rr.dispose(); q.material.dispose(); }
  r.setRenderTarget(null); r.shadowMap.autoUpdate = auto;
  const A = mundo.amb, S = A.sol, e = c.matrixWorld.elements, dir = S.position.clone().sub(S.target.position).normalize();
  // ── Las lámparas prendidas: las de afuera con su cono, y las de adentro de cada cuarto
  const { TIPOS } = await import('/mundo/js/luz/luminarias.js'), { anclasMundo } = await import('/mundo/js/nucleo/anclas.js'), P = c.position, foc = [], K = mundo.capas;
  for (const l of K.luminarias?.lista || []) { const q = TIPOS[l.tipo], d = l.pos.distanceTo(P); if (A.luces > 0.02 && l.nivel * l.fuerza > 0.05 && d < 420) foc.push({ t: l.tipo, d, p: [l.x, l.y, l.z], e: q.piso * l.fuerza * l.nivel * A.luces, alto: l.alto, abre: q.abre, fuego: !!q.fuego, muro: l.muro ? l.giro : null }); }
  for (const a of await anclasMundo('luz')) { const d = a.pos.distanceTo(P); if (d > 260 || foc.some(f => f.t !== 'cuarto' && (f.p[0] - a.pos.x) ** 2 + (f.p[1] - a.pos.y) ** 2 + (f.p[2] - a.pos.z) ** 2 < 2.5)) continue; const n = K.luces?.nivel?.(a.lugar) ?? A.luces; if (n > 0.03) foc.push({ t: 'cuarto', d, p: a.pos.toArray(), clase: a.tipo, zona: a.zona, n, fuego: a.tipo === 'fuego' }); }
  foc.sort((a, b) => a.d - b.d);
  await sube('foto.json', JSON.stringify({ RLR: 'Isla La Encantada — Ricardo López Reyero', id, W, H, fov: c.fov, aspecto: W / H, pos: c.position.toArray(), der: [e[0], e[1], e[2]], arr: [e[4], e[5], e[6]], ade: [-e[8], -e[9], -e[10]], hora: A.hora, noche: A.noche, luces: A.luces, sol: { dir: dir.toArray(), verdadero: A.dirSol.toArray(), color: S.color.toArray().map(x => x * S.intensity) }, horizonte: A.horizonte.toArray(), cenit: A.cenit.toArray(), hemi: { color: A.hemi.color.toArray().map(x => x * A.hemi.intensity), suelo: A.hemi.groundColor.toArray().map(x => x * A.hemi.intensity) }, bruma: { color: bruma?.color.toArray(), dens: bruma?.density }, focos: foc.slice(0, 900), t: mundo.reloj.t, exposicion: r.toneMappingExposure, revelado: { ...A.revelado, balance: A.revelado.balance.toArray() }, mats, lista, recortes: rec }));
  return `${lista.length} cosas, ${(lista.reduce((s, x) => s + x.ni, 0) / 3e6).toFixed(1)} M de triángulos, ${(total / 1e6).toFixed(0)} MB`;
}
module.exports = { antes, exporta, _RLR };
