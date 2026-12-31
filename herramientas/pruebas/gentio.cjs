// RLR · Isla La Encantada — Ricardo López Reyero
// La gente nueva: que no quede nadie del formato de antes, que quien trabaja aquí lleve siempre uniforme y ninguna visita lo lleve, que nadie vista igual,
// que las repetidas queden lejos una de otra, y que cambie sola de cuerpo: con poca gente alrededor todas completas; en el gentío, ligeras menos las de junto.
//   ISLA_GPU=1 node herramientas/pruebas/gentio.cjs [carpeta de fotos] [calidad]
const fs = require('fs'), path = require('path'), { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const [, , dir = 'gentio', calidad = 'alta'] = process.argv; fs.mkdirSync(dir, { recursive: true }); let mal = 0; const dice = (ok, t) => { if (!ok) mal++; console.log(ok ? '✓' : '✗', t); };
  const { pagina, cierra, errores } = await abre({ consulta: `calidad=${calidad}&captura=1&gente=7&hora=13&solo=terreno,edificios,caminos,objetos,gente`, ancho: 1280, alto: 720, pronto: true });
  const r = await pagina.evaluate(async () => {
    const ya = t => new Promise(r => setTimeout(r, t)); for (let i = 0; i < 400 && !mundo.capas.gente?.multitud?.lista; i++) await ya(100); mundo.corre(false); for (let i = 0; i < 400 && (i < 60 || mundo.capas.gente.personas.some(o => o.persona && !o.obj)); i++) { mundo.paso(1 / 60); await ya(4); }      // ya todas con cuerpo
    { const { LUGARES } = await import('/mundo/js/nucleo/lugares.js'), l = LUGARES.find(x => x.id === 'terraza').punto(); mundo.jugador.libre = false; mundo.jugador.coloca(l.e, l.n, l.rumbo); for (let i = 0; i < 90; i++) { mundo.paso(1 / 60); await ya(4); } }      // donde hay de todo: gentío y rincones solos
    const g = mundo.capas.gente, m = g.multitud, P = g.personas.filter(o => o.persona), v = P.filter(o => !o.staff), usan = {}; for (const o of P) (usan[o.archivo] ||= []).push(o);
    const gemela = Math.min(...Object.values(usan).flatMap(l => l.flatMap((a, i) => l.slice(i + 1).filter(b => a.visible && b.visible).map(b => a.pos.distanceTo(b.pos)))), 999);
    const ropa = v.map(o => o.persona.avatar.camisa + o.persona.avatar.abajo), sal = { fotos: {}, total: P.length, viejas: P.filter(o => !/^[vh]\d+$/.test(o.archivo)).length, equipo: P.length - v.length, sin: P.filter(o => !!o.staff !== !!m.fichas.get(o.archivo).uniforme).length, cuerpos: Object.keys(usan).length, mas: Math.max(...Object.values(usan).map(l => l.length)), gemela, igual: ropa.length - new Set(ropa).size };
    const cuantas = (o, d) => P.filter(b => b.visible && b.obj && b.pos.distanceTo(o.pos) < d).length, van = P.filter(o => o.visible && o.obj && !o.horario && o.modo !== 'sentado' && o.zona !== 'yates');
    let mucha = van[0], poca = null, M = 0; for (const o of van) { const n = cuantas(o, 16), lejos = cuantas(o, 34); if (n > M) { M = n; mucha = o; } if (!poca && lejos >= 1 && lejos <= Math.max(1, m.nivel.pocas - 2)) poca = o; }
    for (const [n, o] of [['mucha', mucha], ['poca', poca], ['otra', mucha]]) {
      if (!o) continue; const a = (o.giro0 ?? o.giro) + .3, j = mundo.jugador; j.libre = true; j.pos.set(o.pos.x + Math.sin(a) * 2.6, o.pos.y + 1.55, o.pos.z + Math.cos(a) * 2.6); j.rumbo = Math.atan2(o.pos.x - j.pos.x, -(o.pos.z - j.pos.z)); j.incl = -.08;
      let q = 0, antes = ''; const t0 = performance.now(); for (let i = 0; i < 260 && performance.now() - t0 < 14000; i++) { mundo.paso(1 / 60); await ya(i < 30 ? 60 : 25); const f = [...m.completos].map(c => c.archivo + c.completo.cual).sort().join(); q = f === antes && !m.cola.length && !m.bajando ? q + 1 : 0; antes = f; if (q > 24) break; }
      const c = [...m.completos]; sal[n] = { alrededor: cuantas(o, 20), todas: c.map(o => o.archivo + o.completo.cual + '@' + Math.sqrt(o.d2).toFixed(0)).join(' '), quienEs: [o.archivo, o.visible, +Math.sqrt(o.d2).toFixed(1), !!o.hasta, m.prisa], completas: c.filter(o => o.completo.cual !== '.ligera').length, finas: c.filter(o => o.completo.cual === '.fina').length, tope: m.finos.cuantos, ligeras: c.filter(o => o.completo.cual === '.ligera').length, cerca: c.filter(o => o.completo.cual !== '.ligera').map(o => +Math.sqrt(o.d2).toFixed(1)).sort((a, b) => a - b), gentio: m.gentio, s: +((performance.now() - t0) / 1000).toFixed(1), quien: o.persona.nombre + ', ' + (o.persona.oficio || o.persona.ocupacion || ''), triangulos: mundo.renderer.info.render.triangles, llamadas: mundo.renderer.info.render.calls };
      sal.fotos[n] = mundo.renderer.domElement.toDataURL('image/jpeg', .9);
    }
    return sal;
  });
  for (const n in r.fotos) fs.writeFileSync(path.join(dir, `${calidad}_${n}.jpg`), Buffer.from(r.fotos[n].split(',')[1], 'base64')); delete r.fotos; await cierra();
  dice(r.total > 50 && !r.viejas, `${r.total} personas, ${r.viejas} con el formato de antes; ${r.cuerpos} cuerpos distintos, el que más se repite sale ${r.mas} veces`);
  dice(!r.sin, `uniforme: ${r.equipo} del equipo; ${r.sin} con la ropa equivocada`); dice(!r.igual, `visitas vestidas igual que otra: ${r.igual}`); dice(r.gemela > 12 || r.cuerpos < 60, `la gemela más cercana está a ${r.gemela.toFixed(0)} m`);
  for (const n of ['mucha', 'poca', 'otra']) console.log(' ', n, JSON.stringify(r[n]));
  dice(r.mucha.gentio && r.mucha.ligeras > r.mucha.completas && r.mucha.completas <= 3, `con ${r.mucha.alrededor} alrededor: ${r.mucha.completas} completas y ${r.mucha.ligeras} ligeras`);
  dice(r.poca && !r.poca.gentio && r.poca.completas > 0 && !r.poca.ligeras, `con ${r.poca?.alrededor} alrededor: ${r.poca?.completas} completas y ${r.poca?.ligeras} ligeras`);
  dice((r.mucha.finas || r.poca?.finas) >= 1 && ['mucha', 'poca', 'otra'].every(n => !r[n] || r[n].finas <= r[n].tope), `con el pelo cabello por cabello (sólo quien está enfrente): ${r.mucha.finas}, ${r.poca?.finas} y ${r.otra.finas}; tope ${r.mucha.tope}`);
  dice(r.otra.gentio && r.otra.ligeras > r.otra.completas, 'al volver al gentío, otra vez ligeras'); dice(!errores.length, `errores: ${errores.length} ${errores.slice(0, 3).join(' | ').slice(0, 500)}`); process.exit(mal ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 900)); process.exit(2); });
