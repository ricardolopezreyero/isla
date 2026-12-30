// RLR · Isla La Encantada — Ricardo López Reyero
// El cuerpo de los búhos: cabeza grande y redonda hundida en un cuello esponjado, cara de plato (hondo alrededor de cada ojo), ojos al frente con su
// párpado, pico corto medio escondido, ala cruzada atrás, patas emplumadas que agarran la rama y plumas sueltas en capas que rompen la silueta.
// Se arma parado, con los pies en y = 0, y también volando (el mismo cuerpo, acostado). Medidas: data/aves.json · pintura: herramientas/fauna/aves.py
//   armaBuho(malla, ficha, fino, parado, util)      lo llama plumas.js, que pone el material y el movimiento
import { sorteo } from '../nucleo/sorteo.js';

const TAU = Math.PI * 2, lim = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, suave = (a, b, x) => { const t = lim((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const mas = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], cruz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], punto = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], norma = a => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const PATA = 2, OJO = 7, PARPADO = 6, PLEGADA = 5, COLA = 4, SUELTA = 8;                  // SUELTA: no se mueve sola y no lleva tornasol
const CASA = { cornudo: 0, anteojos: 1, bajeno: 2 }, ACOSTADO = 1.22;                      // el lugar de cada especie en las láminas de caras y de plumas sueltas
const PECHO = 0, DORSO = 3, NUCA = 6, BORDE = 7, GARGANTA = 8, CEJA = 9, PENACHO = 10, PLUMON = 11;

export function armaBuho(M, e, fino, pie, { celda, caras, sueltas, en, parche, alas }) {
  const q = CASA[e.id], R = sorteo(77).en(e.id), C = e.cabeza, [cy, cz] = C.c, [rx, ry, rz] = C.r, [ex, ey, er] = C.ojo, esc = rx / 0.103, [pl, pw] = e.pluma, th0 = C.disco, s0 = Math.sin(th0), c0 = Math.cos(th0);
  // Parado o acostado: el cuerpo gira, la cabeza sigue viendo al frente
  const ca = Math.cos(ACOSTADO), sa = Math.sin(ACOSTADO), rot = pie ? v => v : v => [v[0], v[1] * ca - v[2] * sa, v[1] * sa + v[2] * ca], X = pie ? v => v : v => rot([v[0], v[1] - e.alto, v[2]]), C0 = X([0, cy, cz]), PV = X([0, C.pivote[0], C.pivote[1]]), Y = v => [v[0] + C0[0], v[1] + C0[1], v[2] + C0[2]];
  const cab = [1, PV[1], PV[2]], quieto = [0, 0, 0];
  // Dónde está cada pedazo de pintura
  const otra = (k, x, y) => [k % celda[2] - celda[0] + x / 512, Math.floor(k / celda[2]) - celda[1] + y / 512], suelta = (t, x, y) => otra(sueltas, q * 170 + (t % 3) * 56 + 1.5 + x * 53, Math.floor(t / 3) * 128 + 1.5 + y * 125), cara = (x, y) => otra(caras, (q % 2) * 256 + 2 + Math.min(1, Math.abs(x)) * 252, Math.floor(q / 2) * 256 + 2 + (0.5 - 0.5 * lim(y, -1, 1)) * 252), ojoUV = (x, y, f = 0) => otra(caras, 256 + q * 84 + 42 + x * 39, 256 + 42 + f * 84 - y * 39);
  const torsoUV = (u, az) => [(2 + lim(u, 0, 1) * 332) / 512, (2 + (1 - Math.abs(az) / Math.PI) * 156) / 512], nucaUV = (x, y) => [(354 + Math.min(1, Math.abs(x)) * 156) / 512, (2 + (0.5 - 0.5 * lim(y, -1, 1)) * 156) / 512];

  /** Una piel de nu × nv: f(u, v) → punto; la normal sale de la forma y mira hacia afuera de `dentro`. */
  const piel = (f, nu, nv, uv, parte, cb, dentro, P = X, G = rot) => M.rejilla(Array.from({ length: nu + 1 }, (_, i) => Array.from({ length: nv + 1 }, (_, j) => {
    const u = i / nu, v = j / nv, p = f(u, v), h = 1e-3, du = mas(f(Math.min(1, u + h), v), f(Math.max(0, u - h), v), -1), dv = mas(f(u, v + h), f(u, v - h), -1); let n = cruz(du, dv); if (Math.hypot(...n) < 1e-14) n = mas(p, dentro(p), -1); n = norma(n); if (punto(n, mas(p, dentro(p), -1)) < 0) n = [-n[0], -n[1], -n[2]]; return M.v(P(p), G(n), uv(u, v, p), parte(p), cb);
  })));
  /** Una pluma suelta: nace en p, crece hacia d, se levanta de la piel (n) y se dobla. */
  const pluma = (p, n, d, l, w, t, alza = 0.15, cb = quieto, parte = [0, SUELTA, 0, 0], P = X, G = rot, tramos = 2) => {
    d = norma(mas(d, n, -punto(d, n))); const lat = norma(cruz(d, n)), f = []; for (let i = 0; i <= tramos; i++) { const s = i / tramos, c = mas(mas(p, d, l * s), n, l * alza * s ** 1.5 - l * 0.02); f.push([-1, 1].map(k => M.v(P(mas(c, lat, k * w / 2)), norma(G(mas(mas(n, lat, k * 0.16), d, 0.18 * s))), suelta(t, 0.5 + k * 0.5, s), parte, cb))); } M.rejilla(f);
  };

  // ── Torso ──
  const T = e.torso, nT = T.length, larg = [0]; for (let i = 1; i < nT; i++) larg.push(larg[i - 1] + Math.hypot(T[i][0] - T[i - 1][0], T[i][2] - T[i - 1][2]));
  const anillo = u => { const l = lim(u, 0, 1) * larg[nT - 1]; let i = 0; while (i < nT - 2 && l > larg[i + 1]) i++; const t = (l - larg[i]) / (larg[i + 1] - larg[i]), a = T[Math.max(0, i - 1)], b = T[i], c = T[i + 1], d = T[Math.min(nT - 1, i + 2)]; return b.map((_, k) => { const x = 0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3); return k > 1 ? Math.max(0.0005, x) : x; }); };
  const torso = (u, az) => { const [y, z, w, f, b] = anillo(u), s = Math.sin(az), c = Math.cos(az); return [w * s, y, z + (c > 0 ? f : b) * c]; }, eje = p => { let i = 0; while (i < nT - 2 && p[1] > T[i + 1][0]) i++; const t = lim((p[1] - T[i][0]) / (T[i + 1][0] - T[i][0]), 0, 1); return [0, lerp(p[1], e.alto, 0.25), lerp(T[i][1], T[i + 1][1], t)]; };
  const SUE = [0, SUELTA, 0, 0];
  const nT_ = (u, az) => { const h = 0.004, a = mas(torso(Math.min(1, u + h), az), torso(Math.max(0, u - h), az), -1), b = mas(torso(u, az + h), torso(u, az - h), -1), n = norma(cruz(b, a)), p = torso(u, az); return punto(n, mas(p, eje(p), -1)) < 0 ? [-n[0], -n[1], -n[2]] : n; }, uDe = y => { let a = 0, b = 1; for (let i = 0; i < 18; i++) { const m = (a + b) / 2; if (anillo(m)[0] < y) a = m; else b = m; } return a; };
  piel((u, v) => torso(u, v * TAU), fino ? 15 : 5, fino ? 22 : 8, (u, v) => torsoUV(u, (v <= 0.5 ? v : 1 - v) * TAU), () => [0, SUELTA, 0, 0], quieto, eje);
  const yBajo = T[0][0], yAlto = C.pivote[0];
  if (fino) {
    // Capas de pluma: de abajo hacia arriba, para que cada hilera tape a la de abajo
    const filas = Math.round((yAlto - yBajo) / (pl * 0.40)); for (let i = 0; i < filas; i++) {
      const u = uDe(lerp(yBajo + pl * 0.55, yAlto + pl * 0.35, i / (filas - 1))), [, , w, f, b] = anillo(u), n = Math.max(9, Math.round(Math.PI * (w + (f + b) / 2) / (pw * 0.58))); for (let j = 0; j < n; j++) {
        let az = (j + 0.5 * (i % 2) + (R() - 0.5) * 0.8) / n * TAU; if (az > Math.PI) az -= TAU; const tr = Math.abs(az), p = torso(lim(u + (R() - 0.5) * 0.035, 0, 1), az), N = nT_(u, az); if (pie && tr > 1.75 && tr < 2.5 && i < filas - 3) continue;                                   // ahí ya tapa el ala
        const k = i < 2 ? 1.25 : 1, frente = tr < 1.62 + 0.15 * (R() - 0.5); pluma(p, N, [(R() - 0.5) * 0.55 + Math.sin(az) * 0.10, -1, 0], pl * k * (0.80 + R() * 0.45), pw * (0.85 + R() * 0.35), i === 0 && frente ? PLUMON : frente && !(e.banda && u > e.banda) ? PECHO + Math.floor(R() * 3) : DORSO + Math.floor(R() * 3), 0.05 + R() * R() * 0.22, quieto, SUE, X, rot, 1);
      }
    }
    // El cuello esponjado: dos vueltas de plumas que giran a medias con la cabeza y tapan la unión
    const medio = [0.5, PV[1], PV[2]]; for (let i = 0; i < 2; i++) { const u = uDe(yAlto + ry * (0.02 + 0.26 * i)), n = 30; for (let j = 0; j < n; j++) { let az = (j + 0.5 * i + R() * 0.4) / n * TAU; if (az > Math.PI) az -= TAU; const N = nT_(u, az), p = mas(torso(u, az), N, rx * 0.05), tr = Math.abs(az); pluma(p, norma([N[0], N[1] * 0.4 + 0.15, N[2]]), [(R() - 0.5) * 0.5, -1, 0], pl * (0.8 + 0.4 * R()), pw * (0.8 + 0.3 * R()), tr < 0.85 ? GARGANTA : tr < 1.7 && !e.banda ? PECHO + Math.floor(R() * 3) : DORSO + Math.floor(R() * 3), 0.10 + 0.24 * R(), medio); } }
  }

  // ── Cabeza ── (en su propio marco: el centro es 0,0,0 y ve hacia +z)
  const zr = rz * c0, plato = (x, y, r) => { const d1 = Math.hypot(x - ex, y - ey), d2 = Math.hypot(x + ex, y - ey), k = rx * 0.40; return zr + 0.52 * (rz - zr) * (1 - r * r) - C.plato * (Math.exp(-((d1 / k) ** 2)) + Math.exp(-((d2 / k) ** 2))) * (1 - r ** 6) + C.plato * 0.75 * Math.exp(-((x / (rx * 0.13)) ** 2)) * suave(-ry * 0.5, 0, y) * (1 - r ** 4) + C.plato * 0.45 * Math.exp(-(((r - 0.90) / 0.09) ** 2)); };
  const frente = (r, fi) => { const x = rx * s0 * r * Math.cos(fi), y = ry * s0 * r * Math.sin(fi); return [x, y, plato(x, y, r)]; }, atras = (t, fi) => { const a = t * (Math.PI - th0), s = Math.sin(a); return [rx * s * Math.cos(fi), ry * s * Math.sin(fi) * (1 + 0.04 * s), -rz * Math.cos(a)]; }, cero = () => [0, 0, -rz * 0.25], id = v => v;
  piel((u, v) => frente(u, v * TAU), fino ? 11 : 3, fino ? 30 : 10, (u, v) => cara(u * Math.cos(v * TAU), u * Math.sin(v * TAU)), () => [0, SUELTA, 0, 0], cab, cero, Y, id);
  piel((u, v) => atras(u, v * TAU), fino ? 9 : 3, fino ? 24 : 10, (u, v) => nucaUV(u * Math.cos(v * TAU), u * Math.sin(v * TAU)), () => [0, SUELTA, 0, 0], cab, cero, Y, id);
  const enCara = (x, y) => { const r = Math.hypot(x / (rx * s0), y / (ry * s0)); return [x, y, plato(x, y, Math.min(1, r))]; };
  if (fino) {
    // El casco: plumitas de la orilla de la cara hacia la nuca
    for (let i = 0; i < 8; i++) { const t = 0.12 + 0.118 * i, n = Math.max(5, Math.round(34 * Math.sin(t * (Math.PI - th0)))); for (let j = 0; j < n; j++) { const fi = (j + 0.5 * (i % 2) + R() * 0.7) / n * TAU, p = atras(t, fi), N = norma([p[0] / rx ** 2, p[1] / ry ** 2, p[2] / rz ** 2]); if (N[1] < -0.55) continue; pluma(p, N, [0, -0.55, -1], 0.034 * esc * (0.75 + R() * 0.5), 0.020 * esc, NUCA, 0.06 + 0.16 * R(), cab, SUE, Y, id, 1); } }
    // La orilla de la cara: un cerco de plumas hacia afuera
    for (let j = 0; j < 64; j++) { const fi = (j + R()) / 64 * TAU, p = frente(0.90, fi), abajo = Math.sin(fi) < -0.62, l = 0.024 * esc * (0.7 + R() * 0.7) * (abajo ? 1.1 : 1), N = norma([Math.cos(fi) * 0.55, Math.sin(fi) * 0.55, 0.85]); pluma(p, N, [Math.cos(fi), Math.sin(fi), -0.62], l, 0.0145 * esc, abajo ? GARGANTA : Math.sin(fi) > 0.60 ? NUCA : BORDE, 0.04 + 0.22 * R(), cab, SUE, Y, id, 1); }
    for (const s of [1, -1]) {
      // Ojo, párpado y el pellejo oscuro que lo rodea
      const nz = norma([s * 0.27, 0.02, 1]), c = mas(enCara(s * ex, ey), nz, -er * 0.30), bola = (r, f, codigo, n1, n2) => { const lat = norma(cruz([0, 1, 0], nz)), arr = cruz(nz, lat), filas = []; for (let i = 0; i <= n1; i++) { const a = i / n1 * Math.PI * 0.5, fila = []; for (let j = 0; j <= n2; j++) { const b = j / n2 * TAU, x = Math.sin(a) * Math.cos(b), y = Math.sin(a) * Math.sin(b), d = mas(mas([nz[0] * Math.cos(a), nz[1] * Math.cos(a), nz[2] * Math.cos(a)], lat, x), arr, y); fila.push(M.v(Y(mas(c, d, r)), d, ojoUV(x * s, y, f), [0, codigo, Y(c)[1] + r * 0.93, 0], cab)); } filas.push(fila); } M.rejilla(filas); }; bola(er, 0, OJO, 5, 16); bola(er * 1.05, 1, PARPADO, 5, 14);
      // La ceja: del pico hacia arriba y afuera; es lo que le da el gesto
      if (C.ceja) for (let i = 0; i < 9; i++) { const t = i / 8, p = mas(enCara(s * lerp(ex * 0.10, ex * 1.70, t), ey + er * lerp(0.45, 1.02, Math.sin(t * 1.9))), [0, 0, er * 0.62 * Math.sin(Math.PI * lim(t * 1.15, 0, 1))]); pluma(p, norma([s * 0.15, 0.35, 1]), [s * lerp(0.30, 1.1, t), lerp(1, 0.55, t), -0.55], C.ceja * lerp(0.75, 0.95, t), C.ceja * 0.50, CEJA, 0.10 + 0.12 * R(), cab, SUE, Y, id); }
      // Las cerdas que tapan media base del pico
      for (let i = 0; i < 12; i++) { const t = (i % 6) / 5, p = enCara(s * C.pico[2] * lerp(0.5, 2.6, t), C.pico[0] + C.pico[1] * (lerp(0.50, 0.0, t) - 0.38 * Math.floor(i / 6))); pluma(p, norma([s * 0.5, 0.2, 1]), [s * lerp(0.25, 0.8, t), -1, 0.1], C.pico[1] * (0.42 + 0.30 * R()), C.pico[1] * 0.17, GARGANTA, 0.05 + 0.14 * R(), cab, SUE, Y, id); }
    }
    // El pico: corto, curvo, con gancho
    const [py, l, w] = C.pico, zb = plato(0, py, 0.2); piel((t, v) => { const a = v * TAU, k = Math.max(0, 1 - t) ** 0.62, y = py + l * (0.38 - 1.02 * t), z = zb + l * (-0.10 + 0.52 * Math.sin(t * 2.25)); return [Math.cos(a) * w * k, y + Math.sin(a) * l * 0.12 * k, z + Math.sin(a) * w * 1.05 * k]; }, 7, 9, (t, v) => parche(3, 0.5 + 0.3 * Math.cos(v * TAU), t), () => SUE, cab, p => [0, p[1], zb - l * 0.05], Y, id);
  }
  if (C.penacho) for (const s of [1, -1]) { const p = [s * rx * 0.52, ry * 0.74, rz * 0.12], n = fino ? 7 : 2, d = norma([s * 0.46, 1, -0.22]); for (let i = 0; i < n; i++) { const t = i / Math.max(1, n - 1), giro = (t - 0.5) * 2.2, l = C.penacho * (1.10 - 0.75 * Math.abs(t - 0.42)); pluma(mas(p, [s * (t - 0.5) * 0.030 * esc, -0.010 * Math.abs(t - 0.5), (t % 0.34 - 0.17) * 0.05]), norma([s * Math.sin(giro) * 0.9, 0.05, fino ? Math.cos(giro) : 1 - 2 * i]), mas(d, [s * (t - 0.5) * 0.24, 0, (t % 0.34 - 0.17) * 0.5]), l, C.penacho * 0.42, PENACHO, -0.10, cab, SUE, Y, id); } }

  // ── Alas ──
  if (!pie) alas();
  else for (const s of [1, -1]) {
    const yA = lerp(yBajo, yAlto, 0.96), yP = yBajo - e.cola[0] * 0.40, zP = T[1][1] - T[1][4] * 1.35, g = esc * 0.016, f = (i, w) => {
      const y = lerp(yA, yP, i), u = uDe(Math.max(y, yBajo + 0.02 * esc)), az = lerp(lerp(2.75, 3.02, suave(0, 0.5, i)), lerp(1.12, 1.55, suave(0.05, 0.6, i)), w), n = nT_(u, az), comba = Math.sin(Math.PI * lim(w * 0.94 + 0.03, 0, 1)) ** 0.55, gr = g * (0.25 + 0.75 * comba) * suave(-0.10, 0.16, i) * (1 + 0.25 * Math.sin(Math.PI * i)), a = mas(torso(u, az), n, gr), k = suave(0.50, 1.0, i), q1 = (w - 0.5);
      const b = [s === 1 ? 0 : 0, 0, 0]; b[0] = lerp(T[2][2] * 0.62, -T[2][2] * 0.10, k) + q1 * T[2][2] * lerp(1.05, 0.46, k); b[1] = y; b[2] = zP - (s > 0 ? 0.004 : 0) * esc - 0.010 * esc * comba * (1 - 0.5 * k) + (1 - k) * 0.01; const r = mas([a[0] * (1 - k), a[1] * (1 - k), a[2] * (1 - k)], b, k); r[1] = y; return [s * r[0], r[1], r[2]];
    };
    piel(f, fino ? 13 : 4, fino ? 7 : 2, (i, w) => { const k = suave(0.42, 0.66, i), t = lim((i - 0.55) / 0.45, 0, 1); return en('plegada', i, lerp(w, lerp(0.60, 0.345, t) + (w - 0.5) * 2 * lerp(0.17, 0.062, t), k)); }, () => [s, PLEGADA, e.alto, 0], quieto, p => [s * Math.abs(p[0]) * 0.35, p[1], p[2] * 0.2 + 0.03 * esc]);
    if (fino) for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) { const t = 0.07 + 0.085 * i + 0.03 * R(), w = 0.06 + 0.19 * j + 0.09 * (i % 2), p = f(t, w), h = 0.01, n0 = cruz(mas(f(t + h, w), p, -1), mas(f(t, w + h), p, -1)), N = norma(punto(n0, [p[0], 0, p[2]]) < 0 ? [-n0[0], -n0[1], -n0[2]] : n0); pluma(p, N, [0, -1, -0.12], pl * 0.95, pw * 1.05, DORSO + (i + j) % 3, 0.05 + 0.08 * R(), quieto, [s, PLEGADA, e.alto, 0]); }          // las escapulares, sueltas sobre el hombro
  }
  // ── Cola ──
  { const [tl, a0, a1] = e.cola, nx = fino ? 4 : 2, nt = fino ? 4 : 1, b0 = [0, yBajo + 0.022 * esc, T[1][1] - T[1][4] * 0.75], td = norma([0, -1, -0.20]), tn = [0, -0.20 / 1.02, 0.98], abre = pie ? 1 : 1.9; for (const s of [1, -1]) M.rejilla(Array.from({ length: nx + 1 }, (_, i) => { const f = i / nx, l = tl * (1 - 0.10 * f ** 1.4); return Array.from({ length: nt + 1 }, (_, j) => { const t = j / nt, an = lerp(a0, a1 * abre, t ** 0.8) * f, p = mas(mas([s * an, b0[1], b0[2]], td, l * t), tn, 0.16 * an * f - 0.004 * (1 - f) * 0); return M.v(X(p), norma(rot([s * 0.35 * f, 0.1, -1])), en('cola', f, t), [0, COLA, 0, 0], quieto); }); })); }
  // ── Patas ── emplumadas hasta los dedos; tres al frente y uno atrás, doblados sobre la rama
  if (fino) {
    const [px, pz, gr, dl] = e.pie, cadera = X([0, yBajo + 0.05 * esc, pz]), PT = [0, PATA, cadera[1], cadera[2]]; for (const s of [1, -1]) {
      const x0 = s * px, y1 = gr * 0.75, y2 = yBajo + 0.055 * esc; piel((t, v) => { const a = v * TAU, r = lerp(gr * 0.95, gr * 1.9, t ** 0.8); return [x0 + Math.cos(a) * r, lerp(y1, y2, t), pz + 0.006 * esc * t + Math.sin(a) * r]; }, 3, 9, (t, v) => suelta(PLUMON, 0.35 + 0.3 * Math.abs(2 * v - 1), 0.25 + 0.4 * t), () => PT, quieto, p => [x0, p[1], pz]);
      for (let i = 0; i < 2; i++) for (let j = 0; j < 8; j++) { const a = (j + 0.5 * i) / 8 * TAU, n = [Math.cos(a), 0.1, Math.sin(a)], r = gr * (1.05 + 0.55 * i); pluma([x0 + n[0] * r, y1 + (y2 - y1) * (0.42 + 0.42 * i), pz + n[2] * r], n, [n[0] * 0.15, -1, n[2] * 0.15], gr * 2.1, gr * 1.3, PLUMON, 0.16, quieto, PT); }
      for (const [an, k] of [[-0.50, 0.92], [0.02, 1.08], [0.55, 0.92], [Math.PI - 0.25 * s, 0.75]]) {
        const sx = Math.sin(an) * (Math.abs(an) > 2 ? 1 : s), cxz = Math.cos(an), L = dl * k, via = t => [x0 + sx * L * Math.sin(Math.min(1.6, t * 1.45)) , y1 * 0.9 + gr * 0.22 * Math.sin(t * 2.4) - L * 0.50 * Math.max(0, t) ** 2.1, pz + cxz * (gr * 0.35 + L * Math.sin(Math.min(1.6, t * 1.45)))];
        const tubo = (t0, t1, r0, r1, n1, uv) => piel((t, v) => { const tt = lerp(t0, t1, t), p = via(tt), d = norma(mas(via(tt + 0.02), via(tt - 0.02), -1)), lat = norma(cruz([0, 1, 0.001], d)), up = cruz(d, lat), a = v * TAU, r = lerp(r0, r1, t) * (1 + (uv ? 0.14 * Math.sin(t * 15) : 0)); return mas(mas(p, lat, Math.cos(a) * r), up, Math.sin(a) * r); }, n1, 6, uv || (() => parche(4, 0.5, 0.5)), () => PT, quieto, p => { let m = 9, b = p; for (let i = 0; i <= 8; i++) { const c = via(lerp(t0, t1, i / 8)), d = Math.hypot(...mas(c, p, -1)); if (d < m) { m = d; b = c; } } return b; });
        tubo(0, 1, gr * 0.60, gr * 0.42, 5, (t, v) => parche(1, v, t)); tubo(0.97, 1.50, gr * 0.30, gr * 0.03, 3);
      }
    }
  }
}
