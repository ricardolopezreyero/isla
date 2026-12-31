// RLR · Isla La Encantada — Ricardo López Reyero
// El derecho a irse: quien borra lo suyo se va de verdad del servidor, los demás conservan lo que ellos dijeron, y borrarse no sirve para brincarse un bloqueo.
// También: las dos páginas dicen la misma fecha que nucleo/acuerdo.js y el aviso no promete algo que el código ya no hace.
//   node herramientas/pruebas/privacidad.mjs            (segundos; necesita npx wrangler)
import fs from 'node:fs';
import path from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { ACUERDO } from '../../web/mundo/js/nucleo/acuerdo.js';
import { habDe } from '../../web/mundo/js/social/platica.js';
import { firma, servidor, visitantes } from './_pase.mjs';
const _RLR = 'Ricardo López Reyero', RAIZ = new URL('../../', import.meta.url).pathname, lee = f => fs.readFileSync(RAIZ + f, 'utf8');
let mal = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); }, ya = ms => new Promise(r => setTimeout(r, ms));
const hasta = async (f, ms = 6000) => { for (const t = Date.now(); Date.now() - t < ms; await ya(40)) { const v = f(); if (v) return v; } return f(); };

// ── Las páginas ──
const aviso = lee('web/privacidad/index.html'), terminos = lee('web/terminos/index.html'), portada = lee('web/index.html'), conf = lee('wrangler.jsonc');
dice([aviso, terminos].every(t => t.includes(`<time datetime="${ACUERDO}">`)), `el aviso y los términos dicen la fecha vigente (${ACUERDO})`);
dice(![portada, lee('web/proyecciones/index.html'), lee('web/mundo/index.html')].some(t => /fonts\.(googleapis|gstatic)/.test(t)) && ['inter', 'cormorant', 'cormorant-cursiva'].every(n => fs.existsSync(`${RAIZ}web/letras/${n}.woff2`)), 'las letras las sirve la isla: Google no se entera de quién nos visita');
dice([/domicilio en/, /datos sensibles/, /necesarios/, /Para limitar/, /derechos ARCO/, /20 días hábiles/, /Cambios a este aviso/, /Transferencias/, /Secretaría Anticorrupción/].every(x => x.test(aviso)) && [aviso, terminos, portada].every(t => /Ricardo López Reyero.*Ingeniería Digital.*Pedro Camino 242-1/.test(t)), 'el aviso trae lo que piden los artículos 15 y 35 de la ley, y la puerta su versión corta (artículo 16)');
dice(portada.includes('href="/privacidad/"') && portada.includes('href="/terminos/"') && !/type="checkbox"[^>]*checked/.test(portada), 'la portada los enlaza y la casilla no viene palomeada');
dice(![aviso, terminos].some(t => /<script|https?:\/\/fonts\./.test(t)), 'las dos páginas se leen sin programas ni terceros');
dice(!/"observability"/.test(conf) && !/google-analytics|gtag\(|plausible|clarity\.ms|facebook\.net/.test(portada + lee('web/mundo/index.html')), 'nadie mide visitas ni guarda bitácoras, como dice el aviso');
const cab = lee('web/_headers'), sirve = fs.readdirSync(RAIZ + 'web', { withFileTypes: true }).filter(d => d.isDirectory() && !['proyecciones', 'avatares'].includes(d.name) && fs.existsSync(`${RAIZ}web/${d.name}/index.html`)).map(d => `/${d.name}/`), libre = ['/', ...sirve].filter(r => !new RegExp(`^${r}\\n  Cache-Control: [^\\n]*no-transform`, 'm').test(cab));
dice(!libre.length && /script-src 'none'/.test(lee('web/404.html')), 'a ninguna página le puede meter Cloudflare su medidor de visitas' + (libre.length ? ': falta ' + libre : ''));

// ── El servidor ──
const { jwks, pase } = await firma(), { base, TMP, prende, apaga, limpia } = await servidor(jwks), { llavero, persona, enMemoria } = visitantes(base);
const junta = async (a, b) => { const r = await a.pide(b.yo.id); if (r.estado === 'pedido') { await hasta(() => b.solicitudes.size); await b.responde(a.yo.id, true); } await hasta(() => a.con.includes(b.yo.id) && b.con.includes(a.yo.id)); };
const textos = (p, g) => p.renglones(g).filter(r => r.tipo === 'msg').map(r => r.m.borrado ? '[borrado]' : r.m.texto), MARI = { id: habDe(123), nombre: 'Marisol Vega', avatar: null }, habitante = id => id === MARI.id ? MARI : null;
function base1() { const l = (function busca(d) { return fs.readdirSync(d, { withFileTypes: true }).flatMap(f => f.isDirectory() ? busca(path.join(d, f.name)) : /\.sqlite$/.test(f.name) ? [path.join(d, f.name)] : []); })(TMP); for (const f of l) { const b = new DatabaseSync(f); if (b.prepare("SELECT 1 FROM sqlite_master WHERE name = 'personas'").get()) return b; b.close(); } throw new Error('sin base'); }
const todas = b => b.prepare("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE '\\_cf%' ESCAPE '\\' AND name NOT LIKE 'sqlite%'").all().map(x => x.name);
try {
  await prende(); const pAna = await pase('sub-ana'), caja = enMemoria(), ana = await persona('Ana', 0, { l: await llavero(null, caja), conPase: pAna, habitante, acepto: ACUERDO }), beto = await persona('Beto', 3), caro = await persona('Caro', 5); const id = ana.yo.id;
  await junta(ana, beto); const AB = ana.ahora; await ana.manda(AB, { texto: 'secreto de Ana' }); await ana.manda(AB, { fotos: [{ bytes: new Uint8Array(200000).fill(9), w: 10, h: 10, tipo: 'image/jpeg' }] }); await beto.manda(AB, { texto: 'lo que dijo Beto' }); await hasta(() => ana.oidos.length && beto.oidos.length > 1);
  ana.anota(MARI.id, false, 'hola Marisol'); await hasta(() => !ana.pendientes.length); await junta(caro, ana); const ABC = ana.ahora; await ana.manda(ABC, { texto: 'ya somos tres' }); await hasta(() => caro.oidos.length);
  await ana.estrena({ nombre: 'Lola', avatar: 'v77' }); await hasta(() => ana.viva && ana.yo.nombre === 'Lola'); const lola = ana.yo.id; await junta(ana, beto); const LB = ana.ahora; await ana.manda(LB, { texto: 'soy Lola' }); await hasta(() => beto.oidos.some(o => o[0] === 'soy Lola'));
  await caro.bloquea(id); const otra = await persona('Lola', 1, { l: await llavero(), conPase: pAna }), de2 = await persona('Dora', 7);
  dice(await ana.linea.pide('olvida', {}).catch(e => e.motivo) === 'faltan-datos', 'sin confirmar no se borra nada');
  let fue = 0; const cuelga = otra.linea.cuelga; otra.linea.cuelga = () => { fue++; cuelga(); }; await ana.olvidame();
  dice(await hasta(() => fue === 1), 'Ana borra todo lo suyo, y su otra ventana también se cierra'); dice(await hasta(() => !beto.aqui.has(lola)), 'deja de verse en la isla');
  await ya(400); if (process.env.VERBOSO) console.log(textos(beto, AB), textos(beto, LB));
  dice(await hasta(() => textos(beto, AB).join() === '[borrado],[borrado],lo que dijo Beto,[borrado]') && textos(beto, LB).join() === '[borrado]', 'a Beto le queda la marca de «borrado» y lo que él dijo, en las pláticas con sus dos avatares'); dice(textos(caro, ABC).at(-1) === '[borrado]', 'y a Caro también, en la de tres');
  dice(beto.gente.get(id).nombre === 'Alguien que ya se fue', 'su nombre ya no aparece'); dice(await beto.manda(AB, { texto: '¿sigues ahí?' }) === null && beto.renglones(AB).at(-1).m.fallo === 'se-fue', 'y a quien ya no está no se le puede escribir');
  dice(await de2.manda && await beto.linea.pide('historia', { salas: [...beto.salas.keys()] }).then(r => r.lista.filter(m => [id, lola].includes(m.de)).every(m => m.dato === null)), 'el servidor ya no tiene lo que escribió'); await ya(2500);

  // Vuelve con la misma cuenta: es otra persona, sin historia, pero el bloqueo de Caro sigue
  const vuelve = await persona('Ana', 2, { conPase: pAna }); dice(vuelve.yo.id !== id && !vuelve.lista().length && vuelve.perfiles.length === 1, 'si vuelve, empieza de cero'); dice(!vuelve.aqui.has(caro.yo.id) && vuelve.aqui.has(beto.yo.id) && await vuelve.pide(caro.yo.id).catch(e => e.motivo) === 'no-esta', 'pero borrarse no sirve para brincarse el bloqueo de Caro');
  await caro.linea.otra(); await hasta(() => caro.viva); dice(caro.bloqueados.length === 1, 'Caro la sigue teniendo bloqueada, una sola vez'); await caro.bloquea(caro.bloqueados[0].id, false); dice(await hasta(() => vuelve.aqui.has(caro.yo.id)), 'y si la desbloquea, se vuelven a ver');
  await vuelve.olvidame(); await ya(1500); await apaga();

  // ── Adentro de la base: no queda ni un renglón con sus números ──
  const b = base1(), nombres = todas(b), suyos = [id, lola, vuelve.yo.id], restos = nombres.flatMap(t => b.prepare(`SELECT * FROM ${t}`).all().filter(r => suyos.some(x => Object.values(r).some(v => String(v) === x))).map(r => t + (t === 'mensajes' && r.dato === null ? ':vacío' : '')));
  dice(restos.every(x => x === 'mensajes:vacío'), `en ${nombres.length} tablas sólo quedan las marcas de borrado (${restos.length})`); dice(!b.prepare('SELECT count(*) AS n FROM vetos').get().n && !b.prepare("SELECT count(*) AS n FROM salas WHERE conjunto LIKE '%hab-%'").get().n, 'ni la huella de su cuenta, ni su plática con Marisol'); dice(!b.prepare('SELECT count(*) AS n FROM adjuntos').get().n, 'y su foto ya se tiró');
  dice(!b.prepare('SELECT count(*) AS n FROM aceptos').get().n, 'ni lo que había aceptado'); b.close();
  await prende(); const eva = await persona('Eva', 900, { acepto: ACUERDO }); await eva.linea.otra(); await hasta(() => eva.viva); await apaga(); const c = base1(), a = c.prepare('SELECT * FROM aceptos').all(); dice(a.length === 1 && a[0].persona === eva.yo.id && a[0].version === ACUERDO && Date.now() - a[0].cuando < 60000, 'a quien entra se le apunta una vez qué versión aceptó y cuándo'); c.close();
} catch (err) { mal++; console.error('✗', err); } finally { await apaga(); limpia(); }
console.log(mal ? `✗ ${mal} mal` : '✓ todo bien'); process.exit(mal ? 1 : 0);
