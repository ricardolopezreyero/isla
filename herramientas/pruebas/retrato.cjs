// RLR · Isla La Encantada — Ricardo López Reyero
// Retrata piezas sueltas o conjuntos armados en el estudio del catálogo, sin abrir la isla: segundos en vez de minutos. Sirve para iterar un objeto.
//   node herramientas/pruebas/retrato.cjs hoja.png tenedor_mesa,copa_vino,puesto_servido.A
//   node herramientas/pruebas/retrato.cjs hoja.png --familia mesa --sub cristalería        todos los de una sección, en una sola hoja
//   LADO=520 tamaño de cada cuadro · COL=4 columnas · AZ=32 EL=26 desde dónde · CERCA=0.6 más cerca · NOCHE=1 · GIROS=0,120,240 cada pieza desde varios lados
// En LADO=1000 con CERCA=0.5 se ve lo que se vería con la nariz pegada: así se revisa el grano de un material.
const fs = require('fs'), { sirve, lanza } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', E = process.env;
(async () => {
  const a = process.argv.slice(2), op = n => { const i = a.indexOf(n); return i < 0 ? null : a.splice(i, 2)[1]; };
  const familia = op('--familia'), sub = op('--sub'), [salida = 'retrato.png', ids = ''] = a;
  const t0 = Date.now(), srv = await sirve(), nav = await lanza(), pagina = await nav.newPage({ viewport: { width: 640, height: 480 } }), errores = [];
  pagina.on('pageerror', e => errores.push(String(e).slice(0, 200))); pagina.on('console', m => { if (m.type() === 'error' && !/favicon/.test(m.text() + m.location().url)) errores.push((m.text() + ' ' + m.location().url).slice(0, 200)); });
  let vuelo = 0; pagina.on('request', () => vuelo++); for (const f of ['requestfinished', 'requestfailed']) pagina.on(f, () => vuelo--);
  await pagina.goto(`http://127.0.0.1:${srv.address().port}/catalogo/?solo=1`); await pagina.waitForFunction('window.catalogo', null, { timeout: 120000 });
  const claves = ids ? ids.split(',') : await pagina.evaluate(([f, s]) => catalogo.objetos.filter(o => (!f || o.familia === f) && (!s || o.sub === s)).map(o => o.id), [familia, sub]);
  if (!claves.length) throw new Error('nada con esas señas');
  const faltan = await pagina.evaluate(async claves => { const f = []; for (const c of claves) if (!(await catalogo.trae(c).catch(() => null))) f.push(c); return f; }, claves);      // primero se pide todo…
  await pagina.waitForFunction('window.__follaje', null, { timeout: 15000 }).catch(() => {});      // las hojas de las plantas se arman aparte
  for (let i = 0, q = 0; i < 150 && q < 3; i++) { await new Promise(r => setTimeout(r, 200)); q = vuelo > 0 ? 0 : q + 1; }                                                                  // …y se espera a que lleguen las texturas
  const giros = (E.GIROS || E.AZ || '32').split(',').map(Number), L = +E.LADO || 420;
  const png = await pagina.evaluate(async ({ claves, giros, L, col, el, cerca, noche }) => {
    const n = claves.length * giros.length, C = Math.min(n, col || (giros.length > 1 ? giros.length : Math.ceil(Math.sqrt(n * 1.5)))), hoja = document.createElement('canvas'); hoja.width = C * L; hoja.height = Math.ceil(n / C) * L;
    const x = hoja.getContext('2d'); x.font = `${Math.max(11, L / 30 | 0)}px sans-serif`; let i = 0;
    for (const c of claves) for (const g of giros) {
      const f = await catalogo.retrata(c, L, L, g, el, cerca, noche).catch(() => null), px = i % C * L, py = (i / C | 0) * L; i++;
      if (f) x.drawImage(f, px, py); x.fillStyle = noche ? '#fff' : '#222'; x.fillText(c, px + 8, py + L - 9);
    }
    return hoja.toDataURL('image/png');
  }, { claves, giros, L, col: +E.COL || 0, el: +(E.EL ?? 26), cerca: +(E.CERCA ?? 1.18), noche: E.NOCHE === '1' });
  fs.writeFileSync(salida, Buffer.from(png.split(',')[1], 'base64')); await nav.close(); srv.close();
  console.log(`${salida} · ${claves.length} piezas · ${((Date.now() - t0) / 1000).toFixed(1)} s`, faltan.length ? `· no existen: ${faltan.join(' ')}` : '', errores.length ? errores.slice(0, 4) : '· sin errores');
  process.exit(faltan.length || errores.length ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 400)); process.exit(1); });
