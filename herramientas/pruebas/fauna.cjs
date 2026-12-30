// RLR · Isla La Encantada — Ricardo López Reyero
// La fauna cumple lo prometido: cada sección trae sus mariposas, a las 15:33 (y sólo a esa hora) hay más aves en el aire que en todo el día,
// de noche no vuela ninguna y los búhos se llaman y se contestan.
//   node herramientas/pruebas/fauna.cjs [baja|media|alta]
const fs = require('fs'), path = require('path'), { pathToFileURL } = require('url'), { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', RAIZ = path.resolve(__dirname, '../..'), json = f => JSON.parse(fs.readFileSync(path.join(RAIZ, f), 'utf8'));
let mal = 0; const ve = (bien, que) => { console.log((bien ? '✓ ' : '✗ ') + que); if (!bien) mal++; };
const reloj = h => `${Math.floor(h + 1e-6)}:${String(Math.round((h - Math.floor(h + 1e-6)) * 60)).padStart(2, '0')}`;

(async () => {
  // 1 · Los datos: 150 mariposas sin repetir, repartidas en ocho secciones; el mundo tiene lo mismo que el taller
  const M = json('data/mariposas.json').especies, W = json('web/mundo/datos/mariposas.json').secciones, por = {}; for (const e of M) (por[e.z] ||= []).push(e.id);
  ve(M.length === 150 && new Set(M.map(e => e.id)).size === 150 && new Set(M.map(e => e.c)).size === 150, `${M.length} mariposas, ninguna repetida`);
  ve(Object.values(por).every(l => l.length >= 18 && l.length <= 20) && Object.keys(por).length === 8, 'por sección: ' + Object.entries(por).map(([k, l]) => `${k} ${l.length}`).join(' · '));
  ve(Object.keys(por).every(z => W[z]?.length === por[z].length && W[z].every(e => por[z].includes(e.id))), 'lo horneado es lo que dicen los datos');
  // 2 · El calendario, minuto por minuto
  const { volando } = await import(pathToFileURL(path.join(RAIZ, 'web/mundo/js/naturaleza/calendario.js')).href);
  for (const k of [1, 0.75, 0.5]) {
    const dia = Array.from({ length: 1440 }, (_, i) => volando(i / 60, k)), max = Math.max(...dia), cuando = dia.flatMap((n, i) => n === max ? [i] : []), a = 900, p = 933, b = 960; let sube = true; for (let i = a; i < p; i++) if (dia[i] > dia[i + 1]) sube = false; for (let i = p; i < b; i++) if (dia[i] < dia[i + 1]) sube = false;
    ve(cuando.length === 1 && cuando[0] === p && sube, `calidad ×${k}: ${max} aves a las ${cuando.map(i => reloj(i / 60)).join(', ')}; sube desde las 15:00 (${dia[a]}) y baja hacia las 16:00 (${dia[b]})`);
    ve(dia.every((n, i) => (i >= 360 && i < 1224) || n === 0), `calidad ×${k}: de noche, cero en el calendario`);
  }
  // 3 · En el mundo
  const cal = process.argv[2] || 'baja', { pagina, cierra, errores } = await abre({ consulta: `calidad=${cal}&captura=1&gente=0&solo=terreno,caminos,vegetacion,fauna`, ancho: 320, alto: 200, tope: 900000 });
  await pagina.evaluate(() => { mundo.corre(false); mundo.lleva = (e, n, h, hora, rumbo = 0) => { const j = mundo.jugador; j.libre = true; j.pos.set(e, mundo.altura(e, n) + h, -n); j.rumbo = rumbo; j.incl = 0; mundo.amb.fijaHora(hora); }; mundo.anda = (n, dt) => { for (let i = 0; i < n; i++) { const c = mundo.camara; mundo.capas.fauna.actualiza(dt, mundo.reloj.t += dt); } }; });
  const ZONAS = Object.keys(W);
  const secciones = {};
  for (const z of ZONAS) {
    const r = await pagina.evaluate(async ([z, vueltas]) => {
      const f = mundo.capas.fauna, H = f.partes.habitat, e = H.enj, iz = f.partes.secciones.nombres.indexOf(z); let l = null, mejor = 0; for (let i = 0; i < e.fijas; i += 7) { if (H.suelo(e.x[i], e.z[i]) < 0.6) continue; const p = f.partes.secciones.pesos(e.x[i], e.z[i])[iz]; if (p > mejor + 0.01) { mejor = p; l = [e.x[i] + 1.5, -e.z[i] + 1.5]; } } if (!l) return { en: 'sin lugar', mias: 0, vivas: 0, ids: [], enFlor: 0 };      // el corazón de la sección
      mundo.lleva(l[0], l[1], 1.7, 10); mundo.paso(0.05); for (let q = 0; q < vueltas; q++) { mundo.anda(20, 0.05); await new Promise(s => setTimeout(s, 60)); if (f.partes.mariposas.lam.some(x => x.zona === z)) { if (q > 6) break; } }
      const v = f.partes.mariposas.vivas.filter(m => m.estado !== 'nueva'), suyas = new Set(f.partes.mariposas.datos.secciones[z].map(e => e.id)); return { en: f.seccion(l[0], -l[1]), vivas: v.length, mias: v.filter(m => suyas.has(m.e.id)).length, ids: [...new Set(v.map(m => m.e.id))], enFlor: v.filter(m => m.ancla?.tipo === 'flores').length };
    }, [z, 30 * (+process.env.PACIENCIA || 1)]);      // en una máquina ocupada las alas tardan más en bajar
    secciones[z] = r; ve(r.en === z && r.vivas >= 6 && r.mias >= r.vivas * 0.6, `${z}${r.en === z ? '' : ' (salió ' + r.en + ')'}: ${r.vivas} a la vista, ${r.mias} de la sección, ${r.ids.length} especies distintas, ${r.enFlor} con su flor`);
  }
  const aire = await pagina.evaluate(async () => { const f = mundo.capas.fauna, o = []; mundo.lleva(0, -1130, 1.7, 14, Math.PI); mundo.paso(0.05); for (const h of [6.9, 9, 12, 14.9, 15.2, 15.35, 15.5, 15.55, 15.6, 15.75, 15.95, 17, 19]) { mundo.amb.fijaHora(h); mundo.anda(60, 0.1); const v = f.vuelo(); o.push([h, v.cielo, v.calendario, v.enAire, Object.keys(v.porEspecie).filter(k => v.porEspecie[k]).length]); } return o; });
  const pico = aire.find(a => a[0] === 15.55); console.log('  en el aire: ' + aire.map(a => `${reloj(a[0])} ${a[1]}`).join(' · '));
  ve(pico[1] === pico[2] && pico[4] === 10, `a las 15:33 vuelan ${pico[1]} aves de ${pico[4]} especies, las que manda el calendario`); ve(aire.every(a => a === pico || (a[3] < pico[1] && a[1] <= a[2])), 'a ninguna otra hora hay tantas');
  // A las 15:33 el espectáculo está enfrente: lo que cabe en un cuadro normal desde los tres lugares donde más se está
  const vista = await pagina.evaluate(async () => {
    const { LUGARES } = await import('./js/nucleo/lugares.js'), f = mundo.capas.fauna, c = mundo.camara, o = []; c.fov = 62; c.aspect = 1.6; c.updateProjectionMatrix();
    for (const id of ['llegada', 'alberca', 'playa']) { const q = LUGARES.find(l => l.id === id).punto(); mundo.lleva(q.e, q.n, 1.7 + (q.alto || 0), 15.55, q.rumbo * Math.PI / 180); mundo.paso(0.05); mundo.anda(60, 0.1); let menos = 1e9, cerca = 0; for (let i = 0; i < 20; i++) { mundo.anda(5, 0.1); c.updateMatrixWorld(); const v = c.position.clone(); let n = 0, k = 0; for (const g of f.partes.aves.grupos) if (g.vuela) for (const m of g.m) { if (m.nuevo || (g.lectura.length > 1 && m.p < 0.5)) continue; const d = v.set(m.x, m.y, m.z).distanceTo(c.position); v.project(c); if (v.z < 1 && Math.abs(v.x) < 1 && Math.abs(v.y) < 1) { n++; if (d < 45) k++; } } menos = Math.min(menos, n); cerca = Math.max(cerca, k); } o.push([id, menos, cerca]); } return o;
  });
  ve(vista.every(v => v[1] >= pico[1] * 0.33 && v[2] >= pico[1] * 0.12), `a las 15:33, en un cuadro al frente (de ${pico[1]}): ` + vista.map(v => `${v[0]} ${v[1]} o más, ${v[2]} a menos de 45 m`).join(' · '));
  const noche = await pagina.evaluate(async () => { const f = mundo.capas.fauna, b = f.partes.buhos.lista.filter(x => x.rama), q = b[0].pos, dia0 = b.reduce((s, x) => s + x.pide, 0); mundo.lleva(q.x + 12, -(q.z + 12), 2, 23); mundo.paso(0.05); mundo.anda(80, 0.1); let max = 0;                  // ocho segundos para que lleguen a su rama
   for (let i = 0; i < 90; i++) { mundo.anda(20, 0.1); const v = f.vuelo(); max = Math.max(max, v.enAire); } const v = f.vuelo(), voces = [...new Set(f.emisores().map(e => e.voz))]; return { max, dormidas: v.dormidas, despiertos: v.buhosDespiertos, dia0, h: f.partes.buhos.historia.slice(), voces, buhos: b.length, giran: b.filter(x => Math.abs(x.cab) > 0.05).length }; });
  ve(noche.max === 0, `de noche, aves en el aire: ${noche.max}; dormidas cerca: ${noche.dormidas}`); ve(noche.dormidas > 0, 'si las buscas, hay dormidas en su percha'); ve(noche.voces.every(v => /^(buho|tecolote)/.test(v)), 'de noche sólo cantan los búhos (y las ranas): ' + noche.voces.join(', '));
  const contesta = noche.h.some((x, i) => i && x[1] !== noche.h[i - 1][1] && x[0] - noche.h[i - 1][0] < 6); ve(noche.dia0 === 0 && noche.h.length >= 6 && contesta && noche.despiertos >= 8, `${noche.buhos} búhos en su rama; en tres minutos ulularon ${noche.h.length} veces, llamando y contestando; de día, ${noche.dia0}`);
  ve(new Set(noche.h.map(x => x[2])).size >= 2, 'ululan especies distintas');
  // Las mariposas duermen: caminando de noche entre las flores se ven posadas y ninguna llega volando
  const duerme = await pagina.evaluate(async () => { const M = mundo.capas.fauna.partes.mariposas, e = mundo.capas.fauna.partes.habitat.enj; let i = 0; while (mundo.capas.fauna.partes.habitat.suelo(e.x[i], e.z[i]) < 0.6) i += 7; let max = 0, vistas = 0; for (let k = 0; k < 24; k++) { mundo.lleva(e.x[i] + 1.5 + k * 1.4, -e.z[i] + 1.5, 1.7, 23); mundo.anda(20, 0.05); await new Promise(s => setTimeout(s, 40)); const c = M.cuenta(); vistas = Math.max(vistas, c.vivas); if (k > 3) max = Math.max(max, c.volando); } return { max, vistas }; });
  ve(duerme.max === 0, `mariposas de noche: ${duerme.vistas} posadas, ${duerme.max} volando`);
  ve(!errores.length, 'sin errores' + (errores.length ? ': ' + errores[0] : '')); await cierra(); console.log(mal ? `FALLARON ${mal}` : 'LA FAUNA ESTÁ BIEN'); process.exit(mal ? 1 : 0);
})().catch(e => { console.error('✗', String(e).slice(0, 700)); process.exit(1); });
