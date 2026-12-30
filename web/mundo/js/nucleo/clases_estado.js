// RLR · Isla La Encantada — Ricardo López Reyero
// Qué clases de cosas recuerdan cómo quedaron, y su valor más alto. Lo leen la página (nucleo/estados.js) y el servidor (src/estados.js):
// por eso está solito, sin nada más adentro.
//   r regadera             presión × 7 + temperatura (0 más fría … 3 templada … 6 más caliente)     0–27
//   l lavabo · k tarja     caliente × 4 + fría (0–3 cada una)                                       0–15
//   t tina                 lo mismo + 16 si está sin tapón + 32 × cuánta agua tiene (0–7)           0–255
//   z luz de una zona      1 luz + 2 luz suave                                                      0–3
//   o objeto que se prende (lámpara de buró, vela, tele…) · f lámpara de pie o de mesa              0–1
//   v vano (cortina, velo, persiana o ventanal)   qué tan cerrado está, en veinteavos                 0–20
const _RLR = 'Ricardo López Reyero';
export const CLASES = { r: 27, l: 15, k: 15, t: 255, z: 3, o: 1, f: 1, v: 20 };
/** Las llaves que no salen de un modelo sino de edificios/capa_casas.js: casa → «clase:número». */
export const CASAS_LLAVES = Object.fromEntries([1, 2, 3, 4, 5, 6].map(n => [`casa${n}`, ['r:0']]));
