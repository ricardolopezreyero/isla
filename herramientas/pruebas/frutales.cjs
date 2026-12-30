// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Cumplen los frutales lo que se pidió? 594 árboles, 99 de cada tipo, 33 lugares de fruta en cada uno, siempre. Arranca varias, adelanta el reloj y
// comprueba los tiempos exactos (3:33 vacío, 33 segundos creciendo), que la nueva salga en el mismo punto al milímetro, que dos frutas del mismo árbol
// lleven cada una su cuenta y que alejarse no las cambie. Que ningún árbol caiga en camino, edificio, agua o arena, ni pegado a otro tronco. Y a mano:
// que el aviso ofrezca la fruta que se mira, que llegue a la mano, que se coma en bocados y se pueda soltar.
//   node herramientas/pruebas/frutales.cjs [alta|media|baja]        no dibuja: sólo revisa lo que pasa
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const { pagina, cierra, errores, carga } = await abre({ consulta: `sin=mar,luces,arena,arrecife,espejos,pasto,objetos,brisa,agua,lejos,gente,fauna,yo,charla,entre_ellos,sonido,usos,buceo&calidad=${process.argv[2] || 'baja'}&captura=1&hora=11`, ancho: 320, alto: 180, tope: 900000 });
  const r = await pagina.evaluate(async () => {
    const mira = () => mundo.camara.updateMatrixWorld(); mundo.renderer.render = mira; if (mundo.revelado) mundo.revelado.dibuja = mira; mundo.corre(false);
    const F = mundo.capas.frutales, veg = mundo.capas.vegetacion, j = mundo.jugador, V = mundo.THREE.Vector3, mal = [], ya = t => new Promise(r => setTimeout(r, t)), n = F.arboles.length, S = veg.siembra;
    const pasa = async (seg, dt = 1 / 30) => { for (let i = 0, l = Math.ceil(seg / dt); i < l; i++) mundo.paso(dt); await ya(1); }, dif = (a, b) => a.distanceTo(b) * 1000;
    // 1) Cuántos
    const por = {}; for (const a of F.arboles) por[a.tipo] = (por[a.tipo] || 0) + 1; if (n !== 594) mal.push(`hay ${n} árboles, no 594`); for (const t of F.TIPOS) if (por[t.id] !== 99) mal.push(`${t.id}: ${por[t.id]}, no 99`);
    for (let a = 0; a < n; a++) { if (F.lugares(a) !== 33) mal.push(`el árbol ${a} tiene ${F.lugares(a)} lugares`); let llenos = 0; for (let k = 0; k < 33; k++) if (F.como(a, k) === 'lista') llenos++; if (llenos !== 33) mal.push(`el árbol ${a} empieza con ${llenos}`); }
    let juntas = 9, abajo = 9, arriba = 0; const p = [], suelo = mundo.altura; for (let a = 0; a < n; a++) { const q = F.arboles[a]; for (let k = 0; k < 33; k++) { p[k] = F.donde(a, k, p[k] || new V()); const h = p[k].y - q.y; abajo = Math.min(abajo, h); arriba = Math.max(arriba, h); for (let i = 0; i < k; i++) juntas = Math.min(juntas, p[k].distanceTo(p[i])); } } if (juntas < 0.05) mal.push('hay frutas encimadas a ' + juntas.toFixed(3)); if (abajo < 0.8 || arriba > 2.6) mal.push(`frutas de ${abajo.toFixed(2)} a ${arriba.toFixed(2)} m: fuera de alcance`);
    // 2) Dónde
    let orilla = 99, muro = 99, tronco = 99, bajo = 99; const M = new Map(); for (let i = 0; i < S.x.length; i++) { const sp = veg.formas[S.cual[i]]; if (sp.clase !== 'arbol') continue; const k = Math.floor(S.x[i] / 8) * 4096 + Math.floor(S.z[i] / 8); let l = M.get(k); if (!l) M.set(k, l = []); l.push(i); }
    for (const a of F.arboles) {
      const e = a.x, nn = -a.z, d = veg.suelo.distCalle(e, nn); orilla = Math.min(orilla, d); bajo = Math.min(bajo, suelo(e, nn)); if (d < 1.2) mal.push(`${a.tipo} en el camino (${e | 0}, ${nn | 0})`); if (suelo(e, nn) < 1.5 || veg.suelo.arena(e, nn) > 0.2 || veg.suelo.roca(e, nn) > 0.45) mal.push(`${a.tipo} en agua, arena o roca (${e | 0}, ${nn | 0})`); if (veg.suelo.despejado(e, nn)) mal.push(`${a.tipo} donde se pidió dejar libre (${e | 0}, ${nn | 0})`);
      const copa = veg.formas[S.cual[a.planta]].copa; for (const m of [0, 1, 2, 3, 4]) if (veg.suelo.enHuellas(veg.suelo.huellasCerca(e, nn, 9), e, nn, m)) { muro = Math.min(muro, m - 1); break; } if (veg.suelo.enHuellas(veg.suelo.huellasCerca(e, nn, 9), e, nn, copa + 1.6)) mal.push(`${a.tipo} encima de un edificio o a menos de 2 m (${e | 0}, ${nn | 0})`);
      const ci = Math.floor(a.x / 8), cj = Math.floor(a.z / 8); for (let x = -1; x <= 1; x++) for (let z = -1; z <= 1; z++) for (const i of M.get((ci + x) * 4096 + cj + z) || []) if (i !== a.planta) tronco = Math.min(tronco, Math.hypot(S.x[i] - a.x, S.z[i] - a.z));
    }
    if (tronco < 1.0) mal.push(`un frutal quedó a ${tronco.toFixed(2)} m de otro tronco`);
    // 3) Los tiempos, con el reloj detenido
    const R = F.reloj, t0 = 1000; R.fija(t0); let avisos = 0; const deja = F.al('arrancar', q => { avisos++; if (q.hora < t0 || !q.tipo) mal.push('el aviso de arrancar llegó incompleto'); }); let peor = 0;
    for (const a of [0, 101, 202, 303, 404, 593]) {
      const [k1, k2] = [a % 33, (a * 7 + 5) % 33]; const era = F.donde(a, k1, new V()), T = R.ahora(); if (!F.arranca(a, k1)) mal.push(`no se pudo arrancar ${a}/${k1}`); if (F.arranca(a, k1)) mal.push('se arrancó dos veces la misma'); if (F.como(a, k1) !== 'vacia' || F.como(a, k2) !== 'lista') mal.push('se fue otra fruta, no la que era');
      R.fija(T + 50); F.arranca(a, k2); const ve = (t, k, que, u) => { R.fija(T + t); mundo.paso(1 / 30); const c = F.como(a, k), v = F.crecida(a, k); if (c !== que || (u !== undefined && Math.abs(v - u) > 1e-6)) mal.push(`árbol ${a}, a los ${t} s: ${c} ${v.toFixed(4)}, y debía estar ${que}${u !== undefined ? ' ' + u : ''}`); };
      ve(212.9, k1, 'vacia', 0); ve(213.0, k1, 'creciendo', 0); if (F.arranca(a, k1)) mal.push('se pudo arrancar una que está creciendo'); ve(229.5, k1, 'creciendo', 0.5); ve(245.9, k1, 'creciendo'); ve(246.0, k1, 'lista', 1); ve(246.0, k2, 'vacia', 0); ve(262.9, k2, 'vacia', 0); ve(263.0, k2, 'creciendo', 0); ve(296.0, k2, 'lista', 1);
      const es = F.donde(a, k1, new V()); peor = Math.max(peor, dif(era, es)); R.fija(T + 300);
    }
    deja(); if (avisos !== 12) mal.push(`llegaron ${avisos} avisos de arrancar, no 12`); if (peor > 1) mal.push(`la nueva salió a ${peor.toFixed(2)} mm de donde estaba`);
    // Irse lejos y volver: la cuenta siguió, y el lugar es el mismo
    const A = F.arboles[0], T1 = R.ahora(), antes = F.donde(0, 3, new V()); j.pos.set(A.x + 2, A.y, A.z); await pasa(0.3); F.arranca(0, 3); j.pos.set(A.x + 900, 60, A.z + 900); j.libre = true; await pasa(0.5); R.fija(T1 + 220); await pasa(0.3); if (F.como(0, 3) !== 'creciendo') mal.push('al irse lejos se detuvo la cuenta'); j.libre = false; j.pos.set(A.x + 2, A.y, A.z); await pasa(0.3); R.fija(T1 + 246); await pasa(0.1); if (F.como(0, 3) !== 'lista' || dif(antes, F.donde(0, 3, new V())) > 1) mal.push('al volver no estaba su fruta en su lugar');
    // La pestaña dormida: un solo cuadro después de una hora
    F.arranca(0, 4); R.adelanta(3600); mundo.paso(1 / 30); if (F.como(0, 4) !== 'lista') mal.push('después de dormir una hora la fruta no había crecido');
    // 4) A mano: mirar, arrancar, comer y soltar
    let lejosDe = -1;
    const alMirar = async (a, k) => { const v = F.donde(a, k, new V()), q = F.arboles[a]; let dx = v.x - q.x, dz = v.z - q.z; const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l; j.libre = false; j.nadando = false; j.velY = 0; const x = v.x + dx * 0.75, z = v.z + dz * 0.75; j.pos.set(x, suelo(x, -z), z); const oj = j.pos.y + j.ojos; j.rumbo = Math.atan2(v.x - x, -(v.z - z)); j.incl = Math.atan2(v.y - oj, 0.75); if (lejosDe !== a) { lejosDe = a; mundo.paso(0.01); mundo.paso(0.01); j.pos.set(x, suelo(x, -z), z); } F.busca(); return F.mira.que === 'fruta' && F.mira.a === a && F.mira.k === k; };
    const comidas = []; let bien = 0, intentos = 0; for (const t of F.TIPOS) {
      const a = F.arboles.findIndex((q, i) => i > 20 && q.tipo === t.id); let k = 0, ok = 0; for (let i = 0; i < 33; i++) { intentos++; if (await alMirar(a, i)) { ok++; k = i; } } bien += ok; if (ok < 25) mal.push(`${t.id}: sólo ${ok} de 33 frutas se dejan escoger al mirarlas`); await alMirar(a, k);
      if (F.aviso.texto() !== 'Arrancar ' + t.la) mal.push(`${t.id}: el aviso dice «${F.aviso.texto()}»`); F.aviso.accion(); if (!F.mano || F.como(a, k) !== 'vacia') { mal.push(`${t.id}: no llegó a la mano`); continue; } if (await alMirar(a, k)) mal.push('con algo en la mano ofrece otra'); await pasa(0.7); j.incl = 0; F.busca(); let vueltas = 0; const dijo = [];
      while (F.mano && vueltas++ < 9) { F.busca(); const q = F.aviso.texto(); if (q) { dijo.push(q); F.aviso.accion(); } await pasa(3.6); } if (F.mano) mal.push(`${t.id}: no se acaba nunca`); comidas.push(t.id + ': ' + dijo.join(' · '));
    }
    { const a = 60; await alMirar(a, 0); const k = F.mira.k; if (F.mira.que === 'fruta') { const b = F.mira.a; F.aviso.accion(); await pasa(0.7); j.incl = -1.1; F.busca(); if (!F.aviso.texto().startsWith('Soltar')) mal.push('mirando al piso no ofrece soltarla'); F.aviso.accion(); await pasa(1.5); if (F.mano || !F.piso.hay) mal.push('no se soltó'); if (Math.abs(F.tirada.position.y - F.piso.suelo) > 0.02) mal.push('lo que se soltó no llegó al piso'); F.busca(); await alMirar(b, k); if (F.mira.que === 'fruta' && F.como(F.mira.a, F.mira.k) === 'vacia' && !/Aquí mismo/.test(F.aviso.texto())) mal.push('el lugar vacío no avisa que ahí sale otra'); await pasa(80, 0.25); if (F.piso.hay) mal.push('lo tirado se quedó para siempre'); } }
    // Nada nuevo por cuadro: 600 cuadros caminando entre árboles
    const cuadros = 600, m0 = performance.memory?.usedJSHeapSize; for (let i = 0; i < cuadros; i++) { F.actualiza(1 / 60, i / 60); } const kb = m0 ? (performance.memory.usedJSHeapSize - m0) / 1024 / cuadros : 0;
    return { mal: mal.slice(0, 30), total: mal.length, n, por, juntas: +juntas.toFixed(3), frutasDe: [+abajo.toFixed(2), +arriba.toFixed(2)], orilla: +orilla.toFixed(2), muro, tronco: +tronco.toFixed(2), bajo: +bajo.toFixed(1), peor, escoge: `${bien}/${intentos}`, comidas, kbPorCuadro: +kb.toFixed(2) };
  });
  await cierra();
  console.log(`${r.n} árboles (${Object.entries(r.por).map(([k, v]) => k + ' ' + v).join(', ')}) · carga ${carga.toFixed(0)} s`);
  console.log(`frutas de ${r.frutasDe.join(' a ')} m del suelo, la pareja más junta a ${r.juntas} m · del tronco a la orilla del camino ≥ ${r.orilla} m · del tronco al edificio ≥ ${r.muro} m · a otro tronco ≥ ${r.tronco} m · terreno ≥ ${r.bajo} m`);
  console.log(`la nueva sale a ${r.peor.toFixed(3)} mm de la que se arrancó · al mirarlas se escogen bien ${r.escoge} · ${r.kbPorCuadro} KB por cuadro`); for (const c of r.comidas) console.log('  ' + c);
  for (const m of r.mal) console.log('  ! ' + m); for (const e of errores) console.log('  ! error: ' + e);
  const ok = !r.total && !errores.length; console.log(ok ? 'BIEN: los frutales cumplen.' : `MAL: ${r.total} cosas.`); process.exit(ok ? 0 : 1);
})().catch(e => { console.error(String(e).slice(0, 700)); process.exit(1); });
