// RLR · Isla La Encantada — Ricardo López Reyero
// El contrato de las capas. Toda parte del mundo es una capa: un archivo que exporta `monta(mundo)` y devuelve un objeto con
//   actualiza(dt, t)   opcional: lo que se mueve cada cuadro
//   desmonta()         opcional: lo que deba limpiar por su cuenta (lo demás se limpia aquí, solo)
//   …y lo que quiera ofrecer a otras capas, que lo leen en mundo.capas.<nombre>.
// Cada capa recibe su propio grupo como `mundo.escena`: por eso se puede apagar, desmontar o volver a cargar sin tocar a las
// demás. La escena completa (niebla, reflejo del cielo) está en `mundo.raiz`.
import * as THREE from 'three';
import { esDeLaBiblioteca } from '../materiales/materiales.js';
import { Lotes } from './lotes.js';
import { sinHorno } from '../luz/horneada.js';

let desde = 0;
/** Cede el hilo si ya se usaron 6 ms seguidos: armar cosas grandes no detiene el cuadro. */
export async function respira() { if (performance.now() - desde > 6) { await new Promise(r => setTimeout(r, 0)); desde = performance.now(); } }

const TEXTURAS = ['map', 'normalMap', 'roughnessMap', 'aoMap', 'bumpMap', 'emissiveMap', 'alphaMap', 'metalnessMap'];

export class Montador {
  constructor(mundo, capas) { this.mundo = mundo; this.fichas = capas; this.vivas = new Map(); this.vuelta = 0; }

  async monta(ficha, version = '') {
    const { mundo } = this, { nombre } = ficha, grupo = new THREE.Group();
    grupo.name = 'capa:' + nombre; if (ficha.despues) grupo.visible = false; mundo.raiz.add(grupo);
    const suyo = Object.create(mundo, { escena: { value: grupo } });       // ve todo lo del mundo; lo que agregue cae en su grupo
    const listas = [mundo.interacciones, mundo.amb.alCambiar, mundo.jugador.suelos], antes = listas.map(l => new Set(l)), oyentes = [], real = window.addEventListener;
    mundo.colisiones.de = nombre;
    window.addEventListener = function (tipo, f, o) { oyentes.push([tipo, f, o]); return real.call(this === undefined ? window : this, tipo, f, o); };
    const viva = { nombre, grupo, sombra: ficha.sombra, oyentes, capa: null, ms: 0, fallas: 0 }, t0 = performance.now();
    try {
      const mod = await (version ? import(new URL('../' + ficha.ruta, import.meta.url).href + version) : ficha.carga());
      viva.capa = mundo.capas[nombre] = await mod.monta(suyo);
      await Lotes.tiene(grupo)?.construye(respira); if (ficha.afuera) sinHorno(grupo, esDeLaBiblioteca);
      if (ficha.despues) await mundo.prepara?.(grupo);
    } catch (err) { console.error(`[capa ${nombre}]`, err); } finally { window.addEventListener = real; mundo.colisiones.de = null; }
    grupo.visible = true; viva.ms = performance.now() - t0; viva.puso = listas.map((l, i) => l.filter(x => !antes[i].has(x)));
    this.vivas.set(nombre, viva); mundo.sombras?.marca(); return viva;
  }

  /** Quita una capa por completo: objetos, memoria de la gráfica, choques, botones y teclas que haya puesto. */
  desmonta(nombre) {
    const { mundo } = this, v = this.vivas.get(nombre); if (!v) return;
    try { v.capa?.desmonta?.(); } catch (err) { console.error(`[capa ${nombre}] al desmontar`, err); }
    [mundo.interacciones, mundo.amb.alCambiar, mundo.jugador.suelos].forEach((l, i) => { for (const x of v.puso[i]) { const k = l.indexOf(x); if (k >= 0) l.splice(k, 1); } });
    for (const [tipo, f, o] of v.oyentes) window.removeEventListener(tipo, f, o);
    v.grupo.removeFromParent(); suelta(v.grupo);
    mundo.colisiones.quita(nombre); mundo.sombras?.marca(); delete mundo.capas[nombre]; this.vivas.delete(nombre);
  }

  /** Vuelve a leer el archivo de la capa y la monta de nuevo, sin recargar la página (sólo desarrollo). */
  async recarga(nombre) {
    const ficha = this.fichas.find(f => f.nombre === nombre); this.desmonta(nombre);
    const v = await this.monta(ficha, `?v=${++this.vuelta}`); this.mundo.colisiones.construye(); return v;
  }

  prende(nombre, si) { const v = this.vivas.get(nombre); if (v) v.grupo.visible = si; }

  /** Un cuadro de todas las capas. Si una truena, se avisa y se detiene ella sola; el mundo sigue. */
  actualiza(dt, t) {
    for (const v of this.vivas.values()) {
      if (!v.capa?.actualiza || v.fallas > 5 || !v.grupo.visible) continue;
      try { v.capa.actualiza(dt, t); } catch (err) { v.fallas++; console.error(`[capa ${v.nombre}]`, err); }
    }
  }
}

/** Libera de la gráfica todo lo que cuelga de `raiz`. Lo compartido (biblioteca de materiales) se queda. */
export function suelta(raiz) {
  raiz.traverse(o => {
    if (o.isInstancedMesh || o.isBatchedMesh) o.dispose();
    o.geometry?.dispose(); o.skeleton?.dispose?.();
    for (const m of [o.material, o.customDepthMaterial].flat()) if (m && !esDeLaBiblioteca(m)) { for (const k of TEXTURAS) if (m[k] && !m[k].userData?.compartida) m[k].dispose(); m.dispose(); }
  });
}
