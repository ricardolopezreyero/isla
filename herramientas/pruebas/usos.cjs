// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Se puede usar todo lo que dice la tabla? Va a una cosa de cada uso (web/mundo/js/objetos/usos_tabla.js), revisa que el aviso la ofrezca,
// la usa, comprueba que cambie, la deshace y comprueba que quede como estaba. También: que un asiento ocupado no se ofrezca, que sentarse
// y levantarse funcione, que usar y deshacer muchas veces no llene la memoria y que, sin nada en uso, no se dibuje ni una pieza de más.
// Y los cajones (objetos/cajones.js): que ningún frente de la isla esté vacío, abre uno de cada tipo, toma y suelta CADA cosa y comprueba que
// regresa exactamente a su lugar; que el séptimo abierto cierre al más viejo; que al irte se suelte sola; y que nada pese de más.
//   node herramientas/pruebas/usos.cjs [uso,uso…]        no dibuja: sólo revisa lo que pasa
//   node herramientas/pruebas/usos.cjs cajones           nada más los cajones
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const cuales = process.argv[2]?.split(',') || null, solos = cuales?.[0] === 'cajones';
  const { pagina, cierra, errores } = await abre({ consulta: 'solo=terreno,edificios,lejos,playa,luces,brisa,objetos,yo,sonido,bebidas,usos&calidad=media&captura=1&hora=20', ancho: 320, alto: 180, tope: 600000 });
  const r = solos ? null : await pagina.evaluate(async cuales => {
    const mira = () => mundo.camara.updateMatrixWorld(); mundo.renderer.render = mira; if (mundo.revelado) mundo.revelado.dibuja = mira; mundo.corre(false);
    const U = mundo.capas.usos, j = mundo.jugador, V = mundo.THREE.Vector3, ya = t => new Promise(r => setTimeout(r, t)), mal = [], n = U.cuenta(), dt = 1 / 30;
    const pasa = async seg => { for (let i = 0, l = Math.ceil(seg / dt); i < l; i++) mundo.paso(dt); await ya(2); };
    // Se para enfrente; si ahí hay muro (o es otro cuarto), prueba de los otros lados
    const ve = async c => { for (const g of [0, 180, 90, -90]) { const f = new V(0, 0, -1).applyQuaternion(c.giro).applyAxisAngle(new V(0, 1, 0), g * Math.PI / 180); j.velY = 0; j.pos.set(c.pos.x + f.x * 0.7, 0, c.pos.z + f.z * 0.7); j.pos.y = j._suelo(j.pos.x, j.pos.z, c.pos.y - (c.nombre === 'ventilador' ? 1.2 : 0.3)); mundo.camara.position.set(j.pos.x, j.pos.y + 1.6, j.pos.z); U.busca(); if (mundo.interacciones.includes(c.it)) break; } };
    const piezas = () => { let k = 0; mundo.montador.vivas.get('usos').grupo.traverseVisible(o => { if (o.isMesh || o.isPoints) k++; }); return k; };
    const VACIAS = piezas(), memoria = () => { const g = new Set(); mundo.montador.vivas.get('usos').grupo.traverse(o => { if (o.geometry) g.add(o.geometry); g.add(o); }); return g.size; }; if (VACIAS) mal.push(`sin usar nada ya hay ${VACIAS} piezas a la vista`);
    // Lo que tarda cada uso en acabar solo, con margen
    const SOLO = { sirve: 2.6, contesta: 3.6, melodia: 3.9, sacude: 1.3, aprieta: 0.5, golpea: 1.3, hojea: 1, gira: 14, rueda: 14, voltea: 1.2, entrega: 2, prueba: 3.4, pica: 0.5, rocia: 1.2 };
    let hechos = 0, objetos = 0;
    for (const f of U.USOS) {
      if (cuales && !cuales.includes(f.id)) continue;
      objetos += n[f.id]; const c = U.una(f.id); if (!c) { mal.push(`${f.id}: no hay ninguno en el mundo`); continue; }
      await ve(c); if (!U.cerca.includes(c)) mal.push(`${f.id}: no se encuentra al llegar`); const t0 = c.it.texto(); if (!t0) mal.push(`${f.id}: no ofrece nada`);
      if (!mundo.interacciones.includes(c.it) && t0) mal.push(`${f.id}: no sale el aviso`);
      const antes = c.uso, veces = U.usadas[f.id] || 0; await U.usa(c); const dura = (f.dura || 0.65) + (f.espera || 0) + 0.2; await pasa(Math.max(dura, SOLO[f.hace] || 0));
      if ((U.usadas[f.id] || 0) !== veces + 1) mal.push(`${f.id}: no respondió`);
      const cambia = !['sirve', 'contesta', 'melodia', 'sacude', 'aprieta', 'golpea', 'hojea', 'gira', 'rueda', 'entrega', 'prueba', 'pica', 'rocia', 'lee'].includes(f.hace);
      if (cambia) {
        if (c.uso === antes) mal.push(`${f.id}: no cambió de estado`); if (c.k !== c.uso) mal.push(`${f.id}: la animación no llegó (${c.k.toFixed(2)})`);
        if (f.hace === 'riega') await pasa(1);
        await U.usa(c); await pasa(Math.max(dura, SOLO[f.hace] || 0)); if (f.hace !== 'voltea' && c.uso !== antes) mal.push(`${f.id}: no se deshizo`);
      }
      if (c.grupo?.children.length) c.grupo.traverse(o => { if (!o.position.toArray().every(Number.isFinite) || !o.scale.toArray().every(Number.isFinite)) mal.push(`${f.id}: una pieza se fue a la nada`); });
      hechos++;
    }
    // El servicio: pides algo, lo traes en la mano, lo dejas en un asiento de los que le tocan, lo recoges y lo devuelves
    for (const [id, tipos] of [['pedir_toalla', ['camastro']], ['pedir_almohada', ['hamaca', 'camastro']], ['pedir_cobija', ['silla']]]) {
      if (cuales && !cuales.includes(id)) continue; const S = U.servicio, c = U.una(id), f = c?.fila; if (!c) continue;
      if (S.mano) { const d = S.mano.de; await ve(d); await U.usa(d); await pasa(2); } if (S.mano) mal.push(`${id}: la mano no quedó libre`);
      await ve(c); await U.usa(c); await ya(300); await pasa(2.2); if (S.mano?.da !== f.da) { mal.push(`${id}: no llegó a la mano`); continue; } if (c.it.texto() !== f.texto[1]) mal.push(`${id}: no ofrece devolver`);
      for (const tipo of tipos) {
        const a = U.sillas.find(s => s.tipo === tipo && s.rumbo !== undefined && !s.ficha?.ocupado); if (!a) { mal.push(`${id}: no hay ${tipo}`); continue; }
        j.pos.set(a.pos.x + 0.9, a.pos.y - 0.3, a.pos.z); mundo.camara.position.set(j.pos.x, j.pos.y + 1.6, j.pos.z); await pasa(0.6); const t = S.aviso.texto(); if (!t) { mal.push(`${id}: no se puede dejar en ${tipo}`); continue; }
        S.aviso.accion(); await ya(400); await pasa(0.6); if (S.mano || !S.puestas.length) mal.push(`${id}: no se quedó en ${tipo}`); if (!S.aviso.texto().startsWith('Recoger')) mal.push(`${id}: no ofrece recogerla`);
        S.aviso.accion(); await ya(300); await pasa(1.2); if (S.mano?.da !== f.da || S.puestas.length) mal.push(`${id}: no se pudo recoger`);
      }
      await ve(c); await U.usa(c); await pasa(1); if (S.mano) mal.push(`${id}: no se pudo devolver`);
    }
    if (U.servicio.mano) { const d = U.servicio.mano.de; await ve(d); await U.usa(d); await pasa(1); }
    // Se queda como lo dejaste aunque te vayas y regreses
    if (!cuales) {
      const c = U.una('caja_fuerte'); await ve(c); await U.usa(c); await pasa(2); const p = j.pos.clone(); j.pos.x += 300; await pasa(0.6); const escondida = !c.grupo.visible; j.pos.copy(p); await pasa(0.6);
      if (!escondida) mal.push('la caja abierta se sigue dibujando desde lejos'); if (!c.uso || !c.grupo.visible) mal.push('la caja no se quedó abierta al regresar'); await U.usa(c); await pasa(2);
      // Asientos: uno ocupado no se ofrece; uno libre te sienta y te levanta
      const s = U.sillas.find(s => s.rumbo !== undefined); s.ficha ??= { ocupado: null }; const era = s.ficha.ocupado; j.pos.copy(s.pos); mundo.camara.position.copy(s.pos); s.ficha.ocupado = true; U.busca(); if (mundo.interacciones.includes(s.it) || U.sienta(s)) mal.push('ofrece un asiento ocupado');
      s.ficha.ocupado = era || null; U.busca(); if (!mundo.interacciones.includes(s.it)) mal.push('no ofrece un asiento libre');
      s.it.accion(); await pasa(1); if (!mundo.capas.yo.sentado) mal.push('no te sientas'); if (!s.ficha.ocupado) mal.push('tu asiento no queda apartado'); mundo.capas.yo.levanta(); await pasa(1); if (mundo.capas.yo.sentado || s.ficha.ocupado) mal.push('no te levantas');
      // Memoria: abrir y cerrar lo mismo 40 veces no deja nada
      const g0 = memoria(), h0 = U.cosas.size; for (let i = 0; i < 40; i++) { await U.usa(c); await pasa(2); } if (memoria() > g0 || U.cosas.size > h0) mal.push(`la memoria crece: piezas ${g0} → ${memoria()}, cosas ${h0} → ${U.cosas.size}`);
    }
    j.pos.set(0, 60, 0); await pasa(3); const quedan = piezas(); if (quedan > VACIAS) mal.push(`al irte se siguen dibujando ${quedan} piezas`);
    // Buscar lo cercano tiene que ser casi gratis
    const c = U.una('lampara_buro'); await ve(c); const t0 = performance.now(); for (let i = 0; i < 400; i++) U.busca(); const ms = (performance.now() - t0) / 400;
    return { hechos, objetos, n, mal, ms, asientos: U.sillas.length, sonidos: mundo.capas.sonido?.toques, avisos: mundo.interacciones.length };
  }, cuales);
  // ── Los cajones ──
  const k = cuales && !solos ? null : await pagina.evaluate(async () => {
    const mira = () => mundo.camara.updateMatrixWorld(); mundo.renderer.render = mira; if (mundo.revelado) mundo.revelado.dibuja = mira; mundo.corre(false);
    const U = mundo.capas.usos, K = await U.pideCajones(), j = mundo.jugador, dt = 1 / 30, mal = [], ya = t => new Promise(r => setTimeout(r, t));
    const pasa = async seg => { for (let i = 0, l = Math.ceil(seg / dt); i < l; i++) mundo.paso(dt); await ya(0); };
    const llega = (c, d = 0.75) => { j.velY = 0; j.vel.set(0, 0); j.pos.set(c.enSitio.x + c.hacia.x * d, 0, c.enSitio.z + c.hacia.z * d); j.pos.y = j._suelo(j.pos.x, j.pos.z, c.enSitio.y + 0.3); mundo.camara.position.set(j.pos.x, j.pos.y + j.ojos, j.pos.z); };
    await K.pideTablas(); const { datos, muebles } = K, tipos = new Map(), todas = new Map(), lugares = [], n = K.cuenta();
    // Ninguno vacío: en ningún modelo, en ninguna de sus cuatro vueltas
    for (const [modelo, l] of Object.entries(muebles.lugares)) l.forEach((q, i) => muebles.muebles[q[0]].f.forEach((f, x) => { for (const c of [datos.juegos[datos.lugares[modelo][i][1]]?.[x]].flat()) if (!datos.cajones[c]?.o.length) mal.push(`vacío: ${modelo} ${q[0]} frente ${x}`); }));
    // Un recorrido por la isla entera: qué frentes hay de cada tipo y en cuál está cada cosa
    const { modeloDe } = await import('./js/nucleo/anclas.js');
    mundo.D.piezas.forEach((p, a) => { const modelo = modeloDe(p), l = muebles.lugares[modelo]; if (!l) return; for (let i = 0; i < l.length; i++) lugares.push([a, modelo, i, l[i][0]]); });
    for (const [a, modelo, i, clave] of lugares) K.frente(a, modelo, i).forEach((c, x) => { if (!tipos.has(`${clave} ${x}`)) tipos.set(`${clave} ${x}`, c); for (const o of c.cont.o) if (!todas.has(o[0])) todas.set(o[0], c); });
    // Uno de cada tipo: se ofrece, abre, pesa lo que debe, cierra
    let peor = 0, llamadas = 0, sinAviso = 0;
    for (const [t, c] of tipos) {
      let sale = false; for (const d of [0.75, 1.1, 0.5]) { llega(c, d); await pasa(0.3); if (mundo.interacciones.includes(c.it) && c.it.texto()) { sale = true; break; } } if (!sale) { mal.push(`${t}: no se ofrece desde ningún lado (${c.id})`); sinAviso++; }
      await K.usa(c); await pasa(1.2); if (!c.uso || c.k !== 1) mal.push(`${t}: no abrió`); let l = 0, tr = 0; c.grupo?.traverse(o => { if (o.isMesh) { l++; tr += o.geometry.index.count / 3; } }); peor = Math.max(peor, tr); llamadas = Math.max(llamadas, l);
      await K.usa(c); await pasa(1.2); if (c.uso || c.k || c.grupo.visible) mal.push(`${t}: no cerró`);
    }
    if (llamadas > 6) mal.push(`un cajón pide ${llamadas} llamadas`); if (peor > 25000) mal.push(`un cajón pesa ${peor} triángulos`);
    // Cada cosa de la isla: se toma, se suelta y regresa exacta
    const porCajon = new Map(); for (const [id, c] of todas) { if (!porCajon.has(c)) porCajon.set(c, []); porCajon.get(c).push(id); }
    const foto = c => { let h = 0; c.donde.traverse(o => { if (o.isMesh && o.geometry.index && (o.name === 'tesoro' || o.name === 'cristal')) for (const x of o.geometry.index.array) h = Math.imul(h ^ x, 16777619) | 0; }); return h; }; let tomadas = 0;
    for (const [c, ids] of porCajon) {
      llega(c, c.cajon ? c.sale + 0.3 : 0.7); await K.usa(c); await pasa(1.1); const antes = foto(c);
      for (const id of ids) {
        const x = c.cosas.find(o => o.id === id); if (!x) { mal.push(`${id}: no está en su cajón`); continue; } const m0 = x.m.clone(); llega(c, c.cajon ? c.sale + 0.3 : 0.7); await pasa(0.27);
        if (!x.it.texto().startsWith('Tomar ')) mal.push(`${id}: no dice «Tomar»`); if (!mundo.interacciones.includes(x.it)) mal.push(`${id}: no sale el aviso`);
        if (!await K.toma(x)) { mal.push(`${id}: no se dejó tomar`); continue; } await pasa(1); const M = K.mano; if (!M || M.k < 1) mal.push(`${id}: no llegó a la mano`); if (foto(c) === antes) mal.push(`${id}: está en la mano y también en el cajón`); if (await K.toma(c.cosas[0])) mal.push('dejó tomar dos a la vez');
        K.gracia(); await pasa(0.3); M?.cuerpo.g.traverse(o => { if (!o.matrixWorld.elements.every(Number.isFinite)) mal.push(`${id}: una parte se fue a la nada`); });
        if (!mundo.interacciones.some(i => i.manda && i.texto().startsWith('Soltar '))) mal.push(`${id}: no ofrece soltar`); K.suelta(); await pasa(0.8); if (K.mano) { mal.push(`${id}: no se soltó`); K.suelta(true); }
        if (x.fuera || foto(c) !== antes || !x.m.equals(m0)) mal.push(`${id}: no regresó a su lugar`); tomadas++;
      }
      await K.usa(c); await pasa(1);
    }
    // El séptimo cierra al más viejo; al irte, lo de la mano se suelta solo
    const siete = [...tipos.values()].slice(0, 7); for (const c of siete) { await K.usa(c); await pasa(0.2); } await pasa(1.2); if (K.abiertos.length !== 6 || siete[0].uso || siete[0].k) mal.push(`con siete quedaron ${K.abiertos.length} abiertos`);
    const c = siete[6]; llega(c); await pasa(0.3); await K.toma(c.cosas[0]); await pasa(1); j.pos.x += c.hacia.x * 2.4; j.pos.z += c.hacia.z * 2.4; await pasa(1.5); if (K.mano) mal.push('te vas y se queda en la mano');
    for (const c of [...K.abiertos]) await K.usa(c); await pasa(1.5);
    // Memoria: con todo cerrado sólo queda guardado lo de los últimos
    let grupos = 0; mundo.escena.traverse(o => { if (o.name?.startsWith('cajon:') || o.name === 'en la mano') grupos++; }); if (grupos > 10) mal.push(`quedaron ${grupos} cajones en la memoria`);
    llega(c); await pasa(0.3); const t0 = performance.now(); for (let i = 0; i < 400; i++) U.busca(); const ms = (performance.now() - t0) / 400;
    return { mal, n, tipos: tipos.size, tomadas, enIsla: todas.size, hechas: Object.keys(datos.cosas).length, peor, llamadas, ms, grupos };
  });
  if (k) console.log(`${k.n.frentes} frentes en ${k.n.muebles} muebles, ninguno vacío · ${k.tipos} tipos abiertos · ${k.tomadas} cosas tomadas y devueltas (de ${k.hechas} que hay; ${k.enIsla} están puestas) · el más pesado: ${k.peor} triángulos, ${k.llamadas} llamadas · buscar: ${k.ms.toFixed(2)} ms`);
  const mal = [...r?.mal || [], ...k?.mal || []];
  if (r) console.log(`${r.hechos} usos probados · ${r.objetos} cosas que responden y ${r.asientos} asientos · buscar lo de junto: ${r.ms.toFixed(2)} ms, cuatro veces por segundo`);
  if (r) console.log(Object.entries(r.n).map(([k, v]) => `${k} ${v}`).join(' · '));
  for (const m of mal.slice(0, 60)) console.log('✗', m); if (errores.length) console.log('errores:', errores.slice(0, 8));
  await cierra(); const bien = !mal.length && !errores.length; console.log(bien ? '✓ todo se puede usar' : '✗ hay algo que no'); process.exit(bien ? 0 : 1);
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(2); });
