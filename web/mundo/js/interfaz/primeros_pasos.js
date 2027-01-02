// RLR · Isla La Encantada — Ricardo López Reyero
// Los primeros pasos en celular: en vez de una pantalla de texto, dos dedos dibujados sobre el mundo —a la izquierda se camina, a la derecha se mira— que se van en cuanto cada cosa se hace.
// No tapan ni detienen nada: se empieza a caminar tocando donde ya se está tocando.
//   const p = primerosPasos(mundo, raiz)   p.actualiza(dt) cada cuarto de segundo (ui.js)   → { viva }
//   Sale sólo la primera vez en ese aparato (localStorage «isla-pasos»).  ?pasos=1 los enseña siempre (para las pruebas)
const _RLR = 'Ricardo López Reyero', GUARDA = 'isla-pasos', DURA = 25;
const el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt) e.textContent = txt; return e; };

export function primerosPasos(mundo, raiz) {
  const listo = { viva: false, actualiza() {} }; let ya = null; try { ya = localStorage.getItem(GUARDA); } catch { /* sin memoria: se enseñan */ }
  if (!matchMedia('(pointer: coarse)').matches || (ya && mundo.q.get('pasos') !== '1')) return listo;
  const caja = el('div', 'pasos'), una = (c, t) => { const d = el('div', 'paso ' + c); d.append(el('i'), el('span', '', t)); caja.append(d); return d; }, camina = una('camina', 'Arrastra aquí para caminar'), mira = una('mira', 'Arrastra aquí para mirar');
  caja.setAttribute('role', 'note'); raiz.append(caja); const j = mundo.jugador; let t = 0, rumbo = null, giro = 0, x = 0, z = 0;
  const api = {
    viva: true,
    actualiza(dt) {
      if (!api.viva || !window.__listo || document.body.classList.contains('llegando') || mundo.entrada?.viva) return;
      const tapado = !!document.querySelector('.recibe, .mapa:not(.oculto), .ch-panel:not(.oculto)'); if (tapado || !caja.classList.contains('sale')) { caja.classList.toggle('sale', !tapado); if (tapado) return; }      // con algo abierto, los dedos esperan
      if (rumbo === null) { rumbo = j.rumbo; x = j.pos.x; z = j.pos.z; }
      t += dt; giro += Math.abs(j.rumbo - rumbo); rumbo = j.rumbo;
      if (Math.hypot(j.pos.x - x, j.pos.z - z) > 1.2) camina.classList.add('ya'); if (giro > 0.35) mira.classList.add('ya');
      if ((camina.classList.contains('ya') && mira.classList.contains('ya')) || t > DURA) { api.viva = false; caja.classList.remove('sale'); setTimeout(() => caja.remove(), 900); try { localStorage.setItem(GUARDA, '1'); } catch { /* sin memoria */ } }
    },
  };
  return api;
}
