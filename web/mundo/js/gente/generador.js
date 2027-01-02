// RLR · Isla La Encantada — Ricardo López Reyero
// De dónde salen los cuerpos de toda la gente: los hace el Avatar (avatar.capitaltorreon.com) y se guardan allá; la isla sólo los lee al abrir.
// Todo cuelga de avatar.capitaltorreon.com/isla/2/ (el 2 es el formato: si un día cambia, se publica en otra carpeta y la isla nunca se queda sin gente)
//   gente.json        quiénes hay: 5.1 a 5.50 (v51…v550) son para las visitas; de la 5.51 en adelante trabajan aquí y llevan uniforme; h1, h2… son los hombres
//   comun.json        lo que comparten todas: huesos, clips de caminar y respirar · comun_h.json, lo mismo de los hombres (otras medidas, otro modo de andar)
//   cuerpo.glb · uniforme.glb · cuerpo_h.glb      el cuerpo vestido, igual para todas (y para todos): se baja y se guarda UNA vez
//   v56.glb           su cabeza y su pelo · mini/v56.webp  su foto
//   ….ligera.glb      lo mismo con la quinta parte de triángulos: los mismos huesos y los mismos 52 gestos (la usa multitud.js cuando hay mucha gente)
//   lejos.0.glb…      las figuras de lejos, de 20 en 20: en los primeros paquetes va el equipo con algunas visitas; en los demás, sólo visitas
// Alguien nuevo aparece aquí sola en cuanto se publica allá: no hay que tocar la isla. Como hay cientos, cada día salen a caminar unas distintas (paquetesDeHoy);
// las demás siguen en el catálogo, y si alguien entra con una de ellas, su figura se baja en ese momento (figura).
// Los archivos los hace fabrica/web/isla.py en el repositorio «avatar».
import * as THREE from 'three';
import { GENERADOR, trae } from '../nucleo/red.js';
import { modelo as cargaGLB, tabla } from '../nucleo/carga.js';
import { sorteo } from '../nucleo/sorteo.js';

const _RLR = 'Ricardo López Reyero', INTENTOS = 3;
let lista = null; const prendas = new Map(), listos = new Map();

export const esGenerada = id => /^[vh]\d+$/.test(id);
export const LIGERA = '.ligera', FINA = '.fina';       // la fina no se baja: es la completa con el pelo hecho cabello por cabello (pelo_fino.js)

/** Las fichas de todas las que hay hoy; vacío si después de tres intentos no contesta. Se piden una sola vez. */
export function generadas() {
  return lista ||= (async () => {
    for (let i = 1; i <= INTENTOS; i++) {
      try { const r = await trae(GENERADOR + 'gente.json'); if (r.ok) return (await r.json()).personas.filter(p => esGenerada(p.id)); } catch (e) { console.warn('[generador] intento', i, e.message); }
      await new Promise(r => setTimeout(r, 1500 * i));
    }
    console.warn('[generador] hoy no contesta: la isla abre sin gente'); return [];
  })();
}
/** `sexo`: 'f' | 'm' (el de su ficha). */
export const comun = (sexo = 'f') => tabla(GENERADOR + (sexo === 'm' ? 'comun_h.json' : 'comun.json'));

/** Los clips ({ caminar, quieto }) de todas o de todos: como tienen los mismos huesos, uno solo sirve para cualquiera de su sexo. */
export async function clips(sexo = 'f') {
  const d = await comun(sexo); if (listos.has(sexo)) return listos.get(sexo);
  listos.set(sexo, Object.fromEntries(Object.entries(d.clips).map(([n, pistas]) => [n, new THREE.AnimationClip(n, -1, Object.entries(pistas).map(([k, [t, v]]) => new (k.endsWith('position') ? THREE.VectorKeyframeTrack : THREE.QuaternionKeyframeTrack)(k, t, v)))])));
  return listos.get(sexo);
}

/** El cuerpo vestido que comparten: 'cuerpo', 'uniforme' o 'cuerpo_h', completo o ligero. Lo suyo no se suelta de la memoria (`comun`). */
function prenda(nombre) {
  if (!prendas.has(nombre)) prendas.set(nombre, cargaGLB(`${GENERADOR}${nombre}.glb`).then(g => {
    const mallas = []; g.scene.traverse(m => { if (m.isSkinnedMesh) { m.geometry.userData.comun = true; m.material.userData.comun = true; mallas.push(m); } }); return mallas;
  }).catch(e => { prendas.delete(nombre); throw e; }));
  return prendas.get(nombre);
}

/** Las mallas del cuerpo sobre el que se corta toda la ropa (gente/medida.js mide a cada quien contra él). */
export const cuerpoBase = (sexo, ligera = false) => prenda((sexo === 'm' ? 'cuerpo_h' : 'cuerpo') + (ligera ? LIGERA : ''));

/** El cuerpo entero de una: su cabeza puesta sobre el cuerpo que comparten, con el tono de su piel. `cual`: '' completa, LIGERA. Sale como un glTF cualquiera. `alPaso('cara' | 'cuerpo')`: ya llegó esa parte. */
export async function cuerpoDe(id, cual = '', alPaso = () => {}) {
  const ficha = (await generadas()).find(f => f.id === id); if (!ficha) throw new Error('no hay ficha de ' + id);
  const [g, mallas, c] = await Promise.all([cargaGLB(`${GENERADOR}${id}${cual}.glb`).then(x => (alPaso('cara'), x)), prenda(ficha.ropa + cual).then(x => (alPaso('cuerpo'), x)), clips(ficha.sexo)]);
  let huesos = null; g.scene.traverse(m => { huesos ||= m.isSkinnedMesh && m.skeleton; });
  for (const m of mallas) {
    const mat = m.material.clone(), n = new THREE.SkinnedMesh(m.geometry, mat); n.name = m.name; mat.userData = { comun: true, junta: !!cual && mat.name === 'camisa' };
    if (mat.name === 'cuerpo' && mat.normalMap) mat.color.setRGB(...ficha.piel);          // los tenis también se llaman «cuerpo», pero no traen relieve de piel
    n.userData.piel = mat.name === 'cuerpo' && !!mat.normalMap; n.userData.lugar = mat.userData.junta ? 'todo' : n.userData.piel ? null : { camisa: 'arriba', pantalon: 'abajo', cuerpo: 'pies', bordado: 'arriba', placa: 'arriba' }[mat.name] || null;      // qué se guarda al cambiarse de ropa (ropa.js)
    n.bind(huesos, m.bindMatrix); g.scene.add(n);
  }
  g.animations = Object.values(c); return g;
}

/** Suelta de la memoria un cuerpo que ya nadie usa (menos lo que comparten todas). */
export function suelta(raiz) {
  raiz.traverse(x => {
    if (!x.isMesh) return; if (!x.geometry.userData.comun) x.geometry.dispose();
    if (!x.material.userData.comun) for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap']) if (x.material[k]?.source?.data instanceof ImageBitmap) x.material[k].dispose();
    x.material.dispose();
  });
}

/** Qué paquetes tocan hoy: `equipo` de los que traen gente que trabaja aquí y `visitas` de los otros. Es el mismo sorteo para todos los que entran ese día. */
export function paquetesDeHoy(fichas, { equipo, visitas }, dia = Math.floor(Date.now() / 864e5)) {
  const con = new Set(fichas.filter(f => f.uniforme).map(f => f.lejos)), sin = new Set(fichas.map(f => f.lejos).filter(k => !con.has(k))), r = sorteo(dia);
  const saca = (de, n, clave) => [...de].map(k => [r.en(clave, k)(), k]).sort((a, b) => a[0] - b[0]).slice(0, n).map(x => x[1]);
  return [...saca(con, equipo, 'equipo'), ...saca(sin, visitas, 'visitas')];
}
const paquetes = new Map();
const paquete = k => { if (!paquetes.has(k)) paquetes.set(k, cargaGLB(`${GENERADOR}lejos.${k}.glb`).then(g => { const geos = new Map(); g.scene.traverse(o => { if (o.isMesh) geos.set(o.name.replace(/[._]?(\d)$/, '.$1'), o.geometry); }); return geos; }).catch(e => { paquetes.delete(k); console.warn('[generador] lejos', k, e.message); return new Map(); })); return paquetes.get(k); };

/** Las figuras de lejos de los paquetes de hoy. Devuelve sus mallas por nombre: «v56.0» de cerca, «v56.1» de lejos. */
export async function deLejos(cuantos) { return new Map((await Promise.all(paquetesDeHoy(await generadas(), cuantos).map(paquete))).flatMap(g => [...g])); }

/** La figura de lejos de una que hoy no salió: { ficha, geos } o null. */
export async function figura(id) { const ficha = (await generadas()).find(f => f.id === id), g = ficha && await paquete(ficha.lejos); return g?.has(id + '.1') ? { ficha, geos: [[id + '.0', g.get(id + '.0')], [id + '.1', g.get(id + '.1')]] } : null; }

/**
 * A cada persona, su cuerpo. Se repiten (hay más gente que cuerpos), pero siempre en otra zona: a cada quien le toca, de los de su sexo y su rol, el que
 * tenga a su gemela más lejos; si hay empate, el menos usado. `personas`: { pos, staff, persona }; `cuerpos`: fichas. Escribe `archivo` en cada una.
 */
export function repartidas(personas, cuerpos) {
  const de = (sexo, staff) => { const s = cuerpos.filter(f => f.sexo === sexo), l = s.filter(f => !!f.uniforme === staff); return l.length ? l : s.length ? s : cuerpos; };
  const listas = { f: [de('f', false), de('f', true)], m: [de('m', false), de('m', true)] }, puestas = new Map(cuerpos.map(f => [f.id, []]));
  for (const o of personas) {
    const l = listas[o.persona?.sexo === 'm' ? 'm' : 'f'][+!!o.staff]; let mejor = null, gana = -1;
    for (let i = 0; i < l.length; i++) {
      const f = l[(i + o.k * 7) % l.length], ya = puestas.get(f.id); let d = 250000;             // a más de 500 m ya da lo mismo
      for (const p of ya) { const x = p.x - o.pos.x, z = p.z - o.pos.z; d = Math.min(d, x * x + z * z); }
      d -= ya.length * 40; if (d > gana || !mejor) { gana = d; mejor = f; }
    }
    puestas.get(mejor.id).push(o.pos); o.archivo = mejor.id;
  }
}
