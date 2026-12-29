// RLR · Isla La Encantada — Ricardo López Reyero
// LA TABLA DEL MAR: quién vive en el arrecife, cómo es y qué hace. Agregar una especie = agregar una fila.
// La isla está frente a Baja California Sur, cerca de Cabo Pulmo: lo que vive en sus arrecifes es del Golfo de California.
// Las filas con `mar` son de otros mares (pez payaso, almeja gigante, cuerno de ciervo…): sólo viven en el Jardín de Coral, un rincón
// frente a la playa principal. Lo siembra coleccion.js, y dónde está lo dice COLECCION en sitios.js.
//
// Sólo datos, sin dibujar nada: los peces los pinta dibujo_peces.js y los mueve peces.js; corales e invertebrados se arman en
// corales.js e invertebrados.js y los siembra jardin.js. El censo de la portada (herramientas/censo.cjs) cuenta estas filas.
//
// ── Cómo se lee un PEZ ──────────────────────────────────────────────────────────────────────────────────────
//   Medidas en % del largo total del animal. x: +50 la punta del hocico, −50 la punta de la cola. f: −1 el vientre … +1 el lomo.
//   talla   [chico, grande] en metros, de verdad
//   lomo, panza   la silueta: cuánto sube y cuánto baja el cuerpo en ocho cortes, del hocico al arranque de la cola
//                 (cortes a 0, 5, 13, 25, 42, 60, 80 y 100 % del cuerpo)
//   grueso  ancho del cuerpo contra su alto (0.2 = plato, 1 = tubo)        cola0  dónde empieza la cola (x)
//   color   [lomo, costado, vientre]          pinta   el patrón, trazo por trazo (la lista de trazos está en dibujo_peces.js)
//   cola    [forma, alto, color, borde?]      forma: horquilla · luna · recta · redonda · tiburon · punta · nada
//   dorsal, anal   cada aleta es una línea de [corte 0…1, alto]; puede haber varias        aletas  [color, borde?]
//   pect    aleta del pecho: [largo, cuánto se abre 0…1, color?]           ojo  [tamaño, color]
//   nado    [aleteo por segundo, cuánto se dobla, ondas a lo largo]        plata  brillo de las escamas
//   timido  a cuántos metros se aparta del nadador (negativo: el que defiende su casa y se le acerca)
// ── Conducta (`vida`, una o varias) ─────────────────────────────────────────────────────────────────────────
//   donde   arrecife · pared (borde hondo) · arena · somero (junto a la playa) · pasto · canto (pegado a la roca)
//   modo    nube     flotan juntos sobre su coral, de cara a la corriente         banco     cardumen que da su ronda y se abre al pasar
//           ronda    uno o pocos, cada quien a su aire                            posado    quieto sobre la roca o la arena
//           abrigo   como la nube, pero se mete en su coral si te acercas         jardin    enterrado, con medio cuerpo fuera
//   prob    qué tan seguido sale en un cuadro de arrecife de 16 × 16 m            n  cuántos    r  radio (m)   alto  metros sobre el fondo
//   mar     de qué mar viene, si no es del Golfo de California (entonces no lleva `vida`: vive sólo en el Jardín de Coral)
//   noche   1 = sale de noche (de día se aprieta en lo oscuro) · −1 = de noche duerme pegado al coral

const _RLR = 'Ricardo López Reyero';

export const PECES = {
  // ── Los que pasan: cardúmenes de agua abierta ──
  jurel: { nombre: 'jurel ojón', cient: 'Caranx sexfasciatus', talla: [0.45, 0.72], lomo: [1, 6, 10.5, 14, 14.5, 11.5, 5, 1.3], panza: [1, 4.5, 8.5, 12.5, 14, 11.5, 5, 1.3], grueso: 0.42, cola0: -31,
    color: ['#5f7c86', '#c3cfd2', '#eef1ee'], pinta: [['linea', '#7d9094'], ['mancha', 24, 0.55, 1.6, '#20282b'], ['brillo']], cola: ['horquilla', 18, '#5d6a62'], dorsal: [[[0.34, 0], [0.38, 5], [0.48, 2], [0.5, 0]], [[0.5, 1], [0.56, 9], [0.64, 3.6], [0.92, 2], [1, 0]]], anal: [[[0.54, 1], [0.6, 8], [0.68, 3.2], [0.93, 2], [1, 0]]], aletas: ['#66767a', '#e8ece8'], pect: [15, 0.25, '#c9ceb8'], ojo: [2.6, '#e9e4c4'],
    nado: [7, 0.8, 7.5], plata: 1, timido: 2.8, vida: [{ donde: 'pared', modo: 'banco', prob: 0.05, n: [14, 30], r: [9, 15], alto: [2, 4], vel: 0.9 }] },
  gallo: { nombre: 'pez gallo', cient: 'Nematistius pectoralis', talla: [0.8, 1.2], lomo: [1, 6, 10, 12.5, 13, 10.5, 5, 1.4], panza: [1, 4.5, 8, 11, 12, 9.5, 4.5, 1.4], grueso: 0.42, cola0: -30,
    color: ['#5a6f74', '#c2cfcf', '#f1f2ec'], pinta: [['barra', 35, 3, 'rgba(30,38,44,.75)', -0.1, 1, 0], ['banda', [[26, 0.95], [12, 0.1], [-6, -0.55], [-20, -0.8]], 3.4, 'rgba(28,38,44,.8)'], ['banda', [[14, 0.98], [2, 0.45], [-14, 0.2], [-34, 0.1]], 3, 'rgba(28,38,44,.75)'], ['brillo']], cola: ['horquilla', 17, '#5f6f6a'],
    dorsal: [[[0.28, 1], [0.32, 22], [0.35, 7], [0.37, 25], [0.4, 8], [0.42, 24], [0.45, 7], [0.47, 20], [0.5, 4], [0.52, 1]], [[0.54, 1], [0.6, 6], [0.7, 3], [1, 0]]], anal: [[[0.58, 1], [0.64, 6], [0.74, 3], [1, 0]]], aletas: ['#4e5d64', '#cfd6cf'], pect: [15, 0.3, '#8f9b93'],
    nado: [5.5, 0.8, 7], plata: 0.8, timido: 2.4, vida: [{ donde: 'somero', modo: 'ronda', prob: 0.05, n: [2, 3], r: [9, 15], alto: [0.6, 1.1], vel: 1.1 }] },
  pampano: { nombre: 'pámpano paloma', cient: 'Trachinotus rhodopus', talla: [0.28, 0.42], lomo: [1, 7, 12.5, 17, 18, 14, 5.5, 1.3], panza: [1, 6, 11.5, 16.5, 18, 14, 5.5, 1.3], grueso: 0.3, cola0: -28,
    color: ['#7f98a4', '#d6dfdf', '#f4f5ee'], pinta: [['barra', 12, 1.2, '#7b848a'], ['barra', 4, 1.2, '#7b848a'], ['barra', -4, 1.2, '#7b848a'], ['barra', -12, 1.2, '#7b848a'], ['velo', 30, 14, 'rgba(236,196,70,.4)'], ['brillo']], cola: ['luna', 22, '#c89a3a'],
    dorsal: [[[0.44, 1], [0.5, 19], [0.55, 7], [0.65, 3], [1, 0]]], anal: [[[0.46, 1], [0.52, 18], [0.57, 7], [0.67, 3], [1, 0]]], aletas: ['#c08a34'], pect: [11, 0.3, '#d8b65a'],
    nado: [8, 0.7, 7], plata: 0.95, timido: 2.4, vida: [{ donde: 'somero', modo: 'banco', prob: 0.3, n: [9, 20], r: [5, 9], alto: [0.6, 1.1], vel: 0.8, ancho: 0.8 }] },
  sardina: { nombre: 'sardinita plumilla', cient: 'Harengula thrissina', talla: [0.10, 0.15], lomo: [0.8, 3.5, 6, 8.5, 9, 7.5, 4, 1.4], panza: [0.8, 5, 8.5, 11.5, 12, 9, 4.5, 1.4], grueso: 0.4, cola0: -33,
    color: ['#2f5e74', '#c9d9de', '#f3f6f4'], pinta: [['mancha', 23, 0.45, 1.5, '#28363c'], ['brillo']], cola: ['horquilla', 14, '#93a4a4'], dorsal: [[[0.42, 0], [0.48, 7.5], [0.56, 3], [0.6, 0]]], anal: [[[0.78, 0], [0.82, 2.4], [0.97, 1]]], aletas: ['#9db0b2'], pect: [9, 0.2],
    nado: [13, 1, 8], plata: 1.25, timido: 2.6, vida: [{ donde: 'somero', modo: 'banco', prob: 0.24, n: [45, 90], r: [4, 7], alto: [0.8, 1.5], vel: 0.7, ancho: 0.8 }] },
  barracuda: { nombre: 'barracuda de Cortés', cient: 'Sphyraena lucasana', talla: [0.55, 0.85], lomo: [0.6, 2.6, 4.4, 5.8, 6.4, 6, 4, 1.4], panza: [0.8, 2.8, 4.4, 5.6, 6.2, 5.8, 3.8, 1.4], grueso: 0.75, cola0: -37,
    color: ['#4e6266', '#b9c6c6', '#eef1ec'], pinta: [...[-28, -20, -12, -4, 4, 12, 20].map(x => ['barra', x, 1.6, 'rgba(48,62,66,.6)', 0, 1]), ['linea', '#6b7a7a'], ['brillo']], cola: ['horquilla', 12, '#5d6c63'], dorsal: [[[0.42, 0], [0.46, 6], [0.53, 0]], [[0.72, 0], [0.76, 6], [0.86, 0]]], anal: [[[0.74, 0], [0.78, 5.5], [0.87, 0]]], aletas: ['#73807a'], pect: [8, 0.2],
    nado: [6, 0.7, 7], plata: 0.95, timido: 2.6, vida: [{ donde: 'pared', modo: 'banco', prob: 0.07, n: [10, 26], r: [10, 16], alto: [2.5, 4], vel: 0.5 }] },
  agujon: { nombre: 'agujón', cient: 'Tylosurus pacificus', talla: [0.6, 0.9], lomo: [0.3, 0.7, 1.1, 2.6, 3.4, 3.4, 2.8, 1], panza: [0.4, 0.8, 1.2, 2.6, 3.4, 3.4, 2.8, 1], grueso: 0.85, cola0: -42,
    color: ['#2f7080', '#c3d5d6', '#f0f4f0'], pinta: [['raya', 0.15, 0.5, '#3f7f92'], ['brillo']], cola: ['horquilla', 7, '#54808a'], dorsal: [[[0.78, 0], [0.82, 5], [0.88, 2], [0.98, 0]]], anal: [[[0.76, 0], [0.8, 5], [0.87, 2], [0.98, 0]]], aletas: ['#6f9298'], pect: [6, 0.3], ojo: [1.3, '#e6e6cc'], xojo: 0.2,
    nado: [6, 1, 10], plata: 0.9, timido: 2, vida: [{ donde: 'somero', modo: 'ronda', prob: 0.12, n: [2, 4], r: [6, 11], sup: 0.32, vel: 0.6 }] },

  // ── Pargos, burros y otros cardúmenes del coral ──
  pargo: { nombre: 'pargo amarillo', cient: 'Lutjanus argentiventris', talla: [0.32, 0.55], lomo: [1.2, 7, 12, 16.5, 16.5, 13, 7, 3], panza: [1.2, 5, 8.5, 12, 13, 11, 6.5, 3], grueso: 0.42, cola0: -32,
    color: ['#b98a4a', '#e3bd4a', '#f3dd9a'], pinta: [['delante', 14, 'rgba(208,132,120,.85)', 16], ['banda', [[42, -0.05], [37, 0.0], [33, 0.05]], 0.9, '#7fb6d8'], ['escamas', 'rgba(120,80,20,.16)'], ['brillo']], cola: ['recta', 14, '#e4b52c'], dorsal: [[[0.24, 0], [0.32, 6.5], [0.5, 5.5], [0.62, 5], [0.78, 6.5], [0.94, 2.5], [0.97, 0]]], anal: [[[0.66, 0], [0.71, 6], [0.84, 5], [0.94, 0]]], aletas: ['#dcae30'], pect: [13, 0.3, '#eed08a'],
    nado: [6.5, 0.9, 7.5], plata: 0.4, timido: 2.4, vida: [{ donde: 'arrecife', modo: 'nube', prob: 0.17, n: [6, 16], r: [1.6, 2.6], alto: [0.7, 1.2] }] },
  pargoRayado: { nombre: 'pargo azul dorado', cient: 'Lutjanus viridis', talla: [0.2, 0.3], lomo: [1.2, 7, 11.5, 15.5, 16, 12.5, 7, 2.8], panza: [1.2, 5, 9, 12, 13, 11, 6.5, 2.8], grueso: 0.4, cola0: -32,
    color: ['#d8ab1e', '#eec522', '#f5ecc8'], pinta: [0.72, 0.4, 0.08, -0.24, -0.52].flatMap(f => [['raya', f, 2.3, '#2c4a80'], ['raya', f, 1.35, '#a6d2ee']]), cola: ['horquilla', 12, '#eec01e'], dorsal: [[[0.24, 0], [0.32, 6], [0.6, 4.5], [0.78, 6], [0.94, 2], [0.97, 0]]], anal: [[[0.66, 0], [0.71, 6], [0.84, 4.5], [0.94, 0]]], aletas: ['#eec01e'], pect: [12, 0.3, '#f2d668'],
    nado: [7.5, 0.9, 7.5], plata: 0.3, timido: 2, vida: [{ donde: 'arrecife', modo: 'nube', prob: 0.238, n: [16, 40], r: [1.6, 2.8], alto: [0.6, 1.3] }] },
  burro: { nombre: 'burro almejero', cient: 'Haemulon sexfasciatum', talla: [0.28, 0.42], lomo: [1.2, 7.5, 13, 17, 17, 13, 6.5, 2.8], panza: [1.2, 5, 8.5, 12, 13, 10.5, 6, 2.8], grueso: 0.42, cola0: -32,
    color: ['#a9a35e', '#d9d59a', '#efeed6'], pinta: [[25, 6], [14, 6], [3, 6], [-8, 5.5], [-18, 5], [-27, 4]].map(([x, w]) => ['barra', x, w, 'rgba(82,86,84,.72)', -0.35, 1]).concat([['brillo']]), cola: ['horquilla', 13, '#a8a258'], dorsal: [[[0.24, 0], [0.32, 7], [0.58, 4], [0.76, 5.5], [0.94, 2], [0.97, 0]]], anal: [[[0.66, 0], [0.71, 6], [0.82, 4], [0.92, 0]]], aletas: ['#b3aa50'], pect: [11, 0.3, '#d8d49a'],
    nado: [7, 0.9, 7.5], plata: 0.4, timido: 2, vida: [{ donde: 'arrecife', modo: 'nube', prob: 0.17, n: [14, 34], r: [2, 3], alto: [0.7, 1.4] }] },
  burroBandera: { nombre: 'burro bandera', cient: 'Anisotremus taeniatus', talla: [0.2, 0.3], lomo: [1.2, 9, 15, 19, 18.5, 14, 7, 2.8], panza: [1.2, 6, 10, 13, 13.5, 11, 6, 2.8], grueso: 0.34, cola0: -32,
    color: ['#e2b81c', '#efcb2c', '#f3dc7a'], pinta: [...[0.75, 0.5, 0.25, 0, -0.25, -0.5].map(f => ['raya', f, 1.6, '#8fc6ea', -40, 17]), ['barra', 33, 4.5, '#16181c', -1, 1, 9], ['barra', 18.5, 4, '#16181c', -0.7, 1]], cola: ['horquilla', 13, '#efc61e'], dorsal: [[[0.24, 0], [0.32, 8], [0.58, 5], [0.78, 7], [0.95, 2], [0.98, 0]]], anal: [[[0.64, 0], [0.7, 7.5], [0.84, 5], [0.94, 0]]], aletas: ['#ebbf1c'], pect: [11, 0.3, '#f0d050'],
    nado: [7.5, 0.8, 7.5], plata: 0.25, timido: 1.8, vida: [{ donde: 'arrecife', modo: 'nube', prob: 0.238, n: [6, 18], r: [1.2, 2.2], alto: [0.5, 1.1] }] },
  chivo: { nombre: 'chivo barbón', cient: 'Mulloidichthys dentatus', talla: [0.2, 0.3], lomo: [0.8, 6, 9.5, 11, 11, 9, 5, 2.2], panza: [2.2, 5, 7, 8, 8.5, 7.5, 4.5, 2.2], grueso: 0.6, cola0: -32,
    color: ['#a8a89a', '#e6e2d4', '#f7f4ec'], pinta: [['raya', 0.42, 3, '#ecc21e'], ['raya', 0.24, 0.9, '#7fbfe6'], ['raya', 0.62, 0.9, '#7fbfe6'], ['brillo']], barbas: '#e8d9a8', cola: ['horquilla', 13, '#e8c228'], dorsal: [[[0.3, 0], [0.35, 8], [0.46, 0]], [[0.62, 0], [0.66, 6], [0.8, 0]]], anal: [[[0.64, 0], [0.68, 5], [0.8, 0]]], aletas: ['#e6d58e'], pect: [10, 0.35],
    nado: [8, 0.9, 7.5], plata: 0.4, timido: 1.8, vida: [{ donde: 'arena', modo: 'banco', prob: 0.16, n: [6, 16], r: [3, 6], alto: [0.18, 0.3], vel: 0.35, ancho: 0.8, amp: 0.05 }] },
  chopa: { nombre: 'chopa gris', cient: 'Kyphosus vaigiensis', talla: [0.3, 0.45], lomo: [1.4, 8, 13, 17, 17, 13, 6.5, 2.8], panza: [1.4, 7, 11, 15, 15.5, 12, 6, 2.8], grueso: 0.4, cola0: -32,
    color: ['#5d6b70', '#9fabac', '#cfd6d2'], pinta: [...[0.75, 0.55, 0.35, 0.15, -0.05, -0.25, -0.45].map(f => ['raya', f, 0.8, 'rgba(120,98,52,.6)']), ['brillo']], cola: ['horquilla', 13, '#47545a'], dorsal: [[[0.28, 0], [0.38, 5], [0.62, 3.5], [0.76, 5], [0.95, 1.5], [0.98, 0]]], anal: [[[0.64, 0], [0.71, 5.5], [0.92, 1.5], [0.96, 0]]], aletas: ['#4d5a60'], pect: [10, 0.3],
    nado: [6, 0.8, 7], plata: 0.55, timido: 2.2, vida: [{ donde: 'arrecife', modo: 'banco', prob: 0.119, n: [6, 16], r: [5, 9], alto: [1.2, 2], vel: 0.6 }] },
  rabirrubia: { nombre: 'rabirrubia (sandía)', cient: 'Paranthias colonus', talla: [0.16, 0.28], lomo: [1.2, 6, 10, 12.5, 12.5, 10, 5.5, 2.2], panza: [1.2, 5, 8.5, 11, 11.5, 9.5, 5, 2.2], grueso: 0.44, cola0: -29,
    color: ['#a5504a', '#d98272', '#f0c0ae'], pinta: [[14, 0.62], [4, 0.6], [-6, 0.56], [-16, 0.5], [-24, 0.4]].map(([x, f]) => ['mancha', x, f, 0.95, '#f6f2ea']).concat([['banda', [[42, -0.1], [35, -0.25], [28, -0.4]], 0.9, '#e8a04a']]), cola: ['luna', 17, '#c0504a'], dorsal: [[[0.24, 0], [0.3, 6], [0.6, 5], [0.8, 5.5], [0.95, 0]]], anal: [[[0.64, 0], [0.7, 6], [0.84, 3.5], [0.93, 0]]], aletas: ['#c8645a'], pect: [12, 0.3, '#e8a89a'],
    nado: [10, 0.9, 7.5], plata: 0.3, timido: 1.6, vida: [{ donde: 'arrecife', modo: 'nube', prob: 0.34, n: [14, 34], r: [2, 3.4], alto: [1, 2.2] }, { donde: 'pared', modo: 'nube', prob: 0.35, n: [24, 50], r: [2.4, 4], alto: [1.5, 3.4] }] },
  cirujano: { nombre: 'cochinito punteado', cient: 'Prionurus punctatus', talla: [0.32, 0.5], lomo: [1.4, 11, 17, 20, 19, 14, 6, 2.4], panza: [1.4, 7, 13, 17.5, 18, 14, 6, 2.4], grueso: 0.26, cola0: -30,
    color: ['#7d8a8c', '#a9b5b4', '#bcc6c2'], pinta: [['lunares', 230, 0.35, 0.6, 'rgba(30,36,40,.85)'], ['barra', 34, 3.4, 'rgba(40,46,50,.8)', -0.4, 1, 5], ['barra', 25, 2.4, 'rgba(40,46,50,.55)', -0.2, 1, 3], ['mancha', -22, 0, 0.9, '#16191b'], ['mancha', -25.5, 0, 0.9, '#16191b'], ['mancha', -29, 0, 0.9, '#16191b'], ['detras', -30, '#e9c516', 3]], cola: ['recta', 16, '#efca14'], dorsal: [[[0.2, 0], [0.28, 7], [0.6, 7.5], [0.86, 6], [0.96, 0]]], anal: [[[0.42, 0], [0.5, 6], [0.84, 5.5], [0.95, 0]]], aletas: ['#87928f'], pect: [13, 0.45, '#9aa5a0'], ojo: [2.1, '#d8c878'],
    nado: [6.5, 0.6, 7], plata: 0.25, timido: 2, vida: [{ donde: 'arrecife', modo: 'banco', prob: 0.221, n: [10, 26], r: [5, 9], alto: [0.5, 1], vel: 0.5, ancho: 1.1 }] },

  // ── La gente del coral ──
  sargento: { nombre: 'petaca banderita', cient: 'Abudefduf troschelii', talla: [0.13, 0.2], lomo: [1.6, 10, 16, 20.5, 20, 15, 7.5, 3.4], panza: [1.6, 7, 12.5, 17.5, 18, 14, 7, 3.4], grueso: 0.32, cola0: -30,
    color: ['#c9bc34', '#cdd8d2', '#e9ede8'], pinta: [23, 12, 1, -10, -20].map(x => ['barra', x, 3.6, '#1f2427']).concat([['brillo']]), cola: ['horquilla', 14, '#7f8a88'], dorsal: [[[0.24, 0], [0.32, 6], [0.6, 5.5], [0.78, 9], [0.92, 3], [0.96, 0]]], anal: [[[0.58, 0], [0.74, 8.5], [0.88, 4], [0.94, 0]]], aletas: ['#98a09a'], pect: [12, 0.4, '#b9c0b4'],
    nado: [10, 0.8, 7.5], plata: 0.4, timido: 1.6, vida: [{ donde: 'arrecife', modo: 'nube', prob: 0.85, n: [8, 24], r: [1.6, 3], alto: [0.5, 1.4], noche: -1 }] },
  castaneta: { nombre: 'castañeta tijereta', cient: 'Chromis atrilobata', talla: [0.07, 0.12], lomo: [1.4, 7, 12, 15.5, 16, 12, 6, 2.4], panza: [1.4, 6, 11, 15, 15.5, 12, 6, 2.4], grueso: 0.36, cola0: -27,
    color: ['#5e5a4c', '#8d938c', '#b9c0ba'], pinta: [['escamas', 'rgba(30,34,36,.35)'], ['mancha', -17, 0.98, 2.2, '#f6f4ea'], ['brillo']], cola: ['horquilla', 18, '#494a46', '#22252a'], dorsal: [[[0.26, 0], [0.34, 5.5], [0.62, 5], [0.8, 8], [0.93, 0]]], anal: [[[0.6, 0], [0.74, 8], [0.92, 0]]], aletas: ['#54554e'], pect: [11, 0.4, '#9a9c92'],
    nado: [13, 0.9, 7.5], plata: 0.45, timido: 1.4, vida: [{ donde: 'arrecife', modo: 'abrigo', prob: 0.95, n: [16, 40], r: [1.2, 2.4], alto: [0.5, 1.4], noche: -1 }, { donde: 'pared', modo: 'nube', prob: 0.4, n: [20, 46], r: [2, 3.4], alto: [1, 2.6], noche: -1 }] },
  castanetaAzul: { nombre: 'castañeta azul y amarilla', cient: 'Chromis limbaughi', talla: [0.06, 0.1], lomo: [1.4, 8, 13.5, 17, 17, 13, 6.5, 2.6], panza: [1.4, 7, 12, 16, 16.5, 13, 6.5, 2.6], grueso: 0.36, cola0: -30,
    color: ['#2f55c4', '#3a78e0', '#6fa6ee'], pinta: [['encima', [[50, 1.4], [10, 0.3], [-34, -0.5], [-50, -0.6]], '#efc426'], ['escamas', 'rgba(16,30,90,.3)']], cola: ['horquilla', 13, '#eec224'], dorsal: [[[0.24, 0], [0.34, 6], [0.6, 5.5], [0.78, 8.5], [0.93, 0]]], anal: [[[0.58, 0], [0.74, 8.5], [0.92, 0]]], aletas: ['#e9bd22'], pect: [11, 0.4, '#5a8ae0'],
    nado: [12, 0.9, 7.5], plata: 0.25, timido: 1.4, vida: [{ donde: 'arrecife', modo: 'abrigo', prob: 0.34, n: [5, 12], r: [0.7, 1.3], alto: [0.3, 0.8], noche: -1 }] },
  jaqueta: { nombre: 'jaqueta de Cortés', cient: 'Stegastes rectifraenum', talla: [0.07, 0.12], lomo: [1.6, 9, 14.5, 18, 18, 14, 7.5, 3.4], panza: [1.6, 7, 12.5, 16.5, 17, 13.5, 7, 3.4], grueso: 0.4, cola0: -29,
    color: ['#1d3fa6', '#2258d6', '#2f6ee6'], pinta: [['escamas', 'rgba(120,200,255,.5)'], ['mancha', -14, 0.96, 2.6, '#0c1230'], ['raya', 0.86, 0.8, '#7fd2ff', 0, 46], ['raya', 0.62, 0.7, '#7fd2ff', 14, 46]], cola: ['horquilla', 13, '#2a50b8'], dorsal: [[[0.24, 0], [0.34, 6], [0.6, 6], [0.8, 9.5], [0.95, 0]]], anal: [[[0.58, 0], [0.76, 9], [0.94, 0]]], aletas: ['#2048b4', '#6fc6ff'], pect: [12, 0.45, '#4c74d6'],
    nado: [12, 0.9, 7.5], plata: 0.2, timido: -1.5, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.95, n: [1, 3], r: [0.5, 1.1], alto: [0.25, 0.5], vel: 0.35, noche: -1 }] },
  jaquetaGigante: { nombre: 'jaqueta gigante', cient: 'Microspathodon dorsalis', talla: [0.2, 0.3], lomo: [1.8, 11, 17, 20.5, 20, 15, 8, 3.8], panza: [1.8, 8, 14, 18.5, 19, 15, 8, 3.8], grueso: 0.36, cola0: -27,
    color: ['#33465c', '#4c6684', '#64809a'], pinta: [['escamas', 'rgba(20,30,46,.4)'], ['velo', 34, 14, 'rgba(150,176,200,.35)']], cola: ['luna', 19, '#7e97ac'], dorsal: [[[0.24, 0], [0.34, 5], [0.6, 6], [0.8, 13], [0.9, 6], [0.96, 0]]], anal: [[[0.58, 0], [0.8, 13], [0.9, 6], [0.95, 0]]], atras: 0.9, aletas: ['#3d556e', '#b9cddc'], pect: [13, 0.45],
    nado: [8, 0.8, 7], plata: 0.2, timido: -1.2, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.374, n: [1, 1], r: [0.8, 1.5], alto: [0.3, 0.6], vel: 0.3, noche: -1 }] },
  arcoiris: { nombre: 'arcoíris de Cortés', cient: 'Thalassoma lucasanum', talla: [0.08, 0.14], lomo: [1, 4.5, 7.5, 9.5, 10, 9, 6, 4], panza: [1, 4.5, 7.5, 9.5, 10, 9, 6, 4], grueso: 0.5, cola0: -34,
    color: ['#39332c', '#e9c526', '#d9584e'], pinta: [['raya', 0.72, 3.4, '#33302e'], ['raya', 0.28, 3.4, '#f0ce24'], ['raya', -0.1, 2.6, '#3a3430'], ['raya', -0.52, 5, '#d85a50'], ['raya', -0.95, 2, '#f1d9b8']], cola: ['recta', 9, '#e9b93a'], dorsal: [[[0.24, 0], [0.3, 4.5], [0.95, 4.5], [0.98, 0]]], anal: [[[0.5, 0], [0.56, 4], [0.95, 4], [0.98, 0]]], aletas: ['#b8553c', '#5fb0d8'], pect: [11, 0.6, '#6fb0d0'],
    nado: [11, 0.7, 8], plata: 0.15, timido: 1.2, vida: [{ donde: 'arrecife', modo: 'nube', prob: 0.95, n: [10, 26], r: [1.4, 2.6], alto: [0.2, 0.8], noche: -1 }] },
  vieja: { nombre: 'vieja mexicana', cient: 'Bodianus diplotaenia', talla: [0.35, 0.65], lomo: [2, 11, 16, 17, 15.5, 13, 8.5, 5.5], panza: [2, 7, 11, 13.5, 14, 12.5, 8, 5.5], grueso: 0.44, cola0: -29,
    color: ['#6d8f86', '#9fae92', '#c7a79a'], pinta: [['delante', 24, 'rgba(178,92,104,.7)', 12], ['barra', 6, 3.4, '#e9cf3a', -0.3, 1], ['escamas', 'rgba(70,60,70,.35)'], ['velo', 40, 9, 'rgba(120,150,150,.6)']], cola: ['luna', 17, '#5f8f92'], dorsal: [[[0.24, 0], [0.32, 5], [0.7, 5], [0.88, 9], [0.95, 3], [0.98, 0]]], anal: [[[0.55, 0], [0.62, 5], [0.86, 9], [0.95, 0]]], atras: 1.1, aletas: ['#6f9a96', '#c06a72'], pect: [13, 0.6, '#c8a070'],
    nado: [5, 0.5, 6.5], plata: 0.15, timido: 1.6, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.272, n: [1, 2], r: [3, 6], alto: [0.5, 1], vel: 0.45, noche: -1 }] },
  viejaHembra: { alias: 'vieja', talla: [0.22, 0.34], lomo: [1.4, 7, 11, 14, 14, 12, 8, 5], panza: [1.4, 6, 10, 13, 13.5, 11.5, 7.5, 5], grueso: 0.44, cola0: -32,
    color: ['#b8584a', '#d6806a', '#eebfa0'], pinta: [['raya', 0.5, 1.8, '#5a2c2c', -34, 40], ['raya', 0.05, 1.8, '#5a2c2c', -34, 34], ['detras', -20, 'rgba(236,196,60,.85)', 12]], cola: ['recta', 11, '#ebc53c'], dorsal: [[[0.24, 0], [0.32, 5], [0.9, 6], [0.97, 0]]], anal: [[[0.55, 0], [0.62, 5], [0.9, 6], [0.97, 0]]], aletas: ['#d8906a'], pect: [12, 0.6],
    nado: [6, 0.5, 6.5], plata: 0.15, timido: 1.5, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.408, n: [1, 3], r: [2, 5], alto: [0.4, 0.8], vel: 0.4, noche: -1 }] },
  loro: { nombre: 'loro barba azul', cient: 'Scarus ghobban', talla: [0.4, 0.7], lomo: [2.4, 9, 13, 16, 16.5, 14, 8.5, 5], panza: [2.4, 8, 12, 15, 16, 13.5, 8, 5], grueso: 0.46, cola0: -31,
    color: ['#c98a4a', '#e0b06a', '#7ec4c2'], pinta: [['escamas', 'rgba(52,150,190,.75)'], ['delante', 34, 'rgba(226,150,110,.6)', 10], ['banda', [[46, -0.3], [38, -0.45], [31, -0.35]], 1.4, '#2f9fb8'], ['banda', [[42, 0.25], [35, 0.3], [28, 0.2]], 1, '#2f9fb8'], ['pico', '#8fc4b8']], cola: ['luna', 16, '#e39a5a', '#2f8fc0'], dorsal: [[[0.22, 0], [0.28, 5], [0.95, 5], [0.98, 0]]], anal: [[[0.56, 0], [0.62, 4.5], [0.95, 4.5], [0.98, 0]]], aletas: ['#e0985a', '#2f8fc0'], pect: [13, 0.7, '#e8b070'],
    nado: [5, 0.45, 6.5], plata: 0.2, timido: 2.2, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.374, n: [1, 4], r: [4, 8], alto: [0.5, 1], vel: 0.5, noche: -1 }] },
  loroJorobado: { nombre: 'loro jorobado', cient: 'Scarus perrico', talla: [0.5, 0.78], lomo: [6, 16.5, 19, 19, 17.5, 14.5, 9, 5.5], panza: [3, 9, 13, 16, 16.5, 14, 8.5, 5.5], grueso: 0.46, cola0: -32,
    color: ['#2f7e80', '#4a9c92', '#77b8a4'], pinta: [['escamas', 'rgba(20,70,84,.5)'], ['velo', 42, 10, 'rgba(150,196,150,.5)'], ['banda', [[44, -0.35], [36, -0.4], [28, -0.25]], 1, '#1f6a86'], ['pico', '#5fb0a4']], cola: ['redonda', 15, '#3a8a90', '#246a86'], dorsal: [[[0.24, 0], [0.3, 5], [0.95, 5], [0.98, 0]]], anal: [[[0.56, 0], [0.62, 4.5], [0.95, 4.5], [0.98, 0]]], aletas: ['#3f8f94', '#255f80'], pect: [13, 0.7, '#6fb6a6'],
    nado: [4.5, 0.4, 6.5], plata: 0.2, timido: 2.2, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.153, n: [1, 3], r: [5, 9], alto: [0.6, 1.1], vel: 0.5, noche: -1 }] },

  // ── Discos de colores ──
  angel: { nombre: 'ángel rey', cient: 'Holacanthus passer', talla: [0.2, 0.34], lomo: [2, 11, 18, 23.5, 24, 20, 12, 4.4], panza: [2, 9, 16, 21.5, 23, 19.5, 11.5, 4.4], grueso: 0.2, cola0: -31,
    color: ['#16245c', '#1c3480', '#24449c'], pinta: [['delante', 24, 'rgba(120,104,52,.65)', 14], ['escamas', 'rgba(70,130,235,.45)'], ['barra', 14, 3.4, '#f3f3ea', -0.55, 0.92], ['banda', [[45, 0.0], [38, 0.35], [34, 0.85]], 0.7, '#3f86e8']], cola: ['recta', 13, '#f0a41c'], dorsal: [[[0.22, 0], [0.32, 5], [0.6, 8], [0.86, 15], [0.94, 8], [0.98, 0]]], anal: [[[0.42, 0], [0.5, 6], [0.84, 15], [0.93, 8], [0.97, 0]]], atras: 0.95, aletas: ['#182c70', '#4b98f0'], pect: [13, 0.45, '#f0a81e'],
    nado: [6, 0.5, 6.5], plata: 0.12, timido: 1.8, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.646, n: [1, 3], r: [2.4, 5], alto: [0.5, 1.1], vel: 0.32, noche: -1 }] },
  angelCortes: { nombre: 'ángel de Cortés', cient: 'Pomacanthus zonipectus', talla: [0.28, 0.45], lomo: [2, 11, 19, 25, 25.5, 21, 12, 4.4], panza: [2, 9, 16, 22.5, 24, 20, 11.5, 4.4], grueso: 0.2, cola0: -30,
    color: ['#6e7c84', '#8e9ca2', '#7e8c94'], pinta: [['escamas', 'rgba(50,62,72,.45)'], ['barra', 24, 6, '#e6bd22', -0.85, 0.95], ['barra', 17, 5.5, '#20262c', -0.95, 0.98], ['barra', 11.5, 3, '#e2c03a', -0.8, 0.95], ['delante', 33, 'rgba(38,52,66,.85)', 8], ['velo', -22, 12, 'rgba(230,200,90,.35)']], cola: ['recta', 13, '#d6b444'], dorsal: [[[0.22, 0], [0.32, 5], [0.62, 8], [0.85, 16], [0.93, 7], [0.98, 0]]], anal: [[[0.42, 0], [0.5, 6], [0.84, 15], [0.92, 7], [0.97, 0]]], atras: 0.95, aletas: ['#56646e', '#7fb4e0'], pect: [12, 0.45, '#d8c060'],
    nado: [5.5, 0.5, 6.5], plata: 0.12, timido: 1.8, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.272, n: [1, 2], r: [3, 5], alto: [0.5, 1.1], vel: 0.3, noche: -1 }] },
  idolo: { nombre: 'ídolo moro', cient: 'Zanclus cornutus', talla: [0.15, 0.21], lomo: [1.6, 6, 16, 26, 27, 21, 10, 3.6], panza: [1.6, 4.5, 13, 23, 25, 20, 9.5, 3.6], grueso: 0.18, cola0: -32,
    color: ['#f2efe0', '#f6f3e4', '#f7f1d6'], pinta: [['velo', -2, 12, 'rgba(240,204,48,.85)'], ['barra', 24, 11, '#17191d'], ['barra', -17, 9, '#17191d'], ['barra', -22.6, 1.2, '#eef0ec'], ['mancha', 43, 0.35, 1.8, '#e98a2a']], cola: ['recta', 11, '#17191d', '#f4f4ee'], dorsal: [[[0.24, 0], [0.32, 12], [0.4, 44], [0.46, 16], [0.7, 8], [0.95, 2], [0.98, 0]]], anal: [[[0.44, 0], [0.55, 15], [0.75, 7], [0.96, 1.5], [0.99, 0]]], aletas: ['#f1edda'], atras: 0.75, pect: [10, 0.45, '#e8e2c8'],
    nado: [7.5, 0.5, 6.5], plata: 0.12, timido: 1.8, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.442, n: [2, 4], r: [2.5, 5.5], alto: [0.5, 1.2], vel: 0.4, noche: -1 }] },
  barbero: { nombre: 'mariposa barbero', cient: 'Johnrandallia nigrirostris', talla: [0.13, 0.19], lomo: [1.6, 8, 15, 21, 22, 18, 10, 4], panza: [1.6, 6.5, 12, 18.5, 20, 16, 9, 4], grueso: 0.18, cola0: -32,
    color: ['#c9b24a', '#e6d98e', '#f0eac4'], pinta: [['encima', [[14, 0.92], [0, 0.72], [-20, 0.45], [-34, 0.3]], '#24241f'], ['mancha', 48.5, 0, 5.5, '#1d1d1b'], ['barra', 36, 3.6, '#1d1d1b', 0.1, 1.1, 6], ['escamas', 'rgba(150,120,30,.25)']], cola: ['recta', 11, '#ecd23a'], dorsal: [[[0.24, 0], [0.34, 7], [0.6, 7], [0.86, 8], [0.98, 0]]], anal: [[[0.52, 0], [0.62, 7], [0.86, 8], [0.97, 0]]], aletas: ['#e4c93c'], pect: [11, 0.45, '#ead98a'],
    nado: [8, 0.55, 7], plata: 0.2, timido: 1.4, vida: [{ donde: 'arrecife', modo: 'nube', prob: 0.442, n: [4, 14], r: [1, 2], alto: [0.6, 1.4], noche: -1 }] },
  mariposa: { nombre: 'mariposa muñeca', cient: 'Chaetodon humeralis', talla: [0.12, 0.18], lomo: [1.6, 10, 17, 22.5, 23, 19, 11, 4], panza: [1.6, 7.5, 14, 20, 21.5, 17.5, 10, 4], grueso: 0.18, cola0: -31,
    color: ['#d8d2ac', '#ecead6', '#f3f0df'], pinta: [['barra', 34, 3.6, '#1d1f21'], ['barra', 16, 4, 'rgba(40,40,36,.9)', -0.8, 1], ['barra', -20, 4.4, 'rgba(40,40,36,.9)'], ['velo', 6, 10, 'rgba(230,206,120,.35)'], ['escamas', 'rgba(120,110,70,.28)']], cola: ['recta', 11, '#e9e2c0', '#2a2a28'], dorsal: [[[0.24, 0], [0.34, 6], [0.62, 6], [0.86, 8], [0.98, 0]]], anal: [[[0.52, 0], [0.62, 7], [0.86, 8], [0.97, 0]]], aletas: ['#dccf8e'], pect: [10, 0.45, '#ece4c0'],
    nado: [8.5, 0.55, 7], plata: 0.2, timido: 1.5, vida: [{ donde: 'arrecife', modo: 'pareja', prob: 0.85, n: [2, 2], r: [1.6, 3.4], alto: [0.35, 0.8], vel: 0.3, noche: -1 }] },
  mariposaHocico: { nombre: 'mariposa hocicona', cient: 'Forcipiger flavissimus', talla: [0.14, 0.2], lomo: [0.7, 0.9, 1.5, 15, 20, 17.5, 10, 3.6], panza: [0.7, 1, 1.6, 12, 18, 16, 9, 3.6], grueso: 0.2, cola0: -34,
    color: ['#e8bd14', '#f4d322', '#f5df5a'], pinta: [['encima', [[50, 0.0], [40, 0.05], [24, 0.0], [16, 0.25], [15, 1.3], [50, 1.3]], '#23211f'], ['barra', -29, 2, 'rgba(230,236,240,.9)']], cola: ['recta', 10, '#e6e4d8'], dorsal: [[[0.28, 0], [0.4, 9], [0.62, 7], [0.86, 7], [0.98, 0]]], anal: [[[0.5, 0], [0.62, 8], [0.86, 7], [0.97, 0]]], aletas: ['#f0cc1c', '#6fb8e0'], pect: [10, 0.45, '#f2d640'], xojo: 0.21, ojo: [1.8, '#2b2622'],
    nado: [8.5, 0.5, 7], plata: 0.12, timido: 1.4, vida: [{ donde: 'arrecife', modo: 'pareja', prob: 0.34, n: [1, 2], r: [1.4, 3], alto: [0.4, 0.8], vel: 0.28, noche: -1 }] },

  // ── Meros y cabrillas ──
  cabrilla: { nombre: 'cabrilla sardinera', cient: 'Mycteroperca rosacea', talla: [0.45, 0.85], lomo: [1.4, 6, 10, 13, 13.5, 11.5, 7.5, 5], panza: [1.8, 6, 9.5, 12, 13, 11, 7, 5], grueso: 0.56, cola0: -34,
    color: ['#6a5442', '#957c62', '#b8a488'], pinta: [['lunares', 420, 0.22, 0.5, 'rgba(178,92,52,.75)'], ['nubes', 16, 2.4, 5, 'rgba(58,44,34,.16)'], ['nubes', 12, 1.6, 3.4, 'rgba(214,200,176,.16)']], cola: ['recta', 13, '#6d5846', '#d8ccb4'], dorsal: [[[0.24, 0], [0.32, 6], [0.58, 4.5], [0.74, 7], [0.9, 5], [0.96, 0]]], anal: [[[0.64, 0], [0.74, 7], [0.88, 4], [0.93, 0]]], aletas: ['#6b5644', '#cfc2a8'], pect: [12, 0.5, '#8d745c'],
    nado: [3.6, 0.6, 6.5], plata: 0.08, timido: 1.4, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.374, n: [1, 2], r: [2, 4.5], alto: [0.35, 0.8], vel: 0.25 }] },
  cabrillaDorada: { alias: 'cabrilla', talla: [0.45, 0.7], de: 'cabrilla', color: ['#d99a1c', '#efbc30', '#f4d46a'], pinta: [['nubes', 8, 1.5, 3.5, 'rgba(40,30,20,.7)'], ['velo', 20, 18, 'rgba(250,220,110,.35)']], cola: ['recta', 13, '#e6ae28'], aletas: ['#e2aa26'], pect: [12, 0.5, '#efc24a'],
    vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.034, n: [1, 1], r: [2, 4], alto: [0.4, 0.8], vel: 0.25 }] },
  mero: { nombre: 'baya', cient: 'Mycteroperca jordani', talla: [0.95, 1.5], lomo: [1.6, 6.5, 10.5, 13.5, 14, 12, 7.5, 5], panza: [2, 6.5, 10, 13, 13.5, 11.5, 7, 5], grueso: 0.62, cola0: -35,
    color: ['#4f5148', '#757668', '#96978a'], pinta: [['nubes', 22, 2, 4.6, 'rgba(38,38,32,.18)'], ['nubes', 12, 1.6, 3.4, 'rgba(178,178,160,.14)'], ['banda', [[34, 0.1], [28, -0.2], [24, -0.4]], 0.9, 'rgba(30,30,26,.6)']], cola: ['recta', 12, '#4b4d44'], dorsal: [[[0.24, 0], [0.32, 5.5], [0.58, 4], [0.74, 6.5], [0.9, 5], [0.96, 0]]], anal: [[[0.64, 0], [0.74, 6.5], [0.88, 4], [0.93, 0]]], aletas: ['#4c4e45'], pect: [11, 0.5],
    nado: [2.6, 0.55, 6.5], plata: 0.08, timido: 1.5, vida: [{ donde: 'pared', modo: 'ronda', prob: 0.05, n: [1, 1], r: [4, 8], alto: [0.8, 1.6], vel: 0.25 }] },
  cabrillaPiedrera: { nombre: 'cabrilla piedrera', cient: 'Epinephelus labriformis', talla: [0.25, 0.42], lomo: [1.4, 7, 11.5, 14.5, 15, 12.5, 7.5, 4.6], panza: [1.8, 6.5, 10, 13, 13.5, 11.5, 7, 4.6], grueso: 0.54, cola0: -33,
    color: ['#6e4a34', '#93663f', '#b08a62'], pinta: [['lunares', 60, 0.5, 1.1, 'rgba(236,228,206,.8)'], ['mancha', -30, 0.75, 3, '#2a1c16'], ['nubes', 10, 2, 4, 'rgba(60,36,24,.18)']], cola: ['redonda', 12, '#8a5a38'], dorsal: [[[0.24, 0], [0.32, 6.5], [0.58, 5], [0.76, 7.5], [0.92, 4], [0.97, 0]]], anal: [[[0.64, 0], [0.74, 7], [0.9, 4], [0.95, 0]]], aletas: ['#80512f', '#d8b088'], pect: [13, 0.55, '#b07a4a'],
    nado: [4, 0.5, 6.5], plata: 0.08, timido: 1.2, vida: [{ donde: 'arrecife', modo: 'posado', prob: 0.4, n: [1, 1], r: [0.1, 1.5], alto: [0.06, 0.12] }] },

  // ── Los de noche, los quietos y los raros ──
  candil: { nombre: 'candil panámico', cient: 'Myripristis leiognathus', talla: [0.13, 0.19], lomo: [2, 9, 14.5, 18, 18, 14, 7, 2.6], panza: [2, 8.5, 13.5, 16.5, 16.5, 13, 6.5, 2.6], grueso: 0.42, cola0: -30,
    color: ['#a82420', '#cc3d32', '#e79a8a'], pinta: [['escamas', 'rgba(250,200,190,.5)'], ['raya', -0.4, 1.2, 'rgba(250,210,200,.5)'], ['brillo']], cola: ['horquilla', 14, '#d0382e'], dorsal: [[[0.26, 0], [0.33, 7], [0.56, 2], [0.62, 8], [0.74, 3], [0.84, 0]]], anal: [[[0.62, 0], [0.7, 8], [0.84, 2], [0.9, 0]]], aletas: ['#d2443a', '#f2dcd4'], pect: [11, 0.4], ojo: [4.2, '#7a1814'],
    nado: [7, 0.8, 7], plata: 0.35, timido: 1.6, vida: [{ donde: 'canto', modo: 'abrigo', prob: 0.4, n: [6, 18], r: [0.7, 1.4], alto: [0.2, 0.7], noche: 1 }] },
  cardenal: { nombre: 'cardenal de Cortés', cient: 'Apogon retrosella', talla: [0.06, 0.1], lomo: [1.8, 8, 12.5, 15, 14.5, 11, 7, 4.4], panza: [1.8, 7.5, 11.5, 14, 13.5, 10.5, 6.5, 4.4], grueso: 0.46, cola0: -29,
    color: ['#cc4a3c', '#e4705c', '#f2a890'], pinta: [['barra', -5, 3, 'rgba(36,20,20,.85)', -0.4, 1], ['mancha', -25, 0.1, 2.2, '#241414'], ['raya', 0.1, 0.9, 'rgba(60,24,24,.6)', 34, 48]], cola: ['horquilla', 11, '#e6806a'], dorsal: [[[0.28, 0], [0.34, 7], [0.46, 0]], [[0.52, 0], [0.58, 9], [0.74, 0]]], anal: [[[0.54, 0], [0.6, 8], [0.76, 0]]], aletas: ['#ea8a74'], pect: [11, 0.4], ojo: [4, '#d8dce0'],
    nado: [9, 0.8, 7], plata: 0.2, timido: 1.2, vida: [{ donde: 'canto', modo: 'abrigo', prob: 0.35, n: [10, 26], r: [0.5, 1], alto: [0.15, 0.5], noche: 1 }] },
  halcon: { nombre: 'halcón de coral', cient: 'Cirrhitichthys oxycephalus', talla: [0.06, 0.09], lomo: [0.8, 7, 12, 14.5, 13.5, 11, 7, 4.4], panza: [1, 5.5, 8.5, 10, 10.5, 9, 6, 4.4], grueso: 0.6, cola0: -32,
    color: ['#d8c6b8', '#ecdfd2', '#f4ece4'], pinta: [['nubes', 26, 1.6, 3, 'rgba(176,52,40,.8)'], ['lunares', 60, 0.4, 0.9, 'rgba(150,40,34,.85)']], cola: ['recta', 10, '#e8d2c2'], dorsal: [[[0.26, 0], [0.32, 7], [0.6, 5.5], [0.66, 9], [0.86, 5], [0.93, 0]]], anal: [[[0.62, 0], [0.68, 7], [0.82, 3], [0.88, 0]]], aletas: ['#e2bfae'], pect: [14, 0.75, '#ecd0c0'], ojo: [2.8, '#d89a5a'],
    nado: [2, 0.15, 6], plata: 0.05, timido: 0.5, vida: [{ donde: 'arrecife', modo: 'posado', prob: 0.6, n: [1, 2], r: [0.2, 3], alto: [0.03, 0.05] }] },
  halconGigante: { nombre: 'mero chino', cient: 'Cirrhitus rivulatus', talla: [0.3, 0.5], lomo: [2.4, 9, 14.5, 17.5, 16.5, 13.5, 8.5, 5.4], panza: [2.4, 8, 12, 14, 14, 12, 8, 5.4], grueso: 0.6, cola0: -32,
    color: ['#6e6e48', '#8f8d5e', '#a6a27a'], pinta: [['barra', 14, 5, 'rgba(48,46,30,.4)'], ['barra', -1, 5, 'rgba(48,46,30,.4)'], ['barra', -16, 5, 'rgba(48,46,30,.4)'], ['garabatos', 46, 1.7, '#4a3418'], ['garabatos', 46, 0.8, '#7db4d2'], ['rayosOjo', 7, '#c07a30']], cola: ['redonda', 13, '#7c7a50'], dorsal: [[[0.24, 0], [0.31, 6], [0.6, 5], [0.7, 8], [0.88, 5], [0.94, 0]]], anal: [[[0.62, 0], [0.7, 7], [0.84, 4], [0.9, 0]]], aletas: ['#7f7d52'], pect: [14, 0.75, '#9a8c54'],
    nado: [2, 0.15, 6], plata: 0.05, timido: 0.8, vida: [{ donde: 'arrecife', modo: 'posado', prob: 0.14, n: [1, 1], r: [0.2, 2], alto: [0.1, 0.16] }] },
  escorpion: { nombre: 'escorpión roquero', cient: 'Scorpaena mystes', talla: [0.22, 0.36], lomo: [3, 10, 15, 17, 15, 12, 7.5, 4.4], panza: [3, 7.5, 9, 9.5, 9.5, 8.5, 6, 4.4], grueso: 0.95, cola0: -32,
    color: ['#7a4c3a', '#8f6450', '#a88a70'], pinta: [['nubes', 40, 1.6, 4, 'rgba(54,34,26,.3)'], ['nubes', 34, 1, 2.6, 'rgba(190,120,96,.3)'], ['nubes', 26, 0.8, 1.8, 'rgba(214,196,168,.3)'], ['lunares', 90, 0.3, 0.7, 'rgba(40,24,20,.7)']], cola: ['redonda', 11, '#8a5a46'], dorsal: [[[0.24, 1], [0.28, 7], [0.32, 4.5], [0.36, 8], [0.4, 5], [0.44, 8], [0.48, 4.5], [0.52, 7], [0.56, 3], [0.66, 8], [0.84, 4], [0.92, 0]]], anal: [[[0.62, 0], [0.7, 7], [0.82, 3], [0.88, 0]]], aletas: ['#7e4e3c', '#c09070'], pect: [17, 0.95, '#96604a'], ojo: [2, '#c88a50'],
    nado: [1, 0.05, 6], plata: 0.02, timido: 0.3, vida: [{ donde: 'arrecife', modo: 'posado', prob: 0.16, n: [1, 1], r: [0.2, 2], alto: [0.05, 0.08] }] },
  gobio: { nombre: 'gobio bonito', cient: 'Lythrypnus dalli', talla: [0.035, 0.05], lomo: [2, 6, 8, 8.5, 8, 7, 5.5, 4.5], panza: [2, 5.5, 7, 7.5, 7.5, 6.5, 5, 4.5], grueso: 0.7, cola0: -34,
    color: ['#e0381c', '#f04e22', '#f2703c'], pinta: [[33, 1.4], [27, 1.2], [19, 1.4], [10, 1.4], [0, 1.2]].map(([x, w]) => ['barra', x, w + 0.8, '#1a2a90']).concat([[33, 1.4], [27, 1.2], [19, 1.4], [10, 1.4], [0, 1.2]].map(([x, w]) => ['barra', x, w, '#3fa4ff'])), cola: ['redonda', 9, '#f0582a'], dorsal: [[[0.26, 0], [0.32, 11], [0.44, 4], [0.48, 1]], [[0.5, 1], [0.58, 8], [0.88, 6], [0.95, 0]]], anal: [[[0.56, 0], [0.64, 6], [0.9, 5], [0.95, 0]]], aletas: ['#f0582a'], pect: [15, 0.7, '#f28050'],
    nado: [2, 0.2, 6], plata: 0.05, timido: 0.5, vida: [{ donde: 'canto', modo: 'posado', prob: 0.4, n: [2, 6], r: [0.1, 0.8], alto: [0.02, 0.03] }] },
  botete: { nombre: 'botete aletas punteadas', cient: 'Arothron meleagris', talla: [0.22, 0.36], lomo: [3, 11, 16, 18.5, 18.5, 15.5, 9.5, 6], panza: [3, 10, 16, 20.5, 21.5, 17.5, 9.5, 6], grueso: 0.78, cola0: -33,
    color: ['#1d1a22', '#29252f', '#332e38'], pinta: [['lunares', 420, 0.45, 0.75, '#eeeadd']], cola: ['redonda', 11, '#2a2630'], dorsal: [[[0.74, 0], [0.8, 10], [0.88, 8], [0.9, 0]]], anal: [[[0.76, 0], [0.82, 9], [0.9, 7], [0.92, 0]]], aletas: ['#3a3540'], pect: [10, 0.8, '#4a4552'], ojo: [2.4, '#d8a040'], xojo: 0.17,
    nado: [5, 0.18, 6], plata: 0.05, timido: 1, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.34, n: [1, 1], r: [1.5, 3.5], alto: [0.3, 0.7], vel: 0.2, noche: -1 }] },
  boteteDorado: { alias: 'botete', de: 'botete', color: ['#e6b414', '#f4cf24', '#f6dc58'], pinta: [['nubes', 7, 1, 2.5, 'rgba(24,20,20,.85)']], cola: ['redonda', 11, '#f0c81e'], aletas: ['#eec41c'], pect: [10, 0.8, '#f2d048'],
    vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.085, n: [1, 1], r: [1.5, 3], alto: [0.3, 0.7], vel: 0.2, noche: -1 }] },
  boteteBonito: { nombre: 'botete bonito', cient: 'Canthigaster punctatissima', talla: [0.06, 0.09], lomo: [1.6, 7, 12, 16, 16.5, 13, 8, 5], panza: [1.6, 7, 12, 17, 18, 14, 8, 5], grueso: 0.62, cola0: -32,
    color: ['#7d3c22', '#9c5230', '#b8744c'], pinta: [['lunares', 330, 0.55, 0.85, '#f2ece0']], cola: ['recta', 11, '#d08850'], dorsal: [[[0.72, 0], [0.78, 9], [0.86, 6], [0.88, 0]]], anal: [[[0.76, 0], [0.82, 8], [0.88, 0]]], aletas: ['#c98a5a'], pect: [10, 0.8, '#d8a078'], ojo: [3, '#e07a3a'],
    nado: [7, 0.2, 6], plata: 0.05, timido: 0.9, vida: [{ donde: 'arrecife', modo: 'pareja', prob: 0.595, n: [1, 2], r: [0.5, 1.2], alto: [0.2, 0.4], vel: 0.12, noche: -1 }] },
  pezErizo: { nombre: 'pez erizo mapache', cient: 'Diodon holocanthus', talla: [0.2, 0.36], lomo: [3.4, 11, 15.5, 16.5, 16, 13, 8, 5], panza: [3.4, 10, 15, 18, 18.5, 14, 7.5, 5], grueso: 0.95, cola0: -36,
    color: ['#8a7450', '#b8a27a', '#ece6d6'], pinta: [['barra', 33, 5, 'rgba(66,48,30,.85)', 0.0, 1.1], ['mancha', 14, 0.8, 5, 'rgba(66,48,30,.8)'], ['mancha', -6, 0.85, 5.5, 'rgba(66,48,30,.8)'], ['mancha', 16, -0.05, 3, 'rgba(66,48,30,.7)'], ['lunares', 70, 0.4, 0.8, 'rgba(50,36,22,.8)', -34, 40, -0.2, 1], ['puas', 170, 2.6, 'rgba(246,238,214,.95)']], cola: ['redonda', 9, '#cdb98c'], dorsal: [[[0.76, 0], [0.82, 9], [0.9, 7], [0.93, 0]]], anal: [[[0.78, 0], [0.84, 8], [0.92, 0]]], aletas: ['#c8b488'], pect: [10, 0.85, '#d0bd92'], ojo: [4, '#d8b04a'],
    nado: [4, 0.15, 6], plata: 0.05, timido: 1, vida: [{ donde: 'canto', modo: 'ronda', prob: 0.16, n: [1, 1], r: [1, 2.4], alto: [0.25, 0.5], vel: 0.15, noche: 1 }] },
  cofre: { nombre: 'pez cofre moteado', cient: 'Ostracion meleagris', talla: [0.12, 0.18], lomo: [3, 9, 13, 14, 14, 13.5, 9, 4], panza: [3, 9, 13, 14, 14, 13.5, 9, 4], grueso: 0.85, cola0: -30,
    color: ['#26231f', '#2b58b4', '#3468c0'], pinta: [['encima', [[50, 0.3], [20, 0.4], [-34, 0.4]], '#2a2622'], ['lunares', 90, 0.5, 0.8, '#f3efe2', -30, 44, 0.45, 1], ['lunares', 60, 0.7, 1.2, '#f0b428', -30, 40, -0.9, 0.35], ['raya', 0.42, 1.2, '#f0b428', -30, 30]], cola: ['redonda', 9, '#2c5ab4', '#f0b428'], dorsal: [[[0.78, 0], [0.84, 9], [0.92, 7], [0.95, 0]]], anal: [[[0.8, 0], [0.86, 9], [0.94, 0]]], aletas: ['#4a74c0'], pect: [9, 0.8, '#5a84cc'], ojo: [2.8, '#e8a83a'],
    nado: [9, 0.06, 5], plata: 0.05, timido: 0.9, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.476, n: [1, 2], r: [0.7, 1.8], alto: [0.25, 0.5], vel: 0.14, noche: -1 }] },
  cochi: { nombre: 'cochito', cient: 'Balistes polylepis', talla: [0.4, 0.7], lomo: [1.8, 7, 12.5, 18.5, 20.5, 16.5, 8, 4], panza: [1.8, 8, 14, 20, 21.5, 16.5, 8, 4], grueso: 0.3, cola0: -31,
    color: ['#5e6a6c', '#85918f', '#9aa39c'], pinta: [['escamas', 'rgba(40,50,54,.4)'], ['nubes', 14, 2, 4, 'rgba(60,70,72,.12)'], ['garabatos', 8, 0.6, 'rgba(110,170,190,.7)', 30, 48]], cola: ['luna', 15, '#66726f'], dorsal: [[[0.32, 0], [0.36, 9], [0.44, 3], [0.46, 0]], [[0.56, 1], [0.62, 14], [0.8, 5], [0.95, 2], [0.98, 0]]], anal: [[[0.58, 1], [0.65, 13], [0.82, 5], [0.95, 2], [0.98, 0]]], aletas: ['#5d6a6b'], pect: [8, 0.6], xojo: 0.26, fojo: 0.55, ojo: [1.7, '#c8b070'],
    nado: [4.5, 0.25, 6], plata: 0.1, timido: 1.8, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.238, n: [1, 2], r: [3, 6], alto: [0.6, 1.3], vel: 0.35, noche: -1 }] },
  cochiNaranja: { nombre: 'cochito naranja', cient: 'Sufflamen verres', talla: [0.25, 0.38], lomo: [1.8, 7, 12.5, 18.5, 20, 16, 8, 4], panza: [1.8, 8, 14, 20, 21, 16, 8, 4], grueso: 0.3, cola0: -32,
    color: ['#4c3a28', '#6e5434', '#a9742e'], pinta: [['velo', -4, 15, 'rgba(224,138,36,.75)'], ['escamas', 'rgba(36,26,16,.4)'], ['banda', [[46, -0.25], [36, -0.45], [24, -0.5]], 1, '#e6a43a'], ['banda', [[34, 0.35], [26, -0.1], [22, -0.4]], 0.8, '#6fb8dc']], cola: ['recta', 13, '#5e4630', '#e8d8b0'], dorsal: [[[0.32, 0], [0.36, 9], [0.44, 3], [0.46, 0]], [[0.56, 1], [0.62, 10], [0.92, 5], [0.97, 0]]], anal: [[[0.58, 1], [0.65, 10], [0.92, 5], [0.97, 0]]], aletas: ['#a08450'], pect: [8, 0.6], xojo: 0.26, fojo: 0.55, ojo: [2, '#d8a858'],
    nado: [5, 0.25, 6], plata: 0.08, timido: 1.5, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.408, n: [1, 1], r: [1.4, 3], alto: [0.35, 0.7], vel: 0.25, noche: -1 }] },
  trompeta: { nombre: 'trompeta china', cient: 'Aulostomus chinensis', talla: [0.45, 0.7], lomo: [0.9, 1.6, 2, 3, 4.2, 4.4, 3.2, 1.5], panza: [1, 2, 2.4, 3, 4, 4.2, 3, 1.5], grueso: 0.6, cola0: -44,
    color: ['#dca818', '#f0c628', '#f4d660'], pinta: [['raya', 0.3, 0.5, 'rgba(150,100,10,.5)'], ['mancha', -44, 0.4, 0.6, '#2a2010']], cola: ['redonda', 3.6, '#e8bc20'], dorsal: [[[0.45, 0], [0.46, 2.4], [0.48, 0.4], [0.52, 2.4], [0.54, 0.4], [0.58, 2.4], [0.6, 0.4], [0.64, 2.4], [0.66, 0]], [[0.8, 0], [0.84, 5], [0.92, 1], [0.94, 0]]], anal: [[[0.8, 0], [0.84, 5], [0.92, 1], [0.94, 0]]], aletas: ['#eac030'], pect: [3, 0.5], xojo: 0.24, ojo: [1, '#c8802a'],
    nado: [3, 0.12, 5], plata: 0.1, timido: 1.2, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.34, n: [1, 2], r: [1.5, 3], alto: [0.5, 1], vel: 0.14 }] },
  corneta: { nombre: 'corneta pintada', cient: 'Fistularia commersonii', talla: [0.7, 1.15], lomo: [0.5, 0.8, 1, 1.5, 1.7, 1.6, 1.2, 0.5], panza: [0.5, 0.9, 1.1, 1.5, 1.7, 1.6, 1.2, 0.5], grueso: 1.2, cola0: -38,
    color: ['#5a8a82', '#9dbdb2', '#dfe8dc'], pinta: [['raya', 0.5, 0.3, '#3f9fd0'], ['lunares', 60, 0.15, 0.28, '#4fb0e0', -36, 20, 0, 1]], cola: ['horquilla', 3, '#7fa69c'], filamento: 12, dorsal: [[[0.84, 0], [0.88, 3.4], [0.95, 0]]], anal: [[[0.84, 0], [0.88, 3.4], [0.95, 0]]], aletas: ['#8fb0a4'], pect: [2.4, 0.5], xojo: 0.3, ojo: [0.8, '#d8c878'],
    nado: [3.5, 0.5, 8], plata: 0.4, timido: 1.6, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.153, n: [1, 3], r: [3, 6], alto: [0.8, 1.4], vel: 0.3 }] },
  morena: { nombre: 'morena verde panámica', cient: 'Gymnothorax castaneus', talla: [0.8, 1.3], lomo: [1.6, 3.8, 5.6, 6, 5.6, 4.8, 3.2, 0.8], panza: [1.6, 3.4, 4.6, 5, 4.6, 4, 2.6, 0.8], grueso: 0.62, cola0: -49,
    color: ['#4e5a24', '#6c7a34', '#84914e'], pinta: [['lunares', 60, 0.25, 0.5, 'rgba(226,226,170,.55)', -45, 20], ['banda', [[50, -0.25], [45, -0.25], [40, -0.15]], 0.5, '#20240e'], ['mancha', 36, -0.1, 0.7, '#20240e']], cola: ['nada', 1, '#5a6628'], dorsal: [[[0.16, 0], [0.24, 3], [0.8, 3], [1, 0.8]]], anal: [[[0.45, 0], [0.5, 1.8], [1, 0.6]]], aletas: ['#56622a'], pect: null, ojo: [0.8, '#e0d080'], xojo: 0.05, fojo: 0.45,
    nado: [1.6, 1.3, 9], plata: 0.1, timido: 0.6, vida: [{ donde: 'canto', modo: 'grieta', prob: 0.28, n: [1, 1], r: [0, 0.2], alto: [0.2, 0.5] }] },
  morenaCebra: { nombre: 'morena cebra', cient: 'Gymnomuraena zebra', talla: [0.6, 1.0], lomo: [1.8, 3.6, 4.6, 4.8, 4.6, 4.2, 3, 0.8], panza: [1.8, 3.4, 4.4, 4.6, 4.4, 4, 2.8, 0.8], grueso: 0.75, cola0: -49,
    color: ['#5a2e20', '#6e3c2a', '#7e4c36'], pinta: Array.from({ length: 34 }, (_, k) => ['barra', 45 - k * 2.8, 0.75, '#f0e8d4']), cola: ['nada', 1, '#5a2e20'], dorsal: [[[0.7, 0], [0.76, 1], [1, 0.6]]], anal: null, aletas: ['#5a2e20'], pect: null, ojo: [0.7, '#e8dcb0'], xojo: 0.05, fojo: 0.4,
    nado: [1.4, 1.3, 9], plata: 0.1, timido: 0.6, vida: [{ donde: 'canto', modo: 'grieta', prob: 0.12, n: [1, 1], r: [0, 0.2], alto: [0.15, 0.4] }] },
  jardinera: { nombre: 'anguila jardín de Cortés', cient: 'Heteroconger digueti', talla: [0.45, 0.62], lomo: [0.7, 1, 1.1, 1.1, 1.1, 1.1, 1, 0.6], panza: [0.7, 1, 1.1, 1.1, 1.1, 1.1, 1, 0.6], grueso: 1, cola0: -49,
    color: ['#8d8f80', '#b3b4a2', '#cfcfc0'], pinta: [['lunares', 160, 0.2, 0.34, 'rgba(60,58,48,.7)']], cola: ['nada', 1, '#a0a090'], dorsal: [[[0.1, 0], [0.14, 0.7], [1, 0.5]]], anal: null, aletas: ['#c8c8b8'], pect: null, ojo: [0.75, '#f0ecd8'], xojo: 0.035,
    nado: [1.2, 0.3, 4], plata: 0.15, timido: 3.4, vida: [{ donde: 'arena', modo: 'jardin', prob: 0.16, n: [22, 46], r: [2.4, 4.2], alto: [0, 0] }] },

  // ── Tiburones que no hacen nada ──
  puntaBlanca: { nombre: 'tiburón punta blanca de arrecife', cient: 'Triaenodon obesus', talla: [1.2, 1.6], lomo: [1.4, 3.6, 5, 6.2, 6.4, 5.2, 3.2, 1.6], panza: [1.2, 2.6, 3.8, 5, 5.4, 4.4, 2.8, 1.6], grueso: 1.05, cola0: -28,
    color: ['#66706e', '#8b9490', '#dcded4'], pinta: [['branquias', 24, '#4a524f'], ['nubes', 7, 0.6, 1.2, 'rgba(50,56,54,.5)']], cola: ['tiburon', 12, '#737c79', '#f2f2ea'], dorsal: [[[0.42, 0], [0.5, 9.5], [0.54, 2.5], [0.57, 0]], [[0.74, 0], [0.79, 5.5], [0.84, 1], [0.86, 0]]], anal: [[[0.76, 0], [0.82, 5], [0.87, 0]]], aletas: ['#707976', '#f4f4ec'], punta: 1, pect: [15, 1.6, '#7a8380'], ojo: [0.9, '#d8d8a0'], xojo: 0.1,
    nado: [2.4, 1, 6], plata: 0.1, timido: 1.6, vida: [{ donde: 'pared', modo: 'ronda', prob: 0.06, n: [1, 2], r: [9, 16], alto: [0.8, 1.6], vel: 0.7 }, { donde: 'arena', modo: 'posado', prob: 0.02, n: [1, 1], r: [0, 1], alto: [0.10, 0.12] }] },
  tiburonGata: { nombre: 'tiburón gata', cient: 'Ginglymostoma unami', talla: [1.7, 2.4], lomo: [1.6, 4, 5.6, 6.6, 6.6, 5.4, 3.4, 2], panza: [1.4, 3, 4.2, 5.2, 5.4, 4.6, 3, 2], grueso: 1.15, cola0: -22,
    color: ['#7a5c40', '#977654', '#c0a684'], pinta: [['branquias', 27, '#5c4430'], ['nubes', 16, 0.8, 2, 'rgba(90,64,42,.10)']], barbas: '#a88860', cola: ['tiburon', 7, '#836446'], dorsal: [[[0.56, 0], [0.62, 7.5], [0.7, 5], [0.72, 0]], [[0.78, 0], [0.84, 5.5], [0.91, 3.5], [0.92, 0]]], anal: [[[0.84, 0], [0.89, 4.5], [0.95, 0]]], aletas: ['#836446'], pect: [15, 1.45, '#8a6a4a'], ojo: [0.6, '#c8b070'], xojo: 0.09,
    nado: [1.8, 1, 5.5], plata: 0.05, timido: 1.2, vida: [{ donde: 'canto', modo: 'posado', prob: 0.012, n: [1, 1], r: [0, 1.4], alto: [0.13, 0.15] }] },
  ballena: { nombre: 'tiburón ballena', cient: 'Rhincodon typus', talla: [6.5, 8], lomo: [3.4, 5.6, 7, 8.2, 8, 6, 3.6, 2], panza: [2.6, 4.4, 5.6, 6.4, 6.4, 4.8, 3, 2], grueso: 1.3, cola0: -32,
    color: ['#33454f', '#465c66', '#e4e6de'], pinta: [['abajo', -0.35, '#e6e8e0'], ['reja', 'rgba(196,212,214,.75)'], ['branquias', 27, '#22303a']], cola: ['tiburon', 17, '#3a4e58'], dorsal: [[[0.52, 0], [0.62, 9], [0.67, 2], [0.69, 0]], [[0.8, 0], [0.86, 4], [0.9, 0]]], anal: [[[0.82, 0], [0.88, 3.4], [0.92, 0]]], aletas: ['#3c505a'], pect: [17, 1.55, '#42565f'], ojo: [0.45, '#20282c'], xojo: 0.06, fojo: 0,
    nado: [0.9, 0.85, 5], plata: 0.05, timido: 1.5, vida: [] },

  // ── De otros mares: sólo en el Jardín de Coral (sus bancos, en COLECCION de sitios.js; los payasos, en cada anémona) ──
  payaso: { nombre: 'pez payaso', cient: 'Amphiprion ocellaris', mar: 'Indo-Pacífico', talla: [0.07, 0.10], lomo: [2, 9, 14, 17, 18, 15.5, 10, 5], panza: [2, 7, 12, 16, 17.5, 15, 10, 5], grueso: 0.42, cola0: -30,
    color: ['#c4561c', '#dd7430', '#e39450'], pinta: [['barra', 25, 8.5, '#1a1a1a', -1, 1, -1], ['barra', 25, 6, '#ece9e0', -1, 1, -1], ['barra', 1, 9.5, '#1a1a1a', -1, 1, 1], ['barra', 1, 7, '#ece9e0', -1, 1, 1], ['barra', -26, 6.5, '#1a1a1a'], ['barra', -26, 4.2, '#ece9e0']], cola: ['redonda', 13, '#d8702c', '#1a1a1a'],
    dorsal: [[[0.2, 0], [0.3, 6], [0.5, 4.5], [0.62, 4], [0.76, 8], [0.93, 4], [0.97, 0]]], anal: [[[0.62, 0], [0.7, 7], [0.86, 6], [0.95, 0]]], aletas: ['#d8702c', '#1a1a1a'], pect: [15, 0.6, '#d8702c'], ojo: [3, '#c8661e'],
    nado: [11, 1.3, 7], plata: 0.05, timido: 0.7, vida: [] },
  cirujanoAmarillo: { nombre: 'cirujano amarillo', cient: 'Zebrasoma flavescens', mar: 'Hawái', talla: [0.14, 0.20], lomo: [1.2, 5, 11, 21, 25, 22, 12, 3], panza: [1.2, 4.5, 9, 19, 24, 21, 11, 3], grueso: 0.2, cola0: -33,
    color: ['#cda226', '#dcb636', '#e2c65c'], pinta: [['escamas', 'rgba(140,100,10,.12)'], ['mancha', -30, 0, 1.3, '#f2ecd8'], ['velo', 20, 16, 'rgba(236,214,120,.35)']], cola: ['recta', 15, '#d8b030'],
    dorsal: [[[0.22, 0], [0.36, 9], [0.62, 13], [0.86, 14], [0.97, 5]]], anal: [[[0.40, 0], [0.5, 8], [0.7, 12], [0.88, 12], [0.97, 4]]], aletas: ['#d4aa2c'], pect: [13, 0.5, '#e0c050'], ojo: [2.6, '#8a6a1c'], xojo: 0.2, fojo: 0.5,
    nado: [6, 0.8, 7], plata: 0.1, timido: 1.6, vida: [] },
  cromisAzul: { nombre: 'castañeta azul verde', cient: 'Chromis viridis', mar: 'Indo-Pacífico', talla: [0.06, 0.09], lomo: [1.4, 8, 13, 17, 17.5, 14, 8, 3], panza: [1.4, 7, 11.5, 15.5, 16, 13, 7.5, 3], grueso: 0.36, cola0: -28,
    color: ['#5f9c98', '#8cc0b8', '#c2dcd2'], pinta: [['escamas', 'rgba(40,110,110,.2)'], ['brillo']], cola: ['horquilla', 17, '#8abab4'], dorsal: [[[0.24, 0], [0.34, 6], [0.6, 5.5], [0.8, 7], [0.95, 1]]], anal: [[[0.6, 0], [0.7, 7], [0.85, 5], [0.95, 0]]], aletas: ['#86b4ae'], pect: [12, 0.4], ojo: [3.2, '#cfe0d8'],
    nado: [10, 1, 7], plata: 0.45, timido: 1.4, vida: [] },
  anthias: { nombre: 'anthias naranja', cient: 'Pseudanthias squamipinnis', mar: 'Mar Rojo e Índico', talla: [0.07, 0.11], lomo: [1.2, 7, 10.5, 13, 13.5, 11, 6.5, 2.8], panza: [1.2, 5.5, 9, 12, 12.5, 10, 6, 2.8], grueso: 0.4, cola0: -26,
    color: ['#c0603a', '#d88a5c', '#e6b894'], pinta: [['raya', 0.3, 1, 'rgba(150,90,150,.7)', 26, 44], ['velo', -8, 18, 'rgba(230,190,110,.3)']], cola: ['luna', 19, '#cc7a50'], dorsal: [[[0.22, 0], [0.28, 12], [0.33, 6], [0.6, 6], [0.8, 8], [0.95, 1]]], anal: [[[0.6, 0], [0.7, 8], [0.85, 6], [0.95, 0]]], aletas: ['#c87a62'], pect: [12, 0.4, '#dc9a78'], ojo: [2.8, '#b88ab0'],
    nado: [10, 1, 7], plata: 0.25, timido: 1.4, vida: [] },
};

// ── Los planos, los de caparazón y los de aire ──────────────────────────────────────────────────────────────
// Rayas y lenguado: se dibujan vistos desde arriba. `forma` es el dibujo (dibujo_peces.js); largo y ancho en metros, con la cola.
//   vuela   cuánto baten las alas (0…1)     onda   cuánto ondula sólo la orilla, como holán (0…1)
export const PLANOS = {
  manta: { nombre: 'manta gigante', cient: 'Mobula birostris', talla: [1, 1.2], largo: 4.0, ancho: 5.0, alto: 0.42, forma: 'manta', color: ['#1c2228', '#cfd6d8', '#eceeea'], vuela: 1, onda: 0, aleteo: 1.1, timido: 1.6, vida: [] },
  mobula: { nombre: 'móbula de Munk', cient: 'Mobula munkiana', talla: [0.85, 1.1], largo: 1.25, ancho: 1.15, alto: 0.12, forma: 'mobula', color: ['#2c3f52', '#48617a', '#eef0ec'], vuela: 1, onda: 0, aleteo: 2.6, timido: 2.4, vida: [{ donde: 'pared', modo: 'banco', prob: 0.035, n: [12, 26], r: [14, 20], sup: 2.6, vel: 1.2, ancho: 2.4 }] },
  aguila: { nombre: 'raya águila', cient: 'Aetobatus laticeps', talla: [0.9, 1.15], largo: 2.5, ancho: 1.5, alto: 0.2, forma: 'aguila', color: ['#27343f', '#f0f2ea', '#f2f2ec'], vuela: 0.9, onda: 0, aleteo: 1.9, timido: 2.2, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.051, n: [1, 3], r: [9, 16], alto: [1, 1.7], vel: 0.85 }] },
  latigo: { nombre: 'raya látigo', cient: 'Hypanus dipterurus', talla: [0.9, 1.15], largo: 1.7, ancho: 0.95, alto: 0.11, forma: 'latigo', color: ['#6b6350', '#4c4638', '#efeadc'], vuela: 0.1, onda: 1, aleteo: 2.4, timido: 1.8, vida: [{ donde: 'arena', modo: 'posado', prob: 0.05, n: [1, 1], r: [0, 2], alto: [0.03, 0.04] }, { donde: 'arena', modo: 'ronda', prob: 0.035, n: [1, 1], r: [4, 8], alto: [0.25, 0.4], vel: 0.35, amp: 0.05 }] },
  redonda: { nombre: 'raya redonda de arrecife', cient: 'Urobatis concentricus', talla: [0.85, 1.1], largo: 0.52, ancho: 0.32, alto: 0.05, forma: 'redonda', color: ['#a08a62', '#3a3226', '#efe8d6'], vuela: 0, onda: 1, aleteo: 3.4, timido: 1.4, vida: [{ donde: 'arena', modo: 'posado', prob: 0.24, n: [1, 3], r: [0.5, 4], alto: [0.02, 0.03] }] },
  guitarra: { nombre: 'pez guitarra', cient: 'Pseudobatos productus', talla: [0.9, 1.1], largo: 1.05, ancho: 0.40, alto: 0.09, forma: 'guitarra', color: ['#8a7a58', '#6a5c42', '#f0eadb'], vuela: 0, onda: 0.35, aleteo: 2.4, colea: 1, timido: 1.4, vida: [{ donde: 'arena', modo: 'posado', prob: 0.07, n: [1, 2], r: [0, 4], alto: [0.03, 0.04] }] },
  lenguado: { nombre: 'lenguado leopardo', cient: 'Bothus leopardinus', talla: [0.8, 1.2], largo: 0.2, ancho: 0.13, alto: 0.02, forma: 'lenguado', color: ['#b8a47c', '#6a583c', '#f2ecdc'], vuela: 0, onda: 0.6, aleteo: 5, timido: 1, vida: [{ donde: 'arena', modo: 'posado', prob: 0.28, n: [1, 2], r: [0.5, 5], alto: [0.012, 0.016] }] },
};

// Tortugas: una sola malla y tres vestidos. escudo: [fondo, centro, veta]   piel: [piel, orilla de las escamas]   fino: caparazón más angosto atrás
export const TORTUGAS = {
  tortuga: { nombre: 'tortuga prieta', cient: 'Chelonia mydas', talla: [0.8, 1.05], escudo: ['#33382c', '#5a5c3e', '#8a8a5c'], piel: ['#3f4638', '#aeb092'], costillas: 4, fino: 0.30, aleteo: 2.0, timido: 1.2, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.085, n: [1, 1], r: [6, 12], alto: [0.8, 1.5], vel: 0.42 }, { donde: 'pasto', modo: 'ronda', prob: 0.16, n: [1, 2], r: [3, 6], alto: [0.4, 0.7], vel: 0.22 }] },
  carey: { nombre: 'tortuga carey', cient: 'Eretmochelys imbricata', talla: [0.6, 0.85], escudo: ['#4a2814', '#a8651e', '#e8b44a'], piel: ['#5a3a22', '#ead9a0'], costillas: 4, fino: 0.42, sierra: 1, aleteo: 2.3, timido: 1.2, vida: [{ donde: 'arrecife', modo: 'ronda', prob: 0.085, n: [1, 1], r: [4, 9], alto: [0.6, 1.2], vel: 0.38 }] },
  golfina: { nombre: 'tortuga golfina', cient: 'Lepidochelys olivacea', talla: [0.55, 0.7], escudo: ['#4e5440', '#747a5c', '#9aa07c'], piel: ['#6a7058', '#b4b89a'], costillas: 6, fino: 0.12, aleteo: 2.4, timido: 1.4, vida: [{ donde: 'pared', modo: 'ronda', prob: 0.05, n: [1, 1], r: [8, 14], alto: [1.5, 3], vel: 0.45 }] },
};

export const MAMIFEROS = {
  delfin: { nombre: 'delfín nariz de botella', cient: 'Tursiops truncatus' },                                  // delfines.js
  lobo: { nombre: 'lobo marino de California', cient: 'Zalophus californianus', talla: [0.9, 1.15], aleteo: 2.2, colea: 1, timido: -1.6, vida: [] },
};

// ── Los que no son peces ────────────────────────────────────────────────────────────────────────────────────
//   pieza   quién lo arma en invertebrados.js        esc  [chico, grande] contra su tamaño real        max  cuántos caben en escena
//   donde   roca (sobre la piedra viva) · canto (al pie de la piedra) · arena · pasto · agua            prob  por cuadro de 16 × 16 m      n  juntos
export const INVERTEBRADOS = {
  pulpo: { nombre: 'pulpo de Cortés', cient: 'Octopus hubbsorum', donde: 'canto', prob: 0.10, n: [1, 1], esc: [0.8, 1.2], max: 10 },
  langosta: { nombre: 'langosta azul', cient: 'Panulirus inflatus', donde: 'canto', prob: 0.20, n: [1, 4], esc: [0.8, 1.15], max: 24 },
  flecha: { nombre: 'cangrejo flecha', cient: 'Stenorhynchus debilis', donde: 'canto', prob: 0.22, n: [1, 2], esc: [0.8, 1.2], max: 20 },
  ermitano: { nombre: 'cangrejo ermitaño', cient: 'Dardanus sinistripes', donde: 'arena', prob: 0.25, n: [1, 2], esc: [0.7, 1.2], max: 24 },
  caracol: { nombre: 'caracol chino rosa', cient: 'Hexaplex erythrostomus', donde: 'arena', prob: 0.24, n: [1, 3], esc: [0.8, 1.2], max: 30 },
  nacar: { nombre: 'concha nácar', cient: 'Pinctada mazatlanica', donde: 'roca', prob: 0.35, n: [1, 3], esc: [0.7, 1.2], max: 40 },
  estrellaAzul: { nombre: 'estrella azul y oro', cient: 'Phataria unifascialis', donde: 'roca', prob: 0.5, n: [1, 3], esc: [0.8, 1.2], max: 60 },
  estrellaChispas: { nombre: 'estrella chispas de chocolate', cient: 'Nidorellia armata', donde: 'canto', prob: 0.3, n: [1, 2], esc: [0.8, 1.2], max: 40 },
  estrellaCojin: { nombre: 'estrella cojín', cient: 'Pentaceraster cumingi', donde: 'arena', prob: 0.4, n: [1, 4], esc: [0.8, 1.3], max: 60 },
  estrellaSol: { nombre: 'estrella sol del Golfo', cient: 'Heliaster kubiniji', donde: 'roca', prob: 0.16, n: [1, 2], esc: [0.8, 1.2], max: 24 },
  erizo: { nombre: 'erizo de espinas largas', cient: 'Diadema mexicanum', donde: 'canto', prob: 0.55, n: [2, 8], esc: [0.7, 1.15], max: 110 },
  erizoLapiz: { nombre: 'erizo lapicero', cient: 'Eucidaris thouarsii', donde: 'roca', prob: 0.5, n: [1, 3], esc: [0.8, 1.2], max: 60 },
  erizoFlor: { nombre: 'erizo flor', cient: 'Toxopneustes roseus', donde: 'arena', prob: 0.2, n: [1, 3], esc: [0.8, 1.2], max: 40 },
  pepino: { nombre: 'pepino de mar café', cient: 'Isostichopus fuscus', donde: 'arena', prob: 0.28, n: [1, 2], esc: [0.8, 1.2], max: 40 },
  caballito: { nombre: 'caballito del Pacífico', cient: 'Hippocampus ingens', donde: 'canto', prob: 0.09, n: [1, 2], esc: [0.8, 1.2], max: 12, sube: 0.12 },
  anemonaTubo: { nombre: 'anémona tubo', cient: 'Pachycerianthus fimbriatus', donde: 'arena', prob: 0.3, n: [1, 4], esc: [0.8, 1.3], max: 40 },
  medusaBala: { nombre: 'medusa bala de cañón', cient: 'Stomolophus meleagris', donde: 'agua', prob: 0.07, n: [2, 6], esc: [0.8, 1.2], max: 26 },
  medusaLuna: { nombre: 'medusa luna', cient: 'Aurelia aurita', donde: 'agua', prob: 0.06, n: [2, 5], esc: [0.8, 1.3], max: 26 },
  // De otros mares, sólo en el Jardín de Coral (cuántos: PLANTEL en coleccion.js)
  anemona: { nombre: 'anémona magnífica', cient: 'Heteractis magnifica', mar: 'Indo-Pacífico', colores: ['#a88aa0', '#b4a070', '#8fa07c'] },
  almeja: { nombre: 'almeja gigante', cient: 'Tridacna gigas', mar: 'Indo-Pacífico', colores: ['#3f6f9c', '#3c8078', '#6c5a94', '#7c7a48'] },
};

// ── Lo que está sembrado: corales, abanicos, esponjas, algas y pasto ────────────────────────────────────────
//   pieza en corales.js con el mismo nombre      colores  los suyos, para sortear      esc  tamaño
//   cima, costado, arena   qué tanto crece arriba de la piedra, en sus paredes y en la arena      hondo  se da más pasando los 6 m (1) o menos (−1)
export const CORALES = {
  pocilopora: { nombre: 'coral coliflor', cient: 'Pocillopora verrucosa', colores: ['#a07e60', '#94805e', '#ae8474', '#b4927a', '#8a7c60', '#a07c82'], esc: [0.7, 1.7], cima: 30, costado: 9, arena: 0.6 },
  capitata: { nombre: 'coral cuerno de alce del Pacífico', cient: 'Pocillopora capitata', colores: ['#a08a66', '#8f8464', '#a5826e', '#857856'], esc: [0.8, 1.6], cima: 11, costado: 3, arena: 0.2 },
  porites: { nombre: 'coral dedo amarillo', cient: 'Porites panamensis', colores: ['#9a8c56', '#8a8258', '#a59468', '#7c7650'], esc: [0.5, 1.3], cima: 10, costado: 9, arena: 0.8 },
  pavona: { nombre: 'coral estrella gigante', cient: 'Pavona gigantea', colores: ['#7c684c', '#72694c', '#867458', '#665c46'], esc: [0.7, 1.9], cima: 6, costado: 5, arena: 0.5, hondo: 0.6 },
  hojas: { nombre: 'coral de hojas', cient: 'Pavona clavus', colores: ['#8c785a', '#7d7458', '#978070'], esc: [0.7, 1.5], cima: 3, costado: 8, arena: 0, hondo: 0.6 },
  copa: { nombre: 'coral copa naranja', cient: 'Tubastraea coccinea', colores: ['#d0683a', '#d88048', '#b85a38'], esc: [0.7, 1.5], cima: 0.6, costado: 11, arena: 0 },
  abanico: { nombre: 'abanico de mar', cient: 'Pacifigorgia agassizii', colores: ['#9a6650', '#86606c', '#a88460', '#905c5c', '#a4887c'], esc: [0.5, 1.2], cima: 4, costado: 11, arena: 0.3, hondo: 0.8 },
  gorgonia: { nombre: 'gorgonia látigo', cient: 'Leptogorgia rigida', colores: ['#8c6876', '#9a6c78', '#bdb0a0', '#9a6656', '#94806e'], esc: [0.6, 1.3], cima: 5, costado: 6, arena: 0.8, hondo: 0.4 },
  muricea: { nombre: 'gorgonia dorada', cient: 'Muricea californica', colores: ['#96774a', '#85653f', '#a68a5c'], esc: [0.6, 1.3], cima: 5, costado: 4, arena: 0.5 },
  coralNegro: { nombre: 'coral negro', cient: 'Antipathes galapagensis', colores: ['#8a8054', '#6e6c4c', '#7d644a'], esc: [0.8, 1.7], cima: 0.6, costado: 4, arena: 0, hondo: 1 },
  esponja: { nombre: 'esponja amarilla de tubo', cient: 'Aplysina gerardogreeni', colores: ['#b89a4c', '#a88844', '#bfa660'], esc: [0.6, 1.3], cima: 3, costado: 5, arena: 0.2, hondo: 0.4 },
  esponjaAzul: { nombre: 'esponja azul', cient: 'Haliclona caerulea', colores: ['#76879a', '#8494a4', '#687a8e'], esc: [0.6, 1.3], cima: 3, costado: 5, arena: 0.3 },
  pluma: { nombre: 'pluma de mar', cient: 'Ptilosarcus undulatus', colores: ['#b8845e', '#a87058', '#b89874'], esc: [0.6, 1.1], cima: 0, costado: 0, arena: 0.9 },
  sargazo: { nombre: 'sargazo', cient: 'Sargassum horridum', colores: ['#7c6838', '#6e6038', '#887444'], esc: [0.6, 1.2], cima: 6, costado: 1, arena: 1.2, hondo: -1 },
  padina: { nombre: 'alga pavo real', cient: 'Padina concrescens', colores: ['#a0957c', '#aca088', '#8c846c'], esc: [0.7, 1.4], cima: 7, costado: 5, arena: 1, hondo: -1 },
  rodolito: { nombre: 'rodolitos (algas rosas)', cient: 'Lithophyllum margaritae', colores: ['#a87a80', '#986a70', '#b08a8c'], esc: [0.7, 1.5], cima: 0, costado: 0, arena: 0 },   // van en camas: `cama` en sitios.js
  pasto: { nombre: 'pasto marino', cient: 'Halodule wrightii', colores: ['#647448', '#6e7c50', '#586842', '#767e56'], esc: [0.8, 1.3], cima: 0, costado: 0, arena: 0 },                // van en praderas: `pradera` en sitios.js
  // De otros mares, sólo en el Jardín de Coral
  cerebro: { nombre: 'coral cerebro', cient: 'Pseudodiploria strigosa', mar: 'Caribe', colores: ['#a08a58', '#8a8a60', '#ac9468'] },
  monticulo: { nombre: 'coral estrella montañoso', cient: 'Orbicella faveolata', mar: 'Caribe', colores: ['#9a8a5c', '#8c7a5a', '#8e9068'] },
  ciervo: { nombre: 'coral cuerno de ciervo', cient: 'Acropora cervicornis', mar: 'Caribe', colores: ['#b0905c', '#a88868', '#a89a72'] },
  alce: { nombre: 'coral cuerno de alce', cient: 'Acropora palmata', mar: 'Caribe', colores: ['#a8844c', '#9c7844', '#b0905c'] },
  mesa: { nombre: 'coral de mesa', cient: 'Acropora hyacinthus', mar: 'Indo-Pacífico', colores: ['#a0906c', '#8c9478', '#a88c80', '#8a8c94'] },
  lechuga: { nombre: 'coral lechuga', cient: 'Agaricia tenuifolia', mar: 'Caribe', colores: ['#a08a64', '#8c8a66', '#98807c'] },
  abanicoMorado: { nombre: 'abanico de mar morado', cient: 'Gorgonia ventalina', mar: 'Caribe', colores: ['#80687f', '#766276', '#98806a'] },
  plumaCaribe: { nombre: 'pluma de mar del Caribe', cient: 'Antillogorgia americana', mar: 'Caribe', colores: ['#94809a', '#a08c70', '#84886c'] },
  tubosMorados: { nombre: 'esponja de tubo morada', cient: 'Aplysina archeri', mar: 'Caribe', colores: ['#907698', '#a08494', '#b49c68'] },
  barril: { nombre: 'esponja barril gigante', cient: 'Xestospongia muta', mar: 'Caribe', colores: ['#8c6454', '#946e5a', '#7c5c58'] },
};

/** Todas las especies en una lista, sin repetir los que son la misma con otro vestido (hembra, fase dorada). */
export function censoDelMar() {
  const grupos = { peces: PECES, planos: PLANOS, tortugas: TORTUGAS, mamiferos: MAMIFEROS, invertebrados: INVERTEBRADOS, corales: CORALES }, l = [];
  for (const [grupo, tabla] of Object.entries(grupos)) for (const [id, e] of Object.entries(tabla)) if (!e.alias) l.push({ id, grupo, nombre: e.nombre, cient: e.cient, ...(e.mar && { mar: e.mar }) });
  return l;
}
for (const e of Object.values(PECES)) if (e.de) { const { vida, ...base } = PECES[e.de]; for (const k in base) if (!(k in e)) e[k] = base[k]; }      // `de`: hereda la silueta de otra fila
export { _RLR };
