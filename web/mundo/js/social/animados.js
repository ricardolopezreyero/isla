// RLR · Isla La Encantada — Ricardo López Reyero
// Los animados del chat: emojis grandes con movimiento propio. Sin archivos ni nadie de fuera: el dibujo lo pone el aparato y el movimiento son unas líneas de estilo (.an-… en mundo.css).
//   ANIMADOS = { nombre: [emoji, movimiento, para buscarlo] } · animado(nombre) → elemento, o null si no existe
// Para agregar uno: un renglón aquí. Si necesita un movimiento nuevo, su @keyframes en mundo.css.
const _RLR = 'Ricardo López Reyero';
export const ANIMADOS = {
  ola: ['👋', 'saluda', 'hola adiós saludo'], risa: ['😂', 'carcajada', 'jaja risa'], enamorado: ['😍', 'late', 'me encanta amor'], corazon: ['❤️', 'late', 'amor te quiero'], beso: ['😘', 'manda', 'beso'], abrazo: ['🤗', 'aprieta', 'abrazo'],
  aplauso: ['👏', 'aplaude', 'bravo bien'], si: ['👍', 'sube', 'sí de acuerdo'], no: ['🙅‍♀️', 'niega', 'no nunca'], piensa: ['🤔', 'mece', 'mmm pensar'], sorpresa: ['😮', 'crece', 'wow sorpresa'], llora: ['😭', 'tiembla', 'triste llorar'],
  enojo: ['😡', 'tiembla', 'enojado'], guino: ['😉', 'mece', 'guiño'], presume: ['😎', 'baja', 'cool lentes'], fiesta: ['🥳', 'brinca', 'fiesta cumpleaños'], confeti: ['🎉', 'truena', 'felicidades'], baila: ['💃', 'baila', 'bailar'],
  fuego: ['🔥', 'flamea', 'fuego padre'], cien: ['💯', 'brinca', 'perfecto cien'], brindis: ['🥂', 'brinda', 'salud brindis'], coco: ['🥥', 'rueda', 'coco'], playa: ['🏖️', 'mece', 'playa'], sol: ['🌞', 'gira', 'sol calor'],
  luna: ['🌙', 'flota', 'noche luna'], estrella: ['🌟', 'brilla', 'estrella'], delfin: ['🐬', 'salta', 'delfín mar'], tortuga: ['🐢', 'cruza', 'tortuga voy lento'], colibri: ['🐦', 'aletea', 'pájaro colibrí'], mariposa: ['🦋', 'aletea', 'mariposa'],
  volcan: ['🌋', 'tiembla', 'volcán'], palmera: ['🌴', 'viento', 'palmera isla'], velero: ['⛵', 'olas', 'velero barco'], avion: ['✈️', 'despega', 'avión viaje llego'], musica: ['🎶', 'flota', 'música'], corre: ['🏃‍♀️', 'corre', 'ya voy corriendo'],
};
export function animado(nombre) { const a = Object.hasOwn(ANIMADOS, nombre) ? ANIMADOS[nombre] : null; if (!a) return null; const e = document.createElement('span'), i = document.createElement('i'); e.className = 'pl-animado an-' + a[1]; e.setAttribute('role', 'img'); e.setAttribute('aria-label', a[0]); i.textContent = a[0]; e.append(i); return e; }
