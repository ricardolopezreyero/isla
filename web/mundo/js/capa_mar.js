// RLR · Isla La Encantada — Ricardo López Reyero
import { Mar } from './mar.js';

export async function monta(mundo) {
  const mar = new Mar(mundo.escena, mundo.amb);
  return { mar, actualiza(dt, t) { mar.actualiza(t); } };
}
