// RLR · Isla La Encantada — Ricardo López Reyero
// Huella del mundo: qué hay, dónde y cuánto, resumido por capa. Sirve para demostrar que un cambio de
// estructura NO movió nada: se toma antes, se toma después y se comparan.
//   node herramientas/pruebas/huella.cjs antes.json            (toma)
//   node herramientas/pruebas/huella.cjs despues.json antes.json   (toma y compara; sale con error si algo cambió)
const fs = require('fs'), { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', [, , sal, contra] = process.argv;
(async () => {
  const { pagina, cierra, errores } = await abre({ consulta: 'calidad=baja&captura=1&gente=7&hora=20&sin=gente,fauna,yo,charla,sonido' });
  await pagina.waitForTimeout(4000);
  const h = await pagina.evaluate(() => {
    const cap = {}, m4 = new mundo.THREE.Matrix4();
    for (const [n, c] of Object.entries(mundo.capas)) cap[n] = c ? Object.fromEntries(Object.entries(c).filter(([, v]) => Array.isArray(v)).map(([k, v]) => [k, v.length])) : null;
    const mallas = {}; let sx = 0, sy = 0, sz = 0;
    mundo.escena.updateMatrixWorld(true);
    mundo.escena.traverse(o => {
      if (!o.isMesh && !o.isPoints) return;
      const mat = [].concat(o.material).map(m => m.name || m.type).join('+'), k = mat, a = mallas[k] ||= [0, 0];
      const n = o.isBatchedMesh ? o._instanceInfo.filter(i => i.active).length : o.isInstancedMesh ? o.instanceMatrix.count : 1;
      a[0] += n; a[1] += (o.geometry.index?.count ?? o.geometry.attributes.position?.count ?? 0) / 3 | 0;
      if (o.isInstancedMesh && o.count) for (let i = 0; i < o.count; i++) { o.getMatrixAt(i, m4); sx += m4.elements[12]; sy += m4.elements[13]; sz += m4.elements[14]; }
    });
    return { capas: cap, mallas, instancias: [sx, sy, sz].map(v => Math.round(v)), choque: mundo.colisiones.geo?.attributes.position.count, interacciones: mundo.interacciones.length, techos: mundo.techos.lista?.length, pos: mundo.jugador.pos.toArray().map(v => +v.toFixed(2)) };
  });
  h.errores = errores; fs.writeFileSync(sal, JSON.stringify(h, null, 1)); await cierra();
  if (!contra) return console.log('huella guardada:', Object.keys(h.mallas).length, 'materiales,', h.interacciones, 'interacciones,', errores.length, 'errores');
  const a = JSON.parse(fs.readFileSync(contra)), dif = [];
  const cmp = (x, y, r) => { if (x && y && typeof x === 'object') { for (const k of new Set([...Object.keys(x), ...Object.keys(y)])) cmp(x[k], y[k], r + '/' + k); } else if (x !== y) dif.push(`${r}: ${JSON.stringify(x)} → ${JSON.stringify(y)}`); };
  cmp(a, h, ''); console.log(dif.length ? dif.slice(0, 60).join('\n') : 'IGUAL: el mundo no cambió'); process.exit(dif.length ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 400)); process.exit(2); });
