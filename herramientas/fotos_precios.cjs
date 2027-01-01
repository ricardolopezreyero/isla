// RLR · Isla La Encantada — Ricardo López Reyero
// Las fotos de la lista de precios, sacadas del mundo mismo: lo que ves en la foto es lo que te sirven y a donde te llevan. Salen en web/mundo/fotos/<id>.webp
//   node herramientas/fotos_precios.cjs carta [id …]      cada platillo y cada bebida sobre una mesa de nogal (c_ramen, b_mojito)
//   node herramientas/fotos_precios.cjs lugares [id …]    cada villa, cada ala del hotel y cada yate, desde su mejor lado
// Sin ids las saca todas las que falten; con ids, las repite. Después: node herramientas/precios.mjs revisa
const fs = require('fs'), path = require('path'), { abre } = require('./pruebas/navegador.cjs');
const _RLR = 'Ricardo López Reyero', RAIZ = path.resolve(__dirname, '..'), SALE = path.join(RAIZ, 'web/mundo/fotos'), [que, ...ids] = process.argv.slice(2);
const lista = JSON.parse(fs.readFileSync(path.join(RAIZ, 'web/mundo/datos/precios.json'))).articulos.filter(a => a.foto.startsWith('./fotos/') && (que === 'carta') === (a.cat === 'alimentos') && (ids.length ? ids.includes(a.id) : !fs.existsSync(path.join(SALE, a.id + '.webp')))).filter((a, i) => !process.env.PARTE || i % +process.env.PARTE.split('/')[1] === +process.env.PARTE.split('/')[0]);      // PARTE=0/2 y PARTE=1/2: dos a la vez
const ANCHO = 480, ALTO = 360;
/** Del dibujo del navegador a webp, sin instalar nada: lo convierte la misma página. */
const guarda = async (pagina, id, calidad) => { const png = (await pagina.screenshot()).toString('base64'), b = await pagina.evaluate(async ([png, q]) => { const i = new Image(); i.src = 'data:image/png;base64,' + png; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; c.getContext('2d').drawImage(i, 0, 0); return c.toDataURL('image/webp', q).split(',')[1]; }, [png, calidad]); fs.writeFileSync(path.join(SALE, id + '.webp'), Buffer.from(b, 'base64')); return Math.round(b.length * 0.75 / 1024); };

async function carta() {
  const { pagina, cierra } = await abre({ consulta: 'solo=terreno,objetos,platillos,bebidas&calidad=alta&captura=1&hora=10.5&nubes=0&pos=17,-1300,180', ancho: ANCHO, alto: ALTO, tope: 900000 });
  await pagina.evaluate(async () => {
    mundo.corre(false); const T = mundo.THREE, { material } = await import('/mundo/js/materiales/materiales.js'), ya = t => new Promise(r => setTimeout(r, t));
    const g = new T.BoxGeometry(9, 0.05, 9), uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 9, uv.getY(i) * 9); const mesa = new T.Mesh(g, material('nogal')); mesa.receiveShadow = true;
    const X = 17, Y = mundo.jugador.pos.y + 0.75, Z = 1302; mesa.position.set(X, Y - 0.025, Z); mundo.raiz.add(mesa); if (mundo.capas.yo?.grupo) mundo.capas.yo.grupo.visible = false;
    const cv = document.createElement('canvas'); cv.width = cv.height = 128; const c = cv.getContext('2d'), q = c.createRadialGradient(64, 64, 20, 64, 64, 64); q.addColorStop(0, 'rgba(0,0,0,.75)'); q.addColorStop(0.62, 'rgba(0,0,0,.42)'); q.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = q; c.fillRect(0, 0, 128, 128);
    const sombra = new T.Mesh(new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ map: new T.CanvasTexture(cv), transparent: true, depthWrite: false })); sombra.position.set(X + 0.006, Y + 0.002, Z + 0.004); mundo.raiz.add(sombra);
    const P = mundo.capas.platillos, B = mundo.capas.bebidas, m = new T.Matrix4(), cam = mundo.camara, ve = new T.Vector3(); let era = null;
    window.retrata = async (id, esBebida) => {
      era?.levanta(era.cual); const cual = 'foto:' + id; m.makeRotationY(0.35).setPosition(X, Y, Z); let alto = 0.05, ancho = 0.3;
      const s = (esBebida ? B : P).sirve(id, m, cual) || (esBebida ? B : P).sitios.get(cual); era = { cual, levanta: c => { if (!esBebida) return P.levanta(c); if (s.h) B.lote.muestra(s.h, false); } };
      const L = (esBebida ? B : P).lote; for (let k = 0; k < 400 && !s.h; k++) { mundo.paso(0.05); await ya(20); }
      if (esBebida) { L.nivel(s.h, 1); L.fino(s.h, true); L.apura(); L.fino(s.h, true); L.actualiza(3, mundo.camara.position, 1); }
      else { const t = s.h.t; for (let k = 0; k < 600 && !L.niveles.cerca.de.has(t * 5); k++) { L.pide(t, 0, 'cerca'); L.actualiza(3); await ya(15); } L._toma(s.h, 'cerca'); }
      if (esBebida) { const b = B.lote.bebida(id), h = (await import('/mundo/js/objetos/bebidas_molde.js')).medidasDe(b); alto = Math.max(0.09, (h.alto || h.lleno * 1.15) / 100 + 0.02); ancho = Math.max(alto * 0.9, 0.12); } else { const c = P.carta[id].caja; alto = c[5]; ancho = Math.max(c[3] - c[0], c[4] - c[1]); }
      sombra.scale.setScalar(esBebida ? 0.13 : ancho * 1.12); const baja = esBebida ? 0.3 : 0.62, mide = Math.max(ancho * 1.12, alto * 1.5), d = mide / 2 / Math.tan(13 * Math.PI / 180) * (esBebida ? 1.05 : 0.86);
      cam.fov = 26; cam.near = 0.02; cam.updateProjectionMatrix(); ve.set(X, Y + alto * 0.46, Z); cam.position.set(X + Math.sin(0.2) * Math.cos(baja) * d, ve.y + Math.sin(baja) * d, Z + Math.cos(0.2) * Math.cos(baja) * d); cam.lookAt(ve); cam.updateMatrixWorld();
      return { d, alto, ancho };
    };
    window.tira = () => { mundo.revelado ? mundo.revelado.dibuja(mundo.raiz, mundo.camara, mundo.amb, mundo.reloj.t, 0) : mundo.renderer.render(mundo.escena, mundo.camara); };
  });
  for (const a of lista) { const r = await pagina.evaluate(([id, b]) => retrata(id, b).then(r => { tira(); return r; }), [a.id.slice(2), !!a.bebida]); console.log(a.id, await guarda(pagina, a.id, 0.82), 'KB', JSON.stringify(r)); }
  await cierra();
}
fs.mkdirSync(SALE, { recursive: true }); console.log(lista.length, 'por sacar');
(que === 'carta' ? carta() : require('./fotos_lugares.cjs')({ lista, guarda, abre, ANCHO, ALTO })).catch(e => { console.error(String(e.stack || e).slice(0, 1500)); process.exit(1); });
