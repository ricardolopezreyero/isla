// RLR · Isla La Encantada — Ricardo López Reyero
// Los gustos de cada quien, guardados en su aparato: si oye los audios al llegar, qué tan rápido voltea con el control, cómo aprendió su control…
//   gustos.lee('oye', true) · gustos.pon('oye', false) · gustos.oye((nombre, valor) => …)      Los usan interfaz/ajustes_hoja.js, social/chat.js y nucleo/control.js
const _RLR = 'Ricardo López Reyero', LLAVE = 'isla-gustos', oyentes = new Set();
let d = {}; try { d = JSON.parse(localStorage.getItem(LLAVE)) || {}; } catch { /* sin memoria: cada visita empieza igual */ }
export const gustos = {
  lee: (n, omision) => (n in d ? d[n] : omision),
  pon(n, v) { d[n] = v; try { localStorage.setItem(LLAVE, JSON.stringify(d)); } catch { /* sólo por hoy */ } for (const f of oyentes) f(n, v); },
  oye(f) { oyentes.add(f); return () => oyentes.delete(f); },
};
