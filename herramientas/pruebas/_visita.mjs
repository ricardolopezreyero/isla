// RLR · Isla La Encantada — Ricardo López Reyero
// Lo que comparten las pruebas del chat con navegadores de verdad: prender el servidor local, abrir a varias personas (cada una en su navegador, en computadora o celular) y ayudas para escribir y tomar fotos.
//   ISLA_NAVEGADOR=webkit (el motor de Safari) o firefox corre la misma prueba en ése; sin decir nada, Chrome
//   const E = await escena(carpetaDeFotos); const ana = await E.persona('Ana', 'v56', 'z=0'); … ; await E.acaba();       (el mundo es de mentiras: visitantes.html)
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { firma, servidor } from './_pase.mjs';

export async function escena(dir = '') {
const _RLR = 'Ricardo López Reyero', { jwks } = await firma(), S = await servidor(jwks), base = S.base.replace('127.0.0.1', 'localhost'), AQUI = new URL('.', import.meta.url).pathname;
let pw; const pide = createRequire(import.meta.url); try { pw = pide('playwright'); } catch { pw = pide('playwright-core'); } if (dir) fs.mkdirSync(dir, { recursive: true });
let mal = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); }, errores = [];
const cual = process.env.ISLA_NAVEGADOR || 'chromium', cr = cual === 'chromium'; const nav = await pw[cual].launch(!cr ? (cual === 'firefox' ? { firefoxUserPrefs: { 'media.navigator.streams.fake': true, 'media.navigator.permission.disabled': true, 'dom.events.asyncClipboard.readText': true } } : {}) : { ...(process.env.ISLA_GPU ? { channel: 'chrome' } : {}), args: ['--disable-features=LocalNetworkAccessChecks,LocalNetworkAccessChecksWebSockets', '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--autoplay-policy=no-user-gesture-required'] });
async function persona(nombre, avatar, consulta, movil = false) {
  const ctx = await nav.newContext({ viewport: movil ? { width: 390, height: 780 } : { width: 1200, height: 760 }, ...(cual === 'firefox' ? {} : { isMobile: movil }), hasTouch: movil, ...(cr ? { permissions: ['microphone'] } : {}), locale: 'es-MX' });
  await ctx.route('**/prueba-visitantes.html*', r => r.fulfill({ contentType: 'text/html', body: fs.readFileSync(AQUI + 'visitantes.html') }));
  await ctx.route(/isla\/2\/(gente\.json|mini\/)/, async r => { const x = await r.fetch().catch(() => null); if (!x) return r.abort(); r.fulfill({ response: x, headers: { ...x.headers(), 'access-control-allow-origin': '*' } }); });      // el Avatar sólo le contesta a la isla de verdad, no a localhost
  await ctx.addInitScript(([n, a]) => { localStorage.setItem('isla-charla', JSON.stringify({ v: n })); localStorage.setItem('isla-yo', a); delete window.SpeechRecognition; class D { start() { this.t = setTimeout(() => this.onresult?.({ results: [Object.assign([{ transcript: 'nos vemos en el muelle' }], { isFinal: true })] }), 500); } stop() { clearTimeout(this.t); setTimeout(() => this.onend?.(), 30); } abort() { clearTimeout(this.t); } } window.webkitSpeechRecognition = D; }, [nombre, avatar]);
  const p = await ctx.newPage(); p.setDefaultTimeout(9000); p.nombre = nombre; p.on('pageerror', e => errores.push(nombre + ': ' + e)); p.on('console', m => { if (process.env.VERBOSO) console.log('  ·', nombre, m.type(), m.text().slice(0, 300)); if (m.type() === 'error' && !/avatar\.capital|ERR_|favicon|WebSocket/.test(m.text())) errores.push(nombre + ': ' + m.text()); });
  p.entra = async () => { await p.goto(`${base}/mundo/prueba-visitantes.html?plaza=1&${consulta}`); await p.addStyleTag({ content: '.ayuda { display: none !important; }' }); await p.waitForFunction('window.__listo && mundo.capas.visitantes.p.viva', null, { timeout: 20000 }); }; await p.entra(); p.ctx = ctx; return p;
}
const foto = async (p, n) => { if (dir) { await p.waitForTimeout(250); await p.screenshot({ path: path.join(dir, n + '.png') }); } }, globos = p => p.locator('.pl-globo > p').allTextContents(), escribe = async (p, t) => { await p.locator('.pl-barra .pl-caja').fill(t); await p.keyboard.press('Enter'); };
const llega = (p, t) => p.locator('.pl-globo > p', { hasText: t }).first().waitFor({ timeout: 6000 }).then(() => true, () => false), cabe = p => p.evaluate(() => { const m = []; for (const e of document.querySelectorAll('.platica button, .platica .pl-caja, .pl-globo, .pl-aviso')) { const r = e.getBoundingClientRect(); if (r.width && !e.closest('.pl-cuerpo, .pl-letreros, .pl-paleta') && (r.left < -1 || r.right > innerWidth + 1 || r.top < -1 || r.bottom > innerHeight + 1)) m.push(e.className || e.title); } return m; });
/** Una foto de verdad, grande y con mucho detalle. */
const imagen = p => p.evaluate(async () => { const c = document.createElement('canvas'); c.width = 3000; c.height = 2000; const g = c.getContext('2d'), d = g.createLinearGradient(0, 0, 0, 2000); d.addColorStop(0, '#ff9e5e'); d.addColorStop(0.5, '#ffd9a0'); d.addColorStop(0.52, '#1c6f86'); d.addColorStop(1, '#0b3a4a'); g.fillStyle = d; g.fillRect(0, 0, 3000, 2000); g.fillStyle = '#fff3c9'; g.beginPath(); g.arc(1500, 880, 190, 0, 7); g.fill(); for (let i = 0; i < 20000; i++) { g.fillStyle = `hsla(${190 + Math.random() * 30},60%,${30 + Math.random() * 50}%,.35)`; g.fillRect(Math.random() * 3000, 1040 + Math.random() * 960, 30, 3); } const b = await new Promise(r => c.toBlob(r, 'image/jpeg', 0.95)), u = new Uint8Array(await b.arrayBuffer()); let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode(...u.subarray(i, i + 8192)); return btoa(s); });
  const acaba = async err => {
    if (err) { mal++; console.error('✗', String(err.stack).slice(0, 900)); if (dir) for (const c of nav.contexts()) for (const p of c.pages()) await p.screenshot({ path: path.join(dir, 'fallo_' + p.nombre + '.png') }).catch(() => {}); }
    await nav.close(); await S.apaga(); S.limpia(); dice(!errores.length, 'sin errores en la página' + (errores.length ? ': ' + [...new Set(errores)].slice(0, 6).join(' | ') : '')); process.exit(mal ? 1 : 0);
  };
  await S.prende(); return { cual, S, nav, dice, persona, foto, globos, escribe, llega, cabe, imagen, errores, acaba };
}
