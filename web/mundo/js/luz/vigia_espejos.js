// RLR · Isla La Encantada — Ricardo López Reyero
// El vigía de los espejos: sabe dónde está cada uno de los más de dos mil de la isla y decide, cuadro por cuadro, cuáles reflejan.
// Reflejar es volver a dibujar el mundo, así que sólo trabaja el que de verdad se está viendo. Cuatro preguntas, de la más barata a la más cara:
//   1. ¿Está cerca?        La isla va en casillas de 24 m: sólo se revisan las de alrededor. Un espejo grande cuenta desde más lejos.
//   2. ¿Da hacia acá?      De espaldas o de canto no refleja nada.
//   3. ¿Cuánto ocupa?      Qué parte de la pantalla llena su luna. El que más llena, primero; el de en medio de tres hojas (`triple`) pesa más.
//   4. ¿Hay algo en medio? Un rayo de los ojos a la luna: muros y pisos tapan, el vidrio no. Se pregunta a unos pocos por cuadro y se recuerda.
// A los lugares que sobran se les dan los espejos cercanos que están a la espalda: no cuestan (no salen en pantalla) y al voltear ya están.
// `ritmo` cuida al equipo: si los cuadros se alargan, el espejo principal sigue en cada cuadro y los demás se turnan; lo último que baja es la nitidez.
import * as THREE from 'three';

const CASILLA = 24, OTRA_VEZ = 0.35, RAYOS = 5, MUEBLE = 0.62;      // segundos que vale lo que dijo un rayo · espejos que se preguntan por cuadro · lo más que sale el mueble de un espejo
const ASOMA = [[0, 0], [-0.4, 0], [0.4, 0], [0, 0.42], [0, -0.42]];      // de la luna: en medio, a los lados, arriba y abajo
const RITMOS = [{ cada: 1, escala: 1 }, { cada: 2, escala: 1 }, { cada: 3, escala: 0.85 }, { cada: 4, escala: 0.7 }];
const _pv = new THREE.Matrix4(), _ojo = new THREE.Vector3(), _b = new THREE.Vector3(), mayor = (a, b) => b.nota - a.nota;

export class Vigia {
  constructor(colisiones, { alcance = 22, ritmo = 0 } = {}) {
    this.col = colisiones; this.alcance = alcance; this.casillas = new Map(); this.todos = []; this.cerca = []; this.van = []; this.t = 0; this.toca = 0;
    this.minimo = ritmo; this.nivel = ritmo; this.lento = 1 / 60; this.holgado = 0;
  }

  /** Un espejo más: { pos: centro, frente: hacia dónde ve, ancho, alto }. Lo demás lo lleva el vigía. */
  agrega(e) {
    e.alcance = Math.min(this.alcance * 1.6, this.alcance * (0.45 + 0.28 * Math.max(e.ancho, e.alto))); e.nota = 0; e.llena = 0; e.libre = false; e.rayo = -9; e.claro = 0; e.vivo = false;
    const k = Math.floor(e.pos.x / CASILLA) * 4096 + Math.floor(e.pos.z / CASILLA); if (!this.casillas.has(k)) this.casillas.set(k, []);
    this.casillas.get(k).push(e); this.todos.push(e); this.toca = 0; return e;
  }

  /** Qué parte de la pantalla llena (0…1). */
  _llena(e) {
    const m = _pv.elements, h = e.ancho / 2, v = e.alto / 2, dx = e.frente.z * h, dz = -e.frente.x * h; let x0 = 9, x1 = -9, y0 = 9, y1 = -9, atras = 0;
    for (let i = 0; i < 4; i++) {
      const s = i & 1 ? 1 : -1, x = e.pos.x + dx * s, y = e.pos.y + (i & 2 ? v : -v), z = e.pos.z + dz * s; let w = m[3] * x + m[7] * y + m[11] * z + m[15]; if (w < 0.05) { atras++; w = 0.05; }
      const a = (m[0] * x + m[4] * y + m[8] * z + m[12]) / w, b = (m[1] * x + m[5] * y + m[9] * z + m[13]) / w; x0 = Math.min(x0, a); x1 = Math.max(x1, a); y0 = Math.min(y0, b); y1 = Math.max(y1, b);
    }
    if (atras === 4) return 0; return Math.max(0, Math.min(1, x1) - Math.max(-1, x0)) * Math.max(0, Math.min(1, y1) - Math.max(-1, y0)) / 4;
  }

  /** ¿Se ve la luna desde los ojos? Empieza por el punto por el que se vio la última vez. */
  _sinMuro(e) {
    for (let i = 0; i < ASOMA.length; i++) {
      const k = (e.claro + i) % ASOMA.length, q = ASOMA[k], l = q[0] * e.ancho;
      _b.set(e.pos.x + e.frente.z * l + e.frente.x * 0.08, e.pos.y + q[1] * e.alto, e.pos.z - e.frente.x * l + e.frente.z * 0.08);
      if (!this.col || !this.col.tapado(_ojo, _b, 0.05, true)) { e.claro = k; return true; }
    }
    // el mueble que lo carga (un tocador, un lavabo) se toca como un solo bulto y se comería la luna: se pregunta otra vez desde el canto de ese mueble
    _b.copy(e.pos).addScaledVector(e.frente, MUEBLE); return (_ojo.x - _b.x) * e.frente.x + (_ojo.z - _b.z) * e.frente.z > 0.05 && !this.col.tapado(_ojo, _b, 0.05, true);
  }

  /** Los espejos que toca encender ahora: primero los que se ven, del que más llena al que menos; luego los de la espalda. A lo más `cupo`. */
  mira(camara, dt, cupo) {
    this.t += dt; const t = this.t, van = this.van; van.length = 0; _ojo.setFromMatrixPosition(camara.matrixWorld); _pv.multiplyMatrices(camara.projectionMatrix, camara.matrixWorldInverse); if (!cupo) return van;
    if ((this.toca -= dt) <= 0) {                                     // 1. los de alrededor, cuatro veces por segundo
      this.toca = 0.25; this.cerca.length = 0; const n = Math.ceil(this.alcance * 1.6 / CASILLA), cx = Math.floor(_ojo.x / CASILLA), cz = Math.floor(_ojo.z / CASILLA);
      for (let i = cx - n; i <= cx + n; i++) for (let j = cz - n; j <= cz + n; j++) { const l = this.casillas.get(i * 4096 + j); if (l) for (const e of l) if (e.pos.distanceToSquared(_ojo) < (e.alcance + 2) ** 2) this.cerca.push(e); }
    }
    for (const e of this.cerca) {
      const dx = _ojo.x - e.pos.x, dy = _ojo.y - e.pos.y, dz = _ojo.z - e.pos.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz), n = dx * e.frente.x + dz * e.frente.z; e.nota = e.llena = 0;
      if (n < 0.03 || n < d * 0.04 || d > e.alcance + (e.vivo ? 1 : 0)) continue;                     // 2.
      e.llena = this._llena(e); const ve = e.llena > (e.vivo ? 0.0006 : 0.0014);               // 3.
      e.nota = (ve ? 1 + e.llena * (e.triple ? 1.6 : 1) : 0.5 / (1 + d)) * (e.vivo ? 1.15 : 1); if (!ve) e.llena = 0;
      van.push(e);
    }
    van.sort(mayor); let rayos = RAYOS, n = 0;
    for (let i = 0; i < van.length && n < cupo; i++) {                // 4.
      const e = van[i]; if (t - e.rayo > OTRA_VEZ) { if (rayos <= 0) { if (t - e.rayo > 1.5) e.libre = false; } else { rayos--; e.rayo = t + (e.pos.x * 7.3 % 1) * 0.05; e.libre = this._sinMuro(e); } }
      if (e.libre) van[n++] = e;
    }
    van.length = n; return van;
  }

  /** Cada cuánto y con qué nitidez se renuevan, según cómo va el equipo. `trabajan`: cuántos espejos se ven ahora. */
  ritmo(dt, trabajan) {
    if (trabajan && dt > 0 && dt < 0.25) {
      this.lento += (dt - this.lento) * 0.08;
      if (this.lento > 1 / 36) { this.holgado = 0; this.prisa = (this.prisa || 0) + dt; if (this.prisa > 0.7 && this.nivel < 3) { this.nivel++; this.prisa = 0; } }
      else if (this.lento < 1 / 50) { this.prisa = 0; this.holgado += dt; if (this.holgado > 4 && this.nivel > this.minimo) { this.nivel--; this.holgado = 0; } }
    }
    return RITMOS[this.nivel];
  }
}
