// RLR · Isla La Encantada — Ricardo López Reyero
// Casa Marea se recorre entera: sale del Muelle de Bienvenida, cruza el puente y anda por la plaza y los cuatro pisos.
//   ISLA_GPU=1 node herramientas/pruebas/tienda.cjs        (sin tarjeta gráfica: TOPE=900000 node …)
// 1. Con las reglas del visitante (sus muros, su piso, su escalón) marca todo lo que se alcanza a pie desde donde uno aparece. Pasa si llega
//    a cada ancla que se usa (caja, probadores, elevador, quien atiende, lo que se exhibe), si por ningún lado se cae y si cabe de pie.
// 2. Que la puerta sea la única salida a pie: con ella tapada, adentro no se entra.
// 3. Los pasos: con 1.40 m de ancho también se llega de la puerta a cada piso, a la caja y a los probadores.
// 4. Camina de verdad, con la tecla de avanzar, a los cuatro pisos y de regreso al muelle.
// 5. En cada piso cabe la ropa: metros de barra, lugares de repisa y pedestales.
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const { pagina, cierra, errores } = await abre({ consulta: 'solo=terreno,caminos,edificios&calidad=baja&gente=0', ancho: 64, alto: 48, tope: Number(process.env.TOPE) || 900000 });
  let mal = 0; const dice = (bien, t) => { console.log((bien ? '  ✓ ' : '  ✗ ') + t); if (!bien) mal++; };
  const r = await pagina.evaluate(async () => {
    mundo.corre(false); const P = mundo.D.piezas.find(p => p.tipo === 'tienda_moda'), M = mundo.D.piezas.find(p => p.tipo === 'muelle_llegada'), A = (await (await fetch('./modelos/indice.json')).json()).tienda_moda.anclas, col = mundo.colisiones, j = mundo.jugador, a = P.mira * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), H = 0.2;
    const fuera = (x0, y0) => { const x = x0 + 0.017, y = y0 + 0.011; return [P.e + x * c + y * s, -(P.n - x * s + y * c)]; }, dentro = (X, Z) => { const de = X - P.e, dn = -Z - P.n; return [de * c - dn * s, de * s + dn * c]; };
    const am = M.mira * Math.PI / 180, [x0, y0] = dentro(M.e - Math.sin(am) * 5.5, -(M.n - Math.cos(am) * 5.5)), V = mundo.camara.position.clone(), W = V.clone();
    const alcanza = (radio, tapa, desde) => {
      const visto = new Map(), cola = [], caidas = [], bajos = [], pon = (i, k, y, de) => { const q = `${i},${k},${Math.round(y / 0.8)}`; if (visto.has(q)) return; const n = { i, k, y, de }; visto.set(q, n); cola.push(n); };
      const [i0, k0] = desde.map(v => Math.round(v / H)), [X0, Z0] = fuera(i0 * H, k0 * H), h0 = col.piso(X0, 7.4, Z0); pon(i0, k0, h0, null);
      for (let q = 0; q < cola.length; q++) { const n = cola[q]; if (n.k * H > 30 && Math.hypot(n.i * H - x0, n.k * H - y0) > 7) continue;
        for (const [di, dk] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const x = (n.i + di) * H, y = (n.k + dk) * H; if (tapa && y > 7.2 && y < 8.2 && Math.abs(x) < 2.2) continue; const [X, Z] = fuera(x, y), e = col.empuja(X, n.y, Z, radio, 1.7);
          if (Math.hypot(e.x - X, e.z - Z) > 0.08) continue; const h = col.piso(X, n.y, Z), alto = h === null ? -9 : h; if (alto - n.y > 0.6) continue;
          if (n.y - alto > 0.7) { if (y < 22) caidas.push([x, y, n.y, alto].map(v => +v.toFixed(2))); continue; } pon(n.i + di, n.k + dk, alto, n); } }
      return { T: [...visto.values()], caidas, bajos };
    };
    const piso = z => (z - 3.25) / 4, hay = (R, q, d) => { let m = null, dm = d; for (const n of R.T) { const t = Math.hypot(n.i * H - q.x, n.k * H - q.y); if (t < dm && Math.abs(n.y - q.z) < 0.5) { dm = t; m = n; } } return m; };
    const R = alcanza(0.35, false, [x0, y0]), faltan = []; const suelo = (q, d = 0.5) => ({ ...q, z: 3.25 + 4 * q.piso, d });
    for (const [k, d] of [['caja', 0.4], ['vendedor', 0.4], ['elevador', 0.4], ['probador', 0.4], ['entrada', 0.3], ['ropa', 1.1]]) for (const q of A[k]) { const t = k === 'ropa' ? Math.max(d, (q.largo || 0) / 2 + 0.2, 0.9) : d; if (!hay(R, suelo(q), t)) faltan.push(`${k} piso ${q.piso} en ${q.x}, ${q.y}`); }
    for (const q of A.espejo) { const g = q.rz * Math.PI / 180, x = q.x - Math.sin(g) * 2.5, y = q.y + Math.cos(g) * 2.5, p = Math.floor(piso(q.z)), enProbador = A.probador.some(o => o.piso === p && Math.abs(o.x - q.x) < 0.95 && Math.abs(o.y - q.y) < 1.1); if (!enProbador && !hay(R, { x, y, z: 3.25 + 4 * p }, 0.45)) faltan.push(`2.5 m frente al espejo del piso ${p} en ${q.x}, ${q.y}`); }
    for (const n of R.T) { const y = n.k * H; if (y > 22) continue; const [X, Z] = fuera(n.i * H, y); V.set(X, n.y + 0.7, Z); W.set(X, n.y + 1.95, Z); if (col.tapado(V, W, 0.02)) R.bajos.push([+(n.i * H).toFixed(2), +y.toFixed(2), +n.y.toFixed(2)]); }
    const sin = alcanza(0.35, true, [x0, y0]), cuela = sin.T.filter(n => n.k * H < 7.2 && Math.abs(n.i * H) < 9.8 && n.k * H > -7.3).length;
    const ancho = alcanza(0.68, false, [0, 9.4]), estrecho = []; for (const p of [0, 1, 2, 3]) { const z = 3.25 + 4 * p; if (!hay(ancho, { x: 0, y: 1.2, z }, 1.6)) estrecho.push('piso ' + p); } for (const [k, d] of [['caja', 0.8], ['probador', 2.1]]) for (const q of A[k]) if (!hay(ancho, suelo(q), d)) estrecho.push(`${k} piso ${q.piso} ${q.x}`);
    const areas = [0, 1, 2, 3].map(p => +(R.T.filter(n => Math.abs(n.y - 3.25 - 4 * p) < 0.3 && n.k * H < 7.4).length * H * H).toFixed(0));
    // A pie, de verdad: del muelle a cada piso y a las cabinas
    const anda = [], metas = [['plaza', { x: 0, y: 11, z: 7.25 }], ...[0, 1, 2, 3].map(p => ['piso ' + p, { x: p ? -1.6 : -1, y: 1.2, z: 3.25 + 4 * p }]), ...A.probador.filter((q, i) => i % 3 === 1).map(q => ['probador ' + q.piso, suelo(q)]), ['caja', suelo(A.caja[0])], ['terraza', { x: 0, y: 8.6, z: 11.25 }], ['mapa', { x: 6, y: 11.25, z: 7.25 }]];
    j.libre = false;
    const camina = (ruta, t0) => { let k = 0, t = 0, nada = false; const tope = ruta.length * H / 1.1 + 14; while (k < ruta.length - 1 && t < tope) { while (k < ruta.length - 1 && Math.hypot(ruta[k][0] - j.pos.x, ruta[k][1] - j.pos.z) < 0.30) k++; j.rumbo = Math.atan2(ruta[k][0] - j.pos.x, -(ruta[k][1] - j.pos.z)); j.teclas.clear(); j.teclas.add('KeyW'); j.actualiza(1 / 30); nada ||= j.nadando; t += 1 / 30; } j.teclas.clear(); const f = ruta[ruta.length - 1]; return { d: Math.hypot(f[0] - j.pos.x, f[1] - j.pos.z), nada, t }; };
    for (const [n, q] of metas) { const m = hay(R, q, 1.0); if (!m) { anda.push(n + ': no se alcanza'); continue; } const ruta = []; for (let x = m; x; x = x.de) ruta.push(fuera(x.i * H, x.k * H)); ruta.reverse(); j.nadando = false; j.pos.set(ruta[0][0], 7.25, ruta[0][1]); j.vel.set(0, 0); j.velY = 0; j.enSuelo = true;
      const ida = camina(ruta), y = j.pos.y; if (ida.d > 0.6 || ida.nada || Math.abs(y - m.y) > 0.5) { anda.push(`${n}: se queda a ${ida.d.toFixed(1)} m en ${dentro(j.pos.x, j.pos.z).map(v => v.toFixed(1))} a ${y.toFixed(1)} m de altura`); continue; } const vuelta = camina(ruta.slice().reverse()); if (vuelta.d > 0.6 || vuelta.nada) anda.push(`${n}: de regreso se queda en ${dentro(j.pos.x, j.pos.z).map(v => v.toFixed(1))}`); }
    const cabe = [0, 1, 2, 3].map(p => { const L = A.ropa.filter(q => q.piso === p), d = p ? 0.42 : 0.34, S = (f, g) => +L.filter(f).reduce((t, q) => t + g(q), 0).toFixed(1); return { barra: S(q => q.tipo === 'barra', q => q.largo), lugares: S(q => /repisa|mesa|cajon/.test(q.tipo) && !q.alta, q => Math.floor(q.largo / d) * Math.max(1, Math.floor(q.fondo / 0.42))), pedestales: S(q => q.tipo === 'maniqui', () => 1), f: L.filter(q => q.sexo === 'f').length, m: L.filter(q => q.sexo === 'm').length }; });
    const l = mundo.D && (await import('./js/nucleo/lugares.js')).LUGARES.find(x => x.id === 'tienda').punto(); j.coloca(l.e, l.n, l.rumbo, undefined, l.alto);
    return { areas, faltan, caidas: R.caidas, bajos: R.bajos, cuela, estrecho, anda, cabe, llega: [...dentro(j.pos.x, j.pos.z), j.pos.y].map(v => +v.toFixed(2)) };
  });
  console.log(`a pie, por piso: ${r.areas.map((m, p) => `${p}: ${m} m²`).join(' · ')}`);
  dice(r.areas.every(m => m > 80), 'los cuatro pisos se recorren'); dice(!r.faltan.length, r.faltan.length ? `no se llega a ${r.faltan.length}: ${r.faltan.slice(0, 12).join(' | ')}` : 'se llega a todo lo que se usa');
  dice(!r.caidas.length, r.caidas.length ? `${r.caidas.length} orillas por donde uno se cae: ${JSON.stringify(r.caidas.slice(0, 10))}` : 'por ningún lado se cae'); dice(!r.bajos.length, r.bajos.length ? `${r.bajos.length} lugares con techo bajo: ${JSON.stringify(r.bajos.slice(0, 10))}` : 'cabe de pie en todos lados');
  dice(!r.cuela, r.cuela ? `hay otra entrada además de la puerta (${r.cuela} lugares)` : 'la puerta es la única salida a pie'); dice(!r.estrecho.length, r.estrecho.length ? `con 1.40 m de ancho no se llega a ${r.estrecho.join(', ')}` : 'los pasos tienen 1.40 m o más');
  dice(!r.anda.length, r.anda.length ? `caminando: ${r.anda.join(' · ')}` : 'caminando va y vuelve a todos lados');
  r.cabe.forEach((q, p) => dice(p ? q.barra >= 14 && q.lugares >= (p === 3 ? 30 : 40) && q.pedestales >= (p === 3 ? 8 : 6) : q.barra >= 5 && q.lugares >= 100 && !q.pedestales, `piso ${p}: ${q.barra} m de barra, ${q.lugares} lugares doblados, ${q.pedestales} pedestales (${q.f} de mujer, ${q.m} de hombre)`));
  dice(Math.abs(r.llega[2] - 7.25) < 0.1 && r.llega[1] > 11 && r.llega[1] < 14.4, `viajando desde el mapa se aparece en la plaza (${r.llega})`);
  if (errores.length) dice(false, errores.slice(0, 3).join(' | '));
  await cierra(); console.log(mal ? `\nFALLARON ${mal}` : '\nTODO BIEN'); process.exit(mal ? 1 : 0);
})().catch(e => { console.error(String(e.stack || e).slice(0, 900)); process.exit(1); });
