// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de espejos: todos los de la isla reflejan de verdad, en celular y en computadora, con quien esté enfrente: uno, cinco o veinte.
//   · Los espejos salen de dos lugares: las anclas `espejo` de cada modelo (baños, vestidores, lobby, restaurante, tienda…) y la sección «espejos» de
//     data/mundo.json (luz/marcos_espejo.js los hace y los cuelga en entradas, yates, muelle, casas del árbol…).
//   · Cuáles reflejan en este instante lo decide el vigía (luz/vigia_espejos.js): los que se ven, primero el que más llena la pantalla.
//   · Hay unos cuantos cristales (nucleo/ajustes.js → espejos) que se prestan al espejo que toca. Cada uno se queda en el suyo mientras se vea, entra suave y nunca
//     se enseña sin imagen; los demás espejos conservan su luna de siempre, que refleja el cielo y la luz del lugar.
//   · Se dibujan en `dibuja()`, antes que el mundo (lo llama main.js). El principal, en cada cuadro; los otros se turnan si el equipo va apretado.
//   · La gente: a quien sale en un espejo se le marca (`reflejo`), para que ahí también vaya completo y se mueva parejo aunque quede a la espalda de uno.
//     Y quien está parado frente a uno, de vez en cuando se ve en él y se arregla.
//   ?espejo=prueba  pone un espejo de cuerpo entero frente al punto de llegada (para revisar)
import * as THREE from 'three';
import { Espejo, FORMA } from './espejo.js';
import { Vigia } from './vigia_espejos.js';
import { cuelga } from './marcos_espejo.js';
import { anclasMundo } from '../nucleo/anclas.js';
import { CAPA_CUERPO } from '../gente/capa_yo.js';

const ENTRA = 0.22;          // segundos en que aparece el reflejo
const ARREGLOS = ['se_acomoda_pelo', 'se_ajusta_cuello', 'se_acomoda_manga', 'se_sacude_ropa'];
const _o = new THREE.Vector3(), _v = new THREE.Vector3();

export async function monta(mundo) {
  const A = mundo.calidad.espejos, directo = !mundo.revelado, captura = mundo.q.has('captura'), vigia = new Vigia(mundo.colisiones, { alcance: A.alcance, ritmo: captura ? 0 : A.ritmo });
  for (const a of await anclasMundo('espejo')) vigia.agrega({ pos: a.pos, frente: a.frente, ancho: a.ancho || 0.9, alto: a.alto || 1.8, triple: !!a.triple, forma: 0, de: a.pieza.id });
  for (const e of cuelga(mundo)) vigia.agrega(e);
  const cristales = Array.from({ length: Math.max(A.vivos, A.tienda) }, () => {
    const c = new Espejo({ tope: A.tope, muestras: A.muestras, capas: 1 << CAPA_CUERPO, directo }); c.visible = false; c.name = 'Espejo vivo'; c.vida = 0; mundo.escena.add(c); return c;
  });
  let prueba = mundo.q.get('espejo') === 'prueba', cuadro = 0, marca = 0, arregla = 1, ms = 0; const viendose = [];

  /** El punto donde está el ojo del otro lado del espejo `e`. */
  const delOtroLado = (e, sal) => { sal.setFromMatrixPosition(mundo.camara.matrixWorld); return sal.addScaledVector(e.frente, -2 * _v.subVectors(sal, e.pos).dot(e.frente)); };
  /** ¿`p` sale en el espejo `e`, visto desde los ojos del visitante? El rayo del ojo de aquel lado a la persona tiene que cruzar la luna. */
  function sale(e, ojo, p) {
    const de = (p.x - e.pos.x) * e.frente.x + (p.z - e.pos.z) * e.frente.z; if (de < 0.05 || de > 25) return false;
    const d = -((ojo.x - e.pos.x) * e.frente.x + (ojo.z - e.pos.z) * e.frente.z), k = d / (d + de), x = ojo.x + (p.x - ojo.x) * k - e.pos.x, z = ojo.z + (p.z - ojo.z) * k - e.pos.z, y = ojo.y + (p.y + 1 - ojo.y) * k - e.pos.y;
    return Math.abs(x * e.frente.z - z * e.frente.x) < e.ancho / 2 + 0.5 * k && Math.abs(y) < e.alto / 2 + k;
  }

  const api = {
    espejos: vigia.todos, vigia, cristales,
    cara: { fuerza: 0, x: 0, z: 1 },      // la luz que un espejo cercano le devuelve a quien se ve en él (gente/capa_yo.js la suma a la de tocador)
    /** Cuánto cuestan y cuántos hay prendidos (para el panel y las pruebas). */
    get cuenta() { return { hay: vigia.todos.length, cerca: vigia.cerca.length, vivos: cristales.filter(c => c.visible).length, ritmo: vigia.nivel, ms: +ms.toFixed(2) }; },
    /** Otra capa puede declarar un espejo: pos (centro, Vector3), rumbo en grados (hacia dónde mira), ancho, alto y forma. */
    agrega({ pos, rumbo = 0, ancho = 0.9, alto = 1.8, forma = 'recto' }) { const r = THREE.MathUtils.degToRad(rumbo); return vigia.agrega({ pos: pos.clone(), frente: new THREE.Vector3(Math.sin(r), 0, -Math.cos(r)), ancho, alto, forma: FORMA[forma] || 0 }); },

    /** Lo llama la capa de gente cada cuadro: marca a quien sale en un espejo y, de vez en cuando, alguien se arregla frente a uno. */
    gente(dt, personas, visitas, vida) {
      const t = mundo.reloj.t;
      if ((marca -= dt) <= 0) {
        marca = 0.2;
        for (const c of cristales) { if (!c.visible) continue; const e = c.de; delOtroLado(e, _o); for (const o of personas) if (o.visible && o.d2 < 900 && sale(e, _o, o.pos)) o.reflejo = t; for (const o of visitas) if (o.visible && sale(e, _o, o.pos)) o.reflejo = t; }
      }
      for (let i = viendose.length - 1; i >= 0; i--) { const q = viendose[i]; if ((q.queda -= dt) > 0 && !q.o.atento) continue; if (q.o.mirando === q.e) q.o.mirando = null; viendose[i] = viendose[viendose.length - 1]; viendose.pop(); }
      if ((arregla -= dt) > 0) return; arregla = 1.4;
      for (const e of vigia.cerca) {
        if (!e.libre && !e.vivo) continue;
        for (const o of personas) {
          if (!o.visible || o.modo !== 'pie' || o.atento || o.actua || o.ocupado || o.mirando || o.grupo?.q >= 0 || t - (o.seVio ?? -99) < 16) continue;
          const dx = o.pos.x - e.pos.x, dz = o.pos.z - e.pos.z, n = dx * e.frente.x + dz * e.frente.z; if (n < 0.4 || n > 2.6 || Math.abs(dx * e.frente.z - dz * e.frente.x) > e.ancho / 2 + 0.35 || Math.abs(o.pos.y + 1.4 - e.pos.y) > e.alto / 2 + 0.3 || !vida.libre(o)) continue;
          o.seVio = t; o.mirando = e; vida.pide(o, ARREGLOS[(o.k + (t / 16 | 0)) % ARREGLOS.length]); viendose.push({ o, e, queda: 3.2 }); return;      // uno a la vez: que se sienta natural
        }
      }
    },

    actualiza() {
      if (!prueba || mundo.reloj.t < 0.5) return; prueba = false;                              // espejo de cuerpo entero frente al visitante
      const j = mundo.jugador, r = j.rumbo; api.agrega({ pos: new THREE.Vector3(j.pos.x + Math.sin(r) * 2.6, j.pos.y + 1.1, j.pos.z - Math.cos(r) * 2.6), rumbo: THREE.MathUtils.radToDeg(r) + 180, ancho: 1.4, alto: 2.2 });
    },

    /** Renueva los reflejos de este cuadro. Lo llama main.js justo antes de dibujar el mundo, con la cámara ya en su lugar. */
    dibuja(dt) {
      const { camara, renderer, raiz } = mundo; camara.updateMatrixWorld(); cuadro++;
      const van = vigia.mira(camara, dt, mundo.capas.tienda?.dentro ? A.tienda : A.vivos); let trabajan = 0;
      for (const e of van) e.toca = cuadro;
      for (const c of cristales) if (c.de && c.de.toca !== cuadro) { c.de.vivo = false; c.de.cristal = null; c.de = null; c.visible = false; c.vida = 0; }      // ya no se ve: queda libre
      for (const e of van) {
        if (e.cristal) continue; const c = cristales.find(x => !x.de); if (!c) break; e.cristal = c; e.vivo = true; c.ponEn(e); c.vida = 0;
      }
      for (const e of van) if (e.llena > 0) trabajan++;
      const r = vigia.ritmo(dt, trabajan), t0 = performance.now(); let k = 0;
      for (const e of van) {
        const c = e.cristal; if (!c) continue; if (!(e.llena > 0)) { c.visible = false; c.fresco = false; c.vida = 0; continue; }                     // a la espalda: espera sin costar
        const principal = k++ === 0;
        if (!c.fresco || principal || captura || (cuadro + k) % r.cada === 0) { c.visible = false; if (!c.dibuja(renderer, raiz, camara, principal || captura ? Math.max(0.8, r.escala) : r.escala)) { c.fresco = false; c.vida = 0; continue; } }
        c.visible = true; c.vida = captura ? 1 : Math.min(1, c.vida + dt / ENTRA); c.material.uniforms.uVida.value = c.vida;
      }
      let m = null; for (const e of van) if (e.llena > 0.04 && (!m || e.llena > m.llena)) m = e;
      const u = api.cara; u.fuerza = 0; if (m) { const d = Math.hypot(m.pos.x - camara.position.x, m.pos.z - camara.position.z); u.fuerza = Math.max(0, Math.min(1, (4 - d) / 2)); u.x = -m.frente.x; u.z = -m.frente.z; }
      if (k) ms += (performance.now() - t0 - ms) * 0.05;
    },
    desmonta() { for (const c of cristales) c.dispose(); },
  };
  return api;
}
