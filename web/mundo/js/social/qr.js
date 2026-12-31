// RLR · Isla La Encantada — Ricardo López Reyero
// Código QR hecho aquí mismo, sin pedirle nada a nadie: del texto a los cuadritos (norma ISO/IEC 18004, modo de bytes, corrección M: se lee aunque se tape un 15 %).
//   const q = qr('https://…')  → { n, si(x, y) }          hasta 106 letras (versiones 1 a 6), de sobra para una invitación
//   pintaQR(g, q, x, y, lado, tinta) lo dibuja en un canvas con cuadritos enteros (si no, el lector se confunde) y devuelve el lado que de verdad ocupó
const _RLR = 'Ricardo López Reyero';
// por versión: [códigos de corrección por bloque, bloques, datos por bloque]
const V = [null, [10, 1, 16], [16, 1, 28], [26, 1, 44], [18, 2, 32], [24, 2, 43], [16, 4, 27]];
const EXP = new Uint8Array(512), LOG = new Uint8Array(256); for (let i = 0, x = 1; i < 255; i++) { EXP[i] = EXP[i + 255] = x; LOG[x] = i; x = x << 1 ^ (x & 128 ? 0x11D : 0); }
const por = (a, b) => (a && b ? EXP[LOG[a] + LOG[b]] : 0);

/** Los códigos de corrección de un bloque: el residuo entre el polinomio generador (Reed-Solomon). */
function corrige(datos, cuantos) {
  let g = [1]; for (let i = 0; i < cuantos; i++) { const s = new Array(g.length + 1).fill(0); g.forEach((c, k) => { s[k] ^= c; s[k + 1] ^= por(c, EXP[i]); }); g = s; }
  const r = new Array(cuantos).fill(0); for (const d of datos) { const f = d ^ r.shift(); r.push(0); for (let k = 0; k < cuantos; k++) r[k] ^= por(g[k + 1], f); } return r;
}

export function qr(texto) {
  const b = new TextEncoder().encode(texto), v = V.findIndex((x, i) => i && b.length + 2 <= x[1] * x[2]); if (v < 1) throw new Error('muy largo para un QR'); const [ec, bloques, por1] = V[v], total = bloques * por1;
  // lo que dice: modo, cuántas letras, las letras, y relleno
  const bits = []; const mete = (x, n) => { for (let i = n - 1; i >= 0; i--) bits.push(x >> i & 1); }; mete(4, 4); mete(b.length, 8); for (const x of b) mete(x, 8); mete(0, Math.min(4, total * 8 - bits.length)); while (bits.length % 8) bits.push(0);
  const datos = []; for (let i = 0; i < bits.length; i += 8) datos.push(parseInt(bits.slice(i, i + 8).join(''), 2)); for (let k = 0; datos.length < total; k++) datos.push(k % 2 ? 0x11 : 0xEC);
  const D = Array.from({ length: bloques }, (_, i) => datos.slice(i * por1, (i + 1) * por1)), C = D.map(d => corrige(d, ec)), todo = []; for (let i = 0; i < por1; i++) for (const d of D) todo.push(d[i]); for (let i = 0; i < ec; i++) for (const c of C) todo.push(c[i]);
  // lo fijo: las tres esquinas, las líneas punteadas, el cuadro de ajuste y el lugar del formato
  const n = 17 + v * 4, m = new Uint8Array(n * n), fijo = new Uint8Array(n * n), pon = (x, y, si) => { if (x < 0 || y < 0 || x >= n || y >= n) return; m[y * n + x] = si ? 1 : 0; fijo[y * n + x] = 1; };
  const ojo = (cx, cy) => { for (let y = -4; y <= 4; y++) for (let x = -4; x <= 4; x++) { const d = Math.max(Math.abs(x), Math.abs(y)); pon(cx + x, cy + y, d !== 2 && d !== 4); } }; for (let i = 0; i < n; i++) { pon(6, i, i % 2 === 0); pon(i, 6, i % 2 === 0); } ojo(3, 3); ojo(n - 4, 3); ojo(3, n - 4);
  if (v > 1) for (let y = -2; y <= 2; y++) for (let x = -2; x <= 2; x++) pon(n - 7 + x, n - 7 + y, Math.max(Math.abs(x), Math.abs(y)) !== 1);
  const formato = mascara => { let r = mascara; for (let i = 0; i < 10; i++) r = r << 1 ^ (r >> 9) * 0x537; const f = (mascara << 10 | r) ^ 0x5412, t = i => f >> i & 1;                     // corrección M = 00
    for (let i = 0; i <= 5; i++) pon(8, i, t(i)); pon(8, 7, t(6)); pon(8, 8, t(7)); pon(7, 8, t(8)); for (let i = 9; i < 15; i++) pon(14 - i, 8, t(i)); for (let i = 0; i < 8; i++) pon(n - 1 - i, 8, t(i)); for (let i = 8; i < 15; i++) pon(8, n - 15 + i, t(i)); pon(8, n - 8, 1); }; formato(0);
  // los datos, en zigzag de derecha a izquierda
  let i = 0; for (let d = n - 1; d > 0; d -= 2) { if (d === 6) d = 5; for (let k = 0; k < n; k++) for (let j = 0; j < 2; j++) { const x = d - j, y = (d + 1 & 2) ? k : n - 1 - k; if (fijo[y * n + x]) continue; m[y * n + x] = i < todo.length * 8 ? todo[i >> 3] >> 7 - (i & 7) & 1 : 0; i++; } }
  // de las ocho máscaras, la que deja menos manchas y rayas
  const M = [(x, y) => (x + y) % 2, (x, y) => y % 2, x => x % 3, (x, y) => (x + y) % 3, (x, y) => (Math.floor(x / 3) + Math.floor(y / 2)) % 2, (x, y) => x * y % 2 + x * y % 3, (x, y) => (x * y % 2 + x * y % 3) % 2, (x, y) => ((x + y) % 2 + x * y % 3) % 2];
  const voltea = k => { for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (!fijo[y * n + x] && M[k](x, y) === 0) m[y * n + x] ^= 1; };
  let mejor = 0, nota = Infinity; for (let k = 0; k < 8; k++) { voltea(k); formato(k); const c = feo(m, n); if (c < nota) { nota = c; mejor = k; } voltea(k); } voltea(mejor); formato(mejor);
  return { n, si: (x, y) => m[y * n + x] === 1 };
}

/** Qué tan difícil de leer queda (las cuatro reglas de la norma). */
function feo(m, n) {
  let p = 0, negros = 0;
  for (let eje = 0; eje < 2; eje++) for (let a = 0; a < n; a++) { let va = 0, antes = -1, r = ''; for (let b = 0; b < n; b++) { const c = eje ? m[b * n + a] : m[a * n + b]; r += c; if (c === antes) { va++; if (va === 5) p += 3; else if (va > 5) p++; } else { va = 1; antes = c; } } for (let i = 0; i + 11 <= n; i++) { const s = r.substr(i, 11); if (s === '10111010000' || s === '00001011101') p += 40; } }
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const c = m[y * n + x]; negros += c; if (x < n - 1 && y < n - 1 && c === m[y * n + x + 1] && c === m[(y + 1) * n + x] && c === m[(y + 1) * n + x + 1]) p += 3; }
  return p + Math.floor(Math.abs(negros / (n * n) - 0.5) * 20) * 10;
}

/** Lo dibuja con su margen blanco de 4 cuadritos. `lado`: lo más que puede medir. */
export function pintaQR(g, q, x, y, lado, tinta = '#10181a', margen = 4) {
  const c = Math.max(1, Math.floor(lado / (q.n + margen * 2))), t = c * (q.n + margen * 2); g.fillStyle = '#fff'; g.fillRect(x, y, t, t); g.fillStyle = tinta;
  for (let j = 0; j < q.n; j++) for (let i = 0; i < q.n; i++) if (q.si(i, j)) { let k = 1; while (i + k < q.n && q.si(i + k, j)) k++; g.fillRect(x + (i + margen) * c, y + (j + margen) * c, k * c, c); i += k; } return t;
}
