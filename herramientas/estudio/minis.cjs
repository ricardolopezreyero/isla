// RLR · Isla La Encantada — Ricardo López Reyero
// Genera web/mundo/modelos/gente/mini/<id>.webp (retrato de cada cuerpo) para el selector de avatar de la portada.
// Uso, desde la raíz del repo:   python3 -m http.server 8767 &   node herramientas/estudio/minis.cjs [p01,p07]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const raiz = path.resolve(__dirname, '../..'), dir = path.join(raiz, 'web/mundo/modelos/gente');
  const info = JSON.parse(fs.readFileSync(path.join(dir, 'gente.json'), 'utf8'));
  const solo = process.argv[2] ? process.argv[2].split(',') : null;
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--use-gl=angle', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 336, height: 504 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.log('error:', String(e).slice(0, 300)));
  await p.goto((process.env.BASE || 'http://localhost:8767') + '/herramientas/estudio/minis.html');
  await p.waitForFunction('window.__lista', null, { timeout: 60000 });
  fs.mkdirSync(path.join(dir, 'mini'), { recursive: true });
  for (const per of info.personas) {
    const id = per.archivo.split('.')[0];
    if (solo && !solo.includes(id)) continue;
    const url = await p.evaluate(([a, i]) => window.retrata(a, i), [per.archivo, per]);
    const datos = Buffer.from(url.split(',')[1], 'base64');
    fs.writeFileSync(path.join(dir, 'mini', id + '.webp'), datos);
    console.log(id, per.rol, per.sexo, (datos.length / 1024).toFixed(1) + ' KB');
  }
  await b.close();
})();
