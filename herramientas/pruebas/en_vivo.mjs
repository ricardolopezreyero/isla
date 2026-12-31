// RLR · Isla La Encantada — Ricardo López Reyero
// Después de publicar: ¿el chat sirve en la página de verdad? Entran dos invitados de prueba con su navegador, se ven, platican, uno borra lo que dijo y se van.
// Borra lo que escribe; sólo quedan sus dos renglones de «comentario borrado», entre ellos dos.
//   ISLA_GPU=1 node herramientas/pruebas/en_vivo.mjs [carpeta de fotos]
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const _RLR = 'Ricardo López Reyero', [, , dir = ''] = process.argv, BASE = process.env.ISLA_URL || 'https://isla.capitaltorreon.com', { lanza } = createRequire(import.meta.url)('./navegador.cjs'); if (dir) fs.mkdirSync(dir, { recursive: true });
setTimeout(() => { console.error('✗ se pasó del tiempo'); process.exit(3); }, 170000).unref();
let mal = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); }, errores = [], nav = await lanza(), si = p => p.then(() => true, () => false), foto = async (p, n) => { if (dir) await p.screenshot({ path: path.join(dir, n + '.jpg'), type: 'jpeg', quality: 88 }); };
const fuera = new Set(), ajenos = p => p.on('response', r => { const h = new URL(r.url()).hostname; if (/^https?:/.test(r.url()) && !/(^|\.)capitaltorreon\.com$/.test(h)) fuera.add(h); });      // el aviso de privacidad promete que nadie más se entera
async function entra(nombre, avatar, movil) {
  const ctx = await nav.newContext({ viewport: movil ? { width: 390, height: 780 } : { width: 1280, height: 800 }, isMobile: movil, hasTouch: movil, locale: 'es-MX' }); await ctx.addInitScript(([n, a]) => { localStorage.setItem('isla-charla', JSON.stringify({ v: n })); localStorage.setItem('isla-yo', a); localStorage.setItem('isla-llego', '1'); }, [nombre, avatar]);
  const p = await ctx.newPage(); p.on('pageerror', e => errores.push(nombre + ': ' + e)); ajenos(p); await p.goto(`${BASE}/mundo/?plaza=1&calidad=${movil ? 'baja' : 'media'}&hora=17&lugar=playa`); await p.waitForFunction('window.__completo || window.__error', null, { timeout: 90000 }); await p.waitForFunction('mundo.capas.visitantes?.p?.viva', null, { timeout: 30000 }); return p;
}
try {
  const [uno, dos] = await Promise.all([entra('PruebaUno', 'v56', false), entra('PruebaDos', 'v512', true)]); dice(true, 'los dos entran y quedan conectados');
  const pon = (p, e, n, r) => p.evaluate(([e, n, r]) => { mundo.jugador.coloca(e, n, r); mundo.capas.yo?.ponVista?.('primera'); }, [e, n, r]), L = await uno.evaluate(() => mundo.jugador.mapa); await pon(uno, L.e, L.n, 0); await pon(dos, L.e, L.n + 2.3, 180);
  dice(await si(uno.waitForFunction(() => /Platicar con PruebaDos/.test(document.querySelector('.pide').textContent), null, { timeout: 20000 })), 'se ven, y sale «Platicar con…»'); await uno.keyboard.press('KeyE'); await dos.locator('.pl-aviso button.oro').tap(); await uno.locator('.pl-barra').waitFor(); await dos.locator('.pl-barra').waitFor();
  const llega = (p, t) => si(p.locator('.pl-globo > p', { hasText: t }).first().waitFor({ timeout: 8000 })), escribe = async (p, t) => { await p.locator('.pl-barra .pl-caja').fill(t); await p.keyboard.press('Enter'); };
  await escribe(dos, 'prueba de ida'); dice(await llega(uno, 'prueba de ida'), 'lo que escribe uno le llega al otro'); await foto(uno, 'uno'); await escribe(uno, 'prueba de vuelta'); dice(await llega(dos, 'prueba de vuelta'), 'y de regreso'); await foto(dos, 'dos');
  for (const p of [uno, dos]) await p.evaluate(async () => { const c = mundo.capas.visitantes.p; for (const r of c.renglones(c.ahora)) if (r.tipo === 'msg' && r.m.de === c.yo.id && !r.m.borrado) await c.borra(r.m); });
  dice(await si(uno.waitForFunction(() => document.querySelectorAll('.pl-globo.borrado').length === 2, null, { timeout: 8000 })) && await si(dos.waitForFunction(() => document.querySelectorAll('.pl-globo.borrado').length === 2, null, { timeout: 8000 })), 'lo borran y a los dos les queda «comentario borrado»');
  const c = await uno.evaluate(async () => { await mundo.compartir.codigo(); await new Promise(r => setTimeout(r, 900)); const qr = !!document.querySelector('.invita canvas'), liga = mundo.compartir.liga; await mundo.compartir.foto(); const { archivo, w, h } = mundo.compartir.ultima; mundo.hoja(null); return { qr, liga: typeof liga === 'function' ? liga() : liga, w, h, mb: +(archivo.size / 1048576).toFixed(1) }; }); dice(c.qr && /\?de=[A-Z0-9]{7}$/.test(c.liga) && c.w >= 2500, `tiene su código QR y descarga la pantalla: ${c.w} × ${c.h}, ${c.mb} MB`);
  await dos.close(); dice(await si(uno.waitForFunction('mundo.capas.visitantes.p.con.length === 0', null, { timeout: 15000 })), 'uno cierra y al otro se le va');
} catch (err) { mal++; console.error('✗', String(err.stack).slice(0, 600)); } finally { { const p = await nav.newPage(); ajenos(p); for (const r of ['/', '/privacidad/', '/terminos/', '/habitantes/', '/catalogo/', '/galeria/', '/no-existe']) { await p.goto(BASE + r); await p.waitForTimeout(600); } dice(!fuera.size, 'las páginas no le avisan a nadie más de la visita' + (fuera.size ? ': ' + [...fuera] : '')); } await nav.close(); }
dice(!errores.length, 'sin errores en la página' + (errores.length ? ': ' + [...new Set(errores)].slice(0, 5).join(' | ') : '')); process.exit(mal ? 1 : 0);
// RLR · fin
