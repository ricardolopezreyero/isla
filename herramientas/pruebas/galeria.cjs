// RLR · Isla La Encantada — Ricardo López Reyero
// La galería (/galeria): que estén todas las fotos, y que filtrar, abrir, pasar, automático y cerrar funcionen en computadora y en celular (emulado).
//   node herramientas/pruebas/galeria.cjs [carpeta para fotos]            (segundos)
const fs = require('fs'), path = require('path'), { sirve, lanza } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', RAIZ = path.resolve(__dirname, '../..'), DIR = process.argv[2], lista = JSON.parse(fs.readFileSync(path.join(RAIZ, 'data/galeria.json'))).fotos;
let mal = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); };
(async () => {
  const hay = JSON.parse(fs.readFileSync(path.join(RAIZ, 'web/galeria/fotos.json'))).fotos, cuenta = f => hay.filter(f).length;
  dice(hay.length === lista.length && hay.every((f, i) => f.id === lista[i].id && f.titulo === lista[i].titulo && f.dice === lista[i].dice && ['', '.m'].every(x => fs.existsSync(path.join(RAIZ, `web/galeria/fotos/${f.id}${x}.webp`)))), `están las ${lista.length} fotos de data/galeria.json, con su texto y su tamaño chico (${hay.length})`);
  dice(['mujer', 'hombre'].every(t => ['isla', 'estudio'].every(d => cuenta(f => f.tema === t && f.donde === d) === 5)), '10 de mujeres y 10 de hombres: 5 en la isla y 5 solos cada quien');
  dice(hay.every(f => !f.unreal || ['.u', '.u.m'].every(x => fs.existsSync(path.join(RAIZ, `web/galeria/fotos/${f.id}${x}.webp`)))), `${cuenta(f => f.unreal)} fotos con sus dos versiones, la de la isla y la de Unreal`);
  const srv = await sirve(), url = `http://127.0.0.1:${srv.address().port}/galeria/`, nav = await lanza(), errores = [];
  for (const [que, op] of [['computadora', { viewport: { width: 1440, height: 900 } }], ['celular (emulado)', { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true }]]) {
    const p = await (await nav.newContext(op)).newPage(); p.on('pageerror', e => errores.push(String(e))); p.on('console', m => m.type() === 'error' && errores.push(m.text()));
    const foto = n => DIR && p.screenshot({ path: path.join(DIR, `${op.isMobile ? 'cel' : 'pc'}-${n}.png`) }), muro = () => p.locator('#muro a').count(), cual = () => p.evaluate(() => document.getElementById('cual').textContent), ve = () => p.waitForFunction(() => document.querySelector('#lienzo img.ya'), null, { timeout: 15000 });
    await p.goto(url); await p.waitForFunction(() => [...document.querySelectorAll('#muro img')].slice(0, 4).every(m => m.complete && m.naturalWidth)); await foto('muro');
    dice(await muro() === hay.length && await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${que}: se ven todas y nada se sale de la pantalla`);
    await p.getByRole('button', { name: /^Mujeres/ }).click(); const m1 = await muro(); await p.getByRole('button', { name: /^En la isla/ }).click(); const m2 = await muro(); await p.waitForTimeout(400); await foto('mujeres');
    await p.getByRole('button', { name: /^Hombres/ }).click(); await p.getByRole('button', { name: /^Solos/ }).click(); const h = await muro(); await p.getByRole('button', { name: /^La isla/ }).click();
    dice(m1 === 10 && m2 === 5 && h === 5 && await muro() === cuenta(f => f.tema === 'isla'), `${que}: los filtros dejan lo que dicen`);
    await p.locator('#muro a').first().click(); await ve(); const n = cuenta(f => f.tema === 'isla'), a = await cual(); await p.waitForTimeout(500); await foto('grande');
    if (op.isMobile) await p.locator('#sigue').tap(); else await p.keyboard.press('ArrowRight'); const b = await cual(); await p.locator('#antes').click(); await p.locator('#antes').click(); const c = await cual(); await p.locator('#sigue').click();
    dice(a === `1 de ${n}` && b === `2 de ${n}` && c === `${n} de ${n}`, `${que}: abre, avanza, regresa y da la vuelta`);
    await p.locator('#auto').click(); await p.waitForFunction(x => document.getElementById('cual').textContent === x, `2 de ${n}`, { timeout: 15000 }); await p.locator('#auto').click(); const q = await cual(); await p.waitForTimeout(6000);
    dice(await cual() === q, `${que}: el automático pasa solo, y en pausa se queda`);
    if (hay.find(f => f.tema === 'isla' && f.unreal)) { const src = () => p.evaluate(() => document.querySelector('#lienzo img:last-child').getAttribute('src')); await p.locator('#como2 button').nth(1).click(); await ve(); const u = await src(); await p.waitForTimeout(700); await foto('unreal'); await p.locator('#como2 button').nth(0).click(); await ve(); dice(/\.u\.webp$/.test(u) && !/\.u\./.test(await src()) && await cual() === q, `${que}: cambia entre la isla y Unreal sin moverse de foto`); await p.waitForTimeout(600); }
    if (op.isMobile) await p.locator('#cierra').tap(); else await p.keyboard.press('Escape'); await p.waitForFunction(() => !document.getElementById('visor').open); const uno = !p.url().includes('#');
    await p.locator('#muro a').nth(2).click(); await ve(); await p.goBack(); await p.waitForFunction(() => !document.getElementById('visor').open);
    dice(uno && p.url().includes('ver=isla'), `${que}: cierra con ✕ o Esc y con «atrás», y se queda donde ibas`);
    await p.goto(url + '#' + hay[hay.length - 1].id); await p.reload(); await ve(); dice(await cual() === `${hay.length} de ${hay.length}`, `${que}: cada foto tiene su propia dirección`); await p.waitForTimeout(500); await foto('persona'); await p.close();
  }
  dice(!errores.length, 'sin errores' + (errores.length ? ': ' + errores.slice(0, 3).join(' | ') : '')); await nav.close(); srv.close(); process.exit(mal ? 1 : 0);
})().catch(e => { console.error('✗', String(e.stack).slice(0, 600)); process.exit(1); });
