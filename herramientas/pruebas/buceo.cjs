// RLR · Isla La Encantada — Ricardo López Reyero
// El equipo de buceo, de principio a fin, manejado como lo haría una persona (teclas y mirada, sin mover a nadie de lugar): se lo pone en la
// playa, toma el propulsor, se mete al agua, bucea un buen rato, sale y lo deja. Dice cuánto tardó.
//   node herramientas/pruebas/buceo.cjs            (baja; con «alta» o «media» usa esa calidad)
// Sin tarjeta gráfica esto NO mide cuadros por segundo: mide que se pueda, cuánto se tarda y cuántas llamadas y triángulos hay.
const { abre } = require('./navegador.cjs'), _RLR = 'Ricardo López Reyero';
const calidad = process.argv[2] || 'baja', TOPE = { alta: [250, 0.8e6], media: [250, 0.8e6], baja: [160, 0.4e6] }[calidad];

(async () => {
  const o = await abre({ consulta: `calidad=${calidad}&hora=11&solo=terreno,mar,playa,cuevas,arrecife,objetos,buceo`, ancho: 640, alto: 400 }), p = o.pagina; let mal = 0;
  const dice = (bien, que, dato = '') => { console.log(`${bien ? '✓' : '✗'} ${que}${dato !== '' ? ' · ' + dato : ''}`); if (!bien) mal++; };
  await p.waitForFunction('window.mundo?.capas?.buceo', null, { timeout: 240000 });
  const r = await p.evaluate(async () => {
    const w = window.mundo, j = w.jugador, b = w.capas.buceo, z = b.buzo, T = await import(new URL('./js/mar/fondo_traza.js', location.href).href), S = {};
    w.corre?.(false); const d = w.revelado || w.renderer, f = w.revelado ? 'dibuja' : 'render', real = d[f]; let pinta = false; d[f] = function (...a) { if (pinta) return real.apply(this, a); };
    const espera = () => new Promise(q => setTimeout(q, 0)), DT = 1 / 30; let cuadros = 0; const pasa = async (n = 1) => { for (let i = 0; i < n; i++) { w.paso(DT); if (++cuadros % 40 === 0) await espera(); } };
    const mira = (x, y, zz, k = 0.16) => { const dx = x - j.pos.x, dy = y - (j.pos.y + j.ojos), dz = zz - j.pos.z, a = Math.atan2(dx, -dz) - j.rumbo; j.rumbo += Math.atan2(Math.sin(a), Math.cos(a)) * k; j.incl += (Math.atan2(dy, Math.hypot(dx, dz)) - j.incl) * k; };
    const usa = t => { const it = w.interacciones.filter(i => (typeof i.texto === 'function' ? i.texto(i) : i.texto) === t).sort((a, q) => a.pos.distanceTo(j.pos) - q.pos.distanceTo(j.pos))[0]; if (!it || it.pos.distanceTo(j.pos) > 4) return false; it.accion(it); return true; };
    /** Camina o nada hacia una lista de puntos; devuelve los segundos, o null si no llegó. */
    const ve = async (pts, { cerca = 3, tope = 200, alto = null, corre = true } = {}) => { let t = 0; j.teclas.add('KeyW'); if (corre) j.teclas.add('ShiftLeft'); for (const [x, y, zz] of pts) { let q = 0; for (;;) { if (Math.hypot(x - j.pos.x, zz - j.pos.z) < cerca && (alto === null || Math.abs(y - j.pos.y) < alto)) break; mira(x, y, zz); await pasa(); t += DT; if ((q += DT) > tope) { j.teclas.clear(); S.atoro = [x, y, zz, ...j.pos.toArray()].map(v => +v.toFixed(1)); return null; } } } j.teclas.clear(); return t; };
    const E = b.estaciones, sale = s => { const a = s.mira * Math.PI / 180; return [s.pos.x + Math.sin(a) * 0.4, s.pos.y, s.pos.z - Math.cos(a) * 0.4]; };
    const [xs, , zs] = sale(E[0]); j.coloca(xs, -zs, E[0].mira); await pasa(20); S.piso = +(j.pos.y - E[0].pos.y).toFixed(2);
    S.pone = usa('Ponerse el equipo') && z.equipo; S.toma = usa('Tomar el propulsor') && z.propulsor;
    const R = T.RUTA, N = T.N, boca = q => q ? [R.X[N - 1], R.Y[N - 1], R.Z[N - 1]] : [R.X[0], R.Y[0], R.Z[0]];
    { const [x, y, q] = boca(0); S.alAgua = await ve([[x + 8, 1.5, q - 140], [x + 6, -5, q - 60], [x + 4, y + 10, q - 20], [x + 1, y + 7, q + 36], [x, y + 2, q + 14], [x, y, q]], { cerca: 7, tope: 120 }); }
    // de un lado al otro: mirando unos metros adelante, como quien va viendo por dónde sigue
    const cruza = async norte => {
      let t = 0, peor = -9, quieto = 0, maxQuieto = 0, rescates = 0, enRes = false, vivos = 0, sinPiedra = 0; j.teclas.add('KeyW'); j.teclas.add('ShiftLeft'); const m = { llamadas: 0, tris: 0, donde: '' }; let i = norte ? 0 : N - 1, foto = 0;
      while (norte ? i < N - 3 : i > 2) {
        const dir = norte ? 1 : -1; while ((norte ? i < N - 1 : i > 0) && Math.hypot(R.X[i] - j.pos.x, R.Y[i] - j.pos.y - j.ojos, R.Z[i] - j.pos.z) > Math.hypot(R.X[i + dir] - j.pos.x, R.Y[i + dir] - j.pos.y - j.ojos, R.Z[i + dir] - j.pos.z) - 0.01) i += dir;
        const k = Math.max(0, Math.min(N - 1, i + dir * 3)); mira(R.X[k], R.Y[k], R.Z[k], 0.2); const a = j.pos.x, c = j.pos.z, e = j.pos.y; await pasa(); t += DT;
        const v = Math.hypot(j.pos.x - a, j.pos.y - e, j.pos.z - c) / DT; quieto = v < 0.5 ? quieto + DT : 0; maxQuieto = Math.max(maxQuieto, quieto); if (z.rescate && !enRes) rescates++; enRes = !!z.rescate; peor = Math.max(peor, T.campo(j.pos.x, j.pos.y + j.ojos, j.pos.z)); vivos = Math.max(vivos, b.vivos.size); if (t > 1200) return { t: null, i, x: j.pos.toArray() };
        // cada 90 m se espera a que esté armado lo de junto y se dibuja uno, para contar
        if (R.S[i] > foto * 90 && norte && b.dentro) { foto++; for (let q = 0; q < 400 && !b.vivos.has(Math.floor(j.pos.z / T.LADO)); q++) { j.teclas.clear(); await pasa(8); await new Promise(s => setTimeout(s, 25)); } if (!b.vivos.has(Math.floor(j.pos.z / T.LADO))) sinPiedra++; pinta = true; await pasa(); pinta = false; const I = w.renderer.info.render; if (Math.abs(T.deBoca(j.pos.x, j.pos.z)) > 36) { if (I.calls > m.llamadas) { m.llamadas = I.calls; m.donde = T.TRAMOS[R.TR[i]].id; } m.tris = Math.max(m.tris, I.triangles); } j.teclas.add('KeyW'); j.teclas.add('ShiftLeft'); }
      }
      j.teclas.clear(); return { t, peor, maxQuieto, rescates, vivos, sinPiedra, ...m };
    };
    S.ida = await cruza(true);
    { const [x, y, q] = boca(1), [a, c, e] = sale(E[1]); S.aTierra = await ve([[x, y + 4, q - 8], [x + 4, y + 11, q - 10], [x + 20, -2, q + 20], [(x + a) / 2, -0.5, (q + e) / 2], [a, c, e]], { cerca: 5, tope: 150 }); if (S.aTierra !== null) await ve([[a, c, e]], { cerca: 0.9, tope: 20, corre: false }); await pasa(20); S.enTierra = !j.nadando && j.pos.y > 0; S.deja = usa('Dejar el equipo') && !z.equipo && !z.propulsor; }
    // la parte de a pie: del agua a la playa de en medio, por la escalera hasta arriba, y de regreso
    usa('Ponerse el equipo'); Object.assign(j, { nadando: true, buceo: true, nado: 1, ojos: 0.3 }); j.pos.set(22, -5, 540); z.enPaso = true; await pasa(3); for (let q = 0; q < 500 && b.vivos.size < 3; q++) { await pasa(8); await new Promise(s => setTimeout(s, 25)); }
    S.orilla = await ve([[30, 1, 530], [36, 1, 522], [41, 1.6, 517.5]], { cerca: 1.6, tope: 60, corre: false }); S.dePie = !j.nadando;
    const L = T.ESCALERA.map(([x, q, y]) => [x, y + 1.5, q]); S.sube = await ve(L, { cerca: 1.3, tope: 40, corre: false, alto: 1.8 }); await pasa(10); S.arriba = w.capas.cuevas.dentro; S.y = +j.pos.y.toFixed(1); S.abajo1 = b.dentro;
    S.baja = await ve([...L].reverse(), { cerca: 1.3, tope: 40, corre: false, alto: 1.8 }); await pasa(5); S.abajo = b.dentro; S.mete = await ve([[36, 0, 522], [28, -1, 532]], { cerca: 2.5, tope: 60, corre: false }); S.nada = j.nadando;
    // y el regreso completo por el mismo camino
    j.teclas.clear(); usa('Tomar el propulsor') || b.toma(true); const [x1, y1, z1] = boca(1); j.buceo = true; j.pos.set(x1, y1, z1); z.enPaso = true; await pasa(3); S.vuelta = await cruza(false); await pasa(120); S.suelta = b.vivos.size;
    d[f] = real; return S;
  });
  const min = s => s === null || s === undefined ? '—' : `${Math.floor(s / 60)} min ${Math.round(s % 60)} s`;
  dice(r.pone && r.toma, 'Se pone el equipo y toma el propulsor', `piso ${r.piso} m`);
  dice(r.alAgua !== null, 'De la playa al agua y hasta el fondo', min(r.alAgua));
  dice(r.ida.t && r.ida.maxQuieto < 3 && !r.ida.rescates && r.ida.peor < 0, 'Bucea de principio a fin sin atorarse', `${min(r.ida.t)} · más quieto ${r.ida.maxQuieto?.toFixed(1)} s · rescates ${r.ida.rescates} · lo más cerca de la piedra ${(-r.ida.peor)?.toFixed(2)} m`);
  dice(r.ida.t >= 360 && r.ida.t <= 480, 'El paseo dura entre 6 y 8 minutos', min(r.ida.t));
  dice(r.ida.llamadas > 0 && r.ida.llamadas <= TOPE[0] && r.ida.tris <= TOPE[1], `Lo que se dibuja cabe en su tope (${calidad})`, `${r.ida.llamadas} llamadas · ${Math.round(r.ida.tris / 1000)} mil triángulos · hasta ${r.ida.vivos} pedazos`);
  dice(!r.ida.sinPiedra, 'Cada pedazo del fondo se arma cuando se pide (aquí se le espera)');
  dice(r.aTierra !== null && r.enTierra && r.deja, 'Sale a la playa y deja el equipo', min(r.aTierra));
  dice(r.orilla !== null && r.dePie, 'Sale del agua a pie', min(r.orilla));
  dice(r.sube !== null && r.arriba === 'lago' && !r.abajo1, 'Sube', `altura ${r.y} m`);
  dice(r.baja !== null && r.abajo && r.mete !== null && r.nada, 'Y vuelve a bajar al agua');
  dice(r.vuelta.t && r.vuelta.maxQuieto < 3 && !r.vuelta.rescates && r.vuelta.peor < 0, 'De regreso tampoco se atora', min(r.vuelta.t));
  dice(r.atoro === undefined, 'Nadie se quedó a medias', r.atoro ? r.atoro.join(' ') : ''); dice(!o.errores.length, 'Sin errores', o.errores.slice(0, 3).join(' | '));
  await o.cierra(); process.exit(mal ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
