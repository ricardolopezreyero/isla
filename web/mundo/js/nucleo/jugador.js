// RLR · Isla La Encantada — Ricardo López Reyero
// El caminante en primera persona. Escritorio: clic para capturar el ratón, WASD o flechas, Shift corre,
// espacio salta. Celular: palanca a la izquierda para caminar y arrastrar a la derecha para mirar.
// Pisa el terreno y lo que haya en «colisiones» (pisos, escalones, muros de los edificios).
//
// En el mar: con el agua al pecho (≈ 1.3 m) deja de hacer pie y NADA. En la superficie flota con la cabeza
// fuera; al mirar hacia abajo mete la cara (snorkel). Para bucear: mirar hacia abajo y avanzar, o tecla C;
// Espacio sube. Bajo el agua se nada hacia donde se mira (sirve igual con la palanca del celular), con
// inercia y flotabilidad. Al volver a lo somero se pone de pie solo.
//   jugador.nadando   → está a flote o buceando (no hace pie)
//   jugador.sumergido → la cámara está bajo la superficie
//   jugador.buceo     → va bajo el agua por voluntad (no sólo con la cara dentro)
//   jugador.profOjos  → metros de agua sobre los ojos (0 fuera del agua)
//
// De paseo con alguien: jugador.guia = { x, z, vel, rumbo } lo lleva solo hacia ese punto (lo mueve gente/compania.js).
// Si toca una tecla o la palanca manda él, y a los dos segundos de soltarla el paseo lo retoma.
import { escribiendo } from '../social/caja.js';
import * as THREE from 'three';
import { alturaXZ } from './datos.js';

const OJOS = 1.68, RADIO = 0.35, PASO_MAX = 0.55, GRAVEDAD = 22;
const HONDO = 1.30, SOMERO = 1.12;        // profundidad (m) a la que se empieza a nadar / se vuelve a hacer pie
const OJOS_NADO = 0.30;                   // nadando el cuerpo va tendido: los ojos quedan a 30 cm de «pos»
const FLOTE = 0.25, SNORKEL = -0.27;      // altura de los ojos sobre el mar: cabeza fuera / cara dentro
const HOLGURA = 0.42;                     // lo más que se acercan los ojos al fondo al bucear
const _obj2 = new THREE.Vector2();
const suave01 = t => { t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); };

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
    this.mando = { x: 0, y: 0, corre: false, sube: false, baja: false };      // lo que manda un control de juegos (nucleo/control.js)
    this.activo = false;
    this.pasos = 0;
    this.desvia = null;                    // con algo en la mano (objetos/cajones.js): f(dx, dy, dedo) → true si el arrastre lo giró y no hay que voltear la cabeza
    this.guia = null;                      // de paseo: hacia dónde caminar solo
    this.medio = null;                     // quien sabe nadar distinto (mar/buzo.js): nada(dt, …) → true si se hizo cargo; nivel = superficie del agua de aquí
    this._mando = this._miro = -9;         // cuándo movió por última vez las teclas y la vista
    // Nado
    this.nadando = false;                  // a flote o buceando
    this.sumergido = false;                // la cámara bajo la superficie
    this.buceo = false;                    // bajo el agua por voluntad
    this.seco = false;                     // en un cuarto cerrado más abajo que el mar: no hay agua que vadear (objetos/capa_tienda.js)
    this.caraDentro = false;               // snorkel: flota con la cara en el agua
    this.profOjos = 0;                     // metros de agua sobre los ojos
    this.nado = 0;                         // 0 de pie … 1 tendido nadando (postura)
    this.ojos = OJOS;                      // altura actual de los ojos sobre «pos»
    this.brazada = 0;                      // fase del braceo / aleteo
    this._sale = null;                     // transición de ponerse de pie al salir del agua
    this._reloj = 0;
    this._eventos();
  }

  /** Aparece en (e, n). `alto`: hasta cuántos metros sobre el terreno se busca piso (terrazas elevadas). */
  coloca(e, n, rumboGrados = 0, h, alto = 1.2) {
    this.pos.set(e, h ?? this._suelo(e, -n, alturaXZ(e, -n) + alto), -n);
    this.rumbo = THREE.MathUtils.degToRad(rumboGrados);
    this.incl = 0;
    this.velY = 0;
    this.vel.set(0, 0);
    this.nadando = this.buceo = this.caraDentro = false;
    this.nado = 0; this.ojos = OJOS; this._sale = null; this.enSuelo = true;
    if (h === undefined && this.pos.y < -HONDO) {      // apareció en agua honda: a flote
      this.nadando = true; this.nado = 1; this.ojos = OJOS_NADO; this.enSuelo = false;
      this.pos.y = FLOTE - OJOS_NADO;
    }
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
    addEventListener('keydown', e => { if (escribiendo(e)) return; this.teclas.add(e.code); if (e.code === 'Space') e.preventDefault(); });
    addEventListener('keyup', e => this.teclas.delete(e.code));
    addEventListener('blur', () => this.teclas.clear());
    d.addEventListener('click', () => { if (!this.tactil && document.pointerLockElement !== d) d.requestPointerLock?.(); });
    document.addEventListener('pointerlockchange', () => { this.activo = document.pointerLockElement === d; this.alCapturar?.(this.activo); });
    addEventListener('mousemove', e => {
      if (document.pointerLockElement !== d || this.desvia?.(e.movementX, e.movementY, false)) return;
      this._miro = this._reloj;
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
        else if (!this.desvia?.(t.clientX - q.x, t.clientY - q.y, true)) { this._miro = this._reloj; this.rumbo += (t.clientX - q.x) * 0.005; this.incl = THREE.MathUtils.clamp(this.incl - (t.clientY - q.y) * 0.005, -1.45, 1.45); }
        q.x = t.clientX; q.y = t.clientY;
      }
      e.preventDefault();
    }, { passive: false });
    const fin = e => { for (const t of e.changedTouches) { if (toques.get(t.identifier)?.izq) this.palanca.set(0, 0); toques.delete(t.identifier); } };
    d.addEventListener('touchend', fin); d.addEventListener('touchcancel', fin);
  }

  /** Quiere saltar o salir a flote / bucear: con la tecla o con el control. */
  get sube() { return this.teclas.has('Space') || this.mando.sube; }
  get baja() { return this.teclas.has('KeyC') || this.mando.baja; }

  actualiza(dt) {
    const k = this.teclas;
    let ad = (k.has('KeyW') || k.has('ArrowUp') ? 1 : 0) - (k.has('KeyS') || k.has('ArrowDown') ? 1 : 0) - this.palanca.y - this.mando.y;
    let la = (k.has('KeyD') ? 1 : 0) - (k.has('KeyA') ? 1 : 0) + this.palanca.x + this.mando.x;
    if (k.has('ArrowLeft')) this.rumbo -= 1.6 * dt;
    if (k.has('ArrowRight')) this.rumbo += 1.6 * dt;
    const corre = k.has('ShiftLeft') || k.has('ShiftRight') || Math.hypot(this.palanca.x, this.palanca.y) > 0.95 || this.mando.corre;
    const sr = Math.sin(this.rumbo), cr = Math.cos(this.rumbo);

    this._reloj += dt;
    if (this.libre) {                                    // vuelo libre (también puede meterse bajo el mar)
      this.nadando = this.buceo = this.caraDentro = false; this.nado = 0; this.ojos = OJOS; this._sale = null;
      const hondura = Math.max(0, -this.pos.y);          // bajo el agua vuela despacio, para ver el arrecife
      const v = (corre ? 160 : 40) * dt / (1 + Math.min(hondura, 6) * 1.2) * (hondura > 0 && !corre ? 0.5 : 1), ci = Math.cos(this.incl);
      this.pos.x += (sr * ci * ad + cr * la) * v;
      this.pos.z += (-cr * ci * ad + sr * la) * v;
      this.pos.y += Math.sin(this.incl) * ad * v + ((k.has('KeyE') || this.mando.sube ? 1 : 0) - (k.has('KeyQ') || this.mando.baja ? 1 : 0)) * v;
      this.pos.y = Math.max(this.pos.y, alturaXZ(this.pos.x, this.pos.z) + 0.3);
      this._camara(true);
      return;
    }

    if (this.nadando) { if (!this.medio?.nada(dt, ad, la, corre, sr, cr)) this._nada(dt, ad, la, corre, sr, cr); return; }

    // A pie. Con el agua a media pierna se avanza más despacio (se vadea)
    const mojado = this.seco ? 0 : THREE.MathUtils.clamp(-this.pos.y / HONDO, 0, 1);
    const rapidez = (corre ? 6.2 : 2.1) * (1 - 0.5 * mojado);
    const l = Math.hypot(ad, la) || 1;
    const obj = _obj2.set((sr * ad + cr * la) / Math.max(l, 1) * rapidez, (-cr * ad + sr * la) / Math.max(l, 1) * rapidez);
    if (ad || la) this._mando = this._reloj;
    const g = this.guia;
    if (g && this._reloj - this._mando > 2) {              // de paseo: camina al lado de quien lo acompaña y voltea hacia donde van
      const dx = g.x - this.pos.x, dz = g.z - this.pos.z, d = Math.hypot(dx, dz), v = d < 0.3 ? 0 : Math.min(g.vel, d * 1.6);
      obj.set(d ? dx / d * v : 0, d ? dz / d * v : 0);
      if (this._reloj - this._miro > 2.5 && !k.has('ArrowLeft') && !k.has('ArrowRight')) {
        const q = g.rumbo - this.rumbo, giro = Math.atan2(Math.sin(q), Math.cos(q));
        this.rumbo += giro * Math.min(1, dt * 1.1); this.incl += (-0.04 - this.incl) * Math.min(1, dt * 0.8);
      }
    }
    this.vel.lerp(obj, 1 - Math.exp(-dt * (g ? 5 : 10)));
    let nx = this.pos.x + this.vel.x * dt, nz = this.pos.z + this.vel.y * dt;

    // Muros y muebles
    if (this.col) {
      const r = this.col.empuja(nx, this.pos.y, nz, RADIO, OJOS);
      nx = r.x; nz = r.z;
    }
    // No se sube por paredes de roca (al mar sí se entra: donde ya no se hace pie, se nada)
    const hDest = this._suelo(nx, nz, this.pos.y + PASO_MAX);
    const horiz = Math.hypot(nx - this.pos.x, nz - this.pos.z);
    const sube = hDest - this.pos.y;
    const bloquea = this.enSuelo && !this._sale && sube > PASO_MAX && sube > horiz * 1.6;
    if (!bloquea) { this.pos.x = nx; this.pos.z = nz; } else this.vel.multiplyScalar(0.3);

    const suelo = this._suelo(this.pos.x, this.pos.z, this.pos.y + PASO_MAX);
    if (this._sale) {
      // Saliendo del agua: se pone de pie con suavidad (los ojos van en línea recta de donde flotaban a su altura de pie)
      const q = this._sale;
      q.t = Math.min(1, q.t + dt / 0.6);
      const f = suave01(q.t);
      this.pos.y = q.y0 + (suelo - q.y0) * f;
      this.nado = q.n0 * (1 - f);
      this.velY = 0; this.enSuelo = true;
      if (q.t >= 1) { this._sale = null; this.nado = 0; this.pos.y = suelo; }
    } else {
      // Suelo, gravedad y salto
      if (this.enSuelo && this.sube && mojado < 0.6) { this.velY = 6.2; this.enSuelo = false; }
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
    }
    this.ojos = OJOS + (OJOS_NADO - OJOS) * this.nado;
    // ¿Dejó de hacer pie? (caminando mar adentro, o al caer al agua desde un muelle)
    if (suelo < -HONDO && this.pos.y + this.ojos < 0.46) {
      this.nadando = true; this.buceo = false; this._sale = null; this.enSuelo = false;
      this.velY = THREE.MathUtils.clamp(this.velY, -4.5, 1);
    }
    const v = this.vel.length();
    if (this.enSuelo) this.pasos += v * dt;
    this._camara();
  }

  /** Nado en superficie (snorkel) y buceo libre. La variable que manda es la altura de los ojos. */
  _nada(dt, ad, la, corre, sr, cr) {
    let ojo = this.pos.y + this.ojos;
    const sube = this.sube ? 1 : 0, baja = this.baja ? 1 : 0;
    const clavado = ad > 0.25 && this.incl < -0.62;            // mirar hacia abajo y avanzar
    if (!this.buceo && (clavado || baja)) this.buceo = true;

    // Velocidad deseada: en superficie, horizontal; buceando, hacia donde se mira
    const tope = (corre ? 3.3 : 1.75) * (this.buceo ? 1.06 : 1);
    let ox, oy = 0, oz;
    if (this.buceo) {
      const ci = Math.cos(this.incl), si = Math.sin(this.incl);
      ox = sr * ci * ad + cr * la; oz = -cr * ci * ad + sr * la; oy = si * ad + (sube - baja) * 0.75;
    } else { ox = sr * ad + cr * la; oz = -cr * ad + sr * la; }
    const lo = Math.hypot(ox, oy, oz);
    if (lo > 1) { ox /= lo; oy /= lo; oz /= lo; }
    // Braceo: el empuje llega en pulsos suaves, como al patalear
    this.brazada += dt * (2.2 + Math.min(lo, 1) * (corre ? 5.5 : 3.2));
    const pulso = 1 + 0.16 * Math.sin(this.brazada) * Math.min(lo, 1);
    const a = 1 - Math.exp(-dt * 2.4);                          // inercia del agua
    this.vel.x += (ox * tope * pulso - this.vel.x) * a;
    this.vel.y += (oz * tope * pulso - this.vel.y) * a;

    // Avance horizontal: muros y muelles empujan; la orilla somera pone de pie; la roca alta detiene
    let nx = this.pos.x + this.vel.x * dt, nz = this.pos.z + this.vel.y * dt;
    if (this.col) { const r = this.col.empuja(nx, ojo - 0.9, nz, RADIO, 1.3); nx = r.x; nz = r.z; }
    let sd = this._suelo(nx, nz, ojo - 0.1), pie = false;
    if (sd > -SOMERO) {
      if (sd <= 0.9) pie = true;                                // playa, bajo o plataforma a ras de agua
      else {                                                    // pared: resbala a lo largo
        const sx = this._suelo(nx, this.pos.z, ojo - 0.1), sz = this._suelo(this.pos.x, nz, ojo - 0.1);
        if (sx <= -SOMERO) { nz = this.pos.z; sd = sx; this.vel.y *= 0.2; }
        else if (sz <= -SOMERO) { nx = this.pos.x; sd = sz; this.vel.x *= 0.2; }
        else { nx = this.pos.x; nz = this.pos.z; sd = this._suelo(nx, nz, ojo - 0.1); this.vel.multiplyScalar(0.2); }
      }
    }
    this.pos.x = nx; this.pos.z = nz;

    if (pie) {                                                  // a hacer pie
      this.nadando = false; this.buceo = false; this.caraDentro = false;
      this._sale = { t: 0, y0: this.pos.y, n0: this.nado };
      this.velY = 0; this.enSuelo = true;
      this._camara();
      return;
    }

    // Vertical
    if (this.buceo) {
      this.velY += (oy * tope - this.velY) * a;
      if (Math.abs(oy) < 0.05 && ojo > -1.6) this.velY += 0.55 * dt;       // cerca de la superficie, el cuerpo sube solo
      ojo += this.velY * dt;
      if (ojo >= SNORKEL - 0.03 && !baja && !clavado) {                    // llegó arriba: vuelve a flotar
        this.buceo = false;
        this.velY = Math.min(this.velY, 1.1);
        this.caraDentro = this.incl < -0.14;
      } else if (ojo > SNORKEL) { ojo += (SNORKEL - ojo) * (1 - Math.exp(-dt * 7)); this.velY = Math.min(this.velY, 0); }   // mete la cabeza sin brinco
    } else {
      // A flote: resorte amortiguado hacia el nivel de la cabeza (fuera, o dentro si mira hacia abajo)
      if (this.incl < -0.30) this.caraDentro = true; else if (this.incl > -0.14) this.caraDentro = false;
      const nivel = (this.caraDentro ? SNORKEL : FLOTE) + Math.sin(this._reloj * 1.25) * 0.022 + Math.sin(this._reloj * 0.71 + 1.3) * 0.012;
      const w = 4.6, pasos = dt > 0.034 ? 3 : 1, h = dt / pasos;
      for (let i = 0; i < pasos; i++) { this.velY += (-(ojo - nivel) * w * w - 2 * w * this.velY) * h; ojo += this.velY * h; }
    }
    // El fondo (y lo que otras capas pongan como piso) no se atraviesa: empuja hacia arriba con suavidad
    const piso = sd + HOLGURA;
    if (ojo < piso) { ojo += (piso - ojo) * (1 - Math.exp(-dt * 14)); if (this.velY < 0) this.velY *= Math.exp(-dt * 9); }

    this.nado = Math.min(1, this.nado + dt * 2.2);
    this.ojos = OJOS + (OJOS_NADO - OJOS) * this.nado;
    this.pos.y = ojo - this.ojos;
    this.enSuelo = false;
    this._camara();
  }

  _camara(libre = false) {
    const v = this.vel.length();
    const pie = 1 - this.nado;
    const bamboleo = libre ? 0 : Math.sin(this.pasos * 4.2) * 0.022 * Math.min(1, v / 2) * pie;
    this.cam.position.set(this.pos.x, this.pos.y + (libre ? 0 : this.ojos) + bamboleo, this.pos.z);
    // Nadando, un balanceo mínimo al ritmo del braceo
    const balanceo = libre ? 0 : Math.sin(this.brazada * 0.5) * 0.012 * Math.min(1, v / 1.5) * this.nado;
    this.cam.rotation.set(this.incl, -this.rumbo, balanceo, 'YXZ');
    this.sumergido = this.cam.position.y < (this.medio?.nivel ?? 0);
    this.profOjos = this.sumergido ? Math.max(0, -this.cam.position.y) : 0;
  }

  /** Posición en coordenadas de mapa. */
  get mapa() { return { e: this.pos.x, n: -this.pos.z, h: this.pos.y, rumbo: (THREE.MathUtils.radToDeg(this.rumbo) % 360 + 360) % 360 }; }
}
