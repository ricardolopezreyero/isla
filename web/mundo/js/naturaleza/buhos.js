// RLR · Isla La Encantada — Ricardo López Reyero
// Los búhos: tres especies en diez lugares fijos de la isla (`buhos` en data/aves.json: [especie, este, norte]); cada uno vive en la mejor rama que
// haya junto a su punto. De día duermen. De noche te siguen con la cabeza, parpadean, a veces cambian de rama sin hacer ruido y ululan: uno llama
// y otro le contesta. Aquí se decide cuándo (`pide` sube de uno en uno); el canto de cada especie está en sonido/capa_sonido.js y sale de su lugar.
import * as THREE from 'three';
import { sorteo } from '../nucleo/sorteo.js';

const TAU = Math.PI * 2, lim = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, suave = (a, b, x) => { const t = lim((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, vuelta = a => ((a + Math.PI) % TAU + TAU) % TAU - Math.PI;
const TALLA = { bajeno: 1.25 };

export function buhos(mundo, H, V) {
  const ojo = mundo.camara.position, R = sorteo(303), P = new THREE.Vector3(), N = new THREE.Vector3(), lista = [], arboles = [], tomadas = new Set();
  /** Las ramas donde podría estar, de la mejor a la peor: a la vista del que camina, gruesas y cerca del punto. Siempre las mismas. */
  function ramas(x, z, radio, chico) {
    const c = []; H.plantas('ramas', x, z, radio, arboles); for (const p of arboles) for (let j = 0; j < H.cuantos('ramas', p); j++) { H.punto('ramas', p, j, 0, P, N); const h = P.y - H.suelo(P.x, P.z), d = Math.hypot(P.x - x, P.z - z), g = N.x, k = p + ':' + j; if (h < 2.6 || h > 9 || tomadas.has(k)) continue; c.push({ p, j, k, x: P.x, y: P.y, z: P.z, nota: d / radio * 1.2 + Math.abs(h - (chico ? 3.4 : 4.6)) * 0.35 + (g < (chico ? 0.015 : 0.03) ? 0.8 : 0) }); } return c.sort((a, b) => a.nota - b.nota);
  }
  V.datos.buhos.forEach(([esp, este, norte], i) => {
    const e = V.esp.get(esp), chico = esp === 'bajeno'; let c = []; for (const r of [40, 90, 170, 300]) if ((c = ramas(este, -norte, r, chico)).length) break; const b = { i, id: 'buho' + i, esp, e, voz: e.voz, buho: true, pide: 0, pos: new THREE.Vector3(este, H.suelo(este, -norte) + 4.5, -norte), casa: null, ramas: [], rama: null, estado: 'posado', yaw: 0, cab: 0, meta: 0, mira: 0, par: 1, ojos: 0, t: 4 + R() * 10, tm: 30 + R() * 70, ulula: 0, k: TALLA[esp] || 1, u: 0, a: new THREE.Vector3(), fase: 0, az: R() };
    if (c.length) { b.casa = c[0]; b.ramas = ramas(c[0].x, c[0].z, 16, chico).filter(q => Math.hypot(q.x - c[0].x, q.z - c[0].z) > 3).slice(0, 5); b.ramas.push(c[0]); b.rama = c[0]; for (const q of b.ramas) tomadas.add(q.k); b.pos.set(c[0].x, c[0].y, c[0].z); H.punto('ramas', c[0].p, c[0].j, 0, P, N); b.yaw = N.y + Math.PI / 2 * (R() < 0.5 ? 1 : -1); }
    lista.push(b);
  });
  let turno = 5, respuesta = null, espera = 0, despiertos = 0, enAire = 0; const historia = [];
  const llama = (b, t) => { b.pide++; b.ulula = 2.4; historia.push([Math.round(t * 10) / 10, b.id, b.esp]); if (historia.length > 40) historia.shift(); };
  return {
    lista, historia, get despiertos() { return despiertos; }, get enAire() { return enAire; }, emisores(L, activos) { if (activos) for (const b of lista) if (b.rama) L.push(b); return L; },
    actualiza(dt, t, h, noche) {
      const activos = noche > 0.6; despiertos = enAire = 0;
      if (activos && (turno -= dt) <= 0) {                                 // uno llama (el que tengas más a mano, casi siempre) y otro le contesta
        turno = 13 + R() * 17; let a = null, m = 1e9; for (const b of lista) if (b.rama && b.estado === 'posado') { const d = b.pos.distanceTo(ojo) * (0.6 + R()); if (d < m) { m = d; a = b; } } if (a) { llama(a, t); let o = null, q = 1e9; for (const b of lista) if (b !== a && b.rama && b.estado === 'posado') { const d = b.pos.distanceTo(ojo) * (b.esp === a.esp ? 0.7 : 1) * (0.8 + 0.4 * R()); if (d < q) { q = d; o = b; } } respuesta = o; espera = 3.2 + R() * 1.8; }
      }
      if (respuesta && (espera -= dt) <= 0) { if (activos) llama(respuesta, t); respuesta = null; }
      for (const b of lista) {
        if (!b.rama) continue; const d = b.pos.distanceTo(ojo); b.ojos += ((activos ? 1 : 0) - b.ojos) * Math.min(1, dt * 0.8); if (activos) despiertos++; b.ulula = Math.max(0, b.ulula - dt); if (d > 260) continue;
        if (b.estado === 'posado') {
          H.punto('ramas', b.rama.p, b.rama.j, t, b.pos, N); 
          if (activos) {
            if ((b.t -= dt) <= 0) { b.t = 1.2 + R() * 3.4; const hacia = vuelta(Math.atan2(ojo.x - b.pos.x, ojo.z - b.pos.z) - b.yaw); b.meta = d < 45 && R() < 0.82 ? lim(hacia, -2.5, 2.5) : (R() - 0.5) * 3.6; b.sube = d < 45 ? lim(Math.atan2(ojo.y - b.pos.y - 0.3, Math.hypot(ojo.x - b.pos.x, ojo.z - b.pos.z)), -0.7, 0.4) : 0; if (R() < 0.5) b.par = 0; }
            if ((b.tm -= dt) <= 0 && b.ramas.length > 1 && b.ulula <= 0) { b.tm = 45 + R() * 90; const q = b.ramas[Math.floor(R() * b.ramas.length)]; if (q !== b.rama) { b.a.copy(b.pos); b.rama = q; b.u = 0; b.estado = 'vuelo'; b.dur = Math.max(1.6, Math.hypot(q.x - b.a.x, q.y - b.a.y, q.z - b.a.z) / 4.5); } }
          } else { b.meta = 0; b.sube = -0.18; }
          b.cab += lim(b.meta - b.cab, -dt * 5, dt * 5) * 0.9; b.mira += ((b.sube || 0) - b.mira) * Math.min(1, dt * 5); b.par += dt * 4.5; const cierra = activos ? 1 - suave(0, 1, Math.abs(Math.min(b.par, 1) * 2 - 1)) : 0, uu = b.ulula > 0 ? Math.sin(lim((2.4 - b.ulula) / 2.4, 0, 1) * Math.PI) : 0, o = V.pose;
          o.pie = true; o.cabeza = b.cab; o.mira = b.mira - uu * 0.12; o.patas = 1; o.parpado = Math.max(0.12, 1 - b.ojos, b.par < 1 ? cierra : 0, uu * 0.45); V.pon(b.esp, b.pos.x, b.pos.y, b.pos.z, b.yaw + 0.03 * Math.sin(t * 0.2 + b.az * 9), -uu * 0.20 + 0.008 * Math.sin(t * 1.3 + b.az * 9), 0, b.k * (1 + uu * 0.03), 0, 0, 1, 0); continue;
        }
        // Cambia de rama: se deja caer, planea y sube a la otra; ni un ruido
        enAire++; b.u += dt / b.dur; const q = b.rama, u = Math.min(1, b.u), e = u * u * (3 - 2 * u), l = Math.hypot(q.x - b.a.x, q.z - b.a.z) || 1, y1 = q.y; b.pos.set(lerp(b.a.x, q.x, e), lerp(b.a.y, y1, e) - Math.sin(Math.PI * u) * l * 0.10, lerp(b.a.z, q.z, e)); b.yaw = Math.atan2(q.x - b.a.x, q.z - b.a.z); b.fase += dt * TAU * b.e.vuelo[1]; const posado = Math.max(1 - suave(0, 0.14, u), suave(0.88, 1, u)), bate = suave(0.0, 0.25, u) * (1 - suave(0.4, 0.6, u)) + suave(0.7, 0.85, u), alza = b.e.alto * b.k; V.pose.patas = Math.max(posado, suave(0.75, 0.9, u)); V.pose.mira = -1.0 * posado; V.pose.parpado = 0;
        if (posado > 0.92) { V.pose.pie = true; V.pose.mira = 0; V.pose.patas = 1; V.pon(b.esp, b.pos.x, b.pos.y, b.pos.z, b.yaw, 0, 0, b.k, 0, 0, 1, 0); } else V.pon(b.esp, b.pos.x, b.pos.y + alza, b.pos.z, b.yaw, posado * 1.1, 0, b.k, b.fase, b.e.vuelo[2] * lim(bate, 0.1, 1), posado * 0.6, 0.08); if (b.u >= 1) { b.estado = 'posado'; b.t = 0.5; b.cab = 0; }
      }
    },
  };
}
