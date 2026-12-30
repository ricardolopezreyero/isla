// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Quién congela la imagen al abrir? Junta los cuadros de más de 60 ms de los primeros 14 s y dice qué función los hizo.
//   ISLA_GPU=1 node herramientas/pruebas/tirones.cjs [alta|baja]
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', cal = process.argv[2] || 'alta';
(async () => {
  let c; const { pagina: p, cierra } = await abre({ consulta: `calidad=${cal}&gente=7`, ancho: 1440, alto: 900, escala: 2, pronto: true, antes: async (pg, cx) => {
    c = await cx.newCDPSession(pg); await c.send('Profiler.enable'); await c.send('Profiler.setSamplingInterval', { interval: 500 }); await c.send('Profiler.start');
    await pg.addInitScript(() => { window.__c = []; let a = 0; const f = () => { const t = performance.now(); if (window.__listo) { window.__t0 ??= t; if (a && t - window.__t0 < 14000 && t - a > 60) window.__c.push([a, t]); } a = t; requestAnimationFrame(f); }; requestAnimationFrame(f); });
  } });
  await p.waitForTimeout(14500); const cuadros = await p.evaluate(() => window.__c), marca = await p.evaluate(() => { const t = performance.now(); console.timeStamp('x'); return t; });
  const { profile: P } = await c.send('Profiler.stop'), nodos = new Map(P.nodes.map(n => [n.id, n])), padre = new Map(); P.nodes.forEach(n => (n.children || []).forEach(h => padre.set(h, n.id)));
  const fin = P.endTime / 1000; let t = P.startTime / 1000; const S = P.samples.map((id, i) => [t += P.timeDeltas[i] / 1000, id]), corre = fin - marca;      // reloj del perfil → reloj de la página (a unos ms)
  for (const [a, b] of cuadros) {
    const solo = {}, todo = {}; let ant = null;
    for (const [x, id] of S) { const y = x - corre; if (y < a || y > b) { ant = x; continue; } const d = ant ? x - ant : 0; ant = x; const vistos = new Set(); for (let k = id, uno = true; k; k = padre.get(k), uno = false) { const f = nodos.get(k).callFrame, n = `${f.functionName || '·'} ${f.url.split('/').pop()}:${f.lineNumber + 1}`; if (uno) solo[n] = (solo[n] || 0) + d; if (!vistos.has(n)) { vistos.add(n); todo[n] = (todo[n] || 0) + d; } } }
    const top = (o, n) => Object.entries(o).sort((x, y) => y[1] - x[1]).slice(0, n).map(([k, v]) => `${k} ${v.toFixed(0)}`).join(' | ');
    console.log(`${(b - a).toFixed(0)} ms a los ${((a - cuadros[0][0]) / 1000).toFixed(1)} s\n   él mismo: ${top(solo, 6)}\n   dentro de: ${top(todo, 22)}`);
  }
  await cierra();
})().catch(e => { console.error(String(e).slice(0, 400)); process.exit(1); });
