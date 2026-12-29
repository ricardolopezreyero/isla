// RLR · Isla La Encantada — Ricardo López Reyero
// Por dónde se camina para ir de un lugar a otro: une las calles y senderos del plano en una sola red y busca el
// trayecto más corto. Es lógica pura (sin pantalla), la usa compania.js para los paseos y se prueba con
// herramientas/pruebas/paseos.cjs. Puntos en coordenadas de mapa: [e, n].
const TRAMO = 9;                                // metros entre nudos de la red
const CRUCE = 13;                               // dos calles a menos de esto se cruzan
/** Hasta cuántos metros de la calle más cercana puede quedar un lugar para llegar a pie. */
export const A_PIE = 140;
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);

/** `caminos`: [{ pts: [[e, n], …] }]. Devuelve la red: nudos y sus vecinos con la distancia. */
export function redDe(caminos) {
  const P = [], vecinos = [], de = [], celdas = new Map(), CEL = 24, llave = (i, j) => i * 100003 + j;
  const une = (a, b, d) => { vecinos[a].push(b, d); vecinos[b].push(a, d); };
  const nudo = (p, c) => { const k = P.length; P.push(p); vecinos.push([]); de.push(c); const q = llave(Math.floor(p[0] / CEL), Math.floor(p[1] / CEL)); if (!celdas.has(q)) celdas.set(q, []); celdas.get(q).push(k); return k; };
  caminos.forEach((c, ic) => {
    let ant = -1;
    for (let i = 0; i < c.pts.length - 1; i++) {
      const a = c.pts[i], b = c.pts[i + 1], l = dist(a, b), n = Math.max(1, Math.round(l / TRAMO));
      for (let j = i ? 1 : 0; j <= n; j++) { const t = j / n, k = nudo([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], ic); if (ant >= 0) une(ant, k, dist(P[ant], P[k])); ant = k; }
    }
  });
  // cruces: cada nudo con el más cercano de cada una de las otras calles que pasan a su lado
  for (let k = 0; k < P.length; k++) {
    const i = Math.floor(P[k][0] / CEL), j = Math.floor(P[k][1] / CEL), mejor = new Map();
    for (let x = i - 1; x <= i + 1; x++) for (let y = j - 1; y <= j + 1; y++) for (const q of celdas.get(llave(x, y)) || []) {
      if (de[q] === de[k]) continue; const d = dist(P[k], P[q]); if (d < CRUCE && !(mejor.get(de[q])?.[1] <= d)) mejor.set(de[q], [q, d]);
    }
    for (const [q, d] of mejor.values()) une(k, q, d);
  }
  // lo que quedó suelto se une por donde está más cerca (una calle que termina a unos pasos de otra)
  for (;;) {
    const isla = new Int32Array(P.length).fill(-1); let n = 0;
    for (let k = 0; k < P.length; k++) if (isla[k] < 0) { const cola = [k]; isla[k] = n; while (cola.length) { const a = cola.pop(), V = vecinos[a]; for (let i = 0; i < V.length; i += 2) if (isla[V[i]] < 0) { isla[V[i]] = n; cola.push(V[i]); } } n++; }
    if (n < 2) break;
    let m = null, dm = 1e9;
    for (let a = 0; a < P.length; a++) if (isla[a] === n - 1) for (let b = 0; b < P.length; b++) if (isla[b] !== n - 1) { const d = dist(P[a], P[b]); if (d < dm) { dm = d; m = [a, b]; } }
    une(m[0], m[1], dm * 1.3);
  }
  return { P, vecinos };
}

/** Nudo más cercano a un punto. */
export function nudoCerca(red, p) { let k = 0, dm = 1e18; for (let i = 0; i < red.P.length; i++) { const d = (red.P[i][0] - p[0]) ** 2 + (red.P[i][1] - p[1]) ** 2; if (d < dm) { dm = d; k = i; } } return k; }

/** Trayecto de `a` a `b` por las calles: { pts, largo }. Si están juntos, va directo. */
export function trayecto(red, a, b) {
  const directo = dist(a, b), i0 = nudoCerca(red, a), i1 = nudoCerca(red, b);
  if (directo < 40 || directo < dist(a, red.P[i0]) + dist(b, red.P[i1])) return { pts: [a, b], largo: directo };
  const n = red.P.length, D = new Float64Array(n).fill(1e18), de = new Int32Array(n).fill(-1), M = [[0, i0]]; D[i0] = 0;
  const sube = i => { while (i) { const p = (i - 1) >> 1; if (M[p][0] <= M[i][0]) break; [M[p], M[i]] = [M[i], M[p]]; i = p; } };
  const saca = () => { const r = M[0], u = M.pop(); if (M.length) { M[0] = u; for (let i = 0; ;) { let k = 2 * i + 1; if (k >= M.length) break; if (k + 1 < M.length && M[k + 1][0] < M[k][0]) k++; if (M[k][0] >= M[i][0]) break; [M[k], M[i]] = [M[i], M[k]]; i = k; } } return r; };
  while (M.length) {
    const [d, k] = saca(); if (k === i1) break; if (d > D[k]) continue;
    const V = red.vecinos[k]; for (let i = 0; i < V.length; i += 2) { const q = V[i], x = d + V[i + 1]; if (x < D[q]) { D[q] = x; de[q] = k; M.push([x, q]); sube(M.length - 1); } }
  }
  const pts = [b]; for (let k = i1; k >= 0; k = de[k]) pts.push(red.P[k]);
  pts.push(a); pts.reverse();
  // quien ya va a media calle no regresa al nudo de atrás
  if (pts.length > 3 && dist(a, pts[2]) < dist(pts[1], pts[2])) pts.splice(1, 1);
  return { pts, largo: largoDe(pts) };
}
export function largoDe(pts) { let l = 0; for (let i = 1; i < pts.length; i++) l += dist(pts[i - 1], pts[i]); return l; }
