// RLR · Isla La Encantada — Ricardo López Reyero
// La ventana del chat entre visitantes. Vive minimizada abajo a la izquierda, con cuántos mensajes faltan por leer; con un toque (o la T) se abre.
// Quién puede leer qué NO se decide aquí: eso es del cerebro (platica.js). Aquí sólo se pinta lo que él dice y se le avisa lo que la persona hace.
//   const c = creaChat({ p, mundo, dondeEsta, alPedir })     c.abre(grupo?) · c.cierra() · c.abierto · c.dice(texto) un aviso corto · c.oye(m, grupo) al llegar un mensaje
//   c.habla(si) mantener apretado para dictar (nucleo/control.js)
// Todo lo que escribe la gente entra con textContent: nunca como código.
import { claveDe } from './platica.js';
import { fila, foto, graba, puedeGrabar } from './medios.js';
import { GENERADOR } from '../nucleo/red.js';
import { gustos } from '../nucleo/gustos.js';

const _RLR = 'Ricardo López Reyero', DIA = 864e5, FOTOS = 10;
const svg = d => `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const I = {
  chat: svg('<path d="M20 11.5a8 8 0 0 1-11.7 7.1L4 20l1.4-4.1A8 8 0 1 1 20 11.5z"/>'), baja: svg('<path d="M6 9l6 6 6-6"/>'), atras: svg('<path d="M15 6l-6 6 6 6"/>'), sigue: svg('<path d="M9 6l6 6-6 6"/>'), equis: svg('<path d="M6 6l12 12M18 6L6 18"/>'),
  foto: svg('<rect x="3" y="5" width="18" height="14" rx="3"/><circle cx="9" cy="10.5" r="1.6"/><path d="M4 17l5-4 3.5 2.6L16 12l4.5 4.2"/>'), mic: svg('<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/>'),
  manda: svg('<path d="M12 19V5M6 11l6-6 6 6"/>'), toca: '<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true"><path d="M7 5v14l12-7z"/></svg>', para: '<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true"><path d="M7 5h4v14H7zM13 5h4v14h-4z"/></svg>',
  mas: svg('<path d="M5 12h.01M12 12h.01M19 12h.01" stroke-width="3"/>'), borra: svg('<path d="M5 7h14M10 7V4h4v3M7 7l1 13h8l1-13"/>'), galeria: svg('<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/>'),
  oye: svg('<path d="M4 10v4h4l5 4V6L8 10z"/><path d="M16.5 9a4 4 0 0 1 0 6M19 6.5a8 8 0 0 1 0 11"/>'), calla: svg('<path d="M4 10v4h4l5 4V6L8 10zM17 9.5l5 5M22 9.5l-5 5"/>'),
};
const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
const bot = (cls, icono, dice, f) => { const b = el('button', cls); b.type = 'button'; b.innerHTML = icono; b.title = dice; b.setAttribute('aria-label', dice); b.onclick = f; return b; };
const botTxt = (cls, txt, f) => { const b = el('button', cls, txt); b.type = 'button'; b.onclick = f; return b; };
const hora = t => new Date(t).toLocaleTimeString('es-MX', { hour: '2-digit', minute: '2-digit', hour12: false });
const cuando = t => { const d = new Date(t), h = new Date(); return d.toDateString() === h.toDateString() ? hora(t) : h - d < 6 * DIA ? d.toLocaleDateString('es-MX', { weekday: 'short' }) : d.toLocaleDateString('es-MX', { day: 'numeric', month: 'short' }); };
const reloj = s => `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, '0')}`;
/** La cara de cada quien: la de su avatar, recortada en círculo. */
export function cara(g, cls = '') { const e = el('i', 'pl-cara ' + cls); e.setAttribute('aria-hidden', 'true'); if (/^[vh]\d{1,4}$/.test(g?.avatar || '')) e.style.backgroundImage = `url(${GENERADOR}mini/${g.avatar}.webp)`; return e; }
const caras = l => { const e = el('span', 'pl-caras' + (l.length > 1 ? ' varias' : '')); for (const g of l.slice(0, 3)) e.append(cara(g)); if (l.length > 3) e.append(el('b', '', '+' + (l.length - 3))); return e; };
export const nombres = l => { const n = l.map(g => g.nombre || '…'); return n.length > 4 ? `${n.slice(0, 3).join(', ')} y ${n.length - 3} más` : n.length > 1 ? `${n.slice(0, -1).join(', ')} y ${n.at(-1)}` : n[0] || ''; };
const FALLOS = { red: 'Sin conexión.', 'sin-permiso': 'Para escribirles, primero júntense a platicar.', bloqueado: 'Aquí ya no se puede escribir: hay alguien bloqueado.', lleno: 'Ya no caben más fotos ni audios. El texto sí.', 'tope-del-dia': 'Ya mandaste muchas fotos y audios hoy. Mañana se puede otra vez.', 'tu-espacio': 'Llenaste tu espacio de fotos y audios. Borra algunos y listo.', 'muy-grande': 'Es demasiado grande.', 'muy-seguido': 'Vas muy rápido. Espera un momento.', llave: 'No se pudo cerrar con llave. Intenta otra vez.' };
const NO = { lejos: 'Acércate un poco más.', 'ahorita-no': 'Ahorita no se puede.', 'muy-seguido': 'Espera un momento.', muchos: 'Ya bloqueaste a mucha gente. Desbloquea a alguien primero.', red: 'Se fue la conexión.', lleno: 'Ya no cabe nadie más en esa plática.', 'no-esta': 'Ya no está por aquí.', 'ya-no': 'Ya se había contestado.', espera: 'Ya le preguntaste. Dale un momento.' };
export const porque = err => NO[err?.motivo] || 'No se pudo. Intenta otra vez.';

const claveMsg = m => m.de + m.cid;                                       // el número lo pone cada aparato: dos personas podrían traer el mismo

export function creaChat({ p, mundo, dondeEsta = () => null, alPedir = () => {} }) {
  const tactil = matchMedia('(pointer: coarse)').matches, raiz = el('div', 'platica'); let abierto = false, vista = null, sucio = 0, apagado = '', mandando = false, confirma = null, opciones = false, grabando = null, fotos = [], abiertos = new Set(), tTecla = 0, ultimaLista = '', pegado = true, tomado = null;
  // ── El botón de siempre ──
  const globito = bot('pl-boton', I.chat, 'Abrir el chat', () => abre()), cuenta = el('b', 'pl-cuenta oculto'); globito.append(cuenta);
  const avisos = el('div', 'pl-avisos'); avisos.setAttribute('role', 'status');
  // ── La ventana ──
  const panel = el('section', 'pl-panel oculto'), cabeza = el('header'), cuerpo = el('div', 'pl-cuerpo'), pie = el('footer', 'oculto'); panel.setAttribute('aria-label', 'Chat'); panel.append(cabeza, cuerpo, pie); raiz.append(avisos, globito, panel); document.body.append(raiz);
  const escogidas = el('div', 'pl-escogidas oculto'), barra = el('div', 'pl-barra'), caja = el('textarea'), archivo = el('input'); archivo.type = 'file'; archivo.accept = 'image/*'; archivo.multiple = true; archivo.hidden = true;
  caja.rows = 1; caja.maxLength = 2000; caja.placeholder = tactil ? 'Escribe…' : 'Escribe…  (T)'; caja.setAttribute('aria-label', 'Tu mensaje'); caja.enterKeyHint = 'send';
  const bFoto = bot('', I.foto, 'Mandar fotos', () => archivo.click()), bMic = bot('', I.mic, 'Hablar: se manda tu voz y lo que dijiste', () => habla(true)), bManda = bot('pl-manda oculto', I.manda, 'Mandar', () => manda());
  barra.append(bFoto, caja, bMic, bManda, archivo); if (!puedeGrabar()) bMic.remove();
  const voz = el('div', 'pl-voz oculto'), vozNivel = el('i', 'pl-nivel'), vozTxt = el('span'), vozT = el('time'); voz.append(bot('', I.equis, 'Cancelar', () => habla(false, true)), vozNivel, vozTxt, vozT, bot('pl-manda', I.manda, 'Mandar lo que dije', () => habla(false))); const franja = el('div', 'pl-franja oculto'); pie.append(franja, escogidas, barra, voz);

  // El chat no le pasa sus teclas ni sus toques al mundo
  raiz.addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'Escape') { if (confirma) { confirma = null; pinta(); } else cierra(); } });
  for (const t of ['pointerdown', 'mousedown', 'click', 'touchstart', 'touchmove', 'wheel']) raiz.addEventListener(t, e => e.stopPropagation(), { passive: true });
  const escribiendo = e => /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName);
  addEventListener('keydown', e => { if (e.code === 'KeyT' && !e.repeat && !e.ctrlKey && !e.metaKey && !e.altKey && !escribiendo(e) && !mundo.capas.charla?.abierta) { e.preventDefault(); document.exitPointerLock?.(); abre(); if (vista) caja.focus(); } });

  // ── Escribir y mandar ──
  const ajusta = () => { caja.style.height = 'auto'; caja.style.height = Math.min(120, caja.scrollHeight) + 'px'; const hay = !!caja.value.trim() || fotos.length > 0; bManda.classList.toggle('oculto', !hay); bMic.classList.toggle('oculto', hay); };
  caja.oninput = () => { ajusta(); if (vista && Date.now() - tTecla > 2500) { tTecla = Date.now(); p.escribe(vista, true); } };
  caja.onkeydown = e => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); manda(); } };
  caja.onpaste = e => { const l = [...(e.clipboardData?.files || [])].filter(f => /^image\//.test(f.type)); if (l.length) { e.preventDefault(); escoge(l); } };
  archivo.onchange = () => { escoge([...archivo.files]); archivo.value = ''; };
  panel.ondragover = e => e.preventDefault(); panel.ondrop = e => { e.preventDefault(); if (vista) escoge([...e.dataTransfer.files].filter(f => /^image\//.test(f.type))); };
  async function escoge(l) {
    for (const a of l.slice(0, FOTOS - fotos.length)) { try { const f = await foto(a); f.ver = URL.createObjectURL(new Blob([f.bytes], { type: f.tipo })); fotos.push(f); } catch (err) { dice(err.motivo === 'grande' ? 'Esa foto es demasiado grande.' : 'Esa foto no se pudo abrir. Prueba con otra.'); } pintaFotos(); }
    if (l.length > FOTOS) dice(`Caben ${FOTOS} fotos por mensaje.`); caja.focus();
  }
  function pintaFotos() {
    escogidas.textContent = ''; escogidas.classList.toggle('oculto', !fotos.length);
    for (const f of fotos) { const q = el('div'), i = el('img'); i.src = f.ver; i.alt = 'Foto por mandar'; q.append(i, bot('', I.equis, 'Quitar esta foto', () => { URL.revokeObjectURL(f.ver); fotos = fotos.filter(x => x !== f); pintaFotos(); })); escogidas.append(q); } ajusta();
  }
  /** Hay algo a medio escribir o a medio decir: entonces la ventana NO se cambia sola de plática, para que nada le llegue a quien no era. */
  const aMedias = () => !!caja.value.trim() || fotos.length > 0 || !!grabando;
  /** Si lo que se escribe aquí no es para quienes platican ahora mismo, se dice quién lo va a leer y se ofrece cambiar. */
  function pintaFranja() {
    const a = p.ahora, si = !!vista && !!a && a !== vista, f = si ? vista + '|' + a : ''; if (franja.dataset.f === f) return; franja.dataset.f = f; franja.textContent = ''; franja.classList.toggle('oculto', !si); if (!si) return;
    const son = otros(vista), estan = otros(a), llegan = estan.filter(g => !vista.includes(g.id)), van = son.filter(g => !a.includes(g.id));
    franja.append(el('span', '', `${llegan.length && !van.length ? `${nombres(llegan)} ${llegan.length > 1 ? 'se unieron' : 'se unió'}. ` : van.length && !llegan.length ? `${nombres(van)} ya no ${van.length > 1 ? 'están' : 'está'}. ` : ''}Lo que escribas aquí lo ${son.length > 1 ? 'leen' : 'lee sólo'} ${nombres(son)}.`), botTxt('oro', `Hablar con ${nombres(estan)}`, () => { abre(a); caja.focus(); }));
  }
  function manda() {
    if (!vista) return; const texto = caja.value, van = fotos; if (!texto.trim() && !van.length) return;
    caja.value = ''; fotos = []; pintaFotos(); tTecla = 0; pegado = true; p.escribe(vista, false); for (const f of van) { URL.revokeObjectURL(f.ver); delete f.ver; } p.manda(vista, { texto, fotos: van });
  }
  /** Dictar: habla(true) empieza; habla(false) manda el audio con su texto; habla(false, true) lo tira. */
  async function habla(si, tira = false) {
    if (si) {
      if (grabando || !puedeGrabar()) return; if (!vista) abre(p.ahora); if (!vista) return; const para = vista; fila.calla(); const turno = grabando = { para, viva: para === p.ahora }; voz.classList.remove('oculto'); barra.classList.add('oculto'); vozTxt.textContent = 'Preparando el micrófono…'; vozT.textContent = '0:00';
      try { const g = await graba(q => { vozNivel.style.transform = `scale(${(0.5 + Math.min(1, q.nivel * 3) * 0.7).toFixed(2)})`; vozTxt.textContent = q.texto || 'Te escucho…'; vozT.textContent = reloj(q.dura); }, () => habla(false)); if (grabando !== turno) return g.cancela(); turno.g = g; if (turno.suelta) habla(false, turno.tira); }
      catch (err) { if (grabando === turno) quita(); dice(err.motivo === 'permiso' ? 'Para hablar, dale permiso al micrófono en tu navegador.' : 'No encontré un micrófono.'); }
      return;
    }
    const q = grabando; if (!q) return; if (!q.g) { q.suelta = true; q.tira = tira; return; } quita(); if (tira) return q.g.cancela();
    const r = await q.g.para(); if (!r) return dice('Fue muy corto. Mantén y habla.'); pegado = true;
    // Si alguien llegó o se fue mientras hablabas, tu voz es sólo para quienes estuvieron todo el rato
    let para = q.para; const a = p.ahora; if (q.viva && a && a !== para) { const quedan = para.split(',').filter(x => a.includes(x)); if (quedan.length > 1) para = claveDe(quedan); dice(`Tu audio fue sólo para ${nombres(otros(para))}: el grupo cambió mientras hablabas.`); }
    p.manda(para, { texto: r.texto, audio: r.audio }); if (vista === q.para && para !== vista) abre(para); else pinta();
  }
  const quita = () => { grabando = null; voz.classList.add('oculto'); barra.classList.remove('oculto'); ajusta(); };

  // ── Abrir y cerrar ──
  function abre(grupo) {
    const antes = vista; if (grupo) vista = grupo; else if (!abierto) vista = p.ahora || (vista && p.salas.size ? vista : null);
    if (vista !== antes) { confirma = null; opciones = false; pegado = true; abiertos = new Set(); if (antes) p.escribe(antes, false); }
    if (!abierto) { mundo.capas.charla?.abierta && mundo.capas.charla.cierra?.(); abierto = true; panel.classList.remove('oculto'); globito.classList.add('oculto'); document.body.classList.add('con-platica'); }
    if (vista && !p.hoja(vista).vista) p.antes(vista); pinta();
  }
  function cierra() { if (!abierto) return; habla(false, true); if (vista) p.escribe(vista, false); abierto = false; confirma = null; panel.classList.add('oculto'); globito.classList.remove('oculto'); document.body.classList.remove('con-platica'); caja.blur(); if (tactil === false && panel.contains(document.activeElement)) document.activeElement.blur(); pinta(); }
  const aLista = () => { if (vista) p.escribe(vista, false); vista = null; confirma = null; ultimaLista = ''; pinta(); };

  // ── Pintar (junta lo que cambió y lo hace una vez) ──
  function pinta() { if (!sucio) sucio = setTimeout(() => { sucio = 0; try { ahora(); } catch (err) { console.error('[chat]', err); } }, 16); }
  function ahora() {
    const n = p.sin(); cuenta.textContent = n > 99 ? '99+' : n; cuenta.classList.toggle('oculto', !n); globito.setAttribute('aria-label', n ? `Abrir el chat, ${n} sin leer` : 'Abrir el chat'); globito.classList.toggle('platicando', !!p.corro);
    pintaAvisos(); if (!abierto) return; panel.dataset.vista = vista ? 'platica' : 'lista'; pie.classList.toggle('oculto', !vista); pintaFranja(); vista ? pintaPlatica() : pintaLista();
  }
  const gente = id => p.gente.get(id) || { id, nombre: '…' }, otros = g => g.split(',').filter(x => x !== p.yo?.id).map(gente);

  /** Lo que pide respuesta: alguien quiere platicar, unirse, o que le devuelvan sus mensajes. Se ve aunque el chat esté cerrado. */
  const vistos = new Map();
  function pintaAvisos() {
    const hay = new Set(), pon = (k, g, texto, si, no, siDice = 'Sí') => {
      hay.add(k); if (vistos.has(k)) return; const c = el('div', 'pl-aviso'), t = el('p'); t.append(el('b', '', g.nombre), ' ' + texto); const f = el('div'); f.append(botTxt('oro', siDice, si), botTxt('', 'Ahorita no', no)); c.append(cara(g), t, f); c.dataset.pide = '1'; vistos.set(k, c); avisos.append(c); };
    for (const s of p.solicitudes.values()) pon('s' + s.de.id, s.de, s.unirse ? 'quiere unirse a su plática. Sólo verá lo que se diga desde que entre.' : 'quiere platicar contigo.', () => p.responde(s.de.id, true).catch(e => dice(porque(e))), () => p.responde(s.de.id, false).catch(() => {}));
    for (const [k, q] of p.piden) pon('l' + k, q.de, `entró desde otro aparato y pide los mensajes que ya platicaron. Antes de decir que sí, pregúntale si de verdad es ${q.de.nombre}.`, () => p.devuelve(q, true).then(() => dice('Listo, ya los tiene.')).catch(e => dice(porque(e))), () => p.devuelve(q, false), 'Sí, dárselos');
    for (const [k, c] of vistos) if (!hay.has(k)) { c.remove(); vistos.delete(k); }
  }
  function dice(texto, g = null) { avisos.querySelector('.corto')?.remove(); const c = el('div', 'pl-aviso corto'); if (g) c.append(cara(g)); c.append(el('p', '', texto)); avisos.append(c); setTimeout(() => c.classList.add('va'), 4200); setTimeout(() => c.remove(), 4700); }

  // ── La lista: quién anda por aquí y con quién se ha platicado ──
  function pintaLista() {
    const cerca = [...p.aqui.values()].map(v => ({ v, g: gente(v.id), d: dondeEsta(v) ?? 999 })).sort((a, b) => a.d - b.d).slice(0, 60), l = p.lista();
    const firma = JSON.stringify([cerca.map(c => [c.g.id, c.g.nombre, c.v.corro, c.d < 15, Math.round(c.d / 5)]), l.map(x => [x.grupo, x.sin, x.ultimo, x.msg?.borrado, x.msg?.texto, x.con.map(g => g.nombre)]), p.corro, p.viva, p.sombra, apagado, p.yo?.nombre, gustos.lee('oye', true)]); if (firma === ultimaLista && cuerpo.dataset.de === 'lista') return; ultimaLista = firma;
    cabeza.textContent = ''; const t = el('div', 'pl-quien'); t.append(el('b', '', 'Pláticas'), el('span', '', p.viva ? `Eres ${p.yo.nombre}` : 'Conectando…')); cabeza.append(t, bOye(), bot('', I.baja, 'Minimizar el chat', cierra));
    const sube = cuerpo.scrollTop; cuerpo.textContent = ''; cuerpo.dataset.de = 'lista'; cuerpo.onscroll = null;
    const nota = txt => cuerpo.append(el('p', 'pl-nota', txt));
    if (p.sombra) nota('Abriste la isla en otra ventana. El chat sigue allá.'); else if (apagado) nota(apagado === 'vencida' ? 'Tu sesión se venció. Vuelve a iniciar sesión y tus pláticas regresan solas.' : 'Hoy no se pudo entrar al chat. Vuelve a cargar la página más tarde.');
    if (cerca.length) {
      cuerpo.append(el('h4', '', cerca.length === 1 ? 'Alguien anda por aquí' : `${cerca.length} personas por aquí`));
      for (const { v, g, d } of cerca) {
        const r = el('div', 'pl-fila'), n = el('div', 'pl-quien'), mio = v.corro && v.corro === p.corro; n.append(el('b', '', g.nombre), el('span', '', mio ? 'Platica contigo' : v.corro ? 'Está platicando' : d < 999 ? `A ${Math.max(1, Math.round(d / 5) * 5)} metros` : '')); r.append(cara(g), n);
        if (!mio) { const b = botTxt(d < 15 ? 'oro' : '', d < 15 ? (v.corro ? 'Pedir unirme' : 'Platicar') : 'Acércate', () => alPedir(g.id)); b.disabled = d >= 15; r.append(b); } cuerpo.append(r);
      }
    }
    if (l.length) cuerpo.append(el('h4', '', 'Tus pláticas')); else if (!cerca.length && !apagado && !p.sombra) nota('Aquí aparecen los visitantes que anden cerca de ti. Acércate a alguien y toca «Platicar». Lo que se digan queda sólo entre ustedes.');
    for (const x of l) {
      const r = el('button', 'pl-fila'), n = el('div', 'pl-quien'), m = x.msg; r.type = 'button'; r.onclick = () => abre(x.grupo);
      n.append(el('b', '', nombres(x.con)), el('span', '', !m ? 'Toca para verla' : m.borrado ? 'Comentario borrado' : m.cerrado ? 'Mensaje de otro aparato' : (m.de === p.yo.id ? 'Tú: ' : '') + resumen(m))); r.append(caras(x.con), n); const f = el('div', 'pl-lado'); if (m) f.append(el('time', '', cuando(m.creado))); if (x.sin) f.append(el('b', 'pl-cuenta', x.sin)); r.append(f); cuerpo.append(r);
    }
    cuerpo.scrollTop = sube;
  }
  const resumen = m => m.texto || (m.audio ? 'Audio' : m.fotos?.length > 1 ? `${m.fotos.length} fotos` : m.fotos?.length ? 'Foto' : ''), bOye = () => { const si = gustos.lee('oye', true); return bot(si ? 'si' : '', si ? I.oye : I.calla, si ? 'Los audios suenan al llegar. Toca para callarlos' : 'Los audios no suenan solos. Toca para oírlos al llegar', () => { gustos.pon('oye', !si); if (si) fila.calla(); }); };

  // ── Una plática ──
  const puestos = new Map();                                               // clave → { e, firma }: sólo se rehace lo que cambió, para que nada parpadee ni se corte un audio
  function pintaPlatica() {
    if (!p.yo) return; const g = vista, con = otros(g), junto = p.ahora === g, h = p.hoja(g);
    const firma = [g, con.map(x => x.nombre + x.avatar + p.aqui.has(x.id)), junto, p.viva, gustos.lee('oye', true), p.bloqueados.length, opciones].join('|');
    if (cabeza.dataset.f !== firma || cuerpo.dataset.de !== g) {
      cabeza.dataset.f = firma; cabeza.textContent = ''; const t = el('div', 'pl-quien'); t.append(el('b', '', nombres(con)), el('span', '', !p.viva ? 'Sin conexión, volviendo…' : junto ? 'Platicando ahora' : con.some(x => p.aqui.has(x.id)) ? 'Anda por aquí' : 'Lo verá cuando entre'));
      cabeza.append(bot('', I.atras, 'Ver todas las pláticas', aLista), caras(con), t, bot('', I.galeria, 'Ver las fotos de esta plática', () => abreGaleria(g)), bot(opciones ? 'si' : '', I.mas, 'Más opciones', () => { opciones = !opciones; pinta(); }), bot('', I.baja, 'Minimizar el chat', cierra));
      if (opciones) {
        const o = el('div', 'pl-opciones'), oye = gustos.lee('oye', true); o.append(botTxt('', oye ? 'No oír los audios al llegar' : 'Oír los audios al llegar', () => { gustos.pon('oye', !oye); if (oye) fila.calla(); })); if (junto) o.append(botTxt('', 'Irme de la plática', () => { opciones = false; p.sal().catch(() => {}); }));
        if (con.length === 1) { const x = con[0], ya = p.bloqueados.some(b => b.id === x.id); o.append(botTxt(ya ? '' : 'peligro', ya ? `Desbloquear a ${x.nombre}` : `Bloquear a ${x.nombre}`, () => { opciones = false; p.bloquea(x.id, !ya).then(() => dice(ya ? `${x.nombre} ya te puede ver y escribir` : `${x.nombre} ya no te ve ni te puede escribir`)).catch(e => dice(porque(e))); })); } cabeza.append(o);
      }
    }
    if (cuerpo.dataset.de !== g) { cuerpo.textContent = ''; puestos.clear(); cuerpo.dataset.de = g; cuerpo.onscroll = () => { pegado = cuerpo.scrollHeight - cuerpo.scrollTop - cuerpo.clientHeight < 60; if (cuerpo.scrollTop < 80 && h.mas && !h.cargando && h.vista) p.antes(g); }; }
    const alto = cuerpo.scrollHeight, sube = cuerpo.scrollTop, l = [], pon = (clave, firma, haz) => l.push([clave, firma, haz]);
    if (h.mas && !h.vista) pon('carga', '1', () => el('p', 'pl-nota', 'Buscando lo que han platicado…'));
    if (p.cerradas(g).length) pon('cerradas', con.map(x => x.id).join(), () => { const c = el('div', 'pl-tarjeta'); c.append(el('p', '', 'Hay mensajes de antes que este aparato no puede abrir, porque se escribieron en otro.')); const f = el('div'); f.append(botTxt('oro', 'Tengo mi código', () => alPedir.codigo?.()), botTxt('', `Pedírselos a ${con.length > 1 ? 'ellos' : con[0]?.nombre}`, () => p.pideLlave(g).then(() => dice('Se los pedimos. En cuanto digan que sí, aparecen aquí.')).catch(e => dice(porque(e))))); c.append(f); return c; });
    // Los mensajes, con sus avisos («Caro se unió») en su lugar por hora
    const notas = p.avisos.filter(a => a.corro ? junto : con.some(x => x.id === a.con)); let i = 0, antes = null, dia = '';
    const nota = t => { while (i < notas.length && notas[i].t <= t) { const a = notas[i++]; pon('n' + a.t + a.texto, '', () => el('p', 'pl-nota', a.texto)); antes = null; } };
    const msg = (m, extra) => {
      const d = new Date(m.creado).toDateString(); if (d !== dia) { dia = d; pon('d' + d, '', () => el('p', 'pl-dia', d === new Date().toDateString() ? 'Hoy' : new Date(m.creado).toLocaleDateString('es-MX', { weekday: 'long', day: 'numeric', month: 'long' }))); antes = null; }
      const junta = antes && antes.de === m.de && m.creado - antes.creado < 4 * 6e4; antes = m; pon('m' + claveMsg(m), [m.borrado, m.texto, m.saliendo, m.fallo, m.cerrado, m.roto, junta, confirma === m.id, tomado === claveMsg(m), gente(m.de).nombre, extra, m.id > 1e15].join('|'), () => pintaMensaje(m, junta, extra)); };
    let vio = false;
    for (const r of p.renglones(g)) {
      if (r.tipo === 'doblez') { nota(r.lista[0].creado); const si = abiertos.has(r.clave), n = r.lista.length; pon('z' + r.clave, [n, si].join(), () => { const b = botTxt('pl-doblez', `${si ? 'Ocultar lo que platicaron' : `Con ${r.con.join(' y ')}`} · ${n} ${n === 1 ? 'mensaje' : 'mensajes'}`, () => { si ? abiertos.delete(r.clave) : abiertos.add(r.clave); pinta(); }); b.setAttribute('aria-expanded', si); return b; }); antes = null; if (si) { for (const m of r.lista) msg(m, 'con'); p.lee(claveDe(p.salas.get(r.sala).con)); } continue; }
      nota(r.m.creado); msg(r.m); vio = true; if (r.m.sala && r.otros && !document.hidden) p.lee(claveDe(p.salas.get(r.m.sala).con));
    }
    nota(Infinity); if (!vio && h.vista && !l.length) pon('vacia', '', () => el('p', 'pl-nota', `Aquí empieza su plática. Sólo la ${con.length > 1 ? 'pueden ver ustedes' : `ven tú y ${con[0]?.nombre}`}.`));
    const teclean = [...p.escriben].filter(([id, x]) => Date.now() - x.t < 6000 && g.includes(id) && (junto || p.salas.get(x.sala)?.con.length === con.length + 1)).map(([id]) => gente(id)); if (teclean.length) pon('teclea', teclean.map(x => x.id).join(), () => { const c = el('div', 'pl-m teclea'); c.append(cara(teclean[0])); const b = el('div', 'pl-globo'); b.append(el('b', '', nombres(teclean)), el('span', '', teclean.length > 1 ? 'están escribiendo' : 'está escribiendo')); const pts = el('i', 'pl-puntos'); pts.append(el('i'), el('i'), el('i')); b.append(pts); c.append(b); return c; });
    const van = new Set(l.map(x => x[0])); for (const [k, x] of puestos) if (!van.has(k)) { x.e.remove(); puestos.delete(k); }
    let sitio = cuerpo.firstChild; for (const [k, f, haz] of l) { let x = puestos.get(k); if (!x || x.f !== f) { let e; try { e = haz(); } catch (err) { console.error('[chat]', err); e = el('p', 'pl-nota', 'Este mensaje no se pudo mostrar'); } if (x) { if (sitio === x.e) sitio = e; x.e.replaceWith(e); } puestos.set(k, x = { e, f }); } if (x.e === sitio) sitio = sitio.nextSibling; else cuerpo.insertBefore(x.e, sitio); }
    if (pegado) cuerpo.scrollTop = cuerpo.scrollHeight; else if (sube < 80 && cuerpo.scrollHeight > alto && h.vista) cuerpo.scrollTop = sube + cuerpo.scrollHeight - alto;       // al llegar lo de antes, lo que se estaba leyendo no brinca
    if (!document.hidden) p.lee(g);
  }
  function pintaMensaje(m, junta, extra) {
    const mio = m.de === p.yo.id, g = gente(m.de), c = el('div', 'pl-m' + (mio ? ' mio' : '') + (junta ? ' junta' : '') + (extra ? ' antes' : '')); c.append(cara(g, junta ? 'hueco' : '')); const b = el('div', 'pl-globo'), pie = el('div', 'pl-pie'); if (!junta) b.append(el('b', '', g.nombre));
    if (m.borrado) { b.classList.add('borrado'); b.append(el('span', '', `Comentario borrado por ${mio ? 'ti' : 'su autor'} ${new Date(m.borrado).toDateString() === new Date().toDateString() ? '' : 'el ' + new Date(m.borrado).toLocaleDateString('es-MX', { day: 'numeric', month: 'long' }) + ' '}a las ${hora(m.borrado)}`)); c.append(b); return c; }
    if (m.cerrado) { b.classList.add('borrado'); b.append(el('span', '', 'Este mensaje se escribió para otro de tus aparatos')); c.append(b); return c; }
    if (m.roto) { b.classList.add('borrado'); b.append(el('span', '', 'Este mensaje no se pudo abrir')); c.append(b); return c; }
    if (m.fotos?.length) b.append(rejilla(m)); if (m.audio) b.append(pintaAudio(m)); if (m.texto) b.append(el('p', '', m.texto));
    pie.append(el('time', '', m.saliendo ? 'Mandando…' : hora(m.creado)));
    if (m.fallo) { b.classList.add('fallo'); pie.append(el('span', '', FALLOS[m.fallo] || 'No salió.'), botTxt('', 'Reintentar', () => p.reintenta(m)), botTxt('', 'Quitar', () => p.quitaPendiente(m))); }
    else if (mio && !m.saliendo) {
      if (confirma === m.id) { pie.append(el('span', '', '¿Borrarlo para todos?'), botTxt('peligro', 'Sí, borrar', () => { confirma = null; p.borra(m).catch(e => dice(porque(e))); pinta(); }), botTxt('', 'No', () => { confirma = null; pinta(); })); c.classList.add('tomado'); }
      else pie.append(bot('pl-borra', I.borra, 'Borrar este comentario', () => { confirma = m.id; pinta(); }));
      const k = claveMsg(m); if (tomado === k) c.classList.add('tomado'); b.onclick = e => { if (e.target.closest('button')) return; tomado = tomado === k ? null : k; pinta(); };
    }
    b.append(pie); c.append(b); return c;
  }
  /** Una foto que se abre sola en cuanto se ve: mientras, su sombra borrosa. */
  function imagen(m, f, cls = '') {
    const i = el('img', cls); i.alt = `Foto de ${gente(m.de).nombre}`; i.width = f.w > 0 ? Math.min(f.w, 4000) : 4; i.height = f.h > 0 ? Math.min(f.h, 4000) : 3; i.draggable = false; if (/^data:image\/(jpeg|webp|png);base64,[\w+/=]{1,3000}$/.test(f.mini || '')) i.src = f.mini; i.classList.add('borrosa');
    p.pieza(m, f).then(u => { i.src = u; i.classList.remove('borrosa'); }).catch(() => { i.classList.add('nada'); i.title = 'No se pudo abrir'; }); return i;
  }
  function rejilla(m) {
    const n = m.fotos.length, c = el('div', 'pl-fotos n' + Math.min(4, n)); m.fotos.slice(0, 4).forEach((f, k) => { const b = el('button'); b.type = 'button'; b.setAttribute('aria-label', 'Ver la foto en grande'); b.append(imagen(m, f)); if (k === 3 && n > 4) b.append(el('span', '', '+' + (n - 4))); b.onclick = () => visor.abre(m, f); c.append(b); });
    if (n === 1) c.style.aspectRatio = String(Math.min(1.9, Math.max(0.7, m.fotos[0].w / m.fotos[0].h || 1.33))); return c;
  }
  function pintaAudio(m) {
    const a = m.audio, k = claveMsg(m), c = el('div', 'pl-audio'), o = el('span', 'pl-ondas'), t = el('time', '', reloj(Number(a.dura) || 0)), b = bot('', I.toca, 'Oír el audio', () => fila.toca(k, p.pieza(m, a)).catch(() => dice('Este audio no se pudo abrir.'))); c.dataset.audio = k;
    for (const n of (Array.isArray(a.ondas) ? a.ondas : []).slice(0, 48)) { const i = el('i'); i.style.height = 12 + Math.min(9, Math.max(0, n | 0)) * 9 + '%'; o.append(i); } c.append(b, o, t); return c;
  }
  let tAudio = 0; const mueveAudio = () => { for (const c of cuerpo.querySelectorAll('.pl-audio')) { const si = c.dataset.audio === fila.clave, l = c.querySelectorAll('.pl-ondas i'), n = si ? fila.va * l.length : -1; c.firstChild.innerHTML = si && fila.sonando ? I.para : I.toca; l.forEach((x, i) => x.classList.toggle('ya', i < n)); } clearTimeout(tAudio); if (fila.sonando) tAudio = setTimeout(mueveAudio, 120); }; fila.alCambiar = mueveAudio;

  // ── Fotos en grande y galería ──
  const visor = creaVisor(); function deLaPlatica(g) { const l = []; for (const r of p.renglones(g)) for (const m of r.tipo === 'msg' ? [r.m] : r.lista) if (!m.borrado) for (const f of m.fotos || []) l.push({ m, f }); return l; }
  const abreGaleria = g => { const l = deLaPlatica(g); if (l.length) visor.galeria(l); else dice('Todavía no hay fotos en esta plática.'); };
  function creaVisor() {
    const v = el('section', 'pl-visor oculto'), grande = el('div', 'pl-grande'), quien = el('div', 'pl-quien'), tira = el('div', 'pl-tira'), arriba = el('header'); v.setAttribute('role', 'dialog'); v.setAttribute('aria-label', 'Fotos de la plática'); let l = [], k = 0, x0 = null;
    const cierraV = () => { v.classList.add('oculto'); grande.textContent = tira.textContent = ''; l = []; };
    const bTodas = bot('', I.galeria, 'Ver todas', () => galeria(l)), va = bot('pl-va izq', I.atras, 'Foto anterior', () => pon(k - 1)), ven = bot('pl-va der', I.sigue, 'Foto siguiente', () => pon(k + 1)); arriba.append(quien, bTodas, bot('', I.equis, 'Cerrar', cierraV)); v.append(arriba, grande, va, ven, tira); raiz.append(v); v.tabIndex = -1;
    function pon(i) { if (!l.length) return; k = (i + l.length) % l.length; const { m, f } = l[k]; v.classList.remove('todas'); grande.textContent = ''; grande.append(imagen(m, f)); quien.textContent = ''; quien.append(el('b', '', gente(m.de).nombre), el('span', '', `${cuando(m.creado)}${l.length > 1 ? ` · ${k + 1} de ${l.length}` : ''}`)); va.hidden = ven.hidden = bTodas.hidden = l.length < 2; }
    function galeria(ll) { l = ll; v.classList.remove('oculto'); v.classList.add('todas'); quien.textContent = ''; quien.append(el('b', '', 'Galería'), el('span', '', l.length === 1 ? '1 foto' : `${l.length} fotos`)); va.hidden = ven.hidden = bTodas.hidden = true; tira.textContent = ''; l.forEach((x, i) => { const b = el('button'); b.type = 'button'; b.setAttribute('aria-label', 'Ver en grande'); b.append(imagen(x.m, x.f)); b.onclick = () => pon(i); tira.append(b); }); v.focus(); }
    grande.onclick = e => { if (e.target === grande) cierraV(); };
    v.addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); cierraV(); } else if (e.key === 'ArrowLeft') pon(k - 1); else if (e.key === 'ArrowRight') pon(k + 1); });
    grande.addEventListener('pointerdown', e => { x0 = e.clientX; }); grande.addEventListener('pointerup', e => { if (x0 != null && Math.abs(e.clientX - x0) > 50) pon(k + (e.clientX < x0 ? 1 : -1)); x0 = null; });
    return { galeria, cierra: cierraV, get abierto() { return !v.classList.contains('oculto'); }, raiz: v, borrado() { if (l.some(x => x.m.borrado)) cierraV(); }, abre(m, f) { l = deLaPlatica(vista); if (!l.length) l = [{ m, f }]; v.classList.remove('oculto'); pon(Math.max(0, l.findIndex(x => x.f === f))); v.focus(); } };
  }

  // ── Lo que cambia ──
  let conAntes = null, repite = setInterval(() => { if (abierto && !vista) pinta(); else if (abierto && p.escriben.size) pinta(); }, 1500);
  const quitaGusto = gustos.oye(n => { if (n === 'oye') { ultimaLista = ''; pinta(); } });
  document.addEventListener('visibilitychange', pinta);
  return {
    raiz, panel, visor, abre, cierra, dice, habla, pinta, get abierto() { return abierto; }, get vista() { return vista; }, get grabando() { return !!grabando; },
    /** El cerebro avisa que algo cambió. */
    cambio(que) {
      if (que === 'cerrada' || que === 'vencida') { apagado = que; if (que === 'vencida') dice('Tu sesión se venció. Vuelve a iniciar sesión para seguir en el chat.'); } if (que === 'dentro') apagado = '';
      if (que === 'otro') { vista = conAntes = null; caja.value = ''; fotos = []; pintaFotos(); visor.cierra(); puestos.clear(); vistos.forEach(c => c.remove()); vistos.clear(); cuerpo.dataset.de = ''; ultimaLista = ''; }
      if (que === 'respuesta') { const r = p.respuesta, g = gente(r.de?.id || r.de); dice(r.si ? `${g.nombre} dijo que sí` : `${g.nombre} dice que ahorita no`, g); }
      if (que === 'mensajes') visor.borrado();
      if (que === 'corro') {                                               // la ventana sigue a la reunión: de tres a dos, se queda en la plática de esos dos
        const a = p.ahora; if (abierto && aMedias() && vista !== a) conAntes = a; else if (a !== conAntes) { const seguia = !conAntes || vista === conAntes || !vista; if (a && !abierto && !mundo.capas.charla?.abierta && !conAntes && !p.regresa) abre(a); else if (a && abierto && seguia) abre(a); else if (!abierto) vista = null; if (a && !p.hoja(a).vista) p.antes(a); conAntes = a; }
      }
      pinta();
    },
    /** Llegó algo de otra persona: si trae voz y así lo pidió, suena (sólo de la plática de ahora). */
    oye(m, grupo) { if (m.audio && gustos.lee('oye', true) && grupo === p.ahora && !grabando && !document.hidden) fila.junta(claveMsg(m), () => p.pieza(m, m.audio)); },
    desmonta() { clearInterval(repite); clearTimeout(sucio); quitaGusto(); fila.calla(); raiz.remove(); document.body.classList.remove('con-platica'); },
  };
}
