// RLR · Isla La Encantada — Ricardo López Reyero
// LA TABLA DE RUTINAS: qué luces prende y apaga el servicio en las áreas comunes, a qué hora y quién va. Es el único lugar donde se cambia.
//   donde    tipo de edificio (data/mundo.json)        zonas   las que llevan apagador en ese edificio (ancla `apagador`, su `zona`)
//   pasos    [hora, luz] en orden: a esa hora alguien camina al apagador y la deja así.  3 = luz y luz suave · 1 = luz · 2 = sólo la suave · 0 = apagada
//   quien    oficio de quien va (el más cercano de los que ya trabajan ahí; nadie nuevo)
// Lo que NO está en la tabla son cuartos, villas y camarotes: ahí el servicio no toca nada. Se quedan como los dejó el huésped y, si nadie
// los ha tocado, su luz sube y baja sola con la tarde.
// Lo manual manda: si alguien le pica a un apagador, así se queda hasta el siguiente paso de su zona.
// Las llaves de agua olvidadas en áreas comunes se cierran en la ronda de agua (AGUA).
const _RLR = 'Ricardo López Reyero';
export const RUTINAS = [
  { donde: 'lobby', zonas: ['lobby', 'concierge'], quien: /botones|concierge|anfitri/, pasos: [[7.0, 0], [19.0, 1]] },                            // el lobby nunca cierra
  { donde: 'lobby', zonas: ['boutique'], quien: /recepcionista|fotógraf|concierge/, pasos: [[7.1, 0], [19.1, 1], [23.0, 2]] },
  { donde: 'restaurante', zonas: ['salon'], quien: /anfitri|meser|sommelier/, pasos: [[7.0, 0], [18.9, 3], [21.0, 1], [2.0, 2]] },
  { donde: 'restaurante', zonas: ['barra'], quien: /bartender/, pasos: [[7.0, 0], [19.0, 1], [2.5, 2]] },
  { donde: 'horizonte', zonas: ['salon'], quien: /mayordom|chef|meser/, pasos: [[7.0, 0], [19.1, 1], [2.0, 2]] },
  { donde: 'horizonte', zonas: ['cine'], quien: /mayordom/, pasos: [[7.0, 2]] },                                                                 // la sala de cine vive a media luz
  { donde: 'spa', zonas: ['recepcion', 'masajes', 'aguas'], quien: /recepcionista del spa|terapeuta/, pasos: [[7.2, 0], [18.8, 1], [22.0, 2]] },
  { donde: 'cabina_spa', zonas: ['cabina'], quien: /terapeuta/, pasos: [[7.3, 0], [18.9, 2]] },
  { donde: 'tienda_moda', zonas: ['moda0', 'moda1', 'moda2', 'moda3', 'moda4', 'moda5'], quien: /recepcionista|concierge|anfitri/, pasos: [[7.2, 0], [18.8, 1], [23.5, 2]] },
  { donde: 'tienda', zonas: ['tienda'], quien: /recepcionista|concierge/, pasos: [[7.4, 0], [19.1, 1], [22.5, 2]] },
  { donde: 'club_nautico', zonas: ['club', 'mirador'], quien: /capit|marin|buceo|deportes/, pasos: [[6.9, 0], [19.2, 1], [23.5, 2]] },
  { donde: 'club_playa', zonas: ['bar'], quien: /bartender|mozo|moza/, pasos: [[7.0, 0], [19.1, 1], [2.5, 2]] },
  { donde: 'alberca', zonas: ['casa_sol'], quien: /anfitri|mozo|moza|toall/, pasos: [[7.0, 0], [19.1, 1], [23.0, 2]] },                              // la Casa de la Alberca
  { donde: 'alberca', zonas: ['bar_alberca'], quien: /bartender|mozo|moza/, pasos: [[7.0, 0], [19.1, 1], [2.5, 2]] },
  // A bordo no hay ventanas bajo cubierta: de día se queda la luz suave
  ...['yate', 'yate_b', 'yate_c', 'yate_insignia'].map(donde => ({ donde, zonas: ['vestibulo', 'pasillo', 'escalera', 'salon', 'cocina', 'mirador', 'puente', 'tripulacion', 'literas'], quien: /./, pasos: [[7.0, 2], [19.2, 1]] })),
];
/** La ronda de agua: una llave de un área común que lleva `olvidada` segundos abierta sin que nadie la toque, la cierra alguien del equipo.
 *  En estos edificios, todas; en los yates sólo las tarjas (los baños son de los camarotes). */
export const AGUA = { olvidada: 300, donde: new Set(['spa', 'restaurante', 'alberca', 'club_playa', 'club_nautico', 'lobby']), quien: /./ };
export const aguaComun = (tipo, clase) => AGUA.donde.has(tipo) || (clase === 'k' && tipo.startsWith('yate'));

const porZona = new Map(); for (const r of RUTINAS) for (const z of r.zonas) porZona.set(`${r.donde}:${z}`, r);
export const rutinaDe = (tipo, zona) => porZona.get(`${tipo}:${zona}`) || null;
/** En qué paso va una rutina a esa hora (0, 1, 2…). Es una cuenta, no una simulación: sirve igual de cerca que de lejos, y al abrir de noche ya está prendido lo que debe. */
export function pasoDe(rutina, hora) {
  let mejor = -1, hm = -1, ultimo = 0, hu = -1;
  for (let i = 0; i < rutina.pasos.length; i++) { const h = rutina.pasos[i][0]; if (h <= hora && h > hm) { hm = h; mejor = i; } if (h > hu) { hu = h; ultimo = i; } }
  return mejor >= 0 ? mejor : ultimo;                                 // antes del primer paso del día sigue el último de anoche
}
export const luzDe = (rutina, hora) => rutina.pasos[pasoDe(rutina, hora)][1];
