// RLR · Isla La Encantada — Ricardo López Reyero
// Todo lo que se baja pasa por aquí: modelos, tablas y datos. Una sola configuración y nada se baja dos veces.
//   await modelo(url)   → glTF. Vienen comprimidos (herramientas/estudio/glb.py) y salen con números normales.
//   await tabla(url)    → JSON, compartido: quien lo pida recibe el mismo objeto (no modificarlo)
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

MeshoptDecoder.useWorkers?.(Math.min(3, Math.max(1, (navigator.hardwareConcurrency || 4) - 2)));   // se descomprime fuera del hilo que dibuja
const cargador = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), tablas = new Map();

export const modelo = url => cargador.loadAsync(url);

export function tabla(url) {
  if (!tablas.has(url)) tablas.set(url, fetch(url).then(r => { if (!r.ok) throw new Error(`${r.status} ${url}`); return r.json(); }).catch(e => { tablas.delete(url); throw e; }));
  return tablas.get(url);
}
