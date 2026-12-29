// RLR · Isla La Encantada — Ricardo López Reyero
// La maqueta 3D de la portada: fotografía el mundo real desde arriba, cuadro por cuadro, y guarda dos imágenes en web/img/:
//   isla-arriba.webp   el color (selva, techos, albercas, arena y mar tal como se ven en el mundo)
//   isla-bulto.webp    cuánto sobresale cada cosa del terreno (copas de árboles y edificios), en grises: 0 = suelo, 255 = 45 m
// La portada las monta sobre el relieve (web/maqueta.js). Se corre cuando cambia la isla:
//   ISLA_GPU=1 node herramientas/maqueta.cjs        (necesita ffmpeg con webp, o cwebp, para comprimir)
const fs = require('fs'), path = require('path'), os = require('os'), { execFileSync } = require('child_process'), { abre } = require('./pruebas/navegador.cjs');
const _RLR = 'Ricardo López Reyero', IMG = path.resolve(__dirname, '../web/img'), MEDIA = 2600, N = 4, PX = 768;      // la isla cabe en ±2,600 m con todo y pista; 4 × 4 fotos
(async () => {
  const { pagina, cierra, errores } = await abre({ consulta: 'calidad=alta&captura=1&hora=13.2&sinrevelado=1&gente=0&solo=terreno,mar,edificios,lejos,caminos,playa,cuevas,rocas,arrecife,vegetacion,casas', ancho: 96, alto: 96, tope: 900000 });
  const { color, bulto } = await pagina.evaluate(async ([MEDIA, N, PX]) => {
    mundo.corre(false); const T = mundo.THREE, r = mundo.renderer, ya = t => new Promise(k => setTimeout(k, t)), lado = MEDIA * 2 / N, ALTO = 700, j = mundo.jugador;
    const lienzo = (w, h = w) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
    const C = lienzo(N * PX), B = lienzo(1024), cC = C.getContext('2d'), cB = B.getContext('2d');
    const cam = new T.OrthographicCamera(-lado / 2, lado / 2, lado / 2, -lado / 2, 1, ALTO + 80);
    const foto = new T.WebGLRenderTarget(PX, PX, { type: T.HalfFloatType, samples: 4, depthTexture: new T.DepthTexture(PX, PX, T.FloatType) });
    const plano = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ uniforms: { t: { value: null }, z: { value: null }, m: { value: 0 } }, depthTest: false, vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }',
      fragmentShader: 'varying vec2 u; uniform sampler2D t, z; uniform float m; void main(){ if (m > .5) { float d = texture2D(z, u).r; float q = floor(d * 65535. + .5); gl_FragColor = vec4(floor(q / 256.) / 255., mod(q, 256.) / 255., 0., 1.); } else { \n#ifdef TONE_MAPPING\n gl_FragColor = linearToOutputTexel(vec4(toneMapping(texture2D(t, u).rgb * 1.5), 1.));\n#endif\n } }' }));
    const sola = new T.Scene(); sola.add(plano); const camP = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), sal = new T.WebGLRenderTarget(PX, PX), px = new Uint8Array(PX * PX * 4), imagen = new ImageData(PX, PX);
    const niebla = mundo.escena.fog?.density;
    j.libre = true; mundo.capas.yo && (mundo.capas.yo.grupo && (mundo.capas.yo.grupo.visible = false));
    // El caminante se para lejos, mar adentro: así toda la isla se dibuja con el mismo detalle y no quedan manchas donde está la cámara
    j.pos.set(0, 130, 4200); j.incl = -0.1; j.rumbo = 0; r.setSize(64, 64, false); for (let i = 0; i < 12; i++) { mundo.paso(0.25); await ya(60); } r.setSize(PX, PX, false);
    mundo.escena.traverse(o => { const u = o.material?.uniforms; if (u?.uSol && u.uColSol) u.uSol.value.set(0, -1, 0); });      // el brillo del sol en el mar lo pone la portada, según desde dónde se mire
    for (let f = 0; f < N; f++) for (let c = 0; c < N; c++) {
      const x = -MEDIA + lado * (c + 0.5), z = -MEDIA + lado * (f + 0.5);
      if (mundo.escena.fog) mundo.escena.fog.density = 0;
      cam.position.set(x, ALTO, z); cam.up.set(0, 0, -1); cam.lookAt(x, 0, z); cam.updateMatrixWorld(true);
      const nubes = []; mundo.escena.traverse(o => { if (o.visible && (/nube|humo|niebla|cielo/i.test(o.name))) { o.visible = false; nubes.push(o); } });
      r.setRenderTarget(foto); r.clear(); r.render(mundo.escena, cam); for (const o of nubes) o.visible = true;
      plano.material.uniforms.t.value = foto.texture; plano.material.uniforms.z.value = foto.depthTexture;
      for (const m of [0, 1]) {
        plano.material.uniforms.m.value = m; plano.material.toneMapped = !m;
        if (m) { r.setRenderTarget(sal); r.render(sola, camP); r.readRenderTargetPixels(sal, 0, 0, PX, PX, px); }
        else { r.setRenderTarget(null); r.render(sola, camP); cC.drawImage(r.domElement, 0, 0, r.domElement.width, r.domElement.height, c * PX, f * PX, PX, PX); }
      }
      r.setRenderTarget(null);
      for (let y = 0; y < PX; y++) for (let i = 0; i < PX; i++) {                   // profundidad (el mundo la guarda al revés: 1 = cerca) → altura → cuánto sobresale del terreno (o del mar)
        const o = ((PX - 1 - y) * PX + i) * 4, d = (px[o] * 256 + px[o + 1]) / 65535, h = ALTO - (1 + (1 - d) * (ALTO + 79)), e = x - lado / 2 + (i + 0.5) / PX * lado, n = -(z - lado / 2 + (y + 0.5) / PX * lado);
        const v = Math.max(0, Math.min(255, (h - Math.max(0, mundo.altura(e, n))) / 45 * 255)), k = (y * PX + i) * 4; imagen.data[k] = imagen.data[k + 1] = imagen.data[k + 2] = v; imagen.data[k + 3] = 255;
      }
      const t = lienzo(PX); t.getContext('2d').putImageData(imagen, 0, 0); cB.drawImage(t, c * 256, f * 256, 256, 256);
    }
    if (mundo.escena.fog) mundo.escena.fog.density = niebla;
    const F = lienzo(3072); F.getContext('2d').drawImage(C, 0, 0, 3072, 3072); const G = lienzo(1024); G.getContext('2d').drawImage(B, 0, 0, 1024, 1024);
    return { color: F.toDataURL('image/png'), bulto: G.toDataURL('image/png') };
  }, [MEDIA, N, PX]);
  await cierra(); const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'maqueta-'));
  for (const [n, d, q] of [['isla-arriba', color, '80'], ['isla-bulto', bulto, '78']]) {
    const p = path.join(tmp, n + '.png'), s = path.join(IMG, n + '.webp'); fs.writeFileSync(p, Buffer.from(d.split(',')[1], 'base64'));
    try { execFileSync('cwebp', ['-quiet', '-q', q, '-m', '6', p, '-o', s]); } catch { execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', p, '-c:v', 'libwebp', '-quality', q, s]); }
    console.log(n, Math.round(fs.statSync(s).size / 1024), 'KB');
  }
  if (errores.length) console.log(errores.slice(0, 3)); fs.rmSync(tmp, { recursive: true });
})().catch(e => { console.error(String(e).slice(0, 900)); process.exit(1); });
