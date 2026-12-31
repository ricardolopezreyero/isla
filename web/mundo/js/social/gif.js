// RLR · Isla La Encantada — Ricardo López Reyero
// Los GIF, hechos aquí mismo: los abre, les quita lo que delata (comentarios, programa, lugar), los achica si pesan de más y arma uno nuevo con lo que se ve en la isla.
// Todo pasa en el aparato de quien lo manda; nada se sube a ningún servicio. Corre aparte (en un Worker) para no congelar el mundo.
//   queEs(bytes) → 'image/gif' | 'image/webp' si se mueve, o null · limpia(bytes) → los mismos sin datos de más
//   cuadros(bytes) va dando { rgba, w, h, ms } · arma(w, h, () => cuadros) → GIF · achica(bytes, tope) → { bytes, w, h }
//   enWorker.achica(bytes, tope) · enWorker.arma(w, h, lista, ms)        desde la página
// Se prueba con Node: herramientas/pruebas/gif.mjs
const _RLR = 'Ricardo López Reyero', MAX = 4096 * 4096;
const mal = m => Object.assign(new Error(m), { motivo: 'formato' });
const letras = (b, i, n) => String.fromCharCode(...b.subarray(i, i + n));

export function queEs(b) {
  if (letras(b, 0, 4) === 'GIF8') { let n = 0; try { recorre(b, { imagen() { return ++n < 2; } }); } catch { return null; } return n > 1 ? 'image/gif' : null; }
  if (letras(b, 0, 4) === 'RIFF' && letras(b, 8, 4) === 'WEBP' && letras(b, 12, 4) === 'VP8X' && b[20] & 2) return 'image/webp'; return null;
}

// ── GIF: leer ──
/** Va por las partes del archivo. `imagen(x)` por cada cuadro (false = ya no sigas); `parte(desde, hasta, deMas)` por cada pedazo. */
function recorre(b, { imagen = () => {}, parte = () => {} }) {
  const u16 = i => b[i] | b[i + 1] << 8, w = u16(6), h = u16(8), f = b[10]; if (!w || !h || w * h > MAX) throw mal('medida'); let i = 13, global = null; if (f & 128) { const n = 3 * (2 << (f & 7)); global = b.subarray(i, i + n); i += n; } parte(0, i, false);
  let ctl = { ms: 100, dispone: 0, clara: -1 }; const salta = j => { while (b[j]) { j += b[j] + 1; if (j >= b.length) throw mal('corto'); } return j + 1; };
  while (i < b.length) {
    const de = i, t = b[i++]; if (t === 0x3B) break;
    if (t === 0x21) { const q = b[i++]; if (q === 0xF9) { const x = b[i + 1]; ctl = { ms: (u16(i + 2) || 10) * 10, dispone: x >> 2 & 7, clara: x & 1 ? b[i + 4] : -1 }; if (ctl.ms < 20) ctl.ms = 100; } const app = q === 0xFF ? letras(b, i + 1, 11) : ''; i = salta(i); parte(de, i, q !== 0xF9 && !/^(NETSCAPE2\.0|ANIMEXTS1\.0)$/.test(app)); }
    else if (t === 0x2C) {
      const x = u16(i), y = u16(i + 2), iw = u16(i + 4), ih = u16(i + 6), k = b[i + 8]; i += 9; let tabla = global; if (k & 128) { const n = 3 * (2 << (k & 7)); tabla = b.subarray(i, i + n); i += n; } const dato = i; i = salta(i + 1); parte(de, i, false);
      if (imagen({ x, y, w: iw, h: ih, cruzado: !!(k & 64), tabla, dato, ...ctl, W: w, H: h }) === false) return { w, h }; ctl = { ms: 100, dispone: 0, clara: -1 };
    } else throw mal('parte');
  }
  return { w, h };
}
const PRE = new Int32Array(4096), SUF = new Uint8Array(4096), PILA = new Uint8Array(4097);
function desLZW(b, i, n) {
  const sale = new Uint8Array(n), min = b[i++], limpiar = 1 << min, fin = limpiar + 1; if (min < 2 || min > 11) throw mal('lzw'); let ancho = min + 1, sigue = fin + 1, bits = 0, tiene = 0, queda = b[i++], antes = -1, primero = 0, k = 0; for (let c = 0; c < limpiar; c++) { PRE[c] = -1; SUF[c] = c; }
  for (;;) {
    while (tiene < ancho) { if (!queda) { queda = b[i++]; if (!queda) return sale; } bits |= b[i++] << tiene; tiene += 8; queda--; }
    let c = bits & (1 << ancho) - 1; bits >>>= ancho; tiene -= ancho; if (c === limpiar) { ancho = min + 1; sigue = fin + 1; antes = -1; continue; } if (c === fin) return sale;
    let p = 0; const este = c; if (antes < 0) { primero = SUF[c]; sale[k++] = primero; antes = c; if (k >= n) return sale; continue; }
    if (c >= sigue) { PILA[p++] = primero; c = antes; } while (c >= limpiar) { PILA[p++] = SUF[c]; c = PRE[c]; if (p > 4096) throw mal('lzw'); } primero = SUF[c]; PILA[p++] = primero;
    while (p && k < n) sale[k++] = PILA[--p]; if (k >= n) return sale; if (sigue < 4096) { PRE[sigue] = antes; SUF[sigue++] = primero; if (sigue === 1 << ancho && ancho < 12) ancho++; } antes = este;
  }
}
/** Cada cuadro ya compuesto. El arreglo `rgba` se vuelve a usar en el siguiente: quien lo quiera guardar, que lo copie. */
export function* cuadros(b) {
  const l = []; let W = 0, H = 0; recorre(b, { imagen(x) { W = x.W; H = x.H; l.push(x); } }); const rgba = new Uint8ClampedArray(W * H * 4); let guardado = null;
  for (const x of l) {
    if (x.dispone === 3) guardado = rgba.slice(); const d = desLZW(b, x.dato, x.w * x.h), pasos = x.cruzado ? [[0, 8], [4, 8], [2, 4], [1, 2]] : [[0, 1]]; let k = 0;
    for (const [de, cada] of pasos) for (let y = de; y < x.h; y += cada) { let j = ((y + x.y) * W + x.x) * 4; for (let q = 0; q < x.w; q++, k++, j += 4) { const c = d[k]; if (c === x.clara || q + x.x >= W || y + x.y >= H || !x.tabla) continue; rgba[j] = x.tabla[c * 3]; rgba[j + 1] = x.tabla[c * 3 + 1]; rgba[j + 2] = x.tabla[c * 3 + 2]; rgba[j + 3] = 255; } }
    yield { rgba, w: W, h: H, ms: x.ms };
    if (x.dispone === 2) for (let y = x.y; y < Math.min(H, x.y + x.h); y++) rgba.fill(0, (y * W + x.x) * 4, (y * W + Math.min(W, x.x + x.w)) * 4); else if (x.dispone === 3) rgba.set(guardado);
  }
}
const junta = l => { const r = new Uint8Array(l.reduce((n, x) => n + x.length, 0)); let i = 0; for (const x of l) { r.set(x, i); i += x.length; } return r; };
export function limpia(b) {
  if (letras(b, 0, 4) === 'GIF8') { const l = []; recorre(b, { parte(a, z, deMas) { if (!deMas) l.push(b.subarray(a, z)); } }); l.push(Uint8Array.of(0x3B)); return junta(l); }
  const v = new DataView(b.buffer, b.byteOffset, b.length), l = [b.slice(0, 12)]; for (let i = 12; i + 8 <= b.length;) { const n = v.getUint32(i + 4, true), z = Math.min(b.length, i + 8 + n + (n & 1)), que = letras(b, i, 4); if (que !== 'EXIF' && que !== 'XMP ') { const c = b.slice(i, z); if (que === 'VP8X') c[8] &= ~12; l.push(c); } i = z; }
  const r = junta(l); new DataView(r.buffer).setUint32(4, r.length - 8, true); return r;
}

// ── GIF: hacer ──
/** 255 colores (el 0 es «transparente») que mejor cuentan todos los cuadros: se parte en dos, una y otra vez, la caja de colores más grande. */
function paleta(cuenta) {
  const usados = []; for (let i = 0; i < 32768; i++) if (cuenta[i]) usados.push(i); const canal = (c, k) => c >> (10 - k * 5) & 31, mide = l => { let n = 0, eje = 0, ancho = -1; for (let k = 0; k < 3; k++) { let a = 31, z = 0; for (const c of l) { const v = canal(c, k); if (v < a) a = v; if (v > z) z = v; } const w = (z - a) * [1, 1.2, 0.8][k]; if (w > ancho) { ancho = w; eje = k; } } for (const c of l) n += cuenta[c]; return { l, eje, n, nota: ancho * Math.cbrt(n) }; };
  const cajas = [mide(usados)]; while (cajas.length < 255) { let m = -1; for (let i = 0; i < cajas.length; i++) if (cajas[i].l.length > 1 && (m < 0 || cajas[i].nota > cajas[m].nota)) m = i; if (m < 0) break; const c = cajas[m], l = c.l.sort((a, b) => canal(a, c.eje) - canal(b, c.eje)); let va = 0, k = 0; while (k < l.length - 1 && (va += cuenta[l[k]]) < c.n / 2) k++; k = Math.max(1, Math.min(l.length - 1, k)); cajas.splice(m, 1, mide(l.slice(0, k)), mide(l.slice(k))); }
  const p = new Uint8Array(768); cajas.forEach((c, i) => { const s = [0, 0, 0]; for (const x of c.l) for (let k = 0; k < 3; k++) s[k] += canal(x, k) * cuenta[x]; for (let k = 0; k < 3; k++) p[i * 3 + 3 + k] = Math.round(s[k] / Math.max(1, c.n) * 255 / 31); });
  const cual = new Uint8Array(32768); for (let i = 0; i < 32768; i++) { const r = canal(i, 0) * 255 / 31, g = canal(i, 1) * 255 / 31, a = canal(i, 2) * 255 / 31; if (!cuenta[i]) continue; let m = 1, d = 1e9; for (let k = 1; k <= cajas.length; k++) { const x = p[k * 3] - r, y = p[k * 3 + 1] - g, z = p[k * 3 + 2] - a, e = x * x * 2 + y * y * 4 + z * z; if (e < d) { d = e; m = k; } } cual[i] = m; } return { p, cual };
}
const TABLA = 16384, LLAVES = new Int32Array(TABLA), CODIGOS = new Int16Array(TABLA);
function haceLZW(d, sale) {
  const min = 8, limpiar = 256, fin = 257; let ancho = 9, sigue = 258, bits = 0, tiene = 0, bloque = []; const echa = c => { bits |= c << tiene; tiene += ancho; while (tiene >= 8) { bloque.push(bits & 255); bits >>>= 8; tiene -= 8; if (bloque.length === 255) { sale.push(255, bloque); bloque = []; } } };
  sale.push(min); LLAVES.fill(-1); echa(limpiar); let pre = d[0];
  for (let i = 1; i < d.length; i++) { const c = d[i], k = pre << 8 | c; let h = (Math.imul(k, 0x9E3779B1) >>> 18) & TABLA - 1; while (LLAVES[h] !== -1 && LLAVES[h] !== k) h = h + 1 & TABLA - 1; if (LLAVES[h] === k) { pre = CODIGOS[h]; continue; } echa(pre); if (sigue < 4096) { LLAVES[h] = k; CODIGOS[h] = sigue++; if (sigue > 1 << ancho && ancho < 12) ancho++; } else { echa(limpiar); LLAVES.fill(-1); ancho = 9; sigue = 258; } pre = c; }
  echa(pre); echa(fin); if (tiene > 0) bloque.push(bits & 255); if (bloque.length) sale.push(bloque.length, bloque); sale.push(0);
}
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map(x => (x - 7.5) * 0.55);
const tono = (v, m) => { v += m; return (v < 0 ? 0 : v > 255 ? 255 : v) >> 3; };
/** Arma un GIF. `da` es una función que devuelve los cuadros { rgba, ms } desde el principio (se recorren dos veces: una para escoger los colores). */
export function arma(w, h, da) {
  const cuenta = new Float64Array(32768), n = w * h; let huecos = false, cuantos = 0; const color = (q, j, i) => { const m = BAYER[(Math.floor(i / w) & 3) * 4 + (i % w & 3)]; return tono(q[j], m) << 10 | tono(q[j + 1], m) << 5 | tono(q[j + 2], m); };
  for (const { rgba } of da()) { cuantos++; for (let i = 0, j = 0; i < n; i++, j += 4) if (rgba[j + 3] < 128) huecos = true; else cuenta[color(rgba, j, i)]++; } if (!cuantos) throw mal('vacio');
  const { p, cual } = paleta(cuenta), sale = [[71, 73, 70, 56, 57, 97, w & 255, w >> 8, h & 255, h >> 8, 0xF7, 0, 0], p, [0x21, 0xFF, 11, ...new TextEncoder().encode('NETSCAPE2.0'), 3, 1, 0, 0, 0]]; let antes = null;
  for (const { rgba, ms } of da()) {
    const d = new Uint8Array(n); for (let i = 0, j = 0; i < n; i++, j += 4) d[i] = rgba[j + 3] < 128 ? 0 : cual[color(rgba, j, i)];
    let x0 = 0, y0 = 0, x1 = w - 1, y1 = h - 1, trae = d; if (antes && !huecos) {                 // sólo se guarda el pedazo que cambió, y lo que sigue igual va transparente
      x0 = w; y0 = h; x1 = y1 = -1; for (let i = 0; i < n; i++) if (d[i] !== antes[i]) { const x = i % w, y = (i - x) / w; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } if (x1 < 0) x0 = y0 = x1 = y1 = 0;
      const a = x1 - x0 + 1, l = y1 - y0 + 1; trae = new Uint8Array(a * l); for (let y = 0, k = 0; y < l; y++) for (let x = 0; x < a; x++, k++) { const i = (y + y0) * w + x + x0; trae[k] = d[i] === antes[i] ? 0 : d[i]; } }
    const cs = Math.max(2, Math.round(ms / 10)), a = x1 - x0 + 1, l = y1 - y0 + 1; sale.push([0x21, 0xF9, 4, (huecos ? 2 : 1) << 2 | 1, cs & 255, cs >> 8, 0, 0, 0x2C, x0 & 255, x0 >> 8, y0 & 255, y0 >> 8, a & 255, a >> 8, l & 255, l >> 8, 0]); haceLZW(trae, sale); antes = d;
  }
  sale.push(0x3B); let t = 0; for (const x of sale) t += typeof x === 'number' ? 1 : x.length; const r = new Uint8Array(t); let i = 0; for (const x of sale) if (typeof x === 'number') r[i++] = x; else { r.set(x, i); i += x.length; } return r;
}
/** Promedia: cada punto nuevo es el promedio de los que tapa. */
function encoge(q, w, h, a, l, r) {
  for (let y = 0, j = 0; y < l; y++) { const y0 = Math.floor(y * h / l), y1 = Math.max(y0 + 1, Math.floor((y + 1) * h / l)); for (let x = 0; x < a; x++, j += 4) { const x0 = Math.floor(x * w / a), x1 = Math.max(x0 + 1, Math.floor((x + 1) * w / a)); let R = 0, G = 0, B = 0, A = 0; for (let v = y0; v < y1; v++) for (let u = x0, i = (v * w + x0) * 4; u < x1; u++, i += 4) if (q[i + 3]) { R += q[i]; G += q[i + 1]; B += q[i + 2]; A++; } r[j] = R / (A || 1); r[j + 1] = G / (A || 1); r[j + 2] = B / (A || 1); r[j + 3] = A * 2 >= (y1 - y0) * (x1 - x0) ? 255 : 0; } }
  return r;
}
/** Lo deja en a lo más `tope` bytes: primero más chico y con menos cuadros por segundo, nunca más corto. */
export async function achica(b, tope, lado = 480) {
  const tipo = queEs(b); let da, w, h, total = 0;
  if (tipo === 'image/gif') { ({ w, h } = recorre(b, { imagen() { total++; } })); da = () => cuadros(b); }
  else if (tipo === 'image/webp' && globalThis.ImageDecoder) { const d = new ImageDecoder({ data: b, type: tipo }); await d.tracks.ready; total = d.tracks.selectedTrack.frameCount; const l = [], cada = Math.max(1, Math.ceil(total / 60)); for (let i = 0; i < total; i += cada) { const { image: v } = await d.decode({ frameIndex: i }), e = Math.min(1, 360 / Math.max(v.displayWidth, v.displayHeight)); w = Math.max(1, Math.round(v.displayWidth * e)); h = Math.max(1, Math.round(v.displayHeight * e)); const g = new OffscreenCanvas(w, h).getContext('2d'); g.drawImage(v, 0, 0, w, h); l.push({ rgba: g.getImageData(0, 0, w, h).data, w, h, ms: Math.max(20, (v.duration || 1e5) / 1000 * cada) }); v.close(); } d.close(); total = l.length; da = () => l; }
  else throw mal('formato');
  let e = Math.min(1, lado / Math.max(w, h)), cada = Math.max(1, Math.ceil(total / 90));
  for (let v = 0; v < 7; v++) {
    const a = Math.max(1, Math.round(w * e)), l = Math.max(1, Math.round(h * e)), r = new Uint8ClampedArray(a * l * 4);
    const pocos = function* () { let k = 0, ms = 0, hay = false; for (const c of da()) { if (k++ % cada === 0) { if (hay) yield { rgba: r, ms }; encoge(c.rgba, w, h, a, l, r); ms = 0; hay = true; } ms += c.ms; } if (hay) yield { rgba: r, ms }; };
    const s = arma(a, l, pocos); if (s.length <= tope) return { bytes: s, w: a, h: l }; const x = tope / s.length; if (v === 1 && total / cada > 30) cada *= 2; else e *= Math.max(0.45, Math.min(0.9, Math.sqrt(x) * 0.95));
  }
  throw Object.assign(new Error('grande'), { motivo: 'grande' });
}

// ── Aparte de la página ──
const esWorker = typeof WorkerGlobalScope !== 'undefined' && globalThis instanceof WorkerGlobalScope;
if (esWorker) onmessage = async ({ data: { id, que, a } }) => { try { const r = que === 'achica' ? await achica(...a) : { bytes: arma(a[0], a[1], () => a[2].map(rgba => ({ rgba, ms: a[3] }))), w: a[0], h: a[1] }; postMessage({ id, r }, [r.bytes.buffer]); } catch (err) { postMessage({ id, mal: err.motivo || String(err) }); } };
let obrero = null, van = 0; const espera = new Map();
function pide(que, a) {
  if (!obrero) { obrero = new Worker(import.meta.url, { type: 'module' }); obrero.onmessage = ({ data: { id, r, mal: m } }) => { const x = espera.get(id); espera.delete(id); if (r) x?.si(r); else x?.no(Object.assign(new Error('gif'), { motivo: m })); if (!espera.size) { obrero.terminate(); obrero = null; } }; obrero.onerror = () => { for (const x of espera.values()) x.no(mal('worker')); espera.clear(); obrero = null; }; }
  return new Promise((si, no) => { const id = ++van; espera.set(id, { si, no }); obrero.postMessage({ id, que, a }); });
}
export const enWorker = { achica: (...a) => pide('achica', a), arma: (...a) => pide('arma', a) };
