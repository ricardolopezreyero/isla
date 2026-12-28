// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de OBJETOS: todo lo chico que hace creíble al resort (mesas puestas, copas, botellas, toallas…).
// Los objetos no van sueltos: van en «conjuntos» (modelos/objetos/<id>.<variante>.glb, los hace
// herramientas/objetos/fabrica_objetos.py) y cada edificio declara dónde va cada uno con anclas `conjunto`
// en modelos/indice.json (p.ancla('conjunto', x, y, z, rz, id='puesto_cena', var='A') en arquitectura.py).
//
// Pueden ser decenas de miles de anclas, así que aquí sólo se dibuja lo cercano a la cámara:
//   · rejilla espacial → cada 0.3 s se revisan sólo las celdas vecinas;
//   · cada conjunto tiene su radio (objetos/indice.json) y hay un tope de triángulos según la calidad
//     (se queda lo más cercano); en calidad baja sólo entran los conjuntos marcados como esenciales;
//   · cada GLB se baja la primera vez que hace falta;
//   · una sola llamada de dibujo POR MATERIAL para todos los conjuntos (BatchedMesh): sumar familias de
//     objetos no suma llamadas. Si el equipo no tiene WEBGL_multi_draw (o con ?objetos=inst) se usa
//     InstancedMesh por conjunto y material.
// Otras capas pueden sumar los suyos: mundo.capas.objetos.agrega([{ id, var, pos: Vector3, rumbo }]).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { anclasMundo } from './anclas.js';
import { material } from './materiales.js';

const RUTA = new URL('../modelos/objetos/', import.meta.url).href;
const CELDA = 12;                      // metros por celda de la rejilla
const NIVELES = {                      // radio = factor sobre el radio de cada conjunto; tris = tope de triángulos a la vez
  alta: { radio: 1.0, tris: 250000, todo: true },
  media: { radio: 0.8, tris: 170000, todo: true },
  baja: { radio: 0.55, tris: 70000, todo: false },
};
const _y = new THREE.Vector3(0, 1, 0), _q = new THREE.Quaternion(), _e = new THREE.Vector3(1, 1, 1);

/** Todas las instancias de un material en una sola llamada de dibujo. */
class LoteUnido {
  constructor(escena, nombreMat) { this.escena = escena; this.nombre = nombreMat; this.mat = material(nombreMat); this.malla = null; this.vivas = 0; this.v = 0; this.k = 0; }
  geometria(geo) {
    const nv = geo.attributes.position.count, nk = geo.index.count;
    if (!this.malla) {
      this.malla = new THREE.BatchedMesh(256, Math.max(8192, nv * 2), Math.max(24576, nk * 2), this.mat);
      Object.assign(this.malla, { name: 'objetos:' + this.nombre, frustumCulled: false, perObjectFrustumCulled: true, sortObjects: false, castShadow: false, receiveShadow: true });
      this.escena.add(this.malla);
    } else if (this.v + nv > this.malla._maxVertexCount || this.k + nk > this.malla._maxIndexCount) {
      this.malla.setGeometrySize(Math.max(this.malla._maxVertexCount * 2, this.v + nv), Math.max(this.malla._maxIndexCount * 2, this.k + nk));
    }
    this.v += nv; this.k += nk;
    return this.malla.addGeometry(geo);
  }
  pon(gid, m) {
    if (this.vivas + 1 > this.malla.maxInstanceCount) this.malla.setInstanceCount(this.malla.maxInstanceCount * 2);
    const i = this.malla.addInstance(gid);
    this.malla.setMatrixAt(i, m); this.vivas++;
    return { i };
  }
  quita(h) { this.malla.deleteInstance(h.i); this.vivas--; }
  get llamadas() { return this.vivas ? 1 : 0; }
}

/** Respaldo sin multi_draw: un InstancedMesh por geometría (conjunto × material). */
class LotePorPieza {
  constructor(escena, nombreMat) { this.escena = escena; this.nombre = nombreMat; this.mat = material(nombreMat); this.piezas = []; }
  geometria(geo) { this.piezas.push({ geo, im: null, manijas: [] }); return this.piezas.length - 1; }
  pon(gid, m) {
    const p = this.piezas[gid];
    if (!p.im || p.manijas.length >= p.im.instanceMatrix.count) {
      const cap = p.im ? p.im.instanceMatrix.count * 2 : 16, im = new THREE.InstancedMesh(p.geo, this.mat, cap);
      Object.assign(im, { name: 'objetos:' + this.nombre, frustumCulled: false, castShadow: false, receiveShadow: true });
      if (p.im) { im.instanceMatrix.array.set(p.im.instanceMatrix.array); this.escena.remove(p.im); p.im.dispose(); }
      this.escena.add(im); p.im = im;
    }
    const h = { gid, k: p.manijas.length };
    p.im.setMatrixAt(h.k, m); p.manijas.push(h);
    p.im.count = p.manijas.length; p.im.instanceMatrix.needsUpdate = true;
    return h;
  }
  quita(h) {
    const p = this.piezas[h.gid], ult = p.manijas.pop();
    if (ult !== h) { p.im.getMatrixAt(ult.k, _m); p.im.setMatrixAt(h.k, _m); ult.k = h.k; p.manijas[h.k] = ult; }
    p.im.count = p.manijas.length; p.im.instanceMatrix.needsUpdate = true;
  }
  get llamadas() { return this.piezas.filter(p => p.manijas.length).length; }
}
const _m = new THREE.Matrix4();

export async function monta(mundo) {
  const indice = (await fetch(RUTA + 'indice.json').then(r => r.json()).catch(() => ({}))).conjuntos || {};
  const nivel = NIVELES[mundo.calidad?.nombre] || NIVELES.alta;
  const unido = mundo.renderer.extensions.has('WEBGL_multi_draw') && mundo.q?.get('objetos') !== 'inst';
  const Lote = unido ? LoteUnido : LotePorPieza;
  const cargador = new GLTFLoader();
  const lotes = new Map();             // material → lote
  const modelos = new Map();           // «id.variante» → { listo, partes: [{ lote, gid }] }
  const rejilla = new Map();           // «cx,cz» → anclas
  const activos = new Set();
  const faltan = new Set();            // ids que alguna ancla pide y la fábrica no tiene (se avisa una vez)
  let total = 0, radioMax = 0, sucio = true, turno = 0, trisActivos = 0;

  function agrega(lista) {
    const nuevas = [];
    for (const a of lista) {
      const info = indice[a.id];
      if (!info) { if (!faltan.has(a.id)) { faltan.add(a.id); console.warn(`[objetos] no existe el conjunto «${a.id}» (corre fabrica_objetos.py)`); } continue; }
      if (!nivel.todo && !info.esencial) continue;
      const vs = info.variantes;
      const v = vs.includes(a.var) ? a.var : vs[Math.abs(Math.floor(a.pos.x * 7.31 + a.pos.z * 13.7 + a.pos.y * 3.1)) % vs.length];
      const m = new THREE.Matrix4().compose(a.pos, _q.setFromAxisAngle(_y, -THREE.MathUtils.degToRad(a.rumbo || 0)), _e.setScalar(a.esc || 1));
      const r = info.radio * nivel.radio * (a.esc || 1);
      const it = { clave: `${a.id}.${v}`, pos: a.pos, m, r2: r * r, tris: info.tris?.[v] || 0, manijas: null, turno: -1, pri: 0 };
      const k = `${Math.floor(a.pos.x / CELDA)},${Math.floor(a.pos.z / CELDA)}`;
      if (!rejilla.has(k)) rejilla.set(k, []);
      rejilla.get(k).push(it); nuevas.push(it);
      radioMax = Math.max(radioMax, r * 1.12); total++;
    }
    sucio = true;
    return nuevas;
  }
  /** Retira anclas devueltas por `agrega` (para capas que mueven o esconden sus objetos). */
  function quita(lista) {
    for (const it of lista) {
      if (it.manijas) retira(it);
      const k = `${Math.floor(it.pos.x / CELDA)},${Math.floor(it.pos.z / CELDA)}`, c = rejilla.get(k), i = c ? c.indexOf(it) : -1;
      if (i >= 0) { c.splice(i, 1); total--; }
    }
  }

  function modelo(clave) {
    let mo = modelos.get(clave);
    if (!mo) {
      mo = { listo: false, partes: [] };
      modelos.set(clave, mo);
      cargador.loadAsync(`${RUTA}${clave}.glb`).then(gltf => {
        gltf.scene.updateMatrixWorld(true);
        gltf.scene.traverse(o => {
          if (!o.isMesh) return;
          const nm = o.material.name, geo = o.geometry;
          if (!lotes.has(nm)) lotes.set(nm, new Lote(mundo.escena, nm));
          const lote = lotes.get(nm);
          mo.partes.push({ lote, gid: lote.geometria(geo) });
        });
        mo.listo = true; sucio = true;
      }).catch(err => { console.error(`[objetos] ${clave}`, err); mo.error = true; });
    }
    return mo;
  }
  function coloca(it) {
    const mo = modelo(it.clave);
    if (!mo.listo) return false;
    it.manijas = mo.partes.map(p => p.lote.pon(p.gid, it.m));
    it.partes = mo.partes; activos.add(it); trisActivos += it.tris;
    return true;
  }
  function retira(it) {
    it.manijas.forEach((h, i) => it.partes[i].lote.quita(h));
    it.manijas = null; activos.delete(it); trisActivos -= it.tris;
  }

  const candidatos = [];
  function revisa(cam) {
    turno++; candidatos.length = 0;
    const c0x = Math.floor((cam.x - radioMax) / CELDA), c1x = Math.floor((cam.x + radioMax) / CELDA), c0z = Math.floor((cam.z - radioMax) / CELDA), c1z = Math.floor((cam.z + radioMax) / CELDA);
    for (let cx = c0x; cx <= c1x; cx++) for (let cz = c0z; cz <= c1z; cz++) {
      const celda = rejilla.get(`${cx},${cz}`);
      if (!celda) continue;
      for (const it of celda) {
        const d2 = it.pos.distanceToSquared(cam);
        if (d2 < it.r2 * (it.manijas ? 1.25 : 1)) { it.pri = d2 / it.r2; candidatos.push(it); }   // histéresis: lo ya puesto aguanta un poco más
      }
    }
    candidatos.sort((a, b) => a.pri - b.pri);
    let tris = 0, espera = false;
    for (const it of candidatos) {
      if (tris + it.tris > nivel.tris) break;                 // tope: se queda lo más cercano
      tris += it.tris; it.turno = turno;
    }
    for (const it of [...activos]) if (it.turno !== turno) retira(it);
    for (const it of candidatos) if (it.turno === turno && !it.manijas && !coloca(it)) espera = true;
    return espera;
  }

  // Anclas de todos los edificios del plano
  try { agrega(await anclasMundo('conjunto')); } catch (err) { console.error('[objetos] anclas', err); }

  let espera = 0;
  const ultima = new THREE.Vector3(1e9, 0, 0);
  return {
    agrega, quita, indice,
    actualiza(dt) {
      espera -= dt;
      if (espera > 0) return;
      espera = 0.3;
      const cam = mundo.camara.position;
      if (!sucio && cam.distanceToSquared(ultima) < 0.36) return;
      ultima.copy(cam); sucio = false;
      revisa(cam);                                            // lo que aún se está bajando marca `sucio` al llegar
    },
    /** Para medir: cuántas anclas hay, cuántas se dibujan, triángulos y llamadas de dibujo de esta capa. */
    estado() {
      return { anclas: total, activas: activos.size, tris: trisActivos, materiales: lotes.size, llamadas: [...lotes.values()].reduce((s, l) => s + l.llamadas, 0), modelos: modelos.size, modo: unido ? 'unido' : 'por pieza', faltan: [...faltan] };
    },
  };
}
