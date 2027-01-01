// RLR · Isla La Encantada — Ricardo López Reyero
// Entrar, viajar y volver: la primera vez se llega volando al Muelle de Bienvenida y ahí se queda uno de pie; en el mapa gigante cada letrero lleva
// a su lugar y ninguno se encima; y al recargar la página se sigue en el mismo punto, a la misma altura y viendo a lo mismo.
//   node herramientas/pruebas/llegada.cjs [baja|media|alta]
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', cal = process.argv[2] || 'baja', mal = [], tope = +process.env.TOPE || 400000;
const di = (si, que) => { if (!si) mal.push(que); };
(async () => {
  const { pagina: p, cierra, errores } = await abre({ consulta: `calidad=${cal}&llegada=1&sitio=1`, ui: 1, ancho: 480, alto: 300, pronto: true, tope });
  const donde = () => p.evaluate(() => { const m = mundo.jugador.mapa; return { ...m, incl: mundo.jugador.incl * 180 / Math.PI, cam: mundo.camara.position.toArray() }; });
  di(await p.evaluate(() => document.querySelectorAll('#isla-va li.ya').length === 9 && [...document.querySelectorAll('#isla-va span')].every(s => s.textContent.trim())), 'la pantalla de carga no encendió las nueve palabras');
  di(await p.evaluate(() => !!mundo.entrada?.viva), 'la primera vez no hubo llegada');
  await p.evaluate(() => { mundo.corre(false); for (let i = 0; i < 40; i++) { mundo.ciego = true; mundo.paso(0.05); } mundo.ciego = false; }); const medio = await donde(); di(medio.cam[1] > 40, `a media llegada la vista no va volando (${medio.cam[1].toFixed(0)} m)`);
  await p.evaluate(() => { mundo.ciego = true; for (let i = 0; i < 260 && mundo.entrada.viva; i++) mundo.paso(0.05); mundo.ciego = false; mundo.corre(true); });
  const pie = await donde(), muelle = await p.evaluate(() => mundo.D.piezas.find(q => q.tipo === 'muelle_llegada')); di(!(await p.evaluate(() => mundo.entrada.viva)), 'la llegada no termina');
  di(Math.hypot(pie.e - muelle.e, pie.n - muelle.n) < 8 && pie.h > 4, `no se quedó de pie en el muelle (${JSON.stringify(pie)})`); di(Math.abs(pie.cam[1] - pie.h - 1.68) < 0.1, 'la vista no quedó a la altura de los ojos');
  await p.waitForFunction('window.__completo || window.__error', null, { timeout: tope }); di(await p.evaluate(() => mundo.capas.gente.gente?.length !== 0 && !document.body.classList.contains('llegando')), 'la interfaz no volvió después de la llegada');

  // El mapa gigante
  const m = await p.evaluate(() => { const P = mundo.capas.portales, C = P.casillas; return { portales: P.portales.length, lugares: P.lugares.length, letreros: C.length, secretos: P.lugares.filter(l => l.l.secreto).length, encimados: C.some((a, i) => C.some((b, j) => j > i && a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h)) }; });
  di(m.portales === 6, `hay ${m.portales} mapas gigantes y deben ser 6`); di(m.letreros === m.lugares, `${m.lugares - m.letreros} lugares sin letrero`); di(!m.encimados, 'hay letreros encimados'); di(!m.secretos, 'el mapa enseña un lugar secreto');
  for (let k = 0; k < m.portales; k++) {                                     // frente a cada mapa: se le apunta a cada lugar y lo reconoce; y se cabe de pie para verlo
    const r = await p.evaluate(k => {
      const { portales, lugares, mira } = mundo.capas.portales, { o, a } = portales[k], V = mundo.THREE.Vector3, j = mundo.jugador, no = []; mundo.corre(false); mundo.ciego = true; j.libre = false;
      const v = new V(0, 0, 4.6).applyMatrix4(o.matrixWorld); j.coloca(v.x, -v.z, a.rumbo + 180, undefined, 1.2 + Math.max(0, a.pos.y - 3 - mundo.altura(v.x, -v.z))); for (let i = 0; i < 12; i++) mundo.paso(0.05); const piso = a.pos.y - j.pos.y;
      mundo.capas.portales.actualiza(1); for (const p of lugares) for (const c of [p.v.clone(), p.caja && new V((p.caja.x0 + p.caja.x1) / 2, (p.caja.y0 + p.caja.y1) / 2, 0)]) if (c) { const w = c.applyMatrix4(o.matrixWorld); mundo.camara.lookAt(w); mundo.camara.updateMatrixWorld(); const it = mira(); if (it !== p.it) no.push(`${p.nombre} → ${it?.texto || 'nada'}`); }
      mundo.ciego = false; mundo.corre(true); return { id: a.pieza.id, no, piso };
    }, k); di(!r.no.length, `${r.id}: al apuntar no reconoce ${r.no.join(', ')}`); di(r.piso > 2.2 && r.piso < 3.8, `${r.id}: frente al mapa el piso queda a ${r.piso.toFixed(2)} m de su centro`);
  }
  const destinos = await p.evaluate(async () => { const no = []; for (const l of mundo.capas.portales.lugares) { const q = l.l.punto(); await mundo.viaja(q); const y = mundo.jugador.mapa; if (Math.hypot(y.e - q.e, y.n - q.n) > 1.5) no.push(`${l.nombre} (${Math.hypot(y.e - q.e, y.n - q.n).toFixed(1)} m)`); if (mundo.jugador.nadando) no.push(l.nombre + ' cae al agua'); } return no; });
  di(!destinos.length, 'viajes que no llegan: ' + destinos.join(', '));

  // Volver al mismo punto: a pie en una terraza, y volando
  for (const caso of ['pie', 'vuela']) {
    await p.evaluate(caso => { const j = mundo.jugador, q = mundo.capas.portales.lugares.find(l => l.l.id === 'restaurante').l.punto(); j.libre = false; j.coloca(q.e, q.n, 77, undefined, q.alto); if (caso === 'vuela') { j.libre = true; j.pos.y += 40; } j.incl = -0.2; }, caso);
    await p.waitForTimeout(3600); const antes = await donde(); await p.goto(p.url().replace('llegada=1', 'x=1'), { timeout: tope }); await p.waitForFunction('window.__completo || window.__error', null, { timeout: tope }); const luego = await donde();
    di(Math.hypot(antes.e - luego.e, antes.n - luego.n) < 0.4 && Math.abs(antes.h - luego.h) < 0.35, `${caso}: al volver no sigue en su lugar (${JSON.stringify([antes, luego])})`); di(Math.abs(antes.rumbo - luego.rumbo) < 1 && Math.abs(antes.incl - luego.incl) < 1.5, `${caso}: al volver ve hacia otro lado`);
    di(await p.evaluate(() => !mundo.entrada && document.querySelector('.ayuda').classList.contains('oculto')), `${caso}: quien vuelve no debe ver otra vez la bienvenida`);
  }
  await cierra(); mal.push(...errores.slice(0, 5)); console.log(`${m.portales} mapas gigantes · ${m.lugares} lugares`); console.log(mal.length ? '✗ ' + mal.join('\n✗ ') : `✓ se llega, se viaja y se vuelve al mismo punto (${cal})`); process.exit(mal.length ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });
