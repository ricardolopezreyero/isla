// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de playa: palapas con dos camastros a lo largo de la playa principal y frente a las villas.
// Sólo decide DÓNDE van; los muebles son los modelos palapa.glb y camastro.glb.
import { D, altura, pol } from './datos.js';
import { siembra, matrizDe } from './modelos.js';

/** Radio donde la tierra toca el mar en la dirección θ. */
function costa(theta) {
  for (let r = 1900; r > 900; r -= 2) { const [e, n] = pol(theta, r); if (altura(e, n) > 0) return r; }
  return 1500;
}

export async function monta(mundo) {
  const palapas = [], camastros = [], sombrillas = [];
  const tramo = (a0, a1, paso, filas) => {
    for (let th = a0; th <= a1; th += paso) {
      const rc = costa(th);
      for (let f = 0; f < filas; f++) {
        const r = rc - 13 - f * 9, [e, n] = pol(th + (f % 2) * paso / 2, r), h = altura(e, n);
        if (h < 0.7 || h > 3.2) continue;
        (f % 2 ? sombrillas : palapas).push(matrizDe(e, n, h, 0));
        for (const lado of [-1, 1]) {                       // dos camastros mirando al mar
          const t = (th + 90) * Math.PI / 180, ce = e + Math.sin(t) * lado * 1.1, cn = n + Math.cos(t) * lado * 1.1;
          camastros.push(matrizDe(ce, cn, altura(ce, cn), th + 180));
        }
      }
    }
  };
  tramo(153, 207, 0.62, 2);          // playa principal, frente al hotel
  tramo(266, 314, 1.5, 1);           // villas del poniente
  tramo(62, 88, 1.6, 1);             // villas del oriente
  tramo(106, 124, 1.6, 1);           // villas del sureste
  const s = await Promise.all([
    siembra(mundo, 'palapa', palapas, { choca: false }),
    siembra(mundo, 'sombrilla', sombrillas, { choca: false }),
    siembra(mundo, 'camastro', camastros, { choca: false }),
  ]);
  return { palapas: palapas.length, camastros: camastros.length, actualiza() {} };
}
