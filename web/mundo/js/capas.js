// RLR · Isla La Encantada — Ricardo López Reyero
// Las capas del mundo, en orden de carga. Cada una vive en su archivo y exporta `monta(mundo)`;
// para cambiar algo de la isla se edita sólo su capa (y, si aplica, su modelo en modelos/).
export const CAPAS = [
  { nombre: 'terreno', texto: 'Levantando el volcán y las playas…', carga: () => import('./capa_terreno.js') },
  { nombre: 'mar', texto: 'Llenando el mar…', carga: () => import('./capa_mar.js') },
];
