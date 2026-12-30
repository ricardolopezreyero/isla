// RLR · Isla La Encantada — Ricardo López Reyero
// Mide el mundo de verdad (no estima): cuadros por segundo, cuántas veces dibuja y quién, MB para entrar y tirones al llegar.
//   ISLA_GPU=1 node herramientas/pruebas/mide.cjs alta            computadora 1440×900 @2x
//   ISLA_GPU=1 node herramientas/pruebas/mide.cjs baja movil      pantalla de celular 390×844 @3x (emulada: NO sustituye a un teléfono real)
//   MAS="nubes=0" agrega algo a la dirección, para comparar cuánto cuesta una cosa con y sin ella.
//   MB y tirones se miden contra lo que sirve el equipo; ISLA_URL=https://… mide el sitio publicado.
const fs = require('fs'), { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', [, , cal = 'alta', eq = 'pc', sal] = process.argv, movil = eq === 'movil';
const VISTAS = { alberca: null, playa: [60, -1312, 1.7, 250, -8, 62], selva: [1226, -571, 1.7, 20, -3, 62], aerea: [0, -2100, 420, 0, -14, 55], lobby: [0, -1008, 1.7, 180, -3, 62], arrecife: [40, -1452, 1.3, 180, -4, 62] };
(async () => {
  let bytes = 0; const tipo = {}, urls = {};
  const { pagina: p, ctx, cierra, errores, carga } = await abre({ consulta: `calidad=${cal}&gente=7${process.env.MAS ? "&" + process.env.MAS : ""}`, ancho: movil ? 390 : 1440, alto: movil ? 844 : 900, escala: movil ? 3 : 2, movil, pronto: true, antes: async (pg, cx) => {
    const c = await cx.newCDPSession(pg); await c.send('Network.enable');
    c.on('Network.responseReceived', e => { urls[e.requestId] = e.response.url; });
    c.on('Network.loadingFinished', e => { bytes += e.encodedDataLength; const k = (urls[e.requestId] || '').split('?')[0].split('.').pop().slice(0, 5); tipo[k] = (tipo[k] || 0) + e.encodedDataLength; });
    await pg.addInitScript(() => { window.__pausas = []; let a = 0; const f = () => { const t = performance.now(); if (window.__listo) { window.__t0 ??= t; if (a && t - window.__t0 < 12000 && t - a > 50) window.__pausas.push(Math.round(t - a)); } a = t; requestAnimationFrame(f); }; requestAnimationFrame(f); });
  } });
  const R = { calidad: cal, equipo: eq, listo_s: +carga.toFixed(1), MB_al_entrar: +(bytes / 1e6).toFixed(1) };
  await p.waitForTimeout(12500); await p.waitForFunction('window.__completo'); R.MB_a_los_12s = +(bytes / 1e6).toFixed(1); R.MB_por_tipo = Object.fromEntries(Object.entries(tipo).sort((a, b) => b[1] - a[1]).slice(0, 7).map(([k, v]) => [k, +(v / 1e6).toFixed(1)]));
  R.pausas_12s = await p.evaluate(() => ({ mas_50ms: window.__pausas.length, mas_100ms: window.__pausas.filter(x => x > 100).length, peor_ms: Math.max(0, ...window.__pausas) }));
  await p.evaluate(() => {
    const r = mundo.renderer, o0 = r.renderBufferDirect.bind(r); window.__c = null;
    r.renderBufferDirect = (cam, esc, geo, mat, obj, gr) => {
      if (!window.__c) return o0(cam, esc, geo, mat, obj, gr);
      const post = cam === mundo.revelado?.lente; let o = obj; while (o.parent && o.parent !== mundo.raiz) o = o.parent;
      const a = window.__c[post ? 'revelado' : (o.name || o.type).replace('capa:', '')] ||= [0, 0], c0 = r.info.render.calls; o0(cam, esc, geo, mat, obj, gr); a[cam.isOrthographicCamera && !post ? 1 : 0] += r.info.render.calls - c0;
    };
    window.__mide = ms => new Promise(fin => { const T = []; let a = performance.now(); const i0 = a, f = () => { const t = performance.now(); T.push(t - a); a = t; if (t - i0 < ms) return requestAnimationFrame(f); T.shift(); T.sort((x, y) => x - y); fin({ fps: +(1000 * T.length / T.reduce((s, x) => s + x, 0)).toFixed(1), p95: +T[T.length * 0.95 | 0].toFixed(1), peor: +T.at(-1).toFixed(0) }); }; requestAnimationFrame(f); });
  });
  R.vistas = {};
  for (const [k, v] of Object.entries(VISTAS)) {
    if (v) await p.evaluate(([e, n, h, ru, inc, fov]) => { const j = mundo.jugador; j.libre = true; j.pos.set(e, (h > 100 ? 0 : mundo.altura(e, n)) + h, -n); j.rumbo = ru * Math.PI / 180; j.incl = inc * Math.PI / 180; mundo.camara.fov = fov; mundo.camara.updateProjectionMatrix(); }, v);
    await p.waitForTimeout(1800); const m = await p.evaluate(() => window.__mide(2000));
    Object.assign(m, await p.evaluate(() => { mundo.corre(false); window.__c = {}; mundo.paso(1 / 60); const c = window.__c, i = mundo.renderer.info; window.__c = null; mundo.corre(true); return { llamadas: i.render.calls, Mtri: +(i.render.triangles / 1e6).toFixed(2), geometrias: i.memory.geometries, texturas: i.memory.textures, programas: i.programs.length, quien: Object.fromEntries(Object.entries(c).sort((a, b) => b[1][0] + b[1][1] - a[1][0] - a[1][1]).slice(0, 12).map(([k, [a, b]]) => [k, b ? `${a}+${b} sombra` : a])) }; }));
    R.vistas[k] = m;
  }
  await p.evaluate(() => { const j = mundo.jugador; j.libre = false; j.coloca(0, -1130, 180); }); await p.waitForTimeout(1200); await p.keyboard.down('ShiftLeft'); await p.keyboard.down('ArrowUp'); R.corriendo = await p.evaluate(() => window.__mide(5000)); await p.keyboard.up('ArrowUp');
  R.errores = errores; if (sal) fs.writeFileSync(sal, JSON.stringify(R, null, 1)); await cierra();
  console.log(`${cal} ${eq} · lista ${R.listo_s} s · ${R.MB_al_entrar} MB al entrar, ${R.MB_a_los_12s} a los 12 s`, JSON.stringify(R.MB_por_tipo), '· pausas', JSON.stringify(R.pausas_12s));
  for (const [k, v] of Object.entries(R.vistas)) console.log(`  ${k.padEnd(8)} ${String(v.fps).padStart(6)} fps  p95 ${v.p95} ms  ${v.llamadas} llamadas  ${v.Mtri} M tri  geo ${v.geometrias} tex ${v.texturas} prog ${v.programas}  `, JSON.stringify(v.quien));
  console.log('  corriendo', JSON.stringify(R.corriendo), 'errores', JSON.stringify(errores.slice(0, 4)));
  // Topes de la guía (docs/18, sección 5). Los de llamadas son lo que hoy cuesta, con holgura: si suben, algo se dejó de dibujar en lote.
  const T = movil || cal === 'baja' ? { MB: 20, pie: 400, aire: 600 } : { MB: 25, pie: 650, aire: 900 }, pasado = [];
  if (errores.length) pasado.push('hay errores'); if (R.MB_al_entrar > T.MB) pasado.push(`${R.MB_al_entrar} MB para entrar (tope ${T.MB})`);
  if (R.pausas_12s.mas_100ms) pasado.push(`${R.pausas_12s.mas_100ms} congelones de más de 0.1 s`);
  for (const [k, v] of Object.entries(R.vistas)) if (v.llamadas > (k === 'aerea' ? T.aire : T.pie)) pasado.push(`${k}: dibuja ${v.llamadas} veces`);
  if (pasado.length) { console.log('  SE PASÓ:', pasado.join(' · ')); process.exit(1); }
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });
