// RLR · Isla La Encantada — Ricardo López Reyero
// Cielo oscuro: recorre TODAS las luces de la isla y falla si alguna de afuera alumbra hacia arriba o no tiene tapa.
//   node herramientas/pruebas/luces.cjs [calidad]
//   1 · la familia: desde la fuente de cada tipo salen rayos hacia el cielo; su propia copa tiene que pararlos
//   2 · el registro (mundo.capas.luminarias.lista): tipo conocido, boca arriba del piso, cono cerrado
//   3 · las luces vivas de la escena: ninguna de punto, y los conos hacia abajo
//   4 · los edificios: de cada cosa que brilla en cada modelo, qué parte de su luz se va al cielo sin que nada la tape
// Se quedan a propósito, y por eso no cuentan: fuego y velas (con sombrero donde cabe) y las luces del fondo de las albercas.
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', TOPE_TIPO = 0.02, TOPE_MODELO = 0.05;
(async () => {
  const [, , calidad = 'baja'] = process.argv, { pagina, cierra, errores } = await abre({ consulta: `calidad=${calidad}&captura=1&gente=7&hora=22`, ancho: 320, alto: 200, tope: 600000 });
  const r = await pagina.evaluate(async ([TOPE_TIPO, TOPE_MODELO]) => {
    mundo.corre(false); for (let i = 0; i < 4; i++) mundo.paso(0.1);
    const { THREE } = mundo, U = p => new URL(p, location.href).href, L = await import(U('./js/luz/luminarias.js')), { MeshBVH } = await import(U('./lib/three-mesh-bvh.js')), { cargaModelo } = await import(U('./js/nucleo/modelos.js'));
    const mal = [], notas = [], rayo = new THREE.Ray(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), p = new THREE.Vector3(), n = new THREE.Vector3(), d = new THREE.Vector3();
    let s = 7; const az = () => (s = (s * 16807) % 2147483647) / 2147483647;
    /** Fracción de la luz de unos triángulos (P: posiciones sueltas de tres en tres; peso por triángulo) que sale a más de 5° sobre el horizonte sin chocar con `choque`. */
    const escapa = (P, peso, choque, dosCaras, N = 700) => {
      const nt = P.length / 9, suma = []; let T = 0; for (let i = 0; i < nt; i++) { a.fromArray(P, i * 9); b.fromArray(P, i * 9 + 3); c.fromArray(P, i * 9 + 6); T += b.sub(a).cross(c.sub(a)).length() * (peso ? peso[i] : 1); suma.push(T); }
      if (!T) return 0; let fuera = 0;
      for (let k = 0; k < N; k++) {
        const q = az() * T; let i = suma.findIndex(x => x >= q); if (i < 0) i = nt - 1; a.fromArray(P, i * 9); b.fromArray(P, i * 9 + 3).sub(a); c.fromArray(P, i * 9 + 6).sub(a); n.crossVectors(b, c).normalize();
        let u = az(), v = az(); if (u + v > 1) { u = 1 - u; v = 1 - v; } p.copy(a).addScaledVector(b, u).addScaledVector(c, v); if (dosCaras && az() < 0.5) n.negate();
        do d.set(az() * 2 - 1, az() * 2 - 1, az() * 2 - 1); while (d.lengthSq() > 1 || d.lengthSq() < 0.01); d.normalize().add(n).normalize(); if (d.y < 0.087) continue;      // sale como de una superficie mate
        rayo.origin.copy(p).addScaledVector(n, 0.004); rayo.direction.copy(d); if (!choque.raycastFirst(rayo, THREE.DoubleSide)) fuera++;
      }
      return fuera / N;
    };
    const sueltos = g => { const x = g.index ? g.toNonIndexed() : g; return x.attributes.position.array; };
    // 1 · la familia
    for (const t of L.NOMBRES) {
      const T = L.TIPOS[t], f = L.forma(t); if (!T.copa && t !== 'fogata') mal.push(`${t}: sin copa`); if (T.abre >= 85) mal.push(`${t}: el cono abre ${T.abre}°`); if (!f) continue;
      const P = sueltos(f.luz), C = (f.luz.index ? f.luz.toNonIndexed() : f.luz).attributes.color.array, w = []; for (let i = 0; i < P.length / 9; i++) w.push((C[i * 9] + C[i * 9 + 3] + C[i * 9 + 6]) / 3);
      const e = escapa(P, w, new MeshBVH(f.metal), true, 3000); notas.push(`${t} ${(e * 100).toFixed(1)}%`); if (e > (T.fuego ? 0.40 : TOPE_TIPO)) mal.push(`${t}: ${(e * 100).toFixed(1)}% de su luz se va hacia arriba`);
    }
    // 2 · el registro
    const lista = mundo.capas.luminarias?.lista || [], cuenta = {}, de = {}; if (lista.length < 500) mal.push(`sólo hay ${lista.length} luminarias`);
    for (const l of lista) { cuenta[l.tipo] = (cuenta[l.tipo] || 0) + 1; de[l.de] = (de[l.de] || 0) + 1; if (!(l.y > l.piso + 0.03)) mal.push(`${l.de}/${l.tipo} en ${l.x.toFixed(0)},${(-l.z).toFixed(0)}: su boca no queda arriba del piso`); if (l.alto > 16) mal.push(`${l.de}/${l.tipo} en ${l.x.toFixed(0)},${(-l.z).toFixed(0)}: a ${l.alto.toFixed(0)} m del piso`); }
    // 3 · luces vivas
    let vivas = 0; mundo.raiz.traverse(o => { if (o.isPointLight || o.isRectAreaLight) mal.push(`hay una luz que alumbra para todos lados (${o.parent?.name})`); if (o.isSpotLight) { vivas++; if (o.target.position.y >= o.position.y) mal.push('una luz viva apunta hacia arriba'); if (o.angle > 1.4) mal.push('una luz viva abre demasiado'); if (o.castShadow) mal.push('una luz viva echa sombra'); } });
    // 4 · los edificios (única excepción: la luz del mástil de los yates; de fondeados se tiene que ver de todos lados. Sale en el renglón de «se asoma»)
    const VAR = ['villa', 'villa_b', 'villa_c'], tipos = [...new Set(mundo.D.piezas.map(q => q.tipo === 'villa' ? VAR[q.variante || 0] : q.tipo))], BRILLA = /^(luz_(calida|indirecta|foco|farol|pista|botellero|cava)|linterna|pantalla_luz)$/, NO_TAPA = /^(halo|luz_|sombra|contacto|foco|agua)/; const fugas = [];
    for (const t of tipos) {
      const M = await cargaModelo(t).catch(() => null), partes = M ? [M.base, M.det, M.fino].flat().filter(Boolean) : []; if (!partes.length) { mal.push(`no se pudo revisar el modelo ${t}`); continue; }
      const todo = [], luz = {}; for (const { geo, mat } of partes) { const P = sueltos(geo); if (BRILLA.test(mat.name)) (luz[mat.name] ||= { P: [], dos: mat.side === THREE.DoubleSide }).P.push(P); if (!NO_TAPA.test(mat.name)) todo.push(P); }
      const pega = l => { const s = new Float32Array(l.reduce((x, y) => x + y.length, 0)); let o = 0; for (const x of l) { s.set(x, o); o += x.length; } return s; }, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pega(todo), 3)); const choque = new MeshBVH(g);
      for (const [m, l] of Object.entries(luz)) { const e = escapa(pega(l.P), null, choque, l.dos); if (e > 0.005) fugas.push(`${t}/${m} ${(e * 100).toFixed(1)}%`); if (e > TOPE_MODELO && !(t.startsWith('yate') && m === 'luz_farol')) mal.push(`${t}: ${(e * 100).toFixed(1)}% de «${m}» se va al cielo`); }
    }
    return { mal, notas, cuenta, de, n: lista.length, vivas, fugas, modelos: tipos.length };
  }, [TOPE_TIPO, TOPE_MODELO]);
  await cierra();
  console.log(`${r.n} luminarias de la familia:`, Object.entries(r.cuenta).sort((x, y) => y[1] - x[1]).map(([k, v]) => `${k} ${v}`).join(' · '));
  console.log('las pone:', Object.entries(r.de).sort((x, y) => y[1] - x[1]).map(([k, v]) => `${k} ${v}`).join(' · '));
  console.log('luz propia que pasa del horizonte:', r.notas.join(' · ')); console.log(`luces vivas: ${r.vivas} · modelos revisados: ${r.modelos}`, r.fugas.length ? '· se asoma algo en ' + r.fugas.join(' · ') : '');
  for (const m of [...r.mal, ...errores.slice(0, 5)]) console.log('MAL ', m);
  console.log(r.mal.length || errores.length ? `FALLA: ${r.mal.length + errores.length}` : 'bien: todas las luces de afuera miran hacia abajo'); process.exit(r.mal.length || errores.length ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(2); });
