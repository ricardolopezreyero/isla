// RLR · Isla La Encantada — Ricardo López Reyero
// El vestidor: la hoja de un lado (abajo en el celular) donde uno escoge ropa mientras se ve de cuerpo entero. Son cuatro pantallas de la misma hoja:
//   mundo.vestidor = montaVestidor(mundo)        lo monta interfaz/ui.js      botón «Clóset», tecla L
//     closet(cat)        mi clóset: Casual, Traje de baño, Elegante y Ropa interior. Un toque y te lo pones
//     prenda(id, lugar)  en la tienda: te la pruebas; «Me la llevo», «Verme en el espejo», «Dejarla» y lo demás de ese piso
//     bolsa()            lo que llevas y cuánto es (la caja de la tienda)
//     salida(sigue)      antes de salir: lo que no has pagado. Lo pagas y se va a tu clóset, o lo dejas. Al terminar llama a sigue()
// Qué es de quién y qué trae puesto: nucleo/closet.js. Precios y pago: interfaz/contrata.js. La cámara de cuerpo entero: gente/capa_yo.js (vitrina). La tienda: objetos/capa_tienda.js.
import { creaCloset } from '../nucleo/closet.js';
import { LUGARES } from '../nucleo/lugares.js';
import { hoyCuesta, pesos } from '../nucleo/precios.js';
import { escribiendo } from '../social/caja.js';
import { foto, precio } from './contrata.js';

const _RLR = 'Ricardo López Reyero', CATS = [['casual', 'Casual'], ['bano', 'Traje de baño'], ['elegante', 'Elegante'], ['interior', 'Ropa interior']], PISO = { interior: 'Ropa interior', casual: 'Ropa casual', bano: 'Trajes de baño', elegante: 'Ropa de fiesta' };
const el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt !== undefined) e.textContent = txt; return e; };
const bot = (txt, f, c = '') => { const b = el('button', c, txt); b.type = 'button'; b.onclick = f; return b; };
const cuantas = n => n === 1 ? '1 prenda' : `${n} prendas`;

export function montaVestidor(mundo) {
  const c = mundo.closet = creaCloset(mundo), h = el('section', 'mapa vestidor oculto'), hoja = el('div', 'hoja'), x = el('button', 'cierra', '×'), titulo = el('h2', '', 'Mi clóset'), caja = el('div', 'pr ve'); x.type = 'button'; x.setAttribute('aria-label', 'Cerrar'); h.setAttribute('aria-label', 'Vestidor'); hoja.append(x, titulo, caja); h.append(hoja);
  let pantalla = null, cat = 'casual', grupo = '', sigue = null, espejo = false, dice = '', pagando = false, L = null;      // L: la lista de precios
  const art = id => L?.de.get('r_' + id), yo = () => mundo.capas.yo, abierta = () => h.isConnected && !h.classList.contains('oculto');
  const sePuedeVer = () => !!yo()?.cuerpo && !mundo.jugador.nadando;

  // ── La hoja ──
  /** El pedazo de pantalla que la hoja deja libre: ahí se para uno. */
  const hueco = () => { const r = hoja.getBoundingClientRect(), W = innerWidth, H = innerHeight; return r.width > W * 0.8 ? { x: 0, y: 66 / H, an: 1, al: Math.max(0.2, (r.top - 72) / H), espejo } : { x: 0, y: 0.09, an: r.left / W, al: 0.86, espejo }; };
  const acomoda = () => { if (abierta()) yo()?.vitrina?.(sePuedeVer() ? hueco() : null); };
  function abre(p) { pantalla = p; dice = ''; mundo.hoja(h); pinta(true); acomoda(); return prepara().then(() => { if (abierta()) { pinta(); acomoda(); } }); }
  const prepara = async () => { try { await Promise.all([c.abre(), mundo.contrata.lista().then(l => L = l)]); } catch (err) { console.warn('[vestidor]', err); dice = 'Tu clóset no se pudo abrir. Revisa tu conexión y vuelve a intentar.'; } };
  function cerrada() { yo()?.vitrina?.(null); espejo = false; sigue = null; pantalla = null; }
  let antes = false; new MutationObserver(() => { const a = abierta(); if (antes && !a) cerrada(); antes = a; }).observe(h, { attributes: true, attributeFilter: ['class'] }); addEventListener('resize', acomoda);
  // El lado libre de la pantalla no cierra la hoja: con él se da uno la vuelta
  let jala = null; h.addEventListener('click', e => { if (e.target === h) e.stopImmediatePropagation(); }, true);
  h.addEventListener('pointerdown', e => { if (e.target === h) { jala = e.clientX; h.setPointerCapture(e.pointerId); } }); h.addEventListener('pointermove', e => { if (jala === null) return; yo()?.giraVitrina?.((e.clientX - jala) * 0.011); jala = e.clientX; }); for (const q of ['pointerup', 'pointercancel']) h.addEventListener(q, () => { jala = null; });

  // ── Pedazos ──
  /** Una prenda como tarjeta. `marca`: lo que dice su sello. */
  function tarjeta(id, f, marca = '', prendida = false, conPrecio = false) {
    const p = c.R.de.get(id), a = art(id), b = bot('', f, 'pr-cosa'), t = el('span', 'pr-dice'); b.dataset.id = id; b.setAttribute('aria-pressed', String(prendida)); t.append(el('b', 'pr-nombre', p.n)); if (conPrecio && a) t.append(precio(a, L)); b.append(foto(a), t); if (marca) b.append(el('i', 'pr-sello' + (prendida ? ' si' : ''), marca)); return b;
  }
  const nota = (d, t) => d.append(el('p', 'pr-nota', t)), total = ids => ids.reduce((s, id) => { const a = art(id); if (a) { s[0] += a.mxn; s[1] += hoyCuesta(a, L); } return s; }, [0, 0]);
  const renglon = (l, txt, v, k = '') => { const r = el('div', k); r.append(el('dt', '', txt), el('dd', '', v)); l.append(r); };
  function suma(ids) { const [lista, hoy] = total(ids), l = el('dl', 'pr-cuentas'); renglon(l, cuantas(ids.length), `${pesos(lista)} MXN`); if (hoy < lista) renglon(l, `${L.descuento.texto} · ${L.descuento.por} % de descuento`, '−' + pesos(lista - hoy), 'menos'); renglon(l, 'Hoy pagas', hoy ? pesos(hoy) + ' MXN' : '$0', 'total'); return l; }
  const vuelta = () => el('p', 'pr-nota ve-gira', matchMedia('(pointer: coarse)').matches ? 'Desliza a un lado de ti para darte la vuelta.' : 'Arrastra a un lado de ti para darte la vuelta.');

  // ── Mi clóset ──
  function closet() {
    titulo.textContent = 'Mi clóset'; if (!c.listo) return nota(caja, c.R ? 'Tu clóset aparece en cuanto haya conexión.' : 'Abriendo tu clóset…'); const mias = c.mias(), nav = el('nav', 'pr-cats'), r = el('div', 'pr-rejilla');
    for (const [k, n] of CATS) { const b = bot(n, () => { cat = k; pinta(true); }); b.dataset.cat = k; b.setAttribute('aria-pressed', String(cat === k)); nav.append(b); } caja.append(nav); const de = [...mias].map(id => c.R.de.get(id)).filter(p => p.c === cat);
    if (cat === 'interior') nota(caja, 'Aquí se guarda doblada. La ropa interior es tuya, pero no se enseña puesta.');
    else { const f = el('div', 'pr-fila'), b = bot('La ropa con la que llegué', () => ponte(() => c.ponte('')), c.puesto ? '' : 'oro'); b.setAttribute('aria-pressed', String(!c.puesto)); f.append(b); if (de.length > 1) f.append(bot('Ponerme un conjunto', () => ponte(() => c.ponte(otro(de))))); caja.append(f); }
    const orden = { arriba: 0, abajo: 1, pies: 2 }; de.sort((a, b) => c.R.ocupa(b).length - c.R.ocupa(a).length || orden[c.R.ocupa(a)[0]] - orden[c.R.ocupa(b)[0]]); const llego = c.inicio()[cat];
    for (const p of de) { const trae = c.trae(p.id), b = tarjeta(p.id, cat === 'interior' ? () => {} : () => ponte(() => trae ? c.quita(p.id) : c.pon(p.id)), trae ? 'Puesta' : '', trae); if (cat === 'interior') b.disabled = true; b.querySelector('.pr-dice').append(el('small', '', cat === 'interior' ? 'Doblada en tu cajón' : trae ? 'Toca para quitártela' : llego.includes(p.id) ? 'Llegó contigo' : 'Comprada')); r.append(b); }
    caja.append(r); if (cat !== 'interior') caja.append(vuelta()); const f = el('div', 'pr-fila'); f.append(bot('Ir a la tienda Casa Marea', () => { mundo.hoja(null); mundo.viaja(LUGARES.find(l => l.id === 'tienda').punto()); }, 'oro')); caja.append(f); nota(caja, `Hay ${c.R.de.size} prendas en seis pisos: abajo, los zapatos y el Salón de los Espejos; hasta arriba, el Salón de Noche. Lo que compres aparece aquí y lo pueden usar todos tus avatares de ${c.sexo === 'f' ? 'mujer' : 'hombre'}.`);
  }
  let vez = 0; /** Un conjunto completo de esa categoría: cada toque, otro. */
  function otro(de) { const n = vez++, uno = l => { const g = de.filter(p => c.R.ocupa(p).join() === l); return g.length ? g[n % g.length].id : null; }, todo = uno('arriba,abajo'), partes = [uno('arriba'), uno('abajo')]; return LUG(c.R.conjunto([...(todo && (n % 2 === 0 || !partes[0]) ? [todo] : partes), uno('pies')].filter(Boolean))); }
  const LUG = o => ['arriba', 'abajo', 'pies'].map(l => o[l] || '').join('|');
  const ponte = f => f().catch(err => { dice = err.motivo === 'no-es-tuya' ? 'Esa prenda no está en tu clóset.' : 'No se pudo cambiar. Intenta otra vez.'; pinta(); });

  // ── En la tienda: una prenda ──
  let cual = null; const pie = p => p.c !== 'interior' && c.R.ocupa(p).join() === 'pies';
  function prenda() {
    if (!c.R || !L) { titulo.textContent = 'Casa Marea'; return nota(caja, 'Descolgándola…'); } const p = c.R.de.get(cual), a = art(cual), seVe = c.R.seVe(p), mia = c.esMia(cual), lleva = c.bolsa.includes(cual), suya = p.s === c.sexo, d = el('div', 've-una'), t = el('div'); titulo.textContent = p.n; d.append(foto(a, true), t);
    const pr = precio(a, L); t.append(pr, el('p', 'pr-texto', a.texto)); if (!seVe) nota(t, 'La ropa interior no se prueba: se lleva doblada.'); else if (!suya) nota(t, `Es corte de ${p.s === 'f' ? 'mujer' : 'hombre'}: a este avatar no le queda. Si la compras, la pueden usar tus avatares de ${p.s === 'f' ? 'mujer' : 'hombre'}.`); caja.append(d);
    const f = el('div', 'pr-fila'), otra = c.trae(cual); if (mia) { nota(caja, 'Ya es tuya: está en tu clóset.'); if (seVe && suya && !otra) f.append(bot('Ponérmela', () => ponte(() => c.pon(cual)), 'oro')); }
    else f.append(lleva ? bot('✓ En tu bolsa', () => c.saca(cual), 've-si') : bot('Me la llevo', () => { if (!c.echa(cual)) { dice = 'Tu bolsa está llena. Pasa a la caja y sigue comprando.'; pinta(); } }, 'oro')); if (seVe && suya && mundo.capas.tienda?.espejo && !espejo) f.append(bot('Verme en el espejo', miraEspejo)); if (otra && !mia) f.append(bot('Quitármela', () => { c.deja(cual); c.saca(cual); })); else if (seVe && suya && !mia && !otra) f.append(bot('Probármela', () => c.prueba(cual)));
    const T = mundo.capas.tienda, sitio = T?.dentro && T.exhibe.get(cual); if (T?.dentro && (!sitio || T.pisoDe(p) !== T.piso || sitio.pos.distanceTo(mundo.jugador.pos) > 4)) f.append(bot('Llévame a donde está', () => { mundo.hoja(null); T.llevame(cual); })); if (T?.dentro && otra && T.hayPasarela) f.append(bot('Desfilar en la pasarela', () => T.desfila()));
    caja.append(f); if (seVe && suya) caja.append(vuelta()); const n = c.pendiente(); if (n.length) { const b = el('div', 've-bolsa'); b.append(el('span', '', `Llevas ${cuantas(n.length)} sin pagar`), bot('Ver y pagar', () => ir(bolsa))); caja.append(b); }
    // Lo demás de este piso
    const todo = L.articulos.filter(y => y.cat === 'ropa').map(y => c.R.de.get(y.id.slice(2))).filter(y => y && y.s === p.s && (pie(p) ? pie(y) : y.c === p.c)), grupos = [...new Set(todo.map(y => tipo(y)))].sort((a, b) => /^Noche/.test(b) - /^Noche/.test(a)); if (!grupos.includes(grupo)) grupo = tipo(p); const g = el('nav', 'pr-grupos'), r = el('div', 'pr-rejilla');
    for (const y of grupos) { const b = bot(y, () => { grupo = y; pinta(); }); b.setAttribute('aria-pressed', String(y === grupo)); g.append(b); } for (const y of todo) if (tipo(y) === grupo) { const s = c.esMia(y.id) ? 'Tuya' : c.bolsa.includes(y.id) ? 'En tu bolsa' : c.trae(y.id) ? 'Puesta' : ''; r.append(tarjeta(y.id, () => toma(y.id), s, !!s, true)); } caja.append(el('h3', '', `${pie(p) ? 'Zapatos' : PISO[p.c]} · ${p.s === 'f' ? 'mujer' : 'hombre'}`), g, r);
  }
  /** De qué se trata, para los botones de arriba de la lista. */
  const TIPOS = [[/^noche_(petalo|escarlata|champan|vespero|caribe|encajes|cachemir|trampantojo|destellos|rosa_carmesi|media_capa|flecos|crepusculo|plata|flor_durazno|macrame|drapeado_carmin|rosa_de_seda|medianoche_oro|nocturno)$/, 'Noche · gran gala'], [/^noche_(sirena|espalda|panel|cuentas)/, 'Noche · sirena y brillo'], [/^noche_plumas/, 'Noche · plumas'], [/^noche_(princesa|cascada|volantes|imperio)/, 'Noche · falda amplia'], [/^noche_(corse|gran_mono|peplum|cuadrado)/, 'Noche · corsé y moño'], [/^noche_(capa|griego|jacquard)/, 'Noche · capa y manga'], [/^noche_/, 'Noche · escotes'], [/^(calzon|trusa|boxer)/, 'Calzones y bóxers'], [/^(bralette|camiseta)/, 'Tops y camisetas'], [/^(pijama|camison|bata)/, 'Para dormir'], [/^calcetines/, 'Calcetines'], [/^(sandalia|balerina|alpargata|mocasin|zapato)/, 'Zapatos'], [/^(jeans|pantalon|chino)/, 'Pantalones'], [/^(short|bermuda)/, 'Shorts'], [/^falda/, 'Faldas'], [/^lycra/, 'Playeras de nadar'], [/^(playera|polo|camisa|blusa|sueter|guayabera)/, 'Camisas y playeras'], [/^bikini_(olan|retro|crochet)/, 'Gala de playa · dos piezas'], [/^(bikini|tankini)/, 'De dos piezas'], [/^traje_(entero|cruzado)/, 'De una pieza'], [/^(bano_(un_hombro|halter|cinturon|fruncido|olan|surf)|vestido_bano)/, 'Gala de playa · una pieza'], [/^bano_/, 'Gala de playa · shorts'], [/^(caftan|salida_crochet|conjunto_pareo|tunica)/, 'Caftanes, pareos y túnicas'], [/^(vestido)/, 'Vestidos'], [/^(traje|smoking|saco|sastre|chaleco|conjunto|palazzo)/, 'Trajes y conjuntos']];
  const tipo = p => TIPOS.find(t => t[0].test(p.k))?.[1] || 'Otros';
  function toma(id) { cual = id; grupo = ''; dice = ''; if (c.R && c.sePrueba(id) && !c.esMia(id)) c.prueba(id); else if (c.R && c.sePrueba(id) && c.esMia(id)) ponte(() => c.pon(id)); pinta(true); }
  const miraEspejo = () => { const t = mundo.capas.tienda; if (!t?.espejo()) return; espejo = true; acomoda(); };
  const ir = p => { pantalla = p; dice = ''; pinta(true); };

  // ── La bolsa, la caja y la salida ──
  const fuera = new Set();                                                                 // lo que decidió no llevarse
  function lista(ids) { const l = el('div', 've-lista'); for (const id of ids) { const p = c.R.de.get(id), a = art(id), d = el('div', fuera.has(id) ? 'no' : ''), t = el('span'), b = bot(fuera.has(id) ? 'Llevármela' : 'Dejarla', () => { fuera.has(id) ? fuera.delete(id) : fuera.add(id); pinta(); }); t.append(el('b', '', p.n), precio(a, L)); if (c.trae(id)) t.append(el('small', '', 'La traes puesta')); d.append(foto(a), t, b); l.append(d); } return l; }
  function bolsa() {
    titulo.textContent = sigue ? 'Antes de salir' : 'Tu bolsa'; if (!c.R || !L) return nota(caja, 'Un momento…'); const ids = c.pendiente(), va = ids.filter(id => !fuera.has(id));
    if (!ids.length) { nota(caja, 'Tu bolsa está vacía. Toma lo que te guste y te lo pruebas.'); return caja.append(bot('Seguir viendo', () => mundo.hoja(null), 'oro')); }
    if (sigue) caja.append(el('p', 'pr-texto', `Traes ${cuantas(ids.length)} de la tienda. ¿Te la${ids.length === 1 ? '' : 's'} llevas a tu clóset o la${ids.length === 1 ? '' : 's'} dejas?`)); caja.append(lista(ids)); if (va.length) caja.append(suma(va));
    const f = el('div', 'pr-fila'), b = bot(pagando ? 'Pagando…' : !va.length ? (sigue ? 'Dejar todo y salir' : 'Dejar todo') : sigue ? 'Pagar y salir' : 'Pagar', va.length ? () => paga(va) : dejar, 'oro pr-va'); b.disabled = pagando; f.append(b); if (va.length && !pagando) f.append(bot(sigue ? 'Dejar todo y salir' : 'Dejar todo', dejar)); if (!pagando) f.append(bot('Seguir viendo', () => mundo.hoja(null))); caja.append(f);
    if (va.length && !total(va)[1]) nota(caja, 'Hoy no pagas nada y no te pedimos tarjeta.');
  }
  function dejar() { const s = sigue; c.dejaTodo(); fuera.clear(); mundo.hoja(null); s?.(); }
  async function paga(ids) {
    if (pagando) return; pagando = true; pinta(); const s = sigue, r = await c.paga(ids, id => mundo.contrata.compra(id)).finally(() => { pagando = false; }); if (r.mal.length) { dice = mundo.contrata.fallo(r.mal[0][1]); if (r.bien.length) dice = `${cuantas(r.bien.length)} ya ${r.bien.length === 1 ? 'está' : 'están'} en tu clóset. ${dice}`; if (abierta()) pinta(true); return; }
    c.dejaTodo(); fuera.clear(); listas = { ids: r.suyas, folios: r.bien, s }; mundo.capas.sonido?.toca?.('campana', null, { vol: 0.4 }); if (abierta()) { sigue = s; ir(gracias); } else s?.();
  }
  let listas = null;
  function gracias() {
    titulo.textContent = 'Ya es tuyo'; const { ids, folios, s } = listas, pagado = folios.reduce((t, f) => t + (f?.pagado || 0), 0); caja.append(el('p', 'pr-texto', `${cuantas(ids.length)} en tu clóset. ${pagado ? `Pagaste ${pesos(pagado)}.` : 'Hoy no pagaste nada.'} El recibo está en tu facturación.`)); const r = el('div', 'pr-rejilla'); for (const id of ids) { const p = c.R.de.get(id), puede = c.sePrueba(id), t = c.trae(id); r.append(tarjeta(id, puede ? () => ponte(() => t ? c.quita(id) : c.pon(id)) : () => {}, t ? 'Puesta' : '', t)); if (puede && !t) r.lastChild.querySelector('.pr-dice').append(el('small', '', 'Toca para ponértela')); else if (!c.R.seVe(p)) r.lastChild.querySelector('.pr-dice').append(el('small', '', 'Doblada en tu cajón')); } caja.append(r);
    const f = el('div', 'pr-fila'); f.append(bot(s ? 'Salir de la tienda' : 'Seguir viendo', () => { mundo.hoja(null); s?.(); }, 'oro'), bot('Ver mi clóset', () => ir(closet)), bot('Ver mi facturación', () => mundo.ajustes.abre('facturacion'))); caja.append(f);
  }

  // ── Pintar ──
  function pinta(arriba = false) { if (!pantalla || !abierta()) return; const y = hoja.scrollTop, foco = document.activeElement?.dataset?.id; caja.textContent = ''; if (dice) { const p = el('p', 'pr-estado', dice); p.setAttribute('role', 'alert'); caja.append(p); } pantalla(); hoja.scrollTop = arriba ? 0 : y; if (foco && !arriba) caja.querySelector(`[data-id="${CSS.escape(foco)}"]`)?.focus({ preventScroll: true }); }
  c.alCambiar(() => pinta()); addEventListener('keydown', e => { if (e.code === 'KeyL' && !e.ctrlKey && !e.metaKey && !e.repeat && !escribiendo(e)) api.alterna(); });
  const api = {
    hoja: h, get abierta() { return abierta(); }, get pantalla() { return pantalla?.name || null; },
    closet(k) { if (k) cat = k; return abre(closet); },
    /** Recién comprada desde la lista de precios: se la pone y abre el clóset donde quedó. */
    async ponme(id) { await c.abre(); cat = c.R.de.get(id).c; if (c.sePrueba(id)) ponte(() => c.pon(id)); return abre(closet); },
    async prenda(id) { cual = id; grupo = ''; await abre(prenda); if (abierta() && cual === id && c.R) toma(id); },
    bolsa() { sigue = null; fuera.clear(); return abre(bolsa); },
    salida(f) { sigue = f; fuera.clear(); return abre(bolsa); },
    /** Frente al espejo del probador: se ve ahí, y la hoja dice lo que trae. */
    async probador() { await abre(c.pendiente().length ? bolsa : closet); espejo = true; acomoda(); },
    alterna() { abierta() ? mundo.hoja(null) : c.pendiente().length ? api.bolsa() : api.closet(); },
  };
  return api;
}
