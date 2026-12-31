// RLR · Isla La Encantada — Ricardo López Reyero
// La medición del aparato (nucleo/aparato.js): cuánto tarda, si sale parejo, qué calidad le toca a esta máquina y a varias inventadas, y que una visita que se cae baje de calidad.
//   ISLA_GPU=1 node herramientas/pruebas/aparato.cjs          `cuadros` (≈ 1 min) además mide los ms por cuadro de cada calidad, para volver a llenar REFERENCIA
const { sirve, lanza, abre } = require('./navegador.cjs'); const _RLR = 'Ricardo López Reyero';
(async () => {
  let mal = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); };
  const srv = await sirve(), nav = await lanza(), p = await nav.newPage({ viewport: { width: 1280, height: 720 } }); await p.route('**/prueba.html', r => r.fulfill({ contentType: 'text/html', body: '<!doctype html>' })); await p.goto(`http://127.0.0.1:${srv.address().port}/prueba.html`);
  const r = await p.evaluate(async () => {
    const A = await import('/mundo/js/nucleo/aparato.js'), v = [], ms = []; for (let i = 0; i < 5; i++) { const t = performance.now(), m = A.mideGrafica(); ms.push(Math.round(performance.now() - t)); v.push(m.puntos); if (!i) window.n = m.nombre; }
    const R = A.REFERENCIA.puntos, compu = (k, o = {}) => A.escoge({ puntos: R * k, ancho: 1440, alto: 900, dpr: 1, memoria: 8, ...o }), cel = (k, o = {}) => A.escoge({ puntos: R * k, ancho: 852, alto: 393, dpr: 3, memoria: 8, dedo: true, ...o });
    const sal = { v, ms, nombre: window.n, compus: [2, 1, 0.5, 0.25, 0.12, 0.04].map(k => k + '→' + compu(k)), cels: [1, 0.5, 0.25, 0.12, 0.05].map(k => k + '→' + cel(k)), poca: cel(1, { memoria: 3 }), sin: compu(0), menos: compu(2, { menos: 1 }) };
    localStorage.setItem('isla-aparato', JSON.stringify({ puntos: R * 2, nombre: 'x', dia: Math.floor(Date.now() / 864e5), memoria: 8, menos: 0, abierta: Date.now() - 60000 })); sal.cayo = [A.nivelDe(), JSON.parse(localStorage.getItem('isla-aparato')).menos]; return sal;
  });
  await nav.close(); srv.close(); console.log(JSON.stringify(r)); const m = Math.max(...r.v);
  dice(m > 0 && Math.min(...r.v.slice(1)) > m * 0.6, `sale parejo: ${r.v.join(' ')}`); dice(Math.max(...r.ms) < 450, `tarda ${r.ms.join(' ')} ms`); dice(r.compus[0].endsWith('alta') && r.compus[5].endsWith('baja'), 'computadoras: ' + r.compus.join('  ')); dice(!r.cels.some(c => c.endsWith('alta')), 'celulares: ' + r.cels.join('  '));
  dice(r.poca === 'baja' && r.sin === 'baja', 'poca memoria o sin gráfica: baja'); dice(r.menos === 'media' && r.cayo[0] === 'media' && r.cayo[1] === 1, 'si la visita pasada se cayó, una calidad menos');
  if (process.argv[2] === 'cuadros') for (const c of ['alta', 'media', 'baja']) {
    const { pagina, cierra } = await abre({ consulta: `calidad=${c}&captura=1&hora=17&lugar=lobby`, ancho: 1280, alto: 720 }); const x = await pagina.evaluate(async () => { mundo.corre(false); const g = mundo.renderer.getContext(), b = new Uint8Array(4), l = []; for (let k = 0; k < 4; k++) { mundo.jugador.rumbo += Math.PI / 2; for (let i = 0; i < 12; i++) { mundo.paso(1 / 60); await new Promise(r => setTimeout(r, 8)); } const t = performance.now(); for (let i = 0; i < 30; i++) mundo.paso(1 / 60); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, b); l.push(+((performance.now() - t) / 30).toFixed(1)); } return l; }); await cierra(); console.log(c, 'ms por cuadro mirando a los cuatro lados:', x.join(' '));
  }
  process.exit(mal ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(2); });
