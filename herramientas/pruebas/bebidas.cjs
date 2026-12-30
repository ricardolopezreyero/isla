// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Las bebidas se toman, se acaban y alguien las recoge? Sin medir velocidad: sólo revisa lo que pasa.
//   1. La tabla (data/bebidas.json): cien o más, sin repetirse, con vaso, adornos, zona y hora que existan, y su copia de la web al día.
//   2. Cada una se sirve, pasa por sus seis alturas (llena y tras cada sorbo) y el nivel NUNCA sube solo; ningún modelo pesa de más.
//   3. En el mundo: el vaso de una mesa se ofrece, se le toma hasta acabarlo, alguien del servicio lo levanta, ofrece otro y lo trae lleno.
//   4. Lejos, sin nadie: el reloj da el mismo resultado. Y al irse no queda ni una copia dibujada.
//   node herramientas/pruebas/bebidas.cjs [baja|media|alta]
const fs = require('fs'), path = require('path'), { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', RAIZ = path.resolve(__dirname, '../..');
(async () => {
  const calidad = process.argv[2] || 'baja', mal = [], tabla = JSON.parse(fs.readFileSync(`${RAIZ}/data/bebidas.json`)), L = tabla.bebidas;
  if (L.length < 100) mal.push(`sólo hay ${L.length} bebidas`); if (JSON.stringify(tabla) !== JSON.stringify(JSON.parse(fs.readFileSync(`${RAIZ}/web/mundo/datos/bebidas.json`)))) mal.push('la copia de la web no está al día: fabrica_objetos.py --familia bebidas');
  for (const k of ['id', 'nombre', 'texto']) if (new Set(L.map(b => b[k])).size !== L.length) mal.push(`hay ${k} repetido`);
  for (const b of L) { if (!b.capas?.every(([t, c]) => t >= 0 && t <= 1 && /^#[0-9a-f]{6}$/i.test(c))) mal.push(`${b.id}: colores mal escritos`); if (!b.zonas?.length || !b.horas || /[^mdan]/.test(b.horas)) mal.push(`${b.id}: sin zona u hora`); }
  const { pagina, cierra, errores } = await abre({ consulta: `solo=terreno,edificios,lejos,caminos,playa,luces,objetos,gente,yo,bebidas,usos&calidad=${calidad}&captura=1&gente=7&hora=18.5`, ancho: 320, alto: 180, tope: 900000 });
  const r = await pagina.evaluate(async () => {
    const mira = () => mundo.camara.updateMatrixWorld(); mundo.renderer.render = mira; if (mundo.revelado) mundo.revelado.dibuja = mira; mundo.corre(false);
    const B = mundo.capas.bebidas, { VASOS } = await import('./js/objetos/bebidas_vasos.js'), { ADORNOS } = await import('./js/objetos/bebidas_adornos.js'), { moldea } = await import('./js/objetos/bebidas_molde.js'), { Consumos } = await import('./js/objetos/consumo.js');
    const mal = [], V = mundo.THREE.Vector3, M = new mundo.THREE.Matrix4().makeTranslation(0, -300, 0), ya = t => new Promise(r => setTimeout(r, t)), dt = 1 / 30, j = mundo.jugador, sal = {};
    if (!B) return { mal: ['la capa de bebidas no se montó'] };
    // ── cada una, sola ──
    const lote = B.lote, n0 = lote.n; let reloj = 0, tris = 0, max = ['', 0], lig = 0; const C = new Consumos(() => reloj);
    for (const b of B.lista) {
      if (!VASOS[b.vaso]) { mal.push(`${b.id}: no existe el vaso ${b.vaso}`); continue; } for (const a of b.adornos || []) if (!ADORNOS[a.split(' ')[0]] && !/media|gajo|piña|pina/.test(a)) sal.raros = (sal.raros || 0) + 1;
      const f = moldea(b, true, 1), l = moldea(b, false, 1); tris += f.tris; lig = Math.max(lig, l.tris); if (f.tris > max[1]) max = [b.id, f.tris]; if (f.A.attributes.position.count > 5600 || f.B.attributes.position.count > 3400 || f.A.index.count > 26500 || f.B.index.count > 16000) mal.push(`${b.id}: el modelo fino no cabe en su lugar`);
      const h = lote.pon(b.id, M); if (!h) { mal.push(`${b.id}: no cupo`); continue; } const c = C.abre(b.id, { clase: b.clase === 'shot' ? 'shot' : 'bebida', que: b.id }), alturas = [lote.altura(h)]; let q = c.queda, y = alturas[0];
      for (let s = 0; s < c.porciones; s++) { if (!C.toma(c)) mal.push(`${b.id}: no se deja tomar el sorbo ${s + 1}`); if (C.toma(c)) mal.push(`${b.id}: dos sorbos a la vez`); for (let k = 0; k < 90; k++) { reloj += dt; C.avanza(dt); if (c.queda > q + 1e-9) mal.push(`${b.id}: el nivel subió solo`); q = c.queda; lote.nivel(h, c.queda); const a = lote.altura(h); if (a > y + 1e-9) mal.push(`${b.id}: la altura subió sola`); y = a; } alturas.push(y); }
      if (new Set(alturas.map(a => a.toFixed(5))).size !== c.porciones + 1) mal.push(`${b.id}: no pasa por sus ${c.porciones + 1} alturas (${alturas.map(a => (a * 100).toFixed(1))})`);
      if (c.estado !== 'acabado' || c.queda > 0.06 || c.queda <= 0) mal.push(`${b.id}: no se acabó (${c.estado}, ${c.queda})`); for (let k = 0; k < 500 && c.estado !== 'retirado'; k++) { reloj += dt; C.avanza(dt); } if (c.estado !== 'retirado') mal.push(`${b.id}: nadie se la lleva`);
      C.pide(c); for (let k = 0; k < 600 && c.estado !== 'servido'; k++) { reloj += dt; C.avanza(dt); } if (c.estado !== 'servido' || c.queda !== 1) mal.push(`${b.id}: no trajeron otra`); lote.quita(h);
    }
    if (lote.n !== n0) mal.push(`quedaron ${lote.n - n0} copias de más`); Object.assign(sal, { bebidas: B.lista.length, tris: Math.round(tris / B.lista.length), max, lig });
    // ── en el mundo ──
    const pasa = async (seg, f) => { for (let i = 0, l = Math.ceil(seg / dt); i < l; i++) { mundo.paso(dt); if (f?.()) return true; if (i % 30 === 29) await ya(1); } return false; };
    // Se para junto al vaso, del primer lado desde donde sí se alcanza
    const ve = async s => { for (let g = 0; g < 12; g++) { const x = s.pos.x + Math.cos(g * 0.524) * 0.72, z = s.pos.z + Math.sin(g * 0.524) * 0.72, y = j._suelo(x, z, s.pos.y - 0.2); if (s.pos.y - y < 0.3 || s.pos.y - y > 1.35) continue; j.libre = false; j.velY = 0; j.pos.set(x, y, z); j.rumbo = Math.atan2(s.pos.x - x, -(s.pos.z - z)); j.incl = -0.6; await pasa(0.8); if (mundo.interacciones.includes(s.it)) return true; } return false; };
    const equipo = mundo.capas.gente.personas.filter(o => o.staff && !o.horario && o.modo === 'pie' && /meser|barten|mayordom|sobrecargo/.test(o.oficio || o.persona?.oficio || '')); sal.equipo = equipo.length; sal.servicios = [];
    // Dónde hay alguien que atienda con un vaso a menos de doce metros y en el mismo piso
    const pares = [], m4 = new mundo.THREE.Matrix4(), p3 = new V(); mundo.capas.objetos.todos(ref => { if (ref.oculto) return; const l = B.lugaresDe(ref.clave); if (!l) return; p3.setFromMatrixPosition(m4.multiplyMatrices(ref.m, l[l.length - 1].m)); for (const o of equipo) { const d = o.pos.distanceTo(p3); if (d < 12 && p3.y - o.pos.y > 0.2 && p3.y - o.pos.y < 1.6) pares.push({ o, p: p3.clone(), d, clave: ref.clave }); } });
    pares.sort((a, b) => a.d - b.d); sal.pares = pares.length;
    let hechos = 0, reloj_ = 0, intentos = 0; const vistas = new Set();
    for (const { o, p, clave } of pares) {
      if (hechos >= 4 || intentos >= 10) break; if (vistas.has(o) || vistas.has(clave)) continue; vistas.add(o); vistas.add(clave); intentos++; j.libre = true; j.pos.set(p.x + 1.2, p.y + 0.4, p.z + 1.2); await pasa(1.5); for (let k = 0; k < 40 && ![...B.puestas].some(s => s.d2 < 16); k++) { await ya(150); await pasa(0.4); }
      const l = [...B.puestas].filter(s => !s.gente && s.c.estado === 'servido' && B.de.get(s.que).clase !== 'agua' && s.pos.distanceTo(p) < 5).sort((a, b) => a.pos.distanceTo(p) - b.pos.distanceTo(p)).slice(0, 4); let s = null; for (const x of l) if (!s && await ve(x) && x.h) s = x; if (!s) { sal.tapados = (sal.tapados || 0) + 1; continue; }
      if (!/sorbo/.test(s.it.texto())) mal.push(`el aviso dice «${s.it.texto()}»`);
      let q = 1; for (let k = 0; k < s.c.porciones; k++) { s.it.accion(); if (!s.mia) mal.push(`${s.que}: no se levanta al tomarle`); await pasa(3, () => { if (s.h && s.h.queda > q + 1e-6) mal.push(`${s.que}: el nivel subió en la mano`); if (s.h) q = s.h.queda; }); if (s.mia || s.base) mal.push(`${s.que}: no regresó a la mesa`); }
      if (s.c.estado !== 'acabado') { mal.push(`${s.que}: cinco sorbos y no se acaba`); continue; } if (!/otro/i.test(s.it.texto())) mal.push('no ofrece pedir otro');
      const fue = await pasa(14, () => s.tarea || s.c.estado === 'retirado') && !!s.tarea, quien = s.tarea?.o, casa = quien?.pos.clone(); if (fue) { let ofrecio = false, fases = '', f0 = ''; await pasa(60, () => { const f = quien.mandado?.fase; if (f !== f0) { f0 = f; fases += ' ' + f; } if (s.ofrece && !ofrecio) { ofrecio = true; s.it.accion(); } return s.c.vez > 0; }); if (/^( va| casa| undefined)+$/.test(fases)) { reloj_++; await pasa(40, () => s.c.estado !== 'acabado'); if (s.c.estado === 'acabado') mal.push(`${s.que}: nadie llegó y el reloj no se lo llevó`); continue; }      // no hubo por dónde pasar
        if (s.c.vez < 1 || s.c.queda !== 1) mal.push(`${quien.oficio}: no trajo el otro (${s.c.estado}, a ${casa.distanceTo(s.pos).toFixed(1)} m:${fases})`); if (!ofrecio) sal.sinOfrecer = (sal.sinOfrecer || 0) + 1; await pasa(40, () => !quien.mandado); if (quien.mandado) mal.push(`${quien.oficio}: no regresó a su lugar (${quien.mandado.fase})`); else if (quien.modo === 'pie' && quien.pos.distanceTo(casa) > 0.8) mal.push(`${quien.oficio}: quedó en otro lado (a ${quien.pos.distanceTo(casa).toFixed(1)} m, ${fases})`); hechos++; sal.servicios.push(`${quien.oficio} · ${s.que} · a ${casa.distanceTo(s.pos).toFixed(1)} m`); if (s.c.vez && s.h && s.it.texto() === '') mal.push('el vaso nuevo no se ofrece'); }
      else { await pasa(70, () => s.c.estado === 'retirado'); if (s.c.estado !== 'retirado') mal.push(`${s.que}: ni el servicio ni el reloj se lo llevaron`); reloj_++; }
    }
    sal.hechos = hechos; sal.reloj = reloj_; if (!hechos) mal.push('ningún mesero alcanzó a servir'); sal.estado = B.estado();
    j.libre = true; j.pos.set(0, 260, 2600); await pasa(3); if (B.puestas.size) mal.push(`al irse quedan ${B.puestas.size} vasos puestos`); if (mundo.interacciones.some(i => i.trago)) mal.push('al irse sigue el aviso'); sal.quedan = lote.n;
    return { mal, sal };
  });
  mal.push(...r.mal); const s = r.sal || {};
  console.log(`${s.bebidas} bebidas · de cerca ${s.tris} triángulos en promedio (la que más, ${s.max}) · de lejos hasta ${s.lig}`); console.log(`servicios completos: ${s.hechos} (${(s.servicios || []).join('; ')}) · por reloj: ${s.reloj} · equipo que atiende: ${s.equipo}, con ${s.pares} vasos a la mano`); console.log(JSON.stringify(s.estado), s.sinOfrecer || '', s.tapados || '');
  for (const m of [...new Set(mal)].slice(0, 30)) console.log('✗', m); if (errores.length) console.log('errores:', errores.slice(0, 8));
  await cierra(); const bien = !mal.length && !errores.length; console.log(bien ? '✓ las bebidas se toman, se acaban y se recogen' : '✗ hay algo que no'); process.exit(bien ? 0 : 1);
})().catch(e => { console.error(String(e).slice(0, 900)); process.exit(2); });
