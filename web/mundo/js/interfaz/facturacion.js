// RLR · Isla La Encantada — Ricardo López Reyero
// Dos partes de Ajustes: «Facturación» (todo lo que he contratado, con foto, día, hora completa y precio, por categorías) y «Tarjeta» (todavía no se pide ninguna).
//   const f = creaFacturacion(mundo, alCambiar)      f.pinta(seccion)  f.tarjeta(seccion)  f.olvida()  la vuelve a pedir la próxima vez
// Los datos los da mundo.contrata.cuenta (nucleo/precios.js); quien los guarda es src/cuentas.js.
import { catalogo, cuando, fecha, hora, pesos } from '../nucleo/precios.js';
import { foto } from './contrata.js';

const _RLR = 'Ricardo López Reyero', el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt !== undefined) e.textContent = txt; return e; };
const bot = (txt, f, c = '') => { const b = el('button', c, txt); b.type = 'button'; b.onclick = f; return b; };

export function creaFacturacion(mundo, alCambiar) {
  let d = null, C = null, cat = null, pidiendo = false, falla = false;
  async function trae(mas = false) {
    const q = mundo.contrata?.cuenta; if (!q || pidiendo) return; pidiendo = true; falla = false; const de = cat;
    try { C = await catalogo(); const antes = mas ? d.lista.filter(x => x.folio).at(-1)?.cuando : undefined, r = await q.hojas({ cat, antes }); if (de === cat) d = mas ? { ...r, lista: [...d.lista, ...r.lista.filter(x => !d.lista.some(y => y.folio === x.folio))] } : r; } catch { falla = true; } finally { pidiendo = false; } if (de !== cat) return trae(); alCambiar();
  }
  const api = {
    olvida() { d = null; },
    pinta(s) {
      if (!mundo.contrata) return void s.append(el('p', 'aj-nota', 'La facturación no está encendida en esta visita.')); if (!d && !falla) { s.append(el('p', 'aj-nota', 'Abriendo tus cuentas…')); return void trae(); } if (falla && !d) { s.append(el('p', 'aj-nota', 'No se pudieron abrir tus cuentas.'), bot('Intentar otra vez', () => { falla = false; alCambiar(); })); return; }
      const suma = k => d.sumas.filter(x => !cat || x.cat === cat).reduce((t, x) => t + x[k], 0), n = suma('n'), esperan = mundo.contrata.cuenta.pendientes.length;
      s.append(el('p', '', 'Aquí queda todo lo que contratas en la isla.')); const t = el('dl', 'fa-total'), va = (a, b, c = '') => { const r = el('div', c); r.append(el('dt', '', a), el('dd', '', b)); t.append(r); }; va(n === 1 ? '1 cosa contratada' : `${n} cosas contratadas`, pesos(suma('lista')) + ' MXN'); va('Descuento', '−' + pesos(suma('descuento'))); va('Has pagado', pesos(suma('pagado')) + ' MXN', 'total'); s.append(t);
      const f = el('nav', 'pr-cats'); for (const [id, nombre] of [[null, 'Todo'], ...C.categorias]) { const b = bot(nombre, () => { cat = id; d = null; alCambiar(); }); b.setAttribute('aria-pressed', String(cat === id)); f.append(b); } s.append(f); if (!d.enLinea) s.append(el('p', 'aj-nota ojo', 'Sin conexión: por ahora sólo se ve lo que está por apuntarse.')); else if (esperan) s.append(el('p', 'aj-nota', `${esperan} por apuntarse en cuanto vuelva la conexión.`));
      const l = el('ul', 'fa-lista'), ahora = Date.now();
      for (const c of d.lista) {
        const a = C.de.get(c.articulo), r = el('li'), t = el('div', 'fa-dice'), m = el('div', 'fa-precio'); t.append(el('b', '', a?.nombre || c.nombre), el('span', '', `${fecha(c.cuando)}, ${hora(c.cuando)}`), el('small', '', c.folio || 'Por apuntarse')); m.append(el('b', '', c.lista ? pesos(c.lista) : 'Gratis')); if (c.descuento) m.append(el('small', '', `Descuento −${pesos(c.descuento)}`)); m.append(el('small', '', `Pagaste ${pesos(c.pagado)}`)); r.append(foto(a), t, m);
        if (c.hasta > ahora) { const y = el('div', 'fa-tuyo'); y.append(el('span', '', `Es tuyo hasta el ${cuando(c.hasta)}`), bot('Ir ahí', () => mundo.contrata.abre(c.articulo)), bot('Desocupar', e => { e.target.disabled = true; mundo.contrata.cuenta.desocupa(c.folio).catch(() => { e.target.disabled = false; e.target.textContent = 'No se pudo'; }); })); r.append(y); } l.append(r);
      }
      if (d.lista.length) s.append(l); else { s.append(el('p', 'fa-vacia', cat ? 'Todavía no hay nada en esta categoría.' : 'Todavía no has contratado nada.'), bot('Ver lo que hay', () => mundo.contrata.abre(cat || ''), 'oro')); } if (d.mas) s.append(bot('Ver más', () => trae(true)));
      s.append(el('p', 'aj-nota', 'Precios en pesos mexicanos con IVA. Esto es tu historial, no una factura fiscal.'));
    },
    tarjeta(s) {
      s.append(el('p', 'fa-tarjeta', 'No tienes ninguna tarjeta guardada, y hoy no hace falta: todo tiene 100 % de descuento.'), el('p', 'aj-nota', 'Cuando la isla empiece a cobrar, aquí vas a poder ponerla. Te avisaremos antes, y nada de lo que ya contrataste se te va a cobrar.'));
    },
  };
  return api;
}
