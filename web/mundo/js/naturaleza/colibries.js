// RLR · Isla La Encantada — Ricardo López Reyero
// Cuatro colibríes, cada uno en su zona (campo `zonas` de data/aves.json): fandanguero morado en la selva, magnífico en el volcán, esmeralda
// tijereta en los jardines y la marina, canelo en la playa, el campo abierto y el manglar. Se detienen en el aire frente a una flor de verdad con
// el pico dentro, brincan a otra como flecha, se paran un rato en su rama y, si llega otro macho, se pelean. De noche duermen.
import * as THREE from 'three';
import { sorteo } from '../nucleo/sorteo.js';
import { despiertas } from './calendario.js';

const TAU = Math.PI * 2, lim = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, vuelta = a => ((a + Math.PI) % TAU + TAU) % TAU - Math.PI;
const TALLA = 1.3, INCL = 0.72;                                             // en vuelo suspendido el cuerpo va casi parado y la cabeza ve al frente

export function colibries(mundo, H, V, S, cuantos) {
  const ojo = mundo.camara.position, R = sorteo(626), de = {}; for (const e of V.esp.values()) if (e.clase === 'colibri') for (const z of e.zonas) de[z] = e;
  const lista = [], flores = [], ramas = [], F = new THREE.Vector3(), N = new THREE.Vector3(), Q = new THREE.Vector3();
  for (let i = 0; i < cuantos; i++) lista.push({ i, id: 'col' + i, voz: 'colibri', e: null, estado: 'nuevo', pos: new THREE.Vector3(0, -999, 0), v: new THREE.Vector3(), a: new THREE.Vector3(), b: new THREE.Vector3(), f: -1, j: 0, tipo: 'flores', casa: new THREE.Vector3(), t: 0, dur: 1, u: 0, arco: 0, yaw: 0, cab: INCL, mira: 0, fase: R() * TAU, az: R(), rival: null, alab: 0 });
  const alto = p => p.y - H.suelo(p.x, p.z);
  /** Una flor a buena altura, cerca de (x, z). */
  function flor(c, x, z, r0, r1) { for (let k = 0; k < 18 && flores.length; k++) { const p = flores[Math.floor(R() * flores.length)], j = Math.floor(R() * H.cuantos('flores', p)); H.punto('flores', p, j, 0, F, N); const d = Math.hypot(F.x - x, F.z - z), h = alto(F); if (d < r0 || d > r1 || h < 0.35 || h > 4.2 || (c.f === p && c.j === j)) continue; let choca = false; for (const o of lista) if (o !== c && o.estado !== 'nuevo' && (o.pos.distanceToSquared(F) < 1.4 || o.b.distanceToSquared(F) < 1.4)) choca = true;      // cada quien su mata: si no, parecen racimo
      if (choca) continue; c.f = p; c.j = j; c.tipo = 'flores'; return true; } return false; }
  function rama(c) { H.plantas('ramas', c.casa.x, c.casa.z, 16, ramas); for (let k = 0; k < 10 && ramas.length; k++) { const p = ramas[Math.floor(R() * ramas.length)], j = Math.floor(R() * H.cuantos('ramas', p)); H.punto('ramas', p, j, 0, F, N); const h = alto(F); if (h < 1.3 || h > 4.5) continue; c.f = p; c.j = j; c.tipo = 'ramas'; return true; } return false; }
  /** Dónde debe estar el cuerpo para que la punta del pico quede en la flor (o las patas en la rama). `sal`: lugar; c.rumboB: hacia dónde mira. */
  function sitio(c, t, sal) {
    H.punto(c.tipo, c.f, c.j, t, F, N); if (c.tipo === 'ramas') { c.rumboB = N.y + Math.PI / 2 * (c.az < 0.5 ? 1 : -1); return sal.set(F.x, F.y + c.e.alPie * TALLA, F.z); }
    let nx = N.x, nz = N.z; const l = Math.hypot(nx, nz); if (l < 0.25) { nx = Math.sin(c.az * 40 + c.j); nz = Math.cos(c.az * 40 + c.j); } else { nx /= l; nz /= l; } c.rumboB = Math.atan2(-nx, -nz);
    const r = c.e.cuerpo, cu = r[c.e.cuello], pt = r.at(-1), baja = lim(N.y, 0, 1) * 0.55 + 0.1, z = Math.cos(INCL) * cu[0] - Math.sin(INCL) * cu[1] + Math.cos(baja) * (pt[0] - cu[0]), y = Math.sin(INCL) * cu[0] + Math.cos(INCL) * cu[1] - Math.sin(baja) * (pt[0] - cu[0]); c.miraB = -INCL - baja; const s = TALLA; return sal.set(F.x + nx * (z * s - 0.004), F.y - y * s, F.z + nz * (z * s - 0.004));
  }
  const lanza = (c, dur) => { c.a.copy(c.pos); c.u = 0; c.estado = 'lance'; sitio(c, 0, c.b); const d = c.a.distanceTo(c.b); c.dur = dur || lim(d / (5.5 + R() * 4), 0.22, 2.2); c.arco = (R() - 0.3) * d * 0.16; c.lado = (R() - 0.5) * d * 0.25; };
  function nace(c) { c.f = -1; const z = S.sortea(ojo.x, ojo.z, R()); c.e = de[z] || de.selva; if (!flor(c, ojo.x, ojo.z, 3.2, 18) && !flor(c, ojo.x, ojo.z, 3.2, 40)) { c.estado = 'nuevo'; c.pos.y = -999; return; } sitio(c, 0, c.pos); c.casa.copy(c.pos); c.estado = 'liba'; c.t = 1 + R() * 2; c.yaw = c.rumboB; }
  let espera = 0, enAire = 0, n = 0, pelea = 6; const ant = new THREE.Vector3(1e9, 0, 0);
  return {
    lista, de, get enAire() { return enAire; }, get n() { return n; }, emisores(L) { for (const c of lista) if (c.estado !== 'nuevo' && c.estado !== 'duerme') L.push(c); return L; },
    /** Que se peleen ya (pruebas). */
    pelea() { pelea = 0; },
    actualiza(dt, t, h, noche) {
      const dia = despiertas(h) && noche < 0.6, o = V.pose; enAire = n = 0; if ((espera -= dt) <= 0) { espera = 0.7; if (ant.distanceToSquared(ojo) > 9) { ant.copy(ojo); H.plantas('flores', ojo.x, ojo.z, 42, flores); } for (const c of lista) if (c.estado === 'nuevo' || c.pos.distanceToSquared(ojo) > 48 * 48) nace(c); }
      if (dia && (pelea -= dt) <= 0) { pelea = 11 + R() * 16; let a = null, b = null, m = 1e9; for (const c of lista) for (const d of lista) if (c !== d && c.e === d.e && c.estado === 'liba' && d.estado !== 'pelea' && d.estado !== 'nuevo') { const q = c.pos.distanceToSquared(d.pos); if (q < m) { m = q; a = c; b = d; } } if (a && m < 1000) { for (const [x, y, w] of [[a, b, 0], [b, a, Math.PI]]) { x.rival = y; x.estado = 'pelea'; x.t = 0; x.w = w; x.b.copy(a.pos).lerp(b.pos, 0.5); x.v.set(0, 0, 0); } } }
      for (const c of lista) {
        if (c.estado === 'nuevo') continue; n++; const hz = c.e.vuelo[1]; c.fase += dt * TAU * hz * (0.94 + 0.12 * c.az); if (c.fase > 1e4) c.fase -= TAU * 1000; let vuela = true, x = 0, z = 0;
        if (!dia && c.estado !== 'duerme' && c.estado !== 'lance') { if (rama(c)) lanza(c); else c.estado = 'duerme'; c.aDormir = true; }
        if (dia && c.estado === 'duerme') { c.aDormir = false; if (flor(c, c.casa.x, c.casa.z, 0, 9)) lanza(c); else nace(c); }
        if (c.estado === 'nuevo' || c.f < 0) { c.estado = 'nuevo'; c.pos.y = -999; continue; }
        if (c.estado === 'lance') {
          c.u += dt / c.dur; sitio(c, t, c.b); const u = Math.min(1, c.u), e = u * u * (3 - 2 * u), s = Math.sin(Math.PI * u), dx = c.b.x - c.a.x, dz = c.b.z - c.a.z, l = Math.hypot(dx, dz) || 1; Q.set(c.a.x + dx * e + dz / l * c.lado * s, lerp(c.a.y, c.b.y, e) + c.arco * s, c.a.z + dz * e - dx / l * c.lado * s); const rum = u < 0.72 ? Math.atan2(dx, dz) : c.rumboB; c.yaw += vuelta(rum - c.yaw) * Math.min(1, dt * 16); c.pos.copy(Q); const rapido = s * lim(l / c.dur / 5, 0, 1); c.cab += (lerp(INCL, 0.12, rapido) - c.cab) * Math.min(1, dt * 14); c.mira += (lerp(-INCL, -0.05, rapido) - c.mira) * Math.min(1, dt * 14); c.alab = c.lado * s * 0.3;
          if (c.u >= 1) { c.estado = c.aDormir ? 'duerme' : c.tipo === 'ramas' ? 'percha' : 'liba'; c.t = c.tipo === 'ramas' ? 3 + R() * 6 : 0.9 + R() * 2.2; }
        } else if (c.estado === 'liba') {
          c.t -= dt; sitio(c, t, Q); const sal = Math.max(0, Math.sin(t * 1.9 + c.az * 30)) ** 3 * 0.045; x = Math.sin(c.rumboB); z = Math.cos(c.rumboB); Q.x -= x * sal; Q.z -= z * sal; Q.x += Math.sin(t * 7 + c.az * 9) * 0.0035; Q.y += Math.sin(t * 9 + c.az * 5) * 0.0035; c.pos.lerp(Q, Math.min(1, dt * 18)); c.yaw += vuelta(c.rumboB - c.yaw) * Math.min(1, dt * 12); c.cab += (INCL - c.cab) * Math.min(1, dt * 8); c.mira += (c.miraB - c.mira) * Math.min(1, dt * 8); c.alab = 0.05 * Math.sin(t * 2.2 + c.az * 7);
          const dc = c.pos.distanceTo(ojo); if (c.t <= 0 || dc < 0.55) { if (R() < 0.14 && rama(c)) lanza(c); else if (flor(c, c.pos.x, c.pos.z, 0.15, R() < 0.72 ? 1.6 : 9)) lanza(c); else nace(c); if (R() < 0.05) c.casa.copy(c.pos); }
        } else if (c.estado === 'pelea') {                                   // vueltas cerradas, uno tras otro, subiendo; luego cada quien a su flor
          c.t += dt; const a = c.w + c.t * 9.5, r = 0.55 + 0.25 * Math.sin(c.t * 3); Q.set(c.b.x + Math.cos(a) * r + Math.sin(c.t * 1.7) * 0.8, c.b.y + 0.5 + Math.min(1.6, c.t * 0.8) + 0.25 * Math.sin(a * 1.5), c.b.z + Math.sin(a) * r + Math.cos(c.t * 1.3) * 0.8); const vx = Q.x - c.pos.x, vz = Q.z - c.pos.z; c.pos.lerp(Q, Math.min(1, dt * 7)); c.yaw += vuelta(Math.atan2(vx, vz) - c.yaw) * Math.min(1, dt * 14); c.cab += (0.2 - c.cab) * Math.min(1, dt * 9); c.mira += (0 - c.mira) * Math.min(1, dt * 9); c.alab = -0.7;
          if (c.t > 3.4) { c.rival = null; if (flor(c, c.casa.x, c.casa.z, 0, 9)) lanza(c); else nace(c); }
        } else { sitio(c, t, c.pos); vuela = false; c.t -= dt; c.yaw = c.rumboB; c.cab = 0.7; c.alab = 0; c.mira = c.estado === 'duerme' ? 0.35 : -0.55 + 0.1 * Math.sin(t * 2 + c.az * 9); o.cabeza = c.estado === 'duerme' ? 0 : Math.sin(t * 0.9 + c.az * 20) * 0.9; o.parpado = c.estado === 'duerme' ? 1 : 0; if (c.estado === 'percha' && c.t <= 0) { if (flor(c, c.casa.x, c.casa.z, 0, 9)) lanza(c); else nace(c); } }
        if (vuela) enAire++; o.mira = c.mira; V.pon(c.e.id, c.pos.x, c.pos.y, c.pos.z, c.yaw, c.cab, c.alab, TALLA, c.fase, vuela ? 0.95 : 0, vuela ? 0 : 1, 0.18);
      }
    },
  };
}
