// RLR · Isla La Encantada — Ricardo López Reyero
// EL GRADO FINO: lo que se le agrega a una persona cuando se ve de frente (tú, y quien tengas enfrente; y tu avatar en grande en la portada).
//   · pelo: el modelo trae mechones, cintas anchas con el pelo dibujado. Aquí cada cinta se vuelve curva suave y encima le nacen miles de cabellos de verdad,
//     cada uno con su grosor, su tono y su rumbo, que brillan y dejan pasar la luz uno por uno.
//   · piel, ojos y pestañas: se prende el renglón `fina` del molde (molde_gente.js), que es donde vive su aspecto.
// No se baja nada: todo sale del modelo completo, aquí en el aparato y en pedacitos de 4 ms, para no detener la imagen.
// Cuántos cabellos lleva cada quien según el equipo: `fino` en nucleo/ajustes.js.   Se ve con: node herramientas/pruebas/gente.cjs <carpeta>
import * as THREE from 'three';
import { materialFibra, prendeFina } from './molde_gente.js';

const _RLR = 'Ricardo López Reyero';
const GROSOR = 0.00016, SUELTOS = 0.05;            // metros de ancho de un cabello · uno de cada veinte se sale del peinado
const VELLO = 0.12;                                 // de cada cien cabellos, cuántos son los cortitos de la orilla del pelo (salen de la misma cuenta: no pesan más)
const CLARO = [196, 150, 128];                       // los de la mera orilla son tan delgados que se les ve la piel detrás
const PIEZA = 4;                                    // ms de trabajo antes de dejar pasar un cuadro

function azar(s) { let a = s >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

/** Las cintas de una melena, de la raíz a la punta: [[izquierda, derecha], …] (números de vértice). Las que venían partidas se vuelven a unir.
 *  Lo que no es cinta (trenzas, rizos muy cerrados) va en `.enteras`, triángulo por triángulo: eso se queda como vino, sin cabellos sueltos. */
export function cintas(geo) {
  const P = geo.attributes.position, U = geo.attributes.uv, I = geo.index, n = P.count, padre = new Int32Array(n).map((_, i) => i), igual = new Map();
  const jefe = i => { while (padre[i] !== i) i = padre[i] = padre[padre[i]]; return i; }, une = (a, b) => { padre[jefe(a)] = jefe(b); };
  for (let i = 0; i < I.count; i += 3) { une(I.getX(i), I.getX(i + 1)); une(I.getX(i + 1), I.getX(i + 2)); }
  for (let i = 0; i < n; i++) { const k = `${Math.round(P.getX(i) * 2e4)},${Math.round(P.getY(i) * 2e4)},${Math.round(P.getZ(i) * 2e4)},${Math.round(U.getX(i) * 500)},${Math.round(U.getY(i) * 500)}`; if (igual.has(k)) une(i, igual.get(k)); else igual.set(k, i); }
  const grupos = new Map(); for (let i = 0; i < n; i++) { const j = jefe(i); grupos.has(j) ? grupos.get(j).push(i) : grupos.set(j, [i]); }
  const sal = [], enteras = sal.enteras = [], area = (a, b, c) => { const x = P.getX(a), y = P.getY(a), z = P.getZ(a), ux = P.getX(b) - x, uy = P.getY(b) - y, uz = P.getZ(b) - z, vx = P.getX(c) - x, vy = P.getY(c) - y, vz = P.getZ(c) - z; return Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx); };
  const suyos = new Map(); for (let i = 0; i < I.count; i += 3) { const j = jefe(I.getX(i)); suyos.has(j) ? suyos.get(j).push(i) : suyos.set(j, [i]); }
  for (const [j0, l] of grupos) {
    let u0 = Infinity, u1 = -Infinity; for (const i of l) { const u = U.getX(i); u0 = Math.min(u0, u); u1 = Math.max(u1, u); } if (u1 - u0 < 1e-4) continue;
    const pisos = new Map(); for (const i of l) { const k = Math.round(U.getY(i) * 500), p = pisos.get(k) || pisos.set(k, [-1, -1]).get(k); p[U.getX(i) > (u0 + u1) / 2 ? 1 : 0] = i; }
    const c = [...pisos.entries()].sort((a, b) => a[0] - b[0]).map(x => x[1]).filter(p => p[0] >= 0 && p[1] >= 0), mios = suyos.get(j0) || [];
    let era = 0, es = 0; for (const i of mios) era += area(I.getX(i), I.getX(i + 1), I.getX(i + 2)); for (let i = 1; i < c.length; i++) es += area(c[i - 1][0], c[i - 1][1], c[i][0]) + area(c[i - 1][1], c[i][1], c[i][0]);
    if (c.length > 1 && es > era * 0.6 && es < era * 1.7) sal.push(c); else for (const i of mios) enteras.push(I.getX(i), I.getX(i + 1), I.getX(i + 2));
  }
  return sal;
}

/** El dibujo del pelo en chiquito: de qué color es y dónde hay pelo y dónde hueco. */
function dibujo(mapa, w = 128, h = 128) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const g = cv.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high';
  try { g.drawImage(mapa.image, 0, 0, w, h); const d = g.getImageData(0, 0, w, h).data; rellena(d, w, h); return { w, h, d }; } catch { return null; }
}
/** Donde el dibujo no tiene pelo, el color llega en negro: se llena con el del pelo más cercano (si no, a las rubias les salían cabellos negros). El hueco sigue siendo hueco. */
function rellena(d, w, h) {
  const hay = new Uint8Array(w * h); let faltan = 0; for (let i = 0; i < w * h; i++) { hay[i] = d[i * 4 + 3] > 40 ? 1 : 0; faltan += 1 - hay[i]; } if (faltan === w * h) return;
  for (let v = 1; faltan && v < w + h; v++) for (let i = 0; i < w * h; i++) {
    if (hay[i]) continue; const x = i % w, j = x && hay[i - 1] && hay[i - 1] <= v ? i - 1 : x < w - 1 && hay[i + 1] && hay[i + 1] <= v ? i + 1 : i >= w && hay[i - w] && hay[i - w] <= v ? i - w : i < w * (h - 1) && hay[i + w] && hay[i + w] <= v ? i + w : -1;
    if (j >= 0) { for (let e = 0; e < 3; e++) d[i * 4 + e] = d[j * 4 + e]; hay[i] = Math.min(255, v + 1); faltan--; }
  }
}

/**
 * Convierte a una persona ya preparada (preparaModelo) en su versión fina. `cabellos`: cuántos; `tramos`: en cuántos pedazos se dobla
 * cada uno. Con esa medida se reparte según el peinado: el pelo corto lleva más cabellos y menos dobleces; el trabajo para la gráfica es el mismo.
 * Devuelve cuántos nacieron. Se llama una sola vez por molde: sus copias comparten la melena.
 */
export async function afina(raiz, { cabellos = 16000, tramos = 16, semilla = 7, espera = () => new Promise(r => setTimeout(r, 0)) } = {}) {
  let t0 = performance.now(), total = 0; const respira = async () => { if (performance.now() - t0 > PIEZA) { await espera(); t0 = performance.now(); } };
  const melenas = [], raices = [], rumbos = [], tonos = []; let color = null; raiz.traverse(o => { if (o.isSkinnedMesh && o.geometry.attributes._hebra && o.material.userData.molde?.tipo === 'pelo') melenas.push(o); });
  const solidas = melenas.filter(o => !o.material.userData.molde.suave && !o.geometry.morphAttributes.position);
  prendeFina(raiz);
  for (const o of solidas) {
    const geo = o.geometry, A = geo.attributes, lista = cintas(geo); await respira(); if (!lista.length) continue;
    const foto = dibujo(o.material.map), r = azar(semilla), hay = (u, v) => foto ? foto.d[((Math.min(foto.h - 1, Math.max(0, v * foto.h | 0))) * foto.w + Math.min(foto.w - 1, Math.max(0, u * foto.w | 0))) * 4 + 3] / 255 : 1;
    // cuánto le toca a cada cinta: por lo que mide y por lo poblada que está
    const pesos = new Float32Array(lista.length), largos = new Float32Array(lista.length); let suma = 0;
    lista.forEach((c, k) => {
      let largo = 0, ancho = 0, lleno = 0;
      for (let i = 0; i < c.length; i++) {
        const [a, b] = c[i]; ancho += Math.hypot(A.position.getX(a) - A.position.getX(b), A.position.getY(a) - A.position.getY(b), A.position.getZ(a) - A.position.getZ(b));
        if (i) { const p = c[i - 1][0]; largo += Math.hypot(A.position.getX(a) - A.position.getX(p), A.position.getY(a) - A.position.getY(p), A.position.getZ(a) - A.position.getZ(p)); }
        for (let q = 0; q < 4; q++) lleno += hay(A.uv.getX(a) + (A.uv.getX(b) - A.uv.getX(a)) * (q + 0.5) / 4, A.uv.getY(a));
      }
      largos[k] = largo; pesos[k] = Math.sqrt(largo) * (ancho / c.length + 0.002) * Math.min(1, lleno / c.length / 4 * 2 + 0.04); suma += pesos[k];
    });
    await respira(); const medio = largos.slice().sort()[largos.length * 0.7 | 0], T = medio > 0.2 ? tramos : Math.max(4, Math.round(tramos * (medio > 0.09 ? 0.6 : 0.4))), hebras = cabellos * (1 - VELLO) * tramos / T;
    const cuantos = pesos.map(p => p / suma * hebras); let N = 0, resto = 0; for (let k = 0; k < cuantos.length; k++) { resto += cuantos[k]; cuantos[k] = Math.floor(resto); resto -= cuantos[k]; N += cuantos[k]; }
    const V = T + 1, nv = N * V * 2, pos = new Float32Array(nv * 3), heb = new Int8Array(nv * 4), nor = new Int8Array(nv * 4), tono = new Uint8Array(nv * 4), dato = new Uint8Array(nv * 4), hue = new Uint8Array(nv * 4), pes = new Uint8Array(nv * 4), ind = new Uint32Array(N * T * 6);
    let q = 0, qi = 0; const p0 = [0, 0, 0], t = [0, 0, 0], nn = [0, 0, 0];
    for (let k = 0; k < lista.length; k++) {
      const c = lista[k], m = c.length, corto = Math.min(1, largos[k] / 0.16); if (!cuantos[k]) continue;
      const lee = (at, j, s, e) => { const [a, b] = c[j < 0 ? 0 : j >= m ? m - 1 : j]; return at.getComponent(a, e) * (1 - s) + at.getComponent(b, e) * s; };
      const curva = (at, x, s, e) => { const j = Math.min(m - 2, x | 0), f = x - j, a = lee(at, j, s, e), b = lee(at, j + 1, s, e), y0 = j ? lee(at, j - 1, s, e) : 2 * a - b, y3 = j + 2 < m ? lee(at, j + 2, s, e) : 2 * b - a; return 0.5 * (2 * a + (b - y0) * f + (2 * y0 - 5 * a + 4 * b - y3) * f * f + (3 * a - y0 - 3 * b + y3) * f * f * f); };
      for (let h = 0; h < cuantos[k]; h++) {
        await respira();
        let s = r(); for (let z = 0; z < 4 && hay(lee(A.uv, m >> 1, s, 0), lee(A.uv, m >> 1, s, 1)) < 0.12 + r() * 0.3; z++) s = r();
        // llega hasta donde el dibujo tiene pelo; y no todos acaban parejos
        let fin = m - 1; for (let j = m >> 1; j < m; j++) if (hay(lee(A.uv, j, s, 0), lee(A.uv, j, s, 1)) < 0.05) { fin = Math.max(1, j - 0.3); break; } fin *= 1 - 0.22 * r() * r();
        const ini = Math.min(0.4 * fin, r() * r() * 0.014 / largos[k] * (m - 1));                    // ni todos nacen en la misma raya: la orilla del pelo no es un corte de tijera
        const suelto = r() < SUELTOS, alto = (r() - 0.35) * 0.0032 * (suelto ? 2.2 : 1), abre = (r() - 0.5) * (suelto ? 0.022 : 0.0035) * (0.25 + 0.75 * corto), sube = suelto ? r() * 0.013 * (0.2 + 0.8 * corto) : 0, onda = (0.0005 + r() * 0.0008) * corto, fase = r() * 6.28, vueltas = 5 + r() * 9, claro = 0.80 + 0.40 * r(), id = r() * 255 | 0, gr = 0.7 + 0.6 * r();
        const s2 = Math.min(1.06, Math.max(-0.06, s + (r() - 0.5) * 0.28)), prim = q;
        for (let i = 0; i < V; i++) {
          const f = i / T, x = ini + (fin - ini) * Math.pow(f, 1.22), sf = s + (s2 - s) * f; let lx = 0, ly = 0, lz = 0;
          for (let e = 0; e < 3; e++) { p0[e] = curva(A.position, x, sf, e); t[e] = curva(A.position, Math.min(m - 1, x + 0.12), sf, e) - curva(A.position, Math.max(0, x - 0.12), sf, e); nn[e] = lee(A.normal, Math.round(x), sf, e); }
          const lt = 1 / (Math.hypot(t[0], t[1], t[2]) || 1), ln = 1 / (Math.hypot(nn[0], nn[1], nn[2]) || 1); for (let e = 0; e < 3; e++) { t[e] *= lt; nn[e] *= ln; }
          lx = t[1] * nn[2] - t[2] * nn[1]; ly = t[2] * nn[0] - t[0] * nn[2]; lz = t[0] * nn[1] - t[1] * nn[0];                       // a lo ancho del mechón
          const nace = Math.min(1, f * 5), on = Math.sin(f * vueltas + fase) * onda * nace, a = alto * nace + sube * f * f, b = abre * f * f + on;
          const px = p0[0] + nn[0] * a + lx * b, py = p0[1] + nn[1] * a + ly * b, pz = p0[2] + nn[2] * a + lz * b, cerca = c[Math.min(m - 1, Math.round(x))][sf > 0.5 ? 1 : 0];
          const uu = lee(A.uv, Math.min(m - 1, Math.round(x)), 0.5, 0), vv = curva(A.uv, x, 0.5, 1), w = foto ? (Math.min(foto.h - 1, Math.max(0, vv * foto.h | 0)) * foto.w + Math.min(foto.w - 1, Math.max(0, uu * foto.w | 0))) * 4 : 0;
          const punta = 1 + 0.16 * f, z = A._zona ? A._zona.getZ(cerca) : 1;
          for (let g = 0; g < 2; g++) {
            const v3 = q * 3, v4 = q * 4; pos[v3] = px; pos[v3 + 1] = py; pos[v3 + 2] = pz;
            for (let e = 0; e < 3; e++) { heb[v4 + e] = t[e] * 127; nor[v4 + e] = nn[e] * 127; tono[v4 + e] = foto ? Math.min(255, foto.d[w + e] * claro * punta) : 90; }
            tono[v4 + 3] = id; dato[v4] = g ? 255 : 0; dato[v4 + 1] = 255 * gr / 1.3 * (1 - 0.85 * f * f) * Math.min(1, 0.35 + f * 7); dato[v4 + 2] = 255 * Math.min(1, Math.max(0, z)); dato[v4 + 3] = f * 255;
            for (let e = 0; e < 4; e++) { hue[v4 + e] = A.skinIndex.getComponent(cerca, e); pes[v4 + e] = Math.round(A.skinWeight.getComponent(cerca, e) * 255); } q++;
          }
          if (i) { const d = q - 4; ind[qi++] = d; ind[qi++] = d + 1; ind[qi++] = d + 2; ind[qi++] = d + 1; ind[qi++] = d + 3; ind[qi++] = d + 2; }
        }
        raices.push(pos[prim * 3], pos[prim * 3 + 1], pos[prim * 3 + 2]);
        if (foto && !(tono[prim * 4] + tono[prim * 4 + 1] + tono[prim * 4 + 2])) tonoDeOtro(tono, prim, V);
        const ahi = (prim + 4) * 4; rumbos.push(heb[ahi], heb[ahi + 1], heb[ahi + 2]); tonos.push(tono[ahi], tono[ahi + 1], tono[ahi + 2]);
      }
    }
    siembra(o, { pos, nor, heb, tono, dato, hue, pes, ind }, 'pelo_cabellos');
    await respira(); const suave = curvas(geo, lista); for (const y of melenas) if (y.geometry === geo) { y.geometry = suave; y.material.userData.molde.fina = true; y.material.needsUpdate = true; } geo.dispose(); total += N;
    if (!color) { let R = 0, G = 0, B = 0, n = 0; for (let i = 0; i < nv; i += 41) { R += tono[i * 4]; G += tono[i * 4 + 1]; B += tono[i * 4 + 2]; n++; } color = new THREE.Color(...[R, G, B].map(c => (c / n / 255) ** 2 * 0.55)); }
  }
  if (color && raiz.userData.molde?.ficha?.sexo === 'm') await casco(raiz, raices, color, respira);
  if (raices.length) total += await vello(raiz, { raices, rumbos, tonos }, Math.round(cabellos * VELLO * tramos / 4 * (raiz.userData.molde?.ficha?.sexo === 'm' ? 1 : 0.30)), azar(semilla + 1), respira);
  return total;
}
/** El nacimiento del pelo: pelitos cortos y delgados sembrados en la cabeza misma, tupidos donde hay melena y cada vez más ralos hacia la frente, la sien y la nuca.
 *  Cada uno toma el rumbo y el tono de los cabellos que tiene junto. Con ellos la orilla deja de ser una raya y los claros ya no se ven pintados. */
async function vello(raiz, { raices, rumbos, tonos }, cuantos, r, respira) {
  const L = 0.007, celdas = new Map(), de = v => Math.floor(v / L), llave = (i, j, k) => (i + 500) * 4e6 + (j + 500) * 2e3 + k + 500; const hombre = raiz.userData.molde?.ficha?.sexo === 'm', desde = hombre ? 0.10 : 0.26, hasta = hombre ? 0.45 : 0.75; let cabeza = null;      // los ojos y la boca son piezas aparte con el mismo material: la cabeza es la más grande
  raiz.traverse(o => { const m = o.material?.userData?.molde; if (o.isSkinnedMesh && m?.tipo === 'piel' && m.fina && o.material.name === 'cabeza' && o.geometry.index && o.geometry.index.count > (cabeza?.geometry.index.count || 0)) cabeza = o; }); if (!cabeza) return 0;
  for (let i = 0; i < raices.length; i += 3) { const k = llave(de(raices[i]), de(raices[i + 1]), de(raices[i + 2])), c = celdas.get(k) || celdas.set(k, [0, 0, 0, 0, 0, 0, 0]).get(k); c[0]++; for (let e = 0; e < 3; e++) { c[1 + e] += rumbos[i + e] / 127; c[4 + e] += tonos[i + e]; } }
  await respira();
  // cuánto pelo hay junto a cada punto de la cabeza (en una bola de 2 cm), hacia dónde va y de qué color es
  const A = cabeza.geometry.attributes, I = cabeza.geometry.index, n = A.position.count, campo = new Float32Array(n * 10), W = 3; let tope = 0;
  for (let i = 0; i < n; i++) {
    if (!(i & 63)) await respira(); if (A._zona && A._zona.getX(i) < 0.5) continue; const u = A.uv.getX(i), lado = Math.min(u, 1 - u), v = A.uv.getY(i); if (lado > 0.08 && lado < 0.2 && v > 0.34 && v < 0.61) continue;      // en la oreja no
    const x = de(A.position.getX(i)), y = de(A.position.getY(i)), z = de(A.position.getZ(i)), c = i * 10;
    for (let a = -W; a <= W; a++) for (let b = -W; b <= W; b++) for (let d = -W; d <= W; d++) { const q = a * a + b * b + d * d, g = q <= W * W && celdas.get(llave(x + a, y + b, z + d)); if (g) { const w = (1 - q / (W * W + 1)) ** 2; for (let e = 0; e < 7; e++) campo[c + e] += g[e] * w; campo[c + 7] += g[0] * w * a; campo[c + 8] += g[0] * w * b; campo[c + 9] += g[0] * w * d; } }
    tope = Math.max(tope, campo[c]);
  }
  if (!tope) return 0;
  // la orilla manda: donde ya hay mucho pelo encima no hacen tanta falta
  const medio = []; for (let i = 0; i < n; i++) if (campo[i * 10] > 0) medio.push(campo[i * 10]); medio.sort((a, b) => a - b); const lleno = medio[medio.length * (hombre ? 0.6 : 0.7) | 0] || 1, falta = v => { const u = v / lleno; return u < desde ? 0 : u < hasta ? ((u - desde) / (hasta - desde)) ** 1.5 : Math.max(0.3, 1 - (u - hasta) * 0.8); };
  const P = A.position, tri = [], acum = []; let suma = 0;
  for (let i = 0; i < I.count; i += 3) {
    if (!(i & 255)) await respira(); const a = I.getX(i), b = I.getX(i + 1), c = I.getX(i + 2), h = (falta(campo[a * 10]) + falta(campo[b * 10]) + falta(campo[c * 10])) / 3; if (!h || !campo[a * 10] || !campo[b * 10] || !campo[c * 10]) continue;
    const ux = P.getX(b) - P.getX(a), uy = P.getY(b) - P.getY(a), uz = P.getZ(b) - P.getZ(a), vx = P.getX(c) - P.getX(a), vy = P.getY(c) - P.getY(a), vz = P.getZ(c) - P.getZ(a); suma += Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) * h; tri.push(a, b, c); acum.push(suma);
  }
  if (!acum.length) return 0;
  const T = 4, V = T + 1, nv = cuantos * V * 2, pos = new Float32Array(nv * 3), heb = new Int8Array(nv * 4), nor = new Int8Array(nv * 4), tono = new Uint8Array(nv * 4), dato = new Uint8Array(nv * 4), hue = new Uint8Array(nv * 4), pes = new Uint8Array(nv * 4), ind = new Uint32Array(cuantos * T * 6); let q = 0, qi = 0;
  const p = [0, 0, 0], g = [0, 0, 0], N = [0, 0, 0], k = new Float32Array(10);
  for (let h = 0; h < cuantos; h++) {
    if (!(h & 31)) await respira(); const x = r() * suma; let lo = 0, hi = acum.length - 1; while (lo < hi) { const m = lo + hi >> 1; if (acum[m] < x) lo = m + 1; else hi = m; }
    let s = r(), t = r(); if (s + t > 1) { s = 1 - s; t = 1 - t; } const v = [tri[lo * 3], tri[lo * 3 + 1], tri[lo * 3 + 2]], w = [1 - s - t, s, t], jefe = v[w[1] > w[0] ? (w[2] > w[1] ? 2 : 1) : w[2] > w[0] ? 2 : 0];
    for (let e = 0; e < 3; e++) { p[e] = w[0] * P.getComponent(v[0], e) + w[1] * P.getComponent(v[1], e) + w[2] * P.getComponent(v[2], e); N[e] = w[0] * A.normal.getComponent(v[0], e) + w[1] * A.normal.getComponent(v[1], e) + w[2] * A.normal.getComponent(v[2], e); }
    for (let e = 0; e < 10; e++) k[e] = w[0] * campo[v[0] * 10 + e] + w[1] * campo[v[1] * 10 + e] + w[2] * campo[v[2] * 10 + e];
    const tupe = Math.min(1, k[0] / lleno), ln = 1 / (Math.hypot(N[0], N[1], N[2]) || 1); for (let e = 0; e < 3; e++) { N[e] *= ln; g[e] = k[1 + e] / k[0] + 1.6 * k[7 + e] / k[0] / W; }      // como sus vecinos y, en la orilla, hacia donde está la melena: nunca hacia la cara
    let dn = g[0] * N[0] + g[1] * N[1] + g[2] * N[2]; for (let e = 0; e < 3; e++) g[e] -= N[e] * dn; let lg = Math.hypot(g[0], g[1], g[2]); if (lg < 0.05) { g[0] = 0; g[1] = -1; g[2] = 0; lg = 1; } for (let e = 0; e < 3; e++) g[e] /= lg;
    const lx = g[1] * N[2] - g[2] * N[1], ly = g[2] * N[0] - g[0] * N[2], lz = g[0] * N[1] - g[1] * N[0], chueco = (r() - 0.5) * 0.4, curva = (r() - 0.5) * 0.6, largo = (0.006 + 0.012 * tupe) * (0.6 + 0.8 * r()), para = 0.08 + 0.16 * r(), piel = (hombre ? 0.42 : 0.62) * (1 - tupe) ** 1.2, gr = (0.22 + 0.35 * tupe) * (0.8 + 0.4 * r()), id = r() * 120 | 0, claro = (hombre ? 0.85 : 1.05) + 0.35 * r();
    for (let i = 0; i < V; i++) {
      const f = i / T, d = largo * f, b = d * (chueco + curva * f), a = largo * para * (f - 0.55 * f * f) + 0.0002, c1 = chueco + 2 * curva * f, c2 = para * (1 - 1.1 * f), lt = 1 / Math.hypot(1, c1, c2), px = p[0] + g[0] * d + lx * b + N[0] * a, py = p[1] + g[1] * d + ly * b + N[1] * a, pz = p[2] + g[2] * d + lz * b + N[2] * a;
      for (let l = 0; l < 2; l++) {
        const v3 = q * 3, v4 = q * 4; pos[v3] = px; pos[v3 + 1] = py; pos[v3 + 2] = pz; heb[v4] = (g[0] + lx * c1 + N[0] * c2) * lt * 127; heb[v4 + 1] = (g[1] + ly * c1 + N[1] * c2) * lt * 127; heb[v4 + 2] = (g[2] + lz * c1 + N[2] * c2) * lt * 127;
        for (let e = 0; e < 3; e++) { nor[v4 + e] = N[e] * 127; tono[v4 + e] = Math.min(255, k[4 + e] / k[0] * claro * (1 - piel) + CLARO[e] * piel); } tono[v4 + 3] = id;
        dato[v4] = l ? 255 : 0; dato[v4 + 1] = 255 * gr / 1.3 * (1 - 0.9 * f); dato[v4 + 2] = 235; dato[v4 + 3] = f * 255; for (let e = 0; e < 4; e++) { hue[v4 + e] = A.skinIndex.getComponent(jefe, e); pes[v4 + e] = Math.round(A.skinWeight.getComponent(jefe, e) * 255); } q++;
      }
      if (i) { const d0 = q - 4; ind[qi++] = d0; ind[qi++] = d0 + 1; ind[qi++] = d0 + 2; ind[qi++] = d0 + 1; ind[qi++] = d0 + 3; ind[qi++] = d0 + 2; }
    }
  }
  siembra(cabeza, { pos, nor, heb, tono, dato, hue, pes, ind }, 'pelo_cabellos'); return cuantos;
}
/** Una malla de cabellos lista, colgada del mismo esqueleto que `o`. */
function siembra(o, { pos, nor, heb, tono, dato, hue, pes, ind }, nombre) {
  const g = new THREE.BufferGeometry(), pon = (n, a, k, norm) => g.setAttribute(n, new THREE.BufferAttribute(a, k, norm));
  pon('position', pos, 3); pon('normal', nor, 4, true); pon('_hebra', heb, 4, true); pon('_tono', tono, 4, true); pon('_dato', dato, 4, true); pon('skinIndex', hue, 4); pon('skinWeight', pes, 4, true); g.setIndex(new THREE.BufferAttribute(ind, 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1.4, 0), 3);
  const x = new THREE.SkinnedMesh(g, materialFibra(o.material, GROSOR * 1.3)); x.name = nombre; x.castShadow = false; x.receiveShadow = o.receiveShadow; x.frustumCulled = false; x.position.copy(o.position); x.quaternion.copy(o.quaternion); x.scale.copy(o.scale); x.bind(o.skeleton, o.bindMatrix); o.parent.add(x); return x;
}
/** El cuero cabelludo toma el tono del pelo donde nacen cabellos: entre mechón y mechón no se ve la cabeza pelona. En la orilla (raíces de un solo lado) no llega: la frente se queda limpia. */
async function casco(raiz, raices, color, respira) {
  const L = 0.014, caja = new Map(), llave = (i, j, k) => (i + 500) * 4e6 + (j + 500) * 2e3 + k + 500, de = v => Math.floor(v / L), piel = [];
  for (let i = 0; i < raices.length; i += 9) { const k = llave(de(raices[i]), de(raices[i + 1]), de(raices[i + 2])); caja.has(k) ? caja.get(k).push(i) : caja.set(k, [i]); } await respira();
  const R = 0.036, G = 0.008, celdas = new Map(); for (let i = 0; i < raices.length; i += 3) { const x = Math.floor(raices[i] / G), y = Math.floor(raices[i + 1] / G), w = Math.floor(raices[i + 2] / G), k = llave(x, y, w); if (!celdas.has(k)) celdas.set(k, [(x + 0.5) * G, (y + 0.5) * G, (w + 0.5) * G]); } const claros = [...celdas.values()];      // para tapar los claros: dónde hay pelo, a grandes rasgos
  raiz.traverse(o => { const m = o.material?.userData?.molde; if (o.isSkinnedMesh && m?.tipo === 'piel' && m.fina) piel.push(o); });
  for (const o of piel) {
    const p = o.geometry.attributes.position, z = o.geometry.attributes._zona, a = new Uint8Array(p.count * 4); let hay = false;
    for (let i = 0; i < p.count; i++) {
      if (!(i & 127)) await respira(); if (z && z.getX(i) < 0.5) continue; const x = p.getX(i), y = p.getY(i), w = p.getZ(i); let n = 0, cx = 0, cy = 0, cz = 0;
      for (let j = -1; j < 2; j++) for (let k = -1; k < 2; k++) for (let l = -1; l < 2; l++) { const c = caja.get(llave(de(x) + j, de(y) + k, de(w) + l)); if (c) for (const q of c) { const dx = raices[q] - x, dy = raices[q + 1] - y, dz = raices[q + 2] - w, f = 1 - (dx * dx + dy * dy + dz * dz) / (L * L); if (f > 0) { n += f; cx += dx * f; cy += dy * f; cz += dz * f; } } }
      let v = n > 1 ? Math.min(1, n / 9) * Math.min(1, Math.max(0, 1.95 - Math.hypot(cx, cy, cz) / n / L * 3.9)) : 0; n = cx = cy = cz = 0;
      for (const q of claros) { const dx = q[0] - x, dy = q[1] - y, dz = q[2] - w, f = 1 - (dx * dx + dy * dy + dz * dz) / (R * R); if (f > 0) { n += f; cx += dx * f; cy += dy * f; cz += dz * f; } }
      if (n > 3) v = Math.max(v, Math.min(1, n / 12) * Math.min(1, Math.max(0, (0.30 - Math.hypot(cx, cy, cz) / n / R) / 0.13)));      // un claro con pelo a todo su alrededor también se tapa
      if (v) { a[i * 4] = 255 * v; hay = true; }
    }
    if (hay) { o.geometry.setAttribute('_casco', new THREE.BufferAttribute(a, 4, true)); o.material.userData.molde.casco = '#' + color.getHexString(); o.material.needsUpdate = true; }
  }
}
/** La raíz cayó en un hueco del dibujo (negro): toma el color de más adelante. */
function tonoDeOtro(tono, prim, V) { for (let i = 1; i < V; i++) { const s = (prim + i * 2) * 4; if (tono[s] + tono[s + 1] + tono[s + 2] > 6) { for (let j = 0; j < i * 2; j++) for (let e = 0; e < 3; e++) tono[(prim + j) * 4 + e] = tono[s + e]; return; } } }

/** En las cintas nuevas, `_zona.y` (que el pelo no usaba) dice qué tan lejos va de la raíz: 0 al nacer, 1 a los 12 mm. Ahí el molde las difumina.
 *  Las mismas cintas, pero curvas: entre piso y piso se agregan otros dos sobre una curva suave (se acaban las esquinas en la silueta). */
function curvas(geo, lista) {
  const A = geo.attributes, nombres = Object.keys(A), MAS = 3, larga = c => c.length > 2 ? (c.length - 1) * MAS + 1 : c.length;
  let nv = 0, ni = 0; for (const c of lista) { const l = larga(c); nv += l * 2; ni += (l - 1) * 6; }
  const E = lista.enteras || [], nueva = new Map(); for (const i of E) if (!nueva.has(i)) nueva.set(i, nv + nueva.size); nv += nueva.size; ni += E.length;
  const g = new THREE.BufferGeometry(), sal = {}; for (const n of nombres) sal[n] = new A[n].array.constructor(nv * A[n].itemSize);
  const ind = new Uint32Array(ni); let q = 0, qi = 0;
  for (const c of lista) {
    const m = c.length, L = larga(c), k = L === m ? 1 : MAS, z = sal._zona, p = sal.position; let lejos = 0;
    for (let i = 0; i < L; i++) {
      const j = Math.min(m - 2, i / k | 0), f = i / k - j;
      for (let s = 0; s < 2; s++, q++) for (const n of nombres) {
        const at = A[n], z = at.itemSize; if (n === 'skinIndex' || n === 'skinWeight') { const a = c[f > 0.5 ? j + 1 : j][s]; for (let e = 0; e < z; e++) sal[n][q * z + e] = at.array[a * z + e]; continue; }
        const a = c[j][s] * z, b = c[j + 1][s] * z, p = c[Math.max(0, j - 1)][s] * z, d = c[Math.min(m - 1, j + 2)][s] * z, B = at.array;
        for (let e = 0; e < z; e++) sal[n][q * z + e] = n === 'position' ? 0.5 * (2 * B[a + e] + (B[b + e] - B[p + e]) * f + (2 * B[p + e] - 5 * B[a + e] + 4 * B[b + e] - B[d + e]) * f * f + (3 * B[a + e] - B[p + e] - 3 * B[b + e] + B[d + e]) * f * f * f) : B[a + e] + (B[b + e] - B[a + e]) * f;
      }
      if (i) { const d = q - 4; ind[qi++] = d; ind[qi++] = d + 1; ind[qi++] = d + 2; ind[qi++] = d + 1; ind[qi++] = d + 3; ind[qi++] = d + 2; lejos += Math.hypot(p[d * 3] - p[d * 3 + 6], p[d * 3 + 1] - p[d * 3 + 7], p[d * 3 + 2] - p[d * 3 + 8]); }
      if (z) z[(q - 2) * 3 + 1] = z[(q - 1) * 3 + 1] = L > 2 ? Math.min(1, lejos / 0.012) : 1;
    }
  }
  for (const [i, v] of nueva) { for (const n of nombres) { const z = A[n].itemSize, B = A[n].array; for (let e = 0; e < z; e++) sal[n][v * z + e] = B[i * z + e]; } if (sal._zona) sal._zona[v * 3 + 1] = 1; }
  for (const i of E) ind[qi++] = nueva.get(i);
  for (const n of nombres) g.setAttribute(n, new THREE.BufferAttribute(sal[n], A[n].itemSize, A[n].normalized)); g.setIndex(new THREE.BufferAttribute(ind, 1)); g.userData = { ...geo.userData }; return g;
}
