// RLR · Isla La Encantada — Ricardo López Reyero
// Las dos costuras que más se notan cuando algo no es de la medida de uno: el cuello y la entrepierna. Vale para toda prenda, sin tocarlas una por una.
//   entrepierna(geometría, esqueleto)            entre las piernas la tela y la piel se reparten parejo: al dar el paso no se estiran ni se asoman. Una vez por corte
//   alCuello(geometría, mallas, piel, cuánto)    cierra el cuello de la prenda sobre el cuello de quien la trae y lo sube a donde va. `cuánto`: «cuello» en data/ropa.json (1: de camisa; menos: redondo)
//   solapa(geometría, esqueleto)                 el cuello del saco por la nuca, entero. Una vez por corte
//   porDentro(geometría)                         la camisa, siempre por dentro del saco o del chaleco. Una vez por corte
// Lo usa ropa.js; lo vigila herramientas/pruebas/costuras.cjs
import * as THREE from 'three';

const _RLR = 'Ricardo López Reyero';
const _v = new THREE.Vector3(), _m = new THREE.Matrix4();
const suave = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const hueso = (sk, n) => sk.bones.findIndex(b => b.name === n), donde = (sk, i) => new THREE.Vector3().setFromMatrixPosition(_m.copy(sk.boneInverses[i]).invert());

// ── Entrepierna ──
const PIERNA = ['muslo', 'muslo_giro1', 'muslo_giro2', 'pierna', 'pierna_giro1', 'pierna_giro2', 'pie', 'punta'];
/** De qué pierna es cada punto: abajo del tiro el pantalón son dos tubos sueltos; se sigue la tela para saber cuál es cuál (los muslos se enciman en el centro, así que no basta ver de qué lado está). null: no se separan. */
const SUELTO = 9;
function tubos(g, TIRO, signo) {
  const p = g.attributes.position, n = p.count, I = g.index.array, de = new Int32Array(n), raiz = a => { while (de[a] !== a) a = de[a] = de[de[a]]; return a; }, igual = new Map();
  for (let i = 0; i < n; i++) { de[i] = i; if (p.getY(i) > TIRO || p.getY(i) < 0.3) continue; const c = Math.round(p.getX(i) * 20000) + ',' + Math.round(p.getY(i) * 20000) + ',' + Math.round(p.getZ(i) * 20000), k = igual.get(c); if (k === undefined) igual.set(c, i); else de[i] = k; }
  const base = de.slice();
  for (const baja of [0.009, 0.02, 0.035, 0.055]) {
    de.set(base); for (let t = 0; t < I.length; t += 3) { const a = I[t], b = I[t + 1], c = I[t + 2]; if (Math.max(p.getY(a), p.getY(b), p.getY(c)) < TIRO - baja && Math.min(p.getY(a), p.getY(b), p.getY(c)) > 0.3) { de[raiz(a)] = raiz(b); de[raiz(b)] = raiz(c); } }
    const X = new Map(); for (let i = 0; i < n; i++) if (p.getY(i) < TIRO - baja && p.getY(i) > 0.3) { const r = raiz(i), c = X.get(r) || [0, 0, 9, -9], x = p.getX(i) * signo; c[0]++; c[1] += x; c[2] = Math.min(c[2], x); c[3] = Math.max(c[3], x); X.set(r, c); }
    const L = [...X.values()].sort((A, B) => B[0] - A[0]); if (L.length < 2 || L[1][0] < L[0][0] * 0.4 || L[0][1] * L[1][1] > 0) continue;
    const r = new Int8Array(n); for (let i = 0; i < n; i++) { const c = p.getY(i) < TIRO - baja && p.getY(i) > 0.3 && X.get(raiz(i)); r[i] = !c ? 0 : c[2] < -0.05 && c[3] > 0.05 ? SUELTO : c[0] > 20 ? Math.sign(c[1]) : 0; }      // lo que va de un lado al otro (el faldón del saco) no es pierna
    if (baja > 0.009) {                                                                        // las piernas venían pegadas por un hilo: de ahí hacia arriba, cada punto es de la pierna de su vecino de abajo
      const raizB = a => { while (base[a] !== a) a = base[a]; return a; }, de1 = new Map(); for (let i = 0; i < n; i++) if (r[i] && !de1.has(raizB(i))) de1.set(raizB(i), r[i]);
      for (let v = 0, hubo = true; v < 30 && hubo; v++) { hubo = false; const nuevos = new Map(); for (let t = 0; t < I.length; t += 3) { const q = [I[t], I[t + 1], I[t + 2]]; if (Math.max(p.getY(q[0]), p.getY(q[1]), p.getY(q[2])) >= TIRO - 0.009 || Math.min(p.getY(q[0]), p.getY(q[1]), p.getY(q[2])) < 0.3) continue; const e = q.map(k => de1.get(raizB(k)) || 0), L = e.find(k => k); if (L) for (let k = 0; k < 3; k++) if (!e[k]) nuevos.set(raizB(q[k]), L); } for (const [k, L] of nuevos) { de1.set(k, L); hubo = true; } }
      for (let i = 0; i < n; i++) if (!r[i] && p.getY(i) < TIRO && p.getY(i) > 0.3) r[i] = de1.get(raizB(i)) || 0;
    }
    return r;
  }
  return null;
}
/** Cada pierna del pantalón sigue a la suya. En el molde de hombre, donde los muslos se enciman, la tela quedó amarrada a las dos piernas a la vez: parado no se ve, al dar el paso se estiraba y se asomaba.
 *  En la costura del tiro, y nada más ahí, se reparte entre las dos piernas y la cadera. Lo que aun así cruza de un muslo al otro (el molde de piel los trae pegados) se quita. */
export function entrepierna(g, sk) {
  let lados, tubo; if (g.userData.entrepierna) return; g.userData.entrepierna = true;
  const mi = hueso(sk, 'muslo_i'), otro = new Map(), izq = new Set(), alto = donde(sk, mi).y, signo = Math.sign(donde(sk, mi).x) || 1, TIRO = alto - 0.187;      // el tiro: donde se juntan las dos piernas
  for (const n of PIERNA) { const a = hueso(sk, n + '_i'), b = hueso(sk, n + '_d'); if (a < 0 || b < 0) continue; otro.set(a, b); otro.set(b, a); izq.add(a); }
  // Cada triángulo es de una sola pierna: el que traía un punto de la otra se queda con una copia suya de ese punto
  { const p = g.attributes.position, n = p.count, tela = !!g.attributes._dato, T = tubos(g, TIRO, signo) || tela && new Int8Array(n).fill(SUELTO), I = Array.from(g.index.array), lado = new Int8Array(n), copia = new Map(), de = [], sobra = new Set(); for (let i = 0; i < n; i++) lado[i] = T?.[i] || Math.sign(p.getX(i) * signo) || 1;
    for (let t = 0; t < I.length; t += 3) { const v = [I[t], I[t + 1], I[t + 2]], s = lado[v[0]] + lado[v[1]] + lado[v[2]]; if (Math.abs(s) === 3 || Math.max(p.getY(v[0]), p.getY(v[1]), p.getY(v[2])) >= TIRO - 0.02 && !(tela && T && Math.min(p.getY(v[0]), p.getY(v[1]), p.getY(v[2])) < TIRO - 0.05) || p.getY(v[0]) < 0.3) continue; if (T && v.some(k => T[k] === SUELTO)) continue; if (!tela) { sobra.add(t); continue; } const L = Math.sign(s); for (let k = 0; k < 3; k++) if (lado[v[k]] !== L) { let c = copia.get(v[k]); if (c === undefined) { c = n + de.length; copia.set(v[k], c); de.push([v[k], L]); } I[t + k] = c; } }
    if (sobra.size) g.setIndex(I.filter((_, k) => !sobra.has(k - k % 3)));      // de la piel, ésos no se dibujan: cruzan de un muslo al otro
    g.userData.piernas = !!T && T.includes(1) && T.includes(-1);                                 // lo revisa pruebas/costuras.cjs
    lados = new Int8Array(n + de.length); lados.set(lado); de.forEach(([, L], k) => { lados[n + k] = L; }); tubo = !!T;
    if (de.length) { for (const a in g.attributes) { const o = g.attributes[a], m = o.itemSize, r = a === 'skinIndex' ? new Uint16Array((n + de.length) * m) : new Float32Array((n + de.length) * m); for (let i = 0; i < n + de.length; i++) for (let k = 0; k < m; k++) r[i * m + k] = o.getComponent(i < n ? i : de[i - n][0], k); g.setAttribute(a, new THREE.BufferAttribute(r, m)); } g.setIndex(I); } }
  const p = g.attributes.position, j = g.attributes.skinIndex, w = g.attributes.skinWeight, n = p.count, J = new Uint16Array(n * 4), W = new Float32Array(n * 4), suma = new Map(), T = tubo && lados, Q = new Float32Array(n * 3), M = new Float32Array(n * 3), m = g.attributes.normal, D = T && g.attributes._dato, S = D && new Float32Array(n * 4);
  if (D) for (let i = 0; i < n; i++) for (let k = 0; k < D.itemSize; k++) S[i * 4 + k] = D.getComponent(i, k);
  for (let i = 0; i < n; i++) {
    Q[i * 3] = p.getX(i); Q[i * 3 + 1] = p.getY(i); Q[i * 3 + 2] = p.getZ(i); M[i * 3] = m.getX(i); M[i * 3 + 1] = m.getY(i); M[i * 3 + 2] = m.getZ(i); for (let k = 0; k < 4; k++) { J[i * 4 + k] = j.getComponent(i, k); W[i * 4 + k] = w.getComponent(i, k); }
    const x = p.getX(i) * signo, y = p.getY(i), l = lados[i]; if (y > alto || y < 0.1 || Math.abs(x) > 0.13) continue;
    const suelto = l === SUELTO; if (T?.[i] && !suelto && x * l < 0.07) {                                                             // el muslo no pasa del centro: conforme se acerca se va aplanando contra el otro (poco a poco, sin orilla que se marque), y sin la sombra del cruce
      const tope = D ? 0.002 : 0.007, e = Math.exp((x * l - tope) / 0.014), f = Math.max(0.12, e / (1 + e)); Q[i * 3] = (tope + 0.014 * Math.log(1 + e)) * l * signo; _v.set(M[i * 3] / f, M[i * 3 + 1], M[i * 3 + 2]).normalize().toArray(M, i * 3); if (D) { S[i * 4] = Math.max(S[i * 4], 0.85 * (1 - suave(0.012, 0.05, x * l))); S[i * 4 + 2] = 1 - suave(0.035, 0.065, x * l); }      // la piel se detiene cinco milímetros antes que la tela; y sin el relieve que el molde grabó donde se encimaban (ropa.js, MAPA_F)
    }
    if (D) { const u = (1 - suave(0.02, 0.045, Math.abs(x))) * suave(TIRO - 0.06, TIRO - 0.035, y) * (1 - suave(TIRO + 0.03, TIRO + 0.06, y)); S[i * 4 + 2] = Math.max(S[i * 4 + 2], u); S[i * 4] = Math.max(S[i * 4], 0.8 * u); }      // tampoco en la cruz del tiro
    const junto = suelto ? 1 : suave(TIRO - 0.022, TIRO + 0.012, y), ancho = suelto ? 0.11 : 0.04, a = (l > 0 ? 1 : 0) * (1 - junto) + suave(-ancho, ancho, x) * junto; let t = 0, c = 0; suma.clear();
    for (let k = 0; k < 4; k++) { const h = J[i * 4 + k], q = W[i * 4 + k]; if (!q) continue; if (!otro.has(h)) { c += q; suma.set(h, (suma.get(h) || 0) + q); continue; } t += q; const e = izq.has(h) ? h : otro.get(h), f = otro.get(e); suma.set(e, (suma.get(e) || 0) + q * a); suma.set(f, (suma.get(f) || 0) + q * (1 - a)); }
    if (!t) continue;      // sin amarrarla a la cadera: al sentarse suben los dos muslos y la tela tiene que subir con ellos
    const L = [...suma].sort((A, B) => B[1] - A[1]).slice(0, 4), s = L.reduce((A, B) => A + B[1], 0); for (let k = 0; k < 4; k++) { J[i * 4 + k] = L[k]?.[0] ?? 0; W[i * 4 + k] = (L[k]?.[1] ?? 0) / s; }
  }
  g.setAttribute('position', new THREE.BufferAttribute(Q, 3)); g.setAttribute('normal', new THREE.BufferAttribute(M, 3)); if (D) g.setAttribute('_dato', new THREE.BufferAttribute(S, 4)); g.setAttribute('skinIndex', new THREE.BufferAttribute(J, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(W, 4));
}

// ── Cuello ──
const G = 32, DY = 0.01, NY = 38, cuellos = new WeakMap();                                   // gajos alrededor del cuello, y renglones de un centímetro
const gajo = (x, z) => (Math.atan2(x, z) / (2 * Math.PI) + 1) % 1 * G;
const entre = (T, f) => { const i = Math.floor(f), a = f - i; return T[i % G] * (1 - a) + T[(i + 1) % G] * a; };
/** El cuello de esa persona: su eje, qué tan grueso es a cada altura y en cada rumbo, y su piel con hacia dónde mira. */
function cuelloDe(mallas, piel, sk) {
  const ca = mallas.filter(m => m.material.name === 'cabeza'), llave = ca[0]?.geometry; if (!llave) return null; if (cuellos.get(llave)?.piel === piel) return cuellos.get(llave);
  const a = donde(sk, hueso(sk, 'cuello')), b = donde(sk, hueso(sk, 'cabeza')), yc = a.y, eje = y => a.z + (b.z - a.z) * Math.max(0, y - a.y) / (b.y - a.y), y0 = yc - 0.22, S = new Float32Array(G * NY), N = new Float32Array(G * NY);
  for (const g of [...ca.map(m => m.geometry), piel]) {
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i) - eje(y), r = Math.hypot(x, z); if (y < yc - 0.24 || y > yc + 0.16 || r > 0.26 || y > yc + 0.05 && z > 0.075) continue;
      const f = gajo(x, z), k = (y - y0) / DY; for (let c = Math.max(0, Math.round(k) - 2); c <= Math.min(NY - 1, Math.round(k) + 2); c++) for (let q = -2; q <= 2; q++) { const e = Math.round(f) + q, w = Math.exp(-((e - f) ** 2 + (c - k) ** 2) * 0.9), t = c * G + (e + G) % G; S[t] += r * w; N[t] += w; }
    }
  }
  const r = (y, f) => { const k = Math.min(NY - 1, Math.max(0, (y - y0) / DY)), i = Math.min(NY - 2, Math.floor(k)), c = k - i; let s = 0, n = 0; for (let e = 0; e < 2; e++) for (let d = 0; d < 2; d++) { const q = Math.floor(f) + d, t = (i + e) * G + q % G, w = (e ? c : 1 - c) * (d ? f - q + 1 : q + 1 - f) + 1e-6; if (N[t] > 0.01) { s += S[t] / N[t] * w; n += w; } } return n ? s / n : 0; };
  const R = { piel, yc, eje, r }; cuellos.set(llave, R); return R;
}
export function alCuello(g, mallas, piel, sk, cuanto) {
  const C = cuelloDe(mallas, piel, sk); if (!C) return g; const p = g.attributes.position, n = p.count, { yc, eje, r } = C, rE = new Float32Array(G).fill(9), yE = new Float32Array(G);
  const cerca = []; for (let i = 0; i < n; i++) { const y = p.getY(i); if (y > yc - 0.22 && Math.abs(p.getX(i)) < 0.24) cerca.push(i); }
  for (const i of cerca) { const y = p.getY(i), x = p.getX(i), z = p.getZ(i) - eje(y); if (y < yc - 0.06 - 0.045 * z / (Math.hypot(x, z) + 1e-9)) continue; const d = Math.hypot(x, z), k = Math.round(gajo(x, z)) % G; if (d < rE[k]) rE[k] = d; }      // la orilla del escote: lo más cerca del cuello en cada rumbo…
  yE.fill(9); for (const i of cerca) { const y = p.getY(i), x = p.getX(i), z = p.getZ(i) - eje(y); if (y < yc - 0.06 - 0.045 * z / (Math.hypot(x, z) + 1e-9)) continue; const k = Math.round(gajo(x, z)) % G; if (Math.hypot(x, z) < rE[k] + 0.006) yE[k] = Math.min(yE[k], y); }      // …y ahí, lo más bajo
  for (let k = 0; k < G; k++) if (rE[k] > 1) { let a = 1, b = 1; while (a < G && rE[(k - a + G) % G] > 1) a++; while (b < G && rE[(k + b) % G] > 1) b++; if (a + b > G / 2) return g; const A = (k - a + G) % G, B = (k + b) % G, t = a / (a + b); rE[k] = rE[A] * (1 - t) + rE[B] * t; yE[k] = yE[A] * (1 - t) + yE[B] * t; }
  for (const T of [rE, yE]) for (let v = 0; v < 2; v++) { const q = T.slice(); for (let k = 0; k < G; k++) T[k] = (q[(k + G - 1) % G] + 2 * q[k] + q[(k + 1) % G]) / 4; }
  const yT = new Float32Array(G); for (let k = 0; k < G; k++) { const fr = (1 + Math.cos(k / G * 2 * Math.PI)) / 2; yT[k] = Math.max(yE[k], yE[k] + (yc + 0.016 - 0.038 * fr ** 1.5 - yE[k]) * cuanto); }      // dónde va: atrás, en la nuca; al frente, en el hoyito del cuello
  const Q = new Float32Array(n * 3), M = new Float32Array(n * 3), nn = g.attributes.normal; for (let i = 0; i < n; i++) { Q[i * 3] = p.getX(i); Q[i * 3 + 1] = p.getY(i); Q[i * 3 + 2] = p.getZ(i); M[i * 3] = nn.getX(i); M[i * 3 + 1] = nn.getY(i); M[i * 3 + 2] = nn.getZ(i); }
  const lleva = o => {
    const z = o.z - eje(o.y), d = Math.hypot(o.x, z), f = gajo(o.x, z), a = entre(rE, f), b = entre(yE, f), w = 1 - suave(0.045, 0.15, Math.hypot(Math.max(0, d - a), Math.min(0, o.y - b))); if (w <= 0) return 0;
    const y = o.y + w * (entre(yT, f) - b), sobra = Math.max(0, a - r(b, f) - 0.008), baja = d + r(y, f) - r(o.y, f) - w * sobra * cuanto, R = Math.max(0.01, baja + (r(y, f) + d - a + 0.008 + (1 - cuanto) * sobra - baja) * w * suave(b - 0.03, b + 0.008, o.y));      // abajo de la orilla resbala sobre la piel, igual de despegada que antes; arriba, el pie del cuello sigue al cuello; entre una cosa y otra, poco a poco: de golpe, la hoja se dobla
    o.x *= R / (d + 1e-9); o.z = eje(y) + z * R / (d + 1e-9); o.y = y; return w;
  }, A = new THREE.Vector3(), B = new THREE.Vector3(), D = new THREE.Vector3(), U = new THREE.Vector3(), V = new THREE.Vector3(), K = new THREE.Vector3(), E = 0.004;
  for (const i of cerca) {
    A.fromArray(Q, i * 3); const x = A.x, y = A.y, z = A.z, w = lleva(A); if (!w) continue; K.fromArray(M, i * 3); U.set(0, 1, 0); if (Math.abs(K.y) > 0.8) U.set(1, 0, 0); U.cross(K).normalize(); V.crossVectors(K, U); B.set(x, y, z).addScaledVector(U, E); D.set(x, y, z).addScaledVector(V, E); lleva(B); lleva(D); B.sub(A).cross(D.sub(A)).normalize(); if (B.lengthSq() > 0.5) B.toArray(M, i * 3);
    A.toArray(Q, i * 3);
  }
  const s = new THREE.BufferGeometry(); for (const a in g.attributes) s.setAttribute(a, g.attributes[a]); s.setAttribute('position', new THREE.BufferAttribute(Q, 3)); s.setAttribute('normal', new THREE.BufferAttribute(M, 3)); s.setIndex(g.index); s.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.95, 0), 1.45); s.userData = { ...g.userData, comun: false };
  s.userData.bajoCuello = (x, y, z) => y > yc - 0.14 && Math.hypot(x, z - eje(y)) < 0.20 && y < entre(yT, gajo(x, z - eje(y))) - 0.014; return s;      // la piel que queda debajo no se dibuja: no hay manera de que se asome
}

// ── Solapa ──
/** El saco, por la nuca. En el molde la solapa baja bien al frente, pero al dar la vuelta por atrás salió hecha jirones: esa parte se quita y se pone un cuello de saco entero, de un hombro al otro, recostado
 *  sobre la tela y por fuera del cuello de la camisa. Se cose ya ajustado el saco a la persona; sólo los que llevan solapa («solapa» en data/ropa.json). */
export function solapa(g, sk) {
  if (g.userData.solapa) return; g.userData.solapa = true;
  const p = g.attributes.position, n = p.count, I = g.index.array, D = g.attributes._dato, yc = donde(sk, hueso(sk, 'cuello')).y, zc = donde(sk, hueso(sk, 'cuello')).z, de = new Int32Array(n), raiz = a => { while (de[a] !== a) a = de[a] = de[de[a]]; return a; }, igual = new Map(), capa = i => Math.round(D.getY(i) * 255 / 40);
  for (let i = 0; i < n; i++) { de[i] = i; const c = Math.round(p.getX(i) * 20000) + ',' + Math.round(p.getY(i) * 20000) + ',' + Math.round(p.getZ(i) * 20000), k = igual.get(c); if (k === undefined) igual.set(c, i); else de[i] = k; } for (let t = 0; t < I.length; t += 3) { de[raiz(I[t])] = raiz(I[t + 1]); de[raiz(I[t + 1])] = raiz(I[t + 2]); }
  const P = new Map(); for (let i = 0; i < n; i++) { const r = raiz(i), c = P.get(r) || { r, n: 0, capa: capa(i), x0: 9, x1: -9, y0: 9, y1: -9, z0: 9, z1: -9 }, x = p.getX(i), y = p.getY(i), z = p.getZ(i); c.n++; c.x0 = Math.min(c.x0, x); c.x1 = Math.max(c.x1, x); c.y0 = Math.min(c.y0, y); c.y1 = Math.max(c.y1, y); c.z0 = Math.min(c.z0, z); c.z1 = Math.max(c.z1, z); P.set(r, c); }
  const L = [...P.values()], sol = L.filter(c => c.capa !== 2 && c.x1 < 0.19 && c.x0 > -0.19 && c.x1 > 0.08 && c.x0 < -0.08 && c.y1 > yc - 0.03 && c.y0 < yc - 0.1 && c.z0 < zc - 0.04 && c.z1 > 0.05).sort((a, b) => b.n - a.n)[0], tela = L.filter(c => c.capa === 0 && c !== sol && c.x1 > 0.3).sort((a, b) => b.n - a.n)[0]; if (!sol || !tela) return;
  // Hasta dónde llega la ropa en cada rumbo y altura, y la orilla del saco
  const NG = 48, NR = 40, y0 = yc - 0.28, S = new Float32Array(NG * NR), rS = new Float32Array(NG).fill(9), yS = new Float32Array(NG), techo = new Map(), piso = (x, z) => Math.round(x * 125) * 1000 + Math.round(z * 125), cual = (x, z) => (Math.atan2(x, z) / (2 * Math.PI) + 1) % 1 * NG, CORTE = 0.006, suma = (f, k, d) => { for (let e = Math.floor(k); e <= Math.floor(k) + 1; e++) for (let q = Math.floor(f); q <= Math.floor(f) + 1; q++) if (e >= 0 && e < NR) { const t = e * NG + q % NG; S[t] = Math.max(S[t], d); } };
  for (let t = 0; t < I.length; t += 3) {                                                     // con puntos en medio de cada triángulo: la tela trae pocos
    const v = [I[t], I[t + 1], I[t + 2]]; if (Math.max(p.getY(v[0]), p.getY(v[1]), p.getY(v[2])) < y0 || raiz(v[0]) === sol.r && Math.min(p.getZ(v[0]), p.getZ(v[1]), p.getZ(v[2])) < CORTE) continue;
    for (const [a, b] of [[1, 0], [0, 1], [0, 0], [.5, .5], [.5, 0], [0, .5], [.34, .33], [.6, .2], [.2, .6], [.2, .2]]) { const c = 1 - a - b, x = p.getX(v[0]) * a + p.getX(v[1]) * b + p.getX(v[2]) * c, y = p.getY(v[0]) * a + p.getY(v[1]) * b + p.getY(v[2]) * c, z = p.getZ(v[0]) * a + p.getZ(v[1]) * b + p.getZ(v[2]) * c - zc, d = Math.hypot(x, z); if (Math.abs(x) < 0.25) { suma(cual(x, z), (y - y0) / 0.01, d); const k = piso(x, z); if (y > (techo.get(k) ?? -9)) techo.set(k, y); } }
  }
  for (let i = 0; i < n; i++) { if (raiz(i) !== tela.r || p.getY(i) < yc - 0.06) continue; const x = p.getX(i), z = p.getZ(i) - zc, d = Math.hypot(x, z), k = Math.round(cual(x, z)) % NG; if (d < rS[k]) { rS[k] = d; yS[k] = p.getY(i); } }
  for (let k = 0; k < NG; k++) if (rS[k] > 1) { let a = 1, b = 1; while (a < NG && rS[(k - a + NG) % NG] > 1) a++; while (b < NG && rS[(k + b) % NG] > 1) b++; const A = (k - a + NG) % NG, B = (k + b) % NG, t = a / (a + b); rS[k] = rS[A] * (1 - t) + rS[B] * t; yS[k] = yS[A] * (1 - t) + yS[B] * t; }
  for (const T of [rS, yS]) for (let v = 0; v < 2; v++) { const q = T.slice(); for (let k = 0; k < NG; k++) T[k] = (q[(k + NG - 1) % NG] + 2 * q[k] + q[(k + 1) % NG]) / 4; }
  const en = (T, f) => { const i = Math.floor(f), a = f - i; return T[i % NG] * (1 - a) + T[(i + 1) % NG] * a; }, sup = (f, y) => { const k = Math.min(NR - 1.001, Math.max(0, (y - y0) / 0.01)), e = Math.floor(k), a = k - e, q = Math.floor(f), b = f - q; let s = 0; for (const [d, w] of [[0, 1 - a], [1, a]]) s += w * (S[(e + d) * NG + q % NG] * (1 - b) + S[(e + d) * NG + (q + 1) % NG] * b); return s; };
  // El cuello nuevo: sube dos centímetros, se dobla y baja recostado cuatro y medio
  const alto = n > 2500 || I.length > 12000, COL = alto ? 40 : 18, pasos = alto ? 6 : 3, FIL = pasos + 5, f0 = NG * 0.2, pun = [], LARGO = 0.044;
  for (let c = 0; c <= COL; c++) {
    const f = f0 + (NG - 2 * f0) * c / COL, punta = Math.min(c, COL - c) / COL, largo = LARGO * (0.62 + 0.38 * suave(0, 0.2, punta)), alza = 0.15 + 0.85 * suave(0.05, 0.35, punta), a = f / NG * 2 * Math.PI, r = en(rS, f), y = en(yS, f), fila = [[r - 0.002, y - 0.006], [r, y + 0.010 * alza], [r + 0.0035, y + 0.018 * alza], [r + 0.009, y + 0.016 * alza]]; let yy = y + 0.016 * alza, R = Math.max(r + 0.009, sup(f, yy) + 0.005), va = 0; fila[3][0] = R;
    for (let k = 1; k <= pasos; k++) { while (va < largo * k / pasos && yy > y - 0.08) { const q = Math.max(R, sup(f, yy - 0.001) + 0.005), paso = Math.hypot(q - R, 0.001); if (va + paso > largo * k / pasos + 0.004) { const t = (largo * k / pasos - va) / paso; yy -= 0.001 * t; R += (q - R) * t; va = largo * k / pasos; break; } yy -= 0.001; R = q; va += paso; } fila.push([R, yy]); }
    const u = fila[FIL - 2]; fila.push([u[0] - 0.004, u[1] + 0.001]); pun.push(fila.map(([d, h]) => [Math.sin(a) * d, h, zc + Math.cos(a) * d]));
  }
  for (let v = 0; v < 3; v++) for (let k = 0; k < FIL; k++) { const q = pun.map(c => c[k].slice()); for (let c = 1; c < COL; c++) for (let e = 0; e < 3; e++) pun[c][k][e] = (q[c - 1][e] + 2 * q[c][e] + q[c + 1][e]) / 4; }
  let pide = pun.map(C => {                                                                    // en el hombro la tela va acostada: ahí se despega hacia arriba, parejo a lo largo de todo el cuello
    let falta = 0; for (let k = 3; k < FIL - 1; k++) { const [x, y, z] = C[k]; for (const [a, b] of [[0, 0], [.008, 0], [-.008, 0], [0, .008], [0, -.008]]) { const t = techo.get(piso(x + a, z - zc + b)); if (t !== undefined && t - y < 0.014) falta = Math.max(falta, t + 0.003 - y); } }
    return Math.min(0.009, falta) * suave(0.05, 0.085, Math.abs(C[4][0]));
  });
  const van = Math.round(COL / 12); pide = pide.map((_, c) => Math.max(...pide.slice(Math.max(0, c - van), c + van + 1))); for (let v = 0; v < van * 3; v++) pide = pide.map((u, c) => (pide[Math.max(0, c - 1)] + 2 * u + pide[Math.min(COL, c + 1)]) / 4);
  for (let c = 0; c <= COL; c++) for (let k = 2; k < FIL; k++) pun[c][k][1] += pide[c] * (k === 2 ? 0.5 : 1);
  const N = n + (COL + 1) * FIL, X = {}, queda = []; for (const a in g.attributes) { const o = g.attributes[a], m = o.itemSize, r = a === 'skinIndex' ? new Uint16Array(N * m) : new Float32Array(N * m); for (let i = 0; i < n; i++) for (let k = 0; k < m; k++) r[i * m + k] = o.getComponent(i, k); X[a] = [r, m]; }
  const ORI = 3, holgura = 0.003;                                                              // la camisa va por dentro del cuello del saco, también en los hombros
  for (let i = 0; i < n; i++) {
    if (capa(i) !== 2) continue; const x = p.getX(i), z = p.getZ(i) - zc, d = Math.hypot(x, z), f = cual(x, z), dentro = suave(f0 - ORI, f0, f) * (1 - suave(NG - f0, NG - f0 + ORI, f)); if (!dentro || d > 0.16) continue;
    const r = en(rS, f) - holgura, y = en(yS, f); if (d <= r || p.getY(i) < y - 0.03) continue; const q = d + (r - d) * dentro; X.position[0][i * 3] = x / d * q; X.position[0][i * 3 + 2] = zc + z / d * q;
  }
  const una = [...Array(n).keys()].find(i => raiz(i) === sol.r), cerca = []; for (let i = 0; i < n; i++) if (raiz(i) === tela.r && p.getY(i) > yc - 0.16) cerca.push(i);
  for (let c = 0; c <= COL; c++) for (let k = 0; k < FIL; k++) {
    const i = n + c * FIL + k, q = pun[c][k], A = pun[Math.min(COL, c + 1)][k], B = pun[Math.max(0, c - 1)][k], C = pun[c][Math.min(FIL - 2, k + 1)], E = pun[c][Math.max(0, Math.min(FIL - 3, k - 1))]; X.position[0].set(q, i * 3);
    const u = new THREE.Vector3(A[0] - B[0], A[1] - B[1], A[2] - B[2]), w = new THREE.Vector3(C[0] - E[0], C[1] - E[1], C[2] - E[2]); u.cross(w).normalize(); if (k > 1 && u.x * q[0] + u.z * (q[2] - zc) + u.y * 0.12 < 0 || k < 2 && u.x * q[0] + u.z * (q[2] - zc) > 0) u.negate(); u.toArray(X.normal[0], i * 3);
    const pesos = new Map(); for (const v of cerca) { const d = (p.getX(v) - q[0]) ** 2 + (p.getY(v) - q[1]) ** 2 + (p.getZ(v) - q[2]) ** 2; if (d > 0.0025) continue; const w = 1 / (d + 0.00003); for (let e = 0; e < 4; e++) { const b = g.attributes.skinIndex.getComponent(v, e); pesos.set(b, (pesos.get(b) || 0) + w * g.attributes.skinWeight.getComponent(v, e)); } }      // se mueve con la tela que tiene junto, repartido: así no se encaja al bajar los brazos
    const H = [...pesos].sort((a, b) => b[1] - a[1]).slice(0, 4), T = H.reduce((a, b) => a + b[1], 0) || 1; for (let e = 0; e < 4; e++) { X.skinIndex[0][i * 4 + e] = H[e]?.[0] || 0; X.skinWeight[0][i * 4 + e] = (H[e]?.[1] || 0) / T; } X.uv[0].set([g.attributes.uv.getX(una), g.attributes.uv.getY(una)], i * 2); X._metro[0].set([c / COL * 0.42, k * 0.009], i * 2); X._dato[0].set([k < 2 ? 0.6 : 0.92, D.getY(una), D.getZ(una), D.getW(una)], i * 4);
  }
  for (let v = 0; v < 4; v++) { const o = X.normal[0], q = o.slice(n * 3); for (let c = 0; c <= COL; c++) for (let k = 3; k < FIL; k++) { const u = [0, 0, 0]; for (const [a, b] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) { const e = Math.min(COL, Math.max(0, c + a)) * FIL + Math.min(FIL - 1, Math.max(3, k + b)); for (let m = 0; m < 3; m++) u[m] += q[e * 3 + m]; } const l = Math.hypot(...u) || 1; for (let m = 0; m < 3; m++) o[(n + c * FIL + k) * 3 + m] = u[m] / l; } }      // la luz, pareja en todo el cuello
  const punta0 = alto ? 4 : 2, bajo = new Uint8Array(n), cerca2 = (alto ? 0.016 : 0.022) ** 2; for (const i of cerca) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); if (Math.abs(x) < 0.03) continue; for (let c = punta0; c <= COL - punta0 && !bajo[i]; c++) for (let k = 3; k < FIL - 2; k++) { const q = pun[c][k]; if ((q[0] - x) ** 2 + (q[1] - y) ** 2 + (q[2] - z) ** 2 < cerca2) { bajo[i] = 1; break; } } }      // la tela que tapa el cuello no se dibuja
  for (let t = 0; t < I.length; t += 3) { const a = I[t], b = I[t + 1], c = I[t + 2]; if (bajo[a] && bajo[b] && bajo[c]) continue; if (raiz(a) === sol.r && Math.min(p.getZ(a), p.getZ(b), p.getZ(c)) < CORTE && Math.min(p.getY(a), p.getY(b), p.getY(c)) > yc - 0.14) continue; queda.push(a, b, c); }
  for (let c = 0; c < COL; c++) for (let k = 0; k < FIL - 1; k++) { const a = n + c * FIL + k, b = a + FIL; queda.push(a, a + 1, b, b, a + 1, b + 1); }
  for (const a in X) g.setAttribute(a, new THREE.BufferAttribute(X[a][0], X[a][1])); g.setIndex(queda); g.userData.cosida = true;
}

/** La camisa blanca va por dentro del saco o del chaleco: donde quedó al ras, o tantito afuera, se mete. Una vez por corte. */
export function porDentro(g, sk, saco) {
  if (g.userData.porDentro) return; g.userData.porDentro = true; const p = g.attributes.position, m = g.attributes.normal, D = g.attributes._dato, n = p.count, LADO = 0.03, caja = new Map(), capa = i => Math.round(D.getY(i) * 255 / 40), casilla = (x, y, z) => (Math.floor(x / LADO) + 40) * 10000 + (Math.floor(y / LADO) + 1) * 100 + Math.floor(z / LADO) + 40, son = [];
  const I = g.index.array, K = []; for (let t = 0; t < I.length; t += 3) { const v = [I[t], I[t + 1], I[t + 2]]; if (capa(v[0]) !== 0 || p.getY(v[0]) < 0.95) continue; for (const [a, b] of [[1, 0], [0, 1], [0, 0], [.5, .5], [.5, 0], [0, .5], [.33, .33]]) { const c = 1 - a - b, q = []; for (const A of [p, m]) for (const f of ['getX', 'getY', 'getZ']) q.push(A[f](v[0]) * a + A[f](v[1]) * b + A[f](v[2]) * c); const k = casilla(q[0], q[1], q[2]); caja.has(k) ? caja.get(k).push(q) : caja.set(k, [q]); } }
  const A = donde(sk, hueso(sk, 'cuello')), pie = new Float32Array(n).fill(9), de = new Int32Array(n), raiz = a => { while (de[a] !== a) a = de[a] = de[de[a]]; return a; }, igual = new Map();      // el cuello de la camisa es una pieza aparte y va por fuera: se reconoce porque no baja del pecho. Con saco se queda como está; con chaleco, va encima de él
  for (let i = 0; i < n; i++) { de[i] = i; const c = Math.round(p.getX(i) * 20000) + ',' + Math.round(p.getY(i) * 20000) + ',' + Math.round(p.getZ(i) * 20000), k = igual.get(c); if (k === undefined) igual.set(c, i); else de[i] = k; } for (let t = 0; t < I.length; t += 3) { de[raiz(I[t])] = raiz(I[t + 1]); de[raiz(I[t + 1])] = raiz(I[t + 2]); }
  for (let i = 0; i < n; i++) pie[raiz(i)] = Math.min(pie[raiz(i)], p.getY(i)); for (let i = 0; i < n; i++) if (capa(i) === 2 && (!saco || pie[raiz(i)] < A.y - 0.2)) son.push(i); if (!son.length || !caja.size) return; const Q = new Float32Array(n * 3); for (let i = 0; i < n; i++) { Q[i * 3] = p.getX(i); Q[i * 3 + 1] = p.getY(i); Q[i * 3 + 2] = p.getZ(i); } let hubo = 0;
  const junto = (x, y, z) => { let d = LADO ** 2, q = null; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (let c = -1; c < 2; c++) for (const e of caja.get(casilla(x + a * LADO, y + b * LADO, z + c * LADO)) || []) { const w = (e[0] - x) ** 2 + (e[1] - y) ** 2 + (e[2] - z) ** 2; if (w < d) { d = w; q = e; } } if (!q) return null; const h = (x - q[0]) * q[3] + (y - q[1]) * q[4] + (z - q[2]) * q[5]; return { q, h, orilla: Math.sqrt(Math.max(0, d - h * h)) }; };
  const hojas = [], esHoja = i => pie[raiz(i)] > A.y - 0.2;
  for (const i of son) {
    if (esHoja(i)) { hojas.push(i); continue; }
    for (let v = 0; v < 2; v++) { const x = Q[i * 3], y = Q[i * 3 + 1], z = Q[i * 3 + 2], c = junto(x, y, z); if (!c) break; const mete = (Math.abs(x) < 0.07 && z > A.z + 0.05 ? 0 : Math.min(0, -(!saco && y > A.y - 0.09 && z < A.z && Math.abs(x) < 0.08 ? 0.001 : z < A.z || !saco && Math.abs(x) > 0.05 ? 0.006 : 0.002) - c.h)) * (1 - suave(0.006, 0.016, c.orilla)); if (mete > -0.0002) break; for (let k = 0; k < 3; k++) Q[i * 3 + k] += c.q[3 + k] * mete; hubo++; }
  }
  if (!saco && hojas.length) {                                                                // con chaleco, la hoja baja por la nuca hasta taparle la orilla
    for (const i of hojas) { const x = Q[i * 3], z = Q[i * 3 + 2] - A.z, d = Math.hypot(x, z), u = 0.009 * suave(0.055, 0.085, d); Q[i * 3] += x / d * u * 0.6; Q[i * 3 + 1] += u * 0.8; Q[i * 3 + 2] += z / d * u * 0.6; }      // la hoja entera se despega nueve milímetros, toda por igual: si cada punto sube por su cuenta, la orilla sale mordida
    let alta = -9; for (const i of hojas) if (Q[i * 3 + 2] < A.z) alta = Math.max(alta, Q[i * 3 + 1]);
    for (const i of hojas) { const x = Q[i * 3], z = Q[i * 3 + 2] - A.z, d = Math.hypot(x, z), u = suave(0.01, -0.03, z) * suave(0.012, 0.04, alta - Q[i * 3 + 1]); if (!u) continue; Q[i * 3 + 1] -= 0.022 * u; Q[i * 3] += x / d * 0.010 * u; Q[i * 3 + 2] += z / d * 0.010 * u; hubo++; }
  }
  if (hubo) g.setAttribute('position', new THREE.BufferAttribute(Q, 3));
  // Lo de la camisa que queda tapado entero no se dibuja: no hay manera de que se asome
  const es = new Uint8Array(n), tapa = (x, y, z) => { const c = junto(x, y, z); return !!c && c.h < 0.002 && c.orilla < 0.005; }, queda = []; for (const i of son) if (!esHoja(i)) es[i] = !saco && Q[i * 3 + 1] > A.y - 0.12 && Q[i * 3 + 2] < A.z + 0.02 && Math.abs(Q[i * 3]) < 0.1 ? 1 : tapa(Q[i * 3], Q[i * 3 + 1], Q[i * 3 + 2]) ? 2 : 1;
  const bajo = new Uint8Array(n); if (!saco) for (let i = 0; i < n; i++) { const x = Q[i * 3], y = Q[i * 3 + 1], z = Q[i * 3 + 2]; if (capa(i) !== 0 || y < A.y - 0.12 || Math.abs(x) > 0.16 || z < A.z && y < A.y - 0.05) continue; for (const j of hojas) if ((Q[j * 3] - x) ** 2 + (Q[j * 3 + 1] - y) ** 2 + (Q[j * 3 + 2] - z) ** 2 < 0.011 ** 2) { bajo[i] = 1; break; } }      // ni lo del chaleco que tapa la hoja
  const atras = v => es[v] && Q[v * 3 + 2] < A.z + 0.01 && Q[v * 3 + 1] < A.y - (saco ? 0.012 : 0.13) && Math.abs(Q[v * 3]) < 0.12, medio = (v, k) => (Q[I[v] * 3 + k] + Q[I[v + 1] * 3 + k] + Q[I[v + 2] * 3 + k]) / 3;
  for (let t = 0; t < I.length; t += 3) { const a = I[t], b = I[t + 1], c = I[t + 2]; if (bajo[a] && bajo[b] && bajo[c] || atras(a) && atras(b) && atras(c) || es[a] === 2 && es[b] === 2 && es[c] === 2 && tapa(medio(t, 0), medio(t, 1), medio(t, 2))) continue; queda.push(a, b, c); }
  if (queda.length < I.length) g.setIndex(queda);
}
// RLR · fin
