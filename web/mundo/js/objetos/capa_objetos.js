// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de OBJETOS: todo lo chico que hace creíble al resort (mesas puestas, copas, botellas, toallas…).
// Los objetos no van sueltos: van en «conjuntos» (modelos/objetos/<id>.<variante>.glb, los hace
// herramientas/objetos/fabrica_objetos.py) y cada edificio declara dónde va cada uno con anclas `conjunto`
// en modelos/indice.json (p.ancla('conjunto', x, y, z, rz, id='puesto_cena', var='A') en arquitectura.py).
//
// Pueden ser decenas de miles de anclas, así que aquí sólo se dibuja lo cercano a la cámara:
//   · las anclas de los edificios NO se expanden: se guarda la lista una vez por modelo (plantilla) y la cámara se pasa
//     al marco de cada edificio cercano. Las 20 alas (22 800 anclas) cuestan lo que una;
//   · los modelos con cuartos declaran cajas `cuarto`: adentro de un cuarto sólo se dibuja lo suyo; desde fuera, sólo
//     lo del mismo piso (puerta y terraza a su radio, lo de adentro muy de cerca o si es esencial);
//   · lo que otras capas agregan va a una rejilla espacial; cada 0.3 s se revisan sólo las celdas vecinas;
//   · cada conjunto tiene su radio (objetos/indice.json) y hay un tope de triángulos según la calidad
//     (se queda lo más cercano); en calidad baja sólo entran los conjuntos marcados como esenciales;
//   · cada GLB se baja la primera vez que hace falta;
//   · una sola llamada de dibujo POR MATERIAL para todos los conjuntos (BatchedMesh): sumar familias de
//     objetos no suma llamadas. Si el equipo no tiene WEBGL_multi_draw (o con ?objetos=inst) se usa
//     InstancedMesh por conjunto y material.
// Otras capas pueden sumar los suyos: mundo.capas.objetos.agrega([{ id, var, pos: Vector3, rumbo }]).
// Para USAR un objeto (capa_usos.js): `cercanos` dice qué conjuntos hay alrededor y `aparta` saca un solo objeto de su conjunto
// —la campanilla de la mesa, el coco de la charola— para moverlo suelto, mientras lo demás se sigue dibujando en su lote.
import * as THREE from 'three';
import { modelo as cargaGLB, tabla } from '../nucleo/carga.js';
import { D } from '../nucleo/datos.js';
import { indiceModelos, modeloDe, aLocal, cuartoEn } from '../nucleo/anclas.js';
import { matrizDe } from '../nucleo/modelos.js';
import { material } from '../materiales/materiales.js';

const RUTA = new URL('../../modelos/objetos/', import.meta.url).href;
const CELDA = 12;                      // metros por celda de la rejilla
const NIVELES = {                      // radio = factor sobre el radio de cada conjunto; tris = tope de triángulos a la vez
  alta: { radio: 1.0, tris: 250000, todo: true },
  media: { radio: 0.8, tris: 170000, todo: true },
  baja: { radio: 0.55, tris: 70000, todo: false },
};
const _y = new THREE.Vector3(0, 1, 0), _q = new THREE.Quaternion(), _e = new THREE.Vector3(1, 1, 1);

/** Todas las instancias de un material en una sola llamada de dibujo. */
class LoteUnido {
  constructor(mundo, nombreMat) { this.mundo = mundo; this.escena = mundo.escena; this.nombre = nombreMat; this.mat = material(nombreMat); this.malla = null; this.vivas = 0; this.v = 0; this.k = 0; }
  geometria(geo) {
    const nv = geo.attributes.position.count, nk = geo.index.count, nueva = !this.malla;
    if (nueva) {
      this.malla = new THREE.BatchedMesh(256, Math.max(8192, nv * 2), Math.max(24576, nk * 2), this.mat);
      Object.assign(this.malla, { name: 'objetos:' + this.nombre, frustumCulled: false, perObjectFrustumCulled: true, sortObjects: false, castShadow: false, receiveShadow: true });
      this.malla.visible = false; this.escena.add(this.malla);
    } else if (this.v + nv > this.malla._maxVertexCount || this.k + nk > this.malla._maxIndexCount) {
      this.malla.setGeometrySize(Math.max(this.malla._maxVertexCount * 2, this.v + nv), Math.max(this.malla._maxIndexCount * 2, this.k + nk));
    }
    this.v += nv; this.k += nk;
    const gid = this.malla.addGeometry(geo);
    if (nueva) { const m = this.malla; this.mundo.estrena(m).then(() => { m.visible = true; }); }   // ya con sus atributos: vacía, se prepararía otro programa y el bueno nacería en frío
    return gid;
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
  constructor(mundo, nombreMat) { this.mundo = mundo; this.escena = mundo.escena; this.nombre = nombreMat; this.mat = material(nombreMat); this.piezas = []; }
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
  const indice = (await tabla(RUTA + 'indice.json').catch(() => ({}))).conjuntos || {};
  const nivel = NIVELES[mundo.calidad?.nombre] || NIVELES.alta;
  const unido = mundo.renderer.extensions.has('WEBGL_multi_draw') && mundo.q?.get('objetos') !== 'inst';
  const Lote = unido ? LoteUnido : LotePorPieza;
  const lotes = new Map();             // material → lote
  const modelos = new Map();           // «id.variante» → { listo, partes: [{ lote, gid }] }
  const rejilla = new Map();           // «cx,cz» → anclas
  const activos = new Set();
  const faltan = new Set();            // ids que alguna ancla pide y la fábrica no tiene (se avisa una vez)
  const parcelas = [];                 // una por edificio con anclas: { p, k, plantilla, vivos: Map(ancla → objeto) }
  let total = 0, radioMax = 0, sucio = true, turno = 0, trisActivos = 0, luego = false;

  function infoDe(id) {
    const info = indice[id];
    if (!info && !faltan.has(id)) { faltan.add(id); console.warn(`[objetos] no existe el conjunto «${id}» (corre fabrica_objetos.py)`); }
    return info;
  }

  /** Qué tan al frente (hacia el mar) queda un punto local dentro de su cuarto. */
  const frenteEn = (q, a) => { const g = (q.rz || 0) * Math.PI / 180; return -(a.x - q.x) * Math.sin(g) + (a.y - q.y) * Math.cos(g); };

  /** Lista de anclas de un modelo lista para recorrerse: posición local, radio y a qué cuarto pertenece. */
  function plantillaDe(anclas, barco) {
    const cuartos = anclas.cuarto, lista = [];
    let radio = 0, alcance = 0;
    for (const a of anclas.conjunto) {
      const info = infoDe(a.id);
      if (!info) continue;
      const pt = { x: a.x, y: a.y, z: a.z + 0.05 }, c0 = cuartoEn(cuartos, pt), c = c0 >= 0 ? c0 : cuartoEn(cuartos, pt, 0.15), q = cuartos?.[c];
      const oculto = !nivel.todo && !info.esencial && c < 0;    // en baja: lo esencial, y lo del cuarto donde uno está. Lo demás no se dibuja, pero su mueble sí está y se puede usar (`cercanos`)
      let fuera = false, balcon = false;                        // ¿se ve desde fuera del cuarto? (puerta o terraza)
      if (q) { balcon = frenteEn(q, a) > q.y1 - 2.1; fuera = balcon || /^(placa|puerta|pasillo)_/.test(a.id); }
      const r = oculto ? 0 : info.radio * nivel.radio;
      lista.push({ a, info, c, oculto, menudo: !!barco && !/^yate_(nombre|tapete|bienvenida)|salvavidas/.test(a.id), piso: q ? q.z : 0, fuera, balcon, r2: r * r, dentro2: info.esencial ? r * r : Math.min(r, 6.5) ** 2 });
      if (!oculto) radio = Math.max(radio, Math.hypot(a.x, a.y) + r * 1.12); else alcance = Math.max(alcance, Math.hypot(a.x, a.y));
    }
    return { cuartos, lista, radio, barco, alcance: Math.max(radio, alcance) };
  }
  /** Qué variante le toca a la ancla `i` de un edificio («pieza» = la letra que esa pieza trae en data/mundo.json: el nombre de cada yate). */
  const varianteDe = (par, i) => { const { a, info } = par.plantilla.lista[i], vs = info.variantes, v = a.var === 'pieza' ? par.p.letra : a.var; return vs.includes(v) ? v : vs[(par.k * 7 + i * 13 + (i >> 2)) % vs.length]; };
  const matrizEn = (par, a) => new THREE.Matrix4().compose(_e.set(a.x, a.z, -a.y).clone(), _q.setFromAxisAngle(_y, THREE.MathUtils.degToRad(a.rz || 0)), _e.setScalar(a.esc || 1)).premultiply(par.m);
  /** El objeto de una ancla concreta: se crea al acercarse y se olvida al alejarse. */
  function nace(par, i) {
    const { a, info } = par.plantilla.lista[i], v = varianteDe(par, i);
    const m = matrizEn(par, a);
    const it = { clave: par.refs?.get(i)?.puesta || `${a.id}.${v}`, m, tris: info.tris?.[v] || 0, tarde: info.tarde, manijas: null, turno: -1, pri: 0, par, i };
    par.vivos.set(i, it);
    return it;
  }

  function agrega(lista) {
    const nuevas = [];
    for (const a of lista) {
      const info = infoDe(a.id);
      if (!info) continue;
      if (!nivel.todo && !info.esencial) continue;
      const vs = info.variantes;
      const v = vs.includes(a.var) ? a.var : vs[Math.abs(Math.floor(a.pos.x * 7.31 + a.pos.z * 13.7 + a.pos.y * 3.1)) % vs.length];
      const m = new THREE.Matrix4().compose(a.pos, _q.setFromAxisAngle(_y, -THREE.MathUtils.degToRad(a.rumbo || 0)), _e.setScalar(a.esc || 1));
      const r = info.radio * nivel.radio * (a.esc || 1);
      const it = { clave: `${a.id}.${v}`, pos: a.pos, m, r2: r * r, tris: info.tris?.[v] || 0, tarde: info.tarde, manijas: null, turno: -1, pri: 0 };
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
      cargaGLB(`${RUTA}${clave}.glb`).then(gltf => {
        gltf.scene.updateMatrixWorld(true);
        gltf.scene.traverse(o => {
          if (!o.isMesh) return;
          const nm = o.material.name, geo = o.geometry;
          if (!lotes.has(nm)) lotes.set(nm, new Lote(mundo, nm));
          const lote = lotes.get(nm);
          mo.partes.push({ lote, gid: lote.geometria(geo) });
        });
        mo.listo = true; sucio = true;
      }).catch(err => { console.error(`[objetos] ${clave}`, err); mo.error = true; });
    }
    return mo;
  }
  function coloca(it) {
    if (it.tarde && !window.__listo) { luego = true; return false; }   // lo pesado de junto a la llegada se baja ya adentro
    const mo = modelo(it.clave);
    if (!mo.listo) return false;
    it.manijas = mo.partes.map(p => p.lote.pon(p.gid, it.m));
    it.partes = mo.partes; activos.add(it); trisActivos += it.tris;
    return true;
  }
  function retira(it) {
    it.manijas.forEach((h, i) => it.partes[i].lote.quita(h));
    it.manijas = null; activos.delete(it); trisActivos -= it.tris;
    it.par?.vivos.delete(it.i);
  }

  // ── Usar un objeto ─────────────────────────────────────────────────────────────────────────
  const _c = {};
  const refDe = (par, i) => { let ref = (par.refs ??= new Map()).get(i); if (!ref) { const a = par.plantilla.lista[i].a; par.refs.set(i, ref = { clave: `${a.id}.${varianteDe(par, i)}`, id: `${par.k}.${i}`, par, i, m: matrizEn(par, a), oculto: par.plantilla.lista[i].oculto }); } return ref; };
  const refSuelta = it => it.ref ??= { clave: it.clave, id: `s${it.pos.x.toFixed(1)}_${it.pos.y.toFixed(1)}_${it.pos.z.toFixed(1)}`, it, m: it.m };
  /** Recorre los conjuntos a menos de `radio` metros de `pos` (los de otro cuarto no cuentan): cada({ clave: «id.variante», id, m }).
   *  La referencia es estable durante toda la visita y sirve para `aparta`. */
  function cercanos(pos, radio, cada) {
    const r2 = radio * radio;
    for (const par of parcelas) {
      const { lista, cuartos, alcance: R } = par.plantilla, l = aLocal(par.p, pos, _c);
      if (l.x * l.x + l.y * l.y > (R + radio) ** 2) continue;
      const aqui = cuartoEn(cuartos, l);
      for (let i = 0; i < lista.length; i++) {
        const t = lista[i], a = t.a, dx = a.x - l.x, dy = a.y - l.y, dz = a.z - l.z;
        if (dx * dx + dy * dy > r2 || dz > 2.4 || dz < -2.2 || (t.c >= 0 && t.c !== aqui)) continue;
        cada(refDe(par, i));
      }
    }
    for (let cx = Math.floor((pos.x - radio) / CELDA); cx <= Math.floor((pos.x + radio) / CELDA); cx++) for (let cz = Math.floor((pos.z - radio) / CELDA); cz <= Math.floor((pos.z + radio) / CELDA); cz++) {
      const celda = rejilla.get(`${cx},${cz}`); if (!celda) continue;
      for (const it of celda) if (it.pos.distanceToSquared(pos) < r2) cada(refSuelta(it));
    }
  }
  /** Cambia el dibujo de un conjunto en el mismo cuadro (sin que parpadee). */
  function reviste(ref, clave) {
    ref.puesta = clave;
    const it = ref.it || ref.par.vivos.get(ref.i);
    if (!it) return;
    const puesto = !!it.manijas; if (puesto) { retira(it); if (it.par) it.par.vivos.set(it.i, it); }
    it.clave = clave; if (puesto && !coloca(it)) sucio = true;
  }
  const crudos = new Map();            // clave → mallas originales de los conjuntos a los que alguien les tomó algo
  const cortes = new Map();            // «clave~marca» → cómo se reconoce el objeto: { inversa, caja, mats, holgura, piezas }
  const _p = new THREE.Vector3();
  /** ¿Este triángulo es del objeto? Su centro cae en la caja del objeto (en su propio marco). La fábrica reordena los triángulos al comprimir: por eso se busca por lugar y no por número. */
  function esSuyo(q, nm, p, a, b, c) {
    if (q.mats && !q.mats.includes(nm)) return false;
    const k = q.caja, g = q.holgura;
    _p.set((p.getX(a) + p.getX(b) + p.getX(c)) / 3, (p.getY(a) + p.getY(b) + p.getY(c)) / 3, (p.getZ(a) + p.getZ(b) + p.getZ(c)) / 3).applyMatrix4(q.inversa);
    return _p.x > k[0] - g && _p.x < k[3] + g && -_p.z > k[1] - g && -_p.z < k[4] + g && _p.y > k[2] - 0.0005 && _p.y < k[5] + g;
  }
  /** Los triángulos de una malla que cumplen, como geometría nueva que comparte los vértices. */
  function escoge(geo, cumple) {
    const ix = geo.index, p = geo.attributes.position, l = [];
    for (let k = 0; k < ix.count; k += 3) { const a = ix.getX(k), b = ix.getX(k + 1), c = ix.getX(k + 2); if (cumple(p, a, b, c)) l.push(a, b, c); }
    if (!l.length) return null;
    if (l.length === ix.count) return geo;
    const n = new THREE.BufferGeometry(); for (const k in geo.attributes) n.setAttribute(k, geo.attributes[k]); n.setIndex(l); return n;
  }
  /** Al lote sólo van los vértices que se usan: si no, cada objeto tomado repetiría el conjunto entero. */
  function compacta(geo) {
    const de = new Map(), ix = geo.index, l = new Uint32Array(ix.count), n = new THREE.BufferGeometry();
    for (let k = 0; k < ix.count; k++) { const v = ix.getX(k); let i = de.get(v); if (i === undefined) de.set(v, i = de.size); l[k] = i; }
    for (const k in geo.attributes) { const o = geo.attributes[k], q = new THREE.BufferAttribute(new o.array.constructor(de.size * o.itemSize), o.itemSize, o.normalized); for (const [v, i] of de) for (let c = 0; c < o.itemSize; c++) q.setComponent(i, c, o.getComponent(v, c)); n.setAttribute(k, q); }
    n.setIndex(new THREE.BufferAttribute(l, 1)); return n;
  }
  /** Clave del conjunto sin los objetos de `marcas`; la primera vez arma sus mallas. */
  function claveSin(clave, marcas) {
    if (!marcas.length) return clave;
    const nueva = [clave, ...marcas].join('~');
    if (!modelos.has(nueva)) {
      const mo = { listo: true, partes: [] }, qs = marcas.map(m => cortes.get(`${clave}~${m}`));
      for (const { geo, nm } of crudos.get(clave)) {
        const resto = escoge(geo, (p, a, b, c) => !qs.some(q => esSuyo(q, nm, p, a, b, c))); if (!resto) continue;
        const lote = lotes.get(nm); mo.partes.push({ lote, gid: lote.geometria(resto === geo ? geo : compacta(resto)) });
      }
      modelos.set(nueva, mo);
    }
    return nueva;
  }
  /** Prepara un objeto para salir de su conjunto. `marca` = su nombre dentro del conjunto, `lugar` = su matriz ahí, `caja` = sus límites en su
   *  propio marco, `mats` = sólo esos materiales. Da { piezas: [{ geo, mat }] en el marco del OBJETO, quita(), pon() }: quien lo usa decide el cuadro exacto. */
  async function aparta(ref, marca, lugar, caja, { mats = null, holgura = 0.002 } = {}) {
    const clave = ref.clave, id = `${clave}~${marca}`;
    if (!crudos.has(clave)) {
      const gltf = await cargaGLB(`${RUTA}${clave}.glb`), l = [];
      gltf.scene.traverse(o => { if (o.isMesh) { const nm = o.material.name; l.push({ geo: o.geometry, nm }); if (!lotes.has(nm)) lotes.set(nm, new Lote(mundo, nm)); } });
      crudos.set(clave, l);
    }
    if (!cortes.has(id)) {
      const q = { inversa: lugar.clone().invert(), caja, mats, holgura, piezas: [] }; cortes.set(id, q);
      for (const { geo, nm } of crudos.get(clave)) { const g = escoge(geo, (p, a, b, c) => esSuyo(q, nm, p, a, b, c)); if (g) q.piezas.push({ geo: compacta(g).applyMatrix4(q.inversa), mat: nm }); }
    }
    ref.fuera ??= new Set();
    return {
      piezas: cortes.get(id).piezas,
      quita() { if (!ref.fuera.has(marca)) { ref.fuera.add(marca); reviste(ref, claveSin(clave, [...ref.fuera].sort())); } },
      pon() { if (ref.fuera.delete(marca)) reviste(ref, claveSin(clave, [...ref.fuera].sort())); },
    };
  }

  const candidatos = [], _l = {}, MENUDO2 = 12 * 12;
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
    for (const par of parcelas) {
      const { lista, cuartos, radio, barco: B } = par.plantilla, l = aLocal(par.p, cam, _l);
      if (l.x * l.x + l.y * l.y > radio * radio) continue;
      const aqui = cuartoEn(cuartos, l), enTerraza = aqui >= 0 && frenteEn(cuartos[aqui], l) > cuartos[aqui].y1 - 2.1;
      const desdeElMuelle = !!B && (l.x < B[0] || l.x > B[3] || l.y < B[1] || l.y > B[4]);        // sin subir al yate: su letrero y lo grande, sí; copas y cojines, sólo de cerca
      for (let i = 0; i < lista.length; i++) {
        const t = lista[i], a = t.a;
        if (t.oculto) continue;
        let r2 = t.r2;
        if (aqui >= 0) {                                        // desde un cuarto: lo suyo; de los demás, sólo la terraza de junto
          if (t.c >= 0 && t.c !== aqui && !(enTerraza && t.balcon && Math.abs(cuartos[aqui].z - t.piso) < 1)) continue;
        } else if (t.c >= 0) {                                  // desde el pasillo o el jardín: mismo piso
          if (!nivel.todo && !t.info.esencial) continue;
          const dz = l.z - t.piso;
          if (dz < -0.5 || dz > 3.1) continue;
          if (!t.fuera) r2 = frenteEn(cuartos[t.c], l) < cuartos[t.c].y0 ? Math.min(t.dentro2, 30) : t.dentro2;   // desde el pasillo sólo se asoma el recibidor
        }
        if (desdeElMuelle && t.menudo) r2 = Math.min(r2, MENUDO2);
        const dx = a.x - l.x, dy = a.y - l.y, dz = a.z - l.z, d2 = dx * dx + dy * dy + dz * dz;
        let it = par.vivos.get(i);
        if (d2 >= r2 * (it?.manijas ? 1.25 : 1)) continue;
        it ??= nace(par, i);
        it.pri = d2 / t.r2 * (t.info.esencial ? 0.5 : 1); candidatos.push(it);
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
    for (const it of candidatos) if (it.par && !it.manijas && it.turno !== turno) it.par.vivos.delete(it.i);   // no cupo: se olvida
    return espera;
  }

  // Anclas de todos los edificios del plano
  try {
    const idx = await indiceModelos(), plantillas = new Map();
    D.piezas.forEach((p, k) => {
      const mo = modeloDe(p), anclas = idx[mo]?.anclas;
      if (!anclas?.conjunto?.length) return;
      if (!plantillas.has(mo)) plantillas.set(mo, plantillaDe(anclas, /^yate/.test(mo) ? idx[mo].caja : null));
      const plantilla = plantillas.get(mo);
      parcelas.push({ p, k, plantilla, m: matrizDe(p.e, p.n, p.h, p.mira), vivos: new Map() });
      total += plantilla.lista.reduce((n, t) => n + !t.oculto, 0);
    });
  } catch (err) { console.error('[objetos] anclas', err); }

  // Lo que otras capas dejaron dicho (`conjuntos` en lo que devuelve su `monta`)
  for (const c of Object.values(mundo.capas || {})) if (c?.conjuntos) agrega(c.conjuntos);

  const medida = { n: 0, ultima: 0, max: 0, suma: 0 };
  let espera = 0;
  const ultima = new THREE.Vector3(1e9, 0, 0);
  return {
    agrega, quita, indice, cercanos, aparta,
    /** Los conjuntos que se están dibujando (sólo leer) y la referencia estable de uno: con eso capa_bebidas.js sirve los vasos y capa_platillos.js los platos. */
    activos, refDeIt: it => (it.par ? refDe(it.par, it.i) : refSuelta(it)),
    /** Todos los conjuntos del mundo, uno por uno, sin dibujarlos (para contar y para las pruebas). */
    todos(cada) { for (const par of parcelas) par.plantilla.lista.forEach((_, i) => cada(refDe(par, i))); for (const l of rejilla.values()) for (const it of l) cada(refSuelta(it)); },
    /** Cajas de los cuartos cerca de un punto (para cortinas y lo que sea de todo el cuarto): cada(edificio, cuarto, número). */
    cuartos(pos, cada) { for (const par of parcelas) { const l = aLocal(par.p, pos, _c), i = cuartoEn(par.plantilla.cuartos, l); if (i >= 0) cada(par, par.plantilla.cuartos[i], i); } },
    actualiza(dt) {
      espera -= dt;
      if (espera > 0) return;
      espera = 0.3;
      const cam = mundo.camara.position;
      if (luego && window.__listo) { luego = false; sucio = true; }
      if (!sucio && cam.distanceToSquared(ultima) < 0.36) return;
      ultima.copy(cam); sucio = false;
      const t0 = performance.now();
      revisa(cam); medida.n++; medida.ultima = performance.now() - t0; medida.max = Math.max(medida.max, medida.ultima); medida.suma += medida.ultima;                                       // lo que aún se está bajando marca `sucio` al llegar
    },
    /** Lo que se está dibujando ahora (para revisar): clave, posición y triángulos. */
    lista: () => [...activos].map(it => ({ clave: it.clave, pos: new THREE.Vector3().setFromMatrixPosition(it.m), tris: it.tris, partes: it.partes.map((q, i) => [q.lote.nombre, q.gid, it.manijas[i]]) })),
    /** Para medir: cuántas anclas hay, cuántas se dibujan, triángulos y llamadas de dibujo de esta capa. */
    estado() {
      return { anclas: total, enMemoria: parcelas.reduce((s, x) => s + x.vivos.size, 0), ms: { media: medida.suma / (medida.n || 1), max: medida.max, ultima: medida.ultima }, activas: activos.size, tris: trisActivos, materiales: lotes.size, llamadas: [...lotes.values()].reduce((s, l) => s + l.llamadas, 0), modelos: modelos.size, modo: unido ? 'unido' : 'por pieza', faltan: [...faltan] };
    },
  };
}
