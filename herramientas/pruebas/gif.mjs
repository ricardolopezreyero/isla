// RLR · Isla La Encantada — Ricardo López Reyero
// Los GIF propios: arma uno, lo abre de vuelta, lo compara con ffmpeg (que lo lee cualquiera), lo limpia y achica uno pesado.
//   node herramientas/pruebas/gif.mjs            (segundos; necesita ffmpeg)
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { achica, arma, cuadros, limpia, queEs } from '../../web/mundo/js/social/gif.js';
const _RLR = 'Ricardo López Reyero', D = fs.mkdtempSync(path.join(os.tmpdir(), 'gif-')), ff = (...a) => execFileSync('ffmpeg', ['-v', 'error', '-y', ...a], { maxBuffer: 1e9 });
let mal = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); };
const lejos = (a, b) => { let s = 0, n = 0; for (let i = 0; i < a.length; i += 4) for (let k = 0; k < 3; k++) { s += (a[i + k] - b[i + k]) ** 2; n++; } return Math.sqrt(s / n); };
try {
  // Una puesta de sol con algo que se mueve
  const W = 200, H = 130, L = Array.from({ length: 14 }, (_, k) => { const q = new Uint8ClampedArray(W * H * 4); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4, s = Math.hypot(x - 30 - k * 10, y - 60) < 14; q[i] = s ? 255 : 240 - y; q[i + 1] = s ? 240 : 150 - y * 0.6; q[i + 2] = s ? 190 : 90 + y; q[i + 3] = 255; } return { rgba: q, ms: 80 }; });
  const g = arma(W, H, () => L), f = path.join(D, 'a.gif'); fs.writeFileSync(f, g); dice(queEs(g) === 'image/gif', `arma un GIF de ${L.length} cuadros (${Math.round(g.length / 1024)} KB)`);
  const crudo = ff('-i', f, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-fps_mode', 'passthrough', '-'); dice(crudo.length === W * H * 4 * 14, 'otro programa lo abre y cuenta los mismos cuadros'); const e = L.map((c, k) => lejos(c.rgba, crudo.subarray(k * W * H * 4))); dice(Math.max(...e) < 8, `y se ve igual (diferencia ${Math.max(...e).toFixed(1)} de 255)`);
  let k = 0, m = 0; for (const c of cuadros(g)) m = Math.max(m, lejos(crudo.subarray(k * W * H * 4, ++k * W * H * 4), c.rgba)); dice(k === 14 && m === 0, 'abierto aquí sale idéntico');
  // Uno hecho por otro programa, con transparencias y pedazos
  ff('-f', 'lavfi', '-i', 'testsrc=s=320x240:r=12:d=3', '-filter_complex', 'split[a][b];[a]palettegen=reserve_transparent=1[p];[b][p]paletteuse', '-metadata', 'comment=casa de Ana', path.join(D, 'b.gif')); let b = fs.readFileSync(path.join(D, 'b.gif')); const real = ff('-i', path.join(D, 'b.gif'), '-f', 'rawvideo', '-pix_fmt', 'rgba', '-fps_mode', 'passthrough', '-'); k = m = 0; for (const c of cuadros(b)) m = Math.max(m, lejos(real.subarray(k * 307200, ++k * 307200), c.rgba)); dice(k === 36 && m < 0.01, `abre uno ajeno de ${k} cuadros, igual que el original`);
  const con = Buffer.concat([b.subarray(0, -1), Buffer.from([0x21, 0xFE, 11]), Buffer.from('casa de Ana'), Buffer.from([0, 0x3B])]), sin = Buffer.from(limpia(con)); dice(con.includes('casa de Ana') && !sin.includes('casa de Ana') && queEs(sin) === 'image/gif' && [...cuadros(sin)].length === 36, 'le quita los comentarios escondidos y se sigue moviendo');
  // Uno pesado
  ff('-f', 'lavfi', '-i', 'mandelbrot=s=640x480:r=15', '-t', '5', path.join(D, 'c.gif')); const c = fs.readFileSync(path.join(D, 'c.gif')), t = Date.now(), r = await achica(c, 1.8 * 1048576); fs.writeFileSync(path.join(D, 'd.gif'), r.bytes); const dura = x => +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', x]); dice(r.bytes.length <= 1.8 * 1048576 && Math.abs(dura(path.join(D, 'd.gif')) - 5) < 0.3, `uno de ${(c.length / 1048576).toFixed(1)} MB queda en ${(r.bytes.length / 1048576).toFixed(2)} MB (${r.w} × ${r.h}), igual de largo, en ${((Date.now() - t) / 1000).toFixed(1)} s`);
  // Basura
  let aguanta = 0; for (let i = 0; i < 300; i++) { const x = Buffer.from(g); for (let j = 0; j < 12; j++) x[13 + Math.floor(Math.random() * (x.length - 13))] = Math.random() * 256; try { for (const _ of cuadros(x)); aguanta++; } catch (err) { if (err.motivo || err instanceof RangeError) aguanta++; else console.log(err); } } dice(aguanta === 300, 'con 300 archivos echados a perder no se traba ni truena feo');
  ff('-f', 'lavfi', '-i', 'testsrc=s=160x120:r=10:d=2', '-c:v', 'libwebp_anim', path.join(D, 'e.webp')); const w = fs.readFileSync(path.join(D, 'e.webp')), w2 = limpia(w); fs.writeFileSync(path.join(D, 'f.webp'), w2); dice(queEs(w) === 'image/webp' && queEs(w2) === 'image/webp' && queEs(fs.readFileSync(new URL('../../web/img/mundo-isla.jpg', import.meta.url))) === null, 'reconoce los WebP que se mueven y no confunde una foto');
} catch (err) { mal++; console.error('✗', err); } finally { fs.rmSync(D, { recursive: true, force: true }); }
process.exit(mal ? 1 : 0);
