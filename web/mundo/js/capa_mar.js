// RLR · Isla La Encantada — Ricardo López Reyero
// Capa: el mar. La superficie (Mar) y el mundo bajo el agua (Submarino: niebla, rayos, cáusticas, partículas).
import { Mar, Submarino } from './mar.js';

export async function monta(mundo) {
  const mar = new Mar(mundo.escena, mundo.amb);
  let submarino = null;
  try { submarino = new Submarino(mundo); submarino.ponArrecife(mar.texArrecife); } catch (err) { console.error('[capa mar] submarino', err); }
  return {
    mar, submarino,
    /** Mapa del arrecife (textura; rojo = densidad) para oscurecer el agua desde arriba y el fondo desde abajo. */
    ponArrecife(tex) { mar.ponArrecife(tex); submarino?.ponArrecife(tex); },
    actualiza(dt, t) {
      mar.actualiza(t, mundo.camara.position);
      submarino?.actualiza(dt, t);
    },
  };
}
