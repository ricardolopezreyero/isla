// RLR · Isla La Encantada — Ricardo López Reyero
// Anota qué archivos necesita el mundo para poder caminar, en computadora y en celular → web/mundo/datos/precarga.json
// La portada los baja en segundo plano mientras eliges avatar, así «Entrar a la isla» es casi inmediato.
// Correr al final, antes de publicar, si cambiaron capas, modelos, texturas o cuerpos:   ISLA_GPU=1 node herramientas/precarga.cjs     (sin tarjeta gráfica: TOPE=900000 node …)
//   node herramientas/precarga.cjs repasa     sin abrir el mundo (1 s): quita lo que ya no existe, pone al día los pesos y suma el código nuevo. Si hay capas, modelos o texturas nuevas no basta: córrela completa.
const fs = require('fs'), path = require('path'), { abre } = require('./pruebas/navegador.cjs');
const _RLR = 'Ricardo López Reyero', WEB = path.resolve(__dirname, '../web');
const NO = /favicon|precarga\.json|modelos\/gente\/p\d+\.glb/;        // quién está cerca cambia con el día: los cuerpos no se adivinan, se piden al verlos
/** Todo el código que un archivo pide al abrirse, y lo que eso pide a su vez. */
function pide(u, van = new Set()) { if (van.has(u)) return van; van.add(u); for (const [, r] of fs.readFileSync(path.join(WEB, u), 'utf8').matchAll(/^\s*(?:import\s|import\{|export\s*[{*])(?:[^'"=;]*?from\s*)?['"](\.[^'"]+\.js)['"]/gm)) pide(path.posix.join(path.posix.dirname(u), r), van); return van; }
function repasa() {
  const f = path.join(WEB, 'mundo/datos/precarga.json'), sal = JSON.parse(fs.readFileSync(f)), hay = u => fs.existsSync(path.join(WEB, decodeURIComponent(u))), peso = u => [u, fs.statSync(path.join(WEB, decodeURIComponent(u))).size], js = u => u.startsWith('/mundo/js/');
  const capas = [...fs.readFileSync(path.join(WEB, 'mundo/js/capas.js'), 'utf8').matchAll(/ruta: '([^']+)'/g)].map(m => '/mundo/js/' + m[1]), entra = pide('/mundo/js/main.js');
  for (const [calidad, d] of Object.entries(sal)) {
    const eran = d.archivos.map(([u]) => u), una = eran.slice(0, d.entrada).filter(hay), dos = eran.slice(d.entrada).filter(hay), ya = new Set(eran), suma = (l, nuevos) => l.splice(l.findLastIndex(js) + 1, 0, ...nuevos.filter(u => !ya.has(u) && ya.add(u)));
    suma(una, [...entra]); suma(dos, [...dos.filter(js), ...capas].flatMap(u => [...pide(u)])); const archivos = [...una, ...dos].map(peso), son = new Set([...una, ...dos]);
    console.log(calidad, archivos.length, 'archivos · fuera:', eran.filter(u => !son.has(u)).join(' ') || 'nada', '· nuevos:', [...son].filter(u => !eran.includes(u)).join(' ') || 'nada'); sal[calidad] = { total: archivos.reduce((s, [, n]) => s + n, 0), entrada: una.length, archivos };
  }
  fs.writeFileSync(f, JSON.stringify(sal) + '\n');
}
if (process.argv[2] === 'repasa') repasa(); else (async () => {
  const sal = {};
  for (const calidad of ['alta', 'baja']) {
    const vistos = new Set(); let fin = false;
    const { cierra, pagina } = await abre({ consulta: `captura=1&sinadelanto=1&calidad=${calidad}`, ancho: 480, alto: 270, pronto: true, antes: p => p.on('response', r => { const u = new URL(r.url()); if (!fin && r.status() === 200 && u.protocol === 'http:' && !u.pathname.endsWith('/') && !NO.test(u.pathname)) vistos.add(u.pathname); }) });
    const entrada = vistos.size;                                                 // lo pedido hasta abrir el telón; lo demás es la segunda tanda
    await pagina.waitForFunction('window.__completo', null, { timeout: +process.env.TOPE || 120000 }); await pagina.waitForTimeout(3000); fin = true; await cierra();   // incluye la segunda tanda
    const peso = u => fs.statSync(path.join(WEB, decodeURIComponent(u))).size, texto = u => /\.(js|css|json)$/.test(u);   // en cada tanda, primero el código (chico y bloquea a lo demás), luego en el orden en que se usa
    const orden = l => [...l.filter(texto), ...l.filter(u => !texto(u))], todos = [...vistos], archivos = [...orden(todos.slice(0, entrada)), ...orden(todos.slice(entrada))].map(u => [u, peso(u)]), total = archivos.reduce((s, [, n]) => s + n, 0);
    sal[calidad] = { total, entrada, archivos }; console.log(calidad, archivos.length, 'archivos', (total / 1e6).toFixed(1), 'MB ·', entrada, 'para entrar');
  }
  fs.writeFileSync(path.join(WEB, 'mundo/datos/precarga.json'), JSON.stringify(sal) + '\n');
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });
