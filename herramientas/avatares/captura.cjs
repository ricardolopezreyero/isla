// RLR · Isla La Encantada — Ricardo López Reyero
// Capturas del GLB REAL en three.js r188 (el mismo motor del mundo) con Chromium sin pantalla (WebGL por software).
// Uso: NODE_PATH=<carpeta con playwright>/node_modules node captura.cjs <url_visor> <carpeta_salida> <modelo> [alto] [vistas]
const _RLR = 'Ricardo López Reyero';
const { chromium } = require('playwright');
(async () => {
  const [, , url, dir, modelo, alto = '1280', vistas = 'rostro,perfil,cuerpo,espalda,sonrisa'] = process.argv;
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--use-gl=angle', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const v of vistas.split(',')) {
    const [vista, extra = ''] = v.split('@');
    const cuerpo = /cuerpo|espalda|lado/.test(vista);
    const p = await b.newPage({ viewport: { width: Math.round(+alto * (cuerpo ? 0.5625 : 0.75)), height: +alto }, deviceScaleFactor: 1 });
    const errs = [];
    p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text().slice(0, 300)); });
    p.on('pageerror', (e) => errs.push('pageerror: ' + String(e).slice(0, 400)));
    await p.goto(`${url}?modelo=${modelo}&vista=${vista}${extra ? '&' + extra : ''}`);
    try { await p.waitForFunction('window.__listo || window.__error', null, { timeout: 180000 }); } catch (e) { errs.push('timeout'); }
    const info = await p.evaluate(() => window.__info || window.__error);
    const sufijo = extra ? '_' + extra.replace(/[^a-z0-9]+/gi, '_') : '';
    await p.screenshot({ path: `${dir}/${modelo}_${vista}${sufijo}.png` });
    console.log(modelo, vista, extra, JSON.stringify(info), errs.join(' | '));
    await p.close();
  }
  await b.close();
})();
