// RLR · Isla La Encantada — Ricardo López Reyero
// Lo que la gente trae en las manos y lo que se mueve en sus juegos: copas, libros, celulares, charolas, la guitarra, la pelota…
// Todo se modela aquí con piezas sencillas y se dibuja en DOS llamadas para toda la isla: lo macizo y lo de vidrio.
//   · COSAS dice de qué está hecha cada una. El origen es por donde se agarra; +Y arriba y +Z al frente de quien la trae.
//   · `sujeta`: 'derecha' se queda vertical aunque la mano gire (una copa no se tira) · 'mano' gira con la mano (un pincel).
// Quién trae qué lo dicen los gestos (gestos.js, `objeto`); lo que vuela o se queda en su lugar se pide con `suelto()`.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const C = { vino: 0x5a0d1c, oro: 0xc9a25a, plata: 0xd8dadd, negro: 0x17181b, blanco: 0xf4f1ea, teca: 0x9a6a3c, nogal: 0x5a3820, crema: 0xe9dcc0, verde: 0x2f6b4a, turquesa: 0x2a9d97, coral: 0xe0694f, limon: 0x9bbf3a, piel: 0x8a5a34, papel: 0xf7f3e6, pantalla: 0x9fd0ff, vidrio: 0xeaf6f5, ambar: 0xc77a26, agua: 0xcfeaf5, pasto: 0x3d6b35 };
// Piezas: [forma, medidas, dónde, giro, color, { r: aspereza, m: metal, v: es de vidrio }]
const caja = (w, h, d, p, g, c, o) => ['caja', [w, h, d], p, g, c, o], cil = (a, b, h, p, g, c, o, n = 12) => ['cil', [a, b, h, n], p, g, c, o], esf = (r, p, c, o, e) => ['esf', [r, 14, 10], p, null, c, o, e], aro = (r, t, p, g, c, o) => ['aro', [r, t, 6, 20], p, g, c, o];
const torno = (perfil, p, c, o, n = 18) => ['torno', [perfil.map(([x, y]) => new THREE.Vector2(x, y)), n], p, null, c, o];
const METAL = { r: 0.22, m: 0.9 }, VIDRIO = { r: 0.04, v: true }, SATIN = { r: 0.45 }, MATE = { r: 0.85 };
const vasoCoctel = (dx = 0, dz = 0, y = 0, color = C.coral) => [torno([[0.028, 0], [0.034, 0.012], [0.038, 0.125], [0.036, 0.125], [0.031, 0.014], [0, 0.01]], [dx, y, dz], C.vidrio, VIDRIO), cil(0.034, 0.030, 0.085, [dx, y + 0.056, dz], null, color, { r: 0.15 }), cil(0.002, 0.002, 0.17, [dx + 0.012, y + 0.11, dz], [0, 0, -0.18], C.blanco, SATIN, 5), aro(0.014, 0.004, [dx - 0.034, y + 0.125, dz], [0, 0.6, 0], C.limon, SATIN)];
export const COSAS = {
  copa: { sujeta: 'derecha', baja: 0.045, piezas: [torno([[0, 0], [0.032, 0.001], [0.034, 0.004], [0.006, 0.010], [0.004, 0.020], [0.0038, 0.075], [0.010, 0.085], [0.034, 0.115], [0.038, 0.140], [0.031, 0.185], [0.029, 0.185], [0.036, 0.140], [0.031, 0.114], [0, 0.090]], [0, 0, 0], C.vidrio, VIDRIO), torno([[0, 0.092], [0.030, 0.115], [0.0355, 0.136], [0, 0.136]], [0, 0, 0], C.vino, { r: 0.12 })] },
  coctel: { sujeta: 'derecha', baja: 0.055, piezas: vasoCoctel() },
  taza: { sujeta: 'derecha', baja: 0.03, piezas: [torno([[0.022, 0], [0.030, 0.012], [0.036, 0.062], [0.033, 0.062], [0.026, 0.012], [0, 0.008]], [0, 0, 0], C.blanco, { r: 0.25 }), cil(0.032, 0.030, 0.004, [0, 0.052, 0], null, C.nogal, { r: 0.3 }), aro(0.016, 0.0045, [0.044, 0.034, 0], null, C.blanco, { r: 0.25 })] },
  tenedor: { sujeta: 'mano', piezas: [cil(0.004, 0.006, 0.12, [0, -0.01, 0], null, C.plata, METAL, 6), caja(0.022, 0.018, 0.004, [0, 0.057, 0], null, C.plata, METAL), ...[-1.5, -0.5, 0.5, 1.5].map(k => caja(0.003, 0.034, 0.003, [k * 0.0062, 0.082, 0], null, C.plata, METAL)), esf(0.012, [0, 0.095, 0], C.limon, MATE)] },
  celular: { sujeta: 'mano', piezas: [caja(0.072, 0.148, 0.009, [0, 0.03, 0.0], null, C.negro, { r: 0.25, m: 0.4 }), caja(0.066, 0.140, 0.002, [0, 0.03, 0.0052], null, C.pantalla, { r: 0.1, luz: 1 }), caja(0.022, 0.024, 0.004, [-0.018, 0.084, -0.006], null, 0x2b2d31, METAL)] },
  camara: { sujeta: 'derecha', piezas: [caja(0.135, 0.085, 0.055, [0, 0, 0], null, C.negro, { r: 0.5 }), caja(0.05, 0.025, 0.045, [0, 0.053, 0], null, C.negro, { r: 0.5 }), cil(0.036, 0.040, 0.075, [0, -0.002, 0.06], [Math.PI / 2, 0, 0], 0x202226, { r: 0.35, m: 0.3 }), cil(0.030, 0.030, 0.004, [0, -0.002, 0.099], [Math.PI / 2, 0, 0], 0x33506b, { r: 0.05, m: 0.2 }), cil(0.009, 0.009, 0.012, [-0.045, 0.047, 0], null, C.plata, METAL, 8)] },
  libro: { sujeta: 'mano', piezas: [caja(0.15, 0.21, 0.004, [0.075, 0, -0.010], [0, -0.16, 0], C.turquesa, MATE), caja(0.15, 0.21, 0.004, [-0.075, 0, -0.010], [0, 0.16, 0], C.turquesa, MATE), caja(0.138, 0.198, 0.012, [0.071, 0, 0.001], [0, -0.16, 0], C.papel, MATE), caja(0.138, 0.198, 0.014, [-0.071, 0, 0.001], [0, 0.16, 0], C.papel, MATE), ...[-1, 1].flatMap(l => [0.06, 0.03, 0, -0.03, -0.06].map(y => caja(0.10, 0.006, 0.0008, [l * 0.071, y, 0.0088], [0, -l * 0.16, 0], 0x8f8a80, MATE)))] },
  binoculares: { sujeta: 'derecha', piezas: [-1, 1].flatMap(l => [cil(0.024, 0.018, 0.10, [l * 0.034, 0, 0.03], [Math.PI / 2, 0, 0], C.negro, { r: 0.5 }), cil(0.022, 0.022, 0.003, [l * 0.034, 0, 0.081], [Math.PI / 2, 0, 0], 0x4a3a7a, { r: 0.05 })]).concat([caja(0.04, 0.018, 0.05, [0, 0.004, 0.02], null, C.negro, { r: 0.5 })]) },
  tabla: { sujeta: 'mano', piezas: [caja(0.21, 0.29, 0.005, [0, 0, 0], null, C.teca, SATIN), caja(0.19, 0.26, 0.002, [0, -0.008, 0.004], null, C.papel, MATE), caja(0.08, 0.02, 0.01, [0, 0.135, 0.006], null, C.plata, METAL), ...[0.07, 0.04, 0.01, -0.02, -0.05].map(y => caja(0.13, 0.005, 0.0008, [-0.01, y, 0.0056], null, 0x77736a, MATE))] },
  charola: { sujeta: 'derecha', piezas: [torno([[0, 0], [0.175, 0], [0.185, 0.014], [0.180, 0.014], [0.172, 0.005], [0, 0.005]], [0, 0, 0], C.plata, METAL, 28)] },       // los tragos que lleva encima los pone capa_bebidas.js
  botella: { sujeta: 'derecha', baja: 0.10, piezas: [torno([[0, 0], [0.037, 0], [0.038, 0.17], [0.030, 0.205], [0.013, 0.235], [0.013, 0.295], [0.015, 0.297], [0.015, 0.305], [0, 0.305]], [0, 0, 0], 0x17301f, { r: 0.12 }), cil(0.0388, 0.0388, 0.075, [0, 0.09, 0], null, C.crema, MATE, 18)] },
  trapo: { sujeta: 'mano', piezas: [caja(0.15, 0.13, 0.014, [0, 0.03, -0.028], [0.12, 0, 0.1], C.blanco, MATE), caja(0.13, 0.05, 0.010, [0.01, 0.10, -0.018], [0.5, 0, -0.15], C.turquesa, MATE)] },
  cuchillo: { sujeta: 'mano', piezas: [cil(0.011, 0.013, 0.11, [0, 0, 0], null, C.negro, SATIN, 8), caja(0.034, 0.18, 0.003, [0, 0.145, -0.008], null, C.plata, METAL)] },
  regadera: { sujeta: 'derecha', baja: 0.16, piezas: [torno([[0, 0], [0.085, 0], [0.080, 0.17], [0.070, 0.18], [0, 0.18]], [0, 0, 0], C.verde, { r: 0.4, m: 0.3 }), cil(0.012, 0.018, 0.27, [0, 0.13, 0.17], [1.0, 0, 0], C.verde, { r: 0.4, m: 0.3 }), cil(0.034, 0.014, 0.03, [0, 0.21, 0.29], [1.0, 0, 0], C.oro, METAL), aro(0.055, 0.008, [0, 0.185, 0], [0, Math.PI / 2, 0], C.verde, { r: 0.4, m: 0.3 }),
    ...Array.from({ length: 9 }, (_, i) => cil(0.0025, 0.0025, 0.62, [Math.cos(i * 2.4) * 0.030 * Math.sqrt(i / 3), -0.02, 0.44 + Math.sin(i * 2.4) * 0.030 * Math.sqrt(i / 3)], [-0.5 - 0.02 * (i % 3), 0, 0.02 * (i % 4 - 1.5)], C.agua, VIDRIO, 4))] },
  tijeras: { sujeta: 'derecha', piezas: [-1, 1].flatMap(l => [cil(0.011, 0.012, 0.22, [l * 0.035, 0, -0.06], [Math.PI / 2, 0, l * 0.0], C.coral, SATIN, 8), caja(0.022, 0.004, 0.22, [l * 0.012, 0, 0.14], [0, l * 0.10, 0], C.plata, METAL)]) },
  escoba: { sujeta: 'mano', piezas: [cil(0.012, 0.012, 1.25, [0, -0.35, 0], null, C.teca, SATIN, 8), cil(0.03, 0.11, 0.26, [0, -1.06, 0], null, 0xc9a45c, MATE, 10)] },
  red: { sujeta: 'mano', piezas: [cil(0.011, 0.011, 2.4, [0, -0.85, 0], null, C.plata, METAL, 8), aro(0.20, 0.010, [0, -2.22, 0], [0, 0, 0], C.turquesa, SATIN), cil(0.19, 0.19, 0.004, [0, -2.22, 0], [Math.PI / 2, 0, 0], C.agua, VIDRIO, 16)] },
  radio: { sujeta: 'mano', piezas: [caja(0.055, 0.12, 0.030, [0, 0.03, 0], null, C.negro, { r: 0.6 }), cil(0.004, 0.005, 0.10, [0.018, 0.14, 0], null, C.negro, { r: 0.6 }, 6), caja(0.035, 0.03, 0.002, [0, 0.02, 0.016], null, 0x3a3d42, MATE)] },
  coctelera: { sujeta: 'derecha', baja: 0.08, piezas: [torno([[0, 0], [0.030, 0], [0.042, 0.12], [0.036, 0.150], [0.022, 0.170], [0.020, 0.195], [0, 0.200]], [0, 0, 0], C.plata, METAL)] },
  guitarra: { sujeta: 'mano', piezas: guitarra() },
  pincel: { sujeta: 'mano', piezas: [cil(0.004, 0.005, 0.20, [0, 0.04, 0], null, C.nogal, SATIN, 6), cil(0.006, 0.006, 0.02, [0, 0.145, 0], null, C.oro, METAL, 8), cil(0.001, 0.006, 0.028, [0, 0.168, 0], null, C.turquesa, MATE, 8)] },
  vara: { sujeta: 'mano', piezas: [cil(0.003, 0.006, 0.80, [0, 0.38, 0], null, C.nogal, MATE, 5), cil(0.017, 0.017, 0.035, [0, 0.77, 0], null, C.blanco, MATE, 10), cil(0.0172, 0.0172, 0.010, [0, 0.780, 0], null, C.ambar, MATE, 10)] },
  maleta: { sujeta: 'derecha', baja: 0.60, piezas: [caja(0.22, 0.50, 0.36, [0, 0.27, 0], null, C.piel, { r: 0.5 }), ...[0.12, 0.42].map(y => caja(0.224, 0.03, 0.364, [0, y, 0], null, C.nogal, { r: 0.4 })), aro(0.055, 0.010, [0, 0.545, 0], [0, Math.PI / 2, 0], C.nogal, { r: 0.4 }), ...[-1, 1].map(l => cil(0.02, 0.02, 0.02, [0.09, 0.012, l * 0.14], [0, 0, Math.PI / 2], C.negro, MATE, 10))] },
  toallas: { sujeta: 'mano', piezas: [C.blanco, C.turquesa, C.blanco, C.coral].map((c, k) => caja(0.34 - k * 0.008, 0.036, 0.25 - k * 0.006, [0, k * 0.039 - 0.085, 0], [0, (k % 2) * 0.03, 0], c, MATE)) },
  cartas: { sujeta: 'mano', piezas: [-2, -1, 0, 1, 2].flatMap(k => [caja(0.058, 0.088, 0.0012, [k * 0.018, 0.075 - Math.abs(k) * 0.004, k * 0.0016], [0, 0, -k * 0.16], C.papel, SATIN), caja(0.018, 0.018, 0.0004, [k * 0.018, 0.085 - Math.abs(k) * 0.004, k * 0.0016 + 0.0009], [0, 0, 0.785 - k * 0.16], k % 2 ? C.negro : 0xb3202a, SATIN)]) },
  disco: { sujeta: 'mano', piezas: [torno([[0, 0.006], [0.11, 0.006], [0.135, -0.004], [0.137, -0.016], [0.132, -0.016], [0.128, -0.004], [0.105, 0.001], [0, 0.001]], [0, 0.06, 0], C.coral, SATIN, 28)], tumba: true },
  // ── Lo que no se trae en la mano ──
  pelota: { piezas: [esf(0.105, [0, 0, 0], C.blanco, SATIN), ...[0, 1.05, 2.1].map(a => aro(0.1045, 0.0035, [0, 0, 0], [a, 0.5, 0], a ? C.turquesa : C.coral, SATIN))] },
  red_voli: { piezas: [...[-1, 1].flatMap(l => [cil(0.04, 0.045, 2.5, [l * 4.2, 1.25, 0], null, C.teca, SATIN), cil(0.07, 0.07, 0.05, [l * 4.2, 2.5, 0], null, C.oro, METAL)]), caja(8.4, 0.06, 0.012, [0, 2.40, 0], null, C.blanco, MATE), caja(8.4, 0.05, 0.012, [0, 1.42, 0], null, C.blanco, MATE), ...Array.from({ length: 41 }, (_, i) => caja(0.007, 0.95, 0.007, [-4.1 + i * 0.205, 1.90, 0], null, 0x2c3a40, MATE)), ...Array.from({ length: 6 }, (_, i) => caja(8.4, 0.007, 0.007, [0, 1.53 + i * 0.16, 0], null, 0x2c3a40, MATE))] },
  mesa_juego: { piezas: [torno([[0, 0.72], [0.46, 0.72], [0.47, 0.735], [0.46, 0.75], [0, 0.75]], [0, 0, 0], C.teca, SATIN, 28), cil(0.05, 0.07, 0.70, [0, 0.37, 0], null, C.nogal, SATIN), torno([[0, 0], [0.26, 0], [0.24, 0.03], [0, 0.04]], [0, 0, 0], C.nogal, SATIN)] },
  banco: { piezas: [torno([[0, 0.42], [0.18, 0.42], [0.19, 0.44], [0.17, 0.47], [0, 0.475]], [0, 0, 0], C.turquesa, MATE), ...[0, 1, 2, 3].map(k => cil(0.016, 0.020, 0.43, [Math.cos(k * 1.571 + 0.785) * 0.14, 0.21, Math.sin(k * 1.571 + 0.785) * 0.14], null, C.teca, SATIN, 8))] },
  domino: { piezas: fichas() },
  tronco: { piezas: [cil(0.17, 0.19, 1.5, [0, 0.19, 0], [0, 0, Math.PI / 2], 0x7a5a3c, MATE, 14), ...[-1, 1].map(l => cil(0.165, 0.165, 0.01, [l * 0.75, 0.19, 0], [0, 0, Math.PI / 2], 0xc09a68, MATE, 14))] },
  caballete: { piezas: [...[-1, 1].map(l => cil(0.014, 0.016, 1.65, [l * 0.22, 0.80, 0.02], [0.14, 0, -l * 0.12], C.teca, SATIN, 8)), cil(0.014, 0.016, 1.6, [0, 0.78, 0.30], [-0.30, 0, 0], C.teca, SATIN, 8), caja(0.62, 0.03, 0.06, [0, 0.86, -0.02], [0.14, 0, 0], C.teca, SATIN), caja(0.60, 0.46, 0.018, [0, 1.11, 0.02], [0.14, 0, 0], C.papel, MATE), caja(0.56, 0.17, 0.004, [0, 1.225, 0.027], [0.14, 0, 0], 0xf2b07a, MATE), caja(0.56, 0.13, 0.004, [0, 1.075, 0.006], [0.14, 0, 0], 0x3f93a8, MATE), caja(0.56, 0.09, 0.004, [0, 0.965, -0.010], [0.14, 0, 0], 0xe5cfa0, MATE), esf(0.032, [0.12, 1.175, 0.018], 0xfff0c0, MATE)] },
  telescopio: { piezas: [...[0, 1, 2].map(k => cil(0.016, 0.020, 1.22, [Math.cos(k * 2.094) * 0.20, 0.60, Math.sin(k * 2.094) * 0.20], [Math.sin(k * 2.094) * 0.33, 0, -Math.cos(k * 2.094) * -0.33], C.teca, SATIN, 8)), cil(0.052, 0.058, 0.85, [0, 1.38, 0.14], [Math.PI / 2 - 0.62, 0, 0], C.oro, METAL, 18), cil(0.022, 0.026, 0.16, [0, 1.085, -0.27], [Math.PI / 2 - 0.62, 0, 0], C.negro, SATIN), esf(0.06, [0, 1.26, 0], C.nogal, SATIN)] },
  manta: { piezas: [caja(2.2, 0.012, 1.8, [0, 0.03, 0], null, C.crema, MATE), ...[-0.8, -0.4, 0, 0.4, 0.8].map(x => caja(0.10, 0.004, 1.8, [x, 0.038, 0], null, C.coral, MATE)), ...[-0.6, 0, 0.6].map(z => caja(2.2, 0.004, 0.06, [0, 0.039, z], null, C.turquesa, MATE)), caja(0.42, 0.22, 0.28, [0, 0.15, 0], null, 0xa9803f, MATE), aro(0.17, 0.012, [0, 0.26, 0], null, 0x8c6630, MATE), cil(0.12, 0.10, 0.012, [0.48, 0.046, 0.26], null, C.blanco, SATIN), esf(0.035, [0.45, 0.085, 0.26], C.coral, SATIN), esf(0.035, [0.52, 0.085, 0.24], C.limon, SATIN), esf(0.034, [0.49, 0.085, 0.31], C.ambar, SATIN), ...vasoCoctel(-0.45, 0.30, 0.04, C.limon), ...vasoCoctel(-0.5, -0.28, 0.04, C.coral)] },
  castillo: { piezas: castillo() },
  tapete: { piezas: [caja(0.62, 0.008, 1.75, [0, 0.022, 0], null, C.turquesa, MATE)] },
  microfono: { piezas: [torno([[0, 0], [0.13, 0], [0.12, 0.015], [0, 0.02]], [0, 0, 0], C.negro, METAL), cil(0.009, 0.009, 1.42, [0, 0.72, 0], null, C.negro, METAL, 8), cil(0.014, 0.011, 0.14, [0, 1.47, -0.04], [-0.9, 0, 0], C.negro, SATIN), esf(0.026, [0, 1.515, -0.10], C.plata, { r: 0.4, m: 0.8 })] },
  // ajedrez gigante de jardín: piezas de medio metro
  tablero: { piezas: [caja(5.0, 0.6, 5.0, [0, -0.275, 0], null, C.nogal, SATIN), ...Array.from({ length: 64 }, (_, k) => caja(0.598, 0.012, 0.598, [((k & 7) - 3.5) * 0.6, 0.030, ((k >> 3) - 3.5) * 0.6], null, ((k & 7) + (k >> 3)) % 2 ? 0xe9dfca : 0x3c4a46, SATIN))] },
  ...ajedrez(),
};
function guitarra() {                                          // el cuerpo cruza por delante: +X es el brazo (hacia la mano izquierda), +Z al frente
  const p = [], lad = (r, x, z) => ['cil', [r, r, 0.088, 24], [x, 0, z], [Math.PI / 2, 0, 0], 0xb9702c, { r: 0.25 }], tapa = (r, x) => ['cil', [r * 0.965, r * 0.965, 0.092, 24], [x, 0, 0], [Math.PI / 2, 0, 0], 0xe0a860, { r: 0.22 }];
  for (const [r, x] of [[0.185, -0.17], [0.125, -0.02], [0.140, 0.06]]) p.push(lad(r, x, 0), tapa(r, x));
  p.push(['cil', [0.044, 0.044, 0.094, 20], [-0.02, 0, 0], [Math.PI / 2, 0, 0], 0x1c120b, { r: 0.6 }], ['aro', [0.049, 0.004, 5, 24], [-0.02, 0, 0.0465], null, C.nogal, { r: 0.3 }], caja(0.48, 0.048, 0.020, [0.40, 0, 0.040], null, C.nogal, { r: 0.35 }), caja(0.12, 0.070, 0.016, [0.70, 0, 0.032], [0, 0.18, 0], 0x3d2414, { r: 0.3 }), caja(0.02, 0.11, 0.012, [-0.19, 0, 0.050], null, 0x3d2414, { r: 0.35 }));
  for (let k = 0; k < 6; k++) p.push(caja(0.86, 0.0012, 0.0012, [0.225, -0.0175 + k * 0.007, 0.0535], null, C.plata, METAL), ['cil', [0.004, 0.004, 0.022, 6], [0.665 + (k % 3) * 0.03, k < 3 ? 0.044 : -0.044, 0.032], null, C.plata, METAL]);
  return p;
}
function fichas() {                                            // una partida de dominó a medias
  const p = [], pon = (x, z, g) => { p.push(caja(0.024, 0.009, 0.048, [x, 0.756, z], [0, g, 0], C.papel, SATIN), caja(0.020, 0.0008, 0.0015, [x, 0.7609, z], [0, g, 0], C.negro, SATIN)); for (const [a, b] of [[0.005, 0.012], [-0.005, 0.017], [0.004, -0.013], [-0.004, -0.009]]) p.push(caja(0.0035, 0.0008, 0.0035, [x + a * Math.cos(g) + b * Math.sin(g), 0.7609, z - a * Math.sin(g) + b * Math.cos(g)], null, C.negro, SATIN)); };
  for (let k = 0; k < 9; k++) pon(-0.20 + k * 0.050, 0.02, Math.PI / 2); for (let k = 0; k < 3; k++) pon(0.224, 0.056 + k * 0.05, 0); pon(-0.224, -0.018, 0); pon(-0.224, -0.068, 0);
  for (const [a, g] of [[0, 0], [1, Math.PI / 2], [2, Math.PI], [3, -Math.PI / 2]]) for (let k = 0; k < 5; k++) { const x = -0.06 + k * 0.03, c = Math.cos(g), s = Math.sin(g), z = 0.34; p.push(caja(0.024, 0.048, 0.009, [x * c + z * s, 0.774, -x * s + z * c], [0, g, 0], C.papel, SATIN)); }
  return p;
}
function castillo() {
  const A = 0xd9bd8a, p = [caja(0.62, 0.16, 0.62, [0, 0.08, 0], null, A, MATE), caja(0.34, 0.20, 0.34, [0, 0.24, 0], null, A, MATE), cil(0, 0.10, 0.16, [0, 0.42, 0], null, A, MATE, 10), cil(0.002, 0.002, 0.14, [0, 0.55, 0], null, C.teca, MATE, 4), caja(0.07, 0.04, 0.002, [0.036, 0.60, 0], null, C.coral, MATE)];
  for (const a of [-1, 1]) for (const b of [-1, 1]) p.push(cil(0.085, 0.10, 0.28, [a * 0.31, 0.14, b * 0.31], null, A, MATE, 10), cil(0, 0.10, 0.12, [a * 0.31, 0.34, b * 0.31], null, A, MATE, 10));
  p.push(caja(0.12, 0.10, 0.02, [0, 0.05, 0.312], null, 0x8a6f45, MATE), torno([[0, 0], [0.06, 0], [0.085, 0.15], [0.080, 0.15], [0.056, 0.006], [0, 0.006]], [0.62, 0, 0.2], C.turquesa, SATIN), cil(0.010, 0.010, 0.26, [-0.55, 0.02, 0.35], [Math.PI / 2, 0.5, 0], C.coral, SATIN, 6)); return p;
}
function ajedrez() {
  const base = [[0, 0], [0.17, 0], [0.18, 0.03], [0.16, 0.06], [0.12, 0.08], [0.10, 0.10]], P = {
    peon: [...base, [0.06, 0.24], [0.09, 0.27], [0.05, 0.29], [0.085, 0.35], [0.07, 0.41], [0, 0.43]], torre: [...base, [0.085, 0.34], [0.12, 0.38], [0.12, 0.47], [0.085, 0.47], [0.085, 0.42], [0, 0.42]],
    alfil: [...base, [0.06, 0.36], [0.10, 0.39], [0.055, 0.41], [0.085, 0.49], [0.05, 0.57], [0.02, 0.59], [0.025, 0.62], [0, 0.64]], reina: [...base, [0.06, 0.46], [0.11, 0.49], [0.06, 0.52], [0.115, 0.66], [0.07, 0.65], [0.04, 0.69], [0, 0.72]], rey: [...base, [0.065, 0.50], [0.12, 0.53], [0.065, 0.56], [0.11, 0.69], [0.05, 0.72], [0, 0.73]],
  }, sal = {};
  for (const [bando, c] of [['b', 0xf0e6d0], ['n', 0x33211a]]) {
    for (const [n, perfil] of Object.entries(P)) sal[`aj_${n}_${bando}`] = { piezas: [torno(perfil, [0, 0.036, 0], c, { r: 0.35 }, 20), ...(n === 'rey' ? [caja(0.03, 0.11, 0.03, [0, 0.81, 0], null, c, { r: 0.35 }), caja(0.08, 0.03, 0.03, [0, 0.825, 0], null, c, { r: 0.35 })] : [])] };
    sal[`aj_caballo_${bando}`] = { piezas: [torno([...base, [0.10, 0.16], [0, 0.17]], [0, 0.036, 0], c, { r: 0.35 }, 20), caja(0.10, 0.28, 0.16, [0, 0.33, -0.02], [-0.22, 0, 0], c, { r: 0.35 }), caja(0.09, 0.12, 0.24, [0, 0.47, 0.07], [0.35, 0, 0], c, { r: 0.35 }), ...[-1, 1].map(l => caja(0.02, 0.07, 0.03, [l * 0.03, 0.57, -0.03], [-0.2, 0, 0], c, { r: 0.35 }))] };
  }
  return sal;
}

/** De la receta a la malla: color, aspereza y metal viajan en los vértices, así todas comparten material. */
function funde(piezas, vidrio) {
  const geos = [], m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), uno = new THREE.Vector3(1, 1, 1), col = new THREE.Color();
  for (const [forma, med, p, giro, c, op = {}] of piezas) {
    if (!!op.v !== vidrio) continue;
    const g = forma === 'caja' ? new THREE.BoxGeometry(...med) : forma === 'cil' ? new THREE.CylinderGeometry(...med) : forma === 'esf' ? new THREE.SphereGeometry(...med) : forma === 'aro' ? new THREE.TorusGeometry(...med) : new THREE.LatheGeometry(...med);
    q.setFromEuler(giro ? e.set(...giro) : e.set(0, 0, 0)); g.applyMatrix4(m.compose(new THREE.Vector3(...(p || [0, 0, 0])), q, uno)); g.deleteAttribute('uv');
    const n = g.attributes.position.count, cs = new Float32Array(n * 3), rm = new Float32Array(n * 3); col.set(c);
    for (let i = 0; i < n; i++) { col.toArray(cs, i * 3); rm[i * 3] = op.r ?? 0.6; rm[i * 3 + 1] = op.m ?? 0; rm[i * 3 + 2] = op.luz ?? 0; }
    g.setAttribute('color', new THREE.BufferAttribute(cs, 3)); g.setAttribute('acabado', new THREE.BufferAttribute(rm, 3)); geos.push(g);
  }
  return geos.length ? mergeGeometries(geos, false) : null;
}
function material(vidrio) {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, ...(vidrio ? { transparent: true, opacity: 0.34, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 1.6 } : { side: THREE.DoubleSide }) }); m.name = vidrio ? 'utileria_vidrio' : 'utileria';
  m.onBeforeCompile = sh => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 acabado; varying vec3 vAcabado;').replace('#include <begin_vertex>', '#include <begin_vertex>\n  vAcabado = acabado;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vAcabado;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vAcabado.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vAcabado.y;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  totalEmissiveRadiance += diffuseColor.rgb * vAcabado.z * 0.35;');
  };
  m.customProgramCacheKey = () => m.name; return m;
}

const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _p = new THREE.Vector3(), _p2 = new THREE.Vector3(), _x = new THREE.Vector3(), _y = new THREE.Vector3(), _z = new THREE.Vector3(), _uno = new THREE.Vector3(1, 1, 1), X = new THREE.Vector3(1, 0, 0);
export class Utileria {
  /** `cupo`: cuántas cosas puede haber a la vez entre todas las manos y todos los juegos. */
  constructor(cupo = 96) {
    const macizas = [], vidrios = []; this.cosas = {};
    for (const [n, c] of Object.entries(COSAS)) { const a = funde(c.piezas, false), b = funde(c.piezas, true); this.cosas[n] = { ...c, a, b, piezas: null }; if (a) macizas.push(a); if (b) vidrios.push(b); }
    const lote = (geos, mat) => { let nv = 0, nk = 0; for (const g of geos) { nv += g.attributes.position.count; nk += g.index.count; } const l = new THREE.BatchedMesh(cupo, nv, nk, mat); l.frustumCulled = false; l.sortObjects = false; l.receiveShadow = true; l.name = mat.name; return l; };
    this.macizo = lote(macizas, material(false)); this.vidrio = lote(vidrios, material(true)); this.macizo.castShadow = true; this.vidrio.renderOrder = 5;
    for (const c of Object.values(this.cosas)) { c.ga = c.a ? this.macizo.addGeometry(c.a) : -1; c.gb = c.b ? this.vidrio.addGeometry(c.b) : -1; c.a = c.b = null; }
    this.libres = []; const g0 = this.cosas.copa;
    for (let i = 0; i < cupo; i++) { this.macizo.addInstance(g0.ga); this.vidrio.addInstance(g0.gb); this.macizo.setVisibleAt(i, false); this.vidrio.setVisibleAt(i, false); this.libres.push(cupo - 1 - i); }
    this.grupo = new THREE.Group(); this.grupo.name = 'utileria'; this.grupo.add(this.macizo, this.vidrio);
  }
  _toma(que) {
    const i = this.libres.pop(), c = this.cosas[que]; if (i == null || !c) return -1;
    if (c.ga >= 0) { this.macizo.setGeometryIdAt(i, c.ga); this.macizo.setVisibleAt(i, true); } if (c.gb >= 0) { this.vidrio.setGeometryIdAt(i, c.gb); this.vidrio.setVisibleAt(i, true); }
    return i;
  }
  _deja(i) { if (i < 0) return; this.macizo.setVisibleAt(i, false); this.vidrio.setVisibleAt(i, false); this.libres.push(i); }
  _mueve(i, m) { if (i < 0) return; this.macizo.setMatrixAt(i, m); this.vidrio.setMatrixAt(i, m); }

  /** Una cosa que no trae nadie (la pelota, una mesa). Devuelve { pon(posición, giro), ve(sí) }. */
  suelto(que) {
    const u = this; let i = -1; const m = new THREE.Matrix4();
    return { que, get visible() { return i >= 0; }, pon(p, q) { m.compose(p, q, _uno); u._mueve(i, m); return this; }, ve(si) { if (si && i < 0) { i = u._toma(que); u._mueve(i, m); } else if (!si && i >= 0) { u._deja(i); i = -1; } return this; } };
  }

  // `sirve(o, qué, matriz, enBoca)` y `guarda(o)` los pone capa_bebidas.js: de cerca, la copa, el vaso, la taza y lo que va en la charola son bebidas de verdad.
  // Si `sirve` dice que sí, aquí no se dibuja; de lejos, o sin esa capa, se ve la cosa sencilla de COSAS.
  /** Pone en la mano de `o` lo que pide su gesto de este cuadro (o se lo quita). Se llama ya con todos los huesos en su lugar. */
  lleva(o, visible = true) {
    const G = o.g, ob = visible ? G?.objeto : null, que = ob?.que || null;
    if (o.trae !== que) { if (o.trae) { this._deja(o.cosa); this.guarda?.(o); } o.trae = que; o.cosa = que ? this._toma(que) : -1; o.ajena = false; }
    if (!que || o.cosa < 0) return;
    const c = this.cosas[que], h = o.huesos; o.obj.getWorldQuaternion(_q);
    if (ob.entre) {                                                                 // un palo largo: va de una mano a la otra
      agarre(o, ob.entre[1], _p2); agarre(o, ob.entre[0], _p); _y.subVectors(_p, _p2).normalize(); _q.setFromUnitVectors(_x.set(0, 1, 0), _y); _p.addScaledVector(_y, 0.10);
    } else if (ob.en) {                                                              // va frente al cuerpo, agarrada con las dos
      const b = ob.en === 'ojos' ? h.cabeza : ob.en === 'ombligo' ? h.columna : h.columna2; b.updateWorldMatrix(true, false);
      _x.set(-1, 0, 0).applyQuaternion(_q); _y.set(0, 1, 0).applyQuaternion(_q); _z.set(0, 0, 1).applyQuaternion(_q);
      _p.setFromMatrixPosition(b.matrixWorld).addScaledVector(_x, ob.a.x).addScaledVector(_y, ob.a.y + (ob.en === 'ojos' ? 0.115 : ob.en === 'ombligo' ? 0.02 : 0.05)).addScaledVector(_z, ob.a.z);
      if (que !== 'guitarra' && que !== 'toallas' && que !== 'camara' && que !== 'binoculares' && que !== 'tijeras') _q.multiply(_q2.setFromAxisAngle(_y2, Math.PI));      // lo que se lee mira a quien lo lee
      if (ob.giro) _q.multiply(_q2.copy(ob.giro));
    } else {
      const L = G.mano || ob.mano; agarre(o, L, _p);
      if (c.sujeta === 'mano') { const m = h['mano_' + L]; m.getWorldQuaternion(_q); _q.multiply(_q2.copy((L === 'd' ? G.manoD : G.manoI).base).invert()); if (c.tumba) _q.multiply(_q2.setFromAxisAngle(X, Math.PI / 2)); }
      else { const inc = (ob.inclina || 0) * Math.min(1, G.gesto.w + G.postura.w) - (G.enBoca || 0) * 0.95; if (inc) _q.multiply(_q2.setFromAxisAngle(X, inc)); _p.addScaledVector(_y.set(0, 1, 0).applyQuaternion(_q), -(c.baja || 0)); }
      if (ob.a) _p.y += ob.a.y;
    }
    _m.compose(_p, _q, _uno); const ajena = !!this.sirve?.(o, que, _m, G.enBoca || 0); if (ajena !== !!o.ajena) { o.ajena = ajena; this.macizo.setVisibleAt(o.cosa, !ajena && c.ga >= 0); this.vidrio.setVisibleAt(o.cosa, !ajena && c.gb >= 0); }
    if (!ajena) this._mueve(o.cosa, _m);
  }
}
const _y2 = new THREE.Vector3(0, 1, 0), _qa = new THREE.Quaternion(), _qb = new THREE.Quaternion();
/** El hueco de la mano: entre los dedos y la palma. */
export function agarre(o, L, v) {
  const m = o.huesos['mano_' + L], e = L === 'd' ? o.g.manoD : o.g.manoI; m.updateWorldMatrix(true, false); m.getWorldQuaternion(_qa).multiply(_qb.copy(e.base).invert());
  return v.setFromMatrixPosition(m.matrixWorld).addScaledVector(_y.set(0, 1, 0).applyQuaternion(_qa), 0.075).addScaledVector(_z.set(0, 0, 1).applyQuaternion(_qa), 0.028);
}
