// RLR · Isla La Encantada — Ricardo López Reyero
// El caminante en primera persona. Escritorio: clic para capturar el ratón, WASD o flechas, Shift corre,
// espacio salta. Celular: palanca a la izquierda para caminar y arrastrar a la derecha para mirar.
// Pisa el terreno y lo que haya en «colisiones» (pisos, escalones, muros de los edificios).
import * as THREE from 'three';
import { alturaXZ } from './datos.js';

const OJOS = 1.68, RADIO = 0.35, PASO_MAX = 0.55, GRAVEDAD = 22;

export class Jugador {
  constructor(camara, dom, colisiones) {
    this.cam = camara;
    this.dom = dom;
    this.col = colisiones;                 // { piso(x, y, z) → altura | null, empuja(pos, radio, alto) }
    this.pos = new THREE.Vector3();        // pies
    this.suelos = [];
    this.rumbo = 0;                        // radianes, 0 = norte (−Z), positivo hacia el este
    this.incl = 0;
    this.velY = 0;
    this.enSuelo = true;
    this.vel = new THREE.Vector2();
    this.teclas = new Set();
    this.libre = false;                    // cámara libre (vuelo) para tomas aéreas
    this.palanca = new THREE.Vector2();
    this.activo = false;
    this.pasos = 0;
    this._eventos();
  }

  /** Aparece en (e, n). `alto`: hasta cuántos metros sobre el terreno se busca piso (terrazas elevadas). */
  coloca(e, n, rumboGrados = 0, h, alto = 1.2) {
    this.pos.set(e, h ?? this._suelo(e, -n, alturaXZ(e, -n) + alto), -n);
    this.rumbo = THREE.MathUtils.degToRad(rumboGrados);
    this.incl = 0;
    this.velY = 0;
    this._camara();
  }

  _suelo(x, z, y) {
    let h = alturaXZ(x, z);
    if (this.col) { const p = this.col.piso(x, y, z); if (p !== null && p > h) h = p; }
    // Otras capas pueden corregir el piso (cuevas bajo el terreno, etc.): f(x, z, y, h) → nueva altura o undefined
    for (const f of this.suelos) { const r = f(x, z, y, h); if (r !== undefined) h = r; }
    return h;
  }

  _eventos() {
    const d = this.dom;
    addEventListener('keydown', e => { if (e.target.tagName === 'INPUT') return; this.teclas.add(e.code); if (e.code === 'Space') e.preventDefault(); });
    addEventListener('keyup', e => this.teclas.delete(e.code));
    addEventListener('blur', () => this.teclas.clear());
    d.addEventListener('click', () => { if (!this.tactil && document.pointerLockElement !== d) d.requestPointerLock?.(); });
    document.addEventListener('pointerlockchange', () => { this.activo = document.pointerLockElement === d; this.alCapturar?.(this.activo); });
    addEventListener('mousemove', e => {
      if (document.pointerLockElement !== d) return;
      this.rumbo += e.movementX * 0.0022;
      this.incl = THREE.MathUtils.clamp(this.incl - e.movementY * 0.0022, -1.45, 1.45);
    });
    // Táctil
    const toques = new Map();
    d.addEventListener('touchstart', e => {
      this.tactil = true; this.activo = true; this.alCapturar?.(true);
      for (const t of e.changedTouches) toques.set(t.identifier, { x0: t.clientX, y0: t.clientY, x: t.clientX, y: t.clientY, izq: t.clientX < innerWidth * 0.45 });
      e.preventDefault();
    }, { passive: false });
    d.addEventListener('touchmove', e => {
      for (const t of e.changedTouches) {
        const q = toques.get(t.identifier); if (!q) continue;
        if (q.izq) this.palanca.set(THREE.MathUtils.clamp((t.clientX - q.x0) / 60, -1, 1), THREE.MathUtils.clamp((t.clientY - q.y0) / 60, -1, 1));
        else { this.rumbo += (t.clientX - q.x) * 0.005; this.incl = THREE.MathUtils.clamp(this.incl - (t.clientY - q.y) * 0.005, -1.45, 1.45); }
        q.x = t.clientX; q.y = t.clientY;
      }
      e.preventDefault();
    }, { passive: false });
    const fin = e => { for (const t of e.changedTouches) { if (toques.get(t.identifier)?.izq) this.palanca.set(0, 0); toques.delete(t.identifier); } };
    d.addEventListener('touchend', fin); d.addEventListener('touchcancel', fin);
  }

  actualiza(dt) {
    const k = this.teclas;
    let ad = (k.has('KeyW') || k.has('ArrowUp') ? 1 : 0) - (k.has('KeyS') || k.has('ArrowDown') ? 1 : 0) - this.palanca.y;
    let la = (k.has('KeyD') ? 1 : 0) - (k.has('KeyA') ? 1 : 0) + this.palanca.x;
    if (k.has('ArrowLeft')) this.rumbo -= 1.6 * dt;
    if (k.has('ArrowRight')) this.rumbo += 1.6 * dt;
    const corre = k.has('ShiftLeft') || k.has('ShiftRight') || Math.hypot(this.palanca.x, this.palanca.y) > 0.95;
    const sr = Math.sin(this.rumbo), cr = Math.cos(this.rumbo);

    if (this.libre) {                                    // vuelo libre
      const v = (corre ? 160 : 40) * dt, ci = Math.cos(this.incl);
      this.pos.x += (sr * ci * ad + cr * la) * v;
      this.pos.z += (-cr * ci * ad + sr * la) * v;
      this.pos.y += Math.sin(this.incl) * ad * v + ((k.has('KeyE') ? 1 : 0) - (k.has('KeyQ') ? 1 : 0)) * v;
      this.pos.y = Math.max(this.pos.y, alturaXZ(this.pos.x, this.pos.z) + 0.3);
      this._camara(true);
      return;
    }

    const rapidez = corre ? 6.2 : 2.1;
    const l = Math.hypot(ad, la) || 1;
    const obj = new THREE.Vector2((sr * ad + cr * la) / Math.max(l, 1) * rapidez, (-cr * ad + sr * la) / Math.max(l, 1) * rapidez);
    this.vel.lerp(obj, 1 - Math.exp(-dt * 10));
    let nx = this.pos.x + this.vel.x * dt, nz = this.pos.z + this.vel.y * dt;

    // Muros y muebles
    if (this.col) {
      const r = this.col.empuja(nx, this.pos.y, nz, RADIO, OJOS);
      nx = r.x; nz = r.z;
    }
    // No se entra al mar más allá de la cintura; ni se sube por paredes de roca
    const hDest = this._suelo(nx, nz, this.pos.y + PASO_MAX);
    const hTerr = alturaXZ(nx, nz);
    const horiz = Math.hypot(nx - this.pos.x, nz - this.pos.z);
    const sube = hDest - this.pos.y;
    const bloquea = (hTerr < -1.15 && hDest <= hTerr + 0.01) || (this.enSuelo && sube > PASO_MAX && sube > horiz * 1.6);
    if (!bloquea) { this.pos.x = nx; this.pos.z = nz; } else this.vel.multiplyScalar(0.3);

    // Suelo, gravedad y salto
    const suelo = this._suelo(this.pos.x, this.pos.z, this.pos.y + PASO_MAX);
    if (this.enSuelo && k.has('Space')) { this.velY = 6.2; this.enSuelo = false; }
    if (!this.enSuelo || this.pos.y > suelo + 0.02) {
      this.velY -= GRAVEDAD * dt;
      this.pos.y += this.velY * dt;
      this.enSuelo = false;
    }
    if (this.pos.y <= suelo + 0.02) {
      this.pos.y += (suelo - this.pos.y) * Math.min(1, dt * 18);       // sube escalones suave
      if (this.pos.y < suelo - 0.3) this.pos.y = suelo;
      this.velY = 0; this.enSuelo = true;
    }
    const v = this.vel.length();
    if (this.enSuelo) this.pasos += v * dt;
    this._camara();
  }

  _camara(libre = false) {
    const v = this.vel.length();
    const bamboleo = libre ? 0 : Math.sin(this.pasos * 4.2) * 0.022 * Math.min(1, v / 2);
    const hundido = libre ? 0 : Math.max(0, -alturaXZ(this.pos.x, this.pos.z)) * 0.0;   // caminar en el agua: sin hundirse
    this.cam.position.set(this.pos.x, this.pos.y + (libre ? 0 : OJOS) + bamboleo - hundido, this.pos.z);
    this.cam.rotation.set(this.incl, -this.rumbo, 0, 'YXZ');
  }

  /** Posición en coordenadas de mapa. */
  get mapa() { return { e: this.pos.x, n: -this.pos.z, h: this.pos.y, rumbo: (THREE.MathUtils.radToDeg(this.rumbo) % 360 + 360) % 360 }; }
}
