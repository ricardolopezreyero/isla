// RLR · Isla La Encantada — Ricardo López Reyero
// Los yates de la marina se recorren enteros: sale del muelle, cruza la pasarela y anda por todas las cubiertas y cuartos.
//   ISLA_GPU=1 node herramientas/pruebas/yates.cjs [yate_insignia yate_laguna …]        sin nombres: uno de cada modelo
// (Del muelle y de la plataforma de baño, a ras de agua, sí se puede echar uno al mar: ésas no cuentan como caídas.)
// 1. Con las mismas reglas del visitante (sus muros, su piso, su escalón), marca cada lugar que se alcanza a pie desde el muelle.
//    Pasa si llega a todos los cuartos y cubiertas, si en ningún paso se cae y si hay 1.95 m libres sobre la cabeza.
// 2. Camina de verdad, con la tecla de avanzar, de la pasarela a cada cuarto.
// 3. Que cada yate esté bien puesto: no toca el muelle ni a su vecino, y flota con la cubierta sobre el agua.
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const { pagina, cierra, errores } = await abre({ consulta: 'calidad=baja&gente=0', ancho: 320, alto: 200, tope: 900000 });
  await pagina.evaluate(() => mundo.corre(false));
  const ids = process.argv.slice(2), lista = await pagina.evaluate(ids => { const v = new Set(); return mundo.D.piezas.filter(p => /^yate/.test(p.tipo) && (ids.length ? ids.includes(p.id) : !v.has(p.tipo) && v.add(p.tipo))).map(p => p.id); }, ids);
  let mal = 0; const dice = (bien, t) => { console.log((bien ? '  ✓ ' : '  ✗ ') + t); if (!bien) mal++; };
  for (const id of lista) {
    const r = await pagina.evaluate(async id => {
      const P = mundo.D.piezas.find(p => p.id === id), info = (await (await fetch('./modelos/indice.json')).json())[P.tipo], col = mundo.colisiones, j = mundo.jugador, a = P.mira * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
      const fuera = (x0, y0) => { const x = x0 + 0.017, y = y0 + 0.011; return [P.e + x * c + y * s, -(P.n - x * s + y * c)]; }, dentro = (X, Z) => { const de = X - P.e, dn = -Z - P.n; return [de * c - dn * s, de * s + dn * c]; };
      const H = 0.2, visto = new Map(), cola = [], caidas = [], bajos = [], clave = (i, k, y) => `${i},${k},${Math.round(y / 0.8)}`, popa = info.caja[1];      // el muelle queda en la popa, donde apoya la pasarela
      const pon = (i, k, y, de) => { const q = clave(i, k, y); if (visto.has(q)) return; const n = { i, k, y, de }; visto.set(q, n); cola.push(n); };
      const [X0, Z0] = fuera(0, popa + 0.4), y0 = col.piso(X0, 2.4, Z0); if (y0 === null) return { error: 'no hay muelle al pie de la pasarela' };
      pon(0, Math.round((popa + 0.4) / H), y0, null);
      for (let q = 0; q < cola.length; q++) {
        const n = cola[q], b = [n.i * H, n.k * H];
        if (b[1] < popa - 1.2 || Math.abs(b[0]) > 7 && b[1] < -15) continue;
        for (const [di, dk] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
          const x = (n.i + di) * H, y = (n.k + dk) * H, [X, Z] = fuera(x, y), e = col.empuja(X, n.y, Z, 0.35, 1.7);
          if (Math.hypot(e.x - X, e.z - Z) > 0.08) continue;
          const h = col.piso(X, n.y, Z), alto = h === null ? -9 : h; if (alto - n.y > 0.6) continue;
          if (n.y - alto > 0.7) { if (y > popa + 1.6 && (n.y > 1.9 || alto > -5)) caidas.push([x, y, n.y, alto].map(v => +v.toFixed(2))); continue; }
          pon(n.i + di, n.k + dk, alto, n);
        }
      }
      const T = [...visto.values()], cuartos = info.anclas.cuarto.map(q => { let m = null, d = 1e9, area = 0; for (const n of T) { const x = n.i * H - q.x, y = n.k * H - q.y; if (Math.abs(x) < q.an && y > q.y0 && y < q.y1 && Math.abs(n.y - q.z) < 0.5) { area += H * H; const e = Math.hypot(x, y - (q.y0 + q.y1) / 2); if (e < d) { d = e; m = n; } } } return { zona: q.zona, area: +area.toFixed(1), m }; });
      const V = new (mundo.camara.position.constructor)(), W = V.clone();
      for (const n of T) { const [X, Z] = fuera(n.i * H, n.k * H); if (n.k * H < popa + 3) continue; V.set(X, n.y + 0.7, Z); W.set(X, n.y + 1.95, Z); if (col.tapado(V, W, 0.02)) bajos.push([+(n.i * H).toFixed(2), +(n.k * H).toFixed(2), +n.y.toFixed(2), 'viene de ' + (n.de ? [n.de.i * H, n.de.k * H, n.de.y].map(v => v.toFixed(2)) : '')]); }
      const niveles = {}; for (const n of T) if (n.k * H > popa + 3) { const q = n.y.toFixed(0); niveles[q] = (niveles[q] || 0) + H * H; }
      // Camina de verdad por el camino encontrado
      const anda = []; j.libre = false; const pasos = mundo.jugador;
      for (const q of cuartos) {
        if (!q.m) continue; const ruta = []; for (let n = q.m; n; n = n.de) ruta.push(fuera(n.i * H, n.k * H)); ruta.reverse(); pasos.nadando = false; pasos.pos.set(X0, y0, Z0); pasos.vel.set(0, 0); pasos.velY = 0; pasos.enSuelo = true;
        let k = 0, t = 0, nada = false; const tope = ruta.length * H / 1.2 + 12;
        while (k < ruta.length - 1 && t < tope) { while (k < ruta.length - 1 && Math.hypot(ruta[k][0] - pasos.pos.x, ruta[k][1] - pasos.pos.z) < 0.30) k++; pasos.rumbo = Math.atan2(ruta[k][0] - pasos.pos.x, -(ruta[k][1] - pasos.pos.z)); pasos.teclas.clear(); pasos.teclas.add('KeyW'); pasos.actualiza(1 / 30); t += 1 / 30; nada ||= pasos.nadando; if (nada) break; }
        pasos.teclas.clear(); const f = ruta[ruta.length - 1], d = Math.hypot(f[0] - pasos.pos.x, f[1] - pasos.pos.z); if (d > 0.6 || nada || Math.abs(pasos.pos.y - q.m.y) > 0.6) anda.push(`${q.zona}: se queda a ${d.toFixed(1)} m, en ${dentro(pasos.pos.x, pasos.pos.z).map(v => v.toFixed(1))}, altura ${pasos.pos.y.toFixed(2)}${nada ? ' (cayó al agua)' : ''}`);
      }
      // Bien puesto: el casco contra los demás yates y contra las tablas del muelle (0.5 m de aire por lo menos)
      const b = info.caja, orilla = [], marina = mundo.D.piezas.find(p => p.tipo === 'marina'), am = marina.mira * Math.PI / 180;
      const casco = (T, I, h) => { const L = [], g = T.mira * Math.PI / 180; for (let y = -I * 0.4; y <= I / 2; y += 1) for (const x of [-1, 1]) { const w = (I > 50 ? 5.5 : 4.2) * Math.max(0, 1 - Math.max(0, (y / I + 0.1) / 0.6) ** 2.7) ** 0.8, xx = x * w; L.push([T.e + xx * Math.cos(g) + y * Math.sin(g), T.n - xx * Math.sin(g) + y * Math.cos(g)]); } return L; };
      const L = T => casco(T, T.tipo === 'yate_insignia' ? 59 : 41), mio = L(P); let vecino = 1e9, muelle = 1e9;
      for (const q of mundo.D.piezas) if (/^yate/.test(q.tipo) && q !== P) for (const u of L(q)) for (const v of mio) vecino = Math.min(vecino, Math.hypot(u[0] - v[0], u[1] - v[1]));
      const tabla = (e, n) => { const de = e - marina.e, dn = n - marina.n, x = de * Math.cos(am) - dn * Math.sin(am), y = de * Math.sin(am) + dn * Math.cos(am), R = [[-2.5, 2.5, -14, 150], ...[45, 75, 105, 135].map(k => [-34, 34, k - 1.4, k + 1.4])]; return Math.min(...R.map(([a, b, c, d]) => Math.hypot(Math.max(a - x, 0, x - b), Math.max(c - y, 0, y - d)))); };
      for (const [e, n] of mio) muelle = Math.min(muelle, tabla(e, n)); let fondo = 1e9; for (const [e, n] of mio) fondo = Math.min(fondo, -mundo.altura(e, n));
      return { nombre: P.nombre, celdas: T.length, niveles, cuartos: cuartos.map(({ zona, area }) => [zona, area]), caidas: caidas.slice(0, 8), nc: caidas.length, bajos: bajos.slice(0, 8), nb: bajos.length, anda, vecino, muelle, fondo };
    }, id);
    if (r.error) { dice(false, `${id}: ${r.error}`); continue; }
    console.log(`\n${id} «${r.nombre}» · ${(r.celdas / 25).toFixed(0)} m² a pie · por altura: ${Object.entries(r.niveles).sort((a, b) => a[0] - b[0]).map(([h, m]) => `${h} m: ${m.toFixed(0)} m²`).join(', ')}`);
    const no = r.cuartos.filter(q => q[1] < 0.5); dice(!no.length, no.length ? `no se llega a: ${no.map(q => q[0]).join(', ')}` : `se llega a los ${r.cuartos.length} cuartos: ${r.cuartos.map(q => `${q[0]} ${q[1]}`).join(', ')}`);
    dice(!r.nc, r.nc ? `${r.nc} orillas por donde uno se cae, p. ej. ${JSON.stringify(r.caidas)}` : 'por ningún lado se cae'); dice(!r.nb, r.nb ? `${r.nb} lugares con techo bajo, p. ej. ${JSON.stringify(r.bajos)}` : 'cabe de pie en todos lados');
    dice(!r.anda.length, r.anda.length ? `caminando: ${r.anda.join(' · ')}` : 'caminando llega a todos los cuartos');
    dice(r.muelle > 0.4 && r.vecino > 3 && r.fondo > 3, `aire con el muelle ${r.muelle.toFixed(2)} m · con el vecino ${r.vecino.toFixed(1)} m · fondo ${r.fondo.toFixed(1)} m`);
  }
  if (errores.length) dice(false, errores.slice(0, 3).join(' | '));
  await cierra(); console.log(mal ? `\nFALLARON ${mal}` : '\nTODO BIEN'); process.exit(mal ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });
