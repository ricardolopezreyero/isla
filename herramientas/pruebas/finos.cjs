// RLR · Isla La Encantada — Ricardo López Reyero
// Los objetos se ven finos de cerca y normales de lejos: se para frente a mesas, camas, baños y cocinas, revisa que cambien a su versión fina, que nunca se pase
// el tope de triángulos ni el de memoria, que al alejarse vuelvan a la normal y que de un conjunto fino se pueda tomar una cosa sin que quede repetida.
//   node herramientas/pruebas/finos.cjs [alta|media|baja] [lugares]
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const [, , calidad = 'alta', cuantos = '24'] = process.argv;
  const { pagina, cierra, errores } = await abre({ consulta: `solo=terreno,edificios,objetos,bebidas,platillos,yo,sonido,usos&calidad=${calidad}&captura=1&hora=12`, ancho: 320, alto: 200, tope: 200000 });
  const r = await pagina.evaluate(async cuantos => {
    mundo.corre(false); const O = mundo.capas.objetos, j = mundo.jugador, pasa = async n => { for (let i = 0; i < n; i++) { mundo.paso(0.12); await new Promise(r => setTimeout(r, 12)); } };
    const l = [], vistos = new Map(); O.todos(ref => { const [id, v] = ref.clave.split('.'); if (O.indice[id]?.fino?.[v]) { const n = vistos.get(id) || 0; if (n < 1) { vistos.set(id, n + 1); l.push(ref); } } });
    const paso = Math.max(1, l.length / cuantos), S = { lugares: 0, finos: 0, sin: [], maxTris: 0, maxGuardados: 0, maxLlamadas: 0, ms: 0, regresan: true };
    const espera = async f => { for (let k = 0; k < 40; k++) { await pasa(3); if (f()) return true; } return false; };
    const de = ref => [...O.activos].find(i => O.refDeIt(i) === ref);
    for (let k = 0; k < l.length; k += paso) {
      const ref = l[k | 0], m = ref.m.elements; j.libre = true; j.pos.set(m[12] + 0.5, m[13] + 0.9, m[14] + 0.5); S.lugares++;
      if (await espera(() => de(ref)?.fina)) S.finos++; else S.sin.push(`${ref.clave}${de(ref) ? '' : ' (no se dibuja)'}`);
      const e = O.estado(); S.maxTris = Math.max(S.maxTris, e.finas.tris); S.maxGuardados = Math.max(S.maxGuardados, e.finas.guardados); S.maxLlamadas = Math.max(S.maxLlamadas, e.llamadas); S.ms = Math.max(S.ms, e.ms.ultima);
    }
    // alejarse 6 m: nada debe quedarse fino lejos
    j.pos.y += 40; await pasa(6); S.regresan = ![...O.activos].some(i => i.fina);
    // tomar algo de un conjunto fino: lo que se queda sigue fino y sin repetir la pieza
    const con = l.find(ref => ref.clave.startsWith('lavabo_vestido')) || l[0], usos = (await (await fetch('modelos/objetos/usos.json')).json()), p = usos.puestos[con.clave].find(p => usos.cajas[p[0]]), g = p[4] * Math.PI / 180;
    const M = con.m.clone().makeRotationY(g).setPosition(p[1], p[3], -p[2]); j.pos.set(con.m.elements[12] + 0.4, con.m.elements[13] + 0.9, con.m.elements[14] + 0.4); await espera(() => de(con)?.fina);
    const tris = i => i.partes.reduce((s, q, k) => s + q.lote.malla.getGeometryRangeAt(q.gid).indexCount / 3, 0), antes = tris(de(con));
    const s = await O.aparta(con, 'prueba', M, usos.cajas[p[0]]), pieza = s.piezas.reduce((n, q) => n + q.geo.index.count / 3, 0); s.quita(); const sin = tris(de(con)), sigue = de(con).fina; s.pon(); const luego = tris(de(con));
    S.toma = { que: `${p[0]} de ${con.clave}`, antes, pieza, sin, luego, sigue };
    return S;
  }, +cuantos);
  await cierra();
  const TOPE = { alta: [320000, 900000], media: [180000, 500000], baja: [45000, 110000] }[calidad], t = r.toma, malo = [];
  const dice = (ok, a, b) => { console.log(ok ? '✓' : '✗', a, '·', b); if (!ok) malo.push(a); };
  dice(r.finos >= r.lugares * (calidad === 'baja' ? 0.5 : 0.85), 'De cerca se ven finos', `${r.finos} de ${r.lugares}${r.sin.length ? ' · no: ' + r.sin.slice(0, 8).join(', ') : ''}`);
  dice(r.maxTris <= TOPE[0], 'Triángulos finos dentro del tope', `${r.maxTris | 0} de ${TOPE[0]}`);
  dice(r.maxGuardados <= TOPE[1] * 1.15, 'Memoria de lo fino dentro del tope', `${r.maxGuardados} vértices de ${TOPE[1]}`);
  dice(r.regresan, 'Al alejarse vuelven a la normal', 'ninguno se queda fino');
  dice(t.sigue && t.pieza > 0 && Math.abs(t.antes - t.pieza - t.sin) < 1 && t.luego === t.antes, 'Tomar algo no lo repite ni lo rompe', JSON.stringify(t));
  dice(!errores.length, 'Sin errores', errores.slice(0, 4).join(' | ') || 'limpio'); console.log(`  llamadas de la capa: ${r.maxLlamadas} · revisión más lenta: ${r.ms.toFixed(1)} ms`);
  process.exit(malo.length ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });
