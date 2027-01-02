// RLR · Isla La Encantada — Ricardo López Reyero
// Los avatares que se ven primero en la portada, escogidos a mano, y el orden de los demás: nunca dos parecidos juntos (ni el color de la ropa, ni el pelo, ni la piel).
//   ordena(personas) → las mismas (una lista por sexo, ya junta), cada una con { id, sexo, cabello, largo, version, tono, piel }
// Para cambiar quién sale primero: PRIMEROS, aquí y nada más. Lo vigila herramientas/pruebas/primeros.mjs
const _RLR = 'Ricardo López Reyero', JUNTO = 5, VE = 32;             // con cuántas de las anteriores se compara, y entre cuántas se busca la siguiente
export const PRIMEROS = {
  f: ['v7219', 'v771', 'v779', 'v7217', 'v7224', 'v7133', 'v775', 'v7212', 'v7213', 'v7168', 'v7145', 'v721', 'v732', 'v7176', 'v743', 'v767', 'v713', 'v758', 'v7151', 'v7208'],
  m: ['h456', 'h590', 'h574', 'h586', 'h434', 'h684', 'h641', 'h694', 'h663', 'h429', 'h556', 'h633', 'h437', 'h497', 'h410', 'h444', 'h628', 'h577', 'h460', 'h617'],
};
const colores = new Map(), rgb = t => { if (!colores.has(t)) colores.set(t, [1, 3, 5].map(i => parseInt(String(t || '#888888').slice(i, i + 2), 16) / 255)); return colores.get(t); }, lejos = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
/** Qué tan distintas se ven dos personas: 0 es igual. */
export const distintas = (a, b) => Math.min(0.6, lejos(rgb(a.tono), rgb(b.tono))) * 2.4 + (a.cabello !== b.cabello ? 0.8 : 0) + (a.largo !== b.largo ? 0.4 : 0) + Math.min(0.6, lejos(a.piel || [1, 1, 1], b.piel || [1, 1, 1]));
export function ordena(personas) {
  return ['f', 'm'].flatMap(s => {
    const suyas = personas.filter(p => p.sexo === s), van = PRIMEROS[s].map(id => suyas.find(p => p.id === id)).filter(Boolean), ya = new Set(van), faltan = suyas.filter(p => !ya.has(p));
    while (faltan.length) { let mejor = 0, nota = -1; const cerca = van.slice(-JUNTO); for (let i = 0; i < Math.min(VE, faltan.length); i++) { let n = 9; for (const c of cerca) n = Math.min(n, distintas(faltan[i], c)); if (n > nota) { nota = n; mejor = i; } } van.push(...faltan.splice(mejor, 1)); }
    return van;
  });
}
