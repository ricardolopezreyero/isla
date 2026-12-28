// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Un cambio se queda en su lugar? Mueve una pieza del plano 6 m y alarga un camino, sin tocar archivos, y cuenta qué plantas cambiaron lejos.
//   ISLA_GPU=1 node herramientas/pruebas/vecindad.cjs        → falla si cambia algo a más de 150 m
const { abre } = require('./navegador.cjs'), _RLR = 'Ricardo López Reyero', VILLA = 'villa_30';
async function siembra(cambia) {
  let donde = [];
  const { pagina, cierra, errores } = await abre({ consulta: 'calidad=baja&captura=1&solo=terreno,caminos,playa,arte,cuevas,rocas,vegetacion', ancho: 320, alto: 200,
    antes: p => cambia && p.route('**/datos/plano.json', async ruta => {
      const r = await ruta.fetch(), j = await r.json(), v = j.piezas.find(p => p.id === VILLA), c = j.caminos.find(c => /Llegada/.test(c.nombre));
      v.e += 6; const a = c.pts.at(-1), b = c.pts.at(-2); c.pts.push([a[0] * 2 - b[0], a[1] * 2 - b[1]]); donde = [[v.e, v.n], a]; await ruta.fulfill({ response: r, json: j });
    }) });
  const l = await pagina.evaluate(() => { const s = mundo.capas.vegetacion.siembra; return s.x.map((x, i) => [x.toFixed(2), (-s.z[i]).toFixed(2), s.cual[i]].join()); });
  await cierra(); if (errores.length) console.log(errores); return { l, donde };
}
(async () => {
  const a = await siembra(false), b = await siembra(true), A = new Set(a.l), B = new Set(b.l), cambio = [...a.l.filter(x => !B.has(x)), ...b.l.filter(x => !A.has(x))];
  const lejos = cambio.filter(x => { const [e, n] = x.split(',').map(Number); return b.donde.every(d => Math.hypot(d[0] - e, d[1] - n) > 150); });
  console.log(`${a.l.length} plantas · cambiaron ${cambio.length} · lejos de lo movido: ${lejos.length}`); if (lejos.length) { console.log(lejos.slice(0, 12)); process.exit(1); }
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });
