// RLR · Isla La Encantada — Ricardo López Reyero
// Lo que puede esperar cuando se llega por aire. El vuelo dura unos diez segundos y desde arriba no se ve el relieve de una duela, el cuadro de una sala ni
// el camarote de un yate: todo eso se baja mientras se vuela, y se entra antes. Esta lista es el único lugar donde se dice qué espera; la leen
// nucleo/carga.js (texturas), nucleo/modelos.js (lo de adentro de los edificios) y herramientas/precarga.cjs (el orden en que baja la portada).
// Lo vigila pruebas/despues.cjs. Quien regresa a donde se quedó no vuela: a él le llega todo desde el principio.
export const DESPUES = /tex\/(?:(?!agua_n)[^/]+_n|escaneo\/[^/]+_[nr]|via_lactea|arte\/lejos)\.\w+$|impreso_[^/]+\.\w+$|\.fino\.glb$/;
