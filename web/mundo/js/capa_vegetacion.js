// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de vegetación: siembra palmeras, selva y jardines con reglas (playa, orillas de las calles, jardines
// del resort, laderas del volcán) y los dibuja por bloques de 200 m: de cerca, hojas que se mecen; de lejos,
// siluetas baratas. Para cambiar una planta: flora.js. Para cambiar dónde crece: las reglas de aquí.
import * as THREE from 'three';
import { D, altura } from './datos.js';
import { especies, uViento, azarDe } from './flora.js';

const BLOQUE = 200, CERCA = 230, SUELTA = 280;

async function pixeles(url) {
  const img = new Image();
  img.src = url;
  await img.decode();
  const cv = document.createElement('canvas');
  cv.width = img.width; cv.height = img.height;
  const g = cv.getContext('2d', { willReadFrequently: true });
  g.drawImage(img, 0, 0);
  return { w: img.width, h: img.height, d: g.getImageData(0, 0, img.width, img.height).data };
}

export async function monta(mundo) {
  const [mk, sv, indice] = await Promise.all([
    pixeles('./datos/mascaras.png'), pixeles('./datos/selva.png'),
    fetch('./modelos/indice.json').then(r => r.json()).catch(() => ({})),
  ]);
  const { media } = D.meta, lado = 2 * media;
  const px = (im, e, n, canal) => {
    const x = Math.min(im.w - 1, Math.max(0, Math.round((e + media) / lado * (im.w - 1))));
    const y = Math.min(im.h - 1, Math.max(0, Math.round((media - n) / lado * (im.h - 1))));
    return im.d[(y * im.w + x) * 4 + canal] / 255;
  };
  const arena = (e, n) => px(mk, e, n, 0), roca = (e, n) => px(mk, e, n, 1), jardin = (e, n) => px(mk, e, n, 2), selva = (e, n) => px(sv, e, n, 0);

  // Zonas donde no se siembra: huella de cada edificio (+margen) y las calles
  const VARIANTES = ['villa', 'villa_b', 'villa_c'];
  const huellas = D.piezas.map(p => {
    const c = (indice[p.tipo === 'villa' ? VARIANTES[p.variante || 0] : p.tipo] || {}).caja || [-10, -10, 0, 10, 10, 0];
    const a = p.mira * Math.PI / 180;
    return { e: p.e, n: p.n, s: Math.sin(a), c: Math.cos(a), x0: c[0] - 2.2, x1: c[3] + 2.2, y0: c[1] - 2.2, y1: c[4] + 2.2, r: Math.hypot(Math.max(-c[0], c[3]), Math.max(-c[1], c[4])) + 4 };
  });
  const enEdificio = (e, n) => {
    for (const h of huellas) {
      const dx = e - h.e, dn = n - h.n;
      if (dx * dx + dn * dn > h.r * h.r) continue;
      const x = dx * h.c - dn * h.s, y = dx * h.s + dn * h.c;
      if (x > h.x0 && x < h.x1 && y > h.y0 && y < h.y1) return true;
    }
    return false;
  };
  const calle = new Set(), CEL = 2;
  const rutas = mundo.capas.caminos?.rutas || [];
  for (const r of rutas) {
    const k = Math.ceil((r.ancho / 2 + 1.6) / CEL);
    for (const [e, n] of r.pts) { const i = Math.round(e / CEL), j = Math.round(n / CEL); for (let a = -k; a <= k; a++) for (let b = -k; b <= k; b++) calle.add((i + a) * 8192 + (j + b)); }
  }
  const enCalle = (e, n) => calle.has(Math.round(e / CEL) * 8192 + Math.round(n / CEL));

  // ── Siembra ─────────────────────────────────────────────────────────────────────────────
  const E = especies();
  const bloques = new Map();
  const dens = mundo.calidad.veg;
  let total = 0;
  function pon(especie, e, n, escala, r, tinte) {
    const h = altura(e, n);
    if (h < 0.9) return;
    const bi = Math.floor(e / BLOQUE), bj = Math.floor(n / BLOQUE), clave = bi * 1000 + bj;
    let b = bloques.get(clave);
    if (!b) { b = { cx: (bi + 0.5) * BLOQUE, cz: -(bj + 0.5) * BLOQUE, cy: h, plantas: {}, cerca: null, lejos: null, esCerca: false }; bloques.set(clave, b); }
    const v = Math.floor(r() * E[especie].length), lista = (b.plantas[especie + v] ??= { especie, v, items: [] });
    lista.items.push({ x: e, y: h - 0.05, z: -n, giro: r() * 6.283, s: escala, tinte });
    total++;
  }
  const verdeAzar = r => { const k = 0.82 + r() * 0.3; return [k * (0.92 + r() * 0.16), k, k * (0.85 + r() * 0.2)]; };
  const FLORES = [[1.0, 0.16, 0.52], [1.0, 0.95, 0.90], [1.0, 0.35, 0.12], [0.95, 0.12, 0.16], [1.0, 0.72, 0.2]];
  const r = azarDe(20260);

  // 1) Orillas de las calles: cocoteros alternados y setos en flor
  for (const ruta of rutas) {
    if (ruta.puente) continue;
    const pts = ruta.pts, cada = Math.round(13 / 2.5);
    for (let i = 2; i < pts.length - 2; i++) {
      const [e, n] = pts[i], [ea, na] = pts[i - 1], [eb, nb] = pts[i + 1];
      const tx = eb - ea, tn = nb - na, l = Math.hypot(tx, tn) || 1, nx = -tn / l, nn = tx / l;
      if (i % cada === 0) {
        const lado2 = (i / cada | 0) % 2 ? 1 : -1, d = ruta.ancho / 2 + 2.4 + r() * 1.2;
        const pe = e + nx * lado2 * d, pn = n + nn * lado2 * d;
        if (!enEdificio(pe, pn) && !enCalle(pe, pn)) pon(r() < 0.82 ? 'cocotero' : 'arbol', pe, pn, 0.85 + r() * 0.4, r, verdeAzar(r));
      }
      if (i % 2 === 0) for (const lado2 of [-1, 1]) {
        if (r() > 0.62 * dens) continue;
        const d = ruta.ancho / 2 + 1.5 + r() * 1.4, pe = e + nx * lado2 * d, pn = n + nn * lado2 * d;
        if (enEdificio(pe, pn) || enCalle(pe, pn)) continue;
        const flor = r() < 0.55;
        pon(flor ? 'flor' : 'arbusto', pe, pn, 0.8 + r() * 0.7, r, flor ? FLORES[(ruta.largo + i / 40 | 0) % FLORES.length] : verdeAzar(r));
      }
    }
  }
  // 2) Rejilla con temblor sobre toda la isla: playa, jardines, llano y selva
  const P = 7;
  for (let n = -media + 60; n < media - 60; n += P) for (let e = -media + 60; e < media - 60; e += P) {
    const pe = e + (r() - 0.5) * P, pn = n + (r() - 0.5) * P, k = r();
    const h = altura(pe, pn);
    if (h < 1.3 || h > 330) continue;
    const ar = arena(pe, pn), ro = roca(pe, pn), ja = jardin(pe, pn), se = selva(pe, pn);
    if (ro > 0.55) continue;
    let especie = null, escala = 1;
    if (ar > 0.12) {                                   // fondo de playa: cocoteros
      if (ar < 0.92 && h > 1.7 && k < 0.20) { especie = 'cocotero'; escala = 0.9 + r() * 0.5; }
    } else if (ja > 0.35) {                            // jardines del resort
      if (k < 0.075) { especie = 'cocotero'; escala = 0.85 + r() * 0.45; }
      else if (k < 0.105) { especie = 'arbol'; escala = 0.65 + r() * 0.3; }
      else if (k < 0.20 * dens + 0.105) { especie = r() < 0.5 ? 'flor' : 'arbusto'; escala = 0.8 + r() * 0.8; }
      else if (k < 0.24 * dens + 0.105) { especie = 'platanera'; escala = 0.8 + r() * 0.5; }
    } else if (se > 0.25) {                            // selva de las laderas
      if (k < se * 0.34) { especie = r() < 0.9 ? 'arbol' : 'cocotero'; escala = 0.85 + r() * 0.75; }
      else if (k < se * 0.34 + 0.05 * dens) { especie = 'platanera'; escala = 1.0 + r() * 0.8; }
    } else if (k < 0.05) { especie = r() < 0.6 ? 'arbol' : 'cocotero'; escala = 0.8 + r() * 0.5; }   // llano: manchones
    else if (k < 0.05 + 0.05 * dens) { especie = 'arbusto'; escala = 0.9 + r() * 0.8; }
    if (!especie || enCalle(pe, pn) || enEdificio(pe, pn)) continue;
    pon(especie, pe, pn, escala, r, especie === 'flor' ? FLORES[Math.floor(r() * FLORES.length)] : verdeAzar(r));
  }

  // ── Dibujo por bloques ──────────────────────────────────────────────────────────────────
  const grupo = new THREE.Group();
  grupo.name = 'vegetacion';
  mundo.escena.add(grupo);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), eje = new THREE.Vector3(0, 1, 0), v3 = new THREE.Vector3(), s3 = new THREE.Vector3(), col = new THREE.Color();
  function instancias(b, nivel) {
    const g = new THREE.Group();
    let listas = Object.values(b.plantas);
    if (nivel === 'lejos') {                           // de lejos: una sola forma por especie → menos llamadas de dibujo
      const junta = {};
      for (const l of listas) (junta[l.especie] ??= { especie: l.especie, v: 0, items: [] }).items.push(...l.items);
      listas = Object.values(junta);
    }
    for (const lista of listas) {
      const partes = E[lista.especie][lista.v][nivel], n = lista.items.length;
      for (const { geo, mat } of partes) {
        const im = new THREE.InstancedMesh(geo, mat, n);
        for (let i = 0; i < n; i++) {
          const it = lista.items[i];
          q.setFromAxisAngle(eje, it.giro);
          im.setMatrixAt(i, m4.compose(v3.set(it.x, it.y, it.z), q, s3.setScalar(it.s)));
          im.setColorAt(i, col.setRGB(it.tinte[0], it.tinte[1], it.tinte[2]));
        }
        im.castShadow = nivel === 'cerca';
        im.receiveShadow = nivel === 'cerca';
        im.computeBoundingSphere();
        g.add(im);
      }
    }
    grupo.add(g);
    return g;
  }
  for (const b of bloques.values()) b.lejos = instancias(b, 'lejos');

  function actualiza(camPos) {
    for (const b of bloques.values()) {
      const d = Math.hypot(camPos.x - b.cx, camPos.z - b.cz) - BLOQUE * 0.5 + Math.abs(camPos.y - b.cy) * 0.6;
      const quiere = b.esCerca ? d < SUELTA : d < CERCA;
      if (quiere === b.esCerca) continue;
      b.esCerca = quiere;
      if (quiere && !b.cerca) b.cerca = instancias(b, 'cerca');
      if (b.cerca) b.cerca.visible = quiere;
      b.lejos.visible = !quiere;
    }
  }
  actualiza(mundo.camara.position);
  console.info(`[vegetación] ${total} plantas en ${bloques.size} bloques`);

  let espera = 0;
  return {
    total, bloques,
    actualiza(dt, t) { uViento.value = t; espera -= dt; if (espera <= 0) { espera = 0.4; actualiza(mundo.camara.position); } },
  };
}
