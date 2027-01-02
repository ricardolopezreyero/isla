// RLR · Isla La Encantada — Ricardo López Reyero
// ¿La ropa le queda perfecta a cualquier cuerpo? (en la isla no hay tallas: web/mundo/js/gente/medida.js)   node herramientas/pruebas/ajuste.cjs        un minuto
//   FOTOS=<carpeta>   deja además una foto de cada cuerpo con cuatro conjuntos
// Viste a los ocho cuerpos publicados y a doce exagerados, con todos los cortes, y revisa:
//   1. la tela se movió lo mismo que la piel (a lo más 4 mm de diferencia)   2. entre dos prendas, la de adentro no se asoma   3. lo de arriba no sobra de la cintura
//   4. las manos quedan por fuera de la falda   5. cuánto tarda en acomodarse una prenda (aquí va sin tarjeta gráfica y todo es cuenta del procesador)
const { delAvatar, lanza, _RLR } = require('./navegador.cjs'), http = require('http'), fs = require('fs'), path = require('path');
const RAIZ = path.resolve(__dirname, '../../web/mundo'), TIPO = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.wasm': 'application/wasm', '.webp': 'image/webp' };
(async () => {
  const s = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u === '/' ? path.join(__dirname, '../ropa/probador.html') : path.join(RAIZ, u); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': TIPO[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
  const n = await lanza(), c = await n.newContext({ viewport: { width: 1600, height: 760 } }), p = await c.newPage(); let mal = 0; p.on('pageerror', e => { mal++; console.log('✗', e.message); }); await delAvatar(c);
  await p.goto(`http://localhost:${s.address().port}/?an=1600&al=760`); await p.waitForFunction('window.listo', null, { timeout: 60000 });
  const r = await p.evaluate(async () => {
    const T = await import('three'), R = await import('./js/gente/ropa.js'), M = await import('./js/gente/medida.js'), G = await import('./js/gente/generador.js'), P = await import('./js/gente/pose.js'), C = await R.catalogo(), L = await G.generadas(), filas = [];
    const EXTRA = [['mucho busto', { busto: .35 }], ['cadera ancha', { cadera: .18, cintura: -.05 }], ['muy delgada', { busto: -.15, cintura: -.12, cadera: -.12, pierna: -.1 }], ['ancha', { busto: .2, cintura: .2, cadera: .2, pierna: .15 }], ['alta', { cadera: .03, talla: 1.1 }], ['chaparrita', { busto: .1, talla: .86 }]];
    const casos = []; for (const ropa of new Set(L.filter(f => !f.uniforme).map(f => f.ropa))) { const f = L.find(x => x.ropa === ropa); casos.push([ropa, f, null, '']); } for (const id of ['cuerpo', 'cuerpo_h']) for (const [q, d] of EXTRA) casos.push([q + (id === 'cuerpo' ? '' : ' (él)'), L.find(x => x.ropa === id), d, '']); for (const q of ['cuerpo', 'cuerpo_b', 'cuerpo_h', 'cuerpo_h_b']) casos.push([q + ' ligero', L.find(x => x.ropa === q), null, G.LIGERA]);
    for (const [nombre, f, forma, cual] of casos) {
      const g = await G.cuerpoDe(f.id, cual), o = g.scene, s = f.sexo, suyas = [], base = await G.cuerpoBase(s, !!cual), malla = cual ? 'baja' : 'alta'; if (forma) window.conForma(o, forma); o.traverse(m => { if (m.isSkinnedMesh && m.material.name !== 'cabeza' && m.material.name !== 'pelo') suyas.push(m); });
      const c = await M.campo(suyas, base), e = []; let lento = 0;
      // 1. ¿se movió igual que la piel? Contra los puntos de su propio cuerpo y, en los exagerados, contra la fórmula con la que se hicieron
      const a = new T.Vector3(), b = new T.Vector3(), compara = (q, w) => { const x = q.attributes.position, y = w.attributes.position; for (let i = 0; i < x.count; i += 3) e.push(a.fromBufferAttribute(x, i).distanceTo(b.fromBufferAttribute(y, i)) * 1000); };
      for (const m of suyas) { const v = base.find(x => x.material.name === m.material.name && x.geometry.attributes.position.count === m.geometry.attributes.position.count); if (v) compara(M.aLaMedida(v.geometry, c), m.geometry); }
      const cortes = Object.entries(C.cortes[s]).filter(([n, k]) => !k.sola && k.ocupa[0] !== 'pies' && [...C.prendas.values()].some(x => x.s === s && x.k === n)); let sobra = 0, cualSobra = '', asoma = 0, cualAsoma = '', manos = 0, cualManos = '';
      for (const [k, d] of cortes) {
        const q = (await R.corte(s, k))[malla], t = d.ocupa[0] === 'arriba' && !d.suelto ? M.talle(q, base, d.ocupa.includes('abajo') ? .98 : 0) : null, t0 = performance.now(), h = M.aLaMedida(q, c, t); lento = Math.max(lento, performance.now() - t0);
        // 3. a la cintura, contra su ropa pegada de diario
        if (d.ocupa.length === 1 && d.ocupa[0] === 'arriba' && M.orilla(q) < 1.05) { const an = x => { let w = 0; const p = x.attributes.position; for (let i = 0; i < p.count; i++) if (Math.abs(p.getY(i) - 1.12) < .012 && Math.abs(p.getX(i)) < .235) w = Math.max(w, Math.abs(p.getX(i))); return w; }, v = an(h) / an(suyas.find(m => m.material.name === 'camisa').geometry); if (v > sobra) { sobra = v; cualSobra = k; } }
      }
      // 2. las parejas: lo suyo con lo de la tienda, y dos de la tienda
      const uno = (k, l) => k && { [l]: [...C.prendas.values()].find(x => x.s === s && x.k === k).id }, abajo = cortes.filter(([, d]) => d.ocupa[0] === 'abajo').map(x => x[0]), arriba = cortes.filter(([, d]) => d.ocupa.join() === 'arriba').map(x => x[0]).filter(k => !/bikini|bano|tankini|pareo/.test(k));
      const pares = [...abajo.map(k => [null, k]), ...arriba.map(k => [k, null]), ...arriba.slice(0, 8).map((k, i) => [k, abajo[i % abajo.length]])];
      const radio = (gs, y0, y1) => { const r = new Float32Array(36 * 30); for (const g of gs) { const p = g.attributes.position, I = g.index.array; for (const i of new Set(I)) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); if (Math.abs(x) > .24 || y < y0 || y > y1) continue; const k = Math.floor((y - y0) / .012) * 36 + Math.floor((Math.atan2(x, z) / 6.2832 + .5) * 35.99); r[k] = Math.max(r[k], Math.hypot(x, z)); } } return r; };
      const todo = suyas.find(m => m.userData.lugar === 'todo'), parte = (g, a, b) => { const z = g.attributes._zona, s = []; for (const i of g.index.array) { const y = z.getY(i); if (y >= a && y < b) s.push(i); } return { attributes: g.attributes, index: { array: s } }; }, orillaDe = g => { let y = 9; for (const i of new Set(g.index.array)) if (Math.abs(g.attributes.position.getX(i)) < .15) y = Math.min(y, g.attributes.position.getY(i)); return y; };
      for (const [x, y] of pares) {
        const v = await R.viste(o, f, { arriba: null, abajo: null, pies: null, ...uno(x, 'arriba'), ...uno(y, 'abajo') }, { ligera: !!cual }); v.pon(); const ropas = v.mallas.filter(m => m.name === 'ropa'), A = x ? ropas[0].geometry  : todo ? parte(todo.geometry, -1, .16) : suyas.find(m => m.material.name === 'camisa').geometry, B = y ? ropas[ropas.length - 1].geometry  : todo ? parte(todo.geometry, .16, .5) : suyas.find(m => m.material.name === 'pantalon').geometry, dentro = C.cortes[s][y]?.mete && !C.cortes[s][x]?.fuera, h = dentro ? C.cortes[s][y].mete - .055 : Math.max(.9, orillaDe(A) + .035), ra = radio([A], h, h + .06), rb = radio([B], h, h + .06); let n = 0, tot = 0;
        for (let k = 0; k < ra.length; k++) if (ra[k] && rb[k]) { tot++; if ((dentro ? ra[k] - rb[k] : rb[k] - ra[k]) > .006) n++; } if (tot && n / tot > asoma) { asoma = n / tot; cualAsoma = (x || 'lo suyo') + ' + ' + (y || 'lo suyo'); } v.quita();
      }
      // 4. las manos, con todo lo que llega a la cadera
      const H = P.huesosDe(o), mz = new T.AnimationMixer(o); mz.clipAction(g.animations.find(x => x.name === 'quieto')).play();
      if (!cual) for (const k of cortes.filter(([, d]) => d.ocupa.includes('abajo')).map(x => x[0])) {
        const q = M.aLaMedida((await R.corte(s, k))[malla], c), an = M.anchos([{ isSkinnedMesh: true, visible: true, name: 'ropa', geometry: q, material: { name: 'ropa' } }]); mz.setTime(1); P.separaBrazos(o, H, an); o.updateMatrixWorld(true);
        for (const l of 'id') { a.setFromMatrixPosition(H['mano_' + l].matrixWorld); const w = an[Math.min(8, Math.max(0, Math.round((a.y - .66) / .04)))], m = (w - Math.abs(a.x)) * 1000; if (m > manos) { manos = m; cualManos = k; } }
      }
      e.sort((x, y) => x - y); filas.push({ nombre, p99: +(e[e.length * .99 | 0] || 0).toFixed(1), sobra: +sobra.toFixed(2), cualSobra, asoma: Math.round(asoma * 100), cualAsoma, manos: Math.round(manos), cualManos, ms: Math.round(lento) });
    } return filas;
  });
  const di = (bien, t) => { if (!bien) mal++; return (bien ? '' : '✗ ') + t; };
  for (const f of r) console.log(f.nombre.padEnd(20), [di(f.p99 <= 4, `sigue a la piel: ${f.p99} mm`), di(f.asoma <= 5, `se asoma ${f.asoma} %${f.asoma > 5 ? ' (' + f.cualAsoma + ')' : ''}`), di(f.sobra <= 1.16, `cintura ${f.sobra}${f.sobra > 1.16 ? ' (' + f.cualSobra + ')' : ''}`), di(f.manos <= 5, `manos ${f.manos} mm adentro${f.manos > 5 ? ' (' + f.cualManos + ')' : ''}`), `${f.ms} ms`].join(' · '));
  if (process.env.FOTOS) {
    fs.mkdirSync(process.env.FOTOS, { recursive: true }); const FORMAS = { busto: { busto: .35 }, cadera: { cadera: .18, cintura: -.05 }, delgada: { busto: -.15, cintura: -.12, cadera: -.12, pierna: -.1 }, ancha: { busto: .2, cintura: .2, cadera: .2, pierna: .15 }, alta: { talla: 1.1 }, chaparrita: { busto: .1, talla: .86 } }, D = JSON.parse(fs.readFileSync(RAIZ + '/datos/ropa.json')), de = (s, k) => D.prendas.find(x => x.s === s && x.k === k).id;
    for (const [id, s, ks] of [['v58', 'f', ['playera', 'falda_midi', 'vestido_camisero', 'noche_halter']], ['h1', 'm', ['playera', 'chino', 'camisa_lino', 'traje']]]) for (let i = 0; i < ks.length; i++) { const l = D.cortes[s][ks[i]].ocupa[0]; await p.evaluate(q => window.viste(q, { alto: .92, lejos: 6.6 }), [null, ...Object.values(FORMAS)].map((forma, j) => ({ id, forma, puesto: { arriba: null, abajo: null, pies: null, [l]: de(s, ks[i]) }, x: (j - 3) * .72 }))); await p.screenshot({ path: path.join(process.env.FOTOS, `${s}_${ks[i]}.png`), timeout: 120000 }); }
  }
  console.log(mal ? `✗ ${mal} cosas por arreglar` : '✓ la ropa le queda a todos'); await n.close(); s.close(); process.exit(mal ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
