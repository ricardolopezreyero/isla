// RLR · Isla La Encantada — Ricardo López Reyero
// La misma persona con sus cuatro cuerpos, desde el mismo punto: fino (enfrente de uno: pelo_fino.js), completo (poca gente), ligero (mucha gente), figura de lejos y figura de muy lejos (gente/multitud.js).
//   node herramientas/pruebas/gente.cjs <carpeta> [calidad] [cuántas personas] [metros] [cuál: sólo ésa]
const fs = require('fs'), path = require('path'), { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const [, , dir = 'gente', calidad = 'alta', cuantas = '3', metros = '2.6', cual] = process.argv; fs.mkdirSync(dir, { recursive: true });
  const { pagina, cierra, errores } = await abre({ consulta: `calidad=${calidad}&captura=1&gente=7&solo=terreno,edificios,caminos,gente`, ancho: 450, alto: 640, escala: 2 });
  for (let k = +(cual ?? 0); k < +(cual ? +cual + 1 : cuantas); k++) for (const cuerpo of ['fina', 'completo', 'ligera', 'cerca', 'lejos']) {
    const r = await pagina.evaluate(async ([k, cuerpo, metros]) => {
      mundo.corre(false); const g = mundo.capas.gente, m = g.multitud, ya = t => new Promise(r => setTimeout(r, t));
      for (let i = 0; i < 100 && !m.lista; i++) await ya(100);
      const o = g.personas.filter(o => o.modo === 'pie' && o.staff === !(k % 2) && !o.horario)[k * 3], a = o.giro0 ?? o.giro, j = mundo.jugador;
      j.libre = true; j.pos.set(o.pos.x + Math.sin(a) * metros, o.pos.y + (metros < 1.6 ? 1.62 : 1.35), o.pos.z + Math.cos(a) * metros); j.rumbo = Math.atan2(o.pos.x - j.pos.x, -(o.pos.z - j.pos.z)); j.incl = metros < 1.6 ? 0 : -0.1; mundo.camara.fov = 48; mundo.camara.updateProjectionMatrix();
      m.de = m.de || m.nivel; m.nivel = { ...m.de, cerca: ['fina', 'completo', 'ligera'].includes(cuerpo) ? m.de.cerca : 0, pocas: cuerpo === 'ligera' ? -1 : 99, siempre: 0, fina: cuerpo === 'lejos' ? 0 : 20 }; m.finosDe ||= m.finos; m.finos = cuerpo === 'fina' ? { ...m.finosDe, cuantos: 2, a: 9 } : null; const va = { fina: '.fina', completo: '', ligera: '.ligera' }[cuerpo];
      for (let i = 0; i < (cuerpo === 'fina' ? 400 : 60); i++) { m.espera = 0; mundo.paso(1 / 60); if (i > 4 && o.completo?.cual === va) break; await ya(cuerpo === 'fina' ? 25 : 100); }
      return { png: mundo.renderer.domElement.toDataURL('image/png'), quien: o.archivo, bien: o.completo?.cual === va };
    }, [k, cuerpo, +metros]);
    fs.writeFileSync(path.join(dir, `${k}_${cuerpo}.png`), Buffer.from(r.png.split(',')[1], 'base64'));
    if (!r.bien) console.log('OJO:', k, r.quien, 'debía salir', cuerpo);
  }
  await cierra(); console.log('listas en', dir, errores.length ? errores.slice(0, 5) : 'sin errores');
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });
