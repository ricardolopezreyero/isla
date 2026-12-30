// RLR · Isla La Encantada — Ricardo López Reyero
// Por dónde pasar: un camino corto que rodea barras, mesas y muros y encuentra las puertas (de un mesero a una mesa, no de un edificio a otro; para eso, rutas.js).
//   const a = creaAtajo(mundo)
//   a.busca(desde, hacia, listo)   → listo(puntos | null): los puntos son [x, z, x, z…] hasta quedar a la mano de `hacia`. Uno a la vez: si está ocupado devuelve false
//   a.actualiza()                  → cada cuadro. Mira unos cuantos cuadritos del piso por vez, así que buscar no se nota (cerca de 1 a 3 segundos)
// Cómo: una cuadrícula de 40 cm con `hacia` en el centro. Un cuadrito sirve si ahí cabe una persona de pie y el piso no brinca más de un escalón.
const LADO = 60, PASO = 0.4, MEDIO = LADO / 2, N = LADO * LADO, POR_CUADRO = 4, TOPE = 1100;
const GORDO = 0.23, ESCALON = 0.36, CERCA = 0.80, A_LA_MANO = 1.30;                // metros: cuerpo, escalón, ya junto, a un brazo (del otro lado de la barra)
const VX = [1, -1, 0, 0, 1, 1, -1, -1], VZ = [0, 0, 1, -1, 1, -1, 1, -1];

export function creaAtajo(mundo) {
  const costo = new Float32Array(N), total = new Float32Array(N), alto = new Float32Array(N), de = new Int32Array(N), va = new Uint8Array(N), monton = new Int32Array(N * 4);      // va: 0 sin ver, 1 en espera, 2 visto, 3 no cabe
  let n = 0, ox = 0, oz = 0, hx = 0, hy = 0, hz = 0, listo = null, vistos = 0, mejor = -1, dMejor = 1e9;
  const X = i => ox + ((i % LADO) - MEDIO) * PASO, Z = i => oz + ((i / LADO | 0) - MEDIO) * PASO, lejos = i => Math.hypot(X(i) - hx, Z(i) - hz);
  const suelo = (x, z, y) => mundo.jugador._suelo(x, z, y);
  function mete(i) { if (n >= monton.length) return; let k = n++; while (k > 0) { const p = (k - 1) >> 1; if (total[monton[p]] <= total[i]) break; monton[k] = monton[p]; k = p; } monton[k] = i; }
  function saca() {
    const r = monton[0], u = monton[--n]; let k = 0;
    for (;;) { let h = k * 2 + 1; if (h >= n) break; if (h + 1 < n && total[monton[h + 1]] < total[monton[h]]) h++; if (total[monton[h]] >= total[u]) break; monton[k] = monton[h]; k = h; }
    monton[k] = u; return r;
  }
  function cabe(i, y) {
    const x = X(i), z = Z(i), p = suelo(x, z, y + ESCALON); if (Math.abs(p - y) > ESCALON) return false;
    const c = mundo.colisiones.empuja(x, p, z, GORDO, 1.7); if (Math.abs(c.x - x) + Math.abs(c.z - z) > 0.05) return false; alto[i] = p; return true;
  }
  function acaba(i) {
    const f = listo; listo = null; if (i < 0) return f(null);
    const l = []; for (let k = i; k >= 0; k = de[k]) l.push(k); l.reverse();
    const pts = []; for (let k = 0; k < l.length; k++) { if (k && k < l.length - 1 && l[k] - l[k - 1] === l[k + 1] - l[k]) continue; pts.push(X(l[k]), Z(l[k])); }          // sólo las esquinas
    f(pts);
  }
  return {
    get ocupado() { return !!listo; },
    busca(desde, hacia, fin) {
      if (listo) return false; ox = hx = hacia.x; oz = hz = hacia.z; hy = desde.y;
      const c = Math.round((desde.x - ox) / PASO) + MEDIO, f = Math.round((desde.z - oz) / PASO) + MEDIO; if (c < 1 || f < 1 || c > LADO - 2 || f > LADO - 2) { fin(null); return true; }
      va.fill(0); n = 0; vistos = 0; mejor = -1; dMejor = 1e9; listo = fin; const i = f * LADO + c; costo[i] = 0; total[i] = lejos(i); alto[i] = hy; de[i] = -1; va[i] = 1; mete(i); return true;
    },
    olvida() { listo = null; },
    actualiza() {
      if (!listo) return;
      for (let q = 0; q < POR_CUADRO; q++) {
        if (!n || vistos >= TOPE) { acaba(dMejor <= A_LA_MANO ? mejor : -1); return; }
        const i = saca(); if (va[i] === 2) { q--; continue; } va[i] = 2; vistos++;
        const d = lejos(i); if (d < dMejor) { dMejor = d; mejor = i; } if (d <= CERCA) { acaba(i); return; }
        const c = i % LADO, f = i / LADO | 0;
        for (let k = 0; k < 8; k++) {
          const cx = c + VX[k], fz = f + VZ[k]; if (cx < 0 || fz < 0 || cx >= LADO || fz >= LADO) continue;
          const j = fz * LADO + cx; if (va[j] >= 2) continue; if (k > 3 && (va[f * LADO + cx] === 3 || va[fz * LADO + c] === 3)) continue;                // en diagonal no se corta una esquina
          const g = costo[i] + (k > 3 ? PASO * 1.414 : PASO); if (va[j] === 1) { if (g < costo[j]) { costo[j] = g; de[j] = i; total[j] = g + lejos(j); mete(j); } continue; }
          if (!cabe(j, alto[i])) { va[j] = 3; continue; } va[j] = 1; costo[j] = g; de[j] = i; total[j] = g + lejos(j); mete(j);
        }
      }
    },
  };
}
