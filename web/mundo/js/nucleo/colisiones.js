// RLR · Isla La Encantada — Ricardo López Reyero
// Colisiones contra la arquitectura, los pisos y las rocas. Hay dos caminos:
//   agregaModelo(geos, matrices)  un modelo que se repite (80 villas, 20 alas): su árbol BVH se arma UNA vez y se consulta en cada copia
//   agrega(geo)                   geometría suelta ya en coordenadas de mundo: toda cae en un árbol común que arma construye()
// piso(x, y, z): la superficie caminable más alta que quede a la altura de un paso; empuja(): saca al caminante de los muros.
import * as THREE from 'three';
import { MeshBVH } from '../../lib/three-mesh-bvh.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const _v = new THREE.Vector3(), _d = new THREE.Vector3(), IGUAL = new THREE.Matrix4();
const limpia = geo => { const g = new THREE.BufferGeometry(); g.setAttribute('position', geo.getAttribute('position').clone()); if (geo.index) g.setIndex(geo.index.clone()); return g.index ? g.toNonIndexed() : g; };

export class Colisiones {
  constructor() {
    this.partes = [];                                      // sueltas, por armar: [{ geo, de }] de = la capa que lo puso
    this.copias = [];                                      // [{ bvh, m, inv, k, x, z, r, de }] k = escala; (x, z, r) = círculo que la encierra
    this.hojas = [];                                       // cristales corredizos que ahora mismo cierran un paso: [{ x, z, ex, ez, mitad, y0, y1 }] (los pone objetos/capa_vanos.js)
    this.de = null;
    this.recuerda = false;                                 // el panel de desarrollo lo prende: así se puede quitar una capa y rehacer el árbol
    this._mira = new THREE.Ray();
    this._rayo = new THREE.Ray(new THREE.Vector3(), new THREE.Vector3(0, -1, 0));
    this._caja = new THREE.Box3();
    this._p = new THREE.Vector3();
    this._q = new THREE.Vector3();
    this._seg = new THREE.Line3();
  }

  /** Agrega una geometría (ya en coordenadas de mundo). Se nota hasta llamar construye(). */
  agrega(geo) { this.partes.push({ geo: limpia(geo), de: this.de }); }

  /** Un modelo y dónde están sus copias (giradas sobre Y y con escala pareja). Sirve de inmediato. `vidrios`: cuáles de las geometrías se ven a través. */
  agregaModelo(geos, matrices, de = this.de, vidrios = null) {
    if (!geos.length || !matrices.length) return;
    let claro = null, n = 0; if (vidrios?.some(Boolean)) { claro = []; geos.forEach((q, i) => { const k = q.index ? q.index.count : q.attributes.position.count; if (vidrios[i]) claro.push([n, n + k]); n += k; }); }      // qué vértices son de vidrio
    const g = geos.length > 1 ? mergeGeometries(geos.map(limpia), false) : limpia(geos[0]), bvh = new MeshBVH(g, { maxLeafSize: 12 });
    g.computeBoundingSphere(); const e = g.boundingSphere;
    for (const m of matrices) { const k = m.getMaxScaleOnAxis(); _v.copy(e.center).applyMatrix4(m); this.copias.push({ bvh, m, inv: m.clone().invert(), k, x: _v.x, z: _v.z, r: e.radius * k + 1, de, claro }); }
  }

  /** Quita lo que puso una capa (hay que llamar construye() después). */
  quita(de) { this.partes = this.partes.filter(p => p.de !== de); this.copias = this.copias.filter(c => c.de !== de); }

  construye() {
    if (!this.partes.length) return;
    if (this.recuerda) this.copias = this.copias.filter(c => c.de !== '*');
    this.agregaModelo([mergeGeometries(this.partes.map(p => p.geo), false)], [IGUAL], '*');
    if (!this.recuerda) this.partes = [];
  }

  piso(x, y, z) {
    let alto = null;
    for (const c of this.copias) {
      if ((x - c.x) ** 2 + (z - c.z) ** 2 > c.r * c.r) continue;
      this._rayo.origin.set(x, y + 0.6, z).applyMatrix4(c.inv);
      const h = c.bvh.raycastFirst(this._rayo, THREE.DoubleSide, 0, 60 / c.k);
      if (h) { const a = h.point.applyMatrix4(c.m).y; if (alto === null || a > alto) alto = a; }
    }
    return alto;
  }

  /** ¿Hay muro entre dos puntos? `cerca` = metros antes de llegar que ya no cuentan (el mueble sobre el que está la cosa).
   *  `aTraves`: el vidrio no tapa (para saber si algo se ve, no si se alcanza). */
  tapado(a, b, cerca = 0.5, aTraves = false) {
    const largo = _d.subVectors(b, a).length() - cerca; if (largo <= 0) return false;
    for (const c of this.copias) {
      if ((a.x - c.x) ** 2 + (a.z - c.z) ** 2 > (c.r + largo) ** 2) continue;
      this._mira.origin.copy(a).applyMatrix4(c.inv); this._mira.direction.copy(b).applyMatrix4(c.inv).sub(this._mira.origin).normalize();
      let falta = largo / c.k, h = c.bvh.raycastFirst(this._mira, THREE.DoubleSide, 0, falta);
      if (!aTraves || !c.claro) { if (h) return true; continue; }
      for (let i = 0; h && i < 12; i++) {                                // pasa los vidrios uno por uno
        if (!c.claro.some(r => h.face.a >= r[0] && h.face.a < r[1])) return true;
        falta -= h.distance + 0.004; if (falta <= 0) break;
        this._mira.origin.addScaledVector(this._mira.direction, h.distance + 0.004); h = c.bvh.raycastFirst(this._mira, THREE.DoubleSide, 0, falta);
      }
    }
    return false;
  }

  /** Empuja un cilindro (pies en y, radio r, alto) fuera de los muros. Devuelve {x, z}. */
  empuja(x, y, z, r, alto) {
    const res = { x, z }, seg = this._seg;
    for (let it = 0; it < 3; it++) {
      let tocado = false;
      for (const c of this.copias) {
        if ((res.x - c.x) ** 2 + (res.z - c.z) ** 2 > c.r * c.r) continue;
        const rl = r / c.k;
        seg.start.set(res.x, y + r + 0.55, res.z).applyMatrix4(c.inv);
        seg.end.set(res.x, y + alto - r, res.z).applyMatrix4(c.inv);
        this._caja.makeEmpty();
        this._caja.expandByPoint(seg.start); this._caja.expandByPoint(seg.end);
        this._caja.min.addScalar(-rl); this._caja.max.addScalar(rl);
        const x0 = seg.start.x, z0 = seg.start.z;
        c.bvh.shapecast({
          intersectsBounds: caja => caja.intersectsBox(this._caja),
          intersectsTriangle: tri => {
            const d = tri.closestPointToSegment(seg, this._p, this._q);
            if (d < rl) {
              const dir = this._q.sub(this._p);
              dir.y = 0;
              const l = dir.length();
              if (l > 1e-5) { dir.multiplyScalar((rl - d) / l); seg.start.x += dir.x; seg.start.z += dir.z; seg.end.x = seg.start.x; seg.end.z = seg.start.z; tocado = true; }
            }
          },
        });
        const dx = seg.start.x - x0, dz = seg.start.z - z0;                 // lo empujado, de vuelta a coordenadas de mundo
        if (dx || dz) { const e = c.m.elements; res.x += e[0] * dx + e[8] * dz; res.z += e[2] * dx + e[10] * dz; }
      }
      for (const h of this.hojas) {                        // una hoja de 4 cm de grueso, girada como venga
        if (y > h.y1 || y + alto < h.y0) continue;
        const dx = res.x - h.x, dz = res.z - h.z, u = dx * h.ex + dz * h.ez, n = dz * h.ex - dx * h.ez; if (Math.abs(u) > h.mitad + r || Math.abs(n) > r + 0.02) continue;
        const cu = u - Math.max(-h.mitad, Math.min(h.mitad, u)), cn = n - Math.max(-0.02, Math.min(0.02, n)), l = Math.hypot(cu, cn); if (l >= r) continue;
        const falta = r - l + 1e-4, au = l > 1e-5 ? cu / l * falta : 0, an = l > 1e-5 ? cn / l * falta : (n < 0 ? -falta : falta);
        res.x += au * h.ex - an * h.ez; res.z += au * h.ez + an * h.ex; tocado = true;
      }
      if (!tocado) break;
    }
    return res;
  }
}
