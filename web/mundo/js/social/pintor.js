// RLR · Isla La Encantada — Ricardo López Reyero
// Pasa a un canvas lo que se ve encima del mundo (chat, letreros, hojas, botones), tal cual está en ese instante y con la nitidez que se pida.
// El navegador no deja «fotografiar» la página; aquí se le pregunta a cada pieza dónde quedó y cómo se ve, y se vuelve a pintar. Sin trucos que sólo sirvan en Chrome.
//   const m = mide(raices, { omite, mandos })      en el mismo instante que la foto del mundo: apunta todo (es rápido y ya no depende de lo que cambie después)
//   await pinta(g, m.resto, { escala, fondo })     lo dibuja en `g`; `fondo` es el canvas del mundo, para el vidrio esmerilado de las hojas
// Las imágenes de otro dominio se bajan aparte: si se pintaran directo, el navegador ya no dejaría guardar la foto.
const _RLR = 'Ricardo López Reyero', num = v => parseFloat(v) || 0, claro = c => !c || c === 'transparent' || /^rgba\(.*, 0\)$/.test(c) || /\/ 0\)$/.test(c);
const parte = s => { const l = []; let n = 0, a = 0; for (let i = 0; i < s.length; i++) { if (s[i] === '(') n++; else if (s[i] === ')') n--; else if (s[i] === ',' && !n) { l.push(s.slice(a, i).trim()); a = i + 1; } } l.push(s.slice(a).trim()); return l; };
const COLOR = /(rgba?|color|hsla?|oklch|oklab|lab|lch)\([^()]*\)|#[0-9a-f]+/i, sombras = s => (!s || s === 'none' ? [] : parte(s).map(x => { const color = x.match(COLOR)?.[0] || '#000', [dx, dy, b = 0, e = 0] = x.replace(COLOR, '').split(/\s+/).filter(Boolean).map(num); return { color, dx, dy, b, e, dentro: /inset/.test(x) }; }));
const letras = globalThis.Intl?.Segmenter ? (g => t => [...g.segment(t)].map(x => x.segment))(new Intl.Segmenter('es', { granularity: 'grapheme' })) : t => Array.from(t);

// ── Medir ──
export function mide(raices, { omite = () => false, mandos = () => false } = {}) {
  const todo = [], sueltos = []; let ops = todo, esmerilado = false;                        // vidrio sobre vidrio: basta con el de abajo
  const caja = r => ({ x: r.left, y: r.top, w: r.width, h: r.height }), radio = (cs, w, h, k) => ['borderTopLeftRadius', 'borderTopRightRadius', 'borderBottomRightRadius', 'borderBottomLeftRadius'].map(n => { const v = cs[n].split(' ')[0]; return Math.min(v.endsWith('%') ? num(v) / 100 * Math.min(w, h) : num(v) * k, w / 2, h / 2); });
  function fondo(cs, r, k, alfa) {
    const R = radio(cs, r.w, r.h, k), S = sombras(cs.boxShadow).filter(s => !s.dentro), B = ['Top', 'Right', 'Bottom', 'Left'].map(n => ({ w: cs[`border${n}Style`] === 'none' ? 0 : num(cs[`border${n}Width`]) * k, c: cs[`border${n}Color`] })), vidrio = num((cs.backdropFilter || cs.webkitBackdropFilter || '').match(/blur\(([\d.]+)/)?.[1]), color = claro(cs.backgroundColor) ? null : cs.backgroundColor, degradado = /gradient/.test(cs.backgroundImage) ? cs.backgroundImage : null;
    if (vidrio > 2 || color || degradado || S.length || B.some(b => b.w && !claro(b.c))) ops.push({ q: 'caja', r, R, S, B, k, vidrio: vidrio > 2 && r.h > 60 && !esmerilado, color, degradado, alfa });
    const url = cs.backgroundImage.match(/^url\("?(.*?)"?\)/)?.[1]; if (url && r.w) ops.push({ q: 'imagen', url, r, R, fondo: cs.backgroundSize.split(',')[0].split(' '), pos: cs.backgroundPosition.split(',')[0].split(' '), k, alfa }); return R;
  }
  const letra = (cs, k) => ({ font: `${cs.fontStyle} ${cs.fontWeight} ${num(cs.fontSize) * k}px ${cs.fontFamily}`, color: cs.webkitTextFillColor || cs.color, entre: cs.letterSpacing === 'normal' ? 0 : num(cs.letterSpacing) * k, S: sombras(cs.textShadow)[0] || null, k, raya: /underline/.test(cs.textDecorationLine) });
  const cambia = (t, como) => (como === 'uppercase' ? t.toUpperCase() : como === 'lowercase' ? t.toLowerCase() : como === 'capitalize' ? t.replace(/(^|\s)\S/g, x => x.toUpperCase()) : t);
  /** Un pedazo de texto, palabra por palabra: así cada una queda justo donde el navegador la puso. */
  function texto(nodo, cs, k, alfa, corta, visto) {
    const t = nodo.data; if (!/\S/.test(t)) return; const L = letra(cs, k), g = document.createRange(), piezas = []; let m; const re = /\S+/g;
    while ((m = re.exec(t))) { g.setStart(nodo, m.index); g.setEnd(nodo, m.index + m[0].length); const rs = [...g.getClientRects()].filter(r => r.width); if (!rs.length) continue; if (rs.at(-1).bottom < visto.y || rs[0].top > visto.y + visto.h) continue;
      if (rs.length === 1 && !(corta && rs[0].right > corta)) { piezas.push({ t: m[0], x: rs[0].left, y: rs[0].top, h: rs[0].height, w: rs[0].width }); continue; }
      let i = m.index, fin = false; for (const c of letras(m[0])) { g.setStart(nodo, i); g.setEnd(nodo, i += c.length); const r = g.getBoundingClientRect(); if (corta && r.right > corta - num(cs.fontSize) * k * 0.7) { piezas.push({ t: '…', x: r.left, y: r.top, h: r.height, w: 0 }); fin = true; break; } if (r.width) piezas.push({ t: c, x: r.left, y: r.top, h: r.height, w: r.width }); } if (fin) break; }
    if (!piezas.length) return; for (const p of piezas) p.t = cambia(p.t, cs.textTransform); if (getComputedStyle(nodo.parentElement, '::first-letter').textTransform === 'uppercase') piezas[0].t = piezas[0].t.replace(/^./u, x => x.toUpperCase()); ops.push({ q: 'texto', L, piezas, alfa });
  }
  /** Los adornos ::before y ::after que son un bultito colocado (la perilla de un interruptor, el puntito) o un letrero (lo que dice una caja vacía). */
  function adorno(e, cual, cs0, r, k, alfa) {
    const cs = getComputedStyle(e, cual), c = cs.content; if (!c || c === 'none' || c === 'normal' || cs.display === 'none') return; const dice = c.replace(/^"|"$/g, ''), a = alfa * num(cs.opacity); if (a < 0.02) return;
    if (/absolute|fixed/.test(cs.position)) { const M = cs.transform === 'none' ? new DOMMatrix() : new DOMMatrix(cs.transform); fondo(cs, { x: r.x + (num(cs0.borderLeftWidth) + num(cs.left) + num(cs.marginLeft) + M.e) * k, y: r.y + (num(cs0.borderTopWidth) + num(cs.top) + num(cs.marginTop) + M.f) * k, w: num(cs.width) * k, h: num(cs.height) * k }, k, a); }
    else if (dice) ops.push({ q: 'letrero', L: letra(cs, k), t: dice, x: r.x + (num(cs0.borderLeftWidth) + num(cs0.paddingLeft)) * k, y: r.y + (num(cs0.borderTopWidth) + num(cs0.paddingTop)) * k, h: (num(cs.lineHeight) || num(cs.fontSize) * 1.3) * k, ancho: r.w - (num(cs0.paddingLeft) + num(cs0.paddingRight)) * k, alfa: a });
    else if (/flex/.test(cs0.display) && num(cs.height) && num(cs.height) < 4) { const medio = r.y + r.h / 2, t = [...e.childNodes].find(n => n.nodeType === 3), g = document.createRange(); if (!t) return; g.selectNodeContents(t); const c2 = g.getBoundingClientRect(), izq = cual === '::before'; fondo(cs, { x: izq ? r.x : c2.right + 10, y: medio, w: izq ? c2.left - r.x - 10 : r.x + r.w - c2.right - 10, h: num(cs.height) * k }, k, a); }
  }
  /** Un dibujo SVG suelto: se copia con sus estilos ya resueltos, porque fuera de la página no tiene hoja de estilos. */
  function vector(e) {
    const c = e.cloneNode(true), a = [e, ...e.querySelectorAll('*')], b = [c, ...c.querySelectorAll('*')];
    a.forEach((o, i) => { const cs = getComputedStyle(o), n = b[i]; for (const [p, v] of [['fill', cs.fill], ['stroke', cs.stroke], ['stroke-width', cs.strokeWidth], ['stroke-linecap', cs.strokeLinecap], ['stroke-linejoin', cs.strokeLinejoin], ['stroke-dasharray', cs.strokeDasharray], ['opacity', i ? cs.opacity : '1']]) if (v) n.setAttribute(p, v); n.removeAttribute('class'); n.removeAttribute('style'); if (i && cs.display === 'none') n.setAttribute('display', 'none'); });
    c.setAttribute('xmlns', 'http://www.w3.org/2000/svg'); return c;
  }
  function visita(e, alfa, visto) {
    if (e.nodeType !== 1 || omite(e)) return; const cs = getComputedStyle(e); if (cs.display === 'none') return; alfa *= num(cs.opacity); if (alfa < 0.02) return;
    const antes = ops, yaHay = esmerilado; if (ops === todo && mandos(e)) ops = sueltos;
    const b = e.getBoundingClientRect(); let r = caja(b), M = cs.transform && cs.transform !== 'none' ? new DOMMatrix(cs.transform) : null, giro = M && Math.abs(M.b) > 0.01 ? Math.atan2(M.b, M.a) : 0, k = e.offsetWidth ? b.width / e.offsetWidth : 1; const ve = cs.visibility !== 'hidden';
    if (giro && e.offsetWidth !== undefined) { k = Math.hypot(M.a, M.b); const w = e.offsetWidth * k, h = e.offsetHeight * k; r = { x: b.left + b.width / 2 - w / 2, y: b.top + b.height / 2 - h / 2, w, h }; ops.push({ q: 'gira', x: b.left + b.width / 2, y: b.top + b.height / 2, giro }); }
    const R = ve && (r.w || r.h) ? fondo(cs, r, k, alfa) : [0, 0, 0, 0], tapa = cs.overflowX !== 'visible' || cs.overflowY !== 'visible', bw = num(cs.borderLeftWidth) * k, dentro = { x: r.x + bw, y: r.y + num(cs.borderTopWidth) * k, w: e.clientWidth ? e.clientWidth * k : r.w - bw * 2, h: e.clientHeight ? e.clientHeight * k : r.h - num(cs.borderTopWidth) * k * 2 };
    if (ve && /blur/.test(cs.backdropFilter || cs.webkitBackdropFilter || '') && r.h > 60) esmerilado = true;
    const fuera = tapa && (dentro.x > visto.x + visto.w || dentro.y > visto.y + visto.h || dentro.x + dentro.w < visto.x || dentro.y + dentro.h < visto.y);
    if (!fuera) {
      const nombre = e.tagName.toLowerCase(), hoja = /^(img|canvas|svg|input|select|textarea)$/.test(nombre); if (tapa && !hoja) ops.push({ q: 'entra', r: dentro, R: R.map(x => Math.max(0, x - bw)) });
      const v2 = tapa ? { x: Math.max(visto.x, dentro.x), y: Math.max(visto.y, dentro.y), w: 0, h: 0 } : visto; if (tapa) { v2.w = Math.min(visto.x + visto.w, dentro.x + dentro.w) - v2.x; v2.h = Math.min(visto.y + visto.h, dentro.y + dentro.h) - v2.y; }
      if (ve && nombre === 'img') { if (e.complete && e.naturalWidth) ops.push({ q: 'imagen', e, url: e.currentSrc || e.src, r: dentro, R: R.map(x => Math.max(0, x - bw)), ajusta: cs.objectFit, pos: cs.objectPosition.split(' ').map(x => num(x) / 100), alfa }); }
      else if (ve && nombre === 'canvas') { if (e.width && e.height && r.w) { const c = document.createElement('canvas'); c.width = e.width; c.height = e.height; c.getContext('2d').drawImage(e, 0, 0); ops.push({ q: 'imagen', e: c, r: dentro, R, ajusta: 'fill', pos: [0.5, 0.5], alfa }); } }
      else if (ve && nombre === 'svg') { if (r.w) ops.push({ q: 'vector', svg: vector(e), r, alfa }); }
      else if (ve && nombre === 'input' && e.type === 'range') { const f = (e.value - e.min) / (e.max - e.min || 1), y = r.y + r.h / 2, x = r.x + 8 + (r.w - 16) * f, c = cs.accentColor === 'auto' ? '#d9b77a' : cs.accentColor, n = { S: [], B: [], k, alfa }; ops.push({ q: 'caja', r: { x: r.x, y: y - 3, w: r.w, h: 6 }, R: [3, 3, 3, 3], color: '#ffffff40', ...n }, { q: 'caja', r: { x: r.x, y: y - 3, w: x - r.x, h: 6 }, R: [3, 3, 3, 3], color: c, ...n }, { q: 'caja', r: { x: x - 8, y: y - 8, w: 16, h: 16 }, R: [8, 8, 8, 8], color: c, ...n }); }
      else if (ve && hoja) { const t = nombre === 'select' ? e.selectedOptions[0]?.textContent : e.value || e.placeholder; if (t && !/^(checkbox|radio|file)$/.test(e.type)) ops.push({ q: 'entra', r: dentro, R: [0, 0, 0, 0] }, { q: 'letrero', L: letra(cs, k), t: e.type === 'password' ? '•'.repeat(t.length) : t, x: r.x + (num(cs.borderLeftWidth) + num(cs.paddingLeft)) * k, y: r.y, h: r.h, ancho: 1e5, alfa: e.value || nombre === 'select' ? alfa : alfa * 0.6 }, { q: 'sale' }); }
      else if (!hoja) {
        if (ve) adorno(e, '::before', cs, r, k, alfa); const corta = tapa && cs.textOverflow === 'ellipsis' && e.scrollWidth > e.clientWidth ? dentro.x + dentro.w : 0, l = [];
        for (const n of e.childNodes) { if (n.nodeType === 3) l.push([0, n]); else if (n.nodeType === 1) { const c = getComputedStyle(n), z = parseInt(c.zIndex); l.push([Number.isNaN(z) ? (c.position === 'static' ? 0 : 0.5) : z + (z >= 0 ? 0.5 : 0), n]); } } l.sort((a, b2) => a[0] - b2[0]);
        for (const [, n] of l) if (n.nodeType === 3) { if (ve) texto(n, cs, k, alfa, corta, v2); } else visita(n, alfa, v2); if (ve) adorno(e, '::after', cs, r, k, alfa);
      }
      if (tapa && !hoja) ops.push({ q: 'sale' });
    }
    if (giro && e.offsetWidth !== undefined) ops.push({ q: 'sale' }); ops = antes; esmerilado = yaHay;
  }
  const z = e => parseInt(getComputedStyle(e).zIndex) || 0; for (const e of [...raices].sort((a, b) => z(a) - z(b))) visita(e, 1, { x: 0, y: 0, w: innerWidth, h: innerHeight }); return { resto: todo, mandos: sueltos };
}

// ── Pintar ──
const bajadas = new Map();
/** Una imagen que no «mancha» el canvas: la de casa tal cual; la de otro dominio, bajada con permiso. Si no se puede, null. */
function limpia(o) {
  if (o.e && !o.url) return o.e; const u = new URL(o.url, location.href); if (u.protocol === 'data:' || u.protocol === 'blob:' || u.origin === location.origin) { if (o.e) return o.e; const i = new Image(); i.src = o.url; return i.decode().then(() => i, () => null); }
  if (!bajadas.has(o.url)) bajadas.set(o.url, (async () => { for (const cache of ['default', 'reload']) try { const r = await fetch(o.url, { mode: 'cors', cache, signal: AbortSignal.timeout(5000) }); if (r.ok) return await createImageBitmap(await r.blob()); } catch { /* otra vez sin lo guardado */ } bajadas.delete(o.url); return null; })()); return bajadas.get(o.url);
}
async function deVector(o, escala) {
  const s = o.svg; s.setAttribute('width', Math.max(1, o.r.w * escala)); s.setAttribute('height', Math.max(1, o.r.h * escala)); const i = new Image(); i.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(new XMLSerializer().serializeToString(s)); try { await i.decode(); return i; } catch { return null; }
}
function camino(g, { x, y, w, h }, [a, b, c, d]) { g.beginPath(); g.moveTo(x + a, y); g.lineTo(x + w - b, y); g.arcTo(x + w, y, x + w, y + b, b); g.lineTo(x + w, y + h - c); g.arcTo(x + w, y + h, x + w - c, y + h, c); g.lineTo(x + d, y + h); g.arcTo(x, y + h, x, y + h - d, d); g.lineTo(x, y + a); g.arcTo(x, y, x + a, y, a); g.closePath(); }
const LADOS = { top: 0, right: 90, bottom: 180, left: 270 };
function degrada(g, txt, { x, y, w, h }) {
  const m = txt.match(/^(?:repeating-)?(linear|radial)-gradient\((.*)\)$/s); if (!m) return null; const p = parte(m[2]); let d, largo;
  if (m[1] === 'linear') { let ang = 180; if (!COLOR.test(p[0])) { const s = p.shift(); if (/deg/.test(s)) ang = num(s); else { const l = s.replace('to ', '').split(' ').map(q => LADOS[q]); ang = l.length > 1 ? (l[0] + l[1] + (Math.abs(l[0] - l[1]) > 180 ? 360 : 0)) / 2 : l[0]; } } const a = ang * Math.PI / 180, sx = Math.sin(a), sy = -Math.cos(a); largo = Math.abs(w * sx) + Math.abs(h * sy); d = g.createLinearGradient(x + w / 2 - sx * largo / 2, y + h / 2 - sy * largo / 2, x + w / 2 + sx * largo / 2, y + h / 2 + sy * largo / 2); }
  else { let cx = 0.5, cy = 0.5; if (!COLOR.test(p[0])) { const at = p.shift().match(/at ([\d.]+)% ([\d.]+)%/); if (at) { cx = at[1] / 100; cy = at[2] / 100; } } largo = Math.hypot(Math.max(cx, 1 - cx) * w, Math.max(cy, 1 - cy) * h); d = g.createRadialGradient(x + cx * w, y + cy * h, 0, x + cx * w, y + cy * h, largo); }
  const s = p.map(t => { const c = t.match(COLOR)?.[0], q = t.replace(COLOR, '').trim(); return { c, v: !q ? null : /^-?[\d.]+%$/.test(q) ? num(q) / 100 : /^-?[\d.]+px$/.test(q) ? num(q) / largo : null }; }).filter(o => o.c); if (!s.length) return null;
  if (s[0].v === null) s[0].v = 0; if (s.at(-1).v === null) s.at(-1).v = 1; for (let i = 1; i < s.length; i++) if (s[i].v === null) { let j = i; while (s[j].v === null) j++; const a = s[i - 1].v, paso = (s[j].v - a) / (j - i + 1); for (let q = i; q < j; q++) s[q].v = a + paso * (q - i + 1); }
  for (const o of s) d.addColorStop(Math.min(1, Math.max(0, o.v)), o.c); return d;
}
function sombra(g, s, escala, k) { g.shadowColor = s.color; g.shadowOffsetX = s.dx * k * escala; g.shadowOffsetY = s.dy * k * escala; g.shadowBlur = s.b * k * escala; }
const sinSombra = g => { g.shadowColor = 'transparent'; g.shadowBlur = g.shadowOffsetX = g.shadowOffsetY = 0; };
/** El vidrio esmerilado: el mundo en chiquito, estirado. Se ve igual que el desenfoque del navegador y Safari también lo hace. */
function esmerila(fondo) { const c = document.createElement('canvas'), k = 90 / Math.max(fondo.width, fondo.height); let de = fondo; for (const f of [4, 1]) { const m = document.createElement('canvas'); m.width = Math.max(2, Math.round(fondo.width * k * f)); m.height = Math.max(2, Math.round(fondo.height * k * f)); const g = m.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(de, 0, 0, m.width, m.height); de = m; } c.width = de.width; c.height = de.height; c.getContext('2d').drawImage(de, 0, 0); return c; }

export async function pinta(g, ops, { escala, fondo }) {
  const listas = new Map(await Promise.all(ops.filter(o => o.q === 'imagen' || o.q === 'vector').map(async o => [o, await (o.q === 'vector' ? deVector(o, escala) : limpia(o))]))), vidrio = fondo && ops.some(o => o.vidrio) ? esmerila(fondo) : null, conEntre = 'letterSpacing' in g;
  g.save(); g.scale(escala, escala); g.imageSmoothingQuality = 'high'; let hondo = 0;
  for (const o of ops) {
    if (o.q === 'entra') { g.save(); hondo++; camino(g, o.r, o.R); g.clip(); continue; } if (o.q === 'sale') { g.restore(); hondo--; continue; } if (o.q === 'gira') { g.save(); hondo++; g.translate(o.x, o.y); g.rotate(o.giro); g.translate(-o.x, -o.y); continue; }
    g.globalAlpha = Math.min(1, o.alfa);
    if (o.q === 'caja') {
      const { r, R, B } = o;
      for (const s of o.S) { g.save(); g.beginPath(); g.rect(r.x - 400, r.y - 400, r.w + 800, r.h + 800); trazo(g, r, R); g.clip('evenodd'); sombra(g, s, escala, o.k); g.fillStyle = '#000'; const e = s.e * o.k; camino(g, { x: r.x - e, y: r.y - e, w: r.w + e * 2, h: r.h + e * 2 }, R.map(q => q + e)); if (s.b || s.dx || s.dy) g.fill(); else { sinSombra(g); g.fillStyle = s.color; g.fill(); } g.restore(); }
      if (o.vidrio && vidrio) { g.save(); camino(g, r, R); g.clip(); g.drawImage(vidrio, 0, 0, innerWidth, innerHeight); g.restore(); }
      if (o.color) { camino(g, r, R); g.fillStyle = o.color; g.fill(); } if (o.degradado) for (const t of parte(o.degradado).reverse()) { const d = degrada(g, t, r); if (d) { camino(g, r, R); g.fillStyle = d; g.fill(); } }
      if (B.length && B.some(b => b.w)) { const [t, d, a, i] = B; if (B.every(b => b.w === t.w && b.c === t.c)) { if (!claro(t.c)) { const m = t.w / 2; camino(g, { x: r.x + m, y: r.y + m, w: r.w - t.w, h: r.h - t.w }, R.map(q => Math.max(0, q - m))); g.lineWidth = t.w; g.strokeStyle = t.c; g.stroke(); } }
        else { const x0 = r.x, y0 = r.y, x1 = r.x + r.w, y1 = r.y + r.h, F = [[x0, y0, x1, y0, x1 - d.w, y0 + t.w, x0 + i.w, y0 + t.w], [x1, y0, x1, y1, x1 - d.w, y1 - a.w, x1 - d.w, y0 + t.w], [x1, y1, x0, y1, x0 + i.w, y1 - a.w, x1 - d.w, y1 - a.w], [x0, y1, x0, y0, x0 + i.w, y0 + t.w, x0 + i.w, y1 - a.w]]; g.save(); camino(g, r, R); g.clip(); B.forEach((b, n) => { if (!b.w || claro(b.c)) return; const f = F[n]; g.beginPath(); g.moveTo(f[0], f[1]); for (let q = 2; q < 8; q += 2) g.lineTo(f[q], f[q + 1]); g.fillStyle = b.c; g.fill(); }); g.restore(); } }
    } else if (o.q === 'texto' || o.q === 'letrero') {
      const { L } = o; g.font = L.font; g.fillStyle = L.color; g.textBaseline = 'alphabetic'; if (conEntre) g.letterSpacing = L.entre + 'px'; if (L.S) sombra(g, L.S, escala, L.k); const m = g.measureText('Hg'), sube = m.fontBoundingBoxAscent ?? m.actualBoundingBoxAscent * 1.25, baja = m.fontBoundingBoxDescent ?? m.actualBoundingBoxDescent * 1.1;
      const escribe = (t, x, y, h) => { const b = y + (h - sube - baja) / 2 + sube; if (L.entre && !conEntre) for (const c of letras(t)) { g.fillText(c, x, b); x += g.measureText(c).width + L.entre; } else g.fillText(t, x, b); return b; };
      if (o.q === 'letrero') { let t = o.t; while (t.length > 1 && g.measureText(t).width > o.ancho) t = t.slice(0, -2) + '…'; escribe(t, o.x, o.y, o.h); } else for (const p of o.piezas) { const b = escribe(p.t, p.x, p.y, p.h); if (L.raya) g.fillRect(p.x, b + 2, p.w, 1); } sinSombra(g); if (conEntre) g.letterSpacing = '0px';
    } else {
      const i = listas.get(o), { r } = o; if (!i) continue; if (o.q === 'vector') { g.drawImage(i, r.x, r.y, r.w, r.h); continue; }
      const w = i.naturalWidth || i.width, h = i.naturalHeight || i.height; let a = r.w, b = r.h, [px, py = 0.5] = o.pos;
      if (o.fondo) { const [sx, sy = 'auto'] = o.fondo, mide1 = (v, t) => (v.endsWith('%') ? num(v) / 100 * t : num(v) * o.k), cubre = sx === 'cover' ? Math.max(r.w / w, r.h / h) : sx === 'contain' ? Math.min(r.w / w, r.h / h) : 0; if (cubre) { a = w * cubre; b = h * cubre; } else { a = sx === 'auto' ? null : mide1(sx, r.w); b = sy === 'auto' ? null : mide1(sy, r.h); if (a === null && b === null) { a = w * o.k; b = h * o.k; } else if (a === null) a = b * w / h; else if (b === null) b = a * h / w; } const donde = (v, t, q) => (v?.endsWith('%') ? num(v) / 100 : t - q ? num(v) * o.k / (t - q) : 0); px = donde(o.pos[0], r.w, a); py = donde(o.pos[1] || '50%', r.h, b); }
      else if (o.ajusta === 'cover' || o.ajusta === 'contain' || o.ajusta === 'scale-down') { const k = o.ajusta === 'cover' ? Math.max(r.w / w, r.h / h) : Math.min(r.w / w, r.h / h); a = w * k; b = h * k; }
      g.save(); camino(g, r, o.R); g.clip(); g.drawImage(i, r.x + (r.w - a) * px, r.y + (r.h - b) * py, a, b); g.restore();
    }
  }
  while (hondo-- > 0) g.restore(); g.restore();
}
/** El mismo contorno, sumado al trazo que ya va (para recortar por fuera de la caja). */
function trazo(g, { x, y, w, h }, [a, b, c, d]) { g.moveTo(x + a, y); g.lineTo(x + w - b, y); g.arcTo(x + w, y, x + w, y + b, b); g.lineTo(x + w, y + h - c); g.arcTo(x + w, y + h, x + w - c, y + h, c); g.lineTo(x + d, y + h); g.arcTo(x, y + h, x, y + h - d, d); g.lineTo(x, y + a); g.arcTo(x, y, x + a, y, a); g.closePath(); }
