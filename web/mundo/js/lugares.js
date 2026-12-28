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
  // Donde aparece quien entra por primera vez: la terraza de la alberca viendo al poniente (sol, alberca, bar y club de playa)
  { id: 'llegada', nombre: 'Llegada', punto: () => { const a = de('alberca'); return { e: a.e + 3, n: a.n + 19, rumbo: 222 }; } },
  { id: 'alberca', nombre: 'Alberca principal', punto: () => junto(de('alberca'), 46, 180, 0) },
  { id: 'lobby', nombre: 'Lobby', punto: () => junto(de('lobby'), 34, 180, 0) },
  { id: 'playa', nombre: 'Playa principal', punto: () => junto(de('club_playa'), 30, 0, 180) },
  { id: 'suite', nombre: 'Suite Retorno', punto: () => junto(de('suite'), 14, 0, 180) },
  { id: 'restaurante', nombre: 'Restaurante principal', punto: () => ({ ...junto(de('restaurante'), 9, 180, 0), alto: 3 }) },
  { id: 'horizonte', nombre: 'Villa Horizonte', punto: () => junto(de('horizonte'), 30.4, 0, 180) },
  { id: 'villa', nombre: 'Villa con alberca', punto: () => junto(de('villa', 4), 19, 20, 200) },
  { id: 'spa', nombre: 'Spa', punto: () => junto(de('spa'), 22, 0, 180) },
  { id: 'marina', nombre: 'Marina', punto: () => junto(de('club_nautico'), 26, 0, 180) },
  { id: 'pista', nombre: 'Pista aérea', punto: () => { const p = de('pista'); return { e: p.e - 62, n: p.n - 80, rumbo: 20 }; } },
  { id: 'mirador', nombre: 'Mirador del cráter', punto: () => junto(de('mirador'), 3, 180, 0) },
];
