// RLR · Isla La Encantada — Ricardo López Reyero
// Las capas del mundo, en orden de carga. Cada una vive en su archivo y exporta `monta(mundo)`;
// para cambiar algo de la isla se edita sólo su capa (y, si aplica, su modelo en modelos/).
export const CAPAS = [
  { nombre: 'terreno', texto: 'Levantando el volcán y las playas…', carga: () => import('./capa_terreno.js') },
  { nombre: 'mar', texto: 'Llenando el mar…', carga: () => import('./capa_mar.js') },
  { nombre: 'edificios', texto: 'Construyendo villas, hotel y restaurante…', carga: () => import('./capa_edificios.js') },
  { nombre: 'caminos', texto: 'Tendiendo calles y encendiendo faroles…', carga: () => import('./capa_caminos.js') },
  { nombre: 'playa', texto: 'Acomodando palapas y camastros…', carga: () => import('./capa_playa.js') },
  { nombre: 'luces', texto: 'Encendiendo las luces…', carga: () => import('./capa_luces.js') },
  { nombre: 'gente', texto: 'Invitando a los huéspedes…', carga: () => import('./capa_gente.js') },
  { nombre: 'vegetacion', texto: 'Sembrando palmeras, selva y jardines…', carga: () => import('./capa_vegetacion.js') },
];
