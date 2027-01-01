// RLR · Isla La Encantada — Ricardo López Reyero
// La carta de bebidas: se lee por grupos, se filtra por lo que va con la hora y al tocar un renglón se abre su ficha con foto y precio (contrata.js) y se pide.
// Los nombres y las descripciones salen de data/bebidas.json. La abre capa_bebidas.js (tecla B, el botón o la carta que está en la barra).
//   const carta = creaCartaBebidas(mundo, lista, { pide(sitio, id), zonaDe(sitio), hora() })      carta.abre(sitio)
import { escribiendo } from '../social/caja.js';
import { catalogo } from '../nucleo/precios.js';
import { precio } from './contrata.js';
import { VASOS } from '../objetos/bebidas_vasos.js';

const ZONAS = { bar: 'En la barra', playa: 'En la playa', alberca: 'Junto a la alberca', restaurante: 'En tu mesa', villa: 'En tu villa', yate: 'A bordo', cuarto: 'En tu habitación', spa: 'En el spa' };
const HORAS = { m: 'para la mañana', d: 'para el mediodía', a: 'para el atardecer', n: 'para la noche' };
const limpia = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

/** El vaso en miniatura: su silueta con los colores del líquido, tal como sale en la mesa. */
function dibujo(b) {
  const v = VASOS[b.vaso], alto = v.fuera[v.fuera.length - 1][1], k = 34 / Math.max(alto, 9), X = r => (r * k).toFixed(1), Y = y => (36 - y * k).toFixed(1), der = v.fuera.map(([r, y]) => `${X(r)},${Y(y)}`), izq = [...v.fuera].reverse().map(([r, y]) => `-${X(r)},${Y(y)}`);
  const ll = v.lleno, dentro = v.dentro.filter(([, y]) => y <= ll), ult = dentro[dentro.length - 1] || v.dentro[0], sig = v.dentro.find(([, y]) => y > ll) || ult, t = sig === ult ? 0 : (ll - ult[1]) / (sig[1] - ult[1]), borde = [...dentro, [ult[0] + (sig[0] - ult[0]) * t, ll]];
  const liq = [...borde.map(([r, y]) => `${X(r)},${Y(y)}`), ...[...borde].reverse().map(([r, y]) => `-${X(r)},${Y(y)}`)].join(' '), y0 = v.dentro[0][1], id = 'g_' + b.id, e = b.espuma?.split(' ');
  return `<svg viewBox="-20 -2 40 40" aria-hidden="true"><defs><linearGradient id="${id}" x1="0" y1="1" x2="0" y2="0">${b.capas.map(([q, c]) => `<stop offset="${q}" stop-color="${c}"/>`).join('')}</linearGradient></defs>`
    + `${v.de ? '' : `<polygon points="${liq}" fill="url(#${id})"/>${e ? `<rect x="-${X(borde[borde.length - 1][0])}" y="${Y(ll)}" width="${(borde[borde.length - 1][0] * 2 * k).toFixed(1)}" height="${Math.max(1.4, e[0] * k).toFixed(1)}" fill="${e[1]}"/>` : ''}`}<polygon points="${[...der, ...izq].join(' ')}" fill="${v.de ? `url(#${id})` : 'none'}" stroke="#fff" stroke-opacity=".62" stroke-width=".8" stroke-linejoin="round"/></svg>`;
}

export function creaCartaBebidas(mundo, lista, { pide, zonaDe, hora }) {
  const ui = document.getElementById('ui'); if (!ui || !mundo.hoja) return null;
  const hoja = document.createElement('section'); hoja.className = 'mapa carta bebidas oculto'; let lista_ = false, para = null, filtro = '', ahora = '';
  hoja.innerHTML = '<div class="hoja"><button class="cierra" aria-label="Cerrar">×</button><h2>Carta de bebidas</h2><p></p><div class="busca"><input type="search" placeholder="Buscar: piña, mezcal, café…" aria-label="Buscar una bebida"><button class="va" aria-pressed="false">Para esta hora</button></div><nav></nav><div class="platos"></div></div>';
  const $ = q => hoja.querySelector(q), busca = $('input'), va = $('.va'), nav = $('nav'), platos = $('.platos'), dice = $('.hoja > p');
  const boton = document.createElement('button'); boton.className = 'pide-carta oculto'; const tactil = matchMedia('(pointer: coarse)').matches; boton.innerHTML = `${tactil ? '' : '<kbd>B</kbd>'}Carta de bebidas`;
  function arma() {
    lista_ = true; const grupos = []; for (const b of lista) { let g = grupos.find(x => x.nombre === b.grupo); if (!g) grupos.push(g = { nombre: b.grupo, l: [] }); g.l.push(b); }
    nav.innerHTML = grupos.map((g, i) => `<button data-g="${i}">${g.nombre}</button>`).join('');
    platos.innerHTML = grupos.map((g, i) => `<section data-g="${i}"><h3>${g.nombre}</h3>${g.l.map(b => `<button class="trago" data-id="${b.id}" data-horas="${b.horas}" data-t="${limpia(`${b.nombre} ${b.texto} ${b.grupo}`)}">${dibujo(b)}<span><b>${b.nombre}</b>${b.texto}${b.sin_alcohol ? ' <em>Sin alcohol</em>' : ''}</span><i class="pr-va"></i></button>`).join('')}</section>`).join('');
  }
  /** El precio de cada una, en cuanto está la lista. */
  const precios = () => catalogo().then(c => { for (const b of platos.querySelectorAll('.trago')) { const a = c.de.get('b_' + b.dataset.id); if (a) b.querySelector('.pr-va').replaceChildren(precio(a, c)); } }).catch(() => {});
  const pinta = () => { for (const s of platos.children) { let n = 0; for (const b of s.querySelectorAll('.trago')) { const si = (!filtro || b.dataset.t.includes(filtro)) && (!ahora || b.dataset.horas.includes(ahora)); b.hidden = !si; n += si; } s.hidden = !n; } };
  busca.oninput = () => { filtro = limpia(busca.value.trim()); pinta(); };
  va.onclick = () => { ahora = ahora ? '' : hora(); va.setAttribute('aria-pressed', !!ahora); pinta(); };
  nav.onclick = e => { const g = e.target.dataset.g; if (g) platos.children[g].scrollIntoView({ block: 'start', behavior: 'smooth' }); };
  platos.onclick = e => { const b = e.target.closest('.trago'); if (!b) return; if (mundo.contrata) mundo.contrata.abre('b_' + b.dataset.id); else if (pide(para, b.dataset.id)) mundo.hoja(null); };
  boton.onclick = e => { e.stopPropagation(); boton.blur(); api.abre(junto); }; ui.append(boton);
  const tecla = e => { if (e.code !== 'KeyB' || escribiendo(e)) return; if (!hoja.classList.contains('oculto')) mundo.hoja(null); else if (junto) api.abre(junto); };
  window.addEventListener('keydown', tecla);
  let junto = null, visto = false;
  const api = {
    hoja,
    abre(s) {
      if (!lista_) { arma(); precios(); } para = s && !s.carta ? s : null; const z = para && zonaDe(para); dice.textContent = para ? `${ZONAS[z] || 'Aquí mismo'} · toca una y te la traen` : 'Acércate a una mesa, a la barra o a tu camastro para pedir'; va.textContent = `Lo de esta hora`; va.title = HORAS[hora()];
      mundo.hoja(hoja); hoja.scrollTop = 0; return true;
    },
    actualiza(dt, s) { junto = s; const si = !!s; if (si !== visto) { visto = si; boton.classList.toggle('oculto', !si); } },
    quita() { window.removeEventListener('keydown', tecla); if (!hoja.classList.contains('oculto')) mundo.hoja(null); hoja.remove(); boton.remove(); },
  };
  return api;
}
