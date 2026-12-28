// RLR · Isla La Encantada — Ricardo López Reyero
// Todo lo que se baja pasa por aquí: modelos, texturas y datos. Una sola configuración y nada se baja ni se sube dos veces.
//   await modelo(url)            → glTF. Vienen comprimidos (herramientas/estudio/glb.py) y salen con números normales.
//   textura(url, { color, … })   → THREE.Texture, de inmediato; la imagen entra cuando llega. En calidad baja usa la versión .ktx2 (herramientas/materiales/ktx2.mjs).
//   await tabla(url)             → JSON compartido: quien lo pida recibe el mismo objeto (no modificarlo)
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

MeshoptDecoder.useWorkers?.(Math.min(3, Math.max(1, (navigator.hardwareConcurrency || 4) - 2)));   // se descomprime fuera del hilo que dibuja
const cargador = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), tablas = new Map(), imagenes = new Map();
const CON_KTX2 = /tex\/(escaneo\/[^/]+\.webp|(?!via_lactea|agua_n)[^/]+\.jpg)$|impreso_[^/]+\.webp$/;   // la misma regla que en ktx2.mjs
let ktx2 = null, aniso = 8;

export const modelo = url => cargador.loadAsync(url);

export function tabla(url) {
  if (!tablas.has(url)) tablas.set(url, fetch(url).then(r => { if (!r.ok) throw new Error(`${r.status} ${url}`); return r.json(); }).catch(e => { tablas.delete(url); throw e; }));
  return tablas.get(url);
}

/** Se llama una vez, antes de montar capas: qué sabe hacer la gráfica y si se usan texturas comprimidas. */
export async function preparaCarga(renderer, calidad) {
  aniso = Math.min(calidad?.nombre === 'baja' ? 4 : 8, renderer.capabilities.getMaxAnisotropy());
  if (calidad?.nombre !== 'baja') return;
  const { KTX2Loader } = await import('three/addons/loaders/KTX2Loader.js'); ktx2 = new KTX2Loader().detectSupport(renderer);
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
  t.userData.llega = f.llega.then(x => {
    if (!x) return t;
    if (prensada) { t.mipmaps = x.mipmaps; t.format = x.format; t.type = x.type; }
    if (!f.puesta) { f.puesta = true; f.fuente.data = prensada ? { width: x.image.width, height: x.image.height } : x; f.fuente.needsUpdate = true; }
    t.version++; return t;
  });
  return t;
}
/** La imagen se abre fuera del hilo que dibuja (ImageBitmap): al llegar no detiene el cuadro. */
async function imagen(dir, volteada) {
  const r = await fetch(dir); if (!r.ok) throw new Error(r.status);
  return createImageBitmap(await r.blob(), { imageOrientation: volteada ? 'flipY' : 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
}
