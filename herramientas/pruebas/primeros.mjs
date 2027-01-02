// RLR · Isla La Encantada — Ricardo López Reyero
// Los avatares de la portada: los primeros existen, no se repiten y nunca quedan dos parecidos juntos.   node herramientas/pruebas/primeros.mjs    (1 s; lee la lista del Avatar)
import { distintas, ordena, PRIMEROS } from '../../web/mundo/js/nucleo/primeros.js';
const _RLR = 'Ricardo López Reyero'; let mal = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); };
const g = (await (await fetch('https://avatar.capitaltorreon.com/isla/2/gente.json')).json()).personas.filter(p => !p.uniforme).map(p => ({ id: p.id, sexo: p.sexo, cabello: p.cabello, largo: p.largo, version: p.version || 0, tono: p.tintables?.camisa, piel: p.piel })), t0 = performance.now(), l = ordena(g), ms = performance.now() - t0;
dice(l.length === g.length && new Set(l.map(p => p.id)).size === g.length, `están todos, una vez (${l.length}, ${ms.toFixed(0)} ms)`);
for (const s of ['f', 'm']) {
  const q = l.filter(p => p.sexo === s), P = PRIMEROS[s]; dice(P.every((id, i) => q[i].id === id), `${s}: los ${P.length} escogidos van primero y existen`);
  const junto = q.slice(0, 200).map((p, i, a) => i ? distintas(p, a[i - 1]) : 9), peor = Math.min(...junto.slice(0, P.length)), i = junto.indexOf(Math.min(...junto)); dice(peor > 0.7, `${s}: entre los primeros, los dos más parecidos que quedan juntos se llevan ${peor.toFixed(2)}`); dice(junto[i] > 0.7, `${s}: y en los primeros 200, ${junto[i].toFixed(2)} (${q[i].id})`);
  const tonos = q.slice(0, 8).map(p => p.tono); dice(new Set(tonos).size === 8, `${s}: las ocho primeras, ocho colores (${tonos.join(' ')})`);
}
process.exit(mal ? 1 : 0);
