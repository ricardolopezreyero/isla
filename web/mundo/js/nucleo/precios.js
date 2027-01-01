// RLR · Isla La Encantada — Ricardo López Reyero
// La lista de precios y mi cuenta, sin pantalla. Los precios se cambian en data/precios.json (luego: node herramientas/precios.mjs); aquí sólo se leen.
//   const c = await catalogo()          { de: Map id → artículo, categorias, usd, descuento }
//   const cuenta = creaCuenta(() => p)  p es el cerebro de la plaza (social/platica.js), cuando lo haya
//     cuenta.contrata(id) → la compra   cuenta.hojas({ cat, antes }) → el historial   cuenta.tomados() → qué está ocupado   cuenta.desocupa(folio)
// Si no hay conexión, la comida, las bebidas, las experiencias y el spa se apuntan aquí y se mandan solas al volver. Lo que se aparta (villas, cuartos, yates) sí necesita conexión: hay que saber si está libre.
const _RLR = 'Ricardo López Reyero', GUARDA = 'isla-compras', LUEGO = new Set(['red', 'sin-sesion', 'falla', 'muy-seguido']);
let lista = null;
export const catalogo = (otra = false) => { if (otra) lista = null; return lista ||= fetch(new URL(`../../datos/precios.json${otra ? '?' + Date.now() : ''}`, import.meta.url)).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(d => ({ ...d, de: new Map(d.articulos.map(a => [a.id, a])) })).catch(err => { lista = null; throw err; }); };

const MX = new Intl.NumberFormat('es-MX', { maximumFractionDigits: 0 }), US = new Intl.NumberFormat('es-MX', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
export const pesos = n => '$' + MX.format(n), dolares = (n, usd) => 'US$' + US.format(n / usd);
export const hoyCuesta = (a, c) => a.mxn - Math.round(a.mxn * c.descuento.por / 100);
/** 1 de enero de 2027, 10:42:07 a. m. — el día y la hora completa, en la del que lee. */
const LARGA = new Intl.DateTimeFormat('es-MX', { day: 'numeric', month: 'long', year: 'numeric' }), RELOJ = new Intl.DateTimeFormat('es-MX', { hour: 'numeric', minute: '2-digit', second: '2-digit', hour12: true }), CORTA = new Intl.DateTimeFormat('es-MX', { weekday: 'long', day: 'numeric', month: 'long', hour: 'numeric', minute: '2-digit', hour12: true });
export const fecha = t => LARGA.format(t), hora = t => RELOJ.format(t), cuando = t => CORTA.format(t);

const malo = m => Object.assign(new Error(m), { motivo: m }), cidNuevo = () => [...crypto.getRandomValues(new Uint8Array(12))].map(n => n.toString(16).padStart(2, '0')).join('');

export function creaCuenta(plaza, alCambiar = () => {}) {
  const lee = () => { try { const l = JSON.parse(localStorage.getItem(GUARDA) || '[]'); return Array.isArray(l) ? l : []; } catch { return []; } };
  let espera = lee(), mandando = null, ocupa = null, tOcupa = 0; const guarda = () => { try { localStorage.setItem(GUARDA, JSON.stringify(espera.slice(-200))); } catch { /* sin memoria: se queda en esta visita */ } };
  const pide = (t, m) => { const p = plaza(); return p?.viva ? p.linea.pide(t, m) : Promise.reject(malo('red')); };
  const deAqui = (a, c, x) => ({ folio: null, cid: x.cid, articulo: a.id, cat: a.cat, nombre: a.nombre, lista: a.mxn, descuento: a.mxn - hoyCuesta(a, c), pagado: hoyCuesta(a, c), cuando: x.cuando, hasta: null });
  const cuenta = {
    get pendientes() { return espera; },
    /** Contrata una cosa. `cid` es el número de esta compra: si se repite por un corte de red, el servidor contesta la misma y no la apunta dos veces. */
    async contrata(id, cid = cidNuevo()) {
      const c = await catalogo(), a = c.de.get(id); if (!a || a.pronto) throw malo('no-existe'); const x = { cid, articulo: id, visto: a.mxn, por: c.descuento.por, cuando: Date.now() };
      try { const r = await pide('contrata', { cid, articulo: id, visto: a.mxn, por: c.descuento.por }); if (r.compra.hasta) ocupa = null; alCambiar(r.compra); return r.compra; }
      catch (err) { if (err.motivo === 'precio') { await catalogo(true).catch(() => {}); throw err; } if (a.cupo || !LUEGO.has(err.motivo)) throw err; espera.push(x); guarda(); const q = deAqui(a, c, x); alCambiar(q); return q; }
    },
    /** Manda lo que se quedó apuntado. Lo llama la interfaz cada vez que vuelve la conexión. */
    manda() {
      return mandando ||= (async () => { try { while (espera.length && plaza()?.viva) { const x = espera[0]; try { await pide('contrata', x); } catch (err) { if (LUEGO.has(err.motivo)) return; console.warn('[cuenta] no entró', x.articulo, err.motivo); } espera.shift(); guarda(); alCambiar(null); } } finally { mandando = null; } })();
    },
    /** El historial, de lo más nuevo a lo más viejo. Lo que todavía no se manda va hasta arriba, sin folio. */
    async hojas({ cat = null, antes } = {}) {
      const c = await catalogo(), mios = antes ? [] : espera.map(x => c.de.get(x.articulo) && deAqui(c.de.get(x.articulo), c, x)).filter(x => x && (!cat || x.cat === cat)).reverse();
      try { const r = await pide('cuentas', { cat, antes }); ocupa = r; tOcupa = Date.now(); return { ...r, lista: [...mios, ...r.lista], enLinea: true }; } catch (err) { if (antes) throw err; return { lista: mios, mas: false, sumas: [], tomados: [], enLinea: false }; }
    },
    /** id → { n, hasta, mio }. Se vuelve a preguntar cada medio minuto. */
    async tomados() { if (!ocupa || Date.now() - tOcupa > 30000) { try { ocupa = await pide('ocupados', {}); tOcupa = Date.now(); } catch { /* sin conexión: lo último que se supo */ } } return new Map((ocupa?.tomados || []).filter(x => x.hasta > Date.now()).map(x => [x.a, x])); },
    async desocupa(folio) { const r = await pide('desocupa', { folio }); ocupa = null; alCambiar(r.compra); return r.compra; },
  };
  return cuenta;
}
