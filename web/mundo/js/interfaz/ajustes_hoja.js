// RLR · Isla La Encantada — Ricardo López Reyero
// La hoja de Ajustes: los controles de juegos (qué hace cada botón, enseñar uno raro, conectar el de Wii) y la plática (tu nombre, oír los audios, tu código).
//   montaAjustes(mundo) → mundo.ajustes = { abre('controles' | 'platica' | 'codigo'), cierra(), alterna(), abierta }      La abre interfaz/ui.js, tecla O.
// Aquí sólo se pregunta y se muestra: lo que se elige vive en nucleo/gustos.js, los botones en nucleo/control.js y la plática en social/platica.js.
import { gustos } from '../nucleo/gustos.js';
import { ACCIONES } from '../nucleo/control.js';

const _RLR = 'Ricardo López Reyero';
const el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt !== undefined) e.textContent = txt; return e; };
const FALLO = { 'nombre-ocupado': 'Ese nombre ya lo tiene alguien. Prueba con otro.', 'nombre-malo': 'Usa de 2 a 20 letras o números.', red: 'No hay conexión. Intenta otra vez.' };

export function montaAjustes(mundo) {
  const h = el('section', 'mapa ajustes oculto'), hoja = el('div', 'hoja'), cierra = el('button', 'cierra', '×'), caja = el('div', 'aj'); cierra.type = 'button'; cierra.setAttribute('aria-label', 'Cerrar Ajustes'); h.setAttribute('aria-label', 'Ajustes'); hoja.append(cierra, el('h2', '', 'Ajustes'), caja); h.append(hoja);
  let clase = null, verCodigo = false;
  const bot = (txt, f, c = '') => { const b = el('button', c, txt); b.type = 'button'; b.onclick = f; return b; }, seccion = (id, titulo) => { const s = el('section', 'aj-parte'); s.dataset.id = id; s.append(el('h3', '', titulo)); caja.append(s); return s; };
  const nota = (s, txt) => { const p = el('p', 'aj-nota', txt); s.append(p); return p; };
  /** Un renglón que se prende y se apaga. */
  const llave = (s, txt, n, omision) => { const b = el('button', 'aj-llave'); b.type = 'button'; b.setAttribute('role', 'switch'); const pon = () => b.setAttribute('aria-checked', String(!!gustos.lee(n, omision))); b.append(el('span', '', txt), el('i')); b.onclick = () => { gustos.pon(n, !gustos.lee(n, omision)); pon(); }; pon(); s.append(b); };

  function controles() {
    const c = mundo.control, s = seccion('controles', 'Controles'); s.append(el('p', '', 'Toda la isla está hecha para jugarse con control: PlayStation, Xbox, Nintendo y casi cualquier otro. Conéctalo por cable o Bluetooth y aprieta un botón.'));
    const estado = el('p', 'aj-estado' + (c?.hay && !c.falta ? ' si' : ''), c?.hay ? (c.falta ? 'Hay un control conectado que no conozco. Enséñamelo aquí abajo.' : `Conectado: ${c.nombre}`) : 'Todavía no veo ningún control.'); s.append(estado);
    if (clase) { const t = c.lecciones[clase.paso], d = el('div', 'aj-leccion'); d.append(el('b', '', `${clase.paso + 1} de ${c.lecciones.length}`), el('p', '', t[1]), bot('No lo tiene, saltar', () => clase.salta()), bot('Dejarlo', () => { clase.deja(); clase = null; pinta(); })); s.append(d); return; }
    const l = el('dl', 'aj-botones'), tipoAntes = c?.hay ? null : 'PlayStation / Xbox / Nintendo'; l.append(el('dt', '', c?.tipo === 'wii' ? 'Nunchuk' : 'Palanca izquierda'), el('dd', '', 'Caminar'), el('dt', '', c?.tipo === 'wii' ? 'Cruceta' : 'Palanca derecha'), el('dd', '', 'Mirar alrededor'));
    const DE_TODOS = { usar: '✕ / A / A', atras: '○ / B / B', habla: '□ / X / Y', chat: '△ / Y / X', vista: 'L1 / LB / L', corre: 'R1 / RB / R', baja: 'L2 / LT / ZL', sube: 'R2 / RT / ZR', mapa: 'Create / Vista / −', ajustes: 'Options / Menú / +', trota: 'L3 / LS', centra: 'R3 / RS' };
    for (const a in ACCIONES) { const que = ACCIONES[a][1], cual = tipoAntes ? DE_TODOS[a] : c.aprendido ? 'El que elegiste' : c.letra(a); if (que && cual) l.append(el('dt', '', cual), el('dd', '', que)); } if (c?.tipo !== 'wii') l.append(el('dt', '', 'Cruceta'), el('dd', '', 'Moverte por los menús'));
    if (tipoAntes) nota(s, 'En orden: PlayStation / Xbox / Nintendo'); s.append(l);
    const v = el('label', 'aj-rango', 'Qué tan rápido volteas'), r = el('input'); r.type = 'range'; r.min = 0.4; r.max = 2.2; r.step = 0.1; r.value = gustos.lee('giro', 1); r.oninput = () => gustos.pon('giro', +r.value); v.append(r); s.append(v);
    llave(s, 'Mirar al revés (la palanca arriba baja la vista)', 'voltea', false); llave(s, 'Que vibre cuando alguien quiera platicar', 'vibra', true);
    const f = el('div', 'aj-fila'); if (c?.hay && c.tipo !== 'wii') { f.append(bot(c.aprendido ? 'Enseñártelo otra vez' : 'Enseñar mi control', () => { clase = c.enseña(paso => { if (paso < 0) clase = null; else if (clase) clase.paso = paso; pinta(); }); if (clase) clase.paso = 0; pinta(); }, c.falta ? 'oro' : '')); if (c.aprendido) f.append(bot('Olvidar lo que elegí', () => { c.olvida(); pinta(); })); }
    if (c?.puedeWii && c.tipo !== 'wii') f.append(bot('Conectar un control de Wii', () => c.conectaWii().then(si => { if (!si) estado.textContent = 'No se conectó. Primero empareja el control de Wii con el Bluetooth de tu computadora.'; pinta(si); }).catch(() => { estado.textContent = 'La computadora no dejó abrir el control de Wii.'; }))); if (f.childElementCount) s.append(f);
    nota(s, c?.puedeWii ? 'El de Wii se empareja por Bluetooth y funciona en Chrome o Edge de computadora, con o sin Nunchuk.' : 'El de Wii sólo funciona en Chrome o Edge de computadora.');
  }

  function platica() {
    const V = mundo.capas.visitantes, p = V?.p, s = seccion('platica', 'Plática'); if (!p) { nota(s, 'El chat no está encendido en esta visita.'); return; }
    const yo = p.yo, quien = el('form', 'aj-nombre'), n = el('input'), g = bot('Guardar', null); g.type = 'submit'; n.value = yo?.nombre || ''; n.maxLength = 20; n.placeholder = 'Tu nombre de usuario'; n.setAttribute('aria-label', 'Tu nombre de usuario'); n.autocomplete = 'off'; const dice = el('span', 'aj-dice'); quien.append(el('label', '', 'Tu nombre'), n, g, dice);
    quien.onsubmit = e => { e.preventDefault(); p.nombre(n.value).then(x => { gustos.pon('nombre', x); n.value = x; dice.textContent = 'Listo'; }).catch(err => { dice.textContent = FALLO[err.motivo] || 'No se pudo cambiar. Intenta otra vez.'; }); }; s.append(quien);
    llave(s, 'Oír los audios en cuanto lleguen', 'oye', true);
    s.append(el('p', '', 'Lo que platican queda cifrado: sólo lo pueden leer quienes estaban ahí. Ni nosotros podemos abrirlo.'));
    const l = V.llavero; s.append(el('h4', '', 'Tu código de recuperación'), el('p', '', lee('ct_sesion') ? 'Si cambias de aparato, con este código vuelves a leer tus pláticas. Guárdalo: no hay otra forma, ni nosotros te lo podemos dar.' : 'Guárdalo. Si inicias sesión y luego entras desde otro aparato, con este código vuelves a leer tus pláticas. Ni nosotros te lo podemos dar.'));
    const c = el('div', 'aj-codigo'), t = el('output', '', verCodigo ? l.codigo : '•••• •••• •••• •••• ••••'); c.append(t, bot(verCodigo ? 'Esconder' : 'Ver', () => { verCodigo = !verCodigo; pinta(); }), bot('Copiar', e => navigator.clipboard?.writeText(l.codigo).then(() => { e.target.textContent = 'Copiado'; }).catch(() => { verCodigo = true; pinta(); })), bot('Guardar en un archivo', () => { const a = el('a'); a.href = URL.createObjectURL(new Blob([`Isla La Encantada\nCódigo de recuperación de ${p.yo?.nombre || 'mis pláticas'}:\n\n${l.codigo}\n\nSirve para leer tus pláticas en otro aparato. No se lo des a nadie.\n`], { type: 'text/plain' })); a.download = 'codigo-isla.txt'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); })); s.append(c);
    if (l.pasajero) nota(s, 'Este navegador no deja guardar nada (¿ventana privada?). Al cerrar se pierde la llave: guarda tu código.').classList.add('ojo');
    const o = el('form', 'aj-nombre'), i = el('input'), b = bot('Recuperar', null), d2 = el('span', 'aj-dice'); b.type = 'submit'; i.placeholder = 'XXXX-XXXX-XXXX-XXXX-XXXX'; i.autocomplete = 'off'; i.spellcheck = false; i.dataset.codigo = '1'; i.setAttribute('aria-label', 'El código de tu otro aparato'); o.append(el('label', '', 'Traigo el código de otro aparato'), i, b, d2);
    o.onsubmit = e => { e.preventDefault(); d2.textContent = 'Abriendo…'; p.recupera(i.value).then(x => { d2.textContent = x ? 'Listo, ya puedes leer tus pláticas.' : 'Ese código no abrió nada. Revísalo y entra con la misma cuenta que en el otro aparato.'; }).catch(err => { d2.textContent = FALLO[err.motivo] || 'Ese código no abrió nada. Revísalo.'; }); }; s.append(o);
    if (p.bloqueados?.length) { s.append(el('h4', '', 'Bloqueados')); for (const x of p.bloqueados) { const f = el('div', 'aj-fila'); f.append(el('span', '', x.nombre), bot('Desbloquear', () => p.bloquea(x.id, false).then(pinta).catch(() => {}))); s.append(f); } }
    nota(s, 'Al dictar, tu navegador convierte la voz en texto. Algunos, como Chrome, lo hacen en los servidores de su fabricante. Si no quieres, escribe.');
  }
  const lee = k => { try { return localStorage.getItem(k); } catch { return null; } };
  function pinta() { const y = hoja.scrollTop; caja.textContent = ''; controles(); platica(); hoja.scrollTop = y; if (mundo.control) mundo.control.alCambiar = () => { if (api.abierta && !clase && !h.contains(document.activeElement?.closest?.('form'))) pinta(); }; }

  h.addEventListener('keydown', e => { if (/^(INPUT|TEXTAREA)$/.test(e.target.tagName) && e.key !== 'Escape') e.stopPropagation(); });
  const api = mundo.ajustes = {
    get abierta() { return h.isConnected && !h.classList.contains('oculto'); },
    abre(que = '') { clase?.deja(); clase = null; verCodigo = false; pinta(); mundo.hoja(h); hoja.scrollTop = 0; const a = que === 'codigo' ? caja.querySelector('[data-codigo]') : que && caja.querySelector(`[data-id=${que}]`); if (a) { a.scrollIntoView({ block: 'center' }); if (que === 'codigo') a.focus(); } },
    cierra() { mundo.hoja(null); }, alterna() { api.abierta ? api.cierra() : api.abre(); },
  };
  return api;
}
