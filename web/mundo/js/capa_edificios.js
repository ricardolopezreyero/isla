// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de arquitectura: coloca cada pieza del plano (datos/plano.json) con su modelo (modelos/<tipo>.glb).
// Para cambiar un edificio se edita su función en herramientas/estudio/arquitectura.py y se corre
// `fabrica.py <nombre>`; para moverlo, plano.py. Esta capa no necesita tocarse.
import { D } from './datos.js';
import { siembra, matrizDe } from './modelos.js';
import { preparaMateriales, actualizaMateriales } from './materiales.js';

const VARIANTES_VILLA = ['villa', 'villa_b', 'villa_c'];

/** Punto local de una pieza (x a la derecha, y al frente) → mapa. */
function local(p, x, y) {
  const a = p.mira * Math.PI / 180, s = Math.sin(a), c = Math.cos(a);
  return [p.e + x * c + y * s, p.n - x * s + y * c];
}

export async function monta(mundo) {
  preparaMateriales(mundo.renderer);
  const porModelo = new Map();
  const pon = (modelo, m) => { if (!porModelo.has(modelo)) porModelo.set(modelo, []); porModelo.get(modelo).push(m); };

  for (const p of D.piezas) {
    const modelo = p.tipo === 'villa' ? VARIANTES_VILLA[p.variante || 0] : p.tipo;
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
