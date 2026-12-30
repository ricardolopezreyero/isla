// RLR · Isla La Encantada — Ricardo López Reyero
// Luz horneada: lee lo que calculó herramientas/estudio/luz.py. Cada TIPO de edificio trae una rejilla con cuánto cielo y cuánta
// lámpara llega a cada punto, rebotes incluidos, en el marco del modelo: el edificio se mueve o se gira y su luz va con él.
// Alumbra por igual muros, muebles, plantas y personas (todo material estándar; el sombreado está en techos.js).
// Todas las rejillas viven en una textura 3D; se bajan de la más cercana a la más lejana. Mientras llega la suya, un edificio usa
// la penumbra aproximada de techos.js.
import * as THREE from 'three';
import { D } from '../nucleo/datos.js';
import { modeloDe } from '../nucleo/anclas.js';

const RUTA = './modelos/luz/', _vacia = [0, 0, 0, 0, -9, 0, 0, 1];
export const TOPE_HORNO = 4;                                 // edificios horneados a la vez en el sombreador
export const HORNO = { cajas: new Float32Array(Array.from({ length: TOPE_HORNO }, () => _vacia).flat()), celdas: new Float32Array(TOPE_HORNO * 12), ajuste: new Float32Array([0.72, 9, 0, 0]), textura: new THREE.Data3DTexture(null, 1, 1, 1) };
//  ajuste: [qué tanto se levanta la penumbra (1 = tal cual; menos = más clara), fuerza de las lámparas]
HORNO.textura.clone = () => HORNO.textura;                   // three copia los uniformes por material: esta textura es una sola

/** Lo mismo que hace el sombreador con la cantidad de cielo: aquí para saber qué tan oscuro está donde está la cámara. */
const levanta = r => Math.min(1.1, r) ** HORNO.ajuste[0];

export class Horneada {
  constructor(renderer, calidad) {
    this.r = renderer; this.tope = { alta: 4, media: 3, baja: 2 }[calidad] ?? 3; this.lista = []; this.espera = 0; this.t = 0; this.general = 0; this.listo = this._carga();
  }

  async _carga() {
    let d; try { d = await fetch(RUTA + 'luz.json').then(r => r.json()); } catch { return; }
    const t = HORNO.textura; Object.assign(t.image, { data: null, width: d.tam[0], height: d.tam[1], depth: d.tam[2] });
    Object.assign(t, { format: THREE.RGBAFormat, type: THREE.UnsignedByteType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, unpackAlignment: 1 });
    t.source.dataReady = false; t.needsUpdate = true; this.r.initTexture(t);                       // aparta el lugar; las rejillas se copian adentro
    this.tam = d.tam; this.tipos = d;
    D.piezas.forEach((p, k) => {
      const tipo = modeloDe(p), h = d[tipo]; if (!h) return;
      const a = p.mira * Math.PI / 180, s = Math.sin(a), c = Math.cos(a), m = h.n.map(v => v * h.paso), cx = h.lo[0] + m[0] / 2, cz = h.lo[2] + m[2] / 2;
      this.lista.push({ k, tipo, h, p, s, c, m, x: p.e + cx * c - cz * s, z: -p.n + cx * s + cz * c, y: p.h + h.lo[1] + m[1] / 2, radio: Math.hypot(m[0], m[2]) / 2 });
    });
  }

  /** Trae la rejilla de un tipo de edificio y la copia a su lugar en la textura. */
  async _trae(tipo) {
    const h = this.tipos[tipo]; h.pedida = true;
    const [nx, ny, nz] = h.n, N = nx * ny * nz, crudo = new Uint8Array(await new Response((await fetch(`${RUTA}${tipo}.bin`)).body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    const sal = new Uint8Array(N * 8), cielo = new Uint8Array(N);                                   // en la textura: cielo abajo (y 0…ny), lámparas arriba
    for (let c = 0; c < 8; c++) {
      if (c === 4) await new Promise(r => setTimeout(r));                                          // en dos tiempos, para no detener el cuadro
      const arriba = c > 3 ? ny : 0, can = c & 3; let i = c * N;
      for (let z = 0; z < nz; z++) for (let y = 0; y < ny; y++) { let v = 0, j = ((z * ny * 2 + y + arriba) * nx) * 4 + can, q = (z * ny + y) * nx; for (let x = 0; x < nx; x++, i++, j += 4, q++) { v = (v + crudo[i]) & 255; sal[j] = v; if (c === 0) cielo[q] = v; } }
    }
    const t = new THREE.Data3DTexture(sal, nx, ny * 2, nz); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.unpackAlignment = 1;
    this.r.copyTextureToTexture(t, HORNO.textura, null, new THREE.Vector3(...h.en)); t.dispose(); h.cielo = cielo; h.lista = true; h.entra = 0;
  }

  /** Marco del modelo de un edificio (x derecha, y arriba, z = −frente). */
  _local(e, v, s = {}) { const dx = v.x - e.p.e, dz = v.z + e.p.n; s.x = dx * e.c + dz * e.s; s.z = -dx * e.s + dz * e.c; s.y = v.y - e.p.h; return s; }

  /** Cuánto cielo llega a un punto (0…1), o null si no está dentro de un edificio horneado. */
  claridad(v) {
    for (const e of this.lista) {
      if (!e.h.lista || Math.abs(v.x - e.x) > e.radio || Math.abs(v.z - e.z) > e.radio) continue;
      const l = this._local(e, v, _l), { n, lo, paso } = e.h, i = (l.x - lo[0]) / paso | 0, j = (l.y - lo[1]) / paso | 0, k = (l.z - lo[2]) / paso | 0;
      if (l.x < lo[0] || l.y < lo[1] || l.z < lo[2] || i >= n[0] || j >= n[1] || k >= n[2]) continue;
      const q = e.h.cielo[(k * n[1] + j) * n[0] + i] / 255; return Math.min(1, levanta(q * q / 0.61));
    }
    return null;
  }

  /** Lo menos que alumbran las lámparas de un edificio (índice de pieza) aunque sea de día: a bordo de un yate, bajo cubierta, no hay ventanas. */
  minimo(k) { const p = D.piezas[k]; return (p && this.tipos?.[modeloDe(p)]?.min) || 0; }

  /** Nivel de las lámparas: `general` según la hora; `propio` = el del edificio (índice de pieza) donde está el visitante. */
  pon(general, pieza, propio, color) { this.general = general; this.pieza = pieza; this.propio = propio; this.color = color; }

  actualiza(dt, cam) {
    if (!this.tipos) return;
    this.t += dt;
    if ((this.espera -= dt) <= 0) {
      this.espera = 0.2;
      for (const e of this.lista) { const l = this._local(e, cam, _l), { lo } = e.h; e.d = Math.hypot(Math.max(lo[0] - l.x, l.x - lo[0] - e.m[0], 0), Math.max(lo[1] - l.y, l.y - lo[1] - e.m[1], 0), Math.max(lo[2] - l.z, l.z - lo[2] - e.m[2], 0)); }
      this.lista.sort((a, b) => a.d - b.d);
      const falta = this.lista.find(e => !e.h.pedida); if (falta && !this.trayendo) this.trayendo = this._trae(falta.tipo).catch(err => console.error('[luz horneada]', falta.tipo, err)).finally(() => { this.trayendo = null; });
      this.cerca = this.lista.filter(e => e.h.lista && e.d < 160).slice(0, this.tope);
    }
    const B = HORNO.cajas, G = HORNO.celdas; let i = 0;
    for (const e of (!this.apagado && this.cerca) || []) {
      const { h, m } = e, [W, H, F] = this.tam, nivel = e.k === this.pieza ? this.propio : Math.max(this.general, h.min || 0); h.entra = this.t > 3 ? Math.min(1, h.entra + dt * 2 / this.cerca.length) : 1;     // al empezar, de una vez; la que llega después entra suave
      // cajas: [centro, seno] [medio tamaño, coseno] · celdas: [centro en la textura, brinco a las lámparas] [límite, entrada] [metros → textura, nivel]
      B.set([e.x, e.y, e.z, e.s, m[0] / 2, m[1] / 2, m[2] / 2, e.c], i * 8);
      G.set([(h.en[0] + h.n[0] / 2) / W, (h.en[1] + h.n[1] / 2) / H, (h.en[2] + h.n[2] / 2) / F, h.n[1] / H, (h.n[0] / 2 - 0.5) / W, (h.n[1] / 2 - 0.5) / H, (h.n[2] / 2 - 0.5) / F, h.entra, 1 / h.paso / W, 1 / h.paso / H, 1 / h.paso / F, nivel], i * 12); i++;
    }
    for (; i < TOPE_HORNO; i++) B[i * 8 + 4] = -9;                                               // caja vacía: ningún punto cae adentro
  }
}
const _l = {};

/** Lo que se suma al sombreador de todos los materiales estándar (lo inserta techos.js). Corre en cada punto de la pantalla: aquí cada
 *  línea cuesta. Se elige UN edificio probando cajas y sólo de ése se lee la textura; nada de textureSize ni de sumar varios (medido: el doble de tiempo).
 *  Un material con defines.SIN_HORNO (selva, pasto, terreno: nunca están adentro) no lo lleva. */
export const SOMBREADO = /* glsl */`
  float hornoPeso = 0.0, hornoLampara = 0.0;                                         // qué tanto manda lo horneado aquí · luz de lámparas (con su nivel)
  #ifndef SIN_HORNO
  uniform vec4 uHorno[ ${TOPE_HORNO * 2} ];
  uniform vec4 uHornoG[ ${TOPE_HORNO * 3} ];
  uniform float uHornoA[ 4 ];
  uniform mediump sampler3D uHornoT;
  void luzHorneada( vec3 P, vec3 N, inout float cielo ) {
    float peso = 0.0; int k = 0;
    for ( int i = 0; i < ${TOPE_HORNO}; i ++ ) {
      vec4 A = uHorno[ i * 2 ], B = uHorno[ i * 2 + 1 ]; vec3 d = P - A.xyz;
      vec2 o = B.xz - abs( vec2( d.x * B.w + d.z * A.w, - d.x * A.w + d.z * B.w ) );
      float w = min( min( o.x, o.y ) / 1.1, min( 1.0 + ( B.y + d.y ) * 2.0, ( B.y - d.y - 0.55 ) * 1.5 ) );   // arriba termina antes: la última capa ya es el ático
      if ( w > peso ) { peso = w; k = i; }
    }
    if ( peso <= 0.0 ) return;
    vec4 A = uHorno[ k * 2 ], B = uHorno[ k * 2 + 1 ], T = uHornoG[ k * 3 ], L = uHornoG[ k * 3 + 1 ], G = uHornoG[ k * 3 + 2 ];
    vec3 d = P - A.xyz, n = vec3( N.x * B.w + N.z * A.w, N.y, - N.x * A.w + N.z * B.w );
    d = vec3( d.x * B.w + d.z * A.w, d.y, - d.x * A.w + d.z * B.w ) + n * 0.3;        // medio paso hacia afuera del muro: no se cuela la luz del otro lado
    vec3 q = T.xyz + clamp( d * G.xyz, - L.xyz, L.xyz );
    vec4 c = textureLod( uHornoT, q, 0.0 ); q.y += T.w; vec4 l = textureLod( uHornoT, q, 0.0 );
    float e = c.r * c.r * max( 0.12, 1.0 + 2.0 * dot( c.gba * 2.0 - 1.0, n ) ) / ( 0.61 + 0.39 * n.y );
    peso = min( peso, 1.0 ) * L.w; cielo = mix( cielo, pow( min( e, 1.1 ), uHornoA[ 0 ] ), peso ); hornoPeso = peso;
    hornoLampara = l.r * l.r * 4.0 * max( 0.10, 1.0 + 2.0 * dot( l.gba * 2.0 - 1.0, n ) ) * G.w * peso * uHornoA[ 1 ];
  }
  #endif
`;

/** Marca los materiales propios de una capa que nunca está adentro de un edificio (los de la biblioteca los comparten los edificios). */
export function sinHorno(grupo, compartido) {
  grupo.traverse(o => { for (const m of [o.material].flat()) if (m?.isMeshStandardMaterial && !compartido(m) && !m.defines?.SIN_HORNO) { (m.defines ??= {}).SIN_HORNO = 1; m.needsUpdate = true; } });
}
