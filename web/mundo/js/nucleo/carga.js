// RLR · Isla La Encantada — Ricardo López Reyero
// Todo lo que se baja pasa por aquí: modelos, texturas y datos. Una sola configuración y nada se baja ni se sube dos veces.
//   await modelo(url)            → glTF. Vienen comprimidos (herramientas/estudio/glb.py) y salen con números normales.
//   textura(url, { color, … })   → THREE.Texture, de inmediato; la imagen entra cuando llega. En calidad baja usa la versión .ktx2 (herramientas/materiales/ktx2.mjs).
//   await tabla(url)             → JSON compartido: quien lo pida recibe el mismo objeto (no modificarlo)
//   await estrena(objeto)        → compila sus materiales y sube sus texturas ANTES de enseñarlo. Todo lo que entre a la escena con el mundo ya
//                                  abierto debe pasar por aquí (mundo.estrena): si no, el cuadro se detiene a compilar justo cuando aparece.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

MeshoptDecoder.useWorkers?.(Math.min(3, Math.max(1, (navigator.hardwareConcurrency || 4) - 2)));   // se descomprime fuera del hilo que dibuja
const cargador = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), tablas = new Map(), imagenes = new Map();
// Las imágenes que vienen dentro de un modelo se abren directo de sus bytes. (El cargador les hace una dirección temporal y ese trámite detiene el cuadro hasta 130 ms.)
cargador.register(lector => {
  const deFuera = lector.loadImageSource;
  lector.loadImageSource = function (n, abre) {
    const d = this.json.images[n]; if (d.bufferView === undefined || !abre.isImageBitmapLoader) return deFuera.call(this, n, abre);
    if (this.sourceCache[n]) return this.sourceCache[n].then(t => t.clone());
    return this.sourceCache[n] = this.getDependency('bufferView', d.bufferView).then(b => createImageBitmap(new Blob([b], { type: d.mimeType }), { colorSpaceConversion: 'none', ...abre.options })).then(foto => {
      const t = new THREE.Texture(foto); t.needsUpdate = true; t.userData.mimeType = d.mimeType; return t;
    });
  };
  return { name: 'imagen_directa' };
});
const CON_KTX2 = /tex\/((?:escaneo|comida)\/[^/]+\.webp|(?!via_lactea|agua_n)[^/]+\.jpg)$|impreso_[^/]+\.webp$/;   // la misma regla que en ktx2.mjs
let ktx2 = null, aniso = 8, tarjeta = null, mundo = null, abierto = false, fila = Promise.resolve();

export const modelo = url => cargador.loadAsync(url);

export function tabla(url) {
  if (!tablas.has(url)) tablas.set(url, fetch(url).then(r => { if (!r.ok) throw new Error(`${r.status} ${url}`); return r.json(); }).catch(e => { tablas.delete(url); throw e; }));
  return tablas.get(url);
}

/** Se llama una vez, antes de montar capas: qué sabe hacer la gráfica y si se usan texturas comprimidas. */
export async function preparaCarga(m) {
  const { renderer, calidad } = mundo = m; tarjeta = renderer;
  aniso = Math.min(calidad?.nombre === 'baja' ? 4 : 8, renderer.capabilities.getMaxAnisotropy());
  if (calidad?.nombre !== 'baja') return;
  const { KTX2Loader } = await import('three/addons/loaders/KTX2Loader.js'); ktx2 = new KTX2Loader().detectSupport(renderer);
}

/** Trabajo para la gráfica, de uno en uno. Con el mundo ya abierto, uno por cuadro: subir diez texturas de golpe se nota. */
function enTurno(f) { return fila = fila.then(async () => { try { await f(); } catch (err) { console.error('[carga]', err); } if (abierto) await new Promise(r => requestAnimationFrame(r)); }); }
/** Un trabajo largo del procesador se parte con `await respira()`: con el mundo ya abierto, deja pasar un cuadro; antes, sigue de corrido. */
export const respira = () => abierto ? new Promise(r => requestAnimationFrame(r)) : null;
/** Sube una imagen a la gráfica. Una lámina grande de un jalón detiene la imagen (2560 × 2560: 110 ms); con el mundo abierto entra por franjas, una por cuadro. */
const FRANJA = 6e5;                                                               // pixeles por cuadro
async function sube(t) {
  const { width: w, height: h } = t.image, f = t.source; if (!abierto || w * h < 1.5 * FRANJA || t.flipY || t.isCompressedTexture || t.isDataTexture || tarjeta.properties.get(t).__webglTexture) return tarjeta.initTexture(t);
  f.dataReady = false; tarjeta.initTexture(t); f.dataReady = true;                  // primero, sólo el lugar
  const gl = tarjeta.getContext(), { state } = tarjeta, alto = Math.max(1, Math.floor(FRANJA / w)), lugar = tarjeta.properties.get(t).__webglTexture;
  const pone = () => { state.activeTexture(gl.TEXTURE0); state.bindTexture(gl.TEXTURE_2D, lugar); };
  for (let y = 0; y < h; y += alto) {
    if (y) await respira(); const n = Math.min(alto, h - y); pone();
    state.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); state.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, t.premultiplyAlpha); state.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); state.pixelStorei(gl.UNPACK_SKIP_ROWS, y);
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, y, w, n, gl.RGBA, gl.UNSIGNED_BYTE, t.image); state.pixelStorei(gl.UNPACK_SKIP_ROWS, 0);
  }
  if (t.generateMipmaps) { await respira(); pone(); gl.generateMipmap(gl.TEXTURE_2D); }
}
export const abreTelon = () => { abierto = true; }, telonAbierto = () => abierto;
/** Espera a que estén en la gráfica las texturas ya pedidas, a lo más `tope` segundos (con internet lento se entra y van llegando). */
export const texturasListas = tope => Promise.race([Promise.all([...imagenes.values()].map(f => f.llega)).then(() => new Promise(r => setTimeout(r, 0))).then(() => fila), new Promise(r => setTimeout(r, tope * 1000))]);

const subidas = new WeakSet();
export async function estrena(objeto) {
  const { revelado, camara, raiz } = mundo, tx = new Set();
  await (revelado ? revelado.compila(objeto, camara, raiz) : tarjeta.compileAsync(objeto, camara, raiz)).catch(err => console.error('[estrena]', err));
  // three vuelve a pedir el programa la primera vez que dibuja cada material, y en su nombre lleva cuántas luces hay prendidas: si ya no son las mismas
  // que al compilar, hace otro igualito en pleno cuadro (hasta seis segundos). A los que no usan luces se les da por bueno el que ya tienen.
  objeto.traverse(o => { for (const m of [o.material].flat()) if (m?.isShaderMaterial && !m.lights) { const f = tarjeta.properties.get(m); if (f.currentProgram) f.__version = m.version; } });
  await mundo.sombras?.adelanta(objeto)?.catch(err => console.error('[estrena] sombra', err));
  objeto.traverse(o => { for (const m of [o.material].flat()) if (m) for (const k in m) { const t = m[k]; if (t?.isTexture && t.version > 0 && t.image && !t.isRenderTargetTexture && !subidas.has(t)) tx.add(t); } });
  for (const t of tx) { subidas.add(t); await enTurno(() => t.image?.width ? sube(t) : tarjeta.initTexture(t)); }
}

/** color: false en relieves y rugosidades · m: metros que cubre una repetición · volteada: false si el modelo cuenta la V de arriba abajo · repite: false para láminas */
export function textura(url, { color = true, m = 1, volteada = true, repite = true, anisotropia = aniso } = {}) {
  const dir = new URL(url, document.baseURI).href, prensada = ktx2 && CON_KTX2.test(dir), clave = dir + volteada;
  let f = imagenes.get(clave);
  if (!f) { f = { fuente: null, llega: null }; imagenes.set(clave, f); f.llega = (prensada ? ktx2.loadAsync(dir.replace(/\.\w+$/, '.ktx2')) : imagen(dir, volteada)).catch(err => { console.error('[textura]', url, err); return null; }); }
  const t = prensada ? new THREE.CompressedTexture([], 1, 1) : new THREE.Texture();
  f.fuente ??= t.source; t.source = f.fuente;                                       // misma imagen, misma memoria: la gráfica la guarda una sola vez
  t.name = url.split('/').pop(); t.flipY = false; t.generateMipmaps = !prensada; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = anisotropia;
  if (repite) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.setScalar(1 / m); if (color) t.colorSpace = THREE.SRGBColorSpace;
  t.userData.llega = f.llega.then(x => x && enTurno(() => {
    if (prensada) { t.mipmaps = x.mipmaps; t.format = x.format; t.type = x.type; }
    if (!f.puesta) { f.puesta = true; f.fuente.data = prensada ? { width: x.image.width, height: x.image.height } : x; f.fuente.needsUpdate = true; }
    t.version++; return prensada || !tarjeta ? tarjeta?.initTexture(t) : sube(t);
  })).then(() => t);
  return t;
}
/** Lámina de quita y pon (mariposas de cada sección): ya subida a la gráfica cuando se entrega y NO se guarda; quien la pide la suelta con suelta(). La V va de arriba abajo. */
export async function lamina(url, { anisotropia = aniso } = {}) {
  const foto = await imagen(new URL(url, document.baseURI).href, false), t = new THREE.Texture(foto); t.name = url.split('/').pop(); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = anisotropia; t.needsUpdate = true;
  t.suelta = () => { t.dispose(); foto.close?.(); }; await enTurno(() => sube(t)); return t;
}
/** La imagen se abre fuera del hilo que dibuja (ImageBitmap): al llegar no detiene el cuadro. */
async function imagen(dir, volteada) {
  const r = await fetch(dir); if (!r.ok) throw new Error(r.status);
  return createImageBitmap(await r.blob(), { imageOrientation: volteada ? 'flipY' : 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
}
