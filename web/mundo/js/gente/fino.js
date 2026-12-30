// RLR · Isla La Encantada — Ricardo López Reyero
// El cuerpo completo: lo que traen de más las personas hechas en el Avatar (82 huesos y 52 gestos; formato en docs/14, sección 1).
// Los 22 huesos de siempre los mueven los clips, las poses y los gestos, igual que en todos. Aquí se mueve lo demás, sólo de cerca:
//   · dedos: cada mano toma la forma de lo que hace (celular, copa, puño, señalar) y suelta nunca está quieta
//   · torsión: al voltear la mano gira el antebrazo entero, no sólo la muñeca; columna y cuello se doblan repartidos
//   · cara: los ojos giran con su hueso, la mandíbula abre y al hablar los labios forman sílabas
// Para una mano nueva: un renglón en MANOS y otro en CUANDO o EN_MANO.   Se revisa con: node herramientas/pruebas/gestos.cjs <carpeta> <gesto>
import * as THREE from 'three';

const _RLR = 'Ricardo López Reyero', G = Math.PI / 180;
// Por dedo (índice, medio, anular, meñique): nudillo, medio, punta y abrir. Pulgar: cruzar, base, nudillo, punta. Al final, cuánto se ahueca la palma. En grados.
const MANOS = {
  suelta: [16, 20, 9, -4, 21, 24, 11, 0, 26, 28, 13, -4, 30, 30, 14, -7, 4, 6, 10, 12, 4],
  relajada: [10, 14, 6, 0, 14, 17, 8, 0, 18, 20, 9, 0, 20, 21, 10, 0, 6, 2, 6, 8, 3],
  abierta: [-3, 2, 1, 10, -3, 2, 1, 0, -2, 3, 1, 8, 0, 3, 1, 14, 30, -8, 0, 0, 0],
  plana: [0, 3, 1, -2, 0, 3, 1, 0, 0, 3, 1, -2, 0, 3, 1, -3, 4, 4, 2, 2, 0],
  puno: [82, 98, 58, -3, 86, 99, 60, 0, 88, 98, 60, -3, 88, 94, 58, -5, -2, 22, 44, 58, 12],
  senala: [0, 4, 2, 0, 84, 98, 58, 0, 88, 98, 60, -3, 88, 94, 58, -5, -2, 22, 44, 55, 10],
  pulgar_arriba: [82, 98, 58, -3, 86, 99, 60, 0, 88, 98, 60, -3, 88, 94, 58, -5, 34, -16, -4, -10, 8],
  paz: [0, 3, 1, 10, 0, 3, 1, 0, 82, 95, 58, -3, 84, 92, 56, -4, -2, 22, 44, 50, 10],
  pellizco: [46, 46, 22, 0, 30, 32, 15, 0, 24, 28, 13, -2, 20, 24, 12, -2, 8, 18, 22, 24, 10],
  vaso: [34, 42, 22, 4, 38, 44, 24, 0, 41, 45, 24, 0, 42, 42, 22, 2, 26, 8, 12, 24, 8],
  copa: [46, 48, 24, 2, 50, 52, 26, 0, 58, 60, 30, -2, 58, 58, 28, -2, 14, 16, 20, 26, 10],
  taza: [62, 78, 36, 0, 66, 70, 34, 0, 70, 66, 32, -2, 70, 64, 30, -3, 10, 18, 24, 34, 10],
  tenedor: [44, 54, 20, 0, 60, 66, 34, 0, 70, 74, 40, -3, 72, 74, 40, -4, 10, 16, 24, 20, 12],
  cuchillo: [22, 34, 12, 0, 68, 74, 40, 0, 74, 80, 44, -3, 76, 78, 42, -4, 10, 16, 24, 22, 12],
  celular: [24, 34, 20, 2, 30, 38, 22, 0, 34, 40, 24, -1, 36, 42, 24, -1, 28, 10, 14, 16, 8],
  cuerda: [74, 86, 46, -2, 78, 88, 48, 0, 80, 88, 48, -2, 80, 84, 46, -3, 8, 18, 30, 40, 10],
  volante: [60, 66, 34, 0, 63, 68, 36, 0, 65, 70, 36, -1, 65, 68, 34, -2, 24, 6, 8, 18, 6],
  libro: [20, 26, 14, 4, 24, 28, 16, 0, 26, 30, 16, 2, 28, 30, 16, 4, 22, 14, 8, 10, 6],
  pluma: [44, 46, 18, 0, 54, 58, 28, 0, 66, 70, 36, -3, 70, 72, 38, -4, 10, 18, 24, 18, 12],
  caricia: [8, 14, 8, 0, 12, 16, 9, 0, 16, 19, 10, 0, 20, 20, 10, 0, 12, 4, 8, 10, 6],
  cachete: [12, 18, 10, 0, 14, 20, 10, 0, 18, 22, 11, -1, 20, 24, 12, -1, 18, 4, 8, 8, 8],
  apoyada: [-6, 4, 2, 8, -6, 4, 2, 0, -6, 4, 2, 6, -5, 5, 2, 10, 32, -4, 2, 2, 0],
  cuenco: [24, 24, 12, -3, 24, 24, 12, 0, 26, 24, 12, -3, 28, 24, 12, -5, 2, 14, 12, 10, 18],
  nadar: [4, 6, 3, -1, 4, 6, 3, 0, 5, 6, 3, -1, 6, 6, 3, -2, 2, 6, 4, 4, 6],
  mano_ajena: [38, 44, 20, 0, 42, 46, 22, 0, 44, 46, 22, -1, 46, 46, 22, -2, 18, 10, 16, 20, 10],
  remo: [62, 68, 34, 0, 65, 70, 36, 0, 67, 71, 36, -1, 68, 70, 36, -2, 16, 16, 20, 30, 6],
};
const EN_MANO = { celular: 'celular', camara: 'celular', copa: 'copa', coctel: 'copa', botella: 'vaso', coctelera: 'vaso', taza: 'taza', tenedor: 'tenedor', pincel: 'pluma', cuchillo: 'cuchillo', tijeras: 'cuchillo', libro: 'libro', cartas: 'libro', charola: 'plana', tabla: 'libro', binoculares: 'vaso', radio: 'vaso', trapo: 'cuenco', toallas: 'cuenco' };   // cualquier otra cosa se agarra con el puño
const CUANDO = { senala_alla: 'senala', senala_atras: 'senala', senala_cielo: 'senala', tu: 'senala', idea: 'senala', shh: 'senala', enumera: 'senala', toca_placa: 'senala', pulgar_arriba: 'pulgar_arriba', victoria: 'paz', choca_puno: 'puno', celebra: 'puno', poquito: 'pellizco', beso_chef: 'pellizco', recalca: 'pellizco', explica: 'abierta', explica_ambas: 'abierta', palmas_arriba: 'abierta', no_se: 'abierta', saluda: 'abierta', saluda_lejos: 'abierta', saluda_dos: 'abierta', alto_ahi: 'abierta', para_nada: 'abierta', asi_de_grande: 'abierta', aplaude: 'plana', namaste: 'plana', saludo_militar: 'plana', mano_pecho: 'plana', mano_corazon: 'plana', promesa: 'plana', se_tapa_sol: 'plana', yoga_montana: 'plana', yoga_arbol: 'plana', yoga_guerrero: 'plana', da_la_mano: 'mano_ajena', de_la_mano: 'mano_ajena', piensa: 'cachete', apoya_barba: 'cachete', manos_cara: 'cachete', brazos_cruzados: 'relajada', codos_mesa: 'relajada', canta: 'puno', rema: 'puno', jala_cabo: 'puno', tamborilea: 'relajada' };
// Lo que hace la boca con cada grupo de letras
const BOCA = {
  silencio: {  },
  PBM: { MouthClose: 0.0, MouthPressLeft: 0.55, MouthPressRight: 0.51, MouthRollLower: 0.35, MouthRollUpper: 0.3 },
  FV: { MouthRollLower: 0.62, MouthUpperUpLeft: 0.22, MouthUpperUpRight: 0.2, JawOpen: 0.05 },
  TD: { JawOpen: 0.12, MouthUpperUpLeft: 0.12, MouthUpperUpRight: 0.11, MouthLowerDownLeft: 0.2, MouthLowerDownRight: 0.18, MouthStretchLeft: 0.08, MouthStretchRight: 0.07 },
  SZ: { JawOpen: 0.05, MouthStretchLeft: 0.28, MouthStretchRight: 0.26, MouthLowerDownLeft: 0.28, MouthLowerDownRight: 0.26, MouthUpperUpLeft: 0.16, MouthUpperUpRight: 0.15 },
  CH: { JawOpen: 0.07, MouthFunnel: 0.34, MouthPucker: 0.25 },
  KG: { JawOpen: 0.2, MouthLowerDownLeft: 0.12, MouthLowerDownRight: 0.11, MouthUpperUpLeft: 0.08, MouthUpperUpRight: 0.07 },
  LNR: { JawOpen: 0.17, MouthLowerDownLeft: 0.14, MouthLowerDownRight: 0.13, MouthUpperUpLeft: 0.12, MouthUpperUpRight: 0.11, MouthStretchLeft: 0.05, MouthStretchRight: 0.05 },
  A: { JawOpen: 0.46, MouthLowerDownLeft: 0.14, MouthLowerDownRight: 0.13, MouthUpperUpLeft: 0.08, MouthUpperUpRight: 0.07 },
  E: { JawOpen: 0.25, MouthStretchLeft: 0.24, MouthStretchRight: 0.22, MouthSmileLeft: 0.16, MouthSmileRight: 0.15, MouthLowerDownLeft: 0.15, MouthLowerDownRight: 0.14, MouthUpperUpLeft: 0.08, MouthUpperUpRight: 0.07 },
  I: { JawOpen: 0.12, MouthSmileLeft: 0.34, MouthSmileRight: 0.31, MouthStretchLeft: 0.2, MouthStretchRight: 0.18, MouthLowerDownLeft: 0.12, MouthLowerDownRight: 0.11, MouthUpperUpLeft: 0.1, MouthUpperUpRight: 0.09 },
  O: { JawOpen: 0.26, MouthFunnel: 0.3, MouthPucker: 0.4 },
  U: { JawOpen: 0.08, MouthPucker: 0.7, MouthFunnel: 0.1 },
};
const VOCAL = ['A', 'E', 'O', 'A', 'E', 'I', 'O', 'U'], CONSONANTE = ['PBM', 'LNR', 'TD', 'SZ', 'LNR', 'KG', 'LNR', 'CH', 'TD', 'FV', 'SZ', 'PBM'];
// Los seis gestos de la isla, dichos con los 52
const SEIS = {
  parpadeo: { EyeBlinkLeft: 1, EyeBlinkRight: 1 }, cejas: { BrowInnerUp: 0.7, BrowOuterUpLeft: 0.8, BrowOuterUpRight: 0.74 }, boca: { JawOpen: 0.8, MouthFunnel: 0.12, MouthLowerDownLeft: 0.12, MouthLowerDownRight: 0.12 },
  sonrisa: { MouthSmileLeft: 0.85, MouthSmileRight: 0.79, CheekSquintLeft: 0.4, CheekSquintRight: 0.36, EyeSquintLeft: 0.22, EyeSquintRight: 0.2, MouthDimpleLeft: 0.2, MouthDimpleRight: 0.24, MouthUpperUpLeft: 0.08, MouthUpperUpRight: 0.07 },
};
const DEDOS = ['indice', 'medio', 'anular', 'menique'], AHUECA = [0.25, 0.2, 0.7, 1], TUERCE = [['brazo', 'antebrazo', 0], ['muslo', 'pierna', 0], ['antebrazo', 'mano', 1], ['pierna', 'pie', 1]], REPARTE = [['columna_a', 'columna'], ['columna_b', 'columna2'], ['cuello_b', 'cabeza']];
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _r = new THREE.Quaternion(), _v = new THREE.Vector3(), _u = new THREE.Vector3(1, 1, 1), _X = new THREE.Vector3(1, 0, 0), _Y = new THREE.Vector3(0, 1, 0);
const V = () => new THREE.Vector3(), cruz = (a, b) => V().crossVectors(a, b);

/** ¿Este esqueleto trae el cuerpo completo? */
export const esFino = sk => sk.bones.some(b => b.name === 'indice1_i');

/** Una vez por persona: mide su mano en reposo y anota qué hueso mueve a cuál. */
export function dotaFino(sk) {
  const B = Object.fromEntries(sk.bones.map((b, i) => [b.name, { b, i }])), rep = {};
  const enReposo = (n, p) => {                                                             // giro y lugar de reposo de n, vistos desde su padre p
    _m.copy(sk.boneInverses[B[n].i]).invert().premultiply(sk.boneInverses[B[p].i]); const q = new THREE.Quaternion(), l = V(); _m.decompose(l, q, _u.set(1, 1, 1)); return rep[n] = { b: B[n].b, q, l };
  };
  const f = { tuerce: [], reparte: [], manos: {}, t: Math.random() * 100 };
  for (const l of 'id') {
    for (const [a, b, punta] of TUERCE) {
      const A = a + '_' + l, C = b + '_' + l, c = enReposo(C, A), L = c.l.length(), e = c.l.clone().normalize(), pa = B[A].b.parent;
      const propio = B[pa?.name] ? enReposo(A, pa.name) : null, manda = punta ? c : propio; if (!manda) continue;
      for (const k of [1, 2]) { const n = `${a}_giro${k}_${l}`; if (!B[n]) continue; const h = enReposo(n, A), x = THREE.MathUtils.clamp(h.l.dot(e) / L, 0, 1); f.tuerce.push({ h, manda, punta, e, k: punta ? x : x - 1 }); }
    }
    // la mano: ejes para doblar y abrir cada dedo, medidos en reposo
    const M = 'mano_' + l, s = l === 'i' ? 1 : -1, P = {}, base = {};
    for (const d of ['pulgar', ...DEDOS]) { const p0 = d + (d === 'pulgar' ? 1 : 0) + '_' + l, r0 = enReposo(p0, M), inv = r0.q.clone().invert(); P[p0] = r0.l.clone().applyQuaternion(inv); base[d] = r0; let antes = p0; for (let k = d === 'pulgar' ? 2 : 1; k <= 3; k++) { const n = d + k + '_' + l, r = enReposo(n, antes); P[n] = P[antes].clone().add(r.l); antes = n; } }
    const p = (d, k) => P[d + k + '_' + l], entre = p('indice', 1).clone().sub(p('menique', 1)), dorso = cruz(p('medio', 1), entre).normalize().multiplyScalar(-s), eje = {}, em = p('medio', 3).clone().sub(p('medio', 1)).normalize(), llano = v => v.clone().addScaledVector(dorso, -v.dot(dorso)).normalize();
    for (const d of DEDOS) { const e = p(d, 3).clone().sub(p(d, 1)).normalize(), a = llano(e), b = llano(em); eje[d] = { dobla: cruz(e, dorso).normalize().negate(), palma: cruz(p(d, 1).clone().sub(p(d, 0)).normalize(), dorso).normalize().negate(), junto: Math.atan2(cruz(a, b).dot(dorso), a.dot(b)), h: [0, 1, 2, 3].map(k => rep[d + k + '_' + l]) }; }
    const e = p('pulgar', 3).clone().sub(p('pulgar', 1)).normalize();
    f.manos[l] = { s, dorso, eje, pulgar: { dobla: cruz(entre.normalize(), e).normalize(), junta: cruz(e, dorso).normalize().negate(), h: [1, 2, 3].map(k => rep['pulgar' + k + '_' + l]) }, forma: Float32Array.from(MANOS.suelta), meta: MANOS.suelta };
  }
  for (const [n, m] of REPARTE) { const pa = B[m].b.parent.name; if (B[n] && B[pa]) f.reparte.push({ h: enReposo(n, pa), manda: enReposo(m, pa) }); }
  
  return f;
}

const onda = (t, k) => Math.sin(t * 0.61 + k * 2.4) * 0.6 + Math.sin(t * 1.07 + k * 5.1) * 0.4;
/** `h` = su reposo por un giro alrededor de `eje` (y otro, de `eje2`), en grados. */
function gira(h, eje, a, eje2, b = 0) { _q.setFromAxisAngle(eje, a * G); if (eje2) _q.premultiply(_r.setFromAxisAngle(eje2, b)); h.b.quaternion.copy(h.q).multiply(_q); }
const usa = (c, l) => c && c.g && !c.suelta && c.g[c.espejo ? (l === 'd' ? 'i' : 'd') : l] ? MANOS[CUANDO[c.g.nombre]] || MANOS.relajada : null;
function formaDe(o, l) {
  const g = o.g; if (g?.objeto && (!g.mano || g.mano === l)) return MANOS[EN_MANO[g.objeto.que]] || MANOS.puno;
  return usa(g?.gesto, l) || usa(g?.postura, l) || (o.modo === 'sentado' ? MANOS.relajada : MANOS.suelta);
}
/** Una vez por cuadro y por persona cercana, ya puestas su pose y sus gestos. `o`: { fino, g, modo } */
export function mueveFino(o, dt) {
  const f = o.fino; if (!f) return; f.t += dt; const k = 1 - Math.exp(-dt * 9);
  for (const x of f.tuerce) {                                                              // cuánto gira sobre su propio largo el hueso que manda
    _q.copy(x.manda.q).invert(); if (x.punta) _q.premultiply(x.manda.b.quaternion); else _q.multiply(x.manda.b.quaternion);
    let a = 2 * Math.atan2(_q.x * x.e.x + _q.y * x.e.y + _q.z * x.e.z, _q.w); if (a > Math.PI) a -= 2 * Math.PI; else if (a < -Math.PI) a += 2 * Math.PI;
    x.h.b.quaternion.setFromAxisAngle(x.e, a * x.k).multiply(x.h.q);
  }
  for (const x of f.reparte) { _q.copy(x.manda.q).invert().premultiply(x.manda.b.quaternion); _r.identity().slerp(_q, 0.5); x.h.b.quaternion.copy(_r).multiply(x.h.q); }
  for (const l in f.manos) {
    const m = f.manos[l], F = m.forma; m.meta = formaDe(o, l); for (let i = 0; i < 21; i++) F[i] += (m.meta[i] - F[i]) * k;
    const vivo = m.meta === MANOS.suelta || m.meta === MANOS.relajada ? 3.2 : 0.5;
    for (let i = 0; i < 4; i++) {
      const e = m.eje[DEDOS[i]], j = i * 4, r = onda(f.t, i + (l === 'i' ? 0 : 7)) * vivo;
      gira(e.h[0], e.palma, F[20] * AHUECA[i]); gira(e.h[1], e.dobla, F[j] + r, m.dorso, e.junto + F[j + 3] * m.s * (i ? -1 : 1) * G); gira(e.h[2], e.dobla, F[j + 1] + r * 0.8); gira(e.h[3], e.dobla, F[j + 2] + r * 0.4);
    }
    const p = m.pulgar; gira(p.h[0], p.dobla, F[17], p.junta, F[16] * G); gira(p.h[1], p.dobla, F[18]); gira(p.h[2], p.dobla, F[19]);
  }
}

// ── La cara ──
/** El estado de una cara de 52 gestos. `dic`: nombre del gesto → su lugar. */
export function dotaCara(dic, sk) {
  const n = Object.keys(dic).length, enLista = t => Object.entries(t).filter(([g]) => g in dic).map(([g, v]) => [dic[g], v]), hueso = q => { const i = sk.bones.findIndex(b => b.name === q), k = sk.bones.findIndex(b => b.name === 'cabeza'), r = new THREE.Quaternion(); _m.copy(sk.boneInverses[i]).invert().premultiply(sk.boneInverses[k]).decompose(V(), r, V()); return { b: sk.bones[i], q: r }; };
  return { dic, W: new Float32Array(n), labios: new Float32Array(n), seis: Object.fromEntries(Object.entries(SEIS).map(([k, t]) => [k, enLista(t)])), boca: Object.fromEntries(Object.entries(BOCA).map(([k, t]) => [k, enLista(t)])), ojos: [hueso('ojo_i'), hueso('ojo_d')], mandibula: hueso('mandibula'), silaba: 'silencio', hasta: 0, vocal: false };
}
function sube(W, lista, x) { for (const p of lista) W[p[0]] += p[1] * x; }
/** Pasa los seis gestos de la isla (v) a los 52, y a los huesos de los ojos y la mandíbula. */
export function escribeCara(c, v, habla, t, dt) {
  const W = c.W, L = c.labios, D = c.dic; W.fill(0); sube(W, c.seis.parpadeo, v.parpadeo); sube(W, c.seis.sonrisa, v.sonrisa * (habla ? 0.6 : 1)); sube(W, c.seis.cejas, v.cejas);
  if (habla) {                                                                              // consonante, vocal, consonante… con pausas, como se habla
    if (t > c.hasta) { const r = Math.random; c.vocal = !c.vocal; c.silaba = r() < 0.07 ? 'silencio' : c.vocal ? VOCAL[(r() * VOCAL.length) | 0] : CONSONANTE[(r() * CONSONANTE.length) | 0]; c.hasta = t + (c.silaba === 'silencio' ? 0.18 + r() * 0.2 : c.vocal ? 0.085 + r() * 0.06 : 0.06 + r() * 0.03); }
  } else { c.silaba = 'silencio'; sube(W, c.seis.boca, v.boca); }
  const k = 1 - Math.exp(-dt * (c.silaba === 'PBM' ? 55 : 24)); for (let i = 0; i < L.length; i++) L[i] -= L[i] * k; for (const p of c.boca[c.silaba]) L[p[0]] += p[1] * k;
  for (let i = 0; i < L.length; i++) W[i] += L[i]; if (c.silaba === 'PBM') W[D.MouthClose] = W[D.JawOpen];
  const x = v.mira_x * 12, y = v.mira_y * 12;                             // grados: +x a su izquierda, +y arriba
  W[D.EyeLookOutLeft] += Math.max(0, x / 45); W[D.EyeLookInRight] += Math.max(0, x / 45); W[D.EyeLookInLeft] += Math.max(0, -x / 45); W[D.EyeLookOutRight] += Math.max(0, -x / 45);
  W[D.EyeLookUpLeft] += Math.max(0, y / 30); W[D.EyeLookUpRight] += Math.max(0, y / 30); W[D.EyeLookDownLeft] += Math.max(0, -y / 47); W[D.EyeLookDownRight] += Math.max(0, -y / 47);
  for (const o of c.ojos) { _q.setFromAxisAngle(_Y, x * G).multiply(_r.setFromAxisAngle(_X, -y * G)); o.b.quaternion.copy(o.q).multiply(_q); }
  c.mandibula.b.quaternion.copy(c.mandibula.q).multiply(_q.setFromAxisAngle(_X, W[D.JawOpen] * 24 * G));
  for (let i = 0; i < W.length; i++) if (W[i] > 1) W[i] = 1; else if (W[i] < 0.004) W[i] = 0;
}
