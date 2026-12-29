// RLR · Isla La Encantada — Ricardo López Reyero
// Comprueba el contrato de las capas: cada una se desmonta y se vuelve a montar en vivo (lo mismo que hace el botón ↻ del
// panel), y al terminar debe haber quedado igual y sin dejar basura en la memoria de la gráfica.
//   node herramientas/pruebas/capas.cjs [calidad] [capa,capa…]
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const [, , calidad = 'baja', cuales = ''] = process.argv;
  const { pagina, cierra, errores } = await abre({ consulta: `calidad=${calidad}&captura=1&gente=7&hora=17&panel=1`, ancho: 480, alto: 300 });
  await pagina.waitForFunction('mundo.panel', null, { timeout: 60000 }).catch(() => {});
  const panel = await pagina.evaluate(() => { mundo.renderer.setAnimationLoop(null); return !!mundo.panel; });
  let mal = panel ? 0 : (console.log('el panel no abrió'), 1);
  // lo que todavía viene llegando (gente, texturas) no es basura de la capa: primero que la memoria se quede quieta
  await pagina.evaluate(async () => { const m = mundo.renderer.info.memory; for (let i = 0, igual = 0, antes = ''; i < 80 && igual < 4; i++) { for (let k = 0; k < 5; k++) mundo.paso(0.1); await new Promise(r => setTimeout(r, 400)); const hoy = m.geometries + '/' + m.textures; igual = hoy === antes ? igual + 1 : 0; antes = hoy; } });
  const nombres = await pagina.evaluate(l => [...mundo.montador.vivas.keys()].filter(n => !l || l.includes(n)), cuales ? cuales.split(',') : null);
  for (const n of nombres) {
    const r = await pagina.evaluate(async n => {
      const espera = ms => new Promise(r => setTimeout(r, ms)), pasa = async () => { for (let i = 0; i < 6; i++) { mundo.paso(0.1); await espera(40); } };
      const cuenta = () => { let mallas = 0; mundo.montador.vivas.get(n).grupo.traverse(o => { if (o.isMesh || o.isPoints) mallas++; }); const i = mundo.renderer.info; return { mallas, choque: mundo.colisiones.geo?.attributes.position.count || 0, botones: mundo.interacciones.length, geometrias: i.memory.geometries, texturas: i.memory.textures }; };
      await pasa(); const a = cuenta(); await mundo.montador.recarga(n); await espera(200); await pasa(); for (let i = 0; i < 60 && (n === 'gente' ? i < 3 : cuenta().mallas < a.mallas); i++) { await espera(400); await pasa(); } return { a, b: cuenta(), ms: mundo.montador.vivas.get(n).ms | 0, viva: !!mundo.montador.vivas.get(n).capa };
    }, n);
    const dif = ['mallas', 'choque', 'botones'].filter(k => r.a[k] !== r.b[k]), basura = r.b.geometrias - r.a.geometrias;
    const ok = r.viva && (!dif.length || n === 'gente') && basura <= Math.max(12, r.a.mallas * 0.1);
    if (!ok) mal++;
    console.log((ok ? 'bien ' : 'MAL  ') + n.padEnd(12), `${r.ms} ms`, dif.map(k => `${k} ${r.a[k]}→${r.b[k]}`).join(' '), basura ? `geometrías ${basura > 0 ? '+' : ''}${basura}` : '', r.b.texturas - r.a.texturas ? `texturas ${r.b.texturas - r.a.texturas}` : '');
  }
  await cierra(); if (errores.length) console.log('errores:', errores.slice(0, 8)); process.exit(mal || errores.length ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 400)); process.exit(2); });
