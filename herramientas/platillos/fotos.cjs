// RLR · Isla La Encantada — Ricardo López Reyero
// Fotos de los platillos con su material de verdad (sin abrir el mundo). Para verlos juntos, en grande o a la altura de quien está sentado.
//   node herramientas/platillos/fotos.cjs hoja.png "platos=burger_wagyu.0,burger_wagyu.1&col=5"      (lo que acepta vitrina.html)
//   varias fotos en un solo navegador: … a.png "…" b.png "…"
const http = require('http'), fs = require('fs'), path = require('path'), { lanza } = require('../pruebas/navegador.cjs');
const _RLR = 'Ricardo López Reyero', WEB = path.resolve(__dirname, '../../web'), T = { js: 'text/javascript', html: 'text/html; charset=utf-8', glb: 'model/gltf-binary', webp: 'image/webp', json: 'application/json', ktx2: 'image/ktx2', wasm: 'application/wasm' };
(async () => {
  const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u === '/vitrina' ? path.join(__dirname, 'vitrina.html') : path.join(WEB, u); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': T[f.split('.').pop()] || 'application/octet-stream', 'cache-control': 'no-store' }); r.end(e ? '' : d); }); });
  await new Promise(l => srv.listen(0, '127.0.0.1', l)); const nav = await lanza(), a = process.argv.slice(2);
  try {
    for (let i = 0; i < a.length; i += 2) {
      const p = await nav.newPage({ viewport: { width: 1200, height: 900 } }); p.on('pageerror', e => console.log('✗', String(e).slice(0, 400))); p.on('console', m => { if (['error', 'warning'].includes(m.type()) && !/GPU stall|swiftshader/i.test(m.text())) console.log('·', m.text().slice(0, 600)); });
      await p.goto(`http://127.0.0.1:${srv.address().port}/vitrina?${a[i + 1]}`); await p.waitForFunction('window.__listo', null, { timeout: 180000 }); const c = await p.$('canvas'), b = await c.boundingBox(); await p.setViewportSize({ width: Math.ceil(b.width), height: Math.ceil(b.height) }); await p.screenshot({ path: a[i] }); await p.close(); console.log('✓', a[i]);
    }
  } finally { await nav.close(); srv.close(); }
})().catch(e => { console.error(e); process.exit(1); });
