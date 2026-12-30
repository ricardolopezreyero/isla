// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de rocas: la piedra volcánica de la isla, puesta donde la pondría el mar y el volcán.
//   · riscos oscuros y mojados metidos en el mar al pie de los acantilados, con su espuma;
//   · puntas de piedra que rematan las playas de las villas (nunca la playa principal, la marina ni la pista);
//   · peñas en la orilla frente a algunas villas, como en la foto de referencia;
//   · afloramientos con musgo y derrumbes: nacen donde la ladera se para, y lo suelto rueda cuesta abajo;
//   · bajo el agua, pedregales al pie de las paredes y arcos de roca (lista ARCOS);
//   · cantos rodados decorativos junto a las calles del jardín.
// Las formas salen de una esfera tallada con planos de corte (caras de fractura) y un poco de relieve; todas las
// rocas de una zona se hornean en UNA malla. Las grandes estorban el paso y se pueden pisar.
// Para la vegetación: `piedras` = [{ e, n, r }] (ahí no se siembra).
import * as THREE from 'three';
import { sorteo } from '../nucleo/sorteo.js';
import { mergeVertices, toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
import { D, altura, pol } from '../nucleo/datos.js';
import { pixeles } from '../nucleo/red.js';
import { material } from '../materiales/materiales.js';
import { deBoca } from '../mar/fondo_traza.js';

function azarDe(semilla) {
  let s = semilla >>> 0 || 1;
  return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const h3 = (i, j, k) => { let x = Math.imul(i, 374761393) ^ Math.imul(j, 668265263) ^ Math.imul(k, 1274126177); x = Math.imul(x ^ (x >>> 13), 1274126177); return ((x ^ (x >>> 16)) >>> 0) / 4294967296; };
function ruido3(x, y, z) {
  const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), fx = x - i, fy = y - j, fz = z - k, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy), w = fz * fz * (3 - 2 * fz);
  const L = (a, b, t) => a + (b - a) * t;
  return L(L(L(h3(i, j, k), h3(i + 1, j, k), u), L(h3(i, j + 1, k), h3(i + 1, j + 1, k), u), v), L(L(h3(i, j, k + 1), h3(i + 1, j, k + 1), u), L(h3(i, j + 1, k + 1), h3(i + 1, j + 1, k + 1), u), v), w) * 2 - 1;
}

/** Una forma de roca en espacio unitario: esfera tallada con planos de fractura y relieve; aristas vivas donde se cortó. */
function forma(semilla, detalle, { cortes = 6, tapas = 0, hondo = [0.5, 0.85], relieve = 0.14, estria = 1, arista = 0.62 } = {}) {
  const r = azarDe(semilla);
  let g = mergeVertices(new THREE.IcosahedronGeometry(1, detalle).deleteAttribute('uv').deleteAttribute('normal'), 1e-4);
  const p = g.getAttribute('position'), v = new THREE.Vector3(), n = new THREE.Vector3();
  const planos = [];
  for (let i = 0; i < cortes; i++) {                               // con `tapas`: paredes casi verticales (bloque de basalto) y unas caras inclinadas arriba
    if (tapas) { const a = i / cortes * 6.283 + r() * 0.9; n.set(Math.cos(a), (r() - 0.6) * 0.5, Math.sin(a)).normalize(); } else n.set(r() * 2 - 1, (r() * 2 - 1) * 0.8, r() * 2 - 1).normalize();
    planos.push([n.x, n.y, n.z, hondo[0] + r() * (hondo[1] - hondo[0])]);
  }
  for (let i = 0; i < tapas; i++) { const a = r() * 6.283, k = 0.35 + r() * 0.5; n.set(Math.cos(a) * k, 1, Math.sin(a) * k).normalize(); planos.push([n.x, n.y, n.z, 0.5 + r() * 0.35]); }
  const f = 1.3 + r() * 0.8, o = r() * 50;
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    const k = 1 + relieve * (ruido3(v.x * f + o, v.y * f * estria + o, v.z * f + o) + 0.45 * ruido3(v.x * f * 2.6 + o, v.y * f * 2.6 * estria, v.z * f * 2.6));
    v.multiplyScalar(k);
    for (const [a, b, c, d] of planos) { const s = v.x * a + v.y * b + v.z * c - d; if (s > 0) v.addScaledVector(n.set(a, b, c), -s); }
    p.setXYZ(i, v.x, v.y, v.z);
  }
  g = toCreasedNormals(g, arista);
  return { p: g.getAttribute('position').array, n: g.getAttribute('normal').array, nv: g.getAttribute('position').count };
}


/** Arcos de roca bajo el agua: [e, n, rumbo de pata a pata, ancho, alto, grueso] en metros. */
const ARCOS = [[168, -1630, 80, 11, 6.5, 2.0], [96, -1650, 100, 9, 5.5, 1.7], [1160, -1318, 70, 10, 5.0, 1.8], [-1852, 270, 10, 10, 3.9, 1.6]];

export async function monta(mundo) {
  const [mk, sv] = await Promise.all([pixeles('./datos/mascaras.png'), pixeles('./datos/selva.png')]);
  const { media } = D.meta, lado = 2 * media, cal = mundo.calidad.nombre, menos = cal === 'baja' ? 0.6 : cal === 'media' ? 0.8 : 1;
  const px = (im, e, n, canal) => {
    const x = Math.min(im.w - 1, Math.max(0, Math.round((e + media) / lado * (im.w - 1))));
    const y = Math.min(im.h - 1, Math.max(0, Math.round((media - n) / lado * (im.h - 1))));
    return im.d[(y * im.w + x) * 4 + canal] / 255;
  };
  const arena = (e, n) => px(mk, e, n, 0), roca = (e, n) => px(mk, e, n, 1), jardin = (e, n) => px(mk, e, n, 2), selva = (e, n) => px(sv, e, n, 0);
  const r = sorteo(7741);                                 // antes de cada roca: r.en(su lugar)

  // Formas: riscos (grandes, estriados), bloques (angulosos), cantos (rodados) y guijarros
  const FORMAS = {
    risco: [0, 1, 2, 3, 4, 5].map(k => forma(900 + k, 2, { cortes: 6 + k % 3, tapas: 2 + k % 2, hondo: [0.5, 0.86], relieve: 0.2, estria: 0.4 })),
    bloque: [0, 1, 2, 3, 4, 5].map(k => forma(920 + k, 1, k < 3 ? { cortes: 5, tapas: 2, hondo: [0.5, 0.82], relieve: 0.1 } : { cortes: 6, hondo: [0.45, 0.8], relieve: 0.1 })),
    canto: [0, 1, 2, 3].map(k => forma(940 + k, 1, { cortes: 2, hondo: [0.7, 0.95], relieve: 0.12, arista: 1.2 })),
    guijarro: [0, 1, 2].map(k => forma(960 + k, 0, { cortes: 3, hondo: [0.6, 0.9], relieve: 0, arista: 0.5 })),
  };

  // ── Dónde no: edificios, calles, muelles, bocas y senderos de cueva ──────────────────────────
  const piezas = D.piezas.filter(p => !/^yate/.test(p.tipo)).map(p => ({ e: p.e, n: p.n, r: p.tipo === 'villa' ? 19 : p.tipo === 'ala' ? 30 : p.tipo === 'pista' ? 60 : /marina|nautico|club_playa|alberca|lobby|restaurante|horizonte|spa$/.test(p.tipo) ? 46 : 16 }));
  const enPieza = (e, n, m = 0) => piezas.some(p => (p.e - e) ** 2 + (p.n - n) ** 2 < (p.r + m) ** 2);
  const rutas = mundo.capas.caminos?.rutas || [], calles = new Map(), CC = 10;
  for (const ru of rutas) for (const [e, n] of ru.pts) { const k = Math.floor(e / CC) * 4096 + Math.floor(n / CC); let l = calles.get(k); if (!l) calles.set(k, l = []); l.push(e, n, ru.ancho / 2); }
  const distCalle = (e, n) => { const i = Math.floor(e / CC), j = Math.floor(n / CC); let m = 99; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const l = calles.get((i + a) * 4096 + (j + b)); if (!l) continue; for (let q = 0; q < l.length; q += 3) { const d = Math.hypot(e - l[q], n - l[q + 1]) - l[q + 2]; if (d < m) m = d; } } return m; };
  const vedado = [];
  for (const b of mundo.capas.cuevas?.bocas || []) vedado.push([b.e, b.n, (b.r || 5) + 4]);
  for (const s of mundo.capas.cuevas?.senderos || []) for (const q of s.pts || []) vedado.push([q[0], q[1], 3.5]);
  const enVedado = (e, n, m = 0) => vedado.some(([a, b, c]) => (a - e) ** 2 + (b - n) ** 2 < (c + m) ** 2);
  const muelles = D.piezas.filter(p => /marina|nautico|club_playa/.test(p.tipo));
  const cercaMuelle = (e, n) => muelles.some(p => (p.e - e) ** 2 + (p.n - n) ** 2 < 150 * 150);

  // ── Horneado: todas las rocas de una celda de 520 m van a una sola malla ─────────────────────
  const VE_FONDO = 190;                                                        // hasta dónde se ven las piedras del fondo (m): más allá las tapa el agua
  const CELDA = 520, lotes = new Map(), choque = { p: [], n: 0 }, piedras = [], espumas = [];
  const m4 = new THREE.Matrix4(), m3 = new THREE.Matrix3(), q4 = new THREE.Quaternion(), eu = new THREE.Euler(), v = new THREE.Vector3(), nn = new THREE.Vector3(), esc = new THREE.Vector3();
  const cuenta = { risco: 0, bloque: 0, canto: 0, guijarro: 0 };
  let tris = 0;
  /**
   * Pone una roca. (e, n) mapa; yc centro; sx, sy, sz semiejes; tono [r, g, b]; musgo 0–1 (verde en lo que mira arriba).
   * choca: también estorba el paso y se puede pisar.
   */
  function pon(tipo, e, n, yc, sx, sy, sz, { giro = r() * 6.283, vuelco = 0.22, tono = [1, 1, 1], musgo = 0, choca = false, fondo = false } = {}) {
    const fs = FORMAS[tipo], F = fs[Math.floor(r() * fs.length)];
    m4.compose(v.set(e, yc, -n), q4.setFromEuler(eu.set((r() - 0.5) * 2 * vuelco, giro, (r() - 0.5) * 2 * vuelco, 'YXZ')), esc.set(sx, sy, sz));
    m3.getNormalMatrix(m4);
    const lado = fondo ? CELDA / 2 : CELDA, ce = Math.floor(e / lado), cn = Math.floor(n / lado), k = (fondo ? 'f' : '') + ce + ',' + cn;
    let L = lotes.get(k); if (!L) lotes.set(k, L = { p: [], n: [], u: [], c: [], fondo, e: (ce + 0.5) * lado, ne: (cn + 0.5) * lado });
    const t0 = 0.86 + r() * 0.28, P = [0, 0, 0, 0, 0, 0, 0, 0, 0], N = [0, 0, 0, 0, 0, 0, 0, 0, 0];
    for (let i = 0; i < F.nv; i += 3) {
      let fx = 0, fy = 0, fz = 0;
      for (let a = 0; a < 3; a++) {
        v.set(F.p[(i + a) * 3], F.p[(i + a) * 3 + 1], F.p[(i + a) * 3 + 2]).applyMatrix4(m4); P[a * 3] = v.x; P[a * 3 + 1] = v.y; P[a * 3 + 2] = v.z;
        nn.set(F.n[(i + a) * 3], F.n[(i + a) * 3 + 1], F.n[(i + a) * 3 + 2]).applyMatrix3(m3).normalize(); N[a * 3] = nn.x; N[a * 3 + 1] = nn.y; N[a * 3 + 2] = nn.z;
        fx += nn.x; fy += nn.y; fz += nn.z;
      }
      const ax = Math.abs(fx), ay = Math.abs(fy), az = Math.abs(fz);
      for (let a = 0; a < 3; a++) {
        const x = P[a * 3], y = P[a * 3 + 1], z = P[a * 3 + 2], ny = N[a * 3 + 1];
        L.p.push(x, y, z); L.n.push(N[a * 3], ny, N[a * 3 + 2]);
        if (ay >= ax && ay >= az) L.u.push(x, z); else if (ax >= az) L.u.push(z, y); else L.u.push(x, y);
        const mg = musgo * Math.max(0, Math.min(1, (ny - 0.25) * 1.6 + 0.5 * ruido3(x * 0.9, y * 0.9, z * 0.9)));
        const som = 0.78 + 0.22 * Math.max(0, ny);                             // un poco más oscuro por debajo (oclusión barata)
        L.c.push(t0 * som * (tono[0] + (0.42 - tono[0]) * mg), t0 * som * (tono[1] + (0.6 - tono[1]) * mg), t0 * som * (tono[2] + (0.26 - tono[2]) * mg));
      }
    }
    tris += F.nv / 3; cuenta[tipo]++;
    if (choca) {                                                               // cuerpo simple para pisar y chocar
      const G = FORMAS.guijarro[0];
      for (let i = 0; i < G.nv; i++) { v.set(G.p[i * 3] * 0.94, G.p[i * 3 + 1] * 0.94, G.p[i * 3 + 2] * 0.94).applyMatrix4(m4); choque.p.push(v.x, v.y, v.z); }
      choque.n++;
    }
  }
  const BASALTO = () => { const k = 0.52 + r() * 0.2; return [k * 0.84, k * 0.93, k * 1.02]; };
  const FONDO = () => { const k = 0.50 + r() * 0.22; return [k * 0.52, k * 0.94, k * 0.86]; };      // piedra con costra viva; el agua se come el rojo
  const CLARA = () => { const k = 0.95 + r() * 0.3; return [k, k * 0.95, k * 0.86]; };

  /** Risco que sale del mar: base en el fondo, `sobre` metros fuera del agua. Devuelve su radio a flor de agua. */
  function risco(e, n, sobre, ancho, o = {}) {
    const fondo = Math.min(altura(e, n), 0.4), bajo = fondo - 0.6 - ancho * 0.2, sy = (sobre - bajo) / 2 / 0.9, yc = sobre - sy * 0.9;
    const sx = Math.max(ancho, sy * 0.5) * (0.85 + r() * 0.3), sz = Math.max(ancho, sy * 0.5) * (0.85 + r() * 0.3);
    pon(sobre > 3.4 ? 'risco' : 'bloque', e, n, yc, sx, sy, sz, { tono: BASALTO(), vuelco: 0.16, choca: sobre > 0.7, ...o });
    const t = Math.max(-1, Math.min(1, (0 - yc) / sy)), rw = Math.min(sx, sz) * Math.sqrt(1 - t * t) * 0.92;
    if (fondo < -0.05 && rw > 0.4) espumas.push([e, n, rw, (sx + sz) / 2]);
    return rw;
  }
  /** Piedra apoyada en tierra, medio enterrada. */
  function peña(tipo, e, n, rad, o = {}) {
    const h = altura(e, n), ach = o.achata ?? (0.55 + r() * 0.3);
    pon(tipo, e, n, h + rad * ach * (o.sale ?? 0.45), rad * (0.85 + r() * 0.35), rad * ach, rad * (0.85 + r() * 0.35), { choca: rad > 0.9, ...o });
    if (h > 0.6 && rad > 0.45) piedras.push({ e, n, r: rad * 1.05 });
  }
  const guijarros = (e, n, cuantos, radio, tono) => { for (let i = 0; i < cuantos; i++) { const a = r() * 6.283, d = Math.sqrt(r()) * radio, pe = e + Math.cos(a) * d, pn = n + Math.sin(a) * d, h = altura(pe, pn), s = 0.12 + r() * 0.26; if (h > -1.2) pon('guijarro', pe, pn, h + s * 0.2, s * (1 + r() * 0.5), s * 0.6, s, { tono: tono(), vuelco: 0.5 }); } };

  // ── 1) La costa: se recorre el contorno de la isla y cada tramo recibe lo suyo ──────────────
  const costa = th => { for (let d = 2540; d > 700; d -= 2) { const [e, n] = pol(th, d); if (altura(e, n) > 0) return d; } return 0; };
  const entre = (th, a, b) => th >= a && th <= b;
  const sinRocas = th => entre(th, 151, 209) || entre(th, 127, 150) || entre(th, 243, 257);   // playa principal, marina, pista
  const PASO = 0.25;
  let puntaHasta = -1, proxPunta = 58 + r() * 4;
  for (let th = 0; th < 360; th += PASO) {
    r.en('costa', th);
    const rc = costa(th); if (!rc) continue;
    const [e0, n0] = pol(th, rc - 5), ro = roca(e0, n0), ar = arena(e0, n0);
    const en = (dth, d) => pol(th + dth, rc + d);
    if (sinRocas(th)) { proxPunta = Math.max(proxPunta, th + 3); continue; }
    if (ro > 0.5) {                                              // acantilado: riscos en el agua y derrumbe al pie
      if (r() < 0.8 * menos) {
        const d = 1.5 + r() * r() * 38, [e, n] = en((r() - 0.5) * PASO, d), prof = -altura(e, n);
        if (prof > 0.1 && prof < 9 && !cercaMuelle(e, n)) {
          const q = r(), sobre = Math.max(0.6, (9.5 - d * 0.2) * (0.14 + Math.pow(q, 1.6) * 0.95)), ancho = sobre * (0.42 + r() * 0.3) + 0.9;
          risco(e, n, sobre, ancho);
          if (sobre > 2.4) for (let k = 0, m = 2 + (r() * 3 | 0); k < m; k++) {          // hombros: bloques más bajos pegados al grande
            const a = r() * 6.283, dd = ancho * (0.75 + r() * 0.6), he = e + Math.cos(a) * dd, hn = n + Math.sin(a) * dd;
            if (altura(he, hn) < 0.3) risco(he, hn, sobre * (0.22 + r() * 0.42), ancho * (0.5 + r() * 0.3));
          }
        }
      }
      if (r() < 0.5 * menos) {                                    // derrubio: bloques caídos justo donde rompe el mar
        const [e, n] = en((r() - 0.5) * PASO, -1.5 + r() * 5), h = altura(e, n);
        if (h < 1.1 && h > -2.5 && !cercaMuelle(e, n)) { if (h < 0) risco(e, n, 0.5 + r() * 1.6, 0.8 + r() * 1.3); else peña('bloque', e, n, 0.7 + r() * 1.4, { tono: BASALTO() }); }
      }
      proxPunta = Math.max(proxPunta, th + 2.5);
    } else if (ar > 0.5) {                                       // playa: de trecho en trecho, una punta de piedra
      if (th >= proxPunta && puntaHasta < th) { puntaHasta = th + 0.5 + r() * 0.5; proxPunta = th + 6.5 + r() * 5; }
      if (th <= puntaHasta && !cercaMuelle(e0, n0)) {
        const f = 1 - Math.abs((puntaHasta - th) / 0.5 - 1) * 0.5;                // más alto al centro de la punta
        for (let k = 0; k < 3; k++) if (r() < 0.8) {
          const [e, n] = en((r() - 0.5) * PASO, 0.5 + r() * 15), prof = -altura(e, n), q = r();
          if (prof > 0.05 && prof < 2.4) risco(e, n, (0.6 + q * q * 3.8) * f, 0.9 + q * 1.5 + r() * 0.8);
        }
        for (let k = 0; k < 2; k++) { const [e, n] = en((r() - 0.5) * PASO, -7 + r() * 8); peña(r() < 0.5 ? 'bloque' : 'canto', e, n, 0.35 + r() * 0.9, { tono: BASALTO() }); }
        { const [e, n] = en(0, -3); guijarros(e, n, 5, 5, BASALTO); }
      }
    } else {                                                     // ribera sin arena: piedra suelta a lo largo de la orilla
      if (r() < 0.45 * menos && !cercaMuelle(e0, n0)) {
        const [e, n] = en((r() - 0.5) * PASO, -3 + r() * 9), prof = -altura(e, n);
        if (prof > 0.15) { if (prof < 2.5) risco(e, n, 0.4 + r() * 1.6, 0.7 + r() * 1.2); }
        else peña(r() < 0.6 ? 'bloque' : 'canto', e, n, 0.4 + r() * 1.1, { tono: BASALTO() });
        guijarros(e, n, 3, 3, BASALTO);
      }
    }
  }

  // ── 2) Frente a las villas: peñas oscuras donde su jardín toca el mar ───────────────────────
  D.piezas.filter(p => p.tipo === 'villa').forEach((p, k) => {
    if (k % 2) return;
    r.en(p.id);
    const a = p.mira * Math.PI / 180, s = Math.sin(a), c = Math.cos(a);
    let d = 14; for (; d < 150; d += 1.5) if (altura(p.e + s * d, p.n + c * d) < 0.05) break;
    if (d >= 150) return;
    const th = (Math.atan2(p.e + s * d, p.n + c * d) * 180 / Math.PI + 360) % 360;
    if (sinRocas(th)) return;
    const lado2 = (k % 4 ? 1 : -1) * (5 + r() * 6), be = p.e + s * d + c * lado2, bn = p.n + c * d - s * lado2;     // a un lado: no tapa la vista al frente
    if (cercaMuelle(be, bn)) return;
    for (let i = 0; i < 3; i++) {
      const u = (r() - 0.5) * 9, w = 1 + r() * 7, e = be + c * u + s * w, n = bn - s * u + c * w, prof = -altura(e, n);
      if (prof > 0.05 && prof < 2) risco(e, n, 0.7 + r() * 2.0, 0.8 + r() * 1.3);
    }
    for (let i = 0; i < 3; i++) { const u = (r() - 0.5) * 11, w = -5 + r() * 5, e = be + c * u + s * w, n = bn - s * u + c * w; if (altura(e, n) < 2.2) peña(i ? 'canto' : 'bloque', e, n, 0.35 + r() * 0.8, { tono: BASALTO() }); }
    guijarros(be - s * 2, bn - c * 2, 6, 5, BASALTO);
  });

  // ── 3) Tierra adentro: afloramientos con musgo y derrumbes donde la ladera se para ───────────
  const cuesta = (e, n) => { const x = (altura(e + 5, n) - altura(e - 5, n)) / 10, y = (altura(e, n + 5) - altura(e, n - 5)) / 10; return [x, y, Math.hypot(x, y)]; };      // hacia dónde sube y cuánto
  const PASO_S = 72;
  for (let n = -media + 120; n < media - 120; n += PASO_S) for (let e = -media + 120; e < media - 120; e += PASO_S) {
    r.en(e, n);
    let ce = 0, cn = 0, gx = 0, gy = 0, pe0 = -1;
    for (let i = 0; i < 4; i++) { const a = e + (r() - 0.5) * PASO_S, b = n + (r() - 0.5) * PASO_S, [x, y, p] = cuesta(a, b); if (p > pe0) { ce = a; cn = b; gx = x; gy = y; pe0 = p; } }      // de cuatro lugares, el más parado
    const h = altura(ce, cn);
    if (h < 4) continue;
    const ro = roca(ce, cn), se = selva(ce, cn), alto = h > 170;
    if (jardin(ce, cn) > 0.25 || arena(ce, cn) > 0.2) continue;
    if (r() > (ro > 0.4 ? 0.30 : 0.05) * menos + Math.max(0, Math.min(1, (pe0 - 0.16) / 0.45)) * (alto ? 0.42 : 0.50) * menos) continue;
    if (enPieza(ce, cn, 12) || distCalle(ce, cn) < 5 || enVedado(ce, cn, 6)) continue;
    const m = 2 + (r() * 3 | 0), grande = (alto || ro > 0.4 ? 1.3 : 0.9) + r() * 1.5, musgo = alto ? 0.25 : 0.85, tono = () => { const k = 0.62 + r() * 0.25; return [k, k * 0.97, k * 0.92]; };
    for (let i = 0; i < m; i++) {
      const a = r() * 6.283, d = i ? grande * (0.9 + r() * 1.6) : 0, rueda = i ? (2 + r() * 13) * Math.min(1, pe0 * 2.2) / Math.max(pe0, 0.05) : 0, pe = ce + Math.cos(a) * d - gx * rueda, pn = cn + Math.sin(a) * d - gy * rueda, rad = i ? 0.35 + r() * grande * 0.55 : grande;      // lo suelto acaba ladera abajo
      if (enVedado(pe, pn, rad) || (i && (enPieza(pe, pn, 3) || distCalle(pe, pn) < 2))) continue;
      peña(rad > 0.6 ? 'bloque' : 'guijarro', pe, pn, rad, { tono: tono(), musgo, sale: 0.3 + r() * 0.3, vuelco: 0.35 });
    }
  }

  // ── 3b) Bajo el agua: pedregales al pie de las paredes ───────────────────────────────────────
  for (let n = -media + 60; n < media - 60; n += 56) for (let e = -media + 60; e < media - 60; e += 56) {
    r.en('fondo', e, n);
    let ce = 0, cn = 0, gx = 0, gy = 0, p0 = -1;
    for (let i = 0; i < 4; i++) { const a = e + (r() - 0.5) * 56, b = n + (r() - 0.5) * 56, [x, y, p] = cuesta(a, b); if (p > p0) { ce = a; cn = b; gx = x; gy = y; p0 = p; } }
    const h = altura(ce, cn);
    if (h > -5 || h < -34 || p0 < 0.24 || r() > 0.42 * menos || deBoca(ce, -cn) < 60 || cercaMuelle(ce, cn)) continue;
    const m = 2 + (r() * 3 | 0), g = 0.9 + r() * r() * 2.6;
    for (let i = 0; i < m; i++) {
      const baja = 3 + r() * 11, a = r() * 6.283, d = i * g * 0.7, pe = ce - gx / p0 * baja + Math.cos(a) * d, pn = cn - gy / p0 * baja + Math.sin(a) * d;
      peña('bloque', pe, pn, i ? 0.4 + r() * g * 0.6 : g, { tono: FONDO(), sale: 0.3 + r() * 0.25, vuelco: 0.4, fondo: true });
    }
  }
  // Arcos: dos patas y un lomo de bloques encajados; se pasa nadando por debajo
  for (const [ae, an, rumbo, ancho, alto, grueso] of ARCOS) {
    r.en('arco', ae, an);
    const a = rumbo * Math.PI / 180, dx = Math.sin(a), dn = Math.cos(a), h0 = altura(ae - dx * ancho / 2, an - dn * ancho / 2), h1 = altura(ae + dx * ancho / 2, an + dn * ancho / 2), N = 16;
    for (let i = 0; i <= N; i++) {
      const u = i / N, t = Math.max(0, Math.min(Math.PI, Math.PI * u + (r() - 0.5) * 0.08)), x = -Math.cos(t) * ancho / 2, y = Math.pow(Math.max(0, Math.sin(t)), 0.72) * alto, g = grueso * (1.15 - 0.42 * Math.sin(t)) * (0.85 + r() * 0.3), w = (r() - 0.5) * 0.7;
      pon('risco', ae + dx * x + dn * w, an + dn * x - dx * w, h0 + (h1 - h0) * u + y, g * 1.05, g * 0.95, g * (1.0 + r() * 0.3), { giro: a + r() * 0.6, vuelco: 0.3, tono: FONDO(), choca: true, fondo: true });
    }
  }

  // ── 4) Jardín: grupos de tres cantos rodados junto a las calles, como acento ────────────────
  for (const [cual, ru] of rutas.entries()) {
    if (ru.puente) continue;
    let turno = cual;
    for (let i = 19 + (turno * 7) % 11; i < ru.pts.length - 6; i += 31) {
      const [e0, n0] = ru.pts[i], [ea, na] = ru.pts[i - 1], [eb, nb] = ru.pts[i + 1], l = Math.hypot(eb - ea, nb - na) || 1, nx = -(nb - na) / l, ny = (eb - ea) / l;
      r.en(e0, n0); const s = turno++ % 2 ? 1 : -1, d = ru.ancho / 2 + 2.6 + r() * 1.2, e = e0 + nx * s * d, n = n0 + ny * s * d;
      if (jardin(e, n) < 0.4 || altura(e, n) < 1.5 || enPieza(e, n, 2) || distCalle(e, n) < 1.6 || enVedado(e, n, 2)) continue;
      const g = r() * 6.283;
      [[0, 0, 0.5 + r() * 0.3], [0.95, 0.25, 0.3 + r() * 0.2], [-0.35, 0.85, 0.22 + r() * 0.16]].forEach(([x, y, rad]) => { const pe = e + Math.cos(g) * x - Math.sin(g) * y, pn = n + Math.sin(g) * x + Math.cos(g) * y; peña('canto', pe, pn, rad, { tono: CLARA(), achata: 0.6 + r() * 0.2, sale: 0.5, vuelco: 0.12 }); });
    }
  }

  // ── Mallas ──────────────────────────────────────────────────────────────────────────────────
  const grupo = new THREE.Group(); grupo.name = 'rocas';
  const mat = material('roca_obj').clone();
  mat.vertexColors = true; mat.name = 'roca_mojada';
  mat.onBeforeCompile = sh => {                                                // mojada y brillante junto al agua, con una franja de verdín
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying float vAltM;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvAltM = position.y;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vAltM;')
      .replace('#include <color_fragment>', `#include <color_fragment>
        float rMoj = 1.0 - smoothstep(0.2, 1.5, vAltM);
        float rAlga = smoothstep(-0.9, -0.1, vAltM) * (1.0 - smoothstep(0.1, 0.55, vAltM));
        diffuseColor.rgb *= mix(1.0, 0.5, rMoj);
        diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(0.7, 1.0, 0.55), rAlga * 0.6);`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, 0.2, rMoj * 0.85);');
  };
  mat.customProgramCacheKey = () => 'roca-mojada';
  const hondas = [];                                                           // lo del fondo del mar: sólo se dibuja de cerca y casi a flor de agua, y no da sombra
  for (const L of lotes.values()) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(L.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(L.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(L.u, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(L.c, 3));
    g.computeBoundingSphere();
    const malla = new THREE.Mesh(g, mat); malla.castShadow = !L.fondo; malla.receiveShadow = true; malla.matrixAutoUpdate = false;
    if (L.fondo) { malla.visible = false; hondas.push({ malla, x: L.e, z: -L.ne }); }
    grupo.add(malla);
  }
  if (choque.n) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(choque.p, 3)); mundo.colisiones.agrega(g); }

  // Espuma: un anillo de encaje blanco que respira alrededor de cada risco
  let espuma = null;
  if (espumas.length) {
    const P = [], U = [], I = [], SEG = 14;
    for (const [e, n, rw, rm] of espumas) {
      const base = P.length / 3, fase = r() * 6.283, r0 = rw * 0.72, r1 = rw + 0.9 + Math.min(2.2, rm * 0.5);
      for (let i = 0; i <= SEG; i++) { const a = i / SEG * 6.283, ca = Math.cos(a), sa = Math.sin(a), k = 0.88 + 0.24 * h3(i % SEG, base, 7); P.push(e + ca * r0, 0.045, -n + sa * r0, e + ca * r1 * k, 0.045, -n + sa * r1 * k); U.push(0, fase, 1, fase); }
      for (let i = 0; i < SEG; i++) { const a = base + i * 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
    espuma = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: true,
      uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { uT: { value: 0 }, uLuz: { value: new THREE.Color(1, 1, 1) } }]),
      vertexShader: `varying vec2 vUv; varying vec3 vW;
        #include <common>
        #include <fog_pars_vertex>
        void main(){ vUv = uv; vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; vec4 mvPosition = viewMatrix * w; gl_Position = projectionMatrix * mvPosition;
          #include <fog_vertex>
        }`,
      fragmentShader: `varying vec2 vUv; varying vec3 vW; uniform float uT; uniform vec3 uLuz;
        #include <common>
        #include <fog_pars_fragment>
        float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
        float nz(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hh(i), hh(i + vec2(1, 0)), f.x), mix(hh(i + vec2(0, 1)), hh(i + vec2(1, 1)), f.x), f.y); }
        float fbm(vec2 p){ return 0.55 * nz(p) + 0.3 * nz(p * 2.1 + 3.7) + 0.15 * nz(p * 4.3 + 9.1); }
        void main(){
          float pulso = 0.5 + 0.5 * sin(uT * 0.8 + vUv.y);
          float alcance = mix(0.5, 1.0, pulso);
          float n = fbm(vW.xz * 1.6 + vec2(uT * 0.07, -uT * 0.05)) + 0.5 * fbm(vW.xz * 4.5 - vec2(uT * 0.11, uT * 0.06));
          float a = (1.0 - smoothstep(alcance * 0.3, alcance, vUv.x)) * smoothstep(0.52, 0.86, n + (1.0 - vUv.x) * 0.5);
          gl_FragColor = vec4(vec3(0.95, 0.97, 0.97) * (uLuz * 0.9 + 0.1), a * 0.92);
          gl_FragColor.rgb = pow(max(gl_FragColor.rgb, 0.0), vec3(2.0));
          #include <colorspace_fragment>

          #include <fog_fragment>
        }`,
    }));
    espuma.renderOrder = 3; espuma.name = 'espuma_rocas';
    grupo.add(espuma);
  }
  mundo.escena.add(grupo);
  const total = cuenta.risco + cuenta.bloque + cuenta.canto + cuenta.guijarro;
  console.info(`[rocas] ${total} rocas (${cuenta.risco} riscos, ${cuenta.bloque} bloques, ${cuenta.canto} cantos, ${cuenta.guijarro} guijarros) en ${lotes.size} mallas · ${Math.round(tris / 1000)} mil triángulos · ${espumas.length} con espuma · ${choque.n} que estorban`);

  return {
    piedras, total, cuenta,
    actualiza(dt, t) {
      const p = mundo.camara.position; for (let i = 0; i < hondas.length; i++) { const o = hondas[i]; o.malla.visible = p.y < 25 && Math.max(Math.abs(p.x - o.x), Math.abs(p.z - o.z)) < CELDA / 4 + VE_FONDO; }
      if (espuma) { espuma.material.uniforms.uT.value = t; if (mundo.amb.luzAgua) espuma.material.uniforms.uLuz.value.copy(mundo.amb.luzAgua); }
    },
  };
}
