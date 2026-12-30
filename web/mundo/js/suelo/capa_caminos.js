// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de caminos: las calles y andadores del plano como cintas de adoquín tendidas sobre el terreno,
// con bancas y el lugar de cada farol. Los faroles los dibuja y los enciende luz/capa_luminarias.js (familia en luz/luminarias.js).
import * as THREE from 'three';
import { D, altura } from '../nucleo/datos.js';
import { material } from '../materiales/materiales.js';
import { siembra, matrizDe } from '../nucleo/modelos.js';

const PASO = 2.5;       // metros entre cortes de la cinta
const CADA = 4;         // una luminaria cada 10 m, alternando de lado: en un lado la alta, en el otro el bolardo. Charcos con aire entre ellos
const TRAMO = 150;      // metros de camino que comparten circuito: esos faroles se prenden y se apagan juntos
// Qué va en cada camino según su ancho: [desde qué ancho, de un lado, del otro]. Avenida: postes; calle de villas: báculos; andador: sólo bolardos
const FAROLES = [[4.5, 'poste', 'bolardo'], [3.4, 'baculo', 'bolardo'], [0, 'bolardo', 'bolardo']];
const CORTES = [-1, -0.5, 0, 0.5, 1];

export async function monta(mundo) {
  const grupo = new THREE.Group();
  grupo.name = 'caminos';
  const faroles = [], bancas = [], rutas = [];
  const pos = [], uv = [], idx = [], posP = [], idxP = [];

  let capa = 0;
  for (const c of D.caminos) {
    capa += 0.006;                                     // cada calle un pelo más alta que la anterior: sin parpadeo en los cruces
    const curva = new THREE.CatmullRomCurve3(c.pts.map(([e, n]) => new THREE.Vector3(e, 0, -n)), false, 'centripetal');
    const largo = curva.getLength(), n = Math.max(2, Math.round(largo / PASO));
    const pts = curva.getSpacedPoints(n);
    rutas.push({ nombre: c.nombre, ancho: c.ancho, largo, pts: pts.map(p => [p.x, -p.z]), puente: c.puente || 0 });
    const base = pos.length / 3, baseP = posP.length / 3;
    for (let i = 0; i <= n; i++) {
      const p = pts[i], a = pts[Math.max(0, i - 1)], b = pts[Math.min(n, i + 1)];
      const tx = b.x - a.x, tz = b.z - a.z, l = Math.hypot(tx, tz) || 1, nx = -tz / l, nz = tx / l;
      const hc = altura(p.x, -p.z);
      for (const k of CORTES) {
        const x = p.x + nx * k * c.ancho / 2, z = p.z + nz * k * c.ancho / 2;
        // Las orillas siguen el terreno; el centro no se hunde: la calle queda casi a nivel de lado a lado
        let y = Math.max(altura(x, -z), hc - 0.25) + 0.06 + capa;
        if (c.puente) y = Math.max(y, c.puente);
        pos.push(x, y, z); uv.push(k * c.ancho / 2, i * PASO);
      }
      if (c.puente) {                                // costados de la calzada elevada
        for (const k of [-1, 1]) {
          const x = p.x + nx * k * c.ancho / 2, z = p.z + nz * k * c.ancho / 2;
          posP.push(x, Math.max(altura(x, -z) + 0.07, c.puente), z, x, Math.min(altura(x, -z), 0) - 3, z);
        }
      }
      if (i < n) {
        const q = base + i * 5;
        for (let k = 0; k < 4; k++) idx.push(q + k, q + k + 1, q + k + 5, q + k + 1, q + k + 6, q + k + 5);
        if (c.puente) { const r = baseP + i * 4; idxP.push(r, r + 4, r + 1, r + 1, r + 4, r + 5, r + 2, r + 3, r + 6, r + 3, r + 7, r + 6); }
      }
      // Mobiliario urbano
      if (c.luz && i % CADA === 1) {
        const lado = (i / CADA | 0) % 2 ? 1 : -1, d = c.ancho / 2 + 0.32;
        const x = p.x + nx * lado * d, z = p.z + nz * lado * d;
        const y = c.puente ? Math.max(altura(x, -z), c.puente) : altura(x, -z);
        if (y > 0.8) { const tipo = FAROLES.find(f => c.ancho >= f[0])[lado > 0 ? 1 : 2], giro = Math.atan2(nx * lado, nz * lado); faroles.push({ tipo, x, y, z, giro, piso: y, zona: `camino:${c.nombre}:${Math.floor(i * PASO / TRAMO) + 1}` }); }
      }
      if (!c.puente && c.luz && i % Math.round(78 / PASO) === 16) {
        const d = c.ancho / 2 + 0.9, x = p.x + nx * d, z = p.z + nz * d;
        const y = altura(x, -z);
        if (y > 1.2) bancas.push(matrizDe(x, -z, y, THREE.MathUtils.radToDeg(Math.atan2(-nx, nz))));
      }
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  const mat = material('adoquin').clone();
  Object.assign(mat, { polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
  mat.map = material('adoquin').map;
  const cinta = new THREE.Mesh(geo, mat);
  cinta.receiveShadow = true;
  grupo.add(cinta);

  if (posP.length) {
    const gp = new THREE.BufferGeometry();
    gp.setAttribute('position', new THREE.Float32BufferAttribute(posP, 3));
    gp.setIndex(idxP);
    gp.computeVertexNormals();
    const costado = new THREE.Mesh(gp, new THREE.MeshStandardMaterial({ color: 0x8d867a, roughness: 0.95, side: THREE.DoubleSide }));
    costado.receiveShadow = true;
    grupo.add(costado);
  }
  // Las calzadas elevadas sí son suelo (el terreno bajo ellas es mar)
  for (const r of rutas) if (r.puente) { mundo.colisiones.agrega(geo); break; }

  mundo.escena.add(grupo);

  const sB = await siembra(mundo, 'banca', bancas, { choca: false });

  // En los cruces, el farol de un camino caía a media calle del otro (o al pie de una escalinata): esos no van
  const libres = faroles.filter(f => !rutas.some(r => !f.zona.startsWith(`camino:${r.nombre}:`) && r.pts.some(([e, n]) => (e - f.x) ** 2 + (n + f.z) ** 2 < (r.ancho / 2 + 0.7) ** 2)));

  return { rutas, faroles: libres, luminarias: libres };
}
