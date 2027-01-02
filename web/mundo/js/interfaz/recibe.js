// RLR · Isla La Encantada — Ricardo López Reyero
// Ya en el muelle, lo que le toca a quien llegó de cada video (la tabla: nucleo/recibe.js): su clóset abierto, invitar a alguien, quien lo estaba esperando, o escoger entre el mar y la alberca.
//   const r = mundo.recibe = montaRecibe(mundo, raiz)     r.llego() al terminar el vuelo (main.js)     r.actualiza(dt) cada cuarto de segundo (ui.js)     r.viva: todavía hay algo en pantalla
// Es una sola tarjeta, se quita de un toque y nunca sale dos veces.
import { LUGARES } from '../nucleo/lugares.js';
import { recibimiento } from '../nucleo/recibe.js';

const _RLR = 'Ricardo López Reyero', G = Math.PI / 180, PACIENCIA = 25, el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt) e.textContent = txt; return e; };

export function montaRecibe(mundo, raiz) {
  const que = mundo.comienzo?.de === 'llegada' ? recibimiento() : null; let tarjeta = null, espera = null, t = 0, gira = 0;
  const quita = () => { tarjeta?.remove(); tarjeta = null; };
  function pregunta(titulo, dice, botones) {
    const c = el('aside', 'recibe'), f = el('div'); c.setAttribute('role', 'dialog'); c.setAttribute('aria-label', titulo); c.append(el('b', '', titulo)); if (dice) c.append(el('p', '', dice));
    for (const [txt, hace, clase] of botones) { const b = el('button', clase, txt); b.type = 'button'; b.onclick = () => { quita(); hace?.(); }; f.append(b); } c.append(f);
    for (const n of ['pointerdown', 'touchstart', 'keydown', 'click']) c.addEventListener(n, e => e.stopPropagation()); tarjeta = c; raiz.append(c);
  }
  const ve = id => () => mundo.viaja(LUGARES.find(l => l.id === id).punto()), quien = () => mundo.capas.gente?.personas?.find(o => o.anfitrion && o.obj && o.persona);
  /** Lo que necesita gente o ropa espera a que lleguen, sin detener a nadie. Si tardan de más, se deja pasar. */
  const HACE = {
    closet: () => { mundo.closet.abre().catch(() => {}); espera = [() => mundo.capas.yo?.ropa && mundo.closet.listo, () => mundo.vestidor.closet('casual')]; },
    invita: () => pregunta(que.llega, '¿A quién te traes? Mándale tu invitación y se ven aquí.', [['Invitar a alguien', () => mundo.compartir.codigo(), 'oro'], ['Ahora no']]),
    escoge: () => pregunta(que.llega, 'Te llevamos de un toque.', [['El mar', ve('playa'), 'oro'], ['La alberca', ve('alberca'), 'oro']]),
    anfitrion: () => { gira = 24 * G; espera = [() => mundo.capas.charla?.abre && quien(), o => pregunta(que.llega, `Soy ${o.persona.nombre}. Te estaba esperando.`, [['Platicar', () => mundo.capas.charla.abre(o), 'oro'], ['Ver la isla']])]; },
  };
  return mundo.recibe = {
    que, get viva() { return !!tarjeta; },
    llego() { if (que?.hace) HACE[que.hace](); },
    /** Voltea despacio hacia quien recibe, y abre lo que estaba esperando en cuanto se puede. Si la persona ya se puso a hacer otra cosa, no se le interrumpe. */
    actualiza(dt) {
      if (gira > 0) { const a = Math.min(gira, dt * 0.5); gira -= a; mundo.jugador.rumbo += a; }
      if (!espera) return; t += dt; const listo = espera[0](); if (!listo && t < PACIENCIA) return; const abre = espera[1]; espera = null; if (listo && !document.querySelector('.mapa:not(.oculto)')) abre(listo);
    },
  };
}
