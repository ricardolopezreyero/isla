// RLR · Isla La Encantada — Ricardo López Reyero
// Lo que comparten las pruebas de los visitantes en vivo (plaza.mjs, visitantes.mjs):
//   firma()          pases de mentiras: una llave nueva cada vez, que sólo vale para el servidor local al que se le pasa como JWKS_PRUEBA
//   servidor(jwks)   el servidor completo de la isla en esta máquina (wrangler dev; WRANGLER=wrangler@4.177.0 si el de aquí es viejo), en un puerto libre: { base, TMP, prende(), apaga(), limpia() }
//   visitantes(base) personas sin navegador, con el mismo cerebro que usa la página: { persona(nombre, x), llavero() }
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import * as K from '../../web/mundo/js/social/cifrado.js';
import { abreLlavero, enMemoria } from '../../web/mundo/js/social/llavero.js';
import { creaPlatica } from '../../web/mundo/js/social/platica.js';
const _RLR = 'Ricardo López Reyero', b = x => Buffer.from(x).toString('base64url');
export async function firma() {
  const k = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify']), pub = { ...(await crypto.subtle.exportKey('jwk', k.publicKey)), kid: 'prueba' };
  const pase = async sub => { const t = b(JSON.stringify({ alg: 'ES256', kid: 'prueba' })) + '.' + b(JSON.stringify({ iss: 'https://login.capitaltorreon.com', aud: 'localhost', sub, exp: Date.now() / 1000 + 3600 })); return t + '.' + b(await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, k.privateKey, Buffer.from(t))); };
  return { jwks: { keys: [pub] }, pase };
}
export async function servidor(jwks) {
  const RAIZ = new URL('../../', import.meta.url).pathname, TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'plaza-')), ya = ms => new Promise(r => setTimeout(r, ms)); let w = null;
  const libre = () => new Promise(r => { const s = net.createServer().listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => r(p)); }); }), puerto = await libre(), inspecciona = await libre(), base = `http://127.0.0.1:${puerto}`;
  return {
    base, TMP, limpia: () => fs.rmSync(TMP, { recursive: true, force: true }),
    async prende() {
      w = spawn('npx', ['--yes', process.env.WRANGLER || 'wrangler', 'dev', '--port', puerto, '--inspector-port', inspecciona, '--ip', '127.0.0.1', '--persist-to', TMP, '--var', 'JWKS_PRUEBA:' + JSON.stringify(jwks), '--show-interactive-dev-session=false'], { cwd: RAIZ, detached: true, env: { ...process.env, NO_PROXY: '127.0.0.1,localhost', CI: '1', WRANGLER_SEND_METRICS: 'false', CLOUDFLARE_CF_FETCH_ENABLED: 'false' } });
      const dicho = []; for (const s of [w.stdout, w.stderr]) s.on('data', d => { dicho.push(String(d)); if (process.env.VERBOSO) process.stdout.write(d); });
      for (let i = 0; i < 240; i++) { try { if ((await fetch(base + '/robots.txt')).ok) return; } catch { /* aún no */ } await ya(250); } console.log(dicho.join('')); throw new Error('no arrancó wrangler');
    },
    apaga: () => new Promise(r => { if (!w) return r(); w.once('exit', r); try { process.kill(-w.pid, 'SIGTERM'); } catch { r(); } setTimeout(r, 4000); }),
  };
}
export function visitantes(base) {
  /** El mismo llavero de la página, pero en memoria. Con la misma `caja` es como volver a abrir la página en ese aparato. */
  const llavero = async (codigo, caja = enMemoria()) => { const l = await abreLlavero(caja, codigo); return Object.defineProperty(l, 'invitado', { value: l.invitado, writable: true }); };
  let nip = 0;
  const enchufe = (ip = `10.1.${nip >> 8}.${nip++ & 255}`, origen = base.replace('127.0.0.1', 'localhost')) => new WebSocket(base.replace('http', 'ws') + '/api/plaza', { headers: { origin: origen, 'cf-connecting-ip': ip } });
  async function persona(nombre, x, { l, conPase, origen = base.replace('127.0.0.1', 'localhost'), espera = true, avatar = 'v60', de, habitante, acepto } = {}) {
    l ||= await llavero(); const oidos = [], ip = `10.0.${nip >> 8}.${nip++ & 255}`, donde = Array.isArray(x) ? x : [x, 2, 0, 0, 0, 0];
    const p = creaPlatica({ enchufa: () => enchufe(ip, origen), api: (r, o = {}) => fetch(base + r, { ...o, ...(o.body instanceof ReadableStream ? { duplex: 'half' } : {}), headers: { ...o.headers, origin: origen } }), llavero: l, nombre: () => nombre, de: () => de, acepto: () => acepto, habitante, avatar: () => avatar, pase: () => (typeof conPase === 'function' ? conPase() : conPase) || '', pos: () => donde, alOir: (m, g) => oidos.push([m.texto, g]) });
    if (process.env.VERBOSO) { const d = p.linea.pide; p.linea.pide = (t, m) => d(t, m).catch(e => { console.log('  ·', nombre, t, e.motivo); throw e; }); }
    p.l = l; p.donde = donde; p.oidos = oidos; p.va = nx => { donde[0] = nx; p.mueve(donde); }; p.entra(); if (espera) { await Promise.race([p.ya, new Promise(r => setTimeout(r, 8000))]); await p.respalda(); } return p;
  }
  return { llavero, persona, enchufe, enMemoria };
}
