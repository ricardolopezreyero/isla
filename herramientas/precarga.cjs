// RLR · Isla La Encantada — Ricardo López Reyero
// Anota qué archivos necesita el mundo para poder caminar, en computadora y en celular → web/mundo/datos/precarga.json
// La portada los baja en segundo plano mientras eliges avatar, así «Entrar a la isla» es casi inmediato.
// Correr al final, antes de publicar, si cambiaron capas, modelos, texturas o cuerpos:   ISLA_GPU=1 node herramientas/precarga.cjs
const fs = require('fs'), path = require('path'), { abre } = require('./pruebas/navegador.cjs');
const _RLR = 'Ricardo López Reyero', WEB = path.resolve(__dirname, '../web');
(async () => {
  const sal = {};
  for (const calidad of ['alta', 'baja']) {
    const vistos = new Set(); let listo = false;
    const { cierra, pagina } = await abre({ consulta: `captura=1&calidad=${calidad}`, ancho: 480, alto: 270, pronto: true, antes: p => p.on('response', r => { const u = new URL(r.url()); if (!listo && r.status() === 200 && u.protocol === 'http:' && !u.pathname.endsWith('/') && !/favicon|precarga\.json/.test(u.pathname)) vistos.add(u.pathname); }) });
    await pagina.waitForTimeout(3000); listo = true; await cierra();             // incluye a los primeros vecinos y a quien recibe
    const peso = u => fs.statSync(path.join(WEB, decodeURIComponent(u))).size, texto = u => /\.(js|css|json)$/.test(u);   // primero el código (chico y bloquea a lo demás), luego lo pesado
    const archivos = [...vistos].map(u => [u, peso(u)]).sort((a, b) => texto(b[0]) - texto(a[0]) || b[1] - a[1]), total = archivos.reduce((s, [, n]) => s + n, 0);
    sal[calidad] = { total, archivos }; console.log(calidad, archivos.length, 'archivos', (total / 1e6).toFixed(1), 'MB');
  }
  fs.writeFileSync(path.join(WEB, 'mundo/datos/precarga.json'), JSON.stringify(sal) + '\n');
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });
