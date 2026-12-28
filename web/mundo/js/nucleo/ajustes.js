// RLR · Isla La Encantada — Ricardo López Reyero
// Los números que deciden cuánto pesa el mundo, por calidad. Ajustar el rendimiento = cambiar una celda de esta tabla.
//                     sombras: lado del mapa (px) · radioSombra: metros alrededor de ti que dan sombra · dpr: tope de nitidez
//                     sombraPlantas: cada cuántos cuadros se rehace la sombra que mece el viento
//                     revelado: cámara fotográfica (oclusión, halo, exposición automática) · veg: densidad de plantas · gente: cuántas personas
export const CALIDADES = {
  alta:  { nombre: 'alta',  sombras: 2048, radioSombra: 110, sombraPlantas: 2, dpr: 1.6, revelado: true,  veg: 1.00, gente: 190 },
  media: { nombre: 'media', sombras: 2048, radioSombra: 110, sombraPlantas: 3, dpr: 1.3, revelado: true,  veg: 0.75, gente: 140 },
  baja:  { nombre: 'baja',  sombras: 1024, radioSombra:  80, sombraPlantas: 6, dpr: 1.0, revelado: false, veg: 0.50, gente: 70 },
};

/** La calidad de esta visita: la que pide la dirección, la que eligió antes, o la que le toca a su equipo. */
export function eligeCalidad(q) {
  let suya = null; try { suya = localStorage.getItem('isla-calidad'); } catch { /* sin memoria */ }
  return CALIDADES[q.get('calidad') || suya || (matchMedia('(pointer: coarse)').matches ? 'baja' : 'alta')] || CALIDADES.alta;
}
