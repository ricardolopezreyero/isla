// RLR · Isla La Encantada — Ricardo López Reyero
// El clóset de mi avatar, sin pantalla: qué ropa tiene, qué trae puesto, qué se está probando y qué lleva en la bolsa.
//   mundo.closet = creaCloset(mundo)        lo crea interfaz/ui.js      la hoja es interfaz/closet.js · las reglas, nucleo/ropero.js · quien viste el cuerpo, gente/capa_yo.js
//     await c.abre()            baja el catálogo; de ahí en adelante c.R (reglas) y c.D (datos) ya están
//     c.mias()                  Set de ids: con lo que llegó este avatar + todo lo comprado en la cuenta que le queda
//     c.puesto                  «arriba|abajo|pies» (ropero.js)          c.ponte(texto) · c.pon(id) · c.quita(id)      se ve, se guarda y lo ven los demás
//     c.prueba(id) · c.deja(id) · c.probando        en la tienda: se ve puesto, pero no es suyo hasta pagarlo
//     c.bolsa · c.echa(id) · c.saca(id) · c.pendiente()      lo que se quiere llevar; `pendiente` suma lo que trae puesto sin pagar
//     await c.paga(ids, contrata)                  lo compra, lo guarda y se queda con ello puesto si lo traía
// Lo puesto se recuerda en el aparato (`isla-ropa`) para entrar ya vestido y para mandarlo al volver la conexión.
import { creaRopero, CATEGORIAS, escribe, lee, LUGARES, sexoDe } from './ropero.js';
import { tabla } from './carga.js';
import { hoyCuesta } from './precios.js';

const _RLR = 'Ricardo López Reyero', GUARDA = 'isla-ropa', CABEN = 20;
const baja = k => { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch { return null; } };
const guarda = (k, v) => { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); } catch { /* sin memoria: dura esta visita */ } };
/** Con qué se vistió la última vez ese cuerpo en este aparato. */
export const ropaDe = avatar => { const g = baja(GUARDA); return g?.a === avatar && typeof g.r === 'string' ? g.r : ''; };
/** Va a cambiar de cuerpo: con esto puesto. */
export const ropaPara = (avatar, r) => guarda(GUARDA, { a: avatar, r: r || '' });

export function creaCloset(mundo) {
  let espera = null, probando = null, bolsa = [], tPrueba = 0, tInsiste = 0; const oyen = new Set(), plaza = () => mundo.capas.visitantes?.p, avisa = () => { for (const f of oyen) f(); };
  const avatar = () => plaza()?.yo?.avatar || (() => { try { return localStorage.getItem('isla-yo'); } catch { return null; } })() || mundo.capas.yo?.ficha?.id || 'v51', quien = () => plaza()?.yo?.id || baja('isla-avatares')?.yo || null, viste = t => mundo.capas.yo?.ropa?.(t).catch(err => console.error('[clóset]', err));
  const pendientes = () => (mundo.contrata?.cuenta.pendientes || []).map(x => x.articulo).filter(a => a.startsWith('r_')).map(a => a.slice(2));      // comprado sin conexión: ya es suyo, falta mandarlo
  const manda = (t, prueba) => { const p = plaza(); return p?.viva ? p.ponte(t, prueba) : Promise.reject(new Error('red')); };
  const c = {
    R: null, D: null, LUGARES, CATEGORIAS,
    abre: () => espera ||= tabla('./datos/ropa.json').then(D => { c.D = D; c.R = creaRopero(D); return c; }).catch(e => { espera = null; throw e; }),
    alCambiar(f) { oyen.add(f); return () => oyen.delete(f); },
    get avatar() { return avatar(); }, get sexo() { return sexoDe(avatar()); }, get listo() { return !!quien() && !!c.R; },
    get puesto() { return ropaDe(avatar()); }, get probando() { return probando; }, get seVe() { return probando ?? c.puesto; }, get bolsa() { return bolsa; },
    inicio: () => c.R.inicio(quien(), c.sexo),
    mias() { const s = c.sexo, i = c.inicio(), m = new Set(CATEGORIAS.flatMap(k => i[k])); for (const id of [...(plaza()?.ropero || []), ...pendientes()]) if (c.R.de.get(id)?.s === s) m.add(id); return m; },
    /** Lo comprado en la cuenta, aunque sea para el otro cuerpo. */
    comprada: id => !!plaza()?.ropero?.includes(id) || pendientes().includes(id), esMia: id => c.mias().has(id) || c.comprada(id),

    /** Se viste: se ve luego luego, se guarda aquí y en el servidor. Sin conexión queda apuntado y se manda al volver. */
    async ponte(t) {
      t = c.R.bueno(t, c.sexo) ?? ''; const a = avatar(); probando = null; guarda(GUARDA, { a, r: t, falta: 1 }); viste(t); avisa();
      try { await manda(t); const g = baja(GUARDA); if (g?.a === a && g.r === t) guarda(GUARDA, { a, r: t }); } catch (err) { if (err.motivo === 'no-existe' || (err.motivo === 'no-es-tuya' && !c.R.ids(t).some(id => pendientes().includes(id)))) { const r = plaza().yo.ropa || ''; guarda(GUARDA, { a, r }); viste(r); avisa(); throw err; } }
    },
    pon: id => { mundo.gano?.('ropa'); return c.ponte(escribe(c.R.pon(lee(c.puesto), id))); },
    quita(id) { const o = lee(c.puesto); for (const l of LUGARES) if (o[l] === id) o[l] = null; if (!c.R.ids(escribe(o)).some(x => c.R.de.get(x).c === 'bano') && o.pies === 'nada') o.pies = null; return c.ponte(escribe(o)); },
    trae: id => c.R.ids(c.seVe).includes(id),

    // ── En la tienda ──
    /** ¿Se la puede probar? La interior no se enseña puesta, y sólo lo de su cuerpo le queda. */
    sePrueba: id => { const p = c.R.de.get(id); return !!p && c.R.seVe(p) && p.s === c.sexo; },
    prueba(id) { if (!c.sePrueba(id)) return; const t = escribe(c.R.pon(lee(c.seVe), id)); c._pruebate(t); },
    /** Se quita una que se estaba probando: en su lugar vuelve lo que traía. */
    deja(id) {
      if (probando === null) return; const o = lee(probando), m = lee(c.puesto), p = c.R.de.get(id); if (!c.R.ids(probando).includes(id)) return; for (const l of LUGARES) if (o[l] === id) o[l] = null; let n = escribe(o);
      for (const l of c.R.ocupa(p)) { const q = m[l]; if (q && q !== 'nada' && !LUGARES.some(k => { const y = lee(n)[k]; return y && y !== 'nada' && c.R.ocupa(c.R.de.get(y)).some(x => c.R.ocupa(c.R.de.get(q)).includes(x)); })) n = escribe(c.R.pon(lee(n), q)); } const f = lee(n); f.pies = f.pies === 'nada' || !f.pies ? m.pies : f.pies; n = escribe(f); c._pruebate(c.R.ids(n).every(x => c.esMia(x)) ? null : n);
    },
    _pruebate(t) { if (t === c.puesto) t = null; probando = t; viste(t ?? c.puesto); clearTimeout(tPrueba); tPrueba = setTimeout(() => (probando === null ? manda(undefined, false) : manda(probando, true)).catch(() => {}), 450); avisa(); },      // los demás ven la última, no cada una que pasa
    echa(id) { if (!bolsa.includes(id) && !c.esMia(id) && bolsa.length < CABEN) { bolsa = [...bolsa, id]; avisa(); } return bolsa.includes(id); },
    saca(id) { bolsa = bolsa.filter(x => x !== id); avisa(); },
    /** Lo que falta pagar o dejar antes de salir. */
    pendiente() { return c.R ? [...new Set([...bolsa, ...(probando === null ? [] : c.R.ids(probando))])].filter(id => !c.esMia(id)) : []; },
    /** Deja todo y vuelve a lo suyo. */
    dejaTodo() { bolsa = []; if (probando !== null) c._pruebate(null); else avisa(); },
    /** Compra esas prendas, una por una. `contrata(id)` es la de interfaz/contrata.js. Devuelve { bien: [compras], mal: [[id, motivo]] }; lo demás se deja. */
    async paga(ids, contrata) {
      const bien = [], mal = []; for (const id of ids) try { bien.push(await contrata('r_' + id)); const p = plaza(); if (p && !p.ropero.includes(id)) p.ropero.push(id); } catch (err) { if (err.motivo === 'ya-es-tuya') { const p = plaza(); if (p && !p.ropero.includes(id)) p.ropero.push(id); } else mal.push([id, err.motivo]); }
      const suyas = ids.filter(id => c.esMia(id)), traia = probando; bolsa = bolsa.filter(id => mal.some(m => m[0] === id));
      if (traia !== null) { const o = c.R.ids(traia).filter(id => c.esMia(id)).reduce((n, id) => c.R.pon(n, id), lee(c.puesto)); if (!mal.length) await c.ponte(escribe(o)).catch(() => {}); } avisa(); return { bien, mal, suyas };
    },

    /** Entró a la plaza (o cambió de avatar): manda el servidor, salvo que aquí haya algo sin mandar. */
    async entra() {
      const p = plaza(), yo = p?.yo; if (!yo) return; const g = baja(GUARDA); await c.abre().catch(() => {}); if (!c.R || p.yo !== yo) return;
      if (probando !== null) { manda(probando, true).catch(() => {}); return avisa(); }
      if (g?.traida && g.a === yo.avatar && c.R.bueno(g.r, c.sexo)) {                                   // viene de TikTok a su navegador con esto puesto: lo que hoy es gratis se le pone aquí también; lo demás se queda allá
        const L = await mundo.contrata.lista().catch(() => null), gratis = L ? c.R.ids(g.r).filter(id => { const a = L.de.get('r_' + id); return !c.esMia(id) && a && hoyCuesta(a, L) === 0; }) : []; if (gratis.length) await c.paga(gratis, id => mundo.contrata.compra(id)); if (p.yo !== yo) return;
        return c.ponte(escribe(c.R.ids(g.r).filter(id => c.esMia(id)).reduce((n, id) => c.R.pon(n, id), lee('')))).catch(() => {});
      }
      if (g?.falta && g.a === yo.avatar && g.r !== (yo.ropa || '')) return c.ponte(g.r).catch(() => {}); const antes = ropaDe(yo.avatar); guarda(GUARDA, { a: yo.avatar, r: yo.ropa || '' }); if (antes !== (yo.ropa || '')) viste(yo.ropa || ''); avisa();
    },
    /** Cada cuarto de segundo, desde ui.js: lo que se puso sin conexión (o antes de que entrara su compra) se vuelve a mandar. */
    insiste(dt) { if ((tInsiste -= dt) > 0) return; tInsiste = 6; const g = baja(GUARDA); if (g?.falta && c.R && probando === null && plaza()?.viva && g.a === avatar() && !pendientes().length) c.ponte(g.r).catch(() => {}); },
    /** Cambió de cuerpo: se olvida lo que se estaba probando. */
    otro() { probando = null; bolsa = []; avisa(); },
  };
  return c;
}
