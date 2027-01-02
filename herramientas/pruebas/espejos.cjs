// RLR · Isla La Encantada — Ricardo López Reyero
// Los espejos reflejan de verdad, con quien sea que esté enfrente.
//   ISLA_GPU=1 node herramientas/pruebas/espejos.cjs [alta|media|baja] [todos|gente|costo|busca|foto=<carpeta>] …      sin decir nada: media, todos + gente + costo
// todos   se para frente a cada espejo distinto de la isla (uno de cada modelo) y comprueba que el vigía lo prende, que su imagen es nueva, y que el propio avatar sale en él.
// gente   con 1, 2, 3, 4, 5, 10 y 20 personas a la espalda: quita y pone a cada una y mide en la pantalla que salga en el espejo y justo donde manda la geometría.
// costo   milisegundos por cuadro con los espejos prendidos y apagados, y cuántas veces se congela al llegar.
// foto=…  además guarda una imagen de cada espejo de data/mundo.json (para verlos). busca: dónde cabe uno de pie en la casa o pieza dada (busca=casa1, o lo más cerca de un punto de ella: busca=casa1@0,3 → [x, y, piso, rz, metros libres]).
const { abre } = require('./navegador.cjs'), fs = require('fs'), path = require('path');
const _RLR = 'Ricardo López Reyero', args = process.argv.slice(2), nivel = args.find(a => /^(alta|media|baja)$/.test(a)) || 'media', foto = args.find(a => a.startsWith('foto='))?.slice(5), pide = q => args.includes(q) || !args.some(a => /^(todos|gente|costo|foto=|busca=)/.test(a)), sitio = args.filter(a => a.startsWith('busca=')).map(a => a.slice(6)), solo = args.find(a => a.startsWith('solo='))?.slice(5);
const capa = pide('gente') || pide('todos') || pide('costo') ? '' : '&gente=0';
(async () => {
  const { pagina: p, cierra, errores, carga } = await abre({ consulta: `calidad=${nivel}&hora=11${capa}`, ancho: 1000, alto: 640, tope: 600000 }); let mal = 0; const dice = (si, t) => { console.log((si ? '  ✓ ' : '  ✗ ') + t); if (!si) mal++; };
  console.log(`calidad ${nivel} · abrió en ${carga.toFixed(0)} s`);
  await p.evaluate(() => {
    mundo.corre(false); const T = mundo.THREE, gl = mundo.renderer.getContext(), E = mundo.capas.espejos, V = new T.Vector3();
    const P = window.PR = {
      E, lee() { const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, a = new Uint8Array(w * h * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, a); return { a, w, h }; },
      pasos(n, dt = 0.05) { for (let i = 0; i < n; i++) mundo.paso(dt); },
      /** Se para frente al espejo, a `d` metros y corrido `lado`, viéndolo de frente. */
      frente(e, d, lado = 0) { const j = mundo.jugador, x = e.pos.x + e.frente.x * d + e.frente.z * lado, z = e.pos.z + e.frente.z * d - e.frente.x * lado, y = j._suelo(x, z, e.pos.y - e.alto / 2 + 0.6); j.libre = false; j.nadando = false; j.pos.set(x, y, z); j.vel?.set(0, 0); j.velY = 0; j.enSuelo = true; j.rumbo = Math.atan2(-e.frente.x, e.frente.z); j.incl = 0; j._camara(true); const ojo = mundo.camara.position.y; if (e.pos.y + e.alto / 2 < ojo - 0.1) { j.incl = Math.atan2(e.pos.y - ojo, d); j._camara(true); } },
      libre(e) { const sienta = e.alto < 1, o = V.copy(e.pos).addScaledVector(e.frente, sienta ? 0.62 : 0.1).clone(), b = new T.Vector3(); o.y = e.alto < 1 ? o.y : Math.max(o.y - 0.3, e.pos.y - e.alto / 2 + 0.2); const menos = sienta ? 1.4 : 0.7; for (let d = 3.2; d > menos; d -= 0.2) { b.copy(e.pos).addScaledVector(e.frente, d + 0.35).setY(o.y); if (!mundo.colisiones.tapado(o, b, 0.02)) return d; } return menos; },
      /** La luna en la pantalla, en pixeles: [x0, y0, x1, y1] (y hacia arriba). */
      luna(e, { w, h }) { const r = [1e9, 1e9, -1e9, -1e9]; for (const i of [-1, 1]) for (const k of [-1, 1]) { V.copy(e.pos); V.x += e.frente.z * e.ancho / 2 * i; V.z -= e.frente.x * e.ancho / 2 * i; V.y += e.alto / 2 * k; V.project(mundo.camara); const x = (V.x + 1) / 2 * w, y = (V.y + 1) / 2 * h; r[0] = Math.min(r[0], x); r[1] = Math.min(r[1], y); r[2] = Math.max(r[2], x); r[3] = Math.max(r[3], y); } return [Math.max(0, r[0] | 0), Math.max(0, r[1] | 0), Math.min(w, r[2] | 0), Math.min(h, r[3] | 0)]; },
      /** Qué cambió entre dos imágenes dentro de un rectángulo: cuántos pixeles y su caja. */
      cambia(A, B, [x0, y0, x1, y1], u = 24) { let n = 0, sx = 0, sy = 0; const c = [1e9, 1e9, -1e9, -1e9]; for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) { const i = (y * A.w + x) * 4; if (Math.abs(A.a[i] - B.a[i]) + Math.abs(A.a[i + 1] - B.a[i + 1]) + Math.abs(A.a[i + 2] - B.a[i + 2]) > u) { n++; sx += x; sy += y; c[0] = Math.min(c[0], x); c[1] = Math.min(c[1], y); c[2] = Math.max(c[2], x); c[3] = Math.max(c[3], y); } } return { n, x: sx / n, y: sy / n, c }; },
      /** Dónde debe verse, en la pantalla, el reflejo de un punto: el punto pasado al otro lado del espejo. */
      reflejo(e, q, { w, h }) { const d = (q.x - e.pos.x) * e.frente.x + (q.z - e.pos.z) * e.frente.z; V.set(q.x - 2 * d * e.frente.x, q.y, q.z - 2 * d * e.frente.z).project(mundo.camara); return [(V.x + 1) / 2 * w, (V.y + 1) / 2 * h]; },
    };
  });
  await p.evaluate(async () => { for (let i = 0; i < 60 && !mundo.capas.yo?.obj && i < 60; i++) { PR.pasos(2); await new Promise(r => setTimeout(r, 100)); } });
  const quieto = () => p.evaluate(async () => { PR.pasos(4); await new Promise(r => setTimeout(r, 60)); });

  if (pide('todos') || foto) {
    const n = await p.evaluate(solo => { const visto = new Set(), idx = new Map(); PR.lista = []; for (const e of PR.E.espejos) { const q = mundo.D.piezas.find(x => x.id === e.de), k = (q ? q.tipo + (q.variante || 0) : e.de) + (e.nuevo ? '*' : ''), c = idx.get(k + e.de) || 0; idx.set(k + e.de, c + 1); if (c > 5 && q?.tipo === 'ala') continue; const u = k + c; if (visto.has(u) || solo && !u.includes(solo)) continue; visto.add(u); PR.lista.push([u, e]); } return PR.lista.length; }, solo);
    const malos = []; let sinYo = 0, hechos = 0;
    for (let i = 0; i < n; i++) {
      await p.evaluate(i => { const e = PR.lista[i][1]; PR.d = Math.min(PR.libre(e), e.ancho > 2 ? 3 : 2); PR.frente(e, PR.d); }, i);
      if (!pide('todos') && !(await p.evaluate(i => PR.lista[i][1].nuevo, i))) continue;
      let r; for (const lado of [0, 0.35, -0.35]) {      // si alguien quedó parado en medio, se hace a un lado, como cualquiera
      if (lado) await p.evaluate(([i, l]) => PR.frente(PR.lista[i][1], PR.d, l), [i, lado]);
      for (let k = 0; k < 3; k++) await quieto();
      r = await p.evaluate(i => {
        const [u, e] = PR.lista[i], yo = mundo.capas.yo; PR.pasos(4); const c = e.cristal, A = PR.lee(), L = PR.luna(e, A); const obj = []; mundo.raiz.traverse(o => { if (o.visible && (o.layers.mask & 2) && !(o.layers.mask & 1)) obj.push(o); });
        for (const o of obj) o.userData.__m = o.layers.mask, o.layers.mask = 0; PR.pasos(4, 0); const B = PR.lee(); for (const o of obj) o.layers.mask = o.userData.__m; PR.pasos(4, 0); const C = PR.lee();
        const yoEn = PR.cambia(A, B, L), ruido = PR.cambia(A, C, L);
        return { u, de: e.de, d: +PR.d.toFixed(1), vivo: !!c?.visible, fresco: !!c?.fresco, llena: +e.llena.toFixed(3), px: yoEn.n, ruido: ruido.n, obj: obj.length, L, cam: mundo.camara.position.toArray().map(v => +v.toFixed(1)), libre: e.libre };
      }, i); if (r.vivo && r.fresco && r.px > 150 && r.px > r.ruido * 1.5) break; }
      hechos++;
      const alto = r.L[3] - r.L[1], area = Math.max(1, (r.L[2] - r.L[0]) * alto), bien = r.vivo && r.fresco, yo = r.px > 150 && r.px > r.ruido * 1.5; if (!yo) sinYo++;
      if (!bien || !yo) malos.push(r); if (foto) { fs.mkdirSync(foto, { recursive: true }); await p.evaluate(() => mundo.paso(0)); await p.screenshot({ path: path.join(foto, `${r.u.replace('*', '_n')}.jpg`), type: 'jpeg', quality: 80 }); }
    }
    dice(!malos.length, `${hechos} espejos distintos: ${hechos - malos.length} reflejan y uno se ve en ellos`); for (const r of malos) console.log('     ' + JSON.stringify(r));
  }

  if (pide('gente')) for (const [cual, tope] of [['tienda_moda', 20], ['yate_insignia*', 10], ['muelle_llegada*', 5], ['horizonte', 5]]) for (const n of [1, 2, 3, 4, 5, 10, 20].filter(k => k <= tope)) {
    await p.evaluate(async ({ cual, n }) => {
      const E = PR.E.espejos, q = id => mundo.D.piezas.find(x => x.id === id)?.tipo || id, e = PR.e = E.filter(x => cual.endsWith('*') ? x.nuevo && q(x.de) === cual.slice(0, -1) : q(x.de) === cual).sort((a, b) => b.ancho * b.alto - a.ancho * a.alto)[0], G = mundo.capas.gente;
      for (const o of PR.van || []) G.despide(o); const arch = [...G.multitud.fichas.keys()].filter(k => !G.multitud.fichas.get(k).uniforme); PR.van = []; for (let i = 0; i < n; i++) { const o = G.visita(arch[(i * 7) % arch.length]); if (o) PR.van.push(o); }
      const fondo = PR.libre(e), d = PR.d = Math.min(n > 5 ? 2.4 : 1.5, fondo), W = Math.min(e.ancho, 1.5 * d); PR.frente(e, d);
      // cada quien en su propia rendija del espejo (nadie atrás de uno ni de otro: a ése lo taparía, como en la vida) y en tres filas
      const T = n + (n % 2 ? 2 : 1), sitios = [...Array(T).keys()].map(k => ((k + 0.5) / T - 0.5) * 0.9 * W).filter(u => Math.abs(u) > 1e-6).sort((a, b) => Math.abs(a) - Math.abs(b)).slice(0, n); if (n < 3) for (let k = 0; k < n; k++) sitios[k] = (k ? -1 : 1) * Math.min(0.3, W * 0.33);
      PR.van.forEach((o, i) => { const m = d + 0.8 + (i >> 1) % 3 * 0.7, lado = sitios[i] * (d + m) / d; const x = e.pos.x + e.frente.x * m + e.frente.z * lado, z = e.pos.z + e.frente.z * m - e.frente.x * lado; o.pos.set(x, mundo.jugador.pos.y, z); o.giro = Math.atan2(-e.frente.x, -e.frente.z); o.anda = false; o.vel = 0; });
    }, { cual, n });
    for (let k = 0; k < 30; k++) { await p.evaluate(async () => { PR.pasos(5); await new Promise(r => setTimeout(r, 80)); }); if (await p.evaluate(() => PR.van.every(o => o.completo))) break; }
    const r = await p.evaluate(() => {
      const e = PR.e, M = mundo.capas.gente.multitud; PR.pasos(3); const sal = [];
      for (const o of PR.van) {
        PR.pasos(4, 0); const A = PR.lee(), y = o.pos.y, hueso = o.huesos?.cabeza, v = new mundo.THREE.Vector3(); (hueso || o.obj).updateWorldMatrix(true, false); v.setFromMatrixPosition((hueso || o.obj).matrixWorld); if (!hueso) v.y += 1.6;
        const cad = new mundo.THREE.Vector3().copy(o.pos); cad.y = v.y - 0.12; const toca = PR.reflejo(e, v, A), L = PR.luna(e, A);
        o.pos.y = -9000; const m = o.obj.position.y; o.obj.position.y = -9000; o.obj.updateMatrixWorld(true); M.ve(o, false); const ve = o.visible; o.visible = false; PR.pasos(4, 0); const B = PR.lee(); o.pos.y = y; o.obj.position.y = m; o.visible = ve; if (ve) M.ve(o, true); PR.pasos(2, 0.05);
        const k = PR.cambia(A, B, L, 30), caja = [toca[0] - 22, toca[1] - 30, toca[0] + 22, toca[1] + 26].map(Math.round), c = PR.cambia(A, B, [Math.max(L[0], caja[0]), Math.max(L[1], caja[1]), Math.min(L[2], caja[2]), Math.min(L[3], caja[3])], 30);
        sal.push({ n: k.n, cara: c.n, completo: !!o.completo, cual: o.completo?.cual, dentro: toca[0] > L[0] && toca[0] < L[2] && toca[1] > L[1] && toca[1] < L[3] });
      }
      return { sal, de: e.de, m: e.ancho + '×' + e.alto, vivos: PR.E.cuenta, pidio: PR.van.length };
    });
    const salen = r.sal.filter(x => x.n > 120).length, lugar = r.sal.filter(x => !x.dentro || x.cara > 25).length, enteras = r.sal.filter(x => x.completo).length;
    dice(r.pidio === n && salen === n && lugar === n, `${r.de} (${r.m} m) con ${n}: salen ${salen}, con la cara en su lugar ${lugar}, con cuerpo de cerca ${enteras}`); if (salen < n || lugar < n) console.log('     ' + JSON.stringify(r.sal));
    if (foto) { fs.mkdirSync(foto, { recursive: true }); await p.evaluate(() => mundo.paso(0)); await p.screenshot({ path: path.join(foto, `gente_${cual.replace('*', '')}_${n}.jpg`), type: 'jpeg', quality: 85 }); }
  }

  if (pide('costo')) {
    const r = await p.evaluate(async () => {
      const gl = mundo.renderer.getContext(), px = new Uint8Array(4), mide = n => { PR.pasos(6, 1 / 60); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const t = performance.now(); let peor = 0; for (let i = 0; i < n; i++) { const a = performance.now(); mundo.paso(1 / 60); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); peor = Math.max(peor, performance.now() - a); } return [+((performance.now() - t) / n).toFixed(1), +peor.toFixed(0)]; };
      const sal = []; for (const t of ['lobby', 'restaurante', 'yate', 'tienda_moda', 'villa']) { const e = PR.E.espejos.filter(x => mundo.D.piezas.find(q => q.id === x.de)?.tipo === t).sort((a, b) => b.ancho * b.alto - a.ancho * a.alto)[0]; if (!e) continue; PR.frente(e, Math.min(2, PR.libre(e))); for (let k = 0; k < 12; k++) { PR.pasos(3); await new Promise(r => setTimeout(r, 60)); } const v = PR.E.vigia, a = n => { v.nivel = n; v.lento = 1 / 45; v.holgado = v.prisa = 0; return mide(40); }, con = a(v.minimo), turno = a(3), c = { ...PR.E.cuenta }, f = PR.E.dibuja; PR.E.dibuja = () => {}; for (const x of PR.E.cristales) x.visible = false; const sin = mide(40); PR.E.dibuja = f; sal.push({ t, con, turno, sin, c }); } return sal;
    });
    for (const q of r) console.log(`     ${q.t}: ${q.con[0]} ms por cuadro con espejos (${q.c.vivos} a la vez), ${q.turno[0]} turnándose, ${q.sin[0]} sin ellos · peor cuadro ${q.con[1]} ms`);
  }

  for (const sitio1 of sitio) {
    const [s, cerca = '0,0'] = sitio1.split('@'), [cx, cy] = cerca.split(',').map(Number);
    const r = await p.evaluate(async ([s, cx, cy]) => {
      const { CASAS } = await import('./js/edificios/capa_casas.js'), c0 = CASAS.find(c => c.id === s); mundo.CASA = () => ({ ...c0, h: mundo.altura(c0.e, c0.n) });
      const T = mundo.THREE, q = mundo.D.piezas.find(x => x.id === s || x.tipo === s), C = mundo.colisiones, j = mundo.jugador, [id, R] = [s, q ? 9 : 7], a = new T.Vector3(), b = new T.Vector3(), sal = [];
      const base = q ? { e: q.e, n: q.n, h: q.h, mira: q.mira } : mundo.CASA(s), m = base.mira * Math.PI / 180, aM = (x, y) => [base.e + x * Math.cos(m) + y * Math.sin(m), -(base.n - x * Math.sin(m) + y * Math.cos(m))];
      for (let x = cx - R; x <= cx + R; x += 0.5) for (let y = cy - R; y <= cy + R; y += 0.5) {
        const [X, Z] = aM(x, y), h = C.piso(X, base.h + (base.alto || 2) + 1.2, Z); if (h === null || Math.abs(h - base.h - (base.alto || 0)) > 2.5) continue;
        for (let g = 0; g < 360; g += 45) { const r = m - g * Math.PI / 180, fx = Math.sin(r), fz = -Math.cos(r); let bien = true, libre = 9;
          for (const u of [-0.5, 0, 0.5]) { const ux = X + fz * u, uz = Z - fx * u; for (const k of [0.15, 0.9, 1.9]) { a.set(ux, h + k, uz); b.set(ux + fx * 3, h + k, uz + fz * 3); if (C.tapado(a, b, 0.01)) { b.set(ux + fx * 1.7, h + k, uz + fz * 1.7); if (C.tapado(a, b, 0.01)) { bien = false; break; } libre = 2; } } const p0 = C.piso(ux, h + 0.5, uz), p1 = C.piso(ux + fx * 1.4, h + 0.5, uz + fz * 1.4); if (p0 === null || p1 === null || Math.abs(p0 - h) > 0.03 || Math.abs(p1 - h) > 0.05) bien = false; if (!bien) break; }
          if (!bien) continue; a.set(X, h + 0.9, Z); b.set(X - fx * 0.75, h + 0.9, Z - fz * 0.75); const a2 = a.clone().setY(h + 0.35), b2 = b.clone().setY(h + 0.35), atras = C.tapado(a, b, 0.01) || C.tapado(a2, b2, 0.01); a.y = h + 1.6; b.set(X, h + 2.6, Z); if (C.tapado(a, b, 0.01)) continue; const e1 = C.empuja(X, h, Z, 0.3, 1.9), pega = Math.hypot(e1.x - X, e1.z - Z); if (pega > 0.05) continue;
          if (atras) sal.push([+x.toFixed(1), +y.toFixed(1), +(h - base.h).toFixed(2), g, libre]); }
      } return sal;
    }, [s, cx, cy]); console.log(sitio1, r.length, JSON.stringify(r.sort((a, b) => Math.hypot(a[0] - cx, a[1] - cy) - Math.hypot(b[0] - cx, b[1] - cy)).slice(0, 24)));
  }
  dice(!errores.length, errores.length ? 'errores: ' + errores.slice(0, 4).join(' | ') : 'sin errores'); await cierra(); process.exit(mal ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
