// RLR · Isla La Encantada — Ricardo López Reyero
// Cómo se mueve quien bucea: con aletas o con propulsor, en mar abierto o entre la piedra. Se cuelga del caminante (jugador.medio) y sólo
// toma el mando mientras se nada; en tierra sigue mandando nucleo/jugador.js, y aquí se le dice dónde está el piso y se le aparta de la roca.
//   · choca contra fondo_traza.campo() (matemática, no malla): sirve aunque la roca todavía no se haya dibujado
//   · el agua puede tener su propia altura (cámaras de aire): `nivel` = superficie de aquí; Infinity donde no hay aire
//   · nadie se queda atorado: si acaba dentro de la piedra o empuja sin avanzar, el agua lo devuelve con calma al centro del paso
import { alturaXZ } from '../nucleo/datos.js';
import { campo, normal, nivel, deBoca, RUTA, N, indiceDe, fija, PUERTA, Z_SUR, Z_NORTE, caja, K0, K1, LADO } from './fondo_traza.js';

const OJOS = 1.68, OJOS_NADO = 0.30, FLOTE = 0.25, SNORKEL = -0.27, SOMERO = 1.12, CUERPO = 0.62, HOLGURA = 0.42;
export const VEL = { mano: [1.75, 3.3], aletas: [2.3, 3.9], propulsor: [7.8, 9.0] };
const n3 = [0, 0, 0], CAJAS = new Map();
const cajaDe = z => { const k = Math.floor(z / LADO); if (k < K0 || k > K1) return null; let c = CAJAS.get(k); if (!c) CAJAS.set(k, c = caja(k)); return c; };

export class Buzo {
  constructor(mundo) {
    this.mundo = mundo; this.j = mundo.jugador; this.col = mundo.colisiones;
    this.equipo = false; this.propulsor = false; this.nivel = 0;
    this.enPaso = false;                    // entre la piedra (nadando o a pie)
    this.empuje = 0;                        // cuánto trabaja el motor, 0…1
    this.quieto = 0; this.atorado = 0; this.rescate = null; this.bien = { x: 0, y: 0, z: 0, hay: false }; this.vy = 0; this.rapidez = 0;
  }

  /** ¿Este punto le toca al paso? (bajo el relieve, dentro de su caja y con agua o aire cerca) */
  es(x, y, z) {
    if (z > Z_SUR || z < Z_NORTE) return false; const c = cajaDe(z); if (!c || x < c[0] || x > c[3] || y < c[1] - 2 || y > c[4] + 1) return false;
    if (z > 500 && z < 560 && y > 12 && x < PUERTA) return false;                       // de la puerta para allá manda la otra
    const b = deBoca(x, z); if (y > alturaXZ(x, z) - 0.9 && b > 3) return false;
    return (b < 3 ? y < alturaXZ(x, z) + 9 : true) && campo(x, y, z) < 0.35;
  }

  // ── A pie: piso y paredes (la playa de en medio y la escalera) ──
  suelo(x, z, y) {
    if (z < 500 || z > 560 || x < 0 || x > 70) return undefined; const cint = y + 0.35; if (cint > 12 && x < PUERTA) return undefined;
    if (cint > alturaXZ(x, z) - 1) return undefined;
    let a = cint, g = campo(x, a, z);
    if (g >= 0) { let ok = false; for (let s = 0.3; s <= 1.5; s += 0.3) if (campo(x, cint + s, z) < 0) { a = cint + s; ok = true; break; } if (!ok) return this.enPaso ? y - 0.55 : undefined; g = campo(x, a, z); }
    for (let k = 0; k < 60; k++) { a -= Math.max(0.03, -g * 0.8); g = campo(x, a, z); if (g > -0.02) break; }
    const p = this.col.piso(x, y, z); return p !== null && p > a && p < y + 0.6 ? p : a;
  }
  /** Tras cada paso a pie: las paredes empujan, y si de golpe quedó en la piedra regresa a donde estaba bien. */
  contiene() {
    const j = this.j, p = j.pos, b = this.bien;
    if (j.libre) { this.enPaso = false; return; }
    if (b.hay && Math.hypot(p.x - b.x, p.z - b.z) > 6 + this.rapidez) b.hay = false;                                 // lo llevaron a otro lado: no es un paso
    const ojo = p.y + j.ojos, es = this.es(p.x, j.nadando ? ojo : p.y + 0.9, p.z); this.enPaso = es || (b.hay && this.enPaso && !(p.x < PUERTA && p.y > 12) && campo(p.x, ojo, p.z) >= 0.35);
    if (this.rescate) { this.enPaso = true; b.hay = false; return; }                                                     // va de regreso: no hay que detenerlo
    if (!this.enPaso) { b.hay = false; return; }
    if (!j.nadando) {
      this.nivel = 0; this.rapidez = 0;                               // a pie sólo se anda en la gruta y su escalera
      for (let it = 0; it < 3; it++) { let movio = false;
        for (let q = 0; q < 3; q++) { const alto = q === 0 ? 0.62 : q === 1 ? 1.1 : 1.55, R = q === 2 ? 0.26 : 0.35, d = campo(p.x, p.y + alto, p.z); if (d <= -R) continue; normal(p.x, p.y + alto, p.z, n3, 0.2); const h = Math.hypot(n3[0], n3[2]); if (h < 0.25 || (q === 0 && Math.abs(n3[1]) > 0.72)) continue; const e = Math.min(0.4, d + R + 0.004); p.x -= n3[0] / h * e; p.z -= n3[2] / h * e; movio = true; }
        if (!movio) break; }
    }
    if (campo(p.x, j.nadando ? ojo : p.y + 0.9, p.z) < 0.1) { b.x = p.x; b.y = p.y; b.z = p.z; b.hay = true; } else if (b.hay) { p.set(b.x, b.y, b.z); j.vel.set(0, 0); }
    j._camara();
  }

  /** Vuelve suavemente al centro del paso (o a la superficie, si está afuera). */
  regresa() { const j = this.j, i = fija(indiceDe(j.pos.z), 2, N - 3); this.rescate = { x0: j.pos.x, y0: j.pos.y + j.ojos, z0: j.pos.z, x: RUTA.X[i], y: RUTA.Y[i], z: RUTA.Z[i], t: 0 }; }

  // ── Nadando. Devuelve false si esto no le toca (mar abierto sin propulsor: el nado de siempre) ──
  nada(dt, ad, la, corre, sr, cr) {
    const j = this.j; let ojo = j.pos.y + j.ojos, x = j.pos.x, z = j.pos.z;
    const cerca = deBoca(x, z) < 21 && z < Z_SUR + 8 && z > Z_NORTE - 8, roca = this.es(x, ojo, z) || (this.enPaso && campo(x, ojo, z) < 2.5 && ojo < 12);
    // apareció metido en la roca, lejos del agua: de vuelta al paso
    if (!roca && !cerca && !this.rescate && ojo < -1 && z < Z_SUR && z > Z_NORTE && alturaXZ(x, z) - ojo > 2.5 && !this.mundo.capas.cuevas?.dentro && Math.abs(RUTA.X[indiceDe(z)] - x) < 80) { this.regresa(); this.enPaso = true; }
    if (this.rescate) this.enPaso = true;
    if (!roca && !cerca && !this.propulsor && !this.rescate) { this.nivel = 0; this.empuje = 0; return false; }
    const L = this.nivel = roca ? nivel(x, ojo, z) : 0;
    if (this.rescate) {
      const r = this.rescate, u = r.t = Math.min(1, r.t + dt / 1.4), f = u * u * (3 - 2 * u); x = r.x0 + (r.x - r.x0) * f; ojo = r.y0 + (r.y - r.y0) * f; z = r.z0 + (r.z - r.z0) * f; if (u >= 1) this.rescate = null;
      j.vel.set(0, 0); this.vy = 0; j.buceo = true; return this._fin(x, ojo, z, L, dt);
    }
    const k = j.teclas, sube = k.has('Space') ? 1 : 0, baja = k.has('KeyC') ? 1 : 0, clavado = ad > 0.25 && j.incl < -0.30;
    const arriba = L < 1e8 && ojo > L + SNORKEL - 0.05; if (!arriba) j.buceo = true; else if (clavado || baja) j.buceo = true;
    const motor = this.propulsor && ad > 0.1, V = motor ? VEL.propulsor : this.equipo ? VEL.aletas : VEL.mano, tope = V[corre ? 1 : 0];
    let ox, oy = 0, oz; const ci = Math.cos(j.incl), si = Math.sin(j.incl);
    if (j.buceo) { ox = sr * ci * ad + cr * la; oz = -cr * ci * ad + sr * la; oy = si * ad + (sube - baja) * (motor ? 0.4 : 0.8); } else { ox = sr * ad + cr * la; oz = -cr * ad + sr * la; }
    const lo = Math.hypot(ox, oy, oz); if (lo > 1) { ox /= lo; oy /= lo; oz /= lo; } j._mando = lo > 0.05 ? j._reloj : j._mando;
    this.empuje += ((motor ? (corre ? 1 : 0.82) : 0) - this.empuje) * (1 - Math.exp(-dt * 1.8));
    j.brazada += dt * (motor ? 0.9 : 2.0 + Math.min(lo, 1) * (corre ? 5 : 3)); const pulso = motor ? 1 : 1 + 0.15 * Math.sin(j.brazada) * Math.min(lo, 1);
    const a = 1 - Math.exp(-dt * (motor ? 1.7 : this.propulsor ? 1.2 : 2.4));          // el aparato pesa: arranca y frena con calma
    j.vel.x += (ox * tope * pulso - j.vel.x) * a; j.vel.y += (oz * tope * pulso - j.vel.y) * a; this.vy += (oy * tope - this.vy) * a;
    // avance en pasitos: a 9 m/s no se cuela por una pared
    const x0 = x, y0 = ojo, z0 = z, d = Math.hypot(j.vel.x, this.vy, j.vel.y) * dt, m = Math.max(1, Math.ceil(d / 0.28)), h = dt / m;
    for (let i = 0; i < m; i++) {
      x += j.vel.x * h; z += j.vel.y * h; if (j.buceo) ojo += this.vy * h;
      if (roca || cerca) for (let q = 0; q < 3; q++) {
        const g = campo(x, ojo, z); if (g < -CUERPO) break; normal(x, ojo, z, n3, 0.25); const e = Math.min(0.35, g + CUERPO + 0.003); x -= n3[0] * e; ojo -= n3[1] * e; z -= n3[2] * e;
        const c = j.vel.x * n3[0] + this.vy * n3[1] + j.vel.y * n3[2]; if (c > 0) { j.vel.x -= n3[0] * c; this.vy -= n3[1] * c; j.vel.y -= n3[2] * c; }        // resbala a lo largo
      } else { const r = this.col.empuja(x, ojo - 0.7, z, 0.4, 1.1); x = r.x; z = r.z; }
    }
    // mar abierto: el fondo, el arrecife y la orilla
    if (!roca && !cerca) {
      let sd = j._suelo(x, z, ojo - 0.1);
      if (sd > -SOMERO) { if (sd <= 0.9 && ojo > -1.6) { j.pos.set(x, ojo - j.ojos, z); return this._pie(); } x = x0; z = z0; j.vel.multiplyScalar(0.2); sd = j._suelo(x, z, ojo - 0.1); }
      const piso = sd + HOLGURA + (this.propulsor ? 0.25 : 0); if (ojo < piso) { ojo += (piso - ojo) * (1 - Math.exp(-dt * 12)); if (this.vy < 0) this.vy *= Math.exp(-dt * 9); }
    }
    // la superficie de aquí
    if (L < 1e8) {
      if (j.buceo) {
        if (Math.abs(oy) < 0.05 && ojo > L - 1.4 && !motor) this.vy += 0.5 * dt;
        if (ojo >= L + SNORKEL - 0.03 && !baja && !clavado) { j.buceo = false; this.vy = Math.min(this.vy, 1.1); } else if (ojo > L + SNORKEL) { ojo += (L + SNORKEL - ojo) * (1 - Math.exp(-dt * 7)); this.vy = Math.min(this.vy, 0); }
      } else {
        if (j.incl < -0.30) j.caraDentro = true; else if (j.incl > -0.14) j.caraDentro = false;
        const meta = L + (j.caraDentro ? SNORKEL : FLOTE) + Math.sin(j._reloj * 1.25) * 0.014, w = 4.6, p = dt > 0.034 ? 3 : 1, hh = dt / p; for (let i = 0; i < p; i++) { this.vy += (-(ojo - meta) * w * w - 2 * w * this.vy) * hh; ojo += this.vy * hh; }
        if (roca && campo(x, ojo, z) > -0.25) ojo = Math.min(ojo, y0);
        // ¿hace pie? (la playa de en medio)
        if (roca && L === 0) { const s = this.suelo(x, z, 0.4); if (s !== undefined && s > -SOMERO) { j.pos.set(x, ojo - j.ojos, z); this.enPaso = true; return this._pie(); } }
      }
    }
    // ¿Empuja y no avanza? A los pocos segundos el agua lo regresa al centro
    if (roca) {
      const av = Math.hypot(x - x0, ojo - y0, z - z0) / Math.max(dt, 1e-4); this.quieto = lo > 0.5 && av < tope * 0.05 ? this.quieto + dt : Math.max(0, this.quieto - dt * 2); this.atorado = campo(x, ojo, z) > 0.3 ? this.atorado + dt : 0;
      if (this.atorado > 0.8 || this.quieto > 7) { this.quieto = this.atorado = 0; j.pos.set(x, ojo - j.ojos, z); this.regresa(); }
    } else this.quieto = this.atorado = 0;
    return this._fin(x, ojo, z, L, dt);
  }
  _fin(x, ojo, z, L, dt) {
    const j = this.j; j.nado = Math.min(1, j.nado + dt * 2.2); j.ojos = OJOS + (OJOS_NADO - OJOS) * j.nado; j.pos.set(x, ojo - j.ojos, z); j.velY = this.vy; j.enSuelo = false; this.rapidez = Math.hypot(j.vel.x, this.vy, j.vel.y); j._camara(); return true;
  }
  _pie() { const j = this.j; j.nadando = j.buceo = j.caraDentro = false; j._sale = { t: 0, y0: j.pos.y, n0: j.nado }; j.velY = this.vy = 0; j.enSuelo = true; this.empuje = 0; this.rapidez = 0; j.vel.multiplyScalar(0.3); j._camara(); return true; }
}
