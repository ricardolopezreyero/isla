// RLR · Isla La Encantada — Ricardo López Reyero
// Cuánto cuesta UNA cosa, sin que importe lo ocupada que esté la computadora: la prende y la apaga por turnos en el mismo lugar y compara.
//   ISLA_GPU=1 node herramientas/pruebas/compara.cjs horno [calidad] [lugar,lugar…]     qué: horno · sombras · o el nombre de una capa (pasto, gente…)
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', [, , que = 'horno', cal = 'alta', cuales = 'alberca,lobby_dentro,villa_sala'] = process.argv;
const LUGARES = { alberca: null, lobby_dentro: ['lobby', 0, -7, 1.75, 180, -4, 62], villa_sala: ['villa', 4, -6.6, 2, -35, -6, 72], selva: [1226, -571, 1.7, 20, -3, 62], playa: [60, -1312, 1.7, 250, -8, 62] };
(async () => {
  const { pagina: p, cierra, errores } = await abre({ consulta: `calidad=${cal}&gente=7`, ancho: 1440, alto: 900, escala: 2 });
  await p.waitForTimeout(4000);
  for (const k of cuales.split(',')) {
    const r = await p.evaluate(async ([v, que]) => {
      const j = mundo.jugador, g = Math.PI / 180;
      if (v) { if (typeof v[0] === 'string') { const p = mundo.D.piezas.find(p => p.tipo === v[0]), a = p.mira * g, [, x, y, z, r, i, f] = v; v = [p.e + x * Math.cos(a) + y * Math.sin(a), p.n - x * Math.sin(a) + y * Math.cos(a), p.h + z, p.mira + r, i, f]; } else v[2] += mundo.altura(v[0], v[1]);
        j.libre = true; j.pos.set(v[0], v[2], -v[1]); j.rumbo = v[3] * g; j.incl = v[4] * g; mundo.camara.fov = v[5]; mundo.camara.updateProjectionMatrix(); }
      const espera = ms => new Promise(r => setTimeout(r, ms)), capa = mundo.raiz.children.find(o => o.name === 'capa:' + que);
      const pon = si => { if (que === 'horno') mundo.horno.apagado = !si; else if (que === 'sombras') mundo.renderer.shadowMap.enabled = si; else if (capa) capa.visible = si; else throw new Error('no conozco ' + que); };
      const mide = ms => new Promise(fin => { const T = []; let a = performance.now(); const i0 = a, f = () => { const t = performance.now(); T.push(t - a); a = t; t - i0 < ms ? requestAnimationFrame(f) : fin(T.slice(1)); }; requestAnimationFrame(f); });
      await espera(2500); const con = [], sin = [];
      for (let i = 0; i < 6; i++) { pon(true); await espera(120); con.push(...await mide(600)); pon(false); await espera(120); sin.push(...await mide(600)); }
      pon(true); const mediana = L => L.sort((a, b) => a - b)[L.length >> 1]; return [mediana(con), mediana(sin)];
    }, [LUGARES[k], que]);
    console.log(`${k.padEnd(13)} con ${que}: ${r[0].toFixed(1)} ms · sin: ${r[1].toFixed(1)} ms · cuesta ${(r[0] - r[1]).toFixed(1)} ms por cuadro`);
  }
  await cierra(); if (errores.length) console.log('errores', errores.slice(0, 3));
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });
