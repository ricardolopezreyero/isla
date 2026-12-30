// RLR · Isla La Encantada — Ricardo López Reyero
// Estudio de gestos: cada gesto de gente/gestos.js en una persona de verdad, a dos tiempos, para verlos todos juntos de un vistazo.
//   node herramientas/pruebas/gestos.cjs <carpeta> [filtro: parte del nombre, o varios con coma] [persona, su acompañante] [ángulo]
const fs = require('fs'), path = require('path'), { sirve, lanza, delAvatar } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const [, , dir = 'gestos', filtro = '', ids = 'v51,v52', ang = '28'] = process.argv; fs.mkdirSync(dir, { recursive: true });
  const srv = await sirve(), nav = await lanza(), p = await nav.newPage({ viewport: { width: 1520, height: 900 } }); let errores = 0; p.on('pageerror', e => { errores++; console.log('error', String(e).slice(0, 400)); }); p.on('console', m => m.type() === 'error' && !/favicon/.test(m.text() + m.location().url) && (errores++, console.log(m.text().slice(0, 400))));
  await delAvatar(p);
  await p.route('**/gestos.html', r => r.fulfill({ contentType: 'text/html', body: fs.readFileSync(path.join(__dirname, 'gestos.html')) }));
  await p.goto(`http://127.0.0.1:${srv.address().port}/gestos.html`); await p.waitForFunction('window.__lista', null, { timeout: 60000 });
  const f = filtro.split(',').filter(Boolean), todos = (await p.evaluate('nombres')).filter(n => !f.length || f.some(x => n.includes(x)));
  const { sal, malos } = await p.evaluate(([n, op]) => hoja(n, op), [todos, { ids: ids.split(','), ang: +ang }]);
  // y una hoja con todos
  const POR = 15; for (let k = 0; k * POR < sal.length; k++) {
    await p.setContent(`<body style="margin:0;background:#fff;width:1520px;display:flex;flex-wrap:wrap;gap:4px;align-items:flex-start">${sal.slice(k * POR, k * POR + POR).map(([, u]) => `<img src="${u}" style="width:300px">`).join('')}</body>`); await p.locator('body').screenshot({ path: path.join(dir, `hoja_${k + 1}.png`) });
  }
  await nav.close(); srv.close(); console.log(`${sal.length} gestos en ${dir}`, malos.length ? 'ROTOS: ' + malos : '', errores ? errores + ' errores' : 'sin errores'); process.exit(malos.length || errores ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 900)); process.exit(1); });
