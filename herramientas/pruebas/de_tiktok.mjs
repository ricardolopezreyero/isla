// RLR · Isla La Encantada — Ricardo López Reyero
// Quien llega de TikTok: entra como invitado sin toparse con Google, se le pregunta una vez, y a TikTok no se le avisa nada sin un «sí», ni desde /mundo/, ni con un código de invitación en la dirección.
//   node herramientas/pruebas/de_tiktok.mjs [carpeta de fotos]          (≈ 30 s; TikTok es de mentiras: no sale nada a internet)
import { escena } from './_visita.mjs';
const _RLR = 'Ricardo López Reyero', dir = process.argv[2] || '', { S, nav, dice, foto, acaba } = await escena(dir), base = S.base.replace('127.0.0.1', 'localhost');
const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/22F76 musical_ly_38.0 BytedanceWebview/d8a21c6', ANDROID = 'Mozilla/5.0 (Linux; Android 15; SM-A556E; wv) AppleWebKit/537.36 Chrome/130 Mobile Safari/537.36 trill_380 BytedanceWebview/d8a21c6';
const FALSO = `(() => { const t = window.ttq, dijo = JSON.parse(sessionStorage.getItem('tt') || '[]'), g = m => { dijo.push(m[0] === 'track' ? m[1] : m[0]); sessionStorage.setItem('tt', JSON.stringify(dijo)); }; for (const m of t.splice(0)) g(m); t.push = m => { g(m); return 1; }; })()`;
async function llega(ruta, ua, antes = {}, ancho = 390, alto = 780) {
  const ctx = await nav.newContext({ viewport: { width: ancho, height: alto }, userAgent: ua, locale: 'es-MX', hasTouch: ancho < 800 }), pidio = []; await ctx.route('https://login.capitaltorreon.com/**', r => r.abort()); await ctx.route(/isla\/2\/(gente\.json|mini\/)/, async r => { const x = await r.fetch().catch(() => null); if (!x) return r.abort(); r.fulfill({ response: x, headers: { ...x.headers(), 'access-control-allow-origin': '*' } }); });
  await ctx.route(/tiktok\.com/, r => { pidio.push(r.request().url()); r.fulfill({ contentType: 'text/javascript', body: FALSO }); }); await ctx.route(/\/mundo\/js\/main\.js/, r => r.fulfill({ contentType: 'text/javascript', body: '' }));
  await ctx.addInitScript(a => { Object.defineProperty(navigator, 'webdriver', { get: () => false }); if (!sessionStorage.getItem('ya')) { sessionStorage.setItem('ya', '1'); for (const k in a) localStorage.setItem(k, a[k]); } }, antes);
  const p = await ctx.newPage(); p.setDefaultTimeout(12000); p.nombre = 'llegada'; p.pidio = pidio; await p.goto(base + ruta); return p;
}
const dijo = p => p.evaluate(() => JSON.parse(sessionStorage.getItem('tt') || '[]')), AD = '/?utm_source=tiktok&utm_medium=paid&utm_campaign=isla-t1&utm_content=008&ttclid=E.C.P.prueba123', guarda = (p, k) => p.evaluate(x => localStorage.getItem(x), k);
const entra = async p => { await p.locator('.p-elige .acepta input').check(); await p.locator('#cuerpos button').first().click(); await p.locator('#entrar').click(); await p.waitForURL(/\/mundo\//); };
try {
  const si = async () => {
    const p = await llega(AD, IPHONE); await p.locator('.p-elige').waitFor(); dice(!(await p.locator('#puertaLogin').isVisible()), 'dentro de TikTok se va directo a escoger avatar, sin pasar por Google'); await foto(p, '1_llega');
    dice(await p.locator('#tt').isVisible() && !p.pidio.length, 'se le pregunta, y antes de contestar no se le pide nada a TikTok'); await p.locator('#tt [data-si="1"]').click(); await p.waitForFunction(() => /page/.test(sessionStorage.getItem('tt') || '')); await foto(p, '2_dijo_si'); await entra(p);
    dice((await dijo(p)).join() === 'page,CustomizeProduct,CompleteRegistration,StartTrial', `con su «sí»: visita, avatar y entrada (${await dijo(p)})`); const n = p.pidio.length; await p.reload(); await p.waitForTimeout(600); dice(p.pidio.length === n && !(await p.evaluate(() => !!window.ttq)), 'adentro de la isla no hay nada de TikTok');
    await p.goto(base + AD); await p.locator('.p-listo').waitFor(); await p.waitForTimeout(400); dice(!(await p.locator('#tt').isVisible()), 'la siguiente vez ya no se le pregunta'); await p.locator('#entrar2').click(); await p.waitForURL(/\/mundo\//); dice((await dijo(p)).filter(x => x === 'StartTrial').length === 1, 'y no se cuenta dos veces'); await p.context().close();
  };
  const no = async () => { const p = await llega(AD, ANDROID); await p.locator('#tt [data-si=""]').click(); await entra(p); dice(!p.pidio.length && !/ttclid/.test(await guarda(p, 'isla-campana')) && /utm_content=008/.test(await guarda(p, 'isla-campana')), 'con un «no»: entra igual, a TikTok no se le avisa y no se guarda su clic'); await p.context().close(); };
  const otros = async () => {
    const a = await llega('/', undefined, {}, 1280, 800); await a.locator('.p-entrar').waitFor(); await a.waitForTimeout(500); dice(!(await a.locator('#tt').isVisible()) && await a.evaluate(() => document.getElementById('puerta').dataset.paso) === 'entrar' && !a.pidio.length, 'quien llega por su cuenta ve la entrada de siempre, sin pregunta'); await a.context().close();
    const b = await llega('/?de=ABCDE12&ttclid=x1', IPHONE, { 'isla-tiktok': 'si' }); await b.locator('.p-elige').waitFor(); await b.waitForTimeout(700); dice(!b.pidio.length, 'con un código de invitación en la dirección, el píxel no se prende'); await b.context().close();
    const c = await llega(AD + '&avatar=v56', undefined, { 'isla-tiktok': 'si' }, 1280, 800); await c.waitForTimeout(900); dice(!/avatar/.test(c.url()) && c.pidio.length === 1, 'al llegar a su navegador con el avatar puesto, se quita de la dirección antes de avisar'); await c.context().close();
  };
  const lugar = async () => { for (const [ua, n, t] of [[IPHONE, 'iphone', 'Copiar la liga'], [ANDROID, 'android', 'Abrir en mi navegador']]) { const p = await llega('/terminos/', ua, { 'isla-yo': 'v56', 'isla-campana': 'utm_source=tiktok&utm_campaign=isla-t1' });
    await p.evaluate(async () => { history.replaceState(null, '', '/mundo/?lugar=1'); (await import('/mundo/js/interfaz/guarda_lugar.js')).montaGuardaLugar(document.body); }); const b = p.locator('.guarda-lugar .va'); await b.waitFor(); await foto(p, '3_lugar_' + n); const h = n === 'android' ? await b.getAttribute('href') : ''; dice(await b.textContent() === t && (!h || /^intent:\/\/.*utm_campaign=isla-t1&avatar=v56#Intent/.test(h)), `«Guarda tu lugar» en ${n}`); await p.context().close(); } };
  await Promise.all([si(), no()]); await Promise.all([otros(), lugar()]); await acaba();
} catch (err) { await acaba(err); }
