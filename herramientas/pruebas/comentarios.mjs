// RLR · Isla La Encantada — Ricardo López Reyero
// Ajustes → Sugerencias y comentarios, de punta a punta: la hoja en computadora y en celular (emulado), lo que se guarda, los correos a soporte@ y el resumen del mes. No sale ningún correo de verdad.
//   node herramientas/pruebas/comentarios.mjs [carpeta de fotos]          (≈ 30 s; necesita npx wrangler)
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
import { DatabaseSync } from 'node:sqlite';
import { comentarios, reparte, cadaHora, resumen } from '../../src/comentarios.js';
import { PREGUNTAS, GRACIAS, LARGO } from '../../web/mundo/js/nucleo/preguntas.js';
import { escena } from './_visita.mjs';
const _RLR = 'Ricardo López Reyero', dir = process.argv[2] || '', RAIZ = new URL('../../', import.meta.url).pathname, { S, dice, persona, foto, acaba } = await escena(dir);

/** La base D1 de mentiras, sobre SQLite en memoria, con las migraciones de verdad. */
function base() {
  const db = new DatabaseSync(':memory:'); for (const f of ['0002_charla.sql', '0004_comentarios.sql']) db.exec(fs.readFileSync(RAIZ + 'migraciones/' + f, 'utf8'));
  const st = (sql, v = []) => { const orden = [], q = sql.replace(/\?(\d+)/g, (_, n) => { orden.push(n - 1); return '?'; }), a = orden.length ? orden.map(i => v[i]) : v, p = () => db.prepare(q); return { bind: (...x) => st(sql, x), first: async () => p().get(...a) ?? null, all: async () => ({ results: p().all(...a) }), run: async () => p().run(...a) }; };
  return { db, DB: { prepare: s => st(s), batch: l => Promise.all(l.map(x => x.all())) } };
}
/** El buzón de la casa, con sus mismas reglas (correo-capitaltorreon, src/correo.js → forma). */
function buzon() {
  const b = { llegan: [], vive: true, async fetch(url, o) { const m = JSON.parse(o.body); if (!b.vive) return new Response('{"error":"x"}', { status: 500 }); if (!/^[^\s@<>"(),;:]+@[^\s@<>"(),;:]+\.[a-z]{2,}$/i.test(m.correo) || m.mensaje.length < 3 || m.mensaje.length > 10000 || /[\r\n]/.test(m.asunto) || m.asunto.length > 200) return new Response('{"error":"x"}', { status: 400 }); b.llegan.push({ url, ...m }); return new Response('{"ok":true}'); } }; return b;
}
async function servidor() {
  const { db, DB } = base(), CORREO = buzon(), env = { DB, CORREO }, ctx = { l: [], waitUntil(p) { this.l.push(p); } }; let n = 0;
  const pide = async (c, { bueno = true, ip = '9.9.9.' + n } = {}) => { const r = await comentarios(new Request('https://x/api/comentarios', { method: 'POST', headers: { 'cf-connecting-ip': ip }, body: typeof c === 'string' ? c : JSON.stringify({ cid: 'prueba-prueba-' + n++, ...c }) }), env, ctx, bueno); await Promise.all(ctx.l); return [r.status, await r.json()]; }, filas = () => db.prepare('SELECT * FROM comentarios').all();
  dice((await pide({ gusta: 'La alberca\r\nde noche', piropo: ' Está hermosa ' }))[1].ok && CORREO.llegan.length === 1, 'un comentario se guarda y sale al correo en ese momento'); const m = CORREO.llegan[0];
  dice(/^\[Isla\] Comentario \w{8}$/.test(m.asunto) && /^soporte\+isla-\w{8}@capitaltorreon\.com$/.test(m.correo) && m.mensaje.startsWith('¿Qué es lo que más te gusta?\nLa alberca\nde noche\n\nSi te gustó') && !/menos te gusta/.test(m.mensaje), `llega con la etiqueta [Isla] y sólo lo que contestó (${m.asunto})`);
  await pide({ piropo: 'Qué belleza' }); dice(/^\[Isla\] Piropo /.test(CORREO.llegan.at(-1).asunto), 'si sólo es un piropo, el asunto lo dice');
  const malos = await Promise.all([pide({}), pide({ gusta: '  ' }), pide({ gusta: { a: 1 } }), pide('no es json'), pide({ gusta: 'hola', cid: 'x' }), pide({ gusta: 'hola' }, { bueno: false }), pide('"' + 'a'.repeat(40000) + '"')]); dice(malos.every(x => !x[1].ok && x[0] >= 400) && filas().length === 2, `lo vacío, roto o de otra página no entra (${malos.map(x => x[0])})`);
  await pide({ cid: 'el-mismo-de-antes', gusta: 'una' }); await pide({ cid: 'el-mismo-de-antes', gusta: 'una' }); dice(filas().length === 3, 'si se repite por mala conexión, cuenta una vez');
  await pide({ gusta: 'x'.repeat(5000) + '\u202e\u0000' }); dice(filas().every(f => f.gusta.length <= LARGO && !/[\u0000\u202e]/.test(f.gusta)), 'lo larguísimo se corta y lo raro se limpia');
  const tope = []; for (let i = 0; i < 10; i++) tope.push((await pide({ gusta: 'otra ' + i }, { ip: '7.7.7.7' }))[0]); dice(tope.filter(x => x === 200).length === 8 && tope.at(-1) === 429, 'una misma persona puede mandar 8 al día');

  CORREO.vive = false; const antes = CORREO.llegan.length; await pide({ gusta: 'con el correo caído' }); dice(CORREO.llegan.length === antes && filas().some(f => f.gusta === 'con el correo caído' && f.estado !== 'enviado'), 'si el correo falla, el comentario queda guardado'); CORREO.vive = true;
  for (let i = 0; i < 50; i++) await pide({ gusta: 'montón ' + i }); const t = Date.now(); dice(CORREO.llegan.length === 20, `salen cuando mucho 20 por hora, para no llenar el buzón de la casa (${CORREO.llegan.length})`);
  let v = 0, al = 0; for (let h = 1; filas().some(f => f.estado !== 'enviado') && h < 30; h++) { const a = CORREO.llegan.length; await reparte(env, 20, t + h * 3601e3); v = Math.max(v, CORREO.llegan.length - a); if (h === 20) al = CORREO.llegan.length; } const s = CORREO.llegan.map(x => x.asunto);
  dice(v === 20 && al === 60 && s.length === filas().length && new Set(s).size === s.length && CORREO.llegan.some(x => x.mensaje.includes('con el correo caído')), `y los demás llegan después, 60 al día cuando mucho, cada uno una sola vez (${s.length})`);

  // El resumen: un mes con mucho, otro con nada y uno a medias por una falla
  const B = base(), C = buzon(), e2 = { DB: B.DB, CORREO: C }, mete = (i, cuando, x) => B.db.prepare("INSERT INTO comentarios (cid, folio, t, gusta, cambiaria, estado, toca) VALUES (?, ?, ?, ?, ?, 'enviado', 0)").run('c' + i, 'f' + i, cuando, x, i % 3 ? '' : 'El color ' + i);
  const ENE = Date.parse('2027-01-01T00:00:00-06:00'), FEB = Date.parse('2027-02-01T00:00:00-06:00'), H = 3600e3; mete(900, ENE - 1, 'de diciembre'); mete(901, FEB, 'de febrero'); for (let i = 0; i < 60; i++) mete(i, ENE + i * 12 * H, `Me gusta ${i} ` + 'palabra '.repeat(40));
  await cadaHora(e2, FEB + 8 * H); dice(!C.llegan.some(x => /enero/.test(x.asunto)), 'antes de las 9 del día 1 no sale'); C.llegan.length = 0; await cadaHora(e2, FEB + 9 * H + 1); await cadaHora(e2, FEB + 10 * H); await cadaHora(e2, FEB + 40 * H); const r = C.llegan, todo = r.map(x => x.mensaje).join('\n');
  dice(r.length > 1 && r[0].asunto === `[Isla] Resumen de enero de 2027 (1 de ${r.length})` && r.every(x => x.mensaje.length <= 10000), `el resumen del mes sale una vez, en ${r.length} correos que caben`);
  dice(Array.from({ length: 60 }, (_, i) => i).every(i => todo.includes(`Me gusta ${i} `)) && !/de diciembre|de febrero/.test(todo) && /LO QUE MÁS GUSTA \(60\)/.test(todo) && /QUÉ CAMBIARÍAN \(20\)/.test(todo), 'trae todo lo de ese mes, y sólo lo de ese mes, junto por pregunta');
  C.llegan.length = 0; await cadaHora(e2, Date.parse('2027-04-01T12:00:00-06:00')); dice(!C.llegan.length, 'un mes sin comentarios no manda nada'); for (let i = 0; i < 2; i++) mete(500 + i, Date.parse('2027-05-31T23:59:00-06:00'), 'tarde ' + i); C.vive = false; const JUN = Date.parse('2027-06-01T09:30:00-06:00'); await cadaHora(e2, JUN); C.vive = true; await cadaHora(e2, JUN + H); dice(C.llegan.length === 1 && /Resumen de mayo de 2027$/.test(C.llegan[0].asunto), 'si ese día falla el correo, sale a la hora siguiente');
  await cadaHora(e2, Date.parse('2028-03-01T12:00:00-06:00')); dice(!B.db.prepare('SELECT count(*) AS n FROM comentarios WHERE t < ?').get(FEB + 27 * 24 * H).n, 'lo de hace más de un año se borra'); dice(resumen([], 'x').length === 1, 'y vacío no truena');
  const avi = fs.readFileSync(RAIZ + 'web/privacidad/index.html', 'utf8'); dice(/Tus sugerencias<\/dt>/.test(avi) && /hasta un año en la base/.test(avi), 'el aviso de privacidad lo dice');
}
async function hoja() {
  execFileSync('npx', ['--yes', process.env.WRANGLER || 'wrangler', 'd1', 'migrations', 'apply', 'isla', '--local', '--persist-to', S.TMP], { cwd: RAIZ, env: { ...process.env, CI: '1' }, stdio: 'ignore' });
  await Promise.all([['Ana', false], ['Beto', true]].map(async ([nombre, movil]) => {
    const p = await persona(nombre, 'v56', 'z=0&conui=1', movil), que = movil ? 'celular' : 'compu', A = p.locator('[data-id=sugerencias]'), manda = A.getByRole('button', { name: 'Mandar' });
    await p.locator('.botones button', { hasText: 'Ajustes' }).click(); await p.locator('.aj-indice button', { hasText: 'Sugerencias' }).click(); await p.waitForTimeout(700); dice(await A.isVisible() && (await A.locator('label').allTextContents()).join() === PREGUNTAS.map(x => x.pregunta).join(), `${que}: se llega de un toque y salen las cinco preguntas`); await foto(p, que + '_1');
    dice(await manda.isDisabled(), 'vacío no se puede mandar'); await A.locator('textarea').first().click(); await p.keyboard.type('La alberca, o mejor: el mapa'); dice(await A.locator('textarea').first().inputValue() === 'La alberca, o mejor: el mapa' && await A.isVisible(), 'al escribir, las letras no mueven al avatar ni cierran la hoja');
    await p.evaluate(() => { mundo.ajustes.cierra(); mundo.ajustes.abre('sugerencias'); }); dice(await A.locator('textarea').first().inputValue() === 'La alberca, o mejor: el mapa', 'si cierra la hoja, lo escrito sigue ahí');
    const fuera = await p.evaluate(() => { const h = document.querySelector('.ajustes .hoja').getBoundingClientRect(); return [...document.querySelectorAll('[data-id=sugerencias] *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.right > h.right + 1 || r.left < h.left - 1); }).length; }); dice(!fuera, 'cabe a lo ancho');
    await p.route('**/api/comentarios', r => r.abort()); await manda.click(); await A.getByText('No se pudo mandar').waitFor(); dice(await A.locator('textarea').first().inputValue() !== '', 'sin internet avisa y no pierde lo escrito'); await p.unroute('**/api/comentarios');
    await A.locator('textarea').last().fill('¡Está preciosa!'); await foto(p, que + '_2'); await manda.click(); await A.getByText(GRACIAS).waitFor(); await p.waitForTimeout(300); dice(await A.getByText(GRACIAS).isVisible(), `contesta: «${GRACIAS}»`); await foto(p, que + '_3'); await A.getByRole('button', { name: 'Escribir otro' }).click(); dice(await A.locator('textarea').first().inputValue() === '', 'y se puede escribir otro');
  }));
  const r = await fetch(S.base + '/api/comentarios', { method: 'POST', headers: { origin: 'https://otra.com' }, body: '{}' }); dice(r.status === 403, 'desde otra página no se puede');
}
try { await servidor(); await hoja(); await acaba(); } catch (err) { await acaba(err); }
