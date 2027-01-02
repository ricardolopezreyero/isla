// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Algo entra a la isla en frío? Con el mundo ya abierto, preparar un programa de la gráfica a media imagen la congela una décima de segundo.
// Aquí se cuenta cuántos nacen mientras se dibuja (al pintar y al dar sombra), desde que se abre hasta que ya llegó todo. Deben ser cero.
// Al final se para frente a seis espejos de distintos lugares: tampoco ahí debe nacer ninguno, y todos deben prender.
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
  // y los espejos: reflejar es volver a dibujar el mundo, y eso no debe pedir programas nuevos
  await p.evaluate(async () => {
    const E = mundo.capas.espejos, j = mundo.jugador, vistos = new Set();
    for (const t of ['muelle_llegada', 'tienda_moda', 'lobby', 'yate', 'villa', 'casa1']) {
      const e = E.espejos.find(x => { const q = mundo.D.piezas.find(k => k.id === x.de); return (q ? q.tipo : x.de) === t && x.alto > 1.5; }); if (!e || vistos.has(t)) { window.__frios.push(`no hay espejo en ${t}`); continue; } vistos.add(t);
      const x = e.pos.x + e.frente.x * 1.6, z = e.pos.z + e.frente.z * 1.6; j.pos.set(x, j._suelo(x, z, e.pos.y - e.alto / 2 + 0.6), z); j.rumbo = Math.atan2(-e.frente.x, e.frente.z); j.incl = 0; await new Promise(r => setTimeout(r, 4000));
      if (!e.vivo || !e.cristal?.visible) window.__frios.push(`el espejo de ${t} no prendió`);
    }
  });
  const frios = await p.evaluate(() => window.__frios); await cierra();
  console.log(frios.length ? `✗ ${frios.length} entraron en frío:\n   ${frios.join('\n   ')}` : `✓ nada entró en frío (${cal})`); if (errores.length) console.log('✗ errores:', errores.slice(0, 3));
  process.exit(frios.length || errores.length ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 400)); process.exit(1); });
