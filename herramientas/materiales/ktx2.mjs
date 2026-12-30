// RLR · Isla La Encantada — Ricardo López Reyero
// Texturas para celular: junto a cada imagen repetible deja su versión .ktx2, que la gráfica guarda comprimida (ocho veces menos
// memoria, y sin pausa al subirla). La computadora sigue usando la original, más fina. Sólo rehace las que cambiaron.
//   npm i --no-save ktx2-encoder sharp && node herramientas/materiales/ktx2.mjs
// Cuáles: tex/escaneo/*.webp, tex/comida/*.webp, tex/*.jpg y modelos/objetos/impreso_*.webp. La misma regla está en js/nucleo/carga.js (CON_KTX2).
import fs from 'fs'; import path from 'path'; import crypto from 'crypto'; import { Worker, isMainThread, parentPort } from 'worker_threads'; import { fileURLToPath } from 'url'; import { cpus } from 'os';
const _RLR = 'Ricardo López Reyero', WEB = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../web/mundo'), LISTA = path.join(WEB, 'tex/ktx2.json');
const NO = /via_lactea|agua_n/;                                                     // degradados finos: comprimidos se escalonan
if (isMainThread) {
  const todas = [...['tex/escaneo', 'tex/comida', 'tex'].flatMap(d => fs.readdirSync(path.join(WEB, d)).filter(f => /\.(webp|jpg)$/.test(f)).map(f => `${d}/${f}`)), ...fs.readdirSync(path.join(WEB, 'modelos/objetos')).filter(f => /^impreso_.*\.webp$/.test(f)).map(f => 'modelos/objetos/' + f)].filter(f => !NO.test(f));
  const hechas = fs.existsSync(LISTA) ? JSON.parse(fs.readFileSync(LISTA)) : {}, firma = f => crypto.createHash('sha1').update(fs.readFileSync(path.join(WEB, f))).digest('hex').slice(0, 10);
  const cola = todas.filter(f => hechas[f] !== firma(f)); let kb = 0; if (!cola.length) console.log('nada cambió');
  await Promise.all(Array.from({ length: Math.min(cpus().length, 6) }, () => new Promise((fin, mal) => {
    if (!cola.length) return fin(); const w = new Worker(fileURLToPath(import.meta.url)), sigue = () => cola.length ? w.postMessage(cola.pop()) : w.terminate().then(fin);
    w.on('message', ([f, n, ms]) => { hechas[f] = firma(f); kb += n; console.log(f, n, 'KB', ms, 'ms'); fs.writeFileSync(LISTA, JSON.stringify(Object.fromEntries(Object.entries(hechas).sort()), null, 1) + '\n'); sigue(); }); w.on('error', mal); sigue();
  }))); console.log('listo ·', kb, 'KB nuevos');
} else {
  const { encodeToKTX2 } = await import('ktx2-encoder'), sharp = (await import('sharp')).default;
  const imageDecoder = async b => { const { data, info } = await sharp(b).ensureAlpha().raw().toBuffer({ resolveWithObject: true }); return { data: new Uint8Array(data), width: info.width, height: info.height }; };
  parentPort.on('message', async f => {
    const t = Date.now(), dato = /_[nr]\.\w+$/.test(f), r = await encodeToKTX2(fs.readFileSync(path.join(WEB, f)), { imageDecoder, enableDebug: false, isUASTC: false, qualityLevel: /_n\./.test(f) ? 235 : 200, compressionLevel: 1, generateMipmap: true, isYFlip: !/impreso_/.test(f), isNormalMap: /_n\./.test(f), isPerceptual: !dato, isSetKTX2SRGBTransferFunc: !dato });
    fs.writeFileSync(path.join(WEB, f.replace(/\.\w+$/, '.ktx2')), r); parentPort.postMessage([f, r.length >> 10, Date.now() - t]);
  });
}
