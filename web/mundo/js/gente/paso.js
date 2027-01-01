// RLR · Isla La Encantada — Ricardo López Reyero
// El paso de quien trabaja en la isla cuando alguien lo manda a algún lado: camina sin atravesar muros, y si algo estorba lo rodea por un lado y
// luego por el otro. Es uno solo para las rondas del servicio (capa_rondas.js) y para quien acude a tu llamada (capa_llamadas.js).
//   const P = creaPaso(mundo);   V = { o, puntos: [x, y, z, …] | null, i, antes: 1e9, quietoT: 0, lado: 1, paso? }
//   P.camina(V, x, z, dt, cerca) → true al llegar      P.sigue(V, dt, sentido) → recorre los puntos (1 de ida, −1 de regreso); true al terminar      P.voltea(o, x, z, dt)
const _RLR = 'Ricardo López Reyero';
export const PASO = 1.5, LLEGA = 0.24, JUSTO = 0.07;

export function creaPaso(mundo) {
  const suelo = (x, z, y) => mundo.jugador._suelo(x, z, y + 0.55);
  function gira(o, rumbo, k) { let g = rumbo - o.giro; g = Math.atan2(Math.sin(g), Math.cos(g)); o.giro += g * Math.min(1, k); }
  /** Un paso hacia (x, z). true = ya llegó. */
  function camina(V, x, z, dt, cerca = LLEGA) {
    const o = V.o, vel = V.paso || PASO; let dx = x - o.pos.x, dz = z - o.pos.z; const d = Math.hypot(dx, dz); if (d < cerca || (d < LLEGA && V.quietoT > 0.6)) { o.anda = false; return true; }
    if (d < V.antes - 0.05) { V.antes = d; V.quietoT = 0; } else if ((V.quietoT += dt) > 1.1) { V.rodea = 1.3; V.lado = -V.lado; V.quietoT = 0; V.antes = d; V.choques = (V.choques || 0) + 1; }
    dx /= d; dz /= d; if (V.rodea > 0) { V.rodea -= dt; const l = V.lado, vx = dx * 0.25 - dz * l, vz = dz * 0.25 + dx * l; dx = vx; dz = vz; }
    const paso = Math.min(d, vel * dt), c = mundo.colisiones.empuja(o.pos.x + dx * paso, o.pos.y, o.pos.z + dz * paso, 0.28, 1.7), y = suelo(c.x, c.z, o.pos.y);
    o.anda = true; o.vel += (vel - o.vel) * Math.min(1, dt * 4); o.pos.x = c.x; o.pos.z = c.z; o.pos.y += (y - o.pos.y) * Math.min(1, dt * 12);
    gira(o, Math.atan2(dx, dz), dt * 7); return false;
  }
  /** Sigue los puntos que dio senda.js; `sentido` −1 = de regreso. true = ya llegó. */
  function sigue(V, dt, sentido) {
    const p = V.puntos, n = p.length / 3; if (V.i < 0 || V.i >= n) return true; const k = V.i * 3;
    if (camina(V, p[k], p[k + 2], dt, sentido > 0 && V.i === n - 1 ? JUSTO : LLEGA)) { V.i += sentido; V.antes = 1e9; V.quietoT = 0; if (V.i < 0 || V.i >= n) return true; V.o.anda = true; } return false;
  }
  return { camina, sigue, suelo, voltea: (o, x, z, dt) => gira(o, Math.atan2(x - o.pos.x, z - o.pos.z), dt * 9) };
}
