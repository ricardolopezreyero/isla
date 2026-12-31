// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Cuánta gente junta aguanta la plaza (src/plaza.js)? Levanta el servidor completo en esta máquina, mete a los que se pidan a menos de 100 m unos de otros, todos
// caminando, y mide cuánto tarda cada paso en verse en los demás. La gente va repartida en tres procesos para que el que se canse sea el servidor y no el medidor
// (si «medidor» pasa de 90 %, ese renglón no vale). No es la nube: dice a partir de cuántos se atora aquí; el número en vivo hay que ensayarlo.
//   node herramientas/pruebas/multitud.mjs [100,150,200,300] [avisos por segundo de cada quien, 1]      (≈ 1 min; necesita npx wrangler)
import { fork } from 'node:child_process';
import * as K from '../../web/mundo/js/social/cifrado.js';
import { firma, servidor } from './_pase.mjs';
const _RLR = 'Ricardo López Reyero', PROCESOS = 3, DURA = 6000, ya = ms => new Promise(r => setTimeout(r, ms));
const reloj = () => performance.timeOrigin + performance.now(), VUELTA = 190000;      // la hora viaja en la altura (y), que no cuenta para saber quién está cerca

if (process.argv[2] === 'gente') {
  const [, , , base, cual, publica] = process.argv, gente = []; let oyo = 0, tardo = [], mide = false;
  const entra = i => new Promise((si, no) => {
    const w = new WebSocket(base.replace('http', 'ws') + '/api/plaza', { headers: { origin: base.replace('127.0.0.1', 'localhost'), 'cf-connecting-ip': `10.${7 + Number(cual)}.${i >> 6}.${(i & 63) + 1}` } }), p = { w, x: (i % 20) * 2, z: Math.floor(i / 20) * 2 + cual * 20 };
    w.onopen = () => w.send(JSON.stringify({ t: 'hola', n: 1, publica, invitado: K.azar(32), nombre: 'Multitud', avatar: 'v60', pos: [p.x, 2, p.z, 0, 0, 0] })); w.onclose = e => no(new Error('cerró ' + e.code)); w.onerror = () => {};
    w.onmessage = e => { if (e.data[0] === '[') { if (mide) { oyo++; if (oyo % 7 === 0) { const a = reloj() % VUELTA - JSON.parse(e.data)[3] * 100; tardo.push(a < -1000 ? a + VUELTA : a); } } return; } if (p.dentro) return; const m = JSON.parse(e.data); if (m.t !== 'r') return; if (m.mal) return no(new Error(m.mal)); p.dentro = true; si(p); };
  });
  process.on('message', async ([que, n]) => {
    if (que === 'entren') { let motivo = ''; while (gente.length < n) { const l = await Promise.allSettled(Array.from({ length: Math.min(5, n - gente.length) }, (_, j) => entra(gente.length + j))), si = l.filter(x => x.status === 'fulfilled').map(x => x.value); gente.push(...si); if (!si.length) { motivo = l[0].reason.message; break; } } return process.send({ n: gente.length, motivo }); }
    if (que === 'caminen') {
      oyo = 0; tardo = []; mide = true; const cpu = process.cpuUsage(), t0 = reloj(), relojes = [];
      gente.forEach((p, i) => relojes.push(setTimeout(() => { const da = () => { if (p.w.readyState === 1) p.w.send(JSON.stringify(['p', p.x, Math.round(reloj() % VUELTA) / 100, p.z, 0, 0, 0])); }; da(); relojes.push(setInterval(da, 1000 / n)); }, i / gente.length * 1000 / n)));
      await ya(DURA); mide = false; relojes.forEach(clearInterval); const s = (reloj() - t0) / 1000, c = process.cpuUsage(cpu); process.send({ oyo: oyo / s, cpu: (c.user + c.system) / 1e4 / s, vivos: gente.filter(p => p.w.readyState === 1).length, tardo });
    }
  });
} else {
  const niveles = (process.argv[2] || '100,150,200,300').split(',').map(Number), ritmo = Number(process.argv[3] || 1), { jwks } = await firma(), S = await servidor(jwks); let hijos = [];
  const k = await crypto.subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, true, ['deriveBits']), publica = Buffer.from(await crypto.subtle.exportKey('raw', k.publicKey)).toString('base64');
  const todos = f => Promise.all(hijos.map((h, i) => new Promise(r => { h.once('message', r); h.send(f(i)); })));
  try {
    await S.prende(); hijos = Array.from({ length: PROCESOS }, (_, i) => fork(new URL(import.meta.url).pathname, ['gente', S.base, i, publica]));
    for (const n of niveles) {
      const t = performance.now(), e = await todos(i => ['entren', Math.floor((n + i) / PROCESOS)]), hay = e.reduce((a, x) => a + x.n, 0), seg = (performance.now() - t) / 1000; await ya(1200);
      const r = await todos(() => ['caminen', ritmo]), l = r.flatMap(x => x.tardo).sort((a, b) => a - b), q = v => Math.round(l[Math.floor(v * (l.length - 1))]), suma = c => r.reduce((a, x) => a + x[c], 0);
      console.log(`${String(hay).padStart(4)} juntos · reparte ${Math.round(suma('oyo')).toLocaleString('es-MX')} avisos por segundo de ${(hay * (hay - 1) * ritmo).toLocaleString('es-MX')} · un paso tarda ${q(0.5)} ms en verse; el peor 5 %, ${q(0.95)} ms · siguen ${suma('vivos')} · entrar tomó ${seg.toFixed(1)} s · medidor ${Math.round(Math.max(...r.map(x => x.cpu)))} %${e[0].motivo ? ' · ' + e[0].motivo : ''}`); await ya(1500);
    }
  } finally { hijos.forEach(h => h.kill()); await S.apaga(); S.limpia(); } process.exit(0);
}
// RLR · fin
