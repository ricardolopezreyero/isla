// RLR · Isla La Encantada — Ricardo López Reyero
// Los cajones y las puertas de TODOS los muebles de la isla (unos 19 mil), y lo que guardan. Te acercas, miras un frente, «Abrir el cajón»; sale
// forrado y con sus cosas acomodadas. Miras una, «Tomar la pluma fuente»: viene a la mano, se gira arrastrando, se lee su ficha, hace lo suyo
// (se abre, camina, rocía, apunta al norte) y al soltarla o alejarte regresa sola a su lugar. No hay bolsa: nada sale del cajón para quedarse.
//   modelos/cajones.json           dónde está cada frente y cuánto mide (herramientas/estudio/fabrica.py --cajones)
//   modelos/objetos/cajones.json   qué guarda cada uno, ya acomodado, y la ficha de cada cosa (herramientas/objetos/contenido_cajones.py)
//   modelos/objetos/cajones/<id>.glb   cada cosa; se baja al abrir el primer cajón que la tenga
//   usos_tabla.js (CAJONES)        las palabras, los forros y cuánto se abre cada clase de mueble
//   tesoro.js                      el material único: un cajón lleno son cuatro llamadas de dibujo, y la cosa en la mano, una o dos
// Lo mueve capa_usos.js: `busca` cuatro veces por segundo y `actualiza` cada cuadro. Cerrados no cuestan nada: el frente es el pintado en el
// mueble, y al abrir se borra ése (materiales/mando.js, `recortes`) y aparece el de verdad.
import * as THREE from 'three';
import { modelo as cargaGLB, tabla } from '../nucleo/carga.js';
import { D } from '../nucleo/datos.js';
import { modeloDe, aLocal } from '../nucleo/anclas.js';
import { matrizDe } from '../nucleo/modelos.js';
import { materialSuelto } from '../materiales/materiales.js';
import { recortes } from '../materiales/mando.js';
import { porFuera, tesoro, tesoroCristal, viste, piezasDe, junta } from './tesoro.js';
import { CAJONES } from './usos_tabla.js';

const { degToRad, clamp, damp } = THREE.MathUtils;
const ALCANCE = 3.0, SE_VE = 15, VUELTAS = 4, GUARDADOS = 10;          // GUARDADOS: cuántos cajones cerrados conservan su malla antes de soltar la más vieja
const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _u = new THREE.Vector3(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _e = new THREE.Euler(0, 0, 0, 'YXZ'), _m = new THREE.Matrix4(), _m2 = new THREE.Matrix4(), _l = {};
const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1), UNO = new THREE.Vector3(1, 1, 1);
const suave = u => u * u * (3 - 2 * u), rebasa = u => { const v = 1 - u; return 1 - v * v * v * (1 + 1.4 * u) + 0.06 * Math.sin(Math.PI * u) * v; };       // llega, se pasa tantito y asienta

// ── Las tablas que arman el mueble por dentro ─────────────────────────────────────────────────────────────────────
/** Una caja por sus seis límites, con las telas y vetas en metros. Marco del frente: x a la derecha de quien mira, y arriba, z hacia él. */
function tabla6(x0, x1, y0, y1, z0, z1, nombre, color) {
  const g = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); return enMetros(g, nombre, color);
}
function enMetros(g, nombre, color) {
  const p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) { const a = Math.abs(n.getX(i)), b = Math.abs(n.getY(i)); if (a > 0.5) uv.setXY(i, p.getZ(i), p.getY(i)); else if (b > 0.5) uv.setXY(i, p.getX(i), -p.getZ(i)); else uv.setXY(i, p.getX(i), p.getY(i)); }
  return nombre ? viste(g, nombre, color) : g;
}
/** El fondo forrado: una rejilla, para que cada cosa le haga su sombrita. */
function forro(x0, x1, z0, z1, y, nombre, color) {
  const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0, Math.min(36, Math.ceil((x1 - x0) / 0.018)), Math.min(30, Math.ceil((z1 - z0) / 0.018))); g.rotateX(-Math.PI / 2); g.translate((x0 + x1) / 2, y, (z0 + z1) / 2); return enMetros(g, nombre, color);
}
const FRENTES = 0.018;                                                 // grueso del frente de un cajón

export function creaCajones(U) {
  const { mundo } = U, { jugador, camara } = mundo, dom = mundo.renderer.domElement, ui = document.getElementById('ui'), sinAvisos = mundo.q.has('captura') || !ui, tactil = matchMedia('(pointer: coarse)').matches;
  let muebles = null, datos = null, pide = null, falla = 0;            // las dos tablas, cuando hacen falta
  const frentes = new Map(), abiertos = [], armados = [], vivas = [], juegosDe = new Map();
  const usadas = { abiertos: 0, tomadas: 0 }, respira = mundo.q.has('captura') ? () => Promise.resolve() : () => new Promise(r => requestAnimationFrame(r));

  // ── Las cosas: su modelo ya vestido, uno por id ──────────────────────────────────────────────
  const vestidas = new Map();
  const cosaDe = id => { if (!vestidas.has(id)) vestidas.set(id, cargaGLB(`./modelos/objetos/cajones/${id}.glb`).then(g => piezasDe(g, id)).catch(e => { vestidas.delete(id); throw e; })); return vestidas.get(id); };

  /** Las tablas bajan al caminar cerca de un edificio con cajones, no antes. */
  /** Dónde quedan los frentes de un mueble en su edificio (no siempre junto a su origen: la barra larga los tiene a veinte metros) y qué tan largo es. */
  function centroDe([clave, x, y, , rz, lado]) {
    let a = Infinity, b = -Infinity, h = 0; for (const f of muebles.muebles[clave].f) { a = Math.min(a, f[1]); b = Math.max(b, f[2]); h = f[5]; }
    const u = (a + b) / 2 * (lado < 0 ? -1 : 1), g = degToRad(rz); return { x: x + u * Math.cos(g) - h * Math.sin(g), y: y + u * Math.sin(g) + h * Math.cos(g), r: (b - a) / 2 };
  }
  function pideTablas() {
    pide ??= Promise.all([tabla('./modelos/cajones.json'), tabla('./modelos/objetos/cajones.json')]).then(([m, d]) => { muebles = m; datos = d; }).catch(e => { console.error('[cajones]', e); pide = null; falla = 40; });
    return pide;
  }

  // ── Los frentes ──────────────────────────────────────────────────────────────────────────────
  /** Los frentes del mueble `j` del edificio `k`. Se hacen la primera vez que alguien pasa cerca. */
  function deMueble(k, modelo, j) {
    const id = `${k}:${j}`; if (frentes.has(id)) return frentes.get(id);
    const p = D.piezas[k], [clave, x, y, z, rz, lado] = muebles.lugares[modelo][j], M = muebles.muebles[clave], [cuarto, juego] = datos.lugares[modelo][j], T = CAJONES.puertas[M.clase] || CAJONES.puertas.otra;
    const m = matrizDe(p.e, p.n, p.h, p.mira, 1, new THREE.Matrix4()).multiply(_m2.makeRotationY(degToRad(rz)).setPosition(x, z, -y));
    const l = M.f.map((f, n) => {
      let [tipo, x0, x1, z0, z1, yf, mat, jala] = f; let xj = jala?.[3] ?? (x0 + x1) / 2;
      if (lado < 0) { [x0, x1] = [-x1, -x0]; xj = -xj; tipo = tipo === 'i' ? 'd' : tipo === 'd' ? 'i' : tipo; }      // el mueble espejeado se abre al revés, pero sus cosas no se voltean (se leerían al revés)
      const xc = (x0 + x1) / 2, c = { id: `${id}:${n}`, clase: M.clase, clave, n, tipo, cajon: tipo === 'c', w: x1 - x0, h: z1 - z0, mat, fondo: M.fondo, T: tipo === 'c' ? CAJONES.cajon : T, m, jala: jala ? { x: xc - xj, y: jala[1] - z0, largo: jala[0], mat: jala[2] } : null,
        bisagra: tipo === 'c' ? 0 : tipo === 'i' ? 1 : -1,             // de qué lado de quien mira queda la bisagra (x del mueble crece hacia su izquierda)
        caja: [x0 - 0.0015, yf - 0.025, z0 - 0.0015, x1 + 0.0015, yf + 0.05, z1 + 0.0015], G: new THREE.Matrix4().multiplyMatrices(m, _m.makeRotationY(Math.PI).setPosition(xc, z0, -yf)), pos: new THREE.Vector3(), enSitio: new THREE.Vector3(), fuera: new THREE.Vector3(),
        cual: datos.juegos[juego][n], v: (cuarto + k) % VUELTAS, uso: 0, k: 0, meta: 0, sale: 0, ocupada: false, armada: false, grupo: null, movil: null, cosas: [], lejos: false, usado: 0 };
      if (typeof c.cual !== 'number') c.cual = c.cual[c.v];
      c.cont = datos.cajones[c.cual];
      c.sale = c.cajon ? Math.min(c.cont.D + 0.02, c.cont.d + 0.045) : 0;
      _v.set(clamp(c.jala ? c.jala.x : 0, -c.w / 2, c.w / 2), Math.min(c.jala ? c.jala.y : c.h / 2, c.h), 0.02); c.enSitio.copy(_v).applyMatrix4(c.G); c.pos.copy(c.enSitio);
      if (c.cajon) _v.z += c.sale; else { const a = degToRad(c.T.gira || 100); _v.x -= c.bisagra * c.w / 2; _v.set(c.bisagra * c.w / 2 + _v.x * Math.cos(a), _v.y, Math.abs(_v.x) * Math.sin(a)); }
      c.fuera.copy(_v).applyMatrix4(c.G); c.hacia = new THREE.Vector3(0, 0, 1).transformDirection(c.G);
      c.it = { pos: c.pos, radio: c.T.radio || 1.75, punto: true, deCajon: true, cajon: c, texto: () => c.ocupada || mano ? '' : c.T.texto[c.uso], accion: () => usa(c) };
      return c;
    });
    frentes.set(id, l); return l;
  }

  // ── Armar uno: hueco, frente, forro y cosas ──────────────────────────────────────────────────
  async function arma(c) {
    const q = c.cont, F = CAJONES.forros[q.f], ids = [...new Set(q.o.map(o => o[0]))], piezas = await Promise.all(ids.map(cosaDe)), de = new Map(ids.map((id, i) => [id, piezas[i]]));
    await tesoro().impresos.userData.llega; await respira();             // con las etiquetas ya puestas: un libro no aparece en negro
    const quieto = [], movil = [], pon = (l, v, sombra, m = I4) => l.push({ v, m, sombra }), w = c.w / 2, W = q.w / 2, H = c.h, madera = F.madera || '#baa589';
    const cosas = q.o.map(([id, x, y, z, rz, s], i) => ({ i, id, s, m: new THREE.Matrix4().compose(_v.set(x, z, -y), _q.setFromAxisAngle(Y, degToRad(rz)), _w.set(s, s, s)), p: de.get(id) }));
    // Dónde le hace sombra cada cosa al forro: su huella, girada
    const huellas = cosas.map(o => { const k = datos.cosas[o.id].c; return { inv: o.m.clone().invert(), x0: k[0], x1: k[3], z0: -k[4], z1: -k[1], y: o.m.elements[13], s: o.s }; });
    const bajoCosas = (x, y, z) => { let a = 0; for (const h of huellas) { if (Math.abs(y - h.y) > 0.03) continue; _u.set(x, y, z).applyMatrix4(h.inv); const d = Math.hypot(Math.max(h.x0 - _u.x, 0, _u.x - h.x1), Math.max(h.z0 - _u.z, 0, _u.z - h.z1)) * h.s; a += 0.55 * Math.exp(-d / 0.011); } return 1 - Math.min(0.62, a); };
    if (c.cajon) {
      const T = q.D + 0.028, z0 = -FRENTES - 0.002, z1 = -0.020 - q.d, t = 0.010, alto = H - 0.016, hondo = (x, y, z) => 0.16 + 0.40 * Math.exp(z / 0.10);
      // El hueco del mueble, oscuro hacia el fondo
      for (const [a, b, d, e, f, g] of [[-w, -w + 0.004, 0, H, -T - 0.02, -0.001], [w - 0.004, w, 0, H, -T - 0.02, -0.001], [-w, w, 0, 0.004, -T - 0.02, -0.001], [-w, w, H - 0.004, H, -T - 0.02, -0.001], [-w, w, 0, H, -T - 0.024, -T - 0.02]]) pon(quieto, tabla6(a, b, d, e, f, g, 'madera_obj', '#8a7256'), hondo);
      pon(quieto, tabla6(-W + 0.02, W - 0.02, H - 0.009, H - 0.005, -0.016, -0.009, 'luz_pantalla', '#ffe2b4'), null);        // su tira de luz, arriba, donde sólo se ve si te agachas
      // La caja: costados, espalda y contrafrente
      const orilla = (x, y) => 0.62 + 0.38 * suave(clamp((y - q.p) / Math.max(0.01, alto - q.p), 0, 1));
      for (const s of [-1, 1]) pon(movil, tabla6(s < 0 ? -W - t : W, s < 0 ? -W : W + t, 0.008, alto, -T, z0, 'madera_obj', madera), orilla);
      pon(movil, tabla6(-W, W, 0.008, alto, -T, -T + t, 'madera_obj', madera), orilla); pon(movil, tabla6(-W, W, 0.008, alto, z0 - 0.006, z0, 'madera_obj', madera), orilla);
      // El forro y las divisiones; si la charola es corta, atrás va su tapa
      const pared = (x, z) => 0.42 * (Math.exp(-(W - Math.abs(x)) / 0.014) + Math.exp(-Math.min(z0 - 0.006 - z, z - z1) / 0.014));
      pon(movil, forro(-W, W, z1, z0 - 0.006, q.p, F.tela, F.color), (x, y, z) => Math.max(0.30, bajoCosas(x, y, z) - pared(x, z) * 0.7));
      const alta = q.p + q.h, medio = 0.020 + q.d / 2;
      if (T + z1 > 0.03) { pon(movil, tabla6(-W, W, alta - 0.006, alta, -T + t, z1, 'madera_obj', madera), (x, y, z) => 0.82 - 0.40 * Math.exp((-T + t - z) / 0.03)); pon(movil, tabla6(-W, W, q.p, alta, z1, z1 + 0.004, 'madera_obj', madera), orilla); }
      const div = 0.0022, tabique = F.tabique || F.color, telaT = F.tabique ? 'madera_obj' : F.tela, bajo = (x, y) => 0.60 + 0.40 * suave(clamp((y - q.p) / q.h, 0, 1));
      for (const [xa, ya, xb, yb] of q.k) { const za = -ya - medio, zb = -yb - medio; pon(movil, xa === xb ? tabla6(xa - div, xa + div, q.p, alta, Math.min(za, zb), Math.max(za, zb), telaT, tabique) : tabla6(xa, xb, q.p, alta, za - div, za + div, telaT, tabique), bajo); }
    } else {
      const T = q.d + 0.055, g = 0.012, hondo = (x, y, z) => (F.claro ? 0.72 : 0.42) + (F.claro ? 0.28 : 0.50) * Math.exp(z / 0.22), k = F.madera || F.color, mt = F.tela;
      for (const [a, b, d, e, f, h] of [[-w, -W, 0, H, -T, -0.001], [W, w, 0, H, -T, -0.001], [-W, W, 0, 0.012, -T, -0.001], [-W, W, H - 0.012, H, -T, -0.001], [-w, w, 0, H, -T - g, -T]]) pon(quieto, tabla6(a, b, d, e, f, h, mt, k), hondo);
      pon(quieto, forro(-W, W, -T, -0.022, 0.0124, mt, k), (x, y, z) => hondo(x, y, z) * bajoCosas(x, y, z));
      for (const y of q.e || []) { if (F.vidrio) pon(quieto, tabla6(-W, W, y, y + 0.008, -T, -0.026, 'cristal')); else pon(quieto, tabla6(-W, W, y, y + 0.018, -T, -0.026, mt, k), hondo); pon(quieto, forro(-W, W, -T, -0.026, y + 0.0184, mt, k), (x, yy, z) => hondo(x, yy, z) * bajoCosas(x, yy, z)); }
      if (q.t) { const b = new THREE.CylinderGeometry(0.012, 0.012, W * 2, 14); b.rotateZ(Math.PI / 2); b.translate(0, q.t, -0.030 - q.d / 2); pon(quieto, viste(b, 'laton'), null); }
      if (F.luz) for (const y of [H - 0.016, ...(q.e || []).map(n => n - 0.004)]) pon(quieto, tabla6(-W + 0.03, W - 0.03, y, y + 0.003, -0.050, -0.040, 'luz_pantalla', '#fff1d8'), null);
      // La hoja va en el marco de su bisagra
      const b0 = c.bisagra * w, xa = Math.min(0, -c.bisagra * c.w), xb = Math.max(0, -c.bisagra * c.w);
      pon(movil, tabla6(xa + 0.0015, xb - 0.0015, 0.0015, H - 0.0015, -0.0205, -0.018, F.claro ? 'satinado' : 'madera_obj', F.dentro || '#a08a6c'), null); c.eje = b0;
      // Bisagras de cazoleta: la taza hundida en la hoja, su brazo, y la base atornillada al costado. Dos en una puerta baja, cinco en un clóset
      const nb = H < 0.6 ? 2 : H < 1.1 ? 3 : H < 1.7 ? 4 : 5, sb = -c.bisagra, orilla = Math.min(0.11, H * 0.18);
      for (let i = 0; i < nb; i++) {
        const y = orilla + i * (H - 2 * orilla) / (nb - 1), caja = (l, x0, x1, dy, z0, z1, mt, color) => pon(l, tabla6(Math.min(sb * x0, sb * x1), Math.max(sb * x0, sb * x1), y - dy, y + dy, z0, z1, mt, color), null, l === quieto ? new THREE.Matrix4().makeTranslation(b0, 0, 0) : I4);
        const taza = new THREE.CylinderGeometry(0.0175, 0.0175, 0.0016, 20); taza.rotateX(Math.PI / 2); taza.translate(sb * 0.0225, y, -0.0213); pon(movil, viste(taza, 'acero_cepillado'), null);
        const hueco = new THREE.CylinderGeometry(0.0125, 0.0125, 0.0006, 16); hueco.rotateX(Math.PI / 2); hueco.translate(sb * 0.0225, y, -0.0223); pon(movil, viste(hueco, 'satinado', '#3a3a3c'), null);
        caja(movil, 0.0165, 0.0285, 0.026, -0.0216, -0.0205, 'acero_cepillado'); caja(movil, 0.003, 0.024, 0.0065, -0.0262, -0.0224, 'acero_cepillado');          // orejas y brazo
        caja(quieto, 0.0125, 0.0225, 0.0075, -0.088, -0.014, 'acero_cepillado'); caja(quieto, 0.0120, 0.0145, 0.024, -0.074, -0.044, 'acero_cepillado');           // cuerpo y base
        for (const z of [-0.080, -0.030]) caja(quieto, 0.0225, 0.0231, 0.0022, z - 0.0022, z + 0.0022, 'satinado', '#2c2c2e');                                       // sus dos tornillos de ajuste
      }
      if (c.mat === 'vidrio_oscuro' || F.canto) for (const [a, b, d, e] of [[xa, xb, 0, 0.02], [xa, xb, H - 0.02, H], [xa, xa + 0.02, 0, H], [xb - 0.02, xb, 0, H]]) pon(movil, tabla6(a, b, d, e, -0.028, -0.0202, 'satinado', '#2a2a2c'), null);
    }
    // La jaladera, igual que la del mueble
    if (c.jala) {
      const J = c.jala, x = J.x - (c.cajon ? 0 : c.eje), parada = !c.cajon, dx = (parada ? 0.012 : J.largo) / 2, dy = (parada ? J.largo : 0.012) / 2, mt = J.mat === 'acero' ? 'acero_cepillado' : J.mat;
      pon(movil, porFuera(tabla6(x - dx, x + dx, J.y - dy, J.y + dy, 0.018, 0.030, mt)), null);
      for (const s of [-1, 1]) { const px = parada ? x : x + s * J.largo * 0.36, py = parada ? J.y + s * J.largo * 0.36 : J.y; pon(movil, porFuera(tabla6(px - 0.004, px + 0.004, py - 0.004, py + 0.004, 0, 0.02, mt)), null); }
    }
    // Las cosas, cada una con su tramo para poder sacarla
    const suyos = c.cajon ? movil : quieto, piso = c.cajon ? q.p : 0, tapa = c.cajon ? Math.max(0.02, H - q.p) : 1;
    for (const o of cosas) [o.p.fijo, ...o.p.partes].forEach((l, k) => { if (k && datos.cosas[o.id].p?.[k - 1]?.n === 'foco') return; for (const v of l) suyos.push({ v, m: new THREE.Matrix4().multiplyMatrices(o.m, v.m), de: o.i, sombra: c.cajon ? (x, y) => 0.66 + 0.34 * suave(clamp((y - piso) / Math.min(0.05, tapa), 0, 1)) : (x, y, z) => 0.70 + 0.30 * suave(clamp((z + q.d) / q.d, 0, 1)) });
    });
    await respira();
    const g = new THREE.Group(); g.name = `cajon:${c.clase}`; g.matrixAutoUpdate = false; g.matrix.copy(c.G); g.visible = false;
    const h = new THREE.Group(); h.matrixAutoUpdate = false; g.add(h);
    const jq = await junta(quieto, respira), jm = await junta(movil, respira); for (const m of mallas(jq)) g.add(m); for (const m of mallas(jm)) h.add(m);
    const a = c.cajon ? -w : Math.min(0, -c.bisagra * c.w), frente = new THREE.Mesh(enMetros(new THREE.BoxGeometry(c.w - 0.003, H - 0.003, FRENTES + 0.0004).translate(a + w, H / 2, -FRENTES / 2 + 0.0004)), materialSuelto(c.mat)); frente.receiveShadow = true; frente.matrixAutoUpdate = false; h.add(frente);
    if (!c.cajon) frente.castShadow = true;
    c.grupo = g; c.movil = h; c.tramos = (c.cajon ? jm : jq).tramos; c.donde = c.cajon ? h : g;
    c.cosas = cosas.map(o => cosaPuesta(c, o));
    acomoda(c); await U.estrena(g); g.visible = false;
    c.armada = true; armados.push(c); suelta1();
  }
  const I4 = new THREE.Matrix4();
  const mallas = j => { const l = []; for (const [k, m] of [['tesoro', tesoro], ['cristal', tesoroCristal]]) if (j[k]) { const x = new THREE.Mesh(j[k], m()); x.name = k; x.matrixAutoUpdate = false; x.receiveShadow = k === 'tesoro'; if (k === 'cristal') x.renderOrder = 2; l.push(x); } return l; };
  /** Los cerrados hace más tiempo sueltan su malla: se vuelven a armar en un momento si alguien regresa. */
  function suelta1() {
    while (armados.length > GUARDADOS) { let i = -1; for (let n = 0; n < armados.length; n++) if (!armados[n].uso && !armados[n].k && !armados[n].ocupada && mano?.o.c !== armados[n] && (i < 0 || armados[n].usado < armados[i].usado)) i = n; if (i < 0) return; desarma(armados.splice(i, 1)[0]); }
  }
  function desarma(c) { c.grupo.traverse(o => o.geometry?.dispose()); c.grupo.removeFromParent(); c.grupo = c.movil = c.tramos = c.donde = null; c.cosas = []; c.armada = false; }

  /** Coloca la parte que se mueve según `c.k`. */
  function acomoda(c) {
    if (c.cajon) { c.movil.position.z = c.sale * (c.uso ? rebasa(c.k) : suave(c.k)); }
    else { const a = degToRad(c.T.gira || 100) * suave(c.k); c.movil.position.set(c.eje, 0, 0); c.movil.rotation.y = c.bisagra * a; }
    c.movil.updateMatrix(); c.pos.lerpVectors(c.enSitio, c.fuera, c.k);
  }

  // ── Abrir y cerrar ───────────────────────────────────────────────────────────────────────────
  let turno = 0;
  async function usa(c, sinRuido = false) {
    if (c.ocupada) return false;
    if (!c.armada) { c.ocupada = true; U.prepara?.(...c.T.suena); try { await arma(c); } catch (e) { console.error('[cajones]', c.id, e); return false; } finally { c.ocupada = false; } }
    if (!c.uso) {                                                      // el séptimo cierra al más viejo, despacito
      while (abiertos.length >= recortes.CUPO) cierra(abiertos[0]);
      c.uso = 1; abiertos.push(c); recortes.pon(c.id, c.m, c.caja, c.fondo); c.grupo.visible = true; c.lejos = false; usadas.abiertos++;
    } else { if (mano?.o.c === c) suelta(true); c.uso = 0; abiertos.splice(abiertos.indexOf(c), 1); }
    c.meta = c.uso; c.usado = ++turno; if (!vivas.includes(c)) vivas.push(c);
    if (!sinRuido) U.toca(c.T.suena[c.uso ? 0 : 1], c.pos, 0.65, c.cajon ? 1.06 - 0.16 * Math.min(1, c.w) : 1);
    refresca = 0; return true;
  }
  const cierra = c => { if (c.uso) usa(c, true); };
  function mueve(c, dt) {
    const p = dt / (c.T.dura || 0.7); c.k = c.meta > c.k ? Math.min(c.meta, c.k + p) : Math.max(c.meta, c.k - p); acomoda(c);
    // Si el cajón te va a pegar en las rodillas, das un pasito atrás
    if (c.uso && c.k < 1 && !jugador.libre && !mundo.capas.yo?.sentado) { _v.copy(jugador.pos).sub(c.enSitio); const d = _v.x * c.hacia.x + _v.z * c.hacia.z, l = Math.abs(_v.x * c.hacia.z - _v.z * c.hacia.x), hasta = c.cajon ? c.sale + 0.22 : Math.min(0.62, c.w + 0.12); if (d < hasta && l < c.w / 2 + 0.25) { const e = Math.min(hasta - d, 0.9 * dt); jugador.pos.x += c.hacia.x * e; jugador.pos.z += c.hacia.z * e; } }
    if (c.k !== c.meta) return true;
    if (!c.uso) { c.grupo.visible = false; recortes.quita(c.id); suelta1(); }
    return false;
  }

  // ── Las cosas de adentro ─────────────────────────────────────────────────────────────────────
  function cosaPuesta(c, o) {
    const f = datos.cosas[o.id], k = f.c, x = { c, i: o.i, id: o.id, f, m: o.m, s: o.s, centro: new THREE.Vector3((k[0] + k[3]) / 2, k[2] + (k[5] - k[2]) * 0.7, -(k[1] + k[4]) / 2).applyMatrix4(o.m), pos: new THREE.Vector3(), fuera: false };
    x.it = { pos: x.pos, radio: 2.1, punto: true, fino: true, deCajon: true, cajon: c, cosa: x, texto: () => x.fuera || mano ? '' : 'Tomar ' + f.n, accion: () => toma(x) };
    return x;
  }
  /** Saca o regresa el tramo de una cosa en la malla del cajón (sin tocar a las demás). */
  function escondeTramo(x, si) {
    const c = x.c; if (!c.tramos) return;
    for (const [cual, i0, n] of c.tramos.get(x.i) || []) {
      const g = c.donde.children.find(h => h.name === cual).geometry, ix = g.index, guarda = (x.guarda ??= new Map());
      if (si) { guarda.set(i0 + cual, ix.array.slice(i0, i0 + n)); ix.array.fill(ix.array[i0], i0, i0 + n); } else { const a = guarda.get(i0 + cual); if (a) ix.array.set(a, i0); }
      ix.addUpdateRange(i0, n); ix.needsUpdate = true;
    }
    if (!si) x.guarda = null;
  }

  // ── En la mano ───────────────────────────────────────────────────────────────────────────────
  let mano = null, ficha = null, refresca = 0, arrastra = null;
  const soltar = { pos: new THREE.Vector3(), radio: 9, manda: true, deCajon: true, texto: () => mano && !mano.va ? 'Soltar ' + mano.o.f.n : '', accion: () => suelta() };
  const POSE = {}; const pose = a => POSE[a] ??= new THREE.Quaternion().setFromAxisAngle(X, a);
  /** Una cosa suelta: sus partes van en huesos, así que un abanico de diecisiete varillas sigue siendo una sola llamada. */
  async function cuerpo(x) {
    const p = await cosaDe(x.id), lista = p.fijo.map(v => ({ v, m: v.m, de: 0 })); p.partes.forEach((l, k) => l.forEach(v => lista.push({ v, m: v.m, de: k + 1 })));
    const j = await junta(lista, respira), g = new THREE.Group(), huesos = []; g.name = 'en la mano'; g.matrixAutoUpdate = false;
    for (let k = 0; k <= p.partes.length; k++) { const b = new THREE.Bone(); b.matrixAutoUpdate = false; huesos.push(b); g.add(b); }
    const esqueleto = new THREE.Skeleton(huesos, huesos.map(() => new THREE.Matrix4()));
    for (const [k, m] of [['tesoro', tesoro], ['cristal', tesoroCristal]]) if (j[k]) {
      const geo = j[k], n = geo.attributes.position.count, S = new Uint8Array(n * 4), P = new Uint8Array(n * 4); for (let i = 0; i < n; i++) P[i * 4] = 255;
      for (const [de, l] of j.tramos) for (const [cual, i0, m0] of l) if (cual === k && de) for (let i = i0; i < i0 + m0; i++) S[geo.index.array[i] * 4] = de;
      geo.setAttribute('skinIndex', new THREE.BufferAttribute(S, 4)); geo.setAttribute('skinWeight', new THREE.BufferAttribute(P, 4, true));
      const s = new THREE.SkinnedMesh(geo, m(true)); s.name = k; s.matrixAutoUpdate = false; s.frustumCulled = false; s.receiveShadow = k === 'tesoro'; s.bind(esqueleto, I4); if (k === 'cristal') s.renderOrder = 3; g.add(s);
      // Ya en la mano no se encaja en el mueble de enfrente: se dibuja en el primer tramo de la profundidad
      s.onBeforeRender = r => { if (mano?.k > 0.55) { const g = r.getContext(); camara.reversedDepth ? g.depthRange(0.90, 1) : g.depthRange(0, 0.10); } }; s.onAfterRender = r => r.getContext().depthRange(0, 1);
    }
    return { g, huesos, esqueleto };
  }
  async function toma(x) {
    if (mano || x.fuera || !x.c.uso) return false;
    const M = mano = { o: x, k: 0, meta: 1, va: true, t: 0, ge: 0, gmeta: 0, giro: new THREE.Quaternion(), vx: 0, vy: 0, vuelta: 0, vmeta: 0, desde: jugador.pos.clone(), sentado: !!mundo.capas.yo?.sentado, uso: 0, foco: 0, aguja: 0, vel: 0, zoom: 0, fov: 0, nota: 0, cuerpo: null };
    let c; try { c = await cuerpo(x); await U.estrena(c.g); } catch (e) { console.error('[cajones]', x.id, e); if (mano === M) mano = null; return false; }
    if (mano !== M) { c.g.traverse(o => o.geometry?.dispose()); c.g.removeFromParent(); return false; }
    M.cuerpo = c; M.va = false; escondeTramo(x, true); x.fuera = true; usadas.tomadas++;
    // Cuánto se acerca: lo chico, más; en un celular parado, tantito más lejos para que quepa
    const k = x.f.c, ancho = Math.max(0.05, k[3] - k[0]) * x.s, hondo = Math.max(k[4] - k[1], k[5] - k[2]) * x.s, tan = Math.tan(degToRad(camara.fov / 2)); M.cerca = clamp(Math.max(hondo / (1.05 * tan), ancho / (1.25 * tan * Math.min(1.5, camara.aspect))), 0.20, 1.05) + (x.f.gracia === 'abanico' ? 0.22 : 0.03);   // el abanico crece al abrirse
    M.cen = new THREE.Vector3((k[0] + k[3]) / 2, (k[2] + k[5]) / 2, -(k[1] + k[4]) / 2);
    // Cómo se enseña: lo que se guarda acostado se levanta, lo plano se inclina de cara, lo que va parado se queda parado. Las del catálogo miran al otro lado
    const an = k[3] - k[0], ho = k[4] - k[1], al = k[5] - k[2]; M.atras = !x.f.g; M.pose = M.atras ? pose(al > 0.5 * Math.max(an, ho) ? -0.18 : -1.05) : pose(x.f.mano === 'pie' ? (ho > 1.25 * al ? 1.42 : 0.18) : 1.22);
    U.toca('tela_mano', x.pos, 0.35); jugador.desvia = desvia; if (!general.includes(soltar)) general.push(soltar); pinta(); if (!sinAvisos) muestraFicha(x.f); return true;
  }
  /** Regresa sola a su lugar. `ya` = sin esperar (se cerró el cajón o se fue lejos). */
  function suelta(ya = false) {
    const M = mano; if (!M) return false; if (M.va) { mano = null; return true; }
    M.meta = 0; M.gmeta = 0; M.uso = 0; M.zoomMeta = 0; if (ficha) ficha.classList.remove('ve'); arrastra = null; jugador.desvia = null;
    if (ya) { M.k = 0; llega(M); }
    return true;
  }
  function llega(M) {
    escondeTramo(M.o, false); M.o.fuera = false; if (M.fov) { camara.fov = M.fov; camara.updateProjectionMatrix(); U.lente(0); }
    M.cuerpo.g.traverse(o => o.geometry?.dispose()); M.cuerpo.esqueleto.dispose(); M.cuerpo.g.removeFromParent(); if (mano === M) mano = null; const i = general.indexOf(soltar); if (i >= 0) general.splice(i, 1); refresca = 0; suelta1();
  }
  const general = mundo.interacciones;

  /** Lo que hace la cosa: la primera vez, sola al llegar a la mano; después, con cada toque. */
  function gracia(M, primera) {
    const f = M.o.f, g = f.gracia; if (!f.p?.some(p => p.a || p.c) && !g) { if (f.sonido && primera) U.toca(f.sonido, M.cuerpo.g.position, 0.5); return; }
    const abre = f.p?.some(p => p.a || p.c); if (abre && (g !== 'rocia' || primera)) M.gmeta = M.gmeta && g !== 'abanico' ? 0 : 1; if (abre && g === 'abanico' && !primera) M.uso = 1.6;
    if (g === 'rocia') M.nota = primera ? 0.7 : 0.05; if (g === 'voltea' && !primera) M.vmeta += Math.PI; if (g === 'gira' && !primera) M.uso = M.uso ? 0 : 1;
    if (g === 'prende') M.uso = M.uso ? 0 : 1; if (g === 'mece' || g === 'muele' || g === 'suena') M.uso = g === 'suena' ? 4.2 : 1.7; if (g === 'lupa' && !primera) { M.zoomMeta = M.zoomMeta ? 0 : 1; }
    const son = g === 'prende' && !M.uso ? 'soplido' : f.sonido || (abre ? (M.gmeta ? 'abre_caja' : 'cierra_caja') : null); if (son && g !== 'rocia' && !(son === 'reloj' && !primera)) U.toca(son, M.cuerpo.g.position, son === 'reloj' ? 0.35 : 0.55);
  }

  const _p = new THREE.Vector3(), _d = new THREE.Vector3(), _qa = new THREE.Quaternion(), _qb = new THREE.Quaternion(), _sa = new THREE.Vector3();
  function enMano(M, dt, t) {
    const x = M.o, f = x.f, c = x.c, G = M.cuerpo, p = dt / 0.62; M.t += dt; M.k = M.meta ? Math.min(1, M.k + p) : Math.max(0, M.k - p);
    if (!M.vista && M.k > 0.8 && M.meta) { M.vista = true; gracia(M, true); }
    // De dónde sale: su lugar exacto en el cajón, aunque el cajón se mueva
    _m.copy(c.G); if (c.cajon) _m.multiply(c.movil.matrix); _m.multiply(x.m).decompose(_p, _qa, _sa);
    const u = suave(M.k), arriba = Math.sin(Math.PI * u) * 0.07;
    // Hacia dónde va: enfrente de los ojos, un poco abajo. Gira con la inercia que le dejó la mano
    camara.getWorldQuaternion(_q); M.vx = damp(M.vx, 0, 5, dt); M.vy = damp(M.vy, 0, 5, dt);
    if (M.meta) { if (M.vx || M.vy) { _q2.setFromEuler(_e.set(M.vy * dt, M.vx * dt, 0)); M.giro.premultiply(_q2).normalize(); } } else M.giro.slerp(_q2.identity(), 1 - Math.exp(-dt * 9));
    M.vuelta = damp(M.vuelta, M.meta ? M.vmeta : Math.round(M.vuelta / (2 * Math.PI)) * 2 * Math.PI, 7, dt);
    if (f.gracia === 'gira' && M.uso && M.meta) M.vmeta += dt * 0.9; const mece = (f.gracia === 'mece' || f.gracia === 'abanico') && M.uso > 0 ? Math.sin(M.t * 15) * 0.16 * Math.min(1, M.uso) : 0;
    _qb.copy(_q).multiply(M.giro).multiply(_q2.setFromAxisAngle(Y, M.vuelta + (M.atras ? Math.PI : 0))); if (mece) _qb.multiply(_q2.setFromAxisAngle(Z, mece)); _qb.multiply(M.pose);
    const respiro = Math.sin(t * 1.1) * 0.0016; _d.set(0, M.cerca * 0.085 + respiro, -M.cerca).applyQuaternion(_q).add(camara.position); _d.sub(_v.copy(M.cen).multiplyScalar(M.o.s).applyQuaternion(_qb));
    const g = G.g; g.position.copy(_p).lerp(_d, u); g.position.y += arriba; g.quaternion.copy(_qa).slerp(_qb, u); g.scale.copy(_sa); g.updateMatrix(); g.matrixWorldNeedsUpdate = true;
    // Sus partes
    M.ge = M.gmeta ? Math.min(1, M.ge + dt / 0.75) : Math.max(0, M.ge - dt / 0.4); if (M.uso > 1) { M.uso -= dt; if (M.uso <= 1) M.uso = 0; }
    const PZ = f.p || VACIO; for (let i = 0; i < PZ.length; i++) {
      const q = PZ[i], b = G.huesos[i + 1], tarda = q.t || 0, e = suave(clamp((M.ge - tarda) / (1 - tarda), 0, 1)); let a = (q.a || 0) * e, s = 1;
      if (q.n === 'hora') a = -((mundo.amb.hora % 12) / 12) * 360; else if (q.n === 'min') a = -(mundo.amb.hora % 1) * 360; else if (q.n === 'seg') { const n = (mundo.reloj.t % 60), pica = Math.floor(n) + Math.min(1, (n % 1) * 9); a = -pica * 6; }
      else if (q.n === 'aguja') { _q2.copy(g.quaternion).invert(); _v.set(0, 0, -1).applyQuaternion(_q2); const quiere = Math.atan2(-_v.x, -_v.z), falta = Math.atan2(Math.sin(quiere - M.aguja), Math.cos(quiere - M.aguja)); M.vel += (falta * 38 - M.vel * 3.4) * Math.min(dt, 0.04); M.aguja += M.vel * Math.min(dt, 0.04); a = M.aguja * 180 / Math.PI; }
      else if (q.n === 'gira') { M.rueda = (M.rueda || 0) + dt * (f.gracia === 'rueda' ? 40 : M.uso ? (f.gracia === 'muele' ? 300 : 70) : 0) * (M.k > 0.9 ? 1 : 0); if (!M.meta) M.rueda *= Math.exp(-dt * 8); a = M.rueda; }
      else if (q.n === 'foco') s = M.uso ? 1 + 0.10 * Math.sin(M.t * 11) * (f.sonido === 'clic' ? 0 : 1) : 0.0001;
      _q2.setFromAxisAngle(_u.fromArray(q.e || EJE), degToRad(a)); _w.fromArray(q.p); b.matrix.compose(_v.copy(_w), _q2, _sa.setScalar(s)); _w.negate(); _m2.makeTranslation(_w.x, _w.y, _w.z); b.matrix.multiply(_m2);
      if (q.c) { b.matrix.elements[12] += q.c[0] * e; b.matrix.elements[13] += q.c[1] * e; b.matrix.elements[14] += q.c[2] * e; }
      b.matrixWorldNeedsUpdate = true;
    }
    // Rociar, notas al aire, mirar de cerca
    if (M.nota > 0 && f.gracia === 'rocia' && (M.nota -= dt) <= 0 && M.meta) { _v.fromArray(f.sale || EJE).applyMatrix4(g.matrix); _w.set(0, 0.10, -1).applyQuaternion(_q); U.toca('rocio', _v, 0.6); for (let i = 0; i < 54; i++) U.sopla('vapor', _v.x, _v.y, _v.z, _w.x * (0.5 + U.r() * 0.5) + (U.r() - 0.5) * 0.26, _w.y * 0.4 + (U.r() - 0.5) * 0.22, _w.z * (0.5 + U.r() * 0.5) + (U.r() - 0.5) * 0.26, 0.45 + U.r() * 0.55, 0.004 + U.r() * 0.006, i * 0.004); }
    if (f.gracia === 'suena' && M.uso > 1 && M.meta && (M.nota -= dt) <= 0) { M.nota = 0.42; _v.fromArray(f.sale || EJE).applyMatrix4(g.matrix); U.sopla('nota', _v.x + (U.r() - 0.5) * 0.05, _v.y, _v.z, (U.r() - 0.5) * 0.05, 0.10, (U.r() - 0.5) * 0.05, 1.9, 0.020, 0); }
    if (f.gracia === 'lupa') { const z = M.zoomMeta || 0; if (z !== M.zoom || M.zoom) { if (!M.fov) M.fov = camara.fov; M.zoom = z ? Math.min(1, M.zoom + dt / 0.5) : Math.max(0, M.zoom - dt / 0.35); const cerca = x.id === 'lupa' ? 24 : 12, e = suave(M.zoom); camara.fov = M.fov + (cerca - M.fov) * e; camara.updateProjectionMatrix(); U.lente(e); g.visible = e < 0.35; if (!M.zoom) M.fov = 0; } }
    if (!M.meta && M.k <= 0) llega(M);
  }
  const VACIO = [], EJE = [0, 1, 0];

  // ── El dedo y el ratón ───────────────────────────────────────────────────────────────────────
  /** Mientras hay algo en la mano, arrastrar lo gira en vez de voltear la cabeza. Con el ratón, apretando el botón; con el dedo, siempre. */
  function desvia(dx, dy, dedo) {
    if (!mano?.vista || !mano.meta || mano.zoomMeta) return false; if (!dedo && !arrastra) return false;
    const s = dedo ? 0.010 : 0.007; _q2.setFromEuler(_e.set(dy * s, dx * s, 0)); mano.giro.premultiply(_q2).normalize(); mano.vx = dx * s * 22; mano.vy = dy * s * 22; if (arrastra) arrastra.d += Math.abs(dx) + Math.abs(dy); return true;
  }
  const oye = (que, f, donde = dom) => { donde.addEventListener(que, f, { passive: true }); oidos.push(() => donde.removeEventListener(que, f)); }, oidos = [];
  oye('mousedown', () => { if (mano?.vista && document.pointerLockElement) arrastra = { d: 0 }; });
  oye('mouseup', () => { const a = arrastra; arrastra = null; if (a && mano?.vista && a.d < 5) gracia(mano, false); }, window);
  let dedo = null;
  oye('touchstart', e => { const t = e.changedTouches[0]; dedo = e.touches.length === 1 ? { x: t.clientX, y: t.clientY, t: performance.now() } : null; });
  oye('touchend', e => { const t = e.changedTouches[0], d = dedo; dedo = null; if (d && performance.now() - d.t < 280 && Math.hypot(t.clientX - d.x, t.clientY - d.y) < 12) toque(t.clientX, t.clientY); });
  /** Un toque en la pantalla: con algo en la mano, que haga su gracia; si no, toma o abre lo que quedó bajo el dedo. */
  function toque(px, py) {
    if (mano) { if (mano.vista) gracia(mano, false); return !!mano; }
    let mejor = null, dm = 46; const prueba = (it, bono) => { if (!it.texto()) return; _v.copy(it.pos).project(camara); if (_v.z > 1) return; const d = Math.hypot((_v.x + 1) / 2 * innerWidth - px, (1 - _v.y) / 2 * innerHeight - py) - bono; if (d < dm) { dm = d; mejor = it; } };
    for (const it of general) if (it.cajon) prueba(it, it.cosa ? 6 : 0); mejor?.accion(); return !!mejor;
  }
  function muestraFicha(f) {
    if (!ficha) { ficha = document.createElement('div'); ficha.className = 'ficha-cosa'; ficha.setAttribute('role', 'status'); ficha.innerHTML = '<b></b><span></span><i></i>'; ui.append(ficha); }
    const [b, s, i] = ficha.children; b.textContent = f.n.replace(/^(el|la|los|las) /, '').replace(/^./, x => x.toUpperCase()); s.textContent = f.t; i.textContent = (f.p || f.gracia) ? (tactil ? 'Arrastra para girar · toca para que haga lo suyo' : 'Aprieta y arrastra para girar · clic para que haga lo suyo') : (tactil ? 'Arrastra para girar' : 'Aprieta y arrastra para girar');
    ficha.classList.add('ve');
  }

  // ── Qué hay cerca (cuatro veces por segundo) ─────────────────────────────────────────────────
  const cerca = [];
  let visto = -9;
  function pinta() { for (const c of abiertos) for (const x of c.cosas) if (!x.fuera) x.pos.copy(x.centro).applyMatrix4(c.cajon ? _m.multiplyMatrices(c.G, c.movil.matrix) : c.G); }
  function busca(cam) {
    const yo = jugador.pos; cerca.length = 0;
    if (mano && !mano.va) { const M = mano; if (M.meta && (Math.hypot(yo.x - M.desde.x, yo.z - M.desde.z) > 1.7 || jugador.libre || !!mundo.capas.yo?.sentado !== M.sentado || M.o.c.lejos)) suelta(); general.push(soltar); }
    for (const c of abiertos) {
      const lejos = c.enSitio.distanceToSquared(cam) > SE_VE * SE_VE || Math.abs(c.enSitio.y - cam.y) > 4; if (lejos === c.lejos) continue;
      c.lejos = lejos; c.grupo.visible = !lejos; if (lejos) recortes.quita(c.id); else recortes.pon(c.id, c.m, c.caja, c.fondo);
    }
    if (jugador.libre) return;
    for (let k = 0; k < D.piezas.length; k++) {
      const p = D.piezas[k], R = CAJONES.hasta[p.tipo]; if (!R) continue; const dx = yo.x - p.e, dz = -yo.z - p.n; if (dx * dx + dz * dz > R * R || Math.abs(yo.y - p.h) > 24) continue;
      if (!datos) { if (falla > 0) falla--; else if (mundo.reloj.t > 5) pideTablas(); return; }
      const modelo = modeloDe(p), l = muebles.lugares[modelo]; if (!l) continue; aLocal(p, yo, _l);
      for (let j = 0; j < l.length; j++) { const q = l[j], a = q.centro ??= centroDe(q); if (Math.abs(a.x - _l.x) > ALCANCE + a.r || Math.abs(a.y - _l.y) > ALCANCE + a.r || Math.abs(q[3] - _l.z) > 1.4) continue; for (const c of deMueble(k, modelo, j)) cerca.push(c); }
    }
    if (mano) return; pinta();
    for (const c of cerca) {
      const x = c.pos.x - yo.x, z = c.pos.z - yo.z; if (x * x + z * z > 4.6 || (yo.x - c.enSitio.x) * c.hacia.x + (yo.z - c.enSitio.z) * c.hacia.z < 0.02) continue;      // sólo de los que tienes enfrente, no los de espaldas
      if (!c.uso && mundo.colisiones?.tapado(cam, c.enSitio, 0.35)) continue;
      general.push(c.it); if (c.uso) for (const o of c.cosas) general.push(o.it);
    }
  }
  return {
    usadas, abiertos, busca, usa, toma, suelta, toque, pideTablas, desvia, gracia: () => mano && gracia(mano, false),
    get mano() { return mano; }, get cerca() { return cerca; }, get datos() { return datos; }, get muebles() { return muebles; }, get listo() { return !!datos; }, frente: deMueble,
    /** El frente número `n` del mueble `clase` (o de la clave exacta, «buro_el.0») en el primer edificio que tenga uno; `cual` = el siguiente. Para pruebas y guiones: antes, `await pideTablas()`. */
    una(clase, n = 0, cual = 0) {
      for (let k = 0; k < D.piezas.length; k++) { const modelo = modeloDe(D.piezas[k]), l = CAJONES.hasta[D.piezas[k].tipo] && muebles.lugares[modelo]; if (l) for (let j = 0; j < l.length; j++) { const c = muebles.muebles[l[j][0]].clase; if ((c === clase || l[j][0] === clase) && cual-- === 0) return deMueble(k, modelo, j)[n]; } }
      return null;
    },
    /** Cuántos muebles y frentes hay en toda la isla. */
    cuenta() { let m = 0, f = 0; for (const p of D.piezas) { const l = CAJONES.hasta[p.tipo] && muebles.lugares[modeloDe(p)]; if (l) for (const q of l) { m++; f += muebles.muebles[q[0]].f.length; } } return { muebles: m, frentes: f }; },
    get moviendose() { return vivas.length + (mano ? 1 : 0); },
    actualiza(dt, t) {
      for (let i = vivas.length - 1; i >= 0; i--) if (!mueve(vivas[i], dt)) { vivas[i] = vivas[vivas.length - 1]; vivas.length--; }
      if (vivas.length) pinta();
      if (mano && !mano.va) enMano(mano, dt, t);
    },
    desmonta() { suelta(true); for (const f of oidos) f(); for (const c of [...abiertos]) recortes.quita(c.id); for (const c of armados) desarma(c); armados.length = abiertos.length = vivas.length = 0; frentes.clear(); vestidas.clear(); ficha?.remove(); jugador.desvia = null; },
  };
}
