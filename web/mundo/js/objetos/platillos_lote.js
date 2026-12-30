// RLR · Isla La Encantada — Ricardo López Reyero
// TODOS los platos de la isla en una llamada de dibujo. Cada uno es una copia en un solo lote y cambia de modelo según lo cerca que lo tengas:
//   lejos   los 245 estados en un archivo (lejos.glb, 1 MB): unos cientos de triángulos con el color ya puesto. Es lo único que se baja completo;
//   medio   lo que está a unos pasos; cerca   lo que tienes enfrente (hasta 12 000 triángulos). Los dos vienen en <id>.<estado>.glb y se bajan al acercarse.
// Para los de medio y cerca hay LUGARES contados (nucleo/ajustes.js → platillos): entra el que se necesita por el que ya nadie mira, así que la
// memoria no crece por más mesas que haya. Lo que comparte modelo comparte lugar.
//   const lote = new LotePlatillos(mundo, tabla, N);   await lote.arma();   mundo.escena.add(lote.grupo)
//   const h = lote.pon('ramen', 0, matriz)    lote.estado(h, 2)    lote.quita(h)
//   lote.reparte(cercanos)                    cercanos = [{ h, d2 }] del más cercano al más lejano: a quién le toca qué
//   lote.actualiza()                          una vez por cuadro: sube a la gráfica, a lo más, un modelo recién llegado
import * as THREE from 'three';
import { modelo as cargaGLB, respira } from '../nucleo/carga.js';
import { material } from '../materiales/materiales.js';

const RUTA = new URL('../../modelos/platillos/', import.meta.url).href;
export const ESTADOS = 5;                                                 // 0 entero · 1, 2, 3 mordidas · 4 vacío
const CABE = { cerca: [13400, 36000], medio: [6200, 12600] }, COPA = 'coctel_camaron', COPAS = 8;

/** Los lugares de un nivel: cada uno guarda un modelo (plato × estado) y se presta a todas las copias que lo usan. */
class Lugares {
  constructor(nivel, cuantos) { this.nivel = nivel; this.l = Array.from({ length: cuantos }, () => ({ clave: -1, gid: -1, usa: 0, vista: 0 })); this.de = new Map(); }
  libre() { let m = null; for (const x of this.l) if (!x.usa && (!m || x.vista < m.vista)) m = x; return m; }
}

export class LotePlatillos {
  constructor(mundo, tabla, N) {
    this.mundo = mundo; this.N = N; this.ids = Object.keys(tabla); this.num = new Map(this.ids.map((id, i) => [id, i]));
    this.grupo = new THREE.Group(); this.grupo.name = 'platillos'; this.vivas = new Set(); this.n = 0; this.reloj = 0;
    this.lejos = new Int32Array(this.ids.length * ESTADOS).fill(-1); this.niveles = { cerca: new Lugares('cerca', N.cerca), medio: new Lugares('medio', N.medio) };
    this.bajando = new Map(); this.llegaron = []; this.fallan = new Set(); this.bajo = 0; this.copa = null;
  }
  /** Baja lo de lejos y arma el lote. Se hace la primera vez que hay un plato a la vista, no al entrar a la isla. */
  async arma() {
    const g = (await cargaGLB(RUTA + 'lejos.glb')).scene, piezas = []; let nv = 0, nk = 0;
    g.traverse(o => { if (!o.isMesh) return; const id = o.name.replace(/\W?\d$/, ''), e = o.name.slice(-1), t = this.num.get(id); if (t === undefined) return; piezas.push([t * ESTADOS + +e, o.geometry]); nv += o.geometry.attributes.position.count; nk += o.geometry.index.count; });
    const C = this.niveles, V = nv + C.cerca.l.length * CABE.cerca[0] + C.medio.l.length * CABE.medio[0], K = nk + C.cerca.l.length * CABE.cerca[1] + C.medio.l.length * CABE.medio[1];
    const m = this.malla = new THREE.BatchedMesh(this.N.cuantos, V, K, material('platillo'));
    Object.assign(m, { name: 'platillos:lote', frustumCulled: false, perObjectFrustumCulled: true, sortObjects: false, castShadow: false, receiveShadow: true }); m.raycast = () => {};
    let k = 0; for (const [i, geo] of piezas) { this.lejos[i] = m.addGeometry(geo); if (++k % 24 === 0) await respira(); }
    const vacia = piezas[0][1]; for (const n of ['cerca', 'medio']) for (const x of C[n].l) { x.gid = m.addGeometry(vacia, ...CABE[n]); if (n === 'cerca') await respira(); }
    this.grupo.add(m);
    const v = new THREE.InstancedMesh(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3)), material('cristal'), COPAS);
    Object.assign(v, { name: 'platillos:cristal', frustumCulled: false, castShadow: false, renderOrder: 6, visible: false, count: 0 }); v.raycast = () => {}; this.copa = v; this.grupo.add(v);
    return this;
  }
  /** Un plato nuevo. Devuelve su manija (o null si ya no cabe). */
  pon(id, estado, m) {
    const t = this.num.get(id); if (t === undefined || this.n >= this.N.cuantos) return null;
    const h = { id, t, e: estado, i: this.malla.addInstance(this.lejos[t * ESTADOS + estado]), lugar: null, m: new THREE.Matrix4(), pos: new THREE.Vector3() }; this.vivas.add(h); this.n++; this.mueve(h, m); return h;
  }
  quita(h) { if (!this.vivas.delete(h)) return; this._suelta(h); this.malla.deleteInstance(h.i); this.n--; }
  mueve(h, m) { h.m.copy(m); h.pos.setFromMatrixPosition(m); this.malla.setMatrixAt(h.i, m); }
  /** Otra mordida: mismo lugar, otro modelo. Si el fino ya está en memoria entra de una vez; si no, por mientras el ligero. */
  estado(h, e) {
    if (h.e === e) return; const era = h.lugar?.nivel; h.e = e; this._suelta(h); this.malla.setGeometryIdAt(h.i, this.lejos[h.t * ESTADOS + e]); if (era) this._toma(h, era) || this._toma(h, era === 'cerca' ? 'medio' : 'cerca');
  }
  _suelta(h) { const x = h.lugar; if (!x) return; x.usa--; x.vista = this.reloj; h.lugar = null; }
  /** Le da a la copia el modelo de ese nivel, si ya está en su lugar. */
  _toma(h, nivel) {
    const x = this.niveles[nivel].de.get(h.t * ESTADOS + h.e); if (!x) return false; if (h.lugar === x) return true;
    this._suelta(h); x.usa++; x.nivel = nivel; h.lugar = x; this.malla.setGeometryIdAt(h.i, x.gid); return true;
  }
  /** Pide que baje un modelo. Un plato trae sus dos niveles en el mismo archivo, así que se guardan los que hagan falta de una vez. */
  pide(t, e, nivel) {
    const k = t * ESTADOS + e; if (this.niveles[nivel].de.has(k) || this.fallan.has(k)) return; const b = this.bajando.get(k); if (b) { if (nivel === 'cerca') b.cerca = true; else b.medio = true; return; } if (this.bajando.size >= 3) return;
    const q = { cerca: nivel === 'cerca', medio: nivel === 'medio', k, partes: null }; this.bajando.set(k, q); this.bajo++;
    cargaGLB(`${RUTA}${this.ids[t]}.${e}.glb`).then(g => { q.partes = { cerca: g.scene.getObjectByName('cerca'), medio: g.scene.getObjectByName('medio') }; this.llegaron.push(q); }).catch(err => { this.bajando.delete(k); this.fallan.add(k); console.error('[platillos]', this.ids[t], e, err); });
  }
  _mete(k, nivel, nodo) {
    const L = this.niveles[nivel]; if (L.de.has(k)) return; const x = L.libre(); if (!x) return; let geo = null; nodo.traverse(o => { if (o.isMesh && o.material.name === 'platillo') geo = o.geometry; if (o.isMesh && o.material.name === 'cristal' && !this.copa.userData.ya) { this.copa.userData.ya = true; this.copa.geometry.dispose(); this.copa.geometry = o.geometry; this.mundo.estrena(this.copa).then(() => { this.copa.userData.lista = true; }); } });
    if (!geo) return; if (geo.attributes.position.count > CABE[nivel][0] || geo.index.count > CABE[nivel][1]) { console.error('[platillos] no cabe:', this.ids[k / ESTADOS | 0], nivel, geo.attributes.position.count, geo.index.count); this.fallan.add(k); return; }
    if (x.clave >= 0) L.de.delete(x.clave); this.malla.setGeometryAt(x.gid, geo); x.clave = k; x.vista = this.reloj; L.de.set(k, x);
  }
  /** A quién le toca qué. `l` viene del más cercano al más lejano; el siguiente estado de lo que tienes a la mano se va bajando desde antes. */
  reparte(l) {
    const N = this.N, a = N.aCerca * N.aCerca, b = N.aMedio * N.aMedio; let c = 0, m = 0, u = 0;
    for (let i = 0; i < l.length; i++) {
      const { h, d2 } = l[i]; if (!h) continue; const k = h.t * ESTADOS + h.e, quiere = d2 < (h.lugar?.nivel === 'cerca' ? a * 1.3 : a) && c < N.cerca - 1 ? 'cerca' : d2 < (h.lugar ? b * 1.2 : b) && m < N.medio - 2 ? 'medio' : null;
      if (!quiere) { if (h.lugar) { this._suelta(h); this.malla.setGeometryIdAt(h.i, this.lejos[k]); } continue; }
      if (quiere === 'cerca') c++; else m++;
      if (!this._toma(h, quiere)) { this.pide(h.t, h.e, quiere); if (!h.lugar) this._toma(h, quiere === 'cerca' ? 'medio' : 'cerca'); }
      if (d2 < 2.6 && u++ < 2 && h.e < ESTADOS - 1) this.pide(h.t, h.e + 1, 'cerca');
    }
    const v = this.copa, t = this.num.get(COPA); let n = 0; if (v.userData.lista) for (let i = 0; i < l.length && n < COPAS; i++) { const h = l[i].h; if (h && h.t === t && l[i].d2 < b) v.setMatrixAt(n++, h.m); }
    if (n || v.count) { v.count = n; v.visible = n > 0; v.instanceMatrix.needsUpdate = true; }
  }
  actualiza(t) {
    this.reloj = t; if (!this.llegaron.length) return; const q = this.llegaron.shift();
    if (q.medio) this._mete(q.k, 'medio', q.partes.medio); if (q.cerca) this._mete(q.k, 'cerca', q.partes.cerca); this.bajando.delete(q.k);
  }
  /** El color de la comida de un plato (sin la loza): lo que va por encima de la mitad de su altura. Para pintar el bocado. */
  color(id, c) {
    const g = this.malla.getGeometryRangeAt(this.lejos[this.num.get(id) * ESTADOS]), I = this.malla.geometry.index, P = this.malla.geometry.attributes.position, C = this.malla.geometry.attributes.color; let y = 0, n = 0, a = 0, b = 0, d = 0;
    for (let i = 0; i < g.count; i++) y = Math.max(y, P.getY(I.getX(g.start + i))); for (let i = 0; i < g.count; i++) { const v = I.getX(g.start + i); if (P.getY(v) < y * 0.5) continue; a += C.getX(v); b += C.getY(v); d += C.getZ(v); n++; }
    return c.setRGB(a / n, b / n, d / n);
  }
  suelta() { this.malla?.dispose(); this.copa?.dispose(); this.grupo.removeFromParent(); this.vivas.clear(); }
}
