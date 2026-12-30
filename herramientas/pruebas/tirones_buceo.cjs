// RLR · Isla La Encantada — Ricardo López Reyero
// Quién congela la imagen buceando: nada un tramo, con perfil, y dice qué función hizo cada pausa.
//   ISLA_GPU=1 node herramientas/pruebas/tirones_buceo.cjs <fraccion del camino> <segundos> [espera: segundos con el mundo abierto antes de ponerse el equipo y luego 12 con él puesto]
const { abre } = require('./navegador.cjs'), _RLR = 'Ricardo López Reyero', de = +process.argv[2] || 0.5, seg = +process.argv[3] || 40;
(async () => {
  let c; const { pagina: p, cierra } = await abre({ consulta: 'calidad=alta&hora=11&gente=7&buceo=1', ancho: 1440, alto: 900, escala: 2, antes: async (pg, cx) => { c = await cx.newCDPSession(pg); await c.send('Profiler.enable'); await c.send('Profiler.setSamplingInterval', { interval: 1000 }); } });
  await p.waitForFunction('window.mundo?.capas?.buceo && window.__completo', null, { timeout: 120000 }); await p.waitForTimeout(3000); if (+process.argv[4]) { await p.waitForTimeout(process.argv[4] * 1000); await p.evaluate(() => mundo.capas.buceo.toma(true)); await p.waitForTimeout(12000); }
  await c.send('Profiler.start');
  const R = await p.evaluate(async ([de, seg]) => {
    const w = mundo, j = w.jugador, b = w.capas.buceo, z = b.buzo, T = await import(new URL('./js/mar/fondo_traza.js', location.href).href), R = T.RUTA, N = T.N, C = [], F = []; { const r = w.renderer, gl = r.getContext(), o = gl.getProgramInfoLog.bind(gl), d = r.renderBufferDirect.bind(r); let que = ''; r.renderBufferDirect = (...a) => { que = `${a[3].name || a[3].type} · ${a[4].name || a[4].type} · en ${a[4].parent?.name || a[4].parent?.type}${a[4].isInstancedMesh ? ' · instancias' : ''}`; d(...a); }; gl.getProgramInfoLog = p => { const t = performance.now(), x = o(p), q = performance.now() - t; if (q > 20) F.push([Math.round(q), que]); return x; }; } if (!z.equipo) b.toma(true); z.propulsor || b.toma(true);
    let i = Math.floor(N * de); Object.assign(j, { nadando: true, buceo: true, nado: 1, ojos: 0.3, libre: false }); j.pos.set(R.X[i], R.Y[i], R.Z[i]); z.enPaso = true; j.teclas.add('KeyW'); j.teclas.add('ShiftLeft'); const t0 = performance.now();
    await new Promise(fin => { let a = performance.now(); const f = () => { const t = performance.now(); if (t - a > 200) C.push([a, t, T.TRAMOS[R.TR[i]].id, w.renderer.info.programs.length, document.visibilityState]); a = t;
      while (i < N - 1 && Math.hypot(R.X[i] - j.pos.x, R.Y[i] - j.pos.y - j.ojos, R.Z[i] - j.pos.z) > Math.hypot(R.X[i + 1] - j.pos.x, R.Y[i + 1] - j.pos.y - j.ojos, R.Z[i + 1] - j.pos.z) - 0.01) i++;
      const k = Math.min(N - 1, i + 3), dx = R.X[k] - j.pos.x, dy = R.Y[k] - j.pos.y - j.ojos, dz = R.Z[k] - j.pos.z, g = Math.atan2(dx, -dz) - j.rumbo; j.rumbo += Math.atan2(Math.sin(g), Math.cos(g)) * 0.15; j.incl += (Math.atan2(dy, Math.hypot(dx, dz)) - j.incl) * 0.15;
      if (t - t0 > seg * 1000) return fin(); requestAnimationFrame(f); }; requestAnimationFrame(f); });
    return { F, C, fin: performance.now(), t0 };
  }, [de, seg]);
  const { profile: P } = await c.send('Profiler.stop'), nodos = new Map(P.nodes.map(n => [n.id, n])), padre = new Map(); P.nodes.forEach(n => (n.children || []).forEach(h => padre.set(h, n.id)));
  const corre = P.endTime / 1000 - R.fin; let t = P.startTime / 1000; const S = P.samples.map((id, i) => [t += P.timeDeltas[i] / 1000, id]);
  const resume = (a, b, tit) => { const solo = {}, todo = {}; let ant = null; for (const [x, id] of S) { const y = x - corre; if (y < a || y > b) { ant = x; continue; } const d = ant ? x - ant : 0; ant = x; const v = new Set(); for (let k = id, uno = true; k; k = padre.get(k), uno = false) { const f = nodos.get(k).callFrame, n = `${f.functionName || '·'} ${f.url.split('/').pop()}:${f.lineNumber + 1}`; if (uno) solo[n] = (solo[n] || 0) + d; if (!v.has(n)) { v.add(n); todo[n] = (todo[n] || 0) + d; } } }
    const top = (o, n) => Object.entries(o).sort((x, y) => y[1] - x[1]).slice(0, n).map(([k, v]) => `${k} ${v.toFixed(0)}`).join(' | '); console.log(`${tit}\n   ella: ${top(solo, 8)}\n   dentro de: ${top(todo, 20)}`); };
  console.log('programas que se usaron sin estar listos (ms, material · objeto):'); for (const x of R.F) console.log('  ', x.join('  ')); resume(R.t0, R.fin, 'TODO'); for (const [a, b, d, n, v] of R.C) resume(a, b, `${(b - a).toFixed(0)} ms a los ${((a - R.t0) / 1000).toFixed(1)} s · ${d} · ${n} programas · ${v}`);
  await cierra();
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });
