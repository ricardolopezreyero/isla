// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Se oye? Callada antes del primer toque; después del primer paso, corriendo y con fuentes sonando. Mide además cuánto detuvo la imagen ese primer toque.
//   ISLA_GPU=1 node herramientas/pruebas/oye.cjs [alta|baja]      (con ISLA_URL, la publicada)
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const { pagina: p, cierra, errores } = await abre({ consulta: `calidad=${process.argv[2] || 'alta'}&gente=7`, ancho: 1000, alto: 700 }), mal = [];
  const E = () => p.evaluate(() => { const e = mundo.capas.sonido.estado(); return { corriendo: e.corriendo, voces: e.voces.length }; });
  console.log('antes', JSON.stringify(await E()));
  await p.evaluate(() => { window.__peor = 0; let a = performance.now(); const f = () => { const t = performance.now(); window.__peor = Math.max(window.__peor, t - a); a = t; requestAnimationFrame(f); }; requestAnimationFrame(f); });
  await p.keyboard.press('ArrowUp'); await p.waitForTimeout(1500); const peor = await p.evaluate(() => window.__peor); await p.waitForTimeout(3500);
  const d = await E(); console.log('después', JSON.stringify(d), `· el primer toque detuvo la imagen ${peor.toFixed(0)} ms`);
  if (d.corriendo !== 'running') mal.push('no suena'); if (!d.voces) mal.push('ninguna fuente suena'); if (process.env.ISLA_GPU && peor > 250) mal.push('el primer toque congela'); if (errores.length) mal.push(errores[0]);
  await cierra(); console.log(mal.length ? '✗ ' + mal.join(' · ') : '✓ se oye y no congela'); process.exit(mal.length ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 400)); process.exit(1); });
