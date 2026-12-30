// RLR · Isla La Encantada — Ricardo López Reyero
// Las puertas: que cada hoja traiga sus 5 bisagras repartidas parejo, su otra ala en el marco (en el mismo perno), su chapa y su contra,
// y que ninguna haya vuelto al diseño viejo.   node herramientas/pruebas/puertas.cjs        (no abre navegador: lee modelos/indice.json)
//   ISLA_GPU=1 node herramientas/pruebas/puertas.cjs fotos <carpeta>    además, una foto de cada clase de puerta: entera, bisagra y chapa
const fs = require('fs'), path = require('path');
const _RLR = 'Ricardo López Reyero', RAIZ = path.join(__dirname, '..', '..'), ind = JSON.parse(fs.readFileSync(path.join(RAIZ, 'web/mundo/modelos/indice.json')));
const mal = [], total = {}; let hojas = 0;
for (const [nombre, m] of Object.entries(ind)) {
  const c = m.anclas?.conjunto || [], de = id => c.filter(a => a.id === id), chapas = de('puerta_chapa'), bis = de('puerta_bisagra'), alas = de('puerta_ala'), contras = de('puerta_contra'); if (!chapas.length) { if (bis.length) mal.push(`${nombre}: bisagras sin chapa`); continue; }
  const pernos = new Map(); for (const b of bis) { const k = `${b.x.toFixed(1)},${b.y.toFixed(1)}`; if (!pernos.has(k)) pernos.set(k, []); pernos.get(k).push(b.z); }
  if (bis.length !== chapas.length * 5) mal.push(`${nombre}: ${bis.length} bisagras en ${chapas.length} hojas`);
  for (const z of pernos.values()) { z.sort((a, b) => a - b); const p = z.slice(1).map((v, i) => v - z[i]); if (z.length === 5 && Math.max(...p) - Math.min(...p) > 0.03) mal.push(`${nombre}: bisagras disparejas ${z}`); }
  for (const b of bis) if (!alas.some(a => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z) < 0.0005)) mal.push(`${nombre}: una bisagra no topa con su ala (${b.x}, ${b.y}, ${b.z})`);
  if (contras.length + chapas.filter(a => 'EFGH'.includes(a.var)).length < chapas.length / 2) mal.push(`${nombre}: pernos sin quien los reciba`);
  total[nombre] = chapas.length; hojas += chapas.length;
}
console.log(`${hojas} hojas en ${Object.keys(total).length} modelos: ${Object.entries(total).map(([k, v]) => `${k} ${v}`).join(' · ')}`);
(async () => {
  if (process.argv[2] === 'fotos') {
    const dir = process.argv[3] || 'puertas', { abre } = require('./navegador.cjs'); fs.mkdirSync(dir, { recursive: true });
    const { pagina, cierra } = await abre({ consulta: 'calidad=alta&captura=1&gente=0', ancho: 1200, alto: 1500, tope: 600000 }), solo = process.argv[4]?.split(',');
    for (const n of Object.keys(total)) for (const [que, d, lado, alto, f] of [['entera', 2.6, 0.5, 1.45, 60], ['fuera', 2.6, -0.5, 1.45, 60], ['bisagra', 0.62, 0.62, 1.55, 40], ['chapa', 0.62, 0.55, 1.35, 42]]) {
      if (solo && !solo.includes(n)) continue;
      const ok = await pagina.evaluate(async ([n, que, d, lado, alto, f]) => {
        const p = mundo.D.piezas.find(p => p.tipo === n || p.modelo === n), I = (await (await fetch('./modelos/indice.json')).json())[n]; let M = null; const V = mundo.THREE.Vector3, id = que === 'bisagra' ? 'puerta_bisagra' : 'puerta_chapa', c = I.anclas.conjunto.filter(a => a.id === id), a = que === 'bisagra' ? c[2] : c[0], h = I.anclas.conjunto.filter(a => a.id === 'puerta_bisagra')[2];
        if (p) M = q => { const g = p.mira * Math.PI / 180, x = q.x * (p.variante === 1 ? -1 : 1); return new V(p.e + x * Math.cos(g) + q.y * Math.sin(g), p.h + q.z, -(p.n - x * Math.sin(g) + q.y * Math.cos(g))); };
        else { const ed = mundo.capas.edificios; for (const [t, J] of Object.entries(await (await fetch('./modelos/indice.json')).json())) { const u = J.anclas?.modulo?.find(m => m.id === n || m.que === n); if (u) return 'modulo de ' + t; } return Object.keys(ed || {}).join(); }
        const P = M(a), H = M(h), E = new V().subVectors(H, P).setY(0).normalize(), N = new V(-E.z, 0, E.x), j = mundo.jugador; if (que === 'fuera') N.negate(); mundo.corre(false); j.libre = true;
        const C = que === 'entera' || que === 'fuera' ? new V().addVectors(P, H).multiplyScalar(0.5) : (que === 'bisagra' ? H : P), ojo = C.clone().addScaledVector(N, d * 0.86).addScaledVector(E, (que === 'chapa' ? -1 : 1) * lado * (que === 'bisagra' ? 0.5 : 0.8)); ojo.y = p.h + a.z - (que === 'bisagra' ? 0 : 1.02) + alto; if (que === 'bisagra') ojo.y = H.y + 0.15;
        j.pos.copy(ojo); const ve = new V().subVectors(new V(C.x, que === 'entera' || que === 'fuera' ? ojo.y - 0.25 : (que === 'bisagra' ? H.y : P.y + 0.05), C.z), ojo).normalize(); j.rumbo = Math.atan2(ve.x, -ve.z); j.incl = Math.asin(ve.y); mundo.camara.fov = f; mundo.camara.updateProjectionMatrix(); mundo.amb.fijaHora(11); return true;
      }, [n, que, d, lado, alto, f]);
      if (ok !== true) { console.log(n, ok); break; }
      for (let i = 0; i < 5; i++) { await pagina.evaluate(() => { for (let k = 0; k < 12; k++) mundo.paso(1 / 30); }); await pagina.waitForTimeout(500); }
      await pagina.screenshot({ path: path.join(dir, `${n}_${que}.jpg`), quality: 86, type: 'jpeg' }); console.log('foto', n, que);
    }
    await cierra();
  }
  for (const m of mal) console.log('✗', m); console.log(mal.length ? '✗ hay puertas que no' : '✓ todas las puertas completas'); process.exit(mal.length ? 1 : 0);
})();
