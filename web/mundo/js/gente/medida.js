// RLR · Isla La Encantada — Ricardo López Reyero
// A la medida: en la isla no hay tallas. Cualquier prenda se acomoda sola al cuerpo de quien se la pone: más busto, más cadera, más alto o más chaparro.
// La ropa se corta sobre un cuerpo base (herramientas/ropa); aquí se mide a la persona contra ese cuerpo y la tela se mueve exactamente lo mismo que se movió la piel.
//   const c = await campo(suyas, base)          cuánto cambia el cuerpo de esa persona en cada punto del espacio (null: es el cuerpo base)
//   const t = talle(geometría, base, y0)        cuánto hay que entallar esa prenda para que no se vea grande (null: ya le queda)
//   aLaMedida(geometría, c, t)                  la prenda ya acomodada; sus normales también, para que la luz caiga bien
//   anchos(mallas)                              qué tan ancha es su ropa a la altura de las manos: con eso los brazos se abren lo justo (pose.js, separaBrazos)
//   orilla(geometría)                           a qué altura acaba una prenda de arriba, sin contar las mangas
// No hay medidas escritas a mano: un cuerpo nuevo que se publique en el Avatar con el mismo molde queda vestido sin tocar nada. Lo usa ropa.js; lo vigila herramientas/pruebas/ajuste.cjs
import * as THREE from 'three';
import { respira } from '../nucleo/carga.js';

const _RLR = 'Ricardo López Reyero';
const LADO = 0.03, X0 = -0.75, Y0 = -0.06, Z0 = -0.45, NX = 51, NY = 65, NZ = 31, TOTAL = NX * NY * NZ;      // la cuadrícula donde se guarda la diferencia: 3 cm
const PASO = 0.02, DESDE = 0.90, HASTA = 1.30, BRAZO = 0.235;                          // el talle se revisa cada 2 cm, de la cadera a la axila; más afuera de BRAZO ya es manga
const SOBRA = 1.10;                                                                    // lo más ancha que puede ser una prenda junto a la ropa pegada de diario: 10 %
const campos = new WeakMap(), siluetas = new WeakMap();
const entera = m => m.userData.entera || m.geometry, clave = m => m.material.name + m.geometry.attributes.position.count;

/** La diferencia entre un cuerpo y el base, en todo el espacio alrededor. `suyas` y `base`: sus mallas vestidas de diario (mismo molde: los puntos van en el mismo orden). */
export async function campo(suyas, base) {
  const de = new Map(base.map(m => [clave(m), entera(m)])), pares = []; let llave = null;
  for (const m of suyas) { const g = entera(m), b = de.get(m.material.name + g.attributes.position.count); if (!b) continue; if (b !== g) llave ||= g; pares.push([b.attributes.position, g.attributes.position]); }
  if (!llave) return null; if (campos.has(llave)) return campos.get(llave);
  const D = new Float32Array(TOTAL * 3), P = new Float32Array(TOTAL); let mayor = 0;
  for (const [a, b] of pares) {
    for (let i = 0; i < a.count; i++) {
      const x = a.getX(i), y = a.getY(i), z = a.getZ(i), dx = b.getX(i) - x, dy = b.getY(i) - y, dz = b.getZ(i) - z, fx = (x - X0) / LADO, fy = (y - Y0) / LADO, fz = (z - Z0) / LADO, ix = Math.round(fx), iy = Math.round(fy), iz = Math.round(fz); mayor = Math.max(mayor, Math.abs(dx), Math.abs(dy), Math.abs(dz));
      for (let c = Math.max(0, iz - 1); c <= Math.min(NZ - 1, iz + 1); c++) for (let e = Math.max(0, iy - 1); e <= Math.min(NY - 1, iy + 1); e++) for (let q = Math.max(0, ix - 1); q <= Math.min(NX - 1, ix + 1); q++) {
        const w = Math.exp(-((q - fx) ** 2 + (e - fy) ** 2 + (c - fz) ** 2) * 2.2), k = (c * NY + e) * NX + q; P[k] += w; D[k * 3] += dx * w; D[k * 3 + 1] += dy * w; D[k * 3 + 2] += dz * w;
      }
    }
    await respira();
  }
  let c = null;
  if (mayor > 0.0005) {
    let orilla = []; for (let k = 0; k < TOTAL; k++) if (P[k] > 0) { D[k * 3] /= P[k]; D[k * 3 + 1] /= P[k]; D[k * 3 + 2] /= P[k]; P[k] = 1; orilla.push(k); }
    while (orilla.length) {                                                              // lo que queda lejos de la piel (el vuelo de una falda) hace lo que haga la piel más cercana
      const otra = new Set(), vec = (k, f) => { const q = k % NX, r = (k / NX | 0), e = r % NY, z = r / NY | 0; if (q) f(k - 1); if (q < NX - 1) f(k + 1); if (e) f(k - NX); if (e < NY - 1) f(k + NX); if (z) f(k - NX * NY); if (z < NZ - 1) f(k + NX * NY); };
      for (const k of orilla) vec(k, v => { if (!P[v]) otra.add(v); });
      for (const v of otra) { let n = 0, x = 0, y = 0, z = 0; vec(v, k => { if (P[k] === 1) { n++; x += D[k * 3]; y += D[k * 3 + 1]; z += D[k * 3 + 2]; } }); D[v * 3] = x / n; D[v * 3 + 1] = y / n; D[v * 3 + 2] = z / n; }
      for (const v of otra) P[v] = 1; orilla = [...otra]; await respira();
    }
    c = D;
  }
  campos.set(llave, c); return c;
}
/** Cuánto se mueve ese punto. Escribe en `o`. */
function mueve(D, x, y, z, o) {
  const fx = Math.min(NX - 1.001, Math.max(0, (x - X0) / LADO)), fy = Math.min(NY - 1.001, Math.max(0, (y - Y0) / LADO)), fz = Math.min(NZ - 1.001, Math.max(0, (z - Z0) / LADO)), i = fx | 0, j = fy | 0, k = fz | 0, a = fx - i, b = fy - j, c = fz - k; o.x = x; o.y = y; o.z = z;
  for (let n = 0; n < 8; n++) { const w = (n & 1 ? a : 1 - a) * (n & 2 ? b : 1 - b) * (n & 4 ? c : 1 - c), q = (((k + (n >> 2)) * NY + j + (n >> 1 & 1)) * NX + i + (n & 1)) * 3; o.x += D[q] * w; o.y += D[q + 1] * w; o.z += D[q + 2] * w; } return o;
}
/** Hasta dónde sube o baja, en este cuerpo, una altura del cuerpo base. */
export const altoEn = (c, y) => c ? mueve(c, 0.1, y, 0.05, { x: 0, y: 0, z: 0 }).y : y;

/** A qué altura acaba una prenda de arriba, sin contar las mangas. */
export function orilla(g) { const p = g.attributes.position, z = g.attributes._zona;      // el cuerpo ligero trae blusa y pantalón en una pieza: sólo cuenta la blusa
  if (g.userData.orilla === undefined) { let y = 9; for (let i = 0; i < p.count; i++) if (Math.abs(p.getX(i)) < 0.15 && !(z && z.getY(i) >= 0.16)) y = Math.min(y, p.getY(i)); g.userData.orilla = y; } return g.userData.orilla; }

const N = Math.round((HASTA - DESDE) / PASO) + 1;
/** Qué tan ancha es una ropa a cada altura del torso: [ancho, al frente, atrás] por renglón. */
function silueta(geos) {
  if (siluetas.has(geos[0])) return siluetas.get(geos[0]); const s = new Float32Array(N * 3);
  for (const g of geos) { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const k = Math.round((p.getY(i) - DESDE) / PASO), x = Math.abs(p.getX(i)); if (k < 0 || k >= N || x > BRAZO) continue; s[k * 3] = Math.max(s[k * 3], x); if (x < 0.13) { const z = p.getZ(i); s[k * 3 + 1] = Math.max(s[k * 3 + 1], z); s[k * 3 + 2] = Math.max(s[k * 3 + 2], -z); } } }
  siluetas.set(geos[0], s); return s;
}
/** Cuánto entallar una prenda que va sobre el torso. `base`: las mallas del cuerpo base; `y0`: de dónde para abajo ya no se toca (0: hasta su orilla). Devuelve los encogimientos por altura, o null si ya le queda. */
export function talle(g, base, y0 = 0) {
  const b = silueta(base.filter(m => /^(camisa|pantalon)$/.test(m.material.name)).map(entera)), s = silueta([g]), t = new Float32Array(N * 3).fill(1); let hay = false;
  for (let k = 0; k < N; k++) for (let e = 0; e < 3; e++) { const y = DESDE + k * PASO, tope = b[k * 3 + e] * SOBRA + (e ? 0.006 : 0), u = Math.min(1, Math.max(0, (1.27 - y) / 0.09)) * (y0 ? Math.min(1, Math.max(0, (y - y0) / 0.10)) : 1); if (s[k * 3 + e] > tope && b[k * 3 + e] > 0.03) { t[k * 3 + e] = 1 - (1 - tope / s[k * 3 + e]) * u; hay ||= t[k * 3 + e] < 0.985; } }
  if (!hay) return null; for (let v = 0; v < 3; v++) { const q = t.slice(); for (let k = 0; k < N; k++) for (let e = 0; e < 3; e++) t[k * 3 + e] = (q[Math.max(0, k - 1) * 3 + e] + 2 * q[k * 3 + e] + q[Math.min(N - 1, k + 1) * 3 + e]) / 4; } return t;
}
function entalla(t, p) {
  if (Math.abs(p.x) > BRAZO + 0.05) return p; const f = Math.min(N - 1.001, Math.max(0, (p.y - DESDE) / PASO)), k = f | 0, a = f - k, v = e => t[k * 3 + e] * (1 - a) + t[(k + 1) * 3 + e] * a, m = Math.min(1, Math.max(0, (BRAZO + 0.05 - Math.abs(p.x)) / 0.05)), c = Math.min(1, Math.max(0, p.z / 0.04 + 0.5));
  p.x *= 1 + (v(0) - 1) * m; p.z *= 1 + ((v(1) - 1) * c + (v(2) - 1) * (1 - c)) * m; return p;
}

const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3(), _n = new THREE.Vector3(), _u = new THREE.Vector3(), _v = new THREE.Vector3();
/** La misma prenda, a la medida: primero se entalla y luego toma la figura de la persona. Sin nada que mover, la devuelve tal cual. */
export function aLaMedida(g, c, t = null) {
  if (!c && !t) return g; const p = g.attributes.position, n = g.attributes.normal, P = new Float32Array(p.count * 3), M = new Float32Array(p.count * 3), r = new THREE.BufferGeometry(), E = 0.004;
  const lleva = o => { if (t) entalla(t, o); return c ? mueve(c, o.x, o.y, o.z, o) : o; };
  for (let i = 0; i < p.count; i++) {
    _n.fromBufferAttribute(n, i); _u.set(0, 1, 0); if (Math.abs(_n.y) > 0.8) _u.set(1, 0, 0); _u.cross(_n).normalize(); _v.crossVectors(_n, _u); _a.fromBufferAttribute(p, i); _b.copy(_a).addScaledVector(_u, E); _c.copy(_a).addScaledVector(_v, E);
    lleva(_a).toArray(P, i * 3); lleva(_b).sub(_a); lleva(_c).sub(_a); _b.cross(_c).normalize().toArray(M, i * 3);
  }
  for (const a in g.attributes) r.setAttribute(a, g.attributes[a]); r.setAttribute('position', new THREE.BufferAttribute(P, 3)); r.setAttribute('normal', new THREE.BufferAttribute(M, 3)); r.setIndex(g.index); r.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.95, 0), 1.45); r.userData = { ...g.userData, comun: false }; return r;
}

// ── Las manos no se meten en la falda ──
export const MANO = { y0: 0.66, paso: 0.04, n: 9 }; const filas = new WeakMap();
/** El ancho de la ropa puesta, del muslo a la cadera. Cada renglón, 4 cm. */
export function anchos(mallas) {
  const r = new Float32Array(MANO.n);
  for (const m of mallas) {
    if (!m.isSkinnedMesh || !m.visible || !(m.name === 'ropa' || /^(camisa|pantalon)$/.test(m.material.name))) continue; const g = m.geometry; let f = filas.get(g);
    if (!f) { f = new Float32Array(MANO.n); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const k = Math.round((p.getY(i) - MANO.y0) / MANO.paso), x = Math.abs(p.getX(i)), z = p.getZ(i); if (k >= 0 && k < MANO.n && x < 0.45 && z > -0.07 && z < 0.12) f[k] = Math.max(f[k], x); } filas.set(g, f); }
    for (let k = 0; k < MANO.n; k++) r[k] = Math.max(r[k], f[k]);
  } r.falda = mallas.some(m => m.isSkinnedMesh && m.visible && m.material.userData?.falda); return r;      // con falda, se sienta con las rodillas juntas (pose.js)
}
// RLR · fin
