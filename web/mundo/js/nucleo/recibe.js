// RLR · Isla La Encantada — Ricardo López Reyero
// Un recibimiento para cada video: quien llega de un anuncio encuentra aquí lo mismo que le prometieron allá. Esta tabla es el único lugar donde se cambia.
//   deCual(texto) → 'mar' | … | ''     recibimiento(consulta) → su renglón, o null      La liga de cada video:  https://isla.capitaltorreon.com/?utm_source=tiktok&utm_campaign=…&utm_content=CLAVE
//   portada   el título donde se escoge avatar (web/index.html)
//   llega     lo que se lee en el vuelo de llegada, en lugar de «La Encantada» (interfaz/llegada.js)        vuelo: 'bajo' → pegado al mar y más rápido
//   hace      qué pasa al tocar el muelle (interfaz/recibe.js): 'closet' | 'invita' | 'anfitrion' | 'escoge'
// Sólo para quien entra por primera vez: quien ya vino sigue donde se quedó.   Prueba: herramientas/pruebas/recibe.cjs
const _RLR = 'Ricardo López Reyero';
export const RECIBE = {
  avatar: { video: '¿Cuál serías tú?', portada: 'Ahora sí: ¿cuál eres tú?' },
  ropa: { video: '¿Qué me pongo?', portada: 'Escoge y estrena', llega: 'Escoge y estrena', hace: 'closet' },
  maleta: { video: 'Hoy sin maleta', portada: 'Sin maleta: sólo escoge quién vas', llega: 'Ya llegaste, y sin maleta', hace: 'invita' },
  espera: { video: 'Te estaba esperando', portada: 'Te están esperando', llega: '¡Hola! Qué bueno que llegaste', hace: 'anfitrion' },
  mar: { video: '¿Mar o alberca?', portada: '¿Mar o alberca? Primero, tú', llega: '¿Mar o alberca?', hace: 'escoge' },
  vuelo: { video: 'Agárrate', portada: 'Escoge quién vas, y agárrate', llega: 'Agárrate', vuelo: 'bajo' },
};
export const deCual = t => { const k = String(t || '').trim().toLowerCase(); return Object.hasOwn(RECIBE, k) ? k : ''; };
/** De la dirección; y si ahí no viene, de la campaña con la que entró (la guarda nucleo/llegada.js). */
export function recibimiento(consulta = location.search) {
  let k = deCual(new URLSearchParams(consulta).get('utm_content')); if (!k) try { k = deCual(new URLSearchParams(localStorage.getItem('isla-campana') || '').get('utm_content')); } catch { /* sin memoria */ }
  return k ? { clave: k, ...RECIBE[k] } : null;
}
