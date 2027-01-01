// RLR · Isla La Encantada — Ricardo López Reyero
// Los mapas gigantes: la isla en relieve, a escala, con sus lugares marcados con pines de oro. Se le apunta a un lugar (o se toca con el dedo) y se
// viaja ahí con todo y avatar. Hay uno en el Muelle de Bienvenida uno afuera de la tienda Casa Marea y cuatro más por la isla: dónde, en data/mundo.json (piezas «mapa_…»); el marco,
// en herramientas/estudio/llegada.py (ancla «portal»). A dónde llevan: nucleo/lugares.js. Lo que ahí dice `secreto` aquí no existe.
//   mira()       el lugar al que apunta el centro de la vista (lo enciende y lo entrega a interfaz/ui.js, como capa_botones)
//   toca(x, y)   el que está bajo el dedo: viaja
// Costo: una malla y un juego de pines por mapa, y sólo se dibujan los que están a menos de VE metros.
import * as THREE from 'three';
import { D, altura } from '../nucleo/datos.js';
import { LUGARES } from '../nucleo/lugares.js';
import { anclasMundo } from '../nucleo/anclas.js';
import { pintaMapa } from '../interfaz/mapa.js';
import { respira } from '../nucleo/capa.js';

const _RLR = 'Ricardo López Reyero', VE = 160, ALCANCE = 11, SUBE = 1.7;             // SUBE: cuánto se exagera la altura para que se lea
const DIA = 1.2, NOCHE = 0.40;                                                          // luz propia del mapa: de día le da la espalda al sol y sin ella no se lee
const VISTA = { e: -90, n: 190, media: 2290 };                                        // lo que abarca el mapa: toda la isla y mar alrededor para los letreros
const LETRA = 0.112, FUENTE = '"Didot", "Bodoni MT", "Playfair Display", Georgia, serif';     // m de alto de un renglón

/** Acomoda cada letrero sobre el mar, lo más cerca posible de su lugar, sin encimarse ni cruzar sus hilos. */
function acomoda(puntos, map, lado, mide, k) {
  const N = 57, casillas = [], ocupado = [];                                          // en pixeles de la lámina
  const seca = (x, y) => { const i = Math.round(x / lado * (map.fino - 1)), j = Math.round(y / lado * (map.fino - 1)); return i < 0 || j < 0 || i >= map.fino || j >= map.fino || map.alturas[j * map.fino + i] > -0.4; };
  const libre = (x, y, w, h) => { const m = 0.035 * k; if (x < 2 * m || y < 2 * m || x + w > lado - 2 * m || y + h > lado - 2 * m) return false; for (let i = 0; i <= 6; i++) for (let j = 0; j <= 3; j++) if (seca(x + w * i / 6, y + h * j / 3)) return false; return !ocupado.some(o => x < o.x + o.w + m && o.x < x + w + m && y < o.y + o.h + m && o.y < y + h + m); };
  const lado3 = (a, b, c) => Math.sign((b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)), cruza = (a, b, c, d) => lado3(a, b, c) !== lado3(a, b, d) && lado3(c, d, a) !== lado3(c, d, b);
  const tapa = (p, q, o) => { for (let i = 1; i < 12; i++) { const x = p.x + (q.x - p.x) * i / 12, y = p.y + (q.y - p.y) * i / 12; if (x > o.x && x < o.x + o.w && y > o.y && y < o.y + o.h) return true; } return false; };
  for (const r of [{ x: 0.70, y: 0.045, w: 0.27, h: 0.10 }, { x: 0.84, y: 0.86, w: 0.12, h: 0.12 }]) ocupado.push({ x: r.x * lado, y: r.y * lado, w: r.w * lado, h: r.h * lado });      // el título y la rosa de los vientos
  const fijos = ocupado.length;
  for (let vuelta = 0; vuelta < 4; vuelta++) for (const p of puntos) {                 // la primera vuelta los pone; las otras los reacomodan ya viendo a todos
    const va = casillas.findIndex(o => o.p === p); if (va >= 0) { casillas.splice(va, 1); ocupado.length = fijos; ocupado.push(...casillas); }
    const renglones = p.nombre.length > 13 ? parte(p.nombre) : [p.nombre], w = Math.max(...renglones.map(mide)) + 0.05 * k, h = renglones.length * LETRA * k * 1.08 + 0.03 * k; let mejor = null, nota = 1e9;
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
      const x = i / (N - 1) * (lado - w), y = j / (N - 1) * (lado - h); if (!libre(x, y, w, h)) continue;
      const c = { x: Math.max(x, Math.min(x + w, p.x)), y: Math.max(y, Math.min(y + h, p.y)) }, d = Math.hypot(c.x - p.x, c.y - p.y); let s = Math.max(d, 0.12 * k) + (d < 0.07 * k ? 0.3 * k : 0);
      for (const o of puntos) if (o !== p) { const dx = Math.max(x - o.x, 0, o.x - x - w), dy = Math.max(y - o.y, 0, o.y - y - h); if (Math.hypot(dx, dy) < 0.09 * k) s += 0.5 * k; }      // que no parezca de otro
      for (const o of casillas) { if (cruza(p, c, o.p, o.c)) s += 1.2 * k; if (tapa(p, c, o) || tapa(o.p, o.c, { x, y, w, h })) s += 1.2 * k; } if (s < nota) { nota = s; mejor = { x, y, w, h, c, p, renglones }; }
    }
    if (mejor) { casillas.push(mejor); ocupado.push(mejor); }
  }
  return casillas;
}
function parte(s) { const p = s.split(' '); let k = 1, m = 1e9; for (let i = 1; i < p.length; i++) { const d = Math.max(p.slice(0, i).join(' ').length, p.slice(i).join(' ').length); if (d < m) { m = d; k = i; } } return [p.slice(0, k).join(' '), p.slice(k).join(' ')]; }

export async function monta(mundo) {
  const anclas = await anclasMundo('portal'); if (!anclas.length) return {};
  const baja = mundo.calidad.nombre === 'baja', L = anclas[0].lado, lado = baja ? 1024 : 2048, k = lado / L, K = L / (2 * VISTA.media);        // k: pixeles por metro de mapa · K: metros de mapa por metro de isla
  const lugares = LUGARES.filter(l => !l.secreto).map(l => { const p = l.punto(); return { l, nombre: l.nombre, e: Math.min(p.e, VISTA.e + VISTA.media - 90), n: p.n }; });       // la pista queda fuera del marco: su pin va en la orilla, donde termina la calzada
  for (const a of lugares) for (const b of lugares) { if (a === b) break; const de = a.e - b.e, dn = a.n - b.n, d = Math.hypot(de, dn) || 1, falta = 0.15 / K - d; if (falta > 0) { a.e += de / d * falta; a.n += dn / d * falta; } }      // dos lugares vecinos (el muelle y su tienda): sus pines se abren para poder tocar cada uno
  const map = pintaMapa(lado, { ...VISTA, fino: baja ? 384 : 640, claro: true }), g = map.g; await respira();
  for (const p of lugares) { p.x = map.X(p.e); p.y = map.Y(p.n); }

  // ── La lámina: letreros sobre el mar, con un hilo de oro a su lugar ──
  const fuente = f => { g.font = `600 ${f * LETRA * k}px ${FUENTE}`; }; fuente(1);
  const casillas = acomoda([...lugares].sort((a, b) => Math.hypot(a.e - VISTA.e, a.n - VISTA.n) - Math.hypot(b.e - VISTA.e, b.n - VISTA.n)), map, lado, s => g.measureText(s).width, k); await respira();
  g.strokeStyle = '#f4d9a0'; g.lineWidth = 0.0075 * k; for (const c of casillas) { g.beginPath(); g.moveTo(c.p.x, c.p.y); g.lineTo(c.c.x, c.c.y); g.stroke(); }
  g.textBaseline = 'middle'; g.textAlign = 'center'; g.shadowColor = '#04222cd0'; g.shadowBlur = 0.045 * k; g.fillStyle = '#ffffff'; g.lineJoin = 'round'; g.lineWidth = 0.021 * k; g.strokeStyle = '#063545';
  const pon = (s, x, y) => { g.strokeText(s, x, y); g.fillText(s, x, y); };                       // con filo oscuro: se lee a pleno sol y a la sombra
  for (const c of casillas) c.renglones.forEach((s, i) => pon(s, c.x + c.w / 2, c.y + 0.015 * k + (i + 0.54) * LETRA * k * 1.08));
  g.fillStyle = '#f7e3b4'; const tx = 0.835 * lado; fuente(1.25); pon('La Encantada', tx, 0.075 * lado); fuente(0.68); g.fillStyle = '#ffffffe0'; pon('Toca un lugar y viaja', tx, 0.115 * lado);
  { const x = 0.9 * lado, y = 0.925 * lado, r = 0.17 * k; g.lineWidth = 0.004 * k; for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, m = i % 2 ? r * 0.55 : r, s = Math.sin(a), c = -Math.cos(a), q = r * 0.16; for (const [z, col] of [[-1, '#fff4d8'], [1, '#c79a4c']]) { g.fillStyle = col; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.sin(a + z * 0.785) * q, y - Math.cos(a + z * 0.785) * q); g.lineTo(x + s * m, y + c * m); g.fill(); } } fuente(0.85); g.fillStyle = '#fffaf0'; g.fillText('N', x, y - r * 1.42); }
  g.shadowBlur = 0;
  const tx1 = new THREE.CanvasTexture(map.cv); tx1.colorSpace = THREE.SRGBColorSpace; tx1.anisotropy = 8;
  const brillo = document.createElement('canvas'); brillo.width = brillo.height = 256; { const b = brillo.getContext('2d'), im = b.createImageData(256, 256); for (let i = 0; i < 65536; i++) { const X = (i % 256) / 255 * (map.fino - 1) | 0, Y = (i / 256 | 0) / 255 * (map.fino - 1) | 0; im.data[i * 4 + 1] = map.alturas[Y * map.fino + X] < 0 ? 185 : 215; im.data[i * 4 + 3] = 255; } b.putImageData(im, 0, 0); }
  const tx2 = new THREE.CanvasTexture(brillo); await respira();

  // ── El relieve: derecha +X, arriba +Y y hacia quien lo ve +Z ──
  const N = baja ? 96 : 176, geo = new THREE.PlaneGeometry(L, L, N, N), pos = geo.attributes.position, sube = (e, n) => Math.max(0, altura(e, n)) * K * SUBE;
  for (let i = 0; i < pos.count; i++) pos.setZ(i, 0.004 + sube(VISTA.e + pos.getX(i) / K, VISTA.n + pos.getY(i) / K));
  geo.computeVertexNormals(); geo.computeBoundingSphere();
  const mat = new THREE.MeshStandardMaterial({ map: tx1, roughnessMap: tx2, roughness: 1, metalness: 0, emissive: 0xffffff, emissiveMap: tx1, emissiveIntensity: 0.1 }); mat.name = 'mapa_gigante';
  const pin = juntaPin(), oro = new THREE.MeshStandardMaterial({ color: 0xe2b04e, metalness: 1, roughness: 0.24, emissive: 0xc98a24, emissiveIntensity: 0.25 }), rojo = new THREE.MeshStandardMaterial({ color: 0xff4a2e, roughness: 0.35, emissive: 0xff3a1e, emissiveIntensity: 0.6 }); oro.name = 'mapa_pin'; rojo.name = 'mapa_aqui';
  const lugarDe = (e, n, v) => v.set((e - VISTA.e) * K, (n - VISTA.n) * K, 0.004 + sube(e, n)), _v = new THREE.Vector3(), _m = new THREE.Matrix4();
  for (const p of lugares) p.v = lugarDe(p.e, p.n, new THREE.Vector3());
  for (const c of casillas) c.p.caja = { x0: c.x / k - L / 2, x1: (c.x + c.w) / k - L / 2, y0: L / 2 - (c.y + c.h) / k, y1: L / 2 - c.y / k };

  const portales = anclas.map(a => {
    const o = new THREE.Group(); o.name = 'mapa_gigante'; o.position.copy(a.pos); o.rotation.set(0, Math.PI - a.rumbo * Math.PI / 180, 0, 'YXZ'); o.rotation.x = -a.incl * Math.PI / 180;
    const malla = new THREE.Mesh(geo, mat), pines = new THREE.InstancedMesh(pin, oro, lugares.length), aqui = new THREE.Mesh(pin, rojo); malla.receiveShadow = true;
    lugares.forEach((p, i) => pines.setMatrixAt(i, _m.makeTranslation(p.v.x, p.v.y, p.v.z))); lugarDe(a.pieza.e, a.pieza.n, aqui.position); aqui.scale.setScalar(1.35);
    o.add(malla, pines, aqui); mundo.escena.add(o); o.updateMatrixWorld(true); return { o, a, pos: a.pos, pines, inv: o.matrixWorld.clone().invert() };
  });
  // Lo que se enciende al apuntar: un aro en el lugar y una luz sobre su letrero (uno solo para todos: sólo se ve un mapa a la vez)
  const aro = new THREE.Mesh(new THREE.TorusGeometry(0.085, 0.009, 10, 40), new THREE.MeshBasicMaterial({ color: 0xffd98a })), placa = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.6, 1.75, 0.62), transparent: true, blending: THREE.MultiplyBlending, premultipliedAlpha: true, depthWrite: false })); aro.visible = placa.visible = false; portales[0].o.add(aro, placa);
  for (const p of lugares) p.it = { pos: new THREE.Vector3(), radio: ALCANCE, texto: `Viajar ${p.l.al || 'a ' + p.nombre}`, accion: () => mundo.viaja(p.l.punto()) };

  let activo = null, elegido = null, espera = 0, pulso = 0;
  const _o = new THREE.Vector3(), _d = new THREE.Vector3();
  /** Qué lugar toca un rayo (ojo en _o, dirección en _d): primero su letrero, luego el pin más cercano al rayo. */
  function apunta() {
    if (!activo || mundo.viaje?.ocupado) return null;
    _o.applyMatrix4(activo.inv); _d.transformDirection(activo.inv); if (_o.z < 0.15 || _d.z > -0.05) return null;
    const t = -_o.z / _d.z, x = _o.x + _d.x * t, y = _o.y + _d.y * t; if (Math.abs(x) > L / 2 + 0.05 || Math.abs(y) > L / 2 + 0.05) return null;
    let mejor = null, dm = 0.42;
    for (const p of lugares) {
      const c = p.caja; if (c && x > c.x0 - 0.02 && x < c.x1 + 0.02 && y > c.y0 - 0.02 && y < c.y1 + 0.02) return p;
      const s = _v.copy(p.v).sub(_o).dot(_d), d = _v.copy(_o).addScaledVector(_d, s).distanceTo(p.v); if (d < dm) { dm = d; mejor = p; }
    }
    return mejor;
  }
  function enciende(p) {
    if (p === elegido) return; elegido = p; aro.visible = !!p; placa.visible = !!p?.caja; if (!p) return;
    if (aro.parent !== activo.o) activo.o.add(aro, placa); aro.position.copy(p.v); aro.position.z += 0.03; p.it.pos.copy(activo.pos);
    if (p.caja) { placa.position.set((p.caja.x0 + p.caja.x1) / 2, (p.caja.y0 + p.caja.y1) / 2, 0.012); placa.scale.set(p.caja.x1 - p.caja.x0, p.caja.y1 - p.caja.y0, 1); }
  }
  function mira() { if (mundo.jugador.libre || !activo) { enciende(null); return null; } _o.copy(mundo.camara.position); mundo.camara.getWorldDirection(_d); const p = apunta(); enciende(p); return p ? p.it : null; }
  function toca(x, y) {
    if (!activo || mundo.jugador.libre) return false; _o.copy(mundo.camara.position); _d.set(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2, 0.5).unproject(mundo.camara).sub(_o).normalize();
    const p = apunta(); if (!p) return false; enciende(p); p.it.accion(); return true;
  }
  const cerca = () => { let d = ALCANCE; activo = null; const ojo = mundo.camara.position; for (const p of portales) { const x = p.pos.distanceTo(ojo); p.o.visible = x < VE; if (x < d) { d = x; activo = p; } } if (!activo) enciende(null); };
  cerca();
  return {
    mira, toca, portales, lugares, casillas, get cerca() { return !!activo; },
    actualiza(dt) {
      if ((espera -= dt) <= 0) { espera = 0.25; cerca(); mat.emissiveIntensity = DIA + (NOCHE - DIA) * (mundo.amb.noche ?? 0); }
      if (elegido) { pulso += dt; aro.scale.setScalar(1 + 0.12 * Math.sin(pulso * 5)); }
    },
    desmonta() { tx1.dispose(); tx2.dispose(); },
  };
}

/** Un pin de 17 cm: una esfera sobre una punta. Una sola malla. */
function juntaPin() {
  const lis = [new THREE.Vector2(0.0008, 0)]; for (let i = 0; i <= 10; i++) { const a = -1.15 + (Math.PI / 2 + 1.15) * i / 10; lis.push(new THREE.Vector2(Math.max(0.0008, 0.036 * Math.cos(a)), 0.13 + 0.036 * Math.sin(a))); }
  return new THREE.LatheGeometry(lis, 16).rotateX(Math.PI / 2);
}
