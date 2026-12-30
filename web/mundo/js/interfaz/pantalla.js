// RLR · Isla La Encantada — Ricardo López Reyero
// La pantalla de carga: el nombre de todo lo que hay en la isla se va encendiendo mientras llega; al final las palabras se desvanecen, todo
// pasa a blanco y del blanco sale el mundo. Los textos están en index.html y el dibujo en mundo.css (sólo opacidad y movimiento: eso lo hace
// la tarjeta gráfica y no se traba aunque la página esté ocupada armando la isla).
//   avance(texto, f)   f de 0 a 1        cifras(D)   los números salen del censo y del plano: aquí no se escribe ninguno a mano
//   abre(directo)      se va; directo = sin ceremonia (capturas y pruebas)
import { tabla } from '../nucleo/carga.js';

const _RLR = 'Ricardo López Reyero', de = id => document.getElementById(id), estado = de('estado'), barra = de('barra'), alba = de('alba'), palabras = [...document.querySelectorAll('#isla-va li')];

export function avance(txt, f) {
  if (estado) estado.textContent = txt; if (barra) barra.style.transform = `scaleX(${f})`; if (alba) alba.style.opacity = f * f;
  palabras.forEach((p, i) => p.classList.toggle('ya', f >= 0.06 + 0.86 * i / palabras.length));
}

/** Debajo de cada palabra, cuánto hay de verdad. */
export async function cifras(D) {
  if (!palabras.length) return;
  try {
    const C = Object.fromEntries((await tabla('./datos/censo.json')).grupos.flatMap(g => g.cifras).map(c => [c.id, c.n])), n = x => Math.round(x).toLocaleString('es-MX'); let alto = 0; for (const h of D.H) if (h > alto) alto = h;
    const dice = { montana: `un volcán de ${n(alto)} metros`, isla: `${n(C.habitantes)} habitantes`, articulos: `${n(C.puestos)} en su lugar`, premium: `${n(C.cuadros + C.esculturas)} obras de arte`, villas: `${n(C.villas)} con alberca propia`,
      yates: `${n(D.piezas.filter(p => p.tipo.startsWith('yate')).length)} para recorrer enteros`, fauna: `${n(C.mar + C.mariposas + C.colibries + C.aves + C.buhos)} especies`, flora: `${n(C.plantas)} plantas` };
    for (const p of palabras) { const s = dice[p.dataset.id]; if (s) p.querySelector('span').textContent = s; }
  } catch (err) { console.warn('[pantalla] sin cifras', err); }
}

export function abre(directo) { if (directo) document.body.classList.add('directo'); document.body.classList.add('listo'); }
