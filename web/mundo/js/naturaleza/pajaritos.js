// RLR · Isla La Encantada — Ricardo López Reyero
// Los que se posan cerca de ti: seis pajaritos cantores en faroles, ramas y pasto, y gaviotas en la arena. Dan brinquitos, voltean y alzan el
// vuelo si te acercas; de noche duermen esponjados, con la cabeza vuelta. Los cantores escondidos de la selva no se ven: se oyen.
import * as THREE from 'three';
import { D, altura } from '../nucleo/datos.js';
import { TIPOS as LUMINARIA } from '../luz/luminarias.js';
import { sorteo } from '../nucleo/sorteo.js';
import { despiertas, horaGrande } from './calendario.js';
import { Rejilla, dado } from './habitat.js';

const TAU = Math.PI * 2, lim = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, suave = (a, b, x) => { const t = lim((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const CANTORES = ['calandria', 'cardenal', 'reinita', 'zorzal', 'chipe', 'paloma'], TALLA = { reinita: 1.25, chipe: 1.25, calandria: 1.12, cardenal: 1.12 };
const OCULTOS = ['zorzal', 'momoto', 'paloma', 'calandria', 'cenzontle', 'reinita', 'momoto', 'chipe', 'cardenal', 'cenzontle'];

export async function pajaritos(mundo, H, V, k) {
  const { suelo, arena, roca, jardin, selva, media } = H, ojo = mundo.camara.position, R = sorteo(4107), r = sorteo(77), rSuelo = new Rejilla(60), rPlaya = new Rejilla(80), rSelva = new Rejilla(80); let nid = 1;
  for (let z = -media + 60; z < media - 60; z += 18) for (let x = -media + 60; x < media - 60; x += 18) {
    r.en(x, z); const id = nid++, qx = x + (r() - 0.5) * 18, qz = z + (r() - 0.5) * 18, h = suelo(qx, qz); if (h < 0.55) continue;
    if (arena(qx, qz) > 0.3 && h < 3.2) { if (h < 1.6) rPlaya.mete({ x: qx, y: h, z: qz, id }); } else if (roca(qx, qz) > 0.55) continue; else if (jardin(qx, qz) > 0.35 && h > 1.5) { if (r() < 0.5) rSuelo.mete({ x: qx, y: h + 0.005, z: qz, id, tipo: 'suelo' }); } else if (selva(qx, qz) > 0.3 && h > 2 && h < 345) rSelva.mete({ x: qx, y: h, z: qz, id });
  }
  for (const f of H.faroles) { const [sube, sale] = LUMINARIA[f.tipo].posa; rSuelo.mete({ x: f.x - Math.sin(f.giro) * sale, y: f.y + sube, z: f.z - Math.cos(f.giro) * sale, id: nid++, tipo: 'farol' }); }

  const N = new THREE.Vector3(), P = new THREE.Vector3(), tmp = [], arboles = [], ocupada = new Set();
  /** Ramas de verdad (dos de cada tres veces), faroles o el pasto. */
  function percha(cx, cz, rmin, rmax, gav) {
    if (!gav && R() < 0.68) { H.plantas('ramas', cx, cz, rmax, arboles); for (let q = 0; q < 8 && arboles.length; q++) { const p = arboles[Math.floor(R() * arboles.length)], j = Math.floor(R() * H.cuantos('ramas', p)); H.punto('ramas', p, j, 0, P, N); const d = Math.hypot(P.x - cx, P.z - cz), a = P.y - suelo(P.x, P.z), c = p + ':' + j; if (d < rmin || d > rmax || a < 1.4 || a > 7.5 || ocupada.has(c)) continue; return { x: P.x, y: P.y, z: P.z, planta: p, cual: j, rumbo: N.y, clave: c }; } }
    tmp.length = 0; (gav ? rPlaya : rSuelo).cerca(cx, cz, rmax, tmp); for (let q = 0; q < 6 && tmp.length; q++) { const p = tmp[Math.floor(R() * tmp.length)], c = 's' + p.id; if (p._d < rmin * rmin || ocupada.has(c)) continue; return { x: p.x, y: p.y, z: p.z, planta: -1, cual: 0, rumbo: null, clave: c }; } return null;
  }
  const lista = []; const n1 = Math.round(26 * k), n2 = Math.round(8 * k); for (let i = 0; i < n1 + n2; i++) { const gav = i >= n1, esp = gav ? 'gaviota' : CANTORES[i % 6], e = V.esp.get(esp); lista.push({ i, gav, esp, e, voz: e.voz, id: (gav ? 'gav' : 'paj') + i, estado: 'nuevo', pos: new THREE.Vector3(0, -999, 0), a: new THREE.Vector3(), b: null, ancla: null, u: 0, dur: 1, alto: 1, yaw: R() * TAU, t: R() * 30, fase: R() * TAU, k: (0.94 + R() * 0.12) * (TALLA[esp] || 1), brinco: 0, cab: 0, meta: 0, tc: R() * 2, az: R(), amp: 1 }); }
  const toma = (v, p) => { if (v.ancla) ocupada.delete(v.ancla.clave); v.ancla = p; ocupada.add(p.clave); }, encara = v => { v.yaw = v.ancla.rumbo === null ? R() * TAU : v.ancla.rumbo + (R() < 0.5 ? 1 : -1) * Math.PI / 2 + (R() - 0.5) * 0.5; };
  let enAire = 0, dormidas = 0, volados = 0, n = 0; const ocultos = new Map(); let escondidos = [], espera = 0;
  return {
    lista, playa: rPlaya, get enAire() { return enAire; }, get dormidas() { return dormidas; }, get n() { return n; },
    emisores(L, dia) { if (dia) { for (const v of lista) if (v.estado !== 'nuevo') L.push(v); for (const o of escondidos) L.push(o); } return L; },
    actualiza(dt, t, h, noche) {
      const dia = despiertas(h) && noche < 0.55, quietas = horaGrande(h) > 0.02, jug = mundo.jugador, rapido = jug?.vel ? jug.vel.length() : 0, o = V.pose; enAire = dormidas = n = 0;
      if ((espera -= dt) <= 0) { espera = 1.2; tmp.length = 0; rSelva.cerca(ojo.x, ojo.z, 170, tmp); const ve = new Set(); for (const p of tmp) { if (dado(p.id, 80) > 0.2) continue; ve.add(p.id); if (!ocultos.has(p.id)) ocultos.set(p.id, { id: 'oc' + p.id, voz: OCULTOS[Math.floor(dado(p.id, 81) * OCULTOS.length)], pos: new THREE.Vector3(p.x, p.y + 5 + dado(p.id, 82) * 6, p.z), oculto: true }); } for (const q of ocultos.keys()) if (!ve.has(q)) ocultos.delete(q); escondidos = [...ocultos.values()]; }
      for (const v of lista) {
        const radio = v.gav ? 150 : 70, susto = v.gav ? 8 : 3.6, dj = Math.hypot(v.pos.x - ojo.x, v.pos.z - ojo.z), tall = v.k;
        if (v.estado === 'nuevo' || dj > radio * 1.5) { const p = percha(ojo.x, ojo.z, v.estado === 'nuevo' ? 5 : radio * 0.45, radio, v.gav); if (!p) { v.estado = 'nuevo'; v.pos.y = -999; continue; } toma(v, p); v.pos.set(p.x, p.y, p.z); v.estado = 'posado'; v.t = 4 + R() * 40; encara(v); }
        n++; const [vel, hz, amp, bate, planea] = v.e.vuelo;
        if (v.estado === 'posado') {
          if (v.ancla.planta >= 0) H.punto('ramas', v.ancla.planta, v.ancla.cual, t, v.pos, null); v.brinco = Math.max(0, v.brinco - dt * 5); const duerme = !dia;
          if (duerme) { v.cab += (2.0 - v.cab) * Math.min(1, dt * 1.5); dormidas++; }
          else {
            v.t -= dt; if ((v.tc -= dt) < 0) { v.tc = 0.35 + R() * 1.8; v.meta = (R() - 0.5) * 2.2; if (R() < 0.18) { v.yaw += (R() - 0.5) * (v.ancla.planta >= 0 ? 0.3 : 1.6); v.brinco = 1; } } v.cab += (v.meta - v.cab) * Math.min(1, dt * 14);
            const asusta = dj < susto && Math.abs(v.pos.y - ojo.y + 1.6) < susto * 1.6 && (rapido > 0.4 || dj < susto * 0.4); if (asusta || (v.t <= 0 && !quietas)) { const p = percha(v.pos.x, v.pos.z, asusta ? 10 : 5, asusta ? 45 : 32, v.gav); if (p) { v.a.copy(v.pos); toma(v, p); const d = Math.hypot(p.x - v.a.x, p.y - v.a.y, p.z - v.a.z); v.dur = Math.max(0.8, d / vel); v.u = 0; v.alto = (v.gav ? 2.2 : 0.4) * (1 + d * 0.05); v.estado = 'vuelo'; v.asustado = asusta; } else v.t = 5; }
          }
          if (v.estado === 'posado') { o.cabeza = v.cab; o.mira = duerme ? -0.35 : -v.e.postura * 0.55 + 0.15 * Math.sin(t * 1.1 + v.az * 20); o.patas = 1; o.parpado = duerme ? 1 : (t * 0.37 + v.az * 9) % 1 < 0.025 ? 1 : 0; V.pon(v.esp, v.pos.x, v.pos.y + v.e.alPie * tall + Math.sin(v.brinco * Math.PI) * 0.03, v.pos.z, v.yaw, v.e.postura - (duerme ? 0.15 : 0) + 0.02 * Math.sin(t * 2.2 + v.az * 9), 0, tall * (duerme ? 1.05 : 1), 0, 0, 1, 0); continue; }
        }
        // En vuelo: ráfagas de aleteo y pequeños cierres de alas, como de verdad
        v.u += dt / v.dur; const B = v.ancla; if (v.u >= 1) { v.estado = 'posado'; v.pos.set(B.x, B.y, B.z); v.t = 6 + R() * 45; encara(v); v.brinco = 1; v.cab = 0; o.patas = 1; V.pon(v.esp, B.x, B.y + v.e.alPie * tall, B.z, v.yaw, v.e.postura, 0, tall, 0, 0, 1, 0); continue; }
        enAire++; const u = v.u, e = u * u * (3 - 2 * u), dx = B.x - v.a.x, dy = B.y - v.a.y, dz = B.z - v.a.z, d = Math.hypot(dx, dy, dz) + 0.01, seno = Math.sin(Math.PI * u), c = (u * v.dur + v.az) % (bate + planea) < bate || u > 0.85 || u < 0.15 ? 1 : 0; v.amp += (c - v.amp) * Math.min(1, dt * 14); v.pos.set(v.a.x + dx * e, v.a.y + dy * e + seno * v.alto + (v.amp - 0.5) * 0.12 * seno, v.a.z + dz * e); const sube = dy * 6 * u * (1 - u) / d + Math.cos(Math.PI * u) * v.alto * Math.PI / d; v.yaw = Math.atan2(dx, dz); v.fase += dt * TAU * hz; const llega = suave(0.88, 1, u); o.patas = Math.max(llega, 1 - suave(0, 0.12, u));
        V.pon(v.esp, v.pos.x, v.pos.y + v.e.alPie * tall, v.pos.z, v.yaw, lim(sube, -0.9, 0.9) * 0.7 + llega * 0.7, 0, tall, v.fase, lerp(0.05, amp, v.amp), v.gav ? 0 : (1 - v.amp) * 0.75, 0.05);
      }
    },
  };
}
