// RLR · Isla La Encantada — Ricardo López Reyero
// Compartir la isla sin pensarle: dos botones arriba a la derecha, sólo con su dibujo. El código sale desde la segunda visita y la foto desde la tercera (nucleo/visitas.js); con su tecla, siempre.
//   «Código QR» (tecla K)  tu invitación: el código para que lo escaneen, la liga para copiarla o mandarla, y cuántas personas han llegado con ella.
//   «Descargar» (tecla G)  la pantalla tal cual está en ese momento, con el chat si está abierto, más nítida que como se ve y con tu código QR de marca de agua.
// La liga es /?de=CÓDIGO (el código lo da src/plaza.js y es de cada avatar). La portada apunta quién invitó y la plaza lo cuenta una sola vez.
// En iPhone no hay «descargas» como en las demás: ahí se ofrece la hoja de compartir del teléfono, que trae «Guardar imagen». Y si el navegador no deja nada (el de adentro
// de otra app), la imagen queda en pantalla para guardarla dejando el dedo encima.
//   montaComparte(mundo) → mundo.compartir = { codigo(), foto(), liga, ultima }  ·  mundo.clip(alAvance) → un GIF de tres segundos de lo que se ve, para el chat
import { enWorker } from '../social/gif.js';
import { gustos } from '../nucleo/gustos.js';
import { mide, pinta } from '../social/pintor.js';
import { pintaQR, qr } from '../social/qr.js';
import { nuevo, toca } from '../nucleo/visitas.js';

const _RLR = 'Ricardo López Reyero', CASA = 'https://isla.capitaltorreon.com', LARGO = { alta: 3840, media: 3200, baja: 2560 };
const el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt) e.textContent = txt; return e; };
const IC = {
  qr: '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h2v2h-2zM18 18h2v2h-2zM18 14h2M14 19v1"/></svg>',
  baja: '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7.5 10.8 12 15.3l4.5-4.5M5 20h14"/></svg>',
};
const esIPhone = () => /iP(hone|ad|od)/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1);

export function montaComparte(mundo, raiz) {
  const tactil = matchMedia('(pointer: coarse)').matches, plaza = () => mundo.capas.visitantes?.p, api = mundo.compartir = { codigo: abreCodigo, foto: toma, ultima: null, get liga() { return `${CASA}/${plaza()?.codigo ? '?de=' + plaza().codigo : ''}`; } };
  const enQR = () => api.liga.replace('.com/?', '.com?');                                                                   // la misma liga, una letra más corta: el código sale con cuadritos más grandes
  // ── Los dos botones ──
  const barra = el('nav', 'comparte'), boton = (ic, txt, tecla, f, cls) => { const b = el('button', cls); b.type = 'button'; b.innerHTML = ic; b.title = tactil ? txt : `${txt} (${tecla})`; b.setAttribute('aria-label', txt); if (nuevo(txt)) b.classList.add('nuevo'); b.hidden = !toca(txt); b.onclick = e => { e.stopPropagation(); b.blur(); f(); }; barra.append(b); return b; };
  barra.setAttribute('aria-label', 'Compartir'); boton(IC.qr, 'Código QR', 'K', abreCodigo, 'c-qr'); const bFoto = boton(IC.baja, 'Descargar', 'G', toma, 'c-baja'); raiz.append(barra);
  const arriba = raiz.querySelector('.barra'), acomoda = () => { if (arriba && barra.offsetWidth) arriba.style.setProperty('--comparte', barra.offsetWidth + 26 + 'px'); }; acomoda(); addEventListener('resize', acomoda); document.fonts?.ready.then(acomoda);

  // ── Una hoja para las dos cosas ──
  const h = el('section', 'mapa invita oculto'), hoja = el('div', 'hoja'), cierra = el('button', 'cierra', '×'), caja = el('div', 'in'); cierra.type = 'button'; cierra.setAttribute('aria-label', 'Cerrar'); hoja.append(cierra, caja); h.append(hoja); let que = '';
  const abre = cual => { que = cual; h.dataset.que = cual; mundo.hoja(h); hoja.scrollTop = 0; }, bot = (txt, f, cls) => { const b = el('button', cls, txt); b.type = 'button'; b.onclick = f; return b; };
  let tDice = 0; const di = (e, txt) => { e.textContent = txt; clearTimeout(tDice); tDice = setTimeout(() => { e.textContent = ''; }, 4000); };

  // ── Copiar, compartir, guardar: con respaldo para cada navegador ──
  async function copia(txt, campo) {
    try { await navigator.clipboard.writeText(txt); return true; } catch { /* sin permiso o sin esa función: a la antigua */ }
    campo.focus(); campo.setSelectionRange(0, 99999); try { return document.execCommand('copy'); } catch { return false; }
  }
  const puedeMandar = archivo => { try { return !!navigator.canShare?.({ files: [archivo] }); } catch { return false; } };
  async function comparte(que2) { try { await navigator.share(que2); return true; } catch (err) { return err?.name === 'AbortError'; } }
  function guarda(archivo) { const u = URL.createObjectURL(archivo), a = el('a'); a.href = u; a.download = archivo.name; a.rel = 'noopener'; a.style.display = 'none'; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 60000); }
  const aArchivo = (cv, tipo, q, nombre) => new Promise((si, no) => cv.toBlob(b => { if (!b) return no(new Error('sin imagen')); si(new File([b], `${nombre}.${b.type === 'image/png' ? 'png' : 'jpg'}`, { type: b.type })); }, tipo, q));

  // ── Código QR ──
  function abreCodigo() {
    if (que === 'codigo' && h.isConnected && !h.classList.contains('oculto')) return mundo.hoja(null); caja.textContent = ''; const p = plaza(), liga = api.liga, q = qr(enQR());
    const cv = el('canvas', 'in-qr'), lado = (q.n + 8) * 12; cv.width = cv.height = lado; pintaQR(cv.getContext('2d'), q, 0, 0, lado); cv.setAttribute('role', 'img'); cv.setAttribute('aria-label', 'Código QR de tu invitación: ' + liga);
    const campo = el('input', 'in-liga'), dice = el('output', 'in-dice'), f = el('div', 'in-fila'), f2 = el('div', 'in-fila'); campo.readOnly = true; campo.value = liga; campo.setAttribute('aria-label', 'Tu liga'); campo.onclick = () => campo.select(); dice.setAttribute('aria-live', 'polite');
    const bCopia = bot('Copiar', async () => { const ok = await copia(liga, campo); di(dice, ok ? 'Liga copiada. Pégala donde quieras.' : 'Déjala apretada para copiarla.'); }, 'oro'); f.append(campo, bCopia);
    if (navigator.share) f2.append(bot('Compartir', async () => { if (!await comparte({ title: 'Isla La Encantada', text: 'Te invito a mi isla. Nos vemos ahí:', url: liga })) di(dice, 'No se pudo abrir. Copia la liga.'); }));
    f2.append(bot('Guardar el código', async () => { const a = await aArchivo(tarjeta(q), 'image/png', 1, 'isla-la-encantada-codigo-qr'); if (esIPhone() && puedeMandar(a)) comparte({ files: [a] }); else { guarda(a); di(dice, 'Guardado en tus descargas.'); } }));
    const quien = p?.yo && !/^Visitante/.test(p.yo.nombre) ? p.yo.nombre : ''; caja.append(el('h2', '', quien ? `La invitación de ${quien}` : 'Tu invitación'), el('p', '', p?.codigo ? 'Que lo escaneen con la cámara del celular, o mándales la liga. Quien entre con ella llega de tu parte.' : 'Que lo escaneen con la cámara del celular, o mándales la liga. Tu código personal sale en cuanto haya conexión.'), cv, f, f2, dice);
    if (p?.llegaron) caja.append(el('p', 'in-van', p.llegaron === 1 ? 'Ya llegó 1 persona con tu invitación.' : `Ya llegaron ${p.llegaron} personas con tu invitación.`)); abre('codigo');
  }
  /** El código solo, listo para imprimir o mandar. */
  function tarjeta(q) {
    const cv = el('canvas'), g = cv.getContext('2d'); cv.width = 1200; cv.height = 1480; g.fillStyle = '#fff'; g.fillRect(0, 0, 1200, 1480); const c = Math.floor(1040 / (q.n + 8)), t = c * (q.n + 8); pintaQR(g, q, Math.round((1200 - t) / 2), 60, t);
    g.fillStyle = '#10181a'; g.textAlign = 'center'; g.font = '300 92px Didot, "Bodoni MT", "Playfair Display", Georgia, serif'; g.fillText('Isla La Encantada', 600, 1250); g.font = '400 40px system-ui, sans-serif'; g.fillStyle = '#4b5558'; g.fillText(api.liga.replace('https://', ''), 600, 1340); return cv;
  }

  // ── Descargar lo que se ve ──
  let ocupado = false, tomada = null; const FUERA = '.comparte, .invita, .c-flash, #carga, .aj-codigo output', MANDOS = '.barra, .minimapa, .hora, .pide, .punto, .ayuda, .pl-boton, .aviso-control, .palanca';
  async function toma() {
    if (ocupado) return; ocupado = true; bFoto.classList.add('va'); const flash = el('i', 'c-flash');
    try {
      const m = mide([...document.body.children].filter(e => e !== mundo.renderer.domElement && !/^(SCRIPT|STYLE|TEMPLATE)$/.test(e.tagName)), { omite: e => e.matches(FUERA), mandos: e => e.matches(MANDOS) });
      const fondo = mundo.retrato(LARGO[mundo.calidad.nombre] || 3200), escala = fondo.width / innerWidth; raiz.append(flash); setTimeout(() => flash.remove(), 700);
      const capa = async ops => { if (!ops.length) return null; const c = el('canvas'); c.width = fondo.width; c.height = fondo.height; await pinta(c.getContext('2d'), ops, { escala, fondo }); return c; };
      tomada = { fondo, escala, mandos: await capa(m.mandos), resto: await capa(m.resto), nombre: `isla-la-encantada-${new Date().toLocaleString('sv-SE').replace(/\D+/g, '-')}` };
      await entrega(true);
    } catch (err) { console.error('[foto]', err); mundo.capas.visitantes?.chat?.dice?.('No se pudo tomar la foto. Intenta otra vez.'); } finally { ocupado = false; bFoto.classList.remove('va'); }
  }
  /** Junta el mundo, lo que va encima y la marca de agua. */
  function arma() {
    const { fondo, escala, mandos, resto } = tomada, cv = el('canvas'), g = cv.getContext('2d'), limpia = gustos.lee('foto-limpia', false); cv.width = fondo.width; cv.height = fondo.height; g.drawImage(fondo, 0, 0); if (mandos && !limpia) g.drawImage(mandos, 0, 0); if (resto) g.drawImage(resto, 0, 0); marca(g, cv.width, cv.height, escala, limpia ? [resto] : [mandos, resto]); return cv;
  }
  /** La marca de agua: tu código, chico pero escaneable, en la esquina donde no tape nada. */
  function marca(g, w, a, escala, capas) {
    const q = qr(enQR()), corto = Math.min(w, a), c = Math.max(3, Math.round(corto * 0.135 / (q.n + 4))), t = c * (q.n + 4), letra = Math.max(11, Math.round(t * 0.083)), aire = Math.round(t * 0.05), an = t + aire * 2, al = t + aire + letra * 3.1, m = Math.round(16 * escala);
    const k = 200 / Math.max(w, a), mini = el('canvas'); mini.width = Math.ceil(w * k); mini.height = Math.ceil(a * k); const mg = mini.getContext('2d', { willReadFrequently: true }); for (const x of capas) if (x) mg.drawImage(x, 0, 0, mini.width, mini.height); const d = mg.getImageData(0, 0, mini.width, mini.height).data;
    const tapa = (x, y) => { let n = 0, t2 = 0; for (let j = Math.max(0, Math.floor(y * k) - 1); j < Math.min(mini.height, (y + al) * k + 1); j++) for (let i = Math.max(0, Math.floor(x * k) - 1); i < Math.min(mini.width, (x + an) * k + 1); i++) { t2++; if (d[(j * mini.width + i) * 4 + 3] > 40) n++; } return n / t2; };
    // se prueba toda la pantalla: lo primero es no tapar nada; después, que quede pegada a una orilla (abajo a la derecha, si se puede)
    const X = w - an - m * 2, Y = a - al - m * 2, N = 24; let mejor = [m + X, m + Y], menos = Infinity; for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { const u = i / N, v = j / N, x = Math.round(m + X * u), y = Math.round(m + Y * v), n = tapa(x, y) * 20 + Math.min(u, 1 - u) + Math.min(v, 1 - v) + (1 - u) * 0.05 + (1 - v) * 0.12; if (n < menos) { menos = n; mejor = [x, y]; } }
    const [x, y] = mejor, r = Math.round(t * 0.07); g.save(); g.shadowColor = '#0006'; g.shadowBlur = 14 * escala; g.fillStyle = 'rgba(255, 255, 255, .93)'; g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + an, y, x + an, y + al, r); g.arcTo(x + an, y + al, x, y + al, r); g.arcTo(x, y + al, x, y, r); g.arcTo(x, y, x + an, y, r); g.closePath(); g.fill(); g.shadowColor = 'transparent';
    pintaQR(g, q, x + aire, y + aire, t, '#10181a', 2); g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillStyle = '#10181a'; g.font = `400 ${Math.round(letra * 1.22)}px Didot, "Bodoni MT", "Playfair Display", Georgia, serif`; g.fillText('Isla La Encantada', x + an / 2, y + aire + t + letra * 0.95, t); g.fillStyle = '#4b5558'; g.font = `500 ${Math.round(letra * 0.88)}px system-ui, sans-serif`; g.fillText('isla.capitaltorreon.com', x + an / 2, y + aire + t + letra * 2.2, t); g.restore(); api.marca = { x, y, w: an, h: al };
  }
  async function entrega(baja) {
    const cv = arma(), archivo = await aArchivo(cv, 'image/jpeg', 0.97, tomada.nombre), telefono = esIPhone(), manda = puedeMandar(archivo); api.ultima = { archivo, w: cv.width, h: cv.height }; if (baja && !telefono) guarda(archivo);
    if (api.url) URL.revokeObjectURL(api.url); api.url = URL.createObjectURL(archivo); caja.textContent = ''; const img = el('img', 'in-foto'), dice = el('output', 'in-dice'), f = el('div', 'in-fila'); img.src = api.url; img.alt = 'Tu foto de la isla'; dice.setAttribute('aria-live', 'polite');
    if (telefono) { if (manda) f.append(bot('Guardar o compartir', () => comparte({ files: [archivo] }), 'oro')); } else { if (manda) f.append(bot('Compartir', () => comparte({ files: [archivo], title: 'Isla La Encantada' }), 'oro')); f.append(bot('Descargar otra vez', () => { guarda(archivo); di(dice, 'Guardada en tus descargas.'); })); }
    if (navigator.clipboard?.write && window.ClipboardItem && !tactil) f.append(bot('Copiar imagen', async () => { try { await navigator.clipboard.write([new ClipboardItem({ 'image/png': new Promise((si, no) => cv.toBlob(b => (b ? si(b) : no(new Error('sin imagen'))), 'image/png')) })]); di(dice, 'Copiada. Pégala donde quieras.'); } catch { di(dice, 'Este navegador no deja copiar imágenes.'); } }));
    const chat = mundo.capas.visitantes?.chat; if (chat?.vista && chat.adjunta) f.append(bot('Mandar al chat', () => { mundo.hoja(null); chat.adjunta(archivo); }));
    const limpia = gustos.lee('foto-limpia', false); if (tomada.mandos) f.append(bot(limpia ? 'Con botones' : 'Sin botones', async () => { gustos.pon('foto-limpia', !limpia); await entrega(false); }));
    caja.append(el('h2', '', telefono ? 'Tu foto está lista' : baja ? 'Foto guardada' : 'Tu foto'), el('p', '', telefono ? (manda ? 'Toca «Guardar o compartir» y luego «Guardar imagen».' : 'Deja el dedo sobre la foto y elige «Guardar en Fotos».') : baja ? `Está en tus descargas, a ${cv.width} × ${cv.height} puntos y con tu código QR.` : 'Descárgala para quedarte con ésta.'), img, f, dice); abre('foto');
  }

  // ── Un GIF de lo que se ve, para el chat ──
  mundo.clip = async alAvance => {
    const N = 24, MS = 125, L = mundo.renderer.domElement, k = 320 / Math.max(innerWidth, innerHeight), c = el('canvas'); c.width = Math.round(innerWidth * k); c.height = Math.round(innerHeight * k); const g = c.getContext('2d', { willReadFrequently: true }), cuadros = []; let sigue = 0, mini = null;
    await new Promise((si, no) => {
      const vence = setTimeout(() => { mundo.trasCuadro = null; no(Object.assign(new Error('clip'), { motivo: 'grabar' })); }, 15000);
      mundo.trasCuadro = () => { const t = performance.now(); if (t < sigue) return; sigue = Math.max(sigue + MS, t + MS * 0.6); g.drawImage(L, 0, 0, c.width, c.height); cuadros.push(g.getImageData(0, 0, c.width, c.height).data); if (!mini) { const s = el('canvas'); s.width = 20; s.height = Math.max(1, Math.round(20 * c.height / c.width)); s.getContext('2d').drawImage(c, 0, 0, s.width, s.height); mini = s.toDataURL('image/jpeg', 0.5); } alAvance?.(`Grabando… ${Math.round(cuadros.length / N * 100)} %`); if (cuadros.length >= N) { clearTimeout(vence); mundo.trasCuadro = null; si(); } };
    });
    const r = await enWorker.arma(c.width, c.height, cuadros, MS); return { ...r, mini, tipo: 'image/gif', anima: true };
  };
  return api;
}
