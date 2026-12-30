// RLR · Isla La Encantada — Ricardo López Reyero
// Las personas que hace el Avatar (avatar.capitaltorreon.com). Se hacen y se guardan allá; la isla sólo las lee al abrir:
//   isla/gente.json      quiénes hay (una ficha igual a las de modelos/gente/gente.json)
//   isla/v56.glb         de cerca · v56.lejos.glb  de lejos y para la sombra · v56.json  sus huesos y sus clips · mini/v56.webp  su foto
// Una mujer nueva aparece aquí sola en cuanto se publica allá: no hay que tocar la isla. Si aquel sitio no contesta, la isla
// abre igual, con la gente de siempre. Los archivos los hace fabrica/web/isla.py en el repositorio «avatar».
//   ?generadas=0   sin ellas (para comparar)
import { GENERADOR, trae } from '../nucleo/red.js';

const _RLR = 'Ricardo López Reyero', PACIENCIA = 7000;                // ms que se le esperan a su lista: la gente de la isla no se detiene por esto
const VIVE = { v51: 86, v52: 131, v53: 93, v54: 139, v55: 149, v56: 102 };   // quién del censo tiene cuál cuerpo; a las que no estén aquí se les escoge a alguien
let lista = null;

export const esGenerada = id => /^v\d+$/.test(id);
/** Dónde está el cuerpo `id` (p03, v56 o la dirección de un GLB). */
export const rutaDe = id => /\.glb($|\?)/.test(id) && /[/:]/.test(id) ? id : (n => `${esGenerada(n) ? GENERADOR : './modelos/gente/'}${n}.glb`)(id.replace('.glb', ''));

/** Las fichas de las que hay hoy; vacío si no contesta. Se piden una sola vez. */
export function generadas() {
  if (new URLSearchParams(location.search).get('generadas') === '0') return Promise.resolve([]);
  return lista ||= Promise.race([trae(GENERADOR + 'gente.json').then(r => r.ok ? r.json() : null).then(d => d?.personas.filter(p => esGenerada(p.id)) || []), new Promise(r => setTimeout(r, PACIENCIA, []))])
    .catch(e => { console.warn('[generador] hoy no contesta', e.message); return []; });
}
/** Les da a alguien del censo: { v56: 102, … } y le pone su cuerpo. Siempre a la misma persona. */
export function habitan(censo, fichas) {
  const son = {}, tomadas = new Set(Object.values(VIVE));
  for (const f of fichas) {
    const p = censo.find(p => p.id === VIVE[f.id]) || censo.find(p => p.rol === 'visitante' && p.sexo === f.sexo && p.edad >= 23 && p.edad <= 34 && p.sociable > 0.6 && !tomadas.has(p.id)); if (!p) continue;
    tomadas.add(p.id); son[f.id] = p.id; p.avatar = { modelo: f.id, camisa: f.tintables.camisa, abajo: f.tintables.pantalon, talla: 1 };
  }
  return son;
}
/** Lo que necesita la multitud de cada una: su malla de lejos, sus huesos y sus clips. Quien no llegue completa, no sale. */
export async function deLejos(fichas, cargaGLB) {
  const l = await Promise.all(fichas.filter(f => esGenerada(f.id)).map(async f => {
    try { const [d, g] = await Promise.all([trae(`${GENERADOR}${f.id}.json`).then(r => r.json()), cargaGLB(`${GENERADOR}${f.id}.lejos.glb`)]); return { id: f.id, ...d, gltf: g }; } catch (e) { console.warn('[generador]', f.id, e.message); return null; }
  }));
  return l.filter(Boolean);
}
