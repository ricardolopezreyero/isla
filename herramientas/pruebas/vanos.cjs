// RLR · Isla La Encantada — Ricardo López Reyero
// Cortinas, velos, persianas y ventanales: que cada uno tenga sus dos botoneras a la mano y libres de estorbos, que abran, cierren, se detengan y se
// queden a la mitad como se pidió, que el cristal cerrado no se atraviese y que todo se recuerde.
//   node herramientas/pruebas/vanos.cjs                      sólo revisa los modelos (no abre navegador)
//   ISLA_GPU=1 node herramientas/pruebas/vanos.cjs prueba     además los usa en el mundo
//   node herramientas/pruebas/vanos.cjs estudio <carpeta> [modelos]     (ZONAS=e101,salon para unas nada más) un edificio solo, sin la isla (rápido): cada cuarto a 0, 50 y 100 %, el motor y sus botones
//   ISLA_GPU=1 node herramientas/pruebas/vanos.cjs fotos <carpeta> [modelos] [hora]     abierto, a la mitad, cerrado y su botonera
const fs = require('fs'), path = require('path');
const _RLR = 'Ricardo López Reyero', RAIZ = path.join(__dirname, '..', '..'), ind = JSON.parse(fs.readFileSync(path.join(RAIZ, 'web/mundo/modelos/indice.json')));
const mal = [], cuenta = {}; let botoneras = 0; const con = [];
const PEGADO = /cuadro|espejo|tv|repisa|gancho|ventila|secadora|chapa|contacto|aplique|arbotante|telefono/;
for (const [nombre, m] of Object.entries(ind)) {
  const v = m.anclas?.vano || [], b = m.anclas?.mando || []; if (!v.length && !b.length) continue; con.push(nombre); botoneras += b.length;
  for (const a of v) {
    cuenta[a.tipo] = (cuenta[a.tipo] || 0) + 1; const n = b.filter(q => q.zona === a.zona && q.de.split(',').includes(a.tipo) && Math.abs(q.z - a.z) < 2.4).length;
    if (n < 2) mal.push(`${nombre} · ${a.zona}: ${a.tipo} con ${n} botoneras (deben ser 2)`);
  }
  // los cuartos repetidos viven en su propio archivo: que no se quede uno con las cortinas de antes
  for (const n of new Set((m.anclas.modulo || []).map(q => q.modelo))) if (!fs.readFileSync(path.join(RAIZ, `web/mundo/modelos/${n}.glb`)).includes('vidrio_corre')) mal.push(`${nombre}: el cuarto «${n}» trae cortinas viejas (falta fabrica.py ${n})`);
  for (const q of b) {
    const ancho = 0.055 * q.de.split(',').length + 0.01, r = q.rz * Math.PI / 180, dx = Math.cos(r), dy = Math.sin(r);
    for (const [clase, medio] of [['apagador', 0.06], ['espejo', 0.3], ['conjunto', 0.15]]) for (const a of m.anclas[clase] || []) {
      if (clase === 'conjunto' && !PEGADO.test(a.id)) continue; const ex = a.x - q.x, ey = a.y - q.y, u = Math.abs(ex * dx + ey * dy), n = Math.abs(ey * dx - ex * dy);
      if (n < 0.1 && Math.abs(a.z - q.z) < 0.16 && u < ancho + medio) mal.push(`${nombre} · ${q.zona}: la botonera topa con ${a.id || clase} (${q.x}, ${q.y})`);
    }
  }
}
console.log(`${Object.entries(cuenta).map(([k, n]) => `${n} ${k}`).join(' · ')} y ${botoneras} botoneras en ${con.length} modelos: ${con.join(', ')}`);
const fin = () => {  for (const m of mal) console.log('✗', m); console.log(mal.length ? '✗ hay vanos que no' : '✓ todos los vanos completos'); process.exit(mal.length ? 1 : 0); };
const [que, carpeta, solo, hora] = process.argv.slice(2);
(async () => {
  if (!que) return fin();
  if (que === 'estudio') {
    const { sirve, lanza } = require('./navegador.cjs'), srv = await sirve(), nav = await lanza(); fs.mkdirSync(carpeta, { recursive: true });
    for (const n of (solo ? solo.split(',') : con)) {
      const p = await nav.newPage({ viewport: { width: +process.env.ANCHO || 960, height: (+process.env.ANCHO || 960) * 0.64 | 0 } });
      p.on('pageerror', e => mal.push(`${n}: ${String(e).slice(0, 200)}`)); p.on('console', m => { if (m.type() === 'error') mal.push(`${n}: ${m.text().slice(0, 900)}`); });
      await p.route('**/vanos.html*', r => r.fulfill({ contentType: 'text/html', body: fs.readFileSync(path.join(__dirname, 'vanos.html')) }));
      await p.goto(`http://127.0.0.1:${srv.address().port}/mundo/vanos.html?modelo=${n}&ancho=${process.env.ANCHO || 960}`); await p.waitForFunction('window.__lista', null, { timeout: 200000 });
      if (process.env.ALACENAS) {                              // ALACENAS=closet_puerta,cocina_alta: puertas de muebles abiertas y su bisagra de cerca
        for (const c of process.env.ALACENAS.split(',')) { const f = await p.evaluate(c => alacena(c), c); if (!f) { mal.push(`${n}: no hay «${c}»`); continue; } f.forEach((d, i) => fs.writeFileSync(path.join(carpeta, `${n}_${c}_${i}.jpg`), Buffer.from(d.split(',')[1], 'base64'))); console.log('foto', n, c); }
        await p.close(); continue;
      }
      const vistos = new Set();
      for (const lugar of await p.evaluate(() => zonas)) {
        const zona = lugar.split(':')[1], clase = zona.replace(/^[a-z]\d+$/, 'cuarto'); if (vistos.has(clase)) continue; if (process.env.ZONAS && !process.env.ZONAS.split(',').includes(zona)) continue; vistos.add(clase);
        for (const [q, ...m] of [[0], ['velo'], [0.5], [1], ['mecanica'], ['boton', 0.6, 0], ['boton', 0.6, 1]]) { await p.evaluate(a => foto(...a), [lugar, q, ...m]); await p.screenshot({ path: path.join(carpeta, `${n}_${zona}_${typeof q === 'number' ? q * 100 : q + (m[1] || '')}.jpg`), quality: 85, type: 'jpeg', timeout: 90000 }); }
        console.log('foto', n, zona);
      }
      await p.close();
    }
    await nav.close(); srv.close(); return fin();
  }
  const { abre } = require('./navegador.cjs'), { pagina, cierra, errores } = await abre({ consulta: `calidad=${process.env.CALIDAD || (que === 'fotos' ? 'alta' : 'baja')}&estados=0&captura=1&gente=0&solo=terreno,edificios,lejos,luces,botones,vanos${que === 'fotos' && process.env.CALIDAD !== 'baja' ? ',mar,objetos,brisa,arte' : ''}`, ancho: que === 'fotos' ? +process.env.ANCHO || 1400 : 400, alto: que === 'fotos' ? (+process.env.ANCHO || 1400) * 0.64 | 0 : 260, tope: 600000 });
  const espera = async n => { for (let i = 0; i < n; i++) { await pagina.evaluate(() => { for (let k = 0; k < 10; k++) mundo.paso(1 / 30); }); await pagina.waitForTimeout(300); } };
  await pagina.evaluate(() => {
    /** Se para en el cuarto viendo el vano: `lejos` metros adentro, corrido `u` a lo largo; o viendo una botonera de cerca. */
    window.ponte = ({ x, y, z }, m, fov = 62) => { const j = mundo.jugador, V = mundo.THREE.Vector3; mundo.corre(false); j.libre = true; j.pos.set(x, y, z); const d = new V(m.x, m.y, m.z).sub(j.pos).normalize(); j.rumbo = Math.atan2(d.x, -d.z); j.incl = Math.asin(d.y); mundo.camara.fov = fov; mundo.camara.updateProjectionMatrix(); };
    window.lugares = tipo => { const m = new Map(), p = mundo.D.piezas.find(p => p.tipo === tipo); if (!p) return m; for (const v of mundo.capas.vanos.vanos.values()) if (v.id.split(':')[1] === String(p.id)) { if (!m.has(v.lugar)) m.set(v.lugar, []); m.get(v.lugar).push(v); } return m; };
  });
  if (que === 'fotos') {
    fs.mkdirSync(carpeta, { recursive: true }); const h = +hora || 10.5;
    for (const n of (solo && solo !== '-' ? solo.split(',') : con.filter(n => !/_[bc]$/.test(n)))) {
      const sitios = await pagina.evaluate(n => [...lugares(n)].map(([k, l]) => [k, l.map(v => v.tipo)]), n), vistos = new Set();
      for (const [lugar, tipos] of sitios) {
        const zona = lugar.split(':')[1], clase = zona.replace(/^[a-z]\d+$/, 'cuarto'); if (vistos.has(clase)) continue; vistos.add(clase);
        for (const f of [0, 0.5, 1]) {
          await pagina.evaluate(([n, lugar, f, h]) => {
            const l = lugares(n).get(lugar), v = l.find(v => v.tipo !== 'ventanal') || l[0]; mundo.amb.fijaHora(h); for (const w of l) mundo.capas.vanos.fija(w, f);
            const lejos = Math.min(5.2, 2.2 + v.h * 0.45), y = v.pos.y + 1.65, u = -Math.min(1.5, v.h * 0.5); ponte({ x: v.pos.x + v.ex * u - v.ez * lejos, y, z: v.pos.z + v.ez * u + v.ex * lejos }, { x: v.pos.x + v.ex * v.h * 0.1, y: y - 0.1, z: v.pos.z + v.ez * v.h * 0.1 }, 76);
          }, [n, lugar, f, h]);
          await espera(f ? 3 : 7); await pagina.screenshot({ path: path.join(carpeta, `${n}_${zona}_${f * 100}.jpg`), quality: 84, type: 'jpeg' });
        }
        await pagina.evaluate(([lugar]) => { const t = mundo.capas.vanos.tableros.find(t => t.columnas[0].lista[0].lugar === lugar); const s = Math.sin(t.giro), c = Math.cos(t.giro); ponte({ x: t.pos.x - s * 0.62 + c * 0.12, y: t.pos.y + 0.12, z: t.pos.z - c * 0.62 - s * 0.12 }, t.pos, 48); }, [lugar]);
        await espera(3); await pagina.screenshot({ path: path.join(carpeta, `${n}_${zona}_boton.jpg`), quality: 88, type: 'jpeg' }); console.log('foto', n, zona, tipos.join(','));
      }
    }
    for (const e of errores) mal.push('consola: ' + e); await cierra(); return fin();
  }
  // ── Usarlos ──
  for (const n of ['ala', 'villa', 'horizonte', 'restaurante', 'tienda']) {
    const r = await pagina.evaluate(async n => {
      const C = mundo.capas.vanos, sal = [], M = mundo.colisiones, corre = s => { for (let i = 0; i < s * 30; i++) C.actualiza(1 / 30); };
      const di = (ok, t) => { if (!ok) sal.push(t); };
      for (const [lugar, l] of [...lugares(n)].slice(0, 4)) for (const tipo of new Set(l.map(v => v.tipo))) {
        const g = l.filter(v => v.tipo === tipo), v = g[0], j = mundo.jugador; mundo.corre(false); j.libre = true; j.pos.set(v.pos.x + v.ez * -3, v.pos.y + 1.6, v.pos.z + v.ex * 3); mundo.camara.position.copy(j.pos); C.busca();
        C.pide(g, 1); corre(1); di(v.f > 0.01 && v.f < 1, `${lugar} ${tipo}: no arranca`); C.pide(g, 1); const f = v.f; corre(1); di(Math.abs(v.f - f) < 1e-6 && f < 0.99, `${lugar} ${tipo}: no se detiene`);
        C.pide(g, 1); corre(10); di(v.f === 1, `${lugar} ${tipo}: no cierra (${v.f})`); di(mundo.estados.lee(v.id) === 20, `${lugar} ${tipo}: no se recuerda`);
        if (tipo === 'ventanal') { C.busca(); const x = v.par ? v.pos.x : v.hojas[0].x, z = v.par ? v.pos.z : v.hojas[0].z, q = M.empuja(x + v.ez * -0.1, v.pos.y, z + v.ex * 0.1, 0.3, 1.7); di(Math.hypot(q.x - x, q.z - z) > 0.28, `${lugar}: el cristal cerrado se atraviesa`); }
        C.pide(g, 1); corre(10); di(Math.abs(v.f - 0.5) < 1e-6, `${lugar} ${tipo}: no se queda a la mitad`); C.pide(g, 0); corre(10); di(v.f === 0, `${lugar} ${tipo}: no abre`);
        if (tipo === 'ventanal') { C.busca(); di(!M.hojas.some(h => h === v.hojas[0]), `${lugar}: abierto y todavía estorba`); }
        for (const w of g) { C.fija(w, w.reposo); mundo.estados.quita(w.id, 'yo'); }
      }
      return sal;
    }, n);
    mal.push(...r); console.log(r.length ? '✗' : '✓', n);
  }
  const costo = await pagina.evaluate(() => { const C = mundo.capas.vanos, v = [...C.vanos.values()].find(v => v.tipo === 'cortina'); mundo.camara.position.copy(v.pos); C.busca(); const t = performance.now(); for (let i = 0; i < 600; i++) C.actualiza(1 / 60); return (performance.now() - t) / 600; });
  console.log(`${costo.toFixed(4)} ms por cuadro sin mover nada`); if (costo > 0.1) mal.push('cuesta de más sin mover nada');
  for (const e of errores) mal.push('consola: ' + e); await cierra(); fin();
})();
