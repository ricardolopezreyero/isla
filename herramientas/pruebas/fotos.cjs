// RLR · Isla La Encantada — Ricardo López Reyero
// Capturas de los mismos puntos de vista de siempre, para comparar antes y después de un cambio.
//   node herramientas/pruebas/fotos.cjs <carpeta> [calidad] [vista,vista…|todas]      vistas propias: "nombre=e,n,h,rumbo,incl,fov"
//   adentro de un edificio (se mueve con él): "nombre=villa:x,y,z,rumbo,incl,fov" con x a su derecha, y a su frente, z sobre su base
//   muchas a la vez, cada una con su hora: lista.json = { nombre: [e,n,h,rumbo,incl,fov,hora] o ['villa',x,y,z,rumbo,incl,fov,hora] } como tercer dato
//   EXTRA='sinhorno=1' agrega opciones a la dirección · HORA=12 cambia la hora · GENTE=0 las toma sin gente (más rápido) · LENTO=1 para equipos sin tarjeta gráfica · ANCHO=1280 ALTO=800
const fs = require('fs'), path = require('path'), { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
const VISTAS = {                                                     // e, n, altura, rumbo, inclinación, apertura
  alberca: null,                                                     // la llegada, tal como la ve quien entra
  selva: [1226, -571, 1.7, 20, -3, 62], aerea: [0, -2100, 420, 0, -14, 55],
  lobby: [0, -968, null, 180, -2, 62], lobby_dentro: [0, -1012, null, 180, -4, 70], playa: [18, -1312, null, 340, -2, 62],
  villa: [-1410, 40, 60, 235, -18, 60], villa_sala: ['villa', 4, -6.6, 2.0, -35, -6, 72], restaurante_dentro: ['restaurante', 9, -17, 4.1, -40, -4, 72], concierge: ['lobby', -21, 2, 2.3, 215, -4, 70],
  calle: [60, -985, null, 262, -4, 65],
};
(async () => {
  const [, , dir = 'fotos', calidad = 'alta', cuales = 'alberca,selva,aerea'] = process.argv; fs.mkdirSync(dir, { recursive: true });
  const lista = cuales.endsWith('.json') ? Object.entries(JSON.parse(fs.readFileSync(cuales, 'utf8'))) : cuales === 'todas' ? Object.entries(VISTAS) : cuales.split(/,(?=[a-z_]+(?:=|,|$))/).map(s => s.includes('=') ? [s.split('=')[0], s.split('=')[1].split(/[:,]/).map(v => v === '' ? null : isNaN(v) ? v : +v)] : [s, VISTAS[s]]);
  const { pagina, cierra, errores, carga } = await abre({ consulta: `calidad=${calidad}&captura=1&gente=7${process.env.HORA ? '&hora=' + process.env.HORA : ''}${process.env.GENTE === '0' ? '&sin=gente,fauna,yo,charla,sonido' : ''}${process.env.EXTRA ? '&' + process.env.EXTRA.replace(/^&/, '') : ''}`, ancho: +process.env.ANCHO || 1280, alto: +process.env.ALTO || 800, tope: +process.env.TOPE || 240000 });
  let vuelo = 0; pagina.on('request', () => vuelo++); for (const f of ['requestfinished', 'requestfailed']) pagina.on(f, () => vuelo--);
  const inicio = await pagina.evaluate(() => ({ p: mundo.jugador.pos.toArray(), r: mundo.jugador.rumbo, i: mundo.jugador.incl, f: mundo.camara.fov }));
  await pagina.evaluate(() => { mundo.corre(false); mundo.renderer.setPixelRatio(devicePixelRatio); });
  for (const [n, v] of lista) {
    await pagina.evaluate(([v, a]) => {
      const j = mundo.jugador, rad = Math.PI / 180;
      if (typeof v?.[0] === 'string') { const [t, cual] = v[0].split('#'), p = mundo.D.piezas.filter(p => p.tipo === t)[cual ? cual - 1 : 0], a = p.mira * rad, [, x, y, z, r, i, f, hora] = v; v = [p.e + x * Math.cos(a) + y * Math.sin(a), p.n - x * Math.sin(a) + y * Math.cos(a), p.h + z, p.mira + r, i, f, hora]; }
      if (v?.[6] != null) mundo.amb.fijaHora(v[6]);
      if (v) { j.libre = true; j.pos.set(v[0], v[2] ?? mundo.altura(v[0], v[1]) + 1.7, -v[1]); j.rumbo = v[3] * rad; j.incl = v[4] * rad; mundo.camara.fov = v[5] || 62; }
      else { j.libre = false; j.pos.set(...a.p); j.rumbo = a.r; j.incl = a.i; mundo.camara.fov = a.f; }
      mundo.camara.updateProjectionMatrix();
    }, [v, inicio]);
    // mientras se acomoda el lugar la imagen va chiquita (así también sirve en un equipo sin tarjeta gráfica); la foto, a tamaño completo
    const talla = chica => pagina.evaluate(chica => { const w = chica ? 160 : innerWidth, h = chica ? Math.round(160 * innerHeight / innerWidth) : innerHeight; mundo.renderer.setSize(w, h, false); }, chica);
    if (process.env.LENTO) await talla(true);
    // primero que baje lo de este lugar: 4 rondas de 6 cuadros (lo piden) y, con el tiempo detenido, la espera a que llegue (hasta 5 s cada una)
    for (let k = 0; k < 4; k++) {
      await pagina.evaluate(async () => { for (let i = 0; i < 6; i++) { mundo.paso(1 / 20); await new Promise(r => setTimeout(r, 30)); } });
      for (let i = 0, quieto = 0; i < 40 && quieto < 2; i++) { await pagina.evaluate(async () => { mundo.paso(0.001); await new Promise(r => setTimeout(r, 100)); }); quieto = vuelo > 0 ? 0 : quieto + 1; }
    }
    if (process.env.LENTO) await talla(false);
    // cuadros contados y con el mismo paso de tiempo: la captura sale igual cada vez, sin importar lo rápido del equipo
    const png = await pagina.evaluate(async cuantos => {
      for (let i = 0; i < cuantos; i++) { mundo.paso(1 / 20); await new Promise(r => setTimeout(r, i < cuantos - 3 ? 60 : 0)); }
      return mundo.renderer.domElement.toDataURL('image/png');
    }, +process.env.CUADROS || 10);
    fs.writeFileSync(path.join(dir, n + '.png'), Buffer.from(png.split(',')[1], 'base64'));
  }
  await cierra(); console.log('listas en', dir, `· carga ${carga.toFixed(1)} s ·`, errores.length ? errores.slice(0, 5) : 'sin errores');
})().catch(e => { console.error(String(e).slice(0, 400)); process.exit(1); });
