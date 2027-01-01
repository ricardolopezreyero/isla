// RLR · Isla La Encantada — Ricardo López Reyero
// EL EQUIPO ATIENDE A LOS DEMÁS: cada tanto, a la vista del visitante, alguien que trabaja ahí camina hasta un huésped, se inclina, platica con él lo suyo
// (el mesero de comer y de beber, limpieza de toallas y del cuarto, el guía de lo que hay para hacer: platicas_servicio.js), hace su trabajo y regresa.
// Uno a la vez y sin prisa. Lejos del visitante no camina nadie: no hay a quién verlo. Nadie nuevo entra a la isla para esto.
//   const A = creaAtiende(mundo, { paso, senda, libre, ocupado })   A.actualiza(dt)   A.prisa() para pruebas   A.hechas cuántos lleva
import * as THREE from 'three';
import { haz, suelta } from './gestos.js';

const _RLR = 'Ricardo López Reyero', VE = 26, DE = 3.4, HASTA = 13, CADA = [16, 15], OTRA_VEZ = 170, TOPE = 34;
/** Qué hace cada oficio antes de platicar y al terminar. */
export const HACE = [
  [/meser|sobrecargo|ayudante/, { trae: 'charola', antes: 'reverencia', luego: ['sirve', 'asiente', 'toma_nota:4'] }],
  [/camarista|ama de llaves|lavander|moz[oa]/, { trae: 'lleva_toallas', antes: 'reverencia', luego: ['recoge', 'pule:4', 'barre:6'] }],
  [/gu[ií]a|instruct|entrenador|bi[oó]log|deport/, { trae: null, antes: 'saluda', luego: ['senala_alla', 'pulgar_arriba'] }],
  [/mayordom|concierge|anfitri|sommelier/, { trae: null, antes: 'reverencia', luego: ['toma_nota:4', 'pase_usted'] }],
];
const deOficio = o => { const f = (o.persona?.oficio || '').toLowerCase(); for (const h of HACE) if (h[0].test(f)) return h[1]; return null; };
const _p = new THREE.Vector3();

export function creaAtiende(mundo, { paso, senda, libre, ocupado }) {
  const { capas, jugador } = mundo, vistos = new Map(); let A = null, espera = 22, vez = 0, t = 0, hechas = 0, fin = '';
  const plano = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), huesped = h => !h.staff && !h.visitante && h.obj && h.visible && h.persona && !h.con && !h.atento && !h.actua && !h.anda && h.modo !== 'acompana' && h.modo !== 'camina' && !(t - (vistos.get(h) ?? -999) < OTRA_VEZ);
  /** La pareja más a la mano: alguien del equipo desocupado y un huésped al que pueda llegar caminando. */
  function escoge() {
    const l = capas.gente.personas, yo = jugador.pos; let o = null, h = null, m = 1e9;
    for (const a of l) {
      if (!a.visible || !a.obj || a.modo !== 'pie' || !libre(a) || plano(a.pos, yo) > VE || (t - (vistos.get(a) ?? -999) < 60) || !deOficio(a)) continue;
      for (const b of l) { if (Math.abs(b.pos.y - a.pos.y) > 1 || !huesped(b)) continue; const d = plano(a.pos, b.pos); if (d < DE || d > HASTA) continue; const n = d + plano(b.pos, yo) * 0.5; if (n < m) { m = n; o = a; h = b; } }
    }
    return o && { o, h };
  }
  function empieza({ o, h }) {
    vistos.set(h, t); vistos.set(o, t); if (!senda.explora(h.pos, o.pos)) return;
    A = { o, h, H: deOficio(o), fase: 'piensa', t: 0, puntos: null, i: 1, antes: 1e9, quietoT: 0, lado: 1, choques: 0, casa: null, giro: 0, quieto: o.quieto, paso: 1.3, hizo: false };
  }
  const suelto = () => { fin = 'lo ocuparon en ' + A.fase; const a = A; A = null; if (a.fase === 'piensa') senda.olvida(); if (a.o.modo === 'acompana') { a.o.anda = false; capas.gente.mueve(a.o, _p.copy(a.o.pos), 180 - THREE.MathUtils.radToDeg(a.o.giro), 'pie'); a.o.quieto = a.quieto; } };
  const fase = f => { A.fase = f; A.t = 0; A.antes = 1e9; A.choques = 0; };
  function cuadro(dt) {
    const { o, h, H } = A; A.t += dt;
    if (A.fase === 'piensa') {
      if (ocupado()) { A = null; return; } const p = senda.piensa(); if (p === undefined) return; if (!p || p.length < 6 || !libre(o) || !huesped2(h)) { fin = p ? 'se ocupó' : 'sin camino'; A = null; espera = 5; return; }
      A.casa = o.pos.clone(); A.giro = 180 - THREE.MathUtils.radToDeg(o.giro); capas.gente.util?.guarda?.(o); if (!capas.gente.acompana(o)) { A = null; return; } A.puntos = p; if (H.trae) haz(o, H.trae); fase('va'); return;
    }
    if (A.fase === 'platica') {                                          // mientras platican manda capa_entre_ellos.js
      if (A.t < 1.2 || capas.entre_ellos?.platica?.quienes.includes(o)) { if (A.t > 40) suelto(); return; } if (o.modo !== 'pie' || o.atento || !capas.gente.acompana(o)) return suelto(); if (H.trae) haz(o, H.trae); const [n, d] = H.luego[vez++ % H.luego.length].split(':'); haz(o, n, { dura: d ? +d : undefined }); hechas++; fase('hace'); return;
    }
    if (o.modo !== 'acompana') { A = null; return; } if (o.atento) { suelto(); return; }
    if (A.fase === 'va') {
      const d = plano(o.pos, h.pos); if (d > 1.45 && !paso.sigue(A, dt, 1) && A.t < TOPE && A.choques < 5) return; o.anda = false; if (d > 2.5) { fin = `se quedó a ${d.toFixed(1)} m`; return fase('vuelve'); } haz(o, H.antes); fase('saluda');
    } else if (A.fase === 'saluda') {
      paso.voltea(o, h.pos.x, h.pos.z, dt); if (A.t < 1.5) return; const E = capas.entre_ellos; if (!E?.junta || E.platica || !huesped2(h)) { hechas++; return fase('hace'); }
      capas.gente.mueve(o, _p.copy(o.pos), 180 - THREE.MathUtils.radToDeg(o.giro), 'pie'); if (H.trae) haz(o, H.trae); E.junta(o.persona.id, h.persona.id); fase('platica');
    } else if (A.fase === 'hace') { paso.voltea(o, h.pos.x, h.pos.z, dt); if (A.t > 4.2) { A.i = Math.max(0, A.i - 1); fase('vuelve'); } }
    else if (A.i >= 0 && !paso.sigue(A, dt, -1) && A.t < TOPE) return;
    else if (paso.camina(A, A.casa.x, A.casa.z, dt, 0.2) || A.t > TOPE) { const a = A; A = null; a.o.anda = false; suelta(a.o, true); capas.gente.mueve(a.o, plano(a.o.pos, a.casa) < 2 ? a.casa : _p.copy(a.o.pos), a.giro, 'pie'); a.o.quieto = a.quieto; }
  }
  const huesped2 = h => h.obj && h.visible && !h.con && !h.atento && !h.anda && h.modo !== 'acompana';
  return {
    get de() { return A; }, get hechas() { return hechas; }, get fin() { return fin; }, prisa() { espera = 0; },
    actualiza(dt) {
      t += dt; if (A) return cuadro(dt); if ((espera -= dt) > 0) return; espera = CADA[0] + (vez * 7) % CADA[1]; if (jugador.libre || ocupado() || senda.ocupada || !capas.gente?.listas) return; const q = escoge(); if (q) empieza(q); else espera = 6;
    },
    desmonta() { if (A) suelto(); },
  };
}
