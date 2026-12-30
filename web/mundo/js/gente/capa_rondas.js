// RLR · Isla La Encantada — Ricardo López Reyero
// Las rondas del servicio: cuando a una zona le toca otra luz (gente/rutinas.js), alguien del equipo que ya trabaja ahí camina a su apagador,
// lo toca y entonces cambia; y cuando alguien olvida una llave abierta en un área común, va y la cierra.
// Sólo se actúa a la vista del visitante. Lejos de él no camina nadie: el resultado es el mismo y sale de una cuenta (rutinas.js · luzDe).
//   viene(zona)   la llama luz/capa_luces.js cuando una zona cercana cambia de paso: mientras llega quien va, esa zona conserva su luz
// Si no hay nadie cerca, si no puede llegar o si se tarda más de PACIENCIA, la luz cambia igual, despacito. Nadie nuevo entra a la isla para esto.
import * as THREE from 'three';
import { haz, suelta } from './gestos.js';
import { AGUA, aguaComun } from './rutinas.js';
import { creaSenda } from './senda.js';
import { estados } from '../nucleo/estados.js';

const _RLR = 'Ricardo López Reyero', PASO = 1.5, LLEGA = 0.24, JUSTO = 0.07, FRENTE = 0.50, PACIENCIA = 40, BUSCA = 18, A_LA_VEZ = 2;

export async function monta(mundo) {
  const { capas, jugador } = mundo, cola = [], viajes = [], senda = creaSenda(mundo), hechas = { luz: 0, agua: 0, solas: 0 };
  const _a = new THREE.Vector3(), _b = new THREE.Vector3(); let espera = 5, barre = 60;
  const suelo = (x, z, y) => jugador._suelo(x, z, y + 0.55);

  /** Quién va: de su oficio y lo más cerca posible; si no hay, cualquiera del equipo que esté ahí. Nunca quien está ocupado contigo. */
  function quien(pos, oficio) {
    let m = null, dm = 1e9; const G = capas.gente; if (!G?.personas) return null;
    for (const o of G.personas) {
      if (!o.staff || o.modo !== 'pie' || o.horario || o.atento || o.con || o.actua || Math.abs(o.pos.y - pos.y + 1.15) > 1.6) continue;
      const d = Math.hypot(o.pos.x - pos.x, o.pos.z - pos.z); if (d > BUSCA) continue;
      const nota = d + (oficio.test(`${o.persona?.oficio || ''} ${o.zona || ''}`.toLowerCase()) ? 0 : 14) + (mundo.colisiones.tapado?.(_a.set(o.pos.x, pos.y, o.pos.z), pos, 0.5) ? 18 : 0);
      if (nota < dm) { dm = nota; m = o; }
    }
    return m;
  }
  /** Manda a alguien a tocar algo: `pos` el punto, `frente` hacia dónde ve el muro. `alTocar(o | null)` se llama una sola vez, llegue o no. */
  function manda(pos, frente, oficio, alTocar) {
    const o = quien(pos, oficio), G = capas.gente; if (!o) return alTocar(null);
    const casa = o.pos.clone(), giro = 180 - THREE.MathUtils.radToDeg(o.giro), quieto = o.quieto; if (!G.acompana(o)) return alTocar(null);
    viajes.push({ o, casa, giro, quieto, pos, meta: pos.clone().addScaledVector(frente, FRENTE), alTocar, modo: 'piensa', puntos: null, i: 0, t: 0, quietoT: 0, lado: 1, antes: 1e9 });
  }
  /** Un paso hacia (x, z) sin atravesar muros. Si algo estorba, rodea por un lado y luego por el otro (los muros ya los sorteó senda.js). true = ya llegó. */
  function camina(V, x, z, dt, cerca = LLEGA) {
    const o = V.o; let dx = x - o.pos.x, dz = z - o.pos.z; const d = Math.hypot(dx, dz); if (d < cerca || (d < LLEGA && V.quietoT > 0.6)) { o.anda = false; return true; }
    if (d < V.antes - 0.05) { V.antes = d; V.quietoT = 0; } else if ((V.quietoT += dt) > 1.1) { V.rodea = 1.3; V.lado = -V.lado; V.quietoT = 0; V.antes = d; }
    dx /= d; dz /= d; if (V.rodea > 0) { V.rodea -= dt; const l = V.lado, vx = dx * 0.25 - dz * l, vz = dz * 0.25 + dx * l; dx = vx; dz = vz; }
    const paso = Math.min(d, PASO * dt), c = mundo.colisiones.empuja(o.pos.x + dx * paso, o.pos.y, o.pos.z + dz * paso, 0.28, 1.7), y = suelo(c.x, c.z, o.pos.y);
    o.anda = true; o.vel += (PASO - o.vel) * Math.min(1, dt * 4); o.pos.x = c.x; o.pos.z = c.z; o.pos.y += (y - o.pos.y) * Math.min(1, dt * 12);
    let g = Math.atan2(dx, dz) - o.giro; g = Math.atan2(Math.sin(g), Math.cos(g)); o.giro += g * Math.min(1, dt * 7); return false;
  }
  /** Sigue los puntos que dio senda.js; `sentido` −1 = de regreso. true = ya llegó. */
  function sigue(V, dt, sentido) {
    const p = V.puntos, n = p.length / 3; if (V.i < 0 || V.i >= n) return true; const k = V.i * 3;
    if (camina(V, p[k], p[k + 2], dt, sentido > 0 && V.i === n - 1 ? JUSTO : LLEGA)) { V.i += sentido; V.antes = 1e9; V.quietoT = 0; if (V.i < 0 || V.i >= n) return true; V.o.anda = true; } return false;
  }
  function vuelve(V) { V.modo = 'vuelve'; V.t = 0; V.antes = 1e9; if (V.puntos) V.i = Math.max(0, V.puntos.length / 3 - 2); }
  function toca(V) { if (V.tocado) return; V.tocado = true; try { V.alTocar(V.o); } catch (err) { console.error('[rondas]', err); } }
  function termina(V, i) { const { o } = V; o.anda = false; suelta(o, true); if (o.modo === 'acompana') { capas.gente.mueve(o, V.modo === 'casa' ? V.casa : o.pos.clone(), V.giro, 'pie'); o.quieto = V.quieto; } viajes.splice(i, 1); }

  function luz(z) {
    const L = capas.luces, a = L.placa(z.lugar, jugador.pos);
    manda(a.pos, a.frente, z.rutina.quien, o => { if (o) { L.hunde(z.lugar, a); hechas.luz++; } else hechas.solas++; L.detiene(z.lugar, null, -1, !o); });
  }
  /** Llaves abiertas que nadie ha tocado en un buen rato, en áreas comunes. Con alguien bajo el agua no se cierra nada. */
  function agua() {
    const A = capas.agua, ahora = Date.now(); if (!A) return;
    for (const [id, f] of [...estados.todos()]) {
      const c = id[0]; if (!(c === 'r' ? f.v >= 7 : c === 'l' || c === 'k' ? f.v > 0 : c === 't' && (f.v & 15)) || ahora - f.t < AGUA.olvidada * 1000 || viajes.some(V => V.id === id) || cola.some(q => q.id === id)) continue;
      const m = A.deId(id); if (!m || !aguaComun(m.a.modelo || m.a.pieza.tipo, c)) continue;
      const d = m.pos.distanceTo(jugador.pos); if (d < 2.3) continue;
      if (d > BUSCA) { estados.quita(id, 'servicio'); hechas.solas++; } else cola.push({ id, m });
    }
  }
  function cierra({ id, m }) {
    const n = viajes.length; manda(m.pos, m.a.frente || _b.set(-Math.sin(m.giro), 0, -Math.cos(m.giro)), AGUA.quien, o => { if (o) hechas.agua++; else hechas.solas++; if (o) capas.sonido?.toca?.('clic', m.pos, { vol: 0.4 }); estados.quita(id, 'servicio'); });
    if (viajes.length > n) viajes[n].id = id;
  }

  return {
    hechas, viajes,
    /** Una zona cercana cambió de paso: la pongo en la lista y alguien va. */
    viene(z) { if (!cola.some(q => q.z === z)) cola.push({ z }); },
    get pendientes() { return cola.length + viajes.length; },
    revisaAgua: agua,
    actualiza(dt) {
      if ((barre -= dt) <= 0) { barre = 60; estados.caduca(); }
      if ((espera -= dt) <= 0) { espera = 5; agua(); }
      if (cola.length && viajes.length < A_LA_VEZ) { const q = cola.shift(); if (q.z) { if (q.z.espera != null) luz(q.z); } else cierra(q); }
      for (let i = viajes.length - 1; i >= 0; i--) {
        const V = viajes[i], o = V.o; V.t += dt; const paso = Math.min(dt, 0.1);
        if (o.modo !== 'acompana') { toca(V); if (V.modo === 'piensa' && V.pidio) senda.olvida(); viajes.splice(i, 1); continue; }                                    // otra capa se lo llevó (empezó a platicar contigo)
        if (V.modo === 'piensa') { if (!V.pidio) { if (senda.ocupada) { V.t = 0; continue; } V.pidio = true; if (!senda.pide(o.pos, V.meta)) { V.modo = 'va'; continue; } } const p = senda.piensa(); if (p !== undefined) { V.puntos = p; V.i = 1; V.modo = 'va'; V.t = 0; } }
        else if (V.modo === 'va') { if (V.puntos ? sigue(V, paso, 1) : camina(V, V.meta.x, V.meta.z, paso, JUSTO)) { V.modo = 'toca'; V.t = 0; haz(o, 'toca_placa', { punto: V.pos }); } else if (V.t > PACIENCIA) { V.lejos = true; const f = V.alTocar; V.alTocar = () => f(null); toca(V); vuelve(V); } }
        else if (V.modo === 'toca') {
          let g = Math.atan2(V.pos.x - o.pos.x, V.pos.z - o.pos.z) - o.giro; g = Math.atan2(Math.sin(g), Math.cos(g)); o.giro += g * Math.min(1, dt * 9);
          if (V.t > 0.62) toca(V); if (V.t > 1.5) vuelve(V);
        } else if (V.puntos && V.i > 0 ? (sigue(V, paso, -1), false) : camina(V, V.casa.x, V.casa.z, paso)) { V.modo = 'casa'; termina(V, i); } else if (V.t > PACIENCIA) { if (V.casa.distanceTo(mundo.camara.position) > 12) V.modo = 'casa'; termina(V, i); }
      }
    },
    desmonta() { while (viajes.length) { toca(viajes[0]); termina(viajes[0], 0); } },
  };
}
