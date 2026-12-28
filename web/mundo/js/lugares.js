// RLR · Isla La Encantada — Ricardo López Reyero
// Lugares a los que se puede saltar desde el mapa. `punto()` devuelve dónde aparecer y hacia dónde mirar.
import { D, pol, piezasDe } from './datos.js';

const de = (tipo, i = 0) => piezasDe(tipo)[i];
/** Punto a `d` metros de la pieza en la dirección `ang` (relativa a su frente), mirando con `rumbo` relativo. */
function junto(p, d, ang = 180, rumbo = 0) {
  const a = (p.mira + ang) * Math.PI / 180;
  return { e: p.e + Math.sin(a) * d, n: p.n + Math.cos(a) * d, rumbo: p.mira + rumbo };
}

export const LUGARES = [
  { id: 'alberca', nombre: 'Alberca principal', punto: () => junto(de('alberca'), 46, 180, 0) },
  { id: 'lobby', nombre: 'Lobby', punto: () => junto(de('lobby'), 40, 0, 180) },
  { id: 'playa', nombre: 'Playa principal', punto: () => junto(de('club_playa'), 30, 0, 180) },
  { id: 'suite', nombre: 'Suite Retorno', punto: () => junto(de('suite'), 14, 180, 0) },
  { id: 'restaurante', nombre: 'Restaurante principal', punto: () => junto(de('restaurante'), 40, 180, 0) },
  { id: 'horizonte', nombre: 'Villa Horizonte', punto: () => junto(de('horizonte'), 60, 180, 0) },
  { id: 'villa', nombre: 'Villa con alberca', punto: () => junto(de('villa', 4), 20, 180, 0) },
  { id: 'spa', nombre: 'Spa', punto: () => junto(de('spa'), 26, 180, 0) },
  { id: 'marina', nombre: 'Marina', punto: () => junto(de('club_nautico'), 24, 180, 0) },
  { id: 'mirador', nombre: 'Mirador del cráter', punto: () => junto(de('mirador'), 3, 180, 0) },
];
