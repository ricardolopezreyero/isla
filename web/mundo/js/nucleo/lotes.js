// RLR · Isla La Encantada — Ricardo López Reyero
// Lotes: todo lo que comparte material se dibuja en UNA sola llamada, aunque sean cien edificios distintos (BatchedMesh).
// Cada capa tiene los suyos (`Lotes.de(mundo)`); `siembra` (nucleo/modelos.js) ya los usa, así que nadie tiene que pedirlos.
//   · cada pieza se recorta sola: lo que no cae en la vista no se manda a la gráfica;
//   · las sombras se hacen aparte, con una copia de puras posiciones y sin materiales: todos los edificios caben en una o dos
//     llamadas. Esa copia sólo existe para el mapa de sombras (luz/sombras.js la prende y la apaga).
import * as THREE from 'three';

const deGrupo = new WeakMap();
const recortado = m => m.alphaTest > 0 || !!m.alphaMap || !!m.alphaToCoverage;      // hojas y calados: su sombra necesita la textura

export class Lotes {
  static de(mundo) { const g = mundo.escena; if (!deGrupo.has(g)) deGrupo.set(g, new Lotes(g)); return deGrupo.get(g); }
  static tiene(grupo) { return deGrupo.get(grupo); }
  constructor(grupo) { this.grupo = grupo; this.nuevas = new Map(); this.mallas = []; this.cambio = 0; }   // `cambio` sube cuando cambia lo que da sombra

  /**
   * Un modelo (sus partes: [{ geo, mat }]) en varias posiciones. Devuelve { ve(i, si) }, que enciende o apaga la copia i.
   */
  agrega(partes, matrices, { sombra = true, recibe = true, visible = true } = {}) {
    const usos = [], sombras = { 0: [], 2: [] };
    for (const { geo, mat } of partes) {
      const da = sombra && !mat.transparent && !mat.userData.pasaLuz, propia = da && recortado(mat);
      usos.push(this._apunta(mat, { recibe, propia }, geo, matrices, visible));
      if (da && !propia) sombras[mat.side === THREE.DoubleSide ? 2 : 0].push(geo);
    }
    for (const lado of [0, 2]) if (sombras[lado].length) usos.push(this._apunta(SILUETA[lado], { silueta: true }, junta(sombras[lado]), matrices, visible));
    return { ve: (i, si) => { for (const u of usos) if (prende(u.malla, u.ids[i], si) && u.sombra) this.cambio++; } };
  }

  /** Lugares libres dentro del lote de un material, para lo que aparece y desaparece (cuartos): { pon(k, cual, matriz), hasta(n) }. */
  ranuras(mat, geos, cupo, { recibe = true } = {}) {
    const usos = geos.map((g, i) => this._apunta(mat, { recibe }, g, i ? [] : Array.from({ length: cupo }, () => CERO), false)), u = usos[0]; let antes = 0;
    return {
      pon(k, cual, m) { u.malla.setGeometryIdAt(u.ids[k], usos[cual].gid); u.malla.setMatrixAt(u.ids[k], m); prende(u.malla, u.ids[k], true); },
      hasta(n) { for (let k = n; k < antes; k++) prende(u.malla, u.ids[k], false); antes = n; },
    };
  }

  _apunta(mat, op, geo, matrices, visible) {
    const clave = mat.uuid + (op.recibe === false ? '-' : '+') + (op.propia ? 's' : '') + (op.silueta ? 'x' : '');
    if (!this.nuevas.has(clave)) this.nuevas.set(clave, { mat, op, usos: [] });
    const uso = { geo, matrices, visible, sombra: !!(op.propia || op.silueta), malla: null, ids: [], gid: -1 };
    this.nuevas.get(clave).usos.push(uso); return uso;
  }

  /** Arma las mallas de lo apuntado (lo llama el montador al terminar cada capa). Con la medida exacta: no sobra memoria. `respira`: pausa entre mallas. */
  async construye(respira) {
    const cola = [...this.nuevas.values()]; this.nuevas.clear();
    for (const { mat, op, usos } of cola) {
      await respira?.();
      let nv = 0, nk = 0, ni = 0; for (const u of usos) { nv += u.geo.attributes.position.count; nk += u.geo.index.count; ni += u.matrices.length; }
      const b = new THREE.BatchedMesh(Math.max(1, ni), nv, nk, mat);
      Object.assign(b, { name: (op.silueta ? 'silueta' : 'lote:' + mat.name), frustumCulled: false, sortObjects: !!mat.transparent, castShadow: !!(op.propia || op.silueta), receiveShadow: op.recibe !== false && !op.silueta });
      b.renderOrder = mat.userData.orden || 0;                // p. ej. lo que brilla bajo el agua se dibuja después del mar
      b.userData = { van: 0, soloSombra: !!op.silueta };      // `van`: cuántas copias encendidas; sin ninguna, el lote ni se toca
      for (const u of usos) {
        u.malla = b; u.gid = b.addGeometry(u.geo);
        for (const m of u.matrices) { const i = b.addInstance(u.gid); b.setMatrixAt(i, m); if (u.visible) b.userData.van++; else b.setVisibleAt(i, false); u.ids.push(i); }
        u.geo = null; u.matrices = null;
      }
      b.visible = !op.silueta && b.userData.van > 0; this.grupo.add(b); this.mallas.push(b);
    }
    this.cambio++;
  }
}

function prende(b, i, si) {
  if (b.getVisibleAt(i) === si) return false;
  b.setVisibleAt(i, si); b.userData.van += si ? 1 : -1; if (!b.userData.soloSombra) b.visible = b.userData.van > 0; return true;
}
const CERO = new THREE.Matrix4().makeScale(0, 0, 0);
const SILUETA = { 0: new THREE.MeshBasicMaterial({ name: 'silueta' }), 2: new THREE.MeshBasicMaterial({ name: 'silueta', side: THREE.DoubleSide }) };

/** Une geometrías quedándose sólo con la posición. */
function junta(geos) {
  let nv = 0, nk = 0; for (const g of geos) { nv += g.attributes.position.count; nk += g.index.count; }
  const p = new Float32Array(nv * 3), k = new Uint32Array(nk); let v = 0, i = 0;
  for (const g of geos) { p.set(g.attributes.position.array, v * 3); const a = g.index.array; for (let j = 0; j < a.length; j++) k[i + j] = a[j] + v; v += g.attributes.position.count; i += a.length; }
  const s = new THREE.BufferGeometry(); s.setAttribute('position', new THREE.BufferAttribute(p, 3)); s.setIndex(new THREE.BufferAttribute(k, 1)); return s;
}
