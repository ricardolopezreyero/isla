// RLR · Isla La Encantada — Ricardo López Reyero
// La puerta: sin palomear «tengo 18 años y acepto» no se entra (ni con teclado, ni con doble toque, ni yendo directo al mundo); se pregunta una sola vez, y otra si cambian los términos.
// Y la salida: en Ajustes, «Borrar todo lo mío» vacía el servidor y el navegador y regresa a la portada.
//   node herramientas/pruebas/puerta.mjs [carpeta de fotos]          (≈ 30 s)
import { ACUERDO } from '../../web/mundo/js/nucleo/acuerdo.js';
import { escena } from './_visita.mjs';
const _RLR = 'Ricardo López Reyero', dir = process.argv[2] || '', { S, nav, dice, persona, foto, acaba } = await escena(dir), si = p => p.then(() => true, () => false), base = S.base.replace('127.0.0.1', 'localhost');
const mundo = /\/mundo\/(\?|$)/;
async function llega(ancho, alto, ruta, antes = {}) {
  const ctx = await nav.newContext({ viewport: { width: ancho, height: alto }, locale: 'es-MX' }); await ctx.route('https://login.capitaltorreon.com/**', r => r.abort()); await ctx.route(/isla\/2\/(gente\.json|mini\/)/, async r => { const x = await r.fetch().catch(() => null); if (!x) return r.abort(); r.fulfill({ response: x, headers: { ...x.headers(), 'access-control-allow-origin': '*' } }); });
  await ctx.route(/\/mundo\/js\/main\.js/, r => r.fulfill({ contentType: 'text/javascript', body: '' })); await ctx.addInitScript(a => { Object.defineProperty(navigator, 'webdriver', { get: () => false }); if (!sessionStorage.getItem('ya')) { sessionStorage.setItem('ya', '1'); for (const k in a) localStorage.setItem(k, a[k]); } }, antes);      // como una persona: a los robots el mundo los deja pasar
  const p = await ctx.newPage(); p.setDefaultTimeout(12000); p.nombre = 'puerta'; await p.goto(base + ruta); return p;
}
const invitado = p => p.locator('#invitado').click({ timeout: 12000 }), sobra = p => p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
try {
  const nuevo = async () => {
    const p = await llega(1280, 800, '/mundo/?hora=11'); await p.waitForURL(/\/\?sigue=/); dice(true, 'quien va directo al mundo sin haber aceptado, pasa por la portada'); await invitado(p); const c = p.locator('.p-elige .acepta input'); await c.waitFor(); await p.locator('#cuerpos button').first().click(); await foto(p, '01_casilla');
    dice(!(await c.isChecked()) && await p.locator('#entrar').getAttribute('aria-disabled') === 'true', 'la casilla llega sin palomear y el botón apagado'); await p.locator('#entrar').click({ force: true }); await p.locator('#entrar').focus(); await p.keyboard.press('Enter'); await p.locator('#cuerpos button').first().dblclick(); await p.waitForTimeout(500);
    dice(!mundo.test(p.url()) && await p.locator('.p-elige .acepta.falta').count() === 1 && !(await p.evaluate(() => localStorage.getItem('isla-acepto'))), 'ni con clic, ni con Enter, ni con doble toque: señala la casilla'); await foto(p, '02_falta');
    await c.check(); dice(await p.locator('#entrar').getAttribute('aria-disabled') === 'false', 'al palomearla se prende'); await p.locator('#entrar').click(); dice(await si(p.waitForURL(/\/mundo\/\?hora=11/)) && await p.evaluate(() => localStorage.getItem('isla-acepto')) === ACUERDO, 'entra a donde iba y queda apuntado qué aceptó');
    await p.goto(base + '/'); await invitado(p); await p.locator('.p-listo').waitFor(); dice(!(await p.locator('.acepta').nth(1).isVisible()), 'la siguiente vez ya no se le pregunta'); await p.locator('#entrar2').click(); dice(await si(p.waitForURL(mundo)), 'y entra de un toque'); await p.context().close();
  };
  const cambio = async () => { const p = await llega(390, 780, '/', { 'isla-yo': 'v56', 'isla-acepto': '2020-01-01' }); await invitado(p); const c = p.locator('.p-listo .acepta input'); await c.waitFor(); await foto(p, '03_cambio_celular'); await p.locator('#entrar2').click({ force: true }); await p.waitForTimeout(300); const no = !mundo.test(p.url()); await c.check(); await p.locator('#entrar2').click(); dice(no && await si(p.waitForURL(mundo)), 'si cambian los términos, se le vuelve a preguntar'); dice(true, 'en celular'); await p.context().close(); };
  const paginas = async () => { for (const r of ['privacidad', 'terminos']) for (const [w, n] of [[1280, 'compu'], [360, 'celular']]) { const p = await llega(w, 800, `/${r}/`); dice(await p.locator('h1').isVisible() && await sobra(p) <= 0, `/${r}/ se lee completa en ${n}`); await foto(p, `04_${r}_${n}`); await p.context().close(); } };
  const adios = async () => {
    const ana = await persona('Ana', 'v56', 'z=0&conui=1'); await ana.ctx.route('https://login.capitaltorreon.com/**', r => r.abort()); await ana.evaluate(() => mundo.ajustes.abre('privacidad')); await ana.getByRole('link', { name: 'Aviso de privacidad' }).waitFor(); await foto(ana, '05_ajustes'); await ana.getByRole('button', { name: 'Borrar todo lo mío' }).click();
    const va = ana.getByRole('button', { name: 'Borrar para siempre' }), n = ana.locator('[data-borra]'); dice(await va.isDisabled(), 'pide confirmar'); await n.fill('borra'); dice(await va.isDisabled(), 'y no se conforma con cualquier cosa'); await n.fill('borrar'); await foto(ana, '06_confirma'); const id = await ana.evaluate('mundo.capas.visitantes.p.yo.id'); await va.click();
    dice(await si(ana.waitForURL(u => u.pathname === '/')) && await si(ana.locator('#adios').waitFor()), 'se borra, vuelve a la portada y se lo dice'); await foto(ana, '07_adios');
    const queda = await ana.evaluate(async () => { const b = await new Promise((si, no) => { const p = indexedDB.open('isla-llavero', 1); p.onsuccess = () => si(p.result); p.onerror = no; p.onupgradeneeded = () => p.result.createObjectStore('cosas'); }), n = await new Promise(r => { const q = b.transaction('cosas').objectStore('cosas').count(); q.onsuccess = () => r(q.result); }); return { n, l: Object.keys(localStorage).filter(k => /^isla[-.]/.test(k) && !['isla-yo', 'isla-charla'].includes(k)) }; });
    dice(!queda.n && !queda.l.length, `en el navegador no queda ni una llave ni un recuerdo (${JSON.stringify(queda)})`); await ana.entra(); dice(await ana.evaluate('mundo.capas.visitantes.p.yo.id') !== id && await ana.evaluate('mundo.capas.visitantes.p.lista().length') === 0, 'si vuelve a entrar, es alguien nuevo');
  };
  await Promise.all([nuevo(), cambio()]); await Promise.all([paginas(), adios()]); await acaba();
} catch (err) { await acaba(err); }
