// RLR · Isla La Encantada — Ricardo López Reyero
// El calendario de vuelo: quién anda en el aire a cada hora del mundo (mundo.amb.hora, 0…24). Es el ÚNICO lugar donde se deciden las horas.
// Cada especie tiene sus ratos, distintos de los de las demás; y a las 15:33 están todas arriba al mismo tiempo: es el máximo del día, exacto.
// De noche nadie vuela (los búhos viven aparte, en buhos.js). Todo sale de la hora, sin sorteos ni memoria: a la misma hora, las mismas aves.
//   volando(15.55, 1) → 181        node herramientas/pruebas/fauna.cjs lo comprueba minuto por minuto
export const PICO = 15 + 33 / 60, AMANECE = 6, ANOCHECE = 20.4;

/**
 * Las parvadas de siempre: [especie, cuántas, ratos en que salen, cómo vuelan, metros de alto, segundos de descanso entre pasada y pasada, formación].
 * cruza: atraviesa el cielo por donde andas · costa: sigue la orilla · gira: da vueltas arriba.
 */
export const DE_SIEMPRE = [
  ['pelicano', 6, [[6.3, 9.5], [11, 12.7], [14.2, 16.8], [17.7, 19.6]], 'costa', 6, 22, 'fila'],
  ['fragata', 3, [[9, 18.5]], 'gira', 92, 0, 'suelta'],
  ['gaviota', 5, [[6.2, 11.5], [13, 19.8]], 'gira', 17, 0, 'suelta'],
  ['guacamaya', 4, [[6.5, 8.2], [10.3, 11.2], [14.8, 16.2], [17.5, 19.5]], 'cruza', 28, 26, 'parejas'],
  ['loro', 8, [[6.2, 8.7], [12.1, 13], [15, 16.1], [17.8, 19.8]], 'cruza', 20, 18, 'nube'],
  ['tucan', 3, [[7, 9.3], [13.3, 14.3], [15.1, 16], [16.7, 18.3]], 'cruza', 16, 34, 'hilera'],
  ['garza', 5, [[6.1, 7.6], [11.6, 12.4], [15.05, 16.05], [18.6, 20.1]], 'costa', 13, 30, 'hilera'],
  ['espatula', 6, [[7.5, 8.9], [12.8, 13.7], [15.1, 16], [18, 19.3]], 'cruza', 34, 40, 've'],
  ['golondrina', 12, [[6.5, 10.5], [14, 19.7]], 'gira', 9, 0, 'enjambre'],
  ['aguila', 1, [[8.5, 12], [13.4, 17.3]], 'gira', 48, 0, 'suelta'],
];
/**
 * Las que se suman para la hora grande: [especie, cuántas, minutos antes de las 15:33 en que empiezan a subir, minutos después en que baja la última,
 *   ancho de su vuelta y alto (metros), formación, a cuántos metros al frente de quien mira la dan, y hacia qué lado (grados, + a la derecha)].
 * Suben y bajan de una en una: la última que sube lo hace justo antes de las 15:33 y la primera que baja, justo después. Por eso el máximo es a esa hora y a ninguna otra.
 * Las vueltas son óvalos atravesados en la vista: tres parvadas cerca (guacamayas, loros y pelícanos, entre 20 y 45 metros) y las demás en capas hacia el fondo.
 */
export const DE_LAS_TRES_TREINTA_Y_TRES = [
  ['garza', 9, 33, 27, 34, 24, 've', 64, 10], ['pelicano', 8, 31, 25, 24, 15, 'fila', 38, -4], ['espatula', 12, 29, 26, 32, 25, 've', 58, -14], ['fragata', 7, 28, 24, 46, 44, 'suelta', 96, 10], ['guacamaya', 12, 26, 23, 17, 11, 'parejas', 28, 10], ['gaviota', 13, 24, 22, 38, 17, 'suelta', 56, 8],
  ['tucan', 7, 22, 20, 21, 9, 'hilera', 38, -20], ['loro', 14, 20, 19, 15, 11, 'nube', 27, -13], ['aguila', 2, 18, 17, 40, 38, 'suelta', 90, -14], ['loro', 14, 16, 15, 36, 24, 'nube', 82, 20], ['golondrina', 30, 14, 12, 20, 9, 'enjambre', 27, 0],
];

const lim = (x, a, b) => Math.min(b, Math.max(a, x)), suave = (a, b, x) => { const t = lim((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const SUBE = 7 / 60;                                                       // lo que tarda en subir o en bajar a su percha, en horas del mundo

/** Cuántas de una parvada, según la calidad (celular: menos aves, las mismas horas). */
export const cuantas = (n, k) => Math.max(1, Math.round(n * k));
/** Presencia de una parvada de siempre: 0 en su percha … 1 en su altura. */
export function enRato(ratos, hora) { let p = 0; for (const r of ratos) p = Math.max(p, Math.min(suave(r[0], r[0] + SUBE, hora), 1 - suave(r[1] - SUBE, r[1], hora))); return p; }
/** Presencia del ave `i` de `n` en la parvada de la hora grande. Pasa de la mitad justo en su minuto de subir y en su minuto de bajar. */
export function enLaHora(antes, despues, i, n, hora) {
  const u = n > 1 ? i / (n - 1) : 1, sale = PICO - (antes + (0.4 - antes) * u) / 60, baja = PICO + (despues + (0.4 - despues) * u) / 60; return Math.min(suave(sale - SUBE / 2, sale + SUBE / 2, hora), 1 - suave(baja - SUBE / 2, baja + SUBE / 2, hora));
}
/** ¿Es de día para las aves? Fuera de aquí duermen: ni vuelan ni cantan. */
export const despiertas = hora => hora >= AMANECE && hora < ANOCHECE;
/** 0…1: qué tan cerca está la hora grande (los que se posan no salen a dar la vuelta por su cuenta y así la cuenta es exacta). */
export const horaGrande = hora => suave(PICO - 0.6, PICO - 0.15, hora) * (1 - suave(PICO + 0.15, PICO + 0.5, hora));
/** Cuántas hay en el aire a esa hora, por especie, con todas las parvadas de siempre en el cielo. `k`: cuántas según la calidad. */
export function porEspecie(hora, k = 1) {
  const c = {}; if (!despiertas(hora)) return c;
  for (const [e, n, ratos] of DE_SIEMPRE) if (enRato(ratos, hora) >= 0.5) c[e] = (c[e] || 0) + cuantas(n, k);
  for (const [e, n, a, d] of DE_LAS_TRES_TREINTA_Y_TRES) { const m = cuantas(n, k); for (let i = 0; i < m; i++) if (enLaHora(a, d, i, m, hora) >= 0.5) c[e] = (c[e] || 0) + 1; }
  return c;
}
export const volando = (hora, k = 1) => Object.values(porEspecie(hora, k)).reduce((s, n) => s + n, 0);
