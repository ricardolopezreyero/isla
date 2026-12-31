// RLR · Isla La Encantada — Ricardo López Reyero
// La caja donde se escribe en el chat (con visitantes y con habitantes). Crece sola con lo que se escribe, acepta emojis donde está el cursor, y las imágenes y los GIF
// que se pegan o que manda el teclado del celular (por eso no es un <textarea>: ahí el teclado no deja mandar GIF).
//   const c = creaCaja({ dice, tope, alMandar, alCambiar, alPegar(archivos), alSubir })
//   c.e el elemento · c.value leer o poner · c.mete(texto) donde está el cursor · c.enfoca() · c.vacia
// Enter manda y Mayús + Enter (o Alt + Enter) hace otro renglón. Todo entra como puro texto: nada de lo que se pegue se vuelve código.
const _RLR = 'Ricardo López Reyero';
export const escribiendo = e => { const t = e?.target; return !!t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName || '')); };

export function creaCaja({ dice = 'Escribe…', etiqueta = 'Tu mensaje', tope = 2000, alMandar = () => {}, alCambiar = () => {}, alPegar = null, alSubir = null, alSalir = null, alTab = null }) {
  const e = document.createElement('div'); e.className = 'pl-caja'; e.contentEditable = 'true'; e.setAttribute('role', 'textbox'); e.setAttribute('aria-multiline', 'true'); e.setAttribute('aria-label', etiqueta); e.dataset.dice = dice; e.dataset.vacia = '1';
  e.enterKeyHint = 'send'; e.spellcheck = true; e.setAttribute('autocapitalize', 'sentences'); e.setAttribute('autocorrect', 'on');
  let sitio = null, compone = false;
  /** El texto tal cual se ve: cada <br> y cada bloque que mete el navegador es un renglón. */
  function lee() {
    let t = ''; const anda = (n, primero) => { for (const h of n.childNodes) { if (h.nodeType === 3) t += h.data; else if (h.nodeName === 'BR') t += h === e.lastChild && t && !t.endsWith('\n') ? '' : '\n'; else if (h.nodeType === 1) { if (/^(DIV|P)$/.test(h.nodeName) && t && !t.endsWith('\n') && h !== primero) t += '\n'; if (h.childNodes.length === 1 && h.firstChild.nodeName === 'BR') t += t.endsWith('\n') || h === e.firstChild ? '\n' : ''; else anda(h); } } };
    anda(e, e.firstChild); return t.replace(/\u00a0/g, ' ');
  }
  const guardaSitio = () => { const s = getSelection(); if (s.rangeCount && e.contains(s.anchorNode)) sitio = s.getRangeAt(0).cloneRange(); };
  function alFinal() { const r = document.createRange(), s = getSelection(); r.selectNodeContents(e); r.collapse(false); s.removeAllRanges(); s.addRange(r); sitio = r.cloneRange(); }
  /** Lo que se metió por fuera (imágenes del teclado, formato) se saca: sólo se queda el texto. */
  function limpia() {
    const im = [...e.querySelectorAll('img')]; if (im.length) { const l = im.map(i => i.src).filter(u => /^(data:image\/|blob:|https:)/.test(u)); im.forEach(i => i.remove()); if (alPegar && l.length) Promise.all(l.map(u => fetch(u).then(r => r.blob()).catch(() => null))).then(b => { b = b.filter(x => x && /^image\//.test(x.type)); if (b.length) alPegar(b); }); }
    if (e.querySelector('*:not(br):not(div):not(p)')) { const t = lee(); e.textContent = t; alFinal(); }
  }
  function cambio() { limpia(); let t = lee(); if (t.length > tope) { t = t.slice(0, tope); e.textContent = t; alFinal(); } const nada = !t || t === '\n'; e.dataset.vacia = nada ? '1' : ''; if (nada && e.innerHTML && !compone) e.textContent = ''; alCambiar(nada ? '' : t); }
  /** `callado`: sin pedir el cursor. En el celular eso abriría el teclado encima de los emojis. */
  function mete(t, callado = false) {
    t = String(t).slice(0, tope); if (callado && document.activeElement !== e) { const r = sitio && e.contains(sitio.startContainer) ? sitio : document.createRange(); if (r !== sitio) { r.selectNodeContents(e); r.collapse(false); } r.deleteContents(); const n = document.createTextNode(t); r.insertNode(n); r.setStartAfter(n); r.collapse(true); sitio = r; cambio(); e.scrollTop = e.scrollHeight; return; }
    const s = getSelection(); if (document.activeElement !== e) e.focus({ preventScroll: true }); if (sitio && e.contains(sitio.startContainer)) { s.removeAllRanges(); s.addRange(sitio); } else alFinal(); if (!document.execCommand('insertText', false, t)) { const r = s.getRangeAt(0); r.deleteContents(); const n = document.createTextNode(t); r.insertNode(n); r.setStartAfter(n); r.collapse(true); s.removeAllRanges(); s.addRange(r); } guardaSitio(); cambio();
  }
  /** Quita la última letra o emoji completo. */
  function borraUno() { const t = lee(); if (!t) return; const l = globalThis.Intl?.Segmenter ? [...new Intl.Segmenter('es').segment(t)].map(x => x.segment) : [...t]; l.pop(); e.textContent = l.join(''); sitio = null; cambio(); }
  /** Lo que está escrito justo antes del cursor (para sugerir). */
  function antes() { const s = getSelection(); if (!s.rangeCount || !s.isCollapsed || !e.contains(s.anchorNode) || s.anchorNode.nodeType !== 3) return ''; return s.anchorNode.data.slice(0, s.anchorOffset); }
  function cambiaAntes(n, t) { const s = getSelection(), r = s.getRangeAt(0); r.setStart(s.anchorNode, s.anchorOffset - n); s.removeAllRanges(); s.addRange(r); sitio = r.cloneRange(); mete(t); }
  e.addEventListener('compositionstart', () => { compone = true; }); e.addEventListener('compositionend', () => { compone = false; cambio(); });
  e.addEventListener('input', () => { guardaSitio(); if (!compone) cambio(); else { e.dataset.vacia = ''; alCambiar(lee()); } }); e.addEventListener('keyup', guardaSitio); e.addEventListener('pointerup', guardaSitio); e.addEventListener('blur', guardaSitio);
  e.addEventListener('keydown', ev => {
    if (ev.isComposing || ev.keyCode === 229) return;
    if (ev.key === 'Enter') { ev.preventDefault(); if (ev.shiftKey || ev.altKey) { if (!document.execCommand('insertLineBreak')) mete('\n'); guardaSitio(); cambio(); e.scrollTop = e.scrollHeight; } else alMandar(); }
    else if (ev.key === 'Tab' && !ev.shiftKey && alTab?.()) ev.preventDefault();
    else if (ev.key === 'ArrowUp' && e.dataset.vacia && alSubir) { if (alSubir()) ev.preventDefault(); }
    else if (ev.key === 'Escape' && alSalir?.()) { ev.preventDefault(); ev.stopPropagation(); }
    else if ((ev.ctrlKey || ev.metaKey) && /^[biu]$/i.test(ev.key)) ev.preventDefault();                                 // nada de negritas
  });
  e.addEventListener('beforeinput', ev => {
    if (ev.inputType === 'insertParagraph') { ev.preventDefault(); alMandar(); return; }                                  // el Enter de algunos teclados de celular llega sólo así
    if (/^format/.test(ev.inputType)) ev.preventDefault();
  });
  const recibe = (ev, d) => { const l = [...(d?.files || [])].filter(f => /^image\//.test(f.type)); if (l.length && alPegar) { ev.preventDefault(); alPegar(l); return; } const t = d?.getData('text/plain'); ev.preventDefault(); if (t) mete(t.replace(/\r\n?/g, '\n')); };
  e.addEventListener('paste', ev => recibe(ev, ev.clipboardData)); e.addEventListener('drop', ev => { ev.stopPropagation(); recibe(ev, ev.dataTransfer); });
  return { e, mete, borraUno, antes, cambiaAntes, enfoca() { e.focus({ preventScroll: true }); if (!sitio) alFinal(); }, get vacia() { return !lee().trim(); }, get value() { const t = lee(); return t === '\n' ? '' : t; }, set value(t) { e.textContent = t || ''; sitio = null; if (t && document.activeElement === e) alFinal(); cambio(); }, set etiqueta(t) { e.dataset.dice = t; e.setAttribute('aria-label', t); } };
}
