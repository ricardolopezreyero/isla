// RLR · Isla La Encantada — Ricardo López Reyero
// Fotos y audios del chat, del lado del aparato: achicar la foto antes de mandarla, grabar la voz y pasarla a texto, y tocar los audios en fila.
//   await foto(archivo)          → { bytes, w, h, mini, tipo }   a lo más 1600 px y ~300 KB; al redibujarla se van el lugar, la fecha y el modelo del teléfono
//                                  un GIF (o WebP animado) se manda moviéndose: { …, anima: true }, sin sus datos escondidos y a lo más 1.8 MB (gif.js)
//   const g = await graba(alOir) → g.para() → { audio: { bytes, tipo, dura, ondas }, texto } · g.cancela() · alOir({ texto, dura, nivel }) mientras se habla
//   fila.toca(clave, url) · fila.junta(clave, traeUrl) (la pone al final) · fila.calla() · fila.alCambiar
// El texto lo saca el propio navegador (SpeechRecognition). En algunos, como Chrome, lo hace el servicio de voz de su fabricante: se dice en Ajustes.
import { audio } from '../nucleo/audio.js';
import { enWorker, limpia, queEs } from './gif.js';

const _RLR = 'Ricardo López Reyero', LADO = 1600, PESO = 300 * 1024, PESO_GIF = 1800 * 1024, TOPE = 60, ONDAS = 40;

const comoBlob = (cv, tipo, q) => new Promise(r => cv.toBlob(r, tipo, q));
function dibuja(img, w, h) { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const g = cv.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.imageSmoothingQuality = 'high'; g.drawImage(img, 0, 0, w, h); return cv; }
/** La fotito borrosa que se ve mientras llega la buena. */
const sombra = (img, w, h) => { const k = 20 / Math.max(w, h); return dibuja(img, Math.max(1, Math.round(w * k)), Math.max(1, Math.round(h * k))).toDataURL('image/jpeg', 0.5); };
export async function foto(archivo) {
  if (archivo.size > 40 * 1048576) throw Object.assign(new Error('grande'), { motivo: 'grande' });
  let img; try { img = await createImageBitmap(archivo, { imageOrientation: 'from-image' }); } catch { throw Object.assign(new Error('formato'), { motivo: 'formato' }); }
  try {
    const cabeza = new TextDecoder('latin1').decode(await archivo.slice(0, 12).arrayBuffer()), mueve = /^GIF8|^RIFF[^]{4}WEBP/.test(cabeza) ? new Uint8Array(await archivo.arrayBuffer()) : null, tipo = mueve && queEs(mueve);
    if (tipo) {
      let r = { bytes: limpia(mueve), w: img.width, h: img.height, tipo }; if (r.bytes.length > PESO_GIF) try { r = { ...await enWorker.achica(r.bytes, PESO_GIF), tipo: 'image/gif' }; } catch (err) { if (tipo === 'image/gif') throw err; r = null; }     // un WebP animado que aquí no se puede achicar se manda quieto
      if (r) return { ...r, mini: sombra(img, r.w, r.h), anima: true };
    }
    let e = Math.min(1, LADO / Math.max(img.width, img.height)), b = null, w = 0, h = 0;
    for (let v = 0; v < 6; v++) {
      w = Math.max(1, Math.round(img.width * e)); h = Math.max(1, Math.round(img.height * e)); const cv = dibuja(img, w, h);
      for (const q of [0.82, 0.68, 0.54]) { b = await comoBlob(cv, 'image/webp', q); if (b?.type !== 'image/webp') b = await comoBlob(cv, 'image/jpeg', q); if (b.size <= PESO) break; }       // donde no hay WebP (Safari), JPEG
      if (b.size <= PESO) break; e *= 0.8;
    }
    return { bytes: new Uint8Array(await b.arrayBuffer()), w, h, mini: sombra(img, w, h), tipo: b.type };
  } finally { img.close(); }
}

const Dictado = window.SpeechRecognition || window.webkitSpeechRecognition;
export const puedeGrabar = () => !!(navigator.mediaDevices?.getUserMedia && window.MediaRecorder);
export const puedeDictar = () => !!Dictado;
/** Empieza a grabar y a transcribir. Truena con motivo 'permiso' si la persona no presta el micrófono. */
export async function graba(alOir = () => {}, alLlenar = () => {}) {
  let hilo; try { hilo = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } }); } catch (err) { throw Object.assign(new Error('mic'), { motivo: err?.name === 'NotFoundError' ? 'sin-microfono' : 'permiso' }); }
  const tipo = ['audio/mp4;codecs=mp4a.40.2', 'audio/webm;codecs=opus', 'audio/mp4', ''].find(t => !t || MediaRecorder.isTypeSupported(t)), g = new MediaRecorder(hilo, { ...(tipo ? { mimeType: tipo } : {}), audioBitsPerSecond: 32000 });
  const partes = [], picos = [], t0 = performance.now(); g.ondataavailable = e => { if (e.data.size) partes.push(e.data); };
  // Cuánto se oye, para dibujar las ondas
  let ctx = audio(), mide = null, dato = null, llega = null; try { ctx.resume(); mide = ctx.createAnalyser(); mide.fftSize = 512; dato = new Float32Array(512); llega = ctx.createMediaStreamSource(hilo); llega.connect(mide); } catch { mide = null; }
  // El dictado va aparte: si en este equipo se pelea con la grabadora por el micrófono, se queda el puro audio
  let firme = '', dicho = '', suelto = '', fin = null, dicta = null, vivo = true;
  if (Dictado) {
    const arranca = () => { try { dicta = new Dictado(); } catch { dicta = null; return; }
      dicta.lang = /^es/i.test(navigator.language || '') ? navigator.language : 'es-MX'; dicta.continuous = dicta.interimResults = true;
      dicta.onresult = e => { let f = '', s = ''; for (let i = 0; i < e.results.length; i++) (e.results[i].isFinal ? f += e.results[i][0].transcript + ' ' : s += e.results[i][0].transcript); dicho = f; suelto = s; };
      dicta.onerror = e => { if (/not-allowed|service|language|audio-capture/.test(e.error)) dicta = null; }; dicta.onend = () => { firme += dicho; dicho = ''; if (vivo && dicta) arranca(); else fin?.(); }; try { dicta.start(); } catch { dicta = null; } };
    arranca();
  }
  const texto = () => (firme + dicho + suelto).replace(/\s+/g, ' ').trim(), dura = () => (performance.now() - t0) / 1000;
  const reloj = setInterval(() => { let n = 0; if (mide) { mide.getFloatTimeDomainData(dato); for (const x of dato) n = Math.max(n, Math.abs(x)); } picos.push(n); alOir({ texto: texto(), dura: dura(), nivel: n }); if (dura() >= TOPE) alLlenar(); }, 100);
  const cierra = () => { vivo = false; clearInterval(reloj); hilo.getTracks().forEach(t => t.stop()); llega?.disconnect(); };
  g.start(1000);
  return {
    async para() {
      const d = dura(), listo = new Promise(r => { g.onstop = r; }); g.stop(); vivo = false;
      if (dicta) { const ultimo = new Promise(r => { fin = r; }); try { dicta.stop(); } catch { /* ya había parado */ } await Promise.race([ultimo, new Promise(r => setTimeout(r, 900))]); }
      await listo; cierra(); if (dicta) { dicta.onend = null; dicta = null; }
      const b = new Blob(partes, { type: g.mimeType || tipo }), max = Math.max(0.02, ...picos), ondas = Array.from({ length: ONDAS }, (_, i) => { const a = Math.floor(i * picos.length / ONDAS), z = Math.max(a + 1, Math.floor((i + 1) * picos.length / ONDAS)); return Math.round(Math.max(0, ...picos.slice(a, z)) / max * 9); });
      if (!b.size || d < 0.6) return null; return { audio: { bytes: new Uint8Array(await b.arrayBuffer()), tipo: b.type || 'audio/mp4', dura: Math.round(d * 10) / 10, ondas }, texto: texto() };
    },
    cancela() { try { g.onstop = null; g.stop(); } catch { /* ya */ } cierra(); if (dicta) { dicta.onend = null; try { dicta.abort(); } catch { /* ya */ } } },
  };
}

/** Un solo reproductor para todos los audios: nunca se enciman dos voces. */
export const fila = (() => {
  const a = new Audio(), cola = []; a.preload = 'auto'; let ahora = null;
  const f = { alCambiar: () => {}, get clave() { return ahora; }, get sonando() { return !!ahora && !a.paused; }, get va() { return a.duration > 0 && Number.isFinite(a.duration) ? a.currentTime / a.duration : 0; },
    async toca(clave, url) { if (ahora === clave) { if (a.paused) await a.play(); else a.pause(); return; } ahora = clave; a.src = await url; try { await a.play(); } catch (err) { sigue(); throw err; } },
    junta(clave, trae) { cola.push([clave, trae]); if (!f.sonando) sigue(); }, calla(clave) { if (clave && clave !== ahora) { const i = cola.findIndex(x => x[0] === clave); if (i >= 0) cola.splice(i, 1); return; } if (!clave) cola.length = 0; a.pause(); ahora = null; f.alCambiar(); } };
  async function sigue() { ahora = null; f.alCambiar(); const x = cola.shift(); if (x) try { await f.toca(x[0], x[1]()); } catch { /* el navegador no dejó sonar solo: se queda para tocarlo a mano */ } }
  a.onended = sigue; a.onplay = a.onpause = () => f.alCambiar(); return f;
})();
