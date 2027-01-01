// RLR · Isla La Encantada — Ricardo López Reyero
// Lo común de todas las pruebas: sirve web/ en un puerto libre, abre el mundo y espera a que esté listo.
//   ISLA_URL=https://… para probar otro sitio en vez de los archivos locales · ISLA_GPU=1 usa la gráfica del equipo
const http = require('http'), fs = require('fs'), path = require('path');
const _RLR = 'Ricardo López Reyero', WEB = path.resolve(__dirname, '../../web');
const TIPOS = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', wasm: 'application/wasm', svg: 'image/svg+xml', webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', glb: 'model/gltf-binary', ktx2: 'image/ktx2' };
function sirve() {
  return new Promise(listo => {
    const s = http.createServer((q, r) => {
      let f = path.join(WEB, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(WEB)) { r.writeHead(403); return r.end(); }
      if (f.endsWith('/')) f += 'index.html';
      if (f.endsWith('huellas.json') && !process.env.CON_ALACENA) { r.writeHead(200, { 'content-type': 'application/json' }); return r.end('null'); }      // en las pruebas nada se guarda en el aparato, salvo en la de la alacena
      fs.readFile(f, (e, d) => { const gz = !e && /\.(js|css|json|html|svg|wasm)$/.test(f);        // el texto va comprimido, como en el sitio publicado
        r.writeHead(e ? 404 : 200, { 'content-type': TIPOS[f.split('.').pop()] || 'application/octet-stream', 'cache-control': 'no-store', ...(gz ? { 'content-encoding': 'gzip' } : {}) }); r.end(e ? '' : gz ? require('zlib').gzipSync(d, { level: 5 }) : d); });
    }).listen(0, '127.0.0.1', () => listo(s));
  });
}
/** Un navegador listo: con ISLA_GPU=1, Chrome con la gráfica del equipo (en Linux, por Vulkan; ISLA_ANGLE para otra vía). */
function lanza(chrome = process.env.ISLA_CHROME) {
  let pw; try { pw = require('playwright'); } catch { pw = require('playwright-core'); }
  if (chrome) return pw.chromium.launch({ channel: 'chrome', args: chrome.split(' ') });       // en una computadora Linux con tarjeta: las opciones que la prenden
  return pw.chromium.launch(process.env.ISLA_GPU ? { channel: 'chrome', args: [`--use-angle=${process.env.ISLA_ANGLE || (process.platform === 'darwin' ? 'metal' : 'vulkan')}`, ...(process.platform === 'linux' ? ['--enable-features=Vulkan', '--ignore-gpu-blocklist'] : []), '--enable-gpu', '--disable-gpu-vsync', '--disable-frame-rate-limit', '--enable-precise-memory-info'] } : { args: ['--use-angle=swiftshader', '--use-gl=angle', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
}
/** El sitio del Avatar sólo le contesta a la isla publicada; en local se le pide desde aquí, para que en las pruebas también haya gente. AVATAR_DIR=<carpeta>: las personas que hace el Avatar se leen de esa carpeta en vez del sitio publicado (así se prueban antes de publicarlas); AVATAR_DIR=caido: como si no contestara. */
async function delAvatar(p) {
  const D = process.env.AVATAR_DIR, cors = { 'access-control-allow-origin': '*' };
  if (!D) { if (!process.env.ISLA_URL) await p.route('https://avatar.capitaltorreon.com/isla/**', async r => { try { const x = await r.fetch(); await r.fulfill({ response: x, headers: { ...x.headers(), ...cors } }); } catch { await r.abort().catch(() => {}); } }); return; }
  await p.route('https://avatar.capitaltorreon.com/isla/**', r => { const f = path.join(D, new URL(r.request().url()).pathname.replace(/^\/isla\/(2\/)?/, '')); if (D === 'caido') return r.abort(); if (!fs.existsSync(f)) return r.fulfill({ status: 404, headers: cors }); r.fulfill({ body: fs.readFileSync(f), headers: { ...cors, 'content-type': TIPOS[f.split('.').pop()] || 'application/octet-stream' } }); });
}
async function abre({ consulta = '', ancho = 1280, alto = 800, escala = 1, movil = false, tope = 240000, antes, pronto = false, ui = 0 } = {}) {
  tope *= +process.env.PACIENCIA || 1;                              // PACIENCIA=4: cuatro veces más tiempo para abrir, en una máquina ocupada
  const srv = process.env.ISLA_URL ? null : await sirve(), base = process.env.ISLA_URL || `http://127.0.0.1:${srv.address().port}`;
  const nav = await lanza();
  const ctx = await nav.newContext({ viewport: { width: ancho, height: alto }, deviceScaleFactor: escala, isMobile: movil, hasTouch: movil }), pagina = await ctx.newPage(), errores = [];
  pagina.on('pageerror', e => errores.push(String(e).slice(0, 300)));
  pagina.on('console', m => { if (m.type() === 'error' && !/favicon|api\/|avatar\.capitaltorreon/.test(m.text() + m.location().url)) errores.push((m.text() + (/Failed to load/.test(m.text()) ? ' ' + m.location().url : '')).slice(0, 300)); });
  await delAvatar(ctx); if (antes) await antes(pagina, ctx);
  const t0 = Date.now();
  await pagina.goto(`${base}/mundo/?ui=${ui}&${consulta}`);
  await pagina.waitForFunction('window.__listo || window.__error', null, { timeout: tope });
  const carga = (Date.now() - t0) / 1000; if (!pronto) await pagina.waitForFunction('window.__completo || window.__error', null, { timeout: tope });   // pronto: no esperar la segunda tanda
  return { nav, ctx, pagina, errores, carga, cierra: async () => { await nav.close(); srv?.close(); } };
}
module.exports = { abre, sirve, lanza, delAvatar, _RLR };
