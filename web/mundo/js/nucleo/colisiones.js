// RLR · Isla La Encantada — Ricardo López Reyero
// Colisiones contra la arquitectura: un solo árbol BVH con los pisos, escalones y muros de todos los edificios.
// piso(x, y, z): la superficie caminable más alta que quede a la altura de un paso; empuja(): saca al caminante de los muros.
import * as THREE from 'three';
import { MeshBVH } from '../../lib/three-mesh-bvh.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export class Colisiones {
  constructor() {
    this.partes = [];                                      // [{ geo, de }] de = la capa que lo puso
    this.de = null;
    this.recuerda = false;                                 // el panel de desarrollo lo prende: así se puede quitar una capa y rehacer el árbol
    this.bvh = null;
    this._rayo = new THREE.Ray(new THREE.Vector3(), new THREE.Vector3(0, -1, 0));
    this._caja = new THREE.Box3();
    this._tri = new THREE.Triangle();
    this._p = new THREE.Vector3();
    this._q = new THREE.Vector3();
    this._seg = new THREE.Line3();
  }

  /** Agrega una geometría (ya en coordenadas de mundo). */
  agrega(geo) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', geo.getAttribute('position').clone());
    if (geo.index) g.setIndex(geo.index.clone());
    this.partes.push({ geo: g.index ? g.toNonIndexed() : g, de: this.de });
  }

  /** Quita lo que puso una capa (hay que llamar construye() después). */
  quita(de) { this.partes = this.partes.filter(p => p.de !== de); }

  construye() {
    if (!this.partes.length) return;
    const g = mergeGeometries(this.partes.map(p => p.geo), false);
    if (!this.recuerda) this.partes = [];
    this.bvh = new MeshBVH(g, { maxLeafSize: 12 });
    this.geo = g;
  }

  piso(x, y, z) {
    if (!this.bvh) return null;
    this._rayo.origin.set(x, y + 0.6, z);
    const h = this.bvh.raycastFirst(this._rayo, THREE.DoubleSide, 0, 60);
    return h ? h.point.y : null;
  }

  /** Empuja un cilindro (pies en y, radio r, alto) fuera de los muros. Devuelve {x, z}. */
  empuja(x, y, z, r, alto) {
    const res = { x, z };
    if (!this.bvh) return res;
    const seg = this._seg;
    for (let it = 0; it < 3; it++) {
      seg.start.set(res.x, y + r + 0.55, res.z);
      seg.end.set(res.x, y + alto - r, res.z);
      this._caja.makeEmpty();
      this._caja.expandByPoint(seg.start); this._caja.expandByPoint(seg.end);
      this._caja.min.addScalar(-r); this._caja.max.addScalar(r);
      let tocado = false;
      this.bvh.shapecast({
        intersectsBounds: caja => caja.intersectsBox(this._caja),
        intersectsTriangle: tri => {
          const d = tri.closestPointToSegment(seg, this._p, this._q);
          if (d < r) {
            const dir = this._q.sub(this._p);
            dir.y = 0;
            const l = dir.length();
            if (l > 1e-5) { dir.multiplyScalar((r - d) / l); res.x += dir.x; res.z += dir.z; seg.start.x = seg.end.x = res.x; seg.start.z = seg.end.z = res.z; tocado = true; }
          }
        },
      });
      if (!tocado) break;
    }
    return res;
  }
}
