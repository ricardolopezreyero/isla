// RLR · Isla La Encantada — Ricardo López Reyero
import { Terreno } from './terreno.js';

export async function monta(mundo) {
  const t = new Terreno(mundo.escena);
  let espera = 0;
  return { terreno: t, actualiza(dt) { espera -= dt; if (espera <= 0) { espera = 0.25; t.actualiza(mundo.camara.position); } } };
}
