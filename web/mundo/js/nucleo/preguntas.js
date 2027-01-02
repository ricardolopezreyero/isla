// RLR · Isla La Encantada — Ricardo López Reyero
// Las preguntas de Ajustes → Sugerencias y comentarios. Las usan la hoja (interfaz/sugerencias.js) y el servidor (src/comentarios.js): para cambiar una, sólo aquí.
//   id: su columna en la base (migraciones/0004_comentarios.sql) · pregunta: lo que lee el visitante · junta: su título en los correos
const _RLR = 'Ricardo López Reyero';
export const LARGO = 1000;                // letras por respuesta
export const PREGUNTAS = [
  { id: 'gusta', pregunta: '¿Qué es lo que más te gusta?', junta: 'Lo que más gusta' },
  { id: 'no_gusta', pregunta: '¿Qué es lo que menos te gusta?', junta: 'Lo que menos gusta' },
  { id: 'pondria', pregunta: '¿Qué le pondrías?', junta: 'Qué le pondrían' },
  { id: 'cambiaria', pregunta: '¿Qué cambiarías?', junta: 'Qué cambiarían' },
  { id: 'piropo', pregunta: 'Si te gustó, échale un piropo a la isla', junta: 'Piropos' },
];
export const GRACIAS = 'Súper, recibido. Muchas gracias, lo tomaremos en cuenta.';
