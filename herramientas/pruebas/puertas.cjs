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
    for (const n of Object.keys(total)) for (const [que, dx, dy, mira, sube, f] of [['entera', 0.85, -1.0, 0.45, 0, 66], ['bisagra', 0.40, -0.26, 0, 0.14, 40], ['perno', -0.30, 0.42, 0, 0.14, 44], ['chapa', 0.55, 0, 1, 0.24, 42]]) {
      if (solo && !solo.includes(n)) continue;
      const ok = await pagina.evaluate(async ([n, que, dx, dy, mira, sube, f, hora]) => {      // dx, dy: del perno, a lo largo del vano y hacia donde abre
        const p = mundo.D.piezas.find(p => p.tipo === n), I = (await (await fetch('./modelos/indice.json')).json())[n], V = mundo.THREE.Vector3; if (!p) return 'no hay en el mapa';
        const g = p.mira * Math.PI / 180, e = p.variante === 1 ? -1 : 1, M = q => new V(p.e + q.x * e * Math.cos(g) + q.y * Math.sin(g), p.h + q.z, -(p.n - q.x * e * Math.sin(g) + q.y * Math.cos(g)));
        const c = I.anclas.conjunto, chapa = c.find(a => a.id === 'puerta_chapa'), ala = c.filter(a => a.id === 'puerta_ala').sort((a, b) => Math.hypot(a.x - chapa.x, a.y - chapa.y, (a.z - chapa.z - 0.3) * 3) - Math.hypot(b.x - chapa.x, b.y - chapa.y, (b.z - chapa.z - 0.3) * 3))[0];
        const P = M(chapa), A = M(ala), r = ala.rz * Math.PI / 180, X = M({ x: ala.x + Math.cos(r), y: ala.y + Math.sin(r), z: ala.z }).sub(A).normalize(), L = new V().subVectors(P, A).setY(0), w = L.length(), N = L.clone().addScaledVector(X, -L.dot(X)).normalize(), k = que === 'entera' ? w : Math.max(1, w * 0.85), j = mundo.jugador;
        const C = que === 'chapa' ? P.clone() : A.clone().addScaledVector(L, mira); const ojo = que === 'chapa' ? P.clone().addScaledVector(N, 0.42 * k).addScaledVector(X, 0.42 * k) : A.clone().addScaledVector(X, dx * k).addScaledVector(N, dy * k); ojo.y = C.y + sube * k; if (que === 'entera') { ojo.y = P.y + 0.6 * w; C.y = P.y + 0.12 * w; }
        mundo.corre(false); j.libre = true; j.pos.copy(ojo); const ve = C.sub(ojo).normalize(); j.rumbo = Math.atan2(ve.x, -ve.z); j.incl = Math.asin(ve.y); mundo.camara.fov = f; mundo.camara.updateProjectionMatrix(); mundo.amb.fijaHora(hora); return true;
      }, [n, que, dx, dy, mira, sube, f, +process.env.HORA || 11]);
      if (ok !== true) { console.log(n, ok); break; }
      for (let i = 0; i < 5; i++) { await pagina.evaluate(() => { for (let k = 0; k < 12; k++) mundo.paso(1 / 30); }); await pagina.waitForTimeout(500); }
      await pagina.screenshot({ path: path.join(dir, `${n}_${que}.jpg`), quality: 86, type: 'jpeg' }); console.log('foto', n, que);
    }
    await cierra();
  }
  for (const m of mal) console.log('✗', m); console.log(mal.length ? '✗ hay puertas que no' : '✓ todas las puertas completas'); process.exit(mal.length ? 1 : 0);
})();
