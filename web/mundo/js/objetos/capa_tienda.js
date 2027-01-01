// RLR · Isla La Encantada — Ricardo López Reyero
// Casa Marea por dentro: cuelga, dobla y exhibe las prendas del catálogo en los muebles de la tienda, y es la experiencia de comprar: tomar una prenda, probársela,
// verse al espejo, subir en el elevador, pagar en la caja y que nadie salga con algo sin pagar o sin dejarlo.
//   Qué hay en cada piso: 0 Salón de los Espejos y zapatos · 1 ropa interior · 2 casual y entrada · 3 trajes de baño · 4 fiesta · 5 Salón de Noche (data/ropa.json)      dónde cabe cada cosa: anclas `ropa` del edificio (herramientas/estudio/tienda_moda.py)
//   Las pantallas: interfaz/vestidor.js      el plano de cada piso y su hoja: tienda_mapa.js      qué es de quién: nucleo/closet.js      formas de ganchos, dobleces y pedestales: tienda_piezas.js
//   api: { dentro, piso, espejo() → lo para frente al espejo más cercano, aPiso(n, seccion), llevame(id) → frente a esa prenda, mapa(n), desfila(), exhibe: Map id → dónde está, listo(n) → promesa }
// Costo: cada piso se arma la primera vez que uno se acerca y sólo se dibuja aquel en que uno está. Cada corte se dibuja una sola vez para todas sus prendas. Prueba: herramientas/pruebas/compras.cjs
import * as THREE from 'three';
import { D } from '../nucleo/datos.js';
import { respira } from '../nucleo/carga.js';
import { aLocal, indiceModelos } from '../nucleo/anclas.js';
import { matrizDe } from '../nucleo/modelos.js';
import { materialSuelto } from '../materiales/materiales.js';
import { brazosCaidos, catalogo, corte, fajada, materialRopa, numeros, telas } from '../gente/ropa.js';
import { creaMapa } from './tienda_mapa.js';
import { busto, caja, doblada, gancho, pinzas, soporte } from './tienda_piezas.js';

const _RLR = 'Ricardo López Reyero', Z = [-0.75, 3.25, 7.25, 11.25, 15.25, 19.25], ENTRADA = 2, TODOS = [5, 4, 3, 2, 1, 0],
  LETRERO = ['Salón de los Espejos y zapatos', 'Ropa interior', 'Casual y entrada', 'Trajes de baño', 'Fiesta', 'Salón de Noche'], CORTO = ['S2', 'S1', '1', '2', '3', '4'], CAT = [null, 'interior', 'casual', 'bano', 'elegante', 'elegante'];
const LEJOS = 46, SE_VE = 34, HOMBRO = { f: 1.403, m: 1.463 }, G = Math.PI / 180;
// Lo que nunca se cuelga: se dobla (o se para en la repisa, si es para los pies)
const DOBLADO = /^(calzon|calzon_alto|trusa|boxer|pijama)$/, TAMBIEN = /^(playera|polo|sueter|jeans|chino|bermuda|short|camisa|guayabera|lycra|short_bano|tunica|falda)/, CHICO = /^(calzon|trusa|boxer|bralette|bikini|traje_entero|traje_cruzado|short_bano|lycra|bano_)/;
// Lo que se exhibe en los pedestales, de un jalón por piso
const EXHIBE = {
  '0f': [['f_rosa_carmesi'], ['f_medianoche_y_oro'], ['f_drapeado_carmin']], '0m': [['m_smoking_medianoche'], ['m_traje_gris_perla'], ['m_smoking_brocado']],
  '2f': [['f_vestido_hibisco'], ['f_blusa_campesina_blanca', 'f_falda_botanica'], ['f_playera_marinera', 'f_pantalon_blanco_ancho'], ['f_vestido_largo_olas'], ['f_camisa_raya_mar', 'f_short_kaki']],
  '2m': [['m_camisa_palmar', 'm_bermuda_arena'], ['m_camisa_lino_azul', 'm_chino_piedra'], ['m_polo_marino', 'm_bermuda_blanca'], ['m_sueter_raya_ancha', 'm_jeans_claros'], ['m_camisa_cuadro_vichy', 'm_chino_kaki']],
  '3f': [['f_halter_de_playa_cobalto'], ['f_pareo_esmeralda'], ['f_caftan_turquesa'], ['f_cinturon_rojo_riviera'], ['f_tunica_azulejo']],
  '3m': [['m_camisa_de_playa_cielo', 'm_sastre_de_playa_marino'], ['m_lycra_cierre_marina', 'm_bordado_turquesa'], ['m_camisa_de_playa_crema', 'm_bordado_terracota'], ['m_lycra_larga_olas', 'm_short_largo_azul_cobalto'], ['m_camisa_playa_atardecer', 'm_franja_arena']],
  '4f': [['f_coctel_lentejuela_noche'], ['f_gala_rubi'], ['f_satin_esmeralda'], ['f_un_hombro_dorado'], ['f_sastre_blanco']], '4m': [['m_smoking_negro'], ['m_traje_azul_marino'], ['m_smoking_terciopelo_verde'], ['m_saco_lino_arena'], ['m_smoking_marfil']],
  '5f': [['f_petalo_de_seda'], ['f_flecos_de_oro'], ['f_mil_destellos'], ['f_capa_de_gala_azul'], ['f_princesa_champana'], ['f_plumaje_escarlata'], ['f_noche_de_plata'], ['f_sirena_jade'], ['f_flor_de_durazno'], ['f_gran_mono_negro']],
};

export async function monta(mundo) {
  const P = D.piezas.find(p => p.tipo === 'tienda_moda'), A = (await indiceModelos()).tienda_moda?.anclas; if (!P || !A?.ropa) return {};
  const jugador = mundo.jugador, baja = mundo.calidad.nombre === 'baja', M = new THREE.Matrix4(); matrizDe(P.e, P.n, P.h, P.mira, 1, M);
  const raiz = new THREE.Group(); raiz.name = 'Casa Marea'; raiz.matrixAutoUpdate = false; raiz.matrix.copy(M); mundo.escena.add(raiz);
  const C = await catalogo(), letrero = id => mundo.contrata?.letrero('r_' + id) || '', enMundo = (x, y, z) => new THREE.Vector3(x, z, -y).applyMatrix4(M), rumboDe = rz => P.mira - rz;
  const cuartos = Z.map((z, i) => A.cuarto.find(c => c.zona === 'moda' + i));
  const _l = {}, _v = new THREE.Vector3(), exhibe = new Map(), pisos = Z.map((z, i) => ({ i, z, g: null, listo: null, sitios: [], its: [] }));

  // ── Repartir: qué va en cada mueble ─────────────────────────────────────────────────────────
  const esPie = p => C.cortes[p.s][p.k].ocupa.join() === 'pies', pisoDe = p => esPie(p) && p.c !== 'interior' ? 0 : p.k.startsWith('noche_') ? 5 : CAT.indexOf(p.c);
  /** Lo de ese piso, y además los zapatos que le van: todos están abajo, pero junto a la ropa se antojan. */
  const deAqui = i => [...C.prendas.values()].filter(p => pisoDe(p) === i || (i && esPie(p) && p.c === CAT[i] && p.c !== 'interior'));
  /** Cuánto puede medir de largo lo que se cuelga en esa barra. */
  const cabe = (b, todas, z) => { const abajo = todas.filter(o => o !== b && o.tipo === 'barra' && Math.abs(o.x - b.x) + Math.abs(o.y - b.y) < 0.2 && o.z < b.z); return abajo.length ? b.z - Math.max(...abajo.map(o => o.z)) - 0.04 : b.z - z - 0.10; };
  const suya = (b, p) => (b.seccion === 'noche') === p.k.startsWith('noche_');
  function reparte(piso, s, medidas) {
    const an = A.ropa.filter(a => a.piso === piso && a.sexo === s), ps = deAqui(piso).filter(p => p.s === s), barras = an.filter(a => a.tipo === 'barra').map(b => ({ b, l: cabe(b, an, Z[piso]), lleva: [] }));
    const largo = p => medidas.get(`${p.s}/${p.k}`).alto + 0.10, cuelgan = ps.filter(p => !esPie(p) && !DOBLADO.test(p.k) && barras.some(q => q.l >= largo(p) && suya(q.b, p))), sobran = ps.filter(p => !cuelgan.includes(p));
    // Las largas escogen primero; las de un mismo corte van juntas. Los vestidos de noche sólo van en su salón, y en su salón sólo ellos
    const cortes = [...new Set(cuelgan.map(p => p.k))].sort((a, b) => medidas.get(`${s}/${b}`).alto - medidas.get(`${s}/${a}`).alto);
    for (const k of cortes) for (const p of cuelgan.filter(q => q.k === k)) { const puede = barras.filter(q => q.l >= largo(p) && suya(q.b, p)); puede.sort((x, y) => x.lleva.length / x.b.largo - y.lleva.length / y.b.largo || x.l - y.l); const misma = puede.find(q => q.lleva.at(-1)?.k === k && q.lleva.length / q.b.largo < puede[0].lleva.length / puede[0].b.largo + 1.4); (misma || puede[0]).lleva.push(p); }
    // Repisas, mesas y cajones
    const planos = an.filter(a => /repisa|mesa|cajon/.test(a.tipo) && !a.alta), altas = an.filter(a => a.alta), lugares = [];
    for (const a of planos) { const chico = a.tipo === 'cajon', paso = chico ? 0.20 : 0.36, n = Math.max(1, Math.floor(a.largo / paso)), filas = a.fondo > 0.62 ? 2 : 1; for (let f = 0; f < filas; f++) for (let i = 0; i < n; i++) lugares.push({ a, chico, x: (i - (n - 1) / 2) * (a.largo / n), y: filas === 2 ? (f ? -1 : 1) * a.fondo * 0.24 : 0, hondo: filas === 2 ? a.fondo / 2 : a.fondo }); }
    const pies = sobran.filter(esPie), mudas = sobran.filter(p => !esPie(p)), chicas = mudas.filter(p => CHICO.test(p.k)), medianas = mudas.filter(p => !CHICO.test(p.k)), extra = ps.filter(p => cuelgan.includes(p) && TAMBIEN.test(p.k));
    const cajones = lugares.filter(l => l.chico), repisas = lugares.filter(l => !l.chico), pone = (ls, qs) => { ls.forEach((l, i) => { if (qs.length) l.p = qs[Math.floor(i * qs.length / Math.max(qs.length, ls.length))]; }); };
    pone(cajones, chicas.length ? chicas : extra); if (chicas.length && !cajones.length) medianas.push(...chicas); const nPies = !pies.length ? 0 : !mudas.length && !extra.length ? repisas.length : Math.min(repisas.length, Math.max(pies.length, Math.round(repisas.length * 0.3))), resto = repisas.slice(nPies); pone(repisas.slice(0, nPies), pies); pone(resto, medianas.length >= resto.length ? medianas : [...medianas, ...extra.slice(0, resto.length - medianas.length)]);
    return { barras, lugares: lugares.filter(l => l.p), altas };
  }

  // ── Armar un piso ────────────────────────────────────────────────────────────────────────────
  /** Junta muchas copias de una geometría con la tela de cada prenda y las entrega como una sola malla. */
  class Monton {
    constructor(geo, relieve) { this.geo = geo; this.relieve = relieve; this.m = []; this.p = []; }
    pon(m, p) { this.m.push(m); this.p.push(p); return [this, this.m.length - 1]; }
    arma(T) {
      const n = this.m.length, g = new THREE.BufferGeometry(); for (const k in this.geo.attributes) if (!/^(skin|color|uv1)/.test(k)) g.setAttribute(k, this.geo.attributes[k]); g.setIndex(this.geo.index);
      const de = { iA: 3, iB: 3, iC: 3, iV: 3, iTela: 4, iTacto: 4 }, a = Object.fromEntries(Object.entries(de).map(([k, t]) => [k, new Float32Array(n * t)])); this.p.forEach((p, i) => { const q = numeros(p, T); a.iA.set(q.a, i * 3); a.iB.set(q.b, i * 3); a.iC.set(q.c, i * 3); a.iV.set(q.v, i * 3); a.iTela.set(q.tela, i * 4); a.iTacto.set(q.tacto, i * 4); });
      for (const k in de) g.setAttribute(k, new THREE.InstancedBufferAttribute(a[k], de[k])); const q = this.malla = new THREE.InstancedMesh(g, materialRopa(this.p[0], T, { relieve: this.relieve, varias: true }), n); this.m.forEach((m, i) => q.setMatrixAt(i, m)); q.receiveShadow = true; q.computeBoundingSphere(); return q;
    }
  }
  const T4 = (x, y, z, giro, sx = 1, sy = 1, sz = 1) => new THREE.Matrix4().compose(new THREE.Vector3(x, z, -y), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), giro), new THREE.Vector3(sx, sy, sz));
  /** Punto del mueble: `x` a lo largo, `y` hacia el frente, en el marco del edificio. */
  const en = (a, x, y) => { const r = (a.rz || 0) * G, c = Math.cos(r), s = Math.sin(r); return [a.x + x * c - y * s, a.y + x * s + y * c]; };
  const medidas = new Map(), mide = async clave => { if (medidas.has(clave)) return; const [s, k] = clave.split('/'), g = (await corte(s, k)).percha; g.computeBoundingBox(); const b = g.boundingBox; medidas.set(clave, { alto: b.max.y - b.min.y, arriba: b.max.y, abajo: b.min.y, ancho: b.max.x - b.min.x, hondo: b.max.z - b.min.z }); };

  async function arma(q) {
    const g = new THREE.Group(), T = await telas(), ps = deAqui(q.i), montones = new Map(), lisos = new Map(), claves = [...new Set(ps.map(p => `${p.s}/${p.k}`))]; g.name = 'piso ' + q.i;
    for (let i = 0; i < claves.length; i += 4) { await Promise.all(claves.slice(i, i + 4).map(mide)); await respira(); }
    const monton = async (s, k) => { const c = `${s}/${k}`; if (!montones.has(c)) { const x = await corte(s, k); montones.set(c, new Monton(x.percha, baja ? null : x.relieve)); } return montones.get(c); }, liso = (k, geo, mat, m) => { if (!lisos.has(k)) lisos.set(k, { geo, mat, l: [] }); lisos.get(k).l.push(m); };
    const sitio = (p, copias, pos) => { const s = { p, copias, pos, radio: 1.75, piso: q.i }; q.sitios.push(s); if (!exhibe.has(p.id) || (pisoDe(p) === q.i && exhibe.get(p.id).piso !== q.i)) exhibe.set(p.id, s); }; const ga = gancho(), pi = pinzas(), cj = caja(), dob = { grande: doblada(0.27, 0.31, 0.036), chica: doblada(0.16, 0.15, 0.026, 2) };
    for (const s of ['f', 'm']) {
      const r = reparte(q.i, s, medidas);
      for (const { b, lleva } of r.barras) {                                                       // colgadas: de una a cuatro tallas de cada una, apenas giradas para que se vea el frente
        const paso = b.largo / Math.max(1, lleva.length), n = Math.max(1, Math.min(baja ? 2 : 4, Math.floor(paso / 0.062)));
        for (let i = 0; i < lleva.length; i++) {
          const p = lleva[i], m = medidas.get(`${p.s}/${p.k}`), mo = await monton(p.s, p.k), abajo = C.cortes[p.s][p.k].ocupa[0] === 'abajo', deHombro = !abajo && m.arriba > HOMBRO[s] - 0.06, sx = Math.min(1, 0.53 / m.ancho), sz = Math.min(1, 0.052 / m.hondo), dy = deHombro ? b.z - 0.100 - HOMBRO[s] : b.z - 0.105 - m.arriba, copias = [], separa = Math.min(0.066, paso / (n + 0.25));
          for (let j = 0; j < n; j++) { const t = (i + 0.5) * paso - b.largo / 2 + (j - (n - 1) / 2) * separa, [x, y] = en(b, t, 0), giro = b.rz * G + Math.PI / 2 * (b.caras === 2 && i % 2 ? -1 : 1) + 0.16 * (((i * 7 + j * 3) % 5) / 4 - 0.5); copias.push(mo.pon(T4(x, y, dy, giro, sx, 1, sz), p)); const mg = T4(x, y, b.z, giro, Math.min(1, sx * 1.12)); if (deHombro) { liso('madera', ga.madera, 'nogal', mg); liso('metal', ga.metal, 'laton', mg); } else liso('pinzas', pi, 'laton', mg); }
          const [x, y] = en(b, (i + 0.5) * paso - b.largo / 2, b.caras === 1 ? 0.12 : 0); sitio(p, copias, enMundo(x, y, Math.max(Z[q.i] + 0.75, Math.min(Z[q.i] + 1.55, b.z - 0.30))));
        } await respira();
      }
      for (const l of r.lugares) {                                                                  // dobladas en pilas, o en pares si son zapatos
        const { p, a } = l, m = medidas.get(`${p.s}/${p.k}`), [x, y] = en(a, l.x, l.y), giro = (a.rz || 0) * G + Math.PI, copias = [];
        if (esPie(p)) { const mo = await monton(p.s, p.k), e = Math.min(1, 0.33 / m.ancho, (l.hondo - 0.02) / (m.hondo * 1.0)); copias.push(mo.pon(T4(x, y, a.z - m.abajo * e, giro, e, e, e), p)); }
        else { const c = l.chico ? 'chica' : 'grande', k = 'd/' + c; if (!montones.has(k)) montones.set(k, new Monton(dob[c], null)); const mo = montones.get(k), al = l.chico ? 0.026 : 0.036, n = Math.min(l.chico ? 3 : 4, Math.floor((a.alto - 0.05) / al), baja ? 3 : 9), fo = l.chico ? 1 : Math.min(1, (l.hondo - 0.03) / 0.31); for (let j = 0; j < n; j++) copias.push(mo.pon(T4(x, y, a.z + j * al, giro + 0.05 * (((j * 5 + q.sitios.length) % 7) / 6 - 0.5), 1, 1, fo), p)); if (l.chico) for (let j = 0; j < n; j++) { const [x2, y2] = en(a, l.x, -0.085), [x1, y1] = en(a, l.x, 0.082); mo.m[mo.m.length - n + j] = T4(x1, y1, a.z + j * al, giro); copias.push(mo.pon(T4(x2, y2, a.z + j * al, giro), p)); } }
        sitio(p, copias, enMundo(x, y, a.z + (esPie(p) ? 0.07 : 0.10)));
      }
      for (const a of r.altas) for (let i = 0, n = Math.floor(a.largo / 0.46); i < n; i++) if ((i * 5 + a.z * 10 | 0) % 4) { const [x, y] = en(a, (i - (n - 1) / 2) * a.largo / n, 0), pila = 1 + (i * 3 + (a.x > 0)) % 2; for (let j = 0; j < pila; j++) { const m = T4(x, y, a.z + j * 0.131, (a.rz || 0) * G); liso('carton', cj.carton, 'caja_casa', m); liso('liston', cj.liston, 'laton', m); } }
      const ped = A.ropa.filter(a => a.piso === q.i && a.sexo === s && a.tipo === 'maniqui'), trae = EXHIBE[q.i + s] || [], bu = ped.length ? await busto(s) : null; if (bu) { bu.computeBoundingBox(); const so = soporte(bu.boundingBox.max.y); for (let i = 0; i < ped.length; i++) {      // pedestales
        const a = ped[i], m = T4(a.x, a.y, a.z, (a.rz || 0) * G + Math.PI), ids = (trae[i] || []).filter(id => C.prendas.has(id)); if (!ids.length) continue; liso('busto' + s, bu, 'lino', m); liso('soporte' + s, so, 'laton', m); const faja = Math.min(...ids.map(id => C.cortes[s][C.prendas.get(id).k].mete || 9));
        for (const id of ids) { const p = C.prendas.get(id), x = await corte(s, p.k); let geo = baja ? x.baja : x.alta; if (x.manga) geo = brazosCaidos(geo, s); if (faja < 9 && !C.cortes[s][p.k].mete && C.cortes[s][p.k].ocupa[0] === 'arriba') geo = fajada(geo, faja); const mo = new Monton(geo, x.relieve); mo.pon(m, p); montones.set('p/' + i + id, mo); const s0 = { p, copias: [], pos: enMundo(a.x, a.y, a.z + (ids.length > 1 && id === ids[1] ? 0.75 : 1.2)), radio: 2.1, piso: q.i }; q.sitios.push(s0); if (!exhibe.has(id) || pisoDe(p) === q.i) exhibe.set(id, s0); } await respira();
      } }
    }
    for (const mo of montones.values()) if (mo.m.length) { g.add(mo.arma(T)); await respira(); }
    for (const [k, { geo, mat, l }] of lisos) { const m = new THREE.InstancedMesh(geo, mat === 'caja_casa' ? carton() : materialSuelto(mat), l.length); l.forEach((x, i) => m.setMatrixAt(i, x)); m.name = k; m.receiveShadow = true; m.computeBoundingSphere(); g.add(m); }
    g.traverse(o => { if (o.isMesh) o.matrixAutoUpdate = false; }); await mundo.estrena(g); g.visible = false; raiz.add(g); q.g = g; q.its = q.sitios.map(de); marca(); if (piso === q.i) ofrece(q);
  }
  let _carton = null; const carton = () => _carton ||= new THREE.MeshStandardMaterial({ name: 'caja_casa', color: 0xe9e2d2, roughness: 0.82 });
  const listo = i => pisos[i].listo ||= arma(pisos[i]).catch(err => { console.error('[tienda] piso', i, err); pisos[i].listo = null; pisos[i].falla = (pisos[i].falla || 0) + 1; });

  // ── Tomar, probarse, pagar ───────────────────────────────────────────────────────────────────
  const closet = () => mundo.closet, de = s => ({ pos: s.pos, radio: s.radio, punto: true, fino: true, sitio: s, texto: () => `${closet()?.R && closet().sePrueba(s.p.id) ? 'Probarte' : 'Ver'} · ${s.p.n}${letrero(s.p.id)}`, accion: () => { mundo.capas.sonido?.toca?.('tela', s.pos, { vol: 0.5 }); mundo.vestidor?.prenda(s.p.id); } });
  const NADA = new THREE.Matrix4().makeScale(0, 0, 0), tomadas = new Set();
  /** Lo que traes puesto o en la bolsa ya no está en su gancho: falta una. */
  function marca() {
    const c = closet(), lleva = new Set(c?.R ? c.pendiente() : []); for (const id of new Set([...tomadas, ...lleva])) { const s = exhibe.get(id), x = s?.copias?.at(-1); if (!x || !x[0].malla) continue; x[0].malla.setMatrixAt(x[1], lleva.has(id) ? NADA : x[0].m[x[1]]); x[0].malla.instanceMatrix.needsUpdate = true; lleva.has(id) ? tomadas.add(id) : tomadas.delete(id); }
  }
  // Lo fijo de cada piso: probadores, elevador y caja
  const fijos = Z.map(() => []); for (const a of A.probador) fijos[a.piso].push({ pos: enMundo(a.x, a.y, a.z + 1.2), radio: 1.5, texto: 'Entrar al probador', accion: () => alProbador(a) }); for (const a of A.elevador) fijos[a.piso].push({ pos: enMundo(a.x, a.y, a.z + 1.1), radio: 1.9, texto: 'Elevador · escoger piso', accion: eligePiso }); for (const a of A.caja) fijos[a.piso].push({ pos: enMundo(a.x, a.y, a.z + 1.1), radio: 1.7, texto: () => { const n = closet()?.pendiente().length; return n ? `Pagar · ${n} ${n === 1 ? 'prenda' : 'prendas'}` : 'Caja · tu bolsa está vacía'; }, accion: () => mundo.vestidor?.bolsa() });
  for (const a of A.directorio || []) fijos[a.piso].push({ pos: enMundo(a.x, a.y, a.z), radio: 1.9, texto: 'Mapa de la tienda · ir a una sección', accion: () => abreMapa() }); for (const a of A.pasarela || []) fijos[a.piso].push({ pos: enMundo(a.x, a.y, a.z + 1), radio: 1.5, texto: 'Desfilar en la pasarela', accion: () => desfila(a) });
  const espejos = A.espejo.map(a => ({ ...a, piso: Z.findLastIndex(z => a.z > z), cabina: A.probador.some(o => Math.abs(o.x - a.x) < 0.95 && Math.abs(o.y - a.y) < 1.1 && Math.abs(o.z - a.z) < 2) })), ponte = (x, y, z, rumbo) => { const v = enMundo(x, y, z); jugador.libre = false; jugador.coloca(v.x, -v.z, rumbo, v.y + 0.02); };
  async function alProbador(a) { const e = espejos.find(o => o.cabina && Math.abs(o.x - a.x) < 0.4 && Math.abs(o.z - a.z) < 2); ponte(a.x, a.y + 0.10, a.z, rumboDe((e?.rz || 0) + 180)); await mundo.vestidor?.probador(); }
  /** Se para frente al espejo más cercano de su piso. Dice si hubo. */
  function espejo() { if (piso < 0) return false; aLocal(P, jugador.pos, _l); let m = null, d = 1e9; for (const e of espejos) { if (e.piso !== piso || e.cabina) continue; const r = e.rz * G, k = Math.hypot(e.x - Math.sin(r) * 1.9 - _l.x, e.y + Math.cos(r) * 1.9 - _l.y); if (k - (e.triple ? 2.5 : 0) < d) { d = k - (e.triple ? 2.5 : 0); m = e; } } if (!m) return false; const r = m.rz * G; for (const lejos of [1.9, 1.6, 1.3]) { const x = m.x - Math.sin(r) * lejos, y = m.y + Math.cos(r) * lejos, v = enMundo(x, y, Z[piso]), f = mundo.colisiones.empuja(v.x, v.y + 0.02, v.z, 0.3, 1.7); if (Math.hypot(f.x - v.x, f.z - v.z) > 0.06) continue; ponte(x, y, Z[piso], rumboDe(m.rz + 180)); return true; } return false; }

  // El elevador: se escoge el piso, la vista se cierra un instante y se abre arriba
  let hoja = null; const velo = document.createElement('div'); velo.className = 'velo-viaje'; velo.style.background = '#14100c'; document.body.append(velo); let sube = false;
  function eligePiso() {
    if (!hoja) { hoja = document.createElement('section'); hoja.className = 'mapa oculto'; hoja.setAttribute('aria-label', 'Elevador'); hoja.innerHTML = '<div class="hoja piso-va" style="grid-template-columns:1fr"><button class="cierra" type="button" aria-label="Cerrar">×</button><h2>¿A qué piso vas?</h2><div class="pisos"></div></div>'; for (const i of TODOS) { const b = document.createElement('button'); b.type = 'button'; b.className = 'p'; b.innerHTML = `<b>${CORTO[i]}</b><span>${LETRERO[i]}</span>`; b.onclick = () => { mundo.hoja(null); aPiso(i); }; b.dataset.piso = i; hoja.querySelector('.pisos').append(b); } const m = document.createElement('button'); m.type = 'button'; m.textContent = 'Ver el mapa de la tienda'; m.onclick = () => abreMapa(); hoja.querySelector('.pisos').append(m); }
    for (const b of hoja.querySelectorAll('.p')) b.disabled = +b.dataset.piso === piso; mundo.hoja(hoja);
  }
  /** Lleva a un piso: a la salida del elevador o, si se dice, a una sección (o a cualquier lugar: x, y, z, rz). */
  async function aPiso(i, a = null) {
    if (sube) return; sube = true; const otro = i !== piso; a ||= A.elevador.find(e => e.piso === i); mundo.hoja(null); mundo.capas.sonido?.toca?.(otro ? 'puerta' : 'tela', null, { vol: 0.35 }); velo.classList.add('va');
    await Promise.all([new Promise(r => setTimeout(r, otro ? 620 : 380)), Promise.race([listo(i), new Promise(r => setTimeout(r, 6000))])]); ponte(a.x, a.y, a.z ?? Z[i], rumboDe(a.rz ?? 0)); await new Promise(r => setTimeout(r, 180)); velo.classList.remove('va'); if (otro) mundo.capas.sonido?.toca?.('campana', null, { vol: 0.35 }); sube = false;
  }
  /** Frente a una prenda, esté en el piso que esté. */
  async function llevame(id) {
    const p = C.prendas.get(id); if (!p) return false; const i = pisoDe(p); await listo(i); const s = exhibe.get(id); if (!s) return false; const l = aLocal(P, s.pos, {}); let m = null, d = 1e9;
    for (let k = 0; k < 16; k++) for (const lejos of [1.0, 1.3, 1.7]) { const a = k * Math.PI / 8, x = l.x + Math.sin(a) * lejos, y = l.y + Math.cos(a) * lejos; if (Math.abs(x) > 13.6 || y < -11.1 || y > 7.1) continue; const v = enMundo(x, y, Z[i]), f = mundo.colisiones.empuja(v.x, v.y + 0.02, v.z, 0.3, 1.7), q = Math.hypot(f.x - v.x, f.z - v.z) * 4 + lejos + Math.hypot(x, y + 4) * 0.02; if (q < d) { d = q; m = { x, y }; } }
    if (!m) return false; m.rz = -Math.atan2(l.x - m.x, l.y - m.y) / G; await aPiso(i, m); return true;
  }

  // ── El mapa de cada piso ─────────────────────────────────────────────────────────────────────
  const yoAqui = () => { if (piso < 0) return null; aLocal(P, jugador.pos, _l); return { piso, x: _l.x, y: _l.y, rumbo: jugador.rumbo / G - P.mira }; };
  const mapa = A.seccion && A.directorio ? creaMapa({ A, pisos: Z.map((z, i) => ({ i, z, n: LETRERO[i], c: CORTO[i] })), aqui: yoAqui, ir: (i, s) => aPiso(i, s) }) : null, abreMapa = i => { if (mapa) mundo.hoja(mapa.abre(i)); }; let placas = null;
  const boton = document.createElement('button'); boton.type = 'button'; boton.className = 'pide-carta mapa-moda-va oculto'; boton.textContent = 'Mapa de la tienda'; boton.onclick = () => abreMapa(); document.getElementById('ui')?.append(boton);

  // ── La pasarela: camina sola hacia el espejo, con la cámara de frente, y da la vuelta al llegar ──
  let desfile = null;
  function desfila(a = (A.pasarela || []).find(q => q.piso === piso)) {
    const yo = mundo.capas.yo; if (!a || desfile || !yo?.cuerpo || !yo.vitrina) return false; if (mundo.vestidor?.abierta) { mundo.hoja(null); setTimeout(() => desfila(a), 80); return true; } const r = (a.rz || 0) * G; ponte(a.x, a.y, a.z, rumboDe(a.rz || 0)); const fin = enMundo(a.x - Math.sin(r) * (a.largo - 0.3), a.y + Math.cos(r) * (a.largo - 0.3), a.z);
    desfile = { fin, t: 0, llego: 0, guia: { x: fin.x, z: fin.z, vel: 1.15, rumbo: rumboDe(a.rz || 0) * G } }; jugador._mando = -99; yo.vitrina({ x: 0, y: 0.04, an: 1, al: 0.9, rumbo: desfile.guia.rumbo }); mundo.capas.sonido?.toca?.('campana', null, { vol: 0.25 }); return true;
  }
  const acabaDesfile = () => { if (!desfile) return; if (jugador.guia === desfile.guia) jugador.guia = null; desfile = null; mundo.capas.yo?.vitrina?.(null); };
  function pasaDesfile(dt) {
    const q = desfile; q.t += dt; if (mundo.vestidor?.abierta || q.t > 14 || jugador._mando > 0 && q.t > 0.5 && jugador._reloj - jugador._mando < 0.3) return acabaDesfile(); const d = Math.hypot(q.fin.x - jugador.pos.x, q.fin.z - jugador.pos.z);
    if (!q.llego && (d < 0.35 || q.t > 8)) { q.llego = q.t; jugador.guia = null; } if (!q.llego) jugador.guia = q.guia; else if (q.t - q.llego < 3.4) { if (q.t - q.llego > 0.5) mundo.capas.yo.giraVitrina(dt * 2 * Math.PI / 2.9); } else acabaDesfile();
  }

  // ── Nadie sale sin decidir ───────────────────────────────────────────────────────────────────
  const adentro = l => Math.abs(l.x) < 14.5 && l.y > -11.9 && l.y < (l.z > 10.6 && l.z < 14.6 ? 11.5 : 7.72) && l.z > -1.7 && l.z < 24.8;
  let dentro = false, piso = -1, tMira = 0, conCosas = false; const ult = new THREE.Vector3(); mundo.escena.userData.tienda = true;
  const pregunta = () => dentro && conCosas ? new Promise(r => { mundo.vestidor.salida(() => r(true)).then(() => { const v = setInterval(() => { if (!mundo.vestidor.abierta) { clearInterval(v); r(false); } }, 200); }); }) : true; if (mundo.viaje) mundo.viaje.pregunta = pregunta;
  function ofrece(q) { quitaTodo(); if (!q) return; mundo.interacciones.push(...fijos[q.i], ...q.its); } const quitaTodo = () => { for (const q of pisos) for (const l of [fijos[q.i], q.its]) { const k = l.length ? mundo.interacciones.indexOf(l[0]) : -1; if (k >= 0) mundo.interacciones.splice(k, l.length); } };
  const alMover = () => { conCosas = !!closet()?.R && closet().pendiente().length > 0; marca(); }; let oye = null;

  const api = {
    /** Hasta dónde se ve, de `p` hacia (x, z), antes de topar con ropa colgada o con los muros del piso. */
    libre(p, x, z, d, ropa = true) {
      const k = Math.max(0, piso), c = cuartos[k]; aLocal(P, p, _l); const lx = _l.x, ly = _l.y; _v.set(p.x + x, p.y, p.z + z); aLocal(P, _v, _l); const ux = _l.x - lx, uy = _l.y - ly;
      if (c) d = Math.max(0.3, Math.min(d, ux ? ((ux > 0 ? c.an : -c.an) - lx) / ux - 0.25 : d, uy ? ((uy > 0 ? c.y1 : c.y0) - ly) / uy - 0.25 : d));
      if (ropa) for (const { pos } of pisos[k].sitios) { const a = pos.x - p.x, b = pos.z - p.z, l = a * x + b * z; if (l > -0.1 && l - 0.35 < d && Math.abs(a * z - b * x) < 0.42) d = Math.max(0.3, l - 0.35); } return d;
    },
    get dentro() { return dentro; }, get piso() { return piso; }, get hayPasarela() { return (A.pasarela || []).some(a => a.piso === piso); }, exhibe, listo, aPiso, llevame, mapa: abreMapa, desfila, pisoDe, espejo, sitios: i => pisos[i].sitios, raiz,
    actualiza(dt) {
      oye ||= closet()?.alCambiar(alMover); aLocal(P, jugador.pos, _l); const d = Math.hypot(_l.x, _l.y), era = dentro;
      dentro = adentro(_l); if (era && !dentro && conCosas && !mundo.viaje?.ocupado) { jugador.libre = false; jugador.pos.copy(ult); jugador.vel.set(0, 0); jugador.velY = 0; dentro = true; if (!mundo.vestidor.abierta) mundo.vestidor.salida(() => { const v = enMundo(0, 9.2, Z[ENTRADA]); jugador.coloca(v.x, -v.z, rumboDe(0), v.y + 0.02); }); } else if (dentro && _l.y < 7.35) ult.copy(jugador.pos);
      jugador.seco = dentro && _l.z < 2; if (desfile) pasaDesfile(dt);
      if ((tMira -= dt) > 0) return; tMira = 0.2; const cerca = d < LEJOS && Math.abs(_l.z - 9) < 30, p = cerca && dentro ? Math.max(0, Z.findLastIndex(z => _l.z > z - 0.9)) : -1;
      if (p !== piso) { piso = p; ofrece(p < 0 ? null : pisos[p]); boton.classList.toggle('oculto', p < 0 || !mapa); }
      const mar = mundo.capas.mar?.mar?.u; if (mar?.uSeco && !mar.uSeco.value.z) { const c = enMundo(0, -2, 0), x = enMundo(1, -2, 0).sub(c); mar.uSeco.value.set(c.x, c.z, 14.12, 9.62); mar.uSecoEje.value.set(x.x, x.z); }      // el piso de abajo queda a la altura del mar: adentro no se dibuja agua
      if (cerca && mapa && !placas) { placas = mapa.placas(!baja); placas.visible = false; mundo.estrena(placas).then(() => { raiz.add(placas); }); }
      // Primero la entrada; ya adentro, el piso en que uno está y luego los demás
      if (cerca) { const falta = [p >= 0 ? p : ENTRADA, ENTRADA, 3, 4, 1, 5, 0].find(i => !pisos[i].g && (pisos[i].falla || 0) < 3); if (falta !== undefined && (p >= 0 || falta === ENTRADA) && !pisos.some(q => q.listo && !q.g)) { closet()?.abre().catch(() => {}); listo(falta); } }
      for (const q of pisos) if (q.g) q.g.visible = d < SE_VE && (p >= 0 ? q.i === p || (Math.hypot(_l.x, _l.y + 4) < 3.6 && Math.abs(_l.z - q.z - 1) < 3.2) : q.i === ENTRADA || (q.i > ENTRADA && _l.z > q.z - 3));
      if (placas) placas.visible = p >= 0;
    },
    desmonta() { acabaDesfile(); jugador.seco = false; quitaTodo(); velo.remove(); hoja?.remove(); mapa?.desmonta(); boton.remove(); if (mundo.viaje?.pregunta === pregunta) mundo.viaje.pregunta = null; },
  };
  return api;
}
