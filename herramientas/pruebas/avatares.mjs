// RLR · Isla La Encantada — Ricardo López Reyero
// Varios avatares por persona, cada uno con su historial; lo platicado con los habitantes, guardado para siempre; reacciones, respuestas, animaciones y el código
// de invitación. Contra el servidor completo en esta máquina, con el mismo cerebro que usa la página.
//   node herramientas/pruebas/avatares.mjs            (segundos; necesita npx wrangler)
import fs from 'node:fs';
import path from 'node:path';
import { habDe } from '../../web/mundo/js/social/platica.js';
import { firma, servidor, visitantes } from './_pase.mjs';
const _RLR = 'Ricardo López Reyero', { jwks, pase } = await firma(), { base, TMP, prende, apaga, limpia } = await servidor(jwks);
let mal = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); }, ya = ms => new Promise(r => setTimeout(r, ms));
const hasta = async (f, ms = 6000) => { for (const t = Date.now(); Date.now() - t < ms; await ya(40)) { const v = f(); if (v) return v; } return f(); };
const { llavero, persona, enMemoria } = visitantes(base);
const junta = async (a, b) => { const r = await a.pide(b.yo.id); if (r.estado === 'pedido') { await hasta(() => b.solicitudes.size); await b.responde(a.yo.id, true); } await hasta(() => a.con.includes(b.yo.id) && b.con.includes(a.yo.id)); };
const textos = (p, g) => p.renglones(g).filter(r => r.tipo === 'msg').map(r => r.m.borrado ? '[borrado]' : r.m.cerrado ? '[cerrado]' : r.m.texto), clave = (...l) => l.sort().join(',');
const MARI = { id: habDe(123), nombre: 'Marisol Vega', avatar: null }, habitante = id => id === MARI.id ? MARI : null;
try {
  await prende();
  // ── Reacciones, respuestas y animaciones ──
  const caja = enMemoria(), ana = await persona('Ana', 0, { l: await llavero(null, caja), habitante }), beto = await persona('Beto', 3), idAna = ana.yo.id; await junta(ana, beto); const AB = ana.ahora;
  const m1 = await ana.manda(AB, { texto: '¿vamos al muelle?' }); await hasta(() => beto.oidos.length); const suyo = beto.mensaje(m1.id); await beto.reacciona(suyo, '❤️');
  dice(await hasta(() => ana.reacciones(m1)[0]?.e === '❤️') && textos(ana, AB).length === 1 && ana.sin() === 0 && ana.lista()[0].msg.texto === '¿vamos al muelle?', 'Beto reacciona ❤️: a Ana le sale en su mensaje, sin renglón nuevo ni «sin leer»');
  await beto.reacciona(suyo, '😂'); await hasta(() => ana.reacciones(m1)[0]?.e === '😂'); dice(ana.reacciones(m1).length === 1, 'cambia de opinión: queda sólo la última'); await beto.reacciona(suyo, '😂'); dice(await hasta(() => !ana.reacciones(m1).length), 'la toca otra vez: se quita'); await beto.reacciona(suyo, '👍'); await ana.reacciona(m1, '👍'); dice(await hasta(() => beto.reacciones(suyo)[0]?.de.length === 2), 'los dos ponen 👍: cuenta 2');
  await beto.manda(AB, { texto: 'sí, a las siete', cita: suyo.id }); await beto.manda(AB, { animado: 'ola' }); await hasta(() => ana.renglones(AB).at(-1).m.animado); const r = ana.renglones(AB).map(x => x.m); ana.lee(AB); dice(r[1].cita === m1.id && r[2].animado === 'ola', 'una respuesta sabe a qué contesta, y las animaciones llegan');
  await ana.borra(m1); await hasta(() => suyo.borrado); dice(!beto.reacciones(suyo).length && ana.sin() === 0, 'si Ana borra, se van también sus reacciones y no queda copia en la respuesta');
  await beto.manda(AB, { fotos: [{ bytes: new Uint8Array(1500000).fill(7), w: 200, h: 200, tipo: 'image/gif', anima: true }] }); await hasta(() => ana.renglones(AB).at(-1).m.fotos?.length); const g = ana.renglones(AB).at(-1).m; dice(g.fotos[0].tipo === 'image/gif' && g.fotos[0].anima && (await ana.linea.baja(g.sala, g.fotos[0].id)).byteLength > 1500000, 'un GIF de 1.5 MB llega entero');

  // ── Con un habitante ──
  const H = clave(idAna, MARI.id); ana.lee(AB); ana.anota(MARI.id, false, 'Hola, ¿qué me recomiendas?'); ana.anota(MARI.id, true, 'El mirador al atardecer 🌅', 'Marisol Vega'); ana.anota(MARI.id, false, '¿Me acompañas?'); await hasta(() => !ana.pendientes.length);
  dice(textos(ana, H).join('|') === 'Hola, ¿qué me recomiendas?|El mirador al atardecer 🌅|¿Me acompañas?' && ana.renglones(H).map(x => x.m.de === MARI.id).join() === 'false,true,false', 'lo que Ana platica con Marisol queda guardado, en orden y con quién dijo cada cosa');
  dice(ana.lista().some(x => x.grupo === H && x.con[0].nombre === 'Marisol Vega') && ana.sin() === 0, 'y sale en su lista de pláticas, sin nada «sin leer»');
  dice(await beto.linea.pide('historia', { salas: [[...ana.salas.values()].find(s => s.con.includes(MARI.id)).id] }).then(x => !x.lista.length) && await beto.linea.pide('abre', { con: [MARI.id, idAna] }).catch(e => e.motivo) === 'faltan-datos', 'Beto no la puede leer');
  dice(await beto.linea.pide('di', { sala: [...beto.salas.values()][0].id, epoca: 1, cid: 'abcdefghi', dato: 'AAAA', como: MARI.id }).catch(e => e.motivo) === 'faltan-datos', 'y nadie puede hablar a nombre de un habitante en la plática de otros');

  // ── Otro avatar ──
  const kid1 = ana.yo.kid; await ana.estrena({ nombre: 'Lola', avatar: 'v77' }); await hasta(() => ana.viva && ana.yo.nombre === 'Lola'); const lola = ana.yo.id;
  dice(lola !== idAna && ana.yo.avatar === 'v77' && !ana.lista().length && ana.yo.kid !== kid1 && ana.perfiles.length === 2, 'Ana estrena a Lola: otro nombre, otro cuerpo, historial en blanco y otra llave');
  dice(await hasta(() => [...beto.aqui.keys()].includes(lola)) && !JSON.stringify([...beto.gente.values()]).includes('raiz'), 'Beto ve a alguien nuevo y nadie le dice que es la misma persona'); await junta(ana, beto);
  await ana.manda(ana.ahora, { texto: 'soy Lola' }); await hasta(() => beto.oidos.some(o => o[0] === 'soy Lola')); ana.anota(MARI.id, false, 'Buenas, soy nueva'); await hasta(() => !ana.pendientes.length); dice(textos(ana, clave(lola, MARI.id)).join() === 'Buenas, soy nueva', 'con Marisol también empieza de cero: Lola tiene su propia historia');
  await ana.usa(idAna); await hasta(() => ana.viva && ana.yo.id === idAna); await ana.antes(AB); await ana.antes(H); dice(ana.yo.nombre === 'Ana' && textos(ana, AB).includes('sí, a las siete') && !textos(ana, AB).includes('soy Lola') && textos(ana, H).length === 3, 'vuelve a ser Ana y ahí están sus pláticas, no las de Lola');
  await beto.bloquea(idAna); await ana.usa(lola); await hasta(() => ana.viva && ana.yo.id === lola); dice(!ana.aqui.size && await ana.pide(beto.yo.id).catch(e => e.motivo) === 'no-esta', 'Beto bloquea a Ana: cambiarse a Lola no le sirve para volver a buscarlo'); await beto.bloquea(idAna, false);

  // ── Se cierra la página ──
  ana.linea.pide = async t => { throw Object.assign(new Error('red'), { motivo: 'red' }); }; ana.manda(clave(lola, beto.yo.id), { texto: 'se cortó la red justo aquí' }); await ya(400); ana.cuelga(); await ya(200);
  const vuelve = await persona('Lola', 0, { l: await llavero(null, caja), habitante, avatar: 'v77' }); dice(vuelve.yo.id === lola, 'cierra y abre la página: entra con el avatar con el que andaba'); dice(await hasta(() => beto.oidos.some(o => o[0] === 'se cortó la red justo aquí')), 'y lo que no había alcanzado a salir, sale solo');
  await vuelve.antes(clave(lola, MARI.id)); dice(textos(vuelve, clave(lola, MARI.id)).join() === 'Buenas, soy nueva', 'lo platicado con Marisol sigue ahí');

  // ── Otro aparato, un solo código ──
  const nuevo = await llavero(); nuevo.invitado = vuelve.l.invitado; vuelve.cuelga(); await ya(200); const otro = await persona('Ana', 0, { l: nuevo, habitante }); await otro.antes(H); const antes = textos(otro, H).join(); await otro.recupera(vuelve.l.codigo); dice(antes === '[cerrado],[cerrado],[cerrado]' && textos(otro, H)[0].startsWith('Hola'), 'en otro aparato, su código abre lo de Ana…');
  await otro.usa(lola); await hasta(() => otro.viva && otro.yo.id === lola); await otro.antes(clave(lola, MARI.id)); dice(textos(otro, clave(lola, MARI.id)).join() === 'Buenas, soy nueva', '…y lo de Lola también');

  // ── Cuentas ──
  const p1 = await pase('sub-eva'), eva = await persona('Eva', 500, { conPase: p1 }); eva.cuelga(); const inv = await persona('Evita', 500, { habitante }); inv.anota(MARI.id, false, 'de invitada'); await hasta(() => !inv.pendientes.length); const idInv = inv.yo.id; inv.cuelga(); await ya(200);
  const junto = await persona('Eva', 500, { l: inv.l, conPase: p1, habitante }); dice(junto.yo.id === eva.yo.id && junto.suelto?.nombre === 'Evita', 'platicó de invitada y luego entró a su cuenta de siempre: se le ofrece quedarse con ese avatar'); await junto.adopta(); dice(junto.perfiles.length === 2 && !junto.suelto, 'dice que sí: queda en su cuenta'); await junto.usa(idInv); await hasta(() => junto.viva && junto.yo.id === idInv); await junto.antes(clave(idInv, MARI.id)); dice(textos(junto, clave(idInv, MARI.id)).join() === 'de invitada', 'con todo lo que platicó');
  dice(await beto.linea.pide('adopta', { invitado: 'x'.repeat(43) }).catch(e => e.motivo) === 'no-existe', 'nadie se queda con lo de otro'); const intruso = await persona('Malo', 900); await intruso.usa(idAna); intruso.l.elige(idAna); intruso.linea.otra(); await ya(900); dice(intruso.yo.nombre === 'Malo', 'ni puede entrar con el avatar de otra cuenta');
  const lleno = await persona('Muchos', 900); let n = 1; for (; n < 14; n++) { const era = lleno.yo.id; await lleno.estrena({ nombre: 'Muchos', avatar: 'v60' }); if (!await hasta(() => lleno.viva && lleno.yo.id !== era, 900)) break; } dice(lleno.perfiles.length === 12 && await hasta(() => lleno.viva), `caben ${lleno.perfiles.length} avatares por persona; el que sigue no, y no se queda afuera`);

  // ── Invitar ──
  dice(/^[2-9A-Z]{7}$/.test(beto.codigo), `Beto tiene su código de invitación (${beto.codigo})`); await persona('Invitado', 900, { de: beto.codigo }); dice(await hasta(() => beto.llegaron === 1) && beto.llego.nombre === 'Invitado', 'alguien nuevo llega con él: a Beto se le avisa'); await persona('Otro', 900, { l: intruso.l, de: beto.codigo }); await persona('Nadie', 900, { de: 'ZZZZZZZ' }); await ya(300); dice(beto.llegaron === 1, 'quien ya había venido, o trae un código inventado, no cuenta');
  await apaga(); const todo = Buffer.concat((function busca(d) { return fs.readdirSync(d, { withFileTypes: true }).flatMap(f => f.isDirectory() ? busca(path.join(d, f.name)) : /sqlite/.test(f.name) ? [fs.readFileSync(path.join(d, f.name))] : []); })(TMP));
  dice(!['recomiendas', 'Marisol', 'soy nueva', 'soy Lola'].some(t => todo.includes(t)) && todo.includes('Beto'), 'y en el servidor no hay una palabra legible, tampoco de lo platicado con los habitantes');
} catch (err) { mal++; console.error('✗', err); } finally { await apaga().catch(() => {}); limpia(); }
process.exit(mal ? 1 : 0);
