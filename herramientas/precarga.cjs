// RLR · Isla La Encantada — Ricardo López Reyero
// Anota qué archivos necesita el mundo para poder caminar → web/mundo/datos/precarga.json
// La portada los baja en segundo plano mientras eliges avatar, así «Entrar a la isla» es casi inmediato.
// Correr después de agregar capas, modelos o cuerpos:   (cd web && python3 -m http.server 8765 &)   node herramientas/precarga.cjs
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const _RLR = 'Ricardo López Reyero', BASE = process.env.BASE || 'http://localhost:8765';
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--use-gl=angle', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 480, height: 270 } });
  const vistos = new Map(); let listo = false;
  p.on('response', async r => {
    if (listo || r.status() !== 200 || !r.url().startsWith(BASE)) return;
    const u = r.url().slice(BASE.length).split('#')[0];
    if (/^\/mundo\/\?|^\/mundo\/$|favicon|precarga\.json/.test(u) || vistos.has(u)) return;
    vistos.set(u, 0);
    try { vistos.set(u, (await r.body()).length); } catch { /* se queda en 0 */ }
  });
  await p.goto(BASE + '/mundo/?captura=1&calidad=alta');
  await p.waitForFunction('window.__listo || window.__error', null, { timeout: 300000 });
  await p.waitForTimeout(8000); listo = true;                       // incluye los primeros cuerpos de la llegada
  await b.close();
  // primero el código (chico y bloquea a lo demás), luego lo pesado
  const orden = ([u, n]) => (/\.(js|css|json)$/.test(u) ? 0 : 1e9) - n;
  const archivos = [...vistos].sort((x, y) => orden(x) - orden(y));
  const total = archivos.reduce((s, [, n]) => s + n, 0);
  fs.writeFileSync(path.resolve(__dirname, '../web/mundo/datos/precarga.json'), JSON.stringify({ total, archivos }) + '\n');
  console.log(archivos.length, 'archivos', (total / 1e6).toFixed(1), 'MB');
})();
