// RLR · Isla La Encantada — Ricardo López Reyero
// Contratar: la hoja con todo lo que hay en la isla, su foto y su precio; la ficha de cada cosa; y el recibo. Botón «Contratar», tecla X.
//   mundo.contrata = montaContrata(mundo, { ponHora })      lo monta interfaz/ui.js
//     abre('hospedaje' | 'viajes' | 'experiencias' | 'alimentos' | 'spa' | 'ropa' | 'avatares')   el catálogo en esa parte          abre('villa_12')   directo a su ficha
//     pide('b_mojito')    lo contrata de una vez, sin hoja (el «otro igual» de la mesa)                          letrero('b_mojito')  ' · $12, hoy gratis', para los avisos del mundo
//     cuenta              mi historial (nucleo/precios.js); se pinta en Ajustes → Facturación (facturacion.js)
// Precios, descuento y textos: data/precios.json. Con 100 % de descuento nadie paga y aquí no se escribe ninguna tarjeta.
// EL DÍA QUE SE COBRE: `paga()` es el único lugar donde se abre la ventana de la tarjeta (la del banco, nunca una nuestra), y src/cuentas.js confirma el pago antes de apuntar.
import { catalogo, creaCuenta, cuando, dolares, fecha, hora, hoyCuesta, pesos } from '../nucleo/precios.js';
import { D } from '../nucleo/datos.js';
import { lugarDe, LUGARES } from '../nucleo/lugares.js';
import { escribiendo } from '../social/caja.js';

const _RLR = 'Ricardo López Reyero', NADA = 'data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==', SERVIR = 'isla-por-servir', MINUTOS = 60e3;
const el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt !== undefined) e.textContent = txt; return e; };
const bot = (txt, f, c = '') => { const b = el('button', c, txt); b.type = 'button'; b.onclick = f; return b; };
const cierra = t => t.replace(/\.?$/, '.');      // «…7:23 a. m.» ya trae su punto
const plano = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const FALLO = { red: 'No hay conexión. Para apartar este lugar hace falta internet: intenta otra vez en un momento.', ocupado: 'Alguien lo acaba de tomar. Escoge otro.', 'ya-es-tuyo': 'Ya lo tienes a tu nombre.', 'ya-es-tuya': 'Esa prenda ya está en tu clóset.', 'muchos-lugares': 'Ya tienes dos al mismo tiempo. Desocupa uno en Ajustes → Facturación, o espera a que termine.', precio: 'El precio cambió mientras lo veías. Ya está el nuevo: revísalo y vuelve a tocar Contratar.', 'muchas-compras': 'Por hoy ya contrataste muchísimo. Mañana seguimos.', 'muy-seguido': 'Van muy rápido tus pedidos. Espera un segundo y vuelve a tocar.', 'sin-cobro': 'Todavía no se puede pagar.' };
/** La foto de una cosa, con su hueco ya medido para que la lista no brinque. */
export function foto(a, grande = false) { const i = el('img'); i.width = 480; i.height = 360; i.alt = ''; i.decoding = 'async'; if (!grande) i.loading = 'lazy'; if (a?.cat === 'avatares') i.classList.add('de-pie'); const sin = () => { i.onerror = null; i.className = 'sin'; i.src = NADA; }; i.onerror = sin; if (a?.foto) i.src = a.foto; else sin(); return i; }
/** «$49 · hoy $0»: el precio de siempre tachado y lo que se paga hoy. */
export function precio(a, c) { const e = el('span', 'pr-precio'), hoy = hoyCuesta(a, c); if (!a.mxn) { e.append(el('b', '', 'Siempre gratis')); return e; } if (hoy < a.mxn) e.append(el('s', '', pesos(a.mxn)), ' ', el('b', '', hoy ? 'Hoy ' + pesos(hoy) : 'Hoy gratis')); else e.append(el('b', '', pesos(a.mxn))); return e; }

export function montaContrata(mundo, { ponHora = () => {} } = {}) {
  const h = el('section', 'mapa contrata oculto'), hoja = el('div', 'hoja'), x = el('button', 'cierra', '×'), titulo = el('h2', '', 'Contratar'), caja = el('div', 'pr'); x.type = 'button'; x.setAttribute('aria-label', 'Cerrar'); h.setAttribute('aria-label', 'Contratar'); hoja.append(x, titulo, caja); h.append(hoja);
  const avisos = el('div', 'pr-avisos'); avisos.setAttribute('role', 'status'); document.getElementById('ui').append(avisos);
  let C = null, cat = 'hospedaje', grupo = '', busca = '', donde = null, antes = null, baja = 0, porServir = [], tServir = 0, tManda = 3; const letras = new Map();
  try { porServir = JSON.parse(localStorage.getItem(SERVIR) || '[]').filter(y => y && y[1] > Date.now() - 24 * 60 * MINUTOS); } catch { /* sin memoria */ }
  const guarda = () => { try { localStorage.setItem(SERVIR, JSON.stringify(porServir.slice(-12))); } catch { /* sin memoria */ } };
  const cuenta = creaCuenta(() => mundo.capas.visitantes?.p, c => api.alCambiar?.(c));
  const abre1 = catalogo().then(c => C = c).catch(() => null);

  // ── A dónde lleva cada cosa ──
  function punto(a) {
    if (a.sitio) { const s = mundo.capas.arrecife?.sitios?.find(y => y.id === a.sitio); return s && { e: s.e, n: s.n, rumbo: s.rumbo ?? 180 }; }
    if (a.actividad) { const s = D.actividades?.find(y => y.id === a.actividad); return s && { e: s.e, n: s.n - 5, rumbo: 0 }; }
    if (a.lugar) return LUGARES.find(l => l.id === a.lugar)?.punto(); if (a.en) { const l = D.piezas.filter(p => p.tipo === a.en); return lugarDe(l[Math.floor(Date.now() / 1000) % l.length]); } const p = D.piezas.find(y => y.id === a.id); return p && lugarDe(p);
  }
  async function lleva(a) {
    if (a.cat === 'ropa') return mundo.vestidor.ponme(a.id.slice(2)); mundo.hoja(null); if (a.cat === 'avatares') { await mundo.capas.visitantes?.avatares.cambia(a.id.slice(3)).catch(err => console.warn('[contratar] el avatar se cambia al volver la conexión', err.motivo || err)); return; } const p = punto(a); if (!p) return; if (a.hora !== undefined) ponHora(a.hora); await mundo.viaja(p);
    if (a.vuela) { mundo.usa.vuela?.(); mundo.jugador.pos.y += a.vuela; }
  }
  /** La comida y la bebida llegan a la mesa que tengas junto. Si no hay, se guardan y te las llevan en cuanto te acerques a una. */
  function sirve(id) { const q = id.slice(2), c = mundo.capas; if (mundo.jugador.libre) return false; if (id[0] === 'b') return !!c.bebidas?.pide?.(null, q); const s = c.platillos?.cercano?.(); return !!s && c.platillos.pide(s, q); }
  function entrega(a) { const L = mundo.capas.llamadas; if (L?.mesero && L.trae(a.id)) return 'aqui'; if (sirve(a.id)) return 'mesa'; if (L?.trae(a.id)) return 'aqui'; porServir.push([a.id, Date.now()]); guarda(); return ''; }

  // ── El proceso ──
  /** El pago. Hoy el total siempre es cero y pasa de largo; cuando haya cobro, aquí se abre la ventana segura del banco. */
  async function paga(total) { if (total <= 0) return true; throw Object.assign(new Error('sin-cobro'), { motivo: 'sin-cobro' }); }
  async function contrata(a, cid) { await paga(hoyCuesta(a, C)); const r = await cuenta.contrata(a.id, cid); mundo.gano?.({ ropa: 'ropa', hospedaje: 'villa' }[a.cat] || ''); return r; }

  // ── El catálogo ──
  const tarjeta = (a, tomados) => {
    const b = bot('', () => ficha(a.id), 'pr-cosa' + (a.pronto ? ' pronto' : '')), t = el('span', 'pr-dice'); t.append(el('b', 'pr-nombre', a.nombre), a.pronto ? el('span', 'pr-precio', 'Muy pronto') : precio(a, C)); if (a.unidad) t.append(el('small', '', a.unidad)); b.append(foto(a), t);
    const o = tomados.get(a.id); if (o?.mio) b.append(el('i', 'pr-sello si', 'Tuyo')); else if (o && o.n >= (a.cupo || 1)) b.append(el('i', 'pr-sello', 'Ocupado')); b.dataset.id = a.id; return b;
  };
  async function catalogoDe() {
    donde = null; titulo.textContent = 'Contratar'; caja.textContent = ''; if (!C) { caja.append(el('p', 'pr-nota', 'Abriendo la lista…')); try { C = await catalogo(); } catch { caja.textContent = ''; caja.append(el('p', 'pr-nota', 'La lista no se pudo abrir. Revisa tu conexión.'), bot('Intentar otra vez', catalogoDe)); return; } if (donde) return; caja.textContent = ''; }
    const aviso = el('p', 'pr-apertura'); if (C.descuento.por === 100) aviso.append(el('b', '', `${C.descuento.texto}: 100 % de descuento en todo.`), ' Ves lo que cuesta cada cosa y hoy no pagas nada. No te pedimos tarjeta.');
    const cats = el('nav', 'pr-cats'), q = el('input', 'pr-busca'), grupos = el('nav', 'pr-grupos'), lista = el('div', 'pr-lista'); q.type = 'search'; q.placeholder = 'Buscar: villa 12, mojito, avatar…'; q.setAttribute('aria-label', 'Buscar en la lista'); q.value = busca;
    for (const [id, n] of C.categorias) { const b = bot(n, () => { cat = id; grupo = ''; busca = q.value = ''; llena(); hoja.scrollTop = 0; }); b.dataset.cat = id; cats.append(b); } caja.append(aviso, cats, q, grupos, lista); let tomados = new Map(), vez = 0;
    function llena() {
      const mia = ++vez, b = plano(busca.trim()), todo = C.articulos.filter(a => b ? plano(`${a.nombre} ${a.grupo} ${a.texto} ${a.unico ? 'avatar' : ''}`).includes(b) : a.cat === cat), son = [...new Set(todo.map(a => a.grupo))]; for (const y of cats.children) y.setAttribute('aria-pressed', String(!b && y.dataset.cat === cat)); if (!son.includes(grupo)) grupo = '';
      grupos.replaceChildren(...(son.length > 1 ? son : []).map(g => { const y = bot(g, () => { grupo = grupo === g ? '' : g; llena(); }); y.setAttribute('aria-pressed', String(grupo === g)); return y; })); lista.textContent = '';
      for (const g of grupo ? [grupo] : son) { const r = el('div', 'pr-rejilla'); for (const a of todo) if (a.grupo === g) r.append(tarjeta(a, tomados)); lista.append(el('h3', '', g), r); } if (!todo.length) lista.append(el('p', 'pr-nota', 'No encontramos nada con esas palabras.')); return mia;
    }
    q.oninput = () => { busca = q.value; llena(); }; llena(); hoja.scrollTop = baja; baja = 0;
    cuenta.tomados().then(t => { if (t.size && !donde && caja.contains(lista)) { tomados = t; const y = hoja.scrollTop; llena(); hoja.scrollTop = y; } });
  }

  // ── La ficha ──
  const renglon = (l, txt, v, c = '') => { const r = el('div', c); r.append(el('dt', '', txt), el('dd', '', v)); l.append(r); };
  async function ficha(id, dice = '') {
    if (!C) { try { C = await catalogo(); } catch { return catalogoDe(); } } const a = C.de.get(id); if (!a) return catalogoDe(); if (!donde) baja = hoja.scrollTop; donde = id; cat = a.cat; caja.textContent = ''; titulo.textContent = a.nombre;
    const d = el('div', 'pr-ficha'), t = el('div', 'pr-datos'), cuentas = el('dl', 'pr-cuentas'), hoy = hoyCuesta(a, C), estado = el('p', 'pr-estado', dice); t.append(el('p', 'pr-texto', a.texto)); estado.setAttribute('role', 'alert');
    if (a.mxn) { renglon(cuentas, a.unidad ? `Precio ${a.unidad}` : 'Precio', `${pesos(a.mxn)} MXN`); renglon(cuentas, 'En dólares, aproximado', dolares(a.mxn, C.usd), 'chico'); if (hoy < a.mxn) renglon(cuentas, `${C.descuento.texto} · ${C.descuento.por} % de descuento`, '−' + pesos(a.mxn - hoy), 'menos'); } renglon(cuentas, 'Hoy pagas', hoy ? pesos(hoy) + ' MXN' : '$0', 'total');
    const va = bot('Contratar', null, 'oro pr-va'); if (a.pronto) { va.disabled = true; va.textContent = 'Muy pronto'; estado.textContent = 'Ya está en la carta, pero la cocina todavía no lo sirve.'; }
    t.append(cuentas, estado, va); if (!a.pronto) t.append(el('p', 'pr-nota', (a.cupo ? `Queda a tu nombre ${a.horas} horas. Por ahora las puertas siguen abiertas para que todos conozcan. ` : '') + (hoy ? '' : 'No te pedimos tarjeta.')));
    d.append(foto(a, true), t); caja.append(bot('‹ Ver todo', catalogoDe, 'pr-atras'), d); hoja.scrollTop = 0; va.focus({ preventScroll: true });
    const cid = [...crypto.getRandomValues(new Uint8Array(12))].map(n => n.toString(16).padStart(2, '0')).join('');      // el número de esta compra: si el botón se toca dos veces o se corta la red, sigue siendo una
    va.onclick = async () => {
      if (va.disabled) return; va.disabled = true; va.textContent = 'Contratando…'; estado.textContent = '';
      try { const c = await contrata(a, cid); recibo(a, c); }
      catch (err) { if (!FALLO[err.motivo]) console.error('[contratar]', err); if (err.motivo === 'precio') { C = await catalogo(); return ficha(id, FALLO.precio); } va.disabled = false; va.textContent = 'Contratar'; estado.textContent = FALLO[err.motivo] || 'No se pudo. Intenta otra vez.'; }
    };
    if (a.cupo) cuenta.tomados().then(m => { const o = m.get(id); if (donde !== id || !o || !va.isConnected) return; if (o.mio) { estado.textContent = cierra(`Es tuyo hasta el ${cuando(o.mio)}`); va.textContent = 'Ir ahí'; va.onclick = () => lleva(a); } else if (o.n >= a.cupo) { estado.textContent = cierra(`Está ocupado hasta el ${cuando(o.hasta)}`); va.disabled = true; va.textContent = 'Ocupado'; } });
  }

  // ── El recibo ──
  const IR = { hospedaje: 'Ir ahí', viajes: 'Ir al yate', experiencias: 'Empezar', spa: 'Ir a mi cabina', ropa: 'Ponérmela', avatares: 'Verme así' };
  function recibo(a, c) {
    donde = 'recibo'; caja.textContent = ''; titulo.textContent = 'Listo'; const d = el('div', 'pr-ficha pr-recibo'), t = el('div', 'pr-datos'), l = el('dl', 'pr-cuentas'), f = el('div', 'pr-fila'), comida = a.cat === 'alimentos', vino = comida && entrega(a);
    t.append(el('p', 'pr-bien', a.nombre), el('p', 'pr-texto', comida ? (vino === 'aqui' ? 'Ya te lo están preparando. Te lo llevan hasta donde estás.' : vino ? 'Ya te lo están preparando. En un momento llega a tu mesa.' : 'Te lo guardamos. Acércate a cualquier mesa o barra de la isla y te lo llevan.') : a.cat === 'ropa' ? 'Ya está en tu clóset.' : a.unico ? 'Ya es tuyo. Póntelo cuando quieras.' : c.hasta ? cierra(`Es tuyo hasta el ${cuando(c.hasta)}`) : 'Cuando quieras, te llevamos.'));
    renglon(l, 'Día', fecha(c.cuando)); renglon(l, 'Hora', hora(c.cuando)); renglon(l, 'Precio', c.lista ? pesos(c.lista) + ' MXN' : 'Siempre gratis'); if (c.descuento) renglon(l, `Descuento de ${C.descuento.texto.toLowerCase()}`, '−' + pesos(c.descuento), 'menos'); renglon(l, 'Pagaste', pesos(c.pagado), 'total'); renglon(l, 'Folio', c.folio || 'Se apunta al volver la conexión', 'chico'); t.append(l);
    if (!comida) f.append(bot(IR[a.cat], () => lleva(a), 'oro')); else if (!vino) f.append(bot('Ir al restaurante', () => { mundo.hoja(null); mundo.viaja(LUGARES.find(y => y.id === 'restaurante').punto()); }, 'oro')); f.append(bot('Seguir en la isla', () => mundo.hoja(null), comida && vino ? 'oro' : ''), bot('Ver mi facturación', () => mundo.ajustes.abre('facturacion')), bot('Contratar algo más', catalogoDe)); t.append(f);
    d.append(foto(a, true), t); caja.append(d); hoja.scrollTop = 0; f.firstChild.focus({ preventScroll: true });
  }
  /** Un aviso chico con su foto: se contrató sin abrir la hoja. */
  function avisa(a, c) { const e = el('div', 'pr-aviso'), t = el('span'); t.append(el('b', '', a.nombre), precio(a, C), el('small', '', `${hora(c.cuando)} · en tu facturación`)); e.append(foto(a, true), t); avisos.replaceChildren(e); setTimeout(() => e.classList.add('va'), 4600); setTimeout(() => e.remove(), 5200); }

  addEventListener('keydown', e => { if (e.code !== 'KeyX' || e.ctrlKey || e.metaKey || escribiendo(e)) return; api.alterna(); });
  h.addEventListener('keydown', e => { if (escribiendo(e) && e.key !== 'Escape') e.stopPropagation(); });
  const api = {
    hoja: h, cuenta, avisa, alCambiar: null, get abierta() { return h.isConnected && !h.classList.contains('oculto'); }, get porServir() { return porServir.length; },
    abre(que = '') { mundo.hoja(h); if (/^(hospedaje|viajes|experiencias|alimentos|spa|ropa|avatares)$/.test(que)) { cat = que; grupo = busca = ''; baja = 0; return catalogoDe(); } return que ? ficha(que) : catalogoDe(); },
    alterna() { api.abierta ? mundo.hoja(null) : api.abre(); },
    /** En cuanto llega la lista: f(¿hoy todo es gratis?). */
    alListo(f) { abre1.then(c => { if (c) f(c.descuento.por === 100); }); },
    /** Algo ya contratado que no se pudo entregar (te moviste, no cabía): se guarda y llega a la primera mesa a la que te acerques. */
    guarda(id) { if (id === 'b_copa_agua_servida') return; porServir.push([id, Date.now()]); guarda(); },
    de: id => C?.de.get(id), precio: a => precio(a, C), cuando,
    /** La lista completa (nucleo/precios.js) y la compra de una cosa, para quien tiene su propia hoja (interfaz/vestidor.js). */
    async lista() { return C ||= await catalogo(); }, fallo: m => FALLO[m] || 'No se pudo. Intenta otra vez.',
    async compra(id, cid) { C ||= await catalogo(); const a = C.de.get(id); if (!a || a.pronto) throw Object.assign(new Error('no-existe'), { motivo: 'no-existe' }); const r = await contrata(a, cid); return r; },
    /** El precio, para ponerlo en los letreros del mundo. Se arma una vez por cosa. */
    letrero(id) { if (!C) return ''; let t = letras.get(id); if (t === undefined) { const a = C.de.get(id), hoy = a && hoyCuesta(a, C); letras.set(id, t = !a ? '' : !a.mxn ? ' · gratis' : hoy ? ` · ${pesos(hoy)}` : ` · ${pesos(a.mxn)}, hoy gratis`); } return t; },
    /** Lo que se pide sin abrir nada («Pedir otro igual»): se contrata, se apunta y sale su aviso. El mundo ya lo está sirviendo. */
    async pide(id) { try { C ||= await catalogo(); const a = C.de.get(id); if (!a || a.pronto) return null; await paga(hoyCuesta(a, C)); const c = await cuenta.contrata(id); avisa(a, c); return c; } catch (err) { console.warn('[contratar]', id, err.motivo || err); return null; } },
    /** Cada cuarto de segundo, desde ui.js: lleva a la mesa lo que estaba guardado y manda lo que se apuntó sin conexión. */
    actualiza(dt) {
      if ((tManda -= dt) <= 0) { tManda = 5; if (cuenta.pendientes.length) cuenta.manda(); }
      if (!porServir.length || (tServir -= dt) > 0) return; tServir = 1.5; if (sirve(porServir[0][0])) { porServir.shift(); guarda(); tServir = 12; }
    },
  };
  return api;
}
