// RLR · Isla La Encantada — Ricardo López Reyero
// El servidor de llaves y luces compartidas (src/estados.js) con una base de verdad en memoria: apagado no hace nada; encendido guarda lo
// que existe, rechaza lo que no, respeta los topes, caduca y no guarda quién fue.
//   node herramientas/pruebas/estados.mjs
import fs from 'node:fs';
import { DatabaseSync } from 'node:sqlite';
import { estados } from '../../src/estados.js';
const _RLR = 'Ricardo López Reyero', RAIZ = new URL('../../', import.meta.url), url = new URL('https://isla/api/estados');
const db = new DatabaseSync(':memory:'); for (const m of ['0002_charla.sql', '0003_estados.sql']) db.exec(fs.readFileSync(new URL('migraciones/' + m, RAIZ), 'utf8'));
const pon = (sql, a = []) => ({ bind: (...b) => pon(sql, b), all: async () => ({ results: db.prepare(sql).all(...a) }), run: async () => db.prepare(sql).run(...a), _: () => ({ results: /RETURNING|^SELECT/.test(sql) ? db.prepare(sql).all(...a) : (db.prepare(sql).run(...a), []) }) });
const DB = { prepare: s => pon(s), batch: async l => l.map(x => x._()) }, ASSETS = { fetch: async r => new Response(fs.readFileSync(new URL('web' + new URL(r.url).pathname, RAIZ))) };
const env = { DB, ASSETS, ESTADOS: '1' }, pide = (o, e = env, ok = true) => estados(new Request(url, o), e, url, null, ok);
const manda = (c, e, ok) => pide({ method: 'POST', headers: { 'cf-connecting-ip': '1.2.3.4' }, body: typeof c === 'string' ? c : JSON.stringify({ c }) }, e, ok), lee = async () => (await (await pide({})).json()).e;
let mal = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); };
dice((await (await pide({}, { ...env, ESTADOS: '0' })).json()).motivo === 'apagado' && (await (await manda([['r:ala_1:0', 7]], { ...env, ESTADOS: '0' })).json()).motivo === 'apagado', 'apagado: contesta «apagado» y no toca la base');
dice((await manda([['r:ala_1:0', 14]], env, false)).status === 403 && (await pide({ headers: { 'sec-fetch-site': 'cross-site' } })).status === 403, 'desde otra página: 403');
const buenos = [['r:ala_1:39', 17], ['l:suite:1', 9], ['t:suite:0', 100], ['z:ala_1:h101', 2], ['z:lobby:lobby', 0, 1], ['o:suite:0.lampara_buro.0', 1], ['r:casa3:0', 27]];
dice((await (await manda(buenos)).json()).n === buenos.length && (await lee()).length === buenos.length, `guarda lo que existe (${buenos.length} de distintas clases) y lo devuelve`);
const malos = [['r:ala_1:40', 7], ['r:ala_99:0', 7], ['r:ala_1:0', 28], ['r:ala_1:0', -1], ['r:ala_1:0', 1.5], ['r:ala_1:0', '7'], ['z:lobby:lobby', 1], ['z:lobby:lobby', 1, 9], ['z:ala_1:cocina', 1], ['o:suite:0.cajon_buro.0', 1], ['o:suite:9999.lampara_buro.0', 1], ['x:suite:0', 1], ['v:ala_1:0', 21], ['v:ala_1:9999', 5], ['r:casa9:0', 7], ['r:suite:0<script>', 7], [null, 1], 'r:suite:0', ['r:__proto__:0', 7], ['r:constructor:0', 7]];
let pasan = 0; for (const m of malos) if ((await manda([m])).status !== 400) { pasan++; console.log('   pasó', JSON.stringify(m)); } dice(!pasan, `rechaza ${malos.length} ids o valores que no existen`);
dice((await manda('no es json')).status === 400 && (await manda([])).status === 400 && (await manda(Array(25).fill(['r:ala_1:0', 7]))).status === 400 && (await manda('x'.repeat(5000))).status === 413 && (await pide({ method: 'DELETE' })).status === 405, 'cuerpo malo, vacío, enorme u otro método: se rechaza');
await manda([['l:suite:1', 0]]); const f = db.prepare("SELECT * FROM estados WHERE id='l:suite:1'").all(); dice(f.length === 1 && f[0].v === 0 && Object.keys(f[0]).join() === 'id,v,f,t,hasta', 'una sola fila por cosa, sin decir quién fue');
const vive = id => { const x = db.prepare('SELECT hasta - t AS d FROM estados WHERE id = ?').all(id)[0]; return x.d / 60000; }; await manda([['r:spa:0', 14]]);
dice(vive('r:ala_1:39') === 1440 && vive('z:lobby:lobby') === 60 && vive('r:spa:0') === 5, 'caduca: cuarto 24 h, luz de área común 1 h, su agua 5 min');
db.exec("UPDATE estados SET hasta = 1 WHERE id = 'r:ala_1:39'"); dice(!(await lee()).some(x => x[0] === 'r:ala_1:39'), 'lo caducado ya no se entrega');
let n = 0; while (n < 50 && (await manda([['r:ala_2:0', n % 28]], { ...env, ESTADOS_TOPE_VISITANTE: '20' })).status === 200) n++; dice(n > 0 && n < 20, `tope por visitante: ${n} cambios más y luego 429`);
dice(!db.prepare('SELECT llave FROM charla_uso').all().some(x => /1\.2\.3\.4/.test(x.llave)), 'no se guarda la dirección de nadie');
process.exit(mal ? 1 : 0);
