// RLR · Isla La Encantada — Ricardo López Reyero
// El camino completo de quien llega de un anuncio de TikTok, en un celular emulado con internet de 12 megas: cuánto tarda cada paso y cómo se ve. Un celular emulado no es un celular.
//   ISLA_GPU=1 node herramientas/pruebas/recorrido.cjs <carpeta> [más parámetros, ej. utm_content=mar]        (≈ 50 s en la Mac)     ISLA_URL=https://… contra la publicada
const { sirve, lanza, delAvatar } = require('./navegador.cjs'), fs = require('fs');
const _RLR = 'Ricardo López Reyero', dir = process.argv[2] || '/tmp/recorrido', mas = process.argv[3] || ''; fs.mkdirSync(dir, { recursive: true });
(async () => {
  const srv = process.env.ISLA_URL ? null : await sirve(), base = process.env.ISLA_URL || `http://localhost:${srv.address().port}`, nav = await lanza(), errores = [];
  const c = await nav.newContext({ viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, locale: 'es-MX', userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/22F76 musical_ly_38.0 BytedanceWebview/d8a21c6' });
  if (srv) await delAvatar(c); await c.route(/tiktok\.com|googletagmanager|google-analytics/, r => r.abort()); await c.addInitScript(() => Object.defineProperty(navigator, 'webdriver', { get: () => false }));
  const p = await c.newPage(); p.on('pageerror', e => errores.push(String(e).slice(0, 200))); const s = await c.newCDPSession(p); await s.send('Network.emulateNetworkConditions', { offline: false, latency: 60, downloadThroughput: 1.5e6, uploadThroughput: 5e5 });
  const t0 = Date.now(), t = () => ((Date.now() - t0) / 1000).toFixed(1), foto = n => p.screenshot({ path: `${dir}/${n}.jpg`, type: 'jpeg', quality: 85 });
  await p.goto(`${base}/?utm_source=tiktok&utm_campaign=prueba${mas ? '&' + mas : ''}`); await p.locator('#cuerpos button').first().waitFor(); console.log('avatares a la vista', t(), 's');
  for (let i = 1; i < 40; i++) { const h = await p.evaluate(() => document.querySelector('#estudio').className + ' · ' + document.querySelector('#estudio p').textContent); if (i <= 12 || /hecho/.test(h)) { await foto('a' + String(i).padStart(2, '0')); console.log(t(), h); } if (/hecho|foto/.test(h)) break; await p.waitForTimeout(250); }
  await p.locator('.p-elige .acepta input').check(); await foto('b_listo'); console.log('toca «Entrar»', t(), 's ·', await p.locator('.p-elige .avance').textContent()); const t1 = Date.now(); await p.locator('#entrar').click(); await p.waitForURL(/\/mundo\//); await p.waitForTimeout(3500); await foto('c_carga');
  await p.waitForFunction('window.__listo', null, { timeout: 90000 }); console.log('isla abierta', t(), 's · esperó', ((Date.now() - t1) / 1000).toFixed(1), 's'); await p.waitForTimeout(2500); await foto('d_vuelo'); await p.touchscreen.tap(200, 300); await p.waitForTimeout(5000); await foto('e_muelle');
  console.log('calidad', await p.evaluate('mundo.calidad.nombre'), errores.length ? '✗ ' + errores.join(' | ') : '· sin errores'); await nav.close(); srv?.close(); process.exit(0);
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });
