// RLR · Isla La Encantada — Ricardo López Reyero
// Ajustes → Sugerencias y comentarios: la isla pregunta y el visitante contesta lo que quiera. Llega a soporte@ marcado «[Isla]» (src/comentarios.js).
//   const s = creaSugerencias(alCambiar); s.pinta(seccion)       Las preguntas viven en nucleo/preguntas.js. Prueba: pruebas/comentarios.mjs
// Lo escrito se conserva aunque se cierre la hoja, y si falla el internet se queda para mandarlo otra vez. No lleva nombre ni cuenta.
import { PREGUNTAS, LARGO, GRACIAS } from '../nucleo/preguntas.js';
const _RLR = 'Ricardo López Reyero', el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt !== undefined) e.textContent = txt; return e; };
const FALLO = { tope: 'Hoy ya nos mandaste varios. Mañana puedes escribir más.', vacio: 'Escribe aunque sea una respuesta.' };
const clave = () => Array.from(crypto.getRandomValues(new Uint8Array(15)), n => n.toString(36).padStart(2, '0')).join('').slice(0, 30);

export function creaSugerencias(alCambiar) {
  let dicho = {}, cid = clave(), ya = false;
  return { pinta(s) {
    if (ya) { const g = el('p', 'aj-globo mio', GRACIAS), b = el('button', '', 'Escribir otro'); g.setAttribute('role', 'status'); b.type = 'button'; b.onclick = () => { ya = false; alCambiar(); }; const f = el('div', 'aj-fila'); f.append(b); s.append(g, f); return; }
    s.append(el('p', '', 'Queremos que la isla te encante. Contesta lo que quieras, aunque sea una.')); const o = el('form', 'aj-sugiere'), va = el('button', 'oro', 'Mandar'), dice = el('span', 'aj-dice'); va.type = 'submit'; dice.setAttribute('role', 'status');
    const hay = () => PREGUNTAS.some(p => (dicho[p.id] || '').trim().length > 1), lista = () => { va.disabled = !hay(); };
    for (const p of PREGUNTAS) { const l = el('label', 'aj-globo', p.pregunta), t = el('textarea'); t.id = 'sug-' + p.id; l.htmlFor = t.id; t.rows = 2; t.maxLength = LARGO; t.value = dicho[p.id] || ''; t.placeholder = p.id === 'piropo' ? 'Si quieres' : 'Escribe aquí'; t.oninput = () => { dicho[p.id] = t.value; dice.textContent = ''; lista(); }; o.append(l, t); }
    o.onsubmit = async e => {
      e.preventDefault(); if (va.disabled) return; va.disabled = true; dice.textContent = 'Mandando…'; let motivo = 'red';
      try { const r = await fetch('/api/comentarios', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ ...dicho, cid }), signal: AbortSignal.timeout(15000) }), x = await r.json(); motivo = x.ok ? '' : x.motivo; } catch { /* sin conexión: lo escrito se queda */ }
      if (motivo) { dice.textContent = FALLO[motivo] || 'No se pudo mandar. Lo que escribiste sigue aquí: intenta otra vez.'; lista(); return; }
      dicho = {}; cid = clave(); ya = true; document.activeElement?.blur?.(); alCambiar();
    };
    const f = el('div', 'aj-fila'); f.append(va, dice); o.append(f); s.append(o, el('p', 'aj-nota', 'Llega sin tu nombre y no se publica. Si quieres que sepamos quién eres, fírmalo.')); lista();
  } };
}
