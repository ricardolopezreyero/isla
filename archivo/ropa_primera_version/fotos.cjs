// RLR · Isla La Encantada — Ricardo López Reyero
// Las fotos de la tienda: cada prenda sola, de frente y de espalda, en web/mundo/fotos/r_<id>.webp (480 × 360). Sólo toma las que faltan.
//   node herramientas/ropa/fotos.cjs [--todas] [--en carpeta] [texto que lleve el id…]        (≈ 1 s cada una; luego: node herramientas/precios.mjs)
const { lanza } = require('../pruebas/navegador.cjs'), http = require('http'), fs = require('fs'), path = require('path');
const RAIZ = path.resolve(__dirname, '../../web/mundo'), TIPO = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.webp': 'image/webp', '.glb': 'model/gltf-binary', '.wasm': 'application/wasm' }, NAVES = 3;
(async () => {
  const a = process.argv.slice(2), todas = a.includes('--todas'), en = a.includes('--en') ? a[a.indexOf('--en') + 1] : path.join(RAIZ, 'fotos'), pide = a.filter((x, i) => !x.startsWith('--') && a[i - 1] !== '--en'); fs.mkdirSync(en, { recursive: true });
  const s = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u === '/' ? path.join(__dirname, 'estudio.html') : path.join(RAIZ, u); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': TIPO[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0), n = await lanza(); let cola = null, listas = 0, peso = 0;
  const nave = async () => {
    const p = await n.newPage({ viewport: { width: 64, height: 48 } }); p.on('console', m => { if (['error', 'warning'].includes(m.type()) && !/GPU stall/.test(m.text())) console.log(m.text().slice(0, 400)); }); p.on('pageerror', e => console.log('✗', e.message)); await p.goto(`http://localhost:${s.address().port}/`); await p.waitForFunction('window.listo', null, { timeout: 60000 });
    cola ||= (await p.evaluate(() => window.ids())).filter(id => (!pide.length || pide.some(x => id.includes(x))) && (todas || !fs.existsSync(path.join(en, `r_${id}.webp`))));
    for (let id; (id = cola.shift());) { const b = Buffer.from((await p.evaluate(i => window.retrata(i), id)).split(',')[1], 'base64'); fs.writeFileSync(path.join(en, `r_${id}.webp`), b); listas++; peso += b.length; } await p.close();
  };
  await Promise.all(Array.from({ length: NAVES }, nave)); await n.close(); s.close(); console.log(`✓ ${listas} fotos · ${Math.round(peso / 1024)} KB`);
})().catch(e => { console.error(e); process.exit(1); });
