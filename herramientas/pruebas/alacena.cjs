// RLR · Isla La Encantada — Ricardo López Reyero
// Lo que se queda en el aparato (nucleo/alacena.js): la segunda visita baja mucho menos; si un archivo cambió, se baja el nuevo; no pasa de su tope; y «Vaciar» de verdad vacía.
//   CON_ALACENA=1 ISLA_GPU=1 node herramientas/pruebas/alacena.cjs        (≈ 1 min con gráfica)
process.env.CON_ALACENA = '1';
const { execFileSync } = require('child_process'), path = require('path'), { sirve, lanza, delAvatar } = require('./navegador.cjs'); const _RLR = 'Ricardo López Reyero';
(async () => {
  let mal = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); }; execFileSync('node', [path.join(__dirname, '../precarga.cjs'), 'huellas']);
  const srv = await sirve(), nav = await lanza(), ctx = await nav.newContext({ viewport: { width: 480, height: 270 } }), base = `http://127.0.0.1:${srv.address().port}`; await delAvatar(ctx); let bajo = 0, cambia = null, lista = [];
  await ctx.route(/huellas\.json/, async r => { const x = await r.fetch(), h = await x.json(); if (cambia) h[cambia] = 'cambiado'; await r.fulfill({ json: h }); });
  const visita = async () => {
    bajo = 0; lista = []; const p = await ctx.newPage(); p.on('response', r => { const u = r.url(); if (/\/mundo\/(modelos|datos|tex)\/|\/isla\/2\/[vhl]/.test(u) && !/huellas|precarga|frecuentes/.test(u)) { bajo++; lista.push(new URL(u).pathname); } });
    await p.goto(`${base}/mundo/?ui=0&calidad=baja&solo=terreno,edificios,caminos,objetos,yo,gente&hora=12`); await p.waitForFunction('window.__completo || window.__error', null, { timeout: 150000 }); return p;
  };
  const mira = p => p.evaluate(async () => { const A = await import('/mundo/js/nucleo/alacena.js'); let antes = -1, n = 0; for (let i = 0; i < 40; i++) { n = await A.cuanto(); if (n === antes && n) break; antes = n; await new Promise(r => setTimeout(r, 1500)); } const c = await caches.open('isla-alacena'); return { bytes: n, piezas: (await c.keys()).length, cosas: (await c.keys()).map(r => new URL(r.url).pathname) }; });
  let p = await visita(); const uno = bajo, g = await mira(p); dice(g.piezas > 20 && g.bytes < 100e6, `primera visita: bajó ${uno} archivos y guardó ${g.piezas} (${(g.bytes / 1e6).toFixed(1)} MB)`); dice(!g.cosas.some(u => /cueva|gruta|submarin|tunel/.test(u)), 'nada reservado en la lista'); await p.waitForTimeout(1500); await p.close();
  p = await visita(); dice(bajo < uno * 0.25, `segunda visita: bajó ${bajo} de ${uno} ${lista.slice(0, 4).join(' ')}`); await p.close();
  cambia = g.cosas.find(u => /modelos\/.*\.glb$/.test(u)); p = await visita(); dice(lista.includes(cambia), `si cambia un archivo se baja el nuevo (${path.basename(cambia)})`);
  const v = await p.evaluate(async () => { const A = await import('/mundo/js/nucleo/alacena.js'); await A.vacia(); await new Promise(r => setTimeout(r, 2500)); return [await A.cuanto(), (await (await caches.open('isla-alacena')).keys()).length]; }); dice(!v[0] && !v[1], `vaciar: quedan ${v[0]} bytes y ${v[1]} archivos`);
  await nav.close(); srv.close(); process.exit(mal ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(2); });
