// RLR · Isla La Encantada — Ricardo López Reyero
// Los habitantes platican entre ellos. Cerca del visitante, los que están juntos conversan (se lee sobre sus cabezas; qué dicen,
// en platicas.js) y las manos acompañan lo que dicen (vida.js);
// a veces uno invita al otro a caminar, el otro acepta o no según su carácter (naturalidad.js: seAnima), y si acepta se
// van juntos por la calle. Una sola plática a la vez, para que se note sin estorbar. No gasta voz ni modelo de lenguaje.
// Para probar: mundo.capas.entre_ellos.junta(idA, idB, 'playa')
import * as N from './naturalidad.js';
import { gesto } from './molde_gente.js';
import { platicaPara } from './platicas.js';

const CERCA = 13, JUNTOS = 2.7, A_CALLE = 45;      // metros: hasta dónde se busca, qué tan juntos y qué tan cerca de una calle para irse
const DIA = Math.floor(Date.now() / 864e5);

export async function monta(mundo) {
  const gente = mundo.capas.gente, charla = mundo.capas.charla;
  if (!gente?.personas?.length || !charla?.sobre) return { actualiza() {} };
  const raiz = document.querySelector('.charla'), nube = () => { const g = document.createElement('div'); g.className = 'ch-globo ellos oculto'; raiz.prepend(g); return g; };
  const globos = [nube(), nube(), nube()], vida = gente.vida, yo = mundo.jugador.pos, vistos = new Map(), cercanos = [];
  let platica = null, espera = 8, reloj = 0, vez = 0;
  const seSabe = p => N.seLeAntoja(p, DIA, ['otro_lado']);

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

  const puede = o => o.obj && o.visible && o.persona && !o.atento && !o.con && !o.anfitrion && o.modo !== 'acompana' && charla.propuesta?.o !== o && charla.abierta?.o !== o;
  const dePie = o => !o.actua && (o.modo === 'pie' || o.modo === 'camina');
  const SITIO = { restaurante: 'mesa', club_playa: 'mesa', alberca: 'alberca', playa: 'playa', vegetacion: 'jardin', lobby: 'lobby', spa: 'spa', mirador: 'mirador', club_nautico: 'marina', horizonte: 'lobby', calle: 'calle', terraza: 'alberca' };
  const donde = o => (o.modo === 'baile' ? 'playa' : o.modo === 'yoga' ? 'spa' : SITIO[o.ruta?.nombre] || (o.ruta ? 'calle' : SITIO[o.grupo?.lugar || o.lugar] || o.grupo?.lugar || 'jardin'));
  function empieza(a, b, lugar = null) {
    const A = a.persona, B = b.persona, seVa = dePie(a) && dePie(b) && !a.pareja && !b.pareja && !a.staff && !b.staff && !!(calleDe(a) || calleDe(b));
    let lineas, van = false; vez++; const G = a.grupo && a.grupo === b.grupo ? a.grupo : null, quienes = [a, b];
    if (lugar || (seVa && vez % 3 === 0)) { const q = invitacion(A, B, lugar || seSabe(A)); lineas = q.lineas; van = q.va && (seVa || !!lugar); }
    else {
      if (G) for (const o of G.gente) if (quienes.length < 3 && !quienes.includes(o) && puede(o)) quienes.push(o);                  // en una mesa hablan hasta tres
      if (!a.staff && b.staff) quienes.splice(0, 2, b, a);                                                                      // quien atiende empieza
      const aqui = { lugar: donde(a), hora: mundo.amb.hora, juego: a.modo === 'baile' || a.modo === 'yoga' ? a.modo : G?.juego, pareja: a.pareja === b || !!G?.pareja };
      lineas = (platicaPara(quienes.map(o => o.persona), aqui, vez) || []).map(l => [l.q, l.texto, l.gesto]); if (!lineas.length) return;
    }
    platica = { a: quienes[0], b: quienes[1], quienes, lineas, i: -1, t: 0, van, G }; for (const o of quienes) vistos.set(o, reloj); if (G) { vida.callan(G); G.tomado = true; }
    if (dePie(a) && dePie(b) && a.pareja !== b) { a.con = b; b.con = a; }
  }
  function acaba(van = false) {
    const p = platica; if (!p) return; platica = null; espera = 5; if (p.G) { p.G.tomado = false; p.G.t = 4; }
    for (const g of globos) g.classList.add('oculto');
    for (const o of p.quienes) { if (o.obj) gesto(o.obj, { habla: false, sonrisa: null }); o.con = null; o.mirando = null; }
    if (van && puede(p.a) && puede(p.b)) seVan(p.a, p.b);
  }
  function siguiente(p) {
    if (++p.i >= p.lineas.length) return acaba(p.van);
    const [q, texto, g] = p.lineas[p.i], o = p.quienes[q], a = p.quienes[p.lineas[p.i + 1]?.[0] ?? (q ? 0 : 1)], otro = a === o ? p.quienes[q ? 0 : 1] : a;
    globos.forEach((n, i) => n.classList.toggle('oculto', i !== q)); globos[q].textContent = texto; p.t = 1.5 + texto.length * 0.055; p.q = q;
    gesto(o.obj, { habla: texto !== '…', sonrisa: 0.4 }); vida.dice(o, texto, { con: otro, g }); o.mirando = otro;
    for (const x of p.quienes) if (x !== o) { gesto(x.obj, { habla: false }); x.mirando = o; vida.oye(x); }
  }
  // Una frase suelta (el marcador del partido, un «¡jaque!»)
  let suelta = null;

  return {
    get platica() { return platica; },
    /** Para pruebas: los pone a platicar (con `lugar`, uno invita al otro). */
    junta(ida, idb, lugar) { const a = gente.porId.get(ida), b = gente.porId.get(idb); if (!a?.obj || !b?.obj) return false; acaba(); empieza(a, b, lugar); return true; },
    /** Alguien dice una frase suelta. */
    dice(o, texto) { if (platica || !o.obj || !o.visible) return; suelta = { o, t: 1.4 + texto.length * 0.06 }; globos[0].textContent = texto; gesto(o.obj, { habla: true, sonrisa: 0.6 }); },
    actualiza(dt, t) {
      reloj = t;
      if (suelta && !platica) { const { o } = suelta, ver = (suelta.t -= dt) > 0 && o.visible && charla.sobre(globos[0], o, 0.14); globos[0].classList.toggle('oculto', !ver); if (suelta.t <= 0) { gesto(o.obj, { habla: false, sonrisa: null }); suelta = null; } }
      const p = platica;
      if (p) {
        p.t -= dt;
        if (p.quienes.some(o => !o.visible || o.atento || !o.obj || o.modo === 'acompana') || p.a.pos.distanceToSquared(yo) > 26 * 26) return acaba();
        if (p.t <= 0) siguiente(p);
        if (platica) { const o = p.quienes[p.q], g = globos[p.q]; g.classList.remove('oculto'); if (!charla.sobre(g, o, 0.14)) g.classList.add('oculto'); }
        return;
      }
      if ((espera -= dt) > 0) return; espera = 2.2;
      if (mundo.jugador.libre) return;
      cercanos.length = 0;
      for (const o of gente.personas) if (puede(o) && o.pos.distanceToSquared(yo) < CERCA * CERCA && !(t - (vistos.get(o) ?? -999) < 70)) cercanos.push(o);
      for (let i = 0; i < cercanos.length; i++) for (let j = i + 1; j < cercanos.length; j++) {
        const a = cercanos[i], b = cercanos[j];
        if (Math.abs(a.pos.y - b.pos.y) < 0.7 && (a.pos.distanceToSquared(b.pos) < JUNTOS * JUNTOS || (a.grupo && a.grupo === b.grupo && a.pos.distanceToSquared(b.pos) < 81))) return empieza(a, b);
      }
    },
  };
}
