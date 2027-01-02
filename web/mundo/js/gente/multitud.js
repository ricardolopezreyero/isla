// RLR · Isla La Encantada — Ricardo López Reyero
// Los cuerpos de la gente, en cuatro versiones que comparten el mismo esqueleto en movimiento. Todos los hace el Avatar (generador.js):
//   · la MULTITUD: todas las personas en UNA llamada de dibujo (y otra para sus sombras). Figuras chicas con el color en los
//     vértices (lejos.N.glb). Los huesos de todos viajan en una textura;
//   · el cuerpo LIGERO (vNN.ligera.glb: 22 mil triángulos): el de cerca cuando hay mucha gente alrededor;
//   · el cuerpo COMPLETO (vNN.glb: 80 mil): cuando hay poca gente, y siempre el de quien platica contigo o está a dos pasos.
//   · el cuerpo FINO: el completo con el pelo cabello por cabello y los ojos y la piel de cerca (pelo_fino.js). Sólo para quien tienes enfrente:
//     cuántos a la vez y a qué distancia, `fino` en nucleo/ajustes.js. Se hace aquí mismo, no se baja.
//     Todos los de cerca tienen los mismos huesos y los mismos 52 gestos: cambiar de uno a otro no se nota.
// Se bajan cuando alguien con ese cuerpo se acerca y se sueltan cuando ya nadie lo usa.
// capa_gente.js decide quién es cada quien y qué hace; aquí sólo se le da cuerpo.
import * as THREE from 'three';
import { catalogo, viste as vistePrendas } from './ropa.js';
import { lee as leeRopa } from '../nucleo/ropero.js';
import { clone as clona } from 'three/addons/utils/SkeletonUtils.js';
import { dotaFino, esFino } from './fino.js';
import { afina } from './pelo_fino.js';
import { respira } from '../nucleo/carga.js';
import { FINA, LIGERA, clips, comun, cuerpoDe, deLejos, figura, suelta } from './generador.js';
import { adelantaDetalle, preparaModelo, vistePersona } from './molde_gente.js';

// cerca: cuántos cuerpos con piel y tela a la vez · hasta: a cuántos metros · fina: hasta dónde usa la figura buena de lejos · moldes: cuántos guarda
// pocas: hasta cuántas personas alrededor cuentan como «poca gente» (ahí todas salen completas) · dosPasos: metros a los que sale completa aunque haya gentío
// siempre: cuántas completas a lo más en el gentío · paquetes: cuántos de 20 figuras distintas baja (con gente del equipo y de puras visitas; cada día tocan otros)
const NIVELES = {
  alta:  { cerca: 14, hasta: 26, fina: 46, moldes: 26, pocas: 6, dosPasos: 3.2, siempre: 2, paquetes: { equipo: 6, visitas: 6 } },
  media: { cerca: 12, hasta: 20, fina: 36, moldes: 18, pocas: 3, dosPasos: 2.6, siempre: 1, paquetes: { equipo: 2, visitas: 2 } },
  baja:  { cerca: 6,  hasta: 13, fina: 20, moldes: 9,  pocas: 1, dosPasos: 2.0, siempre: 1, paquetes: { equipo: 1, visitas: 1 } },
};
const APRISA = 2.6;                      // metros por segundo: de ahí para arriba uno va corriendo
const INVITADAS = 12;                    // lugar para las figuras de quien entra con un cuerpo que hoy no salió a caminar
const HUESOS = 22, ANCHO = HUESOS * 3;  // cada hueso ocupa tres renglones de matriz (tres puntos de la textura)
const _m = new THREE.Matrix4(), _c = new THREE.Color(), _t = new THREE.Vector3();
const refresca = THREE.Object3D.prototype.updateMatrixWorld;

export class Multitud {
  constructor(mundo, grupo, cupo) {
    this.mundo = mundo; this.grupo = grupo; this.cupo = cupo; this.n = 0;
    this.nivel = NIVELES[mundo.calidad.nombre] || NIVELES.alta; this.finos = mundo.q?.has('sinfino') ? null : mundo.calidad.fino;
    this.moldes = new Map(); this.cola = []; this.bajando = 0; this.completos = new Set(); this.espera = 0; this.gentio = false; this.prisa = 0; this.x0 = this.z0 = this.t0 = 0;
    this.quita = si => { for (const o of this.completos) this.lote.setVisibleAt(o.fila, si); };    // de cerca se ve el cuerpo completo, pero la sombra la da siempre la figura
    mundo.sombras?.antes.push(this.quita);
  }

  /** Baja lo que comparten todas y las figuras de lejos. Después, `fichas` dice con cuáles cuerpos se cuenta hoy. */
  async carga(fichas) {
    const geos = await deLejos(this.nivel.paquetes);
    this.fichas = new Map(fichas.filter(f => geos.has(f.id + '.1')).map(f => [f.id, f])); if (!this.fichas.size) return;
    this.tipos = {};                                             // las medidas y el modo de andar: unos para ellas y otros para ellos
    for (const s of new Set([...this.fichas.values()].map(f => f.sexo))) {
      const [d, cs] = await Promise.all([comun(s), clips(s)]); this.tipos[s] = { d, clips: cs, inversas: Array.from({ length: HUESOS }, (_, i) => new THREE.Matrix4().fromArray(d.cuerpo.inv, i * 16)) };
    }
    let nv = 0, nk = 0, mv = 0, mk = 0; for (const g of geos.values()) { nv += g.attributes.position.count; nk += g.index.count; mv = Math.max(mv, g.attributes.position.count); mk = Math.max(mk, g.index.count); }
    this.mv = Math.ceil(mv * 1.15); this.mk = Math.ceil(mk * 1.15); nv += this.mv * INVITADAS * 2; nk += this.mk * INVITADAS * 2;
    this.huesos = new Float32Array(ANCHO * this.cupo * 4); this.tHuesos = new THREE.DataTexture(this.huesos, ANCHO, this.cupo, THREE.RGBAFormat, THREE.FloatType);
    this.ropa = new Float32Array(4 * this.cupo * 4).fill(1); this.tRopa = new THREE.DataTexture(this.ropa, 4, this.cupo, THREE.RGBAFormat, THREE.FloatType);
    this.tHuesos.needsUpdate = this.tRopa.needsUpdate = true;
    const lote = this.lote = new THREE.BatchedMesh(this.cupo, nv, nk, this._material());
    lote.customDepthMaterial = this._material(true);
    Object.assign(lote, { name: 'multitud', frustumCulled: false, sortObjects: false, castShadow: true, receiveShadow: true });
    this.geo = new Map(); this.vienen = new Map(); this.negadas = new Set();
    for (const [nombre, g] of geos) this.geo.set(nombre, lote.addGeometry(this._figura(g)));
  }
  /** La geometría como la lee el material de la multitud. */
  _figura(g) {
    const p = new THREE.BufferGeometry();
    for (const [a, de] of [['position', 'position'], ['normal', 'normal'], ['tinte', 'color'], ['hueso', 'skinIndex'], ['peso', 'skinWeight']]) p.setAttribute(a, g.attributes[de]);
    p.setIndex(g.index); p.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.95, 0), 1.35); return p;
  }

  /** ¿Ya está la figura de ese cuerpo? true sí · null viene en camino (se acaba de pedir) · false no se pudo: que use otra. */
  invitada(id) { if (this.fichas.has(id)) return true; if (this.negadas.has(id)) return false; this.invita(id).then(si => { if (!si) this.negadas.add(id); }); return null; }
  /** Suma a la multitud una figura que hoy no salió (la eligió un visitante). Se baja una vez; caben INVITADAS. Devuelve si ya se puede usar. */
  async invita(id) {
    if (!this.vienen.has(id)) this.vienen.set(id, (async () => {
      const x = this.invitadas >= INVITADAS ? null : await figura(id); if (!x || !this.tipos[x.ficha.sexo]) return false;
      if (x.geos.some(([, g]) => g.attributes.position.count > this.mv || g.index.count > this.mk)) return false;
      this.invitadas = (this.invitadas || 0) + 1; for (const [nombre, g] of x.geos) this.geo.set(nombre, this.lote.addGeometry(this._figura(g), this.mv, this.mk)); this.fichas.set(id, x.ficha); return true;
    })().catch(e => { console.warn('[multitud] invitada', id, e.message); return false; }));
    return this.vienen.get(id);
  }
  /** Ya con la gente repartida: se prepara el lote y se enseña (el mundo ya está abierto: primero se prepara, luego se enseña). */
  async abre() { await this.mundo.estrena(this.lote); this.grupo.add(this.lote); this.lista = true; }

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
    const { d, clips: suyos, inversas } = this.tipos[this.fichas.get(o.archivo).sexo], c = d.cuerpo, obj = new THREE.Group(), huesos = [];
    d.huesos.forEach((n, i) => { const b = new THREE.Bone(); b.name = n; b.position.fromArray(c.t, i * 3); b.quaternion.fromArray(c.r, i * 4); (d.padres[i] < 0 ? obj : huesos[d.padres[i]]).add(b); huesos.push(b); });
    obj.updateMatrixWorld = () => {};                         // sus huesos se calculan una vez, al posarlo (escribe), no otra vez al dibujar
    Object.assign(o, { obj, inversas, info: d, lista: huesos, fila: this.lote.addInstance(this.geo.get(o.archivo + '.1')), completo: null, ropero: {} });
    this.lote.setVisibleAt(o.fila, false); this._tine(o, ropa);
    return suyos;
  }
  _tine(o, ropa) { [ropa.camisa, ropa.abajo, ropa.vivo].forEach((v, k) => { if (v != null) _c.set(v).toArray(this.ropa, (o.fila * 4 + k) * 4); }); this.tRopa.needsUpdate = true; }

  /** El mismo lugar pasa a ser de otra persona (se fue un visitante y llegó otro): sus huesos sirven, su vestuario se suelta. */
  muda(o, ropa) {
    if (o.completo) this._guarda(o); this.guardados?.delete(o);
    for (const k in o.ropero) this._suelta(o.ropero[k]); o.ropero = {}; delete o.obj.cara; this._tine(o, ropa);
  }

  /** Ese lugar pasa de una mujer a un hombre, o al revés: sus huesos ya no sirven y se le hacen otros (`nace`) cuando toque. */
  deja(o) { this.muda(o, {}); this.lote.deleteInstance(o.fila); o.obj.visible = o.visible = false; o.mezcla?.stopAllAction(); o.obj = o.mezcla = o.lista = null; }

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

  /**
   * Decide, unas veces por segundo, quién trae cuerpo de cerca, si le toca el completo o el ligero, y qué figura usan los demás.
   * Poca gente alrededor: todas completas. Gentío: ligeras, menos quien platica contigo y quien está a dos pasos. `personas`: con su distancia² en `d2`.
   */
  reparte(dt, personas) {
    if ((this.espera -= dt) > 0) return; this.espera = 0.2;
    const yo = this.mundo.camara.position, t = this.mundo.reloj.t, v = Math.hypot(yo.x - this.x0, yo.z - this.z0) / Math.max(0.05, t - this.t0); this.x0 = yo.x; this.z0 = yo.z; this.t0 = t;
    if (v > APRISA && v < 40) this.prisa = 1; else if (this.prisa > 0) this.prisa -= 0.2;                                           // el que pasa corriendo no alcanza a ver la completa: no se baja hasta que se detenga (más de 40 no es correr: es aparecer en otro lugar)
    const { cerca: tope, hasta, fina, pocas, dosPasos, siempre } = this.nivel, cerca = []; let hay = 0;
    for (const o of personas) {
      if (!o.visible || !o.obj) continue;
      this.lote.setGeometryIdAt(o.fila, this.geo.get(o.archivo + (o.d2 < fina * fina ? '.0' : '.1')));
      const d = Math.sqrt(o.d2) - (o.completo ? 3 : 0) - (o.atento ? 100 : 0) + (o.hasta ? o.otroPiso ? 100 : 13 : 0);       // con holgura para no ir y venir; con quien platicas, siempre completo; la tripulación de los yates (trae `hasta`), a menos de 11 m y sólo en la cubierta donde uno está
      if (d < hasta) hay++; if (d < hasta + 22) cerca.push([d, o]);
    }
    this.gentio = this.gentio ? hay > Math.max(1, pocas - 2) : hay > pocas;                                               // también con holgura
    cerca.sort((a, b) => a[0] - b[0]);
    const van = new Map(); let nuevos = 1, plenas = 0, enEspejo = this.mundo.calidad.espejos?.gente || 0, finas = this.finos?.cuantos || 0;
    for (const [d, o] of cerca) {
      const lejos = Math.sqrt(o.d2), ya = !!o.completo && o.completo.cual !== LIGERA, pleno = this.prisa > 0 ? ya && d < 8 || o.atento : !this.gentio ? plenas < pocas + 2 : plenas < siempre && lejos < dosPasos + (ya ? 0.8 : 0) || (o.atento && lejos < 6) || (t - o.reflejo < 0.6 && enEspejo-- > 0);      // a quien se ve en un espejo, también entero
      let cual = pleno ? '' : LIGERA; if (pleno) plenas++;
      if (d >= hasta || van.size >= tope) { if (van.size < tope && this.cola.length < 2) this.pide(o.archivo, cual); continue; }
      if (pleno && finas > 0 && this.prisa <= 0 && lejos < this.finos.a + (o.completo?.cual === FINA ? 0.8 : 0) + (o.atento ? 1.5 : 0) && this.moldes.get(o.archivo)?.gltf) { finas--; if (this.pide(o.archivo, FINA).gltf) cual = FINA; }      // ya que está la completa, se le hace la fina
      if (!this.pide(o.archivo, cual).gltf) { const otra = cual ? '' : LIGERA; if (!this.moldes.get(o.archivo + otra)?.gltf) { if (!cual) this.pide(o.archivo, LIGERA); continue; } cual = otra; }      // mientras llega la que le toca, la que haya (la ligera llega primero)
      if (o.completo?.cual === cual || o.ropero[cual] || nuevos-- > 0) van.set(o, cual); else if (o.completo) van.set(o, o.completo.cual);
    }
    for (const o of this.completos) if (van.get(o) !== o.completo.cual) this._guarda(o);
    for (const [o, cual] of van) if (!o.completo) this._pone(o, cual);
    this._limpia();
  }

  /** Baja el cuerpo de cerca de alguien (de dos en dos, para no atascar). `cual`: '' completo, LIGERA, FINA. Devuelve su molde: `gltf` cuando ya está, `lista` para esperarlo. */
  pide(id, cual = '') {
    const clave = id + cual, ya = this.moldes.get(clave); if (ya) return ya;
    const molde = { id, cual, clave, gltf: null, uso: this.mundo.reloj.t }; this.moldes.set(clave, molde);
    molde.lista = new Promise(listo => this.cola.push(async () => {
      try { const [g] = await Promise.all([cuerpoDe(id, cual === FINA ? '' : cual), adelantaDetalle()]); preparaModelo(g, this.fichas.get(id), { mundo: this.mundo, sombras: false, peloFino: cual !== LIGERA }); if (cual === FINA) await afina(g.scene, { ...this.finos, espera: respira }); await this.mundo.estrena(g.scene); molde.gltf = g; } catch (err) { console.error('[gente]', clave, err); }
      listo(molde); this.bajando--; this._sigue();
    }));
    this._sigue(); return molde;
  }
  _sigue() { while (this.bajando < 2 && this.cola.length) { this.bajando++; this.cola.shift()(); } }

  _pone(o, cual) {
    const molde = this.moldes.get(o.archivo + cual); let v = o.ropero[cual];
    if (!v) {
      const clon = clona(molde.gltf.scene), mallas = [];
      clon.traverse(x => { if (x.isSkinnedMesh) mallas.push(x); });
      const deNombre = Object.fromEntries(o.lista.map(b => [b.name, b])), s0 = mallas[0].skeleton, mas = [];
      for (const b of s0.bones) if (!deNombre[b.name] && deNombre[b.parent.name]) mas.push([b, deNombre[b.parent.name]]);      // el cuerpo de cerca trae más huesos (gente/fino.js): se cuelgan de los suyos
      for (const b of s0.bones) deNombre[b.name] ||= b;
      for (const [b, p] of mas) p.add(b);
      const sk = new THREE.Skeleton(s0.bones.map(b => deNombre[b.name]), s0.boneInverses);
      for (const m of mallas) { m.bind(sk, m.bindMatrix); o.obj.add(m); }                       // un solo esqueleto para todas sus prendas
      const antes = o.obj.cara; delete o.obj.cara; vistePersona(o.obj, { ...o.viste, ficha: this.fichas.get(o.archivo), mundo: this.mundo });
      v = o.ropero[cual] = { cual, mallas, sk, molde, mas, fino: esFino(sk) ? dotaFino(sk) : null, cara: o.obj.cara }; if (antes && v.cara) Object.assign(v.cara.pide, antes.pide);            // lo que su cara estaba haciendo (hablar, sonreír) sigue
    } else { if (o.obj.cara && v.cara && o.obj.cara !== v.cara) Object.assign(v.cara.pide, o.obj.cara.pide); for (const m of v.mallas) o.obj.add(m); for (const [b, p] of v.mas) p.add(b); delete o.obj.cara; if (v.cara) Object.defineProperty(o.obj, 'cara', { value: v.cara, enumerable: false, configurable: true }); }
    o.obj.updateMatrixWorld = refresca; o.completo = v; o.fino = v.fino; molde.uso = this.mundo.reloj.t; if (!o.obj.parent) this.grupo.add(o.obj);
    this.completos.add(o); this.lote.setVisibleAt(o.fila, false); if ((o.puesto || '') !== (v.puesto || '')) this._prendas(o, v);
  }
  _suelta(v) { v.turno = -1; v.ropa?.quita(); v.ropa = null; for (const m of v.mallas) if (m.material?.userData.suya) m.material.dispose(); v.sk.dispose(); }
  /** La ropa que esa persona escogió («arriba|abajo|pies», nucleo/ropero.js; '' = con la que llegó). De lejos basta el color; de cerca se le pone la prenda de verdad. */
  viste(o, puesto = '') {
    if ((o.puesto || '') === puesto) return; o.puesto = puesto; for (const k in o.ropero) this._prendas(o, o.ropero[k]);
    catalogo().then(c => { if (o.puesto !== puesto || !o.lista) return; const q = leeRopa(puesto), t = this.fichas.get(o.archivo).tintables, color = l => c.prendas.get(q[l])?.A, a = c.prendas.get(q.arriba), dos = a && c.cortes[a.s][a.k].ocupa.includes('abajo'); this._tine(o, { camisa: color('arriba') || t.camisa, abajo: dos ? a.V || a.A : color('abajo') || t.pantalon }); }).catch(() => {});
  }
  async _prendas(o, v) {
    const puesto = o.puesto || '', turno = v.turno = (v.turno || 0) + 1; if ((v.puesto || '') === puesto) return; const raiz = { traverse: f => v.mallas.slice().forEach(f), add: m => { v.mallas.push(m); if (o.completo === v) o.obj.add(m); } };
    try {
      const r = puesto ? await vistePrendas(raiz, this.fichas.get(o.archivo), leeRopa(puesto), { ligera: v.cual === LIGERA, sombra: v.mallas[0].castShadow }) : null; if (r?.mallas.length) { const g = new THREE.Group(); g.add(...r.mallas); await this.mundo.estrena(g); }
      if (v.turno !== turno) return r?.quita(); if (v.ropa) { const de = new Set(v.ropa.mallas); v.ropa.quita(); v.mallas = v.mallas.filter(m => !de.has(m)); } v.ropa = r; v.puesto = puesto; r?.pon(); v.anchos = null;
    } catch (err) { console.error('[gente] su ropa', err); }
  }
  _guarda(o) {
    for (const m of o.completo.mallas) m.removeFromParent(); for (const [b] of o.completo.mas) b.removeFromParent(); o.fino = null; o.obj.removeFromParent();
    o.obj.updateMatrixWorld = () => {}; o.completo.molde.uso = this.mundo.reloj.t; o.completo.t = this.mundo.reloj.t; o.completo = null;
    this.completos.delete(o); this.lote.setVisibleAt(o.fila, o.visible); (this.guardados ||= new Set()).add(o);
  }

  /** Suelta de la memoria los vestuarios y los cuerpos que ya nadie usa. */
  _limpia() {
    const t = this.mundo.reloj.t;
    for (const o of this.guardados || []) {
      let quedan = 0;
      for (const k in o.ropero) {
        const v = o.ropero[k]; if (v === o.completo) continue; if (t - v.t < 20) { quedan++; continue; }
        this._suelta(v); delete o.ropero[k]; if (!o.completo) delete o.obj.cara;
      }
      if (!quedan) this.guardados.delete(o);
    }
    let listos = 0; for (const m of this.moldes.values()) if (m.gltf) listos++;
    if (listos <= this.nivel.moldes) return;
    const enUso = new Set(); for (const l of [this.completos, this.guardados || []]) for (const o of l) for (const k in o.ropero) enUso.add(o.ropero[k].molde);
    let m = null; for (const x of this.moldes.values()) if (x.gltf && !enUso.has(x) && (!m || x.uso < m.uso)) m = x; if (!m) return;
    this.moldes.delete(m.clave); suelta(m.gltf.scene);
  }

  suelta() { const l = this.mundo.sombras?.antes, i = l?.indexOf(this.quita) ?? -1; if (i >= 0) l.splice(i, 1); this.tHuesos?.dispose(); this.tRopa?.dispose(); }
}
