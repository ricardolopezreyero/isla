// RLR · Isla La Encantada — Ricardo López Reyero
// Quien llega volando entra antes: lo que puede esperar (nucleo/despues.js) no se pide hasta que está lo demás, llega durante el vuelo y no traba la imagen.
//   ISLA_GPU=1 node herramientas/pruebas/despues.cjs [carpeta] [parámetros, ej. calidad=baja]        (≈ 50 s, internet de 12 megas)        ISLA_URL=https://… contra la publicada
const { sirve, lanza, delAvatar } = require('./navegador.cjs'), fs = require('fs'), path = require('path');
const _RLR = 'Ricardo López Reyero', dir = process.argv[2] || '/tmp/despues', mas = process.argv[3] || ''; fs.mkdirSync(dir, { recursive: true });
const DESPUES = new RegExp(/DESPUES = \/(.+)\/;/.exec(fs.readFileSync(path.resolve(__dirname, '../../web/mundo/js/nucleo/despues.js'), 'utf8'))[1]);
(async () => {
  let mal = 0; const ve = (si, que) => { console.log(si ? '✓' : '✗', que); if (!si) mal++; };
  const srv = process.env.ISLA_URL ? null : await sirve(), base = process.env.ISLA_URL || `http://localhost:${srv.address().port}`, nav = await lanza(), errores = [], pedidos = [];
  const c = await nav.newContext({ viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  if (srv) await delAvatar(c); await c.addInitScript(() => { Object.defineProperty(navigator, 'webdriver', { get: () => false }); localStorage.setItem('isla-acepto', '2027-01-02'); localStorage.setItem('isla-yo', 'v7217'); window.__largos = []; let a = 0; const m = t => { if (window.__listo) { if (a && t - a > 70) window.__largos.push([Math.round(t - window.__abre), Math.round(t - a)]); window.__abre ||= t; a = t; } requestAnimationFrame(m); }; requestAnimationFrame(m); });
  const p = await c.newPage(), s = await c.newCDPSession(p); p.on('pageerror', e => errores.push(String(e).slice(0, 200))); p.on('console', m => m.type() === 'error' && !/Failed to load resource|WebSocket/.test(m.text()) && errores.push(m.text().slice(0, 200)));
  await s.send('Network.enable'); await s.send('Network.emulateNetworkConditions', { offline: false, latency: 60, downloadThroughput: 1.5e6, uploadThroughput: 5e5 });
  const t0 = Date.now(), de = new Map(); let bajo = 0, vuela = true; s.on('Network.requestWillBeSent', e => de.set(e.requestId, [e.request.url.split('?')[0], Date.now() - t0])); s.on('Network.loadingFinished', e => { const x = de.get(e.requestId); if (x) { if (vuela) bajo += e.encodedDataLength; pedidos.push([...x, Date.now() - t0, e.encodedDataLength]); } });
  await p.goto(`${base}/mundo/?sinalacena=1${mas ? '&' + mas : ''}`); await p.waitForFunction('window.__listo', null, { timeout: 90000 }); const abre = Date.now() - t0; vuela = false;
  console.log('abre a los', (abre / 1000).toFixed(1), 's con', (bajo / 1e6).toFixed(1), 'MB'); const foto = n => p.screenshot({ path: `${dir}/${n}.jpg`, type: 'jpeg', quality: 88 });
  const antes = pedidos.filter(x => x[2] < abre - 3000 && DESPUES.test(x[0])); ve(!antes.length, 'lo que puede esperar, esperó ' + antes.map(x => x[0].split('/').pop()).join(' '));
  for (let i = 1; i <= 5; i++) { await p.waitForTimeout(1400); await foto('v' + i); }
  await p.waitForFunction('!mundo.entrada?.viva && performance.now() - window.__abre > 11500', null, { timeout: 30000 }); await foto('llega'); const n = pedidos.filter(x => DESPUES.test(x[0]) && !/fino/.test(x[0]));
  ve(n.length > 12, `al aterrizar ya llegaron ${n.length} (el último, ${((Math.max(...n.map(x => x[2])) - abre) / 1000).toFixed(1)} s después de abrir)`);
  console.log('cuadros de más de 70 ms desde que abrió:', JSON.stringify(await p.evaluate('__largos'))); await p.waitForFunction('window.__completo', null, { timeout: 60000 }); await foto('completo');
  ve(!errores.length, 'sin errores ' + errores.join(' | ')); await nav.close(); srv?.close(); process.exit(mal ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });
