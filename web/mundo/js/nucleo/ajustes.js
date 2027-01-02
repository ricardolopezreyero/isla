// RLR · Isla La Encantada — Ricardo López Reyero
// Los números que deciden cuánto pesa el mundo, por calidad. Ajustar el rendimiento = cambiar una celda de esta tabla.
//                     sombras: lado del mapa (px) · radioSombra: metros alrededor de ti que dan sombra · dpr: tope de nitidez
//                     sombraPlantas: cada cuántos cuadros se rehace la sombra que mece el viento
//                     revelado: cámara fotográfica (oclusión, halo, exposición automática) · veg: densidad de plantas · gente: cuántas personas
//                     mar: el arrecife — radio: metros que se ven bajo el agua · coral: piezas por m² · detalle: metros con la pieza fina · malla: cuadritos
//                     de piedra por cada 16 m · peces: parte de cada cardumen · cupo: tope de piezas · lamina: nitidez del dibujo de los peces
//                     platillos: la comida — cuantos: platos a la vez · cerca y medio: cuántos modelos completos y medianos caben en memoria · aCerca, aMedio y lejos: metros hasta donde va cada uno
//                     nubes: la bóveda del cielo (luz/nubes.js) — lado: puntos por lado · trozos: se parte en trozos × trozos y se calcula UNO por cuadro (más = más
//                     ligero y más lento en renovarse) · pasos: tope de paradas por rayo dentro de las nubes · pasosSol: cuántas mira hacia el sol en cada una
//                     paso y zancada: [metros, fracción de la distancia] entre paradas, adentro de una nube y buscándola · ruido y mapa: lado de sus dos texturas · reflejo: lado de lo que ve el mar
//                     estrellas: polvo: cuántas estrellitas tenues se suman a las del catálogo · espejo: cuántas de las más brillantes se reflejan en el mar
//                     bebidas: cuantas copias a la vez · finas: cuántos modelos completos en memoria · cerca y lejos: metros hasta donde van completas y hasta donde se ven
//                     fino: a ti y a quien tengas enfrente (gente/pelo_fino.js) — cuantos: personas a la vez, además de ti · cabellos y tramos: los que lleva cada quien · a: metros a los que se ve
//                     espejos: vivos: cuántos reflejan a la vez · tienda: cuántos en la tienda de ropa · tope: puntos del lado mayor del reflejo · muestras: orillas suaves · alcance: metros · ritmo: 0 todos en cada cuadro, 1 el principal en cada
//                     uno y los demás se turnan (luz/vigia_espejos.js) · gente: cuántas personas salen completas frente a un espejo aunque haya gentío
//                     prisa: en cuántos cuadros se rehace al cambiar la hora · cima: jirones de la corona del volcán
import { nivelDe } from './aparato.js';

export const CALIDADES = {
  alta:  { nombre: 'alta',  sombras: 2048, radioSombra: 110, sombraPlantas: 2, dpr: 1.6, revelado: true,  veg: 1.00, gente: 190,
    mar: { radio: 50, coral: 2.7, detalle: 6, malla: 30, peces: 1.0, cupo: 1.0, lamina: 0.75 },
    nubes: { lado: 1920, trozos: 16, pasos: 150, pasosSol: 5, paso: [22, 0.0068], zancada: [110, 0.020], ruido: 128, mapa: 512, reflejo: 512, prisa: 8, cima: 56 }, estrellas: { polvo: 46000, espejo: 1600 },
    espejos: { vivos: 4, tienda: 4, tope: 2400, muestras: 4, alcance: 22, ritmo: 0, gente: 8 },
    platillos: { cuantos: 150, cerca: 9, medio: 34, aCerca: 1.9, aMedio: 5.5, lejos: 26 },
    bebidas: { cuantas: 224, finas: 16, cerca: 6, lejos: 20 }, fino: { cuantos: 2, cabellos: 18000, tramos: 16, a: 3.4 } },
  media: { nombre: 'media', sombras: 2048, radioSombra: 110, sombraPlantas: 3, dpr: 1.3, revelado: true,  veg: 0.75, gente: 140,
    mar: { radio: 44, coral: 2.1, detalle: 5, malla: 24, peces: 0.7, cupo: 0.75, lamina: 0.75 },
    nubes: { lado: 1440, trozos: 16, pasos: 120, pasosSol: 4, paso: [28, 0.0088], zancada: [120, 0.024], ruido: 96, mapa: 512, reflejo: 384, prisa: 8, cima: 44 }, estrellas: { polvo: 28000, espejo: 1000 },
    espejos: { vivos: 3, tienda: 3, tope: 1600, muestras: 4, alcance: 18, ritmo: 0, gente: 5 },
    platillos: { cuantos: 110, cerca: 6, medio: 22, aCerca: 1.7, aMedio: 4.4, lejos: 20 },
    bebidas: { cuantas: 160, finas: 12, cerca: 5, lejos: 16 }, fino: { cuantos: 1, cabellos: 10000, tramos: 14, a: 3.3 } },
  baja:  { nombre: 'baja',  sombras: 1024, radioSombra:  80, sombraPlantas: 6, dpr: 1.0, revelado: false, veg: 0.50, gente: 70,
    mar: { radio: 34, coral: 1.0, detalle: 3.5, malla: 16, peces: 0.4, cupo: 0.5, lamina: 0.5 },
    nubes: { lado: 960, trozos: 12, pasos: 84, pasosSol: 3, paso: [42, 0.0130], zancada: [140, 0.032], ruido: 64, mapa: 256, reflejo: 256, prisa: 10, cima: 30 }, estrellas: { polvo: 12000, espejo: 400 },
    espejos: { vivos: 2, tienda: 2, tope: 1100, muestras: 2, alcance: 12, ritmo: 1, gente: 3 },
    platillos: { cuantos: 60, cerca: 3, medio: 8, aCerca: 1.35, aMedio: 2.6, lejos: 13 },
    bebidas: { cuantas: 90, finas: 6, cerca: 3.2, lejos: 11 }, fino: { cuantos: 1, cabellos: 4500, tramos: 12, a: 3.3 } },
};

/** La calidad de esta visita: la que pide la dirección, la que eligió antes, o la que aguanta su equipo (se mide: nucleo/aparato.js). La portada usa esta misma. */
export function eligeCalidad(q) {
  let suya = null; try { suya = localStorage.getItem('isla-calidad'); } catch { /* sin memoria */ }
  const c = CALIDADES[q.get('calidad') || suya || (navigator.webdriver && !q.has('mide') ? matchMedia('(pointer: coarse)').matches ? 'baja' : 'alta' : nivelDe())] || CALIDADES.alta;
  const n = q.get('nubes'); return n === null ? c : { ...c, nubes: n === '0' ? null : n === '1' ? CALIDADES.baja.nubes : CALIDADES.alta.nubes };   // ?nubes= para comparar cuánto cuestan
}
