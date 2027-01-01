// RLR · Isla La Encantada — Ricardo López Reyero
// Lo que se ve al llamar a alguien: la hoja «Llamar» (tecla R), el aviso de que ya viene y el globo con lo que te ofrece. Quién viene y qué hace: gente/capa_llamadas.js.
//   const P = creaLlama(mundo, { llama, cancela, elige, carrito, callados, calla })
//   P.abre(dice?) · P.alterna()      la hoja        P.avisa(texto, seguir?)      un aviso chico (con `seguir` se queda hasta P.calla())
//   P.viene(nombre, oficio, segundos) · P.van(a dónde, metros)                   P.globo(o, texto, botones | null, segundos)  · P.callaGlobo()
// Los botones del globo también se escogen con 1, 2, 3… sin soltar el ratón, y con la cruceta del control.
import { SERVICIOS } from '../gente/llamadas.js';
import { escribiendo } from '../social/caja.js';

const _RLR = 'Ricardo López Reyero';
const el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt !== undefined) e.textContent = txt; return e; };
const bot = (txt, f, c = '') => { const b = el('button', c, txt); b.type = 'button'; b.onclick = f; return b; };
const tiempo = s => (s < 50 ? `en ${s} segundos` : 'en un minuto');

export function creaLlama(mundo, M) {
  const ui = document.getElementById('ui'), lienzo = document.querySelector('.charla'), nada = () => {};
  if (!ui || mundo.q.has('captura') || !mundo.hoja) return { abre: nada, alterna: nada, avisa: nada, calla: nada, viene: nada, van: nada, callaGlobo() { this.botones = []; }, globo(o, t, b) { this.botones = (b || []).map(x => x[0]); this.texto = t; }, botones: [], actualiza: nada, desmonta: nada };
  const tactil = matchMedia('(pointer: coarse)').matches;

  // ── La hoja ──
  const h = el('section', 'mapa llamar oculto'), hoja = el('div', 'hoja'), x = bot('×', null, 'cierra'), dice = el('p', 'll-dice'), caja = el('div', 'll-quien'), pie = el('label', 'll-calla'), casilla = el('input');
  h.setAttribute('aria-label', 'Llamar a alguien'); x.setAttribute('aria-label', 'Cerrar'); dice.setAttribute('role', 'status'); casilla.type = 'checkbox';
  for (const id in SERVICIOS) { const S = SERVICIOS[id], b = bot('', () => { mundo.hoja(null); M.llama(id); }, 'll-uno'); b.dataset.id = id; b.append(el('b', '', S.nombre), el('span', '', S.lema)); caja.append(b); }
  casilla.onchange = () => M.calla(casilla.checked); pie.append(casilla, ' Prefiero que nadie se acerque si no lo llamo'); hoja.append(x, el('h2', '', '¿A quién llamamos?'), dice, caja, pie); h.append(hoja);

  // ── El aviso ──
  const aviso = el('div', 'll-aviso oculto'), texto = el('span'), menos = bot('Cancelar', () => M.cancela()), carro = bot('En carrito', () => M.carrito(), 'oculto'); let tAviso = 0, dicho = ''; aviso.setAttribute('role', 'status'); aviso.append(texto, carro, menos); ui.append(aviso);
  function pon(t, conCancelar, enCarro = false, fin = 'Cancelar') { if (t !== dicho) { dicho = t; texto.textContent = t; } menos.textContent = fin; menos.classList.toggle('oculto', !conCancelar); carro.classList.toggle('oculto', !enCarro); aviso.classList.remove('oculto'); }

  // ── El globo ──
  const globo = el('div', 'ch-globo invita ll-globo oculto'); let dueno = null, tGlobo = 0, ops = []; globo.addEventListener('pointerdown', e => e.stopPropagation()); (lienzo || ui).append(globo);
  const api = {
    hoja: h, get abierta() { return h.isConnected && !h.classList.contains('oculto'); }, get botones() { return ops.map(o => o[0]); }, get texto() { return globo.classList.contains('oculto') ? '' : globo.firstChild?.textContent || ''; }, get aviso() { return aviso.classList.contains('oculto') ? '' : texto.textContent; },
    abre(que = '') { dice.textContent = que || (tactil ? 'Llegan hasta donde estés.' : 'Llegan caminando hasta donde estés.'); casilla.checked = M.callados(); mundo.hoja(h); },
    alterna() { api.abierta ? mundo.hoja(null) : api.abre(); },
    avisa(t, seguir = false) { pon(t, seguir); tAviso = seguir ? 1e9 : 4.5; }, calla() { aviso.classList.add('oculto'); dicho = ''; tAviso = 0; },
    viene(quien, oficio, seg) { pon(`Viene ${quien}, ${oficio.toLowerCase()}. Llega ${tiempo(seg)}`, true); tAviso = 1e9; },
    van(a, m) { pon(`${a}: ${m > 90 ? `faltan ${Math.max(1, Math.round(m / 87))} min` : 'ya casi'}`, true, m > 170, 'Aquí me quedo'); tAviso = 1e9; },
    globo(o, t, botones, seg = 0) {
      globo.textContent = ''; globo.append(el('span', '', t)); ops = botones || []; dueno = o; tGlobo = seg || 1e9; globo.classList.toggle('conBotones', ops.length > 0);
      if (ops.length) { const f = el('div', 'ch-si'); ops.forEach(([id, txt], i) => { const b = bot(txt, () => M.elige(id), i === 0 ? 'oro' : ''); b.dataset.id = id; if (!tactil) b.prepend(el('kbd', '', String(i + 1))); f.append(b); }); globo.append(f); }
      globo.classList.remove('oculto');
    },
    callaGlobo() { if (ops.length || tGlobo > 1e8) { globo.classList.add('oculto'); ops = []; dueno = null; tGlobo = 0; } },
    actualiza(dt) {
      if (tAviso > 0 && (tAviso -= dt) <= 0) api.calla(); if (!dueno) return; if ((tGlobo -= dt) <= 0 || !dueno.obj) { globo.classList.add('oculto'); dueno = null; ops = []; return; }
      const ve = mundo.capas.charla?.sobre ? mundo.capas.charla.sobre(globo, dueno, 0.42) : true;      // si volteas a otro lado, los botones se quedan a la mano, abajo
      if (globo.suelto === ve) { globo.suelto = !ve; globo.classList.toggle('abajo', !ve && ops.length > 0); globo.style.visibility = ve || ops.length ? '' : 'hidden'; } if (!ve) globo.style.transform = '';
    },
    desmonta() { removeEventListener('keydown', tecla); globo.remove(); aviso.remove(); h.remove(); },
  };
  function tecla(e) { if (!ops.length || e.ctrlKey || e.metaKey || e.altKey || escribiendo(e) || document.querySelector('#ui > .mapa:not(.oculto)')) return; const n = /^(?:Digit|Numpad)([1-9])$/.exec(e.code), o = n && ops[n[1] - 1]; if (o) { e.preventDefault(); M.elige(o[0]); } }
  addEventListener('keydown', tecla); globo.suelto = false; return api;
}
