// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Algo entra a la isla en frío? Con el mundo ya abierto, preparar un programa de la gráfica a media imagen la congela una décima de segundo.
// Aquí se cuenta cuántos nacen mientras se dibuja (al pintar y al dar sombra), desde que se abre hasta que ya llegó todo. Deben ser cero.
// Si sale alguno, a esa cosa le falta pasar por mundo.estrena() (nucleo/carga.js).
//   node herramientas/pruebas/frio.cjs [alta|media|baja]
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', cal = process.argv[2] || 'alta';
(async () => {
  const { pagina: p, cierra, errores } = await abre({ consulta: `calidad=${cal}&gente=7&captura=1`, ancho: 320, alto: 200, pronto: true, tope: +process.env.TOPE || 400000 });
  await p.evaluate(() => {
    window.__frios = []; let sombra = false; const s = mundo.sombras, r = mundo.renderer, de = s.original, pinta = r.renderBufferDirect.bind(r);
    s.original = (...a) => { sombra = true; try { return de(...a); } finally { sombra = false; } };
    r.renderBufferDirect = (c, e, g, m, o, gr) => { const n = r.info.programs.length; pinta(c, e, g, m, o, gr); if (r.info.programs.length > n) window.__frios.push(`${sombra ? 'la sombra de' : 'el dibujo de'} ${o.name || o.type} (${m.name || m.type})`); };
  });
  await p.waitForFunction('window.__completo', null, { timeout: +process.env.TOPE || 400000 }); await p.waitForTimeout(15000);
  const frios = await p.evaluate(() => window.__frios); await cierra();
  console.log(frios.length ? `✗ ${frios.length} entraron en frío:\n   ${frios.join('\n   ')}` : `✓ nada entró en frío (${cal})`); if (errores.length) console.log('✗ errores:', errores.slice(0, 3));
  process.exit(frios.length || errores.length ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 400)); process.exit(1); });
