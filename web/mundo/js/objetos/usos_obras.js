// RLR · Isla La Encantada — Ricardo López Reyero
// Las obras: quién mueve cada cosa que se usa. La tabla (usos_tabla.js) dice QUÉ se usa y con qué palabras; aquí está el CÓMO, una obra
// por cada manera de moverse. Las llama capa_usos.js; ninguna busca nada ni guarda lista propia.
//
// Una obra es { nivel?, usa?, arma?, cuadro?, sigue?, fin? } y recibe la cosa `c`:
//   c.fila  su renglón de la tabla      c.m     su marco en el mundo (matriz)      c.pos  el punto que se mira
//   c.uso   0 en reposo, 1 en uso       c.k     de 0 a 1, cuánto va la animación   c.d    cajón propio de la obra (lo que quiera recordar)
//   usa(c)       al tocarla; si devuelve false no cambia de estado        arma(c)  la primera vez: baja y estrena lo que haga falta
//   cuadro(c, u, dt, t)  cada cuadro mientras se mueve (u = c.k suavizado)    sigue(c) true si se sigue moviendo aunque ya llegó
//   fin(c)       cuando se detiene      empieza(c)  justo antes de moverse, ya con todo cargado      asoma(c, si)  al acercarse o alejarse uno
// Reglas: nada de crear objetos dentro de `cuadro`; todo movimiento por dt; el azar, por U.r.en(c.id).
import * as THREE from 'three';
import { mando, ventanas, recortes } from '../materiales/mando.js';

const { degToRad, clamp } = THREE.MathUtils;
const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _m = new THREE.Matrix4(), _e = new THREE.Euler(0, 0, 0, 'YXZ'), _uno = new THREE.Vector3(1, 1, 1);
const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1);
const suave = u => u * u * (3 - 2 * u), rebasa = u => { const v = 1 - u; return 1 - v * v * v * (1 + 1.4 * u) + 0.10 * Math.sin(Math.PI * u) * v; };       // llega, se pasa tantito y asienta
/** (x, y, z) del marco de la fábrica (z arriba) → punto local de la escena. */
const aqui = (v, p) => v.set(p[0], p[2], -p[1]);

/** Cuántas veces toca en este cuadro algo que pasa cada `cada` segundos (igual a 20 que a 120 cuadros por segundo). */
const tocan = (d, dt, cada) => { d.falta = Math.min(0.25, (d.falta || 0) + dt); const n = Math.floor(d.falta / cada); d.falta -= n * cada; return n; };

export function creaObras(U) {
  const { mundo } = U, capas = mundo.capas;

  // ── Luz, fuego y humo ──
  const luz = {
    /** Mientras nadie la toca, la luz va con la hora; las `siempre` (tele, fogata) están prendidas todo el día y las `apagada` (la de leer) esperan a que alguien las prenda. */
    nivel: c => c.fila.apagada ? 0 : c.fila.siempre || mundo.amb.luces > 0.3 ? 1 : 0,
    arma(c) {
      const f = c.fila, k0 = c.uso ? (f.siempre ? 1 : mundo.amb.luces) : 0;
      c.d.tope = k0 || 1; c.d.ficha = mando.pon(c.id, c.centro || c.pos, f.alcance + (c.ancho || 0), k0); U.reparte();
      // Un fuego que estaba prendido de día casi no alumbraba: se apaga desde ahí, sin dar un destello
      c.d.brillo = f.siempre ? Math.max(0.12, mundo.amb.luces) : 1;
      if (f.alumbra || c.ancla) c.d.luz = capas.luces?.fija?.(c.pos, k0 * c.d.brillo, { fuerza: f.alumbra || 0.1, alcance: c.ancla ? 26 : 6 });
      if (c.uso && c.d.luz?.nueva) c.d.luz.fijo = c.d.brillo = 0;     // brillaba sin alumbrar (una vela de noche): al apagarla no debe estrenar una luz sólo para quitarla
    },
    usa(c) {
      const f = c.fila; if (!c.uso) { c.d.tope = f.viva || 1; c.d.brillo = (f.siempre ? Math.max(0.12, mundo.amb.luces) : 1) / c.d.tope; }
      if (f.humo && c.uso) for (let i = 0; i < 9; i++) U.sopla('humo', c.pos.x, c.pos.y + 0.02, c.pos.z, 0, 0.16 + 0.03 * i, 0, 1.3 + 0.16 * i, f.chispas ? 0.16 : 0.045, i * 0.07);
      if (f.chispas && !c.uso) for (let i = 0; i < 14; i++) U.sopla('chispa', c.pos.x, c.pos.y, c.pos.z, (U.r() - 0.5) * 0.7, 0.8 + U.r() * 1.1, (U.r() - 0.5) * 0.7, 0.5 + U.r() * 0.7, 0.014, i * 0.05);
    },
    cuadro(c, u) { const n = c.d.tope * u; c.d.ficha.nivel = n; if (c.d.luz) c.d.luz.fijo = n * c.d.brillo; },
  };
  const humea = {
    cuadro(c, u, dt) {
      if (!c.uso) return; const r = U.r, f = c.fila;
      if (f.sale === 'aire') _v.set(0, 0, -1).applyQuaternion(c.giro);
      for (let n = tocan(c.d, dt, f.cada); n-- > 0;) {
        const antes = n * f.cada;                                      // los de un mismo cuadro nacen repartidos en el tiempo: la hebra sale pareja
        if (f.sale === 'aire') U.sopla('vapor', c.pos.x + _v.x * 0.1, c.pos.y, c.pos.z + _v.z * 0.1, _v.x * 1.6 + (r() - 0.5) * 0.3, -0.35 + (r() - 0.5) * 0.3, _v.z * 1.6 + (r() - 0.5) * 0.3, 0.30, 0.028, antes);
        else if (f.sale === 'humo') U.sopla('humo', c.pos.x, c.pos.y, c.pos.z, (r() - 0.5) * 0.008, 0.13, (r() - 0.5) * 0.008, 2.6, 0.014, antes);
        else U.sopla('vapor', c.pos.x, c.pos.y, c.pos.z, (r() - 0.5) * 0.05, 0.30, (r() - 0.5) * 0.05, 1.2, 0.05, antes);
      }
    },
    sigue: c => !!c.uso,
  };
  const aspas = { nivel: c => capas.brisa.prendido(c.ancla.i) ? 1 : 0, usa(c) { capas.brisa.pon(c.ancla.i, !c.uso); } };

  // ── Abrir ──
  const abre = {
    usa: c => c.uso || !c.fila.caja || recortes.cuantos < recortes.CUPO,
    asoma(c, si) { if (c.fila.caja) { if (si) recortes.pon(c.id, c.m, c.fila.caja); else recortes.quita(c.id); } },      // de lejos no gasta recorte: se ve cerrado
    async arma(c) {
      const f = c.fila; c.d.partes = [];
      const g = U.grupo(c);
      for (const p of f.piezas) {
        const h = await U.conjunto(p.que, c.id); g.add(h); c.d.partes.push({ h, p });
      }
      if (f.quita) c.d.suelto = await U.aparta(c, f.quita);
      await U.estrena(g);
    },
    empieza(c) { c.grupo.visible = true; if (c.fila.caja) recortes.pon(c.id, c.m, c.fila.caja); c.d.suelto?.quita(); if (c.fila.paso) mundo.capas.servicios?.puerta(c.pos, !!c.uso); },
    cuadro(c, u) {
      for (const { h, p } of c.d.partes) {
        if (p.sale) h.position.z = -p.sale * (c.uso ? rebasa(c.k) : u);                             // el frente del mueble (+Y de la fábrica) es −Z aquí… 
        else if (p.gira) { const k = suave(clamp((c.k - (p.tarda || 0)) / (1 - (p.tarda || 0)), 0, 1)); h.position.set(p.eje[0], 0, -p.eje[1]); h.rotation.y = degToRad(p.gira) * k; _v.set(-p.eje[0], 0, p.eje[1]).applyAxisAngle(Y, h.rotation.y); h.position.add(_v); }
        h.updateMatrix();
      }
    },
    fin(c) { if (!c.uso) { c.grupo.visible = false; if (c.fila.caja) recortes.quita(c.id); c.d.suelto?.pon(); } },
  };
  const lee = { usa: () => 'mueve', empieza(c) { c.d.t = 0; }, cuadro(c, u, dt) { c.d.t += dt; }, sigue: c => c.d.t < 0.4 };       // sólo se lee: la frase sale de `dice`
  const corre = {
    arma(c) { const v = c.ancla; c.d.v = ventanas.pon(c.id, v.pos, v.eje, v.mitad, v.izq, v.der); U.reparte(); },
    cuadro(c, u) { c.d.v.nivel = u; },
    fin(c) { if (!c.uso) { ventanas.quita(c.id); c.d.v = null; c.armada = null; U.reparte(); } },
  };

  // ── Servir y tomar ──
  /** De la mesa a la boca y de regreso: `m0` = dónde está servido (mundo), u = 0 en la mesa … 1 en la mano; `inclina` 0…1 al beber. */
  function enMano(o, m0, u, inclina) {
    U.ojos(_w); _e.set(mundo.jugador.incl, -mundo.jugador.rumbo, 0); _q2.setFromEuler(_e);
    m0.decompose(o.position, o.quaternion, o.scale); o.position.y += Math.sin(Math.PI * u) * 0.06;
    // Se acomoda por el borde del vaso, no por su base: así una copa alta y una tacita llegan igual a la boca
    _v.set(0.13 - 0.12 * inclina, -0.105 + 0.022 * inclina, -0.42 + 0.17 * inclina).applyQuaternion(_q2).add(_w);
    _e.set(0, -mundo.jugador.rumbo, 0); _q2.setFromEuler(_e).multiply(_q.setFromAxisAngle(X, 0.95 * inclina));
    _v.sub(_w.set(0, o.userData.alto || 0.12, 0).applyQuaternion(_q2));
    o.position.lerp(_v, u); o.quaternion.slerp(_q2, u); o.updateMatrix();
  }
  /** Un sorbo completo dura 2.3 s: sube, se inclina, baja. */
  const SORBO = 2.3, tramo = (t, a, b) => suave(clamp((t - a) / (b - a), 0, 1));
  const nivelBebida = (o, n) => { for (const h of o.children) if (h.userData.bebida) { const y0 = h.userData.piso; h.scale.y = Math.max(0.02, n); h.position.y = y0 * (1 - h.scale.y); h.visible = n > 0.03; h.updateMatrix(); } };
  function sorbo(c, o, m0, dt) {
    const s = c.d; s.t += dt; enMano(o, m0, tramo(s.t, 0, 0.55) * (1 - tramo(s.t, 1.75, SORBO)), tramo(s.t, 0.6, 0.95) * (1 - tramo(s.t, 1.35, 1.7)));
    if (!s.sono && s.t > 0.85) { s.sono = true; U.toca('sorbo', U.ojos(_w), 0.7); }
    const n0 = 1 - s.sorbos / s.de, n1 = 1 - (s.sorbos + 1) / s.de; nivelBebida(o, n0 + (n1 - n0) * tramo(s.t, 0.85, 1.35));
    if (s.t < SORBO) return true;
    s.t = -1; s.sono = false; s.sorbos++; U.toca('copa_mesa', c.pos, 0.5); return false;
  }
  const toma = {                                                       // lo que ya está servido en la mesa: tres sorbos y se pide otro
    texto: c => c.d.t >= 0 && c.d.t < SORBO ? '' : c.d.sorbos >= 3 ? c.fila.texto[1] : c.fila.texto[0],
    async arma(c) {
      Object.assign(c.d, { t: -1, sorbos: 0, de: 3 });
      const s = await U.aparta(c, c.fila.solo || c.caja), g = U.grupo(c, true); for (const h of U.mallas(s.piezas, true)) g.add(h);
      g.userData.alto = c.caja[5] * c.escala; c.d.suelto = s; await U.estrena(g);
    },
    usa(c) {
      const s = c.d; if (s.t >= 0) return false;
      if (s.sorbos >= 3) { s.sorbos = 0; U.toca(c.fila.suena[1], c.pos); nivelBebida(c.grupo, 1); s.suelto.pon(); c.grupo.visible = false; return 'quieto'; }
      s.t = 0; return 'mueve';
    },
    empieza(c) { c.d.suelto.quita(); c.grupo.visible = true; },
    cuadro(c, u, dt) { if (c.d.t >= 0) sorbo(c, c.grupo, c.m, dt); },
    sigue: c => c.d.t >= 0,
  };
  const sirve = {                                                      // la jarra, la cafetera: sirven un vaso y te lo tomas
    texto: c => c.d.t >= 0 ? '' : c.fila.texto[c.uso],
    async arma(c) {
      const f = c.fila, cual = typeof f.sirve === 'string' ? f.sirve : f.sirve[c.nombre], d = Array.isArray(f.donde) ? f.donde : f.donde[c.nombre];
      Object.assign(c.d, { t: -1, sorbos: 0, de: 1, falta: 0, m0: new THREE.Matrix4().compose(aqui(new THREE.Vector3(), d), new THREE.Quaternion(), _uno).premultiply(c.m) });
      const g = U.grupo(c, true); g.add(...(await U.conjunto('uso_trago', c.id, cual, true)).children); g.userData.alto = 0.12;
      c.d.p = new THREE.Vector3().setFromMatrixPosition(c.d.m0); await U.estrena(g);
    },
    usa(c) { if (c.d.t >= 0) return false; if (!c.uso) return true; c.d.t = 0; return 'mueve'; },
    empieza(c) { c.grupo.visible = true; },
    cuadro(c, u, dt) {
      const s = c.d, f = c.fila, r = U.r;
      if (s.t >= 0) { if (!sorbo(c, c.grupo, s.m0, dt)) { c.uso = 0; c.k = c.meta = 0; s.sorbos = 0; c.grupo.visible = false; } return; }
      s.m0.decompose(c.grupo.position, c.grupo.quaternion, c.grupo.scale); c.grupo.scale.multiplyScalar(tramo(c.k, 0, 0.14)); c.grupo.updateMatrix();
      nivelBebida(c.grupo, tramo(c.k, 0.22, 0.95));
      if (c.k > 0.2 && c.k < 0.9) for (let n = tocan(s, dt, 0.012); n-- > 0;) { U.sopla('gota', s.p.x + (r() - 0.5) * 0.006, s.p.y + f.chorro, s.p.z + (r() - 0.5) * 0.006, 0, -0.25, 0, 0.13, 0.011, n * 0.012); }
      if (f.vapor && c.k > 0.5 && (s.humo = (s.humo || 0) - dt) <= 0) { s.humo = 0.13; U.sopla('vapor', s.p.x, s.p.y + 0.07, s.p.z, (r() - 0.5) * 0.03, 0.13, (r() - 0.5) * 0.03, 1.4, 0.045, 0); }
    },
    sigue: c => c.d.t >= 0 || (c.uso && c.fila.vapor && U.cerca(c, 6)),
  };

  // ── Tomar una pieza y moverla ──  (la pieza sale de su lote sólo la primera vez que alguien la toca)
  const conPieza = (caja, mueve, extra = {}) => ({
    async arma(c) {
      const s = await U.aparta(c, caja?.(c) || c.caja, c.fila.mats), g = U.grupo(c), h = new THREE.Group(); h.matrixAutoUpdate = false; h.add(...U.mallas(s.piezas)); g.add(h);
      c.d.h = h; c.d.suelto = s; if (extra.alArmar) await extra.alArmar(c, g); await U.estrena(g);
    },
    empieza(c) { c.d.suelto.quita(); c.grupo.visible = true; c.d.t = 0; extra.empieza?.(c); },
    cuadro(c, u, dt, t) { c.d.t += dt; mueve(c, c.d.h, u, dt, t); c.d.h.updateMatrix(); },
    ...extra.obra,
  });
  const vuelve = c => { c.d.suelto.pon(); c.grupo.visible = false; }, unaVez = seg => ({ usa: () => 'mueve', sigue: c => c.d.t < seg, fin: vuelve });       // se toca, hace lo suyo y regresa a su lote
  const gira = conPieza(null, (c, h, u, dt) => { const s = c.d; s.v *= Math.exp(-dt * 0.85); s.a += s.v * dt; if (c.fila.eje === 'frente') h.quaternion.setFromAxisAngle(Z, s.a); else { h.position.copy(s.c0).applyAxisAngle(Y, s.a).negate().add(s.c0); h.quaternion.setFromAxisAngle(Y, s.a); } }, {
    alArmar(c) { const b = new THREE.Box3(); for (const o of c.d.h.children) { o.geometry.computeBoundingBox(); b.union(o.geometry.boundingBox); } c.d.c0 = b.getCenter(new THREE.Vector3()); c.d.c0.y = 0; c.d.a = 0; c.d.v = 0; },
    empieza(c) { c.d.v = Math.min(11, c.d.v + (c.fila.eje === 'frente' ? 3.4 : 6)); }, obra: { usa: () => 'mueve', sigue: c => c.d.v > 0.02 } });
  const sacude = conPieza(null, (c, h) => { const t = c.d.t, u = tramo(t, 0, 0.2) * (1 - tramo(t, 0.75, 1.0)); h.position.set(0, 0.10 * u, 0.02 * u); h.rotation.set(0, 0, 0.42 * u * Math.sin(t * 36)); }, { obra: unaVez(1.0) });
  const aprieta = conPieza(() => [-0.02, -0.02, 0.0465, 0.02, 0.02, 0.06], (c, h) => { const t = c.d.t; h.position.y = -0.007 * tramo(t, 0, 0.05) * (1 - tramo(t, 0.09, 0.22)); }, { obra: unaVez(0.25) });
  const golpea = conPieza(null, (c, h) => { const t = c.d.t, u = tramo(t, 0, 0.22) * (1 - tramo(t, 0.6, 1.0)), g = tramo(t, 0.22, 0.34) * (1 - tramo(t, 0.36, 0.55)); h.position.set(0.03 * u - 0.045 * g, 0.075 * u, 0); h.rotation.z = 0.35 * g; }, { obra: { ...unaVez(1.0), retraso: 0.3 } });
  const voltea = conPieza(null, (c, h, u) => { const a = Math.PI * (c.uso ? u : 2 - u), y = (c.caja[2] + c.caja[5]) / 2; _v.set(0, y, 0).applyAxisAngle(X, a); h.rotation.x = a; h.position.set(0, y - _v.y + 0.05 * Math.sin(Math.PI * u), -_v.z); }, { obra: { texto: c => c.fila.texto[0] } });
  const late = conPieza(null, (c, h, u, dt, t) => { const p = c.uso ? Math.max(0, Math.sin(t * 10.47)) ** 6 : 0; h.scale.setScalar(1 + 0.022 * p); h.position.y = 0; if (c.uso && (c.d.falta = (c.d.falta || 0) - dt) <= 0 && U.cerca(c, 8)) { c.d.falta = 0.6; U.sopla('nota', c.pos.x + (U.r() - 0.5) * 0.1, c.pos.y + 0.08, c.pos.z + (U.r() - 0.5) * 0.1, (U.r() - 0.5) * 0.16, 0.22, (U.r() - 0.5) * 0.16, 1.9, 0.075, 0); } }, { obra: { sigue: c => c.uso && U.cerca(c, 22), fin: c => { if (!c.uso) vuelve(c); } } });
  const contesta = conPieza(c => c.fila.auricular[c.nombre], (c, h) => { const u = tramo(c.d.t, 0, 0.4) * (1 - tramo(c.d.t, 2.8, 3.2)); h.position.set(0, 0.14 * u + 0.004 * Math.sin(c.d.t * 9) * u, 0.05 * u); h.rotation.set(0.5 * u, 0, 0.55 * u); }, { obra: { ...unaVez(3.3), dice: 2.4 } });
  const rueda = {                                                      // la pelota: bota, rueda, choca y se queda donde quedó
    async arma(c) { const s = await U.aparta(c, c.caja), g = U.grupo(c, true); g.add(...U.mallas(s.piezas)); Object.assign(c.d, { suelto: s, v: new THREE.Vector3(), p: new THREE.Vector3(), q: new THREE.Quaternion(), r: 0.177 * c.escala, quieta: 0 }); c.m.decompose(c.d.p, c.d.q, _v); c.d.p.y += c.d.r; c.d.agua = c.d.p.y - mundo.jugador._suelo(c.d.p.x, c.d.p.z, c.d.p.y) > c.d.r + 0.25 ? c.d.p.y : -Infinity;      // si estaba flotando, ésa es la altura del agua
      await U.estrena(g); },
    usa(c) { return 'mueve'; },
    empieza(c) { const s = c.d, a = mundo.jugador.rumbo; s.suelto.quita(); c.grupo.visible = true; s.quieta = 0; s.v.set(Math.sin(a) * 3.4, 2.7, -Math.cos(a) * 3.4); },
    cuadro(c, u, dt) {
      const s = c.d, h = Math.min(dt, 0.04), j = mundo.jugador;
      s.v.y -= 7.5 * h; s.v.multiplyScalar(Math.exp(-h * 0.35));
      const nx = s.p.x + s.v.x * h, nz = s.p.z + s.v.z * h, muro = mundo.colisiones.empuja(nx, s.p.y - s.r - 0.45, nz, s.r, s.r * 2 + 0.5);
      if (Math.hypot(muro.x - nx, muro.z - nz) > 0.004) { _v.set(muro.x - nx, 0, muro.z - nz).normalize(); const d = s.v.x * _v.x + s.v.z * _v.z; if (d < 0) { s.v.x -= 1.6 * d * _v.x; s.v.z -= 1.6 * d * _v.z; } }
      const dx = muro.x - s.p.x, dz = muro.z - s.p.z; s.p.x = muro.x; s.p.z = muro.z; s.p.y += s.v.y * h;
      let piso = Math.max(j._suelo(s.p.x, s.p.z, s.p.y - s.r + 0.2), -0.05) + s.r, flota = piso < s.agua - 0.15;
      if (flota) piso = s.agua;
      if (s.p.y < piso) { s.p.y = piso; if (s.v.y < -0.7) { U.toca('pelota', s.p, clamp(-s.v.y / 5, 0.1, 0.7), 1.15); s.v.y *= flota ? -0.35 : -0.62; } else s.v.y = 0; s.v.x *= Math.exp(-h * 0.9); s.v.z *= Math.exp(-h * 0.9); }
      const giro = Math.hypot(dx, dz); if (giro > 1e-5) s.q.premultiply(_q.setFromAxisAngle(_v.set(dz / giro, 0, -dx / giro), giro / s.r));
      s.quieta = Math.hypot(s.v.x, s.v.z) < 0.09 && s.v.y === 0 ? s.quieta + dt : 0;
      const g = c.grupo; g.quaternion.copy(s.q); g.scale.setScalar(c.escala); g.position.set(0, -s.r, 0).applyQuaternion(s.q).add(s.p); g.updateMatrix(); c.pos.copy(s.p);
    },
    sigue: c => c.d.quieta < 0.4,
  };

  // ── Lo especial ──
  const disco = {
    async arma(c) {
      const g = U.grupo(c), d = await U.conjunto('uso_disco', c.id), brazo = new THREE.Group(), s = await U.aparta(c, [0.093, -0.115, 0.0885, 0.2, 0.14, 0.14], ['acero_pulido', 'satinado']);
      brazo.matrixAutoUpdate = false; brazo.add(...U.mallas(s.piezas)); g.add(d, brazo); Object.assign(c.d, { disco: d, brazo, suelto: s, v: 0, a: 0 }); await U.estrena(g);
    },
    empieza(c) { c.d.suelto.quita(); c.grupo.visible = true; },
    cuadro(c, u, dt) {
      const s = c.d, d = s.disco, b = s.brazo, a = degToRad(-18) * tramo(c.k, 0.15, 0.8), alza = 0.012 * Math.sin(Math.PI * clamp(c.k, 0, 1));
      s.v += ((c.uso ? 3.49 : 0) - s.v) * Math.min(1, dt * 1.6); s.a -= s.v * dt;                      // 33⅓ vueltas por minuto
      d.position.set(-0.05, 0.1026, 0); d.rotation.y = s.a; d.updateMatrix();
      _v.set(-0.165, 0, 0.11).applyAxisAngle(Y, a); b.position.set(0.165 + _v.x, alza, -0.11 + _v.z); b.rotation.y = a; b.updateMatrix();
    },
    sigue: c => c.uso ? U.cerca(c, 9) : c.d.v > 0.03,
  };
  const hojea = {
    texto: c => c.fila.texto[c.d.paginas ? 1 : 0],
    async arma(c) { const g = U.grupo(c), h = await U.conjunto('uso_hoja', c.id); g.add(h); c.d.h = h; c.d.paginas = 0; await U.estrena(g); },
    usa(c) { return 'mueve'; },
    empieza(c) { c.grupo.visible = true; c.d.t = 0; c.d.paginas++; },
    cuadro(c, u, dt) { const s = c.d; s.t += dt; const k = suave(clamp(s.t / c.fila.dura, 0, 1)); s.h.position.set(0, 0.0185 + 0.004 * Math.sin(Math.PI * k), 0); s.h.rotation.z = Math.PI * k; s.h.scale.x = 1 - 0.10 * Math.sin(Math.PI * k); s.h.updateMatrix(); },
    sigue: c => c.d.t < c.fila.dura, fin(c) { c.grupo.visible = false; },
  };
  const mira = {                                                       // el ojo se pega al lente: acerca unas cinco veces y se oscurece el contorno
    async arma(c) { c.d.suelto = await U.aparta(c, c.caja); c.d.desde = new THREE.Vector3(); },
    usa(c) {
      if (c.uso) return; const s = c.d, j = mundo.jugador; s.fov = mundo.camara.fov; s.desde.copy(j.pos); s.suelto.quita();      // con el ojo en el lente el telescopio no se ve
      _v.set(0, 0, -1).applyQuaternion(c.giro); s.r0 = j.rumbo; s.i0 = j.incl; s.gira = Math.atan2(Math.sin(Math.atan2(_v.x, -_v.z) - j.rumbo), Math.cos(Math.atan2(_v.x, -_v.z) - j.rumbo));
    },
    cuadro(c, u) {
      if (c.uso && c.k < 1) { mundo.jugador.rumbo = c.d.r0 + c.d.gira * u; mundo.jugador.incl = c.d.i0 * (1 - u); }      // la mirada se acomoda a donde apunta; después es tuya
      const cam = mundo.camara; if (c.uso && mundo.jugador.pos.distanceToSquared(c.d.desde) > 0.5) U.usa(c);
      cam.fov = c.d.fov + (13 - c.d.fov) * u; cam.updateProjectionMatrix(); U.lente(u);
    },
    sigue: c => !!c.uso, fin(c) { c.d.suelto.pon(); },
  };
  // Pedacitos conocidos por cualquiera: escalas, un arrullo y una tonada propia de la isla (grados en semitonos desde do central; 0.5 = medio pulso)
  const TONADAS = [[[0, 0], [4, 1], [7, 2], [12, 3], [11, 4], [7, 5], [9, 6], [4, 8]], [[7, 0], [9, 1], [7, 2], [4, 3], [5, 4], [4, 5], [2, 6], [0, 8]], [[-5, 0], [0, 1], [4, 2], [7, 3], [5, 4], [9, 5], [7, 6], [12, 8]], [[12, 0], [11, 1], [9, 2], [7, 3], [5, 4], [4, 5], [2, 6], [0, 8]]];
  const melodia = {
    texto: c => c.d.t < 3 ? '' : c.fila.texto[c.d.toca ? 1 : 0],
    async arma(c) {
      const g = U.grupo(c); c.d.teclas = []; c.d.toca = 0;
      for (let i = 0; i < 4; i++) { const t = new THREE.Mesh(U.cajita(0.0215, 0.0012, 0.092), U.sombraTecla()); t.matrixAutoUpdate = false; t.visible = false; g.add(t); c.d.teclas.push(t); }
      await U.estrena(g);
    },
    usa(c) { return 'mueve'; },
    empieza(c) { c.grupo.visible = true; c.d.t = 0; c.d.n = 0; c.d.tonada = TONADAS[c.d.toca++ % TONADAS.length]; for (const t of c.d.teclas) t.visible = false; },
    cuadro(c, u, dt) {                                                 // cada nota hunde su tecla (se oscurece) mientras suena
      const s = c.d, l = s.tonada; s.t += dt;
      while (s.n < l.length && s.t >= l[s.n][1] * 0.34 + 0.1) {
        const [st] = l[s.n], blanca = Math.round(st * 7 / 12), x = 0.62 - (23 + blanca) * 1.24 / 52 - 0.012, t = s.teclas[s.n % 4];
        U.toca('piano', c.pos, 0.75, 2 ** (st / 12)); _v.set(x, 0.12, -0.35).applyMatrix4(c.m); U.sopla('nota', _v.x, _v.y, _v.z, (U.r() - 0.5) * 0.12, 0.24, (U.r() - 0.5) * 0.12, 1.9, 0.08, 0); if (s.n % 4 === 0) U.toca('piano', c.pos, 0.4, 2 ** ((st - 12) / 12));
        t.position.set(x, 0.7176 - 1.002, -0.402); t.visible = true; t.userData.hasta = s.t + 0.3; t.updateMatrix(); s.n++;
      }
      for (const t of s.teclas) if (t.visible && s.t > t.userData.hasta) t.visible = false;
    },
    sigue: c => c.d.t < 3.6, fin(c) { c.grupo.visible = false; },
  };
  const riega = { retraso: 0.35,                                                    // llega la regadera, se inclina, llueve y se va; la planta queda regada
    texto: c => c.uso ? '' : c.fila.texto[0],
    async arma(c) { const g = U.grupo(c, true); g.add(...(await U.conjunto('uso_regadera', c.id)).children); c.d.p = new THREE.Vector3(); c.d.y = 0; await U.estrena(g); },
    empieza(c) {                                                       // del lado derecho de quien mira, con la roseta sobre la planta
      const s = c.d, alto = c.caja[5] * c.escala; s.alto = alto; s.y = -mundo.jugador.rumbo; s.ancho = Math.min(0.16, 0.6 * Math.max(c.caja[3], 0.08) * c.escala);
      s.p.set(0.05, 0, 0.02).applyAxisAngle(Y, s.y); _v.setFromMatrixPosition(c.m); s.p.add(_v); s.p.y += alto + 0.17; c.grupo.visible = true;
    },
    cuadro(c, u, dt) {
      const s = c.d, k = c.uso ? c.k : 0, g = c.grupo, ve = tramo(k, 0, 0.14) * (1 - tramo(k, 0.86, 1)), cae = tramo(k, 0.14, 0.30) * (1 - tramo(k, 0.74, 0.88)), r = U.r;
      g.visible = ve > 0.01; g.scale.setScalar(Math.max(0.01, ve)); g.position.copy(s.p); g.position.y += 0.05 * (1 - ve); _e.set(0, s.y, 0.62 * cae); g.quaternion.setFromEuler(_e); g.updateMatrix();
      if (cae < 0.6) return;
      for (let n = tocan(s, dt, 0.006); n-- > 0;) { const a = r() * 6.283, d = Math.sqrt(r()), cx = Math.cos(a) * d, cz = Math.sin(a) * d; U.sopla('gota', s.p.x + cx * 0.02, s.p.y - 0.01, s.p.z + cz * 0.02, cx * s.ancho * 2.2, -0.45, cz * s.ancho * 2.2, 0.20 + 0.12 * r(), 0.013, n * 0.006); }
    },
    fin(c) { c.grupo.visible = false; },
  };
  const burbujea = {
    arma(c) {                                                          // el conjunto va sobre el brocal; el tamaño de la tina se sabe por dónde están sus asientos
      let mejor = 1.36, cual = 0; const libre = U.asientos(c.pos, 8);
      for (const d of [1.36, 1.81, 3.81]) { _v.set(0, 0, d).applyMatrix4(c.m); let n = 0; for (const a of libre) if (Math.abs(Math.hypot(a.pos.x - _v.x, a.pos.z - _v.z) - (d - 0.5)) < 0.16) n++; if (n > cual) { cual = n; mejor = d; } }
      c.d.o = new THREE.Vector3(0, -0.07, mejor).applyMatrix4(c.m); c.d.r = mejor - 0.45;
    },
    cuadro(c, u, dt) {
      if (!c.uso) return; const r = U.r, o = c.d.o, R = c.d.r, borde = 5;
      for (let n = tocan(c.d, dt, 0.0055); n-- > 0;) {                 // la mitad sale de los chorros, en racimos; la otra, suelta por toda la tina
        const chorro = n & 1, a = chorro ? (Math.floor(r() * borde) + 0.5 + (r() - 0.5) * 0.35) / borde * 6.283 : r() * 6.283, d = R * (chorro ? 0.70 + 0.28 * r() : Math.sqrt(0.02 + 0.9 * r()));
        U.sopla('burbuja', o.x + Math.cos(a) * d, o.y - 0.02, o.z + Math.sin(a) * d, -Math.cos(a) * (chorro ? 0.22 : 0.05), 0.09 + r() * 0.10, -Math.sin(a) * (chorro ? 0.22 : 0.05), 0.5 + r() * 0.8, 0.010 + r() * r() * 0.026, n * 0.0055);
      }
      if (r() < dt * 5) U.sopla('vapor', o.x + (r() - 0.5) * c.d.r, o.y + 0.05, o.z + (r() - 0.5) * c.d.r, 0, 0.2, 0, 2.2, 0.22, 0);
    },
    sigue: c => c.uso && U.cerca(c, 16),
  };
  return { luz, humea, aspas, abre, lee, corre, toma, sirve, gira, sacude, aprieta, golpea, voltea, late, contesta, rueda, disco, hojea, mira, melodia, riega, burbujea };
}
