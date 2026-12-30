// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de vanos: cortinas, velos, persianas enrollables y ventanales corredizos de toda la isla, con su motor, su cable y sus botones. No suenan.
// Dónde están y cómo son lo dicen las anclas `vano` y `mando` de cada edificio (herramientas/estudio/kit.py: cortinaje, persiana, ventanal, mando).
// Cómo se usa: un botón abre por completo y el otro cierra por completo. Si se vuelve a picar mientras corre, ahí se queda; si ya llegó al tope,
// el mismo botón la deja a la mitad. Hay dos botoneras por cuarto y las dos mandan lo mismo. Como quedó se recuerda en nucleo/estados.js (clase «v»).
// Costo: la tela y el cristal ya vienen en la malla del edificio y los corre el sombreador (materiales/mando.js); aquí sólo se escriben los números de los
// más cercanos que no estén como vienen de fábrica. Lo único que se dibuja aparte es lo que gira (tambores y rollos): dos llamadas, y sólo de cerca.
import * as THREE from 'three';
import { anclasMundo } from '../nucleo/anclas.js';
import { estados, idDe } from '../nucleo/estados.js';
import { vanos, TAPA, TAPAN } from '../materiales/mando.js';
import { material } from '../materiales/materiales.js';

const _RLR = 'Ricardo López Reyero', CELDA = 16, VE = 60, GIRA = 14, CUPO = 24, PASOS = 20;
const TIPO = { ventanal: 1, cortina: 3, persiana: 4, velo: 5 }, OPACA = { cortina: 0.94, velo: 0.38, persiana: 0.80 };
const VEL = { cortina: 0.75, velo: 0.75, persiana: 0.62, ventanal: 0.55 }, TARDA = 8;              // m/s, y lo más que puede tardar (s)
const TELA = 0.0007, TUBO = 0.021;                                                              // grueso del lino y radio del tubo: de ahí sale lo gordo del rollo
// Lo que dice cada columna de la botonera: [letrero, botón que abre, botón que cierra, cómo se nombra, qué hace cada uno, de lado?]
const COLUMNA = {
  cortina: ['cortinas', 'abrir', 'cerrar', 'las cortinas', 'Abrir', 'Cerrar', true], velo: ['velo', 'abrir', 'cerrar', 'el velo', 'Abrir', 'Cerrar', true],
  ventanal: ['ventanal', 'abrir', 'cerrar', 'el ventanal', 'Abrir', 'Cerrar', true], persiana: ['persianas', 'subir', 'bajar', 'las persianas', 'Subir', 'Bajar', false],
};
const PLACA = 0x2a2724, BOTON = 0xf1ece1, FILO = 0x8a6a44, LUZ = 0xffc98a;

export async function monta(mundo) {
  const rejilla = new Map(), porLugar = new Map(), porId = new Map(), clave = (x, z) => (Math.floor(x / CELDA) + 512) * 1024 + Math.floor(z / CELDA) + 512;

  // ── Qué hay ──────────────────────────────────────────────────────────────────────────────────
  const reposo = v => v.tipo === 'velo' ? (v.w - v.wo) / (v.h - v.wo) : 0;                        // qué tan cerrado viene de fábrica (0 abierto … 1 cerrado)
  /** Qué tan cerrado → el número que entiende el sombreador. */
  function valor(v, f) {
    if (v.tipo === 'persiana' || v.tipo === 'ventanal') return f * v.viaje;
    return (v.wo + f * (v.h - v.wo)) / v.w;
  }
  for (const a of await anclasMundo('vano')) {
    const g = THREE.MathUtils.degToRad(a.rumbo), solo = a.tipo === 'ventanal' && !a.par, ex = solo ? Math.sin(g) : Math.cos(g), ez = solo ? -Math.cos(g) : Math.sin(g);
    const v = { id: idDe('v', a), tipo: a.tipo, pos: a.pos, giro: -g, rumbo: g, ex, ez, h: a.h, w: a.w, wo: a.wo, n: a.n, m: a.m, lado: a.lado, zc: a.zc, a: a.a, b: a.b, viaje: a.viaje, par: a.par, q: a.q, z1: a.z1, pan: a.pan, an: a.an, alto: a.alto, lugar: a.lugar,
      f: 0, meta: 0, va: 0, corre: false, valor: 0, d: 0, ficha: null, hojas: null };
    v.reposo = v.f = v.meta = reposo(v);
    v.ficha = { pos: v.pos, ex, ez, tipo: TIPO[v.tipo], alto: v.tipo === 'ventanal' ? v.z1 : v.alto, c: v.tipo === 'ventanal' ? [a.a, a.b, 0, a.par] : v.tipo === 'persiana' ? [a.h, a.zc, a.a, 0] : [a.h, a.w, a.n, 0], valor: 0 };
    v.largo = v.tipo === 'persiana' ? v.viaje : v.tipo === 'ventanal' ? Math.abs(v.viaje) : v.h - v.wo; v.rapidez = Math.max(VEL[v.tipo], v.largo / TARDA) / v.largo;        // recorridos por segundo
    if (v.tipo === 'ventanal') v.hojas = (a.par ? [-1, 1] : [1]).map(s => ({ s, x: 0, z: 0, ex, ez, mitad: (a.b - a.a) / 2, y0: v.pos.y + 0.05, y1: v.pos.y + v.z1 }));
    const guardado = estados.lee(v.id); if (guardado !== null) v.f = v.meta = guardado / PASOS;
    v.ficha.valor = valor(v, v.f);
    const k = clave(v.pos.x, v.pos.z); if (!rejilla.has(k)) rejilla.set(k, []); rejilla.get(k).push(v); porId.set(v.id, v);
    if (!porLugar.has(v.lugar)) porLugar.set(v.lugar, []); porLugar.get(v.lugar).push(v);
  }

  // ── Botoneras ────────────────────────────────────────────────────────────────────────────────
  /** Un botón: `cierra` 0 abre, 1 cierra. A medio camino en ese mismo sentido, se detiene; ya en el tope, se va a la mitad. */
  function pide(lista, cierra) {
    if (!lista.length) return; let corre = false, tope = true;
    for (const v of lista) { if (v.corre && Math.sign(v.meta - v.f) === (cierra ? 1 : -1)) corre = true; if (Math.abs(v.f - cierra) > 0.01) tope = false; }
    for (const v of lista) { v.meta = corre ? v.f : tope ? 0.5 : cierra; if (corre) v.va = 0; v.corre = v.meta !== v.f; guarda(v); }
    pronto = true;
  }
  const guarda = v => estados.pon(v.id, Math.round(v.meta * PASOS), 'yo', { p: [v.pos.x, v.pos.y, v.pos.z], r: 30 });
  const B = mundo.capas.botones, tableros = [], porVano = new Map();
  if (B) for (const a of await anclasMundo('mando')) {
    const cols = a.de.split(',').map(t => ({ t, lista: (porLugar.get(a.lugar) || []).filter(v => v.tipo === t) })).filter(c => c.lista.length); if (!cols.length) { console.error('[vanos] botonera sin nada que mover', a.lugar, a.de); continue; }
    const tab = B.pon({
      pos: a.pos, giro: -THREE.MathUtils.degToRad(a.rumbo),
      arma(t) {
        const I = B.ICONOS, C = 0.110, W = C * cols.length + 0.012;
        t.piezas.push({ x: 0, y: 0.003, z: 0, w: W, h: 0.196, d: 0.006, color: FILO, metal: 0.95, rug: 0.35 }, { x: 0, y: 0.007, z: 0, w: W - 0.006, h: 0.190, d: 0.006, color: PLACA, metal: 0.1, rug: 0.55 });
        cols.forEach((c, i) => {
          const [letrero, abre, cierra, nombre, dAbre, dCierra, deLado] = COLUMNA[c.t], x0 = ((cols.length - 1) / 2 - i) * C;       // de izquierda a derecha para quien la ve
          t.piezas.push({ x: x0, y: 0.0105, z: 0.070, w: 0.098, h: 0.0245, d: 0.003, color: PLACA, rug: 0.6, brillo: 0.35, icono: I[letrero] });
          for (const k of [0, 1]) {
            const x = deLado ? x0 + (k ? -0.0255 : 0.0255) : x0, z = deLado ? 0.006 : k ? -0.029 : 0.029, w = deLado ? 0.047 : 0.098, h = deLado ? 0.084 : 0.053;
            t.teclas.push({ x, y: 0.02, z, r: 0.03, pieza: t.piezas.length, luz: 0.30, texto: () => leyenda(c.lista, k, k ? dCierra : dAbre, nombre), accion: () => pide(c.lista, k) });
            t.piezas.push({ x, y: 0.0145, z, w, h, d: 0.011, color: BOTON, metal: 0.0, rug: 0.4, brillo: 0.10, icono: I[k ? cierra : abre] });
          }
          t.piezas.push({ x: x0, y: 0.0105, z: -0.076, w: 0.092, h: 0.005, d: 0.003, color: 0x151311, rug: 0.7 });                    // la rayita de luz: cuánto está cerrado
          c.raya = t.piezas.length; t.piezas.push({ x: x0, y: 0.012, z: -0.076, w: 0.001, h: 0.005, d: 0.003, color: LUZ, rug: 0.6, brillo: 0.9 }); c.x0 = x0; raya(t, c);
        });
      },
    });
    tab.columnas = cols; tableros.push(tab); for (const c of cols) for (const v of c.lista) { if (!porVano.has(v)) porVano.set(v, []); porVano.get(v).push(tab); }
  }
  function leyenda(lista, k, verbo, nombre) {
    let corre = false, tope = true; for (const v of lista) { if (v.corre && Math.sign(v.meta - v.f) === (k ? 1 : -1)) corre = true; if (Math.abs(v.f - k) > 0.01) tope = false; }
    return corre ? 'Detener ahí' : tope ? `Dejar ${nombre} a la mitad` : `${verbo} ${nombre}`;
  }
  function raya(t, c) { const f = c.lista[0].f, p = t.piezas[c.raya]; p.w = Math.max(0.004, 0.092 * f); p.x = c.x0 + 0.046 - p.w / 2; }
  function pintaRayas(v) { const l = porVano.get(v); if (l) for (const t of l) if (t.piezas && t.desde >= 0) { for (const c of t.columnas) if (c.lista[0] === v) raya(t, c); t.cambia(); } }

  // ── Lo que gira: el tambor del motor con su cable enrollado, y el rollo de la persiana que adelgaza al bajar ──
  const tambor = new THREE.InstancedMesh(formaTambor(), material('acero'), CUPO), rollo = new THREE.InstancedMesh(formaRollo(), material('lino'), CUPO), grupo = new THREE.Group(); grupo.name = 'vanos';
  for (const m of [tambor, rollo]) { m.count = 0; m.visible = false; m.frustumCulled = false; m.castShadow = false; m.receiveShadow = true; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); grupo.add(m); }
  tambor.name = 'tambores'; rollo.name = 'rollos'; mundo.escena.add(grupo);
  const _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _s = new THREE.Vector3(1, 1, 1), Y = new THREE.Vector3(0, 1, 0), X = new THREE.Vector3(1, 0, 0);
  function pintaGiros() {
    let nt = 0, nr = 0;
    for (let i = 0; i < nGiran; i++) {
      const v = giran[i]; _q.setFromAxisAngle(Y, v.giro);
      if (v.tipo === 'persiana') {
        const cae = v.a + v.f * v.viaje, R = Math.sqrt(TUBO * TUBO + (v.zc - cae + 0.4) * TELA / Math.PI);
        for (let k = 0; k < v.pan && nr < CUPO; k++) {
          const u = -v.h + 0.06 + (k + 0.5) * v.an; _q2.setFromAxisAngle(X, -(cae / R)); _s.set(v.an - 0.056, R, R);
          _p.set(v.pos.x + v.ex * u - v.ez * 0.040, v.pos.y + v.zc, v.pos.z + v.ez * u + v.ex * 0.040); rollo.setMatrixAt(nr++, _m.compose(_p, _q2.premultiply(_q), _s));
        }
      } else if (nt < CUPO) {
        const u = v.m * v.lado; _q2.setFromAxisAngle(Y, -v.lado * v.f * (v.h - v.wo) / 0.022); _s.set(1, 1, 1);
        _p.set(v.pos.x + v.ex * u, v.pos.y + v.alto - 0.0215, v.pos.z + v.ez * u); tambor.setMatrixAt(nt++, _m.compose(_p, _q2.premultiply(_q), _s));
      }
    }
    tambor.count = nt; rollo.count = nr; tambor.visible = nt > 0; rollo.visible = nr > 0; if (nt) tambor.instanceMatrix.needsUpdate = true; if (nr) rollo.instanceMatrix.needsUpdate = true;
  }

  // ── Quién está cerca y distinto de fábrica ───────────────────────────────────────────────────
  const movidos = [], fichas = [], giran = [], corriendo = [], hojas = mundo.colisiones.hojas; let nGiran = 0, espera = 0, pronto = false; const porD = (a, b) => a.d - b.d;
  function busca() {
    const p = mundo.camara.position, cx = Math.floor(p.x / CELDA), cz = Math.floor(p.z / CELDA), R = Math.ceil(VE / CELDA); movidos.length = 0; nGiran = 0; giran.length = 0;
    for (let i = -R; i <= R; i++) for (let j = -R; j <= R; j++) { const l = rejilla.get((cx + i + 512) * 1024 + cz + j + 512); if (l) for (const v of l) {
      v.d = Math.hypot(v.pos.x - p.x, v.pos.z - p.z) + Math.abs(v.pos.y + 1.4 - p.y) * 2; if (v.d > VE) continue;
      if (v.corre || Math.abs(v.f - v.reposo) > 0.004) movidos.push(v);
      if (v.tipo !== 'ventanal' && v.d < GIRA + v.h) giran.push(v);
    } }
    movidos.sort(porD); giran.sort(porD); nGiran = giran.length;
    fichas.length = Math.min(vanos.CUPO, movidos.length); for (let i = 0; i < fichas.length; i++) fichas[i] = movidos[i].ficha;
    vanos.pon(fichas); pintaGiros(); choca(); tapa();
  }
  /** Las hojas de cristal que ya no están guardadas también se tocan. */
  function choca() {
    hojas.length = 0;
    for (const v of movidos) if (v.hojas) for (const h of v.hojas) { const u = h.s * ((v.ficha.c[0] + v.ficha.c[1]) / 2 + v.f * v.viaje); h.x = v.pos.x + v.ex * u; h.z = v.pos.z + v.ez * u; hojas.push(h); }
  }
  /** Las tres telas cerradas más cercanas le quitan luz a su cuarto (luz/techos.js). */
  function tapa() {
    let n = 0; const T = TAPA.datos;
    for (const v of movidos) {
      if (n >= TAPAN) break; if (v.tipo === 'ventanal' || v.f < 0.02 || v.d > 30) continue; const k = n++ * 12, per = v.tipo === 'persiana';
      T[k] = v.pos.x; T[k + 1] = v.pos.y; T[k + 2] = v.pos.z; T[k + 3] = per ? 0 : v.wo + v.f * (v.h - v.wo); T[k + 4] = v.ex; T[k + 5] = v.ez; T[k + 6] = v.ficha.tipo; T[k + 7] = v.h;
      T[k + 8] = v.alto; T[k + 9] = OPACA[v.tipo]; T[k + 10] = Math.min(14, Math.max(5, 2 * v.h + 2)); T[k + 11] = per ? v.zc - v.a - v.f * v.viaje : 0;
    }
    TAPA.cuantas[0] = n;
  }
  /** Un ventanal que se está cerrando no aprieta a nadie: si alguien va pasando, se vuelve a abrir. */
  function estorba(v) {
    const p = mundo.jugador.pos, dx = p.x - v.pos.x, dz = p.z - v.pos.z, u = dx * v.ex + dz * v.ez, n = dz * v.ex - dx * v.ez; if (Math.abs(n) > 0.45 || p.y > v.pos.y + v.z1 || p.y < v.pos.y - 1.5) return false;
    const orilla = v.par ? v.ficha.c[0] + v.f * v.viaje : v.ficha.c[1] + v.f * v.viaje, falta = v.par ? orilla - Math.abs(u) : u - orilla; return falta > -0.05 && falta < 0.62;
  }

  const suelta = estados.oye((id, f, quien) => { if (id[0] !== 'v' || quien === 'yo') return; const v = porId.get(id); if (!v) return; v.meta = f ? f.v / PASOS : v.reposo; v.corre = v.meta !== v.f; pronto = true; });
  return {
    vanos: porId, tableros, pide, get movidos() { return movidos; }, busca,
    /** Lo deja así de una vez (pruebas y fotos): f = 0 abierto … 1 cerrado. */
    fija(v, f) { v.f = v.meta = f; v.va = 0; v.corre = false; v.ficha.valor = valor(v, f); pintaRayas(v); pronto = true; },
    actualiza(dt) {
      if (pronto) { pronto = false; corriendo.length = 0; for (const v of porId.values()) if (v.corre) corriendo.push(v); espera = 0; }
      if ((espera -= dt) <= 0) { espera = 0.4; busca(); }
      if (!corriendo.length) return;
      for (let i = corriendo.length - 1; i >= 0; i--) {
        const v = corriendo[i]; if (v.tipo === 'ventanal' && v.meta > v.f && estorba(v)) { v.meta = 0; v.va = 0; guarda(v); }
        const d = v.meta - v.f, A = v.rapidez * 1.8, tope = Math.min(v.rapidez, Math.sqrt(2 * A * Math.abs(d)) + 0.004); v.va = Math.min(tope, v.va + A * dt);          // arranca y frena suave
        const paso = v.va * dt; if (Math.abs(d) <= paso) { v.f = v.meta; v.va = 0; v.corre = false; corriendo.splice(i, 1); espera = 0; } else v.f += Math.sign(d) * paso;
        v.ficha.valor = valor(v, v.f); pintaRayas(v);
      }
      vanos.pulsa(); pintaGiros(); choca(); tapa();
    },
    desmonta() { suelta(); vanos.limpia(); hojas.length = 0; TAPA.cuantas[0] = 0; grupo.removeFromParent(); tambor.geometry.dispose(); rollo.geometry.dispose(); tambor.dispose(); rollo.dispose(); },
  };
}

/** Tambor de 44 mm con cinco vueltas de cable a la vista y su tuerca, para que se note que gira. */
function formaTambor() {
  const P = [[0, 0.0185], [0.0275, 0.0185], [0.0275, 0.0155]]; for (let i = 0; i <= 20; i++) P.push([0.0215 + 0.0014 * Math.cos(i * Math.PI / 2), 0.0140 - i * 0.0014]);
  P.push([0.0275, -0.0155], [0.0275, -0.0185], [0, -0.0185]);
  const g = new THREE.LatheGeometry(P.map(([x, y]) => new THREE.Vector2(x, -y)), 18), p = g.attributes.position;                // el torneado se abre en espiral, como cable de verdad
  for (let i = 0; i < p.count; i++) { const r = Math.hypot(p.getX(i), p.getZ(i)); if (r > 0.019 && r < 0.0235) p.setY(i, p.getY(i) + 0.0056 * (Math.atan2(p.getZ(i), p.getX(i)) / (2 * Math.PI))); }
  g.computeVertexNormals(); return g;
}
/** Rollo de lino de radio 1 y largo 1 a lo largo de X, con el canto de la tela en espiral en las tapas. */
function formaRollo() {
  const g = new THREE.CylinderGeometry(1, 1, 1, 20, 1); g.rotateZ(Math.PI / 2); const p = g.attributes.position, n = g.attributes.normal;
  for (let i = 0; i < p.count; i++) if (Math.abs(n.getX(i)) < 0.5) { const a = (Math.atan2(p.getZ(i), p.getY(i)) / (2 * Math.PI) + 1) % 1, k = 1 + 0.03 * a; p.setY(i, p.getY(i) * k); p.setZ(i, p.getZ(i) * k); }
  const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 0.6, uv.getY(i) * 6); g.computeVertexNormals(); return g;
}
