// RLR · Isla La Encantada — Ricardo López Reyero
// Archivado: así se tomaba y se servía antes de capa_bebidas.js (tres sorbos, el líquido encogía a lo alto). Vivía en objetos/usos_obras.js.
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

