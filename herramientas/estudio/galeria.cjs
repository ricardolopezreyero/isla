// RLR · Isla La Encantada — Ricardo López Reyero
// Las fotos de la galería (/galeria): lee data/galeria.json y deja cada foto en web/galeria/fotos/<id>.webp, la chica en <id>.m.webp y la lista en web/galeria/fotos.json
//   ISLA_GPU=1 node herramientas/estudio/galeria.cjs [id,id…|falta]        PRUEBA=<carpeta>: chicas y rápidas, para escoger el ángulo (no toca web/) · LISTA=<otra lista.json>
// Cada foto se suma de muchas tomas del mismo instante, moviendo la cámara menos de un punto: las orillas y las hojas salen limpias. Con «lente» la cámara
// también se mueve dentro del cristal (en metros) y enfoca a la persona: el fondo se desenfoca como en una cámara de verdad.
// libre: metros a la redonda sin gente (que nadie tape la foto).
// modelo: { quien: 'mujer' | 'hombre' (los dos del motor de cerca, avatar.capitaltorreon.com), top, color, bottom, abajo, zapatos, pelo, cara, fuerza, gira, lado: metros a la derecha de la foto, vista: { alto, pitch, dist, fov }, sol, cielo,
// rasgos: { face, body, skin, hair, eyes, brows, beard } }: lo que lo hace otra persona, sobre los dos de base. Todas son inventadas.
// posa con su propio motor, el que hace la piel, el pelo y la tela de cerca. En la isla, primero se toma el lugar desenfocado y TODA la luz que le llega ahí (una esfera con el cielo, el piso y los edificios,
// más el sol en su lugar), y con esa misma luz se le retrata: por eso se ve parada ahí.
// Las vistas se escriben igual que en herramientas/pruebas/album.cjs. persona: { avatar, d: metros a la cámara, lado, giro: grados (0 = te ve), postura, camisa, abajo, ojo: metros del piso a la cámara (1.5), baja: grados que mira hacia abajo, relleno: cuánta luz le rebota (como la pantalla blanca del fotógrafo) }
const fs = require('fs'), path = require('path'), { abre, sirve, lanza, delAvatar } = require('../pruebas/navegador.cjs');
const _RLR = 'Ricardo López Reyero', RAIZ = path.resolve(__dirname, '../..'), D = JSON.parse(fs.readFileSync(process.env.LISTA || path.join(RAIZ, 'data/galeria.json'), 'utf8'));
const PRUEBA = process.env.PRUEBA, DIR = PRUEBA || path.join(RAIZ, 'web/galeria/fotos'), TAM = { ancha: [2560, 1440], isla: [2400, 1600], estudio: [1600, 2000] };
const guarda = (n, url) => fs.writeFileSync(path.join(DIR, n), Buffer.from(url.split(',')[1], 'base64'));
const mide = f => { const [w, h] = TAM[f.tema === 'isla' ? 'ancha' : f.donde]; return PRUEBA ? [w * 0.3 | 0, h * 0.3 | 0] : [w, h]; };

/** Corre dentro de la página: suma `n` tomas y devuelve la foto y su miniatura. */
function sumador() {
  const LIN = Float32Array.from({ length: 256 }, (_, i) => (i / 255) ** 2.2);
  window.suma = async (lienzo, W, H, n, toma, exacta) => {
    const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d', { willReadFrequently: true }), s = new Float32Array(W * H * 3);
    for (let k = 0; k < n; k++) { await toma(k); g.drawImage(lienzo, 0, 0, W, H); const d = g.getImageData(0, 0, W, H).data; for (let i = 0, j = 0; i < d.length; i += 4, j += 3) { s[j] += LIN[d[i]]; s[j + 1] += LIN[d[i + 1]]; s[j + 2] += LIN[d[i + 2]]; } if (k % 4 === 3) await new Promise(r => setTimeout(r)); }
    const im = g.createImageData(W, H); for (let i = 0, j = 0; j < s.length; i += 4, j += 3) { const t = Math.random() - 0.5; for (let q = 0; q < 3; q++) im.data[i + q] = 255 * (s[j + q] / n) ** (1 / 2.2) + t + 0.5; im.data[i + 3] = 255; }
    g.putImageData(im, 0, 0); const m = document.createElement('canvas'), w = Math.min(720, W); m.width = w; m.height = Math.round(H * w / W); const gm = m.getContext('2d'); gm.imageSmoothingQuality = 'high'; gm.drawImage(c, 0, 0, m.width, m.height);
    return { grande: exacta ? c.toDataURL('image/png') : c.toDataURL('image/webp', 0.9), chica: m.toDataURL('image/webp', 0.8) };
  };
  window.halton = (i, b) => { let f = 1, r = 0; for (i++; i; i = Math.floor(i / b)) { f /= b; r += f * (i % b); } return r; };
}

/** Corre dentro de la isla: la luz que llega a este punto, de todos lados (512 × 256, en RGBE) y el sol. */
async function luzDeAqui() {
  const T = await import('three'), r = mundo.renderer, c = new T.PerspectiveCamera(90, 1, 0.3, 9000), N = 256, rt = new T.WebGLRenderTarget(N, N, { type: T.FloatType }), caras = [], W = 512, H = 256, B = new Uint8Array(W * H * 4), d = new T.Vector3();
  c.position.copy(mundo.camara.position); c.layers.mask = mundo.camara.layers.mask;
  for (const [f, u] of [[[1, 0, 0], [0, 1, 0]], [[-1, 0, 0], [0, 1, 0]], [[0, 0, 1], [0, 1, 0]], [[0, 0, -1], [0, 1, 0]], [[0, 1, 0], [0, 0, 1]], [[0, -1, 0], [0, 0, 1]]]) {
    const F = new T.Vector3(...f), U = new T.Vector3(...u), px = new Float32Array(N * N * 4); c.up.copy(U); c.lookAt(c.position.clone().add(F)); c.updateMatrixWorld(); r.setRenderTarget(rt); r.clear(); r.render(mundo.raiz, c); r.readRenderTargetPixels(rt, 0, 0, N, N, px); caras.push({ F, U, R: F.clone().cross(U), px }); }
  r.setRenderTarget(null); rt.dispose();
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const la = Math.PI / 2 - (y + 0.5) / H * Math.PI, ph = ((x + 0.5) / W - 0.5) * 2 * Math.PI; d.set(Math.sin(ph) * Math.cos(la), Math.sin(la), -Math.cos(ph) * Math.cos(la));
    let k = caras[0]; for (const q of caras) if (d.dot(q.F) > d.dot(k.F)) k = q;
    const z = d.dot(k.F), i = Math.min(N - 1, (d.dot(k.R) / z * 0.5 + 0.5) * N | 0), j = Math.min(N - 1, (d.dot(k.U) / z * 0.5 + 0.5) * N | 0), o = (j * N + i) * 4, v = [0, 1, 2].map(q => { const n = k.px[o + q]; return n > 0 ? Math.min(n, 40) : 0; });
    const m = Math.max(...v), e = m > 1e-9 ? Math.floor(Math.log2(m)) + 1 : 0; for (let q = 0; q < 3; q++) B[(y * W + x) * 4 + q] = Math.min(255, v[q] * 2 ** (8 - e)); B[(y * W + x) * 4 + 3] = m > 1e-9 ? e + 128 : 0; }
  const S = mundo.amb.sol, s = S.position.clone().sub(S.target.position).normalize(); let b = ''; for (let i = 0; i < B.length; i += 8192) b += String.fromCharCode(...B.subarray(i, i + 8192));
  return { luz: btoa(b), rumbo: mundo.jugador.rumbo, sol: { rumbo: Math.atan2(s.x, -s.z), alto: Math.asin(s.y), color: S.color.toArray().map(x => x * S.intensity) } };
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
    const luz = f.modelo && await pagina.evaluate(luzDeAqui);
    const s = await pagina.evaluate(async ([W, H, n, lente, foco, exacta]) => {
      const r = mundo.renderer, w = innerWidth, h = innerHeight, c = mundo.camara, T = mundo.THREE || await import('three'); pinta(true); c.aspect = W / H; c.updateProjectionMatrix();
      for (let i = 0; i < 30; i++) { mundo.paso(1 / 20); await new Promise(r => setTimeout(r, 25)); }
      r.setSize(W, H, false); c.aspect = W / H; c.updateProjectionMatrix(); for (let i = 0; i < 3; i++) { mundo.paso(1 / 30); await new Promise(r => setTimeout(r, 0)); }
      const p0 = c.position.clone(), q0 = c.quaternion.clone(), X = new T.Vector3(1, 0, 0).applyQuaternion(q0), Y = new T.Vector3(0, 1, 0).applyQuaternion(q0), alto = 2 * Math.tan(c.fov * Math.PI / 360) * foco, R = mundo.revelado, luz = mundo.raiz;
      const t = mundo.reloj.t, s = await suma(r.domElement, W, H, n, k => {
        const rr = Math.sqrt((k + 0.5) / n) * lente, a = k * 2.399963, lx = Math.cos(a) * rr, ly = Math.sin(a) * rr;                     // un punto del cristal
        c.position.copy(p0).addScaledVector(X, lx).addScaledVector(Y, ly); c.quaternion.copy(q0);
        c.setViewOffset(W, H, halton(k, 2) - 0.5 - lx / alto * H, halton(k, 3) - 0.5 + ly / alto * H, W, H); c.updateMatrixWorld(true);          // enfocado a `foco` metros
        R.dibuja(luz, c, mundo.amb, t, 0);
      }, exacta);
      c.clearViewOffset(); c.position.copy(p0); c.quaternion.copy(q0); r.setSize(w, h, false); if (window.modelo) { mundo.capas.gente.despide(window.modelo); window.modelo = null; } return s;
    }, [W, H, f.tomas || (PRUEBA ? (f.lente ? 60 : 6) : f.lente ? 240 : 24), f.lente || 0, f.persona?.d || f.modelo?.vista?.dist || 10, !!f.modelo]);
    if (f.modelo) { FONDOS[f.id] = { ...luz, foto: s.grande }; console.log(f.id, 'el lugar y su luz', ((Date.now() - t0) / 1000).toFixed(0) + ' s'); continue; }
    guarda(f.id + '.webp', s.grande); if (!PRUEBA) guarda(f.id + '.m.webp', s.chica); console.log(f.id, quien || '', ((Date.now() - t0) / 1000).toFixed(0) + ' s');
  }
  await cierra(); console.log(errores.length ? errores.slice(0, 5) : 'sin errores');
}

const FONDOS = {}, VISTA = { alto: 1.5, pitch: 0, dist: 2.3, fov: 20 };
/** Los dos del motor de cerca. La foto es la de su modo de cámara: cientos de tomas sumadas con luz de verdad. */
async function conElMotor(lista) {
  const nav = await lanza();
  for (const quien of ['mujer', 'hombre']) {
    const van = lista.filter(f => f.modelo.quien === quien); if (!van.length) continue;
    const p = await nav.newPage({ viewport: { width: 480, height: 600 }, deviceScaleFactor: 1 }); p.setDefaultTimeout(600000); p.on('pageerror', e => console.log('error:', String(e).slice(0, 300)));
    await p.goto(`https://avatar.capitaltorreon.com/${quien}/?vista=medio&luz=estudio`); await p.waitForFunction('window.LISTO', null, { timeout: 120000 }); await p.evaluate(sumador);
    for (const f of van) {
      const t0 = Date.now(), [W, H] = mide(f), s = await p.evaluate(async ([m, V, W, H, fondo, n]) => {
        const { E } = YO, P = E.params, rad = Math.PI / 180, Q = JSON.parse(document.querySelector('#quien').textContent); window.PAUSA = true; const gira = m.gira ?? 18, base = window.base ||= structuredClone({ ...P, face: E.human.sliders.face, body: E.human.sliders.body }), G = m.rasgos || {};
        for (const k of ['skin', 'hair', 'eyes', 'brows', 'beard', 'lashes']) Object.assign(P[k], structuredClone(base[k]), k === 'hair' && m.pelo ? Q.pelo[m.pelo][1] : {}, G[k]);
        for (const k in base.face) E.human.setFace(k, base.face[k] + (G.face?.[k] || 0)); for (const k in base.body) E.human.setBody(k, base.body[k] + (G.body?.[k] || 0));
        Object.assign(P.clothes, { top: m.top, topColor: m.color, bottom: m.bottom || 'jeans', bottomColor: m.abajo || '#1b2233', shoes: m.zapatos || 'sneakers' });
        P.acting.feeling = m.cara || 'Smile'; P.acting.strength = m.fuerza ?? 0.45; Object.assign(P, { grain: 0.012, vignette: 0, bloom: 0, aperture: m.apertura || 4, hairSamples: 8, exposure: m.expo || 1, warmth: m.calor || 0 });
        Object.assign(E.camera, { target: [-Math.cos(gira * rad) * (m.lado || 0), V.alto, Math.sin(gira * rad) * (m.lado || 0)], yaw: gira, pitch: V.pitch, dist: V.dist, fov: V.fov }); P.key.on = P.rim.on = false; E.env.yaw = 0;
        if (fondo) {
          const gl = E.gl, b = atob(fondo.luz), bytes = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) bytes[i] = b.charCodeAt(i);
          for (let i = 0; i < bytes.length; i += 4) { const g = bytes[i] * 0.2126 + bytes[i + 1] * 0.7152 + bytes[i + 2] * 0.0722; for (let k = 0; k < 3; k++) bytes[i + k] = g + (bytes[i + k] - g) * (m.tinte ?? 0.5); }   // el fotógrafo balancea el blanco: ni azul de cielo ni verde de selva en la piel
          const cero = Array.from({ length: 9 }, () => [0, 0, 0]); E.env.cur = await E.env._load({ id: 'isla', bytes: bytes.buffer, sh: cero, lights: [], behind: 0.5, level: 1 }); E.env.version++; E.env.floor = async () => null; E.env.yaw = gira * rad + fondo.rumbo;
          // la foto del lugar, de regreso a luz: al revelarse junto con la persona queda igual que estaba
          const im = await createImageBitmap(await (await fetch(fondo.foto)).blob()), c = new OffscreenCanvas(W, H), g = c.getContext('2d'); g.drawImage(im, 0, 0, W, H); const d = g.getImageData(0, 0, W, H).data, F = new Float32Array(W * H * 4), y = [0, 0, 0]; let suma = 0;
          const lin = Float32Array.from({ length: 256 }, (_, i) => (i /= 255) <= 0.04045 ? i / 12.92 : ((i + 0.055) / 1.055) ** 2.4), cur = v => { v = Math.min(v, 0.97); const A = 1.2236 - 1.1879 * v, B = 0.0298 - 0.0492 * v; return (-B + Math.sqrt(B * B + 4 * A * 0.0999 * v)) / (2 * A); };
          for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
            const o = (j * W + i) * 4, q = ((H - 1 - j) * W + i) * 4; for (let k = 0; k < 3; k++) y[k] = lin[d[o + k]]; const l = y[0] * 0.2126 + y[1] * 0.7152 + y[2] * 0.0722, u = Math.min(1, Math.max(0, (l - 0.5) / 0.4)), k1 = 0.89 * (1 - 0.8 * u * u * (3 - 2 * u));
            for (let k = 0; k < 3; k++) y[k] = cur(Math.max(0, l + (y[k] - l) / k1)); const L = y[0] * 0.2126 + y[1] * 0.7152 + y[2] * 0.0722; suma += L; for (let k = 0; k < 3; k++) F[q + k] = Math.max(0, L + (y[k] - L) / 0.91 - 0.0045) / P.exposure; }
          // cuánta luz: la que hace que el lugar mida lo mismo en la foto y en la esfera
          const e = E.env.cur; let a = 0, w = 0; for (let j = 0; j < e.h; j++) { const la = 90 - (j + 0.5) / e.h * 180; if (Math.abs(la - V.pitch * -1) > V.fov / 2) continue; for (let i = 0; i < e.w; i++) { let r = ((i + 0.5) / e.w - 0.5) * 360 - fondo.rumbo / rad; r = ((r + 540) % 360) - 180; if (Math.abs(r) > V.fov * W / H / 2) continue; const o = (j * e.w + i) * 4; a += e.f[o] * 0.2126 + e.f[o + 1] * 0.7152 + e.f[o + 2] * 0.0722; w++; } }
          const I = P.envIntensity = suma / (W * H) / (a / w) * (m.cielo ?? 1); for (let i = 0; i < F.length; i++) F[i] /= I;
          const t = { tex: gl.createTexture(), target: gl.TEXTURE_2D, w: W, h: H }; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.tex); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, W, H, 0, gl.RGBA, gl.FLOAT, F); for (const q of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, q, gl.LINEAR); for (const q of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, q, gl.CLAMP_TO_EDGE);
          E.room.draw = () => { E.room.out = [t, E.black]; }; P.backdrop = 'room';
          const S = fondo.sol, k = S.color, l = k[0] * 0.2126 + k[1] * 0.7152 + k[2] * 0.0722, h = S.rumbo - E.env.yaw; Object.assign(P.key, { on: (m.sol ?? 1) > 0, yaw: 180 - h / rad, pitch: S.alto / rad, power: l * I / (m.cielo ?? 1) * (m.sol ?? 1), size: 5, warm: Math.max(-1, Math.min(2, (1 - k[2] / l) / 0.42)) }); window.dijo = { I, power: P.key.power, yaw: P.key.yaw, alto: P.key.pitch };
        } else {
          await E.env.set('softbox'); P.backdrop = 'color'; P.backdropColor = m.fondo || [0.05, 0.055, 0.065]; const L = m.luz || [0.5, [-34, 30, 1.75, 20, 0.1], [160, 28, 1.5, 9, 0]], pon = (o, v) => Object.assign(o, { on: true, yaw: v[0], pitch: v[1], power: v[2], size: v[3], warm: v[4] }); P.envIntensity = L[0]; pon(P.key, L[1]); pon(P.rim, L[2]);
        }
        E.eyePos = null; await E.settled(20000); E.eyePos = null; for (let i = 0; i < 90; i++) E.step(1 / 30);
        const r = await E.renderPhoto({ width: W, height: H, samples: n }), c = document.createElement('canvas'); c.width = r.width; c.height = r.height; c.getContext('2d').putImageData(new ImageData(r.data, r.width, r.height), 0, 0); return suma(c, W, H, 1, () => {});
      }, [f.modelo, { ...VISTA, ...f.modelo.vista }, W, H, FONDOS[f.id], PRUEBA ? 64 : 384]);
      guarda(f.id + '.webp', s.grande); if (!PRUEBA) guarda(f.id + '.m.webp', s.chica); console.log(f.id, ((Date.now() - t0) / 1000).toFixed(0) + ' s', JSON.stringify(await p.evaluate(() => window.dijo || '')));
    }
    await p.close();
  }
  await nav.close();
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
  const isla = van.filter(f => f.donde !== 'estudio'), solos = van.filter(f => f.donde === 'estudio' && !f.modelo), motor = van.filter(f => f.modelo); if (solos.length) await enElEstudio(solos); if (isla.length) await enLaIsla(isla); if (motor.length) await conElMotor(motor);
  if (!PRUEBA) fs.writeFileSync(path.join(RAIZ, 'web/galeria/fotos.json'), JSON.stringify({ RLR: _RLR, fotos: D.fotos.filter(hay).map(f => ({ id: f.id, tema: f.tema, donde: f.donde || 'isla', titulo: f.titulo, dice: f.dice, w: mide(f)[0], h: mide(f)[1] })) }, null, 1) + '\n');
})().catch(e => { console.error(String(e.stack || e).slice(0, 700)); process.exit(1); });
