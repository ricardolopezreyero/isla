// RLR · Isla La Encantada — Ricardo López Reyero
// Dónde se va el tiempo al correr entre la gente: corre unos segundos y dice qué funciones pesan y qué cuadros se trabaron.
//   ISLA_GPU=1 node herramientas/pruebas/carrera.cjs [calidad] [segundos]
const { abre } = require('./navegador.cjs'); const _RLR = 'Ricardo López Reyero';
(async () => {
  const [, , calidad = 'alta', seg = '6'] = process.argv, { pagina: p, cierra, errores } = await abre({ consulta: `calidad=${calidad}&gente=7`, ancho: 1920, alto: 1080 });
  await p.waitForTimeout(9000); await p.evaluate(() => { const j = mundo.jugador; j.libre = false; j.coloca(0, -1130, 180); }); await p.waitForTimeout(1500);
  const c = await p.context().newCDPSession(p); await c.send('Profiler.enable'); await c.send('Profiler.setSamplingInterval', { interval: 250 }); await c.send('Profiler.start');
  await p.keyboard.down('ShiftLeft'); await p.keyboard.down('ArrowUp');
  const r = await p.evaluate(s => new Promise(ok => { const l = [], t0 = performance.now(); let a = t0; const f = () => { const t = performance.now(); l.push([t - a, t]); a = t; t - t0 < s * 1000 ? requestAnimationFrame(f) : ok({ n: l.length, l: l.filter(x => x[0] > 45), fps: l.length / s, m: [...mundo.capas.gente.multitud.moldes.values()].map(m => m.clave + (m.gltf ? '' : '…')).join(' ') }); }; requestAnimationFrame(f); }), +seg);
  await p.keyboard.up('ArrowUp'); const { profile: P } = await c.send('Profiler.stop'); await cierra();
  const de = new Map(P.nodes.map(n => [n.id, n])), padre = new Map(); for (const n of P.nodes) for (const h of n.children || []) padre.set(h, n.id);
  const solo = {}, todo = {}; P.samples.forEach((id, i) => { const ms = P.timeDeltas[i] / 1000, vistos = new Set(); let k = id, primero = true; while (k) { const f = de.get(k).callFrame, q = `${f.functionName || '(sin nombre)'} ${f.url.split('/').pop()}:${f.lineNumber + 1}`; if (primero) solo[q] = (solo[q] || 0) + ms; primero = false; if (!vistos.has(q)) { vistos.add(q); todo[q] = (todo[q] || 0) + ms; } k = padre.get(k); } });
  const tabla = (t, o) => { console.log(t); for (const [q, ms] of Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, 26)) console.log(' ', ms.toFixed(0).padStart(6), 'ms', q); };
  console.log(`${r.fps.toFixed(1)} cuadros por segundo · trabados (más de 45 ms): ${r.l.map(x => x[0].toFixed(0)).join(' ') || 'ninguno'}`); console.log('cuerpos:', r.m); tabla('por sí mismas', solo); tabla('con lo que llaman', todo); console.log('errores', errores.length);
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });
