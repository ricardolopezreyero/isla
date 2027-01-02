// RLR · Isla La Encantada — Ricardo López Reyero
// «Guarda tu lugar»: quien entró como invitado desde TikTok, Instagram… lleva un rato adentro y se le ofrece abrir la isla en su navegador, donde sí puede entrar con su cuenta.
// Sale una vez al día, a los 3 minutos, y se quita de un toque. En Android se abre sola; en iPhone esas apps no dejan, y se copia la liga.
//   montaGuardaLugar(raiz)      ?lugar=1 la enseña de una vez (para las pruebas)
import { enApp, salida } from '../nucleo/llegada.js';
const _RLR = 'Ricardo López Reyero', lee = k => { try { return localStorage.getItem(k) || ''; } catch { return ''; } }, el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt) e.textContent = txt; return e; };

export function montaGuardaLugar(raiz) {
  const app = enApp(), hoy = new Date().toDateString(), ya = new URLSearchParams(location.search).get('lugar') === '1'; if (!app || lee('ct_sesion') || (!ya && lee('isla-lugar') === hoy)) return;
  setTimeout(() => {
    const { android, liga, abre } = salida(lee('isla-yo')), c = el('aside', 'guarda-lugar'), va = android ? el('a', 'va', 'Abrir en mi navegador') : el('button', 'va', 'Copiar la liga'), no = el('button', 'no', 'Ahora no'), dice = el('p', '', android ? 'Abre la isla en tu navegador y entra con tu cuenta. Así la encuentras cuando quieras.' : 'Copia la liga, pégala en Safari y entra con tu cuenta. Así la encuentras cuando quieras.');
    const e = el('style'); e.textContent = '.guarda-lugar{position:fixed;z-index:60;left:50%;top:max(14px,env(safe-area-inset-top));transform:translateX(-50%);width:min(420px,calc(100vw - 28px));box-sizing:border-box;padding:16px 18px;border-radius:18px;background:rgba(11,26,36,.94);border:1px solid rgba(242,179,91,.5);color:#f4ead8;font:400 15px/1.4 Inter,system-ui,sans-serif;box-shadow:0 18px 50px rgba(0,0,0,.45)}.guarda-lugar b{display:block;font-size:18px;margin-bottom:4px}.guarda-lugar p{margin:0 0 12px}.guarda-lugar div{display:flex;gap:10px;align-items:center}.guarda-lugar .va,.guarda-lugar .no{min-height:44px;padding:0 18px;border-radius:999px;border:0;font:600 15px Inter,system-ui,sans-serif;cursor:pointer;display:inline-flex;align-items:center;text-decoration:none}.guarda-lugar .va{background:#f2b35b;color:#1b1408}.guarda-lugar .no{background:none;color:inherit;text-decoration:underline;text-underline-offset:4px}';
    c.setAttribute('role', 'dialog'); c.setAttribute('aria-label', 'Guarda tu lugar en la isla'); va.type = no.type = 'button'; if (android) { va.removeAttribute('type'); va.href = abre; } no.onclick = () => c.remove();
    if (!android) va.onclick = async () => { let ok = true; try { await navigator.clipboard.writeText(liga); } catch { const t = el('textarea'); t.value = liga; document.body.append(t); t.select(); try { ok = document.execCommand('copy'); } catch { ok = false; } t.remove(); } va.textContent = ok ? 'Copiada' : 'Copiar la liga'; dice.textContent = ok ? 'Ahora pégala en Safari.' : 'No se pudo copiar. Escribe en Safari: isla.capitaltorreon.com'; };
    const f = el('div'); f.append(va, no); c.append(e, el('b', '', '¿Te gustó? Guarda tu lugar'), dice, f); for (const t of ['pointerdown', 'touchstart', 'keydown', 'click']) c.addEventListener(t, x => x.stopPropagation()); raiz.append(c); try { localStorage.setItem('isla-lugar', hoy); } catch { /* sin memoria */ }
  }, ya ? 0 : 180000);
}
