// RLR · Isla La Encantada — Ricardo López Reyero
// Contratar y el libro, en el servidor de verdad (wrangler dev): el precio lo pone el servidor, nada se apunta dos veces, las villas no se enciman, cada quien ve sólo lo suyo,
// lo hecho sin conexión llega después, «borrar todo lo mío» se lleva el historial, y el libro de Ricardo siempre cuadra.
//   node herramientas/pruebas/cuentas.mjs            (≈ 30 s)
import fs from 'node:fs';
import path from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { firma, servidor, visitantes } from './_pase.mjs';
const _RLR = 'Ricardo López Reyero', { jwks, pase } = await firma(), { base, TMP, prende, apaga, limpia } = await servidor(jwks), { persona } = visitantes(base);
const P = JSON.parse(fs.readFileSync(new URL('../../web/mundo/datos/precios.json', import.meta.url))), de = new Map(P.articulos.map(a => [a.id, a])), POR = P.descuento.por;
let mal = 0, serie = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); }, ya = ms => new Promise(r => setTimeout(r, ms)), cid = () => 'prueba-cuentas-' + String(++serie).padStart(6, '0');
const compra = (p, id, x = {}) => p.linea.pide('contrata', { cid: cid(), articulo: id, visto: de.get(id).mxn, por: POR, ...x }).then(r => r.compra, e => (e.motivo === 'muy-seguido' ? ya(600).then(() => compra(p, id, x)) : e.motivo));      // muy seguido: se espera tantito, como la página
const mira = async (p, t, m = {}) => { for (;;) try { return await p.linea.pide(t, m); } catch (e) { if (e.motivo !== 'muy-seguido') throw e; await ya(600); } };
const hasta = async (f, ms = 6000) => { for (const t = Date.now(); Date.now() - t < ms; await ya(40)) { const v = f(); if (v) return v; } return f(); };
try {
  await prende(); const pAna = await pase('sub-ana'), ana = await persona('Ana', 0, { conPase: pAna }), beto = await persona('Beto', 3), t0 = Date.now();
  const v = await compra(ana, 'villa_7'); dice(/^ISLA-[2-9A-Z]{4}-[2-9A-Z]{4}$/.test(v.folio) && v.lista === de.get('villa_7').mxn && v.descuento === v.lista && v.pagado === 0 && Math.abs(v.cuando - t0) < 5000 && v.hasta - v.cuando === 24 * 3600e3, `Ana contrata una villa: ${v.folio}, vale $${v.lista}, paga $${v.pagado}`);
  dice(await compra(beto, 'villa_7') === 'ocupado' && await compra(ana, 'villa_7') === 'ya-es-tuyo', 'la misma villa no se le da a dos personas'); dice((await compra(beto, 'villa_8')).folio, 'pero la de junto sí');
  await compra(ana, 'suite'); dice(await compra(ana, 'villa_9') === 'muchos-lugares' && (await compra(ana, 'yate_insignia')).folio, 'nadie acapara: dos hospedajes a la vez, y los yates van aparte');
  const o = (await beto.linea.pide('ocupados', {})).tomados.find(x => x.a === 'villa_7'); dice(o.n === 1 && o.mio === null && !JSON.stringify(o).includes(ana.yo.id), 'Beto ve que está ocupada y hasta cuándo, no por quién');
  dice((await ana.linea.pide('desocupa', { folio: v.folio })).compra.hasta <= Date.now() + 50 && (await compra(beto, 'villa_7')).folio && await beto.linea.pide('desocupa', { folio: v.folio }).catch(e => e.motivo) === 'no-existe', 'Ana la desocupa y Beto la toma; nadie puede desocupar la de otro');

  dice(await compra(ana, 'b_mojito', { visto: 1 }) === 'precio' && await compra(ana, 'b_mojito', { por: 50 }) === 'precio', 'si el precio que vio no es el de hoy, se le avisa y no se apunta'); dice(await compra(ana, 'c_ramen', { visto: 'x' }) === 'precio' && await ana.linea.pide('contrata', { cid: cid(), articulo: 'villa_999', visto: 1, por: POR }).catch(e => e.motivo) === 'no-existe', 'ni lo que no existe');
  const pronto = P.articulos.find(a => a.pronto); dice(await compra(ana, pronto.id) === 'no-existe', `lo que dice «Muy pronto» no se puede contratar (${pronto.nombre})`);
  const c = cid(), a1 = await compra(ana, 'b_mojito', { cid: c }), a2 = await compra(ana, 'b_mojito', { cid: c }); dice(a1.folio === a2.folio, 'si se corta la red y se repite, es la misma compra');
  const ayer = Date.now() - 26 * 3600e3, tarde = await compra(ana, 'c_ramen', { cuando: ayer }), falsa = await compra(ana, 'c_ramen', { cuando: Date.now() - 60 * 24 * 3600e3 }); dice(tarde.cuando === ayer && Date.now() - falsa.cuando < 5000, 'lo que se hizo sin conexión conserva su hora, si es de esta semana');
  await compra(ana, 'exp_fogata').catch(() => {}); const s1 = await compra(ana, P.articulos.find(a => a.cat === 'spa').id); dice(s1.cat === 'spa' && !s1.hasta, 'el spa y las experiencias no se apartan: se apuntan');

  const av = P.articulos.find(a => a.unico).id, w1 = await compra(ana, av), w2 = await compra(ana, av); dice(w1.cat === 'avatares' && !w1.hasta && w1.folio === w2.folio, 'un avatar se compra una vez y es para siempre: la segunda vez sale el mismo recibo');

  const h = await mira(ana, 'cuentas', {}), n = h.lista.length; dice(h.lista.every((x, i) => !i || h.lista[i - 1].cuando >= x.cuando) && h.sumas.reduce((t, x) => t + x.n, 0) === n && h.sumas.reduce((t, x) => t + x.lista, 0) === h.lista.reduce((t, x) => t + x.lista, 0) && h.sumas.every(x => x.pagado === x.lista - x.descuento), `su facturación: ${n} cosas, de la más nueva a la más vieja, y las sumas cuadran`);
  dice((await mira(ana, 'cuentas', { cat: 'alimentos' })).lista.every(x => x.cat === 'alimentos') && !(await mira(beto, 'cuentas', {})).lista.some(x => h.lista.some(y => y.folio === x.folio)), 'se separa por categorías y nadie ve lo de otro');
  for (let i = 0; i < 65; i++) await compra(beto, 'b_mojito'); const b1 = await mira(beto, 'cuentas', {}), b2 = await mira(beto, 'cuentas', { antes: b1.lista.at(-1).cuando }); dice(b1.mas && b1.lista.length === 60 && !b2.mas && b2.lista.length === 67 - 60 && new Set([...b1.lista, ...b2.lista].map(x => x.folio)).size === 67, 'con muchas compras, se abren por partes y no falta ni se repite ninguna');

  // Dos avatares, una cuenta · invitado que luego inicia sesión
  await ana.estrena({ nombre: 'Lola', avatar: 'v77' }); await hasta(() => ana.viva && ana.yo.nombre === 'Lola'); dice((await mira(ana, 'cuentas', {})).lista.length === n, 'con otro avatar, la facturación es la misma: es de la cuenta');
  const dani = await persona('Dani', 300); await compra(dani, 'c_ramen'); const pd = await pase('sub-dani'); dani.cuelga(); await ya(200); const dani2 = await persona('Dani', 300, { l: dani.l, conPase: pd }); dice((await mira(dani2, 'cuentas', {})).lista.length === 1, 'lo que contrató de invitado sigue ahí al iniciar sesión');
  const eva = await persona('Eva', 900); let pegue = 0, tope = ''; for (let i = 0; i < 320 && !tope; i++) { const r = await compra(eva, 'b_mojito'); if (typeof r === 'string') tope = r; else pegue++; } dice(['muchas-compras', 'muy-seguido'].includes(tope), `quien quiera llenar el libro se topa a las ${pegue} (${tope})`);
  const sin = await fetch(base + '/api/proyecciones/cuentas', { method: 'POST', headers: { 'content-type': 'application/json', origin: base }, body: '{}' }); dice([401, 403].includes(sin.status), `el libro no se abre sin permiso (${sin.status})`);

  await ana.olvidame(); await ya(1200); await apaga();
  const bases = []; (function busca(d) { for (const f of fs.readdirSync(d, { withFileTypes: true })) f.isDirectory() ? busca(path.join(d, f.name)) : /\.sqlite$/.test(f.name) && bases.push(path.join(d, f.name)); })(TMP);
  const b = bases.map(f => new DatabaseSync(f)).find(x => { try { return x.prepare('SELECT 1 FROM libro').all(); } catch { return false; } }), todas = b.prepare('SELECT * FROM compras').all(), libro = b.prepare('SELECT * FROM libro').all(), suma = (l, k) => l.reduce((t, x) => t + x[k], 0), ventas = libro.filter(x => x.cat !== 'gente');
  dice(todas.length === 67 + 1 + pegue && !todas.some(x => h.lista.some(y => y.folio === x.folio)), 'Ana borra todo lo suyo y su historial se va'); dice(suma(ventas, 'n') === todas.length + n && suma(ventas, 'lista') === suma(todas, 'lista') + suma(h.lista, 'lista') && ventas.every(x => x.lista - x.descuento === x.pagado), `el libro cuadra: ${suma(ventas, 'n')} ventas, $${suma(ventas, 'lista')} de valor`);
  const g = Object.fromEntries(libro.filter(x => x.cat === 'gente').map(x => [x.articulo, x.n])); dice(g.nuevas === 4 && g.visitas === 4, `y cuenta a la gente: ${g.nuevas} nuevas, ${g.visitas} visitas`); dice(Object.keys(libro[0]).join() === 'dia,articulo,cat,n,lista,descuento,pagado', 'sin un solo nombre');
} catch (err) { mal++; console.error('✗', err); } finally { await apaga().catch(() => {}); limpia(); }
console.log(mal ? `✗ ${mal} mal` : '✓ todo bien'); process.exit(mal ? 1 : 0);
