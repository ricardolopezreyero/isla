// RLR · Isla La Encantada — Ricardo López Reyero
// Azar repetible y LOCAL. Regla de la isla: lo que se sortea depende de dónde está o de quién es, nunca de cuántos sorteos hubo antes.
// Así, mover un edificio o alargar un camino sólo cambia lo que tiene junto; el resto de la isla queda idéntico.
//   const r = sorteo();  r.en(e, n);  r() → 0…1       // antes de cada cosa: r.en(su lugar)  o  r.en(su nombre)
const clave = v => { if (typeof v === 'number') return Math.round(v * 4) | 0; let h = 2166136261; for (let i = 0; i < v.length; i++) h = Math.imul(h ^ v.charCodeAt(i), 16777619); return h; };

export function sorteo(semilla = 1) {
  let s = semilla | 0;
  const r = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  r.en = (...de) => { let h = semilla | 0; for (const v of de) { h = Math.imul(h ^ clave(v), 0x9E3779B1); h ^= h >>> 15; } s = Math.imul(h, 0x85EBCA6B) ^ (h >>> 13); return r; };
  return r;
}
