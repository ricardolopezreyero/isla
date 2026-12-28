// RLR · Isla La Encantada — Ricardo López Reyero
// Biblioteca de materiales. Los modelos (modelos/*.glb) sólo traen el NOMBRE de cada material; aquí se decide
// cómo se ve cada uno. Cambiar el aspecto de «teca» o «travertino» en toda la isla = editar una línea aquí.
// Las UV de los modelos vienen en metros: `m` = cuántos metros cubre una repetición de la textura.
import * as THREE from 'three';

const cargador = new THREE.TextureLoader();
const cache = new Map();
const vivos = [];          // materiales que reaccionan a la hora (luces) o al tiempo (agua, fuego)
let aniso = 8;

function tex(archivo, m, color = true) {
  const t = cargador.load('./tex/' + archivo);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.setScalar(1 / m);
  t.anisotropy = aniso;
  if (color) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/** Textura pintada en un lienzo (para lo que no hay foto: duela, mosaico, paja, mármol…). */
function pinta(lado, m, f, color = true) {
  const cv = document.createElement('canvas');
  cv.width = cv.height = lado;
  const g = cv.getContext('2d');
  f(g, lado);
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.setScalar(1 / m);
  t.anisotropy = aniso;
  if (color) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// Azar determinista: la isla se ve igual cada vez
let semilla = 7;
const azar = () => { semilla = (semilla * 16807) % 2147483647; return semilla / 2147483647; };
const gris = (v, a = 1) => `rgba(${v},${v},${v},${a})`;

function grano(g, L, n, a) {
  for (let i = 0; i < n; i++) { g.fillStyle = gris(azar() < 0.5 ? 0 : 255, azar() * a); g.fillRect(azar() * L, azar() * L, 1 + azar() * 2, 1 + azar() * 2); }
}

const tablas = (ancho, junta = 0.5) => (g, L) => {            // duela / deck: tablas a lo largo de X
  const n = Math.round(L / ancho);
  for (let i = 0; i < n; i++) {
    const v = 150 + azar() * 70;
    g.fillStyle = gris(v | 0); g.fillRect(0, i * L / n, L, L / n);
    for (let k = 0; k < 40; k++) { g.fillStyle = gris(azar() < 0.5 ? 60 : 255, 0.05); g.fillRect(azar() * L, i * L / n + azar() * L / n, 40 + azar() * 160, 1); }
    g.fillStyle = gris(20, junta); g.fillRect(0, i * L / n, L, 2);
    const corte = azar() * L; g.fillRect(corte, i * L / n, 2, L / n);
  }
};
const losas = (n, junta = 0.35, var_ = 26) => (g, L) => {      // piedra en losas cuadradas
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const v = 226 - azar() * var_;
    g.fillStyle = gris(v | 0); g.fillRect(i * L / n, j * L / n, L / n, L / n);
  }
  grano(g, L, 5000, 0.05);
  for (let k = 0; k < 60; k++) { g.strokeStyle = gris(150, 0.10); g.lineWidth = 1 + azar() * 2; g.beginPath(); const y = azar() * L; g.moveTo(0, y); g.bezierCurveTo(L * 0.3, y + azar() * 30 - 15, L * 0.6, y + azar() * 30 - 15, L, y + azar() * 20 - 10); g.stroke(); }
  g.fillStyle = gris(90, junta);
  for (let i = 0; i <= n; i++) { g.fillRect(i * L / n - 1, 0, 2, L); g.fillRect(0, i * L / n - 1, L, 2); }
};
const mosaico = (g, L) => {
  const n = 32;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const k = azar();
    g.fillStyle = `rgb(${(30 + k * 40) | 0},${(150 + k * 60) | 0},${(175 + k * 55) | 0})`;
    g.fillRect(i * L / n + 1, j * L / n + 1, L / n - 2, L / n - 2);
  }
};
const paja = (g, L) => {
  g.fillStyle = 'rgb(150,120,78)'; g.fillRect(0, 0, L, L);
  for (let i = 0; i < 9000; i++) {
    const v = azar();
    g.strokeStyle = `rgba(${(90 + v * 120) | 0},${(70 + v * 100) | 0},${(40 + v * 60) | 0},0.55)`;
    g.lineWidth = 1 + azar();
    const x = azar() * L, y = azar() * L, l = 20 + azar() * 60;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + (azar() - 0.5) * 8, y + l); g.stroke();
  }
  for (let j = 0; j < 8; j++) { g.fillStyle = 'rgba(40,28,14,0.22)'; g.fillRect(0, j * L / 8, L, 5); }
};
const marmol = (g, L) => {
  g.fillStyle = 'rgb(238,236,231)'; g.fillRect(0, 0, L, L);
  for (let k = 0; k < 40; k++) {
    g.strokeStyle = gris(120 + azar() * 60, 0.10 + azar() * 0.14); g.lineWidth = 0.6 + azar() * 2.4;
    g.beginPath(); let x = azar() * L, y = azar() * L; g.moveTo(x, y);
    for (let s = 0; s < 6; s++) { x += (azar() - 0.3) * 140; y += (azar() - 0.5) * 120; g.lineTo(x, y); }
    g.stroke();
  }
};
const adoquin = (g, L) => {
  const n = 8;
  g.fillStyle = gris(120); g.fillRect(0, 0, L, L);
  for (let j = 0; j < n * 2; j++) for (let i = -1; i < n; i++) {
    const v = 178 + azar() * 50, d = (j % 2) * L / n / 2;
    g.fillStyle = `rgb(${v | 0},${(v * 0.95) | 0},${(v * 0.86) | 0})`;
    g.fillRect(i * L / n + d + 2, j * L / n / 2 + 2, L / n - 4, L / n / 2 - 4);
  }
  grano(g, L, 6000, 0.07);
};
const asfalto = (g, L) => { g.fillStyle = gris(128); g.fillRect(0, 0, L, L); grano(g, L, 30000, 0.16); };
const tejido = (g, L) => {
  g.fillStyle = gris(232); g.fillRect(0, 0, L, L);
  for (let i = 0; i < L; i += 4) { g.fillStyle = gris(azar() < 0.5 ? 190 : 255, 0.35); g.fillRect(i, 0, 2, L); g.fillStyle = gris(azar() < 0.5 ? 190 : 255, 0.3); g.fillRect(0, i, L, 2); }
};

const T = {};      // texturas compartidas (se crean una sola vez, bajo demanda)
const t = (k, f) => (T[k] ??= f());

const S = (o) => new THREE.MeshStandardMaterial(o);
const col = (r, g, b) => new THREE.Color(r, g, b);
function luz(nombre, base, emis, dia, noche, extra = {}) {
  const m = S({ color: base, emissive: emis, emissiveIntensity: dia, roughness: 0.6, ...extra });
  m.userData.luz = { dia, noche };
  vivos.push(m);
  return m;
}
const tela = (c) => S({ color: c, roughness: 0.95, side: THREE.DoubleSide, map: t('tejido', () => pinta(256, 0.25, tejido)) });
const madera = (c, m = 1.6, r = 0.6) => S({ color: c, map: t('madera' + m, () => tex('madera.jpg', m)), normalMap: t('madera_n' + m, () => tex('madera_n.jpg', m, false)), roughness: r });
const hoja = (c) => S({ color: c, roughness: 0.75 });

const RECETAS = {
  // Obra
  estuco: () => S({ color: col(0.90, 0.88, 0.84), map: t('estuco', () => tex('estuco.jpg', 3)), normalMap: t('estuco_n', () => tex('estuco_n.jpg', 3, false)), normalScale: new THREE.Vector2(0.5, 0.5), roughness: 0.9 }),
  estuco_arena: () => S({ color: col(0.78, 0.66, 0.50), map: t('estuco', () => tex('estuco.jpg', 3)), normalMap: t('estuco_n', () => tex('estuco_n.jpg', 3, false)), normalScale: new THREE.Vector2(0.6, 0.6), roughness: 0.92 }),
  interior: () => luz('interior', col(0.84, 0.80, 0.72), col(1.0, 0.66, 0.36), 0.0, 0.75, { roughness: 0.9 }),
  piedra_muro: () => S({ color: col(0.88, 0.82, 0.72), map: t('piedra', () => tex('piedra.jpg', 2.6)), normalMap: t('piedra_n', () => tex('piedra_n.jpg', 2.6, false)), roughness: 0.88 }),
  piedra_volcanica: () => S({ color: col(0.62, 0.60, 0.60), map: t('rocav', () => tex('roca_volcanica.jpg', 3)), normalMap: t('rocav_n', () => tex('roca_volcanica_n.jpg', 3, false)), roughness: 0.9 }),
  roca_obj: () => S({ color: col(0.6, 0.57, 0.52), map: t('roca', () => tex('roca.jpg', 8)), normalMap: t('roca_n', () => tex('roca_n.jpg', 8, false)), roughness: 0.95 }),
  travertino: () => S({ color: col(0.86, 0.80, 0.70), map: t('losas', () => pinta(512, 2.4, losas(3))), roughness: 0.55 }),
  caliza: () => S({ color: col(0.90, 0.87, 0.80), map: t('losas4', () => pinta(512, 3.2, losas(4, 0.25, 16))), roughness: 0.5 }),
  marmol: () => S({ color: col(0.96, 0.95, 0.93), map: t('marmol', () => pinta(512, 2.5, marmol)), roughness: 0.16, metalness: 0.0 }),
  concreto: () => S({ color: col(0.56, 0.55, 0.53), map: t('asfalto', () => pinta(256, 3, asfalto)), roughness: 0.92 }),
  asfalto: () => S({ color: col(0.16, 0.16, 0.17), map: t('asfalto', () => pinta(256, 3, asfalto)), roughness: 0.95 }),
  blanco_pintura: () => S({ color: col(0.86, 0.86, 0.84), roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }),
  adoquin: () => S({ color: col(0.86, 0.80, 0.70), map: t('adoquin', () => pinta(512, 2.4, adoquin)), roughness: 0.85 }),
  mosaico: () => S({ color: col(0.80, 0.98, 1.0), map: t('mosaico', () => pinta(512, 1.6, mosaico)), roughness: 0.3 }),
  // Madera y techos
  teca: () => madera(col(0.82, 0.58, 0.38), 1.6),
  madera_oscura: () => madera(col(0.30, 0.20, 0.14), 1.6, 0.55),
  madera_clara: () => madera(col(0.95, 0.80, 0.60), 1.6),
  deck: () => S({ color: col(0.72, 0.52, 0.36), map: t('tablas', () => pinta(512, 1.8, tablas(40, 0.6))), roughness: 0.7 }),
  duela: () => S({ color: col(0.80, 0.63, 0.45), map: t('tablas2', () => pinta(512, 2.4, tablas(32, 0.25))), roughness: 0.42 }),
  paja: () => S({ color: col(0.86, 0.72, 0.50), map: t('paja', () => pinta(512, 2.5, paja)), roughness: 1, side: THREE.DoubleSide }),
  paja_borde: () => S({ color: col(0.55, 0.44, 0.28), map: t('paja', () => pinta(512, 2.5, paja)), roughness: 1, side: THREE.DoubleSide }),
  paja_bajo: () => S({ color: col(0.42, 0.32, 0.2), roughness: 1 }),
  // Cristal y metal
  vidrio: () => { const m = S({ color: col(0.30, 0.42, 0.46), metalness: 1, roughness: 0.04, transparent: true, opacity: 0.55, depthWrite: false, envMapIntensity: 1.5, side: THREE.DoubleSide }); cristales.push(m); return m; },
  vidrio_baranda: () => S({ color: col(0.70, 0.86, 0.88), metalness: 1, roughness: 0.04, transparent: true, opacity: 0.16, depthWrite: false, envMapIntensity: 2.0, side: THREE.DoubleSide }),
  vidrio_oscuro: () => S({ color: col(0.03, 0.05, 0.07), metalness: 0.9, roughness: 0.06, envMapIntensity: 2.2 }),
  espejo: () => S({ color: col(0.9, 0.92, 0.93), metalness: 1, roughness: 0.02, envMapIntensity: 2 }),
  negro: () => S({ color: col(0.035, 0.035, 0.04), metalness: 0.6, roughness: 0.45 }),
  acero: () => S({ color: col(0.78, 0.79, 0.80), metalness: 1, roughness: 0.22 }),
  bronce: () => S({ color: col(0.70, 0.48, 0.24), metalness: 1, roughness: 0.32 }),
  casco: () => S({ color: col(0.94, 0.94, 0.93), roughness: 0.18, metalness: 0.1, envMapIntensity: 1.4 }),
  casco_azul: () => S({ color: col(0.03, 0.07, 0.16), roughness: 0.2, metalness: 0.2, envMapIntensity: 1.4 }),
  ceramica: () => S({ color: col(0.95, 0.95, 0.94), roughness: 0.12 }),
  // Telas y plantas
  tela_blanca: () => tela(col(0.93, 0.92, 0.89)),
  tela_arena: () => tela(col(0.76, 0.66, 0.52)),
  tela_turquesa: () => tela(col(0.10, 0.56, 0.60)),
  tela_coral: () => tela(col(0.86, 0.36, 0.26)),
  lino: () => tela(col(0.84, 0.80, 0.72)),
  tierra: () => S({ color: col(0.16, 0.11, 0.07), roughness: 1 }),
  hoja: () => hoja(col(0.10, 0.24, 0.07)),
  hoja_clara: () => hoja(col(0.22, 0.36, 0.09)),
  flor_buganvilia: () => hoja(col(0.62, 0.06, 0.30)),
  flor_blanca: () => hoja(col(0.86, 0.86, 0.78)),
  // Agua de alberca: turquesa, viva, deja ver el mosaico
  agua_alberca: () => {
    const n = tex('agua_n.jpg', 5, false);
    const m = S({ color: col(0.04, 0.60, 0.74), roughness: 0.04, metalness: 0.0, transparent: true, opacity: 0.80, normalMap: n, normalScale: new THREE.Vector2(0.22, 0.22), envMapIntensity: 1.3, side: THREE.DoubleSide, depthWrite: false, emissive: col(0.10, 0.75, 0.85), emissiveIntensity: 0 });
    m.userData.luz = { dia: 0.0, noche: 0.55 };
    m.userData.corre = n;
    vivos.push(m);
    return m;
  },
  // Luces: de día casi apagadas, de noche encendidas (cálidas, 2700 K)
  luz_calida: () => luz('luz_calida', col(0.93, 0.90, 0.84), col(1.0, 0.62, 0.30), 0.05, 2.4),
  luz_alberca: () => luz('luz_alberca', col(0.8, 0.95, 1.0), col(0.45, 0.95, 1.0), 0.15, 6.0),
  luz_farol: () => luz('luz_farol', col(0.95, 0.90, 0.78), col(1.0, 0.58, 0.24), 0.05, 2.6),
  luz_vela: () => luz('luz_vela', col(1.0, 0.85, 0.6), col(1.0, 0.62, 0.25), 0.6, 5.0),
  luz_fuego: () => { const m = luz('luz_fuego', col(1.0, 0.5, 0.15), col(1.0, 0.38, 0.08), 1.6, 5.5); m.userData.parpadea = true; return m; },
  luz_pista: () => luz('luz_pista', col(0.8, 0.9, 1.0), col(0.7, 0.85, 1.0), 0.2, 7.0),
  pantalla_luz: () => luz('pantalla_luz', col(0.92, 0.86, 0.74), col(1.0, 0.72, 0.42), 0.04, 2.4, { side: THREE.DoubleSide }),
};

/** Devuelve (y recuerda) el material con ese nombre. Nombre desconocido → gris neutro y aviso en consola. */
export function material(nombre) {
  let m = cache.get(nombre);
  if (!m) {
    const receta = RECETAS[nombre];
    if (!receta) console.warn('[materiales] falta la receta de', nombre);
    m = receta ? receta() : S({ color: 0x999999, roughness: 0.8 });
    m.name = nombre;
    cache.set(nombre, m);
  }
  return m;
}

export function preparaMateriales(renderer) { aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy()); }

/** Cada cuadro: enciende las luces según la hora, mueve el agua de las albercas y hace bailar el fuego. */
const cristales = [];

export function actualizaMateriales(amb, t) {
  const k = amb.luces;
  for (const m of cristales) m.opacity = 0.44 - 0.16 * k;          // de día el cristal refleja; de noche deja ver el interior encendido
  for (const m of vivos) {
    const l = m.userData.luz;
    let e = l.dia + (l.noche - l.dia) * k;
    if (m.userData.parpadea) e *= 0.82 + 0.18 * Math.sin(t * 11.0) * Math.sin(t * 7.3 + 1.7);
    m.emissiveIntensity = e;
    if (m.userData.corre) m.userData.corre.offset.set(t * 0.012, t * 0.008);
  }
}

/** Materiales que no se pisan ni estorban al caminar (agua, plantas, telas, luces). */
export const NO_CHOCA = /^(agua_|hoja|flor_|tela_|lino|luz_|paja|pantalla_|tierra)/;
