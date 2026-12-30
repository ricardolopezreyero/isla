// RLR · Isla La Encantada — Ricardo López Reyero
// Estudio de retratos: cada cuerpo de la isla con el mismo motor, tono y molde del mundo, siempre con la misma luz. Para comparar antes y después.
//   ISLA_GPU=1 node herramientas/pruebas/retratos.cjs <carpeta> "p01,p02" "cara,perfil,cuerpo" [ancho] [alto]
//   GENTE_SALIDA=<carpeta>: toma de ahí los pNN.glb recién hechos, sin tocar los del mundo
//   vistas: cara · tres (tres cuartos) · perfil · torso · cuerpo · lado · espalda · piernas · sentado · cintura (sentado, de cerca) · pretina (de pie, de cerca) · escote      Hoja: hoja.html en la misma carpeta
const fs = require('fs'), path = require('path'), { sirve, lanza, delAvatar } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const [, , dir = 'retratos', ids, vistas = 'cara,cuerpo', w = '520', h = '650'] = process.argv; fs.mkdirSync(dir, { recursive: true });
  const srv = await sirve(), nav = await lanza(), p = await nav.newPage(); p.on('pageerror', e => console.log('error', String(e).slice(0, 300))); p.on('console', m => m.type() === 'error' && console.log(m.text().slice(0, 300)));
  await delAvatar(p);
  await p.route('**/retratos.html', r => r.fulfill({ contentType: 'text/html', body: fs.readFileSync(path.join(__dirname, 'retratos.html')) }));
  const otra = process.env.GENTE_SALIDA; if (otra) await p.route('**/modelos/gente/p*.glb', r => { const f = path.join(otra, path.basename(new URL(r.request().url()).pathname)); return fs.existsSync(f) ? r.fulfill({ contentType: 'model/gltf-binary', body: fs.readFileSync(f) }) : r.continue(); });
  await p.goto(`http://127.0.0.1:${srv.address().port}/retratos.html`); await p.waitForFunction('window.__lista');
  const todos = ids && ids !== 'todos' ? ids.split(',') : Array.from({ length: 36 }, (_, i) => 'p' + String(i + 1).padStart(2, '0'));
  for (const id of todos) { const s = await p.evaluate(([i, v, a, b]) => retrata(i, v, a, b), [id, vistas.split(','), +w, +h]); for (const v in s) fs.writeFileSync(path.join(dir, `${id}_${v}.png`), Buffer.from(s[v].split(',')[1], 'base64')); }
  await nav.close(); srv.close(); console.log('listos en', dir);
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });
