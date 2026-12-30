// RLR · Isla La Encantada — Ricardo López Reyero
// Las ocho secciones de la isla para las mariposas: cada una tiene sus especies (campo `z` de data/mariposas.json) y al caminar van cambiando.
// No hay raya: cada lugar pertenece un poco a cada sección y en la frontera se mezclan. Para mover una frontera, aquí están los metros.
//   const S = secciones(H, D);   S.en(x, z)  → la que manda ahí   ·   S.sortea(x, z, azar) → una, según cuánto pesa cada una   ·   S.pesos(x, z)
export const SECCIONES = { selva: 'la selva', volcan: 'el volcán', hotel: 'los jardines del hotel', villas: 'los jardines de las villas', playa: 'la playa', manglar: 'el manglar', marina: 'la marina', seco: 'el campo abierto' };
const Z = Object.keys(SECCIONES), N = Z.length, PASO = 32, lim = (x, a, b) => Math.min(b, Math.max(a, x)), suave = (a, b, x) => { const t = lim((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
/** Alrededor de qué mandan, hasta cuántos metros enteras y a cuántos se acaban. */
const ALREDEDOR = [['marina', 1.8, 100, 190, ['marina', 'club_nautico']], ['hotel', 1.5, 70, 135, ['lobby', 'alberca', 'suite', 'ala', 'spa', 'cabina_spa', 'tienda', 'club_playa']], ['villas', 1.5, 55, 110, ['villa', 'staff']], ['seco', 1.6, 120, 230, ['horizonte', 'restaurante']]];

export function secciones(H, D) {
  const n = Math.ceil(2 * H.media / PASO) + 1, W = new Float32Array(n * n * N), en = k => k * PASO - H.media;
  const sello = (x, z, zona, peso, r0, r1) => { const k = Z.indexOf(zona), a = Math.ceil(r1 / PASO), ci = Math.round((x + H.media) / PASO), cj = Math.round((z + H.media) / PASO); for (let j = Math.max(0, cj - a); j <= Math.min(n - 1, cj + a); j++) for (let i = Math.max(0, ci - a); i <= Math.min(n - 1, ci + a); i++) { const p = peso * (1 - suave(r0, r1, Math.hypot(en(i) - x, en(j) - z))), o = (j * n + i) * N + k; if (p > W[o]) W[o] = p; } };
  for (const [zona, peso, r0, r1, tipos] of ALREDEDOR) for (const p of D.piezas) if (tipos.includes(p.tipo)) sello(p.e, -p.n, zona, peso, r0, r1);
  if (H.enj) { const visto = new Set(); for (let i = 0; i < H.enj.fijas; i++) { if (!/^mangle/.test(H.enj.formas[H.enj.f[i]].nombre)) continue; const x = H.enj.x[i], z = H.enj.z[i], k = Math.round(x / 24) * 4096 + Math.round(z / 24); if (visto.has(k)) continue; visto.add(k); sello(x, z, 'manglar', 1.7, 35, 95); } }
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const x = en(i), z = en(j), h = H.suelo(x, z), o = (j * n + i) * N; if (h < -1.5) { for (let k = 0; k < N; k++) W[o + k] *= 0.4; continue; } const ar = H.arena(x, z), sv = H.selva(x, z), ja = H.jardin(x, z), ro = H.roca(x, z);
    W[o + 4] += 1.5 * suave(0.05, 0.35, ar); W[o + 1] += 1.6 * suave(95, 140, h); W[o] += 0.25 + 0.75 * suave(0.15, 0.5, sv); if (h > 0.3 && ar < 0.1 && ro < 0.5 && sv < 0.25 && ja < 0.25) W[o + 7] += 0.9;
  }
  for (let v = 0; v < 2; v++) { const A = W.slice(); for (let j = 1; j < n - 1; j++) for (let i = 1; i < n - 1; i++) for (let k = 0; k < N; k++) { let s = 0; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) s += A[((j + b) * n + i + a) * N + k] * (a && b ? 1 : a || b ? 2 : 4); W[(j * n + i) * N + k] = s / 16; } }      // la frontera se difumina unos cincuenta metros
  const P = new Float32Array(N), pesos = (x, z) => {
    const fx = lim((x + H.media) / PASO, 0, n - 1.001), fz = lim((z + H.media) / PASO, 0, n - 1.001), i = fx | 0, j = fz | 0, a = fx - i, b = fz - j, o = (j * n + i) * N; let s = 0;
    for (let k = 0; k < N; k++) { const v = (W[o + k] * (1 - a) + W[o + N + k] * a) * (1 - b) + (W[o + n * N + k] * (1 - a) + W[o + (n + 1) * N + k] * a) * b; s += P[k] = v * v * v; } if (s > 0) for (let k = 0; k < N; k++) P[k] /= s; else P[4] = 1; return P;
  };
  return {
    nombres: Z, pesos,
    en(x, z) { pesos(x, z); let m = 0; for (let k = 1; k < N; k++) if (P[k] > P[m]) m = k; return Z[m]; },
    /** La que sigue en peso, si de verdad pesa: la frontera hacia la que vas. */
    vecina(x, z) { pesos(x, z); let m = 0, s = -1; for (let k = 1; k < N; k++) if (P[k] > P[m]) m = k; for (let k = 0; k < N; k++) if (k !== m && P[k] > 0.06 && (s < 0 || P[k] > P[s])) s = k; return s < 0 ? null : Z[s]; },
    sortea(x, z, u) { pesos(x, z); for (let k = 0; k < N; k++) if ((u -= P[k]) <= 0) return Z[k]; return Z[0]; },
  };
}
