// RLR · Isla La Encantada — Ricardo López Reyero
// El jardín del mar: viste el relieve de sitios.js con piedra viva, corales, pasto, animales de fondo y sus peces.
// La laguna se parte en cuadros de 16 m; cada uno se siembra una sola vez, con azar que sólo depende de su lugar, y después sólo se
// dibujan los que están cerca y a la vista. La piedra de todos los cuadros es UNA malla y cada especie sembrada, otra.
//   creaJardin(mundo, ajuste) → { refresca(camara) → cuadros a la vista o null, piso, grupo }
import * as THREE from 'three';
import { D, altura } from '../nucleo/datos.js';
import { sorteo } from '../nucleo/sorteo.js';
import { roca, relieve, pradera, cama, ruido, sm, COLECCION } from './sitios.js';
import { deBoca } from './fondo_traza.js';
import { PECES, PLANOS, TORTUGAS, INVERTEBRADOS, CORALES } from './especies.js';
import { PIEZA, MEDIO, LEJOS, pinaculo, atlasArrecife, lin } from './corales.js';
import { armaColeccion } from './coleccion.js';
import { INVERT, MEDUSA, materialMedusa } from './invertebrados.js';
import { materialArrecife } from './material_arrecife.js';

const _RLR = 'Ricardo López Reyero', TAU = Math.PI * 2, CEL = 16, DESF = 4096, entre = (r, a, b) => a + r() * (b - a);
export const suelo = (x, z) => { const h = altura(x, -z); return h + roca(x, -z, h); };              // arena + piedra
const mezcla = (l, r) => { const a = l[Math.floor(r() * l.length)], b = l[Math.floor(r() * l.length)], k = r() * 0.6; return a.map((v, i) => v + (b[i] - v) * k); };      // dos colonias nunca salen del mismo color
const cuantos = (r, n) => n[0] + Math.floor(r() * (n[1] - n[0] + 1));
const FAUNA = Object.entries({ ...PECES, ...PLANOS, ...TORTUGAS }).flatMap(([id, e]) => e.vida.map((v, k) => ({ id, k, v, e })));
const ALTO_PINACULO = 4.7, DEL_GOLFO = t => Object.keys(t).filter(id => !t[id].mar), CORAL = DEL_GOLFO(CORALES), FONDO_VIVO = DEL_GOLFO(INVERTEBRADOS);      // los de otros mares los pone coleccion.js

export function creaJardin(mundo, ajuste) {
  const { radio: RADIO, coral: DENS, detalle: CERCA } = ajuste, L = ajuste.malla, PASO = CEL / L, LV = L + 1, LP = L + 3, uRadio = { value: RADIO };
  const atlas = atlasArrecife(ajuste.lamina >= 0.75 ? 2 : 1), mat = materialArrecife(atlas, uRadio), matRoca = materialArrecife(atlas, uRadio, true), matMed = materialMedusa(uRadio);
  const grupo = new THREE.Group(); grupo.name = 'Arrecife'; mundo.escena.add(grupo);

  // ── Una malla por especie sembrada ──
  const mallas = {}, r0 = sorteo(20261228);
  const nueva = (nombre, M, cap, m = mat) => {
    const g = M.geo(); g.setAttribute('tinte', g.getAttribute('color')); g.deleteAttribute('color'); g.setAttribute('iCol', new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4).setUsage(THREE.DynamicDrawUsage));
    const im = new THREE.InstancedMesh(g, m, cap); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.count = 0; im.visible = false; im.frustumCulled = false; im.name = 'arrecife:' + nombre;
    im.userData = { cap, n: 0, tm: { start: 0, count: 0 }, tc: { start: 0, count: 0 } }; mallas[nombre] = im; grupo.add(im);
  };
  const CAP = { pocilopora: 2600, pasto: 2600, padina: 900, rodolito: 1100, sargazo: 700 };
  for (const id of CORAL) { nueva(id, PIEZA[id](r0.en(id)), id in LEJOS ? 240 : Math.ceil((CAP[id] || 620) * ajuste.cupo)); if (id in MEDIO) nueva(id + '_m', MEDIO[id](r0.en(id, 'medio')), Math.ceil(800 * ajuste.cupo)); if (id in LEJOS) nueva(id + '_l', LEJOS[id](r0.en(id, 'lejos')), Math.ceil((CAP[id] || 1100) * ajuste.cupo)); }
  nueva('piedra', PIEZA.piedra(r0.en('piedra')), 60); nueva('piedra_l', LEJOS.piedra(r0.en('piedra', 'lejos')), 500);
  const pin = pinaculo(r0.en('pinaculo'), CORALES); nueva('pinaculo', pin.cerca, 4); nueva('pinaculo_l', pin.lejos, 40);
  const col = armaColeccion(suelo); nueva('coleccion', col.cerca, 1); nueva('coleccion_l', col.lejos, 1);
  for (const id of FONDO_VIVO) nueva(id, (INVERT[id] || MEDUSA[id])(r0.en(id)), INVERTEBRADOS[id].max * 2, id in MEDUSA ? matMed : mat);
  for (const id in MEDUSA) mallas[id].renderOrder = 4;
  const ESPECIES = CORAL.map((id, i) => ({ id, i, e: CORALES[id], tonos: CORALES[id].colores.map(lin) })), PESOS = new Float32Array(ESPECIES.length);

  // ── La malla de piedra: un lugar fijo por cuadro en la memoria y una lista de triángulos que se rehace con lo que está a la vista ──
  const LUGARES = Math.ceil(Math.PI * (RADIO + 26) ** 2 / (CEL * CEL)), NV = LV * LV, gR = new THREE.BufferGeometry(), aR = {};
  for (const [n, k] of [['position', 3], ['normal', 3], ['tinte', 3], ['aux', 3]]) gR.setAttribute(n, aR[n] = new THREE.BufferAttribute(new Float32Array(LUGARES * NV * k), k).setUsage(THREE.DynamicDrawUsage));
  gR.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(LUGARES * NV * 2), 2)); gR.setIndex(new THREE.BufferAttribute(new Uint32Array(LUGARES * L * L * 6), 1).setUsage(THREE.DynamicDrawUsage)); gR.setDrawRange(0, 0);
  const mRoca = new THREE.Mesh(gR, matRoca), libres = Array.from({ length: LUGARES }, (_, k) => k), tramoI = { start: 0, count: 0 }; mRoca.frustumCulled = false; mRoca.name = 'arrecife:relieve'; grupo.add(mRoca);

  // ── Sembrar un cuadro ──
  const celdas = new Map(), cX = new Float32Array(LP * LP), cY = new Float32Array(LP * LP), cZ = new Float32Array(LP * LP), cP = new Float32Array(LP * LP), cH = new Float32Array(LP * LP), cN = new Float32Array(LP * LP * 3);
  const m4 = new THREE.Matrix4(), pos = new THREE.Vector3(), nrm = new THREE.Vector3(), q = new THREE.Quaternion(), qg = new THREE.Quaternion(), esc = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), aqui = { p: 0, h: 0 }, r = sorteo(41);
  /** Punto del relieve en (u, v) del cuadro, tal como está dibujado: deja pos, nrm y aqui.p (piedra) y aqui.h (arena). */
  function toma(u, v) {
    const a = 1 + u * L, b = 1 + v * L, i = Math.min(L, Math.floor(a)), j = Math.min(L, Math.floor(b)), fu = a - i, fv = b - j, k = j * LP + i, w0 = (1 - fu) * (1 - fv), w1 = fu * (1 - fv), w2 = (1 - fu) * fv, w3 = fu * fv, m = t => t[k] * w0 + t[k + 1] * w1 + t[k + LP] * w2 + t[k + LP + 1] * w3;
    pos.set(m(cX), m(cY), m(cZ)); aqui.p = m(cP); aqui.h = m(cH); nrm.set(0, 0, 0); for (const [d, w] of [[k, w0], [k + 1, w1], [k + LP, w2], [k + LP + 1, w3]]) { nrm.x += cN[d * 3] * w; nrm.y += cN[d * 3 + 1] * w; nrm.z += cN[d * 3 + 2] * w; } nrm.normalize();
  }
  function celda(ci, cj) {
    const c = { ci, cj, tipos: {}, bancos: [], moles: [], burbuja: null, lugar: -1, piedra: null, n: 0, e: ci * CEL - DESF + CEL / 2, nn: cj * CEL - DESF + CEL / 2, d: 0, cuad: 0 }, e0 = c.e - CEL / 2, n0 = c.nn - CEL / 2;
    celdas.set(ci * 8192 + cj, c);
    let hmin = 1e9, hmax = -1e9; for (let k = 0; k < 9; k++) { const h = altura(e0 + (k % 3) * CEL / 2, n0 + Math.floor(k / 3) * CEL / 2); hmin = Math.min(hmin, h); hmax = Math.max(hmax, h); }
    if (hmin > -1.3 || hmax < -36) return c;
    // Relieve: retícula con un anillo de más para que las orillas de dos cuadros vecinos casen perfecto
    let conPiedra = 0;
    for (let j = 0; j < LP; j++) for (let i = 0; i < LP; i++) {
      const k = j * LP + i, e = e0 + (i - 1) * PASO, n = n0 + (j - 1) * PASO, h = altura(e, n), y = relieve(e, n, h), p = Math.max(0, y), t = Math.min(1, p * 1.2) * PASO * 0.75;      // la piedra se tuerce un poco: así salen repisas
      cX[k] = e + (ruido(e * 0.9 + 70, n * 0.9) - 0.5) * t; cZ[k] = -(n + (ruido(e * 0.9, n * 0.9 + 70) - 0.5) * t); cH[k] = h; cP[k] = p; cY[k] = h + y; if (p > 0.05) conPiedra++;
    }
    cN.fill(0); for (let j = 1; j < LP - 1; j++) for (let i = 1; i < LP - 1; i++) { const k = j * LP + i, dx = cX[k + 1] - cX[k - 1], dy = cY[k + 1] - cY[k - 1], dz = cZ[k + 1] - cZ[k - 1], ex = cX[k + LP] - cX[k - LP], ey = cY[k + LP] - cY[k - LP], ez = cZ[k + LP] - cZ[k - LP]; let x = dy * ez - dz * ey, y = dz * ex - dx * ez, z = dx * ey - dy * ex; if (y < 0) { x = -x; y = -y; z = -z; } const l = Math.hypot(x, y, z) || 1; cN[k * 3] = x / l; cN[k * 3 + 1] = y / l; cN[k * 3 + 2] = z / l; }
    if (conPiedra) {
      const P = { position: new Float32Array(NV * 3), normal: new Float32Array(NV * 3), tinte: new Float32Array(NV * 3), aux: new Float32Array(NV * 3) }, idx = [];
      for (let j = 0; j < LV; j++) for (let i = 0; i < LV; i++) { const k = (j + 1) * LP + i + 1, o = (j * LV + i) * 3, hueco = cP[k] - (cP[k - 1] + cP[k + 1] + cP[k - LP] + cP[k + LP]) / 4, luz = Math.max(0.55, Math.min(1.25, 0.92 + hueco * 1.6)) * (0.72 + 0.28 * sm(0, 0.5, cP[k])); P.position.set([cX[k], cY[k], cZ[k]], o); P.normal.set([cN[k * 3], cN[k * 3 + 1], cN[k * 3 + 2]], o); P.tinte.fill(luz, o, o + 3); P.aux[o] = cH[k]; }      // aux.x: la altura de la arena, para que se le suba
      for (let j = 0; j < L; j++) for (let i = 0; i < L; i++) { const k = (j + 1) * LP + i + 1; if (Math.max(cY[k] - cH[k], cY[k + 1] - cH[k + 1], cY[k + LP] - cH[k + LP], cY[k + LP + 1] - cH[k + LP + 1]) < -0.115) continue; const a = j * LV + i; if (i + j & 1) idx.push(a, a + 1, a + LV, a + 1, a + LV + 1, a + LV); else idx.push(a, a + 1, a + LV + 1, a, a + LV + 1, a + LV); }
      c.piedra = P; c.idx = new Uint32Array(idx);
    }
    const tmp = {}, pon = (tipo, x, y, z, s, pega, col, rad, k = 0.72 + r() * 0.52) => { if (deBoca(x, z) < 1.5) return;   // pega: 0 parado, 1 perpendicular a la piedra
      nrm.set(nrm.x * pega, nrm.y * pega + (1 - pega), nrm.z * pega).normalize(); q.setFromUnitVectors(Y, nrm).multiply(qg.setFromAxisAngle(Y, r() * TAU));
      m4.compose(pos.set(x, y, z), q, esc.setScalar(s)); const t = 1 + (k - 1) * 0.35;      // la clara tira a crema, la oscura a malva
      (tmp[tipo] ||= []).push({ m: m4.elements.slice(), c: [col[0] * k * t, col[1] * k, col[2] * k / t, rad], rad }); c.n++;
    };
    // Corales, algas y pasto
    const listos = { roca: [], canto: [], arena: [], pasto: [] }, N = Math.round(CEL * CEL * DENS); let mejor = 0;
    for (let k = 0; k < N; k++) {
      r.en(ci, cj, k); const u = r(), v = r(), que = r(); toma(u, v); pos.y = Math.max(pos.y, aqui.h); const e = pos.x, n = -pos.z, hondo = -aqui.h; if (hondo < 1.4 || Math.hypot(e - COLECCION.e, n - COLECCION.n) < COLECCION.radio + 0.3) continue;
      const cual = aqui.p > 0.12 ? 'roca' : aqui.p > 0.01 ? 'canto' : 'arena'; if (k < 90 && cual !== 'roca' || aqui.p > 0.35 && listos.roca.length < 40) listos[cual].push([pos.x, pos.y, pos.z]); if (aqui.p > 0.08 && nrm.y < 0.8 && listos.canto.length < 40) listos.canto.push([pos.x, pos.y, pos.z]);
      let id = null, lado = 1 - sm(0.52, 0.80, nrm.y);
      if (aqui.p <= 0.01) {
        pos.y = aqui.h; nrm.set(0, 1, 0); const pr = pradera(e, n, aqui.h, 0), ro = pr > 0 ? 0 : cama(e, n, aqui.h, 0);
        if (pr > 0) { if (listos.pasto.length < 12) listos.pasto.push([pos.x, pos.y, pos.z]); if (que < pr * 0.8) id = 'pasto'; } else if (que < ro * 0.42) id = 'rodolito';
      }
      let s, w = 0;
      if (!id) {
        for (const x of ESPECIES) { const { e: y, i } = x; let p = aqui.p > 0.01 ? y.cima * (1 - lado) + y.costado * lado : y.arena; if (p) { if (y.hondo) p *= Math.max(0.12, 1 + y.hondo * 1.4 * (sm(3.5, 9, hondo) - 0.4)); p *= 0.22 + 1.9 * sm(0.42, 0.72, ruido(e * 0.085 + i * 17.3, n * 0.085 - i * 9.1)); } PESOS[i] = p; w += p; }      // cada especie hace su manchón
        if (aqui.p <= 0.01 ? que > 0.035 : que > 0.60 + 0.40 * sm(0.03, 0.35, aqui.p)) { if (aqui.p <= 0.01 && que > 0.975 && ruido(e * 0.12, n * 0.12 + 40) > 0.45) { s = entre(r, 0.3, 1.1); pon('piedra', e, aqui.h - 0.05 * s, -n, s, 0.6, [0.95, 0.95, 0.95], RADIO * (0.45 + 0.5 * r())); if (listos.canto.length < 40) listos.canto.push([e + 0.4 * s, aqui.h, -n]); } continue; }
        let x = r() * w; for (const y of ESPECIES) { x -= PESOS[y.i]; if (x <= 0) { id = y.id; break; } } if (!id) continue;
      }
      const f = CORALES[id], tonos = ESPECIES.find(x => x.id === id).tonos; s = f.esc[0] * 0.8 + (f.esc[1] - f.esc[0]) * Math.pow(r(), 1.8) * (hondo > 7 ? 1.25 : 1);          // muchos chicos, pocos grandes
      s = Math.min(s, (-pos.y - 0.55) / 0.75); if (s < 0.3) continue;
      const blando = id === 'abanico' || id === 'gorgonia' || id === 'muricea' || id === 'coralNegro' || id === 'sargazo' || id === 'pluma', tupido = 0.25 + 0.80 * Math.pow(r(), 1.15);
      pon(id, pos.x, pos.y - 0.02 * s, pos.z, s, id === 'copa' ? 1 : blando ? 0.35 + 0.4 * lado : 0.8, mezcla(tonos, r), RADIO * Math.min(1, tupido * (blando || s > 1.2 ? 1.25 : 1) * (id === 'pasto' || id === 'padina' ? 0.8 : id === 'rodolito' || id === 'copa' ? 0.6 : 1)));
      if (aqui.p > mejor) { mejor = aqui.p; c.burbuja = new THREE.Vector3(pos.x, pos.y + 0.1, pos.z); }
    }
    // Torres de piedra en lo hondo
    r.en(ci, cj, 'pinaculo'); if (r() < 0.5 && listos.roca.length > 6) { const [x, y, z] = listos.roca[0], h = altura(x, -z), s = Math.min(entre(r, 0.7, 1.35), (-h - 1.75) / ALTO_PINACULO); if (h < -5.5 && s > 0.55) { nrm.set(0, 1, 0); pon('pinaculo', x, h - 0.1, z, s, 0, [1, 1, 1], RADIO, 1); c.moles.push([x, z, 1.7 * s, h, ALTO_PINACULO * 0.95 * s]); } }
    if (col.x >= e0 && col.x < e0 + CEL && -col.z >= n0 && -col.z < n0 + CEL) { nrm.set(0, 1, 0); m4.makeTranslation(col.x, col.y, col.z); tmp.coleccion = [{ m: m4.elements.slice(), c: [1, 1, 1, RADIO], rad: RADIO }]; c.n += 60; }
    // Animales de fondo: cada especie se sortea por su nombre, así una fila nueva no mueve a las demás
    const vivo = conPiedra / (LP * LP), saca = l => l.length ? l[Math.floor(r() * l.length)] : null, hC = altura(c.e, c.nn);
    for (const id of FONDO_VIVO) {
      const f = INVERTEBRADOS[id]; r.en(ci, cj, id); if (r() > f.prob || vivo < 0.02 && f.donde !== 'pasto') continue;
      const n = cuantos(r, f.n), base = f.donde === 'agua' ? [c.e + entre(r, -6, 6), 0, -c.nn + entre(r, -6, 6)] : saca(listos[f.donde]); if (!base) continue;
      for (let k = 0; k < n; k++) { const l = f.donde === 'agua' || (k && r() < 0.6) ? [base[0] + entre(r, -1.1, 1.1), 0, base[2] + entre(r, -1.1, 1.1)] : k ? saca(listos[f.donde]) : base, u = (l[0] - e0) / CEL, v = (-l[2] - n0) / CEL; if (u < 0 || v < 0 || u > 1 || v > 1) continue; toma(u, v); const s = entre(r, f.esc[0], f.esc[1]);
        if (f.donde === 'agua') { nrm.set(entre(r, -0.3, 0.3), 1, entre(r, -0.3, 0.3)).normalize(); pon(id, pos.x, Math.max(aqui.h + 1, entre(r, -0.6, Math.max(-6, aqui.h * 0.6))), pos.z, s * 1.5, 1, [1, 1, 1], 26); } else pon(id, pos.x, (aqui.p > 0.01 ? pos.y : aqui.h) + 0.004 + (f.sube || 0), pos.z, s, aqui.p > 0.01 ? 1 : 0, [1, 1, 1], id === 'erizo' ? 24 : 17); }
    }
    for (const t in tmp) { const l = tmp[t].sort((a, b) => b.rad - a.rad), o = c.tipos[t] = { n: l.length, m: new Float32Array(l.length * 16), c: new Float32Array(l.length * 4) }; l.forEach((x, i) => { o.m.set(x.m, i * 16); o.c.set(x.c, i * 4); }); }
    // Peces: los que le tocan a este cuadro según la tabla
    const prof = -hC, sitio = { arrecife: vivo > 0.12 && prof > 1.6 && listos.roca, pared: vivo > 0.12 && prof > 6.5 && listos.roca, arena: vivo > 0.02 && listos.arena, somero: prof < 4.5 && prof > 1.5 && (listos.roca.length ? listos.roca : listos.arena), pasto: listos.pasto.length > 3 && listos.pasto, canto: vivo > 0.1 && listos.canto };
    for (const { id, k, v, e } of FAUNA) {
      r.en(ci, cj, id, k); if (r() > v.prob) continue; const l = sitio[v.donde]; if (!l || !l.length) continue;
      const [x, , z] = saca(l), n = cuantos(r, v.n), h = altura(x, -z), piso = suelo(x, z), radio = v.r ? entre(r, v.r[0], v.r[1]) : 0.6, cuerpo = e.talla[1] * (e.largo || 1), sube = v.sup ? -v.sup : piso + (v.alto ? entre(r, v.alto[0], v.alto[1]) : cuerpo * 0.1), techo = -0.25 - cuerpo * 0.18;
      if (h > -1.5) continue; c.bancos.push({ esp: id, modo: v.modo, x, y: Math.min(techo, sube), z, n, radio, alto: v.modo === 'abrigo' ? 0.6 : 0.9, vel: v.vel || 0.4, ancho: v.ancho, amp: v.amp ?? (v.modo === 'ronda' ? 0.1 : undefined), suelo, talla: 1 });
    }
    return c;
  }
  const lugarPara = c => { if (c.lugar >= 0 || !c.piedra) return; if (!libres.length) { let peor = null; for (const x of celdas.values()) if (x.lugar >= 0 && (!peor || x.d > peor.d)) peor = x; if (!peor || peor.d <= c.d) return; libres.push(peor.lugar); peor.lugar = -1; } c.lugar = libres.pop(); for (const n in aR) { const a = aR[n]; a.array.set(c.piedra[n], c.lugar * NV * a.itemSize); a.addUpdateRange(c.lugar * NV * a.itemSize, NV * a.itemSize); a.needsUpdate = true; } };

  // ── Repartir lo que se ve ──
  const ult = { x: 1e9, z: 1e9, fx: 0, fz: 1, dentro: false, faltan: false, prendido: true, picada: false, turno: 0 }, cerca = [], vista = [], f = new THREE.Vector3();
  function copia(im, dat, n) { const u = im.userData, k = Math.min(n, u.cap - u.n); if (k <= 0) return; im.instanceMatrix.array.set(k === dat.n ? dat.m : dat.m.subarray(0, k * 16), u.n * 16); im.geometry.attributes.iCol.array.set(k === dat.n ? dat.c : dat.c.subarray(0, k * 4), u.n * 4); u.n += k; }
  function copiaUna(im, dat, i) { const u = im.userData; if (u.n >= u.cap) return; const M = im.instanceMatrix.array, C = im.geometry.attributes.iCol.array, a = u.n * 16, b = i * 16, c = u.n * 4, d = i * 4; for (let k = 0; k < 16; k++) M[a + k] = dat.m[b + k]; for (let k = 0; k < 4; k++) C[c + k] = dat.c[d + k]; u.n++; }
  /** Con la cámara movida o volteada, vuelve a repartir. Devuelve los cuadros a la vista, o null si no hizo falta. */
  function refresca(cam, forzar = false) {
    const p = cam.position, dentro = p.y < 0.4, alcance = dentro ? RADIO : 24;      // desde afuera el agua sólo deja ver el fondo de la orilla
    if (p.y > 9) { if (ult.prendido) { grupo.visible = ult.prendido = false; vista.length = 0; return vista; } return null; }
    cam.getWorldDirection(f); const picada = Math.abs(f.y) > 0.72, lf = Math.hypot(f.x, f.z) || 1, fx = f.x / lf, fz = f.z / lf, movio = Math.hypot(p.x - ult.x, p.z - ult.z);
    if (!forzar && ult.prendido && !ult.faltan && dentro === ult.dentro && movio < 3 && picada === ult.picada && (picada || fx * ult.fx + fz * ult.fz > 0.978)) return null;
    // Sembrar lo que falte, poquito por cuadro para no congelar la imagen
    const alc = RADIO + CEL * 0.71; let hoy = forzar ? 1e9 : 1; ult.faltan = false; cerca.length = 0;
    for (let ci = Math.floor((p.x - alc + DESF) / CEL); ci <= Math.floor((p.x + alc + DESF) / CEL); ci++) for (let cj = Math.floor((-p.z - alc + DESF) / CEL); cj <= Math.floor((-p.z + alc + DESF) / CEL); cj++) {
      const d = Math.hypot(ci * CEL - DESF + CEL / 2 - p.x, cj * CEL - DESF + CEL / 2 + p.z); if (d > alc) continue; let c = celdas.get(ci * 8192 + cj);
      if (!c) { if (hoy-- <= 0) { ult.faltan = true; continue; } c = celda(ci, cj); } c.d = d; if (c.n || c.piedra || c.bancos.length) cerca.push(c);
    }
    if (ult.faltan && ult.prendido && ++ult.turno & 7) return null;                            // mientras se siembra, se reparte de vez en cuando
    ult.x = p.x; ult.z = p.z; ult.fx = fx; ult.fz = fz; ult.dentro = dentro; ult.picada = picada; if (!ult.prendido) grupo.visible = ult.prendido = true;
    cerca.sort((a, b) => a.d - b.d); vista.length = 0;
    const medio = Math.atan(Math.tan(cam.fov * Math.PI / 360) * cam.aspect) / (picada ? 0.3 : 1) + 0.24 + Math.abs(f.y) * 0.5;
    for (const c of cerca) { if (c.d > alcance + CEL * 0.71) continue; if (c.d > 15) { const a = Math.acos(Math.max(-1, Math.min(1, ((c.e - p.x) * fx + (-c.nn - p.z) * fz) / c.d))); if (a > medio + Math.asin(Math.min(1, 14.4 / c.d))) continue; } vista.push(c); }
    for (const k in mallas) mallas[k].userData.n = 0;
    let ni = 0; const I = gR.index.array;
    for (const c of vista) {
      if (c.piedra) { lugarPara(c); if (c.lugar >= 0) { const b = c.lugar * NV; for (let i = 0; i < c.idx.length; i++) I[ni + i] = c.idx[i] + b; ni += c.idx.length; } }
      const min = Math.max(0, c.d - CEL * 0.71);
      for (const t in c.tipos) {
        const dat = c.tipos[t], im = mallas[t], l = mallas[t + '_l'], md = mallas[t + '_m']; let n = dat.n; while (n > 0 && dat.c[n * 4 - 1] < min) n--;      // van ordenadas: las que sólo se ven de cerca, al final
        if (!l) { copia(im, dat, n); continue; }
        const corte = t === 'pinaculo' ? CERCA * 2 : t === 'coleccion' ? CERCA * 3.5 : CERCA, medio = Math.max(13, CERCA * 2.4); if (min > (md ? medio : corte)) { copia(l, dat, n); continue; }
        for (let i = 0; i < n; i++) { const d = Math.hypot(dat.m[i * 16 + 12] - p.x, dat.m[i * 16 + 13] - p.y, dat.m[i * 16 + 14] - p.z); copiaUna(d < corte && im.userData.n < im.userData.cap ? im : md && d < medio && md.userData.n < md.userData.cap ? md : l, dat, i); }
      }
    }
    for (const k in mallas) { const im = mallas[k], u = im.userData, C = im.geometry.attributes.iCol; im.count = u.n; im.visible = u.n > 0; if (!u.n) continue; u.tm.count = u.n * 16; u.tc.count = u.n * 4; im.instanceMatrix.updateRanges.length = C.updateRanges.length = 0; im.instanceMatrix.updateRanges.push(u.tm); C.updateRanges.push(u.tc); im.instanceMatrix.needsUpdate = C.needsUpdate = true; }
    gR.setDrawRange(0, ni); mRoca.visible = ni > 0; if (ni) { tramoI.count = ni; gR.index.updateRanges.length = 0; gR.index.updateRanges.push(tramoI); gR.index.needsUpdate = true; }
    if (celdas.size > 1500) for (const [k, c] of celdas) if (Math.hypot(c.e - p.x, c.nn + p.z) > 260) { if (c.lugar >= 0) libres.push(c.lugar); celdas.delete(k); }
    return vista;
  }

  /** Piso para el nadador: la piedra y las torres no se atraviesan, se pasa por encima o por el canal. */
  function piso(x, z, y, h) {
    if (h > -1.75) return undefined;
    let alto = h + roca(x, -z, h); const c = celdas.get(Math.floor((x + DESF) / CEL) * 8192 + Math.floor((-z + DESF) / CEL));
    if (c) for (const m of c.moles) { const d2 = ((x - m[0]) ** 2 + (z - m[1]) ** 2) / (m[2] * m[2]); if (d2 < 1) alto = Math.max(alto, m[3] + m[4] * Math.pow(1 - d2, 0.6)); }
    return alto > h ? alto : undefined;
  }
  return { refresca, piso, mallas, relieve: mRoca, grupo, celdas, coleccion: col, desmonta() { atlas.dispose(); } };
}
export { _RLR };
