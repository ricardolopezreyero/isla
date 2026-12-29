// RLR · Isla La Encantada — Ricardo López Reyero
// Los habitantes platican entre ellos. Cerca del visitante, dos que están juntos conversan (se lee sobre sus cabezas);
// a veces uno invita al otro a caminar, el otro acepta o no según su carácter (naturalidad.js: seAnima), y si acepta se
// van juntos por la calle. Una sola plática a la vez, para que se note sin estorbar. No gasta voz ni modelo de lenguaje.
// Para probar: mundo.capas.entre_ellos.junta(idA, idB, 'playa')
import * as N from './naturalidad.js';
import { gesto } from './molde_gente.js';

const CERCA = 13, JUNTOS = 2.7, A_CALLE = 45;      // metros: hasta dónde se busca, qué tan juntos y qué tan cerca de una calle para irse
const DIA = Math.floor(Date.now() / 864e5);

export async function monta(mundo) {
  const gente = mundo.capas.gente, charla = mundo.capas.charla;
  if (!gente?.personas?.length || !charla?.sobre) return { actualiza() {} };
  const raiz = document.querySelector('.charla'), nube = () => { const g = document.createElement('div'); g.className = 'ch-globo ellos oculto'; raiz.prepend(g); return g; };
  const globos = [nube(), nube()], yo = mundo.jugador.pos, vistos = new Map(), cercanos = [];
  let platica = null, espera = 8, reloj = 0, vez = 0;
  const seSabe = p => N.seLeAntoja(p, DIA, ['otro_lado']);

  // ── De qué hablan ──
  const TEMAS = [
    (a, b) => [[0, '¿Ya probaste algo rico?'], [1, `${b.antojo}. Pídelo, de veras.`], [0, `Yo ando con antojo de ${minus(a.antojo)}.`]],
    (a, b) => [[0, '¿Y tú a qué te dedicas?'], [1, `Soy ${b.oficio}.`], [0, `Mira, yo soy ${a.oficio}.`]],
    (a, b) => [[0, '¿Cuál es tu lugar favorito?'], [1, `Me quedo con ${b.rincon}.`], [0, 'Tienes buen ojo.']],
    (a, b) => [[0, `Tomé ${a.bebida} y me cambió el día.`], [1, `Yo soy más de ${sinUn(b.bebida)}.`], [0, 'Pues salud.']],
    (a, b) => [[0, `A mí me ${N.encanta(a.gustos[0])}.`], [1, `¿En serio? A mí, ${b.gustos[0]}.`], [0, 'Hay que hacer las dos cosas.']],
    (a, b) => [[0, '¿Cómo dormiste?'], [1, 'Con el puro sonido del mar.'], [0, 'Es que aquí se descansa distinto.']],
  ];
  const minus = t => t[0].toLowerCase() + t.slice(1), sinUn = t => t.replace(/^(un|una|unos|unas) /, '');
  function invitacion(a, b, lugar) {
    const e = N.nuevoEstado(); e.confianza = 2 + (a.id + b.id) % 3;
    const q = N.seAnima(e, b, lugar, { dia: DIA, hora: mundo.amb.hora }), va = q.va, a_ = N.CITAS[lugar].a;
    const si = ['¡Va! Vamos.', 'Sí, me hace falta caminar.', 'Claro, vamos platicando.'], no = { cansancio: 'Ahorita no, ando sin pilas.', espera: 'No puedo, estoy esperando a alguien.', turno: 'Estoy en turno, al rato.', otro_plan: 'Hoy no, ya tengo plan.', poca_confianza: 'Mejor otro día.' };
    return { va, lineas: va ? [[0, `¿Me acompañas ${a_}?`], [1, si[(a.id + b.id) % 3]]] : [[0, `¿Me acompañas ${a_}?`], [1, no[q.motivo] || 'Ahorita no, gracias.'], [0, 'No pasa nada. Entonces me quedo contigo un rato.']] };
  }

  // ── Irse juntos por la calle ──
  function calleDe(o) {
    let m = null, dm = A_CALLE;
    for (const R of gente.rutas) for (let i = 0; i < R.pts.length; i++) { const d = Math.hypot(R.pts[i][0] - o.pos.x, R.pts[i][1] + o.pos.z); if (d < dm) { dm = d; m = { ruta: R, s: i / (R.pts.length - 1) * R.largo }; } }
    return m && libre(o.pos, m) ? m : null;
  }
  /** ¿Hay paso en línea recta hasta la calle, sin muros ni muebles? */
  function libre(p, m) {
    const f = m.s / m.ruta.largo * (m.ruta.pts.length - 1) | 0, q = m.ruta.pts[f], dx = q[0] - p.x, dz = -q[1] - p.z, n = Math.ceil(Math.hypot(dx, dz) / 0.8); let y = p.y;
    for (let i = 1; i <= n; i++) {
      const x = p.x + dx * i / n, z = p.z + dz * i / n, s = mundo.jugador._suelo(x, z, y + 0.55); if (Math.abs(s - y) > 0.75) return false; y = s;
      const c = mundo.colisiones.empuja(x, y, z, 0.3, 1.7); if (Math.abs(c.x - x) + Math.abs(c.z - z) > 0.03) return false;
    }
    return true;
  }
  function seVan(a, b) {
    const c = calleDe(a) || calleDe(b); if (!c) return;
    const dir = c.s > c.ruta.largo / 2 ? -1 : 1;
    for (const [o, lado] of [[a, 0.45], [b, -0.45]]) if (!gente.alPaseo(o, c.ruta, c.s, dir, lado)) return;
    a.pareja = b; b.pareja = a;
  }

  const puede = o => o.obj && o.visible && o.persona && !o.atento && !o.con && !o.anfitrion && o.modo !== 'acompana' && o.modo !== 'baile' && o.modo !== 'yoga' && charla.propuesta?.o !== o && charla.abierta?.o !== o;
  const dePie = o => o.modo === 'pie' || o.modo === 'camina';
  function empieza(a, b, lugar = null) {
    const A = a.persona, B = b.persona, seVa = dePie(a) && dePie(b) && !a.pareja && !b.pareja && !a.staff && !b.staff && !!(calleDe(a) || calleDe(b));
    let lineas, van = false; vez++;
    if (lugar || (seVa && vez % 2)) { const q = invitacion(A, B, lugar || seSabe(A)); lineas = q.lineas; van = q.va && (seVa || !!lugar); } else lineas = TEMAS[(A.id * 7 + B.id + vez) % TEMAS.length](A, B);
    platica = { a, b, lineas, i: -1, t: 0, van }; vistos.set(a, reloj); vistos.set(b, reloj);
    if (dePie(a) && dePie(b) && a.pareja !== b) { a.con = b; b.con = a; }
  }
  function acaba(van = false) {
    const p = platica; if (!p) return; platica = null; espera = 7;
    for (const g of globos) g.classList.add('oculto');
    for (const o of [p.a, p.b]) { gesto(o.obj, { habla: false, sonrisa: null }); if (o.con) o.con = null; }
    if (van && puede(p.a) && puede(p.b)) seVan(p.a, p.b);
  }
  function siguiente(p) {
    if (++p.i >= p.lineas.length) return acaba(p.van);
    const [q, texto] = p.lineas[p.i], o = q ? p.b : p.a, otro = q ? p.a : p.b;
    globos[q].textContent = texto; globos[1 - q].classList.add('oculto'); p.t = 1.5 + texto.length * 0.055; p.q = q;
    gesto(o.obj, { habla: true, sonrisa: 0.4 }); gesto(otro.obj, { habla: false });
  }

  return {
    get platica() { return platica; },
    /** Para pruebas: los pone a platicar (con `lugar`, uno invita al otro). */
    junta(ida, idb, lugar) { const a = gente.porId.get(ida), b = gente.porId.get(idb); if (!a?.obj || !b?.obj) return false; acaba(); empieza(a, b, lugar); return true; },
    actualiza(dt, t) {
      reloj = t;
      const p = platica;
      if (p) {
        p.t -= dt;
        if (!p.a.visible || !p.b.visible || p.a.atento || p.b.atento || !p.a.obj || !p.b.obj || p.a.pos.distanceToSquared(yo) > 26 * 26) return acaba();
        if (p.t <= 0) siguiente(p);
        if (platica) { const o = p.q ? p.b : p.a, g = globos[p.q]; g.classList.remove('oculto'); if (!charla.sobre(g, o, 0.14)) g.classList.add('oculto'); }
        return;
      }
      if ((espera -= dt) > 0) return; espera = 2.2;
      if (mundo.jugador.libre) return;
      cercanos.length = 0;
      for (const o of gente.personas) if (puede(o) && o.pos.distanceToSquared(yo) < CERCA * CERCA && !(t - (vistos.get(o) ?? -999) < 70)) cercanos.push(o);
      for (let i = 0; i < cercanos.length; i++) for (let j = i + 1; j < cercanos.length; j++) {
        const a = cercanos[i], b = cercanos[j];
        if (Math.abs(a.pos.y - b.pos.y) < 0.7 && a.pos.distanceToSquared(b.pos) < JUNTOS * JUNTOS) return empieza(a, b);
      }
    },
  };
}
