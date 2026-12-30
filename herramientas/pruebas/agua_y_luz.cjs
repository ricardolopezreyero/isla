// RLR · Isla La Encantada — Ricardo López Reyero
// Llaves y apagadores: que cada botón haga lo suyo, que todo se quede como lo dejaron y que el servicio cumpla su rutina.
//   · regadera: presión a la izquierda, temperatura a la derecha, tres niveles que sí cambian el agua · lavabo, tarja y tina: dos palanquitas
//   · picar cerca de un botón pica ése (zona de 44 px en un celular a un metro), nunca el de junto
//   · al alejarse se suelta el dibujo y al volver, o al recargar la página, sigue igual
//   · el servicio prende y apaga según gente/rutinas.js; lo manual manda hasta el siguiente paso; cuartos y villas no se tocan
//   · una llave olvidada en un área común se cierra; en un cuarto, no
//   node herramientas/pruebas/agua_y_luz.cjs        no dibuja: sólo revisa lo que pasa
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
const arma = () => {
  const mira = () => mundo.camara.updateMatrixWorld(); mundo.renderer.render = mira; if (mundo.revelado) mundo.revelado.dibuja = mira; mundo.corre(false);
  const C = mundo.capas, j = mundo.jugador, B = C.botones, ya = t => new Promise(r => setTimeout(r, t)), dt = 1 / 20;
  const T = window.T = { mal: [], bien: 0, si(ok, t) { if (ok) T.bien++; else T.mal.push(t); }, async pasa(s) { for (let i = 0, n = Math.ceil(s / dt); i < n; i++) { mundo.paso(dt); if (i % 20 === 19) await ya(1); } await ya(4); } };
  /** Se para enfrente de un tablero, a `d` metros y mirándolo; con `k`, mirando esa tecla. */
  T.frente = async (t, d = 0.75, k = null) => { j.libre = false; j.velY = 0; j.pos.set(t.pos.x - t.sin * d, t.pos.y - 1.15, t.pos.z - t.cos * d); { const x = j.pos.x, z = j.pos.z; for (let i = 0; i < 80; i++) { j.libre = true; j.pos.set(x, t.pos.y, z); mundo.paso(1 / 20); const y = j._suelo(x, z, t.pos.y - 0.4); j.libre = false; j.velY = 0; j.pos.set(x, y, z); if (t.pos.y - y < 1.7) break; await ya(250); } }      // espera a que llegue el piso de ese edificio
    T.apunta(k ? k.pos : t.pos); await T.pasa(0.5); for (let i = 0; i < 40 && !(t.teclas && B.cerca.includes(t)); i++) await T.pasa(0.2); if (!t.teclas) { T.mal.push(`no aparecen los botones de ${t.pos.toArray().map(v => v.toFixed(1))}; el visitante quedó en ${j.pos.toArray().map(v => v.toFixed(1))}`); t.arma(); } T.apunta(k ? k.pos : t.pos); mundo.paso(0); };
  T.apunta = p => { const y = j.pos.y + j.ojos, dx = p.x - j.pos.x, dz = p.z - j.pos.z; j.rumbo = Math.atan2(dx, -dz); j.incl = Math.atan2(p.y - y, Math.hypot(dx, dz)); };
  /** Mira una tecla y la pica, como el visitante. Devuelve lo que decía. */
  T.pica = async k => { T.apunta(k.pos); mundo.paso(0); mundo.paso(0); const it = B.mira(); if (!it || it.tecla !== k) { T.mal.push(`apuntando a «${k.texto()}» sale ${it ? '«' + it.texto() + '»' : 'nada'}`); return ''; } const t = it.texto(); it.accion(); await T.pasa(0.3); return t; };
  /** El agua se dibuja por primera vez hasta que la tarjeta gráfica la preparó (nada entra en frío). Aquí el tiempo corre de golpe: hay que esperarla. */
  T.lista = async q => { for (let i = 0; i < 1200 && !q.lista; i++) { mundo.paso(0); await ya(50); } T.si(!!q.lista, `${q.clase}: el agua nunca se dibujó`); };
  T.mueble = (clase, pieza, n = 0) => C.agua.lista.filter(m => m.clase === clase && m.a.pieza.id === pieza)[n];
  T.lejos = async () => { j.libre = true; j.pos.set(-3000, 200, -3000); await T.pasa(1); };
};
(async () => {
  const consulta = 'solo=terreno,caminos,edificios,lejos,botones,luces,brisa,objetos,casas,agua,gente,yo,sonido,rondas,usos&calidad=media&captura=1&hora=12&gente=7';
  const { pagina, cierra, errores } = await abre({ consulta, ancho: 390, alto: 700, tope: 900000 });
  await pagina.evaluate(arma);
  const r = await pagina.evaluate(async () => {
    const { capas: C, estados: E, jugador: j } = mundo, B = C.botones, A = C.agua, L = C.luces, dice = {};
    // ── Regadera ──
    const m = T.mueble('regadera', 'suite'), [P, Q] = m.tableros; await T.frente(P, 0.9); const x = k => k.pos.clone().project(mundo.camara).x;
    T.si(P.lado > 0 && x(P.teclas[0]) < x(Q.teclas[0]), 'la presión no quedó a la izquierda y la temperatura a la derecha');
    const caudal = [], sale = [], textos = [];
    for (let i = 0; i < 3; i++) { textos.push(await T.pica(P.teclas[0])); if (!i) await T.lista(m); await T.pasa(5); caudal.push(m.caudal); sale.push(m.v0); T.si(P.piezas.slice(3, 6).filter(p => p.brillo > 1).length === i + 1, `con presión ${i + 1} no hay ${i + 1} luces`); }
    T.si(caudal[0] > 0.2 && caudal[1] > caudal[0] + 0.2 && caudal[2] > caudal[1] + 0.2 && sale[2] > sale[1] && sale[1] > sale[0], `los tres niveles no se distinguen: ${caudal.map(v => v.toFixed(2))}`);
    T.si(textos[0] === 'Abrir el agua' && textos[1] === 'Más presión', `dice «${textos}»`); await T.pica(P.teclas[0]); T.si(m.p === 3, 'pasa de 3');
    const vapores = []; for (let i = 0; i < 3; i++) { await T.pica(Q.teclas[0]); await T.pasa(9); vapores.push(m.vaho); } T.si(vapores[0] < vapores[1] && vapores[1] < vapores[2] && m.temp === 6, `el vapor no sube con lo caliente: ${vapores.map(v => v.toFixed(2))}`);
    for (let i = 0; i < 6; i++) await T.pica(Q.teclas[1]); await T.pasa(18); T.si(m.temp === 0 && m.vaho < 0.02, `fría y todavía echa vapor (${m.vaho.toFixed(2)})`); T.si(m.p === 3, 'cambiar la temperatura movió la presión');
    const vs = Object.values(mundo.capas.agua.NIVELES.SUENA); T.si(vs[1] < vs[2] && vs[2] < vs[3], 'el sonido no crece con la presión');
    // ── Fácil de picar: 22 px alrededor de cada botón en un celular a un metro; entre dos, gana el más cercano ──
    { let fallas = 0, n = 0; await T.frente(P, 1.0); const W = innerWidth / 2, H = innerHeight / 2, en = k => { const v = k.pos.clone().project(mundo.camara); return [W + v.x * W, H - v.y * H]; }, todas = [...P.teclas, ...Q.teclas].filter(k => Math.abs(en(k)[0] - W) < W - 24); let ultima = null; const guarda = todas.map(k => k.accion); todas.forEach(k => { k.accion = () => { ultima = k; }; });
      for (const k of todas) for (const [dx, dy] of [[0, 0], [21, 0], [-21, 0], [0, 21], [0, -21]]) { const [a, b] = en(k), px = a + dx, py = b + dy; ultima = null; const toco = B.toca(px, py); n++; const cerca = todas.slice().sort((p, q) => Math.hypot(en(p)[0] - px, en(p)[1] - py) - Math.hypot(en(q)[0] - px, en(q)[1] - py))[0]; if (!toco || ultima !== cerca) fallas++; }
      todas.forEach((k, i) => { k.accion = guarda[i]; }); T.si(todas.length >= 2 && !fallas, `${fallas} de ${n} toques cerca de un botón fallaron (${todas.length} botones a la vista)`); dice.toques = n; }
    // ── Lavabo, tarja y tina ──
    for (const [clase, pieza] of [['lavabo', 'suite'], ['tarja', 'villa_3'], ['tarja', 'restaurante'], ['tina', 'suite']]) {
      const q = T.mueble(clase, pieza); if (!q) { dice.faltan = [...(dice.faltan || []), `${clase} en ${pieza}`]; continue; }
      const t = q.tableros[0]; await T.frente(t, clase === 'tina' ? 0.6 : 0.62); T.si(x(t.teclas[0]) < x(t.teclas[2]), `${clase}: la caliente no quedó a la izquierda`);
      const g = []; for (let i = 0; i < 3; i++) { await T.pica(t.teclas[0]); if (!i) await T.lista(q); await T.pasa(1.5); g.push(q.caudal); } T.si(q.c === 3 && q.f === 0 && g[0] < g[1] && g[1] < g[2], `${clase} de ${pieza}: la caliente no sube por escalones (${g.map(v => v.toFixed(2))})`); T.si(t.piezas[1].rx > 0.3 && t.piezas[7].rx < -0.3, `${clase}: la palanquita no subió`);
      await T.pica(t.teclas[2]); T.si(q.f === 1 && q.c === 3, `${clase}: la fría movió otra cosa`); for (let i = 0; i < 3; i++) await T.pica(t.teclas[1]); await T.pica(t.teclas[3]); await T.pasa(2); T.si(!q.abierto && q.flujo < 0.05, `${clase} de ${pieza}: no cerró`);
    }
    { const q = T.mueble('tina', 'villa_3'); await T.frente(q.tableros[0], -1.15); await T.pica(q.tableros[0].teclas[0]); await T.pica(q.tableros[0].teclas[0]); await T.pica(q.tableros[0].teclas[0]); await T.lista(q); await T.pasa(75); T.si(q.nivel === 1 && q.abierto, 'la tina llena se cerró sola'); q.tableros[0].teclas[4].accion(); T.si(q.vacia, 'no quita el tapón'); }
    // ── Casas del árbol y muchas abiertas a la vez ──
    { const q = T.mueble('regadera', 'casa1'); T.si(!!q && A.lista.filter(m => m.a.pieza.tipo === 'casa_arbol').length === 6, 'falta la regadera de alguna casa del árbol'); }
    { const l = A.lista.filter(m => m.clase === 'regadera' && m.a.pieza.id === 'ala_1' && Math.abs(m.pos.y - A.lista.find(x => x.a.pieza.id === 'ala_1' && x.clase === 'regadera').pos.y) < 1).slice(0, 8); for (const q of l) E.pon(q.id, 20, 'yo'); j.libre = true; j.pos.copy(l[2].centro); await T.pasa(3); await new Promise(r => setTimeout(r, 300)); await T.pasa(2);
      const ve = A.lista.filter(m => m.grupo?.visible && m.clase === 'regadera'), piezas = Math.max(0, ...ve.map(m => { let n = 0; m.grupo.traverseVisible(o => { if (o.isMesh) n++; }); return n; })); dice.abiertas = `${l.length} abiertas en un piso → ${ve.length} dibujadas, ${piezas} llamadas cada una`; T.si(ve.length >= 1 && ve.length <= 2 && piezas <= 3, dice.abiertas); for (const q of l) E.quita(q.id); }
    // ── Se queda como lo dejaste ──
    E.pon(m.id, 2 * 7 + 5, 'yo'); const lav = T.mueble('lavabo', 'suite', 1); E.pon(lav.id, 6, 'yo'); await T.lejos(); T.si(!m.grupo && !m.cree, 'lejos no soltó su dibujo'); T.si(E.lee(m.id) === 19, 'lejos se olvidó');
    await T.frente(P, 0.9); await T.pasa(0.6); T.si(m.p === 2 && m.temp === 5 && m.flujo === 1 && m.grupo, 'al volver no estaba corriendo');
    return dice;
  });
  const luz = await pagina.evaluate(async () => {
    const { capas: C, estados: E, jugador: j, amb } = mundo, B = C.botones, L = C.luces, dice = {}, zona = (pieza, z) => [...L.zonas.values()].find(q => q.pieza.id === pieza && q.zona === z);
    const placa = z => tableroDe(L.placa(z.lugar, z.caja.centro));
    const tableroDe = a => { j.libre = true; j.pos.copy(a.pos); j.pos.y += 0.3; B.busca(); mundo.paso(0); B.busca(); return B.cerca.find(t => t.pos === a.pos); };
    // ── Apagador de un cuarto ──
    const h = zona('ala_2', 'h103'); amb.fijaHora(12); let t = placa(h); await T.frente(t, 0.7); T.si(L.valor(h.lugar) === null && L.nivel(h.lugar) < 0.05, 'de día el cuarto amanece prendido');
    const d1 = await T.pica(t.teclas[0]); T.si(d1 === 'Prender la luz' && L.valor(h.lugar) === 1 && L.nivel(h.lugar) === 1, `la tecla de arriba no prendió (${d1}, ${L.valor(h.lugar)})`); await T.pica(t.teclas[2]); T.si(L.valor(h.lugar) === 3, 'la luz suave no se suma'); await T.pica(t.teclas[1]); T.si(L.valor(h.lugar) === 2, 'apagar una apagó la otra'); await T.pica(t.teclas[3]); T.si(L.valor(h.lugar) === 0, 'no apagó');
    for (const hora of [20, 23, 3, 9]) { amb.fijaHora(hora); await T.pasa(1); } T.si(L.valor(h.lugar) === 0, 'alguien tocó la luz de un cuarto ocupado');
    // ── Lámparas ──
    const U = C.usos, c = U.una('lampara_buro'), c2 = U.una('lampara_pie'); amb.fijaHora(12); await U.usa(c); if (c2) await U.usa(c2); await T.pasa(1); dice.lamparas = [c.sid, c2?.sid]; T.si(c.uso === 1 && E.lee(c.sid) === 1 && (!c2 || E.lee(c2.sid) === 1), 'la lámpara prendida no se anotó');
    // ── La tabla del servicio contra lo que hay ──
    const { RUTINAS, rutinaDe, luzDe, pasoDe } = await import('/mundo/js/gente/rutinas.js'), deTabla = new Set(RUTINAS.flatMap(r => r.zonas.map(z => r.donde + ':' + z))), hay = new Set(L.lista.map(a => a.modelo + ':' + (a.zona || '')));
    const sobran = [...deTabla].filter(k => !hay.has(k)); T.si(!sobran.length, `la tabla nombra zonas sin apagador: ${sobran}`); const COMUN = /lobby|restaurante|spa|tienda|club|alberca/; const faltan = [...hay].filter(k => COMUN.test(k.split(':')[0]) && !deTabla.has(k)); T.si(!faltan.length, `áreas comunes sin rutina: ${faltan}`); dice.zonas = `${deTabla.size} zonas con rutina de ${hay.size}`;
    T.si([...L.zonas.values()].every(z => !z.rutina || !/^(h|p|e)\d|recamara|camarote|anfitrion/.test(z.zona)) && !rutinaDe('villa', 'estancia'), 'el servicio tiene rutina en un cuarto o villa');
    // Lejos, por cuenta
    await T.lejos(); const lob = zona('lobby', 'lobby'), res = zona('restaurante', 'salon'); amb.fijaHora(12); await T.pasa(1); T.si(L.valor(lob.lugar) === 0, 'a mediodía el lobby está prendido'); amb.fijaHora(19.5); await T.pasa(1); T.si(L.valor(lob.lugar) === 1 && L.valor(res.lugar) === 3 && lob.espera == null, 'al anochecer no se prendió'); amb.fijaHora(5); await T.pasa(1); T.si(L.valor(lob.lugar) === 1, 'de madrugada se apagó el lobby');
    // Lo manual manda hasta el siguiente paso
    amb.fijaHora(21); await T.pasa(1); L.pon(lob.lugar, 0); T.si(L.valor(lob.lugar) === 0, 'no obedeció'); amb.fijaHora(23); await T.pasa(1); T.si(L.valor(lob.lugar) === 0, 'la rutina pisó lo manual antes de tiempo'); amb.fijaHora(12); await T.pasa(1); amb.fijaHora(20); await T.pasa(1);
    // Cerca: alguien camina y la toca
    E.quita(lob.id); amb.fijaHora(18.5); await T.pasa(1); const a = L.placa(lob.lugar, lob.caja.centro); await T.frente(tableroDe(a), 4); for (let i = 0; i < 60 && !C.gente.listas; i++) await new Promise(r => setTimeout(r, 500)); await T.pasa(2);
    const antes = { ...C.rondas.hechas }, v0 = L.valor(lob.lugar); amb.fijaHora(19.2); await T.pasa(0.6); const espera = L.valor(lob.lugar), va = C.rondas.viajes.length + C.rondas.pendientes; const quien = C.rondas.viajes[0]?.o, casa = C.rondas.viajes[0]?.casa.clone(); let seg = 0, cerca = 9; while (C.rondas.pendientes && seg < 120) { await T.pasa(0.5); seg += 0.5; if (quien) for (const V of C.rondas.viajes) if (V.modo === 'toca') cerca = Math.min(cerca, Math.hypot(V.o.pos.x - V.pos.x, V.o.pos.z - V.pos.z)); }
    dice.ronda = { cambio: `${v0} → ${espera} mientras llega → ${L.valor(lob.lugar)}`, mandados: va, quien: quien?.persona?.oficio, seg, aMetros: +cerca.toFixed(2), hechas: C.rondas.hechas };
    T.si(v0 === 0 && L.valor(lob.lugar) === 1, `el lobby no quedó prendido: ${dice.ronda.cambio}`); T.si(quien && C.rondas.hechas.luz > antes.luz && cerca < 0.95 && espera === 0, `nadie fue al apagador (${JSON.stringify(dice.ronda)})`); if (quien) T.si(quien.pos.distanceTo(casa) < 1 && quien.modo === 'pie', 'no regresó a su puesto');
    // ── Llaves olvidadas ──
    const A = C.agua, s = T.mueble('regadera', 'spa'), v = T.mueble('regadera', 'villa_9'), viejo = Date.now() - 400e3; E.pon(s.id, 14, 'yo', { t: viejo }); E.pon(v.id, 14, 'yo', { t: viejo }); await T.lejos(); C.rondas.revisaAgua(); await T.pasa(1); T.si(E.lee(s.id) === null, 'nadie cerró la regadera olvidada del spa'); T.si(E.lee(v.id) === 14, 'el servicio cerró el agua de una villa');
    E.pon(s.id, 14, 'yo', { t: viejo }); await T.frente(s.tableros[0], 5); C.rondas.revisaAgua(); let k = 0; while (E.lee(s.id) !== null && k < 80) { await T.pasa(0.5); k += 0.5; } T.si(E.lee(s.id) === null && !s.abierto, 'con el visitante cerca no se cerró'); dice.agua = { seg: k, hechas: { ...C.rondas.hechas } };
    await new Promise(r => setTimeout(r, 700)); return { dice, h: h.lugar, sid: c.sid, sid2: c2?.sid };
  });
  // ── Recargar la página ──
  const primeros = await pagina.evaluate(() => T.mal);
  await pagina.reload(); await pagina.waitForFunction('window.__completo || window.__error', null, { timeout: 900000 }); await pagina.evaluate(arma);
  const otra = await pagina.evaluate(async ({ h, sid, sid2 }) => {
    const { capas: C, estados: E } = mundo, m = T.mueble('regadera', 'suite'); T.si(E.lee(m.id) === 19, 'al recargar se olvidó la regadera'); await T.frente(m.tableros[0], 0.9); await T.pasa(1); T.si(m.p === 2 && m.temp === 5 && m.flujo === 1, 'al recargar la regadera no estaba corriendo');
    T.si(C.luces.valor(h) === 0, 'al recargar se olvidó el apagador'); T.si([...C.usos.cosas.values()].some(c => c.sid === sid && c.uso === 1) && (!sid2 || [...C.usos.cosas.values()].some(c => c.sid === sid2 && c.uso === 1)), 'al recargar se apagó la lámpara');
    const ms = (f, n) => { const t = performance.now(); for (let i = 0; i < n; i++) f(); return (performance.now() - t) / n; }; await T.lejos(); return { quieto: ms(() => { C.agua.actualiza(0.001, 1); C.botones.actualiza(0.001); C.rondas.actualiza(0.001); }, 2000) };
  }, luz);
  const mal = [...primeros, ...await pagina.evaluate(() => T.mal)]; await cierra();
  console.log(JSON.stringify({ ...r, ...luz.dice }, null, 1)); console.log(`sin nadie cerca, agua + botones + rondas: ${otra.quieto.toFixed(4)} ms por cuadro`);
  for (const m of mal) console.log('✗', m); if (errores.length) console.log('errores:', errores.slice(0, 8));
  const bien = !mal.length && !errores.length; console.log(bien ? '✓ llaves, apagadores y rondas en orden' : '✗ hay algo que no'); process.exit(bien ? 0 : 1);
})().catch(e => { console.error(String(e).slice(0, 900)); process.exit(2); });
