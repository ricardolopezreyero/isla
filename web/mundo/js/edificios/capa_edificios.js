// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de arquitectura: coloca cada pieza del plano (datos/plano.json) con su modelo (modelos/<tipo>.glb).
// Para cambiar un edificio se edita su función en herramientas/estudio/arquitectura.py y se corre
// `fabrica.py <nombre>`; para moverlo, plano.py. Esta capa no necesita tocarse.
import { D } from '../nucleo/datos.js';
import * as THREE from 'three';
import { cargaModelo, siembra, matrizDe } from '../nucleo/modelos.js';
import { indiceModelos, modeloDe, aLocal, cuartoEn } from '../nucleo/anclas.js';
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
async function siembraCuartos(mundo) {
  const idx = await indiceModelos(), alcance = { alta: 48, media: 34, baja: 22 }[mundo.calidad?.nombre] || 48;
  const grupos = new Map(), alas = [], uno = new THREE.Vector3(1, 1, 1), y = new THREE.Vector3(0, 1, 0);
  for (const p of D.piezas) {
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
  const mallas = new Map(), raiz = new THREE.Group();
  raiz.name = 'cuartos';
  for (const [modelo, n] of grupos) {
    const partes = await cargaModelo(modelo);
    mallas.set(modelo, [...partes.base, ...partes.det, ...partes.fino].map(({ geo, mat }) => {
      const im = new THREE.InstancedMesh(geo, mat, Math.min(n, 200));
      Object.assign(im, { name: modelo, count: 0, visible: false, receiveShadow: true, castShadow: false, frustumCulled: false });
      raiz.add(im);
      return im;
    }));
  }
  mundo.escena.add(raiz);
  let firma = '';
  const l = {};
  return {
    grupo: raiz,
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
      for (const [modelo, ims] of mallas) for (const im of ims) {
        let n = 0;
        for (const [, a] of ve) if (a.modelo === modelo && n < im.instanceMatrix.count) im.setMatrixAt(n++, a.m);
        im.count = n; im.visible = n > 0; im.instanceMatrix.needsUpdate = true;
      }
    },
  };
}

export async function monta(mundo) {
  preparaMateriales(mundo.renderer);
  const porModelo = new Map();
  const pon = (modelo, m) => { if (!porModelo.has(modelo)) porModelo.set(modelo, []); porModelo.get(modelo).push(m); };

  for (const p of D.piezas) {
    const modelo = modeloDe(p);
    pon(modelo, matrizDe(p.e, p.n, p.h, p.mira));
    if (p.tipo === 'marina') {                       // yates atracados en los dedos del muelle
      const sitios = [[-19, 52.5, 90], [20, 52.5, -90], [-18, 82.5, 90], [19, 112.5, -90], [-20, 112.5, 90], [18, 142.5, -90], [0, 172, 0]];
      sitios.forEach(([x, y, giro], i) => { const [e, n] = local(p, x, y); pon('yate', matrizDe(e, n, 0, p.mira + giro, 0.82 + (i % 3) * 0.09)); });
    }
    if (p.tipo === 'pista') {                        // jets en la plataforma
      for (const [x, y, giro] of [[-62, 34, 115], [-58, -6, 100], [-64, -44, 80]]) { const [e, n] = local(p, x, y); pon('avion', matrizDe(e, n, p.h, p.mira + giro)); }
    }
  }

  const sembrados = [];
  for (const [modelo, ms] of porModelo) {
    try { sembrados.push(await siembra(mundo, modelo, ms, { radioDet: ms.length > 10 ? 170 : 320 })); }
    catch (err) { console.error(`[edificios] ${modelo}`, err); }
  }

  try { const c = await siembraCuartos(mundo); if (c) sembrados.push(c); } catch (err) { console.error('[edificios] cuartos', err); }

  let espera = 0;
  return {
    sembrados,
    actualiza(dt, t) {
      actualizaMateriales(mundo.amb, t);
      espera -= dt;
      if (espera <= 0) { espera = 0.3; for (const s of sembrados) s.actualiza(mundo.camara.position); }
    },
  };
}
