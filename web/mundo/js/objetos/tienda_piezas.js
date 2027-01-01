// RLR · Isla La Encantada — Ricardo López Reyero
// Con qué se exhibe la ropa en Casa Marea: ganchos, prendas dobladas, cajas de regalo y pedestales con su busto. Formas sueltas, sin lugar: las acomoda objetos/capa_tienda.js.
//   gancho() → { madera, metal }      doblada(ancho, fondo, grueso) → geometría con los datos que pide materialRopa      caja() → { carton, liston }      busto('f') → geometría      pedestal() → tubo de latón
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { modelo } from '../nucleo/carga.js';

const _RLR = 'Ricardo López Reyero', V = (x, y, z = 0) => new THREE.Vector3(x, y, z);
const tubo = (pts, r, n, lados = 5) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), n, r, lados, false);

/** El gancho: los hombros de madera y la punta de metal. El tubo de la barra queda en y = 0. */
export function gancho() {
  const madera = tubo([V(-0.195, -0.158), V(-0.11, -0.112), V(0, -0.088), V(0.11, -0.112), V(0.195, -0.158)], 0.0085, 8, 5); madera.scale(1, 1, 0.8);
  const metal = tubo([V(0, -0.09), V(0, -0.045), V(0.019, -0.022), V(0.021, 0.006), V(0, 0.022), V(-0.019, 0.010)], 0.0021, 9, 4); return { madera, metal };
}
/** El de pinzas, para faldas, pantalones y trajes de baño: una barrita y dos pinzas. */
export function pinzas() {
  const metal = mergeGeometries([tubo([V(-0.15, -0.085), V(0.15, -0.085)], 0.0035, 1, 5), tubo([V(0, -0.085), V(0, -0.045), V(0.019, -0.022), V(0.021, 0.006), V(0, 0.022), V(-0.019, 0.010)], 0.0021, 9, 4), ...[-0.105, 0.105].map(x => new THREE.BoxGeometry(0.022, 0.05, 0.022).translate(x, -0.108, 0))].map(g => { g = g.index ? g.toNonIndexed() : g; return g; })); return metal;
}

/** Una prenda doblada, acostada: orilla redonda al frente (+z), capas a los lados. Origen al centro de su base. */
export function doblada(an, fo, al, capas = 3) {
  const p = [], n = [], um = [], da = [], ix = [], N = 7, perfil = [];      // el perfil, de atrás-abajo, por el frente, a atrás-arriba
  const r = al / 2; perfil.push([-fo / 2, 0, 0, -1]); for (let i = 0; i <= N; i++) { const a = -Math.PI / 2 + Math.PI * i / N; perfil.push([fo / 2 - r + Math.cos(a) * r, r + Math.sin(a) * r, Math.cos(a), Math.sin(a)]); } perfil.push([0, al * 1.035, 0, 1], [-fo / 2, al, 0, 1]);
  const pone = (x, y, z, nx, ny, nz, u, v, s) => { p.push(x, y, z); n.push(nx, ny, nz); um.push(u, v); da.push(s, 0, 0, 0); return p.length / 3 - 1; }, M = 6;
  let s0 = 0; const filas = perfil.map(([z, y, nz, ny], i) => { if (i) s0 += Math.hypot(z - perfil[i - 1][0], y - perfil[i - 1][1]); const f = []; for (let j = 0; j <= M; j++) { const u = j / M * 2 - 1, k = 1 - 0.12 * Math.max(0, Math.abs(u) - 0.8) / 0.2; f.push(pone(u * an / 2, r + (y - r) * k, z, u * Math.abs(u) ** 7 * 0.6, ny, nz, u * an / 2, s0, 0.55 + 0.45 * Math.min(1, Math.max(0, ny + 1) * 0.9))); } return f; });
  for (let i = 1; i < filas.length; i++) for (let j = 0; j < M; j++) ix.push(filas[i - 1][j], filas[i - 1][j + 1], filas[i][j + 1], filas[i - 1][j], filas[i][j + 1], filas[i][j]);
  for (const l of [-1, 1]) for (let c = 0; c < capas; c++) {                                    // los costados: los dobleces, uno sobre otro
    const a = al * c / capas, b = al * (c + 1) / capas, m = (a + b) / 2, x = l * an / 2, q = [[-fo / 2, a, 0.35], [fo / 2 - r * 0.7, a, 0.35], [fo / 2 - r * 0.7, m, 1], [-fo / 2, m, 1], [fo / 2 - r * 0.7, b, 0.35], [-fo / 2, b, 0.35]].map(([z, y, s], i) => pone(x - l * (i === 2 || i === 3 ? -0.003 : 0.004), y * 0.9 + al * 0.05, z, l, i < 2 ? -0.5 : i > 3 ? 0.5 : 0, 0, z, y, s));
    for (const t of [[0, 1, 2], [0, 2, 3], [3, 2, 4], [3, 4, 5]]) ix.push(...(l > 0 ? t : [t[0], t[2], t[1]]).map(i => q[i]));
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(um, 2)); g.setAttribute('_metro', new THREE.Float32BufferAttribute(um, 2)); g.setAttribute('_dato', new THREE.Float32BufferAttribute(da, 4)); g.setIndex(ix); return g;
}

/** Caja de regalo de la casa, con su listón. */
export function caja(an = 0.34, al = 0.13, fo = 0.26) {
  const c = (x, y, z, dx, dy, dz) => new THREE.BoxGeometry(dx, dy, dz).translate(x, y, z), carton = mergeGeometries([c(0, al * 0.38, 0, an, al * 0.76, fo), c(0, al * 0.86, 0, an + 0.01, al * 0.28, fo + 0.01)]), g = 0.0022;
  const liston = mergeGeometries([c(0, al / 2, 0, 0.022, al + 2 * g, fo + 0.01 + 2 * g), c(0, al / 2, 0, an + 0.01 + 2 * g, al + 2 * g, 0.022), ...[-1, 1].map(s => new THREE.TorusGeometry(0.024, 0.0045, 4, 10).scale(1.25, 0.7, 1).rotateX(-1.1).translate(s * 0.03, al + 0.012, 0))]); return { carton, liston };
}

/** La forma de tela que va por dentro de lo que se exhibe (herramientas/ropa/busto.py): sin cabeza, brazos ni piernas. */
const bustos = new Map();
export const busto = s => { if (!bustos.has(s)) bustos.set(s, modelo(`./ropa/${s}/busto.glb`).then(g => { let r = null; g.scene.traverse(o => { if (o.isMesh) r = o.geometry; }); r.userData.comun = true; for (const k of ['color', 'uv1']) r.deleteAttribute(k); return r; }).catch(e => { bustos.delete(s); throw e; })); return bustos.get(s); };
/** El tubo y la base del pedestal, y el remate de arriba del busto. `cuello`: a qué altura termina el busto. */
export function soporte(cuello) { return mergeGeometries([new THREE.CylinderGeometry(0.011, 0.011, 1.0, 8).translate(0, 0.5, 0), new THREE.CylinderGeometry(0.15, 0.16, 0.014, 28).translate(0, 0.007, 0), new THREE.CylinderGeometry(0.030, 0.046, 0.022, 16).translate(0, cuello + 0.008, 0), new THREE.SphereGeometry(0.017, 12, 8).translate(0, cuello + 0.032, 0)]); }
