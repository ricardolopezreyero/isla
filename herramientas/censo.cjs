// RLR · Isla La Encantada — Ricardo López Reyero
// El censo de la isla: abre el mundo, le pregunta a cada capa cuánto tiene y lo deja clasificado en
// web/mundo/datos/censo.json, que es lo que enseña la portada. Nadie escribe esos números a mano: crecen solos.
//   ISLA_GPU=1 node herramientas/censo.cjs            cuenta y guarda (se corre antes de publicar)
//   ISLA_GPU=1 node herramientas/censo.cjs revisa     falla si lo guardado ya no es lo que hay
// Una especie u objeto nuevo entra solo; si quieres que salga con acento y bonito, agrégalo a NOMBRES.
// Las del mar ya traen su nombre: se cuentan las filas de web/mundo/js/mar/especies.js.
const fs = require('fs'), path = require('path'), { abre } = require('./pruebas/navegador.cjs');
const _RLR = 'Ricardo López Reyero', RAIZ = path.resolve(__dirname, '..'), SALE = path.join(RAIZ, 'web/mundo/datos/censo.json');
const json = f => JSON.parse(fs.readFileSync(path.join(RAIZ, f), 'utf8'));
const NOMBRES = {
  palmaReal: 'palma real', flamboyan: 'flamboyán', pastoAlto: 'pasto alto', palmita: 'palmita de sombra', seto: 'seto de jardín', ave: 'ave del paraíso', orquidea: 'orquídea', croton: 'crotón', hibisco: 'hibisco', platanera: 'plátano', datilera: 'palma datilera', primavera: 'árbol de primavera',
  palmaAbanico: 'palma de abanico', coquito: 'palma de coquito', cica: 'cica (palma de sagú)', areca: 'palma areca', viajero: 'árbol del viajero', pandano: 'pándano', bambu: 'bambú', helechoArbor: 'helecho arborescente', bejuco: 'bejuco de selva', telefono: 'teléfono trepador',
  ramon: 'ramón', laurel: 'laurel de la selva', paloMulato: 'palo mulato', guarumo: 'guarumo', rosaMorada: 'rosa morada', lluviaOro: 'lluvia de oro', almendro: 'almendro de playa', uvaMar: 'uva de mar', mangle: 'mangle rojo', cacao: 'cacao', cafeto: 'cafeto', yaca: 'yaca', pina: 'piña',
  frutalLimon: 'limonero', frutalManzanaVerde: 'manzano de manzana verde', frutalManzanaRoja: 'manzano de manzana roja', frutalMandarina: 'mandarino', frutalToronja: 'toronjo', frutalAguacate: 'aguacate',
  agave: 'agave', nopal: 'nopal', organo: 'cactus órgano', biznaga: 'biznaga', rinonina: 'riñonina', lirio: 'lirio de playa', papiro: 'papiro', adelfa: 'adelfa', ixora: 'ixora', copaOro: 'copa de oro', floripondio: 'floripondio', cordilina: 'cordilina', baston: 'bastón del emperador', costus: 'costus',
  costilla: 'costilla de Adán', filodendro: 'filodendro', anturio: 'anturio', nido: 'nido de ave (helecho)', oreja: 'oreja de elefante', calatea: 'calatea', bromelia: 'bromelia', cuerno: 'cuerno de alce', vinca: 'vinca', gazania: 'gazania',
  luciernagas: 'luciérnaga', momoto: 'momoto', cenzontle: 'cenzontle',          // mariposas, colibríes, aves y búhos ya traen su nombre (data/mariposas.json y data/aves.json)
};
const DONDE = { bano: 'para el baño', habitacion: 'para la habitación', mesa: 'para mesa, bar y cocina', resort: 'para el resort', servicio: 'para el servicio de alberca y restaurante', villa: 'para las villas y Villa Horizonte', cajon: 'para los cajones', puerta: 'para las puertas' };
const bonito = (n, mapa = NOMBRES) => mapa[n] || n.replace(/([a-z])([A-Z])/g, '$1 $2').toLowerCase();
const VARIANTE = /(Joven|Playa|Trepa|Techo|\d+)$/;             // el mismo cocotero, joven o de playa, es una sola especie

async function cuenta() {
  const { pagina, cierra, errores } = await abre({ consulta: 'calidad=alta&captura=1&gente=0&solo=terreno,mar,edificios,caminos,playa,luces,arte,cuevas,rocas,arrecife,vegetacion,casas,objetos,fauna', ancho: 160, alto: 100, tope: 900000 });   // sólo se cuenta: la imagen va chiquita
  const m = await pagina.evaluate(async () => { const C = mundo.capas; const { modeloDe } = await import('./js/nucleo/anclas.js'), K = await fetch('./modelos/cajones.json').then(r => r.json()), cajones = mundo.D.piezas.reduce((n, p) => n + (K.lugares[modeloDe(p)] || []).reduce((t, l) => t + K.muebles[l[0]].f.length, 0), 0); return { cajones, flora: C.vegetacion.cuenta, plantas: C.vegetacion.total, mariposas: C.fauna.especies.mariposas, aves: C.fauna.especies.aves, colibries: C.fauna.especies.colibries, buhos: C.fauna.especies.buhos, mar: C.arrecife.especies.map(e => e.nombre), arrecifes: C.arrecife.sitios.length, arte: C.arte.estado(), puestos: C.objetos.estado().anclas, piezas: mundo.D.piezas.map(p => p.tipo), calles: mundo.D.caminos.length }; });
  await cierra(); if (errores.length) throw new Error('el mundo abrió con errores: ' + errores[0]);
  const cat = json('web/mundo/datos/catalogo.json'), gente = json('web/mundo/datos/personas.json').personas, unicos = l => [...new Set(l)];
  const flora = unicos(Object.keys(m.flora).map(k => k.replace(VARIANTE, ''))).map(k => bonito(k)).sort((a, b) => a.localeCompare(b, 'es'));
  const orden = l => unicos(l).sort((a, b) => a.localeCompare(b, 'es')), mar = unicos(m.mar);
  const { PLATICAS } = await import(path.join(RAIZ, 'web/mundo/js/gente/platicas.js')), gestos = fs.readFileSync(path.join(RAIZ, 'web/mundo/js/gente/gestos.js'), 'utf8').match(/^ {2}\w+: +\{/gm).length;
  const { USOS } = await import(path.join(RAIZ, 'web/mundo/js/objetos/usos_tabla.js'));
  const n = f => json(f).secciones.reduce((t, x) => t + Object.values(x).find(Array.isArray).length, 0);
  const tipo = t => m.piezas.filter(x => x === t).length;
  return { grupos: [
    { id: 'naturaleza', titulo: 'Naturaleza', cifras: [
      { id: 'plantas', n: m.plantas, que: 'plantas sembradas' }, { id: 'flora', n: flora.length, que: 'especies de flora', lista: flora },
      { id: 'mar', n: mar.length, que: 'especies del mar', lista: mar }, { id: 'mariposas', n: unicos(m.mariposas).length, que: 'especies de mariposas', lista: orden(m.mariposas) }, { id: 'colibries', n: m.colibries.length, que: 'especies de colibríes', lista: orden(m.colibries) }, { id: 'aves', n: m.aves.length, que: 'especies de aves', lista: orden(m.aves) }, { id: 'buhos', n: m.buhos.length, que: 'especies de búhos', lista: orden(m.buhos) }, { id: 'arrecifes', n: m.arrecifes, que: 'arrecifes para bucear' }] },
    { id: 'arte', titulo: 'Arte', cifras: [
      { id: 'cuadros', n: m.arte.colgadas, que: 'cuadros colgados' }, { id: 'obras', n: m.arte.obras, que: 'pinturas distintas' }, { id: 'esculturas', n: m.arte.esculturas, que: 'esculturas puestas' }, { id: 'piezas', n: m.arte.distintas, que: 'esculturas distintas' }] },
    { id: 'objetos', titulo: 'Objetos', cifras: [
      { id: 'puestos', n: m.puestos, que: 'objetos en su lugar' }, { id: 'distintos', n: cat.total, que: 'objetos distintos' }, { id: 'usos', n: USOS.length, que: 'maneras de usarlos' }, { id: 'cajones', n: m.cajones, que: 'cajones y puertas que se abren' }, ...Object.entries(cat.familias).map(([k, f]) => ({ id: 'o_' + k, n: f.objetos, que: DONDE[k] || 'de ' + f.nombre.toLowerCase(), lista: f.subs }))] },
    { id: 'gente', titulo: 'Gente', cifras: [
      { id: 'habitantes', n: gente.length, que: 'habitantes con nombre e historia' }, { id: 'equipo', n: gente.filter(p => p.rol === 'equipo').length, que: 'del equipo de la isla' }, { id: 'huespedes', n: gente.filter(p => p.rol !== 'equipo').length, que: 'huéspedes' }, { id: 'paises', n: unicos(gente.map(p => p.pais)).length, que: 'países de origen', lista: unicos(gente.map(p => p.pais)) }, { id: 'oficios', n: unicos(gente.filter(p => p.sexo === 'f').map(p => p.oficio)).length, que: 'oficios' }, { id: 'gestos', n: gestos, que: 'gestos y maneras de moverse' }, { id: 'platicas', n: PLATICAS.length, que: 'pláticas entre ellos' }, { id: 'juegos', n: json('data/mundo.json').actividades.length, que: 'cosas que hacen juntos' }] },
    { id: 'vivir', titulo: 'Para vivirla', cifras: [
      { id: 'experiencias', n: n('data/experiencias.json'), que: 'experiencias' }, { id: 'platillos', n: n('data/platillos.json'), que: 'platillos' }, { id: 'masajes', n: n('data/masajes.json'), que: 'masajes' }, { id: 'tiendas', n: n('data/tiendas.json'), que: `piezas en ${tipo('tienda')} tiendas` }, { id: 'villas', n: tipo('villa'), que: 'villas' }, { id: 'edificios', n: m.piezas.length, que: 'edificios y lugares' }] },
  ] };
}

(async () => {
  const nuevo = await cuenta(), viejo = fs.existsSync(SALE) ? JSON.parse(fs.readFileSync(SALE, 'utf8')) : null;
  const plano = c => Object.fromEntries(c.grupos.flatMap(g => g.cifras).map(x => [x.id, x.n])), a = viejo ? plano(viejo) : {}, b = plano(nuevo);
  const cambios = Object.keys({ ...a, ...b }).filter(k => a[k] !== b[k]);
  if (process.argv[2] === 'revisa') { console.log(cambios.length ? 'el censo está atrasado: ' + cambios.map(k => `${k} ${a[k]} → ${b[k]}`).join(', ') + '\n(corre: node herramientas/censo.cjs)' : `el censo está al día (${Object.keys(b).length} cifras)`); process.exit(cambios.length ? 1 : 0); }
  // historia: lo que había en cada conteo, para enseñar cuánto creció
  const hoy = new Date().toISOString().slice(0, 10), historia = (viejo?.historia || []).filter(h => h.fecha !== hoy); if (cambios.length || !historia.length) historia.push({ fecha: hoy, n: b }); else if (viejo) historia.splice(0, historia.length, ...viejo.historia);
  fs.writeFileSync(SALE, JSON.stringify({ _: 'RLR · lo escribe herramientas/censo.cjs; no se edita a mano', fecha: hoy, grupos: nuevo.grupos, historia: historia.slice(-40) }));
  console.log(nuevo.grupos.map(g => `${g.titulo}: ` + g.cifras.map(c => `${c.n.toLocaleString('es-MX')} ${c.que}`).join(' · ')).join('\n'));
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });
