// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Están bien escritas las pláticas? Revisa que cada gesto exista, que todos los huecos se llenen con cualquier habitante y cuántas le tocan a cada situación.
//   node herramientas/pruebas/platicas.mjs [ver]        con «ver» escribe una de cada una, con nombres de verdad
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const _RLR = 'Ricardo López Reyero', RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const { PLATICAS, llena, platicaPara, gestoDe } = await import(path.join(RAIZ, 'web/mundo/js/gente/platicas.js'));
const censo = JSON.parse(fs.readFileSync(path.join(RAIZ, 'web/mundo/datos/personas.json'))).personas, fuente = fs.readFileSync(path.join(RAIZ, 'web/mundo/js/gente/gestos.js'), 'utf8');
const gestos = new Set([...fuente.matchAll(/^ {2}(\w+): +\{/gm)].map(m => m[1])); let mal = 0; const dice = (ok, t) => { if (!ok) { mal++; console.log('✗', t); } };
for (const p of PLATICAS) for (const l of p.lineas) {
  dice(!l.gesto || gestos.has(l.gesto), `plática ${p.id}: no existe el gesto «${l.gesto}»`); dice(l.q < 2 || p.pide.includes('tres'), `plática ${p.id}: habla C y no dice «tres»`);
  for (let k = 0; k < censo.length; k += 7) { let t = ''; try { t = llena(l.texto, [censo[k], censo[(k + 5) % censo.length], censo[(k + 11) % censo.length]]); } catch (e) { t = String(e); } dice(t && !/undefined|null|[{}]|Error/.test(t), `plática ${p.id}: «${t}»`); }
}
for (const t of ['¡Hola!', 'No sé, la verdad', 'Está por allá', 'Me gusta el mar', '¿Y tú?']) dice(gestos.has(gestoDe(t)), `«${t}» → ${gestoDe(t)}`);
const h = censo.filter(p => p.rol !== 'equipo'), e = censo.filter(p => p.rol === 'equipo'), cuantas = (gente, aqui) => { const s = new Set(); for (let v = 0; v < 400; v++) { const l = platicaPara(gente, aqui, v); if (l) s.add(l[l.length - 1].texto); } return s.size; };
for (const [n, g, a] of [['dos huéspedes en la calle, de día', [h[0], h[1]], { lugar: 'calle', hora: 11 }], ['pareja en la calle, de noche', [h[2], h[3]], { lugar: 'calle', hora: 21, pareja: true }], ['tres en una mesa, de noche', [h[4], h[5], h[6]], { lugar: 'mesa', hora: 21 }], ['mesero y huésped', [e[0], h[7]], { lugar: 'mesa', hora: 14 }], ['dos del equipo', [e[1], e[2]], { lugar: 'jardin', hora: 10 }], ['jugando dominó', [h[8], h[9], h[1]], { lugar: 'jardin', juego: 'domino', hora: 13 }]]) { const c = cuantas(g, a); dice(c >= 3, `${n}: sólo ${c}`); console.log(`  ${n}: ${c} pláticas`); }
if (process.argv[2] === 'ver') for (const p of PLATICAS) console.log('\n# ' + p.pide.join(' ') + '\n' + p.lineas.map(l => `  ${'ABC'[l.q]} ${llena(l.texto, [h[p.id * 3 % h.length], h[(p.id * 5 + 1) % h.length], h[(p.id * 7 + 2) % h.length]])}`).join('\n'));
console.log(mal ? `✗ ${mal} por corregir` : `✓ ${PLATICAS.length} pláticas, ${PLATICAS.reduce((s, p) => s + p.lineas.length, 0)} frases`); process.exit(mal ? 1 : 0);
