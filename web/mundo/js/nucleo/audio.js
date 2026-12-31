// RLR · Isla La Encantada — Ricardo López Reyero
// La salida de sonido del equipo: una sola para todos (ambiente en sonido/capa_sonido.js, audios del chat en social/medios.js).
// Pedirla la primera vez detiene la página de 0.3 a 2 segundos (medido en una Mac). Por eso main.js la pide mientras la isla
// carga, detrás del telón, y no cuando alguien toca la primera tecla. Nace en pausa: quien la usa la despierta con el primer gesto.
const _RLR = 'Ricardo López Reyero';
let ctx;
/** El AudioContext de la página, o null si este navegador no deja crearlo. */
export function audio() {
  if (ctx !== undefined) return ctx;
  try { ctx = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' }); } catch (err) { ctx = null; console.warn('[sonido] este navegador no deja crear el audio:', err); }
  return ctx;
}
