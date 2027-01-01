// RLR · Isla La Encantada — Ricardo López Reyero
// A QUIÉN SE PUEDE LLAMAR: los tres servicios que llegan hasta donde estés, quién acude, qué dice y qué te ofrece. Aquí sólo hay tabla y texto; quien los
// mueve es capa_llamadas.js y quien los pinta es interfaz/llama.js. Un servicio nuevo = un renglón en SERVICIOS; algo nuevo que ofrezcan = un renglón en `ofrece`.
//   quien    oficios que acuden primero (data/habitantes)        suple    quién acude si no hay de ésos cerca        postura   cómo viene caminando
//   hola     lo que dice al llegar porque lo llamaste            pasa     lo que dice si se acerca solo, sin que lo llames
//   ofrece   [id, texto del botón, cuándo sale]                  cuándo: 'mesa' (hay algo terminado junto a ti) · 'otro' (ya pediste algo) · 'suelo' (estás en tierra firme)
// Frases: {dia} = buenos días, buenas tardes o buenas noches · {yo} = su nombre. Nadie dice más de dos renglones: es un servicio, no una plática.
const _RLR = 'Ricardo López Reyero';

export const SERVICIOS = {
  mesero: {
    nombre: 'Mesero', lema: 'Algo de tomar o de comer, hasta donde estés. También recoge tu mesa.',
    quien: /meser|sobrecargo/, suple: /mayordom|ayudante|moz[oa]|anfitri/, postura: 'charola',
    hola: ['{dia}, soy {yo}. ¿Qué se le antoja?', '{dia}. {yo}, a sus órdenes. ¿Le traigo algo?', 'Aquí estoy. ¿Qué le preparo?'],
    pasa: ['{dia}. ¿Se le ofrece algo de tomar?', '¿Le acerco algo fresco? Con toda confianza.', '{dia}. Ando por aquí, por si se le antoja algo.'],
    ofrece: [['carta', 'Ver la carta'], ['agua', 'Un vaso de agua'], ['recoge', 'Recoja la mesa', 'mesa'], ['nada', 'Nada, gracias']],
  },
  limpieza: {
    nombre: 'Limpieza', lema: 'Toallas limpias, almohada o cobija. Y si quieres, deja todo en orden.',
    quien: /camarista|ama de llaves|lavander|limpi/, suple: /moz[oa]|mayordom|supervis/, postura: 'lleva_toallas',
    hola: ['{dia}, soy {yo}. ¿Qué necesita?', '{dia}. Le traigo toallas recién lavadas. ¿Qué más le hace falta?', 'Aquí estoy. ¿En qué le ayudo?'],
    pasa: ['{dia}. ¿Le cambio la toalla?', '¿Le dejo una toalla limpia? Están recién salidas.', '{dia}. ¿Le ayudo con algo?'],
    ofrece: [['toalla', 'Una toalla limpia'], ['almohada', 'Una almohada'], ['cobija', 'Una cobija'], ['ordena', 'Deje en orden aquí', 'suelo'], ['nada', 'Nada, gracias']],
  },
  actividades: {
    nombre: 'Actividades', lema: 'Te dice qué hay a esta hora y te lleva caminando, o en carrito.',
    quien: /gu[ií]a|instruct|entrenador|bi[oó]log|acu[aá]tic|deport/, suple: /concierge|anfitri|recepci/, postura: null,
    hola: ['¡{dia}! Soy {yo}. Mire lo que hay ahorita:', '{dia}, soy {yo}. ¿Con ganas de hacer algo?', '¡Qué bueno que llamó! Esto es lo que hay a esta hora:'],
    pasa: ['{dia}. Por si le interesa, esto hay ahorita:', '¿Ya vio lo que hay a esta hora? Yo lo llevo.'],
    ofrece: [['hoy', ''], ['experiencias', 'Ver todo lo que hay'], ['nada', 'Ahorita no, gracias']],
  },
};
export const IDS = Object.keys(SERVICIOS);

/** Lo que dice en cada momento. */
export const DICE = {
  nada: ['Con gusto. Aquí ando si me necesita.', 'Perfecto. Que lo disfrute.', 'Muy bien. Me llama cuando guste.'],
  espero: ['Tómese su tiempo.', 'Sin prisa, aquí espero.'],
  voy: ['Enseguida se lo traigo.', 'Ahorita regreso.', 'Con gusto. No me tardo.'],
  toma: ['Aquí tiene. Que lo disfrute.', 'Recién hecho. Con permiso.', 'Listo. ¡Buen provecho!'],
  da: ['Aquí tiene.', 'Está recién salida.', 'Para que esté más a gusto.'],
  ordeno: ['Con gusto. Usted ni se mueva.', 'Claro que sí. En un momentito queda.'],
  listo: ['Listo, quedó como nuevo. ¿Algo más?', 'Ya quedó. ¿Le hace falta otra cosa?'],
  mas: ['¿Algo más que se le ofrezca?', '¿Le ayudo con otra cosa?'],
  vamos: ['¡Vamos! Por aquí.', 'Sígame, está bonito el camino.'],
  llegamos: ['Aquí es. ¡Que lo disfrute!', 'Ya llegamos. Diviértase.'],
  sinPrisa: ['Lo dejo descansar. Aquí ando cerca.', 'Regreso si me llama. Con permiso.'],
  perdi: ['Con permiso. Me llama cuando guste.'],
};
/** Lo que contesta el teléfono cuando alguien ya viene, y por qué a veces no se puede. */
export const AVISA = {
  busca: 'Avisando al equipo…', puerta: 'Tocan a tu puerta…',
  libre: 'Vas volando. Baja a caminar y te alcanzan.', agua: 'Estás en el agua. Sal a la orilla y te alcanzan.', lejos: 'Hasta aquí no llega nadie. Acércate a un camino y vuelve a llamar.', paseo: 'Ya vas acompañado. Termina el paseo y vuelve a llamar.', pronto: 'El equipo todavía está llegando. Intenta otra vez en un momento.',
};

/** Lo que hay para hacer, como se le dice a alguien: [texto del botón, qué es]. Las horas y los lugares son los de data/mundo.json → actividades. */
export const HACER = {
  voli: ['Voleibol en la playa', 'un partido de voleibol'], disco: ['Lanzar el disco', 'el disco en la playa'], ajedrez: ['Ajedrez gigante', 'una partida de ajedrez'], domino: ['Dominó', 'una mesa de dominó'], cartas: ['Jugar cartas', 'una mesa de cartas'],
  guitarra: ['Oír la guitarra', 'la guitarra'], picnic: ['Un picnic', 'el picnic'], pintura: ['Pintar frente al mar', 'la clase de pintura'], castillo: ['Hacer un castillo de arena', 'el castillo de arena'], conchas: ['Juntar conchas', 'las conchas'],
  atardecer: ['Ver el atardecer', 'el atardecer'], foto: ['Una foto en la playa', 'las fotos'], estira: ['Estirar junto al mar', 'los estiramientos'], cata: ['La cata', 'la cata'], salsa: ['Clase de salsa', 'la clase de salsa'], trio: ['Oír al trío', 'el trío'], estrellas: ['Ver las estrellas', 'las estrellas'],
};
export const enHora = (h, [de, a]) => (de <= a ? h >= de && h < a : h >= de || h < a);

const SALUDO = h => (h >= 5 && h < 12 ? 'Buenos días' : h >= 12 && h < 20.5 ? 'Buenas tardes' : 'Buenas noches');
/** La frase número `vez` de una lista, con el saludo de la hora y su nombre. */
export function frase(lista, vez, hora = 12, yo = '') { const t = lista[vez % lista.length].replace('{dia}', SALUDO(hora)).replace('{yo}', yo); return t.replace(/^(¡?)([a-záéíóú])/, (_, s, c) => s + c.toUpperCase()); }
