// RLR · Isla La Encantada — Ricardo López Reyero
// ¿La isla abre aunque el internet falle? Se simula una red mala: 60 ms de ida y vuelta, una de cada doce descargas se queda muda la
// primera vez y una de cada quince responde con error. Debe abrir completa, sin errores y sin quedarse esperando.
//   ISLA_GPU=1 node herramientas/pruebas/red.cjs [alta|baja]
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', cal = process.argv[2] || 'baja', TOPE = 45 * (+process.env.PACIENCIA || 1);        // PACIENCIA: máquina ocupada, espera más
(async () => {
  let s = 77, mudas = 0, rotas = 0; const az = () => (s = (s * 16807) % 2147483647) / 2147483647, vistas = new Set();
  const { cierra, carga, errores, pagina } = await abre({ consulta: `captura=1&gente=7&calidad=${cal}`, ancho: 640, alto: 400, tope: +process.env.TOPE || 150000, antes: p => p.route(u => /\/mundo\/(modelos|datos|tex)\//.test(u.pathname), async r => {
    const u = r.request().url(), nueva = !vistas.has(u), x = az(); vistas.add(u); await new Promise(f => setTimeout(f, 60));
    if (nueva && x < 1 / 12) { mudas++; return; }                                   // nunca contesta
    if (nueva && x < 1 / 12 + 1 / 15) { rotas++; return r.fulfill({ status: 503, body: '' }); }
    r.continue().catch(() => {});
  }) });
  const capas = await pagina.evaluate(() => mundo.montador.fichas.filter(f => !mundo.capas[f.nombre]).map(f => f.nombre)), malos = errores.filter(e => !/503/.test(e));
  console.log(`red mala · ${mudas} descargas mudas y ${rotas} con error · abrió en ${carga.toFixed(1)} s · faltan capas: ${capas.join() || 'ninguna'} · errores: ${malos.length}`); malos.slice(0, 5).forEach(e => console.log('  ', e));
  await cierra(); process.exit(capas.length || malos.length || carga > TOPE ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });
