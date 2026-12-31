// RLR · Isla La Encantada — Ricardo López Reyero
// Las fotos grandes de los avatares para el selector de la portada, tomadas en el mismo estudio donde se ven en 3D (web/estudio.js) → web/img/gente/<id>.webp
//   ISLA_GPU=1 node herramientas/estudio/minis.cjs [v57,v58]        (sin ids: a todos los que se pueden escoger)      CARPETA=<otra> para sólo probar
// Cuando el Avatar estrene personas se corre otra vez; mientras no tengan foto aquí, la portada usa la que trae el Avatar.
const fs = require('fs'), path = require('path'), { sirve, lanza, delAvatar } = require('../pruebas/navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const dir = process.env.CARPETA || path.resolve(__dirname, '../../web/img/gente'), solo = process.argv[2]?.split(','); fs.mkdirSync(dir, { recursive: true });
  const srv = await sirve(), nav = await lanza(), p = await nav.newPage({ viewport: { width: 480, height: 720 }, deviceScaleFactor: 2 }); p.setDefaultTimeout(90000); p.on('pageerror', e => console.log('error:', String(e).slice(0, 300))); p.on('console', m => m.type() === 'error' && console.log(m.text().slice(0, 300)));
  await delAvatar(p); await p.route('**/minis.html', r => r.fulfill({ contentType: 'text/html', body: fs.readFileSync(path.join(__dirname, 'minis.html')) }));
  await p.goto(`http://127.0.0.1:${srv.address().port}/minis.html`); await p.waitForFunction('window.__lista', null, { timeout: 60000 });
  const todas = solo || await p.evaluate(() => quienes()); let n = 0;
  for (const id of todas) { const u = await p.evaluate(i => retrata(i), id); fs.writeFileSync(path.join(dir, id + '.webp'), Buffer.from(u.split(',')[1], 'base64')); n++; }
  await nav.close(); srv.close(); console.log(n, 'fotos en', dir);
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });
