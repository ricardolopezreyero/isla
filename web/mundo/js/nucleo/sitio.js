// RLR · Isla La Encantada — Ricardo López Reyero
// Dónde empieza cada quien. Quien entra por primera vez llega al Muelle de Bienvenida; quien ya vino sigue exactamente donde se quedó: mismo
// punto, misma altura, misma mirada y misma hora del día. Se guarda en el aparato (localStorage «isla-sitio»), no en el servidor.
//   comienzo(q)      → { e, n, rumbo, …, de: 'direccion' | 'guardado' | 'llegada' }. Mandan ?cam, ?pos y ?lugar; las capturas y las pruebas no leen lo guardado
//   recuerda(mundo)  empieza a anotar (al terminar la llegada, para que nadie se quede guardado a medio vuelo)
//   asienta(mundo)   con todo puesto, corrige la altura si el piso de donde se quedó llegó después
import { LUGARES } from './lugares.js';

const _RLR = 'Ricardo López Reyero', LLAVE = 'isla-sitio', CADA = 3000, n2 = x => Math.round(x * 100) / 100;
let inicio = null, movido = false;

function guardado(q) {
  if (q.has('captura') || q.get('sitio') === '0' || (navigator.webdriver && !q.has('sitio'))) return null;
  try { const g = JSON.parse(localStorage.getItem(LLAVE)); return g && ['e', 'n', 'h', 'rumbo'].every(k => Number.isFinite(g[k])) && Math.abs(g.e) < 9000 && Math.abs(g.n) < 9000 ? g : null; } catch { return null; }
}
export function comienzo(q) {
  if (inicio) return inicio;
  const pos = (q.get('cam') || q.get('pos'))?.split(',').map(Number); if (pos) return inicio = { e: pos[0], n: pos[1], de: 'direccion' };
  if (q.has('lugar')) return inicio = { ...(LUGARES.find(l => l.id === q.get('lugar')) || LUGARES[0]).punto(), de: 'direccion' };
  const g = guardado(q); return inicio = g ? { ...g, de: 'guardado' } : { ...LUGARES[0].punto(), de: 'llegada' };
}

/** Pone al visitante donde se quedó: de pie, nadando, buceando o volando. */
export function regresa(jugador, s) {
  const G = Math.PI / 180; jugador.coloca(s.e, s.n, s.rumbo, s.m === 'nada' ? undefined : s.h); jugador.incl = (s.incl || 0) * G;
  if (s.m === 'vuela') jugador.libre = true;
  else if (s.m === 'bucea') { jugador.nadando = jugador.buceo = true; jugador.enSuelo = false; jugador.nado = 1; jugador.ojos = 0.30; }
  jugador._camara(jugador.libre);
}
export function asienta({ jugador, capas }) {
  const s = inicio; if (s?.de !== 'guardado' || s.m || movido || capas.yo?.sentado) return;
  if (Math.hypot(jugador.pos.x - s.e, -jugador.pos.z - s.n) < 0.6 && Math.abs(jugador.pos.y - s.h) > 0.25) { jugador.pos.y = s.h + 0.02; jugador.velY = 0; jugador._camara(); }
}

export function recuerda(mundo) {
  const { jugador: j, amb, q } = mundo; if (q.has('captura') || q.get('sitio') === '0' || (navigator.webdriver && !q.has('sitio'))) return;
  let antes = '';
  const anota = () => {
    if (mundo.viaje?.ocupado) return; const p = mundo.capas.yo?.dePie || j.pos, G = 180 / Math.PI;
    const f = { e: n2(p.x), n: n2(-p.z), h: n2(p.y), rumbo: n2(((j.rumbo * G) % 360 + 360) % 360), incl: n2(j.incl * G), hora: n2(amb.hora) }; if (j.libre) f.m = 'vuela'; else if (j.nadando) f.m = j.buceo ? 'bucea' : 'nada';
    const s = JSON.stringify(f); if (s === antes) return; antes = s; if (Math.hypot(f.e - inicio.e, f.n - inicio.n) > 0.6) movido = true;
    try { localStorage.setItem(LLAVE, s); } catch { /* sin permiso para guardar: la próxima vez entra por el muelle */ }
  };
  setInterval(anota, CADA); addEventListener('pagehide', anota); document.addEventListener('visibilitychange', () => { if (document.hidden) anota(); }); anota();
}
