// RLR · Isla La Encantada — Ricardo López Reyero
// Anota qué archivos necesita el mundo para poder caminar, en computadora y en celular → web/mundo/datos/precarga.json
// La portada los baja en segundo plano mientras eliges avatar, así «Entrar a la isla» es casi inmediato.
// Correr al final, antes de publicar, si cambiaron capas, modelos, texturas o cuerpos:   ISLA_GPU=1 node herramientas/precarga.cjs     (sin tarjeta gráfica: TOPE=900000 node …)
//   node herramientas/precarga.cjs repasa     sin abrir el mundo (1 s): quita lo que ya no existe, pone al día los pesos y suma el código nuevo. Si hay capas, modelos o texturas nuevas no basta: córrela completa.
//   ISLA_GPU=1 node herramientas/precarga.cjs frecuentes     (≈ 4 min) recorre los lugares del mapa y anota qué más se usa → datos/frecuentes.json: es lo que la alacena (nucleo/alacena.js) va bajando suave
//   node herramientas/precarga.cjs huellas     (1 s) la versión de cada archivo → datos/huellas.json. Corre sola al publicar y en las pruebas (wrangler.jsonc, «build»); no va al repositorio
const fs = require('fs'), path = require('path'), crypto = require('crypto'), abre = op => require('./pruebas/navegador.cjs').abre(op);
const _RLR = 'Ricardo López Reyero', WEB = path.resolve(__dirname, '../web');
const NO = /favicon|precarga\.json|modelos\/gente\/p\d+\.glb/;        // quién está cerca cambia con el día: los cuerpos no se adivinan, se piden al verlos
/** Todo el código que un archivo pide al abrirse, y lo que eso pide a su vez. */
function pide(u, van = new Set()) { if (van.has(u)) return van; van.add(u); for (const [, r] of fs.readFileSync(path.join(WEB, u), 'utf8').matchAll(/^\s*(?:import\s|import\{|export\s*[{*])(?:[^'"=;]*?from\s*)?['"](\.[^'"]+\.js)['"]/gm)) pide(path.posix.join(path.posix.dirname(u), r), van); return van; }
/** Al principio, lo que hace falta para volar; lo que puede esperar al vuelo (web/mundo/js/nucleo/despues.js) pasa a la segunda tanda. */
const DESPUES = new RegExp(/DESPUES = \/(.+)\/;/.exec(fs.readFileSync(path.join(WEB, 'mundo/js/nucleo/despues.js'), 'utf8'))[1]);
const reparte = (una, dos) => [una.filter(u => !DESPUES.test(u)), [...una.filter(u => DESPUES.test(u)), ...dos]];
function repasa() {
  const f = path.join(WEB, 'mundo/datos/precarga.json'), sal = JSON.parse(fs.readFileSync(f)), hay = u => fs.existsSync(path.join(WEB, decodeURIComponent(u))), peso = u => [u, fs.statSync(path.join(WEB, decodeURIComponent(u))).size], js = u => u.startsWith('/mundo/js/');
  const capas = [...fs.readFileSync(path.join(WEB, 'mundo/js/capas.js'), 'utf8').matchAll(/ruta: '([^']+)'/g)].map(m => '/mundo/js/' + m[1]), entra = pide('/mundo/js/main.js');
  for (const [calidad, d] of Object.entries(sal)) {
    const eran = d.archivos.map(([u]) => u), una = eran.slice(0, d.entrada).filter(hay), dos = eran.slice(d.entrada).filter(hay), ya = new Set(eran), suma = (l, nuevos) => l.splice(l.findLastIndex(js) + 1, 0, ...nuevos.filter(u => !ya.has(u) && ya.add(u)));
    suma(una, [...entra]); suma(dos, [...dos.filter(js), ...capas].flatMap(u => [...pide(u)])); const [va, luego] = reparte(una, dos), archivos = [...va, ...luego].map(peso), son = new Set([...una, ...dos]);
    console.log(calidad, archivos.length, 'archivos · fuera:', eran.filter(u => !son.has(u)).join(' ') || 'nada', '· nuevos:', [...son].filter(u => !eran.includes(u)).join(' ') || 'nada'); sal[calidad] = { total: archivos.reduce((s, [, n]) => s + n, 0), entrada: va.length, archivos };
  }
  fs.writeFileSync(f, JSON.stringify(sal) + '\n');
}
const RESERVADO = /cueva|gruta|submarin|tunel|buceo/i;                 // lo privado no se nombra en ninguna lista pública
function huellas() {
  const sal = {}, anda = d => { for (const f of fs.readdirSync(path.join(WEB, d), { withFileTypes: true })) { const u = d + '/' + f.name; if (f.isDirectory()) anda(u); else if (!f.name.startsWith('.') && !/huellas\.json$/.test(u) && !RESERVADO.test(u)) sal['/' + u] = crypto.createHash('sha1').update(fs.readFileSync(path.join(WEB, u))).digest('hex').slice(0, 8); } };
  for (const d of ['modelos', 'datos', 'tex', 'lib']) anda('mundo/' + d); fs.writeFileSync(path.join(WEB, 'mundo/datos/huellas.json'), JSON.stringify(sal)); console.log(Object.keys(sal).length, 'huellas');
}
/** Lo que pide el mundo al pasear por el mapa, sin lo que ya baja al abrir (precarga.json). Va en el orden del mapa y hasta donde quepa: con lo de abrir y la gente, 100 MB. */
async function frecuentes() {
  const pre = JSON.parse(fs.readFileSync(path.join(WEB, 'mundo/datos/precarga.json'))), f = path.join(WEB, 'mundo/datos/frecuentes.json'), sal = {}, CABE = 78e6;
  for (const calidad of ['alta', 'baja']) {
    const vistos = new Set(), { cierra, pagina } = await abre({ consulta: `sinalacena=1&calidad=${calidad}&captura=1&hora=17`, ancho: 480, alto: 270, pronto: true, antes: p => p.on('response', r => { const u = new URL(r.url()); if (r.status() === 200 && u.protocol === 'http:' && /^\/mundo\/(modelos|datos|tex)\//.test(u.pathname) && !NO.test(u.pathname) && !RESERVADO.test(u.pathname)) vistos.add(u.pathname); }) });
    await pagina.waitForFunction('window.__completo', null, { timeout: 180000 });
    const lugares = await pagina.evaluate(async () => (await import('/mundo/js/nucleo/lugares.js')).LUGARES.filter(l => !l.secreto).map(l => l.id));
    for (const id of lugares) { await pagina.evaluate(async id => { const l = (await import('/mundo/js/nucleo/lugares.js')).LUGARES.find(x => x.id === id).punto(), j = mundo.jugador; j.libre = false; j.coloca(l.e, l.n, l.rumbo, l.h, l.alto); }, id); let n = -1; for (let i = 0; i < 12 && n !== vistos.size; i++) { n = vistos.size; await pagina.waitForTimeout(700); } }
    await cierra(); const abrir = new Set(pre[calidad].archivos.map(a => a[0])), l = [...pre[calidad].archivos.map(a => a[0]).filter(u => /^\/mundo\/(modelos|datos|tex)\//.test(u) && !RESERVADO.test(u)), ...[...vistos].filter(u => !abrir.has(u))]; let s = 0;
    sal[calidad] = l.map(u => [u, fs.statSync(path.join(WEB, decodeURIComponent(u))).size]).filter(([, n]) => (s += n) < CABE); console.log(calidad, lugares.length, 'lugares ·', sal[calidad].length, 'archivos de', l.length, '·', (sal[calidad].reduce((a, [, n]) => a + n, 0) / 1e6).toFixed(1), 'MB');
  }
  sal.media = sal.alta; fs.writeFileSync(f, JSON.stringify(sal) + '\n');
}
if (process.argv[2] === 'repasa') repasa(); else if (process.argv[2] === 'huellas') huellas(); else if (process.argv[2] === 'frecuentes') frecuentes().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); }); else (async () => {
  const sal = {};
  for (const calidad of ['alta', 'baja']) {
    const vistos = new Set(); let fin = false;
    const { cierra, pagina } = await abre({ consulta: `captura=1&sinadelanto=1&calidad=${calidad}`, ancho: 480, alto: 270, pronto: true, antes: p => p.on('response', r => { const u = new URL(r.url()); if (!fin && r.status() === 200 && u.protocol === 'http:' && !u.pathname.endsWith('/') && !NO.test(u.pathname)) vistos.add(u.pathname); }) });
    const entrada = vistos.size;                                                 // lo pedido hasta abrir el telón; lo demás es la segunda tanda
    await pagina.waitForFunction('window.__completo', null, { timeout: +process.env.TOPE || 120000 }); await pagina.waitForTimeout(3000); fin = true; await cierra();   // incluye la segunda tanda
    const peso = u => fs.statSync(path.join(WEB, decodeURIComponent(u))).size, texto = u => /\.(js|css|json)$/.test(u);   // en cada tanda, primero el código (chico y bloquea a lo demás), luego en el orden en que se usa
    const orden = l => [...l.filter(texto), ...l.filter(u => !texto(u))], todos = [...vistos], [va, luego] = reparte(orden(todos.slice(0, entrada)), orden(todos.slice(entrada))), archivos = [...va, ...luego].map(u => [u, peso(u)]), total = archivos.reduce((s, [, n]) => s + n, 0);
    sal[calidad] = { total, entrada: va.length, archivos }; console.log(calidad, archivos.length, 'archivos', (total / 1e6).toFixed(1), 'MB ·', va.length, 'para entrar');
  }
  fs.writeFileSync(path.join(WEB, 'mundo/datos/precarga.json'), JSON.stringify(sal) + '\n');
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });
