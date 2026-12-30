// RLR · Isla La Encantada — Ricardo López Reyero
// La foto de cada mujer del Avatar para el selector de la portada: escribe <AVATAR_DIR>/mini/<id>.webp, que se publica allá (no en la isla).
//   ISLA_GPU=1 AVATAR_DIR=<carpeta con gente.json> node herramientas/estudio/minis.cjs [v57,v58]        (sin ids: a todas)
const fs = require('fs'), path = require('path'), { sirve, lanza, delAvatar } = require('../pruebas/navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const dir = path.join(process.env.AVATAR_DIR, 'mini'), solo = process.argv[2]?.split(','); fs.mkdirSync(dir, { recursive: true });
  const srv = await sirve(), nav = await lanza(), p = await nav.newPage({ viewport: { width: 336, height: 504 }, deviceScaleFactor: 1 }); p.on('pageerror', e => console.log('error:', String(e).slice(0, 300)));
  await delAvatar(p); await p.route('**/minis.html', r => r.fulfill({ contentType: 'text/html', body: fs.readFileSync(path.join(__dirname, 'minis.html')) }));
  await p.goto(`http://127.0.0.1:${srv.address().port}/minis.html`); await p.waitForFunction('window.__lista', null, { timeout: 60000 });
  const todas = solo || await p.evaluate(() => quienes()); await p.evaluate(i => retrata(i), todas[0]);      // la primera sale en blanco mientras se preparan los materiales: se repite
  let n = 0; for (const id of todas) { const u = await p.evaluate(i => retrata(i), id); fs.writeFileSync(path.join(dir, id + '.webp'), Buffer.from(u.split(',')[1], 'base64')); n++; }
  await nav.close(); srv.close(); console.log(n, 'fotos en', dir);
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });
