// RLR · Isla La Encantada — Ricardo López Reyero
// Los cuerpos de la gente, en dos versiones que comparten el mismo esqueleto en movimiento:
//   · la MULTITUD: todas las personas en UNA llamada de dibujo (y otra para sus sombras). Mallas chicas con el color en los
//     vértices (modelos/gente/multitud.glb, las hace herramientas/estudio/multitud.py). Los huesos de todos viajan en una textura;
//   · el cuerpo COMPLETO (modelos/gente/pNN.glb: piel, pelo, tela, gestos) sólo para los más cercanos. Se baja cuando alguien
//     de ese cuerpo se acerca y se suelta cuando ya nadie lo usa.
// capa_gente.js decide quién es cada quien y qué hace; aquí sólo se le da cuerpo.
import * as THREE from 'three';
import { modelo as cargaGLB, tabla } from '../nucleo/carga.js';
import { clone as clona } from 'three/addons/utils/SkeletonUtils.js';
import { dotaFino, esFino } from './fino.js';
import { deLejos, rutaDe } from './generador.js';
import { adelantaDetalle, preparaModelo, vistePersona } from './molde_gente.js';

const RUTA = './modelos/gente/';
const NIVELES = {                       // completos: cuántos cuerpos completos a la vez · hasta: a cuántos metros · fina: hasta dónde usa la malla buena · moldes: cuántos GLB guarda
  alta:  { completos: 14, hasta: 24, fina: 48, moldes: 18 },
  media: { completos: 9,  hasta: 18, fina: 36, moldes: 12 },
  baja:  { completos: 4,  hasta: 11, fina: 20, moldes: 6 },
};
const HUESOS = 22, ANCHO = HUESOS * 3;  // cada hueso ocupa tres renglones de matriz (tres puntos de la textura)
const _m = new THREE.Matrix4(), _c = new THREE.Color(), _t = new THREE.Vector3();
const refresca = THREE.Object3D.prototype.updateMatrixWorld;

export class Multitud {
  constructor(mundo, grupo, cupo) {
    this.mundo = mundo; this.grupo = grupo; this.cupo = cupo; this.n = 0;
    this.nivel = NIVELES[mundo.calidad.nombre] || NIVELES.alta;
    this.moldes = new Map(); this.cola = []; this.bajando = 0; this.completos = new Set(); this.espera = 0;
    this.quita = si => { for (const o of this.completos) this.lote.setVisibleAt(o.fila, si); };    // de cerca se ve el cuerpo completo, pero la sombra la da siempre el ligero
    mundo.sombras?.antes.push(this.quita);
  }

  async carga(fichas) {
    this.fichas = new Map(fichas.map(f => [f.archivo, f]));
    const [gltf, d] = await Promise.all([cargaGLB(RUTA + 'multitud.glb'), tabla(RUTA + 'multitud.json')]);
    const nuevas = await deLejos(fichas, cargaGLB), geos = [];             // las que hace el Avatar traen lo suyo aparte
    this.d = { ...d, cuerpos: { ...d.cuerpos }, clips: { ...d.clips } };
    for (const n of nuevas) { this.d.cuerpos[n.id] = n.cuerpo; this.d.clips[n.cuerpo.sexo] = n.clips; }
    for (const g of [gltf, ...nuevas.map(n => n.gltf)]) g.scene.traverse(o => { if (o.isMesh) geos.push([o.name.replace(/[._]?(\d)$/, '.$1'), o.geometry]); });
    let nv = 0, nk = 0; for (const [, g] of geos) { nv += g.attributes.position.count; nk += g.index.count; }
    this.huesos = new Float32Array(ANCHO * this.cupo * 4); this.tHuesos = new THREE.DataTexture(this.huesos, ANCHO, this.cupo, THREE.RGBAFormat, THREE.FloatType);
    this.ropa = new Float32Array(4 * this.cupo * 4).fill(1); this.tRopa = new THREE.DataTexture(this.ropa, 4, this.cupo, THREE.RGBAFormat, THREE.FloatType);
    this.tHuesos.needsUpdate = this.tRopa.needsUpdate = true;
    const lote = this.lote = new THREE.BatchedMesh(this.cupo, nv, nk, this._material());
    lote.customDepthMaterial = this._material(true);
    Object.assign(lote, { name: 'multitud', frustumCulled: false, sortObjects: false, castShadow: true, receiveShadow: true });
    this.geo = new Map();
    for (const [nombre, g] of geos) {
      const p = new THREE.BufferGeometry();
      for (const [a, de] of [['position', 'position'], ['normal', 'normal'], ['tinte', 'color'], ['hueso', 'skinIndex'], ['peso', 'skinWeight']]) p.setAttribute(a, g.attributes[de]);
      p.setIndex(g.index); p.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.95, 0), 1.35);
      this.geo.set(nombre, lote.addGeometry(p));
    }
    this.clips = {};
    for (const [sexo, cs] of Object.entries(this.d.clips)) this.clips[sexo] = Object.fromEntries(Object.entries(cs).map(([n, pistas]) => [n, new THREE.AnimationClip(n, -1, Object.entries(pistas).map(([k, [t, v]]) => new (k.endsWith('position') ? THREE.VectorKeyframeTrack : THREE.QuaternionKeyframeTrack)(k, t, v)))]));
    await this.mundo.estrena(lote);                                   // llega con el mundo ya abierto: primero se prepara, luego se enseña
    this.grupo.add(lote); this.lista = true;
  }

  /** Material de la multitud: el normal de three, con los huesos leídos de la textura y la ropa teñida por persona. */
  _material(sombra) {
    const m = sombra ? new THREE.MeshDepthMaterial() : new THREE.MeshStandardMaterial({ roughness: 0.78, metalness: 0, envMapIntensity: 0.9 });
    m.name = 'multitud';
    m.onBeforeCompile = sh => {
      sh.uniforms.tHuesos = { value: this.tHuesos }; sh.uniforms.tRopa = { value: this.tRopa };
      sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
        attribute vec4 hueso, peso, tinte; uniform highp sampler2D tHuesos; uniform sampler2D tRopa; varying vec4 vTinte;
        mat4 huesoEn( int fila, float h ) { int x = int( h + 0.5 ) * 3; vec4 a = texelFetch( tHuesos, ivec2( x, fila ), 0 ), b = texelFetch( tHuesos, ivec2( x + 1, fila ), 0 ), c = texelFetch( tHuesos, ivec2( x + 2, fila ), 0 ); return transpose( mat4( a, b, c, vec4( 0.0, 0.0, 0.0, 1.0 ) ) ); }`)
        .replace('#include <batching_vertex>', `#include <batching_vertex>
        int fila = int( getIndirectIndex( gl_DrawID ) );
        mat4 cuerpo = huesoEn( fila, hueso.x ) * peso.x + huesoEn( fila, hueso.y ) * peso.y; if ( peso.z > 0.02 ) cuerpo += huesoEn( fila, hueso.z ) * peso.z; if ( peso.w > 0.02 ) cuerpo += huesoEn( fila, hueso.w ) * peso.w;
        cuerpo /= max( cuerpo[ 3 ][ 3 ], 1e-3 ); batchingMatrix = mat4( 1.0 );                       // los huesos ya vienen en metros del mundo
        int zona = int( tinte.a * 255.0 / 60.0 + 0.5 ); vTinte = vec4( pow( tinte.rgb, vec3( 2.2 ) ) * ( zona > 0 ? texelFetch( tRopa, ivec2( zona - 1, fila ), 0 ).rgb : vec3( 1.0 ) ), zona > 0 ? 0.0 : 1.0 );`)
        .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n  objectNormal = mat3( cuerpo ) * objectNormal;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\n  transformed = ( cuerpo * vec4( transformed, 1.0 ) ).xyz;');
      if (sombra) return;
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vTinte;').replace('#include <color_fragment>', '#include <color_fragment>\n  diffuseColor.rgb *= vTinte.rgb;')
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix( 0.86, 0.56, vTinte.a );');
    };
    m.customProgramCacheKey = () => 'multitud' + (sombra ? '-s' : '');
    return m;
  }

  /** Le da esqueleto y lugar en la multitud a una persona. `ropa`: { camisa, abajo, vivo } (colores) */
  nace(o, ropa) {
    const suyo = o.archivo.replace('.glb', ''), id = this.d.cuerpos[suyo] ? suyo : 'p01', c = this.d.cuerpos[id], obj = new THREE.Group(), huesos = [];
    this.d.huesos.forEach((n, i) => { const b = new THREE.Bone(); b.name = n; b.position.fromArray(c.t, i * 3); b.quaternion.fromArray(c.r, i * 4); (this.d.padres[i] < 0 ? obj : huesos[this.d.padres[i]]).add(b); huesos.push(b); });
    c.inversas ||= Array.from({ length: HUESOS }, (_, i) => new THREE.Matrix4().fromArray(c.inv, i * 16));
    obj.updateMatrixWorld = () => {};                         // sus huesos se calculan una vez, al posarlo (escribe), no otra vez al dibujar
    Object.assign(o, { obj, lista: huesos, inversas: c.inversas, cuerpo: id, fila: this.lote.addInstance(this.geo.get(id + '.1')), completo: null });
    this.lote.setVisibleAt(o.fila, false);
    [ropa.camisa, ropa.abajo, ropa.vivo].forEach((v, k) => { if (v != null) _c.set(v).toArray(this.ropa, (o.fila * 4 + k) * 4); }); this.tRopa.needsUpdate = true;
    return this.clips[c.sexo];
  }

  /** Pasa la pose de este cuadro a la gráfica. */
  escribe(o) {
    refresca.call(o.obj, true);
    const a = this.huesos; let k = o.fila * ANCHO * 4;
    for (let i = 0; i < HUESOS; i++) {
      const e = _m.multiplyMatrices(o.lista[i].matrixWorld, o.inversas[i]).elements;
      a[k] = e[0]; a[k + 1] = e[4]; a[k + 2] = e[8]; a[k + 3] = e[12]; a[k + 4] = e[1]; a[k + 5] = e[5]; a[k + 6] = e[9]; a[k + 7] = e[13]; a[k + 8] = e[2]; a[k + 9] = e[6]; a[k + 10] = e[10]; a[k + 11] = e[14]; k += 12;
    }
    this.lote.setMatrixAt(o.fila, o.obj.matrixWorld); this.tHuesos.needsUpdate = true;
  }

  ve(o, si) {
    if (!si && o.completo) this._guarda(o);
    o.obj.visible = si; this.lote.setVisibleAt(o.fila, si && !this.completos.has(o));
  }

  /** Decide, unas veces por segundo, quién trae cuerpo completo y qué malla usan los demás. `personas`: las visibles, con su distancia² en `d2`. */
  reparte(dt, personas) {
    if ((this.espera -= dt) > 0) return; this.espera = 0.2;
    const { completos: tope, hasta, fina } = this.nivel, cerca = [];
    for (const o of personas) {
      if (!o.visible || !o.obj) continue;
      this.lote.setGeometryIdAt(o.fila, this.geo.get(o.cuerpo + (o.d2 < fina * fina ? '.0' : '.1')));
      const d = Math.sqrt(o.d2) - (o.completo ? 3 : 0) - (o.atento ? 100 : 0) + (o.hasta ? o.otroPiso ? 100 : 13 : 0);       // con holgura para no ir y venir; con quien platicas, siempre completo; la tripulación de los yates (trae `hasta`), a menos de 11 m y sólo en la cubierta donde uno está
      if (d < hasta + 22) cerca.push([d, o]);
    }
    cerca.sort((a, b) => a[0] - b[0]);
    const van = new Set(); let nuevos = 1;
    for (const [d, o] of cerca) {
      const molde = this.moldes.get(o.archivo);
      if (d < hasta && van.size < tope) { if (molde?.gltf && (o.completo || o.vestuario || nuevos-- > 0)) van.add(o); }
      if (!molde && van.size < tope && (d < hasta || this.cola.length < 2)) this.pide(o.archivo);
    }
    for (const o of this.completos) if (!van.has(o)) this._guarda(o);
    for (const o of van) if (!o.completo) this._pone(o);
    this._limpia();
  }

  /** Baja el cuerpo completo de alguien (de dos en dos, para no atascar). */
  pide(archivo) {
    if (this.moldes.has(archivo)) return this.moldes.get(archivo).lista;
    const molde = { archivo, gltf: null, uso: 0 }; this.moldes.set(archivo, molde);
    molde.lista = new Promise(listo => this.cola.push(async () => {
      try { const [g] = await Promise.all([cargaGLB(rutaDe(archivo)), adelantaDetalle()]); preparaModelo(g, this.fichas.get(archivo), { mundo: this.mundo, sombras: false }); await this.mundo.estrena(g.scene); molde.gltf = g; } catch (err) { console.error('[gente]', archivo, err); }
      listo(molde); this.bajando--; this._sigue();
    }));
    this._sigue(); return molde.lista;
  }
  _sigue() { while (this.bajando < 2 && this.cola.length) { this.bajando++; this.cola.shift()(); } }

  _pone(o) {
    const molde = this.moldes.get(o.archivo);
    if (!o.vestuario) {
      const clon = clona(molde.gltf.scene), mallas = []; let lentes = null;
      clon.traverse(x => { if (x.isSkinnedMesh) mallas.push(x); if (x.name === 'lentes') lentes = x; });
      const deNombre = Object.fromEntries(o.lista.map(b => [b.name, b])), s0 = mallas[0].skeleton, mas = [];
      for (const b of s0.bones) if (!deNombre[b.name] && deNombre[b.parent.name]) mas.push([b, deNombre[b.parent.name]]);      // el cuerpo completo trae más huesos (gente/fino.js): se cuelgan de los suyos
      for (const b of s0.bones) deNombre[b.name] ||= b;
      for (const [b, p] of mas) p.add(b);
      const sk = new THREE.Skeleton(s0.bones.map(b => deNombre[b.name]), s0.boneInverses);
      for (const m of mallas) { m.bind(sk, m.bindMatrix); o.obj.add(m); }                       // un solo esqueleto para todas sus prendas
      if (lentes) deNombre.cabeza.add(lentes);
      vistePersona(o.obj, { ...o.viste, ficha: this.fichas.get(o.archivo), mundo: this.mundo });
      o.vestuario = { mallas, lentes, sk, molde, mas, fino: esFino(sk) ? dotaFino(sk) : null };
    } else { for (const m of o.vestuario.mallas) o.obj.add(m); for (const [b, p] of o.vestuario.mas) p.add(b); if (o.vestuario.lentes) o.huesos.cabeza.add(o.vestuario.lentes); }
    o.obj.updateMatrixWorld = refresca; o.completo = o.vestuario; o.fino = o.completo.fino; molde.uso = this.mundo.reloj.t; if (!o.obj.parent) this.grupo.add(o.obj);
    this.completos.add(o); this.lote.setVisibleAt(o.fila, false);
  }
  _guarda(o) {
    for (const m of o.completo.mallas) m.removeFromParent(); for (const [b] of o.completo.mas) b.removeFromParent(); o.fino = null; o.completo.lentes?.removeFromParent(); o.obj.removeFromParent();
    o.obj.updateMatrixWorld = () => {}; o.completo.molde.uso = this.mundo.reloj.t; o.completo.t = this.mundo.reloj.t; o.completo = null;
    this.completos.delete(o); this.lote.setVisibleAt(o.fila, o.visible); (this.guardados ||= new Set()).add(o);
  }

  /** Suelta de la memoria los vestuarios y los cuerpos que ya nadie usa. */
  _limpia() {
    const t = this.mundo.reloj.t, listos = [...this.moldes.values()].filter(m => m.gltf);
    for (const o of this.guardados || []) {
      if (o.completo) { this.guardados.delete(o); continue; }
      if (t - o.vestuario.t < 20) continue;
      for (const m of [...o.vestuario.mallas, ...(o.vestuario.lentes?.children || [])]) if (m.material?.userData.suya) m.material.dispose();
      o.vestuario.sk.dispose(); o.vestuario = null; delete o.obj.cara; this.guardados.delete(o);
    }
    if (listos.length <= this.nivel.moldes) return;
    const enUso = new Set([...this.completos, ...(this.guardados || [])].map(o => o.archivo)), m = listos.filter(x => !enUso.has(x.archivo)).sort((a, b) => a.uso - b.uso)[0]; if (!m) return;
    this.moldes.delete(m.archivo);
    m.gltf.scene.traverse(x => { if (!x.isMesh) return; x.geometry.dispose(); for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap']) if (x.material[k]?.source?.data instanceof ImageBitmap) x.material[k].dispose(); x.material.dispose(); });
  }

  suelta() { const l = this.mundo.sombras?.antes, i = l?.indexOf(this.quita) ?? -1; if (i >= 0) l.splice(i, 1); this.tHuesos?.dispose(); this.tRopa?.dispose(); }
}
