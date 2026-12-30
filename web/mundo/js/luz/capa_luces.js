// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de luces: unas pocas luces reales «siguen» al caminante — se colocan en las lámparas de terrazas y salones más
// cercanas — y así una isla con miles de lámparas se ilumina con el costo de tres. Todas miran HACIA ABAJO (cono, nunca esfera): el
// cielo se queda oscuro. Los faroles, fogatas y demás luminarias de afuera no pasan por aquí: ésas las lleva capa_luminarias.js.
// Además maneja los APAGADORES: cada cuarto (ancla `apagador` con su `zona`) tiene una placa de dos teclas, luz y luz suave
// (las dibuja luz/apagadores.js). Cómo quedó cada una lo guarda nucleo/estados.js; en áreas comunes la rutina del servicio
// (gente/rutinas.js) dice cómo debe estar, y si nadie ha tocado nada en un cuarto, su luz sigue a la tarde.
import * as THREE from 'three';
import { D } from '../nucleo/datos.js';
import { anclasMundo, aLocal } from '../nucleo/anclas.js';
import { ponRebote, ponLampara } from './techos.js';
import { ponApagadores } from './apagadores.js';
import { zonas } from '../materiales/mando.js';
import { estados } from '../nucleo/estados.js';
import { rutinaDe, luzDe, pasoDe } from '../gente/rutinas.js';

// Puntos de luz de cada tipo de edificio, en su marco local (x derecha, y frente, z arriba)
const ANCLAS = {
  villa: [[-4, -3.5, 2.7], [5.5, -3.5, 2.7], [-4, -5, 6.2], [0, 6, 2.6]],
  suite: [[-2.5, -1, 2.8], [3.5, -2.5, 2.8]],
  lobby: [[0, 0, 5.2], [-11, -1, 4.6], [11, -1, 4.6], [0, -9, 3.5]],
  restaurante: [[-13, -11, 7.5], [0, -11, 7.5], [13, -11, 7.5], [0, 14, 4.5], [-22, 24, 3.5], [22, 24, 3.5]],
  horizonte: [[-9, -12, 6.5], [9, -12, 6.5], [0, -13, 11.5], [0, 10, 4], [-29, 22, 3], [29, 22, 3], [0, 34, 3.2]],
  alberca: [[-13, 0, 3.4], [-33, 0, 3.2], [10, -13, 3], [10, 15, 3]],
  club_playa: [[0, 0, 3.4]],
  club_nautico: [[0, -3, 3.2], [0, 9, 3]],
  spa: [[0, -6, 4.2], [-14, 0, 3.2], [14, 0, 3.2]],
  tienda: [[0, 0, 3.2]],
  ala: [[-15, 0, 2.8], [0, 0, 2.8], [15, 0, 2.8], [0, -1, 15.5]],
  cabina_spa: [[0, 0, 2.5]],
};

// Escenas de luz de un cuarto, en el orden de su valor en nucleo/estados.js (1 luz + 2 luz suave). `nivel`: cuánta luz; `color` de las lámparas.
export const ESCENAS = [
  { nombre: 'Apagada', nivel: 0.0, color: 0xffcf9e },
  { nombre: 'Plena', nivel: 1.0, color: 0xffe0be },
  { nombre: 'Suave', nivel: 0.32, color: 0xffb070 },
  { nombre: 'Todo prendido', nivel: 1.0, color: 0xffd4a6 },
];
const AUTOMATICA = { nombre: 'Automática', nivel: null, color: 0xffcf9e };      // nadie la ha tocado: sube con la tarde

export async function monta(mundo) {
  const n = { alta: 3, media: 2, baja: 0 }[mundo.calidad.nombre] ?? 2;      // luces en vivo: fogatas, terrazas y balizas. Las de interior vienen horneadas
  await mundo.horno?.listo; const horneado = new Set(Object.keys(mundo.horno?.tipos || {}));
  // Cada zona con apagador: su id en nucleo/estados.js, su rutina (o null) y `espera`: la luz que sigue teniendo mientras alguien del servicio va en camino a cambiarla
  const zonasLuz = new Map();                                // lugar → { id, lugar, pieza, rutina, espera, manual, v }
  /** 0–3 (ESCENAS) o null si ahí manda la hora. */
  const valorDe = z => z.manual ?? z.espera ?? (z.rutina ? luzDe(z.rutina, mundo.amb.hora) : null);
  const escenaDe = lugar => { const z = zonasLuz.get(lugar), v = z ? valorDe(z) : null; return v == null ? AUTOMATICA : ESCENAS[v]; };
  /** Lo manual vale en un cuarto hasta que alguien lo cambie; en un área común, hasta el siguiente paso de su rutina. */
  const lee = z => { const f = estados.ficha(z.id); z.paso = z.rutina ? pasoDe(z.rutina, mundo.amb.hora) : -1; z.manual = f && (!z.rutina || f.f === z.paso || (z.espera != null && f.f === z.pasoAntes)) ? f.v : null; z.v = valorDe(z); };
  /** Cambió la hora. Si a una zona que tienes cerca le toca otra luz, no cambia sola: se queda como estaba mientras alguien va a cambiarla (gente/capa_rondas.js). */
  const pasaHora = z => { const { paso, v } = z; lee(z); if (paso < 0 || z.paso === paso || z.espera != null || z.v === v || z.manual != null) return; const c = z.caja?.centro, yo = mundo.jugador.pos; if (mundo.capas.rondas && c && Math.hypot(c.x - yo.x, c.z - yo.z) < 24 && Math.abs(c.y - yo.y) < 6) { z.espera = v; z.pasoAntes = paso; lee(z); mundo.capas.rondas.viene(z); } else lento = 4; };
  const minimo = lugar => mundo.horno?.minimo(parseInt(lugar)) || 0;      // los yates traen sus luces prendidas a toda hora
  const nivelDe = lugar => { const e = escenaDe(lugar), z = zonasLuz.get(lugar); return e.nivel == null ? Math.max(mundo.amb.luces, minimo(lugar)) : z.manual == null ? Math.max(e.nivel, minimo(lugar)) : e.nivel; };
  /** Nivel de una lámpara: el que alguien le puso a mano (capa_usos.js) o el de su cuarto. Las de interior ya vienen horneadas de noche: ahí la luz en vivo casi no suma. */
  const nivelA = a => a.fijo == null ? nivelDe(a.lugar) : a.fijo * (a.diurna ? 1 - 0.85 * mundo.amb.luces : 1);
  mundo.amb.interior = { nivel: null };                      // lo leen los materiales de luz interior (null = según la hora)

  // ── Dónde hay lámparas ──
  const anclas = [];
  const conAnclas = new Set();
  // Bajo techo la misma lámpara rebota en muros claros: va mucho más suave y alcanza menos (no cruza al cuarto vecino).
  // Al aire libre (terrazas, azoteas, llegada, fuego) conserva su fuerza.
  const AFUERA = /terraza|azotea|llegada|gala|fuego|bar_agua|jardin|muelle|alberca/;
  const FUERZA = { indirecta: 0.07, lampara: 0.075, colgante: 0.2, fuego: 0.3 };
  for (const a of await anclasMundo('luz')) {
    const fuera = AFUERA.test(a.zona || '') || a.tipo === 'fuego';
    a.pos.lugar = a.lugar; a.pos.fuerza = fuera ? (a.tipo === 'indirecta' ? 0.35 : a.tipo === 'fuego' ? 0.3 : 0.6) : FUERZA[a.tipo] ?? 0.16;
    a.pos.alcance = fuera ? 26 : 11; a.pos.fuego = a.tipo === 'fuego';
    if (fuera || !horneado.has(a.modelo)) anclas.push(a.pos);
    conAnclas.add(a.modelo);
  }
  D.piezas.forEach((p, k) => {                               // modelos que aún no declaran sus lámparas
    const modelo = p.tipo === 'villa' ? ['villa', 'villa_b', 'villa_c'][p.variante || 0] : p.tipo;
    if (conAnclas.has(modelo)) return;
    const a = p.mira * Math.PI / 180, s = Math.sin(a), c = Math.cos(a);
    const VAR = p.tipo === 'villa' && p.variante === 1 ? -1 : 1;                 // la villa en espejo
    for (const [x, y, z] of ANCLAS[p.tipo] || []) { const v = new THREE.Vector3(p.e + x * VAR * c + y * s, p.h + z, -(p.n - x * VAR * s + y * c)); v.lugar = `${k}:`; v.fuerza = 1; anclas.push(v); }
  });

  // ── Apagadores ──
  const apagadores = await anclasMundo('apagador');
  for (const a of apagadores) if (!zonasLuz.has(a.lugar)) { const z = { id: `z:${a.pieza.id}:${a.zona || ''}`, lugar: a.lugar, zona: a.zona || '', pieza: a.pieza, rutina: rutinaDe(a.pieza.tipo === 'villa' ? 'villa' : a.modelo, a.zona || ''), manual: null, espera: null, paso: -1, pasoAntes: -1, luz: 0, caja: null }; zonasLuz.set(a.lugar, z); lee(z); }
  {                                                          // qué tanto abarca cada apagador: la caja de sus lámparas, en el marco de su edificio
    const l = {}, cajas = new Map();
    for (const a of [...apagadores, ...await anclasMundo('luz')]) { const z = zonasLuz.get(a.lugar); if (!z || a.tipo === 'fuego') continue; aLocal(z.pieza, a.pos, l); const c = cajas.get(z) || cajas.set(z, [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]).get(z); [l.x, l.y, l.z].forEach((v, i) => { c[i] = Math.min(c[i], v); c[i + 3] = Math.max(c[i + 3], v); }); }
    for (const [z, c] of cajas) {
      const r = z.pieza.mira * Math.PI / 180, sin = Math.sin(r), cos = Math.cos(r), x = (c[0] + c[3]) / 2, y = (c[1] + c[4]) / 2;
      z.caja = { centro: new THREE.Vector3(z.pieza.e + x * cos + y * sin, z.pieza.h + (c[2] + c[5]) / 2, -(z.pieza.n - x * sin + y * cos)), medio: new THREE.Vector3((c[3] - c[0]) / 2 + 0.9, (c[5] - c[2]) / 2 + 1.3, (c[4] - c[1]) / 2 + 0.9), sin: -sin, cos, nivel: 0, d: 0 };
    }
  }
  const tableros = ponApagadores(mundo, apagadores, {
    valor: lugar => { const v = valorDe(zonasLuz.get(lugar)); return v ?? (nivelDe(lugar) > 0.4 ? 1 : 0); },
    pon: (lugar, v, quien) => pon(lugar, v, quien),
  });
  /** Deja la luz de una zona en `v` (0–3). Es lo que hacen las teclas, el servicio y las pruebas. */
  function pon(lugar, v, quien = 'yo') { const z = zonasLuz.get(lugar); if (!z) return; estados.pon(z.id, v, quien, z.rutina ? { f: pasoDe(z.rutina, mundo.amb.hora) } : null); }
  const callate = estados.oye(id => { if (id[0] !== 'z') return; for (const z of zonasLuz.values()) if (z.id === id) { lee(z); tableros.pinta(z.lugar); espera = 0; } });
  let horaAntes = -1, luzAntes = -1, mudaban = 0, lento = 0; const distintas = [];      // `lento` = segundos en que la luz cambia despacito (nadie tocó nada: pasó la hora)

  const luces = [];
  for (let i = 0; i < n; i++) {
    const l = new THREE.SpotLight(0xffb066, 0, 30, 1.22, 0.85, 1.7);      // 70° hacia abajo, con la orilla muy suave
    l.userData.destino = new THREE.Vector3(0, -100, 0);
    l.position.set(0, -100, 0); l.target.position.set(0, -110, 0);
    mundo.escena.add(l, l.target);
    luces.push(l);
  }
  const REBOTE = n ? 0.62 : 1.5;
  let espera = 0, cerca = [], aqui = null, nivelR = 0, tapa = 0;      // `tapa` = qué tan bajo techo está el visitante (0–1)
  const _c = new THREE.Color(), DE_DIA = new THREE.Color(0xfff1e0);      // de día, las lámparas de a bordo son casi blancas: con sol afuera, lo cálido se ve naranja
  return {
    anclas: anclas.length, apagadores: apagadores.length, ESCENAS, zonas: zonasLuz, lista: apagadores,
    /** La placa de una zona más cercana a un punto: ahí va a tocar quien la cambie. */
    placa(lugar, donde) { let m = null, d0 = 1e9; for (const a of apagadores) if (a.lugar === lugar) { const d = a.pos.distanceToSquared(donde); if (d < d0) { d0 = d; m = a; } } return m; },
    /** El servicio va en camino: la zona conserva la luz que tenía hasta que alguien toque la placa (`null` = ya). */
    detiene(lugar, v, pasoAntes = -1, despacio = false) { const z = zonasLuz.get(lugar); if (!z) return; z.espera = v; z.pasoAntes = pasoAntes; if (despacio) lento = 4; lee(z); tableros.pinta(lugar); espera = 0; },
    hunde: (lugar, a) => tableros.hunde(lugar, a),
    nivel: lugar => nivelDe(lugar), valor: lugar => valorDe(zonasLuz.get(lugar)),
    /** Escena de luz del cuarto donde está el visitante (o null si no está en ninguno). */
    get aqui() { return aqui; },
    escena: lugar => escenaDe(lugar),
    pon,
    desmonta() { callate(); },
    /** Las luminarias de afuera ya traen su propia luz: las anclas que coinciden con una dejan de pedir luz viva. */
    cede(lista) { for (const a of anclas) for (const l of lista) if (Math.abs(l.x - a.x) < 1.3 && Math.abs(l.z - a.z) < 1.3 && Math.abs(l.y - a.y) < 1.6) { a.fuerza = 0; break; } },
    /** Otra capa declara una lámpara (p. ej. una fogata): pos (Vector3) y fuerza. Se enciende con la hora. */
    agrega(pos, fuerza = 1) { const v = pos.clone(); v.lugar = ''; v.fuerza = fuerza; anclas.push(v); },
    /** Prende (1), apaga (0) o devuelve a la hora (null) la luz que da UNA lámpara o fogata: la que ya hubiera en ese punto o, si no hay, una nueva.
     *  No agrega luces a la escena: compite por las pocas que hay, como todas. Devuelve su ficha: `ficha.fijo` se puede animar; `ficha.nueva` = ahí no había luz. */
    fija(pos, nivel, { fuerza = 0.075, alcance = 6 } = {}) {
      let a = null; for (const x of anclas) if (x.distanceToSquared(pos) < 0.8) { a = x; break; }
      if (!a) { if (nivel == null) return null; a = pos.clone(); a.lugar = ''; a.fuerza = fuerza; a.alcance = alcance; a.diurna = a.nueva = true; anclas.push(a); }
      if (mundo.capas.luminarias?.ata(pos, a)) a.fuerza = 0;                     // es una luminaria: ella misma sube y baja su luz
      a.fijo = nivel; espera = 0; return a;
    },
    actualiza(dt, t = 0) {
      const k = mundo.amb.luces;
      { // la luz de las lámparas rebota en el cuarto y rellena las sombras (también en calidad baja, que no lleva lámparas reales)
        const e = aqui ? escenaDe(aqui) : AUTOMATICA, n1 = (aqui ? nivelDe(aqui) : k) * REBOTE; if (lento > 0) lento -= dt; nivelR += (n1 - nivelR) * Math.min(1, dt * (lento > 0 ? 1 : 6)); _c.setHex(e.color); if (aqui && e.nivel === null && minimo(aqui)) _c.lerp(DE_DIA, 0.8 * (1 - k)); const d = 1.0 * (1 - k); ponLampara(_c); mundo.horno?.pon(k, aqui ? +aqui.split(':')[0] : -1, aqui ? nivelR / REBOTE : k); ponRebote(_c.r * nivelR + d, _c.g * nivelR + d * 0.95, _c.b * nivelR + d * 0.87); }   // de día, lo que devuelven muros y plafones claros al fondo del cuarto
      if (mundo.techos) tapa = Math.min(1, (1 - mundo.techos.claridad(mundo.camara.position)) * 1.6); mundo.amb.bajoTecho = tapa * (1 - 0.75 * k);      // lo lee revelado.js: un cuarto blanco se expone más claro, como lo haría un fotógrafo
      if (distintas.length || mudaban) { for (let i = 0; i < distintas.length; i++) { const c = distintas[i]; c.nivel += (c.meta - c.nivel) * Math.min(1, dt * (lento > 0 ? 1 : 6)); } zonas.pon(distintas); mudaban = distintas.length; }
      espera -= dt;
      if (espera <= 0) {
        espera = 0.35;
        const cam = mundo.camara.position, yo = mundo.jugador.pos;
        // ¿En qué cuarto estoy? El del apagador más cercano (mismo piso, a menos de 9 m)
        let mejor = null, dm = 81;
        for (const a of apagadores) {
          if (Math.abs(a.pos.y - 1.15 - yo.y) > 1.9) continue;
          const d = (a.pos.x - yo.x) ** 2 + (a.pos.z - yo.z) ** 2;
          if (d < dm) { dm = d; mejor = a.lugar; }
        }
        aqui = mejor;
        if (mundo.amb.hora !== horaAntes || Math.abs(k - luzAntes) > 0.02) { horaAntes = mundo.amb.hora; luzAntes = k; for (const z of zonasLuz.values()) pasaHora(z); tableros.pinta(null); }
        mundo.amb.interior.nivel = mejor ? nivelDe(mejor) : null;
        // Los cuartos que hoy piden algo distinto a la hora se le dicen a los materiales que brillan (materiales/mando.js): sólo los cuatro más cercanos
        distintas.length = 0; for (const z of zonasLuz.values()) { if (!z.caja) continue; const nz = nivelDe(z.lugar); z.caja.d = z.caja.centro.distanceToSquared(cam); if (z.caja.d < 3600 && Math.abs(nz - k) > 0.02) { z.caja.meta = nz; if (!z.caja.puesta) { z.caja.puesta = true; z.caja.nivel = k; } distintas.push(z.caja); } else z.caja.puesta = false; }
        distintas.sort((a, b) => a.d - b.d); if (distintas.length > zonas.CUPO) distintas.length = zonas.CUPO;
        if (!n) return;
        cerca = anclas.map(a => [a.distanceToSquared(cam), a]).filter(x => x[0] < 90 * 90 && x[1].fuerza !== 0 && nivelA(x[1]) > 0.02)
          .sort((a, b) => a[0] - b[0]).slice(0, n).map(x => x[1]);
        // cada luz conserva su ancla si sigue entre las cercanas; las libres toman las nuevas
        const libres = cerca.filter(a => !luces.some(l => l.userData.ancla === a));
        for (const l of luces) if (!cerca.includes(l.userData.ancla)) { l.userData.ancla = libres.shift() || null; l.userData.sube = 0; const a = l.userData.ancla; if (a) { l.position.copy(a); if (a.fuego) l.position.y += 1.1; l.target.position.set(a.x, a.y - 10, a.z); } }
      }
      for (const l of luces) {
        l.userData.sube = Math.min(1, (l.userData.sube ?? 0) + dt * 1.5);
        const a = l.userData.ancla;
        if (!a) { l.intensity = 0; continue; }
        const e = escenaDe(a.lugar), objetivo = 95 * nivelA(a) * (a.fuerza || 1) * l.userData.sube * (aqui && a.alcance === 26 && !a.fuego ? 1 - 0.85 * tapa : 1);      // la lámpara de la terraza no atraviesa el muro: con el cuarto apagado, el cuarto se queda a oscuras
        l.intensity += (objetivo - l.intensity) * Math.min(1, dt * 6);          // las escenas cambian con suavidad
        l.color.lerp(_c.setHex(e.color), Math.min(1, dt * 6));
        l.distance = a.alcance || 30;
        if (a.fuego) { l.color.setHex(0xff8a3c); l.intensity *= 0.86 + 0.14 * Math.sin(t * 9 + a.x) * Math.sin(t * 5.3 + a.z); }
      }
    },
  };
}
