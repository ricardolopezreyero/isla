// RLR · Isla La Encantada — Ricardo López Reyero
// «Guarda tu avatar y tu lugar»: se le ofrece a quien entró como invitado justo cuando ya tiene algo que perder —su primera plática, ropa o una villa—, no a los tantos minutos.
// Dentro de TikTok, Instagram… Google no deja entrar: ahí se abre la isla en su navegador, con su avatar, su ropa y el punto donde está. En Android se abre sola; en iPhone esas apps
// no dejan, y se copia la liga. En un navegador de verdad, el botón lleva a entrar con su cuenta y al volver sigue en el mismo punto.
//   const g = montaGuardaLugar(raiz, mundo)     g.gano('platica' | 'ropa' | 'villa')  lo llaman la plática, el clóset y Contratar (mundo.gano)     g.actualiza(dt) cada cuarto de segundo (ui.js)
// Espera a que no haya nada abierto, sale a lo más una vez al día y se quita de un toque.   ?lugar=1 la enseña de una vez (para las pruebas)
import { enApp, salida } from '../nucleo/llegada.js';

const _RLR = 'Ricardo López Reyero', CALMA = 1.5, lee = k => { try { return localStorage.getItem(k) || ''; } catch { return ''; } }, el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt) e.textContent = txt; return e; };
const TIENE = { platica: 'Ya conoces a alguien aquí.', ropa: 'Ya tienes ropa nueva.', villa: 'Ya tienes dónde quedarte.' };
const OCUPADO = '.mapa:not(.oculto), .ch-panel:not(.oculto), .recibe, .velo-viaje.va';

export function montaGuardaLugar(raiz, mundo = null) {
  const app = enApp(), hoy = new Date().toDateString(), ya = new URLSearchParams(location.search).get('lugar') === '1', nada = { gano() {}, actualiza() {} }; if (lee('ct_sesion') || (!ya && lee('isla-lugar') === hoy)) return nada;
  let tiene = '', calma = 0, salio = false;
  function sale() {
    salio = true; const yo = lee('isla-yo'), { android, liga, abre } = salida(yo, { sitio: lee('isla-sitio'), ropa: mundo?.closet?.puesto || '' }), c = el('aside', 'guarda-lugar'), va = !app ? el('a', 'va', 'Entrar con mi cuenta') : android ? el('a', 'va', 'Abrir en mi navegador') : el('button', 'va', 'Copiar la liga'), no = el('button', 'no', 'Ahora no');
    const dice = el('p', '', `${TIENE[tiene] ? TIENE[tiene] + ' ' : ''}${!app ? 'Entra con tu cuenta y lo encuentras todo cuando vuelvas.' : android ? 'Ábrela en tu navegador y entra con tu cuenta: sigues igual y en este mismo punto.' : 'Copia la liga, pégala en Safari y entra con tu cuenta: sigues igual y en este mismo punto.'}`);
    c.setAttribute('role', 'dialog'); c.setAttribute('aria-label', 'Guarda tu avatar y tu lugar'); no.type = 'button'; if (!app) va.href = '/?sigue=' + encodeURIComponent('/mundo/'); else if (android) va.href = abre; else va.type = 'button'; no.onclick = () => c.remove();
    if (app && !android) va.onclick = async () => { let ok = true; try { await navigator.clipboard.writeText(liga); } catch { const t = el('textarea'); t.value = liga; document.body.append(t); t.select(); try { ok = document.execCommand('copy'); } catch { ok = false; } t.remove(); } va.textContent = ok ? 'Copiada' : 'Copiar la liga'; dice.textContent = ok ? 'Ahora pégala en Safari. Es sólo tuya.' : 'No se pudo copiar. Escribe en Safari: isla.capitaltorreon.com'; };
    const f = el('div'); f.append(va, no); c.append(el('b', '', 'Guarda tu avatar y tu lugar'), dice, f); for (const t of ['pointerdown', 'touchstart', 'keydown', 'click']) c.addEventListener(t, x => x.stopPropagation()); raiz.append(c); try { localStorage.setItem('isla-lugar', hoy); } catch { /* sin memoria */ }
  }
  if (ya) sale();
  const api = { gano(que) { if (!salio && que !== tiene) tiene = que; }, actualiza(dt) { if (!tiene || salio) return; calma = document.querySelector(OCUPADO) ? 0 : calma + dt; if (calma > CALMA) sale(); } };
  if (mundo) mundo.gano = api.gano; return api;
}
