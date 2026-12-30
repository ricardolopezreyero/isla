// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Se siente viva la gente? Arma los juegos de la playa, deja correr el mundo y revisa que cada juego avance (puntos, jugadas), que la
// gente cambie de lugar y de gesto, que nadie se quede con la mano pegada ni se hunda, y cuánto trabajo cuesta por cuadro.
//   node herramientas/pruebas/convive.cjs [carpeta de fotos] [calidad] [hora] [vistas con coma]        sin carpeta no dibuja: sólo revisa
const fs = require('fs'), path = require('path'), { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
// nombre: [ojo x, y sobre el piso, n, a dónde mira x, n, altura]
const VISTAS = { voli: [-25, 1.9, -1331, -32, -1322, 1.3], disco: [34, 1.8, -1342, 34, -1332, 1.2], ajedrez: [28, 2.2, -1256, 34, -1250, 0.7], domino: [-27, 1.7, -1239.5, -30, -1236, 0.8], picnic: [-7, 1.5, -1321.5, -10, -1318, 0.5], pintura: [17.5, 1.6, -1328, 14, -1325, 1], castillo: [5, 1.5, -1343, 2, -1340, 0.4], foto: [-6, 1.6, -1330, -2, -1326, 1], guitarra: [17, 1.6, -1311, 17, -1304, 0.7], cata: [46, 1.7, -1251, 46, -1246, 1.1], atardecer: [31, 1.6, -1339, 26, -1343, 1.1], trio: [-16, 1.6, -1286, -19, -1292, 1.1], fiesta: [6, 1.9, -1284, 0, -1291, 0.9], salsa: [-16, 1.7, -1307, -16, -1300, 1], calle: [4, 1.7, -1128, 0, -1160, 1.2], alberca: [-16, 1.7, -1160, 0, -1175, 1] };
(async () => {
  setTimeout(() => { console.error('se pasó del tiempo'); process.exit(3); }, 280000 * (+process.env.PACIENCIA || 1)).unref();
  const [, , dir = '', calidad = 'media', hora = '17', cuales = ''] = process.argv; if (dir) fs.mkdirSync(dir, { recursive: true });
  const { pagina, cierra, errores, carga } = await abre({ consulta: `calidad=${calidad}&captura=1&gente=7&hora=${hora}&juega=todo&sin=${dir ? 'arte,cuevas,rocas,arrecife,espejos,pasto,brisa,agua,lejos,fauna,sonido,casas' + (process.env.ISLA_GPU ? '' : ',vegetacion,objetos') : 'arte,cuevas,rocas,arrecife,espejos,pasto,casas,objetos,brisa,agua,lejos,fauna,sonido,vegetacion'}&cerebro=local&voz=navegador`, ancho: dir ? 1100 : 480, alto: dir ? 640 : 280, tope: 300000, pronto: true });
  let mal = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); };
  await pagina.evaluate(() => { window.V = { dib: mundo.renderer.render.bind(mundo.renderer), rev: mundo.revelado?.dibuja?.bind(mundo.revelado) }; const nada = () => {}; mundo.renderer.render = nada; if (V.rev) mundo.revelado.dibuja = nada; });      // mientras llega la gente no hace falta dibujar
  await pagina.waitForFunction('mundo.capas.gente && mundo.capas.entre_ellos', null, { timeout: 60000 }).catch(() => { console.log('la gente no montó:', errores.slice(0, 4)); process.exit(1); });
  await pagina.evaluate(async () => {
    mundo.corre(false); document.querySelector('.ayuda')?.classList.add('oculto'); V.g = mundo.capas.gente;
    V.callado = si => { const nada = () => mundo.camara.updateMatrixWorld(); mundo.renderer.render = si ? nada : V.dib; if (V.rev) mundo.revelado.dibuja = si ? nada : V.rev; };
    V.pasa = async (seg, cada) => { const n = Math.round(seg * 30); for (let i = 0; i < n; i++) { mundo.paso(1 / 30); if (cada) cada(i / 30); if (i % 45 === 0) await new Promise(r => setTimeout(r, 3)); } };
    const { altura } = await import('./js/nucleo/datos.js'); V.altura = altura; V.callado(true); for (let i = 0; i < 60 && !V.g.multitud.lista; i++) await new Promise(r => setTimeout(r, 300));
  });
  console.log(`listo en ${carga.toFixed(0)} s`);
  const ir = v => pagina.evaluate(([x, y, n, tx, tn, ty]) => { const j = mundo.jugador; j.libre = true; const h = V.altura(x, n) + y; j.pos.set(x, h - 1.65, -n); mundo.camara.position.set(x, h, -n); V.ojo = [x, h, -n, tx, V.altura(tx, tn) + ty, -tn]; mundo.jugador.actualiza = () => { mundo.camara.position.set(V.ojo[0], V.ojo[1], V.ojo[2]); mundo.camara.lookAt(V.ojo[3], V.ojo[4], V.ojo[5]); mundo.camara.updateMatrixWorld(); }; }, v);
  if (dir) for (const k of (cuales || 'voli,ajedrez,domino,picnic,alberca,calle').split(',')) {
    await ir(VISTAS[k]); await pagina.evaluate(() => V.pasa(9)); await pagina.waitForTimeout(700);
    for (let i = 0; i < 2; i++) { await pagina.evaluate(async i => { await V.pasa(i ? 3.7 : 0.4); V.callado(false); mundo.paso(1 / 30); mundo.paso(1 / 30); V.callado(true); }, i); fs.writeFileSync(path.join(dir, `${k}_${i + 1}.jpg`), await pagina.screenshot({ type: 'jpeg', quality: 86 })); }
    console.log('foto', k);
  } else {
    await ir([-4, 2, -1318, 20, -1330, 1]);
    const r = await pagina.evaluate(async () => {
      const L = V.g.juegos.lista, de = t => L.find(A => A.tipo === t), en = {}, gestos = new Set(), donde = new Map(); let ms = 0, n = 0, hundidos = 0, puntos = 0, antes = 0; const a = V.g.actualiza.bind(V.g);
      V.g.actualiza = (dt, t) => { const t0 = performance.now(); a(dt, t); ms += performance.now() - t0; n++; };
      const mira = () => { for (const o of V.g.personas) { if (!o.visible || !o.obj) continue; if (!donde.has(o)) donde.set(o, o.pos.clone()); const G = o.g; if (G.gesto.g) gestos.add(G.gesto.g.nombre); if (G.postura.g) gestos.add(G.postura.g.nombre); if (o.fase2) o.dioVuelta = true; const m = (o.lista[0].updateWorldMatrix(true, false), o.lista[0].matrixWorld.elements), p = { x: m[12], y: m[13], z: m[14] }; if (!Number.isFinite(p.y) || p.y < V.altura(p.x, -p.z) - 0.2) hundidos++; } const v = de('voli'); if (v?.puntos) { const s = v.puntos[0] + v.puntos[1]; if (s !== antes) { puntos++; antes = s; } } };
      await V.pasa(3); ms = n = 0; let k = 0; await V.pasa(70, () => { if (k++ % 6 === 0) mira(); });
      const libres = [0, 0]; for (const [o, p] of donde) if (!o.actua && (o.modo === 'pie' || o.modo === 'camina')) { libres[1]++; if (o.pos.distanceTo(p) > 0.6 || o.dioVuelta) libres[0]++; }
      return { juegos: L.map(A => [A.id, A.activo, !!A.nace, A.gente.length]), ms: ms / n, visibles: donde.size, libres, gestos: [...gestos], hundidos, puntos, jugada: de('ajedrez')?.idx, cosas: V.g.util.grupo.children.length };
    });
    dice(r.juegos.every(j => j[1]), `${r.juegos.length} juegos armados: ${r.juegos.map(j => j[0] + (j[2] ? '' : ' (lejos)')).join(', ')}`);
    dice(r.puntos > 0 || calidad === 'baja' && r.puntos >= 0, `voleibol: ${r.puntos} puntos en 70 s`); dice(r.gestos.length > 40, `${r.gestos.length} gestos distintos: ${r.gestos.join(' ')}`);
    dice(r.libres[0] > r.libres[1] * 0.4, `de los que andan sueltos, ${r.libres[0]} de ${r.libres[1]} cambiaron de lugar`);
    await ir([-14, 2, -1150, 10, -1180, 1]);          // segunda parada: la alberca
    const c = await pagina.evaluate(async () => { const s = { pausan: new Set(), levantan: new Set(), cambian: new Set(), platican: new Set(), visto: new Set(), sentados: new Set() }, era = new Map(); let k = 0; await V.pasa(60, () => { if (k++ % 6) return; for (const o of V.g.personas) { if (!o.visible || !o.obj || o.d2 > 1600) continue; s.visto.add(o); if (o.modo === 'sentado') s.sentados.add(o); if (o.pausa > 0) s.pausan.add(o); if (o.alza > 0.5) s.levantan.add(o); const i = o.sit?.i; if (era.has(o) && era.get(o) !== i) s.cambian.add(o); era.set(o, i); if (o.grupo?.q >= 0) s.platican.add(o); } }); return Object.fromEntries(Object.entries(s).map(([k, v]) => [k, v.size])); });
    dice(c.platican > 1 && c.cambian + c.levantan + c.pausan > 1, `en la alberca, de ${c.visto}: ${c.platican} platican, ${c.pausan} se detienen a algo, ${c.cambian} de ${c.sentados} sentados cambian de postura y ${c.levantan} se levantan`);
    // De noche: las fogatas de la arena con gente (y dos lugares libres en cada una), de día vacías; y a cenar nadie va de short
    await ir([-250, 3, -1290, -260, -1300, 1]);
    const f = await pagina.evaluate(async () => {
      const G = V.g, sillas = G.asientos.filter(a => a.fogata != null), c = sillas[0].pos, j = mundo.jugador, h0 = mundo.amb.hora, cuenta = () => sillas.filter(a => a.ocupado).length, n = {};
      j.pos.set(c.x + 3, c.y, c.z + 3); V.ojo = [c.x + 3, c.y + 1.6, c.z + 3, c.x, c.y + 0.8, c.z];      // la cámara la lleva V.ojo
      for (const h of [21, 12]) { mundo.amb.fijaHora(h); await V.pasa(4); n[h] = cuenta(); }
      mundo.amb.fijaHora(h0); const cena = G.personas.filter(o => !o.staff && o.lugar === 'restaurante'), fichas = G.multitud.fichas;
      return { lugares: sillas.length, noche: n[21], dia: n[12], cena: cena.length, sport: cena.filter(o => /short|bermuda|playera|sin mangas|lentes de sol/.test(fichas.get(o.archivo)?.descripcion || '')).length };
    });
    dice(f.noche >= (calidad === 'baja' ? 3 : 5) && f.dia === 0 && f.noche < f.lugares, `fogatas de la arena: ${f.noche} sentados a las 21 y ${f.dia} a mediodía, de ${f.lugares} lugares`); dice(f.cena > 5 && !f.sport, `en el restaurante, ${f.cena} huéspedes y ${f.sport} vestidos de playa`);
    dice(!r.hundidos, `hundidos o rotos: ${r.hundidos}`); console.log(`  trabajo de la gente: ${r.ms.toFixed(2)} ms por cuadro`);
  }
  await cierra(); dice(!errores.length, `errores: ${errores.length} ${errores.slice(0, 6).join(' | ')}`); process.exit(mal ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 900)); process.exit(2); });
