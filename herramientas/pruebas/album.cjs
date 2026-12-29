// RLR · Isla La Encantada — Ricardo López Reyero
// El álbum: capturas grandes del mundo, cada una con su lugar y su hora. Mientras se acomoda cada lugar no dibuja y sólo la foto
// va a tamaño completo, así que también sirve en un equipo sin tarjeta gráfica.
//   ISLA_GPU=1 node herramientas/pruebas/album.cjs <lista.json> <carpeta>          ANCHO=1920 ALTO=1080 cambia el tamaño
// lista.json = { "nombre": vista } y cada vista es una de estas:
//   [e, n, h|null, rumbo, incl, apertura, hora]                      un punto del mapa (null = a la altura de los ojos)
//   ["villa#5", x, y, z, rumbo, incl, apertura, hora]                junto a un edificio: x a su derecha, y a su frente, z sobre su base
//   ["gente", cuál, equipo 0|1, metros, alto, lado, apertura, hora]  retrato de alguien que está de pie
//   ["pie", e, n, h|null, rumbo, incl, apertura, hora]               parado en el suelo, como el visitante (para lugares techados)
const fs = require('fs'), path = require('path'), { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero', W = +process.env.ANCHO || 1920, H = +process.env.ALTO || 1080;
(async () => {
  const [, , lista, dir] = process.argv, V = JSON.parse(fs.readFileSync(lista, 'utf8')); fs.mkdirSync(dir, { recursive: true });
  const { pagina, cierra, errores, carga } = await abre({ consulta: 'calidad=alta&captura=1&gente=7', ancho: 192, alto: Math.round(192 * H / W), tope: 900000 });
  console.log(`cargó en ${carga.toFixed(0)} s`);
  let vuelo = 0; pagina.on('request', () => vuelo++); for (const f of ['requestfinished', 'requestfailed']) pagina.on(f, () => vuelo--);
  await pagina.evaluate(() => { mundo.corre(false); mundo.renderer.setPixelRatio(1);
    const R = mundo.revelado || mundo.renderer, k = mundo.revelado ? 'dibuja' : 'render', de = R[k]; window.pinta = si => { R[k] = si ? de : () => mundo.camara.updateMatrixWorld(); }; });
  for (const [n, vista] of Object.entries(V)) {
    if (fs.existsSync(path.join(dir, n + '.jpg'))) continue; const t0 = Date.now();
    await pagina.evaluate(v => {
      const j = mundo.jugador, rad = Math.PI / 180, lente = (r, i, f, hora) => { mundo.amb.fijaHora(hora); j.rumbo = r; j.incl = i * rad; mundo.camara.fov = f; mundo.camara.updateProjectionMatrix(); };
      if (v[0] === 'pie') { const [, e, n, h, r, i, f, hora] = v; j.libre = false; j.pos.set(e, h ?? mundo.altura(e, n), -n); return lente(r * rad, i, f, hora); }
      if (v[0] === 'gente') {
        const [, k, equipo, d, alto, lado, f, hora] = v, g = mundo.capas.gente, o = g.personas.filter(o => o.modo === 'pie' && !o.horario && !!o.staff === !!equipo && o.persona)[k], a = o.giro0 ?? o.giro; g.encarna(o);
        j.libre = true; j.pos.set(o.pos.x + Math.sin(a + lado) * d, o.pos.y + alto, o.pos.z + Math.cos(a + lado) * d); return lente(Math.atan2(o.pos.x - j.pos.x, -(o.pos.z - j.pos.z)), -2, f, hora);
      }
      if (typeof v[0] === 'string') { const [t, cual] = v[0].split('#'), p = mundo.D.piezas.filter(p => p.tipo === t)[cual ? cual - 1 : 0], a = p.mira * rad, [, x, y, z, r, i, f, hora] = v; v = [p.e + x * Math.cos(a) + y * Math.sin(a), p.n - x * Math.sin(a) + y * Math.cos(a), p.h + z, p.mira + r, i, f, hora]; }
      j.libre = true; j.pos.set(v[0], v[2] ?? mundo.altura(v[0], v[1]) + 1.7, -v[1]); lente(v[3] * rad, v[4], v[5], v[6]);
    }, vista);
    await pagina.evaluate(() => pinta(false));
    for (let k = 0; k < 4; k++) {                       // que baje y se acomode lo de este lugar, sin dibujar
      await pagina.evaluate(async () => { for (let i = 0; i < 8; i++) { mundo.paso(1 / 20); await new Promise(r => setTimeout(r, 20)); } });
      for (let i = 0, quieto = 0; i < 40 && quieto < 2; i++) { await pagina.evaluate(async () => { mundo.paso(0.001); await new Promise(r => setTimeout(r, 80)); }); quieto = vuelo > 0 ? 0 : quieto + 1; }
    }
    const jpg = await pagina.evaluate(async ([W, H]) => {
      const r = mundo.renderer, w = innerWidth, h = innerHeight; pinta(true); for (let i = 0; i < 6; i++) { mundo.paso(1 / 20); await new Promise(r => setTimeout(r, 60)); }      // en chiquito: sombras, texturas y ojo
      r.setSize(W, H, false); for (let i = 0; i < 2; i++) { mundo.paso(1 / 30); await new Promise(r => setTimeout(r, 0)); }
      const d = r.domElement.toDataURL('image/jpeg', 0.9); r.setSize(w, h, false); return d;
    }, [W, H]);
    fs.writeFileSync(path.join(dir, n + '.jpg'), Buffer.from(jpg.split(',')[1], 'base64')); console.log(n, ((Date.now() - t0) / 1000).toFixed(0) + ' s');
  }
  await cierra(); console.log(errores.length ? errores.slice(0, 5) : 'sin errores');
})().catch(e => { console.error(String(e).slice(0, 400)); process.exit(1); });
