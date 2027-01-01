// RLR · Isla La Encantada — Ricardo López Reyero
// Lugares a los que se puede saltar desde el mapa. `punto()` devuelve dónde aparecer y hacia dónde mirar;
// `al` completa «Viajar …» en los mapas gigantes (objetos/capa_portales.js); `secreto` = no sale en ningún mapa.
import { D, pol, piezasDe } from './datos.js';

const de = (tipo, i = 0) => piezasDe(tipo)[i];
/** Punto a `d` metros de la pieza en la dirección `ang` (relativa a su frente), mirando con `rumbo` relativo. */
function junto(p, d, ang = 180, rumbo = 0) {
  const a = (p.mira + ang) * Math.PI / 180;
  return { e: p.e + Math.sin(a) * d, n: p.n + Math.cos(a) * d, rumbo: p.mira + rumbo };
}

/** Dónde aparecer para conocer una pieza cualquiera: frente a su entrada y viéndola. Los yates, al pie de su pasarela. */
const FRENTE = { villa: [19, 20, 200], ala: [17, 0, 180], suite: [14, 0, 180], horizonte: [30.4, 0, 180], cabina_spa: [5.5, 0, 180], tienda_moda: [13, 0, 180], yate: [-26.5, 0, 0], yate_insignia: [-35.5, 0, 0] };
export function lugarDe(p) { const [d, a, r] = FRENTE[p.tipo] || FRENTE[p.tipo.split('_')[0]] || [20, 0, 180]; return junto(p, d, a, r); }

export const LUGARES = [
  // Donde aparece quien entra por primera vez: el deck sobre el mar, frente a la marina, desde donde se ve toda la isla.
  // `alto` llega hasta su piso y no hasta la pérgola: así no hay que repetir aquí cuánto mide (herramientas/estudio/llegada.py)
  { id: 'llegada', nombre: 'Muelle de Bienvenida', al: 'al Muelle de Bienvenida', punto: () => ({ ...junto(de('muelle_llegada'), 5.5, 180, -11), alto: 14 }) },
  // En su plaza, viendo la puerta: más afuera que la marquesina, y `alto` empieza a buscar piso por debajo de la azotea (herramientas/estudio/tienda_moda.py)
  { id: 'tienda', nombre: 'Casa Marea', al: 'a la tienda Casa Marea', punto: () => ({ ...junto(de('tienda_moda'), 13, 0, 180), alto: 14 }) },
  { id: 'terraza', nombre: 'Terraza de la alberca', secreto: true, punto: () => { const a = de('alberca'); return { e: a.e + 3, n: a.n + 19, rumbo: 222 }; } },
  { id: 'alberca', nombre: 'Alberca principal', al: 'a la alberca principal', punto: () => junto(de('alberca'), 46, 180, 0) },
  { id: 'lobby', nombre: 'Lobby', al: 'al lobby', punto: () => junto(de('lobby'), 34, 180, 0) },
  { id: 'playa', nombre: 'Playa principal', al: 'a la playa principal', punto: () => junto(de('club_playa'), 30, 0, 180) },
  { id: 'suite', nombre: 'Suite Retorno', al: 'a la Suite Retorno', punto: () => junto(de('suite'), 14, 0, 180) },
  { id: 'restaurante', nombre: 'Restaurante principal', al: 'al restaurante principal', punto: () => ({ ...junto(de('restaurante'), 9, 180, 0), alto: 3 }) },
  { id: 'horizonte', nombre: 'Villa Horizonte', al: 'a Villa Horizonte', punto: () => junto(de('horizonte'), 30.4, 0, 180) },
  { id: 'villa', nombre: 'Villa con alberca', al: 'a una villa con alberca', punto: () => junto(de('villa', 4), 19, 20, 200) },
  { id: 'spa', nombre: 'Spa', al: 'al spa', punto: () => junto(de('spa'), 22, 0, 180) },
  { id: 'marina', nombre: 'Marina', al: 'a la marina', punto: () => junto(de('club_nautico'), 26, 0, 180) },
  { id: 'pista', nombre: 'Pista aérea', al: 'a la pista aérea', punto: () => { const p = de('pista'); return { e: p.e - 42, n: p.n - 46, rumbo: 20, h: p.h }; } },
  { id: 'mirador', nombre: 'Mirador del cráter', al: 'al mirador del cráter', punto: () => junto(de('mirador'), 3, 180, 0) },
];
