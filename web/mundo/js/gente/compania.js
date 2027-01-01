// RLR · Isla La Encantada — Ricardo López Reyero
// Ir con alguien por la isla: a un lugar, platicando en el camino, o «ven conmigo» y te sigue a donde vayas.
//   destino(id)      → a dónde es: { e, n, … } (los lugares están en nucleo/lugares.js; «otro_lado» y «cueva» se deciden según dónde estés)
//   plan(id)         → el trayecto por las calles: { pts, largo, minutos, apie }
//   ir(o, plan, …)   → caminan juntos: la persona guía un paso adelante y el visitante va a su lado sin tocar nada
//   sigue(o)         → la persona acompaña al visitante a donde él camine
// Quien guía espera si te quedas atrás. Con las teclas mandas tú; al soltarlas, el paseo sigue. Aquí no se dibuja nada:
// sólo se mueve a la persona (o.pos, o.giro, o.anda, o.vel) y se le dice al jugador por dónde ir (jugador.guia).
import * as THREE from 'three';
import { D } from '../nucleo/datos.js';
import { LUGARES } from '../nucleo/lugares.js';
import { redDe, trayecto, nudoCerca, largoDe, A_PIE } from './rutas.js';

const PASO = 1.45;                              // metros por segundo: paso de paseo
const ADELANTE = 1.25, AL_LADO = 1.05;          // dónde va quien guía, respecto del visitante
const DE_LEJOS = ['marina', 'horizonte', 'spa', 'restaurante', 'villa', 'playa'];
const PLURAL = { bar: 'playa' };

export function creaCompania(mundo) {
  const { jugador } = mundo, gente = mundo.capas.gente;
  let red = null, paseo = null, sobra = null, atorado = 0, avance = 0;
  const _p = new THREE.Vector3(), _guia = { x: 0, z: 0, vel: PASO, rumbo: 0 };
  const yo = () => [jugador.pos.x, -jugador.pos.z];
  const suelo = (x, z, y) => jugador._suelo(x, z, y + 0.55);

  function destino(id) {
    if (id?.e !== undefined) return id;          // un punto cualquiera: { id, e, n }
    if (id === 'cueva') return cueva();
    if (id === 'otro_lado') {                    // el lugar más lejano de donde están
      const a = yo(); let m = null, dm = -1;
      for (const k of DE_LEJOS) { const p = LUGARES.find(l => l.id === k)?.punto(), d = p ? Math.hypot(p.e - a[0], p.n - a[1]) : -1; if (d > dm) { dm = d; m = { ...p, id: k }; } }
      return m;
    }
    const l = LUGARES.find(x => x.id === (PLURAL[id] || id)); return l ? { ...l.punto(), id } : null;
  }
  function cueva() {
    const c = mundo.capas.cuevas; if (!c?.cuevas?.length || !c.senderos?.length) return null;
    const a = yo(); let m = null, dm = 1e9;
    for (const s of c.senderos) { const d = Math.hypot(s.inicio[0] - a[0], s.inicio[1] - a[1]); if (d < dm) { dm = d; m = s; } }
    const q = c.cuevas.find(x => x.id === m.cueva), fin = q.recorrido[q.recorrido.length - 1];
    // el sendero, la boca y hasta la sala más bonita
    return { id: 'cueva', e: m.inicio[0], n: m.inicio[1], luego: [m.fin, [q.boca.e, q.boca.n], ...q.recorrido], sendero: m, fin };
  }
  function plan(id) {
    const d = destino(id); if (!d) return null;
    red ||= redDe(D.caminos);
    const a = yo(), k = red.P[nudoCerca(red, [d.e, d.n])], t = trayecto(red, a, [d.e, d.n]), pts = t.pts.slice();
    if (d.sendero) { pts.push(...puntosDe(d.sendero).slice(1), ...d.luego); const u = pts[pts.length - 1], v = pts[pts.length - 2], l = Math.hypot(u[0] - v[0], u[1] - v[1]) || 1, f = Math.min(0.6, 1.6 / l); pts[pts.length - 1] = [u[0] + (v[0] - u[0]) * f, u[1] + (v[1] - u[1]) * f]; }
    const largo = largoDe(pts);
    return { id: d.id || id, destino: d, pts, largo, minutos: Math.max(1, Math.round(largo / PASO / 60)), apie: !!d.sendero || largo < 60 || Math.hypot(k[0] - d.e, k[1] - d.n) < A_PIE };
  }
  const puntosDe = s => (s.pts || [s.inicio, s.fin]).map(p => Array.isArray(p) ? p : [p.x, -p.z]);

  /** Punto a `s` metros del inicio del trayecto; deja en `dir` hacia dónde sigue. */
  function en(P, s, v) {
    let i = P.i; while (i > 0 && P.ac[i] > s) i--; while (i < P.pts.length - 2 && P.ac[i + 1] < s) i++;
    P.i = i; const a = P.pts[i], b = P.pts[i + 1], l = P.ac[i + 1] - P.ac[i] || 1, t = THREE.MathUtils.clamp((s - P.ac[i]) / l, 0, 1);
    P.dx = (b[0] - a[0]) / l; P.dz = -(b[1] - a[1]) / l;
    return v.set(a[0] + (b[0] - a[0]) * t, 0, -(a[1] + (b[1] - a[1]) * t));
  }
  function ponlos(P, s) {                         // los coloca juntos en ese punto del trayecto (carrito, atorones)
    P.s = s; const p = en(P, s, _p), o = P.o, rumbo = Math.atan2(P.dx, -P.dz) * 180 / Math.PI;
    let y = mundo.altura(p.x, -p.z);
    if (P.plan.destino.sendero && mundo.capas.cuevas?._piso) { const c = P.plan.destino, h = mundo.capas.cuevas._piso(c.sendero.cueva, p.x, y - 1, -p.z); if (P.largo - s < largoDe(c.luego) - 12 && h != null) y = h; }
    mundo.capas.yo?.levanta?.();
    jugador.coloca(p.x - P.dx * ADELANTE + P.dz * AL_LADO * 0.5, -(p.z - P.dz * ADELANTE - P.dx * AL_LADO * 0.5), rumbo, undefined, 3);
    if (Math.abs(jugador.pos.y - y) > 3) jugador.pos.y = y + 0.1;
    o.pos.set(p.x, suelo(p.x, p.z, jugador.pos.y), p.z); atorado = 0;
  }

  const api = {
    destino, plan,
    /** null o { o, id, falta, minutos, modo, espera } */
    get paseo() { return paseo; },
    get falta() { return paseo?.plan ? Math.max(0, paseo.largo - paseo.s) : 0; },
    /** Echan a andar. `alLlegar()` cuando llegan; `alAtorarse(f)` pide un fundido y corre f a oscuras. */
    ir(o, pl, { alLlegar, alAtorarse } = {}) {
      api.para(); if (!gente.acompana(o)) return false;
      const ac = [0]; for (let i = 1; i < pl.pts.length; i++) ac.push(ac[i - 1] + Math.hypot(pl.pts[i][0] - pl.pts[i - 1][0], pl.pts[i][1] - pl.pts[i - 1][1]));
      mundo.capas.yo?.levanta?.();
      paseo = { o, plan: pl, pts: pl.pts, ac, i: 0, s: 0, dx: 0, dz: 1, largo: ac[ac.length - 1], modo: 'va', espera: false, alLlegar, alAtorarse };
      atorado = avance = 0; return true;
    },
    /** En carrito: aparecen a unos pasos del final (hay que llamarla a oscuras). */
    adelanta(faltando = 70) {
      if (!paseo?.plan) return;
      const dentro = paseo.plan.destino.luego ? largoDe(paseo.plan.destino.luego) : 0;       // a una cueva se entra siempre a pie
      ponlos(paseo, Math.max(paseo.s, paseo.largo - Math.min(faltando + dentro, paseo.largo * 0.6 + dentro * 0.4)));
    },
    sigue(o) { api.para(); if (!gente.acompana(o)) return false; paseo = { o, plan: null, modo: 'sigue', espera: false }; return true; },
    /** Se detiene a esperar (o retoma). */
    espera(si = true) { if (paseo) { paseo.espera = si; if (si) jugador.guia = null; } },
    /** Se acaba el paseo: la persona se queda de pie donde está. */
    para() {
      jugador.guia = null; if (!paseo) return;
      const o = paseo.o; paseo = null; if (o.modo === 'acompana') { o.anda = false; gente.mueve(o, _p.copy(o.pos), 180 - THREE.MathUtils.radToDeg(o.giro), 'pie'); }
    },
    actualiza(dt) {
      const P = paseo; if (!P) return; const o = P.o, j = jugador.pos;
      if (dt > 0.2) dt = 0.2;
      const dvx = j.x - o.pos.x, dvz = j.z - o.pos.z, dv = Math.hypot(dvx, dvz);
      let tx, tz, v = 0;
      if (P.modo === 'sigue') {                    // a la derecha del visitante y un poco atrás
        const s = Math.sin(jugador.rumbo), c = Math.cos(jugador.rumbo), va = jugador.vel.length();
        tx = j.x + c * AL_LADO + s * (va > 0.4 ? 0.7 : 1.1); tz = j.z + s * AL_LADO - c * (va > 0.4 ? 0.7 : 1.1);
        const d = Math.hypot(tx - o.pos.x, tz - o.pos.z);
        if (P.espera || jugador.libre || jugador.nadando) v = 0;
        else if (d > 45) { o.pos.set(j.x - s * 3, j.y, j.z + c * 3); v = 0; }                         // te subiste a otra cosa: te alcanza
        else if (d > (o.anda ? 0.35 : 1.3)) v = Math.min(5.5, Math.max(0.9, d * 1.5));
      } else {
        if (P.s >= P.largo - 0.9) { const f = P.alLlegar; jugador.guia = null; o.anda = false; P.modo = 'llego'; f?.(); return; }
        if (P.modo === 'llego') return;
        const q = en(P, Math.min(P.largo, P.s + 1.4), _p); tx = q.x; tz = q.z;
        const lento = dv > 9 ? 0 : dv > 5 ? 0.45 : 1; P.aguarda = P.aguarda ? dv > 3.6 : dv > 9;             // si te quedas atrás, te espera
        v = P.espera || P.aguarda ? 0 : PASO * lento;
      }
      const dx = tx - o.pos.x, dz = tz - o.pos.z, d = Math.hypot(dx, dz);
      o.anda = v > 0.05 && d > 0.05;
      if (o.anda) {
        const paso = Math.min(d, v * dt), nx = o.pos.x + dx / d * paso, nz = o.pos.z + dz / d * paso;
        const c = mundo.colisiones.empuja(nx, o.pos.y, nz, 0.3, 1.7), hx = c.x - o.pos.x, hz = c.z - o.pos.z, y = suelo(c.x, c.z, o.pos.y), hizo = Math.hypot(hx, hz);
        o.pos.x = c.x; o.pos.z = c.z; o.pos.y += (y - o.pos.y) * Math.min(1, dt * 14); if (Math.abs(y - o.pos.y) > 1.5) o.pos.y = y;
        o.vel += (v - o.vel) * Math.min(1, dt * 4);
        o.giro = Math.atan2(dx, dz);
        if (P.plan) { while (P.s < P.largo) { const q = en(P, P.s + 0.25, _p); if (Math.hypot(q.x - o.pos.x, q.z - o.pos.z) > 1.35) break; P.s += 0.25; } }
        avance += hizo; atorado += dt;
        if (atorado > 3) { const poco = avance < 0.8; atorado = avance = 0; if (poco && P.plan) brinca(P); }
      }
      if (P.plan && !P.espera && P.modo === 'va') {
        const l = Math.hypot(P.dx, P.dz) || 1, fx = P.dx / l, fz = P.dz / l;
        _guia.x = o.pos.x - fx * ADELANTE + fz * AL_LADO; _guia.z = o.pos.z - fz * ADELANTE - fx * AL_LADO; _guia.vel = dv > 4 ? 2.6 : 1.9;
        _guia.rumbo = Math.atan2(fx, -fz) + 0.16;  // un poco hacia quien te acompaña, para verlo
        jugador.guia = _guia;
        // el visitante se atoró con algo: tras unos segundos de no moverse, lo pasa al otro lado
        if (P.aguarda && jugador.vel.length() < 0.25 && jugador._reloj - jugador._mando > 4) { P.quieto = (P.quieto || 0) + dt; if (P.quieto > 3) { P.quieto = 0; brinca(P); } } else P.quieto = 0;
      }
    },
  };
  function brinca(P) { if (sobra) return; sobra = true; const f = () => { if (paseo === P) ponlos(P, Math.min(P.largo - 0.5, P.s + 7)); sobra = null; }; P.alAtorarse ? P.alAtorarse(f) : f(); }
  return api;
}
