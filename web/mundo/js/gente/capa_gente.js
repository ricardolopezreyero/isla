// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de gente: la isla viva. Personas vestidas que caminan por las calles, platican de pie, se sientan en
// los restaurantes, salas y rincones del jardín, se recuestan en los camastros, bailan en la playa por la
// noche y hacen yoga al amanecer. Aquí se decide quién es cada quien, dónde está y qué hace; el cuerpo se lo da
// multitud.js (ligero de lejos, completo de cerca). Caminar y respirar son clips; sentarse y recostarse, poses por código
// (pose.js); y encima va lo que cada quien hace con las manos, la cabeza y los pies (gestos.js), con lo que trae (utileria.js).
// Qué hace cada quien por su cuenta lo decide vida.js; lo que hacen juntos (voleibol, ajedrez, guitarra…), actividades.js.
// Sólo se animan y dibujan las personas cercanas al visitante.
// Los asientos vienen de los modelos (ancla `asiento` de indice.json) y de las capas de paisaje (`asientos`);
// los que quedan libres se ofrecen al visitante («Sentarse»).
// Cada persona es uno de los habitantes del censo (datos/personas.json): tiene nombre, historia, carácter y avatar.
// En el mundo anda una parte de ellos a la vez; quién sale depende del día y de la hora en que se entra.
import * as THREE from 'three';
import { Multitud } from './multitud.js';
import { D, altura } from '../nucleo/datos.js';
import { azarDe } from '../naturaleza/flora.js';
import { anclasMundo, indiceModelos, aLocal, cuartoEn } from '../nucleo/anclas.js';
import { LUGARES } from '../nucleo/lugares.js';
import { mueveFino } from './fino.js';
import { generadas, repartidas } from './generador.js';
import { huesosDe, altoPelvis, posaSentado, posaRecostado, posaNado, INCLINA_RECOSTADO, giraHueso, guardaPose, devuelvePose, separaBrazos } from './pose.js';
import { anchos } from './medida.js';
import { dotaGestos, aplicaGestos, haz, suelta } from './gestos.js';
import { Utileria } from './utileria.js';
import { creaVida } from './vida.js';
import { creaActividades } from './actividades.js';
import { caracterDe, encarna as ponCaracter, mirada, ponCabeza } from './caracter.js';
import { creaMovimiento } from './movimiento.js';

const VER = 150, SOLTAR = 170;        // metros: a partir de dónde se dibuja / se deja de dibujar a quien camina
const VER_QUIETO = 95;                // quien está sentado o de pie se dibuja desde más cerca
const VER_ADENTRO = 26, VER_YATE = 60;  // en los yates: quien está tras el cristal ahumado sólo se dibuja desde a bordo; la tripulación de cubierta, desde el muelle
const GESTOS2 = 45 * 45;              // (m²) hasta aquí se mueven las manos; más lejos sólo quedan las posturas de cuerpo entero
// Qué tan concurrido está cada lugar (probabilidad de que un grupo de asientos esté ocupado)
const GANAS = { restaurante: 0.8, club_playa: 0.8, alberca: 0.5, lobby: 0.55, horizonte: 0.4, spa: 0.3, club_nautico: 0.45, suite: 0.3, tienda: 0.3, tienda_moda: 0.25, mirador: 0.6,
  yate: 0.10, yate_b: 0.10, yate_c: 0.10, yate_insignia: 0.22,
  villa: 0.05, villa_b: 0.05, villa_c: 0.05, ala: 0.03, vegetacion: 0.4, playa: 0.3, rocas: 0.25, cuevas: 0.12 };
const VISITAS = 60;                   // cuántos visitantes de verdad caben a la vista (los 50 de una plática y los que pasen)
const EN_FOGATA = 5;                  // cuántos se sientan de noche en cada fogata de la arena (de 7 lugares: siempre quedan dos para el visitante)
const RECOSTADOS = new Set(['camastro', 'cama', 'hamaca', 'balinesa']);

const CLASE = ['yoga_montana', 'yoga_media_luna', 'yoga_guerrero1', 'yoga_guerrero', 'yoga_triangulo', 'yoga_arbol', 'yoga_silla', 'yoga_medita'], POSE = {};      // la clase completa, en su orden
export async function monta(mundo) {
  const total = mundo.calidad.gente;
  const rutas = (mundo.capas.caminos?.rutas || []).filter(r => !r.puente && r.largo > 90);
  if (!total || !rutas.length) return { actualiza() {} };
  const r = azarDe(4107);
  const grupo = new THREE.Group();
  grupo.name = 'gente';
  mundo.escena.add(grupo);
  const personas = [];

  // Peso de cada calle: las del hotel y el eje del lobby llevan más gente
  const peso = ruta => ruta.largo * (/hotel|lobby|alas|alberca/i.test(ruta.nombre) ? 2.6 : /spa|marina|restaurante/i.test(ruta.nombre) ? 1.3 : /norte/i.test(ruta.nombre) ? 0.15 : 0.8);
  const pesos = rutas.map(peso), suma = pesos.reduce((a, b) => a + b, 0);
  const eligeRuta = () => { let k = r() * suma; for (let i = 0; i < rutas.length; i++) { k -= pesos[i]; if (k <= 0) return rutas[i]; } return rutas[0]; };

  /** Punto de una ruta a `s` metros del inicio, corrido `lado` metros a la derecha del sentido `dir`. */
  const tmp = new THREE.Vector3(), vista = new THREE.Vector3(), ejeX = new THREE.Vector3();
  function enRuta(ruta, s, lado, dir, o) {
    const n = ruta.pts.length - 1, f = Math.max(0, Math.min(n - 1e-4, s / ruta.largo * n)), i = f | 0, t = f - i;
    const a = ruta.pts[i], b = ruta.pts[i + 1], tx = b[0] - a[0], tn = b[1] - a[1], l = Math.hypot(tx, tn) || 1;
    const e = a[0] + tx * t + (tn / l) * lado * dir, nn = a[1] + tn * t - (tx / l) * lado * dir;
    o.pos.set(e, ruta.h ?? altura(e, nn) + 0.07, -nn);
    o.giro = Math.atan2(tx * dir, -tn * dir) + Math.PI;      // frente del modelo = +Z
  }

  const local = (p, x, y) => { const a = p.mira * Math.PI / 180, s = Math.sin(a), c = Math.cos(a); return [p.e + x * c + y * s, p.n - x * s + y * c]; };
  const de = tipo => D.piezas.find(p => p.tipo === tipo);
  const alguien = (modo, k, extra) => ({ pos: new THREE.Vector3(), giro: 0, visible: false, obj: null, mezcla: null, modo, quieto: modo !== 'camina', k, frente: new THREE.Vector3(0, 0, 1), ...extra });
  const nueva = (modo, extra = {}) => { const o = alguien(modo, personas.length, extra); personas.push(o); return o; };
  const mira = (o, rumboGrados) => { const a = THREE.MathUtils.degToRad(rumboGrados); o.frente.set(Math.sin(a), 0, -Math.cos(a)); o.giro = Math.PI - a; };

  // ── Asientos: los que declaran los modelos y los rincones del paisaje ─────────────────────
  const asientos = [];
  const idxModelos = await indiceModelos(), cuartoDe = a => { if (!/^yate/.test(a.modelo)) return ''; const l = idxModelos[a.modelo]?.anclas?.cuarto, k = cuartoEn(l, aLocal(a.pieza, a.pos)); return k < 0 ? '' : l[k].zona; };
  const PRIVADO = /camarote|tripulacion|literas|capitan|recamara|puente/;                    // en los yates, a los camarotes no se mete nadie: son del visitante
  for (const a of await anclasMundo('asiento')) asientos.push({ pos: a.pos, rumbo: a.rumbo, tipo: a.tipo || 'silla', lugar: a.modelo, grupo: a.lugar, zona: cuartoDe(a) });
  for (const capa of ['vegetacion', 'playa', 'rocas', 'cuevas', 'casas']) {
    for (const a of mundo.capas[capa]?.asientos || []) asientos.push({ pos: a.pos, rumbo: a.rumbo || 0, tipo: a.tipo || 'banco', lugar: capa, grupo: `${capa}:${a.grupo ?? asientos.length}`, propio: true, fogata: a.fogata ?? null });
  }
  // Se ocupan por grupos (una mesa completa, una sala): así la gente queda platicando y no regada
  const porGrupo = new Map();
  for (const a of asientos) { if (a.fogata !== null && a.fogata !== undefined) continue; if (!porGrupo.has(a.grupo)) porGrupo.set(a.grupo, []); porGrupo.get(a.grupo).push(a); }
  const candidatos = [], mesas = [], juntos = new Map(); let nMesa = 0;
  for (const lista of porGrupo.values()) {
    const g = GANAS[lista[0].lugar] ?? 0.2;
    // un «grupo» grande (todo un salón) se parte en mesas: vecinos a menos de 2.6 m
    const libres = lista.filter(a => a.tipo !== 'jacuzzi' && !(a.zona && PRIVADO.test(a.zona)));
    while (libres.length) {
      const mesa = [libres.pop()];
      for (let i = libres.length - 1; i >= 0; i--) if (libres[i].pos.distanceToSquared(mesa[0].pos) < 2.6 * 2.6) mesa.push(libres.splice(i, 1)[0]);
      if (lista[0].lugar === 'restaurante' && mesa.length >= 2) { const c = new THREE.Vector3(); mesa.forEach(m => c.add(m.pos)); mesas.push(c.multiplyScalar(1 / mesa.length)); }
      if (r() > g) continue;
      const cuantos = Math.max(1, Math.round(mesa.length * (0.55 + r() * 0.45)));
      const nota = g + r() * 0.5;
      mesa.slice(0, Math.min(cuantos, 6)).forEach(a => { a.mesa = nMesa; candidatos.push([nota, a]); }); nMesa++;
    }
  }
  candidatos.sort((a, b) => b[0] - a[0]);
  const nSent = Math.min(candidatos.length, Math.round(total * 0.42));
  for (const [, a] of candidatos.slice(0, nSent)) {
    a.ocupado = true;
    const o = nueva(RECOSTADOS.has(a.tipo) ? 'recostado' : 'sentado');
    o.pos.copy(a.pos); mira(o, a.rumbo);
    o.staff = false; o.lugar = a.lugar; o.adentro = !!a.zona && a.zona !== 'club'; if (/^yate/.test(a.lugar)) o.hasta = o.adentro ? VER_ADENTRO : VER_YATE; else if (a.lugar === 'tienda_moda') o.hasta = VER_ADENTRO;      // cuatro pisos: de un piso no se ve a la gente de otro
    if (o.modo === 'sentado') { if (!juntos.has(a.mesa)) juntos.set(a.mesa, []); juntos.get(a.mesa).push(o); }
  }
  // Las fogatas de la arena se llenan al anochecer: sillones y pufs con gente platicando; de día sus lugares están libres
  const ruedas = new Map(), rf = azarDe(1907);
  for (const a of asientos) if (a.fogata !== null && a.fogata !== undefined) { if (!ruedas.has(a.fogata)) ruedas.set(a.fogata, []); ruedas.get(a.fogata).push(a); }
  for (const lugares of ruedas.values()) {
    const libres = lugares.slice(), l = []; while (libres.length > (mundo.calidad.nombre === 'baja' ? 4 : lugares.length - EN_FOGATA)) {
      const a = libres.splice(rf() * libres.length | 0, 1)[0], o = nueva('sentado', { staff: false, horario: 'noche', lugar: 'playa' });
      o.pos.copy(a.pos); mira(o, a.rumbo); l.push(o);
      o.silla = a; Object.defineProperty(a, 'ocupado', { get: () => !!a.tomada || (o.visible && o.pos.distanceToSquared(a.pos) < 0.3), set: v => { a.tomada = v; } });      // libre mientras no haya nadie; y si el visitante llegó primero, es suyo
    }
    juntos.set(nMesa++, l);
  }
  // La llegada: lo primero que ve quien entra tiene que estar vivo. Se ocupan los camastros y sillas más
  // cercanos al punto de llegada (aparte del cupo: son pocos y es la primera impresión).
  // Son dos sitios (el muelle de bienvenida y la terraza de la alberca) y entre los dos se reparte el mismo número de siempre.
  const llegada = LUGARES.find(l => l.id === 'llegada')?.punto(), pisoDe = p => Math.max(altura(p.e, p.n), mundo.colisiones.piso(p.e, altura(p.e, p.n) + (p.alto ?? 1.2), -p.n) ?? -99);
  if (llegada) llegada.h = pisoDe(llegada);
  for (const [id, parte] of [['llegada', 0.34], ['terraza', 0.66]]) {
    const p0 = LUGARES.find(l => l.id === id)?.punto(); if (!p0) continue; const pLlegada = new THREE.Vector3(p0.e, pisoDe(p0), -p0.n);
    const cerca = asientos.filter(a => !a.ocupado && a.pos.distanceToSquared(pLlegada) < 34 * 34 && a.pos.distanceToSquared(pLlegada) > (id === 'terraza' ? 16 : 4))
      .sort((a, b) => a.pos.distanceToSquared(pLlegada) - b.pos.distanceToSquared(pLlegada));
    const cuantos = Math.round((mundo.calidad.nombre === 'baja' ? 4 : mundo.calidad.nombre === 'media' ? 8 : 12) * parte);
    for (const a of cerca.filter((_, i) => i % 2 === 0).slice(0, cuantos)) {            // uno sí y uno no: quedan camastros libres para el visitante
      a.ocupado = true;
      const o = nueva(RECOSTADOS.has(a.tipo) ? 'recostado' : 'sentado', { staff: false, escena: true });
      o.pos.copy(a.pos); mira(o, a.rumbo);
    }
  }
  // Los asientos libres de los modelos se ofrecen al visitante; los del paisaje ya los ofrece su capa:
  // si alguien ocupó uno de esos, se retira el ofrecimiento
  for (const a of asientos) {
    if (a.propio) { if (a.ocupado) { const i = mundo.interacciones.findIndex(it => it.pos && it.pos.distanceToSquared(a.pos) < 0.2); if (i >= 0) mundo.interacciones.splice(i, 1); } continue; }
    if (a.ocupado) continue;
    const recostado = RECOSTADOS.has(a.tipo);
    mundo.interacciones.push({ pos: a.pos, radio: 1.5, texto: recostado ? 'Recostarse' : 'Sentarse', accion: () => mundo.capas.yo?.sienta(a.pos, a.rumbo, recostado ? 1 : 0) });
  }

  // ── De pie en los lugares de estar ───────────────────────────────────────────────────────
  const sitios = [];
  const ZONA = { lobby: 'recepcion', alberca: 'playa', club_playa: 'bar', restaurante: 'comedor', spa: 'spa' };
  const pie = (tipo, x, y, miraLocal, staff = false, h = 0.6) => { const p = de(tipo); if (!p) return; const [e, n] = local(p, x, y); sitios.push({ e, n, h: p.h + h, rumbo: p.mira + miraLocal, staff, zona: staff ? ZONA[tipo] : null, lugar: tipo }); };
  pie('lobby', -2, -8.6, 0, true); pie('lobby', 2.5, -8.6, 0, true); pie('lobby', -9, -1.5, 90); pie('lobby', -8, -2.5, -60); pie('lobby', 6, 12, 180);
  pie('alberca', -36.4, -2, 90, true, 0.5); pie('alberca', -30, 3, -90, false, 0.5); pie('alberca', 5, -15, 0, false, 0.5); pie('alberca', 6.2, -15.4, 140, false, 0.5); pie('alberca', -8, 17, 180, false, 0.5); pie('alberca', 30, 12, 200, false, 0.5);
  pie('club_playa', 0.8, 1.2, 0, true, 0.35); pie('club_playa', 5, 2, -110, false, 0.35); pie('club_playa', 4.6, -3, -60, false, 0.35);
  pie('restaurante', -9.8, -18.7, 0, true, 2.4); pie('restaurante', -12, -3.5, 20, false, 2.4); pie('restaurante', -10.8, -3.2, -40, false, 2.4); pie('restaurante', 14, -3.4, 0, false, 2.4);
  pie('horizonte', -6, 13.6, 10); pie('horizonte', -4.8, 14, -50); pie('horizonte', 26, 30, 0);
  pie('club_nautico', -3, 6, 0, false, 0.5); pie('spa', 0, -6.5, 180, true, 0.5); pie('suite', -2.9, 7.5, 0, false, 0.5);
  pie('mirador', -0.8, 1.6, 0, false, 0.4); pie('mirador', 0.6, 1.7, -12, false, 0.4);
  const nPie = Math.min(sitios.length, Math.round(total * 0.16));
  for (let i = 0; i < nPie; i++) { const s = sitios[i], o = nueva('pie'); o.pos.set(s.e, s.h, -s.n); mira(o, s.rumbo); o.giro = -s.rumbo * Math.PI / 180 + Math.PI; o.staff = s.staff; o.zona = s.zona; o.lugar = s.lugar; }

  // ── El equipo de la isla en sus puestos ─────────────────────────────────────────────────
  // Servicio de gran hotel: además de los huéspedes, cada villa tiene a sus tres personas, cada ala a su
  // camarista y su mayordomía de piso, y hay gente del equipo en jardines, barras, playa, marina y senderos.
  // No cuentan contra el cupo de `calidad.gente`: sólo toman cuerpo cuando el visitante anda cerca.
  const baja = mundo.calidad.nombre === 'baja';
  const puestos = []; let casas = 0;
  const puesto = (e, n, h, rumbo, zona, oficio, extra = {}) => puestos.push({ e, n, h, rumbo, zona, oficio, ...extra });
  const enPieza = (p, x, y, miraLocal, zona, oficio, h = 0.6, extra) => { const [e, n] = local(p, x, y); puesto(e, n, h == null ? null : p.h + h, p.mira + miraLocal, zona, oficio, extra); };
  const lista = t => (t ? t.split(' ') : null), tareas = new Map(), tareaDe = a => { const k = a.postura + '|' + a.hace; if (!tareas.has(k)) tareas.set(k, { postura: lista(a.postura), hace: lista(a.hace) }); return tareas.get(k); };
  const luces = await anclasMundo('luz'), apagadores = baja ? [] : await anclasMundo('apagador'), espejos = await anclasMundo('espejo');
  const enAncla = (a, adelante, zona, oficio, extra) => { if (a) puesto(a.pos.x + a.frente.x * adelante, -(a.pos.z + a.frente.z * adelante), a.pos.y - 1.1, a.rumbo, zona, oficio, extra); };
  for (const p of D.piezas) {
    const luz = z => luces.filter(a => a.pieza === p && a.zona === z);
    if (p.tipo === 'villa') {
      const num = Number(/\d+/.exec(p.nombre || '')?.[0]) || 0, s = p.variante === 1 ? -1 : 1;      // la variante B va en espejo
      enPieza(p, 0.4 * s, -9.0, 180, 'villas', /mayordom/, 0.45, { villa: num });                    // recibe en la puerta
      if (baja) continue;
      enPieza(p, 3.1 * s, 1.7, 0, 'villas', /camarista/, 0.45, { villa: num });                      // sale a la terraza
      const cocina = luz('cocina')[0];
      if (num % 2 && cocina) enPieza(p, cocina.x, cocina.y - 1.1, 0, 'villas', /chef/, 0.45, { villa: num });
      else enPieza(p, -15.5 * s, 7, 90 * s, 'villas', /jardiner|chef/, null, { villa: num });          // en el jardín, junto a la alberca
    } else if (p.tipo === 'ala') {
      const sw = apagadores.filter(a => a.pieza === p);
      enAncla(sw.find(a => a.zona === 'h103'), 0.8, 'pisos', /camarista/);
      enAncla(sw.find(a => a.zona === 'h207'), 0.8, 'pisos', /mayordom|supervis/);
    } else if (p.tipo === 'lobby') {
      enPieza(p, -3.6, 14.2, 0, 'recepcion', /botones/); enPieza(p, 3.6, 14.2, 0, 'recepcion', /botones/);
      enPieza(p, 4.6, 8.6, -40, 'recepcion', /anfitri/); enPieza(p, -5.2, 13.4, 20, 'recepcion', /chofer|botones/);      // a los lados del espejo de agua
      luz('concierge').slice(0, 2).forEach((a, i) => enPieza(p, a.x + (i ? 0.9 : -0.9), a.y, 0, 'recepcion', /concierge/));
      luz('boutique').slice(0, 1).forEach(a => enPieza(p, a.x, a.y + 0.9, 180, 'recepcion', /recepcionista|fotógraf/));
    } else if (p.tipo === 'restaurante') {
      enPieza(p, -1.9, -16.9, -20, 'bar', /bartender/, 2.4); enPieza(p, 1.7, -17.0, 25, 'bar', /bartender/, 2.4);      // adentro de la barra
      for (const l of [-1, 1]) enPieza(p, 17.61 * l, -18.06, -130 * l, 'comedor', /anfitri.*restaurante/, 2.4, { frase: 'Buenas noches. ¿Mesa en el salón o en la terraza? Su lugar está listo.' });      // detrás del atril de cada entrada
      enPieza(p, -21.7, -13.9, 100, 'comedor', /sommelier/, 2.4, { frase: 'Hoy decanté un tinto de la casa. ¿Le sirvo una copa para que lo pruebe?' });                                     // junto al carro de vinos
      if (!baja) { enPieza(p, -7.75, -3.0, 180, 'comedor', /capit.*meser/, 2.4, { frase: 'Tenemos quesos de la región y té recién hecho. Con confianza.' }); enPieza(p, 10.1, -3.0, 180, 'comedor', /ayudante/, 2.4, { frase: 'El pan acaba de salir, y el carro de postres también.' }); }
    } else if (p.tipo === 'alberca') {
      enPieza(p, -36.4, 1.6, 90, 'bar', /bartender/, 0.5); enPieza(p, -20, 20.6, 180, 'playa', /salvavidas/, 0.5); enPieza(p, 24, -19.6, 0, 'playa', /salvavidas/, 0.5);
      enPieza(p, 10.6, -18.95, 0, 'playa', /mozo|moza/, 0.52, { frase: 'Bienvenido a la Casa de la Alberca. ¿Le doy una toalla, un sombrero, una almohadita?' });      // tras el mostrador
      if (!baja) enPieza(p, 8.5, 15.2, -60, 'playa', /mozo|moza/, 0.5, { frase: 'La hamaca está libre. ¿Le traigo una almohadita?' });
    } else if (p.tipo === 'club_playa') {
      enPieza(p, -0.8, -1.2, 180, 'bar', /bartender/, 0.35); enPieza(p, -9, 9, 0, 'playa', /salvavidas/, null); enPieza(p, 6.95, -1.25, -70, 'playa', /mozo|moza/, 0.35, { frase: 'Toallas, sombreros, sombrillas… lo que necesite para la playa, aquí se lo doy.' });
      enPieza(p, 7.2, -6.2, 150, 'bar', /dj|músic/, 0.35);
    } else if (p.tipo === 'spa') {
      enPieza(p, 2.6, -6.3, 180, 'spa', /recepcionista del spa|terapeuta/, 0.5); if (!baja) enPieza(p, 9.1, 8.2, 162, 'spa', /terapeuta/, 0.5, { frase: 'Su bata está tibia y la toalla también. Tómese su tiempo.' });
    } else if (p.tipo === 'cabina_spa') {
      enPieza(p, 1.1, 3.4, 0, 'spa', /terapeuta/, null);
    } else if (p.tipo === 'club_nautico') {
      enPieza(p, -6, 15.6, 0, 'nautico', /capit[aá]n(?!.*meser)/, null); enPieza(p, 5.5, 16.2, -30, 'nautico', /marin/, null); enPieza(p, -2, 6.8, 180, 'nautico', /buceo|deportes/, 0.5);
    } else if (p.tipo === 'marina') {
      enPieza(p, 3, -4, 0, 'nautico', /marin/, null); enPieza(p, -4, -6, 30, 'seguridad', /guardia/, null);
    } else if (p.tipo === 'pista') {
      enPieza(p, 14, 0, -90, 'nautico', /piloto/, 0.3); enPieza(p, 17, 6, -90, 'seguridad', /guardia/, 0.3);
    } else if (p.tipo === 'horizonte') {
      luz('llegada').slice(0, 1).forEach(a => enPieza(p, a.x + 1.2, a.y, 0, 'villas', /mayordom/, 0.6));
      luz('anfitrion').slice(0, 2).forEach(a => enPieza(p, a.x, a.y - 1, 0, 'villas', /mayordom|chef/, 0.6));
      luz('gala').slice(0, 2).forEach((a, i) => enPieza(p, a.x + (i ? 1.5 : -1.5), a.y, 0, 'comedor', /meser/, 0.6));
    } else if (p.tipo === 'tienda') {
      luz('tienda').slice(1, 2).forEach(a => enPieza(p, a.x, a.y - 0.8, 0, 'recepcion', /recepcionista|concierge/, 0.5));
    } else if (p.tipo === 'mirador') {
      enPieza(p, 2.3, 0.4, -40, 'jardin', /guía/, 0.4);
    } else if (p.tipo === 'staff' && !baja) {                                                        // la trastienda: cocina, lavandería y taller
      enPieza(p, -3, 9, 0, 'cocina', /cociner|pasteler|steward/, null); enPieza(p, 2.5, 9.6, 30, 'pisos', /lavander/, null); if (casas++ < 3) enPieza(p, 5, 8.4, -20, 'mantenimiento', /técnica/, null);
    } else if (p.tipo === 'patio_servicio' && !baja) {                                                 // los otros tres técnicos, trabajando: revisa el tablero, oye los enfriadores, lee la presión (de camisa y pantalón: el uniforme de ellas es de vestido)
      enPieza(p, 19.9, -11.9, 180, 'mantenimiento', /técnico/, 0.3); enPieza(p, 4.6, -6.6, 180, 'mantenimiento', /técnico/, 0.3); enPieza(p, -9.4, -8.6, 180, 'mantenimiento', /técnico/, 0.3);
    }
  }
  // Quien atiende en la tienda de ropa: el equipo propio de Casa Marea, varios por piso (ancla «vendedor», tienda_moda.py; quiénes son, TIENDA en personas.py)
  const OFRECE = [['¿Qué número calza? Se los traigo para que los camine en la pasarela.', 'Ese espejo no miente: póngase aquí, que le da la mejor luz.'], ['Con calma, aquí abajo nadie molesta. Todo está por color y por tela.'], ['Esto es Casa Marea: si algo le gusta, el probador está al fondo.', 'Llegaron chaquetas y tenis nuevos. ¿Le busco su talla?', '¿Ya vio el mapa? Le dice en qué piso está cada cosa.'], ['Lo de playa se ve mejor con una túnica encima. ¿Le enseño?', 'Este seca rapidísimo. Pruébeselo y nos vemos en el espejo.'], ['Para la cena de hoy yo llevaría algo de satín. ¿Se lo prueba?', 'Si el traje le queda largo, lo ajusto ahora mismo.'], ['Éste es el Salón de Noche: escoja tres y los vemos en la pasarela.', 'Ese vestido pide caminar despacio. Súbase, yo le aplaudo.', 'Dé la vuelta frente al espejo triple: así se ve de verdad.']], van = [];
  for (const a of await anclasMundo('vendedor')) { const k = van[a.piso] = (van[a.piso] ?? -1) + 1, l = OFRECE[a.piso] || []; puesto(a.pos.x, -a.pos.z, a.pos.y, a.rumbo, 'moda', a.piso === 0 ? /zapater|modista|sastre/ : a.piso >= 4 && k % 3 === 1 ? /modista|sastre/ : /asesor/, { fijo: true, hasta: VER_ADENTRO, frase: l[k % l.length] }); }
  // La tripulación de los yates: cada modelo dice dónde trabaja cada quien y qué hace ahí (ancla «puesto», yates.py)
  for (const a of await anclasMundo('puesto')) if (a.clave || !baja) puesto(a.pos.x, -a.pos.z, a.pos.y, a.rumbo, 'yates', new RegExp('^' + a.oficio), { fijo: true, tarea: tareaDe(a), hasta: /^(club)?$/.test(cuartoDe(a)) ? VER_YATE : VER_ADENTRO });
  // meseros entre las mesas: en el pasillo que queda entre dos mesas vecinas
  if (!baja) {
    let k = 0;
    for (let i = 0; i < mesas.length && k < 10; i += 3) {
      const a = mesas[i]; let mejor = null, dm = 1e9;
      for (const b of mesas) { const d = a.distanceTo(b); if (d > 3.2 && d < 6.5 && d < dm) { dm = d; mejor = b; } }
      if (!mejor) continue;
      puesto((a.x + mejor.x) / 2, -(a.z + mejor.z) / 2, a.y - 0.45, THREE.MathUtils.radToDeg(Math.atan2(a.x - mejor.x, -(a.z - mejor.z))), 'comedor', k % 4 === 3 ? /capit|ayudante/ : /meser/);
      k++;
    }
    // mozos de playa y alberca, detrás de una fila de camastros
    asientos.filter(a => a.tipo === 'camastro' && !a.propio).forEach((a, i) => {
      if (i % 14 !== 5) return;
      const q = THREE.MathUtils.degToRad(a.rumbo);
      puesto(a.pos.x - Math.sin(q) * 2.3, -(a.pos.z + Math.cos(q) * 2.3), null, a.rumbo, 'playa', /mozo|moza/);
    });
    // jardineros en los huertos y entre las flores; guías y guardias donde empieza la selva
    (mundo.capas.vegetacion?.huertos || []).forEach((h, i) => puesto(h.e + 2, h.n - 1.5, null, i * 67, 'jardin', i % 5 === 4 ? /biólog/ : /jardiner/));
    (mundo.capas.vegetacion?.puntos?.flores || []).forEach((v, i, l) => { if (i % Math.max(1, Math.floor(l.length / 16)) === 0) puesto(v.x + 1.2, -v.z, null, i * 41, 'jardin', /jardiner/); });
    (mundo.capas.vegetacion?.puntos?.claros || []).forEach((c, i) => { if (i % 9 === 4) puesto(c.e + 1.5, c.n, null, i * 53, 'jardin', /guía|biólog/); });
    // y también hay quien atiende donde casi nadie llega
    for (const sc of mundo.capas.cuevas?.secretas || []) {
      if (sc.h == null || !/sala|playa|balc/i.test(sc.nombre || '')) continue;
      const q = THREE.MathUtils.degToRad(sc.rumbo || 0), e = sc.e + Math.sin(q) * 3.2, n = sc.n + Math.cos(q) * 3.2;
      puesto(e, n, mundo.capas.cuevas._piso?.(sc.cueva, e, sc.h + 1, n) ?? sc.h, (sc.rumbo || 0) + 180, 'jardin', /guía|mayordom/, { fijo: true });
    }
    for (const c of mundo.capas.casas?.sitios || []) if (Number.isFinite(c.e)) puesto(c.e + 1.4, c.n + 1.0, c.h ?? null, (c.rumbo || 0) + 180, 'villas', /mayordom/, { fijo: c.h != null });
  }
  // quien recibe: a cuatro pasos de donde aparece el visitante, a su derecha: junto a la vista, no enfrente
  { const ll = llegada;
    if (ll) { const q = THREE.MathUtils.degToRad(ll.rumbo + 27), e = ll.e + Math.sin(q) * 4.3, n = ll.n + Math.cos(q) * 4.3; puesto(e, n, ll.h + 0.05, ll.rumbo + 180 + 20, 'recepcion', /anfitri/, { anfitrion: true }); } }
  for (const s of puestos) {
    const o = nueva('pie', { staff: true, zona: s.zona, oficio: s.oficio, villa: s.villa, puesto: true, asentado: !!s.fijo, anfitrion: !!s.anfitrion, tarea: s.tarea || null, hasta: s.hasta || 0, frase: s.frase });
    o.pos.set(s.e, s.h ?? altura(s.e, s.n) + 0.05, -s.n); mira(o, s.rumbo);
  }
  // el equipo que va y viene por las calles (no cuenta contra el cupo de huéspedes)
  const nRonda = baja ? 5 : mundo.calidad.nombre === 'media' ? 15 : 31;      // tres pasaron a entregar toallas: alberca, hamacas y spa
  const RONDAS = [/jardiner/, /botones|chofer/, /guardia/, /técnic/, /camarista/, /mozo|moza/, /meser/, /mayordom/];
  for (let i = 0; i < nRonda; i++) {
    const o = nueva('camina', { staff: true, zona: 'ronda', oficio: RONDAS[i % RONDAS.length] });
    o.ruta = eligeRuta(); o.s = r() * o.ruta.largo; o.dir = r() < 0.5 ? 1 : -1;
    o.lado = 0.55 + r() * Math.max(0.2, o.ruta.ancho / 2 - 1.0); o.vel = 1.0 + r() * 0.2;
    enRuta(o.ruta, o.s, o.lado, o.dir, o);
  }

  // ── Lo que se hace en grupo: juega, pinta o canta gente que ya estaba; cuando no es su hora, pasea como los demás ──
  const vida = creaVida(mundo), util = new Utileria(baja ? 40 : mundo.calidad.nombre === 'media' ? 90 : 140); grupo.add(util.grupo);
  const juegos = creaActividades(mundo, { vida, util, nueva, eligeRuta, r, asientos: asientos });

  // ── Caminantes ───────────────────────────────────────────────────────────────────────────
  const nCam = Math.max(0, total - nSent - nPie - juegos.cuantos);
  for (let i = 0; i < nCam; i++) {
    const o = nueva('camina');
    o.ruta = eligeRuta(); o.s = r() * o.ruta.largo; o.dir = r() < 0.5 ? 1 : -1;
    o.lado = 0.55 + r() * Math.max(0.2, o.ruta.ancho / 2 - 1.0);       // cada quien por su derecha
    o.vel = 0.92 + r() * 0.22;
    // parejas: uno de cada tres camina junto al anterior
    const ant = personas[personas.length - 2];
    if (ant && ant.modo === 'camina' && i % 3 === 1) { o.ruta = ant.ruta; o.s = ant.s + 0.25; o.dir = ant.dir; o.lado = Math.max(0.3, ant.lado - 0.72); o.vel = ant.vel; o.pareja = ant; ant.pareja = o; }
    else if (i % 11 === 5) { o.staff = true; o.zona = 'ronda'; }                 // jardineros, guardias y botones también andan por las calles
    enRuta(o.ruta, o.s, o.lado, o.dir, o);
  }

  // Paseantes de la llegada: van y vienen por los pasillos libres de la terraza de la alberca (junto al agua,
  // del lado del sol y frente al mar), a la vista de quien acaba de entrar. Medidas de `alberca()` en arquitectura.py.
  const terraza = de('alberca');
  if (llegada && terraza) {
    const paseo = puntos => {                          // puntos locales → ruta con un punto por metro
      const curva = new THREE.CatmullRomCurve3(puntos.map(([x, y]) => { const [e, n] = local(terraza, x, y); return new THREE.Vector3(e, 0, n); }), false, 'catmullrom', 0.12), largo = curva.getLength();
      return { nombre: 'terraza', largo, ancho: 1.8, h: terraza.h + 0.5, pts: curva.getSpacedPoints(Math.max(4, Math.round(largo))).map(p => [p.x, p.z]) };
    };
    const paseos = [paseo([[-24, -10.2], [0, -10.2], [21.5, -10.2]]), paseo([[5, -16.2], [15, -16.2], [25.4, -15.6], [25.6, -4], [25.6, 12]]), paseo([[-25.5, 12.9], [0, 12.9], [22, 12.9]])];
    // paseo, metros desde su inicio y sentido: las primeras parejas arrancan dentro del cuadro de quien entra
    const SALIDA = [[0, 27, 1], [1, 14, -1], [0, 40, -1], [2, 30, 1], [1, 34, 1], [2, 10, 1]];
    const nPaseo = mundo.calidad.nombre === 'baja' ? 4 : mundo.calidad.nombre === 'media' ? 8 : 12;
    for (let i = 0; i < nPaseo; i++) {
      const o = nueva('camina', { escena: true, staff: false }), ant = personas[personas.length - 2];
      if (i % 2 === 1) { o.ruta = ant.ruta; o.s = ant.s + 0.25; o.dir = ant.dir; o.lado = ant.lado - 0.72; o.vel = ant.vel; o.pareja = ant; ant.pareja = o; }      // de dos en dos
      else { const [cual, metros, dir] = SALIDA[i >> 1]; o.ruta = paseos[cual]; o.s = metros; o.dir = dir; o.lado = 0.62; o.vel = 0.86 + r() * 0.14; }
      enRuta(o.ruta, o.s, o.lado, o.dir, o);
    }
  }

  // ── Fiesta en la playa (de noche) y yoga (al amanecer) ───────────────────────────────────
  const fiestas = [], fuentes = [], llamas = [];
  for (const f of mundo.capas.playa?.fiestas || []) fiestas.push(f);            // la capa de playa puede declarar sus fogatas
  const club = de('club_playa');
  if (club && !fiestas.length) { const [e, n] = local(club, 0, 13); fiestas.push({ e, n }); fogata(e, n); }

  /** Una fogata en la arena: aro de piedras, leños y llamas (sólo arde de noche). */
  function fogata(e, n) {
    const y = altura(e, n), g = new THREE.Group(), rf = azarDe(77);
    g.position.set(e, y, -n);
    const piedra = new THREE.MeshStandardMaterial({ color: 0x3b3836, roughness: 0.95 }), lena = new THREE.MeshStandardMaterial({ color: 0x2a1a10, roughness: 0.9 });
    for (let i = 0; i < 11; i++) { const a = i / 11 * 6.283, m = new THREE.Mesh(new THREE.DodecahedronGeometry(0.16 + rf() * 0.07, 0), piedra); m.position.set(Math.cos(a) * 0.72, 0.08, Math.sin(a) * 0.72); m.rotation.set(rf() * 3, rf() * 3, 0); m.scale.y = 0.7; g.add(m); }
    for (let i = 0; i < 5; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.95, 6), lena); m.position.y = 0.22; m.rotation.set(0, i * 1.26, 1.05); g.add(m); }
    const mat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { uT: { value: 0 }, uF: { value: 0 } },
      vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `uniform float uT, uF; varying vec2 vU;
        float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
        float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
        void main(){ vec2 u = vU; float x = (u.x - 0.5) * 2.0;
          float r = n(vec2(u.x * 4.0, u.y * 3.0 - uT * 2.6)) * 0.6 + n(vec2(u.x * 9.0, u.y * 7.0 - uT * 4.2)) * 0.4;
          float forma = 1.0 - smoothstep(0.0, 1.0, abs(x) * (1.0 + u.y * 2.2) + u.y * 0.9 - r * 0.75);
          vec3 c = mix(vec3(1.0, 0.25, 0.03), vec3(1.0, 0.85, 0.45), forma * forma) * forma * 2.4 * uF;
          gl_FragColor = vec4(c, 1.0); }`,
    });
    for (let i = 0; i < 3; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.25, 1.7).translate(0, 0.85, 0), mat); m.rotation.y = i * 1.047; m.position.y = 0.12; g.add(m); }
    g.name = 'Fogata';
    mundo.escena.add(g);
    llamas.push(mat);
    const pos = new THREE.Vector3(e, y + 0.9, -n);
    mundo.capas.luminarias?.agrega({ tipo: 'fogata', x: e, y, z: -n, zona: 'playa:fogatas' });
    fuentes.push({ pos, tipo: 'fuego', radio: 28, vol: 0.9 }, { pos: pos.clone(), tipo: 'fiesta', radio: 70, vol: 0.7, horario: 'noche' });
  }
  const nBaile = baja ? 0 : 9;
  fiestas.slice(0, 2).forEach((f, j) => {
    let guia = null;
    for (let i = 0; i < nBaile; i++) {
      const a = (i / nBaile) * Math.PI * 2 + r(), d = 1.9 + r() * 2.4, fase = r() * 6.28, sigue = i % 4 === 1;      // de cada cuatro, dos bailan juntos
      const o = nueva('baile', { fase, horario: 'noche', baila: i % 4 === 0 ? 'baila_pareja_guia' : sigue ? 'baila_pareja_sigue' : ['baila_salsa', 'baila_brazos', 'baila_cumbia', 'baila_palmas', 'baila_dj'][i % 5] });
      if (sigue) { const q = THREE.MathUtils.degToRad(guia.rumboBaile); o.pos.set(guia.pos.x + Math.sin(q) * 0.46, 0, guia.pos.z - Math.cos(q) * 0.46); o.fase = guia.fase; mira(o, guia.rumboBaile + 180); o.suPareja = guia; guia.suPareja = o; }
      else {
        const e = f.e + Math.cos(a) * d, n = f.n + Math.sin(a) * d; o.pos.set(e, 0, -n);
        mira(o, THREE.MathUtils.radToDeg(Math.atan2(f.e - e, f.n - n)) + (i % 4 === 0 ? 90 : 0));          // viendo hacia el centro
      }
      o.pos.y = altura(o.pos.x, -o.pos.z) + 0.04; o.base = o.giro;
      if (i % 4 === 0) { guia = o; guia.rumboBaile = 180 - THREE.MathUtils.radToDeg(o.giro); }
    }
  });
  const spa = de('spa');
  if (spa && !baja) {
    for (let i = 0; i < 7; i++) {
      const o = nueva('yoga', { horario: 'manana', staff: i === 0, zona: i === 0 ? 'yoga' : null });
      const [e, n] = i === 0 ? local(spa, 0, 30) : local(spa, -5 + ((i - 1) % 3) * 5, 24 - Math.floor((i - 1) / 3) * 3.2);
      o.pos.set(e, altura(e, n) + 0.04, -n);
      mira(o, spa.mira + (i === 0 ? 180 : 0));
    }
  }
  // Quién platica con quién: cada mesa, cada pareja que pasea y los que están de pie juntos
  for (const l of juntos.values()) if (l.length > 1) vida.grupo(l, { brinda: true, lugar: l[0].lugar });
  const parados = personas.filter(o => o.modo === 'pie' && !o.staff && !o.actua);
  parados.forEach((o, i) => { const v = parados[i + 1]; if (v && !o.grupo && o.pos.distanceToSquared(v.pos) < 2.4 * 2.4) vida.grupo([o, v], { lugar: o.lugar }); });
  for (const o of personas) if (o.modo === 'camina' && o.pareja && !o.grupo) vida.grupo([o, o.pareja], { lugar: 'calle' });

  const mueve = creaMovimiento(mundo, { personas });

  // ── Los cuerpos ──────────────────────────────────────────────────────────────
  // Los otros visitantes en vivo (social/capa_visitantes.js) usan estos mismos cuerpos, pero no son «personas» de la isla: nadie les sirve, les platica ni los
  // sienta. Dónde están y qué hacen lo dice su dueño, desde su casa.
  const visitas = Array.from({ length: VISITAS }, (_, i) => alguien('acompana', personas.length + i, { visitante: true, libre: true, quieto: false, anda: false, vel: 0 })), todos = [...personas, ...visitas]; for (const o of visitas) o.pos.y = -9999;
  const multitud = new Multitud(mundo, grupo, todos.length);
  (async () => {                                                      // en segundo plano: el mundo no espera a la gente
    try {
      const [censo] = await Promise.all([fetch('./datos/personas.json').then(x => x.json()), generadas().then(l => multitud.carga(l))]);
      for (const x of censo.personas) enCenso.set(x.id, x); for (const f of esperanCenso.splice(0)) f(); if (!multitud.fichas?.size) return;
      reparte(censo.personas); repartidas(personas, [...multitud.fichas.values()]);
      await multitud.abre();
    } catch (err) { console.error('[gente]', err); }
  })();

  /**
   * Reparte a los habitantes del censo entre las personas del mundo. Los que atienden (recepción, bar, spa…)
   * salen del equipo de la isla y de su misma área; el resto son visitantes. La mezcla cambia con el día y la hora.
   */
  function reparte(censo) {
    const semilla = Number(mundo.q.get('gente')) || Math.floor(Date.now() / 86400000) * 4 + Math.floor((mundo.amb.hora % 24) / 6);
    const rz = azarDe(semilla), baraja = l => { for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(rz() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; } return l; };
    const equipo = baraja(censo.filter(p => p.rol === 'equipo')), visita = baraja(censo.filter(p => p.rol !== 'equipo'));
    const AREAS = { recepcion: ['recepcion'], playa: ['playa'], bar: ['bar'], comedor: ['comedor', 'cocina'], spa: ['spa'], yoga: ['spa'], ronda: ['jardin', 'seguridad', 'recepcion', 'nautico', 'salud'] };
    const saca = (lista, f) => { const i = f ? lista.findIndex(f) : 0; return i >= 0 && lista.length ? lista.splice(i, 1)[0] : null; };
    for (const o of personas) {
      let p = null;
      if (o.staff) {
        p = (o.villa && saca(equipo, x => x.villa === o.villa && (!o.oficio || o.oficio.test(x.oficio))))
          || (o.oficio && saca(equipo, x => !x.villa && (x.zona === 'yates') === (o.zona === 'yates') && o.oficio.test(x.oficio)))
          || (o.zona === 'yoga' && saca(equipo, x => /yoga/.test(x.oficio)))
          || saca(equipo, x => !x.villa && (AREAS[o.zona] || [o.zona]).includes(x.zona)) || saca(equipo, x => !x.villa && x.zona !== 'yates') || saca(equipo);
      }
      p = p || (o.gusto && saca(visita, x => o.gusto.test(x.gustos.join()))) || saca(visita) || saca(equipo);      // al ajedrez, quien le gusta el ajedrez
      if (!p) break;
      o.persona = p; o.staff = p.rol === 'equipo';                                                                  // el uniforme va con la persona, no con el puesto
    }
    // ?habla=<id>: esa persona sale hoy sí o sí (de pie, para poder ir directo a platicar con ella)
    const quiero = censo.find(p => p.id === Number(mundo.q.get('habla')));
    if (quiero && !personas.some(o => o.persona === quiero)) {
      const eq = quiero.rol === 'equipo', o = personas.find(o => o.modo === 'pie' && !!o.staff === eq) || personas.find(o => o.modo === 'pie') || personas.find(o => !o.horario);
      if (o) { o.persona = quiero; o.staff = eq; }
    }
    porId.clear();
    for (const o of personas) if (o.persona) porId.set(o.persona.id, o);
  }
  const porId = new Map(), enCenso = new Map(), esperanCenso = [];       // porId: quién anda hoy · enCenso: los 1,450
  /** Que ande hoy por la isla alguien en particular (con quien ya se ha platicado): toma el lugar de quien esté más lejos y sin cuerpo todavía. */
  function trae(id) {
    if (porId.has(id)) return porId.get(id); const h = enCenso.get(id); if (!h || !multitud.lista) return null; const eq = h.rol === 'equipo', yo = mundo.jugador.pos; let m = null, d = 0;
    for (const o of personas) { if (o.obj || o.modo !== 'pie' || !!o.staff !== eq || o.anfitrion) continue; const x = o.pos.distanceToSquared(yo); if (x > d) { d = x; m = o; } } if (!m) return null;
    if (m.persona) porId.delete(m.persona.id); m.persona = h; porId.set(id, m); return m;
  }

  /** Cada persona toma cuerpo cuando el visitante se acerca (así caben cientos). */
  function encarna(o) {
    if (o.obj || !multitud.lista) return !!o.obj;
    const ficha = multitud.fichas.get(o.archivo), tinte = ficha.tintables, rr = azarDe(900 + o.k * 31), av = o.persona?.avatar;
    if (o.puesto && !o.asentado) {                                  // pisa el suelo de verdad y no queda dentro de un mueble
      const y = mundo.colisiones.piso?.(o.pos.x, o.pos.y + 0.7, o.pos.z);                 // también sube a las tarimas y terrazas que tapan el terreno
      if (y != null && Math.abs(y - o.pos.y) < 2.2) o.pos.y = y;
      const c = mundo.colisiones.empuja?.(o.pos.x, o.pos.y, o.pos.z, 0.32, 1.7);
      if (c && Math.hypot(c.x - o.pos.x, c.z - o.pos.z) < 1.6) { o.pos.x = c.x; o.pos.z = c.z; }
      o.asentado = true;
    }
    // sus colores: los de su ficha del censo (el equipo, los del uniforme de su área). La figura de lejos y el cuerpo de cerca usan los mismos
    const ropa = { camisa: av?.camisa ?? tinte.camisa, abajo: av?.abajo ?? tinte.pantalon, vivo: av?.vivo ?? null };
    o.viste = { ...ropa, nombre: ficha.uniforme ? o.persona?.nombre : null };
    const clips = multitud.nace(o, ropa), obj = o.obj;
    obj.scale.setScalar(av?.talla || 0.96 + rr() * 0.08);
    obj.rotation.order = 'YXZ';
    obj.visible = false;
    o.mezcla = new THREE.AnimationMixer(obj);
    o.huesos = huesosDe(obj); o.huesos.apoyo = o.info.apoyo;
    o.pelvis = altoPelvis(obj, o.huesos);
    o.mezcla.clipAction(clips.quieto).play(); o.mezcla.update(0); obj.updateWorldMatrix(true, true); dotaGestos(o);       // parado y tranquilo: así se le miden las manos
    o.car = caracterDe(o.persona, o.k);
    const anda = o.modo === 'camina' || o.modo === 'pie' || !!o.actua || !!o.visitante, clip = anda ? clips.caminar : clips.quieto;
    const acc = o.mezcla.clipAction(clip);
    acc.play();
    acc.time = rr() * clip.duration;
    o.clips = clips; o.velClip = o.info.velocidad;
    if (anda) { const q = o.modo === 'pie' || o.visitante ? 1 : 0; o.accAnda = acc; o.accQuieto = o.mezcla.clipAction(clips.quieto); o.accQuieto.play(); o.accQuieto.time = rr() * clips.quieto.duration; o.accQuieto.setEffectiveWeight(q); acc.setEffectiveWeight(1 - q); o.parado = q; }
    o.ritmo = o.modo === 'camina' ? o.vel : 0.8 + rr() * 0.4;
    o.rapidez = o.modo === 'camina' ? o.vel * o.info.velocidad : 0;
    o.limpia = new Float32Array(o.lista.length * 4 + 3); o.sucia = false; o.ve = o.vm = 0; o.debe = 0;
    o.giro0 = o.giro;
    obj.rotation.y = o.giro;
    return true;
  }

  return {
    vida, util, juegos, movimiento: mueve,
    personas, visitas, asientos, fuentes, fiestas, porId, trae, censo: enCenso, alCenso(f) { enCenso.size ? f() : esperanCenso.push(f); }, encarna, puestos, multitud, rutas,
    /** Le da cuerpo a un visitante de verdad: `archivo` = su avatar (v56). Devuelve null si la gente aún no llega o ya no caben. Quien lo pide escribe en él modo, pos, giro, anda y vel. */
    visita(archivo, ropa = '') {
      const o = multitud.lista && visitas.find(v => v.libre); if (!o) return null; if (archivo && multitud.invitada(archivo) === null) return null;                                             // su figura viene en camino: quien pide vuelve a preguntar
      const f = multitud.fichas.get(archivo), id = f && !f.uniforme ? archivo : multitud.fichas.keys().next().value;      // el uniforme es sólo de quien trabaja aquí
      o.libre = false; o.modo = 'acompana'; o.anda = o.mira = o.atento = false; o.vel = 0; if (o.archivo !== id) { if (o.obj && multitud.fichas.get(o.archivo).sexo !== multitud.fichas.get(id).sexo) multitud.deja(o); o.archivo = id; if (o.obj) { const t = multitud.fichas.get(id).tintables; o.viste = { camisa: t.camisa, abajo: t.pantalon, vivo: null, nombre: null }; multitud.muda(o, o.viste); } o.puesto = ''; } multitud.viste(o, id === archivo ? ropa : ''); return o;
    },
    /** Se cambió de ropa (nucleo/ropero.js). */
    viste(o, ropa) { multitud.viste(o, ropa); },
    despide(o) { o.libre = true; o.pos.y = -9999; },
    /** Alguien que estaba quieto se va caminando por una calle: entra a ella poco a poco desde donde está. */
    alPaseo(o, ruta, s, dir, lado) {
      if (!this.acompana(o)) return false;
      const desde = o.pos.clone(); Object.assign(o, { modo: 'camina', ruta, s, dir, lado, rapidez: 1.2, ritmo: 1.2 / o.velClip });
      o.piso = desde.y; enRuta(ruta, s, lado, dir, o); o.salto = desde.sub(o.pos).setY(0); return true;
    },
    /** Echa a andar a alguien con el visitante: desde aquí su lugar lo decide compania.js (o.pos, o.giro, o.anda, o.vel). */
    acompana(o) {
      if (!encarna(o)) return false;
      if (!o.accAnda) {                                              // estaba quieto: ahora también sabe caminar
        o.mezcla.stopAllAction();
        o.accAnda = o.mezcla.clipAction(o.clips.caminar); o.accQuieto = o.mezcla.clipAction(o.clips.quieto);
        o.accAnda.play().setEffectiveWeight(0); o.accQuieto.play().setEffectiveWeight(1); o.parado = 1;
      }
      if (o.pareja) { o.pareja.pareja = null; o.pareja = null; }
      if (o.modo === 'sentado' || o.modo === 'recostado') { o.pos.addScaledVector(o.frente, 0.55); o.pos.y -= 0.42; }
      if (o.modo === 'sentado' && o.alza > 0.5) o.pos.copy(o.obj.position);
      juegos.sale(o); mueve.olvida(o); if (o.grupo) { vida.callan(o.grupo); const l = o.grupo.gente; l.splice(l.indexOf(o), 1); if (l.length < 2) { vida.grupos.splice(vida.grupos.indexOf(o.grupo), 1); for (const x of l) x.grupo = null; } o.grupo = null; }
      suelta(o, true); o.vive = null; o.mirando = null;
      o.modo = 'acompana'; o.quieto = false; o.horario = null; o.con = null; o.salto = null; o.anda = false; o.vel = 1.4;
      o.obj.rotation.x = o.obj.rotation.z = 0;
      return true;
    },
    desmonta() { multitud.suelta(); },
    /** Lleva a una persona a otro punto (para ir juntos a un lugar): modo 'pie' o 'sentado'. */
    mueve(o, pos, rumboGrados, modo = 'pie') {
      juegos.sale(o); mueve.olvida(o); o.vive = null; o.modo = modo; o.quieto = true; o.horario = null; o.anda = false; o.con = null; o.pos.copy(pos); mira(o, rumboGrados); o.giro0 = o.giro;
      if (o.obj) { o.obj.rotation.set(0, o.giro, 0); o.obj.position.copy(o.pos); }
      if (o.accAnda) { o.accAnda.setEffectiveWeight(0); o.accQuieto.setEffectiveWeight(1); o.parado = 1; }
    },
    get listas() { return multitud.lista ? personas.length : 0; },
    get cuenta() { const c = {}; for (const o of personas) c[o.modo] = (c[o.modo] || 0) + 1; return c; },
    actualiza(dt, t) {
      const cam = mundo.camara.position, hora = mundo.amb.hora;
      const noche = hora >= 19.2 || hora < 2.5, manana = hora >= 6.2 && hora < 10.5;
      for (const m of llamas) { m.uniforms.uT.value = t; m.uniforms.uF.value += ((noche ? 1 : 0) - m.uniforms.uF.value) * Math.min(1, dt * 0.8); }
      let cupo = 4;                                                  // cuerpos nuevos por cuadro, para no dar tirones
      const cuadro = mundo.cuadro | 0; mundo.camara.getWorldDirection(vista);
      juegos.actualiza(dt, t, hora); vida.actualiza(dt, hora); mueve.cuadro(dt, t);
      const clase = CLASE[(t / 11 | 0) % CLASE.length], espejo = (t / 11 | 0) % 2 === 1;
      for (const o of todos) {
        if (o.libre) { if (o.visible) { o.visible = false; multitud.ve(o, false); } continue; }
        const atento = o.modo === 'acompana' || o.actua || o.visitante ? !o.anda : o.atento || o.pareja?.atento || !!o.con || o.pausa > 0 || (o.modo === 'pie' && !o.anda);      // alguien le habla (a él o a quien va con él)
        if (o.salto && !atento) {                                    // va de donde estaba parado a la calle, en línea recta
          const l = o.salto.length(); if (l < 0.05) o.salto = null; else o.salto.setLength(Math.max(0, l - 1.2 * dt * (1 - (o.parado || 0))));
        } else if (o.modo === 'camina' && !atento) {
          o.s += (o.rapidez ?? 1.25) * mueve.brio(o, t) * o.dir * dt * (1 - (o.parado || 0));
          if (o.s > o.ruta.largo - 2) { o.s = o.ruta.largo - 2; o.dir = -1; } else if (o.s < 2) { o.s = 2; o.dir = 1; }
        }
        const d2 = o.d2 = tmp.copy(o.pos).distanceToSquared(cam);
        if (o.hasta) o.otroPiso = Math.abs(o.pos.y + 1.6 - cam.y) > 2.1;
        const lim = o.hasta || (o.quieto ? VER_QUIETO : VER);
        let ver = o.visible ? d2 < (lim + 20) * (lim + 20) : d2 < lim * lim;
        if ((o.horario && !(o.horario === 'noche' ? noche : manana)) || o.silla?.tomada) ver = false;
        if (o.modo === 'camina' && atento) { /* se queda donde está */ }
        else if (o.modo === 'camina' && (ver || o.visible)) { enRuta(o.ruta, o.s, o.lado + (o.desvio || 0), o.dir, o); if (o.salto) { o.pos.add(o.salto); o.giro = Math.atan2(-o.salto.x, -o.salto.z); o.pos.y = o.piso = mundo.jugador._suelo(o.pos.x, o.pos.z, o.piso + 0.55); } }
        else if (o.modo === 'camina' && (o.k + (mundo.reloj.t * 2 | 0)) % 8 === 0) enRuta(o.ruta, o.s, o.lado, o.dir, o);   // de lejos, de vez en cuando
        if (!o.obj) { if (!ver || cupo <= 0 || !encarna(o)) continue; cupo--; }
        const recien = ver && !o.visible;
        if (ver !== o.visible) { o.visible = ver; multitud.ve(o, ver); if (!ver) util.lleva(o, false); }
        if (!ver) continue;
        // De lejos la pose se rehace cada varios cuadros (y más espaciado si queda a tu espalda): no se nota y ahorra casi todo el trabajo
        const detras = tmp.dot(vista) - cam.dot(vista) < -2 && !(t - o.reflejo < 0.6);      // salvo que se le esté viendo en un espejo
        const cada = o.completo || o.atento || d2 < 18 * 18 ? 1 : (d2 < 45 * 45 ? 2 : o.quieto ? 6 : 3) * (detras ? 2 : 1);
        o.debe += dt;
        if (!recien && (cuadro + o.k) % cada) continue;
        const obj = o.obj, real = dt; dt = Math.min(0.25, o.debe); o.debe = 0;
        if (o.accAnda) {                                           // quien camina se detiene a platicar y luego sigue
          o.parado += ((atento ? 1 : 0) - o.parado) * Math.min(1, dt * 5);
          o.accAnda.setEffectiveWeight(1 - o.parado); o.accQuieto.setEffectiveWeight(o.parado);
        }
        if (!o.visitante) mueve.paso(o, dt);
        if (o.modo === 'camina') o.ritmo = o.rapidez * mueve.brio(o, t) / o.velClip;
        if (o.modo === 'acompana' || o.actua || o.visitante) o.ritmo = Math.min(2.6, o.vel / o.velClip);
        if (o.sucia) devuelvePose(o.lista, o.limpia);              // el clip sigue desde su pose, no desde lo que las manos hicieron encima
        o.mezcla.update(dt * (o.accAnda ? o.ritmo * (1 - o.parado) + o.parado : o.ritmo));
        guardaPose(o.lista, o.limpia); o.sucia = true;
        const cercaya = d2 < GESTOS2; if (cercaya) { obj.updateWorldMatrix(true, false); ponCaracter(o, t, o.accAnda ? 1 - o.parado : 0); if (o.completo) separaBrazos(obj, o.huesos, o.completo.anchos ||= anchos(o.completo.mallas)); }
        // hacia dónde queda quien le habla (o quien pasa muy cerca): gira el cuerpo si está de pie, la cabeza si no
        const dx = cam.x - o.pos.x, dz = cam.z - o.pos.z, rumboA = Math.atan2(dx, dz);
        o.ve += ((o.atento ? (o.anda ? 0.55 : 1) : o.con ? 0 : o.mira ? 0.6 : 0) - o.ve) * Math.min(1, dt * 4);
        // y si nadie de afuera le habla, voltea a ver a quien está hablando en su grupo
        const aQuien = o.mirando || o.con, rumboM = aQuien ? Math.atan2(aQuien.pos.x - o.pos.x, aQuien.pos.z - o.pos.z) : 0;
        o.vm += ((aQuien && !o.atento && !o.mira ? 0.8 : 0) - o.vm) * Math.min(1, dt * 3.5); if (aQuien) o.rm = rumboM;
        if (o.visitante && o.modo !== 'recostado') obj.rotation.x = 0;
        if (o.actua && !o.sienta) {
          obj.position.copy(o.pos); let dg = (o.atento && !o.anda && !o.ocupado ? rumboA : o.giro) - obj.rotation.y; dg = Math.atan2(Math.sin(dg), Math.cos(dg)); obj.rotation.y += dg * Math.min(1, dt * 7);
          if (cercaya) { mirada(o, obj.rotation.y, rumboA, dt, 1.9, 1.1, mueve.cerca); ponCabeza(o); }
        } else if (o.modo === 'camina' || o.modo === 'pie' || o.modo === 'acompana') {
          obj.position.copy(o.pos);
          const meta = o.anda ? o.giro : o.atento ? rumboA : o.pausa > 0 ? o.giroPausa : o.con ? Math.atan2(o.con.pos.x - o.pos.x, o.con.pos.z - o.pos.z) : o.modo === 'pie' ? o.giro0 ?? o.giro : o.giro;
          let dg = meta - obj.rotation.y; dg = Math.atan2(Math.sin(dg), Math.cos(dg));       // gira suave hacia su rumbo
          obj.rotation.y += dg * Math.min(1, dt * (o.atento ? 4 : 6));
          if (cercaya) { mirada(o, obj.rotation.y, rumboA, dt, 1.9, 1.1, mueve.cerca); ponCabeza(o); }
        } else if (o.modo === 'sentado') {
          const al = mueve.suave(o.alza || 0), s = o.sit, py = o.pos.y + 0.10 - o.pelvis * obj.scale.y; obj.position.set(o.pos.x, py, o.pos.z);
          if (al > 0) { obj.position.lerp(o.pieSit, al); giraHueso(o.huesos.columna, ejeX.set(-o.frente.z, 0, o.frente.x), -Math.sin(al * Math.PI) * 0.55); }      // al levantarse, primero se inclina
          if (s) posaSentado(o.huesos, o.frente, 1 - al, s.r, s.c, s.b, s.p); else posaSentado(o.huesos, o.frente, 1 - al, 0.15);
          if (cercaya) { mirada(o, Math.atan2(o.frente.x, o.frente.z), rumboA, dt, 2.2, 1.15, mueve.cerca); ponCabeza(o); }
        } else if (o.modo === 'recostado') {
          const q = INCLINA_RECOSTADO, hp = o.pelvis * obj.scale.y, atras = hp * Math.sin(-q);
          obj.position.set(o.pos.x + o.frente.x * atras, o.pos.y + 0.10 - hp * Math.cos(q), o.pos.z + o.frente.z * atras);
          obj.rotation.x = q;
          if (o.sit) posaRecostado(o.huesos, o.frente, 1, o.sit.d, o.sit.z); else posaRecostado(o.huesos, o.frente);
        } else if (o.modo === 'nada') {                              // sólo los visitantes nadan (quien vive aquí se queda en la orilla): tendido, brazada y brazada
          const sx = Math.sin(o.giro), cz = Math.cos(o.giro); ejeX.set(sx, 0, cz); obj.position.set(o.pos.x - sx * 0.95, o.pos.y, o.pos.z - cz * 0.95); obj.rotation.set(1.42, o.giro, 0); posaNado(o.huesos, ejeX, t + o.k, 1);
        } else if (o.modo === 'baile') {
          const f = o.fase, x = Math.sin(t * 0.9 + f) * 0.16, z = Math.cos(t * 0.7 + f * 2) * 0.16;      // recorren su pedazo de pista
          if (o.suPareja) { const g = o.suPareja.pos, q = t * 0.42 + f, cx = (o.pos.x + g.x) / 2, cz = (o.pos.z + g.z) / 2, s = o.baila === 'baila_pareja_guia' ? 1 : -1; obj.position.set(cx + x + Math.sin(q) * 0.23 * s, o.pos.y, cz + z + Math.cos(q) * 0.23 * s); obj.rotation.y = q + (s > 0 ? Math.PI : 0); }   // la pareja gira junta
          else { obj.position.set(o.pos.x + x, o.pos.y, o.pos.z + z); obj.rotation.y = o.base + Math.sin(t * 0.8 + f) * 0.6; }
          if (!o.atento) { if (o.g.postura.g?.nombre !== o.baila) haz(o, o.baila, o.suPareja ? { con: o.suPareja } : undefined); } else suelta(o);
        } else if (o.modo === 'yoga') {
          obj.position.copy(o.pos); obj.rotation.y = o.giro;
          if (!o.atento) { haz(o, clase, POSE); o.g.postura.espejo = espejo; } else suelta(o);
        }
        if (o.horario || o.actua || o.modo === 'acompana' || o.visitante) { /* su grupo le dice qué hacer */ } else if (!o.atento && !recien) vida.sigue(o, dt);
        if (cercaya || o.g.postura.g?.piernas) aplicaGestos(o, dt); else o.g.objeto = null;
        mueveFino(o, dt);
        util.lleva(o, cercaya);
        multitud.escribe(o); dt = real;
      }
      mundo.capas.espejos?.gente?.(dt, personas, visitas, vida);
      if (multitud.lista) multitud.reparte(dt, todos);
    },
  };
}
