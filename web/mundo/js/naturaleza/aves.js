// RLR · Isla La Encantada — Ricardo López Reyero
// Las aves del cielo: diez especies, cada una con su formación, su altura, su ruta y su manera de batir las alas (campo `vuelo` de data/aves.json).
// A qué hora sale cada quien lo dice calendario.js, y nadie más: aquí sólo se vuela. A las 15:33 están todas arriba.
// También las que se quedan en tierra: garzas pescando en la orilla y las que descansan en su rama (de noche, dormidas).
import * as THREE from 'three';
import { sorteo } from '../nucleo/sorteo.js';
import { DE_SIEMPRE, DE_LAS_TRES_TREINTA_Y_TRES, cuantas, enRato, enLaHora, despiertas, horaGrande } from './calendario.js';
import { dado } from './habitat.js';

const TAU = Math.PI * 2, lim = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, suave = (a, b, x) => { const t = lim((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, vuelta = a => ((a + Math.PI) % TAU + TAU) % TAU - Math.PI;
const TALLA = { golondrina: 1.35, loro: 1.15, tucan: 1.15, gaviota: 1.1 };                 // las chicas, un pelo más grandes; y todas crecen un poco con la distancia (en `vuela`): allá arriba se pierden
/** Lugar de cada quien en su parvada: metros [hacia atrás, al lado, hacia arriba]. s: separación. */
const FORMACION = {
  fila: (i, n, s) => [i * s * 1.15, 0.25 * s * Math.sin(i * 2.1), i * 0.10],
  ve: (i, n, s) => { const k = Math.ceil(i / 2); return [k * s, (i % 2 ? 1 : -1) * k * s * 0.85, k * 0.12]; },
  parejas: (i, n, s, r) => [Math.floor(i / 2) * s * 3.2 + r() * s, (i % 2 ? 0.55 : -0.55) * s + (r() - 0.5) * s * 3 * (Math.floor(i / 2) % 3), (r() - 0.5) * s * 1.2],
  hilera: (i, n, s, r) => [i * s * 2.6 + r() * s * 1.5, (r() - 0.5) * s * 1.6, (r() - 0.5) * s],
  nube: (i, n, s, r) => [(r() - 0.5) * Math.sqrt(n) * s * 1.7, (r() - 0.5) * Math.sqrt(n) * s * 1.3, (r() - 0.5) * s * 1.6],
  suelta: (i, n, s, r) => [i / n * 400 + r() * 30, (r() - 0.5) * 60, (r() - 0.5) * 26],
  enjambre: (i, n, s, r) => [i / n * 300 + r() * 20, (r() - 0.5) * 36, (r() - 0.5) * 10],
};

export function aves(mundo, H, V, k) {
  const { suelo, costa, NC, costaCerca, puntoCosta } = H, ojo = mundo.camara.position, R = sorteo(911), grupos = [], P = new THREE.Vector3(), P2 = new THREE.Vector3(), frente = new THREE.Vector3();
  const nuevo = (esp, n, ruta, alto, radio, pausa, forma, lectura) => {
    const e = V.esp.get(esp), sep = e.ala.sec.at(-1)[0] * 2.3 * (TALLA[esp] || 1), g = { esp, e, ruta, alto, radio, pausa, forma, lectura, voz: e.voz, id: `${esp}${grupos.length}`, pos: new THREE.Vector3(0, -999, 0), vuela: false, m: [], cx: 0, cz: 0, ang: R() * TAU, sent: R() < 0.5 ? 1 : -1, activo: false, espera: pausa * R() * 0.6, u: 0, y: null, a: new THREE.Vector3(), b: new THREE.Vector3(), fi: R() * 9, kc: 0, fin: 0, fuera: 0, ant: false, lejos: true };
    for (let i = 0; i < n; i++) { const [atras, lado, sube] = FORMACION[forma](i, n, sep, R); g.m.push({ i, atras: ruta === 'gira' && (forma === 'suelta' || forma === 'enjambre') ? atras / (forma === 'suelta' ? 400 : 300) * TAU * radio : atras, lado, sube, x: 0, y: 0, z: 0, yaw: 0, alab: 0, cab: 0, fase: R() * TAU, amp: 0, f: 0.9 + R() * 0.2, k: (0.93 + R() * 0.14) * (TALLA[esp] || 1), az: R(), nuevo: true, p: 0 }); }
    grupos.push(g); return g;
  };
  for (const [e, n, ratos, ruta, alto, pausa, forma] of DE_SIEMPRE) nuevo(e, cuantas(n, k), ruta, alto, { fragata: 80, gaviota: 38, golondrina: 34, aguila: 120 }[e] || 60, pausa, forma, h => enRato(ratos, h));
  for (const [e, n, antes, despues, radio, alto, forma, delante, lado] of DE_LAS_TRES_TREINTA_Y_TRES) { const m = cuantas(n, k); Object.assign(nuevo(e, m, 'gira', alto, radio, 0, forma, (h, i) => enLaHora(antes, despues, i, m, h)), { delante, aun: lado * Math.PI / 180 }); }

  let enAire = 0, dormidas = 0, ax = 0, az = 0; const cuenta = {};
  /** El centro de la parvada en este cuadro; false si todavía descansa. */
  function camino(g, dt, t, kc, dCosta, grande) {
    const vel = g.e.vuelo[0], cerca = g.ruta === 'costa' && dCosta > 620 ? 'cruza' : g.ruta;
    if (g.ruta === 'gira') {
      let ox = ojo.x, oz = ojo.z; if (g.delante) { const an = Math.atan2(frente.x, frente.z) - g.aun; ox += Math.sin(an) * g.delante; oz += Math.cos(an) * g.delante; g.meta = an; }                 // las de la hora grande dan su vuelta delante de quien mira, cada una a su distancia
      if (!g.activo || (ox - g.cx) ** 2 + (oz - g.cz) ** 2 > 640000) { g.cx = ox; g.cz = oz; g.ori = g.meta || 0; g.activo = true; for (const m of g.m) m.nuevo = true; }
      // La vuelta te sigue sin prisa: si volteas o caminas, las aves se van arrimando, nunca brincan
      const dx = ox - g.cx, dz = oz - g.cz, paso = Math.min(dt * 0.12, dt * (5 / (Math.hypot(dx, dz) + 1e-6) + 0.03)); g.cx += dx * paso; g.cz += dz * paso; if (g.delante) g.ori += lim(vuelta(g.meta - g.ori), -dt * 0.12, dt * 0.12);
      g.ang += g.sent * vel * (g.delante ? 0.72 : 1) / g.radio * dt; return true;
    }
    if (!g.activo) {
      g.espera -= dt * (grande > 0.3 ? 50 : 1); if (g.espera > 0) return false; g.tipo = cerca; for (const m of g.m) m.nuevo = true;
      if (cerca === 'costa') { g.dir = R() < 0.5 ? 1 : -1; const paso = costa[kc].r * TAU / NC, tr = 420 / paso; g.kc = kc - g.dir * tr; g.fin = kc + g.dir * tr; g.fuera = 26 + R() * 50; }
      else { const an = R() * TAU, lat = (R() - 0.5) * 150, L = 820, dx = Math.sin(an), dz = Math.cos(an), mx = ojo.x + dz * lat, mz = ojo.z - dx * lat; g.a.set(mx - dx * L / 2, 0, mz - dz * L / 2); g.b.set(mx + dx * L / 2, 0, mz + dz * L / 2); g.largo = L; g.u = 0; g.fi = R() * 9; g.y = null; }
      g.activo = true;
    }
    if (g.tipo === 'costa') { const a = costa[((Math.round(g.kc) % NC) + NC) % NC]; g.paso = a.r * TAU / NC; g.kc += g.dir * dt * vel / g.paso; if ((g.fin - g.kc) * g.dir < 0) { g.activo = false; g.espera = grande > 0.3 ? 0 : g.pausa * (0.6 + R() * 0.9); return grande > 0.3 ? camino(g, 0, t, kc, dCosta, grande) : false; } }
    else { g.u += vel * dt / g.largo; if (g.u > 1.04) { g.activo = false; g.espera = grande > 0.3 ? 0 : g.pausa * (0.6 + R() * 0.9); return grande > 0.3 ? camino(g, 0, t, kc, dCosta, grande) : false; } }
    return true;
  }
  /** Dónde va un ave a `atras` metros de la punta y `lado` metros a un costado. */
  function punto(g, atras, lado, t, m, v) {
    if (g.ruta === 'gira') { const a = g.ang - g.sent * atras / g.radio, vivo = g.forma === 'enjambre' ? 1 : g.forma === 'suelta' ? 0.4 : 0, r = g.radio * (1 + 0.20 * Math.sin(a * 2 + g.fi) + 0.09 * Math.sin(a * 3 + g.fi * 2)) + lado + vivo * 14 * Math.sin(t * 0.55 * m.f + m.az * 40); if (g.delante) { const x = Math.cos(a) * r, y = Math.sin(a) * r * 0.55, s = Math.sin(g.ori), c = Math.cos(g.ori); return v.set(g.cx + x * c + y * s, g.alto * (1 + 0.16 * Math.sin(a * 2 + g.fi)) + vivo * 0.35 * g.alto * Math.sin(t * 0.8 * m.f + m.az * 60), g.cz - x * s + y * c); } return v.set(g.cx + Math.cos(a) * r, g.alto + 0.10 * g.alto * Math.sin(a * 2 + g.fi) + vivo * 0.35 * g.alto * Math.sin(t * 0.8 * m.f + m.az * 60), g.cz + Math.sin(a) * r); }
    if (g.tipo === 'costa') { puntoCosta(g.kc - g.dir * atras / g.paso, g.fuera + lado, v); v.y = g.alto; return v; }
    const u = g.u - atras / g.largo, dx = (g.b.x - g.a.x) / g.largo, dz = (g.b.z - g.a.z) / g.largo, s = Math.sin(u * TAU + g.fi) * 34 + lado; return v.set(lerp(g.a.x, g.b.x, u) + dz * s, g.alto, lerp(g.a.z, g.b.z, u) - dx * s);
  }
  function vuela(g, dt, t, h, kc, dCosta, grande) {
    const [vel, hz, amp, bate, planea] = g.e.vuelo, uno = g.lectura.length === 1, p0 = uno ? g.lectura(h) : 0; if (uno && p0 <= 0) { g.vuela = false; g.activo = false; g.espera = Math.min(g.espera, g.pausa * 0.3); g.pos.y = -999; return; }
    if (!uno) { let alguna = false; for (const m of g.m) { m.p = g.lectura(h, m.i); if (m.p > 0) alguna = true; } if (!alguna) { g.vuela = g.activo = false; g.pos.y = -999; return; } }
    if (!camino(g, dt, t, kc, dCosta, grande)) { g.vuela = false; g.pos.y = -999; return; }
    g.vuela = true; let base = -1e9; for (let q = 0; q < 3; q++) { punto(g, -30 + q * 30, 0, t, g.m[0], P); base = Math.max(base, suelo(P.x, P.z)); } base = Math.max(0, base); if (g.ruta === 'gira') base = Math.max(0, suelo(g.cx, g.cz) * 0.6 + base * 0.4); g.y = g.y === null || g.m[0].nuevo ? base : g.y + (base - g.y) * Math.min(1, dt * 0.35);
    let visto = false; const ciclo = bate + planea;
    for (const m of g.m) {
      const pr = uno ? p0 : m.p; if (pr <= 0.001) { m.nuevo = true; continue; } punto(g, m.atras, m.lado, t, m, P); const piso = Math.max(0, suelo(P.x, P.z)), copa = piso > 1.5 ? 8 : 2.5, y0 = piso + copa; let y = g.y + P.y + m.sube + 0.35 * Math.sin(t * 0.7 * m.f + m.az * 30) * (1 + g.alto * 0.02); if (y < piso + copa) y = piso + copa; y = lerp(y0, y, pr);                       // sube desde su percha, o baja a ella
      if (m.nuevo) { punto(g, m.atras - 1.5, m.lado, t, m, P2); m.yaw = Math.atan2(P2.x - P.x, P2.z - P.z); m.alab = m.cab = 0; m.nuevo = false; m.y = y; }
      else if (dt > 0) {
        const vx = P.x - m.x, vz = P.z - m.z, l = Math.hypot(vx, vz), giro = l > 1e-4 ? vuelta(Math.atan2(vx, vz) - m.yaw) : 0; m.yaw += giro * Math.min(1, dt * 6); y = m.y + (y - m.y) * Math.min(1, dt * 2.5); if (y < piso + 2) y = piso + 2;
        m.alab += (lim(-giro * Math.min(1, dt * 6) / Math.max(dt, 1e-3) * vel / 9.8, -0.85, 0.85) - m.alab) * Math.min(1, dt * 3); m.cab += (lim((y - m.y) / Math.max(l, 0.02), -0.6, 0.6) - m.cab) * Math.min(1, dt * 3);
      }
      const c = (t + (g.forma === 'fila' ? -m.i * 0.34 + 40 : m.az * ciclo * 3)) % ciclo, aletea = pr < 0.9 || m.cab > 0.14 || c < bate ? 1 : 0; m.amp += ((aletea ? amp : 0) - m.amp) * Math.min(1, dt * 3.5); m.fase += dt * TAU * hz * m.f; m.x = P.x; m.y = y; m.z = P.z;
      const chico = suave(0, 0.12, pr), quieta = 1 - m.amp / amp, diedro = { fragata: 0.06, aguila: 0.03, pelicano: 0.05, tucan: 0.0 }[g.esp] ?? 0.08, recoge = g.esp === 'tucan' || g.esp === 'golondrina' ? quieta * 0.35 : 0; V.pon(g.esp, m.x, y, m.z, m.yaw, m.cab * 0.8, m.alab, m.k * chico * (1 + 1.35 * suave(6, 82, Math.hypot(m.x - ojo.x, y - ojo.y, m.z - ojo.z))), m.fase, m.amp, recoge, diedro * quieta + 0.04);
      if (pr >= 0.5) { enAire++; cuenta[g.esp] = (cuenta[g.esp] || 0) + 1; } if (!visto) { visto = true; g.pos.set(m.x, y, m.z); }
    }
    if (!visto) g.pos.y = -999;
  }

  // ── En tierra: garzas en el agua baja de la orilla (siempre en el mismo sitio) y las que descansan en una rama ──
  const garzas = []; for (let q = 0; q < NC; q += 3) { if (dado(q, 71) > 0.16) continue; const a = costa[q]; let r = a.rr + 1; for (; r < a.rr + 14; r += 0.5) if (suelo(a.s * r, -a.c * r) < -0.12) break; const x = a.s * r, z = -a.c * r, h = suelo(x, z); if (h > -0.05 || h < -0.4 || H.roca(x, z) > 0.5) continue; garzas.push({ x, y: h, z, yaw: Math.atan2(a.s, -a.c) + (dado(q, 72) - 0.5) * 2.4, k: 0.9 + dado(q, 73) * 0.2, id: 'gar' + q, t: dado(q, 74) * 20, baja: 0 }); }
  const PERCHEROS = ['guacamaya', 'guacamaya', 'loro', 'loro', 'loro', 'tucan', 'tucan', 'loro', 'guacamaya', 'tucan', 'loro', 'golondrina'].slice(0, Math.max(5, Math.round(12 * k))).map((esp, i) => ({ esp, i, e: V.esp.get(esp), planta: -1, cual: 0, yaw: 0, cab: 0, meta: 0, t: R() * 5, par: 0, voz: V.esp.get(esp).voz, id: 'percha' + i, pos: new THREE.Vector3(0, -999, 0), az: R() })), arboles = [], N = new THREE.Vector3();
  function acomoda(v) {
    v.planta = -1; if (!arboles.length) return; for (let q = 0; q < 16; q++) { const p = arboles[Math.floor(R() * arboles.length)], j = Math.floor(R() * H.cuantos('ramas', p)); H.punto('ramas', p, j, 0, P, N); const d = Math.hypot(P.x - ojo.x, P.z - ojo.z), a = P.y - suelo(P.x, P.z); if (d < 14 || d > 62 || a < 3.2 || a > 11) continue; let choca = false; for (const o of PERCHEROS) if (o !== v && o.planta >= 0 && o.pos.distanceToSquared(P) < 0.36) choca = true; if (choca) continue; v.planta = p; v.cual = j; v.yaw = N.y + (R() < 0.5 ? 1 : -1) * Math.PI / 2 + (R() - 0.5) * 0.5; v.pos.copy(P); return; }
  }
  let espera = 0; const garzasCerca = [], lista = [];
  return {
    grupos, garzasCerca, percheros: PERCHEROS, cuenta: () => cuenta, get enAire() { return enAire; }, get dormidas() { return dormidas; },
    /** Los que cantan: las parvadas que vuelan y las que están en su rama, sólo de día. */
    emisores(L) { for (const g of grupos) if (g.vuela && g.voz && g.pos.y > -900) L.push(g); for (const v of PERCHEROS) if (v.planta >= 0 && !v.duerme && v.esp !== 'golondrina') L.push(v); return L; },
    /** Que pasen ya todas las que descansan (pruebas). */
    llama() { for (const g of grupos) g.espera = 0; },
    actualiza(dt, t, h, noche) {
      mundo.camara.getWorldDirection(frente); frente.y = 0; frente.normalize(); enAire = 0; dormidas = 0; for (const q in cuenta) cuenta[q] = 0; if ((ojo.x - ax) ** 2 + (ojo.z - az) ** 2 > 900) for (const g of grupos) if (g.delante) g.activo = false; ax = ojo.x; az = ojo.z;          // brincaste a otro lugar: allá también están
      const kc = costaCerca(ojo.x, ojo.z), dCosta = Math.abs(Math.hypot(ojo.x, ojo.z) - costa[kc].rr), dia = despiertas(h), grande = horaGrande(h);
      if (dia) for (const g of grupos) vuela(g, dt, t, h, kc, dCosta, grande); else for (const g of grupos) { g.vuela = g.activo = false; g.pos.y = -999; }
      if ((espera -= dt) <= 0) { espera = 0.8; garzasCerca.length = 0; for (const g of garzas) if ((g._d = (g.x - ojo.x) ** 2 + (g.z - ojo.z) ** 2) < 176400 && garzasCerca.length < 8) garzasCerca.push(g); H.plantas('ramas', ojo.x, ojo.z, 60, arboles); for (const v of PERCHEROS) if (v.planta < 0 || v.pos.distanceToSquared(ojo) > 95 * 95) acomoda(v); }
      const o = V.pose;
      for (const g of garzasCerca) {                                    // de día acecha y de pronto clava el pico; de noche duerme con la cabeza recogida
        g.t += dt; const c = (g.t + g.k * 90) % 23, clava = dia ? suave(20, 21.2, c) * (1 - suave(21.6, 23, c)) : 0; o.pie = true; o.patas = 1; o.cabeza = dia ? Math.sin(t * 0.31 + g.x) * 0.7 * (1 - clava) : 1.5; o.mira = dia ? -0.9 * clava + 0.05 * Math.sin(t * 0.5 + g.z) : -0.35; o.parpado = dia ? 0 : 1; if (!dia) dormidas++;
        V.pon('garza', g.x, g.y, g.z, g.yaw + Math.sin(t * 0.21 + g.x) * 0.06, -0.05 - clava * 0.55, 0, g.k, 0, 0, 1, 0);
      }
      for (const v of PERCHEROS) {
        if (v.planta < 0) continue; H.punto('ramas', v.planta, v.cual, t, P, N); v.duerme = !dia || noche > 0.6; if (v.duerme) { v.cab += (1.9 - v.cab) * Math.min(1, dt * 1.5); dormidas++; } else { if ((v.t -= dt) < 0) { v.t = 0.8 + R() * 3.5; v.meta = (R() - 0.5) * 2.4; } v.cab += (v.meta - v.cab) * Math.min(1, dt * 7); }
        const pz = v.e.postura, k2 = TALLA[v.esp] || 1; o.cabeza = v.cab; o.mira = v.duerme ? -0.25 : 0.12 * Math.sin(t * 0.8 + v.az * 9) - pz * 0.35; o.patas = 1; o.parpado = v.duerme ? 1 : (t * 0.4 + v.az * 7) % 1 < 0.03 ? 1 : 0; v.pos.set(P.x, P.y + v.e.alPie * k2, P.z); V.pon(v.esp, v.pos.x, v.pos.y, v.pos.z, v.yaw, pz + (v.duerme ? -0.12 : 0) + 0.015 * Math.sin(t * 1.5 + v.az * 9), 0, k2, 0, 0, 1, 0);
      }
    },
  };
}
