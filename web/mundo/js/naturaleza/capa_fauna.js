// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de fauna: la vida que se mueve. Aquí sólo se junta; cada quien tiene su archivo:
//   mariposas.js (150 especies, por secciones.js) · colibries.js (4) · aves.js (10 en el cielo, a la hora que diga calendario.js) ·
//   pajaritos.js (los que se posan cerca) · buhos.js (3 especies, de noche) · luciernagas.js · plumas.js (cuerpo y plumaje de todas las aves)
//   habitat.js (flores, ramas y orilla de verdad)
// Una especie = un renglón: data/mariposas.json y data/aves.json. Todo son tres llamadas de dibujo (y una más cuando hay charco). Nada incómodo: ni mosquitos ni moscas.
// `emisores()` le dice a la capa de sonido dónde está cada animal que canta, para que el canto salga de ahí.
import * as THREE from 'three';
import { D } from '../nucleo/datos.js';
import { respira } from '../nucleo/carga.js';
import { habitat } from './habitat.js';
import { secciones, SECCIONES } from './secciones.js';
import { volario } from './plumas.js';
import { mariposas as creaMariposas } from './mariposas.js';
import { aves as creaAves } from './aves.js';
import { pajaritos as creaPajaritos } from './pajaritos.js';
import { colibries as creaColibries } from './colibries.js';
import { buhos as creaBuhos } from './buhos.js';
import { luciernagas as creaLuciernagas } from './luciernagas.js';
import { despiertas, volando, PICO } from './calendario.js';

const suave = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

export async function monta(mundo) {
  const { escena, amb, calidad } = mundo, cual = calidad.nombre, K = { alta: 1, media: 0.75, baja: 0.5 }[cual] ?? 0.75;
  const [H, V] = await Promise.all([habitat(mundo), volario(mundo, { alta: 270, media: 210, baja: 150 }[cual] ?? 210)]); await respira(); const S = secciones(H, D); await respira();
  const mar = await creaMariposas(mundo, H, S), cielo = creaAves(mundo, H, V, K), paj = await creaPajaritos(mundo, H, V, K), col = creaColibries(mundo, H, V, S, { alta: 6, media: 5, baja: 3 }[cual] ?? 5), buh = creaBuhos(mundo, H, V), luc = creaLuciernagas(mundo, H, { alta: 1, media: 0.7, baja: 0.42 }[cual] ?? 0.7);
  const grupo = new THREE.Group(); grupo.name = 'fauna'; grupo.add(V.lote, mar.obj, mar.agua, luc.obj); escena.add(grupo); await Promise.all([V.listo(), mar.lista()]);
  let lista = [], espera = 0, retrato = null;
  console.info(`[fauna] ${H.total.flores} plantas con flor, ${H.total.ramas} con ramas · ${mar.nombres.length} mariposas · ${V.esp.size} aves · búhos en su rama: ${buh.lista.filter(b => b.rama).length}`);
  const enAire = () => cielo.enAire + paj.enAire + col.enAire;
  return {
    /** Animales que cantan cerca del caminante: [{ id, voz, pos: Vector3 (viva), oculto?, pide? }]. */
    emisores: () => lista,
    especies: { mariposas: mar.nombres, porSeccion: mar.porSeccion, secciones: SECCIONES, colibries: V.datos.especies.filter(e => e.clase === 'colibri').map(e => e.n), aves: V.datos.especies.filter(e => e.clase === 'cielo' || e.clase === 'percha').map(e => e.n), buhos: V.datos.especies.filter(e => e.clase === 'buho').map(e => e.n), pajaros: ['calandria', 'cardenal', 'reinita', 'zorzal', 'chipe', 'paloma'] },
    cuenta: () => ({ mariposas: mar.n, colibries: col.n, luciernagas: luc.n, pajaritos: paj.n, buhos: buh.lista.filter(b => b.rama).length, garzasEnTierra: cielo.garzasCerca.length }),
    /** Cuántas aves van en el aire ahora mismo, por especie, y lo que manda el calendario a esta hora. */
    vuelo: () => ({ hora: amb.hora, enAire: enAire(), cielo: cielo.enAire, porEspecie: { ...cielo.cuenta() }, calendario: volando(amb.hora, K), pico: PICO, dormidas: cielo.dormidas + paj.dormidas, buhosDespiertos: buh.despiertos }),
    seccion: (x, z) => S.en(x, z), pesos: (x, z) => Object.fromEntries(S.nombres.map((n, i) => [n, S.pesos(x, z)[i]])),
    partes: { mariposas: mar, aves: cielo, pajaritos: paj, colibries: col, buhos: buh, volario: V, habitat: H, secciones: S },
    /** Para pruebas y para quien quiera encuadrar un animal: dónde anda cada uno. */
    donde: () => ({ ...Object.fromEntries(cielo.grupos.filter(g => g.vuela).map(g => [g.id, g.pos])), garzas: cielo.garzasCerca, percheros: cielo.percheros.filter(v => v.planta >= 0).map(v => v.pos), pajaritos: paj.lista.filter(v => v.estado !== 'nuevo').map(v => v.pos), colibries: col.lista.filter(c => c.estado !== 'nuevo').map(c => c.pos), buhos: buh.lista.map(b => b.pos), mariposas: mar.vivas.filter(m => m.estado !== 'nueva').map(m => m.p) }),
    /** Sólo para mirarlas de cerca (herramientas/pruebas): en vez de la vida de siempre, lo que ponga `f(volario, t)`; con null, todo sigue. */
    retrata(f) { retrato = f; },
    /** Que pasen ya las parvadas que descansan (pruebas). */
    llama: () => cielo.llama(),
    actualiza(dt, t) {
      const { hora, noche } = amb, dia = despiertas(hora) && noche < 0.6; V.uNoche.value = suave(0.4, 0.9, noche); V.inicia(); if (retrato) retrato(V, t); else { buh.actualiza(dt, t, hora, noche); col.actualiza(dt, t, hora, noche); paj.actualiza(dt, t, hora, noche); cielo.actualiza(dt, t, hora, noche); } V.cierra(); mar.actualiza(dt, t, noche); luc.actualiza(dt, t, suave(0.2, 0.75, noche));
      if ((espera -= dt) <= 0) { espera = 0.5; lista = buh.emisores([], noche > 0.6); if (dia) { cielo.emisores(lista); paj.emisores(lista, true); col.emisores(lista); } }
    },
    desmonta() { mar.desmonta(); V.desmonta(); },
  };
}
