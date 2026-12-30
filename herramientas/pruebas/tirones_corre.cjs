// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Quién congela la imagen al CORRER por la isla? Hace el mismo recorrido de mide.cjs, corre tres veces y dice qué función hizo cada cuadro largo.
//   ISLA_GPU=1 node herramientas/pruebas/tirones_corre.cjs [alta|baja]
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', cal = process.argv[2] || 'alta';
const VISTAS = [[60, -1312, 1.7, 250, -8], [1226, -571, 1.7, 20, -3], [0, -2100, 420, 0, -14], [0, -1008, 1.7, 180, -3], [40, -1452, 1.3, 180, -4]];
(async () => {
  let c; const red = []; const { pagina: p, cierra, errores } = await abre({ consulta: `calidad=${cal}&gente=7`, ancho: 1440, alto: 900, escala: 2, antes: async (pg, cx) => {
    c = await cx.newCDPSession(pg); await c.send('Profiler.enable'); await c.send('Profiler.setSamplingInterval', { interval: 1000 });
    pg.on('response', r => red.push(r.status() + ' ' + r.url().replace(/.*mundo\//, '')));
    await pg.addInitScript(() => { window.__c = []; let a = 0; const f = () => { const t = performance.now(); if (a && window.__graba && t - a > 60) window.__c.push([a, t]); a = t; requestAnimationFrame(f); }; requestAnimationFrame(f); });
  } });
  for (const [e, n, h, ru, inc] of VISTAS) { await p.evaluate(([e, n, h, ru, inc]) => { const j = mundo.jugador; j.libre = true; j.pos.set(e, (h > 100 ? 0 : mundo.altura(e, n)) + h, -n); j.rumbo = ru * Math.PI / 180; j.incl = inc * Math.PI / 180; }, [e, n, h, ru, inc]); await p.waitForTimeout(2500); }
  for (let v = 1; v <= 3; v++) {
    const r0 = red.length; await p.evaluate(() => { const j = mundo.jugador; j.libre = false; j.coloca(0, -1130, 180); }); await p.waitForTimeout(1200);
    await c.send('Profiler.start'); await p.evaluate(() => { window.__c = []; window.__graba = true; }); await p.keyboard.down('ShiftLeft'); await p.keyboard.down('ArrowUp'); await p.waitForTimeout(5000); await p.keyboard.up('ArrowUp'); await p.keyboard.up('ShiftLeft');
    const cuadros = await p.evaluate(() => { window.__graba = false; return window.__c; }), marca = await p.evaluate(() => performance.now()), { profile: P } = await c.send('Profiler.stop');
    const nodos = new Map(P.nodes.map(n => [n.id, n])), padre = new Map(); P.nodes.forEach(n => (n.children || []).forEach(h => padre.set(h, n.id)));
    let t = P.startTime / 1000; const S = P.samples.map((id, i) => [t += P.timeDeltas[i] / 1000, id]), corre = P.endTime / 1000 - marca;
    console.log(`== carrera ${v}: ${cuadros.length} cuadros de más de 60 ms · se bajaron ${red.length - r0} archivos`);
    for (const [a, b] of cuadros.sort((x, y) => (y[1] - y[0]) - (x[1] - x[0])).slice(0, 5)) {
      const solo = {}, todo = {}; let ant = null;
      for (const [x, id] of S) { const y = x - corre; if (y < a || y > b) { ant = x; continue; } const d = ant ? x - ant : 0; ant = x; const ya = new Set(); for (let k = id, uno = true; k; k = padre.get(k), uno = false) { const f = nodos.get(k).callFrame, n = `${f.functionName || '·'} ${f.url.split('/').pop()}:${f.lineNumber + 1}`; if (uno) solo[n] = (solo[n] || 0) + d; if (!ya.has(n)) { ya.add(n); todo[n] = (todo[n] || 0) + d; } } }
      const top = (o, n) => Object.entries(o).sort((x, y) => y[1] - x[1]).slice(0, n).map(([k, w]) => `${k} ${w.toFixed(0)}`).join(' | ');
      console.log(`${(b - a).toFixed(0)} ms\n   él mismo: ${top(solo, 7)}\n   dentro de: ${top(todo, 16)}`);
    }
    console.log('   bajó:', red.slice(r0).slice(0, 25).join(' '));
  }
  console.log('errores', JSON.stringify(errores.slice(0, 5)), red.filter(x => !x.startsWith('2')).slice(0, 5).join(' ')); await cierra();
})().catch(e => { console.error(String(e).slice(0, 400)); process.exit(1); });
