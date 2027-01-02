// RLR · Isla La Encantada — Ricardo López Reyero
// Fotos de la ropa puesta, sin abrir toda la isla.   node herramientas/ropa/mira.cjs <foto.png> '<[{"id":"v56","puesto":{"arriba":"…"},"x":0,"giro":0}]>' ['{"alto":1,"lejos":9}'] [ancho] [alto]
const { delAvatar, lanza } = require('../pruebas/navegador.cjs'), http = require('http'), fs = require('fs'), path = require('path');
const RAIZ = path.resolve(process.env.RAIZ || path.join(__dirname, '../../web/mundo')), TIPO = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.webp': 'image/webp', '.glb': 'model/gltf-binary', '.wasm': 'application/wasm' };
(async () => {
  const [, , foto, quienes, op = '{}', an = 1600, al = 900] = process.argv;
  const s = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u === '/' ? path.join(__dirname, 'probador.html') : path.join(RAIZ, u); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': TIPO[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
  const n = await lanza(), c = await n.newContext({ viewport: { width: +an, height: +al } }), p = await c.newPage(); p.on('console', m => { if (['error', 'warning'].includes(m.type())) console.log(m.text().slice(0, 600)); }); p.on('pageerror', e => console.log('✗', e.message));
  await delAvatar(c); await p.goto(`http://localhost:${s.address().port}/?an=${an}&al=${al}`); await p.waitForFunction('window.listo', null, { timeout: 60000 }); console.log(await p.evaluate(([a, b]) => window.viste(a, b), [JSON.parse(quienes), JSON.parse(op)])); await p.screenshot({ path: foto, timeout: 120000 }); await n.close(); s.close();
})().catch(e => { console.error(e); process.exit(1); });
