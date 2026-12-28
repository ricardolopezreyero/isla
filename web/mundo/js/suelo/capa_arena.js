// RLR · Isla La Encantada — Ricardo López Reyero
// Capa «arena»: lo que deja el día en la playa. Huellas de pies descalzos que van y vienen por la orilla, conchas y
// caracoles en la línea de la marea, pedacitos de coral blanco y hebras de alga seca. Todo se siembra por celda
// alrededor del caminante (siempre lo mismo en el mismo sitio) y desaparece lejos: no pesa en el resto de la isla.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { altura } from '../nucleo/datos.js';

const h2 = (i, j, s = 0) => { let x = Math.imul(i, 374761393) ^ Math.imul(j, 668265263) ^ Math.imul(s + 1, 1274126177); x = Math.imul(x ^ (x >>> 13), 1274126177); x ^= x >>> 16; return (x >>> 0) / 4294967296; };

/** Pie descalzo hundido en la arena: un relieve (talón y dedos más hondos, bordito levantado) → normales + sombra leve. */
function lienzosHuella() {
  const W = 128, H = 256, alto = new Float32Array(W * H), P = [[60, 212, 20, 25, 0, 1], [66, 178, 18, 34, 0.06, 0.9], [70, 146, 18, 36, 0.06, 0.8], [64, 104, 29, 32, -0.22, 1], [44, 56, 10.5, 14, -0.1, 1], [63, 48, 8, 10, 0, 0.9], [78, 52, 7, 9, 0, 0.85], [91, 61, 6.5, 8, 0, 0.8], [101, 73, 5.5, 7, 0, 0.75]];
  const paso = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let hondo = 0, borde = 0; for (const [cx, cy, a, b, g, k] of P) { const c = Math.cos(g), s = Math.sin(g), u = ((x - cx) * c + (y - cy) * s) / a, v = (-(x - cx) * s + (y - cy) * c) / b, d = (Math.hypot(u, v) - 1) * Math.min(a, b); hondo = Math.max(hondo, k * (1 - paso(-13, 6, d))); borde = Math.max(borde, Math.exp(-(((d - 8) / 5) ** 2)) * k); } alto[y * W + x] = -hondo + 0.30 * borde * (1 - hondo) + (h2(x >> 1, y >> 1, 40) - 0.5) * 0.05 * Math.max(hondo, borde); }
  const lienzo = f => { const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d'), im = x.createImageData(W, H); for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) im.data.set(f(i, j), (j * W + i) * 4); x.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.anisotropy = 8; return t; };
  const A = (i, j) => alto[Math.min(H - 1, Math.max(0, j)) * W + Math.min(W - 1, Math.max(0, i))];
  const color = lienzo((i, j) => { const h = A(i, j), o = Math.max(0, -h); return [210 - 66 * o, 198 - 67 * o, 175 - 66 * o, 205 * paso(0.10, 0.75, Math.abs(h))]; }); color.colorSpace = THREE.SRGBColorSpace;
  return { color, normal: lienzo((i, j) => { const dx = (A(i + 1, j) - A(i - 1, j)) * 5.5, dy = (A(i, j + 1) - A(i, j - 1)) * 5.5, l = Math.hypot(dx, dy, 1); return [(-dx / l * 0.5 + 0.5) * 255, (dy / l * 0.5 + 0.5) * 255, (0.5 / l + 0.5) * 255, 255]; }) };
}
/** Concha de abanico: costillas que salen del gozne y un domo suave. */
function abanico() {
  const n = 22, m = 5, g = new THREE.BufferGeometry(), P = [], I = [], C = [];
  for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) { const a = (i / n - 0.5) * 2.5, r = j / m, cos = Math.cos(i * Math.PI), R = r * (1 + 0.03 * cos), y = 0.34 * Math.sin(Math.PI * Math.min(1, 0.18 + r * 0.82)) * Math.cos(a * 0.75) + 0.035 * cos * r; P.push(Math.sin(a) * R, y, -Math.cos(a) * R + 0.5); const b = 0.80 + 0.2 * Math.cos(r * 17) * 0.5 + 0.06 * cos; C.push(b, b * (0.86 - r * 0.10), b * (0.76 - r * 0.16)); }
  for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i, b = a + n + 1; I.push(a, a + 1, b, a + 1, b + 1, b); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
/** Caracolito: tubo que gira y se afina. */
function caracol() {
  const n = 60, m = 8, g = new THREE.BufferGeometry(), P = [], I = [], C = [];
  for (let k = 0; k <= n; k++) { const t = k / n, a = t * 6.283 * 4.2, q = Math.pow(1 - t, 1.25), R = 0.30 * q, r = 0.25 * q + 0.008, x = -0.35 + t * 1.35; for (let i = 0; i <= m; i++) { const b = i / m * 6.283, d = R + r * Math.cos(b); P.push(x + r * Math.sin(b) * 0.95, 0.26 + d * Math.sin(a), d * Math.cos(a)); const f = 0.82 + 0.16 * Math.sin(a * 5 + b); C.push(f, f * 0.80, f * 0.62); } }
  for (let k = 0; k < n; k++) for (let i = 0; i < m; i++) { const a = k * (m + 1) + i, b = a + m + 1; I.push(a, b, a + 1, a + 1, b, b + 1); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
/** Ramita de coral blanco, gastada por el mar. */
function coral() {
  const L = []; const palo = (x, z, a, l, r) => { const c = new THREE.CapsuleGeometry(r, l, 3, 7).rotateZ(Math.PI / 2).translate(l / 2, 0, 0).rotateY(a).translate(x, r * 0.8, z); L.push(c); return [x + Math.cos(a) * l, z - Math.sin(a) * l]; };
  const p = palo(-0.4, 0, 0.1, 0.5, 0.12); palo(p[0], p[1], 0.7, 0.42, 0.095); palo(p[0], p[1], -0.6, 0.36, 0.09); palo(-0.18, 0, 1.4, 0.26, 0.08);
  const g = mergeGeometries(L.map(x => x.toNonIndexed()), false); g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(g.attributes.position.count * 3).fill(0.88), 3)); return g;
}
/** Enredo de alga seca. */
function alga() {
  const L = []; for (let k = 0; k < 7; k++) { const pts = []; let a = k * 0.9, x = (k % 3 - 1) * 0.12, z = (k % 2 - 0.5) * 0.15; for (let i = 0; i < 9; i++) { pts.push(new THREE.Vector3(x, 0.02 + 0.05 * Math.abs(Math.sin(i * 1.7 + k)), z)); a += Math.sin(i * 2.1 + k * 1.3) * 0.9; x += Math.cos(a) * 0.13; z += Math.sin(a) * 0.13; } L.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 18, 0.011, 4)); }
  const g = mergeGeometries(L, false), c = new Float32Array(g.attributes.position.count * 3); for (let i = 0; i < c.length; i += 3) { const f = 0.75 + 0.25 * Math.sin(i); c[i] = 0.17 * f; c[i + 1] = 0.115 * f; c[i + 2] = 0.055 * f; } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g;
}

export async function monta(mundo) {
  const arena = (e, n) => mundo.capas.vegetacion?.suelo?.arena?.(e, n) ?? 1;      // dónde hay arena lo sabe la capa de vegetación
  const cal = mundo.calidad.nombre; if (cal === 'baja') return { actualiza() {} };
  const R = cal === 'alta' ? 34 : 24, RH = cal === 'alta' ? 60 : 42, grupo = new THREE.Group(); grupo.name = 'arena'; mundo.escena.add(grupo);
  const mate = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.48, side: THREE.DoubleSide }), seca = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95 });
  const LH = lienzosHuella(), hue = new THREE.MeshStandardMaterial({ map: LH.color, normalMap: LH.normal, normalScale: new THREE.Vector2(1.7, 1.7), transparent: true, depthWrite: false, roughness: 1, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
  const pon = (nombre, geo, mat, cap) => { const im = new THREE.InstancedMesh(geo, mat, cap); im.count = 0; im.frustumCulled = false; im.receiveShadow = true; im.name = 'arena:' + nombre; im.setColorAt(0, new THREE.Color(1, 1, 1)); grupo.add(im); return { im, cap, n: 0 }; };
  const plano = () => new THREE.PlaneGeometry(0.135, 0.27).rotateX(-Math.PI / 2), espejo = plano(); { const uv = espejo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, 1 - uv.getX(i)); }      // el otro pie: la misma huella con el dibujo volteado (escala negativa la dejaría de espaldas)
  const K = { huella: pon('huella', plano(), hue, 1000), huellaB: pon('huellaB', espejo, hue, 1000), abanico: pon('abanico', abanico(), mate, 700), caracol: pon('caracol', caracol(), mate, 400), coral: pon('coral', coral(), seca, 500), alga: pon('alga', alga(), seca, 260) };
  K.huella.im.renderOrder = K.huellaB.im.renderOrder = 1;
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), qg = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), nor = new THREE.Vector3(), p = new THREE.Vector3(), s = new THREE.Vector3(), col = new THREE.Color();
  const grad = (e, n) => [(altura(e + 1.5, n) - altura(e - 1.5, n)) / 3, (altura(e, n + 1.5) - altura(e, n - 1.5)) / 3];
  function planta(k, e, n, giro, tam, lev, c) {
    if (k.n >= k.cap) return; const [gx, gn] = grad(e, n); nor.set(-gx, 1, gn).normalize(); q.setFromUnitVectors(Y, nor).multiply(qg.setFromAxisAngle(Y, giro));
    k.im.setMatrixAt(k.n, m4.compose(p.set(e, altura(e, n) + lev, -n), q, s.set(tam, tam, tam))); k.im.setColorAt(k.n++, col.setRGB(c[0], c[1], c[2]));
  }
  const TONOS = [[1, 0.98, 0.92], [1, 0.80, 0.68], [0.95, 0.72, 0.60], [0.86, 0.82, 0.86], [1, 0.90, 0.70], [0.72, 0.52, 0.42]];
  function siembra(ce, cn) {
    for (const k of Object.values(K)) k.n = 0;
    // Conchas, coral y alga: apretadas en la línea de la marea, sueltas en lo demás
    const P = 0.62; for (let i = Math.floor((ce - R) / P); i <= Math.floor((ce + R) / P); i++) for (let j = Math.floor((cn - R) / P); j <= Math.floor((cn + R) / P); j++) {
      const z = h2(i, j, 1); if (z > 0.42) continue; const e = (i + h2(i, j, 2)) * P, n = (j + h2(i, j, 3)) * P; if ((e - ce) ** 2 + (n - cn) ** 2 > R * R) continue;
      const h = altura(e, n); if (h < 0.35 || h > 3.4) continue; const linea = Math.exp(-(((h - 1.05 - 0.16 * Math.sin(e * 0.11 + n * 0.07)) / 0.16) ** 2)); if (z > 0.022 + 0.40 * linea || arena(e, n) < 0.6) continue;
      const t = h2(i, j, 4), g = h2(i, j, 5) * 6.283, c = TONOS[h2(i, j, 6) * 6 | 0], w = h2(i, j, 7);
      if (t < 0.42) planta(K.abanico, e, n, g, 0.016 + w * w * 0.026, -0.002, c); else if (t < 0.62) planta(K.caracol, e, n, g, 0.018 + w * w * 0.03, -0.003, c); else if (t < 0.86) planta(K.coral, e, n, g, 0.03 + w * 0.045, -0.002, [1, 0.98, 0.94]); else if (linea > 0.35) planta(K.alga, e, n, g, 0.22 + w * 0.38, 0, [1, 1, 1]);
    }
    // Huellas: paseos a lo largo de la orilla; cada pie, el suyo
    const Q = 13; for (let i = Math.floor((ce - RH) / Q); i <= Math.floor((ce + RH) / Q); i++) for (let j = Math.floor((cn - RH) / Q); j <= Math.floor((cn + RH) / Q); j++) {
      if (h2(i, j, 11) > 0.55) continue; let e = (i + h2(i, j, 12)) * Q, n = (j + h2(i, j, 13)) * Q; const h0 = altura(e, n); if (h0 < 0.7 || h0 > 3.2 || arena(e, n) < 0.7) continue;
      const va = h2(i, j, 14) < 0.5 ? 1 : -1, sube = h2(i, j, 15) < 0.22 ? 1 : 0, paso = 0.58 + h2(i, j, 16) * 0.14, chico = 0.86 + h2(i, j, 17) * 0.24, N = 22 + h2(i, j, 18) * 34 | 0, vag = h2(i, j, 19) * 6;
      for (let k = 0; k < N; k++) {
        const [gx, gn] = grad(e, n), l = Math.hypot(gx, gn) || 1, tx = sube ? gx / l : -gn / l, tn = sube ? gn / l : gx / l, a = Math.atan2(tn * va, tx * va) + Math.sin(k * 0.16 + vag) * 0.38;
        e += Math.cos(a) * paso; n += Math.sin(a) * paso; const h = altura(e, n); if (h < 0.55 || h > 3.4 || arena(e, n) < 0.6) break;
        const lado = k % 2 ? 1 : -1, d = lado * 0.085, f = h2(i * 57 + k, j, 20); planta(lado > 0 ? K.huellaB : K.huella, e - Math.sin(a) * d, n + Math.cos(a) * d, a - Math.PI / 2 + lado * (0.08 + f * 0.08), chico, 0.006, [1, 1, 1]);
      }
    }
    for (const k of Object.values(K)) { k.im.count = k.n; k.im.instanceMatrix.needsUpdate = true; k.im.instanceColor.needsUpdate = true; }
  }
  const centro = new THREE.Vector3(1e9, 0, 0); let espera = 0;
  return {
    estado: () => Object.fromEntries(Object.entries(K).map(([k, v]) => [k, v.n])),
    actualiza(dt) {
      if ((espera -= dt) > 0) return; espera = 0.3; const c = mundo.camara.position; if ((c.x - centro.x) ** 2 + (c.z - centro.z) ** 2 < 36) return;
      centro.copy(c); const bajo = c.y - altura(c.x, -c.z) < 25; grupo.visible = bajo; if (bajo) siembra(c.x, -c.z);
    },
  };
}
