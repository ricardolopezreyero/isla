// RLR · Isla La Encantada — Ricardo López Reyero
// De data/precios.json (lo único que se edita) arma web/mundo/datos/precios.json: cada cosa que se contrata con su precio, su foto y a dónde te lleva.
// Lo lee la isla (nucleo/precios.js) y también el servidor (src/cuentas.js): por eso nadie puede mandar otro precio.
//   node herramientas/precios.mjs            arma el archivo         node herramientas/precios.mjs revisa     sólo dice si está al día y completo (lo usan las pruebas)
// Cada renglón: { id, cat, grupo, nombre, texto, mxn, unidad, foto, horas?, cupo?, … }   horas: cuánto dura tuyo · cupo: cuántos caben a la vez · pronto: está en la carta, pero todavía no se sirve · unico: se compra una sola vez y es tuyo para siempre
import fs from 'node:fs';
const _RLR = 'Ricardo López Reyero', RAIZ = new URL('../', import.meta.url).pathname, json = f => JSON.parse(fs.readFileSync(RAIZ + f, 'utf8')), SALE = 'web/mundo/datos/precios.json';
const P = json('data/precios.json'), M = json('data/mundo.json'), B = json('data/bebidas.json').bebidas, C = json('web/mundo/modelos/platillos/platillos.json'), MENU = json('web/mundo/datos/menu.json').secciones, mal = [];
const plano = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/ \(.*\)/, '').replace(/^chiles en /, 'chile en ').replace('new york strip steak', 'new york').replace('mariscos y pollo', 'mariscos').replace('pulpo al olivo', 'pulpo a las brasas al olivo');
const GRUPO = { 'Cocina Mexicana Premium': 'Cocina mexicana', 'Cocina de Estados Unidos Premium': 'Cocina de Estados Unidos', 'Cocina Peruana Premium': 'Cocina peruana', 'Cocina Internacional y Postres Premium': 'Cocina internacional', 'Selección Adicional de Platillos Premium': 'Desayunos y antojos' };
const DE_MAS = { tacos_al_pastor: 'Cocina mexicana', guacamole: 'Cocina mexicana', canasta_totopos: 'Cocina mexicana', desayuno_isla: 'Desayunos y antojos', pizza_lena: 'Cocina internacional', tabla_quesos: 'Cocina internacional', pesca_talla: 'Cocina mexicana', langosta: 'Cocina internacional', panera: 'Cocina internacional', botanero: 'Cocina internacional' };
const TEXTO = { tacos_al_pastor: 'Del trompo, con piña, cebolla y cilantro.', guacamole: 'Hecho al momento en molcajete, con totopos.', canasta_totopos: 'Recién hechos, con dos salsas de molcajete.', desayuno_isla: 'Pan tostado con aguacate y huevo, tocino, papas y jitomates.', pizza_lena: 'Jamón serrano y arúgula, del horno de leña.', tabla_quesos: 'Quesos, jamón serrano, higos y nueces.', pesca_talla: 'La pesca del día abierta a las brasas.', langosta: 'A las brasas, con mantequilla y limón.', panera: 'Del horno, con mantequilla de la casa.', botanero: 'Nueces, aceitunas y habas.',
  pastel_chocolate: 'Húmedo, con frutos rojos.', tres_leches: 'Bañado en tres leches, con fruta fresca.', flan: 'Con cajeta de Celaya.', helado: 'Tres bolas: vainilla, fresa y chocolate.', churros: 'Crujientes, con chocolate y cajeta.', plato_fruta: 'Cortada al momento.' };
const art = [], va = a => { if (art.some(x => x.id === a.id)) mal.push(`${a.id} está dos veces`); if (!a.pronto && !Number.isInteger(a.mxn)) mal.push(`${a.id}: falta su precio`); art.push(a); };

// ── Villas y habitaciones: salen de donde están en el mundo; si mañana hay una villa más, aquí aparece sola ──
const casa = P.articulos.filter(a => a.cat === 'hospedaje'), OTROS = P.articulos.filter(a => a.cat !== 'hospedaje'), v = P.villas, h = P.habitaciones; casa.forEach(va);
for (const p of M.piezas.filter(p => p.tipo === 'ala')) va({ id: p.id, cat: 'hospedaje', grupo: 'Habitaciones y suite', nombre: `Habitación en el ${p.nombre}`, texto: 'Cuarto con terraza y vista al mar. Bar en la azotea del ala.', mxn: h.mxn, unidad: h.unidad, foto: `./fotos/${p.id}.webp`, horas: h.horas, cupo: h.cupo });
for (const p of M.piezas.filter(p => p.tipo === 'villa')) va({ id: p.id, cat: 'hospedaje', grupo: 'Villas con alberca', nombre: p.nombre, texto: 'Dos niveles, alberca infinita privada, terraza de teca y comedor bajo pérgola.', mxn: v.mxn, unidad: v.unidad, foto: `./fotos/${p.id}.webp`, horas: v.horas, cupo: v.cupo });
for (const a of OTROS) va(a);

// ── Los avatares de la versión 7: `mujeres` y `hombres` dicen de qué número a qué número van (la 7.12 es v712; el «Hombre 7.12», h412); su foto vive en el Avatar, junto a ellos ──
const A = P.avatares, FOTO_AV = id => `https://avatar.capitaltorreon.com/isla/2/mini/${id}.webp`, ID_AV = { v: n => `v7${n}`, h: n => `h${400 + n}` };
for (const [l, grupo, uno, tramos] of [['v', 'Mujeres', 'Mujer', A.mujeres], ['h', 'Hombres', 'Hombre', A.hombres]]) for (const [de, hasta] of tramos) for (let n = de; n <= hasta; n++) va({ id: `av_${ID_AV[l](n)}`, cat: 'avatares', grupo, nombre: `${uno} 7.${n}`, texto: 'Camina, platica y gesticula contigo en la isla. Persona inventada: no es nadie real.', mxn: A.mxn, unidad: A.unidad, foto: FOTO_AV(ID_AV[l](n)), unico: true });

// ── La carta: el nombre y la descripción son los del menú; la foto, del mismo plato que te sirven ──
const de = new Map(Object.entries(C).map(([id, c]) => [plano(c.nombre), id])), puestos = new Set(), plato = (id, grupo, nombre, texto) => { puestos.add(id); va({ id: 'c_' + id, cat: 'alimentos', grupo, nombre, texto, mxn: P.platillos[id], unidad: '', foto: `./fotos/c_${id}.webp` }); };
for (const s of MENU) { for (const p of s.platos) { const id = de.get(plano(p.nombre)), nombre = p.nombre.replace(/ \(.*\)/, ''); if (id) plato(id, GRUPO[s.titulo], nombre, p.descripcion); else if (Number.isInteger(P.muy_pronto[p.nombre])) va({ id: 'c_' + plano(p.nombre).replace(/[^a-z]+/g, '_').slice(0, 24), cat: 'alimentos', grupo: GRUPO[s.titulo], nombre, texto: p.descripcion, mxn: P.muy_pronto[p.nombre], unidad: '', foto: '', pronto: true }); else mal.push(`«${p.nombre}» no tiene modelo ni precio`); }
  for (const [id, g] of Object.entries(DE_MAS)) if (g === GRUPO[s.titulo]) plato(id, g, C[id].nombre, TEXTO[id]); }
for (const [id, c] of Object.entries(C)) if (!puestos.has(id)) { if (!TEXTO[id]) mal.push(`${id}: está servido en la isla y no sale en la carta`); plato(id, 'Postres', c.nombre, TEXTO[id] || ''); }
for (const b of B) va({ id: 'b_' + b.id, cat: 'alimentos', grupo: b.grupo, bebida: true, nombre: b.nombre, texto: b.texto, mxn: P.bebidas[b.id] ?? P.bebidas_por_grupo[b.grupo], unidad: '', foto: `./fotos/b_${b.id}.webp` });

// ── La ropa de Casa Marea: sale de data/ropa.json ya abierta (herramientas/ropa/catalogo.py). El precio es el del corte ──
const ROPA = json('web/mundo/datos/ropa.json'), TELA = { punto: 'punto de algodón', algodon: 'algodón', pique: 'piqué de algodón', lino: 'lino', mezclilla: 'mezclilla',saten: 'satín', lycra: 'lycra', lana: 'lana fría', encaje: 'encaje', terciopelo: 'terciopelo', cuero: 'piel' };
for (const c of ['casual', 'bano', 'elegante', 'interior']) for (const s of 'fm') for (const p of ROPA.prendas.filter(p => p.c === c && p.s === s)) { if (!TELA[p.t]) mal.push(`${p.id}: no sé cómo se llama su tela (${p.t})`); va({ id: 'r_' + p.id, cat: 'ropa', grupo: `${ROPA.categorias[c]} · ${s === 'f' ? 'mujer' : 'hombre'}`, nombre: p.n, texto: `De ${TELA[p.t]}. ${s === 'f' ? 'Mujer' : 'Hombre'}.`, mxn: p.p, unidad: '', foto: `./fotos/r_${p.id}.webp` }); }

for (const id of [...Object.keys(P.platillos)]) if (!C[id]) mal.push(`platillos.${id} no existe`); for (const id of Object.keys(P.bebidas)) if (!B.some(b => b.id === id)) mal.push(`bebidas.${id} no existe`);
for (const a of art) if (!P.categorias.some(c => c[0] === a.cat)) mal.push(`${a.id}: categoría desconocida`);
const sinFoto = art.filter(a => !a.pronto && !a.foto.startsWith('https:') && !fs.existsSync(a.foto.startsWith('/') ? RAIZ + 'web' + a.foto : RAIZ + 'web/mundo/' + a.foto.slice(2)));
if (art.some(a => /cueva|gruta|submarin|tunel/i.test(JSON.stringify(a)))) mal.push('hay algo reservado en la lista');
const sal = JSON.stringify({ RLR: _RLR, usd: P.usd, descuento: P.descuento, cobro: P.cobro, categorias: P.categorias, articulos: art }).replace(/,\{"id"/g, ',\n{"id"') + '\n';
if (process.argv[2] === 'revisa') { if (!fs.existsSync(RAIZ + SALE) || fs.readFileSync(RAIZ + SALE, 'utf8') !== sal) mal.push(`${SALE} no está al día: corre node herramientas/precios.mjs`); if (sinFoto.length) mal.push(`sin foto: ${sinFoto.map(a => a.id).join(' ')}`); } else fs.writeFileSync(RAIZ + SALE, sal);
const cuenta = {}; for (const a of art) cuenta[a.cat] = (cuenta[a.cat] || 0) + 1; console.log(art.length, 'cosas con precio ·', JSON.stringify(cuenta), '·', Math.round(sal.length / 1024), 'KB ·', sinFoto.length, 'sin foto todavía');
for (const m of mal) console.log('  ✗', m); process.exit(mal.length ? 1 : 0);
