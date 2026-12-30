// RLR · Isla La Encantada — Ricardo López Reyero
// La comida: que cada plato de la carta exista con sus cinco estados y no pese de más; que al comerlo pase por todos, se quede vacío y se lo lleven;
// que se pueda pedir otra cosa y llegue; que cambie con la hora; que lo haya en restaurante, playa, villas y yates; y que, por más mesas que haya, no
// crezca la memoria ni se dibuje en más de tres llamadas.
//   node herramientas/pruebas/platillos.cjs        no dibuja: sólo revisa lo que pasa (unos minutos)
const fs = require('fs'), path = require('path'), { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', WEB = path.resolve(__dirname, '../../web/mundo'), DIR = path.join(WEB, 'modelos/platillos'), mal = [];

// ── Los archivos ──
const lee = f => { const b = fs.readFileSync(f), n = b.readUInt32LE(12); return JSON.parse(b.subarray(20, 20 + n)); }, carta = JSON.parse(fs.readFileSync(path.join(DIR, 'platillos.json'))), ids = Object.keys(carta);
const lejos = new Set(lee(path.join(DIR, 'lejos.glb')).nodes.map(n => n.name));
for (const id of ids) for (let e = 0; e < 5; e++) {
  const f = path.join(DIR, `${id}.${e}.glb`); if (!fs.existsSync(f)) { mal.push(`${id}: falta el estado ${e}`); continue; } if (!lejos.has(`${id}.${e}`)) mal.push(`${id}.${e}: no está en lejos.glb`);
  const j = lee(f), tris = n => { const nodo = j.nodes.find(x => x.name === n); return nodo ? j.meshes[nodo.mesh].primitives.reduce((s, p) => s + j.accessors[p.indices].count / 3, 0) : 0; }, c = tris('cerca'), m = tris('medio');
  if (!c || !m) mal.push(`${id}.${e}: le falta un nivel`); if (c > 13400 || m > 4600) mal.push(`${id}.${e}: pesa de más (${c} y ${m} triángulos)`);
}
const { puestos } = JSON.parse(fs.readFileSync(path.join(WEB, 'modelos/objetos/usos.json'))), donde = {}; for (const [k, l] of Object.entries(puestos)) for (const [ob] of l) if (carta[ob]) (donde[ob] ??= new Set()).add(k.split('.')[0]);
if (ids.length < 45) mal.push(`sólo hay ${ids.length} platos`); console.log(`${ids.length} platos × 5 estados · ${Object.keys(donde).length} tienen lugar propio en ${new Set(Object.values(donde).flatMap(s => [...s])).size} conjuntos`);

(async () => {
  const { pagina, cierra, errores } = await abre({ consulta: 'solo=terreno,edificios,lejos,playa,objetos,yo,sonido,usos,platillos&calidad=media&captura=1&hora=13', ancho: 320, alto: 180, tope: 600000 });
  const r = await pagina.evaluate(async () => {
    const nada = () => mundo.camara.updateMatrixWorld(); mundo.renderer.render = nada; if (mundo.revelado) mundo.revelado.dibuja = nada; mundo.corre(false);
    const P = mundo.capas.platillos, O = mundo.capas.objetos, L = P.lote, j = mundo.jugador, V = mundo.THREE.Vector3, mal = [], ya = t => new Promise(r => setTimeout(r, t)), dt = 0.1;
    const pasa = async (seg, cada) => { for (let i = 0, n = Math.ceil(seg / dt); i < n; i++) { mundo.paso(dt); cada?.(); if (i % 20 === 19) await ya(0); } };
    const ve = async m => { const p = new V(0, 0, 0.55).applyMatrix4(m); j.libre = false; j.velY = 0; j.pos.set(p.x, p.y - 0.75, p.z); j.pos.y = j._suelo(p.x, p.z, p.y); await pasa(0.8); for (let k = 0; k < 400 && P.estado().armado !== 2; k++) { await ya(40); await pasa(0.4); } await pasa(1); };
    const una = clave => { let q = null; O.todos(x => { if (!q && x.clave.startsWith(clave)) q = x; }); return q; };

    // 1 · Hay comida en cada tipo de lugar
    const hay = {}; for (const [nombre, clave] of [['restaurante', 'puesto_servido.B'], ['playa', 'resort_mesita_palapa'], ['alberca', 'barra_puesto_playa.B'], ['villa', 'villa_terraza_centro'], ['cama', 'villa_cama_desayuno'], ['cuarto', 'mesita.C'], ['yate', 'puesto_casual.D'], ['cocina', 'cocina_pase'], ['postre', 'puesto_postre']]) { const q = una(clave); if (!q) { mal.push(`${nombre}: no hay ningún ${clave}`); continue; } await ve(q.m); const p = new V().setFromMatrixPosition(q.m), activo = () => [...O.activos].some(it => it.clave === q.clave && new V().setFromMatrixPosition(it.m).distanceTo(p) < 0.1), cuantos = () => [...P.puestas].filter(s => s.pos.distanceTo(p) < 1.6).length;
      for (let k = 0; k < 150 && !activo(); k++) { await ya(200); await pasa(0.3); } if (!activo()) { mal.push(`${nombre}: el conjunto ${q.clave} nunca se acercó (la cámara quedó a ${mundo.camara.position.distanceTo(p).toFixed(1)} m)`); continue; } await pasa(1.2);      // primero baja el conjunto; ya puesto, la comida tiene un segundo para salir
      const n = cuantos(); hay[nombre] = n; if (!n) mal.push(`${nombre}: la mesa está sin comida (${q.clave})`); }
    // 2 · Cada plato pasa por sus estados, queda vacío y se lo llevan
    const casa = una('puesto_servido.B'); await ve(casa.m); const m = new mundo.THREE.Matrix4().makeTranslation(j.pos.x, j.pos.y + 0.8, j.pos.z - 0.5); let bien = 0; const V0 = L.malla._maxVertexCount;
    for (const id of Object.keys(P.carta)) {
      const s = P.sirve(id, m, 'prueba:' + id, true), vio = []; await pasa(0.5); if (!s.h) { mal.push(`${id}: no se dibuja`); continue; } const mira = () => { if (s.h && vio[vio.length - 1] !== s.h.e) vio.push(s.h.e); };
      for (let k = 0; k < 4; k++) { if (!P.textoDe(s)) mal.push(`${id}: no ofrece la mordida ${k + 1}`); if (!P.usa(s)) mal.push(`${id}: no se dejó comer en la mordida ${k + 1}`); await pasa(3.6, mira); }
      if (vio.join() !== '0,1,2,3,4') mal.push(`${id}: pasó por ${vio.join()}`); if (s.c.estado !== 'acabado') mal.push(`${id}: no se acabó`); s.c.vence = 0; s.sin = 99; P.consumos.retira(s.c); await pasa(0.2); if (s.h) mal.push(`${id}: no se lo llevaron`); else bien++; P.levanta('prueba:' + id);
    }
    // 3 · En una mesa de verdad: acabar, que el reloj lo recoja, pedir otra cosa y que llegue
    const s = P.cerca.filter(x => x.h && !x.gente && !x.va.fijo && x.d2 < 6).sort((a, b) => a.d2 - b.d2)[0], era = s?.que; if (!s) mal.push('no hay un plato a la mano en el restaurante');
    else {
      if (!mundo.interacciones.includes(s.it)) mal.push('el plato de la mesa no sale en la lista de lo que se puede usar'); for (let k = 0; k < 4; k++) { P.usa(s); await pasa(3.6); } j.rumbo += Math.PI; await pasa(40); if (s.c.estado !== 'retirado' || s.h) mal.push(`nadie recogió el plato vacío (${s.c.estado})`);
      if (!/^Pedir/.test(P.textoDe(s))) mal.push('no ofrece otra cosa de la carta'); P.usa(s); await pasa(45); if (s.c.estado !== 'servido' || !s.h) mal.push(`lo que se pidió no llegó (${s.c.estado})`); if (s.que === era) mal.push('trajeron lo mismo'); if (s.c.va) mal.push('llegó mordido');
    }
    // 4 · Según la hora
    const lejos = j.pos.clone(), horas = {}; for (const [h, nombre] of [[9, 'desayuno'], [13.5, 'comida'], [20.5, 'cena']]) { mundo.amb.fijaHora(h); j.pos.x += 400; await pasa(1.2); j.pos.copy(lejos); await pasa(1.6); const l = [...P.puestas].filter(x => !x.va.fijo && !x.libre && x.c.vez === 0 && !x.c.va); horas[nombre] = new Set(l.map(x => x.que)).size; for (const x of l) if (!P.carta[x.que].sirve.includes(P.momentoDe(mundo.amb.hora)) && !['botana', 'centro', 'postre'].includes(P.carta[x.que].clase)) mal.push(`a las ${h}: ${x.que}`); }
    // 5 · Lo que cuesta
    const N = mundo.calidad.platillos, e = P.estado(); if (L.malla._maxVertexCount !== V0) mal.push('el lote creció'); if (e.copias > N.cuantos || e.cerca > N.cerca || e.medio > N.medio) mal.push('se pasó de sus lugares ' + JSON.stringify(e));
    let mallas = 0; L.grupo.traverseVisible(o => { if (o.isMesh) mallas++; }); if (mallas > 3) mal.push(`se dibuja en ${mallas} llamadas`);
    return { mal, hay, bien, horas, estado: e, mallas };
  });
  await cierra(); mal.push(...r.mal, ...errores); console.log(`en cada lugar: ${JSON.stringify(r.hay)} · comidos completos: ${r.bien} de ${ids.length} · platos distintos por hora: ${JSON.stringify(r.horas)} · ${r.mallas} mallas · ${JSON.stringify(r.estado)}`);
  for (const x of [...new Set(mal)].slice(0, 40)) console.log('  ✗', x); console.log(mal.length ? 'FALLÓ' : 'BIEN'); process.exit(mal.length ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 800)); process.exit(1); });
