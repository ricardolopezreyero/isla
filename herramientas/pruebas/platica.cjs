// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Funciona ir con alguien? Dentro del mundo: invita a caminar, mide que avancen juntos sin separarse ni atorarse, que quien
// guía espere, «ven conmigo», que alguien te invite al pasar y que dos habitantes platiquen y se vayan juntos.
//   Sin carpeta y sin tarjeta gráfica abre el mundo sin plantas, arte ni rocas: aquí se revisa a la gente, no el paisaje.
//   ISLA_GPU=1 node herramientas/pruebas/platica.cjs [carpeta de fotos] [calidad]      sin carpeta no dibuja: sólo revisa lo que pasa, y es mucho más rápido
const fs = require('fs'), path = require('path'), { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const [, , dir = '', calidad = 'media'] = process.argv; if (dir) fs.mkdirSync(dir, { recursive: true });
  const { pagina, cierra, errores } = await abre({ consulta: `calidad=${calidad}&captura=1&cerebro=local${dir || process.env.ISLA_GPU ? '' : '&sin=arte,rocas,arrecife,espejos,pasto,brisa,agua,fauna,sonido,vegetacion,casas'}`, ancho: dir ? 1280 : 480, alto: dir ? 760 : 285, tope: 300000, pronto: !dir });
  const foto = async n => { if (dir) fs.writeFileSync(path.join(dir, n + '.jpg'), await pagina.screenshot({ type: 'jpeg', quality: 88 })); };
  await pagina.evaluate(dibuja => {
    if (!dibuja) { const mira = () => mundo.camara.updateMatrixWorld(); mundo.renderer.render = mira; if (mundo.revelado) mundo.revelado.dibuja = mira; }
  }, !!dir);
  await pagina.waitForFunction('mundo.capas.gente?.listas && mundo.capas.charla && mundo.capas.entre_ellos', null, { timeout: 200000 });        // la gente entra en segundo plano
  await pagina.waitForFunction('window.__completo || window.__error', null, { timeout: 300000 });        // ya sin dibujar: que bajen también los pisos de todos los edificios
  await pagina.evaluate(() => {
    mundo.corre(false); document.querySelector('.ayuda')?.classList.add('oculto');
    window.P = { ch: mundo.capas.charla, g: mundo.capas.gente, j: mundo.jugador,
      ya: t => new Promise(r => setTimeout(r, t)),
      async pasa(seg, cada = () => {}) { const n = Math.round(seg * 30); for (let i = 0; i < n; i++) { mundo.paso(1 / 30); if (i % 30 === 0) { await P.ya(4); if (cada(i / 30) === false) break; } } },
      async con(id) { const o = P.g.porId.get(id); P.g.encarna(o); P.ch.llegaCon(o); await P.pasa(0.5); P.ch.abre(o); for (let i = 0; i < 40 && P.ch.abierta?.ocupado; i++) await P.ya(250); return o; },
      async di(t) { await P.ch.di(t); return document.querySelector('.ch-mensajes .ch-h:last-of-type')?.textContent; },
      botones: () => [...document.querySelectorAll('.ch-acciones button')].map(b => b.textContent),
      toca(re) { const b = [...document.querySelectorAll('.ch-acciones button, .ch-si button')].find(b => re.test(b.textContent)); b?.click(); return !!b; } };
  });
  let mal = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); };

  // 1 · invitar a alguien sociable a la playa y caminar con ella
  const a = await pagina.evaluate(async () => {
    const o = P.g.personas.find(o => o.persona && o.persona.rol !== 'equipo' && o.modo === 'pie' && !o.horario && o.persona.sociable > 0.7 && o.persona.alegria > 0.6);
    await P.con(o.persona.id); P.ch.abierta.e.confianza = 5;
    const r = await P.di('¿Me quieres acompañar al spa?'); return { quien: o.persona.nombre, r, botones: P.botones(), acto: P.ch.abierta.e.invitacion, paseo: !!P.ch.compania.paseo };
  });
  dice(/voy|vamos|va|sí|jalo|acompa/i.test(a.r || ''), `${a.quien}: «${a.r}» → ${a.botones.join(' | ')}`);
  await foto('1_invita');
  const b = await pagina.evaluate(async () => {
    if (!P.ch.compania.paseo) P.toca(/Caminando/);
    const c = P.ch.compania; if (!c.paseo) return { nada: true, b: P.botones() };
    const f0 = c.falta, o = c.paseo.o, X = [], p0 = P.j.pos.clone(); let junto = 0, n = 0;
    await P.pasa(45, () => { const d = o.pos.distanceTo(P.j.pos); X.push(+d.toFixed(1)); n++; if (d < 3.6) junto++; });
    return { f0: Math.round(f0), falta: Math.round(c.falta), anduvo: Math.round(P.j.pos.distanceTo(p0)), junto: junto / n, max: Math.max(...X), anda: o.anda, y: +(o.pos.y - P.j.pos.y).toFixed(2), dijo: [...document.querySelectorAll('.ch-h')].slice(-2).map(x => x.textContent), botones: P.botones() };
  });
  dice(!b.nada && b.f0 - b.falta > 45, `en 45 s avanzan ${b.f0 - b.falta} m de ${b.f0} (tú, ${b.anduvo} m en línea recta)`);
  dice(b.junto > 0.9, `van juntos ${Math.round(b.junto * 100)} % del tiempo · lo más lejos ${b.max} m · ${JSON.stringify(b.dijo)} · ${b.botones}`);
  await foto('2_caminando');
  const d = await pagina.evaluate(async () => {
    const c = P.ch.compania; await P.di('Espérame tantito'); const f = c.falta; await P.pasa(5); const quieto = Math.abs(c.falta - f) < 0.5; await P.di('Sigamos'); await P.pasa(6); const sigue = f - c.falta > 3;
    P.toca(/carrito/); await P.ya(900); await P.pasa(1); const cerca = Math.round(c.falta); await P.pasa(110, () => !!c.paseo); await P.ya(3500);
    return { quieto, sigue, cerca, llego: !c.paseo, dijo: document.querySelector('.ch-mensajes .ch-h:last-of-type')?.textContent };
  });
  dice(d.quieto && d.sigue, 'espera cuando se lo pides y luego sigue'); dice(d.llego, `en carrito quedan a ${d.cerca} m, caminan y llegan: «${d.dijo}»`);
  await foto('3_llegan');
  // 2 · «ven conmigo»
  const e = await pagina.evaluate(async () => {
    const c = P.ch.compania; await P.di('Ven conmigo'); if (!c.paseo) return { no: true };
    const o = c.paseo.o; let max = 0; P.j.teclas.add('ArrowUp'); await P.pasa(8, s => { if (s > 2) max = Math.max(max, o.pos.distanceTo(P.j.pos)); }); P.j.teclas.delete('ArrowUp'); await P.pasa(3); return { max: +max.toFixed(1), fin: +o.pos.distanceTo(P.j.pos).toFixed(1) };
  });
  dice(!e.no && e.max < 6 && e.fin < 3, `te sigue: a lo más ${e.max} m, y al parar queda a ${e.fin} m`); await foto('4_te_sigue');
  // 2b · hacer algo juntos ahí mismo: bailar, brindar, un secreto… y alguien que está sentado se levanta a bailar
  const jj = await pagina.evaluate(async () => {
    P.ch.cierra(); const o = P.g.personas.find(o => o.persona && o.persona.rol !== 'equipo' && o.modo === 'pie' && !o.horario && !o.atento && !o.actua); await P.con(o.persona.id); await P.di('Hola'); const X = [];
    for (const [t, g] of [['¿Bailamos?', 'baila_salsa'], ['¡Salud!', 'brinda_todos'], ['Cuéntame un secreto', 'susurra'], ['¡Chócala!', 'choca_mano']]) { const r = await P.di(t); await P.ya(120); await P.pasa(0.6); X.push([t, r, o.g?.gesto.g?.nombre === g || o.g?.gesto.sigue?.nombre === g]); await P.ya(2600); await P.pasa(6); }
    const ideas = document.querySelectorAll('.ch-acciones [data-junto]').length; P.ch.cierra();
    const s = P.g.personas.filter(o => o.persona && o.modo === 'sentado' && !o.actua && !o.horario && !o.atento); let alza = 0; for (const q of s.slice(0, 12)) { P.g.encarna(q); P.ch.llegaCon(q); await P.pasa(0.4); if (P.g.movimiento.levanta(q, 4)) { q.atento = true; await P.pasa(3); alza = q.alza; q.atento = false; break; } }
    return { X, ideas, alza, sentados: s.length };
  });
  dice(jj.X.every(x => x[1] && x[2]) && jj.ideas > 0, `juntos: ${jj.X.map(([t, r, g]) => `${t} «${r}»${g ? '' : ' (SIN GESTO)'}`).join(' · ')} · ${jj.ideas} ideas en botones`); dice(jj.alza > 0.9 || !jj.sentados, `quien está sentado se levanta: ${jj.alza.toFixed(2)} (${jj.sentados} sentados)`);
  // 3 · alguien te invita y aceptas
  const f = await pagina.evaluate(async () => {
    P.ch.cierra(); const o = P.g.personas.find(o => o.persona && o.persona.rol !== 'equipo' && o.modo === 'pie' && !o.horario && !o.atento); P.g.encarna(o); P.ch.llegaCon(o); await P.pasa(1.2);
    const ok = !!P.ch.propuesta || P.ch.propon(o, 'playa'); await P.pasa(0.6); return { ok, t: document.querySelector('.ch-globo.invita')?.textContent };
  });
  dice(f.ok && /acompañar/.test(f.t || ''), `te invitan: «${f.t}»`); await foto('5_te_invitan');
  const g = await pagina.evaluate(async () => { P.toca(/Sí, vamos/); await P.ya(4500); return { abierta: !!P.ch.abierta, paseo: !!P.ch.compania.paseo, botones: P.botones(), dijo: [...document.querySelectorAll('.ch-m')].map(x => x.textContent) }; });
  dice(g.abierta && (g.paseo || g.botones.some(x => /carrito|Caminando|Subirse/i.test(x))), `aceptas: ${JSON.stringify(g.dijo)} → ${g.botones}`);
  // 4 · a la cueva, a pie hasta adentro
  const h = await pagina.evaluate(async () => {
    P.ch.cierra(); const o = P.g.personas.filter(o => o.persona && o.persona.rol !== 'equipo' && o.modo === 'pie' && !o.horario && !o.atento)[1]; await P.con(o.persona.id); P.ch.abierta.e.confianza = 5;
    const r = await P.di('¿Me quieres acompañar a una cueva?'); await P.ya(300); if (!P.toca(/carrito/)) return { r, no: P.botones() }; await P.ya(1200); const c = P.ch.compania; let max = 0, seg = 0;
    await P.pasa(420, s => { seg = s; if (!c.paseo) return false; max = Math.max(max, o.pos.distanceTo(P.j.pos)); }); await P.ya(3500);
    return { r, seg, falta: Math.round(c.falta), llego: !c.paseo, max: +max.toFixed(1), dentro: mundo.capas.cuevas.dentro, otros: P.g.personas.filter(q => q !== o && q.visible && q.pos.distanceTo(o.pos) < 3).map(q => [q.persona?.nombre, q.modo, q.lugar]), dy: +(o.pos.y - P.j.pos.y).toFixed(2), dijo: document.querySelector('.ch-mensajes .ch-h:last-of-type')?.textContent };
  });
  dice(h.llego && !!h.dentro, `lugar secreto: ${JSON.stringify(h)}`); await foto('6_secreto');
  // 5 · entre ellos
  const k = await pagina.evaluate(async () => {
    P.ch.cierra(); const E = mundo.capas.entre_ellos, L = P.g.personas.filter(o => o.persona && o.persona.rol !== 'equipo' && o.modo === 'pie' && !o.horario && !o.atento && !o.staff); let par = null;
    for (const a of L) for (const b of L) if (a !== b && !par && a.pos.distanceTo(b.pos) < 2.7) par = [a, b]; if (!par) return { sin: true };
    const [a, b] = par; P.g.encarna(a); P.g.encarna(b); P.ch.llegaCon(a); await P.pasa(1.5); const ok = E.junta(a.persona.id, b.persona.id, 'playa'), T = []; await P.pasa(1);
    await P.pasa(20, () => { const g = [...document.querySelectorAll('.ch-globo.ellos:not(.oculto)')].map(x => x.textContent)[0]; if (g && T.at(-1) !== g) T.push(g); return !!E.platica; }); const s0 = a.salto?.length(); await P.pasa(40); T.push(`salto ${s0?.toFixed(1)} → ${a.salto?.length().toFixed(1) ?? 'en la calle'}`);
    const calle = o => Math.min(...P.g.rutas.flatMap(r => r.pts.map(p => Math.hypot(p[0] - o.pos.x, p[1] + o.pos.z)))); let pares = 0; for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) if (L[i].pos.distanceTo(L[j].pos) < 2.7 && Math.min(calle(L[i]), calle(L[j])) < 45) pares++;
    return { ok, T, pares, calle: Math.round(calle(a)), modos: [a.modo, b.modo] };
  });
  dice(k.ok && k.T.length > 1 && (!/Va!|Sí,|Claro/.test(k.T[1]) || k.modos[0] === 'camina'), `entre ellos: ${JSON.stringify(k)}`); await foto('7_entre_ellos');
  dice(!errores.length, errores.length ? 'errores: ' + errores.slice(0, 4).join(' · ') : 'sin errores'); await cierra(); process.exit(mal ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 900)); process.exit(1); });
