// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de playa: el acomodo de un club de playa de lujo, con aire entre las piezas.
//   · Playa principal: al frente, una fila de palapas con dos camastros, toalla enrollada, mesita y linterna;
//     atrás, camas balinesas con cortinas alternadas con sombrillas. El paso del club al mar queda libre.
//   · Dos zonas de fogata para la tarde (sillones bajos, pufs y antorchas) a los lados del club.
//   · Playas de las villas: palapas espaciadas y, de vez en cuando, una cama balinesa.
// Palapa, sombrilla y camastro son modelos (palapa.glb, sombrilla.glb, camastro.glb); lo demás se arma aquí con
// los materiales del proyecto y se junta en una malla por material.
// Para otras capas: `asientos` (camas y fogatas; los camastros traen su propia ancla), `despejes` (no sembrar ahí) y `luminarias`
// (velas con capelo, antorchas con sombrerete y fogatas: las dibuja y enciende luz/capa_luminarias.js).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { altura, pol } from '../nucleo/datos.js';
import { siembra, matrizDe } from '../nucleo/modelos.js';
import { material } from '../materiales/materiales.js';

/** Radio donde la tierra toca el mar en la dirección θ. */
function costa(theta) {
  for (let r = 1900; r > 900; r -= 2) { const [e, n] = pol(theta, r); if (altura(e, n) > 0) return r; }
  return 1500;
}

/** Mobiliario hecho con código: junta primitivas por material y entrega una malla por material. */
class Obra {
  constructor() { this.porMat = new Map(); this.m = new THREE.Matrix4(); this._l = new THREE.Matrix4(); this._q = new THREE.Quaternion(); this._e = new THREE.Euler(); this.mira = 0; }
  /** Marco de un sitio: posición de mapa, altura y hacia dónde mira (grados); el frente del mueble es −Z. */
  marco(e, n, h, mira = 0) { this.m.compose(new THREE.Vector3(e, h, -n), this._q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), -mira * Math.PI / 180), new THREE.Vector3(1, 1, 1)); this.mira = mira; return this; }
  con(x, z, giro, f) { const g = this.m.clone(), mi = this.mira; this.m.multiply(this._l.compose(new THREE.Vector3(x, 0, z), this._q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), -giro * Math.PI / 180), new THREE.Vector3(1, 1, 1))); this.mira = mi + giro; f(); this.m = g; this.mira = mi; }
  pon(mat, geo, x, y, z, rx = 0, ry = 0, rz = 0, uv = 1) {
    const u = geo.getAttribute('uv'); if (uv !== 1) for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * uv, u.getY(i) * uv);
    geo.applyMatrix4(this._l.compose(new THREE.Vector3(x, y, z), this._q.setFromEuler(this._e.set(rx, ry, rz, 'YXZ')), new THREE.Vector3(1, 1, 1))).applyMatrix4(this.m);
    if (!this.porMat.has(mat)) this.porMat.set(mat, []);
    this.porMat.get(mat).push(geo);
    return geo;
  }
  caja(mat, x, y, z, sx, sy, sz, ry = 0, rx = 0, rz = 0) { return this.pon(mat, new THREE.BoxGeometry(sx, sy, sz), x, y, z, rx, ry, rz, Math.max(sx, sy, sz)); }
  cil(mat, x, y, z, r1, r2, h, seg = 12, rx = 0, ry = 0, rz = 0) { return this.pon(mat, new THREE.CylinderGeometry(r1, r2, h, seg), x, y, z, rx, ry, rz, Math.max(2 * r2, h)); }
  plano(mat, x, y, z, w, h, ry = 0) { return this.pon(mat, new THREE.PlaneGeometry(w, h), x, y, z, 0, ry, 0); }
  punto(x, y, z) { return new THREE.Vector3(x, y, z).applyMatrix4(this.m); }
  mallas(grupo, sombra) {
    for (const [mat, geos] of this.porMat) {
      const g = mergeGeometries(geos, false); geos.forEach(x => x.dispose());
      const malla = new THREE.Mesh(g, material(mat));
      malla.castShadow = sombra.test(mat); malla.receiveShadow = true; malla.name = 'playa:' + mat;
      grupo.add(malla);
    }
  }
}


export async function monta(mundo) {
  const conjuntos = [], palapas = [], camastros = [], sombrillas = [], asientos = [], despejes = [], luminarias = [], fogatas = [];
  const obra = new Obra();
  let azar = 1234567; const r = () => { azar = (azar * 1664525 + 1013904223) >>> 0; return azar / 4294967296; };
  let nGrupo = 0, nBalinesas = 0, rueda = null;                             // `rueda`: de cuál fogata es el asiento que se está poniendo
  const asiento = (x, y, z, giro, tipo) => asientos.push({ pos: obra.punto(x, y, z), rumbo: ((obra.mira + giro) % 360 + 360) % 360, tipo, grupo: 'p' + nGrupo, fogata: rueda });
  const TOALLAS = ['tela_blanca', 'tela_blanca', 'tela_turquesa', 'tela_blanca', 'tela_coral', 'tela_arena'];
  const lumbre = (tipo, x, y, z) => { const p = obra.punto(x, y, z); luminarias.push({ tipo, x: p.x, y: p.y, z: p.z, giro: p.x * 3, piso: obra.punto(x, 0, z).y, zona: tipo === 'capelo' ? 'playa:' + (Math.abs(p.x) < 700 && p.z > 0 ? 'club' : p.x < 0 ? 'poniente' : 'oriente') : 'playa:fogatas' }); }, linterna = (x, y, z) => lumbre('capelo', x, y, z);

  /** Palapa (o sombrilla) con dos camastros que miran al mar, toalla enrollada en cada uno, mesa alrededor del poste y linterna. */
  function sombra(e, n, th, tipo) {
    const h = altura(e, n);
    (tipo === 'sombrilla' ? sombrillas : palapas).push(matrizDe(e, n, h, 0));
    obra.marco(e, n, h, th + 180);
    for (const lado of [-1, 1]) {
      const t = (th + 90) * Math.PI / 180, ce = e + Math.sin(t) * lado * 1.15, cn = n + Math.cos(t) * lado * 1.15, ch = altura(ce, cn);
      camastros.push(matrizDe(ce, cn, ch, th + 180));
      const k = palapas.length * 2 + sombrillas.length + (lado > 0 ? 1 : 0), th0 = th * Math.PI / 180;
      if (k % 3 === 0) conjuntos.push({ id: 'villa_camastro', var: 'ABC'[(k / 3) % 3], pos: new THREE.Vector3(ce + Math.sin(th0) * 0.72, ch + 0.44, -(cn + Math.cos(th0) * 0.72)), rumbo: th + 180 });   // alguien lo está usando: libro, lentes, toalla
      else obra.cil(TOALLAS[(palapas.length + sombrillas.length + (lado > 0 ? 3 : 0)) % TOALLAS.length], -lado * 1.15, ch - h + 0.42, 0.62, 0.075, 0.075, 0.44, 9, 0, 0, Math.PI / 2);
    }
    obra.cil('teca', 0, 0.5, 0, 0.36, 0.36, 0.035, 16);                    // mesa redonda abrazada al poste
    obra.cil('teca', 0, 0.25, 0, 0.09, 0.11, 0.5, 8);
    if ((palapas.length + sombrillas.length) % 2 === 0) linterna(0.2, 0.52, 0.12);
    else conjuntos.push({ id: 'resort_mesita_palapa', pos: new THREE.Vector3(e, h + 0.518, -n), rumbo: th + 180 });
    despejes.push({ e, n, r: 3.2 });
  }

  /** Cama balinesa: tarima de teca, colchón blanco, dosel de lino y cortinas recogidas en los postes. */
  function balinesa(e, n, th) {
    let h = altura(e, n); for (let a = 0; a < 4; a++) h = Math.max(h, altura(e + Math.cos(a * 1.571) * 1.3, n + Math.sin(a * 1.571) * 1.3));
    obra.marco(e, n, h, th + 180);                                          // la cabecera queda tierra adentro; los pies, al mar
    nGrupo++; nBalinesas++;
    obra.caja('teca', 0, 0.27, 0, 2.3, 0.14, 2.3); obra.caja('teca', 0, 0.1, 0, 1.9, 0.26, 1.9);
    obra.caja('tela_blanca', 0, 0.45, 0, 2.1, 0.22, 2.1);
    for (const a of [-1, 1]) for (const b of [-1, 1]) {
      obra.caja('teca', a * 1.08, 1.3, b * 1.08, 0.1, 2.2, 0.1);
      obra.cil('tela_blanca', a * 0.99, 1.92, b * 0.99, 0.2, 0.075, 0.8, 8);   // cortina recogida: cae del dosel, se ciñe en el lazo y se abre
      obra.cil('tela_blanca', a * 0.99, 0.98, b * 0.99, 0.075, 0.17, 1.08, 8);
      obra.cil('lino', a * 0.99, 1.52, b * 0.99, 0.09, 0.09, 0.06, 8);
    }
    for (const a of [-1, 1]) { obra.caja('teca', a * 1.08, 2.36, 0, 0.09, 0.1, 2.26); obra.caja('teca', 0, 2.36, a * 1.08, 2.26, 0.1, 0.09); }
    obra.caja('lino', 0, 2.43, 0, 2.5, 0.035, 2.5);                         // dosel
    for (const a of [-1, 1]) obra.caja('lino', 0, 2.3, a * 1.25, 2.5, 0.24, 0.02);   // cenefa al frente y atrás
    for (const a of [-1, 1]) { obra.caja('tela_blanca', a * 0.5, 0.63, -0.78, 0.62, 0.16, 0.36, 0, 0.35); asiento(a * 0.5, 0.58, 0.05, 0, 'balinesa'); }
    obra.caja(nBalinesas % 2 ? 'tela_turquesa' : 'tela_coral', 0.52, 0.66, -0.55, 0.4, 0.12, 0.3, 0.3, 0.3);
    obra.caja('tela_arena', -0.4, 0.66, -0.5, 0.36, 0.12, 0.3, -0.4, 0.3);
    obra.cil(TOALLAS[nBalinesas % TOALLAS.length], 0.6, 0.63, 0.8, 0.075, 0.075, 0.44, 9, 0, 0, Math.PI / 2);
    obra.cil('teca', 1.65, 0.22, 0.4, 0.26, 0.2, 0.44, 12); linterna(1.65, 0.44, 0.4);
    despejes.push({ e, n, r: 3.4 });
  }

  /** Fogata con su rueda: piedras, leños y llama; alrededor, sillones bajos y pufs; antorchas en el contorno. */
  function fogata(e, n, th, estilo) {
    const h = altura(e, n) + 0.02;
    obra.marco(e, n, h, th + 180);
    nGrupo++; rueda = estilo;
    for (let k = 0; k < 11; k++) { const a = k / 11 * 6.283; obra.cil('piedra_volcanica', Math.cos(a) * 0.66, 0.09, Math.sin(a) * 0.66, 0.15 + r() * 0.05, 0.19, 0.2 + r() * 0.08, 6, 0, r() * 3); }
    for (let k = 0; k < 4; k++) obra.cil('madera_oscura', 0, 0.16 + k * 0.03, 0, 0.055, 0.065, 0.95, 7, Math.PI / 2 - 0.35, k * 0.8);
    for (let k = 0; k < 3; k++) obra.plano('luz_fuego', 0, 0.62, 0, 0.85, 1.05, k * 1.047);
    fogatas.push(obra.punto(0, 0.5, 0)); lumbre('fogata', 0, 0, 0);
    const telas = ['tela_blanca', 'tela_arena', 'tela_turquesa', 'tela_coral'];
    const sillon = (a, k) => obra.con(Math.sin(a * Math.PI / 180) * 2.7, -Math.cos(a * Math.PI / 180) * 2.7, a + 180, () => {   // sillón bajo de teca, mira al fuego
      obra.caja('teca', 0, 0.2, 0, 0.86, 0.06, 0.84);
      for (const s of [-1, 1]) { for (const b of [-1, 1]) obra.caja('teca', s * 0.39, 0.085, b * 0.38, 0.06, 0.17, 0.06); obra.caja('teca', s * 0.4, 0.47, 0.02, 0.055, 0.05, 0.8); obra.caja('teca', s * 0.4, 0.34, -0.35, 0.055, 0.26, 0.055); }
      for (let q = -2; q <= 2; q++) obra.caja('teca', q * 0.17, 0.47, 0.4, 0.09, 0.5, 0.03, 0, -0.16);
      obra.caja('tela_blanca', 0, 0.31, -0.03, 0.7, 0.14, 0.7); obra.caja('tela_blanca', 0, 0.56, 0.28, 0.68, 0.36, 0.14, 0, -0.2);
      obra.caja(telas[k % 4], 0.14, 0.5, 0.15, 0.32, 0.28, 0.1, 0.3, -0.3);
      asiento(0, 0.4, -0.06, 0, 'sillon');
    });
    const puf = (a, k) => obra.con(Math.sin(a * Math.PI / 180) * 2.45, -Math.cos(a * Math.PI / 180) * 2.45, a + 180, () => { obra.cil(telas[k % 4], 0, 0.2, 0, 0.36, 0.4, 0.4, 14); asiento(0, 0.42, 0, 0, 'cojin'); });
    if (estilo === 0) { [150, 210, 90, 270].forEach(sillon); [30, 330, 0].forEach((a, k) => puf(a, k + 1)); }
    else { [120, 180, 240].forEach(sillon); [60, 300, 20, 340].forEach((a, k) => puf(a, k + 2)); }
    for (const a of [45, 135, 225, 315]) {                                  // antorchas
      const x = Math.sin(a * Math.PI / 180) * 4.4, z = -Math.cos(a * Math.PI / 180) * 4.4;
      obra.cil('madera_oscura', x, 0.85, z, 0.025, 0.035, 1.9, 6); obra.cil('negro', x, 1.78, z, 0.07, 0.04, 0.14, 8);
      for (let k = 0; k < 2; k++) obra.plano('luz_fuego', x, 2.0, z, 0.26, 0.36, k * 1.571);
      lumbre('antorcha', x, 1.84, z);
    }
    despejes.push({ e, n, r: 6 }); rueda = null;
  }

  // ── Playa principal (frente al hotel): dos filas con aire, el paso del club libre y dos fogatas ──
  const FOGATAS = [166.4, 193.6];
  for (let th = 153.4, k = 0; th <= 206.8; th += 0.8, k++) {
    if (Math.abs(th - 180) < 2.3) continue;                                 // corredor del club de playa al mar
    const rc = costa(th);
    { const [e, n] = pol(th, rc - 12.5), h = altura(e, n); if (h > 0.7 && h < 3.4) sombra(e, n, th, 'palapa'); }
    if (FOGATAS.some(f => Math.abs(th + 0.4 - f) < 1.5)) continue;
    { const [e, n] = pol(th + 0.4, rc - 23.5), h = altura(e, n); if (h > 0.9 && h < 3.8) { if (k % 3 === 1) balinesa(e, n, th + 0.4); else sombra(e, n, th + 0.4, 'sombrilla'); } }
  }
  FOGATAS.forEach((th, k) => { const [e, n] = pol(th, costa(th) - 24); if (altura(e, n) > 0.9) fogata(e, n, th, k); });

  // ── Playas de las villas: una palapa cada tanto y, de vez en cuando, una cama balinesa ──────
  const tramo = (a0, a1, paso) => {
    for (let th = a0, k = 0; th <= a1; th += paso, k++) {
      const [e, n] = pol(th, costa(th) - 13), h = altura(e, n);
      if (h < 0.7 || h > 3.2) continue;
      if (k % 5 === 2) balinesa(e, n, th); else sombra(e, n, th, 'palapa');
    }
  };
  tramo(266, 314, 1.5);              // villas del poniente
  tramo(62, 88, 1.6);                // villas del oriente
  tramo(106, 124, 1.6);              // villas del sureste

  // ── La tarde en la arena: toallas tendidas, castillos, palas y tablas (fábrica de objetos) ──
  const enArena = (id, th, atras, giro = 0, v) => {
    const [e, n] = pol(th, costa(th) - atras), h = altura(e, n);
    if (h > 0.45 && h < 3.6) { conjuntos.push({ id, var: v, pos: new THREE.Vector3(e, h, -n), rumbo: th + giro }); despejes.push({ e, n, r: 1.6 }); }
  };
  for (let th = 155.2, k = 0; th <= 206; th += 2.4, k++) if (Math.abs(th - 180) > 2.6) enArena('resort_playa_juego', th, 7.4 - (k % 3) * 0.7, (k * 37) % 30 - 15, 'BACBCA'[k % 6]);
  enArena('resort_playa_tablas', 177.0, 29, 0); enArena('resort_playa_tablas', 183.4, 29, 0);
  enArena('resort_playa_bandera', 178.6, 17); enArena('resort_playa_bandera', 181.4, 17);

  await Promise.all([
    siembra(mundo, 'palapa', palapas, { choca: false }),
    siembra(mundo, 'sombrilla', sombrillas, { choca: false }),
    siembra(mundo, 'camastro', camastros, { choca: false }),
  ]);

  const grupo = new THREE.Group(); grupo.name = 'playa';
  obra.mallas(grupo, /^(teca|lino|tela_blanca|piedra)/);
  mundo.escena.add(grupo);

  for (const a of asientos) {
    const rec = a.tipo === 'balinesa';
    mundo.interacciones.push({ pos: a.pos, radio: 1.6, texto: rec ? 'Recostarse' : 'Sentarse', accion: () => mundo.capas.yo?.sienta(a.pos, a.rumbo, rec ? 1 : 0) });
  }
  console.info(`[playa] ${palapas.length} palapas, ${sombrillas.length} sombrillas, ${camastros.length} camastros, ${nBalinesas} camas balinesas, ${FOGATAS.length} fogatas · ${asientos.length} asientos propios`);

  return {
    palapas: palapas.length, sombrillas: sombrillas.length, camastros: camastros.length, balinesas: nBalinesas, asientos, despejes, conjuntos, fogatas, luminarias,
  };
}
