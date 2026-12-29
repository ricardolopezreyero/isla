// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Se puede ir caminando de cualquier lugar a cualquier otro? Arma la red de calles y busca todos los trayectos.
//   node herramientas/pruebas/paseos.cjs
const path = require('path'), fs = require('fs'), _RLR = 'Ricardo López Reyero';
(async () => {
  const { redDe, trayecto, nudoCerca, A_PIE } = await import(path.resolve(__dirname, '../../web/mundo/js/gente/rutas.js'));
  const plano = JSON.parse(fs.readFileSync(path.resolve(__dirname, '../../web/mundo/datos/plano.json'), 'utf8'));
  const t0 = performance.now(), red = redDe(plano.caminos), t1 = performance.now();
  const L = plano.piezas.filter((p, i, l) => l.findIndex(q => q.tipo === p.tipo) === i); let mal = 0, n = 0, tope = 0, tMax = 0; const lejos = new Set();
  for (const a of L) for (const b of L) {
    if (a === b) continue; n++;
    const t = performance.now(), r = trayecto(red, [a.e, a.n], [b.e, b.n]), recto = Math.hypot(a.e - b.e, a.n - b.n); tMax = Math.max(tMax, performance.now() - t); tope = Math.max(tope, r.largo);
    const k = red.P[nudoCerca(red, [b.e, b.n])]; if (Math.hypot(k[0] - b.e, k[1] - b.n) > A_PIE) lejos.add(b.tipo);
    const salto = Math.max(...r.pts.slice(2, -1).map((p, i) => Math.hypot(p[0] - r.pts[i + 1][0], p[1] - r.pts[i + 1][1])), 0);
    if (r.largo > 10000 || salto > 80) { mal++; console.log('raro', a.tipo, '→', b.tipo, Math.round(r.largo), 'm · en línea recta', Math.round(recto), '· salto', Math.round(salto)); }
  }
  console.log(`${red.P.length} nudos en ${(t1 - t0).toFixed(0)} ms · ${n} trayectos, el más largo ${Math.round(tope)} m · búsqueda ${tMax.toFixed(1)} ms · raros: ${mal}\nsin calle hasta la puerta (se llega en carrito): ${[...lejos].join(', ') || 'ninguno'}`);
  process.exit(mal ? 1 : 0);
})();
