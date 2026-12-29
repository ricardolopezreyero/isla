// RLR · Isla La Encantada — Ricardo López Reyero
// Los números que deciden cuánto pesa el mundo, por calidad. Ajustar el rendimiento = cambiar una celda de esta tabla.
//                     sombras: lado del mapa (px) · radioSombra: metros alrededor de ti que dan sombra · dpr: tope de nitidez
//                     sombraPlantas: cada cuántos cuadros se rehace la sombra que mece el viento
//                     revelado: cámara fotográfica (oclusión, halo, exposición automática) · veg: densidad de plantas · gente: cuántas personas
//                     mar: el arrecife — radio: metros que se ven bajo el agua · coral: piezas por m² · detalle: metros con la pieza fina · malla: cuadritos
//                     de piedra por cada 16 m · peces: parte de cada cardumen · cupo: tope de piezas · lamina: nitidez del dibujo de los peces
export const CALIDADES = {
  alta:  { nombre: 'alta',  sombras: 2048, radioSombra: 110, sombraPlantas: 2, dpr: 1.6, revelado: true,  veg: 1.00, gente: 190,
    mar: { radio: 50, coral: 2.7, detalle: 6, malla: 30, peces: 1.0, cupo: 1.0, lamina: 0.75 } },
  media: { nombre: 'media', sombras: 2048, radioSombra: 110, sombraPlantas: 3, dpr: 1.3, revelado: true,  veg: 0.75, gente: 140,
    mar: { radio: 44, coral: 2.1, detalle: 5, malla: 24, peces: 0.7, cupo: 0.75, lamina: 0.75 } },
  baja:  { nombre: 'baja',  sombras: 1024, radioSombra:  80, sombraPlantas: 6, dpr: 1.0, revelado: false, veg: 0.50, gente: 70,
    mar: { radio: 34, coral: 1.0, detalle: 3.5, malla: 16, peces: 0.4, cupo: 0.5, lamina: 0.5 } },
};

/** La calidad de esta visita: la que pide la dirección, la que eligió antes, o la que le toca a su equipo. */
export function eligeCalidad(q) {
  let suya = null; try { suya = localStorage.getItem('isla-calidad'); } catch { /* sin memoria */ }
  return CALIDADES[q.get('calidad') || suya || (matchMedia('(pointer: coarse)').matches ? 'baja' : 'alta')] || CALIDADES.alta;
}
