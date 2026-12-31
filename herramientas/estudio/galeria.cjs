// RLR · Isla La Encantada — Ricardo López Reyero
// Las fotos de la galería (/galeria): lee data/galeria.json y deja cada foto en web/galeria/fotos/<id>.webp, la chica en <id>.m.webp y la lista en web/galeria/fotos.json
//   ISLA_GPU=1 node herramientas/estudio/galeria.cjs [id,id…|falta]        PRUEBA=<carpeta>: chicas y rápidas, para escoger el ángulo (no toca web/) · LISTA=<otra lista.json>
// Cada foto se suma de muchas tomas del mismo instante, moviendo la cámara menos de un punto: las orillas y las hojas salen limpias. Con «lente» la cámara
// también se mueve dentro del cristal (en metros) y enfoca a la persona: el fondo se desenfoca como en una cámara de verdad.
// libre: metros a la redonda sin gente (que nadie tape la foto).
// Las vistas se escriben igual que en herramientas/pruebas/album.cjs. persona: { avatar, d: metros a la cámara, lado, giro: grados (0 = te ve), postura, camisa, abajo, ojo: metros del piso a la cámara (1.5), baja: grados que mira hacia abajo, relleno: cuánta luz le rebota (como la pantalla blanca del fotógrafo) }
const fs = require('fs'), path = require('path'), { abre, sirve, lanza, delAvatar } = require('../pruebas/navegador.cjs');
const _RLR = 'Ricardo López Reyero', RAIZ = path.resolve(__dirname, '../..'), D = JSON.parse(fs.readFileSync(process.env.LISTA || path.join(RAIZ, 'data/galeria.json'), 'utf8'));
const PRUEBA = process.env.PRUEBA, DIR = PRUEBA || path.join(RAIZ, 'web/galeria/fotos'), TAM = { ancha: [2560, 1440], isla: [2400, 1600], estudio: [1600, 2000] };
const guarda = (n, url) => fs.writeFileSync(path.join(DIR, n), Buffer.from(url.split(',')[1], 'base64'));
const mide = f => { const [w, h] = TAM[f.tema === 'isla' ? 'ancha' : f.donde]; return PRUEBA ? [w * 0.3 | 0, h * 0.3 | 0] : [w, h]; };

/** Corre dentro de la página: suma `n` tomas y devuelve la foto y su miniatura. */
function sumador() {
  const LIN = Float32Array.from({ length: 256 }, (_, i) => (i / 255) ** 2.2);
  window.suma = async (lienzo, W, H, n, toma) => {
    const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d', { willReadFrequently: true }), s = new Float32Array(W * H * 3);
    for (let k = 0; k < n; k++) { await toma(k); g.drawImage(lienzo, 0, 0, W, H); const d = g.getImageData(0, 0, W, H).data; for (let i = 0, j = 0; i < d.length; i += 4, j += 3) { s[j] += LIN[d[i]]; s[j + 1] += LIN[d[i + 1]]; s[j + 2] += LIN[d[i + 2]]; } if (k % 4 === 3) await new Promise(r => setTimeout(r)); }
    const im = g.createImageData(W, H); for (let i = 0, j = 0; j < s.length; i += 4, j += 3) { const t = Math.random() - 0.5; for (let q = 0; q < 3; q++) im.data[i + q] = 255 * (s[j + q] / n) ** (1 / 2.2) + t + 0.5; im.data[i + 3] = 255; }
    g.putImageData(im, 0, 0); const m = document.createElement('canvas'), w = Math.min(720, W); m.width = w; m.height = Math.round(H * w / W); const gm = m.getContext('2d'); gm.imageSmoothingQuality = 'high'; gm.drawImage(c, 0, 0, m.width, m.height);
    return { grande: c.toDataURL('image/webp', 0.9), chica: m.toDataURL('image/webp', 0.8) };
  };
  window.halton = (i, b) => { let f = 1, r = 0; for (i++; i; i = Math.floor(i / b)) { f /= b; r += f * (i % b); } return r; };
}

async function enLaIsla(lista) {
  const { pagina, cierra, errores, carga } = await abre({ consulta: 'calidad=alta&captura=1&gente=7', ancho: 256, alto: 144, tope: 900000 }); console.log(`la isla cargó en ${carga.toFixed(0)} s`);
  let vuelo = 0; pagina.on('request', () => vuelo++); for (const f of ['requestfinished', 'requestfailed']) pagina.on(f, () => vuelo--);
  await pagina.evaluate(sumador); await pagina.evaluate(() => { mundo.corre(false); mundo.renderer.setPixelRatio(1); const R = mundo.revelado, de = R.dibuja; window.pinta = si => { R.dibuja = si ? de : () => mundo.camara.updateMatrixWorld(); }; });
  for (const f of lista) {
    const t0 = Date.now(), [W, H] = mide(f); let quien = null;
    await pagina.evaluate(([v, W, H]) => {
      const j = mundo.jugador, rad = Math.PI / 180, lente = (r, i, f, hora) => { mundo.amb.fijaHora(hora); j.rumbo = r; j.incl = i * rad; mundo.camara.fov = f; mundo.camara.aspect = W / H; mundo.camara.updateProjectionMatrix(); };
      if (v[0] === 'pie') { const [, e, n, h, r, i, f, hora] = v; j.libre = false; j.pos.set(e, h ?? mundo.altura(e, n), -n); return lente(r * rad, i, f, hora); }
      if (typeof v[0] === 'string') { const [t, cual] = v[0].split('#'), p = mundo.D.piezas.filter(p => p.tipo === t)[cual ? cual - 1 : 0], a = p.mira * rad, [, x, y, z, r, i, f, hora] = v; v = [p.e + x * Math.cos(a) + y * Math.sin(a), p.n - x * Math.sin(a) + y * Math.cos(a), p.h + z, p.mira + r, i, f, hora]; }
      j.libre = true; j.pos.set(v[0], v[2] ?? mundo.altura(v[0], v[1]) + 1.6, -v[1]); lente(v[3] * rad, v[4], v[5], v[6]);
    }, [f.vista, W, H]);
    await pagina.evaluate(() => pinta(false));
    const baja = async veces => { for (let k = 0; k < veces; k++) {
      await pagina.evaluate(async () => { for (let i = 0; i < 8; i++) { mundo.paso(1 / 20); await new Promise(r => setTimeout(r, 20)); } });
      for (let i = 0, quieto = 0; i < 60 && quieto < 2; i++) { await pagina.evaluate(async () => { mundo.paso(0.001); await new Promise(r => setTimeout(r, 80)); }); quieto = vuelo > 0 ? 0 : quieto + 1; } } };
    await baja(4);
    await pagina.evaluate(m => { const v = mundo.raiz.getObjectByName('fauna'), c = mundo.camara.position; if (v) v.visible = false; for (const q of mundo.capas.gente.personas) if (q.pos.distanceTo(c) < m) q.pos.y = -999; }, f.libre ?? 0);
    if (f.avatar) quien = await pagina.evaluate(async ([id, p]) => {
      const g = mundo.capas.gente, m = g.multitud, cam = mundo.camara.position, r = mundo.jugador.rumbo, ya = t => new Promise(r => setTimeout(r, t)), { haz } = await import('/mundo/js/gente/gestos.js');
      let o = null; for (let i = 0; i < 100 && !o; i++) { o = g.visita(id); if (!o) await ya(100); } if (!o || o.archivo !== id) return 'no llegó ' + id;
      const x = cam.x + Math.sin(r) * p.d + Math.cos(r) * (p.lado || 0), z = cam.z - Math.cos(r) * p.d + Math.sin(r) * (p.lado || 0), y = p.y ?? Math.max(mundo.colisiones.piso(x, cam.y - 0.9, z) ?? -99, mundo.altura(x, -z)), j = mundo.jugador;
      j.libre = true; j.pos.set(cam.x, y + (p.ojo ?? 1.5), cam.z); j.incl = -(p.baja ?? 3) * Math.PI / 180;
      o.pos.set(x, y, z); o.giro = o.giro0 = Math.atan2(cam.x - x, cam.z - z) + (p.giro || 0) * Math.PI / 180; g.encarna(o); window.modelo = o;
      for (const q of [...g.personas]) if (q !== o && Math.hypot(q.pos.x - x, q.pos.z - z) < (p.libre ?? 2.2)) q.pos.y = -999;      // nadie encima de quien posa
      const t = m.fichas.get(id).tintables; o.viste = { camisa: p.camisa || t.camisa, abajo: p.abajo || t.pantalon, vivo: null, nombre: null }; m.muda(o, o.viste); o.atento = o.mira = !p.giro;
      m.finosDe ||= m.finos; m.finos = { ...m.finosDe, cuantos: 1, a: 12, cabellos: 26000 }; if (p.postura) haz(o, p.postura, { dura: 1e6 });
      for (let i = 0; i < 700; i++) { m.espera = 0; mundo.paso(1 / 60); if (i > 60 && o.completo?.cual === '.fina') { o.obj.traverse(q => { if (q.isMesh) q.material.envMapIntensity = (q.material.envMapIntensity ?? 1) * (p.relleno ?? 1); }); return 'fina'; } await ya(20); } return 'sin pelo fino: ' + o.completo?.cual;
    }, [f.avatar, f.persona]);
    if (f.avatar) await baja(1);
    const s = await pagina.evaluate(async ([W, H, n, lente, foco, dx]) => {
      const r = mundo.renderer, w = innerWidth, h = innerHeight, c = mundo.camara, T = mundo.THREE || await import('three'); pinta(true); c.aspect = W / H; c.updateProjectionMatrix();
      for (let i = 0; i < 30; i++) { mundo.paso(1 / 20); await new Promise(r => setTimeout(r, 25)); }
      r.setSize(W, H, false); c.aspect = W / H; c.updateProjectionMatrix(); for (let i = 0; i < 3; i++) { mundo.paso(1 / 30); await new Promise(r => setTimeout(r, 0)); }
      const p0 = c.position.clone(), q0 = c.quaternion.clone(), X = new T.Vector3(1, 0, 0).applyQuaternion(q0), Y = new T.Vector3(0, 1, 0).applyQuaternion(q0), alto = 2 * Math.tan(c.fov * Math.PI / 360) * foco, R = mundo.revelado, luz = mundo.raiz;
      const t = mundo.reloj.t, s = await suma(r.domElement, W, H, n, k => {
        const rr = Math.sqrt((k + 0.5) / n) * lente, a = k * 2.399963, lx = Math.cos(a) * rr, ly = Math.sin(a) * rr;                     // un punto del cristal
        c.position.copy(p0).addScaledVector(X, lx).addScaledVector(Y, ly); c.quaternion.copy(q0);
        c.setViewOffset(W, H, halton(k, 2) - 0.5 - lx / alto * H, halton(k, 3) - 0.5 + ly / alto * H, W, H); c.updateMatrixWorld(true);          // enfocado a `foco` metros
        R.dibuja(luz, c, mundo.amb, t, 0);
      });
      c.clearViewOffset(); c.position.copy(p0); c.quaternion.copy(q0); r.setSize(w, h, false); if (window.modelo) { mundo.capas.gente.despide(window.modelo); window.modelo = null; } return s;
    }, [W, H, f.tomas || (PRUEBA ? (f.lente ? 24 : 6) : f.lente ? 96 : 24), f.lente || 0, f.persona?.d || 10]);
    guarda(f.id + '.webp', s.grande); if (!PRUEBA) guarda(f.id + '.m.webp', s.chica); console.log(f.id, quien || '', ((Date.now() - t0) / 1000).toFixed(0) + ' s');
  }
  await cierra(); console.log(errores.length ? errores.slice(0, 5) : 'sin errores');
}

async function enElEstudio(lista) {
  const srv = await sirve(), nav = await lanza(), p = await nav.newPage({ viewport: { width: 800, height: 1000 }, deviceScaleFactor: 1 }); p.setDefaultTimeout(120000); p.on('pageerror', e => console.log('error:', String(e).slice(0, 300)));
  await delAvatar(p); await p.route('**/minis.html', r => r.fulfill({ contentType: 'text/html', body: fs.readFileSync(path.join(__dirname, 'minis.html')) }));
  await p.goto(`http://127.0.0.1:${srv.address().port}/minis.html`); await p.waitForFunction('window.__lista', null, { timeout: 60000 }); await p.evaluate(sumador);
  for (const f of lista) { const [W, H] = mide(f), s = await p.evaluate(async ([id, op, W, H, n]) => estudio.posa(id, { ...op, ancho: W, alto: H, tomas: n, suma }), [f.avatar, f.toma, W, H, PRUEBA ? 4 : 24]); guarda(f.id + '.webp', s.grande); if (!PRUEBA) guarda(f.id + '.m.webp', s.chica); console.log(f.id); }
  await nav.close(); srv.close();
}

(async () => {
  fs.mkdirSync(DIR, { recursive: true }); const cual = process.argv[2], hay = f => fs.existsSync(path.join(DIR, f.id + '.webp')), van = D.fotos.filter(f => cual === 'falta' ? !hay(f) : !cual || cual.split(',').some(x => f.id.startsWith(x)));
  const isla = van.filter(f => f.donde !== 'estudio'), solos = van.filter(f => f.donde === 'estudio'); if (solos.length) await enElEstudio(solos); if (isla.length) await enLaIsla(isla);
  if (!PRUEBA) fs.writeFileSync(path.join(RAIZ, 'web/galeria/fotos.json'), JSON.stringify({ RLR: _RLR, fotos: D.fotos.filter(hay).map(f => ({ id: f.id, tema: f.tema, donde: f.donde || 'isla', titulo: f.titulo, dice: f.dice, w: mide(f)[0], h: mide(f)[1] })) }, null, 1) + '\n');
})().catch(e => { console.error(String(e.stack || e).slice(0, 700)); process.exit(1); });
