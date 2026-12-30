// RLR · Isla La Encantada — Ricardo López Reyero
// La primera visita: la isla se abre con lo que se tiene enfrente y lo demás aparece solo, ya listo. Nada puede quedarse escondido.
//   node herramientas/pruebas/telon.cjs [baja|media|alta]
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', cal = process.argv[2] || 'baja';
(async () => {
  const tope = +process.env.TOPE || 400000, { pagina: p, cierra, errores, carga } = await abre({ consulta: `calidad=${cal}&telon=0`, movil: cal === 'baja', ancho: 320, alto: 180, pronto: true, tope });
  const ve = () => p.evaluate(() => { let todo = 0, esc = 0; mundo.raiz.traverse(o => { if (!o.material) return; todo++; if (o.layers.mask === 0) esc++; }); return { todo, esc, faltan: mundo.alAbrir, prog: mundo.renderer.info.programs.length }; });
  const al = await ve(); await p.waitForFunction('window.__completo || window.__error', null, { timeout: tope }); const fin = await ve(); await cierra();
  console.log(`abre en ${carga.toFixed(1)} s con ${al.prog} programas y ${al.todo - al.esc} de ${al.todo} cosas puestas · al final ${fin.prog} programas, ${fin.esc} escondidas`);
  const mal = []; if (!(al.faltan > 0)) mal.push('no se abrió por partes: la prueba no probó nada'); if (fin.esc) mal.push(`${fin.esc} cosas se quedaron escondidas`); if (errores.length) mal.push(...errores.slice(0, 3));
  console.log(mal.length ? '✗ ' + mal.join('\n✗ ') : `✓ abre pronto y todo aparece (${cal})`); process.exit(mal.length ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 400)); process.exit(1); });
