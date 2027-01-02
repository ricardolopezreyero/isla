// RLR · Isla La Encantada — Ricardo López Reyero
// Todo lo que se baja pasa por aquí: modelos, texturas y datos. Una sola configuración y nada se baja ni se sube dos veces.
//   await modelo(url)            → glTF. Vienen comprimidos (herramientas/estudio/glb.py) y salen con números normales.
//   textura(url, { color, … })   → THREE.Texture, de inmediato; la imagen entra cuando llega. En calidad baja usa la versión .ktx2 (herramientas/materiales/ktx2.mjs).
//   await tabla(url)             → JSON compartido: quien lo pida recibe el mismo objeto (no modificarlo)
//   await estrena(objeto)        → compila sus materiales y sube sus texturas ANTES de enseñarlo. Todo lo que entre a la escena con el mundo ya
//                                  abierto debe pasar por aquí (mundo.estrena): si no, el cuadro se detiene a compilar justo cuando aparece.
//   await estrenaPorPartes(raiz, s) → lo mismo para todo lo que ya está puesto al llegar: primero lo que se tiene enfrente; lo demás, hasta `s` segundos.
//                                  Lo que no alcance queda escondido y aparece solo, ya listo. Es la primera visita: después la computadora ya lo tiene hecho.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { DESPUES } from './despues.js';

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

/** Lo primero de todo, antes de pedir la primera textura: ¿se llega volando? */
export const alVuelo = (renderer, si) => { tarjeta = renderer; vuela = si; };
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
/** Lo que puede esperar al vuelo (nucleo/despues.js) se pide hasta que ya llegó todo lo demás. */
let vuela = false, sueltaYa; const yaPuede = new Promise(s => { sueltaYa = s; }); export const luego = url => vuela && DESPUES.test(url) ? yaPuede : null;
export const abreTelon = () => { abierto = true; sueltaYa(); }, telonAbierto = () => abierto;
/** Espera a que estén en la gráfica las texturas ya pedidas, a lo más `tope` segundos (con internet lento se entra y van llegando). */
export const texturasListas = tope => Promise.race([Promise.all([...imagenes.values()].map(f => f.espera ? null : f.llega)).then(() => new Promise(r => setTimeout(r, 0))).then(() => fila), new Promise(r => setTimeout(r, tope * 1000))]);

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

const juntos = l => ({ traverse: f => l.forEach(f), traverseVisible() {} });         // unas cuantas cosas, con cara de escena
/** Separa lo que se dibujaría en este instante (`aqui`) de lo que queda a la espalda, tapado o apagado (`resto`: primero lo más grande). */
function deVista(raiz, camara) {
  camara.updateMatrixWorld(); const ojo = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camara.projectionMatrix, camara.matrixWorldInverse)), b = new THREE.Sphere(), m = new THREE.Matrix4(), aqui = [], resto = [];
  const seVe = o => {
    if (o.isSprite || !o.frustumCulled && !o.isBatchedMesh) return true;
    if (o.isBatchedMesh) { for (let i = 0; i < o.instanceCount; i++) if (o.getVisibleAt(i) && ojo.intersectsSphere(o.getBoundingSphereAt(o.getGeometryIdAt(i), b).applyMatrix4(m.multiplyMatrices(o.matrixWorld, o.getMatrixAt(i, MI))))) return true; return false; }
    if (o.isInstancedMesh && !o.boundingSphere) o.computeBoundingSphere(); if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere();
    return ojo.intersectsSphere(b.copy(o.boundingSphere || o.geometry.boundingSphere).applyMatrix4(o.matrixWorld));
  };
  const anda = (o, prendido) => { prendido &&= o.visible; if (o.material) { const si = prendido && o.count !== 0 && seVe(o); (si ? aqui : resto).push(o); if (!si) o.userData.__talla = prendido ? o.boundingSphere?.radius ?? o.geometry?.boundingSphere?.radius ?? 0 : -1; } for (const h of o.children) anda(h, prendido); };
  raiz.updateMatrixWorld(); anda(raiz, true); resto.sort((x, y) => y.userData.__talla - x.userData.__talla); for (const o of resto) delete o.userData.__talla;
  return { aqui, resto };
}
const MI = new THREE.Matrix4(), TANDA = 12;                                          // cuántas cosas se preparan juntas
export async function estrenaPorPartes(raiz, tope) {
  const t0 = performance.now(), { aqui, resto } = deVista(raiz, mundo.camara), capas = new Map(); let k = 0;
  await estrena(juntos(aqui));
  const sigue = async hasta => { while (k < resto.length && performance.now() - t0 < hasta) { const l = resto.slice(k, k += TANDA); await estrena(juntos(l)); if (capas.size) { for (const o of l) if (capas.has(o)) { o.layers.mask = capas.get(o); capas.delete(o); } mundo.sombras?.marca(); } } };
  await sigue(tope * 1000); const faltan = Math.max(0, resto.length - k); if (!faltan) return { faltan, listo: Promise.resolve() };
  for (const o of resto.slice(k)) { capas.set(o, o.layers.mask); o.layers.mask = 0; }     // escondido sin tocar `visible`, que es de cada capa
  return { faltan, listo: sigue(Infinity) };
}

const LISOS = new Map();
/** Mientras llega la imagen, un solo punto: relieve plano o un color de en medio. Sin él, la gráfica pone negro, y un relieve negro voltea la luz. */
function liso(t, url, color) {
  const de = color ? 'color' : /_r\.\w+$/.test(url) ? 'rugoso' : 'relieve', gl = tarjeta.getContext();
  if (!LISOS.has(de)) { const x = gl.createTexture(); tarjeta.state.bindTexture(gl.TEXTURE_2D, x); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); tarjeta.state.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array({ color: [110, 104, 92, 255], rugoso: [255, 200, 0, 255], relieve: [128, 128, 255, 255] }[de])); LISOS.set(de, x); }
  tarjeta.properties.get(t).__webglTexture = LISOS.get(de);
}

/** color: false en relieves y rugosidades · m: metros que cubre una repetición · volteada: false si el modelo cuenta la V de arriba abajo · repite: false para láminas */
export function textura(url, { color = true, m = 1, volteada = true, repite = true, anisotropia = aniso } = {}) {
  const dir = new URL(url, document.baseURI).href, prensada = ktx2 && CON_KTX2.test(dir), clave = dir + volteada;
  let f = imagenes.get(clave);
  if (!f) { f = { fuente: null, llega: null, espera: luego(dir) }; imagenes.set(clave, f); const pide = () => (prensada ? ktx2.loadAsync(dir.replace(/\.\w+$/, '.ktx2')) : imagen(dir, volteada)).catch(err => { console.error('[textura]', url, err); return null; }); f.llega = f.espera ? f.espera.then(pide) : pide(); }
  const t = prensada ? new THREE.CompressedTexture([], 1, 1) : new THREE.Texture();
  f.fuente ??= t.source; t.source = f.fuente;                                       // misma imagen, misma memoria: la gráfica la guarda una sola vez
  t.name = url.split('/').pop(); t.flipY = false; t.generateMipmaps = !prensada; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = anisotropia;
  if (repite) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.setScalar(1 / m); if (color) t.colorSpace = THREE.SRGBColorSpace;
  if (f.espera) liso(t, url, color);
  t.userData.llega = f.llega.then(x => x && enTurno(() => {
    if (f.espera) delete tarjeta.properties.get(t).__webglTexture;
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
