// RLR · Isla La Encantada — Ricardo López Reyero
// Llamar a alguien, en la isla de verdad: el mesero, la limpieza y las actividades acuden, llegan caminando sin aparecer enfrente, hacen lo que se les pide y regresan.
//   · en la playa, sentado, en un pasillo y en un cuarto: alguien llega, de su oficio, sin atravesar muros ni brincar
//   · un vaso de agua sin mesa junto: pone la mesita, la deja encima y se puede tomar · toalla, almohada y cobija quedan en la mano
//   · «Deje en orden aquí» recoge, tiende y repasa · actividades te lleva hasta el lugar · si te vas, se despide; si cancelas, también
//   · volando y nadando dice por qué no · nadie se acerca si lo pediste · el equipo atiende a los demás huéspedes · al final todos vuelven a su lugar
//   node herramientas/pruebas/llama.cjs [1|2|3]    no dibuja; con número, sólo esa parte (se pueden correr a la vez)
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const { pagina, cierra, errores } = await abre({ consulta: 'solo=terreno,caminos,edificios,lejos,playa,objetos,casas,agua,gente,yo,charla,entre_ellos,rondas,usos,platillos,bebidas,llamadas&calidad=media&hora=13&gente=7&plaza=0', ancho: 64, alto: 48, tope: 900000, ui: 1 });
  const falla = await pagina.evaluate('window.__error'); if (falla) throw new Error(falla);
  pagina.on('console', m => m.text().startsWith('· ') && console.log(m.text()));
  const r = await pagina.evaluate(async parte => {
    const nada = () => mundo.camara.updateMatrixWorld(); mundo.renderer.render = nada; if (mundo.revelado) mundo.revelado.dibuja = nada; mundo.corre(false); localStorage.removeItem('isla-nadie-se-acerque');
    const { capas: C, jugador: j, THREE: { Vector3: V } } = mundo, mal = [], dice = (ok, t) => { if (!ok) { mal.push(t); console.log('· ✗ ' + t); } return ok; }, ya = t => new Promise(r => setTimeout(r, t)), dt = 0.05; document.querySelector('.ayuda button')?.click();
    for (let k = 0; k < 600 && !(C.llamadas && C.gente?.listas && C.charla); k++) { await ya(100); mundo.paso(0.02); } const L = C.llamadas; if (!L) return { mal: ['no montó la capa llamadas'], n: 0 }; let n = 0, brinco = 0, hundido = 0;
    const toca = k => !parte || parte === k, plano = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), antes = new V(); let quien = null;
    /** Corre el tiempo; mientras, vigila que quien viene no brinque. */
    const pasa = async (seg, hasta = null) => { for (let i = 0, m = Math.ceil(seg / dt); i < m; i++) { const e = L.estado(), o = e?.o; if (o && o === quien && e.fase !== 'guia') { const d = plano(antes, o.pos); if (d > 0.45) { brinco++; console.log(`· brinco ${d.toFixed(2)} en ${e.fase}`); } } mundo.paso(dt); const f = L.estado(); quien = f?.o || null; if (quien) antes.copy(quien.pos); if (i % 10 === 9) await ya(1); if (hasta?.()) return true; } return !hasta; };
    const en = async (e, nn, rumbo = 0, h = null, alto) => { L.cancela(); C.yo.levanta?.(); j.libre = false; if (h === null) j.coloca(e, nn, rumbo); else j.coloca(e, nn, rumbo, h, alto); await pasa(3); }, fase = () => L.estado()?.fase || 'nadie', boton = id => { const b = document.querySelector(`.ll-globo [data-id^="${id}"]`); if (b) b.click(); return !!b; };
    const viene = async (id, donde, seg = 70) => { n++; const t0 = performance.now(); if (!dice(L.llama(id), `${donde}: no aceptó llamar a ${id} (${L.porQueNo()})`)) return null; let primero = null; await pasa(seg, () => { const e = L.estado(); if (e?.o && !primero) { primero = { d: e.d, modo: e.modo }; } return !e || e.fase === 'ofrece'; }); const e = L.estado();
      if (!dice(e?.fase === 'ofrece', `${donde}: ${id} no llegó (${e ? e.fase + ' ' + e.modo + ' a ' + e.d + ' m' : 'se fue'}) «${L.pantalla.aviso}»`)) return null; dice(e.d < 3.3 && Math.abs(e.o.pos.y - j.pos.y) < 1.3, `${donde}: ${id} se paró a ${e.d} m`); const piso = j._suelo(e.o.pos.x, e.o.pos.z, e.o.pos.y + 0.5); if (Math.abs(piso - e.o.pos.y) > 0.25) hundido++;
      console.log(`· ${donde}: ${e.quien}, ${e.oficio}, salió a ${primero?.d} m (${primero?.modo}), quedó a ${e.d} m · «${L.pantalla.texto}» [${[...document.querySelectorAll('.ll-globo button')].map(b => b.textContent).join(' | ')}]`); return e; };

    if (toca(1)) {
    // 1 · La hoja, y por qué a veces no se puede
    L.abre(); dice(L.pantalla.abierta && document.querySelectorAll('.ll-uno').length === 3, 'la hoja no abrió con tres'); mundo.hoja(null);
    j.libre = true; await pasa(0.2); dice(!L.llama('mesero') && /volando/.test(L.pantalla.aviso), 'volando no dijo por qué no'); j.libre = false;
    // 2 · En la playa: un vaso de agua, la mesita y a tomarlo
    await en(6, -1322, 180); let e = await viene('mesero', 'playa');
    if (e) { const casa = e.o; dice(casa.llamado && casa.modo === 'acompana', 'no venía acompañando'); dice(boton('agua'), 'no ofreció agua'); await pasa(70, () => !L.estado()); const M = L.mesitas.find(m => m.g.visible); if (dice(!!M, 'no puso la mesita')) { dice(plano(M.pos, j.pos) < 1.6, `la mesita quedó a ${plano(M.pos, j.pos).toFixed(1)} m`); await pasa(2); const s = [...C.bebidas.sitios.values()].find(s => s.que === 'copa_agua_servida' && s.h && plano(s.pos, M.pos) < 0.5); if (dice(!!s, 'el agua no quedó en la mesita')) { dice(Math.abs(s.pos.y - M.pos.y - 0.5) < 0.05, `el vaso quedó a ${(s.pos.y - M.pos.y).toFixed(2)} m del piso`); dice(s.it?.texto?.(), 'el vaso no se puede tomar'); } }
      await pasa(60, () => !L.seVan.length); dice(!casa.llamado && !casa.mandado && casa.modo !== 'acompana', `el mesero no regresó (${casa.modo})`); }
    // 3 · Pedir en la hoja sin mesa junto: lo llevan
    await en(-40, -1322, 90); C.llamadas.trae('c_guacamole') || dice(false, 'trae no aceptó el guacamole'); await pasa(110, () => !L.estado()); { const s = [...C.platillos.sitios.values()].find(s => s.que === 'guacamole' && s.h && s.libre); dice(!!s && plano(s.pos, j.pos) < 2, 'el guacamole no llegó a la mesita'); }
    }
    if (toca(2)) {
    // 4 · Limpieza: toalla en la mano y dejar en orden
    await en(20, -1300, 0); e = await viene('limpieza', 'jardín'); if (e) { dice(boton('toalla'), 'no ofreció toalla'); await pasa(8, () => fase() === 'ofrece'); for (let k = 0; k < 60 && !C.usos.servicio.mano; k++) await ya(100), mundo.paso(0.02); dice(C.usos.servicio.mano?.da === 'toalla', 'la toalla no quedó en la mano'); dice(boton('cobija'), 'no ofreció cobija'); await pasa(8, () => fase() === 'ofrece'); for (let k = 0; k < 60 && C.usos.servicio.mano?.da !== 'cobija'; k++) await ya(100), mundo.paso(0.02); dice(C.usos.servicio.mano?.da === 'cobija', 'no cambió la toalla por la cobija');
      dice(boton('ordena'), 'no ofreció dejar en orden'); const t = (await pasa(0.3), L.estado()); dice(t?.fase === 'ordena' || t?.fase === 'ofrece', `al pedir orden quedó en ${t?.fase}`); await pasa(70, () => fase() === 'ofrece'); dice(fase() === 'ofrece', `no terminó de ordenar (${fase()})`); dice(boton('nada'), 'no hay «es todo»'); await pasa(60, () => !L.seVan.length); dice(!L.seVan.length, 'limpieza no regresó'); }
    // 5 · Actividades: te dice y te lleva
    await en(-5, -1322, 200); e = await viene('actividades', 'playa, actividades'); if (e) { const b = document.querySelector('.ll-globo [data-id^="hoy:"]'); if (dice(!!b, 'no ofreció nada de la hora')) { b.click(); await pasa(0.3); dice(boton('caminando'), `no preguntó si te lleva (${fase()})`); await pasa(0.5); dice(fase() === 'guia' && C.charla.compania.paseo, `no salió a caminar (${fase()})`); const P = C.charla.compania; for (let k = 0; k < 400 && fase() === 'guia'; k++) { const o = L.estado()?.o; if (o && plano(o.pos, j.pos) > 2) { const d = plano(o.pos, j.pos), u = Math.min(1, 0.45 / d); j.pos.x += (o.pos.x - j.pos.x) * u; j.pos.z += (o.pos.z - j.pos.z) * u; } await pasa(0.25); } dice(fase() !== 'guia', `nunca llegaron (faltan ${P.falta} m)`); await pasa(70, () => !L.estado() && !L.seVan.length); dice(!C.charla.compania.paseo, 'el paseo se quedó prendido'); } }
    }
    if (toca(3)) {
    // 6 · En un cuarto cerrado y en varios lugares más
    const D = (await import('/mundo/js/nucleo/datos.js')).D, { lugarDe } = await import('/mundo/js/nucleo/lugares.js');
    for (const id of ['villa_3', 'ala_1', 'restaurante', 'spa', 'suite']) { const p = D.piezas.find(x => x.id === id); if (!p) continue; const l = lugarDe(p); await en(l.e, l.n, l.rumbo, l.h, l.alto); await viene(id.length % 2 ? 'limpieza' : 'mesero', id); L.cancela(); await pasa(1); }
    const cama = C.usos.sillas.find(s => s.tipo === 'cama'); if (cama) { const g = cama.rumbo * Math.PI / 180; await en(cama.pos.x + Math.sin(g) * 2, -cama.pos.z + Math.cos(g) * 2, 0, cama.pos.y); console.log('· cama en', cama.pos.toArray().map(Math.round).join()); await viene('limpieza', 'junto a una cama'); dice(boton('ordena'), 'en el cuarto no ofreció dejar en orden'); await pasa(70, () => fase() === 'ofrece'); dice(fase() === 'ofrece', `en el cuarto no terminó (${fase()})`); }
    const camastro = C.usos.sillas.find(s => s.tipo === 'camastro' && s.rumbo !== undefined); if (camastro) { await en(camastro.pos.x + 1.2, -camastro.pos.z, 0, camastro.pos.y); C.yo.sienta(camastro.pos, camastro.rumbo, 1, { asiento: camastro.ficha || null }); await pasa(1); const q = await viene('mesero', 'acostado en un camastro'); if (q) { boton('agua'); await pasa(70, () => !L.estado()); dice(L.mesitas.some(m => m.g.visible && plano(m.pos, j.pos) < 2) || [...C.bebidas.sitios.values()].some(s => s.que === 'copa_agua_servida' && plano(s.pos, j.pos) < 2.4), 'acostado, el agua no llegó'); } C.yo.levanta?.(); }
    }
    if (toca(1)) {
    // 7 · Si te vas, se despide; si cancelas, también
    await en(6, -1322, 180); e = await viene('mesero', 'playa, otra vez'); j.coloca(90, -1250, 0); await pasa(3); dice(!L.estado(), 'te fuiste lejos y se quedó esperando'); await en(6, -1322, 180); L.llama('limpieza'); await pasa(3); L.cancela(); await pasa(0.2); dice(!L.estado() && !L.pantalla.aviso, 'cancelar no canceló');
    }
    if (toca(3)) {
    // 8 · Se acerca solo, una vez, y no si se pidió que no
    const e0 = C.gente.personas.filter(o => o.staff && o.persona && o.modo === 'pie' && /meser|camarista|gu[ií]a|moz|instruct/i.test(o.persona.oficio)); let solos = 0; for (const o of e0.slice(0, 6)) { if (solos > 1) break; await en(o.pos.x + 5, -o.pos.z + 3, 0, o.pos.y); if (Math.abs(j.pos.y - o.pos.y) > 1) continue; L.prisa(); await pasa(4); if (L.estado()?.solo) { solos++; await pasa(25, () => !L.estado() || fase() === 'ofrece'); if (fase() === 'ofrece') boton('nada'); await pasa(1); } } console.log(`· se acercaron solos ${solos}; candidatos ${e0.length}`); dice(solos > 0, 'nadie se acercó solo');
    L.pantalla.hoja.querySelector('input').click(); L.prisa(); await pasa(3); dice(!L.estado(), 'pediste que nadie se acercara y se acercó'); L.pantalla.hoja.querySelector('input').click();
    }
    if (toca(2)) {
    // 9 · El equipo atiende a los demás
    let pares = 0; const gente = C.gente.personas, listos = gente.filter(o => o.staff && o.persona && o.modo === 'pie' && /meser|camarista|moz|gu[ií]a|instruct|concierge/.test(o.persona.oficio) && gente.some(h => !h.staff && h.persona && Math.abs(h.pos.y - o.pos.y) < 1 && plano(h.pos, o.pos) > 3.5 && plano(h.pos, o.pos) < 11)), m = Math.max(1, Math.floor(listos.length / 7)); console.log(`· ${listos.length} del equipo tienen a un huésped cerca`);
    for (let k = 0; k < listos.length && pares < 7; k += m) { const o = listos[k]; await en(o.pos.x + 4, -o.pos.z + 4, 0, o.pos.y); const h0 = L.demas.hechas; L.demas.prisa(); await pasa(2); const q = L.demas.de; if (!q) { pares++; console.log(`· ${o.persona.oficio}: nadie salió (${L.demas.fin})`); continue; } const t = `${q.o.persona.oficio} → ${q.h.persona.nombre}`; await pasa(90, () => !L.demas.de); pares++; console.log(`· ${t}: ${L.demas.hechas > h0 ? 'atendió' : L.demas.fin}`); dice(!L.demas.de, `${t}: no terminó (${L.demas.de?.fase})`); }
    dice(L.demas.hechas > 0, `a la vista nadie atendió a nadie (${pares} intentos)`);
    }
    await pasa(60, () => !L.demas.de && !L.seVan.length && !L.estado()); const recogen = new Set([...C.bebidas.tareas, ...C.platillos.tareas].map(T => T.o)), colgados = C.gente.personas.filter(o => o !== L.demas.de?.o && !recogen.has(o) && (o.modo === 'acompana' || o.mandado || o.llamado)); dice(!colgados.length, `se quedaron colgados ${colgados.length}: ${colgados.slice(0, 4).map(o => `${o.persona?.oficio} ${o.modo}${o.mandado ? ' con mandado' : ''}${o.llamado ? ' llamado' : ''}${o.con ? ' acompañado' : ''}`)}`); dice(!brinco, `brincaron ${brinco} veces`); dice(hundido < 2, `${hundido} quedaron fuera del piso`);
    return { mal, n, brinco };
  }, +process.argv[2] || 0);
  await cierra(); for (const e of errores) r.mal.push('error: ' + e); console.log(`${r.n} llamadas`); for (const m of r.mal) console.log('✗ ' + m); console.log(r.mal.length ? 'MAL' : '✓ todo bien'); process.exit(r.mal.length ? 1 : 0);
})().catch(e => { console.error('✗', e); process.exit(1); });
