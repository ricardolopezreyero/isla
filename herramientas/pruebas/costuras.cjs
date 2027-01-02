// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Las costuras aguantan? Pantalones que no se rasgan al caminar ni al sentarse, cuellos pegados al cuello y sacos con su solapa entera (web/mundo/js/gente/costura.js)
//   node herramientas/pruebas/costuras.cjs        dos minutos sin tarjeta gráfica       CUERPOS=h101 una sola persona
//   1. debajo del tiro, ninguna tela ni piel se estira más de seis centímetros de un muslo al otro     2. el cuello queda a menos de cuatro centímetros del cuello, todo alrededor
//   3. la solapa da la vuelta por la nuca     4. cuánto tarda en vestirse cada conjunto (sin tarjeta gráfica: todo es cuenta del procesador)
const { delAvatar, lanza, _RLR } = require('./navegador.cjs'), http = require('http'), fs = require('fs'), path = require('path');
const RAIZ = path.resolve(__dirname, '../../web/mundo'), TIPO = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.wasm': 'application/wasm', '.webp': 'image/webp' }, TIRA = 0.06, LEJOS = 0.04;
(async () => {
  const s = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u === '/' ? path.join(__dirname, '../ropa/probador.html') : path.join(RAIZ, u); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': TIPO[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
  const n = await lanza(), R = { tira: [], cuello: [], solapa: [], t: [], pierna: [] }; let mal = 0;
  // cada persona en dos mitades, cada mitad en su página: así tarda la mitad
  await Promise.all((process.env.CUERPOS || 'h101,v64').split(',').flatMap(id => [0, 1].map(async mitad => {
  const c = await n.newContext({ viewport: { width: 200, height: 200 } }), p = await c.newPage(); p.on('pageerror', e => { mal++; console.log('✗', e.message); }); await delAvatar(c);
  await p.goto(`http://localhost:${s.address().port}/?an=200&al=200`); await p.waitForFunction('window.listo', null, { timeout: 60000 });
  const r = await p.evaluate(async ({ cuerpos, mitad }) => {
    const d = await (await fetch('/datos/ropa.json')).json(), V = window.THREE.Vector3, { esFalda } = await import('/js/gente/falda.js'), { corte } = await import('/js/gente/ropa.js'), R = { tira: [], cuello: [], solapa: [], t: [], pierna: [] }, hay = (x, k) => d.prendas.find(p => p.s === x && p.k === k)?.id;
    for (const id of cuerpos) { const x = id[0] === 'h' ? 'm' : 'f'; for (const [k, C] of Object.entries(d.cortes[x]).filter((_, i) => i % 2 === mitad)) {
      const pr = hay(x, k); if (!pr || !(C.ocupa.includes('abajo') || C.cuello || C.solapa)) continue; if (C.ocupa.includes('pies')) continue;
      const puesto = { arriba: C.ocupa.includes('arriba') ? pr : null, abajo: C.ocupa.includes('arriba') ? null : pr, pies: null };
      for (const pose of C.ocupa.includes('abajo') ? [{ paso: 0.7 }, { sentado: true }] : [{ paso: 0.7 }]) {
        const t0 = performance.now(); await window.viste([{ id, x: 0, giro: 0, puesto, ...pose }], { alto: 1, lejos: 5 }); R.t.push([performance.now() - t0, `${id} ${k}`]); const o = window.gente()[0], P = []; o.updateMatrixWorld(true); o.traverse(m => { if (m.isSkinnedMesh && m.visible) P.push(m); });
        if (C.ocupa.includes('abajo')) { let falda = false; for (const m of P) if (/^ropa/.test(m.name) && esFalda(m.geometry, m.skeleton)) falda = true; if (!falda) for (const m of P) {
          if (!/^(ropa|piel_ropa)/.test(m.name)) continue; const g = m.geometry, p = g.attributes.position, I = g.index.array, w = new Map(), u = v => { if (!w.has(v)) { const q = new V().fromBufferAttribute(p, v); m.applyBoneTransform(v, q); w.set(v, q); } return w.get(v); }, a = new V(), b = new V(); let peor = 0; const ms = m.skeleton, mu = ms.bones.findIndex(h => h.name === 'muslo_i'), tiro = new V().setFromMatrixPosition(ms.boneInverses[mu].clone().invert()).y - 0.187 - 0.025;
          for (let t = 0; t < I.length; t++) { const A = I[t], B = I[t % 3 === 2 ? t - 2 : t + 1]; if (p.getY(A) < 0.3 || Math.max(p.getY(A), p.getY(B)) > tiro || Math.abs(p.getX(A)) > 0.06) continue; peor = Math.max(peor, u(A).distanceTo(u(B)) - a.fromBufferAttribute(p, A).distanceTo(b.fromBufferAttribute(p, B))); }
          if (m.name === 'ropa' && pose.paso) { let y = 9; for (let i = 0; i < p.count; i++) y = Math.min(y, p.getY(i)); if (y < 0.7) R.pierna.push([(await corte(x, k)).alta.userData.piernas ? 1 : 0, k]); }
          R.tira.push([peor, `${id} ${k} ${pose.sentado ? 'sentado' : 'caminando'} (${m.name === 'ropa' ? 'tela' : 'piel'})`]);
        } }
        if (pose.paso && (C.cuello === 1 || C.solapa)) {                                       // del cuello de la persona a la orilla de la ropa, en doce rumbos
          const sk = P[0].skeleton, hu = sk.bones.findIndex(h => h.name === 'cuello'), y0 = new V().setFromMatrixPosition(sk.boneInverses[hu].clone().invert()), piel = new Float32Array(12), tela = new Float32Array(12).fill(9);
          for (const m of P) { const p = m.geometry.attributes.position, ropa = m.name === 'ropa'; if (!ropa && m.material.name !== 'cabeza') continue; for (let i = 0; i < p.count; i++) { const y = p.getY(i) - y0.y; if (ropa ? y < -0.05 || y > 0.05 : y < 0.01 || y > 0.03) continue; const X = p.getX(i), Z = p.getZ(i) - y0.z, r = Math.hypot(X, Z), q = Math.round((Math.atan2(X, Z) / 2 / Math.PI + 1) * 12) % 12; if (r > 0.2) continue; if (ropa) tela[q] = Math.min(tela[q], r); else piel[q] = Math.max(piel[q], r); } }
          if (C.cuello === 1) for (let q = 2; q < 11; q++) if (piel[q]) R.cuello.push([tela[q] - piel[q], `${id} ${k} a ${q * 30}°`]);
        }
      }
      if (C.solapa) for (const ligera of [false, true]) { await window.viste([{ id, x: 0, giro: 0, puesto, paso: 0.7, ligera }], { alto: 1, lejos: 5 }); let a = 0; window.gente()[0].traverse(m => { if (m.isSkinnedMesh && m.geometry.userData.cosida && m.geometry.attributes._dato) a = 1; }); R.solapa.push([a, `${k} ${ligera ? 'de lejos' : 'de cerca'}`]); }
    } }
    return R;
  }, { cuerpos: [id], mitad }); for (const k in R) R[k].push(...r[k]); await c.close(); })));
  const dice = (L, tope, que) => { if (!L.length) return; L.sort((a, b) => b[0] - a[0]); const m = L.filter(x => x[0] > tope); if (m.length) mal++; console.log(`${m.length ? '✗' : '✓'} ${que}: ${L.length} revisados, lo peor ${(L[0][0] * 100).toFixed(1)} cm en ${L[0][1]}`); for (const x of m.slice(0, +process.env.TODO || 8)) console.log(`   ${(x[0] * 100).toFixed(1)} cm · ${x[1]}`); };
  dice(R.tira, TIRA, 'Lo que se estira entre los muslos'); dice(R.cuello, LEJOS, 'Del cuello de la persona a la ropa');
  const sin = R.pierna.filter(x => !x[0]); if (sin.length) mal++; console.log(`${sin.length ? '✗' : '✓'} Pantalones con sus dos piernas separadas: ${R.pierna.length - sin.length} de ${R.pierna.length} ${sin.map(x => x[1]).join(', ')}`);
  const falta = R.solapa.filter(x => !x[0]); if (falta.length) mal++; console.log(`${falta.length ? '✗' : '✓'} Solapas enteras por la nuca: ${R.solapa.length - falta.length} de ${R.solapa.length} ${falta.map(x => x[1]).join(', ')}`);
  R.t.sort((a, b) => a[0] - b[0]); const ult = R.t[R.t.length - 1]; if (process.env.TODO) console.log(R.t.slice(-12).map(t => t[1] + ' ' + t[0].toFixed(0)).join(' · ')); console.log(`  Vestirse: ${R.t[R.t.length >> 1][0].toFixed(0)} ms lo normal, ${ult[0].toFixed(0)} ms el que más tarda, ${ult[1]} (la primera vez, con la prenda recién bajada)`);
  console.log(mal ? `✗ ${mal} cosas que arreglar` : '✓ Las costuras aguantan'); await n.close(); s.close(); process.exit(mal ? 1 : 0);
})();
