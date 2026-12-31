// RLR · Isla La Encantada — Ricardo López Reyero
// Lo que se abre con la carita junto a donde se escribe: todos los emojis (con buscador en español, los que más usas y tono de piel), los animados de la isla y tus GIF.
//   const x = creaPaletas({ alEmoji(e), alBorrar(), alAnimado(nombre, emoji), alGif(gif), alArchivo(), graba(), gif: true })      x.e · x.abre(cual) · x.cierra() · x.alterna() · x.abierto
//   rapidos() → seis reacciones a la mano · uso(e) lo anota entre los tuyos · misGif.guarda(foto) lo deja en tu colección (sólo en este aparato)
import { gustos } from '../nucleo/gustos.js';
import { ANIMADOS, animado } from './animados.js';

const _RLR = 'Ricardo López Reyero', EMPIEZA = ['❤️', '😂', '👍', '😮', '😢', '🙏', '😍', '🥳', '🔥', '👏', '🌴', '🥥', '🌅', '🐬', '🍹', '✨'], NAV = ['🙂', '👋', '🌴', '🍹', '⛵', '🏄', '💡', '❤️', '🏁'];
const el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt != null) e.textContent = txt; return e; }, bot = (c, txt, dice, f) => { const b = el('button', c, txt); b.type = 'button'; if (dice) { b.title = dice; b.setAttribute('aria-label', dice); } b.onclick = f; return b; };
export const sinAcento = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
let datos = null; const trae = () => datos ||= fetch('./datos/emojis.json').then(r => r.json()).catch(err => { datos = null; throw err; });
const mios = () => { const m = gustos.lee('emojis', {}); return Object.keys(m).sort((a, b) => m[b] - m[a]); };
export function uso(e) { const m = { ...gustos.lee('emojis', {}) }, l = Object.keys(m); m[e] = (m[e] || 0) + 1; if (l.length > 40) delete m[l.sort((a, b) => m[a] - m[b]).find(x => x !== e)]; gustos.pon('emojis', m); }
export const rapidos = () => EMPIEZA.slice(0, 6);
/** Busca por nombre: [[emoji, nombre]…]. Primero los que empiezan así. */
export async function busca(txt, cuantos = 60) {
  const q = sinAcento(txt).split(/\s+/).filter(Boolean), l = []; if (!q.length) return l; const d = await trae();
  for (const g of d.grupos) for (const e of g.lista) { let n = 0; const p = ' ' + e[2]; if (q.every(x => { const i = p.indexOf(' ' + x); if (i < 0) return false; n += i ? 1 : 0; return true; })) l.push([n - (e[2].startsWith(q[0]) ? 2 : 0) - (gustos.lee('emojis', {})[e[0]] ? 3 : 0), e]); } return l.sort((a, b) => a[0] - b[0]).slice(0, cuantos).map(x => x[1]);
}

/** Tus GIF: los que has mandado o hecho, en la base de este navegador. */
export const misGif = (() => {
  const abre = () => new Promise((si, no) => { const p = indexedDB.open('isla-gif', 1); p.onupgradeneeded = () => p.result.createObjectStore('gif', { keyPath: 't' }); p.onsuccess = () => si(p.result); p.onerror = () => no(p.error); }), hace = (modo, f) => abre().then(b => new Promise((si, no) => { const t = b.transaction('gif', modo), r = f(t.objectStore('gif')); t.oncomplete = () => { b.close(); si(r?.result); }; t.onerror = t.onabort = () => { b.close(); no(t.error); }; }));
  return {
    lista: () => hace('readonly', s => s.getAll()).then(l => l.reverse(), () => []), quita: t => hace('readwrite', s => s.delete(t)).catch(() => {}), vacia: () => hace('readwrite', s => s.clear()),
    async guarda({ bytes, w, h, mini, tipo }) { const l = await this.lista(); if (l.some(x => x.bytes.length === bytes.length && x.mini === mini)) return; for (const x of l.slice(29)) await this.quita(x.t); return hace('readwrite', s => s.put({ t: Date.now(), bytes, w, h, mini, tipo, anima: true })).catch(() => {}); },
  };
})();

export function creaPaletas({ alEmoji = () => {}, alBorrar = null, alAnimado = null, alGif = null, alArchivo = () => {}, graba = null, dice = () => {} }) {
  const raiz = el('section', 'pl-paletas oculto'), pestañas = el('nav'), cuerpo = el('div', 'pl-paleta'); raiz.setAttribute('aria-label', 'Emojis y animados'); let cual = 'emojis', urls = [];
  // Con el ratón no se pierde el lugar donde ibas escribiendo
  raiz.addEventListener('pointerdown', e => { if (e.pointerType === 'mouse' && !e.target.closest('input')) e.preventDefault(); });
  const suelta = () => { for (const u of urls) URL.revokeObjectURL(u); urls = []; };
  const pone = e => { uso(e); alEmoji(e); };
  function pintaPestañas() { pestañas.textContent = ''; for (const [id, t] of [['emojis', 'Emojis'], alAnimado && ['animados', 'Animados'], alGif && ['gif', 'GIF']].filter(Boolean)) { const b = bot(id === cual ? 'si' : '', t, '', () => abre(id)); b.setAttribute('aria-pressed', id === cual); pestañas.append(b); } if (alBorrar) pestañas.append(bot('borra', '⌫', 'Borrar lo último', alBorrar)); }

  async function emojis() {
    const lupa = el('input', 'pl-lupa'), va = el('div', 'pl-grupos'); lupa.type = 'search'; lupa.placeholder = 'Busca: risa, playa, corazón…'; lupa.setAttribute('aria-label', 'Buscar un emoji'); lupa.autocomplete = 'off'; const arriba = el('div', 'pl-arriba'), tonos = bot('pl-tono', ['✋', '✋🏻', '✋🏼', '✋🏽', '✋🏾', '✋🏿'][gustos.lee('tono', 0)], 'Tono de piel', () => { gustos.pon('tono', (gustos.lee('tono', 0) + 1) % 6); abre('emojis'); }); arriba.append(lupa, tonos); cuerpo.append(arriba, va);
    let d; try { d = await trae(); } catch { va.append(el('p', 'pl-nota', 'No se pudieron traer los emojis. Revisa tu conexión y vuelve a abrir.')); return; } if (cual !== 'emojis' || !va.isConnected) return;
    const tono = gustos.lee('tono', 0), uno = e => { const c = tono && e[3] ? e[3][tono - 1] : e[0], b = el('button', '', c); b.type = 'button'; b.title = e[1]; b.setAttribute('aria-label', e[1]); b.dataset.e = c; return b; };
    va.onclick = ev => { const b = ev.target.closest('button[data-e]'); if (b) pone(b.dataset.e); };
    const nav = el('div', 'pl-saltos'); function todos() {
      va.textContent = ''; nav.textContent = ''; const u = [...new Set([...mios(), ...EMPIEZA])].slice(0, 24), g = el('div', 'pl-grupo'); g.append(el('h5', '', 'Los tuyos')); const r = el('div'); r.append(...u.map(e => uno([e, 'Emoji ' + e]))); g.append(r); va.append(g);
      d.grupos.forEach((x, i) => { const s = el('div', 'pl-grupo perezoso'), r = el('div'); s.style.containIntrinsicSize = `auto ${28 + Math.ceil(x.lista.length / 8) * 42}px`; s.append(el('h5', '', x.nombre)); r.append(...x.lista.map(uno)); s.append(r); va.append(s); nav.append(bot('', NAV[i], x.nombre, () => s.scrollIntoView({ block: 'start' }))); });
    } todos(); cuerpo.append(nav);
    let turno = 0; lupa.oninput = async () => { const n = ++turno, t = lupa.value.trim(); if (!t) return todos(); const l = await busca(t, 80); if (n !== turno) return; va.textContent = ''; const r = el('div', 'pl-grupo'), q = el('div'); q.append(...l.map(uno)); r.append(l.length ? q : el('p', 'pl-nota', 'No hay un emoji con ese nombre.')); va.append(r); };
    lupa.onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); const b = va.querySelector('button[data-e]'); if (b && lupa.value) { pone(b.dataset.e); lupa.value = ''; todos(); } } };
  }
  function animados() { const r = el('div', 'pl-animados'); for (const n in ANIMADOS) { const b = bot('', null, ANIMADOS[n][2], () => { alAnimado(n, ANIMADOS[n][0]); }); b.append(animado(n)); r.append(b); } cuerpo.append(r); }
  async function gifs() {
    const acc = el('div', 'pl-hacer'); acc.append(bot('oro', 'Escoger un GIF', '', alArchivo)); if (graba) acc.append(bot('', 'Hacer uno de lo que veo', '', async ev => { const b = ev.currentTarget; b.disabled = true; try { await graba(t => { b.textContent = t; }); } catch { dice('No se pudo hacer el GIF. Intenta otra vez.'); } if (cual === 'gif' && !raiz.classList.contains('oculto')) abre('gif'); })); cuerpo.append(acc);
    const l = await misGif.lista(); if (cual !== 'gif' || !acc.isConnected) return; if (!l.length) { cuerpo.append(el('p', 'pl-nota', 'Escoge uno de tu aparato, pégalo, o mándalo desde el teclado de tu celular. Los que uses se quedan aquí para la próxima.')); return; }
    const r = el('div', 'pl-gifs'); for (const x of l) { const c = el('div'), i = el('img'), b = bot('', null, 'Mandar este GIF', () => alGif(x)), u = URL.createObjectURL(new Blob([x.bytes], { type: x.tipo })); urls.push(u); i.src = u; i.alt = ''; i.loading = 'lazy'; b.append(i); c.append(b, bot('quita', '×', 'Quitar de tu colección', () => { misGif.quita(x.t); c.remove(); })); r.append(c); } cuerpo.append(r);
  }
  function abre(que = cual) { cual = que; raiz.classList.remove('oculto'); suelta(); cuerpo.textContent = ''; pintaPestañas(); if (cual === 'emojis') emojis(); else if (cual === 'animados') animados(); else gifs(); }
  const api = { e: raiz, abre, cierra() { raiz.classList.add('oculto'); suelta(); cuerpo.textContent = ''; }, get abierto() { return !raiz.classList.contains('oculto'); }, alterna() { api.abierto ? api.cierra() : abre(cual); } };
  raiz.append(pestañas, cuerpo); return api;
}
