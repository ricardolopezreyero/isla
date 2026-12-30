// RLR · Isla La Encantada — Ricardo López Reyero
// Los visitantes en vivo y su chat privado, de verdad: levanta el servidor completo en esta máquina (wrangler dev) y mete a varias personas
// con el mismo cerebro que usa la página (web/mundo/js/social). Revisa quién ve qué, que lo de antes no se lea, que borrar borre, que nada se
// pierda con la red cortada ni con otro aparato, y que en la base no haya una sola palabra legible.
//   node herramientas/pruebas/plaza.mjs            (≈ 1 min; necesita npx wrangler)
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import net from 'node:net';
import { DatabaseSync } from 'node:sqlite';
import * as K from '../../web/mundo/js/social/cifrado.js';
import { creaPlatica } from '../../web/mundo/js/social/platica.js';
import { firma } from './_pase.mjs';
const _RLR = 'Ricardo López Reyero', RAIZ = new URL('../../', import.meta.url).pathname, TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'plaza-'));
const puerto = await new Promise(r => { const s = net.createServer().listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => r(p)); }); });
const { jwks, pase } = await firma(), base = `http://127.0.0.1:${puerto}`;
let mal = 0, w; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); }, ya = ms => new Promise(r => setTimeout(r, ms));
const hasta = async (f, ms = 6000) => { for (const t = Date.now(); Date.now() - t < ms; await ya(40)) { const v = f(); if (v) return v; } return f(); };
async function prende() {
  w = spawn('npx', ['--yes', 'wrangler', 'dev', '--port', puerto, '--ip', '127.0.0.1', '--persist-to', TMP, '--var', 'JWKS_PRUEBA:' + JSON.stringify(jwks), '--show-interactive-dev-session=false'], { cwd: RAIZ, detached: true, env: { ...process.env, NO_PROXY: '127.0.0.1,localhost', CI: '1', WRANGLER_SEND_METRICS: 'false', CLOUDFLARE_CF_FETCH_ENABLED: 'false' } });
  const dicho = []; for (const s of [w.stdout, w.stderr]) s.on('data', d => { dicho.push(String(d)); if (process.env.VERBOSO) process.stdout.write(d); });
  for (let i = 0; i < 240; i++) { try { if ((await fetch(base + '/robots.txt')).ok) return; } catch { /* aún no */ } await ya(250); } console.log(dicho.join('')); throw new Error('no arrancó wrangler');
}
const apaga = () => new Promise(r => { w.once('exit', r); try { process.kill(-w.pid, 'SIGTERM'); } catch { r(); } setTimeout(r, 4000); });

/** Un llavero como el de la página, pero en memoria. */
async function llavero(codigo = K.codigoNuevo()) {
  const a = await K.estrena(); a.sellado = await K.sella(a.cruda, codigo, a.kid); delete a.cruda; let c = {};
  return { invitado: K.azar(32), codigo, actual: a, privadas: new Map([[a.kid, a.privada]]), async agrega(k, u, p) { this.privadas.set(k, p); }, conoce: async () => c, guardaConoce(x) { c = x; } };
}
let nip = 0;
async function persona(nombre, x, { l, conPase, origen = base.replace('127.0.0.1', 'localhost'), espera = true } = {}) {
  l ||= await llavero(); const oidos = [], ip = `10.0.${nip >> 8}.${nip++ & 255}`, donde = [x, 2, 0, 0, 0, 0];
  const p = creaPlatica({ enchufa: () => new WebSocket(base.replace('http', 'ws') + '/api/plaza', { headers: { origin: origen, 'cf-connecting-ip': ip } }), api: (r, o = {}) => fetch(base + r, { ...o, headers: { ...o.headers, origin: origen } }), llavero: l, nombre: () => nombre, avatar: () => 'v60', pase: () => conPase || '', pos: () => donde, alOir: (m, g) => oidos.push([m.texto, g]) });
  if (process.env.VERBOSO) { const d = p.linea.pide; p.linea.pide = (t, m) => d(t, m).catch(e => { console.log('  ·', nombre, t, e.motivo); throw e; }); }
  p.l = l; p.oidos = oidos; p.va = nx => { donde[0] = nx; p.mueve(donde); }; p.entra(); if (espera) { await Promise.race([p.ya, ya(8000)]); await p.respalda(); } return p;
}
const junta = async (a, b) => { const r = await a.pide(b.yo.id); if (r.estado === 'pedido') { await hasta(() => b.solicitudes.size); await b.responde(a.yo.id, true); } await hasta(() => a.con.includes(b.yo.id) && b.con.includes(a.yo.id)); return r.estado; };
const textos = (p, g) => p.renglones(g).filter(r => r.tipo === 'msg').map(r => r.m.borrado ? '[borrado]' : r.m.cerrado ? '[cerrado]' : r.m.texto), dobla = (p, g) => p.renglones(g).filter(r => r.tipo === 'doblez');

try {
  await prende();
  // ── Verse ──
  const ana = await persona('Ana', 0), beto = await persona('Beto', 4), lejos = await persona('Lejos', 900);
  dice(await hasta(() => ana.aqui.has(beto.yo.id) && beto.aqui.has(ana.yo.id)) && !ana.aqui.has(lejos.yo.id), 'dos que están cerca se ven; el que anda a 900 m, no');
  const otra = await persona('Ana', 700); dice(otra.yo.nombre === 'Ana2', `nombre repetido: a la segunda Ana le toca «${otra.yo.nombre}»`);
  beto.va(5); dice(await hasta(() => ana.aqui.get(beto.yo.id).pos[0] === 5), 'Beto camina y Ana lo ve moverse');
  lejos.va(8); dice(await hasta(() => ana.aqui.has(lejos.yo.id)) && lejos.aqui.has(ana.yo.id), 'quien se acerca aparece'); lejos.va(900); dice(await hasta(() => !ana.aqui.has(lejos.yo.id)), 'y quien se aleja se quita');
  dice(await lejos.pide(ana.yo.id).catch(e => e.motivo) === 'lejos', 'no se puede molestar a alguien desde lejos');

  // ── Dos personas ──
  dice(await ana.linea.pide('abre', { con: [beto.yo.id] }).catch(e => e.motivo) === 'sin-permiso', 'no se le puede escribir a quien no ha aceptado');
  await ana.pide(beto.yo.id); await hasta(() => beto.solicitudes.size); await beto.responde(ana.yo.id, false); await hasta(() => ana.respuesta);
  dice(ana.respuesta.si === false && !ana.corro && await ana.pide(beto.yo.id).catch(e => e.motivo) === 'ahorita-no', '«ahorita no» se respeta y no deja insistir');
  await junta(beto, ana); const AB = ana.ahora; dice(AB && AB === beto.ahora, 'Beto pide, Ana acepta: quedan platicando');
  await ana.manda(AB, { texto: 'secreto de Ana y Beto ñandú 🐚' }); await beto.manda(AB, { texto: 'yo también te cuento' });
  dice(await hasta(() => beto.oidos.length && ana.oidos.length) && textos(ana, AB).join('|') === textos(beto, AB).join('|') && textos(ana, AB).length === 2, `los dos leen lo mismo: ${textos(beto, AB).join(' / ')}`);

  // ── Llega Caro ──
  const caro = await persona('Caro', 6); await caro.pide(ana.yo.id); await hasta(() => beto.solicitudes.size && ana.solicitudes.size);
  dice([...beto.solicitudes.values()][0].unirse === true, 'Caro pide unirse y les llega a los dos'); await beto.responde(caro.yo.id, true); await hasta(() => caro.con.length === 2 && ana.con.length === 2);
  const ABC = ana.ahora; dice(ABC !== AB && caro.ahora === ABC && await hasta(() => !ana.solicitudes.size), 'basta con que uno diga que sí');
  await caro.antes(ABC); dice(!textos(caro, ABC).length && !caro.lista().length, 'Caro no ve nada de lo que se dijo antes de llegar'); await ana.antes(ABC); dice(!textos(ana, ABC).length, 'y con Caro ahí, tampoco sale en la pantalla de Ana');
  const sAB = [...ana.salas.values()].find(s => s.con.length === 2).id; const e1 = await caro.linea.pide('historia', { salas: [sAB] }), e2 = await caro.linea.pide('llaves', { sala: sAB }).catch(e => e.motivo), e3 = await caro.linea.pide('di', { sala: sAB, epoca: 1, cid: 'abcdefgh', dato: 'AAAA' }).catch(e => e.motivo);
  dice(!e1.lista.length && e2 === 'no-existe' && e3 === 'no-existe', 'aunque Caro pregunte directo al servidor, no le da ni los mensajes ni la llave');
  await ana.manda(ABC, { texto: 'hola Caro' }); await caro.manda(ABC, { texto: 'qué bonita isla' }); await hasta(() => beto.oidos.length === 3);
  dice(textos(beto, ABC).join() === 'hola Caro,qué bonita isla' && textos(caro, ABC).length === 2, 'los tres platican');

  // ── Caro se va ──
  caro.va(40); await hasta(() => ana.con.length === 1 && !caro.corro); dice(ana.ahora === AB, 'Caro camina lejos: sola sale de la plática y quedan Ana y Beto');
  const antesCaro = caro.oidos.length; await ana.manda(AB, { texto: 'ya se fue Caro' }); await hasta(() => beto.oidos.at(-1)[0] === 'ya se fue Caro'); await ya(250);
  dice(caro.oidos.length === antesCaro && !(await caro.linea.pide('historia', { salas: [...caro.salas.keys()] })).lista.some(m => m.sala === sAB), 'Caro no se entera de lo que siguen diciendo');
  dice(textos(beto, AB).at(-1) === 'ya se fue Caro' && textos(beto, AB).includes('hola Caro'), 'en la reunión de ahora, lo que se dijo con Caro sigue a la vista de los que se quedaron');

  // ── Otro día ──
  ana.cuelga(); await ya(300); const ana2 = await persona('Ana', 3, { l: ana.l }); await ana2.antes(AB);
  dice(ana2.yo.id === ana.yo.id && textos(ana2, AB).join() === 'secreto de Ana y Beto ñandú 🐚,yo también te cuento,ya se fue Caro', 'Ana regresa otro día: su historial con Beto está completo');
  dice(dobla(ana2, AB).length === 1 && dobla(ana2, AB)[0].con.join() === 'Caro' && dobla(ana2, AB)[0].lista.length === 2, 'y lo que platicaron con Caro sale doblado en un renglón: «Con Caro · 2 mensajes»');
  await beto.antes(AB); beto.lee(AB); await ana2.sal().catch(() => {}); await hasta(() => !beto.corro); dice(await junta(ana2, beto) === 'junto', 'ya se conocen: se le habla directo, sin volver a pedir permiso');

  // ── Fotos y audio ──
  const foto = crypto.getRandomValues(new Uint8Array(60000)), son = crypto.getRandomValues(new Uint8Array(30000));
  const mf = await ana2.manda(AB, { texto: 'mira', fotos: [{ bytes: foto, w: 80, h: 60, tipo: 'image/webp' }, { bytes: foto.slice(0, 900), w: 8, h: 6, tipo: 'image/webp' }], audio: { bytes: son, dura: 3, tipo: 'audio/webm' } }); await hasta(() => beto.oidos.at(-1)[0] === 'mira');
  const rb = beto.renglones(AB).at(-1).m, igual = async (m, f, b) => Buffer.from(await K.descifraPieza(await beto.linea.baja(m.sala, f.id), f.llave)).equals(Buffer.from(b)); dice(rb.fotos.length === 2 && await igual(rb, rb.fotos[0], foto) && await igual(rb, rb.audio, son), 'dos fotos y un audio llegan enteros');
  dice(!Buffer.from(await beto.linea.baja(rb.sala, rb.fotos[1].id)).includes(Buffer.from(foto.slice(0, 40))), 'y en el servidor están cifrados');
  dice(await caro.linea.baja(rb.sala, rb.fotos[0].id).catch(e => e.motivo) === 'no-existe', 'Caro no los puede bajar');

  // ── Borrar ──
  dice(await beto.linea.pide('borra', { id: mf.id }).catch(e => e.motivo) === 'no-existe', 'nadie borra lo que escribió otro'); const fid = rb.fotos[0].id; await ana2.borra(mf); await hasta(() => rb.borrado);
  dice(rb.borrado && rb.texto === null && !rb.fotos && textos(beto, AB).at(-1) === '[borrado]' && Math.abs(Date.now() - rb.borrado) < 5000, 'Ana borra: en el aparato de Beto desaparece y queda «borrado» con su hora');
  dice(await beto.linea.baja(sAB, fid).catch(e => e.motivo) === 'no-existe' && (await beto.linea.pide('historia', { salas: [sAB] })).lista.at(-1).dato === null, 'y se borró de verdad en el servidor, con su foto y su audio');

  // ── Sin leer y red cortada ──
  beto.lee(AB); await ya(150); beto.cuelga(); await hasta(() => !ana2.corro); await ana2.manda(AB, { texto: 'cuando vuelvas me lees' }); const beto2 = await persona('Beto', 5, { l: beto.l });
  dice(beto2.lista()[0].sin === 1, `Beto vuelve y tiene ${beto2.lista()[0].sin} mensaje de Ana sin leer`); await beto2.antes(AB); beto2.lee(AB); await ya(200); dice(beto2.lista()[0].sin === 0, 'lo abre y queda leído');
  const real = beto2.linea.pide; let cortes = 0; beto2.linea.pide = (t, m) => (t === 'di' && !cortes++ ? real(t, m).then(() => { throw Object.assign(new Error('red'), { motivo: 'red' }); }) : real(t, m));
  await beto2.manda(AB, { texto: 'una sola vez' }); const pend = beto2.pendientes[0]; dice(pend?.fallo === 'red', 'si se corta la red justo al mandar, el mensaje se queda esperando'); await beto2.reintenta(pend); beto2.linea.pide = real; await ya(200);
  dice(textos(ana2, AB).filter(t => t === 'una sola vez').length === 1, 'y al reintentar llega una sola vez');

  // ── Otro aparato ──
  const conCodigo = await llavero(); conCodigo.invitado = ana.l.invitado; ana2.cuelga(); await ya(200); const ana3 = await persona('Ana', 3, { l: conCodigo }); await ana3.antes(AB);
  dice(textos(ana3, AB).every(t => t === '[cerrado]' || t === '[borrado]') && ana3.cerradas(AB).length > 0, 'Ana estrena aparato: ve que hay mensajes, pero están cerrados');
  await ana3.recupera(K.codigoNuevo()); dice(textos(ana3, AB).includes('[cerrado]'), 'con un código cualquiera no abren'); await ana3.recupera(ana.l.codigo.toLowerCase().replaceAll('-', ' ')); dice(textos(ana3, AB)[0].startsWith('secreto de Ana'), 'con su código de recuperación, regresan todos');
  const sinCodigo = await llavero(); sinCodigo.invitado = ana.l.invitado; ana3.cuelga(); await ya(200); const ana4 = await persona('Ana', 3, { l: sinCodigo }); await ana4.antes(AB); await ana4.pideLlave(AB); const q = await hasta(() => [...beto2.piden.values()][0]);
  dice(q && textos(ana4, AB)[0] === '[cerrado]', 'sin código, se lo pide a Beto'); await beto2.devuelve(q, true); await hasta(() => textos(ana4, AB)[0] !== '[cerrado]'); dice(textos(ana4, AB)[0].startsWith('secreto de Ana'), 'Beto dice que sí y Ana recupera su plática');
  await junta(ana4, beto2); await ana4.manda(AB, { texto: 'desde el aparato nuevo' }); dice(await hasta(() => beto2.oidos.at(-1)?.[0] === 'desde el aparato nuevo'), 'y siguen platicando con llave nueva');

  // ── Bloquear ──
  await beto2.bloquea(ana4.yo.id); dice(await hasta(() => !ana4.aqui.has(beto2.yo.id) && !ana4.corro) && await ana4.linea.pide('di', { sala: sAB, epoca: ana4.salas.get(sAB).epoca, cid: 'zzzzzzzzz', dato: 'AAAA' }).catch(e => e.motivo) === 'bloqueado', 'a quien se bloquea ya no se le ve ni puede escribir'); await beto2.bloquea(ana4.yo.id, false); dice(await hasta(() => ana4.aqui.has(beto2.yo.id)), 'y se puede desbloquear');

  // ── Cuenta de la casa ──
  const sinPase = await persona('Dani', 300, { conPase: 'a.b.c', espera: false }); await ya(700); dice(!sinPase.yo && !sinPase.viva, 'un pase falso no entra'); sinPase.cuelga();
  const dani = await persona('Dani', 300), pd = await pase('sub-dani'); dani.cuelga(); await ya(200); const dani2 = await persona('Dani', 300, { l: dani.l, conPase: pd }); dice(dani2.yo.id === dani.yo.id, 'entró de invitado, luego inició sesión: sigue siendo la misma persona'); dani2.cuelga(); await ya(200);
  const dani3 = await persona('Dani', 300, { conPase: pd }); dice(dani3.yo.id === dani.yo.id, 'y en otro aparato, con su cuenta, también');
  const ajeno = await persona('Eva', 0, { origen: 'https://otra.example', espera: false }); await ya(500); dice(!ajeno.yo, 'desde otra página no se puede entrar'); ajeno.cuelga();

  // ── Cincuenta ──
  const t0 = Date.now(), muchos = await Promise.all(Array.from({ length: 50 }, (_, i) => persona('Vecino' + i, 2000 + (i % 10) * 1.2))); for (let i = 1; i < 50; i++) await junta(muchos[i], muchos[0]);
  await hasta(() => muchos.every(m => m.con.length === 49), 15000); const t1 = Date.now(), G = muchos[0].ahora; dice(muchos.every(m => m.con.length === 49), `50 personas en una misma plática (${((t1 - t0) / 1000).toFixed(1)} s en juntarse)`);
  await muchos[7].manda(G, { texto: 'hola a los cincuenta' }); const todos = await hasta(() => muchos.every((m, i) => i === 7 || m.oidos.at(-1)?.[0] === 'hola a los cincuenta'), 20000); dice(todos, `el mensaje les llega a los otros 49 (${((Date.now() - t1) / 1000).toFixed(1)} s con la primera llave)`);
  const t2 = Date.now(); await muchos[8].manda(G, { texto: 'y el segundo' }); await hasta(() => muchos.every((m, i) => i === 8 || m.oidos.at(-1)?.[0] === 'y el segundo'), 20000); dice(Date.now() - t2 < 1500, `el segundo ya va rápido: ${Date.now() - t2} ms`);
  let vistos = 0; for (let k = 0; k < 20; k++) { for (const [i, m] of muchos.entries()) m.va(2000 + (i % 10) * 1.2 + k * 0.05); await ya(50); } const t3 = Date.now(), van = () => muchos.filter(m => muchos.every(o => o === m || Math.abs((m.aqui.get(o.yo.id)?.pos[0] ?? 0) - (2000 + (muchos.indexOf(o) % 10) * 1.2 + 0.95)) < 0.02)).length; await hasta(() => van() === 50, 15000); vistos = van(); dice(vistos === 50, `50 caminando a la vez: ${vistos} ven a los otros 49 donde van (${Date.now() - t3} ms de atraso)`);
  for (const m of muchos) m.cuelga();

  // ── Se apaga el servidor ──
  await apaga(); await prende(); await hasta(() => beto2.viva, 40000); dice(beto2.viva, 'el servidor se reinicia: la página se vuelve a conectar sola'); beto2.hoja(AB).mas = true; const r = await beto2.linea.pide('historia', { salas: [sAB] }); dice(r.lista.length >= 6, `y no se perdió nada (${r.lista.length} mensajes de Ana y Beto)`);
  await apaga();
  // ── En la base no hay nada legible ──
  const bases = []; (function busca(d) { for (const f of fs.readdirSync(d, { withFileTypes: true })) f.isDirectory() ? busca(path.join(d, f.name)) : /\.sqlite$/.test(f.name) && bases.push(path.join(d, f.name)); })(TMP);
  const todo = Buffer.concat(bases.flatMap(b => [b, b + '-wal'].filter(fs.existsSync).map(f => fs.readFileSync(f)))); const con = bases.map(b => { try { return new DatabaseSync(b).prepare('SELECT count(*) AS n FROM mensajes').get().n; } catch { return 0; } }).reduce((a, b) => a + b, 0);
  dice(con > 8 && !['secreto de Ana', 'qué bonita isla', 'hola a los cincuenta', 'sub-dani', '10.0.0.'].some(t => todo.includes(t)) && todo.includes('Beto'), `en la base (${con} mensajes) no hay una palabra legible, ni la cuenta, ni la dirección de nadie`);
} catch (err) { mal++; console.error('✗', err); } finally { await apaga().catch(() => {}); fs.rmSync(TMP, { recursive: true, force: true }); }
process.exit(mal ? 1 : 0);
