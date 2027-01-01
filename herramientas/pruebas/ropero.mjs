// RLR · Isla La Encantada — Ricardo López Reyero
// La ropa de cada avatar, primero las reglas solas y luego el servidor de verdad (wrangler dev): todos llegan con un conjunto de cada categoría, nadie se pone lo que no es suyo,
// la ropa interior nunca se ve puesta, lo comprado es de la cuenta y lo puesto es de cada avatar, y los de alrededor ven el cambio.
//   node herramientas/pruebas/ropero.mjs            (≈ 15 s)
import fs from 'node:fs';
import { firma, servidor, visitantes } from './_pase.mjs';
import { CATEGORIAS, creaRopero, escribe, lee } from '../../web/mundo/js/nucleo/ropero.js';
const _RLR = 'Ricardo López Reyero', json = f => JSON.parse(fs.readFileSync(new URL('../../web/mundo/datos/' + f, import.meta.url))), D = json('ropa.json'), P = json('precios.json'), R = creaRopero(D);
let mal = 0, serie = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); }, ya = ms => new Promise(r => setTimeout(r, ms));

// ── Las reglas ──
for (const c of CATEGORIAS) { const n = D.prendas.filter(p => p.c === c).length; dice(n >= 100, `${D.categorias[c]}: ${n} prendas`); }
dice(new Set(D.prendas.map(p => p.id)).size === D.prendas.length && new Set(D.prendas.map(p => [p.s, p.k, p.t, p.e, p.A, p.B, p.C].join())).size === D.prendas.length, 'ninguna es igual a otra');
dice(D.prendas.every(p => P.articulos.some(a => a.id === 'r_' + p.id && a.mxn === p.p && a.cat === 'ropa')), 'todas tienen precio, y es el mismo en la tienda y en el servidor');
dice(D.prendas.every(p => R.seVe(p) === (p.c !== 'interior')), 'sólo la ropa interior no se enseña puesta');
let bien = true;
for (let i = 0; i < 500; i++) for (const s of 'fm') {
  const k = R.inicio('avatar' + i, s);
  for (const c of CATEGORIAS) { const t = k[c].map(id => R.de.get(id)), cubre = new Set(t.flatMap(R.ocupa)); if (!cubre.has('arriba') || !cubre.has('abajo') || t.some(p => p.s !== s || p.c !== c)) bien = false; if (c !== 'interior' && R.bueno(escribe(R.conjunto(k[c])), s) === null) bien = false; }
}
dice(bien, 'los mil avatares de prueba llegan con las cuatro categorías completas, de su talla');
const una = f => D.prendas.find(p => p.s === 'f' && f(p)).id, ves = una(p => R.ocupa(p).length === 2 && p.c === 'casual'), jeans = una(p => p.k === 'jeans'), play = una(p => p.k === 'playera'), bano = una(p => p.c === 'bano'), inter = una(p => p.c === 'interior');
let o = R.conjunto([play, jeans]); dice(o.arriba === play && o.abajo === jeans, 'playera con jeans');
o = R.pon(o, ves); dice(o.arriba === ves && !o.abajo, 'el vestido quita los dos');
o = R.pon(o, jeans); dice(!o.arriba && o.abajo === jeans, 'y los jeans quitan el vestido');
o = R.pon(o, bano); dice(o.pies === 'nada', 'con traje de baño se anda descalzo');
o = R.pon(o, play); dice(o.pies === null, 'y al vestirse vuelven los zapatos');
dice([[`${ves}|${jeans}|`, 'f'], [`${inter}||`, 'f'], [`${play}||`, 'm'], ['x||', 'f'], [`|${play}|`, 'f']].every(([t, s]) => R.bueno(t, s) === null) && R.bueno(`${play}|${jeans}|nada`, 'f') === `${play}|${jeans}|nada` && lee(`${play}||`).abajo === null, 'lo que no puede ser, no pasa');

// ── El servidor ──
const { jwks, pase } = await firma(), { base, prende, apaga, limpia } = await servidor(jwks), { persona } = visitantes(base);
const pide = async (p, t, m) => { for (;;) try { return await p.linea.pide(t, m); } catch (e) { if (e.motivo !== 'muy-seguido') return e.motivo; await ya(600); } };
const hasta = async (f, ms = 6000) => { for (const t = Date.now(); Date.now() - t < ms; await ya(40)) { const v = f(); if (v) return v; } return f(); };
const compra = (p, id) => pide(p, 'contrata', { cid: 'prueba-ropero-' + String(++serie).padStart(6, '0'), articulo: 'r_' + id, visto: R.de.get(id).p, por: P.descuento.por });
try {
  await prende();
  const ana = await persona('Ana', 0, { conPase: await pase('sub-ana') }), beto = await persona('Beto', 3), laVe = t => hasta(() => beto.aqui.get(ana.yo.id)?.ropa === t);
  const mio = R.inicio(ana.yo.id, 'f'), caro = D.prendas.find(p => p.s === 'f' && p.c === 'elegante' && !mio.elegante.includes(p.id) && R.ocupa(p).length === 2), suyo = escribe(R.conjunto(mio.bano)), fiesta = caro.id + '||';
  dice((await pide(ana, 'ponte', { ropa: suyo })).ropa === suyo && await laVe(suyo), 'Ana se pone el traje de baño con el que llegó, y Beto la ve así');
  dice(await pide(ana, 'ponte', { ropa: fiesta }) === 'no-es-tuya', `no se puede poner «${caro.n}» sin comprarlo`);
  dice((await pide(ana, 'ponte', { ropa: fiesta, prueba: true })).ropa === fiesta && await laVe(fiesta), 'pero sí probárselo, y Beto la ve');
  dice((await pide(ana, 'ponte', { prueba: false })).ropa === suyo && await laVe(suyo), 'si lo deja, vuelve a lo suyo');
  const c = await compra(ana, caro.id); dice(c.compra?.cat === 'ropa' && c.compra.lista === caro.p, `lo compra: $${caro.p}`);
  dice(await compra(ana, caro.id) === 'ya-es-tuya', 'la misma prenda no se compra dos veces');
  dice((await pide(ana, 'ponte', { ropa: fiesta })).ropa === fiesta, 'y ya se lo puede poner');
  const i = inter + '||'; dice((await compra(ana, inter)).compra && await pide(ana, 'ponte', { ropa: i }) === 'no-existe' && await pide(ana, 'ponte', { ropa: i, prueba: true }) === 'no-existe', 'la ropa interior se compra y se guarda, pero no se enseña puesta ni probándosela');
  await ana.estrena({ nombre: 'Lola', avatar: 'v77' }); await hasta(() => ana.viva && ana.yo.nombre === 'Lola');
  dice(ana.yo.ropa === '' && ana.ropero.includes(caro.id) && (await pide(ana, 'ponte', { ropa: fiesta })).ropa === fiesta, 'su otro avatar llega con lo suyo, y también puede usar lo comprado');
  dice((await pide(ana, 'cuerpo', { avatar: 'h7' })).ropa === '', 'si cambia a un cuerpo de hombre, el vestido se queda en el clóset'); dice(await pide(ana, 'ponte', { ropa: fiesta }) === 'no-existe', 'y no le queda');
} catch (err) { mal++; console.error('✗', err); } finally { await apaga().catch(() => {}); limpia(); }
console.log(mal ? `✗ ${mal} mal` : '✓ todo bien'); process.exit(mal ? 1 : 0);
