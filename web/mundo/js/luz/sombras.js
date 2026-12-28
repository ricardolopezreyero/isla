// RLR · Isla La Encantada — Ricardo López Reyero
// Sombras por turnos. El sol da una sola sombra (un mapa que sigue al visitante), pero no hay por qué dibujarla completa en
// cada cuadro. Cada capa dice en capas.js cómo se mueve lo suyo:
//   sombra: 'fija'   edificios, rocas, muebles: sólo se redibuja si el visitante avanza unos metros, si cambia la hora o si algo cambió
//   sombra: 'mece'   plantas con viento: cada pocos cuadros (`cada` en nucleo/ajustes.js → sombraPlantas)
//   sombra: 'viva'   gente, fauna y todo lo que no diga nada: en cada cuadro
//   sombra: 'no'     no da sombra
// El mapa se arma por pisos: fijas → se guarda; + plantas → se guarda; + lo vivo → es el que usa el cuadro. Guardar y traer un
// piso es copiar una imagen dentro de la gráfica (décimas de milisegundo) en vez de volver a dibujar cientos de cosas.
import * as THREE from 'three';
import { Lotes } from '../nucleo/lotes.js';

export class Sombras {
  constructor(mundo) {
    this.mundo = mundo; this.r = mundo.renderer; this.sm = this.r.shadowMap; this.original = this.sm.render.bind(this.sm);
    this.pisos = { fija: null, mece: null }; this.edad = 1e9; this.firma = ''; this.hechas = -1e9; this.cuadro = -1; this.sucio = true; this.cuenta = { fija: 0, mece: 0 };
    this.antes = [];                                          // otras capas pueden preparar lo suyo: antes.push(si => …) (true al empezar, false al acabar)
    this.sm.render = (luces, escena, camara) => this.dibuja(luces, escena, camara);
  }
  /** Algo fijo cambió (se movió un edificio, se prendió una capa): que la próxima se dibuje completa. */
  marca() { this.sucio = true; }

  dibuja(luces, escena, camara) {
    const { mundo, r, sm } = this, sol = mundo.amb.sol;
    if (escena !== mundo.raiz) return this.original(luces, escena, camara);
    if (!sm.enabled || sm.autoUpdate === false || !luces.includes(sol) || this.cuadro === mundo.cuadro) return;   // una vez por cuadro: los espejos usan la misma
    this.cuadro = mundo.cuadro;
    const grupos = { fija: [], mece: [], viva: [] }; let firma = sol.target.position.toArray().join() + sol.position.toArray().join();
    for (const v of mundo.montador.vivas.values()) {
      const clase = v.sombra || 'viva'; if (clase === 'no') continue;
      grupos[clase].push(v.grupo); if (clase === 'fija') firma += v.grupo.visible + (Lotes.tiene(v.grupo)?.cambio ?? '');
    }
    const limpia = r.clear, mapa = sol.shadow;
    const pinta = lista => { for (const g of lista) { this._siluetas(g, true); this.original([sol], g, camara); this._siluetas(g, false); } };
    // lo que three hace antes de cada grupo es borrar el mapa: aquí se cambia por «trae el piso guardado» o por nada
    const con = (piso, f) => { let ya = false; r.clear = () => { if (ya) return; ya = true; if (piso) this._copia(piso, mapa.map); else limpia.call(r); }; try { f(); } finally { r.clear = limpia; } };
    const cada = mundo.calidad.sombraPlantas ?? 3, todo = this.sucio || firma !== this.firma || !this.pisos.fija || mundo.reloj.t - this.hechas > REPASO;
    if (todo) {
      this.firma = firma; this.sucio = false; this.hechas = mundo.reloj.t; this.edad = 1e9; this.cuenta.fija++;
      con(null, () => pinta(grupos.fija.length ? grupos.fija : [VACIO])); this.pisos.fija = this._guarda(this.pisos.fija, mapa.map);
    }
    const plantas = ++this.edad >= cada;
    if (plantas) { this.edad = 0; this.cuenta.mece++; con(todo ? NADA : this.pisos.fija, () => pinta(grupos.mece.length ? grupos.mece : [VACIO])); this.pisos.mece = this._guarda(this.pisos.mece, mapa.map); }
    for (const f of this.antes) f(true);
    con(plantas ? NADA : this.pisos.mece, () => pinta(grupos.viva.length ? grupos.viva : [VACIO]));
    for (const f of this.antes) f(false);
  }

  _siluetas(g, si) { const l = Lotes.tiene(g); if (l) for (const m of l.mallas) if (m.userData.soloSombra) m.visible = si; }

  _guarda(piso, de) {
    if (!piso || piso.width !== de.width) {
      piso?.dispose(); piso = new THREE.WebGLRenderTarget(de.width, de.height);
      piso.depthTexture = new THREE.DepthTexture(de.width, de.height, de.depthTexture.type); piso.depthTexture.format = de.depthTexture.format;
      this.r.initRenderTarget(piso);
    }
    this._copia(de, piso); return piso;
  }
  /** Copia la profundidad de un mapa a otro, dentro de la gráfica. */
  _copia(de, a) {
    if (de === NADA) return;
    const { r } = this, gl = r.getContext(), p = r.properties, ahora = r.getRenderTarget();
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, p.get(de).__webglFramebuffer); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, p.get(a).__webglFramebuffer);
    gl.blitFramebuffer(0, 0, de.width, de.height, 0, 0, a.width, a.height, gl.DEPTH_BUFFER_BIT, gl.NEAREST);
    gl.bindFramebuffer(gl.FRAMEBUFFER, ahora ? p.get(ahora).__webglMultisampledFramebuffer || p.get(ahora).__webglFramebuffer : null);     // se deja como estaba
  }
}
const REPASO = 4;                                             // segundos: por si algo fijo terminó de llegar y nadie avisó
const NADA = {}, VACIO = new THREE.Group();
