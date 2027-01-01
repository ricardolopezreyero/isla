// RLR · Isla La Encantada — Ricardo López Reyero
// Por dónde caminar dentro de un edificio para llegar de un punto a otro sin atravesar muros ni muebles: una cuadrícula de 30 cm alrededor de
// la meta que se va tanteando con los mismos choques que siente el visitante. Piensa de a poquito (PASOS casillas por imagen),
// con memoria apartada una sola vez, y atiende un encargo a la vez. La usan las rondas del servicio (gente/capa_rondas.js).
// También busca al revés, desde el visitante hacia afuera: hasta donde está alguien del equipo, o hasta un rincón por donde pueda llegar sin aparecer
// de la nada (gente/capa_llamadas.js). Si el visitante está sentado, lo que tiene pegado (su silla, su mesa) no estorba.
//   s.explora(visitante, alguien.pos)      s.explora(visitante, null, { min, hacia, vale(x, y, z) })   → s.piensa() da los puntos de allá para acá
//   const s = creaSenda(mundo); s.pide(desde, meta) → s.piensa() cada cuadro hasta que devuelva la lista de puntos [x, y, z, x, y, z…] o null si no hay por dónde
const _RLR = 'Ricardo López Reyero', N = 128, CELDA = 0.3, PASOS = 12, TOPE = 2600, RADIO = 0.24, CERCA = 2.2, PEGADO = 1.5, MAR = -0.35;

export function creaSenda(mundo) {
  const g = new Float32Array(N * N), f = new Float32Array(N * N), alto = new Float32Array(N * N), de = new Int32Array(N * N), hecho = new Uint8Array(N * N), abierta = new Int32Array(N * N);
  let n = 0, x0 = 0, z0 = 0, mx = 0, mz = 0, my = 0, vistos = 0, mejor = 0, dMejor = 0, activa = false, fuera = null;
  const X = k => x0 + (k / N | 0) * CELDA, Z = k => z0 + (k % N) * CELDA, falta = k => Math.hypot(X(k) - mx, Z(k) - mz);
  const suelo = (x, z, y) => mundo.jugador._suelo(x, z, y + 0.55);
  /** ¿Cabe una persona ahí parada? */
  function libre(x, y, z) { const c = mundo.colisiones.empuja(x, y, z, RADIO, 1.7); return Math.abs(c.x - x) + Math.abs(c.z - z) < 0.09; }
  function llega(k, desde, costo, y) { g[k] = costo; de[k] = desde; alto[k] = y; f[k] = costo + falta(k) * 1.15; if (hecho[k] !== 1) { hecho[k] = 1; abierta[n++] = k; } const d = falta(k) + Math.abs(y - my) * 2; if (d < dMejor) { dMejor = d; mejor = k; } }
  /** De allá para acá, y sólo hasta donde se cabe de pie: lo último (la silla del visitante) ya no se camina. */
  function alReves(p) { const r = []; for (let i = p.length / 3 - 1; i >= 0; i--) { if (r.length && !libre(p[i * 3], p[i * 3 + 1], p[i * 3 + 2])) break; r.push(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]); } return r; }
  function traza(corta = false) {
    const l = []; for (let k = mejor; k >= 0; k = de[k]) l.push(k); l.reverse(); const p = [];
    for (let i = 0; i < l.length;) {                                  // se quitan los escalones de la cuadrícula: de cada punto, al más lejano que se alcanza derecho
      p.push(X(l[i]), alto[l[i]], Z(l[i])); if (i === l.length - 1) break; let s = Math.min(l.length - 1 - i, 12); while (s > 1 && !derecho(l[i], l[i + s])) s >>= 1; i += Math.max(1, s);
    }
    if (!corta && falta(mejor) < 0.45) p.push(mx, alto[mejor], mz);             // el último pasito, a la meta exacta
    return p;
  }
  function derecho(a, b) { const d = Math.hypot(X(b) - X(a), Z(b) - Z(a)), m = Math.ceil(d / 0.22); let y = alto[a]; for (let i = 1; i < m; i++) { const t = i / m, x = X(a) + (X(b) - X(a)) * t, z = Z(a) + (Z(b) - Z(a)) * t, h = suelo(x, z, y); if (Math.abs(h - y) > 0.4 || !libre(x, h, z)) return false; y = h; } return true; }
  return {
    get ocupada() { return activa; },
    /** Del visitante hacia afuera. Con `hasta`, el camino entre los dos; sin él, hasta un punto a `min` metros caminando que cumpla `vale` (de preferencia rumbo a `hacia`). */
    explora(desde, hasta = null, { min = 10, hacia = null, vale = null } = {}) {
      const m = hasta || hacia || desde; mx = m.x; mz = m.z; my = hasta ? hasta.y : desde.y; x0 = desde.x - N / 2 * CELDA; z0 = desde.z - N / 2 * CELDA; hecho.fill(0); n = vistos = 0; dMejor = 1e9; activa = true;
      fuera = { x: desde.x, z: desde.z, meta: !!hasta, min, vale, k: -1, g: 0 }; if (hasta && (Math.abs(mx - desde.x) > 17 || Math.abs(mz - desde.z) > 17)) { activa = false; return false; }
      llega(N / 2 * N + N / 2, -1, 0, suelo(desde.x, desde.z, desde.y)); return true;
    },
    pide(desde, meta) {
      mx = meta.x; mz = meta.z; my = desde.y; x0 = mx - N / 2 * CELDA; z0 = mz - N / 2 * CELDA; hecho.fill(0); n = vistos = 0; dMejor = 1e9; activa = true; fuera = null;
      const i = Math.round((desde.x - x0) / CELDA), j = Math.round((desde.z - z0) / CELDA); if (i < 1 || j < 1 || i > N - 2 || j > N - 2) { activa = false; return false; }
      llega(i * N + j, -1, 0, desde.y); return true;
    },
    /** undefined = sigo pensando · null = no hay por dónde · lista = ya */
    piensa() {
      if (!activa) return null;
      for (let q = 0; q < PASOS; q++) {
        let a = -1, fm = 1e9; for (let i = 0; i < n; i++) if (f[abierta[i]] < fm) { fm = f[abierta[i]]; a = i; }
        const fin = a < 0 || vistos++ > TOPE, k = fin ? mejor : abierta[a];
        if (fuera && !fuera.meta) {                                     // busca un rincón: el primero que quede lejos y no se vea; si no hay, el más lejano
          const buena = !fin && g[k] >= fuera.min * 0.4 && (!fuera.vale || fuera.vale(X(k), alto[k], Z(k))); if (!fin && g[k] + (buena ? 100 : 0) > fuera.g) { fuera.g = g[k] + (buena ? 100 : 0); fuera.k = k; }
          if (fin || (buena && g[k] >= fuera.min)) { activa = false; mejor = fin ? fuera.k : k; return mejor >= 0 && g[mejor] > 2 ? alReves(traza(true)) : null; }
        } else if (fin || falta(k) < CELDA * 0.8) { activa = false; if (!fin) mejor = k; if (fuera) return falta(mejor) < 0.9 && Math.abs(alto[mejor] - my) < 0.8 ? alReves(traza()) : null; return falta(mejor) < CERCA ? traza() : null; }
        abierta[a] = abierta[--n]; hecho[k] = 2; const i = k / N | 0, j = k % N;
        for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) {
          if (!u && !v) continue; const ii = i + u, jj = j + v; if (ii < 1 || jj < 1 || ii > N - 2 || jj > N - 2) continue; const m = ii * N + jj; if (hecho[m] >= 2) continue;
          const costo = g[k] + (u && v ? 1.414 : 1) * CELDA; if (hecho[m] === 1) { if (costo < g[m]) { g[m] = costo; de[m] = k; f[m] = costo + falta(m) * 1.15; } continue; }
          const x = X(m), z = Z(m), y = suelo(x, z, alto[k]); if (Math.abs(y - alto[k]) > 0.42 || (fuera && y < MAR)) continue; let c = costo; if (!libre(x, y, z)) { if (!fuera || Math.hypot(x - fuera.x, z - fuera.z) > PEGADO) { hecho[m] = 3; continue; } c += 1; }
          llega(m, k, c, y);
        }
      }
      return undefined;
    },
    olvida() { activa = false; },
  };
}
