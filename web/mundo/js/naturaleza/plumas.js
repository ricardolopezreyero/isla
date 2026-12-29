// RLR · Isla La Encantada — Ricardo López Reyero
// Todas las aves de la isla en UNA llamada de dibujo: las del cielo, las de la percha, los colibríes y los búhos.
// Aquí se arma el cuerpo de cada especie con las medidas de datos/aves.json (de cerca y de lejos), se le pone el plumaje de
// tex/fauna/plumas.webp y se articula en la gráfica: aleteo de dos tramos, ala plegada, cabeza que gira, párpados y patas.
// Forma: data/aves.json · plumaje: herramientas/fauna/aves.py · conducta: aves.js, pajaritos.js, colibries.js y buhos.js
//   const v = await volario(mundo, cupo);  v.inicia();  v.pon('garza', …);  v.cierra();      // se vuelve a llenar en cada cuadro
import * as THREE from 'three';
import { tabla, textura } from '../nucleo/carga.js';

const TAU = Math.PI * 2, lim = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, suave = (a, b, x) => { const t = lim((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
// Partes (aAla.y): el shader mueve cada una a su modo
const DENTRO = 0, FUERA = 1, PATA = 2, FIJO = 3, COLA = 4, PLEGADA = 5, PARPADO = 6, OJO = 7;
const POSTURA = { cielo: 0.75, percha: 0.52, colibri: 0.7, buho: 0 };        // cuánto se yergue el cuerpo al posarse (radianes)
export const postura = e => e.posada ?? ({ gaviota: 0.1, garza: 0, aguila: 1.0, paloma: 0.4, pelicano: 0.3 }[e.id] ?? POSTURA[e.clase]);

/** El cuerpo como función: surf(u, v) → punto y normal. u de la cola al pico, v del lomo al vientre (las mismas medidas con que se pintó). */
function superficie(anillos, cuello, pico) {
  const n = anillos.length, L = [0]; for (let i = 1; i < n; i++) L.push(L[i - 1] + Math.hypot(anillos[i][0] - anillos[i - 1][0], anillos[i][1] - anillos[i - 1][1]));
  const marca = [[0, 0], [cuello, 0.5], ...(pico ? [[pico, 0.82]] : []), [n - 1, 1]], U = L.map((l, i) => { for (let k = 1; k < marca.length; k++) { const [a, ua] = marca[k - 1], [b, ub] = marca[k]; if (i <= b) return lerp(ua, ub, (l - L[a]) / (L[b] - L[a] || 1)); } return 1; });
  const en = u => {
    let i = 0; while (i < n - 2 && u > U[i + 1]) i++; const t = lim((u - U[i]) / (U[i + 1] - U[i] || 1), 0, 1), t2 = t * t, t3 = t2 * t, sal = [];
    for (let k = 0; k < 4; k++) {
      const p = j => anillos[lim(j, 0, n - 1)][k], a = p(i), b = p(i + 1); let ma = (p(i + 1) - p(i - 1)) / 2, mb = (p(i + 2) - p(i)) / 2;
      if (k > 1) { const d = b - a; ma = d ? lim(ma / d, 0, 2.4) * d : 0; mb = d ? lim(mb / d, 0, 2.4) * d : 0; }                                       // el grueso no se pasa de sus medidas
      sal.push((2 * t3 - 3 * t2 + 1) * a + (t3 - 2 * t2 + t) * ma + (3 * t2 - 2 * t3) * b + (t3 - t2) * mb);
    } return sal;
  };
  const surf = (u, an) => {
    const [z, y, rx, ry] = en(u), a = en(Math.max(0, u - 0.012)), b = en(Math.min(1, u + 0.012)); let tz = b[0] - a[0], ty = b[1] - a[1]; const l = Math.hypot(tz, ty) || 1e-6; tz /= l; ty /= l;
    const s = Math.sin(an), c = Math.cos(an), cae = lim(((b[2] + b[3]) - (a[2] + a[3])) / 2 / l, -1.6, 1.6); let nx = s * ry, nc = c * rx; const m = Math.hypot(nx, nc) || 1; nx /= m; nc /= m; const k = 1 / Math.hypot(1, cae);
    return { p: [s * rx, y + c * ry * tz, z - c * ry * ty], n: [nx * k, (nc * tz - cae * ty) * k, (-nc * ty - cae * tz) * k], rx, ry, y, z };
  };
  return { en, surf };
}

class Malla {
  constructor(celda) { this.p = []; this.n = []; this.u = []; this.a = []; this.c = []; this.i = []; this.celda = celda; }
  v(p, n, uv, ala = NADA, cab = NADA) { this.p.push(...p); this.n.push(...n); this.u.push((this.celda[0] + uv[0]) / this.celda[2], (this.celda[1] + uv[1]) / this.celda[3]); this.a.push(ala[0], ala[1], ala[2], ala[3] ?? 0); this.c.push(cab[0], cab[1], cab[2]); return this.p.length / 3 - 1; }
  tri(a, b, c) { this.i.push(a, b, c); }
  cuad(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  rejilla(filas) { for (let i = 0; i < filas.length - 1; i++) for (let j = 0; j < filas[i].length - 1; j++) this.cuad(filas[i][j], filas[i][j + 1], filas[i + 1][j + 1], filas[i + 1][j]); }
  geo() {
    const { p, n, i } = this;                                             // que el frente de cada triángulo mire a donde su normal: de eso depende saber qué lado del ala se ve
    for (let k = 0; k < i.length; k += 3) {
      const [a, b, c] = [i[k] * 3, i[k + 1] * 3, i[k + 2] * 3], x1 = p[b] - p[a], y1 = p[b + 1] - p[a + 1], z1 = p[b + 2] - p[a + 2], x2 = p[c] - p[a], y2 = p[c + 1] - p[a + 1], z2 = p[c + 2] - p[a + 2];
      if ((y1 * z2 - z1 * y2) * (n[a] + n[b] + n[c]) + (z1 * x2 - x1 * z2) * (n[a + 1] + n[b + 1] + n[c + 1]) + (x1 * y2 - y1 * x2) * (n[a + 2] + n[b + 2] + n[c + 2]) < 0) { const t = i[k + 1]; i[k + 1] = i[k + 2]; i[k + 2] = t; }
    }
    const g = new THREE.BufferGeometry(); for (const [k, l, t] of [['position', p, 3], ['normal', n, 3], ['uv', this.u, 2], ['aAla', this.a, 4], ['aCab', this.c, 3]]) g.setAttribute(k, new THREE.Float32BufferAttribute(l, t)); g.setIndex(i); return g;
  }
}
const NADA = [0, FIJO, 0, 0], ZONA = { cuerpo: [0, 0, 1, 160 / 512], ala: [0, 192 / 512, 0.5, 160 / 512], plegada: [0, 352 / 512, 0.5, 160 / 512], cola: [0.5, 352 / 512, 0.25, 160 / 512] };
const en = (z, x, y) => { const [a, b, w, h] = ZONA[z], o = 2.5 / 512; return [a + o + lim(x, 0, 1) * (w - 2 * o), b + o + lim(y, 0, 1) * (h - 2 * o)]; }, parche = (k, x = 0.5, y = 0.5) => [(k * 32 + 3 + x * 26) / 512, (160 + 3 + y * 26) / 512];
const cruz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], norma = a => { const l = Math.hypot(...a) || 1; return a.map(x => x / l); };

/** Arma un ave. fino: 1 de cerca, 0 de lejos. pie: la postura parada (garza). */
function arma(e, celda, fino, pie) {
  const M = new Malla(celda), forma = pie ? { ...e, ...e.pie, patasAtras: 0 } : e, buho = e.clase === 'buho', S = superficie(forma.cuerpo, forma.cuello, forma.pico), piv = forma.cuerpo[forma.cuello], [, pivY] = piv, pivZ = buho ? 0.0 : piv[0];
  const cabeza = u => [buho ? suave(0.46, 0.56, u) : suave(0.45, 0.66, u), pivY, pivZ], us = [], N = fino ? (buho ? 26 : 30) : 8, lados = fino ? 14 : 6;
  for (let i = 0; i <= N; i++) { const t = i / N; us.push(fino ? (buho ? t : t < 0.4 ? t / 0.4 * 0.5 : t < 0.76 ? 0.5 + (t - 0.4) / 0.36 * 0.32 : 0.82 + (t - 0.76) / 0.24 * 0.18) : [0, 0.12, 0.28, 0.44, 0.58, 0.71, 0.82, 0.91, 1][i]); }
  M.rejilla(us.map(u => Array.from({ length: lados + 1 }, (_, k) => { const an = k / lados * TAU, q = S.surf(u, an); return M.v(q.p, q.n, en('cuerpo', u, k <= lados / 2 ? an / Math.PI : 2 - an / Math.PI), NADA, cabeza(u)); })));
  // Alas abiertas: del hombro a la punta, combadas; se doblan en el codo
  const sec = e.ala.sec, hx = sec[0][0], xc = sec[e.ala.codo][0], xp = sec.at(-1)[0], nc = fino ? 4 : 1, cortes = fino ? 2 : 1;
  if (!pie) for (const lado of [1, -1]) {
    const f = []; for (let j = 0; j < sec.length - 1; j++) for (let k = 0; k < cortes + (j === sec.length - 2 ? 1 : 0); k++) {
      const t = k / cortes, [x, a, b] = [0, 1, 2].map(q => lerp(sec[j][q], sec[j + 1][q], t)), s = (x - hx) / (xp - hx), fila = [];
      for (let c = 0; c <= nc; c++) { const w = c / nc, comba = (a - b) * 0.11 * 4 * w * (1 - w) * (1 - 0.6 * s) - (a - b) * 0.05 * w; fila.push(M.v([lado * x, e.ala.y + comba, lerp(a, b, w)], norma([0, 1, -(0.5 - w) * 0.35 * -1]), en('ala', s, w), [lado, x > xc + 1e-6 ? FUERA : DENTRO, hx, xc])); }
      f.push(fila);
    } M.rejilla(f);
  }
  // Ala plegada: una concha pegada al costado que sigue la forma del cuerpo y sale un poco más allá de la rabadilla
  const rm = Math.max(...forma.cuerpo.map(r => r[2])), largo = Math.hypot(forma.cuerpo[forma.cuello][0] - forma.cuerpo[0][0], forma.cuerpo[forma.cuello][1] - forma.cuerpo[0][1]), ns = fino ? 9 : 3, nw = fino ? 5 : 1, base = S.en(0.03), aba = S.en(0.0), dir = norma([0, aba[1] - S.en(0.15)[1], aba[0] - S.en(0.15)[0]]);
  if (e.clase !== 'cielo' || forma.patas) for (const lado of [1, -1]) {
    const f = []; for (let i = 0; i <= ns; i++) {
      const s = i / ns, q = Math.max(0, (s - 0.62) / 0.38), u = lerp(buho ? 0.47 : 0.45, 0.03, Math.min(1, s / 0.62)), fila = [];
      for (let j = 0; j <= nw; j++) {
        const w = j / nw, v = lerp(lerp(0.13, 0.20, s), lerp(0.72, 0.44, s), w), Q = S.surf(u, v * Math.PI), sale = largo * (buho ? 0.10 : 0.30) * q, x = Math.max(Q.p[0] + rm * 0.05, rm * (0.70 - 0.42 * s) * Math.sin(v * Math.PI + 0.25)) + (w > 0.98 ? -rm * 0.06 : 0);
        fila.push(M.v([lado * x, Q.p[1] + dir[1] * sale + Q.n[1] * rm * 0.05, Q.p[2] + dir[2] * sale + Q.n[2] * rm * 0.05], norma([lado * (Math.abs(Q.n[0]) + 0.25), Q.n[1], Q.n[2]]), en('plegada', s, w), [lado, PLEGADA, base[1], base[0]]));
      } f.push(fila);
    } M.rejilla(f);
  }
  // Cola: medio abanico por lado; ahorquillada si las de fuera son más largas
  const [tl, a0, a1, hq] = e.cola, nx = fino ? 4 : 2, nt = fino ? 4 : 1, z0 = lerp(forma.cuerpo[0][0], forma.cuerpo[1][0], 0.6), y0 = lerp(forma.cuerpo[0][1], forma.cuerpo[1][1], 0.6), td = buho || pie ? norma([0, dir[1], dir[2]]) : [0, 0, -1], tn = [0, -td[2], td[1]];
  for (const lado of [1, -1]) M.rejilla(Array.from({ length: nx + 1 }, (_, i) => { const f = i / nx, l = tl * (hq >= 0 ? 1 - hq + hq * f ** 1.6 : 1 + hq * f ** 1.3); return Array.from({ length: nt + 1 }, (_, j) => { const t = j / nt, an = lerp(a0, a1, t ** 0.8) * f, cae = -0.12 * an * f; return M.v([lado * an, y0 + td[1] * l * t + tn[1] * cae, z0 + td[2] * l * t + tn[2] * cae], norma([lado * 0.25 * f, tn[1], tn[2]]), en('cola', f, t), [0, COLA, 0, 0]); }); }));
  // Ojos con volumen y párpado; pico de búho, penachos y copete
  const media = (c, nz, up, r, k, codigo, cab, gir = 7, alto = 3) => { const lat = norma(cruz(up, nz)), arr = cruz(nz, lat), top = c[1] + r * 0.95, f = []; for (let i = 0; i <= alto; i++) { const a = i / alto * Math.PI / 2, fila = []; for (let j = 0; j <= gir; j++) { const b = j / gir * TAU, x = Math.sin(a) * Math.cos(b), y = Math.sin(a) * Math.sin(b), z = Math.cos(a), d = [0, 1, 2].map(q => lat[q] * x + arr[q] * y + nz[q] * z); fila.push(M.v(d.map((q, w) => c[w] + q * r), d, parche(k, 0.5 + x * 0.5, 0.5 - y * 0.5), [0, codigo, top, 0], cab)); } f.push(fila); } M.rejilla(f); };
  if (fino) {
    const [uo, vo, ro] = forma.ojo; for (const lado of [1, -1]) { const q = S.surf(uo, vo * Math.PI), nz = norma([lado * q.n[0] * (buho ? 0.55 : 1), q.n[1], q.n[2] + (buho ? 0.3 : 0.12)]), c = [lado * q.p[0], q.p[1], q.p[2]].map((x, i) => x - nz[i] * ro * 0.42), cab = cabeza(1); media(c, nz, [0, 1, 0.001], ro, 0, OJO, cab, 10, 4); media(c, nz, [0, 1, 0.001], ro * 1.10, 2, PARPADO, cab, 8, 3); }
  }
  const cono = (b, punta, k) => { const cab = cabeza(1), n = b.length; for (let i = 0; i < n; i++) { const p = b[i], q = b[(i + 1) % n], c = [0, 1, 2].map(j => b.reduce((s, x) => s + x[j], 0) / n), nn = norma(cruz(q.map((x, j) => x - p[j]), punta.map((x, j) => x - p[j]))), fuera = [0, 1, 2].map(j => (p[j] + q[j]) / 2 - c[j]), s = nn[0] * fuera[0] + nn[1] * fuera[1] + nn[2] * fuera[2] < 0 ? -1 : 1, m = nn.map(x => x * s); M.tri(M.v(p, m, parche(k, 0.2, 0.9), NADA, cab), M.v(q, m, parche(k, 0.8, 0.9), NADA, cab), M.v(punta, m, parche(k, 0.5, 0.05), NADA, cab)); } };
  if (forma.picoBuho) { const [u, l, w] = forma.picoBuho, q = S.surf(u + 0.03, Math.PI), [, y, z] = q.p; cono([[-w * 0.6, y + l * 0.15, z - 0.004], [0, y + l * 0.32, z + l * 0.16], [w * 0.6, y + l * 0.15, z - 0.004], [0, y - l * 0.35, z - 0.002]], [0, y - l * 0.55, z + l * 0.34], 3); }
  if (forma.penachos) for (const lado of [1, -1]) { const q = S.surf(0.91, 0.46 * Math.PI), [x, y, z] = q.p, l = forma.penachos, w = l * 0.24; cono([[lado * (x - w * 1.2), y + w * 0.4, z + w * 0.8], [lado * (x + w * 0.5), y - w * 0.9, z + w * 0.5], [lado * (x + w * 0.1), y - w * 0.4, z - w]], [lado * (x + l * 0.28), y + l * 0.86, z - l * 0.10], 4); }
  if (forma.copete) { const l = forma.copete, A = S.surf(0.80, 0).p, B = S.surf(0.60, 0).p, C = S.surf(0.71, 0.30 * Math.PI).p, D = S.surf(0.66, 0.34 * Math.PI).p; cono([A, C, D, [0, B[1] - l * 0.12, B[2]], [-D[0], D[1], D[2]], [-C[0], C[1], C[2]]], [0, B[1] + l * 0.86, B[2] - l * 0.30], 4); }
  // Patas: colgando de la percha (se encogen al volar), estiradas hacia atrás en las zancudas o de pie en el agua
  if (forma.patas && (fino || forma.patasAtras || pie)) {
    const [px, pz, py, l, r] = forma.patas, inc = forma.patasAtras || pie ? 0 : postura(e), baja = forma.patasAtras ? [0, -0.02, -1] : [0, -Math.cos(inc), -Math.sin(inc)], ade = forma.patasAtras ? [0, -0.05, -1] : [0, -Math.sin(inc), Math.cos(inc)], cod = forma.patasAtras || pie ? FIJO : PATA, nl = fino ? 5 : 3;
    const tubo = (a, b, ra, rb) => { const d = norma(b.map((x, i) => x - a[i])), u = norma(cruz(d, Math.abs(d[0]) > 0.9 ? [0, 1, 0] : [1, 0, 0])), w = cruz(d, u); M.rejilla([[a, ra], [b, rb]].map(([c, rr], q) => Array.from({ length: nl + 1 }, (_, k) => { const an = k / nl * TAU, n = u.map((x, i) => x * Math.cos(an) + w[i] * Math.sin(an)); return M.v(c.map((x, i) => x + n[i] * rr), n, parche(1, 0.5, q), [0, cod, py, pz]); }))); };
    for (const s of [1, -1]) {
      const A = [s * px, py, pz], P = [0, 1, 2].map(i => A[i] + baja[i] * l), rod = [0, 1, 2].map(i => A[i] + baja[i] * l * 0.48 - (pie ? ade[i] * l * 0.03 : 0)); tubo(A, rod, r * (buho ? 1 : 1.25), r * (buho ? 0.9 : 1)); tubo(rod, P, r * 1.05, r * 0.9);
      if (fino) { const dl = forma.patasAtras || pie ? r * 9 : Math.max(l * 0.34, r * 2.6); for (const [an, k] of [[-0.42, 1], [0, 1.15], [0.42, 1], [Math.PI, 0.8]]) tubo(P, [P[0] + Math.sin(an) * dl * k, P[1] + (ade[1] * Math.cos(an)) * dl * k + baja[1] * r * 0.4, P[2] + ade[2] * Math.cos(an) * dl * k], r * (buho ? 0.55 : 0.8), r * 0.3); }
    }
  }
  return M.geo();
}

/** De la percha al centro del cuerpo: cuánto hay que subirlo para que pise. */
export function altoDePatas(e) { if (!e.patas) return e.clase === 'colibri' ? 0.012 : 0.02; const p = postura(e); return e.patas[3] - (e.patas[2] * Math.cos(p) + e.patas[1] * Math.sin(p)); }

function material(uVuelo, mapa, uNoche) {
  const m = new THREE.MeshStandardMaterial({ map: mapa, roughness: 0.72, metalness: 0, side: THREE.DoubleSide, envMapIntensity: 0.9 }); m.name = 'plumas';
  m.onBeforeCompile = sh => {
    sh.uniforms.tVuelo = uVuelo; sh.uniforms.uNocheA = uNoche;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
      attribute vec4 aAla; attribute vec3 aCab; uniform highp sampler2D tVuelo; varying vec4 vParte;
      mat3 gira( float y, float p ) { float c = cos( y ), s = sin( y ), d = cos( p ), e = sin( p ); return mat3( c, 0.0, -s, 0.0, 1.0, 0.0, s, 0.0, c ) * mat3( 1.0, 0.0, 0.0, 0.0, d, -e, 0.0, e, d ); }`)
      .replace('#include <beginnormal_vertex>', `
      int filaV = int( getIndirectIndex( gl_DrawID ) ); vec4 vuelo = texelFetch( tVuelo, ivec2( 0, filaV ), 0 ), pose = texelFetch( tVuelo, ivec2( 1, filaV ), 0 );
      float parteV = floor( aAla.y + 0.5 ), angA = vuelo.y * sin( vuelo.x ) + vuelo.w, angB = vuelo.y * 0.8 * sin( vuelo.x - 1.05 ) - vuelo.y * 0.32 - vuelo.w * 1.6;
      bool esAla = parteV < 1.5; vParte = vec4( esAla ? 0.5 : parteV == 4.0 ? 0.25 : 0.0, parteV == 7.0 ? 1.0 : 0.0, parteV == 3.0 ? 1.0 : 0.0, esAla || parteV == 4.0 ? 1.0 : 0.0 );
      vec3 objectNormal = vec3( normal ); mat3 giroC = gira( pose.x * aCab.x, pose.y * aCab.x );
      if ( esAla ) { float an = parteV < 0.5 ? angA : angA + angB; objectNormal = normalize( mix( vec3( - aAla.x * sin( an ), cos( an ), 0.0 ), vec3( aAla.x, 0.35, 0.0 ), min( 1.0, vuelo.z ) ) + vec3( 0.0, 0.0, normal.z ) ); }
      objectNormal = giroC * objectNormal;`)
      .replace('#include <begin_vertex>', `
      vec3 transformed = vec3( position );
      if ( esAla ) {
        float xr = abs( position.x ) - aAla.z, xc = aAla.w - aAla.z; vec2 qa = parteV < 0.5 ? xr * vec2( cos( angA ), sin( angA ) ) : xc * vec2( cos( angA ), sin( angA ) ) + ( xr - xc ) * vec2( cos( angA + angB ), sin( angA + angB ) );
        float barre = max( 0.0, - sin( vuelo.x ) ) * vuelo.y * 0.22 * parteV, torce = - cos( vuelo.x ) * vuelo.y * 0.22 * xr / max( aAla.w * 2.0, 0.001 );
        vec3 abierta = vec3( aAla.x * ( aAla.z + qa.x * cos( barre ) ), position.y + qa.y + position.z * torce, position.z - qa.x * sin( barre ) );
        vec3 recogida = vec3( aAla.x * ( aAla.z * 1.3 - xr * 0.05 ), position.y + position.z * 0.35 - xr * 0.10, aAla.z * 0.7 + position.z * 0.35 - xr * 0.62 );
        transformed = vuelo.z > 0.8 ? vec3( aAla.x * aAla.z * 0.5, position.y - aAla.z * 0.3, 0.0 ) : mix( abierta, recogida, vuelo.z );          // ya plegada, la releva la concha del costado
      } else if ( parteV == 5.0 ) { if ( vuelo.z <= 0.8 ) transformed = vec3( 0.0, aAla.z, aAla.w ); }
      else if ( parteV == 2.0 ) { transformed = mix( vec3( position.x * 0.5, aAla.z, aAla.w ), position, pose.w ); }
      else if ( parteV == 6.0 ) { transformed.y = mix( aAla.z, position.y, clamp( pose.z, 0.0, 1.0 ) ); if ( pose.z < 0.02 ) transformed.x *= 0.9; }
      transformed = vec3( 0.0, aCab.yz ) + giroC * ( transformed - vec3( 0.0, aCab.yz ) );`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vParte; uniform float uNocheA; float tornaA = 0.0;')
      .replace('#include <map_fragment>', `
      vec2 uvP = vMapUv; if ( ! gl_FrontFacing ) uvP.x += vParte.x * ${(1 / 5).toFixed(4)};
      vec2 dxP = dFdx( vMapUv ), dyP = dFdy( vMapUv ); float granoP = max( length( dxP ), length( dyP ) ) * float( textureSize( map, 0 ).x ); float topeP = min( 1.0, 12.0 / max( granoP, 1e-4 ) );      // de lejos no se mezclan las plumas de una especie con las de otra
      vec4 tintaP = textureGrad( map, uvP, dxP * topeP, dyP * topeP ); if ( vParte.w > 0.5 || tintaP.a < 0.5 ) { if ( tintaP.a < 0.5 ) discard; } else tornaA = clamp( ( 1.0 - tintaP.a ) * 2.5, 0.0, 1.0 ) * vParte.z;
      diffuseColor.rgb *= tintaP.rgb;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix( mix( roughness, 0.36, tornaA ), 0.06, vParte.y );')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = tornaA * 0.45;')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      if ( tornaA > 0.01 ) {                                                // plumas tornasol: casi negras de lado, encendidas de frente a la luz
        vec3 haciaP = normalize( vViewPosition ); float nvP = max( dot( normal, haciaP ), 0.0 ), nhP = 0.0;
        #if NUM_DIR_LIGHTS > 0
        nhP = pow( max( dot( normal, normalize( haciaP + directionalLights[ 0 ].direction ) ), 0.0 ), 5.0 );
        #endif
        diffuseColor.rgb = mix( diffuseColor.rgb, mix( diffuseColor.gbr, diffuseColor.rgb, 0.45 + 0.55 * nvP ) * ( 0.38 + 0.75 * nvP * nvP + 1.7 * nhP ), tornaA );
      }`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
      #if NUM_DIR_LIGHTS > 0
      reflectedLight.directDiffuse += directionalLights[ 0 ].color * max( 0.0, - dot( normal, directionalLights[ 0 ].direction ) ) * diffuseColor.rgb * vParte.w * 0.13;      // el sol se trasluce en alas y cola
      #endif`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  totalEmissiveRadiance += diffuseColor.rgb * vParte.y * uNocheA * 0.05;');
  };
  m.customProgramCacheKey = () => 'plumas'; return m;
}

const _e = new THREE.Euler(), _q = new THREE.Quaternion(), _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _s = new THREE.Vector3();

export async function volario(mundo, cupo) {
  const D = await tabla('./datos/aves.json'), baja = mundo.calidad.nombre === 'baja', mapa = textura(`./tex/fauna/plumas${mundo.calidad.nombre === 'alta' ? '' : '_baja'}.webp`, { volteada: false, repite: false });
  const vuelo = new Float32Array(2 * cupo * 4), tex = new THREE.DataTexture(vuelo, 2, cupo, THREE.RGBAFormat, THREE.FloatType); tex.needsUpdate = true; const uVuelo = { value: tex }, uNoche = { value: 0 };
  const geos = [], esp = new Map(); let nv = 0, nk = 0;
  for (const e of D.especies) {
    const celda = [e.k % D.columnas, Math.floor(e.k / D.columnas), D.columnas, D.filas], ficha = { ...e, L: e.cuerpo.at(-1)[0] - e.cuerpo[0][0] + e.cola[0], alPie: altoDePatas(e), postura: postura(e) }; if (e.clase === 'buho') ficha.L = 0.5 * (e.cuerpo.at(-1)[1] - e.cuerpo[0][1]) + 0.3;
    for (const [clave, fino, pie] of [['cerca', 1, false], ['lejos', 0, false], ...(e.pie ? [['pieCerca', 1, true], ['pieLejos', 0, true]] : [])]) { const g = arma(e, celda, fino, pie); g.computeBoundingSphere(); g.boundingSphere.radius *= 1.12; geos.push([ficha, clave, g]); nv += g.attributes.position.count; nk += g.index.count; }
    esp.set(e.id, ficha);
  }
  const lote = new THREE.BatchedMesh(cupo, nv, nk, material(uVuelo, mapa, uNoche)); Object.assign(lote, { name: 'aves', frustumCulled: false, sortObjects: false, castShadow: false, receiveShadow: !baja }); lote.raycast = () => {};
  const tris = {}; for (const [f, c, g] of geos) { f[c] = lote.addGeometry(g); tris[f.id + ':' + c] = g.index.count / 3; g.dispose(); }
  const filas = []; for (let i = 0; i < cupo; i++) { filas.push(lote.addInstance(geos[0][0].lejos)); lote.setVisibleAt(filas[i], false); }
  let n = 0, antes = 0; const ojo = mundo.camara.position, cerca = baja ? 22 : 34, pose = { cabeza: 0, mira: 0, parpado: 0, patas: 0, pie: false };
  return {
    lote, esp, datos: D, uNoche, tris, get n() { return n; },
    /** Lo que se le puede pedir al cuerpo antes de `pon`: cabeza (giro), mira (arriba/abajo), parpado 0…1, patas 0…1, pie. Se borra después de cada `pon`. */
    pose,
    inicia() { n = 0; },
    /** yaw: rumbo (0 = +Z) · cabeceo: + levanta el pico · alabeo: + baja el ala izquierda · plie: 1 = ala plegada. */
    pon(id, x, y, z, yaw, cabeceo, alabeo, esc, fase, amp, plie, diedro) {
      if (n >= cupo) return; const e = esp.get(id), i = n++, d2 = (x - ojo.x) ** 2 + (y - ojo.y) ** 2 + (z - ojo.z) ** 2, tope = cerca * e.L * esc, fino = d2 < tope * tope;
      _e.set(-cabeceo, yaw, alabeo, 'YXZ'); lote.setMatrixAt(filas[i], _m.compose(_p.set(x, y, z), _q.setFromEuler(_e), _s.setScalar(esc))); lote.setGeometryIdAt(filas[i], pose.pie && e.pieCerca !== undefined ? (fino ? e.pieCerca : e.pieLejos) : fino ? e.cerca : e.lejos); if (i >= antes) lote.setVisibleAt(filas[i], true);
      const k = filas[i] * 8; vuelo[k] = fase % TAU; vuelo[k + 1] = amp; vuelo[k + 2] = plie; vuelo[k + 3] = diedro; vuelo[k + 4] = pose.cabeza; vuelo[k + 5] = pose.mira; vuelo[k + 6] = pose.parpado; vuelo[k + 7] = pose.patas; pose.cabeza = pose.mira = pose.parpado = pose.patas = 0; pose.pie = false;
    },
    cierra() { for (let i = n; i < antes; i++) lote.setVisibleAt(filas[i], false); antes = n; lote.visible = n > 0; tex.needsUpdate = true; },
    listo: () => mapa.userData.llega, desmonta() { tex.dispose(); lote.dispose(); },
  };
}
