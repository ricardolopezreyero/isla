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
  { nombre: 'arena', texto: 'Dejando huellas en la orilla…', carga: () => import('./capa_arena.js') },
  { nombre: 'arte', texto: 'Colgando la colección…', carga: () => import('./capa_arte.js') },
  { nombre: 'cuevas', texto: 'Tallando la roca…', carga: () => import('./capa_cuevas.js') },
  { nombre: 'rocas', texto: 'Acomodando rocas en la orilla…', carga: () => import('./capa_rocas.js') },
  { nombre: 'arrecife', texto: 'Poblando el arrecife…', carga: () => import('./capa_arrecife.js') },
  { nombre: 'espejos', texto: 'Puliendo los espejos…', carga: () => import('./capa_espejos.js') },
  { nombre: 'vegetacion', texto: 'Sembrando palmeras, selva y jardines…', carga: () => import('./capa_vegetacion.js') },
  { nombre: 'pasto', texto: 'Sembrando el pasto, hoja por hoja…', carga: () => import('./capa_pasto.js') },
  { nombre: 'casas', texto: 'Subiendo las casas del árbol…', carga: () => import('./capa_casas.js') },
  { nombre: 'objetos', texto: 'Poniendo las mesas y tendiendo las toallas…', carga: () => import('./capa_objetos.js') },
  { nombre: 'brisa', texto: 'Abriendo las celosías a la brisa…', carga: () => import('./capa_brisa.js') },
  { nombre: 'agua', texto: 'Abriendo las llaves del agua…', carga: () => import('./capa_agua.js') },
  { nombre: 'gente', texto: 'Invitando a los huéspedes…', carga: () => import('./capa_gente.js') },
  { nombre: 'fauna', texto: 'Soltando mariposas y pájaros…', carga: () => import('./capa_fauna.js') },
  { nombre: 'yo', texto: 'Preparando tu personaje…', carga: () => import('./capa_yo.js') },
  { nombre: 'charla', texto: 'Presentándote a los habitantes…', carga: () => import('./capa_charla.js') },
  { nombre: 'sonido', texto: 'Afinando el sonido de la isla…', carga: () => import('./capa_sonido.js') },
];
