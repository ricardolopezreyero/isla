// RLR · Isla La Encantada — Ricardo López Reyero
// La hoja de Ajustes: tus avatares, lo que has contratado y tu tarjeta (facturacion.js), la plática (tu nombre, oír los audios, tu código), tu privacidad, los controles de juegos y las sugerencias (sugerencias.js).
//   montaAjustes(mundo) → mundo.ajustes = { abre('controles' | 'avatares' | 'facturacion' | 'tarjeta' | 'platica' | 'privacidad' | 'sugerencias' | 'codigo'), cierra(), alterna(), abierta }      La abre interfaz/ui.js, tecla O.
// Aquí sólo se pregunta y se muestra: lo que se elige vive en nucleo/gustos.js, los botones en nucleo/control.js y la plática en social/platica.js.
import { gustos } from '../nucleo/gustos.js';
import { respuesta, responde } from '../nucleo/llegada.js';
import { ACCIONES } from '../nucleo/control.js';
import { generadas } from '../gente/generador.js';
import { GENERADOR } from '../nucleo/red.js';
import { cuanto, vacia } from '../nucleo/alacena.js';
import { escribiendo } from '../social/caja.js';
import { creaFacturacion } from './facturacion.js';
import { creaSugerencias } from './sugerencias.js';

const _RLR = 'Ricardo López Reyero';
const el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt !== undefined) e.textContent = txt; return e; };
const CORREO = 'contacto@ingenieriadigital.mx';
const FALLO = { 'nombre-ocupado': 'Ese nombre ya lo tiene alguien. Prueba con otro.', 'nombre-malo': 'Usa de 2 a 20 letras o números.', red: 'No hay conexión. Intenta otra vez.' };

export function montaAjustes(mundo) {
  const h = el('section', 'mapa ajustes oculto'), hoja = el('div', 'hoja'), cierra = el('button', 'cierra', '×'), caja = el('div', 'aj'); cierra.type = 'button'; cierra.setAttribute('aria-label', 'Cerrar Ajustes'); h.setAttribute('aria-label', 'Ajustes'); hoja.append(cierra, el('h2', '', 'Ajustes'), caja); h.append(hoja);
  const cuentas = creaFacturacion(mundo, () => api.refresca()), sugiere = creaSugerencias(() => { pinta(); caja.querySelector('[data-id=sugerencias]')?.scrollIntoView({ block: 'start' }); }); let clase = null, verCodigo = false, seVa = false, armario = null, donde = caja;
  const bot = (txt, f, c = '') => { const b = el('button', c, txt); b.type = 'button'; b.onclick = f; return b; }, seccion = (id, titulo) => { const s = el('section', 'aj-parte'); s.dataset.id = id; s.append(el('h3', '', titulo)); donde.append(s); return s; };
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

  /** Tus avatares: cada uno es otra persona para los demás, con su nombre, su cuerpo y sus propias pláticas. */
  function avatares() {
    const V = mundo.capas.visitantes, p = V?.p, s = seccion('avatares', 'Tus avatares'); if (!p?.yo) { nota(s, 'Tus avatares aparecen aquí en cuanto haya conexión.'); return; }
    s.append(el('p', '', 'Puedes tener varios. Cada uno tiene su nombre, su apariencia y su propia historia con cada persona de la isla. Nadie más puede saber que son tuyos.')); const l = el('div', 'aj-avatares'), dice = el('p', 'aj-estado'), foto = v => { const i = el('img'); i.src = `${GENERADOR}mini/${v}.webp`; i.alt = ''; i.loading = 'lazy'; return i; };
    const espera = (f, txt) => { dice.textContent = txt; f.then(() => { armario = null; pinta(); }, err => { dice.textContent = FALLO[err.motivo] || 'No se pudo. Intenta otra vez.'; }); };
    for (const x of p.perfiles) { const soy = x.id === p.yo.id, b = bot('', () => { if (!soy) espera(V.avatares.usa(x.id), `Entrando como ${x.nombre}…`); }, soy ? 'si' : ''); b.setAttribute('aria-pressed', soy); const t = el('span'); t.append(el('b', '', x.nombre), el('small', '', soy ? 'Eres tú ahora' : x.sin ? `${x.sin} sin leer` : x.platicas ? `${x.platicas} ${x.platicas === 1 ? 'plática' : 'pláticas'}` : 'Sin pláticas')); b.append(foto(x.avatar), t); l.append(b); } s.append(l, dice); { const f = el('div', 'aj-fila'); f.append(el('span', '', 'Cada avatar tiene su clóset: casual, traje de baño, elegante y ropa interior.'), bot('Abrir mi clóset', () => mundo.vestidor.closet(), 'oro')); s.append(f); }
    if (p.suelto) { const f = el('div', 'aj-fila'); f.append(el('span', '', `Antes de iniciar sesión platicaste como ${p.suelto.nombre}.`), bot('Sumarlo a mis avatares', () => espera(p.adopta(), 'Sumándolo…'), 'oro')); s.append(f); }
    if (!armario) { const f = el('div', 'aj-fila'); f.append(bot('Cambiar cómo me veo', () => { armario = { para: 'cambia', cual: p.yo.avatar, nombre: '' }; pinta(); })); if (p.perfiles.length < 12) f.append(bot('Estrenar otro avatar', () => { armario = { para: 'estrena', cual: null, nombre: '' }; pinta(); })); s.append(f); return; }
    const o = el('form', 'aj-armario'), va = el('button', 'oro', armario.para === 'cambia' ? 'Así me quiero ver' : 'Estrenarlo'), r = el('div', 'aj-cuerpos'); va.type = 'submit'; r.setAttribute('role', 'listbox'); r.setAttribute('aria-label', 'Cómo se ve');
    if (armario.para === 'estrena') { const q = el('label', 'aj-pide', 'Cómo se llama'), n = el('input'); n.maxLength = 20; n.placeholder = 'Su nombre'; n.autocomplete = 'off'; n.value = armario.nombre; n.oninput = () => { armario.nombre = n.value; lista(); }; q.append(n); o.append(q); }
    const lista = () => { va.disabled = !armario.cual || (armario.para === 'estrena' && armario.nombre.trim().length < 2); for (const b of r.children) b.setAttribute('aria-selected', b.dataset.id === armario.cual); };
    const cuales = el('div', 'aj-fila'); let sexo = '';      // son cientos: sólo se arman las de un sexo
    generadas().then(hay => { const suyos = hay.filter(x => !x.uniforme).sort((a, b) => (b.version || 0) - (a.version || 0)), llena = x => { sexo = x; for (const b of cuales.children) b.setAttribute('aria-pressed', b.dataset.s === x); r.replaceChildren(); r.scrollTop = 0; for (const c of suyos.filter(y => y.sexo === sexo)) { const b = bot('', () => { armario.cual = c.id; lista(); }); b.dataset.id = c.id; b.setAttribute('role', 'option'); b.setAttribute('aria-label', 'Apariencia ' + c.id.slice(1)); b.append(foto(c.id)); r.append(b); } lista(); }; for (const [x, n] of [['f', 'Mujer'], ['m', 'Hombre']]) { const b = bot(n, () => llena(x)); b.dataset.s = x; cuales.append(b); } if (hay.length) llena(suyos.find(x => x.id === armario?.cual)?.sexo || 'f'); if (!hay.length) r.append(el('p', 'aj-nota', 'Ahorita no se pueden traer las apariencias. Intenta en un momento.')); });
    const f = el('div', 'aj-fila'); f.append(va, bot('Mejor no', () => { armario = null; pinta(); })); o.append(cuales, r, f); lista();
    o.onsubmit = e => { e.preventDefault(); if (va.disabled) return; const { para, cual, nombre } = armario; espera(para === 'cambia' ? V.avatares.cambia(cual) : V.avatares.estrena({ nombre: nombre.trim(), avatar: cual }), para === 'cambia' ? 'Cambiándote…' : 'Estrenándolo…'); }; s.append(o);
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
  /** Tu privacidad: las dos páginas y el borrado de todo (src/plaza.js, olvida). */
  function privacidad() {
    const p = mundo.capas.visitantes?.p, s = seccion('privacidad', 'Tu privacidad'), liga = (a, txt) => { const x = el('a', '', txt); x.href = a; x.target = '_blank'; x.rel = 'noopener'; return x; };
    const l = el('p', 'aj-ligas'); l.append(liga('/privacidad/', 'Aviso de privacidad'), liga('/terminos/', 'Términos y reglas')); s.append(l);
    if (respuesta()) { const f = el('div', 'aj-fila'), si = respuesta() === 'si'; f.append(el('span', '', si ? 'Le avisamos a TikTok que visitaste la isla y si entraste.' : 'A TikTok no le avisamos nada de ti.'), bot(si ? 'Ya no avisarle' : 'Sí avisarle', () => { responde(!si); pinta(); })); s.append(f); }
    const g = el('div', 'aj-fila'), pesa = el('span', '', ''), quita = bot('Vaciar', async () => { quita.disabled = true; await vacia(); pesa.textContent = 'Listo: ya no hay nada de la isla guardado en este aparato.'; quita.remove(); }); g.hidden = true; g.append(pesa, quita); s.append(g);
    cuanto().then(n => { if (n > 1e5) { pesa.textContent = `La isla guarda ${Math.max(1, Math.round(n / 1e6))} MB en este aparato para abrir más rápido.`; g.hidden = false; } });
    const r = el('p', '', '¿Alguien te molesta? Bloquéalo desde su plática. Si es grave, escríbenos: '); r.append(liga('mailto:' + CORREO, CORREO)); s.append(r); if (!p?.yo) return;
    if (!seVa) { s.append(el('p', '', 'Puedes borrar todo lo que la isla guarda de ti.')); const f = el('div', 'aj-fila'); f.append(bot('Borrar todo lo mío', () => { seVa = true; pinta(); caja.querySelector('[data-borra]')?.focus(); }, 'peligro')); s.append(f); return; }
    const o = el('form', 'aj-nombre'), n = el('input'), va = el('button', 'peligro', 'Borrar para siempre'), dice = el('span', 'aj-dice'); va.type = 'submit'; va.disabled = true; n.dataset.borra = '1'; n.autocomplete = 'off'; n.spellcheck = false; n.maxLength = 10; n.placeholder = 'BORRAR';
    s.append(el('p', 'aj-ojo', `Se ${p.perfiles.length > 1 ? `van tus ${p.perfiles.length} avatares` : 'va tu avatar'}, tus pláticas, tus fotos, tus audios, tus llaves y tu facturación. No hay forma de recuperarlos, ni con tu código. Lo que otros te escribieron se queda con ellos.`));
    const t = el('label', '', 'Para confirmar, escribe BORRAR'); n.id = 'aj-borra'; t.htmlFor = n.id; n.oninput = () => { va.disabled = n.value.trim().toUpperCase() !== 'BORRAR'; };
    o.append(t, n, va, dice); o.onsubmit = e => { e.preventDefault(); if (va.disabled) return; va.disabled = true; dice.textContent = 'Borrando…'; p.olvidame().catch(() => { va.disabled = false; dice.textContent = 'No se pudo. Revisa tu conexión e intenta otra vez.'; }); };
    const f = el('div', 'aj-fila'); f.append(bot('Mejor no', () => { seVa = false; pinta(); })); s.append(o, f);
  }
  const lee = k => { try { return localStorage.getItem(k); } catch { return null; } };
  /** Arriba de todo, para llegar de un toque a cada parte: en el celular la hoja es larga. */
  function indice() { const n = el('nav', 'aj-indice'); for (const [id, t] of [['avatares', 'Avatares'], ['sugerencias', 'Sugerencias'], ['facturacion', 'Facturación'], ['tarjeta', 'Tarjeta'], ['platica', 'Plática'], ['privacidad', 'Privacidad'], ['controles', 'Controles']]) n.append(bot(t, () => caja.querySelector(`[data-id=${id}]`)?.scrollIntoView({ block: 'start', behavior: 'smooth' }))); return n; }
  function pinta() { const y = hoja.scrollTop; caja.textContent = ''; donde = el('div'); caja.append(indice(), donde); avatares(); platica(); privacidad(); donde = el('div'); caja.append(donde); sugiere.pinta(seccion('sugerencias', 'Sugerencias y comentarios')); cuentas.pinta(seccion('facturacion', 'Facturación')); cuentas.tarjeta(seccion('tarjeta', 'Tarjeta')); controles(); hoja.scrollTop = y; if (mundo.control) mundo.control.alCambiar = () => { if (api.abierta && !clase && !h.contains(document.activeElement?.closest?.('form'))) pinta(); }; }

  h.addEventListener('keydown', e => { if (escribiendo(e) && e.key !== 'Escape') e.stopPropagation(); });
  const api = mundo.ajustes = {
    get abierta() { return h.isConnected && !h.classList.contains('oculto'); },
    abre(que = '') { clase?.deja(); clase = armario = null; cuentas.olvida(); verCodigo = seVa = false; pinta(); mundo.hoja(h); hoja.scrollTop = 0; const a = que === 'codigo' ? caja.querySelector('[data-codigo]') : que && caja.querySelector(`[data-id=${que}]`); if (a) { a.scrollIntoView({ block: que === 'codigo' ? 'center' : 'start' }); if (que === 'codigo') a.focus(); } },
    /** Cambió algo por fuera (otro avatar, otro nombre): se vuelve a pintar, si no se está escribiendo aquí. */
    refresca() { if (api.abierta && !clase && !armario && !h.contains(document.activeElement?.closest?.('form'))) pinta(); },
    cierra() { mundo.hoja(null); }, alterna() { api.abierta ? api.cierra() : api.abre(); },
  };
  if (mundo.contrata) mundo.contrata.alCambiar = () => { cuentas.olvida(); api.refresca(); };
  return api;
}
