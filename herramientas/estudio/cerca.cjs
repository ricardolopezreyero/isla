// RLR · Isla La Encantada — Ricardo López Reyero
// La misma gente de cerca (cara, ojos y perfil) en el estudio de la portada, para comparar antes y después de un cambio en el molde o en los modelos.
//   ISLA_GPU=1 AVATAR_DIR=<gente> node herramientas/estudio/cerca.cjs <hoja.jpg> v7100,h457,v51 [cara,ojos,perfil]
const fs = require('fs'), path = require('path'), { sirve, lanza, delAvatar } = require('../pruebas/navegador.cjs');
const _RLR = 'Ricardo López Reyero', VISTAS = { cara: { metros: 0.36, gira: -0.3 }, ojos: { metros: 0.17, gira: -0.16, baja: 0.062 }, frente: { metros: 0.36, gira: 0 }, perfil: { metros: 0.4, gira: -1.35 }, boca: { metros: 0.14, gira: -0.12, baja: 0.135 }, medio: { metros: 0.86, gira: -0.36 } };
(async () => {
  const [, , hoja = 'cerca.jpg', ids = 'v7100,h457', cuales = 'cara,ojos,perfil'] = process.argv, V = cuales.split(','), L = ids.split(',');
  const srv = await sirve(), nav = await lanza(), p = await nav.newPage({ viewport: { width: 520, height: 650 }, deviceScaleFactor: 2 }); p.setDefaultTimeout(90000); p.on('pageerror', e => console.log('error:', String(e).slice(0, 300))); p.on('console', m => /error|warn/.test(m.type()) && console.log(m.text().slice(0, 300)));
  await delAvatar(p); await p.route('**/minis.html', r => r.fulfill({ contentType: 'text/html', body: fs.readFileSync(path.join(__dirname, 'minis.html')) }));
  await p.goto(`http://127.0.0.1:${srv.address().port}/minis.html`); await p.waitForFunction('window.__lista', null, { timeout: 60000 });
  const u = await p.evaluate(async ([L, V]) => {
    const w = 520, h = 650, c = document.createElement('canvas'); c.width = w * V.length; c.height = h * L.length; const g = c.getContext('2d'); g.fillStyle = '#39424b'; g.fillRect(0, 0, c.width, c.height);
    for (const [j, id] of L.entries()) for (const [i, v] of V.entries()) { const im = new Image(); im.src = await retrata(id, { ancho: w, alto: h, calidadFoto: 0.97, ...v }); await im.decode(); g.drawImage(im, i * w, j * h); g.fillStyle = '#fff'; g.font = '20px sans-serif'; if (!i) g.fillText(id, 10, j * h + 26); }
    return c.toDataURL('image/jpeg', 0.92);
  }, [L, V.map(v => VISTAS[v])]);
  if (process.env.VE) console.log(JSON.stringify(await p.evaluate(process.env.VE)));
  fs.writeFileSync(hoja, Buffer.from(u.split(',')[1], 'base64')); await nav.close(); srv.close(); console.log(hoja);
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });
