// RLR · Isla La Encantada — Ricardo López Reyero
// La comida en el catálogo: cada platillo es un modelo por estado (mundo/modelos/platillos/<id>.<0–4>.glb). Las miniaturas usan la versión de media
// distancia; el visor, la fina, con sus cinco botones: entero, tres mordidas y vacío.       ?ver=burger_wagyu&estado=2 abre uno en ese estado
import { modelo, texturasListas } from '../mundo/js/nucleo/carga.js';

const RUTA = '../mundo/modelos/platillos/', NOMBRES = ['Entero', '1 mordida', '2 mordidas', '3 mordidas', 'Se acabó'], hechos = new Map();
/** El plato en ese estado, ya con sus materiales. `nivel`: «medio» o «cerca». */
export function platillo(id, estado, viste, nivel = 'cerca') {
  const k = `${id}.${estado}.${nivel}`;
  if (!hechos.has(k)) hechos.set(k, modelo(`${RUTA}${id}.${estado}.glb`).then(async g => { const o = viste(g.scene.getObjectByName(nivel)); await texturasListas(20); return o; }));      // sin su textura la foto saldría gris
  return hechos.get(k);
}
/** Los cinco botones del visor. `pon(estado)` cambia el modelo. */
export function botones(caja, estado, pon) {
  caja.hidden = false; caja.replaceChildren(...NOMBRES.map((n, e) => Object.assign(document.createElement('button'), { textContent: n, onclick() { marca(e); pon(e); } })));
  const marca = e => [...caja.children].forEach((b, i) => { b.classList.toggle('activo', i === e); b.setAttribute('aria-pressed', i === e); }); marca(estado);
}
