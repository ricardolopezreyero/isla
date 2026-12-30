// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de botones: las piezas que se pican con la mano (apagadores, controles de regadera, palanquitas de las llaves). Aquí se dibujan, se
// hunden, se iluminan al mirarlas y se decide a cuál le estás apuntando. Qué hace cada una lo dice su dueño (luz/apagadores.js, edificios/capa_agua.js).
//   capas.botones.pon({ pos, giro, arma })     un tablero. `arma(tablero)` se llama la primera vez que alguien se acerca y llena:
//       tablero.piezas = [{ x, y, z, w, h, d, color, metal, rug, brillo, icono, rx }]   en el marco del ancla (x derecha, y al frente, z arriba);
//                         w ancho, h alto, d grueso; rx = inclinación (radianes); icono = número en ICONOS
//       tablero.teclas = [{ x, y, z, r, texto(), accion(), pieza }]                     r = radio que se puede picar (m); pieza = cuál se hunde
//   tablero.cambia()   después de tocar una pieza (brillo, rx, color): se vuelve a escribir en la gráfica
//   mira()             la tecla que está al centro de la vista (o null): la usa interfaz/ui.js      toca(x, y)   la que está bajo el dedo
// Costo: UNA llamada de dibujo para todos los botones a menos de VE metros, y nada por cuadro mientras no cambien. A todas las teclas se les puede
// picar aunque el dedo caiga a 22 px de su centro (44 px de zona) y, si dos se enciman, gana la más cercana: nunca se confunden los dos lados.
import * as THREE from 'three';

const _RLR = 'Ricardo López Reyero', VE = 11, CEL = 12, CUPO = 640, ALCANCE = 2.1, DEDO = 24, IMAN = 96, HUNDE = 0.16;
export const ICONOS = { nada: -1, masAgua: 0, menosAgua: 1, calor: 2, frio: 3, foco: 4, suave: 5, arriba: 6, abajo: 7,
  // Letreros (cuatro veces más anchos que altos) y botones de los vanos (cuadrados, con su palabra): objetos/capa_vanos.js
  cortinas: 8, velo: 9, persianas: 10, ventanal: 11, abrir: 12, cerrar: 13, subir: 14, bajar: 15 };
const ATLAS = [1024, 640];

function pintaIconos() {
  const L = 128, cv = document.createElement('canvas'); [cv.width, cv.height] = ATLAS; const g = cv.getContext('2d'); g.fillStyle = g.strokeStyle = '#fff'; g.lineCap = g.lineJoin = 'round';
  const en = (i, f) => { g.save(); g.translate(L * i + L / 2, L / 2); g.lineWidth = 9; f(); g.restore(); };
  const gota = (x, y, k) => { g.beginPath(); g.moveTo(x, y - 34 * k); g.bezierCurveTo(x + 10 * k, y - 14 * k, x + 24 * k, y + 2 * k, x + 24 * k, y + 14 * k); g.arc(x, y + 14 * k, 24 * k, 0, Math.PI); g.bezierCurveTo(x - 24 * k, y + 2 * k, x - 10 * k, y - 14 * k, x, y - 34 * k); g.fill(); };
  const punta = (y, s) => { g.beginPath(); g.moveTo(-22, y + 11 * s); g.lineTo(0, y - 11 * s); g.lineTo(22, y + 11 * s); g.stroke(); };
  en(0, () => { gota(0, 22, 0.9); punta(-38, 1); }); en(1, () => { gota(0, -14, 0.9); punta(42, -1); });
  en(2, () => { punta(-40, 1); g.beginPath(); g.moveTo(-4, -18); g.bezierCurveTo(30, 4, 30, 26, 22, 38); g.bezierCurveTo(12, 54, -14, 54, -24, 36); g.bezierCurveTo(-30, 22, -20, 12, -14, 4); g.bezierCurveTo(-12, 14, -6, 16, -4, 14); g.bezierCurveTo(4, 6, 2, -6, -4, -18); g.fill(); });
  en(3, () => { punta(42, -1); g.lineWidth = 7; for (let k = 0; k < 3; k++) { g.save(); g.translate(0, -14); g.rotate(k * Math.PI / 3); g.beginPath(); g.moveTo(0, -34); g.lineTo(0, 34); for (const s of [-1, 1]) { g.moveTo(-9, s * 28); g.lineTo(0, s * 19); g.lineTo(9, s * 28); } g.stroke(); g.restore(); } });
  en(4, () => { g.beginPath(); g.arc(0, 0, 17, 0, 6.3); g.fill(); for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; g.beginPath(); g.moveTo(Math.cos(a) * 29, Math.sin(a) * 29); g.lineTo(Math.cos(a) * 41, Math.sin(a) * 41); g.stroke(); } });
  en(5, () => { g.beginPath(); g.arc(-4, 0, 32, 0.9, 5.4); g.arc(12, -3, 25, 5.0, 1.25, true); g.closePath(); g.fill(); });
  en(6, () => punta(0, 1.5)); en(7, () => punta(0, -1.5));
  g.textAlign = 'center'; g.textBaseline = 'middle';
  const letra = (s, x, y, alto, ancho) => { g.font = `600 ${alto}px "Avenir Next", Futura, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif`; let w = 0; const aire = alto * 0.13; for (const c of s) w += g.measureText(c).width + aire; w -= aire; g.save(); g.translate(x, y); if (w > ancho) g.scale(ancho / w, 1); let q = -w / 2; for (const c of s) { const m = g.measureText(c).width; g.fillText(c, q + m / 2, 0); q += m + aire; } g.restore(); };
  ['CORTINAS', 'VELO', 'PERSIANAS', 'VENTANAL'].forEach((s, i) => letra(s, 256 + 512 * (i % 2), 192 + 128 * (i >> 1), 78, 490));
  const flecha = (x, y, a) => { g.save(); g.translate(x, y); g.rotate(a); g.beginPath(); g.moveTo(-26, 34); g.lineTo(-26, -34); g.lineTo(32, 0); g.closePath(); g.fill(); g.restore(); };
  [['ABRIR', [-54, Math.PI], [54, 0]], ['CERRAR', [-54, 0], [54, Math.PI]], ['SUBIR', [0, -Math.PI / 2]], ['BAJAR', [0, Math.PI / 2]]].forEach(([s, ...f], i) => { const x = 128 + 256 * i; for (const [dx, a] of f) flecha(x + dx, 474, a); if (i < 2) g.fillRect(x - 3, 432, 6, 84); letra(s, x, 582, 50, 226); });
  const t = new THREE.CanvasTexture(cv); t.anisotropy = 4; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t;
}

/** Un cubo de lado 2 con el canto partido: el sombreador lo lleva a su medida y le redondea el canto siempre igual (2.5 mm o lo que quepa). */
function cubito() {
  const g = new THREE.BoxGeometry(2, 2, 2, 3, 3, 3), p = g.attributes.position, n = g.attributes.normal, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) { const f = c => Math.abs(c) > 0.9 ? Math.sign(c) : 0; v.set(f(p.getX(i)), f(p.getY(i)), f(p.getZ(i))).normalize(); n.setXYZ(i, v.x, v.y, v.z); p.setXYZ(i, Math.sign(p.getX(i)), Math.sign(p.getY(i)), Math.sign(p.getZ(i))); }
  g.deleteAttribute('uv'); return g;
}

export async function monta(mundo) {
  const geo = new THREE.InstancedBufferGeometry(), base = cubito(); geo.index = base.index; geo.attributes.position = base.attributes.position; geo.attributes.normal = base.attributes.normal;
  const at = (n, k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(CUPO * k), k); a.setUsage(THREE.DynamicDrawUsage); geo.setAttribute(n, a); return a; };
  const aTam = at('aTam', 3), aCol = at('aCol', 3), aMat = at('aMat', 4), iconos = pintaIconos();
  const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, metalness: 1, envMapIntensity: 1 }); mat.name = 'botones';
  mat.onBeforeCompile = sh => {
    sh.uniforms.tIconos = { value: iconos };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aTam, aCol; attribute vec4 aMat; varying vec3 vCol; varying vec4 vMat; varying vec3 vCara;')
      .replace('#include <begin_vertex>', `float rB = min( 0.0025, 0.45 * min( aTam.x, min( aTam.y, aTam.z ) ) * 0.5 ); vec3 transformed = position * ( aTam * 0.5 - rB ) + normal * rB;
        vCol = aCol; vMat = aMat; vCara = vec3( - transformed.x, transformed.y, - normal.z ) / vec3( min( aTam.x, aTam.y ) * 0.5, min( aTam.x, aTam.y ) * 0.5, 1.0 );`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vCol; varying vec4 vMat; varying vec3 vCara; uniform sampler2D tIconos;')
      .replace('#include <color_fragment>', 'diffuseColor.rgb = vCol;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vMat.y;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vMat.x;')
      .replace('#include <emissivemap_fragment>', `totalEmissiveRadiance = vCol * vMat.z;
        if ( vMat.w > - 0.5 && vCara.z > 0.9 ) { float iN = floor( vMat.w + 0.5 ); vec2 uI = vCara.xy * 0.62 + 0.5, celda = vec2( iN / 8.0, 0.8 ), mide = vec2( 0.125, 0.2 );
          if ( iN > 11.5 ) { uI = vCara.xy * 0.5 + 0.5; celda = vec2( ( iN - 12.0 ) * 0.25, 0.0 ); mide = vec2( 0.25, 0.4 ); }
          else if ( iN > 7.5 ) { uI = vCara.xy * vec2( 0.125, 0.5 ) + 0.5; celda = vec2( mod( iN, 2.0 ) * 0.5, iN < 9.5 ? 0.6 : 0.4 ); mide = vec2( 0.5, 0.2 ); }
          if ( uI.x > 0.0 && uI.x < 1.0 && uI.y > 0.0 && uI.y < 1.0 ) { float iC = texture2D( tIconos, celda + uI * mide ).a; totalEmissiveRadiance *= 1.0 - iC * step( 0.25, dot( vCol, vec3( 0.333 ) ) ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.10, 0.09, 0.08 ), iC * step( 0.25, dot( vCol, vec3( 0.333 ) ) ) ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.95 ), iC * step( dot( vCol, vec3( 0.333 ) ), 0.25 ) ); totalEmissiveRadiance += vec3( 0.95, 0.80, 0.60 ) * iC * ( 0.10 + vMat.z * 2.0 ) * step( dot( vCol, vec3( 0.333 ) ), 0.25 ); } }`);
  };
  mat.customProgramCacheKey = () => 'botones';
  const malla = new THREE.InstancedMesh(geo, mat, CUPO); malla.name = 'botones'; malla.count = 0; malla.frustumCulled = false; malla.receiveShadow = true; malla.castShadow = false; malla.instanceMatrix.setUsage(THREE.DynamicDrawUsage); mundo.escena.add(malla);

  // ── Tableros ─────────────────────────────────────────────────────────────────────────────────
  const rejilla = new Map(), clave = (x, z) => (Math.floor(x / CEL) + 512) * 1024 + Math.floor(z / CEL) + 512;
  let cerca = [], antes = [], espera = 0, sucio = true, mirada = null, mudan = 0;
  const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _p = new THREE.Vector3(), _u = new THREE.Vector3(1, 1, 1), _x = new THREE.Vector3(1, 0, 0), _y = new THREE.Vector3(0, 1, 0), _v = new THREE.Vector3(), _c = new THREE.Color();
  class Tablero {
    constructor(o) { this.pos = o.pos; this.giro = o.giro; this._arma = o.arma; this.piezas = null; this.teclas = null; this.desde = -1; this.sin = Math.sin(o.giro); this.cos = Math.cos(o.giro); }
    lugar(x, y, z, v) { return v.set(this.pos.x + x * this.cos - y * this.sin, this.pos.y + z, this.pos.z - x * this.sin - y * this.cos); }
    arma() {
      if (this.piezas) return; this.piezas = []; this.teclas = []; this._arma(this);
      for (const p of this.piezas) { p.metal ??= 0; p.rug ??= 0.45; p.brillo ??= 0; p.icono ??= -1; p.rx ??= 0; p.d ??= 0.01; p.baja = 0; p.va = p.rx; }
      for (const t of this.teclas) { t.tablero = this; t.pos = this.lugar(t.x, t.y, t.z, new THREE.Vector3()); t.r ??= 0.05; t.t = 0; t.it = { pos: t.pos, radio: ALCANCE, tecla: t, texto: t.texto, accion: () => pica(t) }; }
    }
    /** Alguna pieza cambió: se reescribe en el siguiente cuadro (lo que gira o se hunde llega suave). */
    cambia() { this.mudo = false; if (this.desde >= 0) { this.muda = true; mudan++; } }
    escribe() {
      let i = this.desde, sigue = false;
      for (const p of this.piezas) {
        _q.setFromAxisAngle(_y, this.giro); if (p.va) _q.multiply(_q2.setFromAxisAngle(_x, p.va));
        // la pieza gira en su orilla de atrás (una palanquita) y se hunde hacia el muro (un botón)
        if (p.largo) { const c = Math.cos(p.va), s = Math.sin(p.va); this.lugar(p.x, p.y + p.d / 2 * c, p.z + p.d / 2 * s, _p); } else this.lugar(p.x, p.y - p.baja, p.z, _p);
        malla.setMatrixAt(i, _m.compose(_p, _q, _u)); aTam.setXYZ(i, p.w, p.h, p.d); _c.set(p.color); aCol.setXYZ(i, _c.r, _c.g, _c.b); aMat.setXYZW(i, p.metal, p.rug, p.brillo + (p.luce || 0), p.icono); i++;
      }
      return sigue;
    }
  }
  function pon(o) { const t = new Tablero(o), k = clave(o.pos.x, o.pos.z); let l = rejilla.get(k); if (!l) rejilla.set(k, l = []); l.push(t); return t; }
  /** Pica una tecla: se hunde, suena y hace lo suyo. */
  function pica(t) {
    t.t = HUNDE; if (!anima.includes(t)) anima.push(t);
    try { t.accion(t); } catch (err) { console.error('[botones]', err); }
    t.tablero.cambia(); return true;
  }
  const anima = [];

  function busca() {
    const p = mundo.camara.position, cx = Math.floor(p.x / CEL), cz = Math.floor(p.z / CEL); [cerca, antes] = [antes, cerca]; cerca.length = 0;
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const l = rejilla.get((cx + i + 512) * 1024 + cz + j + 512); if (l) for (const t of l) if (Math.abs(t.pos.y - p.y) < 3 && t.pos.distanceToSquared(p) < VE * VE) cerca.push(t); }
    let igual = cerca.length === antes.length; if (igual) for (let i = 0; i < cerca.length; i++) if (cerca[i] !== antes[i]) { igual = false; break; }
    if (!igual) sucio = true;
  }
  function rehaz() {
    sucio = false; for (const t of antes) t.desde = -1; for (const t of cerca) t.desde = -1;
    let n = 0; if (cerca.length > 40) cerca.sort((a, b) => a.pos.distanceToSquared(mundo.camara.position) - b.pos.distanceToSquared(mundo.camara.position));
    for (const t of cerca) { t.arma(); if (n + t.piezas.length > CUPO) break; t.desde = n; for (const p of t.piezas) p.va = p.rx; t.escribe(); t.muda = false; n += t.piezas.length; }
    malla.count = n; malla.visible = n > 0; sube();
  }
  const sube = () => { malla.instanceMatrix.needsUpdate = aTam.needsUpdate = aCol.needsUpdate = aMat.needsUpdate = true; };

  /** La tecla más cercana a un punto de la pantalla (px desde el centro si no se da), entre las que se alcanzan con la mano. */
  function busco(px, py, iman) {
    const cam = mundo.camara, yo = mundo.jugador.pos, W = innerWidth / 2, H = innerHeight / 2, f = H / Math.tan(cam.fov * Math.PI / 360); let mejor = null, dm = 1e9;
    for (const t of cerca) {
      if (t.desde < 0 || Math.abs(t.pos.x - yo.x) > ALCANCE + 0.4 || Math.abs(t.pos.z - yo.z) > ALCANCE + 0.4) continue;
      for (const k of t.teclas) {
        if (Math.hypot(k.pos.x - yo.x, k.pos.z - yo.z) > ALCANCE) continue;
        if (!t.todos && (cam.position.x - k.pos.x) * -t.sin + (cam.position.z - k.pos.z) * -t.cos < 0.03) continue;            // sólo desde su frente
        const lejos = _v.copy(k.pos).sub(cam.position).length(); _v.copy(k.pos).project(cam); if (_v.z > 1 || _v.z < -1) continue;
        const d = Math.hypot(_v.x * W - px, -_v.y * H - py); if (d < Math.max(iman, DEDO, k.r * f / lejos) && d < dm) { dm = d; mejor = k; }
      }
    }
    return mejor && !(mundo.colisiones.tapado?.(cam.position, mejor.pos, 0.35)) ? mejor : null;
  }
  function resalta(k) {
    if (k === mirada) return; for (const [t, si] of [[mirada, 0], [k, 1]]) if (t) { const p = t.tablero.piezas?.[t.pieza]; if (p) { p.luce = si ? t.luz ?? 0.35 : 0; t.tablero.cambia(); } } mirada = k;
  }

  return {
    pon, pica, ICONOS, malla,
    get cerca() { return cerca; }, get mirada() { return mirada; },
    /** La tecla a la que le apunta el centro de la vista (se ilumina). */
    mira() { const k = mundo.jugador.libre ? null : busco(0, 0, IMAN); resalta(k); return k ? k.it : null; },
    /** Un toque en la pantalla (px de la ventana): si cayó en una tecla, la pica. */
    toca(x, y) { const k = busco(x - innerWidth / 2, y - innerHeight / 2, 0); if (k) { resalta(k); pica(k); } return !!k; },
    busca() { busca(); if (sucio) rehaz(); },
    actualiza(dt) {
      if ((espera -= dt) <= 0) { espera = 0.4; busca(); }
      if (sucio) rehaz();
      for (let i = anima.length - 1; i >= 0; i--) {
        const k = anima[i], p = k.tablero.piezas[k.pieza]; k.t -= dt; if (p && !p.largo) p.baja = k.t > 0 ? Math.min(0.007, p.d * 0.6) * Math.sin(Math.PI * Math.min(1, k.t / HUNDE)) : 0;
        k.tablero.cambia(); if (k.t <= 0) anima.splice(i, 1);
      }
      if (!mudan) return; mudan = 0; let algo = false;
      for (const t of cerca) if (t.muda && t.desde >= 0) {
        t.muda = false; for (const p of t.piezas) if (p.va !== p.rx) { const d = p.rx - p.va; p.va = Math.abs(d) < 0.004 ? p.rx : p.va + d * Math.min(1, dt * 12); if (p.va !== p.rx) t.muda = true; }
        t.escribe(); algo = true; if (t.muda) mudan++;
      }
      if (algo) sube();
    },
    desmonta() { iconos.dispose(); },
  };
}
