// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de arquitectura: coloca cada pieza del plano (datos/plano.json) con su modelo (modelos/<tipo>.glb).
// Para cambiar un edificio se edita su función en herramientas/estudio/arquitectura.py y se corre
// `fabrica.py <nombre>`; para moverlo, `mundo.py mueve <id> …` (data/mundo.json). Esta capa no necesita tocarse.
// Aquí van los que quedan cerca de donde se aparece (mundo.cerca); los demás los pone capa_lejos.js con este mismo código.
import { D } from '../nucleo/datos.js';
import * as THREE from 'three';
import { cargaModelo, siembra, matrizDe } from '../nucleo/modelos.js';
import { Lotes } from '../nucleo/lotes.js';
import { indiceModelos, modeloDe, modelosDe, aLocal, cuartoEn } from '../nucleo/anclas.js';
import { preparaMateriales, actualizaMateriales } from '../materiales/materiales.js';


/** Punto local de una pieza (x a la derecha, y al frente) → mapa. */
function local(p, x, y) {
  const a = p.mira * Math.PI / 180, s = Math.sin(a), c = Math.cos(a);
  return [p.e + x * c + y * s, p.n - x * s + y * c];
}

/**
 * Muebles de los cuartos de hotel. Son ~800 iguales, así que no van horneados en el ala: el ala declara anclas
 * `modulo` (dónde va cada cuarto y con qué modelo) y aquí se dibujan por instancias sólo los que se alcanzan a ver.
 * Desde adentro de un cuarto se dibuja ése nada más; en la terraza, también los vecinos inmediatos.
 */
async function siembraCuartos(mundo, piezas) {
  const idx = await indiceModelos(), alcance = { alta: 48, media: 34, baja: 22 }[mundo.calidad?.nombre] || 48;
  const grupos = new Map(), alas = [], uno = new THREE.Vector3(1, 1, 1), y = new THREE.Vector3(0, 1, 0);
  for (const p of piezas) {
    const an = idx[modeloDe(p)]?.anclas;
    if (!an?.modulo?.length) continue;
    const m = matrizDe(p.e, p.n, p.h, p.mira);
    const lista = an.modulo.map(a => ({
      modelo: a.modelo, x: a.x, y: a.y, z: a.z, cuarto: cuartoEn(an.cuarto, { x: a.x, y: a.y, z: a.z + 1 }),
      m: new THREE.Matrix4().multiplyMatrices(m, new THREE.Matrix4().compose(new THREE.Vector3(a.x, a.z, -a.y), new THREE.Quaternion().setFromAxisAngle(y, (a.rz || 0) * Math.PI / 180), uno)),
    }));
    alas.push({ p, cuartos: an.cuarto, lista, radio: Math.max(...lista.map(a => Math.hypot(a.x, a.y))) });
    for (const a of lista) grupos.set(a.modelo, (grupos.get(a.modelo) || 0) + 1);
  }
  if (!alas.length) return null;
  // Un cuarto = una copia de su modelo en cada material que usa: se reservan lugares en los lotes de la arquitectura
  const porMat = new Map(), CUPO = 200;
  for (const modelo of grupos.keys()) {
    const partes = await cargaModelo(modelo);
    for (const { geo, mat } of [...partes.base, ...partes.det, ...partes.fino]) { if (!porMat.has(mat)) porMat.set(mat, []); porMat.get(mat).push({ modelo, geo }); }
  }
  const lugares = [...porMat].map(([mat, l]) => ({ r: Lotes.de(mundo).ranuras(mat, l.map(x => x.geo), Math.min(CUPO * l.length, 400)), de: l.map(x => x.modelo) }));
  let firma = '';
  const l = {};
  return {
    actualiza(cam) {
      const ve = [];
      let f = '';
      alas.forEach((ala, k) => {
        aLocal(ala.p, cam, l);
        if (Math.hypot(l.x, l.y) > ala.radio + alcance) return;
        const aqui = cuartoEn(ala.cuartos, l), terraza = aqui >= 0 && l.y > 3.2;
        ala.lista.forEach((a, i) => {
          const d = Math.hypot(a.x - l.x, a.y - l.y, a.z - l.z);
          if (aqui >= 0 ? a.cuarto !== aqui && !(terraza && d < 9) : d > (l.y < a.y - 6.5 ? Math.min(alcance, 13) : alcance)) return;   // por atrás (pasillo) sólo se asoma lo de junto
          ve.push([d, a]); f += `${k}.${i},`;
        });
      });
      if (f === firma) return;
      firma = f;
      ve.sort((a, b) => a[0] - b[0]);
      for (const { r, de } of lugares) {
        let n = 0;
        de.forEach((modelo, i) => { for (const [, a] of ve) if (a.modelo === modelo && n < 400) r.pon(n++, i, a.m); });
        r.hasta(n);
      }
    },
  };
}

export const monta = mundo => montaPiezas(mundo, p => mundo.cerca(p.e, p.n), { reloj: true, entra: mundo.comienzo });

/** Pone las piezas que cumplan `cuales`. `reloj`: además lleva el pulso de los materiales (agua que corre, luces de noche). `servicios`: y la azotea y
 *  las máquinas de TODA la isla (modelos `servicio_*`): son de detalle, así que entran con el telón ya abierto y no hacen esperar a nadie.
 *  `entra` y `resto`: qué parte de cada edificio se baja antes de abrir y cuál después (ver `siembra`, en nucleo/modelos.js). */
export async function montaPiezas(mundo, cuales, { reloj = false, servicios = false, entra = null, resto = false } = {}) {
  const piezas = D.piezas.filter(cuales), idx = await indiceModelos();
  preparaMateriales(mundo.renderer);
  const porModelo = new Map();
  const pon = (modelo, m) => { if (!porModelo.has(modelo)) porModelo.set(modelo, []); porModelo.get(modelo).push(m); };

  for (const p of piezas) {
    const modelo = modeloDe(p);
    pon(modelo, matrizDe(p.e, p.n, p.h, p.mira));
    if (p.tipo === 'pista') {                        // jets en la plataforma
      for (const [x, y, giro] of [[-62, 34, 115], [-58, -6, 100], [-64, -44, 80]]) { const [e, n] = local(p, x, y); pon('avion', matrizDe(e, n, p.h, p.mira + giro)); }
    }
  }

  if (servicios) for (const p of D.piezas) { const s = modelosDe(p, 0, idx)[1]; if (s) pon(s[0], matrizDe(p.e, p.n, p.h, p.mira)); }

  const sembrados = [];
  for (const [modelo, ms] of porModelo) {
    try { sembrados.push(await siembra(mundo, modelo, ms, { entra, resto, ...(/^yate/.test(modelo) ? { radioDet: 70, radioFino: 6, porCaja: true } : modelo === 'tienda_moda' ? { radioDet: 90, radioFino: 9, porCaja: true, asoma: 4, margen: 0 } : { radioDet: modelo.startsWith('servicio_') ? 90 : ms.length > 10 ? 170 : 320 }) })); }
    catch (err) { console.error(`[edificios] ${modelo}`, err); }
  }

  const alas = entra ? piezas.filter(p => (Math.hypot(p.e - entra.e, p.n - entra.n) < 170) !== resto) : piezas;                        // los cuartos se ven a 48 m de su ala
  try { const c = await siembraCuartos(mundo, alas); if (c) sembrados.push(c); } catch (err) { console.error('[edificios] cuartos', err); }

  let espera = 0;
  return {
    sembrados,
    actualiza(dt, t) {
      if (reloj) actualizaMateriales(mundo.amb, t);
      espera -= dt;
      if (espera <= 0) { espera = 0.3; for (const s of sembrados) s.actualiza(mundo.camara.position); }
    },
  };
}
