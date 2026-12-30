// RLR · Isla La Encantada — Ricardo López Reyero
// TODAS las bebidas en dos llamadas de dibujo: una para lo opaco y otra para vidrio, líquido y hielo. Cada bebida puesta es una copia con su propio nivel.
//   const lote = new LoteBebidas(tabla, { cuantas, finas });   grupo.add(lote.grupo);   await mundo.estrena(lote.grupo)
//   const h = lote.pon('mojito', matriz)      lote.nivel(h, queda)      lote.mueve(h, matriz)      lote.quita(h)
//   lote.fino(h, true)                        de cerca, el modelo completo (se tornea la primera vez, uno por cuadro); de lejos, el ligero
//   lote.actualiza(t, ojo)                    una vez por cuadro: el reloj de las burbujas y qué copias van finas
// Los modelos finos no se quedan todos en memoria: hay `finas` lugares y entra el que se necesita por el que ya nadie mira.
import * as THREE from 'three';
import { moldea, huecoDe, medidasDe, espumaDe, PASOS } from './bebidas_molde.js';
import { VASOS, rgb } from './bebidas_vasos.js';
import * as G from './bebidas_glsl.js';

const ANCHO = 72, NV = [5600, 3400], NI = [26500, 16000], NVL = [1300, 900], NIL = [4200, 3600], CM = 0.01;
const _c = new THREE.Color();
const lineal = c => { _c.set(c); return [_c.r, _c.g, _c.b]; };

/** Lo que el sombreador necesita saber de cada bebida: un renglón de imagen por tipo. */
function tablaDeTipos(lista) {
  const d = new Float32Array(ANCHO * lista.length * 4), pon = (i, k, a, b, c, e) => { const o = (i * ANCHO + k) * 4; d[o] = a; d[o + 1] = b; d[o + 2] = c; d[o + 3] = e; };
  lista.forEach((b, i) => {
    const h = huecoDe(b.vaso), m = medidasDe(b), e = espumaDe(b), C = b.capas.map(([t, c]) => [t, rgb(c)]);
    for (let k = 0; k < PASOS; k++) { const t = k / (PASOS - 1); let j = 0; while (j < C.length - 2 && C[j + 1][0] < t) j++; const u = Math.min(1, Math.max(0, (t - C[j][0]) / (C[j + 1][0] - C[j][0]))), s = u * u * (3 - 2 * u), x = [0, 1, 2].map(q => { const v = C[j][1][q] + (C[j + 1][1][q] - C[j][1][q]) * s; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); pon(i, k, h.R[k] * CM, x[0], x[1], x[2]); }
    pon(i, 64, h.y0 * CM, h.y1 * CM, m.lleno * CM, m.rBoca * CM); pon(i, 65, b.opaco, b.turbio, b.burbujas || 0, b.frio ?? (b.hielo ? 0.75 : 0));
    pon(i, 66, e && !b.crema ? e.alto * CM : 0, b.perlas ? 100 : 0, b.lagrimas || 0, b.semillas ? 2 : b.brillos ? 1 : 0);
    let rm = 0; for (let y = h.y0; y <= m.lleno; y += 0.2) rm = Math.max(rm, h.radio(y)); pon(i, 67, VASOS[b.vaso].de ? 0 : 1, b._alza * CM, rm * CM, VASOS[b.vaso].de ? 1 : 0.985); const f = lineal(e ? e.col : '#ffffff'); pon(i, 68, f[0], f[1], f[2], 0);
  });
  const t = new THREE.DataTexture(d, ANCHO, lista.length, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t;
}

function material(claro, u) {
  const m = new THREE.MeshStandardMaterial(claro ? { transparent: true, depthWrite: false, premultipliedAlpha: true, side: THREE.FrontSide, metalness: 0, envMapIntensity: 1.35 } : { side: THREE.DoubleSide, envMapIntensity: 1.0 });
  m.name = claro ? 'bebidas_claro' : 'bebidas_opaco'; m.defines = { ...m.defines, ...(claro ? { CLARA: 1 } : {}), ...(THREE.ShaderChunk.envmap_physical_pars_fragment.includes('techoLuz') ? { CON_TECHO: 1 } : {}) };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <batching_pars_vertex>', '#include <batching_pars_vertex>\n' + G.PUNTO_PARS).replace('#include <beginnormal_vertex>', G.PUNTO).replace('#include <begin_vertex>', 'vec3 transformed = nP;');
    let f = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + (claro ? G.PINTA_B_PARS : G.PINTA_A_PARS)).replace('#include <color_fragment>', claro ? G.PINTA_B : G.PINTA_A).replace('#include <roughnessmap_fragment>', G.RUGOSO).replace('#include <metalnessmap_fragment>', G.METALICO).replace('#include <normal_fragment_maps>', claro ? G.RELIEVE_B : G.RELIEVE_A);
    f = claro ? f.replace('#include <opaque_fragment>', G.FINAL_B).replace('#include <premultiplied_alpha_fragment>', G.CIERRA_B) : f.replace('#include <opaque_fragment>', G.FINAL_A); s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => m.name; return m;
}

export class LoteBebidas {
  constructor(lista, { cuantas = 192, finas = 20 } = {}) {
    for (const b of lista) b._alza ??= b.base === 'plato' && VASOS[b.vaso].plato ? 0.55 : b.base === 'tabla' ? 1.0 : b.base === 'portavasos' ? 0.32 : b.base ? 0.12 : 0;
    this.lista = lista; this.num = new Map(lista.map((b, i) => [b.id, i])); this.t = { value: 0 }; this.ligeras = new Map(); this.finas = Array.from({ length: finas }, () => ({ tipo: -1, usa: 0, vista: 0, g: null })); this.dondeFina = new Map(); this.piden = [];
    const est = this.est = new Float32Array(256 * Math.ceil(cuantas * 2 / 256) * 4); this.tex = new THREE.DataTexture(est, 256, est.length / 1024, THREE.RGBAFormat, THREE.FloatType); this.tex.needsUpdate = true; this.tipos = tablaDeTipos(lista);
    const u = { uEstado: { value: this.tex }, uTipos: { value: this.tipos }, uHora: this.t }; this.mats = [material(false, u), material(true, u)]; this.grupo = new THREE.Group(); this.grupo.name = 'bebidas'; this.cuantas = cuantas;
    this.mallas = [0, 1].map(k => { const m = new THREE.BatchedMesh(cuantas, NV[k] * finas + NVL[k] * lista.length * 0.62, NI[k] * finas + NIL[k] * lista.length * 0.62, this.mats[k]); Object.assign(m, { name: k ? 'bebidas:claro' : 'bebidas:opaco', frustumCulled: false, perObjectFrustumCulled: true, sortObjects: k === 1, castShadow: false, receiveShadow: true, renderOrder: k ? 6 : 0 }); m.raycast = () => {}; this.grupo.add(m); return m; });
    this.vivas = new Set(); this.n = 0; this.hizo = 0;
  }
  bebida(id) { return this.lista[this.num.get(id)]; }
  _moldea(tipo, fina) { const b = this.lista[tipo], g = moldea(b, fina, 1 + tipo * 7); for (const x of [g.A, g.B]) { x.computeBoundingBox(); x.boundingBox.expandByScalar(0.01); x.boundingSphere = x.boundingBox.getBoundingSphere(new THREE.Sphere()); } this.hizo++; return g; }
  _ligera(tipo) { let l = this.ligeras.get(tipo); if (!l) { const g = this._moldea(tipo, false); l = [g.A, g.B].map((x, k) => { const m = this.mallas[k], nv = x.attributes.position.count, ni = x.index.count; if (m._nextVertexStart + nv > m._maxVertexCount || m._nextIndexStart + ni > m._maxIndexCount) m.setGeometrySize(Math.ceil(m._maxVertexCount * 1.3 + nv), Math.ceil(m._maxIndexCount * 1.3 + ni)); return m.addGeometry(x); }); l.alto = g.B.boundingBox.max.y; this.ligeras.set(tipo, l); } return l; }
  /** El modelo completo de un tipo, si ya está en su lugar; si no, se apunta para hacerlo. */
  _fina(tipo) { const f = this.dondeFina.get(tipo); if (f) return f; if (!this.piden.includes(tipo)) this.piden.push(tipo); return null; }
  _hazFina(tipo) {
    let f = null; for (const x of this.finas) if (!x.usa && (!f || x.vista < f.vista)) f = x; if (!f) return false; const g = this._moldea(tipo, true); if (f.tipo >= 0) this.dondeFina.delete(f.tipo);
    [g.A, g.B].forEach((x, k) => { if (x.attributes.position.count > NV[k] || x.index.count > NI[k]) console.error('[bebidas] muy pesada:', this.lista[tipo].id, k, x.attributes.position.count, x.index.count); });
    if (f.g) f.g = [g.A, g.B].map((x, k) => this.mallas[k].setGeometryAt(f.g[k], x)); else f.g = [g.A, g.B].map((x, k) => this.mallas[k].addGeometry(x, NV[k], NI[k])); f.tipo = tipo; this.dondeFina.set(tipo, f); return true;
  }
  /** Una bebida nueva, llena. Devuelve su manija (o null si ya no cabe). */
  pon(id, m) {
    const tipo = this.num.get(id); if (tipo === undefined || this.n >= this.cuantas) return null; const l = this._ligera(tipo), h = { id, b: this.lista[tipo], tipo, i: this.mallas[0].addInstance(l[0]), j: 0, fina: null, m: new THREE.Matrix4(), pos: new THREE.Vector3(), queda: 1, nx: 0, nz: 0, boca: 1.2, sorbos: 0, mano: 0, ver: true, semilla: 0 };
    h.j = this.mallas[1].addInstance(l[1]); if (h.i !== h.j) console.error('[bebidas] las dos mallas perdieron el paso', h.i, h.j); this.n++; this.vivas.add(h); this.mueve(h, m); h.semilla = (Math.abs(h.pos.x * 3.7 + h.pos.z * 7.1) % 1); this._apunta(h); return h;
  }
  quita(h) { if (!this.vivas.delete(h)) return; this._suelta(h); for (const m of this.mallas) m.deleteInstance(h.i); this.n--; }
  mueve(h, m) { h.m.copy(m); h.pos.setFromMatrixPosition(m); for (const x of this.mallas) x.setMatrixAt(h.i, m); }
  muestra(h, si) { if (h.ver === si) return; h.ver = si; for (const x of this.mallas) x.setVisibleAt(h.i, si); }
  /** Cuánto queda (1 a 0, en volumen): de ahí sale la altura en ese vaso. */
  nivel(h, queda) { if (h.queda === queda) return; h.queda = queda; this._apunta(h); }
  /** Por dónde se le toma (grados alrededor del vaso) y cuántos sorbos lleva: ahí se gasta la sal de la orilla. */
  toma(h, boca, sorbos) { h.boca = boca; h.sorbos = sorbos; this._apunta(h); }
  /** Inclinación del líquido respecto al vaso (pendiente en x y z). `mano`: 0 en la mesa · 1 en la mano (sin servilleta ni plato) · 2 el vaso anda en una mano y aquí quedó sólo su plato, servilleta o portavasos. */
  ladea(h, nx, nz, mano) { h.nx = nx; h.nz = nz; h.mano = mano; this._apunta(h); }
  altura(h) { const v = huecoDe(h.b.vaso), m = medidasDe(h.b); return v.altura(v.cabe(m.lleno) * h.queda) * CM; }
  _apunta(h) { const o = h.i * 8, e = this.est, v = huecoDe(h.b.vaso); h.cabe ??= v.cabe(medidasDe(h.b).lleno); e[o] = h.queda > 0.999 ? medidasDe(h.b).lleno * CM : v.altura(h.cabe * h.queda) * CM; e[o + 1] = h.queda; e[o + 2] = h.tipo; e[o + 3] = h.semilla; e[o + 4] = h.nx; e[o + 5] = h.nz; e[o + 6] = h.boca; e[o + 7] = h.sorbos + 10 * h.mano; this.tex.needsUpdate = true; }
  _suelta(h) { if (h.fina) { h.fina.usa--; h.fina.vista = this.t.value; h.fina = null; } }
  fino(h, si) {
    if (!si) { if (h.fina) { this._suelta(h); const l = this._ligera(h.tipo); this.mallas.forEach((m, k) => m.setGeometryIdAt(h.i, l[k])); } return; }
    if (h.fina) return; const f = this._fina(h.tipo); if (!f) return; f.usa++; h.fina = f; this.mallas.forEach((m, k) => m.setGeometryIdAt(h.i, f.g[k]));
  }
  /** `cerca` metros: hasta dónde van completas. Con un poco de margen al salir, para que no parpadeen. */
  actualiza(t, ojo, cerca = 6) {
    this.t.value = t % 3600; if (ojo) for (const h of this.vivas) { const d = h.pos.distanceToSquared(ojo); if (h.fina ? d > (cerca + 0.8) ** 2 : d < cerca * cerca) this.fino(h, !h.fina); }
    if (this.piden.length) { const k = this.piden.shift(); if (!this.dondeFina.has(k)) this._hazFina(k); }
  }
  /** Todos los modelos finos de una vez (catálogo, pruebas). */
  apura() { while (this.piden.length) this.actualiza(this.t.value, null); }
  /** Las mallas que ya cuelgan de algo las libera quien las quita de ahí (nucleo/capa.js): liberar dos veces un lote truena. */
  suelta() { for (const m of this.mallas) if (!m.parent) m.dispose(); for (const m of this.mats) m.dispose(); this.tex.dispose(); this.tipos.dispose(); }
}
