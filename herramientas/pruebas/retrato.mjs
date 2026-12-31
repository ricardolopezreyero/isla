// RLR · Isla La Encantada — Ricardo López Reyero
// La foto de la pantalla en la isla de verdad, una sola persona: cuánto se detiene el mundo, por qué, y si vuelve a quedar fluido.
//   ISLA_GPU=1 node herramientas/pruebas/retrato.mjs [calidad = media] [ancho = 1280] [alto = 800] [lugar = playa]        (≈ 40 s en la Mac)
import { createRequire } from 'node:module';
import { firma, servidor } from './_pase.mjs';
const _RLR = 'Ricardo López Reyero', [, , calidad = 'media', ancho = '1280', alto = '800', lugar = 'playa'] = process.argv, { lanza, delAvatar } = createRequire(import.meta.url)('./navegador.cjs');
setTimeout(() => { console.error('se pasó del tiempo'); process.exit(3); }, 170000).unref();
const { jwks } = await firma(), S = await servidor(jwks); let nav, mal = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); };
try {
  await S.prende(); nav = await lanza(); const ctx = await nav.newContext({ viewport: { width: +ancho, height: +alto }, locale: 'es-MX' }); await delAvatar(ctx); const p = await ctx.newPage(), malos = []; p.on('pageerror', e => malos.push(String(e)));
  await p.goto(`${S.base.replace('127.0.0.1', 'localhost')}/mundo/?calidad=${calidad}&hora=17&lugar=${lugar}`); await p.waitForFunction('window.__completo || window.__error', null, { timeout: 120000 }); await new Promise(r => setTimeout(r, 6000));
  const r = await p.evaluate(async () => {
    const gl = mundo.renderer.getContext(), px = new Uint8Array(4), acaba = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px), mide = f => { const a = performance.now(); f(); acaba(); return Math.round(performance.now() - a); };
    const pr = mundo.renderer.getPixelRatio(), espera = ms => new Promise(s => setTimeout(s, ms)), antes = mundo.renderer.info.programs.length;
    const normal = mide(() => mundo.paso(0)), nitido = [2, 2.5, 3].map(k => { mundo.renderer.setPixelRatio(k); return [k, mide(() => mundo.paso(0)), mide(() => mundo.paso(0))]; }); mundo.renderer.setPixelRatio(pr); const regresa = mide(() => mundo.paso(0)); await espera(1500);
    const fotos = []; for (let i = 0; i < 3; i++) { const a = performance.now(), c = mundo.retrato(3200); const t = Math.round(performance.now() - a); fotos.push([t, c.width]); await espera(800); }
    let ms = 0; const o = mundo.retrato; mundo.retrato = l => { const a = performance.now(), c = o(l); ms = Math.round(performance.now() - a); return c; }; const cuadros = []; let u = performance.now(), sigue = true; const f = () => { const n = performance.now(); cuadros.push(n - u); u = n; if (sigue) requestAnimationFrame(f); }; requestAnimationFrame(f); const a = performance.now(); await mundo.compartir.foto(); const total = Math.round(performance.now() - a); await espera(500); sigue = false; const { archivo, w, h } = mundo.compartir.ultima;
    return { pr, normal, nitido, regresa, fotos, programas: [antes, mundo.renderer.info.programs.length], entera: { ms, total, w, h, mb: +(archivo.size / 1048576).toFixed(1), peores: cuadros.sort((x, y) => y - x).slice(0, 5).map(Math.round) } };
  });
  console.log(JSON.stringify(r)); dice(r.entera.ms < 900, `el mundo se detiene ${r.entera.ms} ms; la foto queda lista en ${r.entera.total} ms (${r.entera.w} × ${r.entera.h}, ${r.entera.mb} MB)`); dice(r.programas[0] === r.programas[1], 'no arma sombreadores nuevos'); dice(!malos.length, 'sin errores en la página ' + malos.join(' | ').slice(0, 300));
} catch (e) { mal++; console.error('✗', String(e.stack).slice(0, 500)); } finally { await nav?.close(); await S.apaga(); S.limpia(); }
process.exit(mal ? 1 : 0);
