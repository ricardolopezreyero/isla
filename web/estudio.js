// RLR · Isla La Encantada — Ricardo López Reyero
// El estudio de fotos de la portada: al escoger un avatar se ve en grande, vivo (respira, parpadea y te mira), con luz de estudio y con la mejor calidad que hay:
// el pelo cabello por cabello y la piel y los ojos de cerca (mundo/js/gente/pelo_fino.js). Se gira con el dedo, el ratón o las flechas; se acerca con dos dedos, la rueda o + y −.
//   const e = await monta(contenedor); await e.muestra('v56'); e.descansa(true)       descansa: deja de dibujar mientras no se ve
//   e.retrata('v56', { ancho, alto }) → la foto para el selector (la usa herramientas/estudio/minis.cjs) · e.posa('v56', { giro, alto, sube, fondo }) → las de la galería (herramientas/estudio/galeria.cjs)
// Se baja hasta que alguien está por escoger su avatar. Lo que baja se queda en el aparato (mundo/js/nucleo/alacena.js) y sirve igual al entrar a la isla.
import * as THREE from 'three';
import { afina } from '/mundo/js/gente/pelo_fino.js';
import { moldea } from '/mundo/js/gente/molde_gente.js';
import { cuerpoDe, generadas, suelta } from '/mundo/js/gente/generador.js';
import { eligeCalidad } from '/mundo/js/nucleo/ajustes.js';

const _RLR = 'Ricardo López Reyero';
const PELO = { alta: { cabellos: 26000, tramos: 18 }, media: { cabellos: 15000, tramos: 16 }, baja: { cabellos: 8000, tramos: 12 } };      // aquí hay una sola persona: puede llevar más que en la isla
const LEJOS = 2.12, CERCA = 0.40, INICIO = 0.86;                    // metros de alto que se ven: cuerpo entero · sólo la cara · con lo que empieza

/** Las luces del estudio como las ve la piel en su reflejo: dos cajas de luz grandes, una tira a contraluz y el cuarto oscuro. */
function cuarto(r) {
  const e = new THREE.Scene(), caja = new THREE.Mesh(new THREE.BoxGeometry(12, 8, 12), new THREE.MeshBasicMaterial({ color: 0x23282c, side: THREE.BackSide })); e.add(caja);
  for (const [x, y, z, w, h, luz, tono] of [[-3.6, 2.6, 3.6, 3.4, 3.4, 7.5, 0xffeeda], [4.4, 1.2, 2.6, 2.4, 3.6, 2.1, 0xe4f0ff], [-4.6, 2.2, -3.4, 0.9, 4.4, 9, 0xd6ebff], [4.6, 2.4, -3.2, 0.9, 4.4, 7, 0xffe0bd], [0, 3.9, 0, 5, 3, 1.6, 0xffffff]]) {
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(tono).multiplyScalar(luz), side: THREE.DoubleSide })); p.position.set(x, y, z); p.lookAt(0, 0.4, 0); e.add(p);
  }
  const g = new THREE.PMREMGenerator(r), t = g.fromScene(e, 0.03).texture; g.dispose(); e.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); }); return t;
}

export async function monta(caja) {
  const calidad = eligeCalidad(new URLSearchParams()), quieto = matchMedia('(prefers-reduced-motion: reduce)').matches, lienzo = document.createElement('canvas'); lienzo.tabIndex = 0; lienzo.setAttribute('role', 'img');
  const r = new THREE.WebGLRenderer({ canvas: lienzo, alpha: true, antialias: true, powerPreference: 'high-performance' });
  r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 0.93; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.setPixelRatio(Math.min(devicePixelRatio, calidad.nombre === 'baja' ? 1.6 : 2)); caja.append(lienzo);
  const escena = new THREE.Scene(), cam = new THREE.PerspectiveCamera(20, 1, 0.1, 40); escena.environment = cuarto(r); escena.environmentIntensity = 0.62;
  const luz = (c, i, x, y, z) => { const l = new THREE.DirectionalLight(c, i); l.position.set(x, y, z); escena.add(l, l.target); return l; };
  const clave = luz(0xffe6cc, 2.5, -1.7, 2.9, 2.5); luz(0xcfe6ff, 1.7, 2.3, 2.5, -2.3); luz(0xeaf3ff, 0.75, 2.6, 1.7, 2.6); luz(0xffd9b0, 1.1, -2.4, 2.2, -2.2); clave.target.position.y = 1.25;
  clave.castShadow = true; clave.shadow.mapSize.set(2048, 2048); Object.assign(clave.shadow.camera, { left: -0.75, right: 0.75, top: 0.9, bottom: -1.45, near: 1, far: 7 }); clave.shadow.bias = -0.0006; clave.shadow.normalBias = 0.006; clave.shadow.radius = 5;
  const piso = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), new THREE.ShadowMaterial({ opacity: 0.35 })); piso.rotation.x = -Math.PI / 2; piso.receiveShadow = true; escena.add(piso);
  const mundo = { THREE, camara: cam, renderer: r, raiz: escena, escena, reloj: { t: 0 }, calidad, q: new URLSearchParams(), amb: {} };

  let yo = null, turno = 0, giro = -0.42, vaGiro = -0.42, alto = INICIO, vaAlto = INICIO, sube = 0, vaSube = 0, corre = false, duerme = false, tocado = 0;
  const mide = () => { const w = caja.clientWidth || 1, h = caja.clientHeight || 1; r.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }; new ResizeObserver(() => { mide(); if (!corre) pinta(0); }).observe(caja);
  /** Dónde se para la cámara: la coronilla siempre queda arriba, con un poco de aire; de lejos cabe el cuerpo entero y de cerca, sólo la cara. */
  function encuadra() {
    const y = (yo?.talla || 1.75) - alto * 0.44 + sube, angosto = Math.max(1, 0.62 / cam.aspect * Math.min(1, 0.9 / alto)), d = alto * angosto / 2 / Math.tan(THREE.MathUtils.degToRad(cam.fov / 2));
    cam.position.set(0, y + 0.03 * d, d); cam.lookAt(0, y, 0);
  }
  function pinta(dt) {
    const k = 1 - Math.exp(-dt * 9); giro += (vaGiro - giro) * k; alto += (vaAlto - alto) * k; sube += (vaSube - sube) * k; if (dt && yo) yo.mezcla?.update(dt); mundo.reloj.t += dt;
    if (!quieto && !tocado) vaGiro = -0.30 + Math.sin(mundo.reloj.t * 0.32) * 0.34;                             // hasta que alguien lo toca, se luce solo
    if (yo) yo.obj.rotation.y = giro; encuadra(); r.render(escena, cam);
  }
  let antes = 0; const cuadro = t => { const dt = Math.min(0.05, (t - antes) / 1000); antes = t; pinta(dt); };
  const anda = () => { const si = !duerme && !!yo && !document.hidden; if (si !== corre) { corre = si; antes = performance.now(); r.setAnimationLoop(si ? cuadro : null); } }; document.addEventListener('visibilitychange', anda);

  // ── con el dedo, el ratón o el teclado ──
  const dedos = new Map(); let abre = 0; lienzo.style.touchAction = 'pan-y';
  lienzo.addEventListener('pointerdown', e => { dedos.set(e.pointerId, [e.clientX, e.clientY]); lienzo.setPointerCapture(e.pointerId); tocado = 1; abre = 0; });
  lienzo.addEventListener('pointermove', e => {
    const a = dedos.get(e.pointerId); if (!a) return; const dx = e.clientX - a[0], dy = e.clientY - a[1]; a[0] = e.clientX; a[1] = e.clientY;
    if (dedos.size === 2) { const [p, q] = [...dedos.values()], d = Math.hypot(p[0] - q[0], p[1] - q[1]); if (abre) acerca(abre / d); abre = d; } else { vaGiro += dx * 0.009; if (e.pointerType === 'mouse') vaSube = THREE.MathUtils.clamp(vaSube + dy * alto / caja.clientHeight, -0.5, 0.25); }
  });
  for (const n of ['pointerup', 'pointercancel']) lienzo.addEventListener(n, e => { dedos.delete(e.pointerId); abre = 0; });
  const acerca = k => { vaAlto = THREE.MathUtils.clamp(vaAlto * k, CERCA, LEJOS); if (k > 1) vaSube *= 0.8; tocado = 1; };
  lienzo.addEventListener('wheel', e => { e.preventDefault(); acerca(Math.exp(THREE.MathUtils.clamp(e.deltaY, -80, 80) * 0.0022)); }, { passive: false });
  lienzo.addEventListener('keydown', e => { const g = { ArrowLeft: -0.25, ArrowRight: 0.25 }[e.key], z = { '+': 0.85, '=': 0.85, ArrowUp: 0.85, '-': 1.18, ArrowDown: 1.18 }[e.key]; if (g) { vaGiro += g; tocado = 1; } else if (z) acerca(z); else return; e.preventDefault(); });

  /** Trae a alguien al estudio. `alLlegar`: ya se ve (el pelo fino le nace un momento después). Devuelve false si mientras tanto se pidió a otro. */
  async function muestra(id, { fino = PELO[calidad.nombre], alLlegar } = {}) {
    const mio = ++turno, ficha = (await generadas()).find(f => f.id === id); if (!ficha) throw new Error('no hay ficha de ' + id);
    const g = await cuerpoDe(id), obj = g.scene; if (mio !== turno) { suelta(obj); return false; }
    moldea(g, ficha, { mundo, anisotropia: 8, camisa: ficha.tintables.camisa, abajo: ficha.tintables.pantalon }); obj.traverse(m => { if (m.isMesh) { m.frustumCulled = false; m.castShadow = m.receiveShadow = true; } });
    const mezcla = new THREE.AnimationMixer(obj), clip = g.animations.find(c => c.name === 'quieto') || g.animations[0]; if (clip) { mezcla.clipAction(clip).play(); mezcla.update(0.4); }
    obj.updateMatrixWorld(true); const c = new THREE.Box3(); obj.traverse(m => { if (m.isSkinnedMesh) { m.computeBoundingBox(); c.union(m.boundingBox.clone().applyMatrix4(m.matrixWorld)); } });
    await r.compileAsync(obj, cam, escena).catch(() => {}); if (mio !== turno) { suelta(obj); return false; }
    if (yo) { escena.remove(yo.obj); suelta(yo.obj); } yo = { id, obj, mezcla, talla: c.max.y }; escena.add(obj); lienzo.setAttribute('aria-label', 'Avatar en grande. Flechas a los lados: girar. Más y menos: acercar y alejar.'); if (!caja.clientWidth) mide(); anda(); alLlegar?.();
    if (fino) { await afina(obj, fino); if (mio !== turno) return false; obj.traverse(m => { if (m.isMesh) { m.frustumCulled = false; m.receiveShadow = true; } }); }
    return true;
  }
  /** La foto para el selector: tres cuartos, de la coronilla al pecho. Devuelve un webp en texto (data URL). */
  async function retrata(id, { ancho = 480, alto: px = 720, calidadFoto = 0.88 } = {}) {
    duerme = true; anda(); caja.style.width = ancho + 'px'; caja.style.height = px + 'px'; r.setPixelRatio(2); mide(); await muestra(id, { fino: PELO.alta }); giro = vaGiro = -0.36; alto = vaAlto = 0.54; sube = vaSube = 0; tocado = 1;
    pinta(0); await new Promise(ok => setTimeout(ok, 250)); for (let i = 0; i < 3; i++) pinta(0.016); const f = document.createElement('canvas'); f.width = ancho; f.height = px; const g = f.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(lienzo, 0, 0, ancho, px); return f.toDataURL('image/webp', calidadFoto);
  }
  /** Una foto de estudio para la galería: `encuadre` = metros de alto que se ven, `fondo` = [centro, orilla]. `suma` junta muchas tomas (galeria.cjs). */
  async function posa(id, { giro: g = -0.4, encuadre = 0.6, sube: s = 0, fondo = ['#8a9296', '#23282b'], cara = { sonrisa: 0.4 }, ancho, alto: px, tomas, suma }) {
    duerme = true; anda(); caja.style.width = ancho + 'px'; caja.style.height = px + 'px'; r.setPixelRatio(1); mide(); await muestra(id, { fino: { cabellos: 34000, tramos: 20 } }); giro = vaGiro = g; alto = vaAlto = encuadre; sube = vaSube = s; tocado = 1;
    const f = document.createElement('canvas'); f.width = 512; f.height = Math.round(512 * px / ancho); const c = f.getContext('2d'), d = c.createRadialGradient(256, f.height * 0.42, 20, 256, f.height * 0.5, f.height * 0.72); d.addColorStop(0, fondo[0]); d.addColorStop(1, fondo[1]); c.fillStyle = d; c.fillRect(0, 0, 512, f.height);
    const t = new THREE.CanvasTexture(f); t.colorSpace = THREE.SRGBColorSpace; escena.background = t; for (let i = 0; i < 4; i++) pinta(0.016); yo.obj.traverse(m => { for (const k in cara) if (m.morphTargetDictionary?.[k] != null) m.morphTargetInfluences[m.morphTargetDictionary[k]] = cara[k]; });
    await new Promise(ok => setTimeout(ok, 300)); const foto = await suma(lienzo, ancho, px, tomas, k => { cam.setViewOffset(ancho, px, halton(k, 2) - 0.5, halton(k, 3) - 0.5, ancho, px); r.render(escena, cam); }); cam.clearViewOffset(); return foto;
  }
  mide();
  return { muestra, retrata, posa, acerca, descansa(si) { duerme = si; anda(); }, get quien() { return yo?.id || null; }, get cabellos() { let n = 0; yo?.obj.traverse(m => { if (m.name === 'pelo_cabellos') n++; }); return n; }, suelta() { turno++; duerme = true; anda(); if (yo) { escena.remove(yo.obj); suelta(yo.obj); yo = null; } } };
}
